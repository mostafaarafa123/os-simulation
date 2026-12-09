"""Member 4 - Memory Management.

TODO list (from the project plan):
  [ ] Memory as a list of blocks (start, size, pid), total size configurable (e.g. 1024 KB)
  [ ] Allocation strategies: First fit, Best fit, Worst fit (selectable)
  [ ] free that merges adjacent holes
  [ ] Clear rejection when no hole is big enough, and report external fragmentation
  [ ] Memory map picture: used vs free blocks, coloured by pid
  [ ] AI: classifier (ai/memory_model.py) picks the fit strategy from the request pattern

System calls are registered in kernel/syscalls.py under "memory".
Rule: no print() here - use self.log (the shared logger).
"""
from kernel.service import Service, ok, fail


class MemoryManager(Service):
    name = "memory"

    def __init__(self, kernel, size=1024):
        super().__init__(kernel)
        self.size = size
        self.strategy = "first"     # first | best | worst
        self.blocks = [(0, size, None)]   # (start, size, pid); pid None = hole
        self.calls = {
            "allocate": self.allocate,
            "free": self.free,
            "memory_map": self.memory_map,
            "stats": self.stats,
        }

    def status(self):
        """The dashboard shows this dict."""
        base = super().status()
        # TODO (Member 4): add what your GUI tab should show
        return base

    def ai_compare(self):
        # TODO (Member 4): run the same work with AI off and on and return the numbers, e.g.
        # return ok({"metric": "avg waiting time", "off": 6.5, "on": 4.2})
        raise NotImplementedError("TODO Member 4")

    # ----- system calls -----
    def allocate(self, pid, size, strategy=None):
        # TODO (Member 4): implement "allocate" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 4")

    def free(self, pid):
        # TODO (Member 4): implement "free" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 4")

    def memory_map(self):
        # TODO (Member 4): implement "memory_map" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 4")

    def stats(self):
        # TODO (Member 4): implement "stats" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 4")
