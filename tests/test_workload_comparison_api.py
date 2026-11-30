import copy
import json
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from ml.workload_comparison import compare
from pipelines.workload_comparison_overview import install
from services.api.main import create_app
from services.api.paths import ROOT
from services.api.workload_comparison import load_comparison, project
from tests.test_workload_comparison import month_fixture


class WorkloadComparisonApiTests(unittest.TestCase):
    def setUp(self):
        self.views = [month_fixture('2025-01'), month_fixture('2025-02', 20, 4)]
        self.comparison = compare(self.views)
        self.envelope = {'format': 'ain-workload-monthly-comparison-snapshot-v1',
            'source_views': self.views, 'comparison': self.comparison}
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / '.local')
        self.root = Path(self.temp.name)
        self.state = self.root / 'state'; (self.state / 'workload-dashboard').mkdir(parents=True)
        self.prepared = self.root / 'prepared'; self.prepared.mkdir()
        (self.prepared / 'source-views.json').write_text(json.dumps(self.views), encoding='utf-8')
        (self.prepared / 'comparison.json').write_text(json.dumps(self.comparison), encoding='utf-8')

    def tearDown(self): self.temp.cleanup()

    def test_roles_get_only_recomputed_non_admin_comparison(self):
        for role in ('admin', 'researcher', 'viewer'):
            result = project(self.envelope, role)
            self.assertEqual(result, self.comparison)
            self.assertNotIn('admin_evidence', json.dumps(result))
            self.assertEqual(result['aggregate']['pooled_delay_fraction'], 143 / 870)

    def test_tampered_view_or_saved_result_is_refused(self):
        cases = []
        changed_view = copy.deepcopy(self.envelope); changed_view['source_views'][0]['daily'][0]['delayed_departures'] += 1; cases.append(changed_view)
        extra_view = copy.deepcopy(self.envelope); extra_view['source_views'][0]['private_path'] = 'secret'; cases.append(extra_view)
        changed_result = copy.deepcopy(self.envelope); changed_result['comparison']['months'][0]['reported_records'] += 1; cases.append(changed_result)
        extra = copy.deepcopy(self.envelope); extra['private_path'] = 'secret'; cases.append(extra)
        for envelope in cases:
            with self.assertRaises(ValueError): project(envelope, 'researcher')
        with self.assertRaises(ValueError): project(self.envelope, 'unknown')

    def test_install_is_fixed_metadata_only_and_never_overwrites(self):
        result = install(self.prepared, self.state)
        self.assertTrue(result['installed']); self.assertFalse(result['raw_archive_copied'])
        self.assertEqual(load_comparison(self.state, 'viewer'), self.comparison)
        path = self.state / 'workload-dashboard/monthly-comparison.json'; before = path.read_bytes()
        with self.assertRaises(FileExistsError): install(self.prepared, self.state)
        self.assertEqual(path.read_bytes(), before)

    def test_authenticated_route_roles_query_denial_and_missing_state(self):
        install(self.prepared, self.state)
        app = create_app(self.state / 'ain.sqlite3'); route = '/api/v1/research/workload-monthly-comparison'
        with TestClient(app) as client:
            self.assertEqual(client.get(route).status_code, 401)
            headers = {'Origin': 'http://127.0.0.1:8080'}
            for role in ('admin', 'researcher', 'viewer'):
                user = 'monthly-' + role
                app.state.auth_store.create_user(user, 'synthetic-monthly-test-123', role)
                self.assertEqual(client.post('/api/v1/auth/login', json={'username': user,
                    'password': 'synthetic-monthly-test-123'}, headers=headers).status_code, 200)
                response = client.get(route)
                self.assertEqual(response.status_code, 200); self.assertEqual(response.json(), self.comparison)
                self.assertEqual(response.headers['cache-control'], 'no-store')
                self.assertEqual(client.get(route + '?path=secret').status_code, 422)
                self.assertNotEqual(client.post(route, json={}, headers=headers).status_code, 200)
                client.post('/api/v1/auth/logout', headers=headers)

            missing_state = self.root / 'missing'; missing_state.mkdir()
            missing = create_app(missing_state / 'ain.sqlite3')
            # The fixed comparison file is absent and must not return fabricated empty results.
            with TestClient(missing) as absent:
                missing.state.auth_store.create_user('monthly-missing', 'synthetic-monthly-test-123', 'admin')
                absent.post('/api/v1/auth/login', json={'username': 'monthly-missing',
                    'password': 'synthetic-monthly-test-123'}, headers=headers)
                self.assertEqual(absent.get(route).status_code, 503)
