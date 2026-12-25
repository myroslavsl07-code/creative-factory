"""Shots of the template `stage2`: one page draws the whole shot (heroes move by themselves), so the phrases of
a shot are not shifted one by one (see shots.py) but given to the page as they are, each in its own seconds:

    visual.params = {_parts: [{T, dur, params, mouth, spk, season}, ...], _shotT: s, _shot: {i, n, dur}, _code: [...]}

T is the second of the shot at which the phrase begins. `expand` is called in assemble() AFTER the word references
are seconds, the lengths of the beats are frame-snapped and `_mouth` is counted (every beat of the shot keeps its
own `_mouth` in params until then). shots.link must leave the template alone: OWN_CLOCK.

The season (the line on top, the icon in the corner, the dead fingers, the clock) is written once, `season:` in the
params of a scene, and stays until another scene says something else.

The tools of an author (real times when the episode has a voice: `voice/timeline.json` next to the storyboard, else
estimated ones):

    python -m factory.stage2 check EP.yaml                      names, targets, word references, dull scenes
    python -m factory.stage2 sheet EP.yaml OUT.png [--scenes 3-6] [--n 3] [--every 0.5] [--cw 180] [--cols 12] [--cap]
    python -m factory.stage2 video EP.yaml OUT.mp4 [--scenes 3-6] [--w 540] [--fps 30] [--workers 4]
    python -m factory.stage2 cells CELLS.json OUT.png [--cols 8] [--cw 200] [--crop x,y,w,h]
    python -m factory.stage2 atlas OUT_DIR [place ...]          a place with its grid, and with a hero for the size
    python -m factory.stage2 names                              every name the engine knows
    python -m factory.stage2 graft PICTURES.yaml SCRIPT.yaml OUT.yaml   the pictures of one file on the lines of the other
"""
from __future__ import annotations

import argparse
import base64
import copy
import json
import os
import random
import re
import sys
import time
from pathlib import Path

OWN_CLOCK = {"stage2"}
TEMPLATE = "stage2"


# --- the assembly -------------------------------------------------------------------------------

def is_ours(beat: dict) -> bool:
    return (beat.get("kind") or "screen") == "screen" and (beat.get("visual") or {}).get("template") in OWN_CLOCK


def groups(beats: list[dict]) -> list[list[int]]:
    """The shots of the template: neighbours with the same `visual.shot`; a beat without one stands alone."""
    out: list[list[int]] = []
    key = None
    for i, b in enumerate(beats):
        if not is_ours(b):
            key = None
            continue
        k = (b.get("visual") or {}).get("shot")
        if out and k is not None and k == key and out[-1][-1] == i - 1:
            out[-1].append(i)
        else:
            out.append([i])
        key = k
    return out


def _is_keys(v) -> bool:
    return isinstance(v, list) and bool(v) and isinstance(v[0], list) and bool(v[0]) and isinstance(v[0][0], (int, float))


def _settled(season: dict, dur: float) -> dict:
    """The season as the next scene gets it: keys [[t, value, dur], ...] become their last value, the clock runs on."""
    s = copy.deepcopy(season)
    icon = s.get("icon")
    if isinstance(icon, dict):
        for part in (icon, icon.get("second") or {}):
            for k in ("dead", "text", "glow", "open"):
                if _is_keys(part.get(k)):
                    part[k] = part[k][-1][1]
    if isinstance(s.get("clock"), dict):
        c = s["clock"]
        for k in ("t", "stop", "show"):
            if k in c or k == "t":
                c[k] = round(float(c.get(k) or 0.0) - dur, 4)
    return s


def _merged(old: dict | None, new: dict | None) -> dict | None:
    if new is None:
        return old
    if not old:
        return copy.deepcopy(new)
    r = {**copy.deepcopy(old), **copy.deepcopy(new)}
    if isinstance(old.get("icon"), dict) and isinstance(new.get("icon"), dict) and new["icon"].get("k") in (None, old["icon"].get("k")):
        r["icon"] = {**copy.deepcopy(old["icon"]), **copy.deepcopy(new["icon"])}
    if isinstance(old.get("clock"), dict) and isinstance(new.get("clock"), dict) and "from" not in new["clock"]:
        r["clock"] = {**copy.deepcopy(old["clock"]), **copy.deepcopy(new["clock"])}
    return {k: v for k, v in r.items() if v is not None}


def _own_pictures(code: str, scenes: Path) -> list[dict]:
    """Pictures of `scenes/bg` that the own code of an episode takes by itself: the factory loads what the params name, so they are named here."""
    f = scenes / "stage2.images.json"
    known = json.loads(f.read_text(encoding="utf-8")).get("img", {}) if f.exists() else {}
    said = {a or b for a, b in re.findall(r"""["'`]([a-z][a-z0-9_]+)["'`]|\bIM\.([a-z][a-z0-9_]+)""", code)}
    return [{"img": n} for n in sorted({n.removesuffix("_2x") if n not in known else n for n in said} & set(known))]


