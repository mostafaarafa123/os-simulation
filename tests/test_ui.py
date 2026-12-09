"""Tests for the CLI, the GUI and the CLI AI (Member 7).

Most tests use the fake services (ui/mock_services.py). One test runs every
command on the real services: unfinished ones must give an error, never a crash.
The GUI tests are skipped if tkinter or a screen is not available.
"""
import io
import unittest

from kernel import Kernel
from services import register_all
from ui.cli import OSShell, gantt_text, memory_text
from ui.common import parse_args, text_table, to_table
from ui.mock_services import build_fake_kernel


def make_shell(kernel, ai=False):
    output = io.StringIO()
    return OSShell(kernel, ai=ai, stdout=output), output


def run(shell, output, *lines):
    """Run some commands and return what they printed."""
    start = len(output.getvalue())
    for line in lines:
        shell.onecmd(line)
    return output.getvalue()[start:]


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.kernel = build_fake_kernel()
        self.shell, self.output = make_shell(self.kernel)

    def test_parse_args(self):
        self.assertEqual(parse_args(["pid=3", "size=2.5", "on=true", "name=x"]),
                         {"pid": 3, "size": 2.5, "on": True, "name": "x"})

    def test_sys_command_goes_through_kernel(self):
        shell, output = make_shell(register_all(Kernel()))
        text = run(shell, output, "sys memory set_ai on=true", "sys nope x")
        self.assertIn("OK:", text)
        self.assertIn("unknown service", text)

    def test_processes(self):
        text = run(self.shell, self.output, "new editor 5 2", "new game 3", "ps")
        self.assertIn("editor", text)
        self.assertIn("game", text)
        text = run(self.shell, self.output, "run RR 2")
        self.assertIn("RR gantt chart", text)
        self.assertIn("avg_waiting", text)
        self.assertIn("FCFS", run(self.shell, self.output, "compare"))
        self.assertIn("killed process 2", run(self.shell, self.output, "kill 2"))

    def test_memory(self):
        text = run(self.shell, self.output, "alloc 1 200", "alloc 2 100 best", "mem", "free 1", "memstats")
        self.assertIn("allocated 200 KB to pid 1", text)
        self.assertIn("freed memory of pid 1", text)
        self.assertIn("used", text)
        self.assertIn("ERROR", run(self.shell, self.output, "alloc 1 99999"))

    def test_files(self):
        text = run(self.shell, self.output, "mkdir work", "touch work/a.txt hello world", "ls work",
                   "cat work/a.txt", "append work/a.txt !", "cat work/a.txt", "rename work/a.txt b.txt",
                   "cp work/b.txt c.txt", "mv c.txt docs", "info work/b.txt", "rm work/b.txt", "ls work")
        self.assertIn("hello world!", text)
        self.assertIn("renamed", text)
        self.assertIn("(empty folder)", text)
        self.assertIn("ERROR", run(self.shell, self.output, "cat nope.txt"))

    def test_ipc(self):
        text = run(self.shell, self.output, 'send 1 2 "hi there"', "recv 2", "recv 2", "msgs",
                   "shm write seg 42", "shm read seg", "pipe ping")
        self.assertIn("from 1: hi there", text)
        self.assertIn("(no messages)", text)
        self.assertIn("child got: ping", text)

    def test_io_and_sync(self):
        text = run(self.shell, self.output, "io 1 printer 2", "devices", "iolog", "demo deadlock",
                   "lock A 1", "lock A 2", "locks", "unlock A 1")
        self.assertIn("printer", text)
        self.assertIn("DEADLOCK", text)
        self.assertIn("holders", text)

    def test_ai_switches(self):
        text = run(self.shell, self.output, "ai memory on", "aicompare memory")
        self.assertIn("memory AI on", text)
        self.assertTrue(self.kernel.services["memory"].ai_enabled)
        self.assertIn("AI off = 31", text)

    def test_bad_input_never_crashes(self):
        text = run(self.shell, self.output, "kill", "kill abc", "run NOPE", 'send 1 2 "unclosed',
                   "help", "help alloc", "status", "ai memory maybe")
        self.assertIn("usage: kill <pid>", text)
        self.assertIn("unknown algorithm", text)

    def test_did_you_mean(self):
        self.assertIn("Did you mean: alloc", run(self.shell, self.output, "aloc 1 2"))

    def test_real_services_never_crash(self):
        shell, output = make_shell(register_all(Kernel()))
        for line in ["ps", "new a 3", "run", "compare", "kill 1", "mem", "memstats", "alloc 1 10", "free 1",
                     "ls", "cat a", "mkdir d", "touch f", "send 1 2 hi", "recv 2", "msgs", "shm read s",
                     "pipe x", "io 1 disk", "devices", "iolog", "demo race", "lock r 1", "locks", "status"]:
            shell.onecmd(line)
        self.assertIn("not implemented", output.getvalue())


