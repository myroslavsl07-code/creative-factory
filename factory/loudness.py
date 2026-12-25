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


def _frames_db(x: np.ndarray, n: int) -> np.ndarray:
    frames = np.asarray(x[:len(x) // n * n], dtype=np.float64).reshape(-1, n)
    return 10 * np.log10(np.maximum((frames ** 2).mean(axis=1), 1e-14))


def cleaned(x: np.ndarray, sr: int, low_hz: float = 70.0, depth_db: float = 30.0, hold: float = 0.05) -> np.ndarray:
    """A take with only the voice left in it. Not an effect: the speech itself is not touched.
    1. The rumble below the voice (under ~70 Hz) is removed.
    2. The hiss a voice model leaves in its pauses is turned down by 30 dB, with soft edges and 50 ms kept
       around every word. Each bought voice has its own hiss (measured 16.12.2026: -50...-59 dBFS, one
       voice mostly below 40 Hz), and between two speakers the track is digital silence: without this the
       background switches on and off with every line, and it is heard in headphones."""
    x = np.asarray(x, dtype=np.float32)
    speech = active_db(x, sr)
    if speech is None or len(x) < sr // 10:
        return x
    spec = np.fft.rfft(x.astype(np.float64))
    f = np.fft.rfftfreq(len(x), 1 / sr)
    lo = low_hz * 0.4                                   # a raised-cosine slope from 0 at 28 Hz to 1 at 70 Hz
    spec *= np.where(f <= lo, 0.0, np.where(f >= low_hz, 1.0, 0.5 - 0.5 * np.cos(np.pi * (f - lo) / (low_hz - lo))))
    y = np.fft.irfft(spec, len(x))
    n = max(1, int(sr * 0.01))
    db = _frames_db(y, n)
    heard = db[db > -100.0]
    if not len(heard):
        return y.astype(np.float32)
    # a pause is what lies near the take's own floor: never anything within 30 dB of the speech, and
    # always what is 50 dB under it (a clean take has a floor too low to find by itself)
    gate = min(max(float(np.percentile(heard, 10)) + 8.0, speech - 50.0), speech - 30.0)
    is_open = db >= gate
    k = max(1, int(hold / 0.01))
    is_open = np.convolve(is_open.astype(np.float64), np.ones(2 * k + 1), mode="same") > 0      # keep word edges
    floor = 10 ** (-depth_db / 20)
    gain = np.repeat(np.where(is_open, 1.0, floor), n)
    gain = np.concatenate([gain, np.full(len(y) - len(gain), gain[-1] if len(gain) else 1.0)])
    r = max(1, int(sr * 0.02))
    gain = np.convolve(np.pad(gain, r, mode="edge"), np.ones(2 * r + 1) / (2 * r + 1), mode="valid")   # 20 ms glides
    return (y * gain).astype(np.float32)


def noise_check(x: np.ndarray, sr: int, below: float, edge: float = 0.1) -> dict | None:
    """QA: is there a background in the pauses? Measured in the middle of every pause of 0.3 s or longer
    that is not digital silence (0.1 s from each word is left out: a word fades, that is not noise). The
    pauses must lie at least `below` dB under the speech. None when there is no speech or no such pause."""
    speech = active_db(x, sr)
    if speech is None:
        return None
    db = _frames_db(x, max(1, int(sr * 0.01)))
    low, k, mids, start = db < speech - 30.0, int(edge / 0.01), [], None
    for i, v in enumerate(list(low) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= 3 * k:
                mids.append(db[start + k:i - k])
            start = None
    mids = np.concatenate(mids) if mids else np.zeros(0)
    mids = mids[mids > -135.0]                 # digital silence (the gap put between two lines) is not a pause of a take
    if len(mids) < 5:
        return None
    gap = speech - float(np.median(mids))
    return {"ok": bool(gap >= below), "noise_db": round(float(np.median(mids)), 1),
            "detail": f"the pauses are {gap:.0f} dB under the voice (at least {below:g}): "
                      + ("clean" if gap >= below else "a background is heard in headphones")}


def limited(x: np.ndarray, sr: int, peak: float = 0.97, win: float = 0.004) -> np.ndarray:
    """Peaks over `peak` turned down by a smooth gain around them (no clipping); the rest is untouched."""
    x = np.asarray(x, dtype=np.float32)
    if not len(x) or float(np.abs(x).max()) <= peak:
        return x
    n = max(1, int(sr * win))
    need = np.minimum(1.0, peak / np.maximum(np.abs(x), 1e-9))
    pad = np.pad(need, 2 * n, constant_values=1.0)
    low = np.lib.stride_tricks.sliding_window_view(pad, 2 * n + 1).min(axis=1)       # hold the lowest gain +-win
    gain = np.convolve(low, np.ones(2 * n + 1) / (2 * n + 1), mode="valid")
    return (x * gain).astype(np.float32)


def leveled(x: np.ndarray, sr: int, target_db: float = TARGET_DB, offset_db: float = 0.0, peak: float = 0.97) -> np.ndarray:
    """`x` at the target level (+ the line's own offset). A peaky voice does not stay quiet because of a few
    sharp peaks (22.12.2026: lines 3-5 dB under the others): only those peaks are turned down (`limited`)."""
    now = active_db(x, sr)
    if now is None:
        return x
    gain = 10 ** ((target_db + offset_db - now) / 20)
    top = float(np.abs(x).max())
    gain = min(gain, peak / top * 10 ** (8.0 / 20))          # at most 8 dB is ever taken off a peak
    return limited(x * gain, sr, peak)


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