def expand(beats: list[dict], durations: list[float], code_dir: Path | str | None = None, episode: str | None = None) -> list[dict]:
    """The beats with the params of every stage2 shot written as parts. `durations`: the length of each beat as the
    segments are cut. `code_dir`/`episode`: own code of the episode, `<code_dir>/<episode>.js`, runs before the shot is built."""
    beats = copy.deepcopy(beats)
    code: list[str] = []
    if code_dir and episode:
        f = Path(code_dir) / f"{episode}.js"
        if f.exists():
            code.append(f.read_text(encoding="utf-8"))
    own = _own_pictures(code[0], Path(code_dir).parent) if code else []
    season: dict | None = None
    of: dict[int, dict | None] = {}
    for i, b in enumerate(beats):
        if not is_ours(b):
            if season:
                season = _settled(season, durations[i])
            continue
        p = b["visual"].setdefault("params", {}) or {}
        b["visual"]["params"] = p
        season = _merged(season, p.pop("season", None))
        of[i] = copy.deepcopy(season)
        if season:
            season = _settled(season, durations[i])
    for g in groups(beats):
        parts, s = [], 0.0
        for i in g:
            p = dict(beats[i]["visual"].get("params") or {})
            mouth = p.pop("_mouth", None)
            for k in ("_shotT", "_shot", "_parts", "_code"):
                p.pop(k, None)
            parts.append({"T": round(s, 4), "dur": round(durations[i], 4), "params": p, "mouth": mouth,
                          "spk": beats[i].get("speaker") or beats[i].get("char"), "season": of.get(i)})
            s += durations[i]
        t = 0.0
        for n, i in enumerate(g):
            v = {"_parts": parts, "_shotT": round(t, 4), "_shot": {"i": n, "n": len(g), "dur": round(s, 4)}}
            if code:
                v["_code"] = code
            if own:
                v["_own"] = own
            beats[i]["visual"]["params"] = v
            t += durations[i]
    return beats


# --- the times of an episode --------------------------------------------------------------------

def _syllables(w: str) -> int:
    return len(re.findall(r"[аеёиоуыэюяaeiouy]", w.lower())) or 1


def _estimated(scene: dict, before: float | None = None) -> tuple[list[dict], float]:
    """The words of a line and the length of the scene before a voice exists (by syllables and full stops, measured on 24 voiced
    episodes). The voice is cut in the middle of the silence between two lines, so a pause is shared: half of `pause_after` stays
    in its own scene, the other half opens the next one. `before`: the pause of the scene before (None: the first scene)."""
    from . import word_timing as wt
    t, words = 0.02 if before is None else 0.18 + before / 2, []
    for w in wt.spoken_of(scene).replace("+", "").split():
        d = _syllables(w) * 0.155 + 0.095 + 0.01 * max(0, len(w) - 2 * _syllables(w))
        words.append({"text": w, "start": round(t, 3), "end": round(t + d, 3)})
        t += d + 0.006
        t += 0.28 if w[-1] in ".!?…" else 0.07 if w[-1] in ",:;—–" else 0.0
    end = words[-1]["end"] if words else 0.0
    return words, round(end + 0.24 + float(scene.get("pause_after") or 0.0) / 2, 3)


def _mouth(words: list[dict], dur: float, fps: int = 30) -> str:
    """How wide the mouth is, frame by frame, when the voice itself has not been measured."""
    n, r = round(dur * fps), random.Random(7)
    m = [0] * n
    for w in words:
        k = _syllables(w["text"])
        for s in range(k):
            a = w["start"] + (w["end"] - w["start"]) * (s + 0.15) / k
            b = w["start"] + (w["end"] - w["start"]) * (s + 0.95) / k
            peak = r.choice([5, 6, 7, 8])
            for i in range(max(0, int(a * fps)), min(n, int(b * fps) + 1)):
                u = (i / fps - a) / max(0.03, b - a)
                m[i] = max(m[i], int(peak * max(0.0, 1 - abs(2 * u - 1) ** 2)))
    return "".join(str(x) for x in m)


def load(src: Path | str) -> dict:
    """An episode ready to be drawn: {id, scenes, words, durs, starts, shots: [{scenes, T, dur, params}], errors, source}."""
    from . import word_timing as wt
    from .common import load_yaml, read_json
    src = Path(src)
    sb = load_yaml(src)
    scenes = sb["scenes"]
    timeline = read_json(src.parent / "voice" / "timeline.json") or read_json(src.with_suffix(".timeline.json"))
    if timeline and len(timeline.get("beats") or []) != len(scenes):
        print(f"! the timeline has {len(timeline.get('beats') or [])} lines, the storyboard {len(scenes)}: estimated times are used")
        timeline = None
    beats, durs, words, errors = [], [], [], []
    for i, sc in enumerate(scenes):
        before = float(scenes[i - 1].get("pause_after") or 0.0) if i else None
        if timeline:
            b = timeline["beats"]
            dur = (b[i + 1]["start"] - b[i]["start"]) if i + 1 < len(b) else b[i]["end"] - b[i]["start"] + float(sb.get("hold_sec") or 1.5)
            try:
                ws, _ = wt.scene_words(scenes, timeline, i)
            except wt.WordError as e:
                errors.append(f"scene {i + 1}: {e}")
                ws, _ = _estimated(sc, before)
        else:
            ws, dur = _estimated(sc, before)
        dur = round(round(dur * 30) / 30, 4)
        bad: list[str] = []
        sc, _ = wt.resolve_scene(sc, ws, dur, "voice" if timeline else "estimate", bad)
        errors += [f"scene {i + 1}: {e}" for e in bad]
        sc = dict(sc)
        sc["visual"] = dict(sc.get("visual") or {})
        sc["visual"]["params"] = {**(sc["visual"].get("params") or {}), "_mouth": _mouth(ws, dur)}
        beats.append(sc)
        durs.append(dur)
        words.append(ws)
    out = expand(beats, durs, scenes_dir(src) / "eps", sb.get("id"))
    starts = [round(sum(durs[:i]), 4) for i in range(len(durs))]
    shots = []
    for g in groups(beats):
        p = out[g[0]]["visual"]["params"]
        shots.append({"scenes": g, "T": starts[g[0]], "dur": p["_shot"]["dur"], "params": {k: v for k, v in p.items() if k != "_shotT"}})
    return {"id": sb.get("id"), "scenes": scenes, "beats": beats, "words": words, "durs": durs, "starts": starts, "shots": shots, "errors": errors,
            "source": "voice" if timeline else "estimate"}


