"""Tests for the File Management service (Member 5)."""
import unittest

from kernel import Kernel
from kernel.syscalls import SYSCALLS
from services.files import FileManager


class TestFileManager(unittest.TestCase):
    def setUp(self):
        self.kernel = Kernel()
        self.service = FileManager(self.kernel)
        self.kernel.register(self.service)

    def test_every_registered_syscall_is_wired(self):
        self.assertEqual(set(self.service.calls), set(SYSCALLS["files"]))

    def test_unknown_call_returns_error(self):
        res = self.kernel.syscall("files", "no_such_call")
        self.assertFalse(res["ok"])

    # TODO (Member 5): add one test per system call / algorithm


if __name__ == "__main__":
    unittest.main()
