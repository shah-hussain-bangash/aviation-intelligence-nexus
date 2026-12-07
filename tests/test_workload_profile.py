import copy
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ml.workload_profile import analyze, prepare
from services.api.paths import ROOT


def fixture():
    rows = [{'service_date': f'2025-01-{index:02d}', 'reported_records': 0, 'observed_completed_departures': 0,
             'delayed_departures': 0, 'completed_missing_delay': 0, 'coverage_complete': True} for index in range(1, 32)]
    rows[0].update(reported_records=10, observed_completed_departures=10, delayed_departures=5)
    rows[1].update(reported_records=90, observed_completed_departures=90, delayed_departures=9)
    return {'format': 'ain-workload-view-v1', 'data_kind': 'synthetic', 'airport': 'AAA', 'period': '2025-01',
        'retrospective_only': True, 'forecast_performance_evaluated': False, 'receipt_authenticated': False,
        'coverage_scope': 'complete_selected_archive_reporting_carrier_subset_not_all_airport_operations',
        'availability_basis': 'local_snapshot_scan_completion_not_historical_publication',
        'calendar_authority_verified': False, 'source_rights_verified': False, 'primary_database_checked': False,
        'production_ready': False, 'source': {'run_id': 'a' * 32, 'archive_sha256': 'b' * 64,
            'receipt_sha256': 'c' * 64, 'calendar_file_sha256': 'd' * 64,
            'declared_source_url': 'https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip'}, 'daily': rows,
        'totals': {'reported_records': 100, 'observed_completed_departures': 100, 'delayed_departures': 14, 'completed_missing_delay': 0}}


class WorkloadProfileTests(unittest.TestCase):
    def test_pooled_and_mean_daily_rates_have_distinct_denominators(self):
        result = analyze(fixture()); overall = result['overall']
        self.assertEqual(overall['eligible_days'], 2); self.assertAlmostEqual(overall['pooled_delay_fraction'], .14)
        self.assertAlmostEqual(overall['mean_daily_delay_fraction'], .30)
        interval = result['overall_delay_fraction_interval']
        self.assertEqual(interval['status'], 'insufficient_day_clusters')
        self.assertEqual(interval['eligible_day_clusters'], 2)
        self.assertIsNone(interval['lower']); self.assertIsNone(interval['upper'])
        self.assertEqual(result['highest_delayed_count_day']['service_date'], '2025-01-02')
        self.assertEqual(result['highest_delay_fraction_day']['service_date'], '2025-01-01')

    def test_day_cluster_interval_is_deterministic_and_bounded(self):
        value = fixture()
        for index, row in enumerate(value['daily'][2:7], 1):
            row.update(reported_records=10, observed_completed_departures=10, delayed_departures=index)
        value['totals'] = {key: sum(row[key] for row in value['daily']) for key in value['totals']}
        first = analyze(value)['overall_delay_fraction_interval']
        second = analyze(value)['overall_delay_fraction_interval']
        self.assertEqual(first, second)
        self.assertEqual(first['status'], 'estimated')
        self.assertEqual(first['eligible_day_clusters'], 7)
        self.assertGreaterEqual(first['lower'], 0)
        self.assertLessEqual(first['upper'], 1)
        self.assertLessEqual(first['lower'], first['upper'])

    def test_weekday_counts_rates_and_empty_cohorts(self):
        weekdays = {row['weekday']: row for row in analyze(fixture())['weekdays']}
        self.assertEqual(len(weekdays), 7); self.assertEqual(weekdays['Wednesday']['calendar_days'], 5)
        self.assertEqual(weekdays['Wednesday']['eligible_days'], 1)
        self.assertEqual(weekdays['Wednesday']['pooled_delay_fraction'], .5)
        self.assertIsNone(weekdays['Monday']['pooled_delay_fraction'])

    def test_incomplete_days_and_zero_denominators_stay_unavailable(self):
        value = fixture(); value['daily'][0].update(reported_records=11, completed_missing_delay=1, coverage_complete=False)
        value['totals'].update(reported_records=101, completed_missing_delay=1)
        result = analyze(value)
        self.assertEqual(result['overall']['eligible_days'], 1)
        self.assertEqual(result['daily'][0]['exclusion_reason'], 'incomplete_coverage')
        self.assertIsNone(result['daily'][0]['delay_fraction'])
        self.assertEqual(result['daily'][2]['exclusion_reason'], 'no_observed_completed_departures')
        self.assertIsNone(result['daily'][2]['delay_fraction'])

    def test_invalid_counts_dates_totals_scope_and_source_refused(self):
        mutations = [lambda v: v['daily'][0].update(delayed_departures=11), lambda v: v['daily'][0].update(reported_records=True),
            lambda v: v['daily'][0].update(service_date='2025-01-02'), lambda v: v['daily'].reverse(),
            lambda v: v['totals'].update(delayed_departures=15), lambda v: v.update(production_ready=True),
            lambda v: v['source'].update(archive_sha256='unknown'), lambda v: v['daily'][0].update(delayed_departures=math.nan),
            lambda v: v['totals'].update(completed_missing_delay=False), lambda v: v.update(admin_evidence={}),
            lambda v: v['source'].update(declared_source_url='file:///private')]
        for mutate in mutations:
            value = fixture(); mutate(value)
            with self.assertRaises(ValueError): analyze(value)

    def test_analysis_is_source_bound_and_does_not_mutate_input(self):
        value = fixture(); before = copy.deepcopy(value); result = analyze(value)
        self.assertEqual(value, before)
        value['source']['receipt_sha256'] = 'e' * 64
        self.assertNotEqual(result['source_view_sha256'], analyze(value)['source_view_sha256'])
        self.assertFalse(result['model_fitted']); self.assertFalse(result['causal_effect_estimated'])

    def test_empty_rate_population_has_no_ranking_or_fabricated_zero(self):
        value = fixture()
        for row in value['daily']: row.update(reported_records=0, observed_completed_departures=0, delayed_departures=0)
        value['totals'] = {key: 0 for key in value['totals']}
        result = analyze(value)
        self.assertIsNone(result['overall']['pooled_delay_fraction'])
        self.assertIsNone(result['highest_delay_fraction_day']); self.assertIsNone(result['highest_delayed_count_day'])

    def test_new_private_export_retains_source_and_refuses_existing_output(self):
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder, patch('ml.workload_profile.load_workload', return_value=fixture()):
            target = Path(folder) / 'new'; result = prepare(Path(folder), target)
            self.assertEqual(result['eligible_days'], 2)
            saved = (target / 'profile.json').read_bytes()
            self.assertEqual(json.loads((target / 'source-view.json').read_bytes()), fixture())
            with self.assertRaises(ValueError): prepare(Path(folder), target)
            self.assertEqual((target / 'profile.json').read_bytes(), saved)