CAP_COLOURS = {"master": "#7fd8ff", "double": "#a9b2c8"}


def caption_lines(words: list[dict], limit: int = 18) -> list[list[dict]]:
    """The words of a phrase cut into captions. Every sentence has captions of its own, so an answer is never read before it is
    heard, and a short word (не, а, я, за) goes with the word after it, never with the one before."""
    def size(line: list[dict]) -> int:
        return len(" ".join(w["text"] for w in line))

    def ends(w: dict) -> bool:
        return bool(re.search(r"[.!?…][»\")]*$", w["text"]))

    def short(w: dict) -> bool:
        return len(re.sub(r"\W", "", w["text"])) <= 3 and not re.search(r"[.,!?…:;]$", w["text"])

    sentences: list[list[dict]] = [[]]
    for w in words:
        sentences[-1].append(w)
        if ends(w):
            sentences.append([])
    out: list[list[dict]] = []
    for sentence in filter(None, sentences):
        line: list[dict] = []
        for w in sentence:
            if line and size(line + [w]) > limit and not (len(line) == 1 and short(line[0]) and size(line + [w]) <= limit + 4):
                rest = [line.pop()] if len(line) > 1 and short(line[-1]) else []
                out.append(line)
                line = rest
            line.append(w)
        out.append(line)
    return out


def captions(ep: dict, i: int) -> list[list]:
    """The words of scene `i` as captions: [from, to, text, colour] in seconds of the video, cut as the finished video cuts them:
    a lone dash belongs to the word before it, and a caption that would live less than 0.3 s joins its neighbour."""
    colour = CAP_COLOURS.get(ep["scenes"][i].get("speaker"), "#ffffff")
    words: list[dict] = []
    for w in ep["words"][i]:
        if words and re.fullmatch(r"[—–-]+", w["text"]):
            words[-1] = {**words[-1], "text": words[-1]["text"] + " " + w["text"], "end": w["end"]}
        else:
            words.append(w)
    lines = caption_lines(words)
    k = 0
    while len(lines) > 1 and k < len(lines):
        until = lines[k + 1][0]["start"] if k + 1 < len(lines) else lines[k][-1]["end"] + 0.12
        if until - lines[k][0]["start"] < 0.3:
            a = k if k + 1 < len(lines) else k - 1
            lines[a:a + 2] = [lines[a] + lines[a + 1]]
            k = a
        else:
            k += 1
    return [[ep["starts"][i] + line[0]["start"], ep["starts"][i] + line[-1]["end"] + 0.12,
             " ".join(w["text"] for w in line).upper().replace("Ё", "Е"), colour] for line in lines]


# --- the page -----------------------------------------------------------------------------------

def scenes_dir(near: Path | str | None = None) -> Path:
    """The folder with stage2.html: STAGE2_SCENES, else `scenes/` of the project the storyboard belongs to."""
    from .common import ROOT
    if os.environ.get("STAGE2_SCENES"):
        return Path(os.environ["STAGE2_SCENES"])
    for d in Path(near or ".").resolve().parents:
        if (d / "scenes" / f"{TEMPLATE}.html").exists():
            return d / "scenes"
    return ROOT / "projects" / "forty-millennia" / "scenes"


class Page:
    """One open page of the template with every picture the given params ask for."""

    def __init__(self, params: dict, folder: Path, dur: float = 3.0):
        self.params, self.folder, self.dur, self.said = params, folder, dur, []

    def __enter__(self):
        from .scenes import SceneRenderer, build_html
        self._r = SceneRenderer(1080, 1920, 30, {}, [self.folder])
        self._r.__enter__()
        self.page = self._r._browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        self.page.on("console", lambda m: self.said.append(m.text))
        self.page.on("pageerror", lambda e: self.said.append(f"ERROR {e}"))
        self.page.set_content(build_html(TEMPLATE, self.params, self.dur, {}, [self.folder]), wait_until="load")
        self.page.evaluate("document.fonts.ready.then(() => 1)")
        return self

    def __exit__(self, *exc):
        self.page.close()
        self._r.__exit__(*exc)

    def eval(self, js: str, arg=None):
        return self.page.evaluate(js, arg)

    def report(self) -> list[str]:
        """What the engine said, each line once."""
        seen = list(dict.fromkeys(self.said))
        self.said.clear()
        return seen


