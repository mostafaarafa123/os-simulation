"""Run the File Management service on its own, without the GUI (Member 5).

    python -m services.files.demo        (from the project root)
"""
import os
import sys

# so the file also runs with VS Code's Run button, not only with python -m
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from kernel import Kernel, get_logger
from services.files import FileManager

log = get_logger("demo.files")


def main():
    kernel = Kernel()
    kernel.register(FileManager(kernel))
    kernel.boot()
    try:
        # TODO (Member 5): walk through every system call of your service, e.g.
        # log.info(kernel.syscall("files", "create", ...))
        for call in ['create', 'read', 'write', 'rename', 'copy', 'move', 'delete', 'mkdir', 'ls', 'info']:
            log.info("%s -> %s", call, kernel.syscall("files", call))
    finally:
        kernel.shutdown()


if __name__ == "__main__":
    main()
