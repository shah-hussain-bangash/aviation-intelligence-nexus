import subprocess
import sys
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch
from fastapi.testclient import TestClient
from services.api.main import create_app
from pathlib import Path

from infra.process_lock import DatabaseProcessLock


class DatabaseProcessLockTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.database = self.root / 'ain.sqlite3'

    def tearDown(self):
        self.folder.cleanup()

    def child_attempt(self):
        code = (
            'import sys; from pathlib import Path; '
            'from infra.process_lock import DatabaseProcessLock; '
            'lock=DatabaseProcessLock(Path(sys.argv[1])); '
            'lock.acquire(); print("ACQUIRED", flush=True); lock.release()'
        )
        return subprocess.run(
            [sys.executable, '-c', code, str(self.database)],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_other_process_is_rejected_while_database_is_owned(self):
        lock = DatabaseProcessLock(self.database).acquire()
        try:
            result = self.child_attempt()
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn('ACQUIRED', result.stdout)
            self.assertIn('ProcessLockUnavailable', result.stderr)
        finally:
            lock.release()

    def test_same_process_app_instances_share_one_primary_owner(self):
        primary = DatabaseProcessLock(self.database).acquire()
        secondary = DatabaseProcessLock(self.database).acquire()
        try:
            self.assertTrue(primary.is_primary)
            self.assertFalse(secondary.is_primary)
            primary.release()
            result = self.child_attempt()
            self.assertNotEqual(result.returncode, 0)
        finally:
            secondary.release()
        result = self.child_attempt()
        self.assertEqual(result.returncode, 0, result.stderr)


    def test_only_primary_app_manages_worker_and_nested_close_keeps_lock(self):
        with patch.dict('os.environ', {'AIN_AGENT_JOBS': '1'}), patch('services.api.main.AgentStore.recover') as recover:
            primary = create_app(self.database)
            nested = create_app(self.database)
            primary_client = TestClient(primary)
            nested_client = TestClient(nested)
            try:
                primary_client.__enter__()
                nested_client.__enter__()
                self.assertEqual(recover.call_count, 1)
                self.assertTrue(primary.state.job_worker.status()['alive'])
                self.assertFalse(nested.state.job_worker.status()['alive'])
                nested_client.__exit__(None, None, None)
                self.assertTrue(primary.state.job_worker.status()['alive'])
                blocked = self.child_attempt()
                self.assertNotEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
                self.assertNotIn('ACQUIRED', blocked.stdout)
            finally:
                primary_client.__exit__(None, None, None)
            acquired = self.child_attempt()
            self.assertEqual(acquired.returncode, 0, acquired.stderr)


    def test_lock_released_after_initialization_failure(self):
        app = create_app(self.database)
        with patch('services.api.main.initialize', side_effect=RuntimeError('fixture init failure')):
            client = TestClient(app)
            with self.assertRaises(RuntimeError):
                client.__enter__()
        acquired = self.child_attempt()
        self.assertEqual(acquired.returncode, 0, acquired.stderr)
        self.assertIn('ACQUIRED', acquired.stdout)

    def test_operating_system_releases_lock_after_owner_process_exit(self):
        code = (
            'import os,sys; from pathlib import Path; '
            'from infra.process_lock import DatabaseProcessLock; '
            'DatabaseProcessLock(Path(sys.argv[1])).acquire(); os._exit(0)'
        )
        exited = subprocess.run(
            [sys.executable, '-c', code, str(self.database)],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(exited.returncode, 0, exited.stderr)
        reacquired = DatabaseProcessLock(self.database).acquire()
        reacquired.release()

    def test_lock_can_be_acquired_after_owner_releases_it(self):
        lock = DatabaseProcessLock(self.database).acquire()
        lock.release()
        result = self.child_attempt()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('ACQUIRED', result.stdout)

    def test_reacquired_former_primary_becomes_secondary(self):
        former_primary = DatabaseProcessLock(self.database).acquire()
        current_primary = DatabaseProcessLock(self.database).acquire()
        try:
            self.assertTrue(former_primary.is_primary)
            self.assertFalse(current_primary.is_primary)
            former_primary.release()

            # Re-entry while the other app still owns the shared OS lock must
            # not retain stale primary status and replay startup recovery.
            former_primary.acquire()
            self.assertFalse(former_primary.is_primary)
            blocked = self.child_attempt()
            self.assertNotEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
            self.assertNotIn('ACQUIRED', blocked.stdout)
        finally:
            former_primary.release()
            current_primary.release()

        acquired = self.child_attempt()
        self.assertEqual(acquired.returncode, 0, acquired.stderr)

    def test_nested_instance_does_not_release_process_protection_early(self):
        owner = DatabaseProcessLock(self.database).acquire()
        nested = DatabaseProcessLock(self.database).acquire()
        try:
            self.assertTrue(owner.is_primary)
            self.assertFalse(nested.is_primary)
            owner.release()
            blocked = self.child_attempt()
            self.assertNotEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
            self.assertNotIn('ACQUIRED', blocked.stdout)
        finally:
            nested.release()
        acquired = self.child_attempt()
        self.assertEqual(acquired.returncode, 0, acquired.stderr)
        self.assertIn('ACQUIRED', acquired.stdout)

    def test_monitor_stops_and_lock_releases_if_worker_shutdown_raises(self):
        app = create_app(self.database)
        app.state.job_worker.start = Mock()
        app.state.job_worker.stop = AsyncMock(side_effect=RuntimeError('synthetic worker shutdown failure'))
        app.state.monitor.start = Mock()
        app.state.monitor.stop = AsyncMock()
        client = TestClient(app)
        with patch('services.api.main.initialize'), patch('services.api.main.AgentStore.recover'):
            client.__enter__()
            with self.assertRaisesRegex(RuntimeError, 'synthetic worker shutdown failure'):
                client.__exit__(None, None, None)
        app.state.monitor.stop.assert_awaited_once()
        reacquired = self.child_attempt()
        self.assertEqual(reacquired.returncode, 0, reacquired.stderr)
        self.assertIn('ACQUIRED', reacquired.stdout)

