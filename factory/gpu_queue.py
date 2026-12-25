"""One line to the graphics card for every episode that is being made at the same time.

The card has 8 GB: two voices at once swap into RAM and are ten times slower, and loading a model for every episode costs more than
saying its lines. So whoever needs the card puts a ticket into `.cache/gpu_queue` and waits; one server process (started by the first
ticket, `serve`) keeps the models, takes all the tickets that wait and does them together. It leaves after `VC_GPU_IDLE_MIN` minutes
(10) without work, so a game gets the memory back. Another program that needs the whole card takes `card()` for that time.

Only the standard library: this file runs in the factory's environment and in the voice engines' own ones.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import traceback
import uuid
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def folder() -> Path:
    d = Path(os.environ.get("VC_GPU_QUEUE") or ROOT / ".cache" / "gpu_queue")
    d.mkdir(parents=True, exist_ok=True)
    return d


class Lock:
    """A lock between processes on one file. The system lets it go when the process dies, so a crash never leaves it closed."""

    def __init__(self, name: str):
        self.path, self.f = folder() / f"{name}.lock", None

    def take(self) -> bool:
        f = open(self.path, "a+b")
        try:
            f.seek(0)
            if sys.platform == "win32":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            f.close()
            return False
        self.f = f
        return True

    def free(self) -> None:
        if self.f:
            if sys.platform == "win32":
                import msvcrt
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
            self.f.close()
            self.f = None

    def busy(self) -> bool:
        if self.take():
            self.free()
            return False
        return True


@contextmanager
def card(poll: float = 0.5):
    """The whole graphics card for one program."""
    k = Lock("card")
    while not k.take():
        time.sleep(poll)
    try:
        yield
    finally:
        k.free()


def _put(path: Path, data: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def submit(job: Path | str) -> Path:
    """A ticket for one job file. The name keeps the order of coming."""
    t = folder() / f"{time.time_ns():020d}-{uuid.uuid4().hex[:6]}.ticket"
    _put(t, {"job": str(Path(job).resolve())})
    return t


def _start(command: list[str]) -> None:
    flags = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if sys.platform == "win32" else {"start_new_session": True}
    with open(folder() / "server.log", "ab") as log:
        subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log, stderr=log, cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, **flags)


def results(tickets: list[Path], command: list[str], poll: float = 0.3, grace: float = 60.0, starts: int = 3):
    """(ticket, {ok, log}) of every ticket as soon as it is ready. Starts the server when there is none; a server that died is started again."""
    left, begun, last = list(tickets), 0, 0.0
    server = Lock("server")
    while left:
        for t in list(left):
            out = t.with_suffix(".result")
            if out.exists():
                res = json.loads(out.read_text(encoding="utf-8"))
                out.unlink(missing_ok=True)
                left.remove(t)
                yield t, res
        if left and not server.busy() and time.monotonic() - last > (grace if begun else 0):
            if begun >= starts:
                for t in left:
                    t.unlink(missing_ok=True)
                    yield t, {"ok": False, "log": f"the voice server does not stay up: see {folder() / 'server.log'}"}
                return
            _start(command)
            begun, last = begun + 1, time.monotonic()
        if left:
            time.sleep(poll)


def _bad(e: BaseException) -> dict:
    return {"ok": False, "log": f"{type(e).__name__}: {e}"}


def _alone(work, job: str) -> dict:
    try:
        return {"ok": True, "log": work([job])[0]}
    except (Exception, SystemExit) as e:                                        # noqa: BLE001
        return _bad(e)


def serve(work, park, many: int = 4, idle_min: float | None = None, watch: list[Path] = (), poll: float = 0.3) -> None:
    """The server's loop. work([job paths]) -> [log of every job]; park() takes everything off the card. A group that fails is done one by
    one, so one broken episode does not stop its neighbours. Ends when one of the `watch` files changes: the next ticket starts new code."""
    me, whole = Lock("server"), Lock("card")
    if not me.take():
        return
    idle_min = float(os.environ.get("VC_GPU_IDLE_MIN") or 10) if idle_min is None else idle_min
    stamp = lambda: [p.stat().st_mtime_ns for p in watch]                       # noqa: E731
    born, quiet = stamp(), time.monotonic()
    try:
        while time.monotonic() - quiet < idle_min * 60:
            if stamp() != born:
                break
            wait = sorted(folder().glob("*.ticket"))[:many]
            if not wait:
                if whole.f:
                    park()
                    whole.free()
                time.sleep(poll)
                continue
            if not whole.f and not whole.take():
                time.sleep(poll)
                quiet = time.monotonic()
                continue
            jobs = [json.loads(t.read_text(encoding="utf-8"))["job"] for t in wait]
            try:
                done = [{"ok": True, "log": x} for x in work(jobs)]
            except (Exception, SystemExit) as e:                                # noqa: BLE001 - reported to whoever asked
                traceback.print_exc()
                done = [_alone(work, j) for j in jobs] if len(jobs) > 1 else [_bad(e)]
            for t, res in zip(wait, done):
                _put(t.with_suffix(".result"), res)
                t.unlink(missing_ok=True)
            quiet = time.monotonic()
    finally:
        if whole.f:
            park()
            whole.free()
        me.free()
