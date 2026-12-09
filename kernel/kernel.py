"""The kernel: registers services and dispatches system calls.

The GUI and CLI only talk to the kernel, never to a service directly:

    kernel.syscall("memory", "allocate", pid=3, size=200)

Every error is caught, so the system never crashes.
"""
import threading

from kernel.logger import get_logger
from kernel.process import Process, State

log = get_logger("kernel")


class Kernel:
    def __init__(self):
        self.services = {}              # name -> service
        self.processes = {}             # pid -> Process (the shared process table)
        self.lock = threading.RLock()   # services use threads, so protect the process table
        self.next_pid = 1

    # ----- services -----
    def register(self, service):
        self.services[service.name] = service
        log.info("registered service %s", service.name)

    def boot(self):
        for service in self.services.values():
            service.start()
        log.info("kernel booted with %d services", len(self.services))

    def shutdown(self):
        for service in self.services.values():
            service.stop()
        log.info("kernel shut down")

    def syscall(self, service_name, call, **args):
        if service_name not in self.services:
            return {"ok": False, "error": f"unknown service {service_name}"}
        try:
            return self.services[service_name].handle(call, **args)
        except NotImplementedError as e:
            msg = f"{service_name}.{call} is not implemented yet ({e})"
            log.warning(msg)
            return {"ok": False, "error": msg}
        except TypeError as e:          # usually a wrong or missing argument
            log.error("%s.%s: %s", service_name, call, e)
            return {"ok": False, "error": f"bad arguments for {service_name}.{call}: {e}"}
        except Exception as e:
            log.error("%s.%s: %s", service_name, call, e)
            return {"ok": False, "error": str(e)}

    def status(self):
        """For the dashboard: the status() dict of every service."""
        return {name: service.status() for name, service in self.services.items()}

    # ----- shared process table (used by scheduler, memory, io, ...) -----
    def add_process(self, name, **fields):
        """Create a PCB in state NEW and put it in the process table."""
        with self.lock:
            p = Process(pid=self.next_pid, name=name, **fields)
            self.next_pid += 1
            self.processes[p.pid] = p
        log.info("created process %d (%s)", p.pid, name)
        return p

    def get_process(self, pid):
        if pid not in self.processes:
            raise KeyError(f"no process with pid {pid}")
        return self.processes[pid]

    def set_state(self, pid, state):
        """Change a process state, e.g. I/O moves it to WAITING and back to READY."""
        if state not in State.ALL:
            raise ValueError(f"invalid state {state}")
        with self.lock:
            p = self.get_process(pid)
            old = p.state
            p.state = state
        log.info("pid %d: %s -> %s", pid, old, state)
        return p

    def remove_process(self, pid):
        with self.lock:
            return self.processes.pop(pid, None)

    def list_processes(self):
        with self.lock:
            return [p.to_dict() for p in self.processes.values()]
