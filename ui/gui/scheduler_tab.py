"""CPU Scheduling tab: create processes, run an algorithm, Gantt chart, compare algorithms."""
import random
import tkinter as tk
from tkinter import ttk

from ui.common import ALGORITHMS, gantt_items
from ui.gui.base_tab import BaseTab
from ui.gui.widgets import BarChart, GanttChart, Table, add_choice, add_entry, number


class SchedulerTab(BaseTab):
    title = "CPU Scheduling"
    service = "scheduler"
    auto_refresh = True

    def build(self):
        row = self.box("New process")
        self.name = add_entry(row, "name", "P1")
        self.burst = add_entry(row, "burst", 5)
        self.priority = add_entry(row, "priority", 0)
        self.arrival = add_entry(row, "arrival", 0)
        self.memory = add_entry(row, "memory", 0)
        self.button(row, "Create", self.create)
        self.button(row, "+5 random", self.add_random)

        tables = self.two_columns()
        left = ttk.LabelFrame(tables, text="Processes", padding=6)
        left.grid(row=0, column=0, sticky="nsew")
        self.table = Table(left, height=5)
        self.table.pack(fill="both", expand=True)
        buttons = ttk.Frame(left)
        buttons.pack(fill="x")
        self.button(buttons, "Kill selected", self.kill_selected)
        right = ttk.LabelFrame(tables, text="Results", padding=6)
        right.grid(row=0, column=1, sticky="nsew")
        self.results = Table(right, height=5)
        self.results.pack(fill="both", expand=True)
        self.averages = tk.StringVar()
        ttk.Label(right, textvariable=self.averages).pack(anchor="w")

        row = self.box("Run")
        self.algorithm = add_choice(row, "algorithm", ALGORITHMS)
        self.quantum = add_entry(row, "quantum", 2)
        self.button(row, "Run", self.run)
        self.button(row, "Compare all algorithms", self.compare)

        charts = self.two_columns()
        self.gantt = GanttChart(charts, height=160)
        self.gantt.grid(row=0, column=0, sticky="nsew")
        self.compare_chart = BarChart(charts, height=160)
        self.compare_chart.grid(row=0, column=1, sticky="nsew")

    def refresh(self, auto=False):
        self.call("list_processes", self.show_processes, quiet=auto)

    def show_processes(self, procs):
        columns = ["pid", "name", "state", "arrival_time", "burst_time", "priority", "memory_needed"]
        self.table.set_rows(columns, [[p[c] for c in columns] for p in procs])

    def create(self):
        self.call("create_process", lambda d: self.refresh(), name=self.name.get(),
                  burst_time=number(self.burst, "burst"), priority=number(self.priority, "priority"),
                  arrival_time=number(self.arrival, "arrival"), memory_needed=number(self.memory, "memory"))
        self.name.set(f"P{len(self.kernel.processes) + 1}")

    def add_random(self):
        for i in range(5):
            self.call("create_process", lambda d: self.refresh(), name=f"job{i}",
                      burst_time=random.randint(1, 10), priority=random.randint(0, 5),
                      arrival_time=random.randint(0, 6), memory_needed=random.choice([50, 100, 200]))

    def kill_selected(self):
        row = self.table.selected_row()
        if not row:
            raise ValueError("select a process first")
        self.call("kill", lambda d: self.refresh(), pid=int(row[0]))

    def run(self):
        algo = self.algorithm.get()
        self.call("run", lambda data: self.show_run(algo, data), algorithm=algo,
                  quantum=number(self.quantum, "quantum"))

    def show_run(self, algo, data):
        self.gantt.draw(f"{algo} - Gantt chart", gantt_items(data))
        self.results.show(data["processes"])
        self.averages.set(f"avg waiting: {data['avg_waiting']}    avg turnaround: {data['avg_turnaround']}")
        self.refresh()

    def compare(self):
        self.call("compare", self.show_compare, quantum=number(self.quantum, "quantum"))

    def show_compare(self, table):
        # table = {"FCFS": {"avg_waiting": 8.75, "avg_turnaround": 15.25}, ...}
        algos = list(table)
        self.compare_chart.draw("Algorithm comparison", algos, [
            ("avg waiting", [table[a]["avg_waiting"] for a in algos], "#4C78A8"),
            ("avg turnaround", [table[a]["avg_turnaround"] for a in algos], "#F58518")])
        self.results.set_rows(["algorithm", "avg_waiting", "avg_turnaround"],
                              [[a, table[a]["avg_waiting"], table[a]["avg_turnaround"]] for a in algos])
