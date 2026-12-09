"""Parent class of every tab (Member 7).

Each tab writes build() (make the widgets) and refresh() (load the data),
and talks to its service with self.call(...).
"""
import tkinter as tk
from tkinter import ttk

from ui.gui.widgets import BarChart


class BaseTab(ttk.Frame):
    title = "Tab"
    service = None          # name of the kernel service this tab uses
    ai_panel = True         # show the AI switch and the AI off/on chart on the right
    auto_refresh = False    # refresh every 2 seconds while the tab is open

    def __init__(self, notebook, app):
        super().__init__(notebook, padding=8)
        self.app = app
        self.kernel = app.kernel
        if self.ai_panel:
            self.make_ai_panel()      # packed first so it keeps its space on the right
        self.body = ttk.Frame(self)
        self.body.pack(side="left", fill="both", expand=True)
        self.build()

    def build(self):
        pass

    def refresh(self, auto=False):
        pass

    # ---------- helpers for the tabs ----------
    def call(self, call, on_ok=None, quiet=False, **args):
        """kernel.syscall(service, call, **args). quiet=True hides errors (used by auto refresh)."""
        return self.app.call(self.service, call, args, on_ok, quiet)

    def box(self, text, expand=False):
        """A titled frame inside the tab."""
        frame = ttk.LabelFrame(self.body, text=text, padding=6)
        frame.pack(fill="both", expand=expand, pady=3)
        return frame

    def two_columns(self):
        """Frame split in two equal halves (use grid column 0 and 1)."""
        frame = ttk.Frame(self.body)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1, uniform="half")
        frame.columnconfigure(1, weight=1, uniform="half")
        frame.rowconfigure(0, weight=1)
        return frame

    def button(self, parent, text, action):
        """A button whose errors (like a letter in a number box) go to the log bar."""
        def run():
            try:
                action()
            except ValueError as e:
                self.app.error(f"{self.title}: {e}")
        ttk.Button(parent, text=text, command=run).pack(side="left", padx=3)

    # ---------- AI panel ----------
    def make_ai_panel(self):
        panel = ttk.LabelFrame(self, text="AI module", padding=6)
        panel.pack(side="right", fill="y", padx=(8, 0))
        self.ai_on = tk.BooleanVar(value=False)
        ttk.Checkbutton(panel, text="AI on", variable=self.ai_on, command=self.toggle_ai).pack(anchor="w")
        ttk.Button(panel, text="Compare AI off vs on", command=self.compare_ai).pack(fill="x", pady=4)
        self.ai_chart = BarChart(panel, height=220)
        self.ai_chart.configure(width=250)
        self.ai_chart.pack(fill="both", expand=True)

    def toggle_ai(self):
        self.call("set_ai", on=self.ai_on.get())

    def compare_ai(self):
        # every service answers {"metric": "...", "off": number, "on": number}
        res = self.call("ai_compare", self.show_ai_compare)
        if not res["ok"]:
            self.ai_chart.message("No AI comparison yet:\n" + str(res["error"]))

    def show_ai_compare(self, data):
        self.ai_chart.draw(data["metric"], [""], [("AI off", [data["off"]], "#9AA5B1"),
                                                  ("AI on", [data["on"]], "#2E7D32")])
