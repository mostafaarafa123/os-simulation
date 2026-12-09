"""Run the IPC service on its own, without the GUI (Member 3).

    python -m services.ipc.demo        (from the project root)
"""
import os
import sys

# so the file also runs with VS Code's Run button, not only with python -m
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from kernel import Kernel, get_logger
from services.ipc import IPCManager

log = get_logger("demo.ipc")


def main():
    kernel = Kernel()
    kernel.register(IPCManager(kernel))
    kernel.boot()
    try:
        # TODO (Member 3): walk through every system call of your service, e.g.
        # log.info(kernel.syscall("ipc", "send", ...))
        for call in ['send', 'receive', 'shm_write', 'shm_read', 'pipe_send', 'message_log']:
            log.info("%s -> %s", call, kernel.syscall("ipc", call))
    finally:
        kernel.shutdown()


if __name__ == "__main__":
    main()
