import copy
import json
from pathlib import Path
import tempfile
import unittest

from ml.workload_features import build_features, prepare_fixture, synthetic_fixture
from services.api.paths import ROOT


class WorkloadFeatureTests(unittest.TestCase):
    def setUp(self):self.fixture=synthetic_fixture()

    def build(self):return build_features(**self.fixture)

    def test_only_published_closed_history_produces_features(self):
        result=self.build();features=result['features']
        self.assertIsNone(features['lag_1_delayed'])
        self.assertEqual(features['lag_2_delayed'],2);self.assertEqual(features['lag_7_delayed'],7)
        self.assertEqual(features['closed_days_2_to_8_mean'],5)
        self.assertEqual(features['closed_history_days'],7)
        self.assertEqual(result['exclusions']['target_or_future_day'],1)
        self.assertEqual(result['exclusions']['window_not_closed'],1)
        self.assertFalse(result['model_fitted']);self.assertFalse(result['production_ready'])

    def test_target_and_unavailable_day_outcomes_do_not_change_output(self):
        original=self.build()
        for row in self.fixture['observations'][:2]:row['delayed_departures']=99
        self.assertEqual(self.build(),original)

    def test_late_publication_or_incomplete_coverage_is_missing_not_zero(self):
        for mutation in ({'available_at_utc':'2025-01-20T02:00:00Z'},{'coverage_complete':False}):
            with self.subTest(mutation=mutation):
                fixture=copy.deepcopy(self.fixture);fixture['observations'][2].update(mutation)
                result=build_features(**fixture)
                self.assertIsNone(result['features']['lag_2_delayed'])
                self.assertIsNone(result['features']['closed_days_2_to_8_mean'])
                self.assertEqual(result['features']['closed_history_days'],6)
                self.assertIn('2025-01-08',result['missing_closed_history_dates'])

    def test_true_zero_and_input_order_are_preserved(self):
        self.fixture['observations'][2].update(completed_departures=0,delayed_departures=0)
        result=self.build();self.assertEqual(result['features']['lag_2_delayed'],0)
        self.fixture['observations'].reverse();self.assertEqual(self.build(),result)

    def test_duplicate_overlap_scope_and_bad_counts_are_rejected(self):
        mutations=[lambda f:f['observations'].append(copy.deepcopy(f['observations'][2])),
                   lambda f:f['observations'][2].update(delayed_departures=101),
                   lambda f:f['observations'][2].update(completed_departures=True),
                   lambda f:f['observations'][2].update(data_kind='historical_us_research'),
                   lambda f:f['observations'][2].update(window_start_utc='2025-01-08T12:00:00Z',window_end_utc='2025-01-09T12:00:00Z',available_at_utc='2025-01-09T13:00:00Z'),
                   lambda f:f['request'].update(issued_at_utc=f['request']['target_start_utc']),
                   lambda f:f['request'].update(target_date='0001-01-02'),
                   lambda f:f['request'].update(target_start_utc='2025-06-10T00:00:00Z'),
                   lambda f:f['observations'][2].update(available_at_utc='2025-01-09T02:00:00+00:00')]
        for mutation in mutations:
            changed=copy.deepcopy(self.fixture);mutation(changed)
            with self.assertRaises(ValueError):build_features(**changed)

    def test_fixture_export_refuses_existing_output_and_stays_synthetic(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'.local') as folder:
            target=Path(folder)/'new';record=prepare_fixture(target)
            self.assertEqual(record['data_kind'],'synthetic');self.assertTrue(record['lag_1_unavailable'])
            self.assertEqual(json.loads((target/'features.json').read_bytes())['data_kind'],'synthetic')
            original=(target/'features.json').read_bytes()
            with self.assertRaises(ValueError):prepare_fixture(target)
            self.assertEqual((target/'features.json').read_bytes(),original)
