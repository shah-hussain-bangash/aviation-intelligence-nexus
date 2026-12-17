"""Cross-process ownership lock for a local API database."""
import os
from pathlib import Path
from threading import Lock


class ProcessLockUnavailable(RuntimeError):
    """Another process already owns the database lock."""


class DatabaseProcessLock:
    """Process-reentrant and cross-process exclusive lock for a canonical DB path.

    Same-process app instances share one OS lock. Only its first holder owns
    startup recovery and the background worker; later instances must not replay
    recovery or start another worker. The OS releases the lock after a crash.
    The lock file is retained so deleting it cannot create two lockable inodes.
    """

    _guard = Lock()
    _held = {}

    def __init__(self, database: Path):
        canonical = Path(database).resolve()
        self.path = canonical.with_name(f'.{canonical.name}.api.lock')
        self.is_primary = False
        self._held_here = False

    def acquire(self):
        with self._guard:
            if self._held_here:
                raise RuntimeError('Database process lock is already held by this instance')
            # An instance may have been primary in an earlier lifespan. Recompute
            # ownership on every new acquisition before sharing an existing lock.
            self.is_primary = False
            shared = self._held.get(self.path)
            if shared is not None:
                shared['references'] += 1
                self._held_here = True
                return self
            self.path.parent.mkdir(parents=True, exist_ok=True)
            handle = self.path.open('a+b')
            try:
                handle.seek(0, os.SEEK_END)
                if handle.tell() == 0:
                    handle.write(b'\\0')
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
            self._held[self.path] = {'handle': handle, 'references': 1}
            self._held_here = True
            self.is_primary = True
        return self

    def release(self):
        with self._guard:
            if not self._held_here:
                return
            self._held_here = False
            shared = self._held[self.path]
            shared['references'] -= 1
            if shared['references']:
                return
            self._held.pop(self.path)
            handle = shared['handle']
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
