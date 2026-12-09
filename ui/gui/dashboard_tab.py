"""Dashboard: status of every service + the shared process table."""
from kernel.process import State
from ui.gui.base_tab import BaseTab
from ui.gui.widgets import BarChart, Table


class DashboardTab(BaseTab):
    title = "Dashboard"
    ai_panel = False
    auto_refresh = True

    def build(self):
        self.services = Table(self.box("Services"), height=7)
        self.services.pack(fill="both", expand=True)
        self.processes = Table(self.box("Process table", expand=True), height=8)
        self.processes.pack(fill="both", expand=True)
        self.chart = BarChart(self.box("Processes per state"), height=180)
        self.chart.pack(fill="both", expand=True)

    def refresh(self, auto=False):
        # one row per service, one column per key of its status() dict
        status = self.kernel.status()
        columns = ["service"]
        for st in status.values():
            columns += [k for k in st if k not in columns and k != "service"]
        self.services.set_rows(columns, [[name] + [st.get(c, "") for c in columns[1:]]
                                         for name, st in status.items()])
        procs = self.kernel.list_processes()
        self.processes.show(procs)
        counts = [sum(1 for p in procs if p["state"] == s) for s in State.ALL]
        self.chart.draw("", list(State.ALL), [("processes", counts, "#4C78A8")])
