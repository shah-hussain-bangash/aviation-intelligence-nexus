import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from infra.process_lock import DatabaseProcessLock, ProcessLockUnavailable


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

    def test_lock_can_be_acquired_after_owner_releases_it(self):
        lock = DatabaseProcessLock(self.database).acquire()
        lock.release()
        result = self.child_attempt()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('ACQUIRED', result.stdout)

    def test_unavailable_lock_does_not_leave_this_instance_marked_as_owner(self):
        owner = DatabaseProcessLock(self.database).acquire()
        contender = DatabaseProcessLock(self.database)
        try:
            with self.assertRaises(ProcessLockUnavailable):
                contender.acquire()
            owner.release()
            contender.acquire()
            self.assertTrue(contender.path.exists())
        finally:
            contender.release()

