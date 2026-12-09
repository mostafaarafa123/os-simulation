"""Run the CPU Scheduling + AI service on its own, without the GUI (Member 1).

    python -m services.scheduler.demo        (from the project root)
"""
import os
import sys

# so the file also runs with VS Code's Run button, not only with python -m
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from kernel import Kernel, get_logger
from services.scheduler import Scheduler

log = get_logger("demo.scheduler")


def main():
    kernel = Kernel()
    kernel.register(Scheduler(kernel))
    kernel.boot()
    try:
        # TODO (Member 1): walk through every system call of your service, e.g.
        # log.info(kernel.syscall("scheduler", "create_process", ...))
        for call in ['create_process', 'run', 'kill', 'list_processes', 'compare']:
            log.info("%s -> %s", call, kernel.syscall("scheduler", call))
    finally:
        kernel.shutdown()


if __name__ == "__main__":
    main()
