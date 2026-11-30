import copy
import hashlib
import json
import unittest
from fastapi.testclient import TestClient

from pipelines.workload_intake import prepare
from pipelines.workload_overview import export
from services.api.main import create_app
from services.api.workload import load_workload, load_profile, project
from tests import test_workload_intake


class WorkloadApiTests(unittest.TestCase):
    def setUp(self):
        test_workload_intake.WorkloadIntakeTests.setUp(self)
        self.prepared = self.root / 'prepared'
        prepare(self.run, self.calendar, self.pin, self.prepared, synthetic=True)
        self.state = self.root / 'api-state'
        self.digest = hashlib.sha256((self.prepared / 'workload.json').read_bytes()).hexdigest()
        export(self.prepared, self.digest, self.state)
        self.snapshot = self.state / 'workload-dashboard/snapshot.json'
        self.envelope = json.loads(self.snapshot.read_bytes())

    def test_admin_receipt_boundary_and_researcher_counts(self):
        admin = project(self.envelope, 'admin'); analyst = project(self.envelope, 'researcher')
        self.assertEqual(analyst, project(self.envelope, 'viewer'))
        self.assertNotIn('admin_evidence', analyst); self.assertIn('admin_evidence', admin)
        self.assertEqual(analyst['totals']['delayed_departures'], 1)
        self.assertEqual(analyst['totals']['completed_missing_delay'], 1)
        self.assertEqual(len(analyst['daily']), 31); self.assertTrue(analyst['retrospective_only'])
        self.assertNotIn(str(self.root), json.dumps(analyst))

    def test_changed_receipt_calendar_or_counts_rejected(self):
        for kind in ('receipt', 'calendar', 'counts', 'scope', 'import', 'extra'):
            envelope = copy.deepcopy(self.envelope)
            if kind in ('receipt', 'calendar'): envelope[kind + '_text'] += ' '
            else:
                value = json.loads(envelope['workload_text'])
                if kind == 'counts': value['quality'][0]['unique_reported_records'] = 0
                elif kind == 'scope': value['data_kind'] = 'historical_us_research'
                elif kind == 'import': value['import_counts']['rows_inserted'] += 1
                else: value['private_database_path'] = 'secret'
                envelope['workload_text'] = json.dumps(value)
            with self.assertRaises(ValueError): project(envelope, 'admin')

    def test_api_roles_query_denial_and_missing_evidence(self):
        route = '/api/v1/research/workload'; app = create_app(self.state / 'ain.sqlite3')
        with TestClient(app) as client:
            self.assertEqual(client.get(route).status_code, 401)
            profile_route = route + '-profile'
            self.assertEqual(client.get(profile_route).status_code, 401)
            headers = {'Origin': 'http://127.0.0.1:8080'}
            for role in ('admin', 'researcher', 'viewer'):
                user = 'workload-' + role; password = 'synthetic-workload-api-123'
                app.state.auth_store.create_user(user, password, role)
                self.assertEqual(client.post('/api/v1/auth/login', json={'username': user, 'password': password}, headers=headers).status_code, 200)
                response = client.get(route); self.assertEqual(response.status_code, 200)
                self.assertEqual('admin_evidence' in response.json(), role == 'admin')
                self.assertEqual(response.headers['cache-control'], 'no-store')
                self.assertEqual(client.get(route + '?path=secret').status_code, 422)
                self.assertNotEqual(client.post(route, json={}, headers=headers).status_code, 200)
                profile_response = client.get(profile_route); self.assertEqual(profile_response.status_code, 200)
                profile = profile_response.json()
                self.assertEqual(profile['overall']['eligible_days'], 2)
                self.assertEqual(profile['overall']['delayed_departures'], 1)
                self.assertEqual(len(profile['weekdays']), 7); self.assertNotIn('admin_evidence', profile)
                self.assertEqual(profile_response.headers['cache-control'], 'no-store')
                self.assertEqual(client.get(profile_route + '?path=secret').status_code, 422)
                self.assertNotEqual(client.post(profile_route, json={}, headers=headers).status_code, 200)
            self.snapshot.write_text('{}', encoding='utf-8')
            self.assertEqual(client.get(route).status_code, 503)
            self.assertEqual(client.get(profile_route).status_code, 503)

    def test_export_is_new_state_only_and_wrong_pin_does_not_create_output(self):
        before = self.snapshot.read_bytes()
        with self.assertRaises(ValueError): export(self.prepared, self.digest, self.state)
        self.assertEqual(self.snapshot.read_bytes(), before)
        with self.assertRaises(ValueError): export(self.prepared, '0' * 64, self.root / 'wrong')
        self.assertFalse((self.root / 'wrong').exists())

    def test_missing_and_oversized_snapshot_unavailable(self):
        self.snapshot.write_bytes(b' ' * 64001)
        with self.assertRaises(ValueError): load_workload(self.state, 'admin')
        with self.assertRaises((ValueError, OSError)): load_workload(self.root / 'missing', 'viewer')

    def test_profile_is_identical_for_allowed_roles_and_rejects_unknown_role(self):
        admin = load_profile(self.state, 'admin')
        self.assertEqual(admin, load_profile(self.state, 'researcher'))
        self.assertEqual(admin, load_profile(self.state, 'viewer'))
        self.assertNotIn('admin_evidence', admin); self.assertFalse(admin['receipt_authenticated'])
        self.assertFalse(admin['calendar_authority_verified']); self.assertTrue(admin['retrospective_only'])
        with self.assertRaises(ValueError): load_profile(self.state, 'unknown')
