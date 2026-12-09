"""Member 3 - IPC.

TODO list (from the project plan):
  [ ] Message passing: a mailbox per process using multiprocessing.Queue (send, receive)
  [ ] Shared memory using multiprocessing.shared_memory, protected by Member 2's SharedResource lock
  [ ] Pipe between two processes using multiprocessing.Pipe
  [ ] A message log (from, to, method, content, time) that the GUI displays live
  [ ] Windows: child processes only under if __name__ == "__main__", pickleable messages only
  [ ] AI: classifier (ai/ipc_model.py) picks the fastest method per message

System calls are registered in kernel/syscalls.py under "ipc".
Rule: no print() here - use self.log (the shared logger).
"""
from kernel.service import Service, ok, fail
# from services.sync.sync import SharedResource  # Phase 2: protect shared memory with it


class IPCManager(Service):
    name = "ipc"

    def __init__(self, kernel):
        super().__init__(kernel)
        self.mailboxes = {}        # pid -> multiprocessing.Queue
        self.log_entries = []      # dicts: from, to, method, content, time
        self.calls = {
            "send": self.send,
            "receive": self.receive,
            "shm_write": self.shm_write,
            "shm_read": self.shm_read,
            "pipe_send": self.pipe_send,
            "message_log": self.message_log,
        }

    def status(self):
        """The dashboard shows this dict."""
        base = super().status()
        # TODO (Member 3): add what your GUI tab should show
        return base

    def ai_compare(self):
        # TODO (Member 3): run the same work with AI off and on and return the numbers, e.g.
        # return ok({"metric": "avg waiting time", "off": 6.5, "on": 4.2})
        raise NotImplementedError("TODO Member 3")

    # ----- system calls -----
    def send(self, sender, receiver, message):
        # TODO (Member 3): implement "send" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 3")

    def receive(self, pid):
        # TODO (Member 3): implement "receive" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 3")

    def shm_write(self, name, data):
        # TODO (Member 3): implement "shm_write" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 3")

    def shm_read(self, name):
        # TODO (Member 3): implement "shm_read" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 3")

    def pipe_send(self, message):
        # TODO (Member 3): implement "pipe_send" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 3")

    def message_log(self):
        # TODO (Member 3): implement "message_log" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 3")
