"""Tests for the IPC service (Member 3)."""
import unittest

from kernel import Kernel
from kernel.syscalls import SYSCALLS
from services.ipc import IPCManager


class TestIPCManager(unittest.TestCase):
    def setUp(self):
        self.kernel = Kernel()
        self.service = IPCManager(self.kernel)
        self.kernel.register(self.service)

    def test_every_registered_syscall_is_wired(self):
        self.assertEqual(set(self.service.calls), set(SYSCALLS["ipc"]))

    def test_unknown_call_returns_error(self):
        res = self.kernel.syscall("ipc", "no_such_call")
        self.assertFalse(res["ok"])

    # TODO (Member 3): add one test per system call / algorithm


if __name__ == "__main__":
    unittest.main()
