"""Animated screen scenes: HTML templates rendered frame by frame in headless Chromium.

A template (library/scenes/<name>.html) defines `window.renderAt(t)`: a pure function that sets
the whole page for time t (seconds). The renderer calls it for every frame and screenshots the
page, so motion is exactly as smooth as the math and identical on every run — there is no
real-time playback that a slow machine could stutter through.

Every template gets `PARAMS` (from the storyboard), `DURATION` and the shared helpers in
library/scenes/_base.js / _base.css injected before its own code.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from dotenv import load_dotenv

from .common import LIBRARY, ROOT, ffmpeg_exe

SCENES = LIBRARY / "scenes"
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
# Segments that are encoded once more in the final pass: almost lossless and several times cheaper for the processor.
DRAFT264 = ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-threads", "2", "-pix_fmt", "yuv420p"]
GRAB = 8                 # frames per call of a canvas page
CACHE = ROOT / ".cache" / "scenes"
CACHE_GB = 25            # the oldest segments go first
# A page that sets window.CANVAS_ONLY = true (its whole picture is the canvas _cv) hands the frames over itself:
# the same pixels as a screenshot without the compositor's round trip.
_GRAB_JS = """(ts) => ts.map((t) => { window.renderAt(t); return _cv.toDataURL("image/jpeg", 0.95).slice(23); })"""


def templates(dirs: list[Path] | None = None) -> list[str]:
    dirs = dirs or [SCENES]
    return sorted({p.stem for d in dirs for p in Path(d).glob("*.html")})


def _find(name: str, dirs: list[Path]) -> Path:
    """First match wins: a project's own scene overrides the shared one."""
    for d in dirs:
        if (Path(d) / name).exists():
            return Path(d) / name
    raise ValueError(f"{name!r} not found in {', '.join(str(d) for d in dirs)}")


def theme_css(theme: dict) -> str:
    roles = theme.get("roles", {})
    return ":root{" + "".join(f"--{k.replace('_', '-')}:{v};" for k, v in roles.items()) + "}"


def build_html(template: str, params: dict, duration: float, theme: dict | None = None,
               dirs: list[Path] | None = None) -> str:
    dirs = [Path(d) for d in (dirs or [])] + [SCENES]
    if template not in templates(dirs):
        raise ValueError(f"unknown scene template {template!r}; available: {', '.join(templates(dirs))}")
    body = _find(f"{template}.html", dirs).read_text(encoding="utf-8")
    theme = theme or {}
    head = (f"<style>{_find('_base.css', dirs).read_text(encoding='utf-8')}{theme_css(theme)}</style>"
            f"<script>window.PARAMS = {json.dumps(params, ensure_ascii=False)};"
            f" window.THEME = {json.dumps(theme, ensure_ascii=False, default=str)};"   # dates etc. from YAML
            f" window.DURATION = {duration:.4f};\n{_find('_base.js', dirs).read_text(encoding='utf-8')}</script>")
    # <!--INCLUDE:file.js--> pulls a shared script from library/scenes/ (e.g. the rainy world).
    for inc in re.findall(r"<!--INCLUDE:([\w.-]+)-->", body):
        body = body.replace(f"<!--INCLUDE:{inc}-->", f"<script>\n{_find(inc, dirs).read_text(encoding='utf-8')}\n</script>")
    # <!--IMAGES--> pictures named in <template>.images.json; /*FONT:Name:path*/ a font file next to the scene
    if "<!--IMAGES-->" in body and (man := manifest(template, dirs)):
        tags = "".join(f'<img data-n="{n}" src="{_data_uri(f)}">' for n, f in pictures(man, params, duration).items())
        body = body.replace("<!--IMAGES-->", tags)
    for name, rel in re.findall(r"/\*FONT:([\w-]+):([^*]+)\*/", body):
        f = (_find(f"{template}.html", dirs).parent / rel).resolve()
        body = body.replace(f"/*FONT:{name}:{rel}*/", f"@font-face{{font-family:{name};src:url({_data_uri(f)})}}")
    return body.replace("<!--BASE-->", head)


