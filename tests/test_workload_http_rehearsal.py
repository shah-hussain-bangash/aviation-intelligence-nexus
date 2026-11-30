import json
import socket
import unittest
from unittest.mock import patch

from infra.workload_http_rehearsal import verify
from tests import test_workload_api


class WorkloadHttpRehearsalTests(unittest.TestCase):
    def setUp(self): test_workload_api.WorkloadApiTests.setUp(self)

    def test_equal_or_occupied_ports_do_not_start_services(self):
        with patch('infra.workload_http_rehearsal.subprocess.Popen') as launch:
            with self.assertRaises(ValueError): verify(self.prepared, self.digest, self.root / 'same', web_port=18190, api_port=18190)
            with socket.socket() as owned:
                owned.bind(('127.0.0.1', 0)); port = owned.getsockname()[1]
                with self.assertRaises(ValueError): verify(self.prepared, self.digest, self.root / 'busy', web_port=18190 if port != 18190 else 18192, api_port=port)
            launch.assert_not_called()
        self.assertFalse((self.root / 'same').exists()); self.assertFalse((self.root / 'busy').exists())

    def test_existing_output_and_invalid_ports_are_refused(self):
        with patch('infra.workload_http_rehearsal.subprocess.Popen') as launch:
            with self.assertRaises(ValueError): verify(self.prepared, self.digest, self.state)
            with self.assertRaises(ValueError): verify(self.prepared, self.digest, self.root / 'bad-port', api_port=65536)
            launch.assert_not_called()
        self.assertFalse((self.root / 'bad-port').exists())

    def test_bad_source_pin_records_failure_without_starting_services(self):
        output = self.root / 'bad-pin'
        with patch('infra.workload_http_rehearsal.identity', return_value={}), patch('infra.workload_http_rehearsal.subprocess.Popen') as launch:
            result = verify(self.prepared, '0' * 64, output)
            launch.assert_not_called()
        self.assertFalse(result['passed']); self.assertEqual(result['failure_type'], 'ValueError')
        self.assertTrue(result['checks']['owned_services_stopped'])
        self.assertEqual(json.loads((output / 'evaluation.json').read_bytes())['passed'], False)

    def test_launch_failure_keeps_failed_receipt_and_no_owned_services(self):
        with patch('infra.workload_http_rehearsal.identity', return_value={}), patch('infra.workload_http_rehearsal.subprocess.Popen', side_effect=OSError('synthetic launch failure')) as launch:
            result = verify(self.prepared, self.digest, self.root / 'launch-failed')
        self.assertEqual(launch.call_count, 1)
        self.assertFalse(result['passed']); self.assertEqual(result['failure_type'], 'OSError')
        self.assertTrue(result['checks']['owned_services_stopped'])
