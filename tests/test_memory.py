"""Tests for the Memory Management service (Member 4)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kernel import Kernel
from kernel.syscalls import SYSCALLS
from services.memory import MemoryManager


class TestMemoryManager(unittest.TestCase):
    def setUp(self):
        self.kernel = Kernel()
        self.service = MemoryManager(self.kernel)
        self.kernel.register(self.service)

    def test_every_registered_syscall_is_wired(self):
        self.assertEqual(set(self.service.calls), set(SYSCALLS["memory"]))

    def test_unknown_call_returns_error(self):
        res = self.kernel.syscall("memory", "no_such_call")
        self.assertFalse(res["ok"])

    # TODO (Member 4): add one test per system call / algorithm


if __name__ == "__main__":
    unittest.main()
