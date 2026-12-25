"""Is the stress on the right vowel? Whisper writes the same word however it is stressed, so the words alone do not tell.

The line is said by another, obedient voice (ESpeech: a `+` before a vowel is a stress) once right and once with every wrong stress. What
Whisper's encoder makes of the take is laid over each of them (`lay`): under every word the nearest sample wins. Only numpy: the models
are given by qwen_say.py (the ear) and stress_refs.py (the samples), the tests give their own.
"""
from __future__ import annotations

import re

import numpy as np

VOWELS = "аеёиоуыэюя"
HZ = 50.0                       # frames of Whisper's encoder in a second


def marks(s: str) -> list[tuple[str, int, int | None]]:
    """«взрыв+ается» -> [(word without the mark, how many vowels, which one is stressed or None)]"""
    out = []
    for w in s.split():
        q = re.sub(r"[^а-яё+]", "", w.lower())
        n, k = 0, None
        for i, ch in enumerate(q):
            if ch in VOWELS:
                if q[max(0, i - 1):i] == "+":
                    k = n
                elif ch == "ё" and k is None and "+" not in q:
                    k = n
                n += 1
        out.append((q.replace("+", ""), n, 0 if k is None and n == 1 else k))
    return out


def put(w: str, k: int) -> str:
    """the word with the mark before its k-th vowel"""
    w, n = w.replace("+", ""), 0
    for i, ch in enumerate(w):
        if ch.lower() in VOWELS:
            if n == k:
                return w[:i] + "+" + w[i:]
            n += 1
    return w


def variants(marked: str) -> list[dict]:
    """[{said, stress: the stressed vowel of every word}]: the right one first, then every word moved by one vowel, by two, ..."""
    M, W, out = marks(marked), marked.split(), []
    for j in range(max([n for _, n, _ in M] + [1])):
        said, st = [], []
        for w, (_, n, k) in zip(W, M):
            kk = k if k is None or n < 2 or j == 0 or j >= n else (k + j) % n
            said.append(w if kk == k else put(w.replace("ё", "е").replace("Ё", "Е"), kk))
            st.append(kk)
        out.append({"said": " ".join(said), "stress": st})
    return out


def checked(marked: str) -> list[int]:
    """the words that can be stressed wrong"""
    return [i for i, (_, n, k) in enumerate(marks(marked)) if n > 1 and k is not None]


def _lay(C):
    n, m = C.shape
    D = np.full((n + 1, m + 1), 1e18)
    D[0, 0] = 0.0
    P = np.zeros((n + 1, m + 1), np.int8)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            a, b, c = D[i - 1, j - 1], D[i - 1, j] + 0.10, D[i, j - 1] + 0.10
            if a <= b and a <= c:
                D[i, j], P[i, j] = a + C[i - 1, j - 1], 0
            elif b <= c:
                D[i, j], P[i, j] = b + C[i - 1, j - 1], 1
            else:
                D[i, j], P[i, j] = c + C[i - 1, j - 1], 2
    out = []
    i, j = n, m
    while i > 0 and j > 0:
        out.append((i - 1, j - 1))
        p = P[i, j]
        if p == 0:
            i, j = i - 1, j - 1
        elif p == 1:
            i -= 1
        else:
            j -= 1
    return out


_FAST = None


def lay(A: np.ndarray, B: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Two sounds laid over each other: (path [[frame of a, frame of b]], the distance along it)."""
    global _FAST
    if _FAST is None:
        try:
            import numba
            _FAST = numba.njit(cache=False)(_lay)
        except ImportError:
            _FAST = _lay
    C = (1 - A @ B.T).astype(np.float64)
    P = np.array(_FAST(C))
    return P, C[P[:, 0], P[:, 1]]


def margins(marked: str, words: list, take: np.ndarray, samples: list[dict]) -> dict[int, float]:
    """{word: how much nearer the right stress is than the nearest wrong one; below 0 = it is said wrong}.
    words: [(start, end)] of the take; take: its frames; samples: [{stress, feats}]"""
    M, got = marks(marked), {}
    for s in samples:
        P, c = lay(take, s["feats"])
        x = P[:, 0] / HZ
        for i in checked(marked):
            a, b = words[i]
            m = (x >= a - 0.02) & (x <= b + 0.02)
            if m.any():
                k = s["stress"][i]
                got.setdefault(i, {})[k] = min(got.get(i, {}).get(k, 9.0), float(c[m].mean()))
    return {i: round(min(v for k, v in q.items() if k != M[i][2]) - q[M[i][2]], 4) for i, q in got.items() if M[i][2] in q and len(q) > 1}
