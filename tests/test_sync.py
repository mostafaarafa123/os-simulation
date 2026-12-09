"""Tests for the Process Synchronization service (Member 2)."""
import unittest

from kernel import Kernel
from kernel.syscalls import SYSCALLS
from services.sync import SyncManager


class TestSyncManager(unittest.TestCase):
    def setUp(self):
        self.kernel = Kernel()
        self.service = SyncManager(self.kernel)
        self.kernel.register(self.service)

    def test_every_registered_syscall_is_wired(self):
        self.assertEqual(set(self.service.calls), set(SYSCALLS["sync"]))

    def test_unknown_call_returns_error(self):
        res = self.kernel.syscall("sync", "no_such_call")
        self.assertFalse(res["ok"])

    # TODO (Member 2): add one test per system call / algorithm


if __name__ == "__main__":
    unittest.main()
