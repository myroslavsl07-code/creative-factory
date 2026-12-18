"""Timing by code: an in-scene event is tied to a spoken word, the render turns it into seconds.

Anywhere a scene takes a time in seconds (any depth of `visual.params`, a plate's `t`, a sound's `at`,
`sheet_t`) the storyboard may say which word of the scene's line the event belongs to:

    flashT: {word: "взорвал"}                   # the start of that word
    strikeT: {word: "отрицала", shift: -0.2}    # seconds earlier (-) or later (+)
    wipeT: {word: "слышно", edge: end}          # start (default) | end of the word
    eyeT: {word: "глаза", nth: 2}               # the 2nd occurrence in the line

The word is looked up in what the voice SAYS in this scene: `voice_text` when the scene has one, else
`text` (so a number is referred to as it is spoken: «сорок», not «1949»). Matching ignores case,
punctuation and ё/е; when the exact form is not in the line, a word that begins with the given one
matches, then a word with the same stem (the ending differs). Several words («весь мир») match the
phrase: its first word gives the start, its last one the end.

Everything is resolved in one place, `resolve_scene` (a pure function: scene + the words of its line
with their times -> the same scene with plain numbers). `resolve_variant` feeds it the real word times
of a rendered voice (`timeline.json`), `estimate_words` the estimated ones before a voice exists
(`lint`, `sheet`). Plain numbers pass through untouched.
"""
from __future__ import annotations

import re

REF_KEYS = {"word", "shift", "edge", "nth"}
EDGES = ("start", "end")


class WordError(ValueError):
    """A word reference that cannot be resolved (the word is not in the line, a bad `nth`, ...)."""


def norm(word: str) -> str:
    """Lower case, ё -> е, letters and digits only."""
    return re.sub(r"[\W_]+", "", str(word).lower().replace("ё", "е"))


def is_ref(v) -> bool:
    return isinstance(v, dict) and "word" in v and set(v) <= REF_KEYS


def _near_ref(v) -> bool:
    """A dict that was meant as a word reference but has a key the resolver does not know."""
    return isinstance(v, dict) and "word" in v and bool(set(v) & (REF_KEYS - {"word"})) and not set(v) <= REF_KEYS


def spoken_of(scene: dict) -> str:
    """The text a word reference is matched against: what the voice says in this scene."""
    return str(scene.get("voice_text") or scene.get("text") or "").strip()


def _parts(scene: dict) -> list[tuple[str, object]]:
    """The places of a scene (a storyboard scene or a variant beat) that may hold event times."""
    out = []
    if isinstance(scene.get("visual"), dict) and "params" in scene["visual"]:
        out.append(("params", scene["visual"]["params"]))
    if scene.get("sfx") is not None:
        out.append(("sfx", scene["sfx"]))
    if "sheet_t" in scene:
        out.append(("sheet_t", scene["sheet_t"]))
    return out


def _walk(obj, path: str, fn):
    """A copy of `obj` with every word reference replaced by fn(ref, path)."""
    if is_ref(obj) or _near_ref(obj):
        return fn(obj, path)
    if isinstance(obj, dict):
        return {k: _walk(v, f"{path}.{k}", fn) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_walk(v, f"{path}[{i}]", fn) for i, v in enumerate(obj)]
    return obj


def has_refs(scene: dict) -> bool:
    found = []
    for name, part in _parts(scene):
        _walk(part, name, lambda ref, path: found.append(path) or 0.0)
    return bool(found)


# --- matching -----------------------------------------------------------------------------------

def _same_stem(a: str, b: str) -> bool:
    """«отрицала» ~ «отрицали»: at least 4 common first letters, at most 3 letters of ending differ."""
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n >= 4 and max(len(a), len(b)) - n <= 3


_TIERS = (lambda w, r: w == r,
          lambda w, r: len(r) >= 3 and w.startswith(r),
          _same_stem)