_SHEET_JS = """({ shows, cells, cols, cw, crop, back }) => {
  const ch = Math.round(cw * crop[3] / crop[2]), rows = Math.ceil(cells.length / cols), c = document.createElement("canvas");
  c.width = cols * (cw + 4); c.height = rows * (ch + 4); const x = c.getContext("2d"); x.fillStyle = "#444"; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = "high"; let cur = -1;
  cells.forEach(([k, lab, t, cap, col], i) => {
    try { if (k !== cur) { cur = k; SHOW = buildShow(shows[k].map((z) => ({ ...z }))); } drawShow(show(), t); } catch (e) { console.log("ERROR " + lab + ": " + e.message + " " + (e.stack || "").split("\\n").slice(1, 4).join("|")); }
    const X = (i % cols) * (cw + 4), Y = Math.floor(i / cols) * (ch + 4); x.imageSmoothingEnabled = cw < crop[2] * 4; x.drawImage(_cv, crop[0] * 4, crop[1] * 4, crop[2] * 4, crop[3] * 4, X, Y, cw, ch);
    if (cap) { const fs = Math.max(8, Math.round(cw * 0.056)); x.font = `${fs}px KinoPix`; x.textAlign = "center"; x.lineJoin = "round"; x.lineWidth = fs * 0.35; x.strokeStyle = "#05061a"; const yy = Y + (344 - crop[1]) / crop[3] * ch; x.strokeText(cap, X + cw / 2, yy); x.fillStyle = col || "#fff"; x.fillText(cap, X + cw / 2, yy); x.textAlign = "left"; }
    x.font = "bold 12px sans-serif"; const w = x.measureText(lab).width; x.fillStyle = "rgba(0,0,0,.85)"; x.fillRect(X, Y, w + 7, 15); x.fillStyle = "#ffef7a"; x.fillText(lab, X + 3, Y + 12);
  });
  return c.toDataURL(back || "image/png", 0.88).split(",")[1]; }"""


def _save(data: str, out: Path | str) -> None:
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(base64.b64decode(data))


def _kind(out: str) -> str:
    return "image/jpeg" if str(out).lower().endswith((".jpg", ".jpeg")) else "image/png"


def _page_params(ep: dict) -> dict:
    code = next((s["params"]["_code"] for s in ep["shots"] if s["params"].get("_code")), None)
    return {"cells_": [s["params"] for s in ep["shots"]], "place": "none", **({"_code": code} if code else {})}


def _chosen(ep: dict, rng: str | None) -> set[int]:
    n = len(ep["scenes"])
    if not rng or rng == "all":
        return set(range(n))
    out: set[int] = set()
    for part in rng.split(","):
        a, _, b = part.partition("-")
        out |= set(range(int(a) - 1, min(n, int(b or a))))
    return out


def sheet(src: str, out: str, rng: str | None = None, n: int = 3, every: float = 0.0, cw: int = 180, cols: int = 12, cap: bool = False) -> None:
    """An episode as one picture: `n` moments of every scene and the moment after every change of picture, or a frame `every` so many seconds."""
    ep = load(src)
    want, cells, t0 = _chosen(ep, rng), [], time.time()
    for k, s in enumerate(ep["shots"]):
        for i in s["scenes"]:
            if i not in want:
                continue
            d, T = ep["durs"][i], ep["starts"][i]
            if every:
                ts = [round(x * every - T, 3) for x in range(int(T / every), int((T + d) / every) + 2) if 0 <= x * every - T < d]
            else:
                ts = [d * 0.6] if n == 1 else [0.12 + (d - 0.24) * j / (n - 1) for j in range(n)]
                ts += [v["at"] + 0.08 for v in ep["beats"][i]["visual"]["params"].get("then") or []]
            caps = captions(ep, i) if cap else []
            for t in sorted(ts):
                c = next((c for c in caps if c[0] <= T + t < c[1]), None)
                cells.append([k, f"{i + 1}: {t:.2f}" + (f"  {T + t:.1f}s" if every else ""), round(T - s["T"] + t, 3), c and c[2], c and c[3]])
    with Page(_page_params(ep), scenes_dir(src)) as p:
        _save(p.eval(_SHEET_JS, {"shows": [s["params"]["_parts"] for s in ep["shots"]], "cells": cells, "cols": cols, "cw": cw, "crop": [0, 0, 270, 480], "back": _kind(out)}), out)
        said = p.report()
    print(f"{ep['id']}: {len(ep['scenes'])} scenes, {sum(ep['durs']):.1f} s ({ep['source']} times), {len(cells)} pictures, {time.time() - t0:.0f} s -> {out}")
    for e in [*ep["errors"], *said]:
        print("  !", e)


def cells(src: str, out: str, cols: int = 8, cw: int = 200, crop: str | None = None) -> None:
    """Loose pictures to try something: {"base": {params}, "dur": 3, "cells": [[label, {params over base}, t], ...]}."""
    cfg = json.loads(Path(src).read_text(encoding="utf-8"))
    base, dur = cfg.get("base") or {}, cfg.get("dur") or 3
    shows, cs = [], []
    for lab, q, t in cfg["cells"]:
        p = {**base, **q}
        cs.append([len(shows), lab, t, None, None])
        shows.append([{"T": 0, "dur": p.get("dur") or dur, "params": p, "mouth": p.get("_mouth"), "spk": p.get("_spk"), "season": p.get("season")}])
    code = cfg.get("code") and Path(cfg["code"]).read_text(encoding="utf-8")
    with Page({"cells_": shows, "place": "none", **({"_code": code} if code else {})}, scenes_dir(src), dur) as p:
        _save(p.eval(_SHEET_JS, {"shows": shows, "cells": cs, "cols": cols, "cw": cw, "crop": [float(x) for x in crop.split(",")] if crop else [0, 0, 270, 480], "back": _kind(out)}), out)
        for e in p.report():
            print("  !", e)
    print(len(cs), "pictures ->", out)


