"""Member 5 - File Management.

TODO list (from the project plan):
  [ ] All operations confined to sim_disk/; reject paths that try to leave it (use self.resolve)
  [ ] Files: create, read, write, rename, copy, move, delete
  [ ] Folders: create, list, rename, move, delete
  [ ] Clear errors for missing files, existing names and invalid paths
  [ ] File info: size, created and modified time
  [ ] AI: predict the next file to be opened and preload it into a cache (ai/files_model.py)

System calls are registered in kernel/syscalls.py under "files".
Rule: no print() here - use self.log (the shared logger).
"""
from pathlib import Path
from kernel.service import Service, ok, fail

# Everything lives inside this folder, never the whole machine.
DEFAULT_ROOT = Path(__file__).resolve().parents[2] / "sim_disk"


class FileManager(Service):
    name = "files"

    def __init__(self, kernel, root=DEFAULT_ROOT):
        super().__init__(kernel)
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.calls = {
            "create": self.create,
            "read": self.read,
            "write": self.write,
            "rename": self.rename,
            "copy": self.copy,
            "move": self.move,
            "delete": self.delete,
            "mkdir": self.mkdir,
            "ls": self.ls,
            "info": self.info,
        }

    def status(self):
        """The dashboard shows this dict."""
        base = super().status()
        # TODO (Member 5): add what your GUI tab should show
        return base

    def ai_compare(self):
        # TODO (Member 5): run the same work with AI off and on and return the numbers, e.g.
        # return ok({"metric": "avg waiting time", "off": 6.5, "on": 4.2})
        raise NotImplementedError("TODO Member 5")

    # ----- shared helper: keep every path inside sim_disk/ -----
    def resolve(self, path):
        """Turn a user path into an absolute path inside sim_disk/, or raise."""
        p = (self.root / str(path).lstrip("/\\")).resolve()
        if p != self.root and self.root not in p.parents:
            raise PermissionError(f"path {path!r} leaves the simulated disk")
        return p

    # ----- system calls -----
    def create(self, path, content=""):
        # TODO (Member 5): implement "create" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def read(self, path):
        # TODO (Member 5): implement "read" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def write(self, path, content, append=False):
        # TODO (Member 5): implement "write" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def rename(self, path, new_name):
        # TODO (Member 5): implement "rename" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def copy(self, src, dst):
        # TODO (Member 5): implement "copy" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def move(self, src, dst):
        # TODO (Member 5): implement "move" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def delete(self, path):
        # TODO (Member 5): implement "delete" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def mkdir(self, path):
        # TODO (Member 5): implement "mkdir" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def ls(self, path="."):
        # TODO (Member 5): implement "ls" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")

    def info(self, path):
        # TODO (Member 5): implement "info" - return ok(data) or fail("reason")
        raise NotImplementedError("TODO Member 5")