def find(words: list[str], word: str, nth: int = 1) -> tuple[int, int]:
    """(first, last) index in `words` (the line, word by word) of the nth occurrence of `word` (one word
    or a phrase). Exact forms first; only when there is none, words that begin with it; then same-stem
    words. Raises WordError."""
    line = [norm(w) for w in words]
    want = [t for t in (norm(x) for x in str(word).split()) if t]
    if not want:
        raise WordError(f"word reference «{word}» has no letters or digits")
    if not isinstance(nth, int) or isinstance(nth, bool) or nth < 1:
        raise WordError(f"word «{word}»: nth must be 1, 2, 3, ... (got {nth!r})")
    for same in _TIERS:
        hits = [k for k in range(len(line) - len(want) + 1)
                if all(same(line[k + j], want[j]) for j in range(len(want)))]
        if hits:
            if nth > len(hits):
                raise WordError(f"word «{word}» is said {len(hits)} time(s) in the scene's line, nth: {nth} asks for more")
            return hits[nth - 1], hits[nth - 1] + len(want) - 1
    raise WordError(f"word «{word}» is not in the scene's line «{' '.join(words)}»")


# --- the words of a line and their times --------------------------------------------------------

def _spread(text: str, start: float, end: float) -> list[dict]:
    """The words of `text` over [start, end] by their length (a word of n letters weighs n + 1)."""
    tokens = text.split()
    total = sum(len(t) + 1.0 for t in tokens) or 1.0
    out, acc = [], 0.0
    for t in tokens:
        a = start + (end - start) * acc / total
        acc += len(t) + 1.0
        out.append({"text": t, "start": a, "end": start + (end - start) * (acc - 1.0) / total})
    return out


def estimate_words(scene: dict, wps: float) -> tuple[list[dict], float]:
    """Before a voice exists: the spoken words of a scene with estimated scene-local times, and the
    estimated length of the scene (words / tempo / voice_speed + pause_after)."""
    text = spoken_of(scene)
    speech = len(text.split()) / float(wps or 2.0) / float(scene.get("voice_speed") or 1.0)
    return _spread(text, 0.0, speech), speech + float(scene.get("pause_after") or 0.0)


def scene_words(beats: list[dict], timeline: dict, i: int) -> tuple[list[dict], str]:
    """The spoken words of scene `i` with times from the start of the scene, out of a rendered voice.
    Returns (words, source): `voice` = real word times; `voice~` = the line has a `voice_text` and the
    run keeps no times of its spoken words (an old run, a cached take): they are spread over the real
    span of the line by word length."""
    start = timeline["beats"][i]["start"]
    local = lambda ws: [{"text": w["text"], "start": w["start"] - start, "end": w["end"] - start} for w in ws]
    kept = (timeline.get("spoken") or {}).get(str(i))
    if kept:
        return local(kept), "voice"
    # the caption words of this scene: by their place in the joined caption text, else by time
    pos, span = 0, (0, 0)
    for k, b in enumerate(beats):
        n = len(b["text"].strip())
        if k == i:
            span = (pos, pos + n)
        pos += n + 1
    words = timeline.get("words") or []
    mine = [w for w in words if "char" in w and span[0] <= w["char"] < span[1]]
    if len(mine) != len(beats[i]["text"].split()):
        end = timeline["beats"][i]["end"]
        mine = [w for w in words if start <= w["start"] < end]
    if not mine:
        raise WordError(f"scene {i + 1} has no words in the timeline")
    text, spoken = beats[i]["text"].strip(), spoken_of(beats[i])
    if spoken == text:
        return local(mine), "voice"
    return _spread(spoken, mine[0]["start"] - start, mine[-1]["end"] - start), "voice~"


# --- resolving ----------------------------------------------------------------------------------

def _seconds(ref: dict, words: list[dict], dur: float | None) -> tuple[float, dict]:
    if not set(ref) <= REF_KEYS:
        raise WordError(f"word reference {ref!r}: unknown key {sorted(set(ref) - REF_KEYS)} (word, shift, edge, nth)")
    edge, shift = ref.get("edge", "start"), ref.get("shift", 0.0)
    if edge not in EDGES:
        raise WordError(f"word «{ref['word']}»: edge must be start or end (got {edge!r})")
    if isinstance(shift, bool) or not isinstance(shift, (int, float)):
        raise WordError(f"word «{ref['word']}»: shift is a number of seconds (got {shift!r})")
    said = [w for w in words if norm(w["text"])]            # a dash is not a word
    a, z = find([w["text"] for w in said], ref["word"], ref.get("nth", 1))
    raw = (said[a]["start"] if edge == "start" else said[z]["end"]) + shift
    t = max(0.0, raw)
    if dur is not None:
        t = min(t, dur)
    info = {"word": ref["word"], "matched": " ".join(w["text"] for w in said[a:z + 1]), "t": round(t, 3)}
    info.update({k: ref[k] for k in ("shift", "edge", "nth") if k in ref})
    if abs(t - raw) > 1e-9:
        info["clamped_from"] = round(raw, 3)
    return round(t, 3), info


