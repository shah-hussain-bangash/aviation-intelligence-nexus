"""Cross-process ownership lock for a local API database."""
import os
from pathlib import Path


class ProcessLockUnavailable(RuntimeError):
    """Another API process already owns the database lock."""


class DatabaseProcessLock:
    """Hold an operating-system lock beside one canonical database path.

    The lock is released by the operating system if the process exits. The file
    itself is intentionally retained: deleting a locked file can create two
    independently locked inodes and defeat mutual exclusion.
    """

    def __init__(self, database: Path):
        canonical = Path(database).resolve()
        self.path = canonical.with_name(f'.{canonical.name}.api.lock')
        self._file = None

    def acquire(self):
        if self._file is not None:
            raise RuntimeError('Database process lock is already held by this instance')
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle = self.path.open('a+b')
        try:
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b'\0')
                handle.flush()
            handle.seek(0)
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, PermissionError) as exc:
            handle.close()
            raise ProcessLockUnavailable('Another API process already owns this database') from exc
        except Exception:
            handle.close()
            raise
        self._file = handle
        return self

    def release(self):
        handle, self._file = self._file, None
        if handle is None:
            return
        try:
            if os.name == 'nt':
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()

    def __enter__(self):
        return self.acquire()

    def __exit__(self, exc_type, exc_value, traceback):
        self.release()

