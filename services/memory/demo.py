"""Run the Memory Management service on its own, without the GUI (Member 4).

    python -m services.memory.demo        (from the project root)
"""
import os
import sys

# so the file also runs with VS Code's Run button, not only with python -m
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from kernel import Kernel, get_logger
from services.memory import MemoryManager

log = get_logger("demo.memory")


def main():
    kernel = Kernel()
    kernel.register(MemoryManager(kernel))
    kernel.boot()
    try:
        # TODO (Member 4): walk through every system call of your service, e.g.
        # log.info(kernel.syscall("memory", "allocate", ...))
        for call in ['allocate', 'free', 'memory_map', 'stats']:
            log.info("%s -> %s", call, kernel.syscall("memory", call))
    finally:
        kernel.shutdown()


if __name__ == "__main__":
    main()
