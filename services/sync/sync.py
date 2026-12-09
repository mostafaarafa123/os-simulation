"""Member 2 - Process Synchronization.

TODO list (from the project plan):
  [ ] Race condition demo: shared counter updated by several threads without a lock, then with a Lock
  [ ] Producer-Consumer with a bounded buffer using Semaphore
  [ ] Readers-Writers using Condition
  [ ] Deadlock demo (two threads, two locks) plus prevention by lock ordering or a timeout
  [ ] A reusable SharedResource wrapper (below) that Member 3 uses for shared memory
  [ ] AI: deadlock-risk classifier (ai/sync_model.py) that delays risky acquire calls

System calls are registered in kernel/syscalls.py under "sync".
Rule: no print() here - use self.log (the shared logger).
"""
import threading
from kernel.service import Service, ok, fail


class SyncManager(Service):
    name = "sync"

    def __init__(self, kernel):
        super().__init__(kernel)
        self.locks = {}            # resource name -> SharedResource
        self.holders = {}          # resource name -> pid
        self.calls = {
            "run_demo": self.run_demo,
            "acquire": self.acquire,
            "release": self.release,
            "status": self.sync_status,
        }

    def status(self):
        """The dashboard shows this dict."""
        base = super().status()
        # TODO (Member 2): add what your GUI tab should show
        return base

    def ai_compare(self):
        # TODO (Member 2): run the same work with AI off and on and return the numbers, e.g.
        # return ok({"metric": "avg waiting time", "off": 6.5, "on": 4.2})
        raise NotImplementedError("TODO Member 2")

    # ----- system calls -----
    def run_demo(self, name):
        # TODO (Member 2): implement "run_demo" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 2")

    def acquire(self, resource, pid):
        # TODO (Member 2): implement "acquire" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 2")

    def release(self, resource, pid):
        # TODO (Member 2): implement "release" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 2")

    def sync_status(self):
        # TODO (Member 2): implement "status" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 2")


class SharedResource:
    """Reusable lock wrapper (Member 2 owns it, Member 3 uses it for shared memory).

    TODO (Member 2): add deadlock bookkeeping / timeouts / AI risk check.

        res = SharedResource("shm")
        with res:
            ...critical section...
    """

    def __init__(self, name, timeout=None):
        self.name = name
        self.timeout = timeout
        self._lock = threading.Lock()
        self.owner = None

    def acquire(self, pid=None):
        got = self._lock.acquire(timeout=-1 if self.timeout is None else self.timeout)
        if got:
            self.owner = pid
        return got

    def release(self):
        self.owner = None
        self._lock.release()

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, *exc):
        self.release()
