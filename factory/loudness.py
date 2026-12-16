"""How loud a voice is and how to make every line of a video equally loud.

Only numpy: this file is used by the factory and by factory/espeech_tts.py in its own environment.
The level of a line is the RMS of its speech only (pauses are not counted), in dB below full scale.
A line may be meant quieter or louder (`voice_level: whisper` on a scene, `level: whisper` in `says`):
then its target moves by LEVELS and the QA check expects exactly that difference.
"""
from __future__ import annotations

import numpy as np

TARGET_DB = -20.0
LEVELS = {"whisper": -8.0, "quiet": -4.0, "normal": 0.0, "loud": 2.0}     # dB against a normal line


def offset_of(level) -> float:
    """dB of a named level, or the number itself (`voice_level: -6`). Nothing = a normal line."""
    if level is None or level == "":
        return 0.0
    if isinstance(level, (int, float)):
        return float(level)
    if level not in LEVELS:
        raise ValueError(f"voice level {level!r}: one of {', '.join(LEVELS)} or a number of dB")
    return LEVELS[level]


def active_db(x: np.ndarray, sr: int, win: float = 0.05) -> float | None:
    """Level of the speech in `x`: RMS over the 50 ms windows that are not a pause (within 30 dB of
    the loudest one and above -55 dBFS). None when there is no speech."""
    n = max(1, int(sr * win))
    if len(x) < n:
        return None
    frames = np.asarray(x[:len(x) // n * n], dtype=np.float64).reshape(-1, n)
    power = (frames ** 2).mean(axis=1)
    db = 10 * np.log10(np.maximum(power, 1e-12))
    keep = db >= max(db.max() - 30.0, -55.0)
    if not keep.any() or db.max() < -55.0:
        return None
    return float(10 * np.log10(power[keep].mean()))


def leveled(x: np.ndarray, sr: int, target_db: float = TARGET_DB, offset_db: float = 0.0, peak: float = 0.97) -> np.ndarray:
    """`x` at the target level (+ the line's own offset). The gain stops where the peaks would clip."""
    now = active_db(x, sr)
    if now is None:
        return x
    gain = 10 ** ((target_db + offset_db - now) / 20)
    top = float(np.abs(x).max())
    if top * gain > peak:
        gain = peak / top
    return (x * gain).astype(np.float32)


def level_spans(x: np.ndarray, sr: int, spans: list[dict], target_db: float = TARGET_DB, ramp: float = 0.03) -> np.ndarray:
    """One take leveled span by span (`spans`: [{start, end, level?}] in seconds, edges in the pauses):
    every span gets its own gain, the gain glides for 30 ms at each edge. For a voice bought as one clip."""
    if not spans:
        return x
    gains, edges = [], []
    for s in spans:
        a, z = int(s["start"] * sr), int(s["end"] * sr)
        now = active_db(x[a:z], sr)
        want = target_db + offset_of(s.get("level"))
        g = 1.0 if now is None else 10 ** ((want - now) / 20)
        top = float(np.abs(x[a:z]).max()) if z > a else 0.0
        gains.append(min(g, 0.97 / top) if top * g > 0.97 else g)
        edges.append(a)
    curve = np.empty(len(x), dtype=np.float32)
    for k, a in enumerate(edges):
        curve[(0 if k == 0 else a):(edges[k + 1] if k + 1 < len(edges) else len(x))] = gains[k]
    r = int(ramp * sr)
    for k in range(1, len(edges)):
        a, z = max(0, edges[k] - r), min(len(x), edges[k] + r)
        curve[a:z] = np.linspace(gains[k - 1], gains[k], z - a, dtype=np.float32)
    return (x * curve).astype(np.float32)


def check(x: np.ndarray, sr: int, spans: list[dict], lo: float, hi: float, spread: float) -> dict:
    """QA: is every line as loud as the others (after its own offset), and is the voice as a whole
    inside [lo, hi] dBFS? Returns {ok, detail, levels}; a span without speech is skipped."""
    got = []
    for n, s in enumerate(spans):
        db = active_db(x[int(s["start"] * sr):int(s["end"] * sr)], sr)
        if db is not None:
            got.append({"n": n + 1, "db": round(db, 1), "norm": db - offset_of(s.get("level")),
                        "speaker": s.get("speaker"), "level": s.get("level")})
    if not got:
        return {"ok": False, "detail": "no speech found in the voice track", "levels": []}
    mid = float(np.median([g["norm"] for g in got]))
    worst = max(got, key=lambda g: abs(g["norm"] - mid))
    off = worst["norm"] - mid
    ok = lo <= mid <= hi and abs(off) <= spread
    who = f" ({worst['speaker']})" if worst.get("speaker") else ""
    detail = (f"voice {mid:.1f} dBFS (allowed {lo:g}…{hi:g}); line {worst['n']}{who} is {off:+.1f} dB "
              f"from the others (allowed ±{spread:g})")
    return {"ok": bool(ok), "detail": detail, "levels": [{k: v for k, v in g.items() if k != "norm"} for g in got]}
