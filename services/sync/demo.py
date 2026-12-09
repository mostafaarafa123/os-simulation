"""Run the Process Synchronization service on its own, without the GUI (Member 2).

    python -m services.sync.demo        (from the project root)
"""
import os
import sys

# so the file also runs with VS Code's Run button, not only with python -m
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from kernel import Kernel, get_logger
from services.sync import SyncManager

log = get_logger("demo.sync")


def main():
    kernel = Kernel()
    kernel.register(SyncManager(kernel))
    kernel.boot()
    try:
        # TODO (Member 2): walk through every system call of your service, e.g.
        # log.info(kernel.syscall("sync", "run_demo", ...))
        for call in ['run_demo', 'acquire', 'release', 'status']:
            log.info("%s -> %s", call, kernel.syscall("sync", call))
    finally:
        kernel.shutdown()


if __name__ == "__main__":
    main()
