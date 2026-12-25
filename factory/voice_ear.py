"""How a take of a voice sounds, in numbers, and how to cut it to a video. Only numpy, no models: qwen_say.py gives it Whisper and
the voice print as functions, the tests give it their own.

    judge   - every word there? the same person? a living melody? a sane length?
    words   - when every word of the script is said: Whisper's words laid over the script letter by letter, the edges put on the sound
    tight   - pauses inside a line cut to what its punctuation asks for (a voice model likes to think for a second between two words)
"""
from __future__ import annotations

import re

import numpy as np

try:
    from translit import number_words, to_cyrillic            # run as a script: factory/ is on sys.path
except ImportError:
    from factory.translit import number_words, to_cyrillic

PAUSE = {"…": 0.50, ".": 0.34, "!": 0.32, "?": 0.32, ",": 0.17, ":": 0.26, ";": 0.26, "—": 0.24}      # longest pause after a word, s
HUSH = 0.20                                                   # and where there is no mark: a breath between two parts of a phrase, not a stall


def letters(s: str) -> str:
    s = re.sub(r"(\d{1,2})[:.](\d{2})(?!\d)", r"\1 \2", s)                                  # Whisper writes «тринадцать двадцать семь» as 13:27
    s = re.sub(r"\d{1,6}", lambda m: " " + number_words(int(m.group())) + " ", s.replace("+", ""))
    return re.sub(r"[^а-я]", "", to_cyrillic(s).replace("ё", "е"))


def _pairs(s: str) -> str:
    """a four-digit number read as two pairs: 1327 -> 13 27"""
    return re.sub(r"(?<!\d)(\d{2})(\d{2})(?!\d)", r"\1 \2", s)


