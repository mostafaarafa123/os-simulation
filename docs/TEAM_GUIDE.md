# Team Guide: what each member builds, and what to use

The kernel, the GUI and the CLI are already done (Member 7). This guide tells
Members 1 to 6 exactly what is left in their part, which existing code to use,
and how to check that it works in the real GUI and CLI.

Read **Part A** (everyone) once, then jump to **your own section** in Part B.

- [Part A: for everyone](#part-a-for-everyone)
  - [A1. Get started](#a1-get-started)
  - [A2. How the system works in 1 minute](#a2-how-the-system-works-in-1-minute)
  - [A3. Shared code you can use (do not change it)](#a3-shared-code-you-can-use-do-not-change-it)
  - [A4. Rules](#a4-rules)
  - [A5. The same 8 steps for every member](#a5-the-same-8-steps-for-every-member)
  - [A6. The AI bonus (same pattern for everyone)](#a6-the-ai-bonus-same-pattern-for-everyone)
- [Part B: one section per member](#part-b-one-section-per-member)
  - [Member 1: CPU Scheduling + AI](#member-1-cpu-scheduling--ai)
  - [Member 2: Process Synchronization](#member-2-process-synchronization)
  - [Member 3: IPC](#member-3-ipc)
  - [Member 4: Memory Management](#member-4-memory-management)
  - [Member 5: File Management](#member-5-file-management)
  - [Member 6: I/O Management](#member-6-io-management)
- [Part C: common mistakes and FAQ](#part-c-common-mistakes-and-faq)

---

# Part A: for everyone

## A1. Get started

```bash
git clone https://github.com/mostafaarafa123/os-simulation.git
cd os-simulation
pip install -r requirements.txt          # on Windows: py -m pip install -r requirements.txt
git checkout -b feature/memory           # your own branch: feature/scheduler, feature/sync, ...
```

Run everything **from the project root** (the folder that has `main.py`).
On Windows, write `py` instead of `python`.

```bash
python main.py                      # the real GUI (uses YOUR service)
python main.py --cli                # the real CLI
python -m services.memory.demo      # only your service, no GUI (change "memory" to yours)
python -m unittest tests.test_memory   # only your tests
python -m unittest discover tests   # all tests
python -m ui.demo                   # the GUI on FAKE services, to see what yours should look like
```

Tip: run `python -m ui.demo` first and click through your tab. That is exactly
what your tab must look like when your real service is done.

## A2. How the system works in 1 minute

```
 GUI / CLI  ──►  kernel.syscall("memory", "allocate", pid=1, size=200)
                       │
                       ▼
                 Kernel (kernel/kernel.py)  ── catches every error, never crashes
                       │
                       ▼
                 Service.handle()  (kernel/service.py)
                       │   looks up "allocate" in self.calls
                       ▼
                 MemoryManager.allocate(pid=1, size=200)   ◄── YOU write this
                       │
                       ▼
                 return ok({...})  or  fail("not enough memory")
```

- The GUI and the CLI **never** call your class directly. They only call
  `kernel.syscall(service, call, **args)`.
- Your class already has `self.calls = {"allocate": self.allocate, ...}`. The
  names there are the names in `kernel/syscalls.py`. **Do not rename them.**
- Every method returns `ok(data)` or `fail("message")`. The GUI shows the fail
  message in red; the CLI prints `ERROR: ...`.
- Right now every method raises `NotImplementedError("TODO Member N")`. The
  kernel turns that into `"... is not implemented yet"`. Your job is to replace
  every one of those `raise` lines with real code.

## A3. Shared code you can use (do not change it)

Everything below already exists and works. Import it, do not copy it.

| What | Where | How to use it |
|---|---|---|
| `ok(data)` / `fail(msg)` | `kernel/service.py` | `from kernel.service import Service, ok, fail` (already at the top of your file). `return ok({"pid": 3})`, `return fail("no such pid 9")` |
| `Service` base class | `kernel/service.py` | Your class already extends it. It gives you: |
| &nbsp;&nbsp;`self.kernel` | | the kernel, to reach the process table or another service |
| &nbsp;&nbsp;`self.log` | | the shared logger: `self.log.info("allocated %d KB to pid %d", size, pid)`. Shows in the GUI's log bar. **Never `print`.** |
| &nbsp;&nbsp;`self.ai_enabled` | | `True` / `False`. The AI switch in the GUI (and `ai memory on` in the CLI) sets it for you. Just read it: `if self.ai_enabled: ...` |
| &nbsp;&nbsp;`self.calls` | | already filled in your `__init__`. Leave it as it is. |
| &nbsp;&nbsp;`start()` / `stop()` | | called once when the system starts / closes. Start and stop your threads or child processes here (Members 3 and 6). |
| &nbsp;&nbsp;`status()` | | returns a dict that the **Dashboard** shows. Add 1 to 3 useful numbers. |
| &nbsp;&nbsp;`ai_compare()` | | you fill it in; the GUI draws the "AI off vs AI on" bar chart from it. |
| Process table | `kernel/kernel.py` | `p = self.kernel.add_process(name, burst_time=5, priority=1, arrival_time=0, memory_needed=100)` creates a PCB (state `NEW`) and gives it a pid: `p.pid` |
| | | `self.kernel.get_process(pid)` → the `Process` object (raises `KeyError` if there is no such pid) |
| | | `self.kernel.set_state(pid, State.WAITING)` → change a state (it logs the change for you) |
| | | `self.kernel.list_processes()` → list of dicts (for tables) |
| | | `self.kernel.remove_process(pid)` → remove it from the table |
| | | `with self.kernel.lock:` → use this if your threads touch the process table |
| `Process` (PCB) | `kernel/process.py` | fields: `pid, name, arrival_time, burst_time, priority, memory_needed, state, waiting_time, turnaround_time, history` |
| `State` | `kernel/process.py` | `from kernel.process import State` → `State.NEW, State.READY, State.RUNNING, State.WAITING, State.TERMINATED` |
| Call another service | `kernel/kernel.py` | `res = self.kernel.syscall("memory", "allocate", pid=p.pid, size=100)` then check `res["ok"]` |
| `SharedResource` | `services/sync/sync.py` | lock wrapper from Member 2, used by Member 3: `with SharedResource("shm"): ...` |
| `save_model` / `load_model` | `ai/common.py` | `save_model(model, "memory")` writes `ai/models/memory.joblib`; `load_model("memory")` returns it, or `None` if not trained yet |
| Your AI file | `ai/<service>_model.py` | already has `generate_dataset()`, `train()`, `predict()`, `compare()` stubs and `MODEL_NAME` |
| System call list | `kernel/syscalls.py` | the names and arguments of every call. If you **add** a new call, write it here too and tell Member 7. |
| Example answers | `ui/mock_services.py` | a fake version of every service. Copy the **shape** of the answers from there (do not edit this file). |
| Answer shapes | `ui/REQUIREMENTS_FROM_TEAM.md` | short table of what the GUI expects back from each call |

## A4. Rules

1. **Only edit your own files**: your folder in `services/`, your `ai/<service>_model.py`,
   your `tests/test_<service>.py`, and your `demo.py`. Need a change in `kernel/` or `ui/`?
   Ask the team / Member 7 first.
2. **Keep the call names and argument names** exactly as they are in `self.calls`
   and the method signature. The GUI and CLI send those exact names
   (for example `pid=`, `size=`, `strategy=`).
3. **Return the shapes** in your section below (same keys). Extra keys are fine.
4. **No `print`**. Use `self.log.info(...)`, `self.log.warning(...)`.
5. **Every call must return fast** (well under a second, a demo at most a few seconds).
   The GUI calls your service from its main window and refreshes most tabs every
   2 seconds, so a call that blocks (waits on a lock, `time.sleep(10)`, `queue.get()`
   with no timeout) **freezes the whole GUI**. Long work goes in a thread started in `start()`.
6. Bad input is not a crash: return `fail("clear message")`
   (for example `fail("no process with pid 9")`). The kernel also catches exceptions,
   but a clear message is nicer for the user.
7. Git: work on your branch, open a Pull Request into `main`, ask one teammate to review.
   `git pull origin main` every day. Never commit to `main` directly.
   Do not commit `ai/models/*.joblib` or `sim_disk/` (already in `.gitignore`).

## A5. The same 8 steps for every member

1. Open your service file (path in your section). Read the TODO list at the top.
2. Replace each `raise NotImplementedError("TODO Member N")` with real code that
   returns `ok(...)` / `fail(...)` in the shape from your section.
3. Fill in `status()` so the Dashboard shows something useful:
   ```python
   def status(self):
       base = super().status()          # keeps "service" and "ai_enabled"
       base["used_kb"] = ...            # add 1-3 numbers
       return base
   ```
4. Update your `demo.py`: replace the `for call in [...]` loop with real calls
   **with arguments**, one after the other, so it tells a story. Example:
   ```python
   log.info("%s", kernel.syscall("memory", "allocate", pid=1, size=200))
   log.info("%s", kernel.syscall("memory", "allocate", pid=2, size=300, strategy="best"))
   log.info("%s", kernel.syscall("memory", "free", pid=1))
   log.info("%s", kernel.syscall("memory", "stats"))
   ```
   Run it: `python -m services.memory.demo`.
5. Add tests in `tests/test_<service>.py` (one per call at least). Pattern:
   ```python
   def test_allocate_then_free(self):
       res = self.kernel.syscall("memory", "allocate", pid=1, size=200)
       self.assertTrue(res["ok"])
       res = self.kernel.syscall("memory", "free", pid=1)
       self.assertTrue(res["ok"])

   def test_too_big_is_rejected(self):
       res = self.kernel.syscall("memory", "allocate", pid=1, size=99999)
       self.assertFalse(res["ok"])
   ```
   Keep the two tests that are already there (`test_every_registered_syscall_is_wired`,
   `test_unknown_call_returns_error`). Run: `python -m unittest tests.test_memory`.
6. Check in the CLI: `python main.py --cli`, then the commands in your section.
   `help` lists all commands. `sys <service> <call> key=value ...` calls anything directly.
7. Check in the GUI: `python main.py`, open your tab, press every button, then look at
   the Dashboard tab. Compare with `python -m ui.demo` (the fake version).
8. Do the AI part (A6), then fill in `ai_compare()`, press **Compare AI off vs on** (AI module panel) in your tab.

## A6. The AI bonus (same pattern for everyone)

Your file `ai/<service>_model.py` already has 4 functions to fill in:

```python
from ai.common import load_model, save_model
MODEL_NAME = "memory"

def generate_dataset(n=1000):
    """Make training rows by running your own simulation many times with random input.
    Return X (list of feature lists) and y (list of answers)."""

def train():
    """X, y = generate_dataset(); fit a scikit-learn model; save_model(model, MODEL_NAME)."""

def predict(features):
    """Load the model once, then return model.predict([features])[0]."""

def compare():
    """Same workload with AI off and on -> {"metric": "...", "off": x, "on": y}."""
```

A small, working example of `train()` / `predict()` (change the model and features to yours):

```python
from sklearn.tree import DecisionTreeClassifier     # or LinearRegression, RandomForest...

_model = None

def train():
    X, y = generate_dataset()
    model = DecisionTreeClassifier(max_depth=5).fit(X, y)
    save_model(model, MODEL_NAME)
    return model

def predict(features):
    global _model
    if _model is None:
        _model = load_model(MODEL_NAME) or train()   # trains the first time if no file yet
    return _model.predict([features])[0]
```

Then:

- **In your service**, use it only when the switch is on:
  ```python
  from ai import memory_model          # at the top of your service file
  ...
  if self.ai_enabled:
      strategy = memory_model.predict([...features...])
  ```
- **`ai_compare()` in your service** runs the same workload twice (AI off, AI on)
  and returns numbers for the chart. It can just call your `compare()`:
  ```python
  def ai_compare(self):
      from ai import memory_model
      return ok(memory_model.compare())   # {"metric": "...", "off": 31, "on": 14}
  ```
  `metric` is the label under the chart. Use a fixed `random.seed(...)` so the numbers
  do not change every click.
- Train from the project root: `python -m ai.memory_model`.
- A full working example is Member 7's `ai/cli_model.py` (train, save, load once,
  predict, compare). Look at it if you are stuck.

---

# Part B: one section per member

Each section has: your files, what to build, the exact answer shapes, which shared code
to use, starter code, the AI part, and how to check it.

---

## Member 1: CPU Scheduling + AI

**Your files**
- `services/scheduler/scheduler.py` (class `Scheduler`)
- `services/scheduler/demo.py`, `tests/test_scheduler.py`
- `ai/burst_predictor.py` (AI bonus)

**What to build**
- [ ] `create_process`, `list_processes`, `kill`
- [ ] Algorithms: FCFS, SJF (non-preemptive), SRTF (= preemptive SJF), RR (with `quantum`), PRIORITY, and SJF_AI
- [ ] Waiting time and turnaround time per process + averages
- [ ] Gantt chart data + `compare` table of all algorithms on the same processes
- [ ] (Plan) processes run as threads; Phase 2: a process only gets READY after it gets memory
- [ ] `status()`, `ai_compare()`

**Calls and the exact answers the GUI/CLI expect**

| call (arguments) | return |
|---|---|
| `create_process(name, burst_time, priority=0, arrival_time=0, memory_needed=0)` | `ok({"pid": 3})` / `fail("burst_time must be > 0")` |
| `list_processes()` | `ok(self.kernel.list_processes())` |
| `kill(pid)` | `ok({"pid": 3, "state": "TERMINATED"})` / `fail("no process with pid 3")` |
| `run(algorithm="FCFS", quantum=2)` | `ok({"gantt": [{"pid": 1, "start": 0, "end": 2}, ...], "processes": [{"pid": 1, "name": "a", "waiting_time": 0, "turnaround_time": 5}, ...], "avg_waiting": 6.0, "avg_turnaround": 11.3})` |
| `compare(quantum=2)` | `ok({"FCFS": {"avg_waiting": 8.7, "avg_turnaround": 15.2}, "SJF": {...}, "SRTF": {...}, "RR": {...}, "PRIORITY": {...}, "SJF_AI": {...}})` |
| `ai_compare()` | `ok({"metric": "avg waiting time", "off": 6.5, "on": 4.2})` |

`algorithm` names must be exactly: `FCFS, SJF, SRTF, RR, PRIORITY, SJF_AI`
(the GUI drop-down list is in `ui/common.py` line 8; tell Member 7 if you change one).
For RR, the Gantt list has one entry per time slice (same pid can appear many times).

**Shared code you use**
- `self.kernel.add_process(...)`, `get_process(pid)`, `set_state(pid, State.X)`, `list_processes()`
- `State` from `kernel.process`
- Phase 2: `self.kernel.syscall("memory", "allocate", pid=..., size=...)` (Member 4) and `"free"` when a process ends
- `self.ready_queue` and `self.gantt` are already in your `__init__`

**Starter code**

```python
from kernel.process import State      # add at the top

def create_process(self, name, burst_time, priority=0, arrival_time=0, memory_needed=0):
    if burst_time <= 0:
        return fail("burst_time must be > 0")
    p = self.kernel.add_process(name, burst_time=burst_time, priority=priority,
                                arrival_time=arrival_time, memory_needed=memory_needed)
    # Phase 2 (later): ask Member 4's service for memory first
    # if memory_needed:
    #     res = self.kernel.syscall("memory", "allocate", pid=p.pid, size=memory_needed)
    #     if not res["ok"]:
    #         return ok({"pid": p.pid, "state": "NEW", "note": res["error"]})
    self.kernel.set_state(p.pid, State.READY)
    self.ready_queue.append(p)
    self.log.info("created %s (pid %d, burst %d)", name, p.pid, burst_time)
    return ok({"pid": p.pid})

def list_processes(self):
    return ok(self.kernel.list_processes())

def kill(self, pid):
    try:
        self.kernel.set_state(pid, State.TERMINATED)
    except KeyError:
        return fail(f"no process with pid {pid}")
    self.ready_queue = [p for p in self.ready_queue if p.pid != pid]
    return ok({"pid": pid, "state": State.TERMINATED})

def fcfs(self, procs):
    """procs = list of Process. Returns (gantt, rows) - one function like this per algorithm."""
    gantt, rows, now = [], [], 0
    for p in sorted(procs, key=lambda p: p.arrival_time):
        start = max(now, p.arrival_time)
        now = start + p.burst_time
        gantt.append({"pid": p.pid, "start": start, "end": now})
        rows.append({"pid": p.pid, "name": p.name,
                     "waiting_time": start - p.arrival_time,
                     "turnaround_time": now - p.arrival_time})
    return gantt, rows

def run(self, algorithm="FCFS", quantum=2):
    algos = {"FCFS": self.fcfs, "SJF": self.sjf, "SRTF": self.srtf,
             "RR": lambda ps: self.rr(ps, quantum), "PRIORITY": self.priority, "SJF_AI": self.sjf_ai}
    if algorithm not in algos:
        return fail(f"unknown algorithm {algorithm}")
    procs = [p for p in self.ready_queue if p.state != State.TERMINATED]
    if not procs:
        return fail("no processes to schedule, create some first")
    gantt, rows = algos[algorithm](procs)
    # save the times in the PCBs so 'ps' shows them
    for r in rows:
        pcb = self.kernel.get_process(r["pid"])
        pcb.waiting_time, pcb.turnaround_time = r["waiting_time"], r["turnaround_time"]
    avg_w = round(sum(r["waiting_time"] for r in rows) / len(rows), 2)
    avg_t = round(sum(r["turnaround_time"] for r in rows) / len(rows), 2)
    self.gantt = gantt
    return ok({"gantt": gantt, "processes": rows, "avg_waiting": avg_w, "avg_turnaround": avg_t})
```

Tips:
- `compare` runs every algorithm on the **same** list of processes. Make sure your
  algorithm functions do not change the `Process` objects (work on copies or local
  variables such as `remaining = {p.pid: p.burst_time for p in procs}`), otherwise the
  second algorithm sees changed data.
- Decide (and write in a comment) if `run` marks processes TERMINATED at the end. The fake
  one does. If you do, `compare` must not, so it can be clicked many times.
- Threads ("run processes as real threads"): keep the math in `run` simple and fast as
  above; if you add threads, use them to *show* execution (each thread logs "running pid 3"
  and sleeps a little) and start them from `run` without waiting for them.

**AI bonus: `ai/burst_predictor.py`**
- Idea: predict each process's burst time with a regression model; `SJF_AI` sorts by the
  **predicted** burst instead of the classic exponential average.
- Features: for example the process's last few bursts (`Process.history` is there for that),
  its priority, its memory_needed. Target: the next real burst.
- `generate_dataset()`: make random processes with a hidden pattern (e.g. bursts that grow
  slowly with noise), record `[last bursts...] -> next burst`.
- `compare()`: same workload, SJF with exponential averaging (AI off) vs SJF_AI (AI on);
  return `{"metric": "avg waiting time", "off": ..., "on": ...}`.

**How to check**
- CLI (`python main.py --cli`):
  ```
  new editor 5 2        # name burst [priority] [arrival] [memory]
  new browser 3 1 1
  new game 8 3 2
  ps
  run FCFS
  run RR 2
  compare
  kill 2
  ai scheduler on
  aicompare scheduler
  ```
- GUI: **CPU Scheduling** tab: add processes (Create, or "+5 random"), choose an algorithm, Run → you
  should see the Gantt chart and the table; "Compare all algorithms" → the bar chart. The process list
  refreshes every 2 seconds.

---

## Member 2: Process Synchronization

**Your files**
- `services/sync/sync.py` (class `SyncManager` **and** class `SharedResource`)
- `services/sync/demo.py`, `tests/test_sync.py`
- `ai/sync_model.py` (AI bonus)

**What to build**
- [ ] `run_demo(name)` for 6 demos: `race`, `race_locked`, `producer_consumer`, `readers_writers`, `deadlock`, `deadlock_prevented`
- [ ] `acquire` / `release` / `status` for named resources (A, B, printer...) per pid
- [ ] Finish `SharedResource` (Member 3 uses it for shared memory)
- [ ] `status()`, `ai_compare()`

**Calls and answers**

| call | return |
|---|---|
| `run_demo(name)` | `ok({"demo": "race", "steps": ["4 threads add 10000 each, no lock", "..."], "result": "expected 40000, got 31742"})` / `fail("unknown demo x")` |
| `acquire(resource, pid)` | `ok({"resource": "A", "acquired": True})`, or if someone else holds it: `ok({"resource": "A", "acquired": False, "holder": 1})` (put the pid in the waiting list, **do not block**) |
| `release(resource, pid)` | `ok({"resource": "A", "holder": 2})` (the next waiting pid gets it, or `None`) / `fail("pid 3 does not hold A")` |
| `status()` (method `sync_status`) | `ok({"holders": {"A": 1}, "waiting": {"A": [2, 3]}})` |
| `ai_compare()` | `ok({"metric": "deadlocks per 100 runs", "off": 23, "on": 3})` |

Note: the system call is called `"status"` but the method is `sync_status`, because
`status()` is already the Dashboard method from `Service`. Keep it like that.
Demo names must match `ui/common.py` line 9.

**Shared code you use**
- `threading.Thread`, `threading.Lock`, `threading.Semaphore`, `threading.Condition` (standard Python)
- `self.locks`, `self.holders` (already in `__init__`); add `self.waiting = {}`
- `self.log` to log each step, and collect the same lines into the `steps` list for the GUI

**Starter code**

```python
import time   # add at the top

def run_demo(self, name):
    demos = {"race": lambda: self.race(False), "race_locked": lambda: self.race(True),
             "producer_consumer": self.producer_consumer, "readers_writers": self.readers_writers,
             "deadlock": self.deadlock, "deadlock_prevented": self.deadlock_prevented}
    if name not in demos:
        return fail(f"unknown demo {name}")
    steps, result = demos[name]()
    return ok({"demo": name, "steps": steps, "result": result})

def race(self, use_lock):
    counter = [0]
    lock = threading.Lock()

    def worker():
        for _ in range(10000):
            if use_lock:
                with lock:
                    counter[0] += 1
            else:
                value = counter[0]     # read
                time.sleep(0)          # let another thread run -> makes the race visible
                counter[0] = value + 1 # write

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads: t.start()
    for t in threads: t.join()
    steps = [f"4 threads add 10000 each, {'with' if use_lock else 'no'} lock"]
    return steps, f"expected 40000, got {counter[0]}"

def acquire(self, resource, pid):
    holder = self.holders.get(resource)
    if holder is None:
        self.holders[resource] = pid
        return ok({"resource": resource, "acquired": True})
    if holder == pid:
        return fail(f"pid {pid} already holds {resource}")
    self.waiting.setdefault(resource, []).append(pid)
    return ok({"resource": resource, "acquired": False, "holder": holder})
```

Tips:
- Without `time.sleep(0)` the race almost never shows on new Python versions, so keep
  the read / sleep / write trick.
- **The `deadlock` demo must end.** Use `lock.acquire(timeout=2)`: if it returns `False`,
  log "DEADLOCK detected" and release what the thread holds. `deadlock_prevented` uses the
  same two locks but always in the same order (A then B).
- Keep demos short (a few seconds at most): small loops, `time.sleep(0.05)` not `sleep(1)`.
- `SharedResource`: add the bookkeeping the TODO says (who owns it, a timeout so it cannot
  hang forever, and later the AI risk check). Keep `with res:` working, Member 3 relies on it.

**AI bonus: `ai/sync_model.py`**
- Idea: a classifier predicts deadlock risk from the lock state (number of locks held,
  locks waited on, waiting threads...). When `self.ai_enabled` and the risk is high,
  `acquire` delays / refuses the request.
- `generate_dataset()`: run many small random lock scenarios, record the state features
  and whether it ended in deadlock (1) or not (0).
- `compare()`: run 100 random scenarios with AI off and on, count deadlocks:
  `{"metric": "deadlocks per 100 runs", "off": 23, "on": 3}`.

**How to check**
- CLI:
  ```
  demo race
  demo race_locked
  demo deadlock
  demo deadlock_prevented
  lock A 1
  lock A 2
  locks
  unlock A 1
  locks
  aicompare sync
  ```
- GUI: **Synchronization** tab: choose a demo and press Run → the steps and the result appear.
  The holders / waiting table refreshes every 2 seconds.

---

## Member 3: IPC

**Your files**
- `services/ipc/ipc.py` (class `IPCManager`)
- `services/ipc/demo.py`, `tests/test_ipc.py`
- `ai/ipc_model.py` (AI bonus)

**What to build**
- [ ] Message passing: one mailbox per pid with `multiprocessing.Queue` (`send`, `receive`)
- [ ] Shared memory with `multiprocessing.shared_memory`, protected by Member 2's `SharedResource`
- [ ] A pipe to a child process with `multiprocessing.Pipe` (`pipe_send`)
- [ ] A message log the GUI shows (from, to, method, content, time)
- [ ] `status()`, `ai_compare()`

**Calls and answers**

| call | return |
|---|---|
| `send(sender, receiver, message)` | `ok({"delivered": True})` |
| `receive(pid)` | `ok({"from": 1, "content": "hi"})`, or `ok(None)` when the mailbox is empty (**never wait**) |
| `shm_write(name, data)` | `ok({"name": "buf"})` |
| `shm_read(name)` | `ok("the stored text")` / `fail("no shared memory called buf")` |
| `pipe_send(message)` | `ok("child got: hello")` (the reply text from the child process) |
| `message_log()` | `ok([{"from": 1, "to": 2, "method": "queue", "content": "hi", "time": "19:05:01"}, ...])` |
| `ai_compare()` | `ok({"metric": "avg delivery time (ms)", "off": 12, "on": 7.5})` |

`method` in the log is one of `"queue"`, `"shm"`, `"pipe"`.

**Shared code you use**
- `self.mailboxes` and `self.log_entries` (already in `__init__`)
- `SharedResource` from Member 2: uncomment the import at the top of your file
  (`from services.sync.sync import SharedResource`)
- `start()` / `stop()` from `Service` to start and stop the pipe's child process and to clean up shared memory

**Starter code**

```python
import multiprocessing
import queue
import time
from multiprocessing import shared_memory
from services.sync.sync import SharedResource


def child_echo(conn):
    """Runs in the child process. Must be a TOP-LEVEL function (Windows needs that)."""
    while True:
        msg = conn.recv()
        if msg is None:
            break
        conn.send(f"child got: {msg}")


class IPCManager(Service):
    ...
    def add_log(self, sender, receiver, method, content):
        self.log_entries.append({"from": sender, "to": receiver, "method": method,
                                 "content": content, "time": time.strftime("%H:%M:%S")})

    def send(self, sender, receiver, message):
        box = self.mailboxes.setdefault(receiver, multiprocessing.Queue())
        box.put({"from": sender, "content": message})
        self.add_log(sender, receiver, "queue", message)
        return ok({"delivered": True})

    def receive(self, pid):
        box = self.mailboxes.get(pid)
        if box is None:
            return ok(None)
        try:
            return ok(box.get(timeout=0.1))   # short timeout: never freeze the GUI
        except queue.Empty:
            return ok(None)
```

Tips:
- **Shared memory**: keep a dict `name -> SharedMemory`. Write the text as bytes
  (`data.encode()`), and also store its length so `shm_read` knows how much to read.
  Wrap the write and the read in `with self.shm_lock:` where
  `self.shm_lock = SharedResource("shm")`. In `stop()`, call `.close()` and `.unlink()`
  on each block.
- **Pipe**: in `start()`: `self.parent_conn, child_conn = multiprocessing.Pipe()` and
  `self.child = multiprocessing.Process(target=child_echo, args=(child_conn,), daemon=True)`,
  then `self.child.start()`. In `pipe_send`: `send`, then `if self.parent_conn.poll(2): reply = self.parent_conn.recv()`.
  In `stop()`: send `None` and `join(1)`.
- **Windows**: child processes work only because `main.py` has `if __name__ == "__main__":`.
  Only send simple data (str, int, dict, list) between processes.
- `self.mailboxes` uses the pid you get; it does not need to exist in the process table,
  but you may check with `self.kernel.get_process(pid)` if you want.

**AI bonus: `ai/ipc_model.py`**
- Idea: a classifier picks the fastest method (queue, pipe, shared memory) from the
  message size and how often messages are sent. When `self.ai_enabled`, `send` uses the
  method the model picks and logs that method.
- `generate_dataset()`: really time the 3 methods for random sizes/frequencies, label each
  row with the fastest one.
- `compare()`: same messages, always queue (off) vs AI-chosen (on):
  `{"metric": "avg delivery time (ms)", "off": ..., "on": ...}`.

**How to check**
- CLI:
  ```
  send 1 2 hello
  send 1 2 "second message"
  recv 2
  recv 2
  recv 2            # nothing left -> shows that there are no messages
  shm write buf some text
  shm read buf
  pipe ping
  msgs
  aicompare ipc
  ```
- GUI: **IPC** tab: send, receive, shared memory write/read, pipe; the message log
  table refreshes every 2 seconds.

---

## Member 4: Memory Management

**Your files**
- `services/memory/memory.py` (class `MemoryManager`)
- `services/memory/demo.py`, `tests/test_memory.py`
- `ai/memory_model.py` (AI bonus)

**What to build**
- [ ] Memory as a list of blocks `(start, size, pid)`, total 1024 KB (`self.size`)
- [ ] `allocate` with First fit, Best fit, Worst fit (argument `strategy`, default `self.strategy`)
- [ ] `free` that merges neighbouring holes
- [ ] Clear rejection when no hole is big enough + external fragmentation in `stats`
- [ ] `memory_map` for the GUI's picture
- [ ] `status()`, `ai_compare()`

**Calls and answers**

| call | return |
|---|---|
| `allocate(pid, size, strategy=None)` | `ok({"pid": 1, "start": 0, "size": 200, "strategy": "best"})` / `fail("not enough memory for 900 KB")` / `fail("unknown strategy x")` |
| `free(pid)` | `ok({"pid": 1})` / `fail("pid 1 has no memory")` |
| `memory_map()` | `ok([(0, 200, 1), (200, 824, None)])` → **all** of memory in order, `None` = free hole |
| `stats()` | `ok({"total": 1024, "used": 500, "free": 524, "external_fragmentation": 19.1})` |
| `ai_compare()` | `ok({"metric": "external fragmentation (%)", "off": 31, "on": 14})` |

Strategy names must be exactly `first`, `best`, `worst` (`ui/common.py` line 11).
`strategy=None` means "use `self.strategy`" (or the AI's choice when `self.ai_enabled`).

**Shared code you use**
- `self.blocks`, `self.size`, `self.strategy` (already in `__init__`)
- Member 1 will call you: `kernel.syscall("memory", "allocate", pid=p.pid, size=p.memory_needed)`
  and `"free"` when a process ends, so keep the argument names `pid` and `size`.

**Starter code**

```python
def allocate(self, pid, size, strategy=None):
    if size <= 0:
        return fail("size must be > 0")
    strategy = strategy or self.strategy
    holes = [(i, b) for i, b in enumerate(self.blocks) if b[2] is None and b[1] >= size]
    if not holes:
        return fail(f"not enough memory for {size} KB")
    if strategy == "first":
        i, hole = holes[0]
    elif strategy == "best":
        i, hole = min(holes, key=lambda h: h[1][1])     # smallest hole that fits
    elif strategy == "worst":
        i, hole = max(holes, key=lambda h: h[1][1])     # biggest hole
    else:
        return fail(f"unknown strategy {strategy}")
    start, hole_size, _ = hole
    new = [(start, size, pid)]
    if hole_size > size:
        new.append((start + size, hole_size - size, None))   # what is left stays a hole
    self.blocks[i:i + 1] = new
    self.log.info("%s fit: pid %d got %d KB at %d", strategy, pid, size, start)
    return ok({"pid": pid, "start": start, "size": size, "strategy": strategy})

def memory_map(self):
    return ok(self.blocks)

def stats(self):
    used = sum(size for _, size, pid in self.blocks if pid is not None)
    free = self.size - used
    biggest_hole = max([size for _, size, pid in self.blocks if pid is None] or [0])
    frag = round(100 * (1 - biggest_hole / free), 1) if free else 0
    return ok({"total": self.size, "used": used, "free": free, "external_fragmentation": frag})
```

`free(pid)`: turn every block of that pid into a hole, then walk the list and join two
holes that are next to each other (see `FakeMemory.free` in `ui/mock_services.py` for
the idea). Return `fail` if the pid had no memory.

**AI bonus: `ai/memory_model.py`**
- Idea: a classifier picks first, best or worst fit from the recent request pattern
  (average size, how much the sizes vary, how much memory is free...).
- `generate_dataset()`: make many random request sequences, run all 3 strategies on each,
  label the row with the strategy that had the fewest rejections / least fragmentation.
- In `allocate`: `if strategy is None and self.ai_enabled: strategy = memory_model.predict(features)`.
- `compare()`: same request sequence with a fixed strategy (off) vs AI-chosen (on):
  `{"metric": "external fragmentation (%)", "off": ..., "on": ...}` (or rejected requests).

**How to check**
- CLI:
  ```
  alloc 1 200
  alloc 2 300 best
  alloc 3 100 worst
  mem               # the memory picture
  free 2
  mem
  memstats
  alloc 4 5000      # must say not enough memory
  ai memory on
  aicompare memory
  ```
- GUI: **Memory** tab: allocate / free with a strategy; the coloured memory bar and the
  stats refresh every 2 seconds.

---

## Member 5: File Management

**Your files**
- `services/files/files.py` (class `FileManager`)
- `services/files/demo.py`, `tests/test_files.py`
- `ai/files_model.py` (AI bonus)

**What to build**
- [ ] All files live in the `sim_disk/` folder (created for you); refuse any path that tries to leave it
- [ ] Files: `create`, `read`, `write` (overwrite or append), `rename`, `copy`, `move`, `delete`
- [ ] Folders: `mkdir`, `ls`, and `rename` / `move` / `delete` must work on folders too
- [ ] Clear errors: missing file, name already exists, invalid path
- [ ] `info`: size, created and modified time
- [ ] `status()`, `ai_compare()`

**Calls and answers**

Paths are relative to `sim_disk/` and use `/`, for example `docs/a.txt`. `"."` is the root.

| call | return |
|---|---|
| `create(path, content="")` | `ok({"path": "a.txt"})` / `fail("a.txt already exists")` |
| `read(path)` | `ok("file content as a string")` / `fail("no such file a.txt")` |
| `write(path, content, append=False)` | `ok({"path": "a.txt"})` |
| `rename(path, new_name)` | `ok({"path": "docs/b.txt"})` (`new_name` is only a name, not a path) |
| `copy(src, dst)` / `move(src, dst)` | `ok({"path": "docs/a.txt"})`; if `dst` is a folder, put it inside it |
| `delete(path)` | `ok({"deleted": "a.txt"})` (file or folder) |
| `mkdir(path)` | `ok({"path": "docs"})` |
| `ls(path=".")` | `ok([{"name": "docs", "type": "dir", "size": 0}, {"name": "a.txt", "type": "file", "size": 12}])` |
| `info(path)` | `ok({"path": "a.txt", "type": "file", "size": 12, "created": "2026-12-09 10:30", "modified": "2026-12-09 10:31"})` |
| `ai_compare()` | `ok({"metric": "cache hit rate (%)", "off": 0, "on": 62})` |

**Shared code you use**
- `self.resolve(path)` (already written for you): turns `"docs/a.txt"` into a real path
  **inside** `sim_disk/` and raises `PermissionError` for paths like `../../Windows`.
  **Use it on every path you receive.**
- `self.root` = the `sim_disk/` folder
- Standard Python: `pathlib.Path` (`exists()`, `is_dir()`, `read_text()`, `write_text()`,
  `mkdir()`, `iterdir()`, `stat()`, `rename()`) and `shutil` (`copy2`, `copytree`, `move`, `rmtree`)

**Starter code**

```python
import shutil
import time

def create(self, path, content=""):
    p = self.resolve(path)
    if p.exists():
        return fail(f"{path} already exists")
    if not p.parent.exists():
        return fail(f"folder {p.parent.relative_to(self.root)} does not exist")
    p.write_text(content, encoding="utf-8")
    self.log.info("created %s", path)
    return ok({"path": path})

def read(self, path):
    p = self.resolve(path)
    if not p.is_file():
        return fail(f"no such file {path}")
    return ok(p.read_text(encoding="utf-8"))

def ls(self, path="."):
    p = self.resolve(path)
    if not p.is_dir():
        return fail(f"no such folder {path}")
    entries = []
    for child in sorted(p.iterdir(), key=lambda c: (c.is_file(), c.name)):   # folders first
        entries.append({"name": child.name, "type": "dir" if child.is_dir() else "file",
                        "size": child.stat().st_size if child.is_file() else 0})
    return ok(entries)

def info(self, path):
    p = self.resolve(path)
    if not p.exists():
        return fail(f"no such file or folder {path}")
    st = p.stat()
    fmt = lambda t: time.strftime("%Y-%m-%d %H:%M", time.localtime(t))
    return ok({"path": path, "type": "dir" if p.is_dir() else "file", "size": st.st_size,
               "created": fmt(st.st_ctime), "modified": fmt(st.st_mtime)})
```

Tips:
- `PermissionError` from `self.resolve` is caught by the kernel and shown as an error,
  so a bad path never crashes anything. You can also catch it and `return fail(...)`.
- `delete` on a folder: `shutil.rmtree(p)`; on a file: `p.unlink()`.
- `copy` of a folder: `shutil.copytree`; of a file: `shutil.copy2`.
- Do not allow deleting the root itself (`path` = `"."`).
- In tests, use a temporary folder so tests do not touch the real `sim_disk/`:
  `FileManager(self.kernel, root=tempfile.mkdtemp())`.

**AI bonus: `ai/files_model.py`**
- Idea: predict the next file that will be opened and preload it into a small cache.
- Keep a list of the files that were `read` (the access history). Features: the last 1-2
  files opened. Target: the next file.
- When `self.ai_enabled`, after each `read` put the predicted next file in the cache
  (a dict `path -> content`); count a "hit" when a `read` finds the file already in the cache.
- `compare()`: same access sequence, plain LRU cache (off) vs AI preloading (on):
  `{"metric": "cache hit rate (%)", "off": ..., "on": ...}`.

**How to check**
- CLI:
  ```
  mkdir docs
  touch docs/a.txt hello world
  cat docs/a.txt
  append docs/a.txt  more text
  ls docs
  info docs/a.txt
  cp docs/a.txt b.txt
  rename b.txt c.txt
  mv c.txt docs
  rm docs/c.txt
  cat ../../secret.txt     # must be refused
  aicompare files
  ```
- GUI: **Files** tab: the folder contents (double-click to open), the Editor with Save,
  and the buttons for new file / new folder / rename / copy / move / delete.

---

## Member 6: I/O Management

**Your files**
- `services/io/io_manager.py` (class `IOManager`)
- `services/io/demo.py`, `tests/test_io.py`
- `ai/io_model.py` (AI bonus)

**What to build**
- [ ] 3 devices (`printer`, `disk`, `keyboard`), each with its own request queue (already in `__init__`)
- [ ] One worker thread per device that serves requests with a simulated delay (`time.sleep(duration)`), started in `start()`
- [ ] Each device is busy or free; know which pid it is serving and who waits
- [ ] The requesting process goes to `WAITING`, and back to `READY` when its I/O is done
- [ ] A request log with the wait time of each request
- [ ] `status()`, `ai_compare()`

**Calls and answers**

| call | return |
|---|---|
| `request_io(pid, device, duration=1.0)` | `ok({"pid": 1, "device": "printer", "queued": True})` **right away** (the thread does the work later) / `fail("unknown device x")` |
| `device_status()` | `ok({"printer": {"busy": True, "current": 1, "queue": [2, 3]}, "disk": {...}, "keyboard": {...}})` |
| `io_log()` | `ok([{"pid": 1, "device": "printer", "duration": 1.5, "wait_time": 0.4, "status": "done"}, ...])` |
| `ai_compare()` | `ok({"metric": "avg wait time (s)", "off": 3.1, "on": 1.9})` |

Device names must be exactly `printer`, `disk`, `keyboard` (`DEVICES` in your file and
`ui/common.py` line 12).

**Shared code you use**
- `self.devices[name] = {"queue": queue.Queue(), "busy": False, "thread": None}` and
  `self.log_entries` (already in `__init__`)
- `self.kernel.set_state(pid, State.WAITING)` / `State.READY` (from `kernel.process`)
- `start()` / `stop()` from `Service` for your threads

**Starter code**

```python
import threading
import time
from kernel.process import State

def start(self):
    self.running = True
    for name, dev in self.devices.items():
        dev["current"] = None
        dev["thread"] = threading.Thread(target=self.worker, args=(name,), daemon=True)
        dev["thread"].start()

def stop(self):
    self.running = False

def worker(self, name):
    dev = self.devices[name]
    while self.running:
        try:
            req = dev["queue"].get(timeout=0.5)    # timeout so the thread can stop
        except queue.Empty:
            continue
        dev["busy"], dev["current"] = True, req["pid"]
        req["wait_time"] = round(time.time() - req["asked_at"], 2)
        self.log.info("%s serving pid %d", name, req["pid"])
        time.sleep(req["duration"])                # the simulated I/O
        req["status"] = "done"
        self.set_state_safe(req["pid"], State.READY)
        dev["busy"], dev["current"] = False, None

def set_state_safe(self, pid, state):
    try:
        self.kernel.set_state(pid, state)
    except KeyError:
        pass    # the pid is not in the process table (e.g. typed by hand in the CLI)

def request_io(self, pid, device, duration=1.0):
    if device not in self.devices:
        return fail(f"unknown device {device}")
    req = {"pid": pid, "device": device, "duration": duration,
           "wait_time": None, "status": "waiting", "asked_at": time.time()}
    self.log_entries.append(req)
    self.set_state_safe(pid, State.WAITING)
    self.devices[device]["queue"].put(req)
    return ok({"pid": pid, "device": device, "queued": True})   # do NOT wait here
```

Tips:
- `device_status` needs the list of waiting pids. A `queue.Queue` cannot be read without
  taking items out, so keep a plain list next to it (add in `request_io`, remove in
  `worker`), or read `list(dev["queue"].queue)`.
- `io_log` should return copies without the `asked_at` key, for example
  `[{k: v for k, v in r.items() if k != "asked_at"} for r in self.log_entries]`.
- In tests, call `self.kernel.boot()` so the threads start, then `time.sleep(...)` a bit
  longer than the duration before checking that the status is `"done"`.
  Use small durations like `0.1`. Call `self.kernel.shutdown()` in `tearDown`.

**AI bonus: `ai/io_model.py`**
- Idea: a regression model predicts each request's service time; each device queue serves
  the **shortest predicted** request first (instead of first-come-first-served).
- Use a `queue.PriorityQueue` (or sort your list) when `self.ai_enabled`.
- `generate_dataset()`: random requests with features (device, pid's past durations, size...)
  and the real duration as target.
- `compare()`: same requests, FIFO (off) vs shortest-predicted-first (on):
  `{"metric": "avg wait time (s)", "off": ..., "on": ...}`. You can compute this with
  simulated time (no real sleeping) so it is instant.

**How to check**
- CLI:
  ```
  new job 5            # makes pid 1 (needs Member 1's create_process; otherwise any pid works)
  io 1 printer 3
  io 2 printer 1
  devices              # printer busy with 1, queue [2]
  ps                   # pid 1 is WAITING
  iolog
  devices              # (after 4 s) all free
  aicompare io
  ```
- GUI: **I/O** tab: request a device for a pid; the device table and the log refresh
  every 2 seconds, so you see busy → free and the wait times appear.

---

# Part C: common mistakes and FAQ

**"X is not implemented yet" in the GUI**
That call still has `raise NotImplementedError`. Replace it with real code.

**"bad arguments for memory.allocate"**
Your method's argument names do not match what the GUI/CLI send. Use the exact names in
the table of your section (and in `kernel/syscalls.py`).

**The GUI freezes**
One of your calls blocks: `queue.get()` without timeout, `lock.acquire()` without
timeout, `thread.join()` on a long thread, or a long `time.sleep`. Return right away and
let a thread do the waiting.

**The GUI table is empty or wrong**
Your `data` shape is different from the table in your section. Compare with the fake
service in `ui/mock_services.py` (same class names with `Fake` in front).

**`ModuleNotFoundError: No module named 'kernel'`**
You are not in the project root. `cd` to the folder that has `main.py`, then use
`python -m services.memory.demo` (with `-m`). The VS Code Run button also works for `demo.py` files.

**I need another system call**
Add the method, put it in `self.calls`, write it in `kernel/syscalls.py`, and tell
Member 7 so the GUI / CLI can use it. Until then you can test it from the CLI with
`sys <service> <call> key=value`.

**I need something from another member**
Call it through the kernel, never import their class:
`self.kernel.syscall("memory", "allocate", pid=1, size=100)`. If their part is not done
yet, the answer is `{"ok": False, ...}`; handle that case so your part still works alone.
The only direct import allowed is `SharedResource` (Member 3 from Member 2).

**Where do I see my logs?**
In the CLI they are printed in the console; in the GUI they are in the log bar at the
bottom. Run with `--debug` for more detail.

**Before opening your Pull Request**
- [ ] No `NotImplementedError` left in your files (search `TODO Member N`)
- [ ] `python -m unittest discover tests` is green (all tests, not only yours)
- [ ] Your `demo.py` runs and shows every call
- [ ] Your tab works in `python main.py`, and the Dashboard shows your `status()`
- [ ] **Compare AI off vs on** draws the chart in your tab
- [ ] No `print`, no files outside your folder changed
- [ ] Write one paragraph about what you built in the README ("Who built what")
