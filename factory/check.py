"""Picture checks by code: what a reviewer used to find by eye on the storyboard sheet.

`factory check EP/storyboard.yaml` opens every scene on its live page (the same headless Chromium and the
same `window.renderAt(t)` the render uses, several browsers at once), looks at the frames and at what the
scene says it drew, and prints one line per finding:

    scene 21 [vela.html] important: a straight vertical edge over the full frame height, x 842 px

Three things are read from a scene:
- the frames: a few full-size stills, and (with `--t all`) the whole scene at a low resolution, one frame
  every `scan_step` seconds: black, empty, frozen and jumping pictures, the end of the drawn world;
- the plates the scene drew: `.plt` DOM plates and the canvas plate helpers in PLATE_FUNCS report their
  real boxes, so a plate out of the frame or under the captions is measured, not estimated;
- `window.sceneBoxes(t)`, an optional hook of a template (docs/storyboard.md): the hero box, the feet and
  floor lines, every text with the object it belongs to.

What `lint` already knows (digits on a plate, a plate in the caption band by its params, Latin in the
voice, a shot held too long) is taken from `lint`, not checked again.

What code cannot see stays with the reviewers: whether a body is whole, a face reads, light is a gradient,
a pose has weight, the picture shows what the line says. See `NOT_CHECKED`.
"""
from __future__ import annotations

import io
import queue
import re
import threading
from pathlib import Path

import numpy as np
from PIL import Image

from . import project, storyboard
from .common import library, load_config, load_theme

# Every threshold of the checks. Levels are luminance 0..255; "low-res" is the scan frame (frame / 5).
# Calibrated 17.12.2026 on neon-facts-1940s ep10 (an accepted episode) and on synthetic scenes (tests/test_check.py).
T = {
    "scan_scale": 0.2,          # the scan frame is 1/5 of the frame (216x384 for 1080x1920): 50 ms a frame
    "scan_step": 0.04,          # seconds between two scan frames (a jump is looked for between neighbours)
    "still_at": (0.15, 0.5, 0.85),  # where in a scene the full-size stills are taken (plus its sheet_t)
    # near-black: the frame is dark AND nothing stands out of it. ep10: space with a small Earth has mean 17 but
    # 3% of bright pixels (fine); the lifted ocean has mean 47 (fine); the rejected «near-black water» had neither.
    "dark_mean": 40,            # mean luminance under this = a dark frame
    "standout_over": 40,        # a pixel stands out when it is this much brighter than the median
    "standout_share": 0.004,    # ... and a dark frame needs at least this share of such pixels
    "black_mean": 10,           # mean under this and p99 under black_p99: a black frame, a blocker
    "black_p99": 28,
    "empty_spread": 10,         # p95 - p5 under this (any brightness) and nothing standing out: an empty frame
    "blank_spread": 3,          # ... under this: one flat colour, a blocker
    "blank_standout": 0.001,    # ... and fewer pixels than this share stand out (a one-word title is small, not blank)
    "bad_share": 0.8,           # a scene is dark / empty when this share of its frames is
    # frozen: over the whole scene almost no pixel ever leaves its first value
    "frozen_min_sec": 2.0,      # only scenes longer than this
    "frozen_level": 6,          # a pixel changed when it moved by more than this
    "frozen_share": 0.002,      # frozen = fewer than 0.2% of the pixels ever changed
    # jumps between two neighbouring scan frames (never the first frame: a scene start is a cut)
    "jump_level": 24,           # a pixel jumped when it moved by more than this in one step
    "cut_share": 0.10,          # this share of the frame jumping in one step, alone among its neighbours, = an abrupt change
                                # (a cut inside the scene). Measured: real cuts 0.12–0.26 (dragon-tales ep01), motion up to 0.09
    "cut_alone": 3.0,           # ... "alone": at least this many times the largest jump of the 3 steps before and after
    "flash_rise": 40,           # ... unless the frame got this much brighter: a flash (an explosion, lightning) is fine
    "glitch_share": 0.3,        # a jump of this size that comes back to the old picture ...
    "back_ratio": 0.3,          # ... (the later frame differs from the one before the jump by less than this part of the jump)
    "back_window": 6,           # ... within this many scan steps (0.24 s) = a glitch
    "shake_share": 0.08,        # smaller there-and-back jumps of at least this share of the frame ...
    "shake_count": 3,           # ... this many times in one scene = a shaking camera
    # the end of the drawn world, only in a zoomed framing (a scene whose params set `zoom` != 1)
    "edge_level": 6,            # a luminance step of at least this between two neighbouring columns ...
    "edge_share": 0.92,         # ... with the same sign on this share of the frame height = a straight vertical edge
    "edge_margin": 0.02,        # not closer to the frame border than this share of the width
    "smooth_level": 4,          # ... and one side of it is smooth up to the frame border (bare canvas under a vignette, not a
    "smooth_share": 0.01,       # drawn world): fewer than this share of its pixels differ from a neighbour by smooth_level
    "band_flat": 3.0,           # a strip from a frame border whose luminance varies less than this ...
    "band_min": 0.02,           # ... at least this thick (share of the frame) and ended by a straight line = bare canvas
    "band_max": 0.6,
    # boxes (frame pixels unless the hook names its grid)
    "box_slack": 1.0,           # a box may leave the frame or its object by this much
    "feet_px": 2.0,             # |heroFeetY - floorY| in the hook's own units
    "hero_in_band": 0.5,        # more than this share of the hero box inside the caption band = the hero is under the captions
    "plate_opacity": 0.5,       # a DOM plate counts when it is at least this opaque
}

