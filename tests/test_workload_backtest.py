import copy
from pathlib import Path
import tempfile
import unittest

from ml.workload_backtest import evaluate_synthetic, metrics, prepare_fixture, synthetic_fixture
from services.api.paths import ROOT


class WorkloadBacktestTests(unittest.TestCase):
    def setUp(self): self.fixture = synthetic_fixture()
    def evaluate(self): return evaluate_synthetic(**self.fixture)

    def test_fixed_chronological_cohorts_and_equal_comparison_counts(self):
        result = self.evaluate()
        for cohort, count in [('development', 20), ('test', 14)]:
            self.assertEqual(result['cohorts'][cohort]['scored'], count)
            self.assertTrue(all(m['records'] == count for m in result['cohorts'][cohort]['baseline_metrics'].values()))
        self.assertFalse(result['real_holdout_evaluated']); self.assertFalse(result['model_fitted'])

    def test_metrics_hand_calculation_and_zero_denominator(self):
        result = metrics([(1, 3), (3, 1)])
        self.assertEqual(result, {'records': 2, 'mae': 2, 'rmse': 2, 'bias': 0, 'wape': 1})
        self.assertIsNone(metrics([(0, 1)])['wape']); self.assertIsNone(metrics([])['mae'])

    def test_target_value_cannot_change_its_predictions_or_features(self):
        before = self.evaluate()['records'][-1]
        self.fixture['observations'][-1]['delayed_departures'] = 99
        after = self.evaluate()['records'][-1]
        self.assertEqual(before['predictions'], after['predictions'])
        self.assertEqual(before['feature_sha256'], after['feature_sha256'])
        self.assertNotEqual(before['target_row_sha256'], after['target_row_sha256'])

    def test_incomplete_history_uses_common_cohort_and_reports_skip(self):
        self.fixture['observations'][0]['coverage_complete'] = False
        result = self.evaluate()
        self.assertEqual(result['records'][0]['skip_reason'], 'history_incomplete')
        self.assertEqual(result['cohorts']['development']['scored'], 19)
        self.assertTrue(all(m['records'] == 19 for m in result['cohorts']['development']['baseline_metrics'].values()))

    def test_unavailable_or_missing_target_never_scored(self):
        for mode in ('late', 'missing', 'incomplete', 'window'):
            self.setUp()
            if mode == 'late': self.fixture['observations'][-1]['available_at_utc'] = '2025-03-01T00:00:00Z'
            elif mode == 'missing': self.fixture['observations'].pop()
            elif mode == 'incomplete': self.fixture['observations'][-1]['coverage_complete'] = False
            else: self.fixture['requests'][-1]['target_start_utc'] = '2025-02-11T01:00:00Z'
            row = self.evaluate()['records'][-1]
            self.assertFalse(row['scored']); self.assertIsNone(row['actual'])

    def test_duplicates_historical_scope_and_invalid_chronology_refused(self):
        mutations = [lambda f: f['requests'].append(copy.deepcopy(f['requests'][0])),
                     lambda f: f['observations'][0].update(data_kind='historical_us_research'),
                     lambda f: f.update(scored_at_utc='2025-01-01T00:00:00Z'),
                     lambda f: f.update(test_start='2025-01-01')]
        for mutation in mutations:
            self.setUp(); mutation(self.fixture)
            with self.assertRaises(ValueError): self.evaluate()

    def test_order_invariance_and_safe_private_export(self):
        before = self.evaluate(); self.fixture['observations'].reverse(); self.fixture['requests'].reverse()
        self.assertEqual(self.evaluate(), before)
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            target = Path(folder) / 'new'; record = prepare_fixture(target)
            self.assertEqual(record['requested'], 34)
            saved = (target / 'evaluation.json').read_bytes()
            with self.assertRaises(ValueError): prepare_fixture(target)
            self.assertEqual((target / 'evaluation.json').read_bytes(), saved)
