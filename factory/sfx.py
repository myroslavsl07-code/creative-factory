"""Sound effects under the voice: a scene names its sounds, the factory finds and mixes them.

    sfx:
      - {sound: "rockfall, big boulders", at: 1.2}          # seconds from the start of the scene
      - {sound: "wind in a mountain gorge", loop: true, level: 18}

Where a sound comes from:
- `earshot` (default): the open tool https://github.com/Leonxlnx/earshot renders the sound in code on
  the CPU from a description in English. No network, no audio files, nothing to credit. It lives in its
  own environment `.venv-sfx` (see /setup). With its `listen` extra it also describes a sound file in
  words, which is how an agent "hears" a result (`factory hear FILE`).
- `openverse`: the open catalogue https://openverse.org (no keys). Only licences that allow commercial
  use and changes are searched (CC0, public domain mark, CC BY). A CC BY sound must be credited: its
  attribution line is kept next to the file and printed by `factory sfx-credits`.

Every sound is kept in the project (`assets/sfx/<slug>.wav` + `.json`), so a render never searches or
downloads: `make` renders missing earshot sounds itself (local) and stops on a missing openverse one
(`factory sfx PROJECT "query" --source openverse` fetches it).

The mix: the voice stays what it is; every sound is set `level` dB under the voice (12 by default,
`rules.sfx_under_voice_db`), fades in and out, and never clips the sum.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

import numpy as np

from . import loudness, splice
from .common import ROOT, ffmpeg_exe

SOURCES = ("earshot", "openverse")
OPENVERSE = "https://api.openverse.org/v1/audio/"
OPENVERSE_LICENSES = "cc0,pdm,by"       # commercial use and changes allowed; "by" needs a credit line
DEFAULT_UNDER_DB = 12.0
FADE = 0.03
PEAK_OVER_VOICE_DB = 6.0       # the loudest sample of a sound, against the voice's active level


def slug(text: str) -> str:
    """A file name for a description: readable start + a short hash, so two descriptions never clash."""
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "sound"
    return f"{base}-{hashlib.sha1(text.strip().lower().encode('utf-8')).hexdigest()[:6]}"


def folder(project_dir: Path) -> Path:
    return Path(project_dir) / "assets" / "sfx"


def cached(project_dir: Path, sound: str, source: str = "earshot") -> Path | None:
    f = folder(project_dir) / f"{slug(source + ':' + sound)}.wav"
    return f if f.is_file() else None


def _note(wav: Path, meta: dict) -> None:
    wav.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


# --- earshot ----------------------------------------------------------------------------------

def earshot_python() -> Path:
    win = ROOT / ".venv-sfx" / "Scripts" / "python.exe"
    return win if win.is_file() else ROOT / ".venv-sfx" / "bin" / "python"


def earshot_available() -> bool:
    return earshot_python().is_file()


def _ffmpeg_dir() -> Path:
    """A folder with the factory's own ffmpeg under the plain name `ffmpeg`: earshot reads files with it."""
    import shutil
    d = earshot_python().parent.parent / "ffbin"
    exe = d / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if not exe.is_file():
        d.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ffmpeg_exe(), exe)
        exe.chmod(0o755)
    return d