# What a finding costs. `blocker` fails the check (exit 1); `important` and `note` are for the storyboarder to fix
# or explain. The words match the reviewers' блокер / важливо / дрібниця.
SEVERITY = {
    "no_render": "blocker", "black_frame": "blocker", "blank_frame": "blocker", "lint_issue": "blocker",
    "dark_frame": "important", "empty_frame": "important", "frozen": "important", "glitch": "important",
    "shake": "important", "jump": "important", "cuts_missing": "note", "world_edge": "important",
    "plate_off_frame": "important", "plate_in_captions": "important", "plate_unsafe": "important", "plates_overlap": "important",
    "text_outside": "important", "plate_digits": "blocker", "plate_latin": "important",
    "hero_cropped": "important", "feet_off_floor": "important", "hero_in_captions": "important",
    "lint_warning": "important", "feet_in_captions": "note", "hook_error": "note",
}
ORDER = {"blocker": 0, "important": 1, "note": 2}

# Canvas plate helpers of the projects' scene kits that return the box they drew, {x, y, w, h} in grid units.
PLATE_FUNCS = ("paperPlate", "holoPlate")
CYRILLIC = {"ru", "uk", "be", "bg", "kk", "sr", "mk"}
WORDS_PER_SEC = 2.0             # as factory/sheets.py: a still of the check is the still of the sheet

NOT_CHECKED = [
    "a character is one whole body, a face reads, real head geometry (look.md: blockers)",
    "light is a smooth gradient, not a dither grid",
    "weight and contact of a seated or lying pose, a hand reaching its thing (feet on the floor only with sceneBoxes)",
    "a magic jump of one object, a road that just ends, a pasted reflection",
    "the picture shows what the line says; the same place from another angle; human scale",
    "a plate or the captions lying over the hero or the main object (only plate vs plate and plate vs caption band are measured)",
    "text drawn on a canvas without sceneBoxes: its real width against its object",
]

_INSTALL_JS = """(names) => {
  window.__chk = { plates: [] };
  for (const name of names) {
    const f = window[name];
    if (typeof f !== "function") continue;
    window[name] = function (lines) {
      const r = f.apply(this, arguments);
      if (r && typeof r.w === "number") window.__chk.plates.push({ s: [].concat(lines || []).join(" "), box: [r.x, r.y, r.w, r.h] });
      return r;
    };
  }
}"""

_SNAP_JS = """([t, minOpacity]) => {
  window.__chk.plates = [];
  window.renderAt(t);
  let grid = null;
  try { grid = [PW, PH]; } catch (e) { grid = null; }
  const dom = [];
  for (const el of document.querySelectorAll(".plt, [data-plate]")) {
    const cs = getComputedStyle(el);
    if (+cs.opacity < minOpacity || cs.display === "none" || cs.visibility === "hidden") continue;
    const b = el.getBoundingClientRect(), r = document.createRange();
    r.selectNodeContents(el);
    const tb = r.getBoundingClientRect();
    if (b.width < 1 || b.height < 1) continue;
    dom.push({ s: (el.innerText || "").replace(/\\s+/g, " ").trim(), box: [b.x, b.y, b.width, b.height], text: [tb.x, tb.y, tb.width, tb.height] });
  }
  let boxes = null, err = null;
  if (typeof window.sceneBoxes === "function") { try { boxes = window.sceneBoxes(t) || null; } catch (e) { err = String(e); } }
  return { canvas: window.__chk.plates, grid, dom, boxes, err };
}"""


