import calendar
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ml.workload_comparison import compare, prepare
from services.api.paths import ROOT
from tests.test_workload_profile import fixture


def month_fixture(period, completed=10, delayed=1):
    view = fixture(); view['period'] = period; year, month = map(int, period.split('-'))
    view['available_at_utc'] = '2026-11-30T10:00:00Z'
    view['source'].update(archive_sha256=f'{month:064x}',
        declared_source_url=f'https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{year}_{month}.zip')
    view['daily'] = [{'service_date': f'{period}-{index:02d}', 'reported_records': completed,
        'observed_completed_departures': completed, 'delayed_departures': delayed,
        'completed_missing_delay': 0, 'coverage_complete': True} for index in range(1, calendar.monthrange(year, month)[1] + 1)]
    view['totals'] = {key: sum(row[key] for row in view['daily']) for key in view['totals']}
    return view


class WorkloadComparisonTests(unittest.TestCase):
    def setUp(self): self.views = [month_fixture('2025-01'), month_fixture('2025-02', 20, 4)]

    def test_weighted_pool_and_percentage_point_change(self):
        result = compare(self.views); month = result['months'][1]
        self.assertEqual(result['aggregate']['eligible_days'], 59)
        self.assertEqual(result['aggregate']['eligible_observed_completed_departures'], 870)
        self.assertEqual(result['aggregate']['eligible_delayed_departures'], 143)
        self.assertAlmostEqual(result['aggregate']['pooled_delay_fraction'], 143 / 870)
        self.assertAlmostEqual(month['delta_vs_reference_percentage_points'], 10)
        self.assertAlmostEqual(month['relative_change_vs_reference'], 1)
        self.assertEqual(month['overall_delay_fraction_interval']['status'], 'estimated')
        self.assertAlmostEqual(month['overall_delay_fraction_interval']['lower'], .2)
        self.assertAlmostEqual(month['overall_delay_fraction_interval']['upper'], .2)
        self.assertEqual([row['calendar_days'] for row in result['months']], [31, 28])

    def test_zero_reference_has_absolute_but_no_relative_change(self):
        self.views[0] = month_fixture('2025-01', 10, 0)
        result = compare(self.views)
        self.assertAlmostEqual(result['months'][1]['delta_vs_reference_percentage_points'], 20)
        self.assertIsNone(result['months'][1]['relative_change_vs_reference'])

    def test_empty_reference_and_missing_month_not_filled(self):
        result = compare([month_fixture('2025-01', 0, 0), month_fixture('2025-03')])
        self.assertEqual(result['missing_periods'], ['2025-02'])
        self.assertIsNone(result['months'][1]['delta_vs_reference_percentage_points'])
        self.assertEqual(result['months'][0]['eligible_days'], 0)

    def test_incomplete_day_exclusion_remains_visible(self):
        row = self.views[1]['daily'][0]; row.update(reported_records=21, completed_missing_delay=1, coverage_complete=False)
        self.views[1]['totals'].update(reported_records=561, completed_missing_delay=1)
        result = compare(self.views)
        self.assertEqual(result['months'][1]['eligible_days'], 27)
        self.assertEqual(result['months'][1]['excluded_days'], 1)
        self.assertAlmostEqual(result['months'][1]['pooled_delay_fraction'], .2)

    def test_mixed_scopes_duplicates_missing_reference_and_wide_window_refused(self):
        mutations = [lambda views: views.append(copy.deepcopy(views[0])),
            lambda views: views[1]['source'].update(archive_sha256=views[0]['source']['archive_sha256']),
            lambda views: views[1].update(airport='BBB'), lambda views: views[1].update(data_kind='historical_us_research')]
        for mutate in mutations:
            views = copy.deepcopy(self.views); mutate(views)
            with self.assertRaises(ValueError): compare(views)
        with self.assertRaises(ValueError): compare(self.views, '2025-03')
        with self.assertRaises(ValueError): compare([month_fixture('2025-01'), month_fixture('2026-02')])
        with self.assertRaises(ValueError): compare(self.views[:1])

    def test_order_independent_explicit_reference_and_input_preserved(self):
        before = copy.deepcopy(self.views); result = compare(self.views)
        self.assertEqual(self.views, before); self.assertEqual(result, compare(list(reversed(self.views))))
        changed = compare(self.views, '2025-02')
        self.assertAlmostEqual(changed['months'][0]['delta_vs_reference_percentage_points'], -10)
        self.assertFalse(result['model_fitted']); self.assertFalse(result['causal_effect_estimated'])

    def test_new_private_export_keeps_exact_source_views(self):
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            target = Path(folder) / 'new'
            with patch('ml.workload_comparison.load_workload', side_effect=self.views): result = prepare([Path('one'), Path('two')], target)
            self.assertEqual(result['months'], 2)
            self.assertEqual(json.loads((target / 'source-views.json').read_bytes()), self.views)
            before = (target / 'comparison.json').read_bytes()
            with patch('ml.workload_comparison.load_workload', side_effect=self.views), self.assertRaises(ValueError): prepare([Path('one'), Path('two')], target)
            self.assertEqual((target / 'comparison.json').read_bytes(), before)

    def test_prepared_intake_can_join_read_only_monthly_states(self):
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            target = Path(folder) / 'mixed-source-comparison'
            with patch('ml.workload_comparison.load_workload', return_value=self.views[0]), \
                    patch('ml.workload_comparison.load_prepared_intake', return_value=self.views[1]):
                result = prepare([Path('state')], target, prepared_intakes=[Path('intake')])
            self.assertEqual(result['months'], 2)
            saved = json.loads((target / 'comparison.json').read_bytes())
            self.assertEqual([row['period'] for row in saved['months']], ['2025-01', '2025-02'])
            self.assertEqual(saved['months'][1]['overall_delay_fraction_interval']['status'], 'estimated')
