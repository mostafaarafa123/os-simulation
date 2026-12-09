"""Tests for the CPU Scheduling + AI service (Member 1)."""
import unittest

from kernel import Kernel
from kernel.syscalls import SYSCALLS
from services.scheduler import Scheduler


class TestScheduler(unittest.TestCase):
    def setUp(self):
        self.kernel = Kernel()
        self.service = Scheduler(self.kernel)
        self.kernel.register(self.service)

    def test_every_registered_syscall_is_wired(self):
        self.assertEqual(set(self.service.calls), set(SYSCALLS["scheduler"]))

    def test_unknown_call_returns_error(self):
        res = self.kernel.syscall("scheduler", "no_such_call")
        self.assertFalse(res["ok"])

    # TODO (Member 1): add one test per system call / algorithm


if __name__ == "__main__":
    unittest.main()