# --- what the frames say ----------------------------------------------------------------------

def frame_stats(gray: np.ndarray) -> dict:
    """Brightness of one frame: mean, the 5..95% spread, p99, and the share of pixels that stand out of it."""
    g = np.asarray(gray, dtype=np.float32)
    p5, p50, p95, p99 = np.percentile(g, [5, 50, 95, 99])
    return {"mean": float(g.mean()), "spread": float(p95 - p5), "p99": float(p99),
            "standout": float((g > p50 + T["standout_over"]).mean())}


def light_findings(stats: list[dict]) -> list[tuple[str, str]]:
    """Black, dark and empty pictures out of the stats of a scene's frames: [(code, what)]."""
    if not stats:
        return []
    n = len(stats)
    mean = float(np.median([s["mean"] for s in stats]))
    spread = float(np.median([s["spread"] for s in stats]))
    quiet = [s["standout"] < T["standout_share"] for s in stats]
    if all(s["mean"] < T["black_mean"] and s["p99"] < T["black_p99"] for s in stats):
        return [("black_frame", f"a black frame for the whole scene (mean luminance {mean:.0f} of 255)")]
    if all(s["spread"] < T["blank_spread"] and s["standout"] < T["blank_standout"] for s in stats):
        return [("blank_frame", f"a blank frame: one flat colour for the whole scene (luminance {mean:.0f}, spread {spread:.0f})")]
    out = []
    dark = sum(s["mean"] < T["dark_mean"] and q for s, q in zip(stats, quiet)) / n
    empty = sum(s["spread"] < T["empty_spread"] and q for s, q in zip(stats, quiet)) / n
    if dark >= T["bad_share"]:
        out.append(("dark_frame", f"a near-black frame with nothing standing out of it (mean luminance {mean:.0f} of 255, "
                                  f"spread {spread:.0f}) in {dark:.0%} of the scene"))
    elif empty >= T["bad_share"]:
        out.append(("empty_frame", f"a near-empty frame: almost one tone (luminance {mean:.0f}, spread {spread:.0f}) "
                                   f"in {empty:.0%} of the scene"))
    return out


def motion_findings(frames: list[np.ndarray], dur: float, cuts: int = 0, step: float | None = None) -> list[tuple[str, str]]:
    """Frozen, jumping, glitching and shaking pictures out of the scan frames of one scene (low-res luminance,
    `step` seconds apart): [(code, what)]. `cuts`: the shot changes the storyboard declares inside the scene."""
    step = step or T["scan_step"]
    if len(frames) < 3:
        return []
    f = [np.asarray(x, dtype=np.int16) for x in frames]
    out: list[tuple[str, str]] = []
    ever = np.zeros(f[0].shape, dtype=bool)
    for x in f[1:]:
        ever |= np.abs(x - f[0]) > T["frozen_level"]
    if dur > T["frozen_min_sec"] and ever.mean() < T["frozen_share"]:
        out.append(("frozen", f"a frozen shot: nothing moves for {dur:.1f} s ({ever.mean():.2%} of the pixels ever change)"))

    def moved(a: np.ndarray, b: np.ndarray) -> float:
        return float((np.abs(a - b) > T["jump_level"]).mean())

    hard, glitches, shakes, k = [], [], [], 1
    while k < len(f):
        d = moved(f[k], f[k - 1])
        if d < T["shake_share"]:
            k += 1
            continue
        flash = float(f[k].mean() - f[k - 1].mean()) > T["flash_rise"]
        back = next((j for j in range(k + 1, min(k + 1 + T["back_window"], len(f)))
                     if moved(f[j], f[k - 1]) <= T["back_ratio"] * d), None)
        if back is not None and not flash:
            (glitches if d >= T["glitch_share"] else shakes).append((k * step, d))
            k = back + 1                  # the way back is the same event
            continue
        near = [moved(f[j], f[j - 1]) for j in (*range(max(k - 3, 1), k), *range(k + 1, min(k + 4, len(f))))]
        if d >= T["cut_share"] and d >= T["cut_alone"] * max(near, default=0.0) and not flash:
            hard.append((k * step, d))
        k += 1
    for t, d in glitches:
        out.append(("glitch", f"a glitch: {d:.0%} of the frame jumps at {t:.2f} s and comes back within {T['back_window'] * step:.2f} s"))
    if len(shakes) >= T["shake_count"]:
        out.append(("shake", f"a shaking picture: {len(shakes)} there-and-back jumps of {min(d for _, d in shakes):.0%}–"
                             f"{max(d for _, d in shakes):.0%} of the frame (first at {shakes[0][0]:.2f} s)"))
    if len(hard) > cuts:
        at = ", ".join(f"{t:.2f} s" for t, _ in hard)
        out.append(("jump", f"{len(hard)} abrupt change(s) of the whole frame at {at}, the storyboard declares cuts: {cuts} "
                            f"(a clean cut inside the scene is declared with `cuts: N`; anything else is a jump)"))
    elif cuts and len(hard) < cuts:
        out.append(("cuts_missing", f"the storyboard declares cuts: {cuts}, the picture changes abruptly {len(hard)} time(s) in the "
                                    f"estimated {dur:.1f} s: if the cut is not there, the shot holds longer than lint counted"))
    return out