def _earshot(args: list[str], timeout: int = 600) -> str:
    if not earshot_available():
        raise RuntimeError("earshot is not installed (.venv-sfx is missing): run /setup, or use source: openverse")
    env = dict(os.environ, PYTHONUTF8="1", EARSHOT_OFFLINE=os.environ.get("EARSHOT_OFFLINE", "1"))
    from .local_voice import models_dir
    env.setdefault("EARSHOT_HOME", str(models_dir() / "earshot"))      # the listening models, with the other models
    # earshot calls `ffmpeg` and `ffprobe` by name: the factory's ffmpeg, and ffprobe from <models>/bin (/setup)
    env["PATH"] = os.pathsep.join([str(_ffmpeg_dir()), str(models_dir() / "bin"), env.get("PATH", "")])
    proc = subprocess.run([str(earshot_python()), "-m", "earshot", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(f"earshot {' '.join(args[:2])}: {(proc.stderr or proc.stdout).strip()[-600:]}")
    return proc.stdout.strip()


def _models() -> Path:
    from .local_voice import models_dir
    return models_dir() / "earshot"


def make_earshot(project_dir: Path, sound: str, dur: float | None = None) -> Path:
    out = folder(project_dir) / f"{slug('earshot:' + sound)}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    args = ["make", sound, "-o", str(out)] + (["--dur", f"{dur:g}"] if dur else [])
    said, how = _earshot(args), "make"
    if "is a guess" in said:
        # The catalogue has no such sound and says so: build it from recorded parts instead of
        # shipping the nearest wrong one (waves for a rockfall).
        out.unlink(missing_ok=True)
        listen = _models().is_dir() and any(_models().iterdir())      # the listening models are downloaded
        try:
            said, how = _earshot(["build", sound, "-o", str(out), "--rounds", "6"] + ([] if listen else ["--no-listen"]),
                                 timeout=1200), "build"
        except RuntimeError as e:
            raise RuntimeError(f"earshot has no sound for «{sound}» and could not build it ({e}). "
                               f"Describe it by its parts, or use `--source openverse`.") from e
        out.with_suffix(".recipe.json").unlink(missing_ok=True)
    if not out.is_file():
        raise RuntimeError(f"earshot wrote no file for {sound!r}: {said[-300:]}")
    _note(out, {"sound": sound, "source": "earshot", "made_by": how,
                "license": "made by earshot (MIT tool), no credit needed", "earshot": said.splitlines()[:4]})
    return out


def ffprobe_available() -> bool:
    import shutil
    from .local_voice import models_dir
    return bool(shutil.which("ffprobe", path=os.pathsep.join([str(models_dir() / "bin"), os.environ.get("PATH", "")])))


def hear(path: Path, what: str | None = None, start: float | None = None, end: float | None = None) -> str:
    """What a sound file (or a part of it) sounds like, in words: earshot's listening models.
    `what`: how well it fits this description (z >= 3 clear, 2.5-3 plausible, under 2 not it)."""
    span = (["--start", f"{start:g}"] if start is not None else []) + (["--end", f"{end:g}"] if end is not None else [])
    return _earshot((["match", str(path), what] if what else ["describe", str(path)]) + span)


def hear_track(path: Path) -> str:
    """A whole soundtrack second by second: events, sections, loudness. For a video or its `sfx.wav`."""
    return _earshot(["timeline", str(path)], timeout=1200)


FIT_CLEAR, FIT_WEAK = 2.5, 2.0


def _fit_z(said: str) -> float | None:
    """The calibrated z of `earshot match --json` for its first description."""
    try:
        data = json.loads(said)
    except ValueError:
        return None
    stack = [data]
    while stack:
        node = stack.pop(0)
        if isinstance(node, dict):
            if isinstance(node.get("z"), (int, float)):
                return float(node["z"])
            stack += list(node.values())
        elif isinstance(node, list):
            stack += node
    return None


def verdict(z: float | None) -> str:
    return "not heard" if z is None else "ok" if z >= FIT_CLEAR else "weak" if z >= FIT_WEAK else "NOT THIS SOUND"


def fit_line(path: Path, sound: str) -> str:
    """One line for a freshly made or fetched sound: is it heard as what was asked for."""
    try:
        said = _earshot(["match", str(path), sound, "--json"])
    except RuntimeError as e:
        return f"not heard ({str(e)[-160:]})"
    z = _fit_z(said)
    near = ", ".join(v["term"] for v in (json.loads(said).get("closest_vocab") or [])[:3])
    return f"{verdict(z)} (z {z:+.1f} for «{sound}»; sounds most like: {near})"


def audit(run_vdir: Path) -> list[dict]:
    """Every sound of a rendered video against the words the storyboard gave it. A sound is heard alone (its
    own file, the part that plays), because two sounds at once would be judged as one; that it really is in
    the video at its second is measured on the sounds-only track (`sfx.wav`). The agents read this instead of guessing."""
    info = json.loads((run_vdir / "sfx.json").read_text(encoding="utf-8"))
    bed_track = splice.decode(run_vdir / info["bed"])
    heard: dict[tuple, float | None] = {}
    out = []
    for cue in info["cues"]:
        played = min(cue.get("played") or 4.0, 8.0)
        a, b = cue["t"], cue["t"] + played
        key = (cue.get("file"), cue["sound"], played)
        if key not in heard:
            try:
                src = Path(cue["file"]) if cue.get("file") else None
                # a looped bed is judged on the file itself (up to 8 s), a one-shot on the part that plays
                args = ([str(src), cue["sound"], "--end", "8" if cue.get("loop") else f"{played:g}"] if src and src.is_file()
                        else [str(run_vdir / info["bed"]), cue["sound"], "--start", f"{a:g}", "--end", f"{b:g}"])
                heard[key] = _fit_z(_earshot(["match", *args, "--json"]))
            except RuntimeError:
                heard[key] = None
        z = heard[key]
        level = loudness.active_db(bed_track[int(a * splice.SR):int(b * splice.SR)], splice.SR)
        v = "SILENT IN THE VIDEO" if level is None else verdict(z)
        out.append(dict(cue, z=z, verdict=v, window=[round(a, 2), round(b, 2)]))
    return out


# --- openverse --------------------------------------------------------------------------------

def search_openverse(query: str, n: int = 5, max_sec: float = 30.0) -> list[dict]:
    import httpx
    params = {"q": query, "license": OPENVERSE_LICENSES, "page_size": 20, "mature": "false"}
    with httpx.Client(headers={"User-Agent": "video-factory"}, timeout=30) as client:
        r = client.get(OPENVERSE, params=params)
        r.raise_for_status()
    out = []
    for item in r.json().get("results", []):
        sec = (item.get("duration") or 0) / 1000
        if not item.get("url") or (max_sec and sec > max_sec):
            continue
        out.append({"id": item["id"], "title": item.get("title"), "sec": round(sec, 2), "url": item["url"],
                    "page": item.get("foreign_landing_url"), "creator": item.get("creator"),
                    "license": f"{item.get('license')} {item.get('license_version') or ''}".strip(),
                    "attribution": item.get("attribution")})
        if len(out) == n:
            break
    return out


def fetch_openverse(project_dir: Path, sound: str, pick: int = 1) -> Path:
    """Download result number `pick` (1-based) for `sound` into the project. A network download of a
    free file: the caller has the user's yes."""
    import httpx
    found = search_openverse(sound, n=max(pick, 5))
    if len(found) < pick:
        raise RuntimeError(f"openverse: {len(found)} results for {sound!r}, no result {pick}")
    item = found[pick - 1]
    out = folder(project_dir) / f"{slug('openverse:' + sound)}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_suffix(".src")
    with httpx.Client(headers={"User-Agent": "video-factory"}, timeout=60, follow_redirects=True) as client:
        r = client.get(item["url"])
        r.raise_for_status()
        raw.write_bytes(r.content)
    try:
        splice.write_wav(out, splice.decode(raw))
    finally:
        raw.unlink(missing_ok=True)
    _note(out, {"sound": sound, "source": "openverse", **item})
    return out


def credits(project_dir: Path) -> list[str]:
    """Attribution lines of every sound in the project that needs one (CC BY)."""
    out = []
    for f in sorted(folder(project_dir).glob("*.json")):
        meta = json.loads(f.read_text(encoding="utf-8"))
        if meta.get("source") == "openverse" and str(meta.get("license", "")).startswith("by") and meta.get("attribution"):
            out.append(f"{meta['attribution']} {meta.get('page') or ''}".strip())
    return out


# --- cues and the mix -------------------------------------------------------------------------

def cues(variant: dict, timeline: dict) -> list[dict]:
    """Every `sfx` of every scene with its time in the video: [{sound, source, t, dur, level, loop, scene}]."""
    from . import word_timing
    variant, _ = word_timing.resolve_variant(variant, timeline)      # `at: {word: ...}` -> seconds of this voice
    out = []
    for i, (beat, t) in enumerate(zip(variant.get("beats") or [], timeline.get("beats") or [])):
        for cue in beat.get("sfx") or []:
            cue = {"sound": cue} if isinstance(cue, str) else dict(cue)
            out.append({"sound": str(cue["sound"]).strip(), "source": cue.get("source", "earshot"),
                        "t": round(t["start"] + float(cue.get("at", 0.0)), 3),
                        "dur": float(cue["dur"]) if cue.get("dur") else (round(t["end"] - t["start"] - float(cue.get("at", 0.0)), 3) if cue.get("loop") else None),
                        "level": float(cue["level"]) if cue.get("level") is not None else None,
                        "loop": bool(cue.get("loop")), "scene": i + 1, "music_stop": bool(cue.get("music_stop"))})
    return out


def problems(variant: dict) -> list[str]:
    """What is wrong with the `sfx` of a storyboard, without rendering."""
    out = []
    for i, beat in enumerate(variant.get("beats") or []):
        for cue in beat.get("sfx") or []:
            cue = {"sound": cue} if isinstance(cue, str) else cue
            if not isinstance(cue, dict) or not str(cue.get("sound") or "").strip():
                out.append(f"scene {i + 1}: sfx needs `sound` (a description in English)")
                continue
            if cue.get("source", "earshot") not in SOURCES:
                out.append(f"scene {i + 1}: sfx source {cue.get('source')!r} is not one of {list(SOURCES)}")
            if re.search(r"[а-яёіїєґ]", cue["sound"], re.I):
                out.append(f"scene {i + 1}: sfx «{cue['sound']}» — describe the sound in English (the catalogues are English)")
            if cue.get("level") is not None and not 0 <= float(cue["level"]) <= 40:
                out.append(f"scene {i + 1}: sfx level is dB under the voice, 0..40 (12 is normal, 20 is a quiet bed)")
    return out


def resolve(project_dir: Path, cue: dict) -> Path:
    """The file of a cue: from the project, or rendered now by earshot. Never a download."""
    f = cached(project_dir, cue["sound"], cue["source"])
    if f:
        return f
    if cue["source"] == "earshot":
        # No length is asked for: a bed comes as earshot's own seamless loop (a 2 s cut of wind is not
        # wind any more) and is trimmed to the scene in the mix.
        return make_earshot(project_dir, cue["sound"])
    raise RuntimeError(f"scene {cue['scene']}: the openverse sound «{cue['sound']}» is not in the project: "
                       f"run `factory sfx PROJECT \"{cue['sound']}\" --source openverse`")


def _fit(x: np.ndarray, n: int, loop: bool) -> np.ndarray:
    if loop and len(x) and len(x) < n:
        x = np.tile(x, n // len(x) + 1)
    x = x[:n].astype(np.float32).copy()
    m = min(int(FADE * splice.SR), len(x) // 2)
    if m:
        x[:m] *= np.linspace(0.0, 1.0, m, endpoint=False, dtype=np.float32)
        x[-m:] *= np.linspace(1.0, 0.0, m, endpoint=False, dtype=np.float32)
    return x


def bed(placed: list[tuple[dict, np.ndarray]], voice_db: float, total: int, under_db: float = DEFAULT_UNDER_DB) -> np.ndarray:
    """All sounds on one track of `total` samples, each `level` dB under the voice."""
    out = np.zeros(total, np.float32)
    for cue, x in placed:
        a = int(round(cue["t"] * splice.SR))
        if a >= total or not len(x):
            continue
        n = min(int(round(cue["dur"] * splice.SR)) if cue["dur"] else len(x), total - a)
        x = _fit(x, n, cue["loop"])
        db = loudness.active_db(x, splice.SR)
        if db is None:
            continue
        under = cue["level"] if cue["level"] is not None else under_db
        gain = 10 ** ((voice_db - under - db) / 20)
        peak = float(np.abs(x).max()) * gain
        cap = 10 ** ((voice_db + PEAK_OVER_VOICE_DB) / 20)    # a crackle or a click never spikes over the voice
        out[a:a + len(x)] += x * np.float32(gain * min(1.0, cap / peak))
    return out


def held(sounds: np.ndarray, voice_db: float, need: float) -> np.ndarray:
    """The sounds with the places where they add up too loud turned down softly, so that `check` (1 s windows) finds none nearer
    to the voice than `need` dB."""
    n, step, x = splice.SR, splice.SR // 2, sounds
    cell = splice.SR // 20                                # the volume changes in steps of 50 ms, joined by straight lines
    for _ in range(3):
        g = np.zeros(len(x) // cell + 2, np.float32)
        for a in range(0, max(len(x) - step, 1), step):
            db = loudness.active_db(x[a:a + n], splice.SR)
            if db is not None and db > voice_db - need - 0.3:
                i, j = a // cell, (a + n) // cell + 1
                g[max(0, i - 1):j + 1] = np.minimum(g[max(0, i - 1):j + 1], voice_db - need - 0.5 - db)
        if not g.any():
            break
        x = x * (10 ** (np.interp(np.arange(len(x)), np.arange(len(g)) * cell, g) / 20)).astype(np.float32)
    return x


def mixed(voice: np.ndarray, sounds: np.ndarray, peak: float = 0.97) -> np.ndarray:
    """The voice plus the sounds; the voice keeps its level, the sum is only scaled down if it would clip."""
    n = max(len(voice), len(sounds))
    out = np.zeros(n, np.float32)
    out[:len(voice)] += voice
    out[:len(sounds)] += sounds
    top = float(np.abs(out).max()) if n else 0.0
    return out * np.float32(peak / top) if top > peak else out


def mix_for(variant: dict, timeline: dict, vdir: Path, total_sec: float, rules: dict) -> dict | None:
    """Write `vdir/mix.wav` (voice + sounds) when the storyboard has `sfx`. Returns what was mixed, or None."""
    found = cues(variant, timeline)
    project_dir = variant.get("project_dir")
    music = music_of(Path(project_dir)) if project_dir else None
    if not (found or music) or not project_dir:
        return None
    voice = splice.decode(vdir / timeline["audio"])
    voice_db = loudness.active_db(voice, splice.SR)
    if voice_db is None:
        return None
    total = max(len(voice), int(round(total_sec * splice.SR)))
    files = [resolve(Path(project_dir), cue) for cue in found]
    placed = [(cue, splice.decode(f)) for cue, f in zip(found, files)]
    sounds = bed(placed, voice_db, total, float(rules.get("sfx_under_voice_db", DEFAULT_UNDER_DB)))
    sounds = held(sounds, voice_db, float(rules.get("sfx_min_under_voice_db", 6.0)))
    splice.write_wav(vdir / "sfx.wav", sounds)
    stop = min((c["t"] for c in found if c.get("music_stop")), default=None)
    if music:                       # the project's music under the whole video, its own level, faded in and out
        sounds = sounds + music_cut(music_bed(music, voice_db, total), stop)
    splice.write_wav(vdir / "mix.wav", mixed(voice, sounds))
    info = {"audio": "mix.wav", "bed": "sfx.wav", "voice_db": round(voice_db, 1),
            **({"music": {"file": str(music["file"]), "under_voice_db": music["under"]}} if music else {}),
            **({"music_stop": stop} if stop is not None else {}),
            "cues": [dict({k: c[k] for k in ("scene", "sound", "source", "t", "loop")}, file=str(f),
                          played=round(min(c["dur"] or len(x) / splice.SR, total_sec - c["t"]), 2))
                     for (c, x), f in zip(placed, files)]}
    (vdir / "sfx.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    return info


MUSIC_UNDER_DB, MUSIC_MIN_UNDER_DB, MUSIC_FADE = 18.0, 12.0, 2.5


def music_of(project_dir: Path) -> dict | None:
    """`music` of project.yaml: {file, under_voice_db}. A project without it has no music (rule: none unless asked)."""
    from . import project
    m = (project.load(project_dir).get("music") or {}) if (project_dir / "project.yaml").exists() else {}
    if not m.get("file"):
        return None
    f = Path(m["file"]) if Path(m["file"]).is_absolute() else project_dir / m["file"]
    if not f.exists():
        raise RuntimeError(f"music: {f} not found (project.yaml music.file)")
    return {"file": f, "under": max(float(m.get("under_voice_db", MUSIC_UNDER_DB)), MUSIC_MIN_UNDER_DB)}


def music_cut(x: np.ndarray, at: float | None) -> np.ndarray:
    """The music stops dead at `at` seconds (a 30 ms fade, no click): the sharp stop before the final reveal."""
    if at is None:
        return x
    a = max(0, int(round(at * splice.SR)))
    if a >= len(x):
        return x
    x = x.copy()
    f = min(int(0.03 * splice.SR), len(x) - a)
    x[a:a + f] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    x[a + f:] = 0.0
    return x


def music_bed(music: dict, voice_db: float, total: int) -> np.ndarray:
    """The music looped to `total` samples, `under` dB under the voice, faded in and out."""
    x = splice.decode(music["file"])
    if not len(x):
        return np.zeros(total, np.float32)
    x = np.tile(x, total // len(x) + 1)[:total].astype(np.float32)
    db = loudness.active_db(x, splice.SR)
    if db is None:
        return np.zeros(total, np.float32)
    x *= np.float32(10 ** ((voice_db - music["under"] - db) / 20))
    m = min(int(MUSIC_FADE * splice.SR), total // 2)
    if m:
        x[:m] *= np.linspace(0.0, 1.0, m, dtype=np.float32)
        x[-m:] *= np.linspace(1.0, 0.0, m, dtype=np.float32)
    return x


def check(vdir: Path, info: dict, rules: dict) -> dict:
    """QA: no sound is louder than the allowed margin under the voice anywhere (1 s windows)."""
    need = float(rules.get("sfx_min_under_voice_db", 6.0))
    x = splice.decode(vdir / info["bed"])
    n = splice.SR
    worst, at = None, 0.0
    for a in range(0, max(len(x) - n // 2, 1), n // 2):
        db = loudness.active_db(x[a:a + n], splice.SR)
        if db is not None and (worst is None or db > worst):
            worst, at = db, a / splice.SR
    if worst is None:
        if info.get("music") and not info.get("cues"):
            return {"ok": True, "detail": f"music only, {info['music']['under_voice_db']:g} dB under the voice"}
        return {"ok": False, "detail": "the storyboard has sfx, but the sound track is silent"}
    under = info["voice_db"] - worst
    return {"ok": under >= need,
            "detail": f"{len(info['cues'])} sounds; the loudest is {under:.1f} dB under the voice at {at:.1f} s (needs >= {need:g})"}