def video(src: str, out: str, rng: str | None = None, w: int = 540, fps: int = 30, workers: int = 4) -> None:
    """A silent draft with the lines as captions."""
    from .common import run_ffmpeg
    from .scenes import DRAFT264, render_many
    ep, t0 = load(src), time.time()
    want, out_, jobs = _chosen(ep, rng), Path(out), []
    tmp = out_.with_name(out_.stem + "_shots")
    tmp.mkdir(parents=True, exist_ok=True)
    for k, s in enumerate(ep["shots"]):
        if not set(s["scenes"]) & want:
            continue
        caps = [[round(c[0] - s["T"], 3), round(c[1] - s["T"], 3), c[2], c[3]] for i in s["scenes"] for c in captions(ep, i)]
        jobs.append({"template": TEMPLATE, "params": {**s["params"], "_caps": caps}, "out": tmp / f"{k:02d}.mp4", "dur": s["dur"]})
    render_many(jobs, 1080, 1920, fps, {}, [scenes_dir(src)], workers=workers, codec=DRAFT264)
    (tmp / "list.txt").write_text("".join(f"file '{j['out'].name}'\n" for j in jobs), encoding="utf-8")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", "list.txt", "-vf", f"scale={w}:-2:flags=area", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                "-pix_fmt", "yuv420p", str(out_.resolve())], cwd=tmp)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    print(f"{ep['id']}: {sum(j['dur'] for j in jobs):.1f} s of video in {time.time() - t0:.0f} s -> {out}")


# --- names and checks ---------------------------------------------------------------------------

_NAMES_JS = """() => ({ cast: Object.keys(CAST), poses: Object.keys(P2), arms: Object.keys(ARMS), acts: Object.keys(MOVES), moods: Object.keys(EMO), items: Object.keys(HOLD),
  props: Object.keys(PROPS), fx: Object.keys(FX), places: Object.keys(PLACES), light: Object.keys(LIGHT), hands: Object.keys(HSH), crowds: Object.keys(CRSET), modes: Object.keys(CRMODE), pictures: Object.keys(IM) })"""
_CAST_KEYS = set("leadA id as x gy s dir dirs pose poses emo emos keys way gait legUp hopV hopH acts look talk hold holds holdHand holdT holdRot holdS dead lead ghost in out fromT untilT wink halves openAt gloom "
                 "tears tearsFrom tearsUntil blush soft light eyesGlow shiver idle with gest beat gog gogglesOn nosword noshadow air seed armR armL flesh ord under a silh clip inside k halo edge mouth sway "
                 "open bend run v lean headk note portrait pk px py armsOff armsGone fall crack wall skew blur stare blink".split())
_SFX_KEYS = set("sound at level dur loop music_stop fade".split())
_PART = re.compile(r"^(hand|fist|palm|elbow|foot|shoulder|knee)[RLNF]$|^(head|face|mouth|eyes|eyeN|eyeF|crown|chin|ear|chest|back|belly|hip|feet|over|side)$")
_FRAMES = {"wide", "full", "knee", "mid", "close", "face", "two", "group", "on"}


def names(folder: Path, code: str = "") -> dict:
    """Everything the engine knows by name; `code`: the own things of the episode are added."""
    with Page({"place": "none"}, folder) as p:
        if code:
            p.eval("(c) => { (0, eval)(c); }", code)
        return p.eval(_NAMES_JS)


def _values(v, at: int = 1) -> list:
    """The values of a plain or a keyed field: "guard" -> ["guard"], [[0.2, "guard", 0.3]] -> ["guard"]."""
    return [k[at] for k in v if len(k) > at] if _is_keys(v) else [v]


def _check_view(p: dict, N: dict, who: dict[str, str], say) -> None:
    """One picture: its names and targets. `who`: the heroes of the shot by name."""
    place = p.get("place")
    if place and place not in N["places"]:
        say(f"no place «{place}»")

    def target(spec, where: str) -> None:
        if not isinstance(spec, str) or not spec:
            return
        n, _, part = spec.partition(".")
        if n not in who:
            say(f"{where}: no hero «{n}» in the shot (there are {', '.join(who) or 'none'})")
        elif part and not _PART.match(part):
            say(f"{where}: a hero has no part «{part}»")

    for q in p.get("cast") or []:
        nm = q.get("as") or q.get("id")
        if not q.get("id"):
            say(f"cast «{nm}»: `id` is missing")
        elif q["id"] not in N["cast"]:
            say(f"no hero «{q['id']}»")
        for k in q:
            if k not in _CAST_KEYS:
                say(f"{nm}: unknown field «{k}»")
        for field in ("pose", "poses"):
            for v in _values(q[field]) if field in q else []:
                for x in str(v).split("+"):
                    if "=" not in x and x not in N["poses"] and x not in N["arms"]:
                        say(f"{nm}: no pose «{x}»")
        for field in ("emo", "emos"):
            for v in _values(q[field]) if field in q else []:
                if v not in N["moods"]:
                    say(f"{nm}: no mood «{v}»")
        for a in q.get("acts") or []:
            if len(a) < 2 or a[1] not in N["acts"]:
                say(f"{nm}: no act «{a[1] if len(a) > 1 else a}»")
            o = a[2] if len(a) > 2 else {}
            target(o.get("on"), f"{nm}, act {a[1]}")
            if isinstance(o.get("react"), str) and o["react"] != "none" and o["react"] not in N["acts"]:
                say(f"{nm}: no react «{o['react']}»")
        for v in ([q["hold"]] if q.get("hold") else []) + [k[1] for k in q.get("holds") or [] if len(k) > 1]:
            if v and v not in N["items"]:
                say(f"{nm}: nothing called «{v}» to hold")
        look = q.get("look")
        for v in _values(look) if look is not None else []:
            if isinstance(v, str) and v not in ("cam", "up", "down", "away", "back", "side", "fwd"):
                target(v, f"{nm}, look")
        if q.get("inside") and q["inside"] not in who:
            say(f"{nm}: inside «{q['inside']}», but there is no such hero")
    cam = p.get("cam")
    for v in _values(cam) if cam is not None else []:
        if isinstance(v, str):
            k, _, w = v.partition(":")
            if k not in _FRAMES:
                say(f"camera: no framing «{k}»")
            elif k == "on":
                target(w, "camera")
            elif k != "wide" and not all(x.split(".")[0] in who for x in w.split(",")):
                say(f"camera «{v}»: no such hero in the shot (there are {', '.join(who) or 'none'})")
    for q in p.get("fx") or []:
        if q.get("k") not in N["fx"]:
            say(f"no effect «{q.get('k')}»")
        for f in ("at", "from", "to"):
            target(q.get(f), f"effect {q.get('k')}")
    for q in p.get("props") or []:
        if q.get("k") not in N["props"]:
            say(f"no thing «{q.get('k')}»")
        target(q.get("at"), f"thing {q.get('k')}")
    for q in [p["crowd"]] if isinstance(p.get("crowd"), dict) else p.get("crowd") or []:
        if q.get("k") and q["k"] not in N["crowds"]:
            say(f"no crowd «{q['k']}»")
        for m in q["mode"] if isinstance(q.get("mode"), list) else [q.get("mode")]:
            if m and m not in N["modes"]:
                say(f"crowd: no mode «{m}»")
    for q in p.get("plates") or []:
        for s in q.get("lines") or []:
            if len(s) * (q.get("size") or 48) > 980:
                say(f"plate «{s}» is wider than the frame")