def _runs(flags: np.ndarray) -> list[tuple[int, int]]:
    """[(first, last)] of every run of True."""
    idx = np.flatnonzero(flags)
    if not len(idx):
        return []
    breaks = np.flatnonzero(np.diff(idx) > 1)
    firsts = np.concatenate(([idx[0]], idx[breaks + 1]))
    lasts = np.concatenate((idx[breaks], [idx[-1]]))
    return list(zip(firsts.tolist(), lasts.tolist()))


def edge_findings(gray: np.ndarray) -> list[tuple[str, str]]:
    """The end of the drawn world in a zoomed framing: a straight vertical luminance step over the full frame
    height with nothing drawn on one side of it up to the frame border; and, at the top or the bottom (where a
    horizon is a legitimate full-width line), only a strip of one flat colour that ends in a straight line."""
    g = np.asarray(gray, dtype=np.int16)
    h, w = g.shape
    out: list[tuple[str, str]] = []
    step = g[:, 1:] - g[:, :-1]
    share = np.maximum((step >= T["edge_level"]).mean(axis=0), (step <= -T["edge_level"]).mean(axis=0))
    m = max(int(w * T["edge_margin"]), 1)
    share[:m] = 0
    share[-m:] = 0

    def smooth(strip: np.ndarray) -> bool:        # no drawn detail: a flat fill or a soft gradient
        if strip.shape[1] < 4:
            return False
        rough = max((np.abs(np.diff(strip, axis=1)) >= T["smooth_level"]).mean(), (np.abs(np.diff(strip, axis=0)) >= T["smooth_level"]).mean())
        return bool(rough < T["smooth_share"])

    for a, b in _runs(share >= T["edge_share"]):
        x = (a + b) // 2 + 1
        side = "left" if smooth(g[:, :a]) else "right" if smooth(g[:, b + 2:]) else None
        if not side:
            continue                       # detail on both sides: a wall corner, a door, a crack — a drawn thing
        size = float(np.abs(step[:, a:b + 1]).mean())
        out.append(("world_edge", f"a straight vertical edge over the full frame height at x {x} px of {w} (step {size:.0f} levels) with "
                                  f"nothing drawn to the {side} of it: the end of the drawn world?"))
    for name, arr in (("top", g), ("bottom", g[::-1])):
        n = arr.shape[0]
        flat = (arr.std(axis=1) < T["band_flat"]) & (np.abs(arr.mean(axis=1) - arr[0].mean()) < T["band_flat"])
        k = int(np.argmin(flat)) if not flat.all() else n
        if not T["band_min"] * n <= k <= T["band_max"] * n:
            continue
        if (np.abs(arr[k] - arr[k - 1]) >= T["edge_level"]).mean() < T["edge_share"]:
            continue                       # the strip fades into the picture: a sky, a wall, not a cut
        out.append(("world_edge", f"a flat strip of bare canvas {k} px thick at the {name} of the frame, ended by a straight line "
                                  f"(the end of the drawn world?)"))
    return out


# --- what the scene says it drew --------------------------------------------------------------

def _rect(box, sx: float = 1.0, sy: float = 1.0) -> tuple[float, float, float, float] | None:
    try:
        x, y, w, h = (float(v) for v in box)
    except (TypeError, ValueError):
        return None
    return x * sx, y * sy, w * sx, h * sy


def _where(r) -> str:
    return f"x {r[0]:.0f}..{r[0] + r[2]:.0f}, y {r[1]:.0f}..{r[1] + r[3]:.0f} px"


def _inside(r, outer, slack: float) -> bool:
    return (r[0] >= outer[0] - slack and r[1] >= outer[1] - slack
            and r[0] + r[2] <= outer[0] + outer[2] + slack and r[1] + r[3] <= outer[1] + outer[3] + slack)