def resolve_scene(scene: dict, words: list[dict], dur: float | None = None, source: str = "voice",
                  errors: list[str] | None = None) -> tuple[dict, list[dict]]:
    """THE resolver. `scene`: a storyboard scene or a variant beat; `words`: the spoken words of its
    line, [{text, start, end}] in seconds from the scene start; `dur`: the scene length, times are
    clamped to [0, dur]. Returns (the scene with every word reference replaced by a plain number,
    the events [{path, word, matched, t, source, ...}]). A scene without references is returned as it
    is. An unresolvable reference raises WordError, or is collected into `errors` (then it becomes 0)."""
    events: list[dict] = []

    def fn(ref, path):
        try:
            t, info = _seconds(ref, words, dur)
        except WordError as e:
            if errors is None:
                raise WordError(f"{path}: {e}") from None
            errors.append(f"{path}: {e}")
            return 0.0
        events.append({"path": path, **info, "source": source})
        return t

    parts = {name: _walk(part, name, fn) for name, part in _parts(scene)}
    if not events and not errors:
        return scene, events
    out = dict(scene)
    if "params" in parts:
        out["visual"] = {**scene["visual"], "params": parts["params"]}
    for name in ("sfx", "sheet_t"):
        if name in parts:
            out[name] = parts[name]
    return out, events


def resolve_estimated(scene: dict, wps: float, dur: float | None = None,
                      errors: list[str] | None = None) -> tuple[dict, list[dict]]:
    """Before a voice exists (`lint`, `sheet`): the word's place in the line x the estimated length."""
    if not has_refs(scene):
        return scene, []
    words, est = estimate_words(scene, wps)
    return resolve_scene(scene, words, dur if dur is not None else est, "estimate", errors)


def resolve_variant(variant: dict, timeline: dict) -> tuple[dict, list[dict]]:
    """With a voice: every scene of a planned video resolved from the word times of this render.
    Returns (variant with plain numbers, events with `scene` (1-based) and `at` = second of the video).
    A variant without word references comes back as the same object."""
    beats = variant.get("beats") or []
    out, events = [], []
    hold = 0.0 if variant.get("endcard", True) else float(variant.get("hold_sec", 0.0))
    for i, (beat, t) in enumerate(zip(beats, timeline.get("beats") or [])):
        if not has_refs(beat):
            out.append(beat)
            continue
        try:
            words, source = scene_words(beats, timeline, i)
            dur = t["end"] - t["start"] + (hold if i == len(beats) - 1 else 0.0)
            beat, evs = resolve_scene(beat, words, dur, source)
        except WordError as e:
            raise WordError(f"scene {i + 1}: {e}") from None
        events += [{"scene": i + 1, **e, "at": round(t["start"] + e["t"], 3)} for e in evs]
        out.append(beat)
    if not events:
        return variant, events
    return {**variant, "beats": out + beats[len(out):]}, events


# --- lint ---------------------------------------------------------------------------------------

def hand_tuned(scene: dict, latest: float | None = None) -> list[str]:
    """Event times of a scene written as hand-tuned numbers > 0: a param whose name ends with `T` (any
    depth), a plate's `t`, a sound's `at`. A hint for `lint`, not an error. A number above `latest`
    (past the end of the scene) is a «never» mark, not a tuned time."""
    out: list[str] = []
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 and (latest is None or v <= latest)

    def walk(obj, path, in_plates=False):
        if isinstance(obj, dict):
            for k, v in obj.items():
                p = f"{path}.{k}" if path else str(k)
                if num(v) and (str(k).endswith("T") or (in_plates and k == "t")):
                    out.append(f"{p}: {v:g}")
                walk(v, p, k == "plates")
        elif isinstance(obj, list):
            for n, v in enumerate(obj):
                walk(v, f"{path}[{n}]", in_plates)

    walk((scene.get("visual") or {}).get("params") or {}, "")
    for n, cue in enumerate(scene.get("sfx") or []):
        if isinstance(cue, dict) and num(cue.get("at")):
            out.append(f"sfx[{n}].at: {cue['at']:g}")
    return out
