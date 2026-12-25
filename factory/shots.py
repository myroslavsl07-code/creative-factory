"""One continuous shot across several lines (user 20.12.2026: «пролёт — один цельный кадр», a static shot
«без фризов, без пауз, без склеек, без восстанавливаемых появлений»).

Scenes that follow each other with the same `visual.shot` (and the same template) are ONE shot: each is
still rendered as its own segment, but on the shot's clock. The scene gets `_shotT` (seconds of the shot
before it; the page adds it to t), every event time in its params moves by the same amount, what was
already on screen in the previous scene stays there (no second entrance), and a `move` written on the
first scene spans the whole shot at an even speed (`lin`), so the camera never stops at a cut.

Templates in stage2.OWN_CLOCK are left alone: their page draws the whole shot itself (factory/stage2.py).
"""
from __future__ import annotations

import copy

from . import stage2

# event times in scene params: these keys, and any key ending in «T» (the factory's convention, see word_timing)
TIME_KEYS = {"t0", "t", "t1", "at"}
ALREADY = -60.0          # «appeared long ago»
FRESH = 0.05             # an entrance at the very start of a scene (t0: 0) counts as «was there»
ENTRANCE = {"t0", "t", "onT"}
# the look of the place (vignette, lamp, ropes, the bench) is one for the whole shot: a later line inherits it
SHOT_WIDE = ("vig", "lamp", "ropes", "crate", "mode", "cam")   # the times at which an element comes on screen (a ticker's own clock is not one)


def _is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _time_key(k) -> bool:
    return isinstance(k, str) and (k in TIME_KEYS or (len(k) > 1 and k.endswith("T")))


def _shift(obj, s: float, top: bool = True):
    """Every event time in obj moved by s (in place); the camera move is placed separately."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "_shotT" or (top and k == "move"):      # a figure's own `move` (cast) does shift
                continue
            if _is_num(v) and _time_key(k):
                obj[k] = round(v + s, 4)
            elif _time_key(k) and isinstance(v, list) and all(_is_num(x) for x in v):
                obj[k] = [round(x + s, 4) for x in v]
            else:
                _shift(v, s, False)
    elif isinstance(obj, list):
        for v in obj:
            _shift(v, s, False)


def _same_thing(a, b) -> bool:
    """The previous scene already showed this element: same key, and the same `kind` if it has one."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.get("kind") == b.get("kind")
    return a is not None and b is not None and a is not False and b is not False


def _keep_on_screen(params: dict, prev: dict) -> None:
    """An element the previous scene of the shot already showed does not enter again."""
    for k, v in params.items():
        if not isinstance(v, dict) or k in ("move", "hero") or not _same_thing(v, prev.get(k)):
            continue
        for tk, tv in list(v.items()):
            if tk in ENTRANCE and _is_num(tv) and tv <= FRESH:
                v[tk] = ALREADY


def groups(beats: list[dict]) -> list[list[int]]:
    """Indexes of the beats of each shot of two or more scenes."""
    out, cur, key = [], [], None
    for i, b in enumerate(beats):
        vis = b.get("visual") or {}
        k = (vis.get("template"), vis.get("shot")) if b.get("kind") == "screen" and vis.get("shot") and not stage2.is_ours(b) else None
        if k is not None and k == key:
            cur.append(i)
        else:
            if len(cur) > 1:
                out.append(cur)
            cur, key = ([i] if k is not None else []), k
    if len(cur) > 1:
        out.append(cur)
    return out


def link(variant: dict, durations: list[float]) -> dict:
    """The variant with every multi-scene shot on one clock. `durations`: the frame-snapped length of
    each beat as the segments are cut (the last one with its hold)."""
    gs = groups(variant.get("beats") or [])
    beats = copy.deepcopy(variant.get("beats") or [])
    inside = {i for g in gs for i in g}
    for i, b in enumerate(beats):             # a one-scene fly-over also runs to the cut at an even speed
        mv = ((b.get("visual") or {}).get("params") or {}).get("move")
        if b.get("kind") == "screen" and mv and not stage2.is_ours(b) and i not in inside and i < len(durations):
            b["visual"]["params"]["move"] = {**mv, "t0": 0.0, "dur": round(durations[i], 4), "lin": True}
    if not gs:
        return {**variant, "beats": beats}
    for g in gs:
        total = sum(durations[i] for i in g)
        first = beats[g[0]]["visual"].setdefault("params", {})
        move = first.get("move")
        if move:                                  # one even move over the whole shot
            move = {**move, "t0": 0.0, "dur": round(total, 4), "lin": True}
        s, prev = 0.0, None
        for n, i in enumerate(g):
            p = beats[i]["visual"].setdefault("params", {})
            if n:
                for k in SHOT_WIDE:
                    if k not in p and k in prev:
                        p[k] = copy.deepcopy(prev[k])
                _keep_on_screen(p, prev)          # in the scene's own seconds, before the shift
                _shift(p, s)
            if move:
                p["move"] = dict(move)
            p["_shotT"] = round(s, 4)
            p["_shot"] = {"i": n, "n": len(g), "dur": round(total, 4)}
            prev = beats[i]["visual"]["params"]
            s += durations[i]
    return {**variant, "beats": beats}


def drawn(path, sb: dict) -> dict[int, dict]:
    """{scene index: {params, dur, sheet_t}} of the scenes that draw a whole shot themselves, for a still or a check of one scene:
    with the times of the voice when the episode has one (EP/voice/timeline.json)."""
    if not any(stage2.is_ours(sc) for sc in sb["scenes"]):
        return {}
    ep, out = stage2.load(path), {}
    for shot in ep["shots"]:
        for n, i in enumerate(shot["scenes"]):
            t = ep["beats"][i].get("sheet_t")
            out[i] = {"params": {**shot["params"], "_shotT": round(ep["starts"][i] - shot["T"], 4), "_shot": {**shot["params"]["_shot"], "i": n}},
                      "dur": ep["durs"][i], "sheet_t": min(float(t), ep["durs"][i]) if isinstance(t, (int, float)) else None}
    return out