def _overlap(a, b) -> float:
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return max(w, 0.0) * max(h, 0.0)


def snapshot_plates(snap: dict, w: int, h: int) -> list[dict]:
    """Every plate of one snapshot in frame pixels: [{s, box, text?}] (canvas helpers, DOM plates, the hook's `plates`)."""
    grid = snap.get("grid") or [w, h]
    out = []
    for p in snap.get("canvas") or []:
        r = _rect(p.get("box"), w / grid[0], h / grid[1])
        if r:
            out.append({"s": p.get("s", ""), "box": r})
    for p in snap.get("dom") or []:
        r, t = _rect(p.get("box")), _rect(p.get("text"))
        if r:
            out.append({"s": p.get("s", ""), "box": r, **({"text": t} if t else {})})
    boxes = snap.get("boxes") or {}
    bg = boxes.get("grid") or [w, h]
    for p in boxes.get("plates") or []:
        r = _rect(p.get("box"), w / bg[0], h / bg[1])
        if r:
            out.append({"s": str(p.get("s", "")), "box": r})
    return out


def plate_findings(plates: list[dict], w: int, h: int, band: tuple[float, float],
                   zone: dict | None = None) -> list[tuple[str, str]]:
    """Plates of one moment of a scene, in frame pixels: out of the frame, in the caption band, one over
    another, a text wider than its plate."""
    out = []
    frame = (0.0, 0.0, float(w), float(h))
    for p in plates:
        r, name = p["box"], f"plate «{p['s']}»"
        if not _inside(r, frame, T["box_slack"]):
            out.append(("plate_off_frame", f"{name} leaves the frame, {_where(r)} of {w}x{h}"))
        if r[1] < band[1] * h and r[1] + r[3] > band[0] * h:
            out.append(("plate_in_captions", f"{name} is in the caption band, {_where(r)}; the captions take "
                                             f"y {band[0] * h:.0f}..{band[1] * h:.0f}"))
        if zone and _inside(r, frame, T["box_slack"]) and not _inside(
                r, (zone["left"] * w, zone["top"] * h, (zone["right"] - zone["left"]) * w, (zone["bottom"] - zone["top"]) * h),
                T["box_slack"]):
            out.append(("plate_unsafe", f"{name} is outside the 9:16 safe zone, {_where(r)}: the platform's buttons, "
                                        f"description or tabs cover it there (rules safe_zone)"))
        if p.get("text") and not _inside(p["text"], r, T["box_slack"]):
            out.append(("text_outside", f"the text of {name} is wider than its plate: text {_where(p['text'])}, plate {_where(r)}"))
    for i, a in enumerate(plates):
        for b in plates[i + 1:]:
            if _overlap(a["box"], b["box"]) > 4:
                out.append(("plates_overlap", f"plate «{a['s']}» overlaps plate «{b['s']}»: {_where(a['box'])} and {_where(b['box'])}"))
    return out


def box_findings(boxes: dict | None, w: int, h: int, band: tuple[float, float]) -> list[tuple[str, str]]:
    """What a template's `window.sceneBoxes(t)` returned (docs/storyboard.md): the hero inside the frame, the
    feet on the floor line, the hero not under the captions, every text inside the object it belongs to."""
    if not isinstance(boxes, dict):
        return []
    grid = boxes.get("grid") or [w, h]
    sx, sy = w / grid[0], h / grid[1]
    frame = (0.0, 0.0, float(w), float(h))
    out = []
    heroes = ([boxes["hero"]] if boxes.get("hero") else []) + list(boxes.get("heroes") or [])
    for hb in heroes:
        r = _rect(hb, sx, sy)
        if not r:
            continue
        if not boxes.get("heroCrop") and not _inside(r, frame, T["box_slack"] * sx):
            out.append(("hero_cropped", f"the hero is cut by the frame edge, {_where(r)} of {w}x{h} "
                                        f"(a close-up that crops on purpose returns heroCrop: true)"))
        top, bottom = max(r[1], band[0] * h), min(r[1] + r[3], band[1] * h)
        if r[3] > 0 and (bottom - top) / r[3] > T["hero_in_band"]:
            out.append(("hero_in_captions", f"the hero is under the captions, {_where(r)}; the captions take "
                                            f"y {band[0] * h:.0f}..{band[1] * h:.0f}"))
    feet, floor = boxes.get("heroFeetY"), boxes.get("floorY")
    if isinstance(feet, (int, float)) and isinstance(floor, (int, float)):
        if abs(feet - floor) > T["feet_px"]:
            how = "hangs above" if feet < floor else "is sunk into"
            out.append(("feet_off_floor", f"the hero {how} the floor: feet at y {feet * sy:.0f} px, the floor line at y {floor * sy:.0f} px"))
        elif band[0] * h <= feet * sy <= band[1] * h:
            out.append(("feet_in_captions", f"the hero's feet (y {feet * sy:.0f} px) are in the caption band: the contact with the floor is hidden"))
    for t in boxes.get("text") or []:
        if not isinstance(t, dict):
            continue
        r, inside = _rect(t.get("box"), sx, sy), _rect(t.get("inside"), sx, sy)
        if r and inside and not _inside(r, inside, T["box_slack"] * sx):
            out.append(("text_outside", f"text «{t.get('s', '')}» is wider than its object: text {_where(r)}, object {_where(inside)}"))
        elif r and not _inside(r, frame, T["box_slack"] * sx):
            out.append(("text_outside", f"text «{t.get('s', '')}» leaves the frame, {_where(r)} of {w}x{h}"))
    return out


