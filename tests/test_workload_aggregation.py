import copy
import json
from pathlib import Path
import tempfile
import unittest

from ml.workload_features import build_features
from pipelines.workload_aggregation import aggregate_synthetic, flight_fixture, prepare_fixture
from services.api.paths import ROOT


class WorkloadAggregationTests(unittest.TestCase):
    def setUp(self): self.fixture = flight_fixture()

    def aggregate(self): return aggregate_synthetic(self.fixture['flights'], self.fixture['windows'])

    def test_count_definition_and_feature_handoff(self):
        result = self.aggregate(); row = result['observations'][2]
        self.assertEqual((row['completed_departures'], row['delayed_departures']), (10, 6))
        self.assertTrue(all(q['coverage_complete'] for q in result['quality']))
        features = build_features(result['observations'], self.fixture['request'])
        self.assertEqual(features['features']['lag_2_delayed'], 2)
        self.assertIsNone(features['features']['lag_1_delayed'])
        self.assertEqual(features['features']['closed_days_2_to_8_mean'], 5)
        self.assertEqual(len(features['lineage']), 7)

    def test_missing_delay_and_missing_flight_keep_coverage_incomplete(self):
        for mode in ('delay', 'record', 'declared'):
            self.setUp()
            if mode == 'delay': self.fixture['flights'][24]['departure_delay_minutes'] = None
            elif mode == 'record': self.fixture['flights'].pop(24)
            else: self.fixture['windows'][2]['coverage_complete'] = False
            result = self.aggregate()
            row = next(r for r in result['observations'] if r['service_date'] == '2025-01-08')
            self.assertFalse(row['coverage_complete'])
            features = build_features(result['observations'], self.fixture['request'])
            self.assertIsNone(features['features']['lag_2_delayed'])

    def test_true_empty_day_and_delay_threshold(self):
        self.fixture['flights'] = []; self.fixture['windows'] = [self.fixture['windows'][2]]
        self.fixture['windows'][0]['expected_records'] = 0
        row = self.aggregate()['observations'][0]
        self.assertEqual((row['completed_departures'], row['delayed_departures']), (0, 0))
        self.assertTrue(row['coverage_complete'])

    def test_source_binding_is_order_independent_and_changes_with_source(self):
        original = self.aggregate()
        self.fixture['flights'].reverse(); self.fixture['windows'].reverse()
        self.assertEqual(self.aggregate(), original)
        self.fixture['flights'][0]['departure_delay_minutes'] = 3
        self.assertNotEqual(self.aggregate()['observations'][0]['source_sha256'], original['observations'][0]['source_sha256'])

    def test_duplicate_scope_window_disposition_and_availability_rejected(self):
        mutations = [lambda f: f['flights'].append(copy.deepcopy(f['flights'][0])),
                     lambda f: f['windows'][0].update(data_kind='historical_us_research'),
                     lambda f: f['flights'][0].update(departure_utc='2025-01-11T00:00:00Z'),
                     lambda f: f['flights'][0].update(available_at_utc='2025-02-01T00:00:00Z'),
                     lambda f: f['flights'][0].update(cancelled=1),
                     lambda f: f['flights'][0].update(departure_delay_minutes=True),
                     lambda f: f['windows'][0].update(expected_records=11),
                     lambda f: f['windows'].append(copy.deepcopy(f['windows'][0]))]
        for mutation in mutations:
            self.setUp(); mutation(self.fixture)
            with self.assertRaises(ValueError): self.aggregate()

    def test_export_is_synthetic_and_non_overwriting(self):
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            target = Path(folder) / 'new'; record = prepare_fixture(target)
            self.assertEqual(record['flight_records'], 108)
            self.assertEqual(record['daily_observations'], 9)
            saved = (target / 'aggregation.json').read_bytes()
            self.assertFalse(json.loads(saved)['source_authenticated'])
            with self.assertRaises(ValueError): prepare_fixture(target)
            self.assertEqual((target / 'aggregation.json').read_bytes(), saved)