_DATA: dict = {}


def _data_uri(p: Path) -> str:
    """A file as a data: address (kept: the scenes of a video share their pictures)."""
    key = (str(p), p.stat().st_mtime_ns)
    if key not in _DATA:
        kind = {".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".ttf": "font/ttf", ".otf": "font/otf"}[p.suffix.lower()]
        _DATA[key] = f"data:{kind};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    return _DATA[key]


def manifest(template: str, dirs: list[Path]) -> dict | None:
    """`<template>.images.json`: which pictures a scene needs, by its params. {"dir": "bg", "always": [...],
    "place": {"slab": ["sky", "slab"]}, "fleet": ["ship"]}: a param named `place` with the value `slab`, at any depth,
    asks for its list; a list instead of a map means "whenever this param is set". An item {"seq": "fly/%04d",
    "name": "fly%04d", "fps": 30, "from": "frame0", "last": 284} is a run of frames for the scene's own seconds."""
    for d in dirs:
        f = Path(d) / f"{template}.images.json"
        if f.exists():
            return {**json.loads(f.read_text(encoding="utf-8")), "_dir": f.parent}
    return None


def pictures(man: dict, params: dict, duration: float) -> dict[str, Path]:
    out: dict[str, str] = {}

    def add(items: list, at: dict) -> None:
        for n in items:
            if isinstance(n, dict):
                a = int(round(float(params.get("_shotT") or 0) * n["fps"])) + int(at.get(n["from"]) or 0)
                for k in range(max(0, a - 1), min(n["last"], a + int(duration * n["fps"]) + 2) + 1):
                    out[n["name"] % k] = n["seq"] % k
            else:
                out[n] = n

    def walk(o) -> None:
        if isinstance(o, dict):
            for k, v in o.items():
                m = man.get(k)
                if isinstance(m, dict) and isinstance(v, str) and v in m:
                    add(m[v], o)
                elif isinstance(m, list) and v and k != "always":
                    add(m, o)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    add(man.get("always", []), params)
    walk(params)
    base = Path(man["_dir"]) / man.get("dir", "")
    return {n: base / f"{f}.{man.get('ext', 'webp')}" for n, f in out.items()}


class SceneRenderer:
    """One headless browser reused for every scene of a video (launching costs ~1 s)."""

    def __init__(self, w: int, h: int, fps: int, theme: dict | None = None, dirs: list[Path] | None = None):
        self.w, self.h, self.fps, self.theme = w, h, fps, theme or {}
        self.dirs = dirs or []
        self._pw = self._browser = None

    def __enter__(self):
        load_dotenv(ROOT / ".env", override=True)
        os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(ROOT / "models" / "playwright"))
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        try:
            exe = os.environ.get("VC_CHROMIUM")      # a Chromium of your own (Linux/CI where the Playwright CDN is closed)
            self._browser = self._pw.chromium.launch(executable_path=exe, args=["--no-sandbox", "--disable-gpu"]) if exe \
                else self._pw.chromium.launch()
        except Exception:
            # __exit__ is not called when __enter__ raises: stop Playwright here, or its event loop stays
            # running and every later sync_playwright() fails with "Sync API inside the asyncio loop"
            self._pw.stop()
            self._pw = None
            raise
        return self

    def __exit__(self, *exc):
        if self._browser:
            self._browser.close()
        if self._pw:
            self._pw.stop()

    def render(self, template: str, params: dict, out: Path, dur: float, first: int = 0, count: int | None = None,
               codec: list[str] | None = None) -> Path:
        """The scene as a video file. `first` / `count` render only a run of its frames (a chunk for
        `render_many`): the scene is still told its whole duration, so every frame is the same picture."""
        frames = max(int(round(dur * self.fps)), 1)
        span = range(first, frames if count is None else min(first + count, frames))
        page = self._browser.new_page(viewport={"width": self.w, "height": self.h}, device_scale_factor=1)
        try:
            page.set_content(build_html(template, params, frames / self.fps, self.theme, self.dirs), wait_until="load")
            page.evaluate("document.fonts.ready")
            cmd = [ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe",
                   "-framerate", str(self.fps), "-c:v", "mjpeg", "-i", "-", "-vf", "setsar=1",
                   *(codec or X264), "-an", str(out)]
            fast = page.evaluate("window.CANVAS_ONLY === true && _cv.width === " + str(self.w))
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                for k in range(0, len(span), GRAB) if fast else ():
                    for shot in page.evaluate(_GRAB_JS, [round(i / self.fps, 5) for i in span[k: k + GRAB]]):
                        proc.stdin.write(base64.b64decode(shot))
                for i in () if fast else span:
                    page.evaluate(f"window.renderAt({i / self.fps:.5f})")
                    proc.stdin.write(page.screenshot(type="jpeg", quality=92))
                proc.stdin.close()
                err = proc.stderr.read().decode("utf-8", "replace")
            finally:
                if not proc.stdin.closed:     # a frame failed: without this ffmpeg waits for input forever
                    proc.stdin.close()
                    proc.kill()
                proc.wait()
            if proc.returncode != 0:
                raise RuntimeError(f"ffmpeg failed: {err.strip()[-800:]}")
        finally:
            page.close()
        return out

    def still(self, template: str, params: dict, t: float, dur: float) -> bytes:
        """One PNG frame at time t — used by tests to prove frames are a pure function of t."""
        page = self._browser.new_page(viewport={"width": self.w, "height": self.h}, device_scale_factor=1)
        try:
            page.set_content(build_html(template, params, dur, self.theme, self.dirs), wait_until="load")
            page.evaluate("document.fonts.ready")
            page.evaluate(f"window.renderAt({t:.5f})")
            return page.screenshot(type="png")
        finally:
            page.close()


