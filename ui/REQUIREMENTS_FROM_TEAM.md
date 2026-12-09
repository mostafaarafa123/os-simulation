# What the GUI / CLI needs from each member

The GUI and CLI are done. Right now they run on fake services (`ui/mock_services.py`,
start with `python -m ui.demo`). To work with your real service, your system calls
must use these names and return these shapes. If unsure, copy the shape from
`ui/mock_services.py`.

For a full step-by-step guide per member (with starter code), see `docs/TEAM_GUIDE.md`.

## Rules for everyone
- Return `ok(data)` or `fail("message for the user")`. The GUI shows the fail message in red.
- No `print`, use `self.log`. A call should finish in a few seconds.
- Fill in the `ai_compare` method that is already in your service file. The GUI draws the AI off/on chart from it:
  ```python
  def ai_compare(self):
      return ok({"metric": "avg waiting time", "off": 6.5, "on": 4.2})
  ```

## Member 1: scheduler
| call | answer `data` |
|---|---|
| `create_process(name, burst_time, priority, arrival_time, memory_needed)` | `{"pid": 3}` (use `kernel.add_process`) |
| `list_processes()` | `kernel.list_processes()` |
| `kill(pid)` | anything; `fail` if there is no such pid |
| `run(algorithm, quantum)` | `{"gantt": [{"pid": 1, "start": 0, "end": 2}, ...], "processes": [{"pid", "name", "waiting_time", "turnaround_time"}, ...], "avg_waiting": 6.0, "avg_turnaround": 11.3}` |
| `compare(quantum)` | `{"FCFS": {"avg_waiting": 8.7, "avg_turnaround": 15.2}, "SJF": {...}, "RR": {...}, "SJF_AI": {...}}` |

Algorithms: only `FCFS`, `SJF` (non-preemptive), `RR` (with `quantum`), plus `SJF_AI` (AI bonus). Use these exact names.

## Member 2: sync
| call | answer `data` |
|---|---|
| `run_demo(name)` | `{"steps": ["line 1", "line 2"], "result": "expected 40000, got 31742"}` (the deadlock demo must end) |
| `acquire(resource, pid)` | `{"resource": "A", "acquired": True}` |
| `release(resource, pid)` | anything; `fail` if pid does not hold it |
| `status()` | `{"holders": {"A": 1}, "waiting": {"A": [2, 3]}}` |

## Member 3: ipc
| call | answer `data` |
|---|---|
| `send(sender, receiver, message)` | anything |
| `receive(pid)` | `{"from": 1, "content": "hi"}`, or `None` if there are no messages |
| `shm_write(name, data)` / `shm_read(name)` | anything / the stored data |
| `pipe_send(message)` | the reply text |
| `message_log()` | `[{"from": 1, "to": 2, "method": "queue", "content": "hi", "time": "19:05:01"}, ...]` |

## Member 4: memory
| call | answer `data` |
|---|---|
| `allocate(pid, size, strategy)` | anything; `fail("not enough memory")` |
| `free(pid)` | anything |
| `memory_map()` | `[(start, size, pid), ...]` for all of memory, `pid=None` for free holes |
| `stats()` | `{"total": 1024, "used": 500, "free": 524, "external_fragmentation": 19.1}` |

## Member 5: files
Paths are relative to `sim_disk/` and use `/`, for example `docs/a.txt`. `"."` is the root.
| call | answer `data` |
|---|---|
| `ls(path)` | `[{"name": "docs", "type": "dir", "size": 0}, {"name": "a.txt", "type": "file", "size": 12}]` |
| `read(path)` | the file content (string) |
| `create`, `write`, `mkdir`, `rename(path, new_name)`, `copy(src, dst)`, `move(src, dst)`, `delete` | anything |
| `info(path)` | a dict, for example `{"size": 12, "created": "...", "modified": "..."}` |

## Member 6: io
| call | answer `data` |
|---|---|
| `request_io(pid, device, duration)` | anything (put it in the queue and return right away) |
| `device_status()` | `{"printer": {"busy": True, "current": 1, "queue": [2, 3]}, "disk": {...}, "keyboard": {...}}` |
| `io_log()` | `[{"pid": 1, "device": "printer", "duration": 1.5, "wait_time": 0.4}, ...]` |

## Where the fake / placeholder parts are
Search the project for `TODO Member` to find all of them.

| who | what is fake now | where | what you do |
|---|---|---|---|
| Member 1 | fake scheduler (made-up numbers, always FCFS) | `ui/mock_services.py` line 21 | write the real one in `services/scheduler/scheduler.py` |
| Member 1 | algorithm names in the drop-down | `ui/common.py` line 8 | tell Member 7 if you rename one |
| Member 2 | fake sync demos (made-up texts) | `ui/mock_services.py` line 75 | real one in `services/sync/sync.py` |
| Member 2 | demo names in the drop-down | `ui/common.py` line 9 | tell Member 7 if you rename one |
| Member 3 | fake IPC | `ui/mock_services.py` line 121 | real one in `services/ipc/ipc.py` |
| Member 4 | fake memory (always first fit) | `ui/mock_services.py` line 163 | real one in `services/memory/memory.py` |
| Member 4 | strategy names | `ui/common.py` line 11 | tell Member 7 if you rename one |
| Member 5 | fake files (kept in a dict, not on disk) | `ui/mock_services.py` line 211 | real one in `services/files/files.py` (uses `sim_disk/`) |
| Member 6 | fake I/O | `ui/mock_services.py` line 301 | real one in `services/io/io_manager.py` |
| Member 6 | device names | `ui/common.py` line 12 | tell Member 7 if you rename one |
| Members 1-6 | AI off/on numbers are made up | every `ai_compare` in `ui/mock_services.py` | fill in `ai_compare` in your own service file |

You do not edit `ui/mock_services.py`. `python main.py` always uses your real
service; the fake file is only for `python -m ui.demo` and `tests/test_ui.py`.

## Check your part
```
python main.py --cli
os> sys memory allocate pid=1 size=200
os> mem
```