class TestHelpers(unittest.TestCase):
    def test_tables(self):
        columns, rows = to_table([{"a": 1}, {"a": 2, "b": 3}])
        self.assertEqual(columns, ["a", "b"])
        self.assertIn("a", text_table(columns, rows))

    def test_gantt_and_memory_text(self):
        self.assertIn("| P1 | P2 |", gantt_text([(1, 0, 3), (2, 3, 5)]))
        self.assertIn("free", memory_text([(0, 100, 1), (100, 50, None)]))


class TestCLIModel(unittest.TestCase):
    def test_plain_english(self):
        from ai.cli_model import guess
        for text, command in [("show me all the processes", "ps"), ("kil 3", "kill 3"),
                              ("allocate 300 kb for process 2", "alloc 2 300"),
                              ("create a folder docs", "mkdir docs"), ("move notes.txt to docs", "mv notes.txt docs")]:
            self.assertEqual(guess(text)[0], command)

    def test_ai_is_better_than_no_ai(self):
        from ai.cli_model import compare
        result = compare()
        self.assertGreater(result["on"], result["off"])

    def test_test_rows_are_not_in_training(self):
        from ai.cli_model import load_data
        rows = load_data()
        train = {r["text"] for r in rows if r["split"] == "train"}
        test = {r["text"] for r in rows if r["split"] == "test"}
        self.assertFalse(train & test)

    def test_shell_uses_ai(self):
        shell, output = make_shell(build_fake_kernel(), ai=True)
        self.assertIn("AI: understood as `mem`", run(shell, output, "show me the memory map"))


def screen_available():
    try:
        import tkinter
        tkinter.Tk().destroy()
        return True
    except Exception:
        return False


@unittest.skipUnless(screen_available(), "no tkinter / screen")
class TestGUI(unittest.TestCase):
    def setUp(self):
        from ui.gui.app import OSApp
        self.kernel = build_fake_kernel()
        self.app = OSApp(self.kernel)
        self.addCleanup(self.app.close)

    def test_tabs(self):
        titles = [self.app.notebook.tab(t, "text") for t in self.app.notebook.tabs()]
        self.assertEqual(titles, ["Dashboard", "CPU Scheduling", "Synchronization", "IPC", "Memory",
                                  "Files", "I/O"])

    def test_buttons(self):
        tabs = self.app.tabs
        tabs["scheduler"].create()
        tabs["scheduler"].add_random()
        self.assertEqual(len(self.kernel.processes), 6)
        tabs["scheduler"].run()
        self.assertGreater(tabs["scheduler"].results.count(), 0)
        tabs["memory"].allocate()
        self.assertEqual(tabs["memory"].table.count(), 2)
        tabs["files"].new_file("x.txt", "hello")
        self.assertEqual(tabs["files"].editor.get("1.0", "end-1c"), "hello")
        tabs["ipc"].send()
        self.assertEqual(tabs["ipc"].table.count(), 1)
        tabs["io"].request()
        self.assertEqual(tabs["io"].log_table.count(), 1)
        tabs["sync"].lock_call("acquire")
        self.assertEqual(tabs["sync"].table.count(), 1)
        tabs["sync"].ai_on.set(True)
        tabs["sync"].toggle_ai()
        self.assertTrue(self.kernel.services["sync"].ai_enabled)
        tabs["dashboard"].refresh()
        self.assertEqual(tabs["dashboard"].services.count(), 6)


@unittest.skipUnless(screen_available(), "no tkinter / screen")
class TestGUIRealServices(unittest.TestCase):
    def test_errors_go_to_log_bar(self):
        from ui.gui.app import OSApp
        app = OSApp(register_all(Kernel()))
        self.addCleanup(app.close)
        app.tabs["memory"].allocate()
        self.assertIn("not implemented", app.last_error.get())


if __name__ == "__main__":
    unittest.main()
