"""Run the I/O Management service on its own, without the GUI (Member 6).

    python -m services.io.demo        (from the project root)
"""
import os
import sys

# so the file also runs with VS Code's Run button, not only with python -m
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from kernel import Kernel, get_logger
from services.io import IOManager

log = get_logger("demo.io")


def main():
    kernel = Kernel()
    kernel.register(IOManager(kernel))
    kernel.boot()
    try:
        # TODO (Member 6): walk through every system call of your service, e.g.
        # log.info(kernel.syscall("io", "request_io", ...))
        for call in ['request_io', 'device_status', 'io_log']:
            log.info("%s -> %s", call, kernel.syscall("io", call))
    finally:
        kernel.shutdown()


if __name__ == "__main__":
    main()