def text_findings(texts: list[str], language: str | None, numbers: str | None, known: str = "", allowed: str | None = None) -> list[tuple[str, str]]:
    """Digits and Latin on the plates and texts a scene drew. `known`: what lint already said about this
    scene, so a plate lint named is not named twice. `allowed`: a counter that keeps its digits (look.plate_numbers_allowed)."""
    out = []
    for s in dict.fromkeys(t.strip() for t in texts if t and t.strip()):
        if s in known:
            continue
        if numbers == "words" and re.search(r"\d", s) and not (allowed and re.fullmatch(allowed, s)):
            out.append(("plate_digits", f"digits on the screen text «{s}»: the project writes numbers as words (look.numbers_on_plates: words)"))
        latin = sorted(set(re.findall(r"[A-Za-z][A-Za-z'’-]*", s)))
        if language in CYRILLIC and latin:
            out.append(("plate_latin", f"Latin letters on the screen text «{s}» ({', '.join(latin)}) in a {language} video"))
    return out


# --- the scenes of a storyboard ---------------------------------------------------------------

def _zoomed(params) -> bool:
    if isinstance(params, dict):
        return any((k == "zoom" and isinstance(v, (int, float)) and abs(v - 1) > 1e-6) or _zoomed(v) for k, v in params.items())
    if isinstance(params, list):
        return any(_zoomed(v) for v in params)
    return False


def scene_jobs(sb: dict, theme: dict, fps: int, only: set[int] | None = None, whole: dict | None = None) -> list[dict]:
    """What to open for every scene, with the same estimated length and key moment as the sheet. `whole`: shots.drawn."""
    pixel_host = (theme.get("style") or {}).get("host") == "pixel_character"
    wps = (sb.get("_rules") or {}).get("words_per_sec") or WORDS_PER_SEC
    jobs = []
    for i, sc in enumerate(sb["scenes"]):
        if only and i + 1 not in only:
            continue
        if whole and i in whole:
            z = whole[i]
            jobs.append({"n": i + 1, "dur": z["dur"], "cuts": int(sc.get("cuts") or 0), "sheet_t": z["sheet_t"] or z["dur"] * 0.7,
                         "template": sc["visual"]["template"], "params": z["params"]})
            continue
        dur = max(len(sc["text"].split()) / WORDS_PER_SEC / float(sc.get("voice_speed", 1.0)), 1.0) + float(sc.get("pause_after", 0))
        try:                                       # an event tied to a spoken word, as the sheet places it
            from . import word_timing
            sc, _ = word_timing.resolve_estimated(sc, wps, dur)
        except (ImportError, ValueError):
            pass
        job = {"n": i + 1, "dur": dur, "cuts": int(sc.get("cuts") or 0), "sheet_t": float(sc.get("sheet_t", dur * 0.7))}
        if sc["kind"] == "screen":
            vis = sc["visual"]
            jobs.append({**job, "template": vis["template"], "params": vis.get("params") or {}})
        elif sc["kind"] in ("host", "avatar") and pixel_host:
            jobs.append({**job, "template": "host_pixel", "params": {"loud": [0.6] * int(dur * fps + 1), "seed": i}})
    return jobs


def _gray(png: bytes) -> np.ndarray:
    return np.asarray(Image.open(io.BytesIO(png)).convert("L"))


