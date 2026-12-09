"""List of available system calls.

Write the names of the system calls you add here, so the GUI owner knows how
to call them:  kernel.syscall(<service>, <call>, **args)
"""

# Calls every service understands (handled by Service.handle).
COMMON_CALLS = {
    "set_ai": "on: bool -> turn the service's AI module on/off",
    "ai_compare": "-> {metric, off, on}: the same work with AI off and on (for the GUI chart)",
}

SYSCALLS = {
    # Member 1 - CPU Scheduling + AI
    "scheduler": {
        "create_process": "name, burst_time, priority=0, arrival_time=0, memory_needed=0 -> pid",
        "run": "algorithm ('FCFS'|'SJF'|'SRTF'|'RR'|'PRIORITY'|'SJF_AI'), quantum=2 -> gantt + stats",
        "kill": "pid",
        "list_processes": "-> list of PCB dicts",
        "compare": "-> comparison table of all algorithms on the same workload",
    },
    # Member 2 - Process Synchronization
    "sync": {
        "run_demo": "name ('race'|'race_locked'|'producer_consumer'|'readers_writers'|'deadlock'|'deadlock_prevented')",
        "acquire": "resource, pid",
        "release": "resource, pid",
        "status": "-> locks held / waited on",
    },
    # Member 3 - IPC
    "ipc": {
        "send": "sender, receiver, message",
        "receive": "pid -> message or None",
        "shm_write": "name, data",
        "shm_read": "name -> data",
        "pipe_send": "message -> echoed reply from the other process",
        "message_log": "-> list of {from, to, method, content, time}",
    },
    # Member 4 - Memory Management
    "memory": {
        "allocate": "pid, size, strategy=None ('first'|'best'|'worst')",
        "free": "pid",
        "memory_map": "-> list of (start, size, pid)",
        "stats": "-> used, free, external fragmentation",
    },
    # Member 5 - File Management
    "files": {
        "create": "path, content=''",
        "read": "path -> content",
        "write": "path, content, append=False",
        "rename": "path, new_name",
        "copy": "src, dst",
        "move": "src, dst",
        "delete": "path",
        "mkdir": "path",
        "ls": "path='.' -> entries",
        "info": "path -> size, created, modified",
    },
    # Member 6 - I/O Management
    "io": {
        "request_io": "pid, device ('printer'|'disk'|'keyboard'), duration",
        "device_status": "-> busy/free + queue per device",
        "io_log": "-> list of requests with wait time",
    },
}


def calls_for(service):
    return list(SYSCALLS.get(service, {})) + list(COMMON_CALLS)
