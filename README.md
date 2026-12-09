# OS Simulation

A small kernel in the middle connects everything. Each service lives in its own
folder and each member owns exactly one folder, so nobody edits someone else's files.

**Team members 1-6: start with [docs/TEAM_GUIDE.md](docs/TEAM_GUIDE.md)**. It says exactly
what you build, which shared code to use, and how to check it in the GUI and CLI.

## Run

```bash
pip install -r requirements.txt
python main.py            # GUI
python main.py --cli      # CLI console
python -m services.memory.demo     # run one service on its own (same for every service)
python -m unittest discover tests  # all tests
```

Run every command from this folder (the project root).

## Structure

```
os-simulation/
├── main.py                 # entry point: starts the kernel and the GUI
├── kernel/                 # SHARED - tell the team before changing anything here
│   ├── kernel.py           # registers services, dispatches system calls, process table
│   ├── process.py          # shared PCB class (Process) + State constants
│   ├── service.py          # Service base class + ok()/fail() response helpers
│   ├── syscalls.py         # list of available system calls
│   └── logger.py           # shared logging (+ log_queue for the GUI)
├── services/
│   ├── __init__.py         # ALL_SERVICES + register_all(kernel)
│   ├── scheduler/          # Member 1: CPU Scheduling
│   ├── sync/               # Member 2: Process Synchronization (+ SharedResource)
│   ├── ipc/                # Member 3: IPC
│   ├── memory/             # Member 4: Memory Management
│   ├── files/              # Member 5: File Management (everything inside sim_disk/)
│   └── io/                 # Member 6: I/O Management
├── ui/                     # Member 7: CLI + GUI
│   ├── cli.py              # the CLI (plain English works too, thanks to ai/cli_model.py)
│   ├── gui/                # the GUI: one tab per service + a dashboard
│   ├── mock_services.py    # fake services so the UI can be shown before the real ones are done
│   └── demo.py             # python -m ui.demo [--cli]  -> the UI on the fake services
├── ai/
│   ├── common.py           # shared save_model / load_model (joblib, ai/models/)
│   ├── burst_predictor.py  # the bonus (Member 1); <service>_model.py for the others
│   ├── cli_model.py        # Member 7: plain English -> CLI command (+ train_cli_model.ipynb, data/)
│   └── models/             # trained models (not committed)
├── tests/                  # one test file per service + test_kernel.py
├── requirements.txt
└── README.md
```

Every service folder has: `<service>.py` (the Service class), `demo.py`
(runs it on its own without the GUI) and `__init__.py`.

## How the pieces talk

```python
kernel.syscall("memory", "allocate", pid=3, size=200)
# -> {"ok": True, "data": ...}   or   {"ok": False, "error": "..."}
```

* The GUI and CLI only call `kernel.syscall(...)`, never a service directly.
* A service fills `self.calls = {"allocate": self.allocate, ...}`; the base
  `Service.handle` dispatches to it. Methods return `ok(data)` / `fail(msg)`
  (plain return values are wrapped in `ok` automatically).
* The kernel catches every exception, so the system never crashes. A stub that
  still raises `NotImplementedError` answers `"... is not implemented yet"`.
* Every service also understands `set_ai` (`on=True/False`) for the AI switch, and
  `ai_compare` (you write it) for the AI off/on chart.
* Shared process table: `kernel.add_process()`, `get_process()`,
  `set_state(pid, State.WAITING)`, `list_processes()`.
* No `print` inside services: use `self.log` (shared logger). The GUI shows it.
* Add any new system call name to `kernel/syscalls.py`.
* Dev shortcut in the CLI: `sys memory allocate pid=1 size=200`, `status`.

## Git workflow

Branch per service (`feature/memory`, `feature/scheduler`, ...), PR into
`main` reviewed by another member, `git pull` from main every day, never commit
to main directly.

## Who built what

| Member | Part | Folder |
|---|---|---|
| 1 | CPU Scheduling + AI | services/scheduler, ai/burst_predictor.py |
| 2 | Process Synchronization | services/sync, ai/sync_model.py |
| 3 | IPC | services/ipc, ai/ipc_model.py |
| 4 | Memory Management | services/memory, ai/memory_model.py |
| 5 | File Management | services/files, ai/files_model.py |
| 6 | I/O Management | services/io, ai/io_model.py |
| 7 | CLI + GUI | ui/, ai/cli_model.py |

TODO: one paragraph per member explaining what they built.