def probe(browser, job: dict, w: int, h: int, theme: dict, dirs: list[Path], mode: str = "all") -> dict:
    """Open one scene and bring back what the checks need: {stills: [(t, gray, snapshot)], scan: [gray], error}."""
    from .scenes import build_html
    html = build_html(job["template"], job["params"], job["dur"], theme, dirs)
    dur = job["dur"]
    times = [min(max(job["sheet_t"], 0.0), dur)]
    if mode == "all":
        times = sorted({round(t, 3) for t in [*(dur * a for a in T["still_at"]), *times]})
    raw: dict = {"stills": [], "scan": [], "error": None}
    errors: list[str] = []
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    try:
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content(html, wait_until="load")
        page.evaluate("document.fonts.ready")
        if errors or not page.evaluate("typeof window.renderAt === 'function'"):
            raw["error"] = errors[0] if errors else "the template defines no window.renderAt(t)"
            return raw
        page.evaluate(_INSTALL_JS, list(PLATE_FUNCS))
        for t in times:
            snap = page.evaluate(_SNAP_JS, [t, T["plate_opacity"]])
            raw["stills"].append((t, _gray(page.screenshot(type="png")), snap))
    except Exception as e:      # noqa: BLE001 — a scene that throws is a finding, not a crash of the check
        raw["error"] = (errors[0] if errors else str(e)).strip().splitlines()[0][:300]
        return raw
    finally:
        page.close()
    if mode != "all":
        return raw
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=T["scan_scale"])
    try:
        page.set_content(html, wait_until="load")
        page.evaluate("document.fonts.ready")
        for k in range(max(int(dur / T["scan_step"]), 1) + 1):
            page.evaluate(f"window.renderAt({min(k * T['scan_step'], dur):.5f})")
            raw["scan"].append(_gray(page.screenshot(type="png")))
    except Exception as e:      # noqa: BLE001
        raw["error"] = str(e).strip().splitlines()[0][:300]
    finally:
        page.close()
    return raw


