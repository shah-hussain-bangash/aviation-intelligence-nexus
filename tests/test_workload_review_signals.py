import copy
import json
from pathlib import Path
import tempfile
import unittest

from ml.workload_review_signals import analyze, prepare
from services.api.paths import ROOT
from tests.test_workload_profile import fixture


def month_view():
    view = fixture()
    for index, row in enumerate(view['daily']):
        row.update(reported_records=100 + index % 5, observed_completed_departures=100 + index % 5,
            delayed_departures=10 + index % 5, completed_missing_delay=0, coverage_complete=True)
    view['daily'][30].update(reported_records=200, observed_completed_departures=200, delayed_departures=100)
    view['totals'] = {key: sum(row[key] for row in view['daily']) for key in view['totals']}
    return view


class WorkloadReviewSignalTests(unittest.TestCase):
    def test_candidates_are_separate_source_bound_descriptive_signals(self):
        view = month_view(); before = copy.deepcopy(view)
        result = analyze(view)
        self.assertEqual(view, before)
        self.assertEqual(result['source_view_sha256'], analyze(view)['source_view_sha256'])
        self.assertTrue(any(item['service_date'] == '2025-01-31' and item['metric'] == 'delay_fraction'
            for item in result['candidates']))
        self.assertTrue(any(item['service_date'] == '2025-01-31' and item['metric'] == 'delayed_departures'
            for item in result['candidates']))
        self.assertFalse(result['operational_anomaly_classified'])
        self.assertFalse(result['operational_recommendation'])

    def test_incomplete_days_excluded_and_insufficient_sample_is_unavailable(self):
        view = month_view()
        for row in view['daily'][10:]:
            row.update(reported_records=0, observed_completed_departures=0, delayed_departures=0)
        for row in view['daily'][10:15]:
            row.update(reported_records=1, completed_missing_delay=1, coverage_complete=False)
        view['totals'] = {key: sum(row[key] for row in view['daily']) for key in view['totals']}
        result = analyze(view)
        self.assertEqual(result['method']['metrics']['delay_fraction']['status'], 'insufficient_days')
        self.assertEqual(result['method']['metrics']['delay_fraction']['eligible_days'], 10)
        self.assertEqual(result['candidates'], [])

    def test_zero_iqr_does_not_create_false_candidates(self):
        view = month_view()
        for row in view['daily']:
            row.update(reported_records=100, observed_completed_departures=100, delayed_departures=10)
        view['totals'] = {key: sum(row[key] for row in view['daily']) for key in view['totals']}
        result = analyze(view)
        self.assertEqual(result['method']['metrics']['delay_fraction']['status'], 'zero_interquartile_range')
        self.assertEqual(result['candidates'], [])

    def test_source_scope_refused(self):
        view = month_view(); view['retrospective_only'] = False
        with self.assertRaises(ValueError): analyze(view)

    def test_export_is_new_private_output_and_preserves_exact_source_hash(self):
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            source = Path(folder) / 'source.json'; source.write_text(json.dumps(month_view()), encoding='utf-8')
            target = Path(folder) / 'new-output'
            result = prepare(source, target)
            saved = json.loads((target / 'review-signals.json').read_text(encoding='utf-8'))
            self.assertEqual(saved['source_view_sha256'], result['source_view_sha256'])
            with self.assertRaises(ValueError): prepare(source, target)


if __name__ == '__main__': unittest.main()