def render_workers(cfg: dict | None = None) -> int:
    """How many browsers draw frames at once: `VC_RENDER_WORKERS`, else `video.render_workers` of
    config.yaml, else `video.cpu_share` (default 0.5: more browsers only wait for memory) of the machine's logical processors."""
    video = (cfg or {}).get("video") or {}
    fixed = os.environ.get("VC_RENDER_WORKERS") or video.get("render_workers")
    if fixed:
        return max(1, int(fixed))
    return max(1, int((os.cpu_count() or 1) * float(video.get("cpu_share", 0.5))))


def _drawer(line, back, w: int, h: int, fps: int, theme: dict, dirs: list[str], codec: list[str] | None) -> None:
    """One browser in its own process: takes chunks of scenes until the queue is empty."""
    try:
        with SceneRenderer(w, h, fps, theme, [Path(d) for d in dirs]) as r:
            while (task := line.get()) is not None:
                job, out, first, count = task
                r.render(job["template"], job.get("params", {}), Path(out), job["dur"], first, count, codec)
        back.put(None)
    except BaseException as e:      # noqa: BLE001 - reported by the parent
        back.put(f"{type(e).__name__}: {e}")


def scene_key(job: dict, w: int, h: int, fps: int, theme: dict | None, dirs: list[Path] | None, codec: list[str] | None) -> str:
    """What a scene looks like depends on its page alone, and the page holds its code, params, theme and length."""
    frames = max(int(round(job["dur"] * fps)), 1)
    page = build_html(job["template"], job.get("params", {}), frames / fps, theme, dirs)
    return hashlib.sha256(f"{w}x{h}@{fps}|{frames}|{codec}|v1|{page}".encode()).hexdigest()[:32]


