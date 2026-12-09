"""Tests for the shared kernel code (everyone depends on it - keep them green)."""
import unittest

from kernel import Kernel, Service, State, ok
from kernel.syscalls import SYSCALLS
from services import ALL_SERVICES, register_all


class Echo(Service):
    name = "echo"

    def __init__(self, kernel):
        super().__init__(kernel)
        self.calls = {"say": self.say, "boom": self.boom, "plain": lambda: 42}

    def say(self, text):
        return ok(text)

    def boom(self):
        raise RuntimeError("kaboom")


class TestKernel(unittest.TestCase):
    def setUp(self):
        self.k = Kernel()
        self.k.register(Echo(self.k))

    def test_dispatch(self):
        self.assertEqual(self.k.syscall("echo", "say", text="hi"), {"ok": True, "data": "hi"})

    def test_plain_return_is_wrapped(self):
        self.assertEqual(self.k.syscall("echo", "plain"), {"ok": True, "data": 42})

    def test_unknown_service(self):
        res = self.k.syscall("nope", "x")
        self.assertFalse(res["ok"])
        self.assertIn("unknown service", res["error"])

    def test_unknown_call(self):
        self.assertFalse(self.k.syscall("echo", "nope")["ok"])

    def test_errors_never_crash(self):
        self.assertEqual(self.k.syscall("echo", "boom"), {"ok": False, "error": "kaboom"})

    def test_bad_arguments(self):
        self.assertFalse(self.k.syscall("echo", "say")["ok"])

    def test_set_ai(self):
        self.assertTrue(self.k.syscall("echo", "set_ai", on=True)["data"]["ai_enabled"])

    def test_process_table(self):
        p = self.k.add_process("a", burst_time=5)
        self.assertEqual(p.state, State.NEW)
        self.k.set_state(p.pid, State.READY)
        self.assertEqual(self.k.get_process(p.pid).state, "READY")
        self.assertEqual(self.k.add_process("b").pid, p.pid + 1)
        self.assertEqual(len(self.k.list_processes()), 2)
        with self.assertRaises(ValueError):
            self.k.set_state(p.pid, "SLEEPING")


class TestWiring(unittest.TestCase):
    def test_all_services_register_and_boot(self):
        k = register_all(Kernel())
        self.assertEqual(set(k.services), set(SYSCALLS))
        k.boot()
        self.assertEqual(set(k.status()), set(SYSCALLS))
        k.shutdown()

    def test_stubs_answer_with_error_not_crash(self):
        k = register_all(Kernel())
        res = k.syscall("memory", "allocate", pid=1, size=100)
        self.assertFalse(res["ok"])
        self.assertIn("not implemented", res["error"])
        self.assertFalse(k.syscall("memory", "ai_compare")["ok"])

    def test_service_names_unique(self):
        names = [cls.name for cls in ALL_SERVICES]
        self.assertEqual(len(names), len(set(names)))


if __name__ == "__main__":
    unittest.main()
