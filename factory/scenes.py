"""Animated screen scenes: HTML templates rendered frame by frame in headless Chromium.

A template (library/scenes/<name>.html) defines `window.renderAt(t)`: a pure function that sets
the whole page for time t (seconds). The renderer calls it for every frame and screenshots the
page, so motion is exactly as smooth as the math and identical on every run — there is no
real-time playback that a slow machine could stutter through.

Every template gets `PARAMS` (from the storyboard), `DURATION` and the shared helpers in
library/scenes/_base.js / _base.css injected before its own code.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from dotenv import load_dotenv

from .common import LIBRARY, ROOT, ffmpeg_exe

SCENES = LIBRARY / "scenes"
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]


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
    return body.replace("<!--BASE-->", head)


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
            self._browser = self._pw.chromium.launch()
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

    def render(self, template: str, params: dict, out: Path, dur: float, first: int = 0, count: int | None = None) -> Path:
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
                   *X264, "-an", str(out)]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                for i in span:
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
    config.yaml, else `video.cpu_share` (default 0.8) of the machine's logical processors."""
    video = (cfg or {}).get("video") or {}
    fixed = os.environ.get("VC_RENDER_WORKERS") or video.get("render_workers")
    if fixed:
        return max(1, int(fixed))
    return max(1, int((os.cpu_count() or 1) * float(video.get("cpu_share", 0.8))))


def render_many(jobs: list[dict], w: int, h: int, fps: int, theme: dict | None = None, dirs: list[Path] | None = None,
                workers: int = 1, chunk_sec: float = 2.5) -> None:
    """Draw several scenes at once. `jobs`: [{template, params, out, dur}]. A frame is a pure function of
    its time, so a scene is cut into chunks of `chunk_sec`, the chunks of all scenes are drawn by
    `workers` browsers (each in its own thread, with its own Playwright), and every scene's chunks
    are joined without re-encoding. With one worker this is the old one-by-one render."""
    import queue
    import threading
    per = max(int(round(chunk_sec * fps)), 1)
    todo: queue.Queue = queue.Queue()
    parts: dict[int, list[Path]] = {}
    for n, job in enumerate(jobs):
        frames = max(int(round(job["dur"] * fps)), 1)
        out = Path(job["out"])
        cuts = list(range(0, frames, per)) if workers > 1 and frames > per else [0]
        parts[n] = [out] if len(cuts) == 1 else [out.with_name(f"{out.stem}_p{k:02d}{out.suffix}") for k in range(len(cuts))]
        for k, first in enumerate(cuts):
            todo.put((job, parts[n][k], first, None if len(cuts) == 1 else per))
    errors: list[BaseException] = []

    def work():
        try:
            with SceneRenderer(w, h, fps, theme, dirs) as r:      # Playwright's sync API lives in one thread
                while not errors:
                    try:
                        job, out, first, count = todo.get_nowait()
                    except queue.Empty:
                        return
                    r.render(job["template"], job.get("params", {}), out, job["dur"], first, count)
        except BaseException as e:       # noqa: BLE001 — reported by the caller's thread
            errors.append(e)

    threads = [threading.Thread(target=work, daemon=True) for _ in range(max(1, min(workers, todo.qsize())))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    if errors:
        raise errors[0]
    for n, job in enumerate(jobs):
        if len(parts[n]) > 1:
            out = Path(job["out"])
            lst = out.with_name(f"{out.stem}_parts.txt")
            lst.write_text("".join(f"file '{p.name}'\n" for p in parts[n]), encoding="utf-8")
            subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                            "-i", lst.name, "-c", "copy", out.name], cwd=out.parent, check=True)
            for f in [*parts[n], lst]:
                f.unlink()
