"""Isolated loopback workload gateway/API rehearsal; disposable identities, no deployment."""
import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time

from agents.verify_june_http import Client, reserve
from pipelines.batch_lineage import read_receipt
from pipelines.synthetic_ingestion import host
from pipelines.verify_import_safety import identity
from pipelines.workload_overview import export
from rag.semantic_review import new_output
from services.api.auth import AuthStore
from services.api.main import initialize
from services.api.paths import ROOT

SOURCES = ('infra/workload_http_rehearsal.py', 'services/api/workload.py', 'services/api/main.py',
           'pipelines/workload_overview.py', 'scripts/dev.mjs', 'scripts/api-proxy.mjs',
           'apps/web/workload-research.mjs', 'apps/web/live-research.mjs')
SOURCES = SOURCES + ('ml/workload_profile.py',)


def verify(prepared, workload_sha256, output, *, web_port=18190, api_port=18191):
    host()
    if web_port == api_port: raise ValueError('distinct_rehearsal_ports_required')
    output = new_output(output)
    with ExitStack() as stack:
        api_probe = stack.enter_context(reserve(api_port)); web_probe = stack.enter_context(reserve(web_port))
        output.mkdir(exist_ok=False)
        result = {'format': 'ain-workload-http-rehearsal-v1', **identity(),
            'source_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in SOURCES},
            'scope': 'Real plaintext loopback gateway/API; disposable synthetic identities; retained research metadata',
            'checks': {}, 'passed': False, 'failure_type': None, 'browser_verified': False,
            'primary_deployment_updated': False, 'production_ready': False}
        checks = result['checks']; api = None; gateway = None
        def check(name, value):
            checks[name] = bool(value)
            if not value: raise RuntimeError('workload_http_check_failed:' + name)
        with (output / 'api.log').open('w', encoding='utf-8') as api_log, (output / 'web.log').open('w', encoding='utf-8') as web_log:
            try:
                state = output / 'state'; export(prepared, workload_sha256, state)
                snapshot = state / 'workload-dashboard/snapshot.json'
                snapshot_pin = hashlib.sha256(read_receipt(snapshot)).hexdigest()
                value = json.loads(json.loads(read_receipt(snapshot))['workload_text'])
                expected = {key: sum(row[key] for row in value['observations']) for key in ('completed_departures', 'delayed_departures')}
                expected_records = sum(row['unique_reported_records'] for row in value['quality'])
                from services.api.workload import load_profile
                expected_profile = load_profile(state, 'researcher')
                database = state / 'ain.sqlite3'; initialize(database); password = secrets.token_urlsafe(32)
                auth = AuthStore(database)
                for role in ('admin', 'researcher', 'viewer'): auth.create_user('http-workload-' + role, password, role)
                env = {key: item for key, item in os.environ.items() if not key.startswith('AIN_') and key != 'PORT'}
                env.update(AIN_ENV='test', AIN_CONTAINER='0', AIN_SESSION_COOKIE='ain_test_session',
                    AIN_AGENT_JOBS='0', AIN_MONITOR_ENABLED='0', AIN_STATE_ROOT=str(state), AIN_DB_PATH=str(database),
                    AIN_BIND_HOST='127.0.0.1', AIN_API_HOST='127.0.0.1', PORT=str(web_port), AIN_API_PORT=str(api_port),
                    OMP_NUM_THREADS='2')
                def launch_api():
                    return subprocess.Popen([sys.executable, '-m', 'uvicorn', 'services.api.main:app', '--host', '127.0.0.1',
                        '--port', str(api_port), '--no-access-log', '--log-level', 'error'], cwd=ROOT, env=env,
                        stdin=subprocess.DEVNULL, stdout=api_log, stderr=subprocess.STDOUT)
                def ready():
                    limit = time.monotonic() + 40
                    while api.poll() is None and gateway.poll() is None and time.monotonic() < limit:
                        try:
                            if Client(web_port).request('/__ain/ready')[0] == 200: return True
                        except (OSError, ValueError): pass
                        time.sleep(.1)
                    return False
                api_probe.close(); api = launch_api(); web_probe.close()
                gateway = subprocess.Popen(['node', 'scripts/dev.mjs'], cwd=ROOT, env=env,
                    stdin=subprocess.DEVNULL, stdout=web_log, stderr=subprocess.STDOUT)
                check('owned_gateway_and_api_ready', ready())
                anonymous = Client(web_port); route = '/api/v1/research/workload'
                profile_route = route + '-profile'
                code, _, headers = anonymous.request('/')
                check('frontend_and_security_headers', code == 200 and headers.get('x-content-type-options') == 'nosniff' and bool(headers.get('content-security-policy')))
                check('workload_module_served', anonymous.request('/workload-research.mjs')[0] == 200)
                check('anonymous_workload_denied', anonymous.request(route)[0] == 401)
                check('anonymous_profile_denied', anonymous.request(profile_route)[0] == 401)
                for role in ('admin', 'researcher', 'viewer'):
                    client = Client(web_port); client.login('http-workload-' + role, password)
                    code, payload, headers = client.request(route)
                    check(role + '_counts_and_scope', code == 200 and payload['data_kind'] == value['data_kind']
                        and payload['totals']['reported_records'] == expected_records
                        and payload['totals']['observed_completed_departures'] == expected['completed_departures']
                        and payload['totals']['delayed_departures'] == expected['delayed_departures']
                        and len(payload['daily']) == len(value['observations']) and payload['retrospective_only'] is True
                        and payload['production_ready'] is False)
                    check(role + '_evidence_boundary', ('admin_evidence' in payload) == (role == 'admin'))
                    check(role + '_no_store', headers.get('cache-control') == 'no-store')
                    profile_code, profile, profile_headers = client.request(profile_route)
                    check(role + '_source_bound_profile', profile_code == 200 and profile == expected_profile and 'admin_evidence' not in profile)
                    check(role + '_profile_no_store_and_selectors', profile_headers.get('cache-control') == 'no-store'
                        and client.request(profile_route + '?file=private')[0] == 422 and client.request(profile_route, {})[0] == 405)
                    check(role + '_query_and_write_rejected', client.request(route + '?file=private')[0] == 422 and client.request(route, {})[0] == 405)
                    check(role + '_csrf_and_origin_enforced', client.request('/api/v1/auth/logout', {}, csrf=False)[0] == 403
                        and client.request('/api/v1/auth/logout', {}, extra={'Origin': 'http://127.0.0.1:1'})[0] == 403)
                    cookies = list(client.cookies)
                    check(role + '_test_cookie_namespace', len(cookies) == 1 and cookies[0].name == 'ain_test_session'
                        and cookies[0].path == '/api' and cookies[0].has_nonstandard_attr('HttpOnly'))
                    check(role + '_logout_revokes_access', client.request('/api/v1/auth/logout', {})[0] == 200
                        and client.request(route)[0] == 401 and client.request(profile_route)[0] == 401)
                api.terminate(); api.wait(timeout=10)
                check('api_outage_readiness_and_frontend', anonymous.request('/__ain/ready')[0] == 503 and anonymous.request('/')[0] == 200)
                check('outage_workload_proxy_unavailable', anonymous.request(route)[0] == 503)
                check('outage_profile_proxy_unavailable', anonymous.request(profile_route)[0] == 503)
                api = launch_api(); check('api_restart_recovers_readiness', ready())
                recovered = Client(web_port); recovered.login('http-workload-researcher', password)
                code, payload, _ = recovered.request(route)
                check('counts_and_role_boundary_after_restart', code == 200 and payload['totals']['reported_records'] == expected_records and 'admin_evidence' not in payload)
                profile_code, profile, _ = recovered.request(profile_route)
                check('source_bound_profile_after_restart', profile_code == 200 and profile == expected_profile)
                check('retained_snapshot_unchanged', hashlib.sha256(read_receipt(snapshot)).hexdigest() == snapshot_pin)
                result.update(data_kind=value['data_kind'], reported_records=expected_records,
                    daily_observations=len(value['observations']), snapshot_sha256=snapshot_pin)
            except Exception as error:
                result['failure_type'] = type(error).__name__
                result['failed_check'] = next((key for key, ok in checks.items() if not ok), None)
            finally:
                for process in (gateway, api):
                    if process is None: continue
                    if process.poll() is None: process.terminate()
                    try: process.wait(timeout=10)
                    except subprocess.TimeoutExpired: process.kill(); process.wait(timeout=5)
                checks['owned_services_stopped'] = all(process is None or process.poll() is not None for process in (gateway, api))
        result['passed'] = result['failure_type'] is None and all(checks.values())
        with (output / 'evaluation.json').open('x', encoding='utf-8') as stream: json.dump(result, stream, indent=2)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, required=True); parser.add_argument('--workload-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--web-port', type=int, default=18190); parser.add_argument('--api-port', type=int, default=18191)
    args = parser.parse_args(); result = verify(args.prepared, args.workload_sha256, args.output, web_port=args.web_port, api_port=args.api_port)
    print(json.dumps({key: result[key] for key in ('passed', 'checks', 'failure_type')}, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__': raise SystemExit(main())
