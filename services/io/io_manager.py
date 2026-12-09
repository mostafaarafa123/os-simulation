"""Member 6 - I/O Management.

TODO list (from the project plan):
  [ ] At least 3 devices (printer, disk, keyboard), each with its own request queue
  [ ] One worker thread per device that serves requests with a simulated delay (start them in start())
  [ ] Track each device as busy or free, and the requests waiting for it
  [ ] Move the requesting process to WAITING, then back to READY when done (kernel.set_state)
  [ ] Request log with wait time per request
  [ ] AI: predict each request's service time and serve the shortest first (ai/io_model.py)

System calls are registered in kernel/syscalls.py under "io".
Rule: no print() here - use self.log (the shared logger).
"""
import queue
from kernel.service import Service, ok, fail

DEVICES = ("printer", "disk", "keyboard")


class IOManager(Service):
    name = "io"

    def __init__(self, kernel):
        super().__init__(kernel)
        self.devices = {name: {"queue": queue.Queue(), "busy": False, "thread": None}
                        for name in DEVICES}
        self.log_entries = []
        self.calls = {
            "request_io": self.request_io,
            "device_status": self.device_status,
            "io_log": self.io_log,
        }

    def status(self):
        """The dashboard shows this dict."""
        base = super().status()
        # TODO (Member 6): add what your GUI tab should show
        return base

    def ai_compare(self):
        # TODO (Member 6): run the same work with AI off and on and return the numbers, e.g.
        # return ok({"metric": "avg waiting time", "off": 6.5, "on": 4.2})
        raise NotImplementedError("TODO Member 6")

    # ----- system calls -----
    def request_io(self, pid, device, duration=1.0):
        # TODO (Member 6): implement "request_io" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 6")

    def device_status(self):
        # TODO (Member 6): implement "device_status" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 6")

    def io_log(self):
        # TODO (Member 6): implement "io_log" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 6")
