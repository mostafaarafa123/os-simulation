"""Synchronization tab: run the demos, acquire / release resources, lock table."""
import tkinter as tk

from ui.common import SYNC_DEMOS
from ui.gui.base_tab import BaseTab
from ui.gui.widgets import Table, add_choice, add_entry, number


class SyncTab(BaseTab):
    title = "Synchronization"
    service = "sync"
    auto_refresh = True

    def build(self):
        row = self.box("Demos")
        self.demo = add_choice(row, "demo", SYNC_DEMOS)
        self.button(row, "Run demo", self.run_demo)
        self.output = tk.Text(self.box("Demo output", expand=True), height=10, font=("Consolas", 10))
        self.output.pack(fill="both", expand=True)

        row = self.box("Shared resources")
        self.resource = add_entry(row, "resource", "printer_lock")
        self.pid = add_entry(row, "pid", 1)
        self.button(row, "Acquire", lambda: self.lock_call("acquire"))
        self.button(row, "Release", lambda: self.lock_call("release"))
        self.table = Table(self.box("Locks"), height=5)
        self.table.pack(fill="both", expand=True)

    def refresh(self, auto=False):
        self.call("status", self.show_locks, quiet=auto)

    def show_locks(self, data):
        # data = {"holders": {"A": 1}, "waiting": {"A": [2, 3]}}
        rows = [[res, pid, data["waiting"].get(res, [])] for res, pid in data["holders"].items()]
        self.table.set_rows(["resource", "holder", "waiting"], rows)

    def run_demo(self):
        self.output.insert("end", f"--- {self.demo.get()}\n")
        self.call("run_demo", self.show_demo, name=self.demo.get())

    def show_demo(self, data):
        for step in data["steps"]:
            self.output.insert("end", "  " + step + "\n")
        self.output.insert("end", f"result: {data['result']}\n")
        self.output.see("end")

    def lock_call(self, call):
        self.call(call, lambda d: self.refresh(), resource=self.resource.get(), pid=number(self.pid, "pid"))