_EYES_JS = """({ shows, asks }) => asks.map(([k, ts]) => { try { SHOW = buildShow(shows[k].map((z) => ({ ...z }))); return ts.map((t) => headsAt(SHOW, t)); } catch (e) { console.log("ERROR shot " + (k + 1) + ": " + e.message); return ts.map(() => null); } })"""
_STEP = 0.25


def _look(ep: dict, folder: Path, say) -> None:
    """What the eye would see: faces behind the line of the season, the icon, the captions, a plate; the speaker out of the frame; seconds in which nothing moves."""
    asks = []
    for k, s in enumerate(ep["shots"]):
        asks.append([k, [[i, j * _STEP + 0.04] for i in s["scenes"] for j in range(int((ep["durs"][i] - 0.04) / _STEP) + 1)]])
    with Page(_page_params(ep), folder) as p:
        got = p.eval(_EYES_JS, {"shows": [s["params"]["_parts"] for s in ep["shots"]],
                                "asks": [[k, [round(ep["starts"][i] - ep["shots"][k]["T"] + t, 3) for i, t in L]] for k, L in asks]})
        for e in p.report():
            if "ERROR" in e:
                say(-1, e)
    for (k, L), seen in zip(asks, got):
        season = {i: part.get("season") or {} for i, part in zip(ep["shots"][k]["scenes"], ep["shots"][k]["params"]["_parts"])}
        found: dict[tuple, list[float]] = {}
        last, still = None, 0.0
        for (i, t), v in zip(L, seen):
            if not v:
                continue
            rows = 0 if any(y < 96 for y, _ in v["plate"]) else sum(1 for _ in season[i].get("lines") or []) and 3
            spk = [m for m in (ep["words"][i] if i < len(ep["words"]) else []) if m["start"] <= t <= m["end"]]
            for h in v["heads"]:
                (x, y), r = h["face"], h["r"]
                if r < 5 or h["silh"]:
                    continue

                def over(x0, y0, x1, y1, k_=0.45):
                    return abs(x - min(max(x, x0), x1)) < k_ * r and abs(y - min(max(y, y0), y1)) < k_ * r
                if rows and over(44, 46, 226, 76):
                    found.setdefault((i, f"the head of {h['n']} is under the line on top"), []).append(t)
                if season[i].get("icon") and over(14, 85, 66, 146, 0.35) and r < 34:
                    found.setdefault((i, f"the face of {h['n']} is behind the icon"), []).append(t)
                if over(30, 327, 240, 351, 0.3):
                    found.setdefault((i, f"the face of {h['n']} is under the captions"), []).append(t)
                for py, n in v["plate"]:
                    if over(50, py - 8, 220, py + 22 * n + 4, 0.4):
                        found.setdefault((i, f"the face of {h['n']} is under the plate"), []).append(t)
                if h["talk"] and spk and not (4 < x < 266 and 4 < y < 470):
                    found.setdefault((i, f"{h['n']} speaks out of the frame"), []).append(t)
            hs = [h for h in v["heads"] if h["r"] >= 5 and not h["silh"]]
            for a in range(len(hs)):
                for b in range(a + 1, len(hs)):
                    d = ((hs[a]["face"][0] - hs[b]["face"][0]) ** 2 + (hs[a]["face"][1] - hs[b]["face"][1]) ** 2) ** 0.5
                    if d < 0.75 * max(hs[a]["r"], hs[b]["r"]):
                        found.setdefault((i, f"the faces of {hs[a]['n']} and {hs[b]['n']} lie one on the other"), []).append(t)
            if last and last[0] == i and not v["other"] and v["heads"]:
                was = {h["n"]: h["pts"] for h in last[1]["heads"]}
                go = max([abs(p[0] - q[0]) + abs(p[1] - q[1]) for h in v["heads"] for p, q in zip(h["pts"], was.get(h["n"], [])) if -20 < p[0] < 290 and -20 < p[1] < 500] or [99])
                still = still + _STEP if go < 2.4 and {h["n"] for h in v["heads"]} == set(was) else 0.0
                if still >= 1.5:
                    found.setdefault((i, "nobody moves for a second and a half"), []).append(t)
            else:
                still = 0.0
            last = (i, v)
        for (i, m), ts in found.items():
            if len(ts) >= 2 or ep["durs"][i] < 0.8 or "moves" in m:
                say(i, f"{m} ({ts[0]:.1f}" + (f"-{ts[-1]:.1f} s)" if len(ts) > 1 else " s)"))