def _trim_cache() -> None:
    files = sorted(CACHE.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
    total = 0
    for f in files:
        total += f.stat().st_size
        if total > CACHE_GB * 1e9:
            f.unlink(missing_ok=True)


def render_many(jobs: list[dict], w: int, h: int, fps: int, theme: dict | None = None, dirs: list[Path] | None = None,
                workers: int = 1, chunk_sec: float = 2.5, codec: list[str] | None = None, cache: bool = False) -> None:
    """Draw several scenes at once. `jobs`: [{template, params, out, dur}]. A frame is a pure function of
    its time, so a scene is cut into chunks of `chunk_sec`, the chunks of all scenes are drawn by
    `workers` browsers (each in its own thread, with its own Playwright), and every scene's chunks
    are joined without re-encoding. With one worker this is the old one-by-one render.
    `cache`: a scene whose page (code, params, length) was already drawn is copied from .cache/scenes."""
    import multiprocessing
    import queue
    per = max(int(round(chunk_sec * fps)), 1)
    keys: dict[int, Path] = {}
    if cache and not os.environ.get("VC_NO_SCENE_CACHE"):
        left = []
        for job in jobs:
            f = CACHE / f"{scene_key(job, w, h, fps, theme, dirs, codec)}.mp4"
            if f.exists():
                shutil.copyfile(f, job["out"])
                os.utime(f)
            else:
                keys[len(left)] = f
                left.append(job)
        if len(left) < len(jobs):
            print(f"  scenes: {len(jobs) - len(left)} of {len(jobs)} unchanged, taken from the cache", flush=True)
        jobs = left
        if not jobs:
            return
    todo: queue.Queue = queue.Queue()
    parts: dict[int, list[Path]] = {}
    for n, job in enumerate(jobs):
        frames = max(int(round(job["dur"] * fps)), 1)
        out = Path(job["out"])
        cuts = list(range(0, frames, per)) if workers > 1 and frames > per else [0]
        parts[n] = [out] if len(cuts) == 1 else [out.with_name(f"{out.stem}_p{k:02d}{out.suffix}") for k in range(len(cuts))]
        for k, first in enumerate(cuts):
            todo.put((job, parts[n][k], first, None if len(cuts) == 1 else per))
    tasks = []
    while not todo.empty():
        tasks.append(todo.get_nowait())
    n_work = max(1, min(workers, len(tasks)))
    if n_work == 1:
        with SceneRenderer(w, h, fps, theme, dirs) as r:
            for job, out, first, count in tasks:
                r.render(job["template"], job.get("params", {}), out, job["dur"], first, count, codec)
    else:                                    # a process per browser: in threads every frame waited for one Python lock
        ctx = multiprocessing.get_context("spawn")
        line, back = ctx.Queue(), ctx.Queue()
        tasks.sort(key=lambda q: -(q[3] or q[0]["dur"] * fps))
        for job, out, first, count in tasks:
            line.put(({k: job[k] for k in ("template", "params", "dur") if k in job}, str(out), first, count))
        for _ in range(n_work):
            line.put(None)
        theme_ = json.loads(json.dumps(theme or {}, default=str))
        procs = [ctx.Process(target=_drawer, args=(line, back, w, h, fps, theme_, [str(d) for d in dirs or []], codec), daemon=True)
                 for _ in range(n_work)]
        for q in procs:
            q.start()
        error, left = None, n_work
        while left and not error:
            try:
                got = back.get(timeout=2)
            except queue.Empty:
                if any(q.exitcode not in (None, 0) for q in procs):
                    error = "a drawing process died"
                continue
            left -= 1
            error = error or got
        for q in procs:
            if error:
                q.terminate()
            q.join()
        if error:
            raise RuntimeError(error)
    for n, job in enumerate(jobs):
        if len(parts[n]) > 1:
            out = Path(job["out"])
            lst = out.with_name(f"{out.stem}_parts.txt")
            lst.write_text("".join(f"file '{p.name}'\n" for p in parts[n]), encoding="utf-8")
            subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                            "-i", lst.name, "-c", "copy", out.name], cwd=out.parent, check=True)
            for f in [*parts[n], lst]:
                f.unlink()
    if keys:
        CACHE.mkdir(parents=True, exist_ok=True)
        for n, f in keys.items():
            tmp = f.with_suffix(f".{os.getpid()}.tmp")
            shutil.copyfile(jobs[n]["out"], tmp)
            tmp.replace(f)
        _trim_cache()
