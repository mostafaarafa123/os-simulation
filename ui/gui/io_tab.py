"""I/O tab: request a device, see which devices are busy, request log."""
from ui.common import IO_DEVICES
from ui.gui.base_tab import BaseTab
from ui.gui.widgets import Table, add_choice, add_entry, number


class IOTab(BaseTab):
    title = "I/O"
    service = "io"
    auto_refresh = True     # the device threads change things, so refresh every 2 s

    def build(self):
        row = self.box("Request a device")
        self.pid = add_entry(row, "pid", 1)
        self.device = add_choice(row, "device", IO_DEVICES)
        self.duration = add_entry(row, "duration", 1.5)
        self.button(row, "Request", self.request)
        self.devices = Table(self.box("Devices"), height=4)
        self.devices.pack(fill="both", expand=True)
        self.log_table = Table(self.box("Request log", expand=True), height=10)
        self.log_table.pack(fill="both", expand=True)

    def refresh(self, auto=False):
        self.call("device_status", self.show_devices, quiet=auto)
        self.call("io_log", self.log_table.show, quiet=auto)

    def show_devices(self, devices):
        rows = [[name, "BUSY" if d["busy"] else "free", d.get("current") or "-", d.get("queue", [])]
                for name, d in devices.items()]
        self.devices.set_rows(["device", "state", "serving", "queue"], rows)

    def request(self):
        self.call("request_io", lambda d: self.refresh(), pid=number(self.pid, "pid"),
                  device=self.device.get(), duration=number(self.duration, "duration"))