def _bare_words(v) -> list:
    """Keys that YAML read as yes and no: on, off, yes, no without quotes."""
    if isinstance(v, dict):
        return [k for k in v if isinstance(k, bool)] + [b for q in v.values() for b in _bare_words(q)]
    return [b for q in v for b in _bare_words(q)] if isinstance(v, (list, tuple)) else []


def check(src: str) -> int:
    """Everything that can be found without eyes. Returns the number of errors."""
    ep, folder = load(src), scenes_dir(src)
    own = folder / "eps" / f"{ep['id']}.js"
    N, bad, hints = names(folder, own.read_text(encoding="utf-8") if own.exists() else ""), list(ep["errors"]), []
    talk = 0
    last_place = None
    for s in ep["shots"]:
        who: dict[str, str] = {}
        for i in s["scenes"]:
            p = ep["beats"][i]["visual"]["params"]
            for q in p.get("cast") or []:
                who.setdefault(q.get("as") or q.get("id"), q.get("id"))
            _check_view(p, N, who, lambda m, i=i: bad.append(f"scene {i + 1}: {m}"))
            if bare := _bare_words({"visual": p, "sfx": ep["beats"][i].get("sfx")}):
                bad.append(f"scene {i + 1}: a field without quotes became {bare}: write \"on\": and \"off\": in quotes")
            for v in [p, *(p.get("then") or [])]:
                if any("talk" in q for q in v.get("cast") or []) and not any(q.get("talk") for q in v.get("cast") or []) and str(ep["scenes"][i].get("speaker") or ep["scenes"][i].get("who") or "") in {str(q.get("as") or q.get("id")) for q in v.get("cast") or []}:
                    hints.append(f"scene {i + 1}: somebody has talk: 0 and nobody has talk: 1, the speaker keeps his mouth closed")
            for e in ep["beats"][i].get("sfx") or []:
                if odd := [k for k in e if k not in _SFX_KEYS]:
                    bad.append(f"scene {i + 1}: sound «{e.get('sound')}» has unknown fields {odd}: a name of a sound with a comma needs quotes")
            for v in p.get("then") or []:
                w2 = {q.get("as") or q.get("id"): q.get("id") for q in v.get("cast") or []}
                _check_view(v, N, w2, lambda m, i=i, v=v: bad.append(f"scene {i + 1}, picture at {v.get('at'):.2f}: {m}"))
                if not 0 < float(v.get("at") or 0) < ep["durs"][i]:
                    bad.append(f"scene {i + 1}: the picture at {v.get('at')} is outside the scene ({ep['durs'][i]} s)")
            ats = [0.0] + [float(v.get("at") or 0) for v in p.get("then") or []] + [ep["durs"][i]]
            for a, b in zip(ats, ats[1:]):
                if len(ats) > 2 and 0 <= b - a < 0.35:
                    hints.append(f"scene {i + 1}: the picture at {a:.2f} is seen only {b - a:.2f} s (after the last word a scene lives 0.24 + half of its pause)")
            if i == s["scenes"][0] and not p.get("place"):
                bad.append(f"scene {i + 1}: the first scene of a shot needs a place")
            place = p.get("place") or last_place
            talk = talk + 1 if ep["scenes"][i].get("talk") and place == last_place else 1 if ep["scenes"][i].get("talk") else 0
            last_place = place
            if talk > 2:
                hints.append(f"scene {i + 1}: the third talk in a row in one place")
            moves = any(q.get(k) for q in p.get("cast") or [] for k in ("acts", "way", "poses", "emos", "keys", "holds")) or p.get("then") or p.get("props") or p.get("fx") or _is_keys(p.get("cam")) and len(p["cam"]) > 1
            if ep["durs"][i] > 1.6 and not moves:
                hints.append(f"scene {i + 1}: {ep['durs'][i]} s and nothing happens in the picture")
            if ep["durs"][i] > 4.5 and not p.get("then"):
                hints.append(f"scene {i + 1}: {ep['durs'][i]} s without another picture")
            if int(ep["scenes"][i].get("cuts") or 0) > len(p.get("then") or []):
                hints.append(f"scene {i + 1}: the script asks for {ep['scenes'][i]['cuts']} change(s) of picture, there are {len(p.get('then') or [])}")
    for i, b in enumerate(ep["beats"]):
        if not is_ours(b):
            hints.append(f"scene {i + 1}: is not a stage2 scene")
    if not bad:
        _look(ep, folder, lambda i, m: (bad if i < 0 else hints).append(m if i < 0 else f"scene {i + 1}: {m}"))
    total = sum(ep["durs"])
    print(f"{ep['id']}: {len(ep['scenes'])} scenes, {len(ep['shots'])} shots, {total:.1f} s ({ep['source']} times)")
    if not 60 <= total <= 90:
        hints.append(f"the episode lasts {total:.1f} s, the plan is 60 to 90")
    for m in bad:
        print("  ERROR", m)
    for m in hints:
        print("  hint ", m)
    print("ok" if not bad else f"{len(bad)} error(s)")
    return len(bad)


