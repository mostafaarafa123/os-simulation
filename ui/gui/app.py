"""Member 7 - the GUI main window.

    python main.py        (real services)
    python -m ui.demo     (fake data)

One tab per service plus a Dashboard. Every button calls kernel.syscall(...).
The log bar at the bottom shows the messages of the shared logger.
"""
import time
import tkinter as tk
from tkinter import ttk

from kernel.logger import drain
from ui.gui.dashboard_tab import DashboardTab
from ui.gui.files_tab import FilesTab
from ui.gui.io_tab import IOTab
from ui.gui.ipc_tab import IPCTab
from ui.gui.memory_tab import MemoryTab
from ui.gui.scheduler_tab import SchedulerTab
from ui.gui.sync_tab import SyncTab

TABS = {"scheduler": SchedulerTab, "sync": SyncTab, "ipc": IPCTab, "memory": MemoryTab,
        "files": FilesTab, "io": IOTab}
LOG_COLORS = {"INFO": "black", "WARNING": "#B45309", "ERROR": "#B91C1C"}


class OSApp:
    def __init__(self, kernel):
        self.kernel = kernel
        self.root = tk.Tk()
        self.root.title("OS Simulation")
        width = min(1250, int(self.root.winfo_screenwidth() * 0.9))
        height = min(800, int(self.root.winfo_screenheight() * 0.85))
        self.root.geometry(f"{width}x{height}")
        ttk.Style(self.root).theme_use("clam")

        top = ttk.Frame(self.root, padding=(10, 6))
        top.pack(fill="x")
        ttk.Label(top, text="OS Simulation", font=("Segoe UI", 15, "bold")).pack(side="left")
        self.status = tk.StringVar()
        ttk.Label(top, textvariable=self.status).pack(side="left", padx=16)
        ttk.Button(top, text="Refresh", command=self.refresh_current).pack(side="right")

        # log bar (packed before the tabs so it always stays visible)
        logs = ttk.LabelFrame(self.root, text="Logs and errors", padding=4)
        logs.pack(side="bottom", fill="x", padx=8, pady=8)
        self.last_error = tk.StringVar()
        ttk.Label(logs, textvariable=self.last_error, foreground="#B91C1C").pack(anchor="w")
        self.log = tk.Text(logs, height=4, font=("Consolas", 9), state="disabled")
        self.log.pack(fill="x")
        for level, color in LOG_COLORS.items():
            self.log.tag_configure(level, foreground=color)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=8)
        self.tabs = {}
        self.add_tab("dashboard", DashboardTab)
        for name in kernel.services:
            if name in TABS:
                self.add_tab(name, TABS[name])
        self.notebook.bind("<<NotebookTabChanged>>", lambda e: self.refresh_current())

        self.last_refresh = time.time()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.after_id = self.root.after(200, self.update_loop)

    def add_tab(self, key, tab_class):
        tab = tab_class(self.notebook, self)
        self.notebook.add(tab, text=tab.title)
        self.tabs[key] = tab

    def call(self, service, call, args, on_ok=None, quiet=False):
        """Do one system call. If it worked, on_ok(data) is called, otherwise the error goes to the log bar."""
        res = self.kernel.syscall(service, call, **args)
        if res["ok"]:
            if on_ok:
                on_ok(res["data"])
        elif not quiet:
            self.error(f"{service}.{call}: {res['error']}")
        return res

    def update_loop(self):
        """Runs every 200 ms: show new log lines, refresh the open tab every 2 seconds."""
        for level, name, text in drain():
            if level in LOG_COLORS:
                self.write_log(level, text)
        if time.time() - self.last_refresh > 2:
            self.last_refresh = time.time()
            tab = self.current_tab()
            if tab.auto_refresh:
                tab.refresh(auto=True)
        self.status.set(f"{len(self.kernel.services)} services, {len(self.kernel.processes)} processes")
        self.after_id = self.root.after(200, self.update_loop)

    def write_log(self, level, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n", level)
        self.log.configure(state="disabled")
        self.log.see("end")

    def error(self, text):
        self.last_error.set(text)
        self.write_log("ERROR", time.strftime("%H:%M:%S") + " " + text)

    def current_tab(self):
        return self.root.nametowidget(self.notebook.select())

    def refresh_current(self):
        self.current_tab().refresh()

    def close(self):
        self.root.after_cancel(self.after_id)
        self.root.destroy()


def run_gui(kernel):
    OSApp(kernel).root.mainloop()
