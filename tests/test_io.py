"""Tests for the I/O Management service (Member 6)."""
import unittest

from kernel import Kernel
from kernel.syscalls import SYSCALLS
from services.io import IOManager


class TestIOManager(unittest.TestCase):
    def setUp(self):
        self.kernel = Kernel()
        self.service = IOManager(self.kernel)
        self.kernel.register(self.service)

    def test_every_registered_syscall_is_wired(self):
        self.assertEqual(set(self.service.calls), set(SYSCALLS["io"]))

    def test_unknown_call_returns_error(self):
        res = self.kernel.syscall("io", "no_such_call")
        self.assertFalse(res["ok"])

    # TODO (Member 6): add one test per system call / algorithm


if __name__ == "__main__":
    unittest.main()