def graft(pictures: str, script: str, out: str) -> int:
    """`visual`, `sfx`, `sheet_t` of PICTURES (and its `hold_sec`) go scene by scene into SCRIPT: its lines, voices and pauses stay. The lines must be the same."""
    import yaml
    from .common import load_yaml
    from .word_timing import norm
    a, b = load_yaml(pictures), load_yaml(script)
    if len(a["scenes"]) != len(b["scenes"]):
        print(f"ERROR {len(a['scenes'])} scenes with pictures, {len(b['scenes'])} in the script")
        return 1
    for i, (x, y) in enumerate(zip(a["scenes"], b["scenes"])):
        if [norm(w) for w in str(x.get("text")).split()] != [norm(w) for w in str(y.get("text")).split()]:
            print(f"ERROR scene {i + 1}: «{x.get('text')}» is not «{y.get('text')}»")
            return 1
        for k in ("visual", "sfx", "sheet_t"):
            if k in x:
                y[k] = x[k]
    if a.get("hold_sec"):
        b["hold_sec"] = a["hold_sec"]
    Path(out).write_text(yaml.safe_dump(b, allow_unicode=True, sort_keys=False, width=200, default_flow_style=None), encoding="utf-8")
    print(f"{len(b['scenes'])} scenes -> {out}")
    return 0


_ATLAS_JS = """({ n, cw }) => {
  const ch = Math.round(cw * 16 / 9), c = document.createElement("canvas"); c.width = cw * 2 + 6; c.height = ch; const x = c.getContext("2d"), k = cw / 270; x.imageSmoothingQuality = "high";
  const pic = (X, cast) => { SHOW = buildShow([{ T: 0, dur: 3, params: { place: n, cast, cam: "wide", motes: 0, push: 0 } }]); drawShow(SHOW, 1); x.drawImage(_cv, X, 0, cw, ch); };
  pic(0, []); pic(cw + 6, [{ id: "liyao", as: "a", x: 135, dir: 1 }]); const fl = SHOW.main.floor, W2 = SHOW.main.PL.w || 270; x.font = "11px sans-serif";
  for (let a = 30; a < 270; a += 30) { x.fillStyle = "rgba(255,255,255,.24)"; x.fillRect(a * k, 0, 1, ch); x.fillStyle = "#fff"; x.fillText(a, a * k + 1, ch - 3); }
  for (let a = 20; a < 480; a += 20) { x.fillStyle = a % 40 ? "rgba(255,255,255,.10)" : "rgba(255,255,255,.24)"; x.fillRect(0, a * k, cw, 1); if (a % 40 === 0) { x.fillStyle = "#fff"; x.fillText(a, 2, a * k - 2); } }
  x.fillStyle = "#ff3b62"; x.fillRect(0, fl * k, cw, 1.5); x.fillStyle = "#000"; x.fillRect(0, 0, 190, 17); x.fillStyle = "#ffef7a"; x.font = "bold 12px sans-serif"; x.fillText(`${n}   floor ${fl}   width ${W2}`, 4, 13);
  return c.toDataURL("image/jpeg", 0.86).split(",")[1]; }"""


def atlas(out: str, places: list[str], cw: int = 380) -> None:
    folder = scenes_dir()
    places = places or names(folder)["places"]
    for k in range(0, len(places), 10):
        with Page({"cells_": [{"place": n} for n in places[k:k + 10]], "place": "none"}, folder) as p:
            for n in places[k:k + 10]:
                _save(p.eval(_ATLAS_JS, {"n": n, "cw": cw}), Path(out) / f"{n}.jpg")
            for e in p.report():
                print("  !", e)
    print(len(places), "places ->", out)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="factory.stage2", description="tools of the template stage2")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("ep")
    c = sub.add_parser("sheet")
    c.add_argument("ep")
    c.add_argument("out")
    c.add_argument("--scenes")
    c.add_argument("--n", type=int, default=3)
    c.add_argument("--every", type=float, default=0.0)
    c.add_argument("--cw", type=int, default=180)
    c.add_argument("--cols", type=int, default=12)
    c.add_argument("--cap", action="store_true")
    c = sub.add_parser("video")
    c.add_argument("ep")
    c.add_argument("out")
    c.add_argument("--scenes")
    c.add_argument("--w", type=int, default=540)
    c.add_argument("--fps", type=int, default=30)
    c.add_argument("--workers", type=int, default=4)
    c = sub.add_parser("cells")
    c.add_argument("json")
    c.add_argument("out")
    c.add_argument("--cols", type=int, default=8)
    c.add_argument("--cw", type=int, default=200)
    c.add_argument("--crop")
    c = sub.add_parser("atlas")
    c.add_argument("out")
    c.add_argument("places", nargs="*")
    c.add_argument("--cw", type=int, default=380)
    sub.add_parser("names")
    c = sub.add_parser("graft")
    c.add_argument("pictures")
    c.add_argument("script")
    c.add_argument("out")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return 1 if check(a.ep) else 0
    if a.cmd == "sheet":
        sheet(a.ep, a.out, a.scenes, a.n, a.every, a.cw, a.cols, a.cap)
    elif a.cmd == "video":
        video(a.ep, a.out, a.scenes, a.w, a.fps, a.workers)
    elif a.cmd == "cells":
        cells(a.json, a.out, a.cols, a.cw, a.crop)
    elif a.cmd == "atlas":
        atlas(a.out, a.places, a.cw)
    elif a.cmd == "graft":
        return graft(a.pictures, a.script, a.out)
    elif a.cmd == "names":
        for k, v in names(scenes_dir()).items():
            print(f"{k} ({len(v)}): {' '.join(v)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
