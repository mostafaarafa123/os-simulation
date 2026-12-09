"""Member 1 - CPU Scheduling + AI.

TODO list (from the project plan):
  [ ] Scheduler(Service) with a ready queue of Process objects
  [ ] FCFS, SJF (non-preemptive and preemptive), Round Robin (configurable quantum), Priority
  [ ] Calculate waiting time and turnaround time per process, plus the averages
  [ ] Gantt chart and a comparison table of all algorithms on the same workload
  [ ] Run processes as real threads so several are active at once
  [ ] Phase 2: a process only enters the ready queue after it gets memory (kernel.syscall('memory','allocate',...))
  [ ] AI: add "SJF + AI" using ai/burst_predictor.py

System calls are registered in kernel/syscalls.py under "scheduler".
Rule: no print() here - use self.log (the shared logger).
"""
from kernel.service import Service, ok, fail

# Use kernel.add_process() / kernel.get_process() / kernel.set_state() for the shared process table.


class Scheduler(Service):
    name = "scheduler"

    def __init__(self, kernel):
        super().__init__(kernel)
        self.ready_queue = []       # Process objects in READY state
        self.gantt = []             # (pid, start, end)
        self.calls = {
            "create_process": self.create_process,
            "run": self.run,
            "kill": self.kill,
            "list_processes": self.list_processes,
            "compare": self.compare,
        }

    def status(self):
        """The dashboard shows this dict."""
        base = super().status()
        # TODO (Member 1): add what your GUI tab should show
        return base

    def ai_compare(self):
        # TODO (Member 1): run the same work with AI off and on and return the numbers, e.g.
        # return ok({"metric": "avg waiting time", "off": 6.5, "on": 4.2})
        raise NotImplementedError("TODO Member 1")

    # ----- system calls -----
    def create_process(self, name, burst_time, priority=0, arrival_time=0, memory_needed=0):
        # TODO (Member 1): implement "create_process" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 1")

    def run(self, algorithm="FCFS", quantum=2):
        # TODO (Member 1): implement "run" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 1")

    def kill(self, pid):
        # TODO (Member 1): implement "kill" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 1")

    def list_processes(self):
        # TODO (Member 1): implement "list_processes" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 1")

    def compare(self, quantum=2):
        # TODO (Member 1): implement "compare" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 1")
