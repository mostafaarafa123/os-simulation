"""All services. main.py registers everything in ALL_SERVICES with the kernel.

Each member owns exactly one folder here; nobody edits someone else's files.
"""
from services.scheduler import Scheduler      # Member 1
from services.sync import SyncManager         # Member 2
from services.ipc import IPCManager           # Member 3
from services.memory import MemoryManager     # Member 4
from services.files import FileManager        # Member 5
from services.io import IOManager             # Member 6

# Registration order = order of the GUI tabs.
ALL_SERVICES = [Scheduler, SyncManager, IPCManager, MemoryManager, FileManager, IOManager]


def register_all(kernel):
    """Create one instance of every service and register it with the kernel."""
    for cls in ALL_SERVICES:
        kernel.register(cls(kernel))
    return kernel
