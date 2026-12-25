"""A fresh viewer's pack of a finished video: only what a stranger scrolling TikTok gets, nothing of the project.

`viewer-pack RUN [--out DIR]` → DIR/video.mp4, DIR/frames_NN.png (a frame every `step` seconds, timestamped,
16 a page) and DIR/heard.txt (what is said, line by line with times, from the voice of that video). No storyboard,
plan, names of templates or intended lines: the `viewer` agent judges the video cold (.claude/agents/viewer.md).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from .common import ffmpeg_exe
from .sheets import _font

COLS, ROWS, TILE_W = 4, 4, 270


def _lines(words: list[dict], gap: float = 0.45) -> list[tuple[float, float, str]]:
    """Words → spoken lines, split where the voice pauses."""
    out: list[tuple[float, float, str]] = []
    for w in words:
        text = (w.get("text") or "").strip()
        if not text:
            continue
        if out and w["start"] - out[-1][1] <= gap:
            s, _, t = out[-1]
            out[-1] = (s, w["end"], f"{t} {text}")
        else:
            out.append((w["start"], w["end"], text))
    return out


def heard(words: list[dict]) -> str:
    return "\n".join(f"[{s:6.1f}–{e:6.1f} s] {t}" for s, e, t in _lines(words)) + "\n"


def _frames(video: Path, step: float, tmp: Path) -> list[tuple[float, Path]]:
    subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(video),
                    "-vf", f"fps=1/{step},scale={TILE_W}:-2", str(tmp / "f_%05d.png")], check=True)
    return [(i * step, p) for i, p in enumerate(sorted(tmp.glob("f_*.png")))]


def _sheets(frames: list[tuple[float, Path]], out: Path) -> list[Path]:
    font = _font(17)
    pages: list[Path] = []
    per = COLS * ROWS
    for n in range(0, len(frames), per):
        chunk = [(t, Image.open(p).convert("RGB")) for t, p in frames[n:n + per]]
        th = chunk[0][1].height
        sheet = Image.new("RGB", (COLS * (TILE_W + 8) + 8, ROWS * (th + 30) + 8), (18, 18, 22))
        d = ImageDraw.Draw(sheet)
        for i, (t, im) in enumerate(chunk):
            x, y = 8 + (i % COLS) * (TILE_W + 8), 8 + (i // COLS) * (th + 30)
            sheet.paste(im, (x, y))
            d.text((x, y + th + 4), f"{t:.1f} s", font=font, fill=(255, 214, 90))
        page = out / f"frames_{n // per + 1:02d}.png"
        sheet.save(page)
        pages.append(page)
    return pages


def pack(run_dir: Path | str, out: Path | str | None = None, variant: str = "v01", step: float = 0.5) -> Path:
    vdir = Path(run_dir) / variant
    video = vdir / "final_9x16.mp4"
    if not video.exists():
        raise FileNotFoundError(f"{video}: no finished video in this run")
    out = Path(out) if out else Path(run_dir) / "viewer_pack"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy2(video, out / "video.mp4")
    words_file = vdir / "voice_words.json"
    words = json.loads(words_file.read_text(encoding="utf-8")).get("words", []) if words_file.exists() else []
    (out / "heard.txt").write_text(heard(words), encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        _sheets(_frames(video, step, Path(tmp)), out)
    return out