def analyse(job: dict, raw: dict, ctx: dict) -> list[dict]:
    """The findings of one scene out of what `probe` brought back. ctx: {w, h, band, language, numbers, known}."""
    w, h, band = ctx["w"], ctx["h"], ctx["band"]
    found: list[tuple[str, str]] = []
    if raw.get("error"):
        found.append(("no_render", f"the scene does not render: {raw['error']}"))
    scan = raw.get("scan") or []
    small = scan or [g[::5, ::5] for _, g, _ in raw.get("stills") or []]
    found += light_findings([frame_stats(g) for g in small[:: max(len(small) // 40, 1)]])
    nothing = any(c in ("black_frame", "blank_frame", "no_render") for c, _ in found)
    found += [(c, what) for c, what in motion_findings(scan, job["dur"], job["cuts"]) if not (nothing and c == "frozen")]
    texts: list[str] = []
    for t, gray, snap in raw.get("stills") or []:
        at = f" (at {t:.2f} s)"
        if _zoomed(job["params"]):
            found += [(c, what + at) for c, what in edge_findings(gray)]
        plates = snapshot_plates(snap, w, h)
        found += [(c, what + at) for c, what in plate_findings(plates, w, h, band, ctx.get("zone"))]
        found += [(c, what + at) for c, what in box_findings(snap.get("boxes"), w, h, band)]
        if snap.get("err"):
            found.append(("hook_error", f"window.sceneBoxes(t) threw: {snap['err']}"))
        texts += [p["s"] for p in plates] + [str(x.get("s", "")) for x in ((snap.get("boxes") or {}).get("text") or []) if isinstance(x, dict)]
    found += text_findings(texts, ctx.get("language"), ctx.get("numbers"), ctx.get("known", ""), ctx.get("allowed"))
    out, seen = [], set()
    for code, what in found:
        key = (code, re.sub(r" \(at [\d.]+ s\)$", "", what))      # the same thing at three moments is one finding
        if key in seen or (code == "plate_in_captions" and any(p in ctx.get("known", "") for p in re.findall(r"«([^»]+)»", what))):
            continue
        seen.add(key)
        out.append({"scene": job["n"], "template": job["template"], "code": code, "severity": SEVERITY[code], "what": what})
    return out


def lint_findings(sb: dict, only: set[int] | None = None) -> list[dict]:
    """What `lint` says about single scenes, as findings: its issues are blockers, its warnings important.
    Lint's own words are kept (digits on a plate, a plate in the caption band, Latin in the voice, a long shot)."""
    res = storyboard.lint(storyboard.to_variant(sb), sb)
    out = []
    for code, lines in (("lint_issue", res.get("issues") or []), ("lint_warning", res.get("warnings") or [])):
        for line in lines:
            m = re.match(r"scene(\d+): (.*)", line, re.S)
            if not m or (only and int(m.group(1)) not in only):
                continue
            n = int(m.group(1))
            vis = sb["scenes"][n - 1].get("visual") or {}
            out.append({"scene": n, "template": vis.get("template") or sb["scenes"][n - 1]["kind"], "code": code,
                        "severity": SEVERITY[code], "what": "lint: " + m.group(2).strip()})
    return out


def line(f: dict) -> str:
    return f"scene {f['scene']} [{f['template']}.html] {f['severity']}: {f['what']}"


def run(path: Path | str, scenes: set[int] | None = None, mode: str = "all", lint: bool = True,
        workers: int | None = None, write: bool = True) -> dict:
    """Check every scene of a storyboard. Returns {findings, scenes, ok, md}; `ok` is False when a finding is a
    blocker. `lint=False` leaves lint's own findings out (when the caller has just printed lint)."""
    from .scenes import SceneRenderer, render_workers
    path = Path(path)
    sb = storyboard.load(path)
    pdir = project.for_path(path)
    theme = load_theme(sb.get("theme") or (str(project.theme_path(pdir)) if pdir and project.theme_path(pdir) else None))
    cfg = load_config()
    w, h, fps = cfg["video"]["width"], cfg["video"]["height"], cfg["video"]["fps"]
    dirs = project.scene_dirs(pdir)[:-1] if pdir else []
    rules = {**library("rules"), **(sb.get("_rules") or {})}
    band = tuple(rules.get("caption_band") or (0.66, 0.74))
    zone = {"top": 0.10, "bottom": 0.78, "left": 0.05, "right": 0.86, **(rules.get("safe_zone") or {})}
    from_lint = lint_findings(sb, scenes)
    known = {}
    for f in from_lint:
        known[f["scene"]] = known.get(f["scene"], "") + " " + f["what"]
    from .shots import drawn
    jobs = scene_jobs(sb, theme, fps, scenes, drawn(path, sb))
    todo: queue.Queue = queue.Queue()
    for job in jobs:
        todo.put(job)
    findings: list[dict] = []
    errors: list[BaseException] = []
    lock = threading.Lock()
    info = sb.get("_lint") or {}

    def work():
        try:
            with SceneRenderer(w, h, fps, theme, dirs) as r:      # Playwright's sync API lives in one thread
                while not errors:
                    try:
                        job = todo.get_nowait()
                    except queue.Empty:
                        return
                    ctx = {"w": w, "h": h, "band": band, "language": info.get("language"), "zone": zone,
                           "numbers": info.get("numbers_on_plates"), "allowed": info.get("plate_numbers_allowed"), "known": known.get(job["n"], "")}
                    got = analyse(job, probe(r._browser, job, w, h, theme, dirs, mode), ctx)
                    with lock:
                        findings.extend(got)
        except BaseException as e:       # noqa: BLE001 — reported by the caller's thread
            errors.append(e)

    n = max(1, min(workers or render_workers(cfg), len(jobs)))
    threads = [threading.Thread(target=work, daemon=True) for _ in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    if errors:
        raise errors[0]
    if lint:
        findings += from_lint
    findings.sort(key=lambda f: (f["scene"], ORDER[f["severity"]], f["code"], f["what"]))
    count = {s: sum(f["severity"] == s for f in findings) for s in ORDER}
    res = {"findings": findings, "scenes": len(jobs), "count": count, "ok": not count["blocker"], "md": None, "mode": mode}
    if write:
        res["md"] = path.with_name("check_fix.md" if scenes else "check.md")
        res["md"].write_text(markdown(path, res), encoding="utf-8")
    return res


def summary(res: dict) -> str:
    c = res["count"]
    return (f"check: {res['scenes']} scenes, {c['blocker']} blocker, {c['important']} important, {c['note']} note"
            + ("" if res["ok"] else " — FAILED"))


def markdown(path: Path, res: dict) -> str:
    """check.md of an episode: the findings as they were printed, and what code did not look at."""
    rows = [f"# Picture check by code: {Path(path).name}", "",
            f"`factory check` ({'whole scenes' if res['mode'] == 'all' else 'one still per scene'}). " + summary(res), ""]
    rows += [f"- {line(f)}" for f in res["findings"]] or ["No findings."]
    rows += ["", "Not checked by code (a reviewer still looks):", *[f"- {x}" for x in NOT_CHECKED], ""]
    return "\n".join(rows)