def path(a: str, b: str) -> list[int | None]:
    """For every letter of `a` the index of its letter in `b` (None = not heard): the cheapest edit."""
    n, m = len(a), len(b)
    D = np.zeros((n + 1, m + 1), np.int32)
    D[:, 0], D[0] = np.arange(n + 1), np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j - 1] + (a[i - 1] != b[j - 1]), D[i - 1, j] + 1, D[i, j - 1] + 1)
    out, i, j = [None] * n, n, m
    while i and j:
        if D[i, j] == D[i - 1, j - 1] + (a[i - 1] != b[j - 1]):
            out[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif D[i, j] == D[i - 1, j] + 1:
            i -= 1
        else:
            j -= 1
    return out


def text_score(text: str, heard: str) -> tuple[float, str]:
    """(share of the letters heard in order, the reading of `heard` that fits best)."""
    a, best = letters(text), (0.0, heard)
    for h in {heard, _pairs(heard)}:
        b = letters(h)
        if a and b:
            p = path(a, b)
            best = max(best, (sum(j is not None and a[i] == b[j] for i, j in enumerate(p)) / max(len(a), len(b)), h))
    return best


def loud(x: np.ndarray, sr: int, hop: float = 0.01) -> np.ndarray:
    """dB of every 10 ms (a 20 ms window)."""
    n, w = int(sr * hop), int(sr * 0.02)
    c = np.cumsum(np.concatenate([[0.0], np.asarray(x, np.float64) ** 2]))
    i = np.arange(0, len(x), n)
    a, b = np.maximum(0, i - w // 2), np.minimum(len(x), i + w // 2)
    return 10 * np.log10((c[b] - c[a]) / np.maximum(1, b - a) + 1e-12)


def _off_the_pause(W: list[str], S: list[str], out: list, on: np.ndarray) -> None:
    """Whisper likes to put the end of a drawn-out word into the next one («Это-о… мне?»), so a word seems to have a pause in it. A word has
    none (a stop like «т» is shorter than 0.15 s): the piece on one side of the silence belongs to the neighbour, the one that leaves the word nearer
    to its usual length. Short words («и», «а», «я») lean on what follows them."""
    for i, o in enumerate(out):
        if "-" in W[i].strip("-—") or not S[i]:
            continue
        a, b = int(o[0] * 100) + 2, int(o[1] * 100) - 2
        k = np.flatnonzero(np.concatenate([[True], on[a:b], [True]])) if b > a else np.zeros(1)
        d = np.diff(k)
        if not len(d) or d.max() < 11:
            continue
        j = int(d.argmax())
        g0, g1 = (a + k[j]) / 100, (a + k[j + 1] - 1) / 100
        left, right, usual = g0 - o[0], o[1] - g1, 0.07 * len(S[i]) + 0.06
        if g1 - g0 < (0.10 if min(left, right) < 0.07 else 0.15):
            continue
        cost = {"keep": 2.2 * (g1 - g0 - 0.06) + 0.2 * (min(left, right) < 0.07), "after": abs(right - usual) if i else 9.0,
                "before": abs(left - usual) + (0.15 if len(S[i]) < 3 else 0.0) if i < len(out) - 1 else 9.0}
        pick = min(cost, key=cost.get)
        if pick == "after":
            out[i - 1][1], o[0] = max(out[i - 1][1], g0), g1
        elif pick == "before":
            o[1], out[i + 1][0] = g0, min(out[i + 1][0], g1)


def words(text: str, chunks: list, x: np.ndarray, sr: int) -> list[tuple[float, float]]:
    """[(start, end)] of every word of `text` split by spaces. chunks: [[heard word, start, end], ...]"""
    dur, H, T = len(x) / sr, "", []
    for word, a, b in chunks:
        q = letters(_pairs(word) if letters(_pairs(word)) in letters(text) else word)
        a, b = min(float(a or 0), dur), min(float(b if b is not None else dur), dur)
        T += [(a + (b - a) * i / len(q), a + (b - a) * (i + 1) / len(q)) for i in range(len(q))]
        H += q
    S = [letters(w) for w in text.split()]
    P, out, k = path("".join(S), H) if H else [], [], 0
    E = loud(x, sr)
    on = E > max(E.max() - 38, -62)
    for s in S:
        idx = [p for p in P[k:k + len(s)] if p is not None]
        k += len(s)
        out.append([T[idx[0]][0], T[idx[-1]][1]] if idx else None)
    for i, o in enumerate(out):                                       # what was not heard lies between its neighbours
        if o is None:
            a = next((out[j][1] for j in range(i - 1, -1, -1) if out[j]), 0.0)
            b = next((out[j][0] for j in range(i + 1, len(out)) if out[j]), dur)
            out[i] = [a, max(a, b) if S[i] else a]
    for i, o in enumerate(out):                                       # no silence inside a word at its edges
        z = np.flatnonzero(on[int(o[0] * 100):int(np.ceil(o[1] * 100))]) if S[i] and o[1] - o[0] >= 0.04 else []
        if len(z):
            a = int(o[0] * 100)
            o[0], o[1] = max(o[0], (a + z[0]) / 100 - 0.01), min(o[1], (a + z[-1] + 1) / 100 + 0.02)
    _off_the_pause(text.split(), S, out, on)
    for i in range(1, len(out)):
        out[i][0] = max(out[i][0], out[i - 1][0])
        out[i][1] = max(out[i][1], out[i][0])
        out[i - 1][1] = min(out[i - 1][1], max(out[i][0], out[i - 1][0]))
    return [(round(float(a), 3), round(float(b), 3)) for a, b in out]


def pitch(x: np.ndarray, sr: int, lo: float = 60.0, hi: float = 600.0) -> np.ndarray:
    """Hz of every 10 ms, 0 where the voice does not sing (whisper, hiss, silence): the peak of the normalised autocorrelation."""
    n, h = int(sr * 0.04), int(sr * 0.01)
    if len(x) < 2 * n:
        return np.zeros(0)
    F = np.lib.stride_tricks.sliding_window_view(np.asarray(x, np.float64), n)[::h]
    e = np.sqrt((F ** 2).mean(1))
    W = np.hanning(n)
    F = (F - F.mean(1, keepdims=True)) * W
    m = 1 << int(np.ceil(np.log2(2 * n)))
    r = np.fft.irfft(np.abs(np.fft.rfft(F, m)) ** 2, m)[:, :n]
    w = np.fft.irfft(np.abs(np.fft.rfft(W, m)) ** 2, m)[:n]
    a, b = int(sr / hi), min(n - 2, int(sr / lo))
    q = r / (r[:, :1] + 1e-12) / (w / w[0] + 1e-3)
    q = q[:, :b + 2]
    s = q[:, a:b] - 0.06 * np.log2(np.arange(a, b) / a)                 # of two equal peaks the shorter period is the voice
    k = s.argmax(1) + a
    v = np.take_along_axis(q, k[:, None], 1)[:, 0]
    return np.where((v > 0.55) & (e > max(e.max() * 0.03, 1e-3)), sr / k, 0.0)


def melody(x: np.ndarray, sr: int) -> dict:
    """pitch (Hz, the middle), range (semitones between its low and high tenth of a tenth), voiced (share of the speech that sings)."""
    f = pitch(x, sr)
    v = f[f > 0]
    if len(v) < 10:
        return {"pitch": 0.0, "range": 0.0, "voiced": 0.0}
    st = 12 * np.log2(v / np.median(v))
    E = loud(x, sr)
    return {"pitch": float(np.median(v)), "range": float(np.percentile(st, 95) - np.percentile(st, 5)), "voiced": float(len(v) / max(1, (E > E.max() - 32).sum()))}


def shape(x: np.ndarray, sr: int) -> dict:
    """body (s of speech from its first sound to the last), gap (the longest silence inside), bare (0-1: it starts in the middle of a sound)."""
    E = loud(x, sr)
    z = np.flatnonzero(E > max(E.max() - 36, -60))
    if not len(z):
        return {"body": 0.0, "gap": 0.0, "bare": 0.0}
    return {"body": (z[-1] - z[0] + 1) / 100, "gap": max(0, int(np.diff(z).max(initial=1)) - 1) / 100,
            "bare": float(np.clip((E[0] - E.max() + 30) / 15, 0, 1))}


def _unit(v, mean) -> np.ndarray:
    v = np.asarray(v, np.float64) - mean
    return v / (np.linalg.norm(v) + 1e-9)


def print_of(prints, voice: dict) -> dict:
    """The voice print a hero is compared with: {mean: the middle of all voices, own: his}. `voice["prints"]` (npz) or made from the sample."""
    from pathlib import Path
    f = Path(voice.get("prints") or "")
    if f.is_file():
        z = np.load(f)
        return {"mean": z["mean"], "own": z["own"]}
    import soundfile as sf
    x, _ = sf.read(voice["wav"], dtype="float32")
    p = np.asarray(prints(x), np.float64)
    return {"mean": np.zeros_like(p), "own": p}


def value(t: dict) -> float:
    """One number to choose by. Wrong words outweigh everything; then whose voice it is; then how alive it is; then the pace."""
    rate = t["letters"] / max(0.3, t["body"])
    return (-120 * max(0.0, 0.985 - t["text"]) + 5.0 * t["like"] + 0.07 * min(t["range"], 17) + 1.2 * min(t["voiced"], 0.5)
            - 0.35 * max(0.0, 9.0 - rate) - 0.25 * max(0.0, rate - 19) - 1.2 * max(0.0, t["gap"] - 0.75) - 0.6 * t.get("bare", 0.0)
            - 0.12 * min(12.0, max(0.0, -12.0 - t.get("faint", 0.0))))


def judge(x: np.ndarray, sr: int, text: str, voice: dict, hear, prints) -> dict:
    h = hear(x)
    sc, heard = text_score(text, h["text"])
    p = voice["print"]
    t = {"wav": x, "text": round(float(sc), 4), "heard": heard, "letters": len(letters(text)), "words": words(text, h["chunks"], x, sr),
         "like": float(_unit(prints(x), p["mean"]) @ _unit(p["own"], p["mean"])), **melody(x, sr), **shape(x, sr)}
    t["faint"] = round(min((v for v in word_levels(x, sr, text, t["words"]) if v is not None), default=0.0), 1)      # the quietest word, dB
    return {**t, "value": round(value(t), 3)}


def word_levels(x: np.ndarray, sr: int, text: str, ws: list) -> list[float | None]:
    """dB of every word against the loudest one, by its louder half; None for a word of one or two letters (it leans on its neighbour)."""
    out = []
    for w, (a, b) in zip(text.split(), ws):
        q = np.sort(np.asarray(x[int(a * sr):int(b * sr) + 1], np.float64) ** 2)
        out.append(10 * float(np.log10(q[-max(1, len(q) // 2):].mean() + 1e-12)) if len(letters(w)) > 2 and len(q) > sr // 50 else None)
    top = max((v for v in out if v is not None), default=0.0)
    return [None if v is None else v - top for v in out]


def even(x: np.ndarray, sr: int, text: str, ws: list, floor: float = -8.0, most: float = 6.0) -> np.ndarray:
    """What a sound engineer's hand does on the fader: a word let fall at the end of a phrase is raised to 8 dB under the loudest one
    (by 6 dB at most, with soft slopes), or a phone swallows it. Nothing is turned down; a whispered line is quiet as a whole and stays so."""
    v = word_levels(x, sr, text, ws)
    t, g = [], []
    for (a, b), d in zip(ws, v):
        if d is not None:
            k = float(np.clip(floor - d, 0.0, most))
            t += [a, max(a + 0.01, b)]
            g += [k, k]
    if not g or max(g) < 0.3:
        return x
    n = int(sr * 0.06)
    c = np.interp(np.arange(len(x)) / sr, np.maximum.accumulate(np.array(t) + np.arange(len(t)) * 1e-6), g)
    c = np.convolve(np.pad(c, n // 2, mode="edge"), np.ones(n) / n, "same")[n // 2:n // 2 + len(x)]
    return (np.asarray(x, np.float64) * 10 ** (c / 20)).astype(np.float32)


def pause_after(word: str, limits: dict | None = None) -> float:
    w = re.sub(r"[»\")]+$", "", word)
    lim = {**PAUSE, **(limits or {})}
    return next((lim[c] for c in ("…", "?", "!", ".", ",", ":", ";", "—") if w.endswith(c)), HUSH)


def tight(x: np.ndarray, sr: int, text: str, ws: list, limits: dict | None = None, lead: float = 0.03, tail: float = 0.10) -> tuple[np.ndarray, list]:
    """The take without its idle time: silence before the first word and after the last one, and what a pause between two words has over
    its punctuation. Only silence is cut (8 ms fades), no sound is touched. Returns (sound, word times)."""
    x, W = np.asarray(x, np.float32), text.split()
    E = loud(x, sr)
    on = E > max(E.max() - 40, -62)
    z = np.flatnonzero(on)
    if not len(z) or len(ws) != len(W):
        return x, [tuple(w) for w in ws]
    cut = [(0.0, max(0.0, z[0] / 100 - lead))]
    for i in range(len(W) - 1):
        a, b = int(ws[i][0] * 100), int(ws[i + 1][1] * 100)               # the longest silence from this word to the end of the next
        q = np.concatenate([[True], on[a:b], [True]])
        k = np.flatnonzero(q)
        d = np.diff(k)
        if not len(d) or d.max() < 4:
            continue
        j = int(d.argmax())
        s0, s1 = (a + k[j]) / 100, (a + k[j + 1] - 1) / 100               # silence s0..s1
        if s0 < ws[i][1] - 0.22 or s0 > ws[i + 1][0] + 0.12 or s0 < cut[-1][1]:       # a stop inside a word («т» in «этот») is not a pause
            continue
        over = (s1 - s0) - pause_after(W[i], limits)
        if over > 0.03:
            m = (s0 + s1) / 2 + 0.02
            cut.append((max(s0 + 0.03, m - over / 2), min(s1 - 0.02, m + over / 2)))
    cut.append((min(len(x) / sr, (z[-1] + 1) / 100 + tail), len(x) / sr))
    keep, t, f = [], 0.0, int(sr * 0.008)
    for a, b in cut:
        if b - a <= 0.001 and a < len(x) / sr and a > 0:
            continue
        if a > t:
            p = x[int(t * sr):int(a * sr)].copy()
            if len(p) > 2 * f:
                p[:f] *= np.linspace(0, 1, f, dtype=np.float32)
                p[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
            keep.append(p)
        t = max(t, b)

    def at(v: float) -> float:
        return v - sum(max(0.0, min(v, b) - a) for a, b in cut if v > a)
    y = np.concatenate(keep) if keep else x
    return y, [(round(at(a), 3), round(max(at(a) + 0.02, at(b)), 3)) for a, b in ws]


def faster(x: np.ndarray, sr: int, ws: list, speed: float) -> tuple[np.ndarray, list]:
    """`voice_speed`: the same pitch, another tempo (ffmpeg rubberband/atempo is not needed for a few per cent: overlap-add)."""
    if abs(speed - 1.0) < 0.01:
        return x, ws
    n, h = int(sr * 0.03), int(sr * 0.015)
    s = int(sr * 0.008)
    out, w, pos, last = np.zeros(int(len(x) / speed) + 2 * n), np.hanning(2 * h)[:n] if False else np.hanning(n), 0, None
    norm = np.zeros_like(out)
    k = 0
    while True:
        a = int(k * h * speed)
        if a + n + s >= len(x):
            break
        if last is not None:                                          # the frame that continues the last one best
            want = x[last + h:last + h + n]
            lo = max(0, a - s)
            c = [float(want @ x[j:j + n]) if len(want) == n and j + n <= len(x) else -1e9 for j in range(lo, a + s, 8)]
            a = lo + 8 * int(np.argmax(c))
        out[k * h:k * h + n] += x[a:a + n] * w
        norm[k * h:k * h + n] += w
        last, k = a, k + 1
    m = k * h
    return (out[:m] / np.maximum(norm[:m], 1e-3)).astype(np.float32), [(round(a / speed, 3), round(b / speed, 3)) for a, b in ws]
