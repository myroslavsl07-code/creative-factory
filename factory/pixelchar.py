"""Pixel characters made by code from a description in cast.yaml: $0, no API, the same every run.

A character is a `look` (body, face, hair, clothes, extras; colours are the theme's `scene` keys or hex). Every
outfit of every character becomes one sprite sheet: rows idle (2 frames), talk (3), walk (4), point (2), shout (2),
front view, light from the top left, a 1-px ink outline around every part, 2–3 tones per colour, the way the
project's hand-drawn heroes are made (projects/forty-millennia/scenes/_chars.js). Sizes are in the project's
logical pixels (`height`: feet to the top of the head), so a sheet is drawn 1:1 on the scene's grid.

    look:
      build: lean | average | stocky | round | slim | child   (default average)
      figure: male | female                                    (default male)
      height: 120
      skin: skin            hair: {style: spiky|messy|short|long|ponytail|topknot|bob|bald, color: night}
      eyes: ink             brows: thin | thick                  face: {beard: none|stubble|full, blush: false}
      top:    {style: shirt|jacket|coat|robe|armor|vest|tunic, color: coat, trim: frost, under: white}
      bottom: {style: pants|shorts|skirt, color: dusk}
      shoes:  {style: boots|shoes|sandals, color: ink}
      belt: steel           extras: [goggles, headband, cape, scarf, sword_back, sword_hip, hat_cone, glasses, pendant, topknot_pin]
      extras_color: {goggles: red, headband: red, cape: violet_d}
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROWS = {"idle": [0, 2], "talk": [1, 3], "walk": [2, 4], "point": [3, 2], "shout": [4, 2]}
NAMED = {"black": "#141414", "white": "#f2f2f2", "red": "#c8384a", "brown": "#6b4630", "dark_brown": "#3f2a1e",
         "gold": "#d8a640", "green": "#3f8f5a", "dark_green": "#24543a", "blue": "#3c64b4", "navy": "#1e2a4e",
         "gray": "#808890", "grey": "#808890", "silver": "#b8c0cc", "purple": "#6a4a9a", "orange": "#d8742c",
         "pink": "#e08aa8", "beige": "#d8c4a0", "blond": "#e0c47a", "auburn": "#8a3a24", "skin": "#f0c9b0",
         "skin_d": "#c99a86", "ink": "#0e1019"}
BUILDS = {   # half widths and limb thickness as shares of the height; head size
    "lean":    dict(sh=.150, waist=.100, hip=.105, arm=.040, leg=.050, head=1.00),
    "average": dict(sh=.165, waist=.115, hip=.118, arm=.044, leg=.055, head=1.00),
    "stocky":  dict(sh=.195, waist=.150, hip=.145, arm=.056, leg=.066, head=1.02),
    "round":   dict(sh=.180, waist=.215, hip=.190, arm=.054, leg=.064, head=1.10),
    "slim":    dict(sh=.135, waist=.090, hip=.120, arm=.034, leg=.046, head=0.98),
    "child":   dict(sh=.140, waist=.115, hip=.110, arm=.038, leg=.048, head=1.30),
}


# --- colour -----------------------------------------------------------------------------------------------------

def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k: float) -> tuple[int, int, int]:
    return tuple(int(round(x + (y - x) * k)) for x, y in zip(a, b))


class Palette:
    def __init__(self, scene: dict | None):
        self.scene = {k: v for k, v in (scene or {}).items() if isinstance(v, str) and v.startswith("#")}
        self.ink = _hex(self.scene.get("ink", "#0e1019"))
        self.white = _hex(self.scene.get("white", "#f2f2f2"))

    def __call__(self, c, default: str = "#808890") -> tuple[int, int, int]:
        if isinstance(c, dict):
            c = c.get("color")
        if not c:
            c = default
        c = str(c)
        if c.startswith("#"):
            return _hex(c)
        if c in self.scene:
            return _hex(self.scene[c])
        return _hex(NAMED.get(c, default if default.startswith("#") else NAMED.get(default, "#808890")))

    def ramp(self, base) -> tuple:
        b = base if isinstance(base, tuple) else self(base)
        return mix(b, self.ink, 0.40), b, mix(b, self.white, 0.30)


# --- drawing ----------------------------------------------------------------------------------------------------

class Canvas:
    def __init__(self, w: int, h: int, pal: Palette):
        self.w, self.h, self.pal = w, h, pal
        self.rgba = np.zeros((h, w, 4), np.uint8)

    def mask(self) -> tuple[Image.Image, ImageDraw.ImageDraw]:
        im = Image.new("L", (self.w, self.h), 0)
        return im, ImageDraw.Draw(im)

    @staticmethod
    def arr(im: Image.Image) -> np.ndarray:
        return np.asarray(im) > 127

    def paint(self, m: np.ndarray, col) -> None:
        self.rgba[m, :3] = col
        self.rgba[m, 3] = 255

    def part(self, m: np.ndarray, base, outline: bool = True, shade: int | None = None, hi: bool = True) -> None:
        """A flat block with an ink outline, a shade band on its right edge and a 1-px light edge on its left."""
        if not m.any():
            return
        dk, mid, lt = self.pal.ramp(base)
        if outline:
            ring = _dilate(m) & ~m
            self.paint(ring, self.pal.ink)
        self.paint(m, mid)
        cols = np.where(m.any(0))[0]
        width = cols[-1] - cols[0] + 1
        k = shade if shade is not None else max(1, round(width * 0.22))
        right = m & ~_shift(m, -k, 1)
        self.paint(right, dk)
        if hi and width >= 4:
            left = m & ~_shift(m, 1, 1) & ~right
            self.paint(left, lt)

    def px(self, x, y, col, w: int = 1, h: int = 1) -> None:
        x, y = int(round(x)), int(round(y))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x1 > x0 and y1 > y0:
            self.rgba[y0:y1, x0:x1, :3] = col
            self.rgba[y0:y1, x0:x1, 3] = 255


def _shift(m: np.ndarray, d: int, axis: int) -> np.ndarray:
    out = np.zeros_like(m)
    if axis == 1:
        if d > 0:
            out[:, d:] = m[:, :-d]
        elif d < 0:
            out[:, :d] = m[:, -d:]
        else:
            out = m.copy()
    else:
        if d > 0:
            out[d:] = m[:-d]
        elif d < 0:
            out[:d] = m[-d:]
        else:
            out = m.copy()
    return out


def _dilate(m: np.ndarray) -> np.ndarray:
    out = m.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                out |= _shift(_shift(m, dx, 1), dy, 0)
    return out


def capsule(d: ImageDraw.ImageDraw, a, b, r: float) -> None:
    r = max(1.0, r)
    d.line([tuple(a), tuple(b)], fill=255, width=int(round(r * 2)))
    for p in (a, b):
        d.ellipse([p[0] - r + 0.5, p[1] - r + 0.5, p[0] + r - 0.5, p[1] + r - 0.5], fill=255)


def _rng(seed: str):
    h = hashlib.sha256(seed.encode()).digest()
    state = [int.from_bytes(h[:8], "little")]

    def r() -> float:
        state[0] = (state[0] * 6364136223846793005 + 1442695040888963407) & (2 ** 64 - 1)
        return (state[0] >> 11) / 2 ** 53
    return r


# --- the figure -------------------------------------------------------------------------------------------------

def _get(look: dict, key: str, sub: str | None = None, default=None):
    v = look.get(key)
    if sub is None:
        return v if v is not None else default
    if isinstance(v, dict):
        return v.get(sub, default)
    if sub == "style" and isinstance(v, str) and not v.startswith("#"):
        return v
    if sub == "color" and isinstance(v, str):
        return v
    return default


def cell_size(look: dict) -> tuple[int, int, int]:
    H = int(look.get("height", 120))
    b = BUILDS.get(look.get("build", "average"), BUILDS["average"])
    w = int(round(H * max(0.80, 2 * b["sh"] + 0.42)))
    w += w % 2
    h = int(round(H * 1.16)) + 6
    return w, h, h - 3          # cell w, cell h, foot line


def frame(look: dict, pal: Palette, anim: str = "idle", k: int = 0, seed: str = "x") -> np.ndarray:
    H = float(look.get("height", 120))
    u = H / 120.0
    build = BUILDS.get(look.get("build", "average"), BUILDS["average"])
    female = look.get("figure") == "female"
    W, Hc, gy = cell_size(look)
    cv = Canvas(W, Hc, pal)
    cx = W / 2
    rnd = _rng(seed)

    head_h = 0.235 * H * build["head"]
    head_w = head_h * (0.90 if not female else 0.86) * (1.06 if look.get("build") == "round" else 1.0)
    torso_h = 0.30 * H
    neck_h = 0.03 * H
    leg_len = H - head_h - neck_h - torso_h
    sh, waist, hip = build["sh"] * H, build["waist"] * H, build["hip"] * H
    if female:
        waist *= 0.86
        hip *= 1.10
        sh *= 0.92
    ar, lr = build["arm"] * H, build["leg"] * H

    # body motion per frame
    bobs = {"idle": [0, 1], "talk": [0, 0, 1], "walk": [0, 1, 0, 1], "point": [0, 0], "shout": [-1, 0]}[anim]
    bob = bobs[k % len(bobs)]
    hip_y = gy - leg_len + (1 if anim == "walk" and k % 2 else 0)
    up = bob if anim != "walk" else 0
    sy = hip_y - torso_h + up            # shoulder line
    neck_top = sy - neck_h
    head_top = neck_top - head_h + 2 * u
    chin = head_top + head_h
    shoulders = [(cx - sh + ar * 0.9, sy + ar * 0.9), (cx + sh - ar * 0.9, sy + ar * 0.9)]

    top = look.get("top") or {}
    top_style = _get(look, "top", "style", "shirt")
    top_col = pal(_get(look, "top", "color", "steel"))
    trim = pal(top.get("trim") if isinstance(top, dict) and top.get("trim") else None, "#000000") if isinstance(top, dict) and top.get("trim") else mix(top_col, pal.white, 0.35)
    under = pal(top.get("under") if isinstance(top, dict) else None, "white")
    bot_style = _get(look, "bottom", "style", "pants")
    bot_col = pal(_get(look, "bottom", "color", "dusk"))
    shoe_style = _get(look, "shoes", "style", "boots")
    shoe_col = pal(_get(look, "shoes", "color", "ink")) if _get(look, "shoes", "color") else mix(pal.ink, bot_col, 0.35)
    skin = pal(look.get("skin", "skin"))
    hair_style = _get(look, "hair", "style", "short")
    hair_col = pal(_get(look, "hair", "color", "night"))
    eye_col = pal(look.get("eyes", "ink"))
    extras = [e if isinstance(e, str) else e.get("type") for e in (look.get("extras") or [])]
    ecol = {**{(e.get("type")): e.get("color") for e in (look.get("extras") or []) if isinstance(e, dict)}, **(look.get("extras_color") or {})}
    long_top = top_style in ("robe",) or (isinstance(top, dict) and top.get("length") in ("knee", "ankle"))
    top_len = (top.get("length") if isinstance(top, dict) else None) or {"robe": "ankle", "coat": "thigh", "tunic": "thigh"}.get(top_style, "hip")

    # ---- legs and feet (pose) ----
    hips = [(cx - hip * 0.52, hip_y), (cx + hip * 0.52, hip_y)]
    feet = [[cx - hip * 0.58, gy - lr * 0.6], [cx + hip * 0.58, gy - lr * 0.6]]
    knees = [[cx - hip * 0.60, hip_y + leg_len * 0.5], [cx + hip * 0.60, hip_y + leg_len * 0.5]]
    if anim == "walk":
        lift = 0.07 * H
        side = [0, None, 1, None][k % 4]
        if side is not None:
            feet[side][1] -= lift
            feet[side][0] += (-1 if side == 0 else 1) * 1.5 * u
            knees[side][1] -= lift * 0.6
            knees[side][0] += (-1 if side == 0 else 1) * 2 * u
    if anim == "shout":
        feet[0][0] -= 2 * u
        feet[1][0] += 2 * u

    # ---- arms (pose) ----
    hang = [[cx - sh - ar * 0.2, hip_y - 0.12 * torso_h], [cx + sh + ar * 0.2, hip_y - 0.12 * torso_h]]
    elbows = [[cx - sh - ar * 0.55, sy + torso_h * 0.48], [cx + sh + ar * 0.55, sy + torso_h * 0.48]]
    hands = [list(hang[0]), list(hang[1])]
    hand_kind = ["fist", "fist"]
    if anim == "walk":
        s = [1, 0, -1, 0][k % 4]
        hands[0][1] += -s * 2 * u
        hands[1][1] += s * 2 * u
        hands[0][0] += s * 1 * u
        hands[1][0] -= s * 1 * u
    if anim == "talk":
        lift = [0, 2, 1][k % 3] * u
        elbows[1] = [cx + sh + ar * 1.6, sy + torso_h * 0.42]
        hands[1] = [cx + sh + ar * 2.6, sy + torso_h * 0.05 - lift]
        hand_kind[1] = "open"
    if anim == "point":
        elbows[1] = [cx + sh + ar * 2.0, sy + torso_h * 0.05]
        hands[1] = [cx + sh + ar * 4.0 + k * u, sy - torso_h * 0.28]
        hand_kind[1] = "point"
    if anim == "shout":
        for i, sgn in ((0, -1), (1, 1)):
            elbows[i] = [cx + sgn * (sh + ar * 1.8), sy - torso_h * 0.05]
            hands[i] = [cx + sgn * (sh + ar * 1.4), sy - torso_h * (0.48 + 0.05 * k)]
            hand_kind[i] = "open"

    # ================= back layer =================
    if "cape" in extras:
        im, d = cv.mask()
        cb = gy - leg_len * 0.25
        d.polygon([(cx - sh * 0.95, sy), (cx + sh * 0.95, sy), (cx + sh * 1.25 + (k % 2) * u, cb), (cx - sh * 1.25, cb)], fill=255)
        cv.part(cv.arr(im), pal(ecol.get("cape"), "violet_d"))
    if "sword_back" in extras:
        im, d = cv.mask()
        capsule(d, (cx - sh * 1.05, hip_y - torso_h * 0.05), (cx + sh * 1.15, sy - head_h * 0.55), 1.6 * u)
        cv.part(cv.arr(im), pal(ecol.get("sword_back"), "steel_l"), shade=1)
        im, d = cv.mask()
        capsule(d, (cx + sh * 0.95, sy - head_h * 0.35), (cx + sh * 1.3, sy - head_h * 0.85), 1.3 * u)
        cv.part(cv.arr(im), pal(ecol.get("hilt"), "dusk"), shade=1)
    if hair_style in ("long", "ponytail"):
        im, d = cv.mask()
        if hair_style == "long":
            d.rounded_rectangle([cx - head_w * 0.62, head_top + head_h * 0.3, cx + head_w * 0.62, sy + torso_h * 0.42],
                                radius=head_w * 0.35, fill=255)
        else:
            capsule(d, (cx + head_w * 0.35, head_top + head_h * 0.25), (cx + head_w * 0.95, sy + torso_h * 0.25), head_w * 0.17)
        cv.part(cv.arr(im), hair_col)

    # ================= legs =================
    for i in (0, 1):
        im, d = cv.mask()
        capsule(d, hips[i], knees[i], lr)
        capsule(d, knees[i], feet[i], lr * 0.92)
        col = bot_col if bot_style == "pants" else skin
        cv.part(cv.arr(im), col, shade=max(1, round(lr * 0.5)))
        if bot_style == "shorts":
            im, d = cv.mask()
            capsule(d, hips[i], (knees[i][0], knees[i][1] - leg_len * 0.08), lr * 1.08)
            cv.part(cv.arr(im), bot_col, shade=max(1, round(lr * 0.5)))
    for i in (0, 1):     # shoes
        im, d = cv.mask()
        fx, fy = feet[i]
        sw = lr * (1.25 if shoe_style == "boots" else 1.1)
        top_y = fy - (0.06 * H if shoe_style == "boots" else 0.02 * H)
        d.rounded_rectangle([fx - sw, top_y, fx + sw + (1 if i else -1) * u * 1.5, fy + lr * 0.75], radius=max(1, lr * 0.5), fill=255)
        cv.part(cv.arr(im), shoe_col if shoe_style != "sandals" else skin, shade=max(1, round(sw * 0.4)))
        if shoe_style == "sandals":
            cv.px(fx - sw, fy, mix(shoe_col, pal.ink, .2), int(sw * 2), max(1, int(u)))

    # ================= lower garment over the legs =================
    if bot_style == "skirt" or long_top:
        im, d = cv.mask()
        end = {"ankle": gy - lr * 1.3, "knee": hip_y + leg_len * 0.55, "thigh": hip_y + leg_len * 0.3}.get(top_len if long_top else "knee")
        wid = hip * (1.35 if long_top else 1.25)
        d.polygon([(cx - waist, hip_y - torso_h * 0.25), (cx + waist, hip_y - torso_h * 0.25), (cx + wid, end), (cx - wid, end)], fill=255)
        cv.part(cv.arr(im), top_col if long_top else bot_col)
        if long_top:
            cv.px(cx - 0.5 * u, hip_y, mix(top_col, pal.ink, .45), max(1, int(u)), int(end - hip_y))

    # ================= neck and torso =================
    im, d = cv.mask()
    d.rectangle([cx - head_w * 0.22, neck_top - 2 * u, cx + head_w * 0.22, sy + 3 * u], fill=255)
    cv.part(cv.arr(im), skin, shade=max(1, int(head_w * 0.12)))

    im, d = cv.mask()
    t_end = hip_y + {"hip": 0, "thigh": leg_len * 0.22, "knee": 0, "ankle": 0}.get(top_len, 0)
    if look.get("build") == "round":
        d.rounded_rectangle([cx - sh, sy, cx + sh, sy + torso_h * 0.5], radius=ar, fill=255)
        d.ellipse([cx - waist * 1.08, sy + torso_h * 0.18, cx + waist * 1.08, t_end + 2 * u], fill=255)
    else:
        d.polygon([(cx - sh, sy + ar * 0.3), (cx - sh + ar * 0.5, sy), (cx + sh - ar * 0.5, sy), (cx + sh, sy + ar * 0.3),
                   (cx + waist, hip_y - torso_h * 0.3), (cx + hip, t_end), (cx - hip, t_end), (cx - waist, hip_y - torso_h * 0.3)], fill=255)
    body = cv.arr(im)
    cv.part(body, top_col if top_style != "vest" else under)
    dk = mix(top_col, pal.ink, .45)
    lt = mix(top_col, pal.white, .35)
    if top_style == "vest":
        im, d = cv.mask()
        d.polygon([(cx - sh * 0.9, sy), (cx - head_w * 0.25, sy), (cx - 1 * u, hip_y - torso_h * 0.2), (cx - waist, t_end), (cx - hip, t_end)], fill=255)
        d.polygon([(cx + sh * 0.9, sy), (cx + head_w * 0.25, sy), (cx + 1 * u, hip_y - torso_h * 0.2), (cx + waist, t_end), (cx + hip, t_end)], fill=255)
        cv.part(cv.arr(im), top_col)
    if top_style in ("jacket", "coat"):
        cv.px(cx, sy + 2 * u, dk, max(1, int(u)), int(t_end - sy - 2 * u))                       # zip
        cv.px(cx - head_w * 0.35, sy, lt, int(head_w * 0.7), max(1, int(2 * u)))                   # collar band
        cv.px(cx - sh * 0.62, sy + torso_h * 0.45, dk, max(2, int(4 * u)), max(1, int(u)))         # pocket
        cv.px(cx - hip, t_end - 2 * u, dk, int(hip * 2), max(1, int(u)))                           # hem
    if top_style in ("robe", "tunic"):
        for sgn in (-1, 1):
            for j in range(int(torso_h * 0.42)):
                cv.px(cx + sgn * (head_w * 0.3 - j * 0.55), sy + j, trim, max(1, int(1.6 * u)), 1)
    if top_style == "armor":
        for j in range(3):
            cv.px(cx - waist * 0.95, sy + torso_h * (0.35 + 0.18 * j), dk, int(waist * 1.9), max(1, int(u)))
        cv.px(cx - 0.5 * u, sy, lt, max(1, int(u)), int(torso_h * 0.3))
    if top_style == "shirt":
        cv.px(cx - head_w * 0.18, sy, skin, int(head_w * 0.36), max(1, int(2 * u)))
        cv.px(cx - 0.5 * u, sy + 2 * u, dk, max(1, int(u)), int(torso_h * 0.3))
    belt = look.get("belt") or (top_style in ("robe", "tunic") and "ink")
    if belt:
        bc = pal(belt)
        by = hip_y - torso_h * 0.22
        im, d = cv.mask()
        d.rectangle([cx - waist * 1.04, by, cx + waist * 1.04, by + 3 * u], fill=255)
        cv.part(cv.arr(im) & _dilate(_dilate(body)), bc, shade=1, hi=False)
        cv.px(cx - 1.5 * u, by, mix(bc, pal.white, .5), max(2, int(3 * u)), max(2, int(3 * u)))
    if "pendant" in extras:
        cv.px(cx - 1.5 * u, sy + torso_h * 0.3, pal(ecol.get("pendant"), "glow"), max(2, int(3 * u)), max(2, int(3 * u)))
    if "sword_hip" in extras:
        im, d = cv.mask()
        capsule(d, (cx - waist * 1.1, hip_y - torso_h * 0.15), (cx - hip * 2.0, hip_y + leg_len * 0.45), 1.5 * u)
        cv.part(cv.arr(im), pal(ecol.get("sword_hip"), "ink"), shade=1)

    # ================= arms =================
    sleeve = top_col if top_style != "vest" else under
    for i in (0, 1):
        im, d = cv.mask()
        wide = 1.35 if top_style == "robe" else 1.0
        capsule(d, shoulders[i], elbows[i], ar)
        capsule(d, elbows[i], hands[i], ar * wide)
        cv.part(cv.arr(im), sleeve, shade=max(1, round(ar * 0.55)))
        hx, hy = hands[i]
        cv.px(hx - ar, hy - ar * 0.9, trim if top_style != "shirt" else mix(sleeve, pal.ink, .3), int(ar * 2), max(1, int(1.5 * u)))
        im, d = cv.mask()
        s = ar * (0.80 if hand_kind[i] == "fist" else 0.85)
        if hand_kind[i] == "open":
            d.rectangle([hx - s, hy - s * 0.6, hx + s, hy + s * 1.1], fill=255)
            for f in range(3):
                d.rectangle([hx - s + f * s * 0.72, hy - s * 1.6, hx - s + f * s * 0.72 + s * 0.5, hy - s * 0.4], fill=255)
            d.rectangle([hx - s * 1.6, hy - s * 0.1, hx - s * 0.6, hy + s * 0.5], fill=255)
        elif hand_kind[i] == "point":
            d.rectangle([hx - s, hy - s * 0.4, hx + s * 0.6, hy + s], fill=255)
            capsule(d, (hx, hy - s * 0.2), (hx + s * 1.6, hy - s * 1.5), max(1, s * 0.35))
        else:
            d.rectangle([hx - s, hy - s * 0.2, hx + s, hy + s * 1.4], fill=255)
        cv.part(cv.arr(im), skin, shade=1)

    # ================= head =================
    hw = head_w / 2
    ey = head_top + head_h * 0.56
    for sgn in (-1, 1):     # ears
        im, d = cv.mask()
        d.rectangle([cx + sgn * hw - 2 * u, ey - 2 * u, cx + sgn * hw + 2 * u, ey + 3 * u], fill=255)
        cv.part(cv.arr(im), skin, shade=1, hi=False)
    im, d = cv.mask()
    d.rounded_rectangle([cx - hw, head_top, cx + hw, chin - head_h * 0.22], radius=hw * 0.45, fill=255)
    jaw = hw * (0.62 if not female else 0.55) * (1.15 if look.get("build") == "round" else 1.0)
    d.polygon([(cx - hw, chin - head_h * 0.35), (cx + hw, chin - head_h * 0.35), (cx + jaw, chin), (cx - jaw, chin)], fill=255)
    cv.part(cv.arr(im), skin, shade=max(1, int(hw * 0.18)))

    face = look.get("face") or {}
    mood = {"shout": "shout", "talk": "talk"}.get(anim, "calm")
    ew, eh = max(3, int(round(hw * 0.36))), max(3, int(round(head_h * 0.17)))
    for sgn in (-1, 1):
        ex = cx + sgn * hw * 0.42 - ew / 2
        blink = anim == "idle" and k == 1 and int(rnd() * 3) == 0
        if blink:
            cv.px(ex, ey + eh * 0.5, pal.ink, ew, max(1, int(u)))
            continue
        cv.px(ex, ey, pal.white, ew, eh)
        iw = max(2, int(round(ew * 0.55)))
        ix = ex + (ew - iw) / 2 - sgn * 0.5 * u
        cv.px(ix, ey + 1, eye_col, iw, eh - 1)
        cv.px(ix, ey + 1, mix(eye_col, pal.white, .55), 1, 1)
        cv.px(ex - (1 if sgn < 0 else 0), ey - max(1, int(u)), pal.ink, ew + 1, max(1, int(u)))        # upper lid
        bw = ew + 1
        bh = 2 if look.get("brows") == "thick" else 1
        by = ey - max(3, int(head_h * 0.10))
        brow = mix(hair_col, pal.ink, .35)
        if mood == "shout":
            for j in range(bw):
                cv.px(ex + j, by + (j if sgn < 0 else bw - 1 - j) * 0.35 - 1, brow, 1, bh)
        else:
            cv.px(ex, by, brow, bw, bh)
    cv.px(cx, ey + eh + 1 * u, mix(skin, pal.ink, .3), 1, max(1, int(u)))      # nose shade
    my = ey + eh + head_h * 0.13
    mouth = mix(mix(skin, pal.ink, .6), (200, 60, 80), .25)
    if mood == "shout":
        cv.px(cx - 2 * u, my - u, mouth, max(3, int(5 * u)), max(3, int(4 * u)))
    elif mood == "talk" and k % 3 == 1:
        cv.px(cx - 1.5 * u, my, mouth, max(2, int(4 * u)), max(2, int(3 * u)))
    elif mood == "talk" and k % 3 == 2:
        cv.px(cx - 1.5 * u, my, mouth, max(2, int(3 * u)), max(1, int(2 * u)))
    else:
        cv.px(cx - 1.5 * u, my, mouth, max(2, int(3 * u)), 1)
    if face.get("blush"):
        for sgn in (-1, 1):
            cv.px(cx + sgn * hw * 0.55 - u, ey + eh + 1, mix(skin, (224, 86, 106), .45), max(2, int(3 * u)), 1)
    if face.get("scar"):                      # an old scar across the left eye and cheek
        sc = mix(skin, (150, 70, 70), .55)
        for j in range(int(head_h * 0.42)):
            cv.px(cx - hw * 0.62 + j * 0.45, ey - head_h * 0.14 + j, sc)
    beard = face.get("beard")
    if beard in ("stubble", "full"):
        im, d = cv.mask()
        low = chin + (4 * u if beard == "full" else 0)
        d.polygon([(cx - hw * 0.95, my - 2 * u), (cx - hw * 0.35, my - 1 * u), (cx + hw * 0.35, my - 1 * u), (cx + hw * 0.95, my - 2 * u),
                   (cx + jaw, low), (cx, low + 3 * u), (cx - jaw, low)], fill=255)
        m = cv.arr(im)
        if beard == "full":
            cv.part(m, hair_col, shade=1)
            cv.px(cx - 2 * u, my, mix(mouth, pal.ink, .3), max(3, int(4 * u)), max(1, int(u)))
        else:
            st = mix(skin, hair_col, .35)
            ys, xs = np.where(m)
            for y_, x_ in zip(ys, xs):
                if (x_ + y_) % 2 == 0:
                    cv.px(x_, y_, st)

    # ================= hair =================
    if hair_style != "bald":
        im, d = cv.mask()
        dome_bot = head_top + head_h * 0.42
        d.ellipse([cx - hw - 1.8 * u, head_top - head_h * 0.12, cx + hw + 1.8 * u, head_top + head_h * 0.78], fill=255)
        dome = cv.arr(im)
        dome[int(dome_bot):, :] = False
        im2, d2 = cv.mask()
        # fringe: a jagged band down to the brows
        brow_y = ey - max(3, int(head_h * 0.10)) - 1
        n = 5 if hair_style not in ("bob", "long") else 6
        pts = [(cx - hw - 1.5 * u, head_top + head_h * 0.25)]
        for j in range(n + 1):
            x = cx - hw + (2 * hw) * j / n
            pts.append((x, head_top + head_h * 0.30))
            if j < n:
                pts.append((x + hw / n, brow_y - (0 if j % 2 == 0 else head_h * 0.06) - rnd() * 1.5 * u))
        pts.append((cx + hw + 1.5 * u, head_top + head_h * 0.25))
        if hair_style in ("short", "topknot"):
            pts = [(p[0], min(p[1], head_top + head_h * 0.32)) for p in pts]
        d2.polygon(pts, fill=255)
        m = dome | (cv.arr(im2) & (np.arange(cv.h)[:, None] > head_top))
        if hair_style in ("bob", "long"):
            im3, d3 = cv.mask()
            low = chin + (head_h * 0.18 if hair_style == "long" else -head_h * 0.06)
            d3.rectangle([cx - hw - 2.5 * u, head_top + head_h * 0.3, cx - hw * 0.70, low], fill=255)
            d3.rectangle([cx + hw * 0.70, head_top + head_h * 0.3, cx + hw + 2.5 * u, low], fill=255)
            m |= cv.arr(im3)
        if hair_style in ("spiky", "messy"):
            im4, d4 = cv.mask()
            nt = 7 if hair_style == "spiky" else 9
            for j in range(nt):
                ang = math.radians(-168 + 156 * j / (nt - 1) + (rnd() - 0.5) * 12)
                bx, by_ = cx + math.cos(ang) * hw * 0.85, head_top + head_h * 0.3 + math.sin(ang) * head_h * 0.38
                ln = head_h * (0.26 if hair_style == "spiky" else 0.16) * (0.75 + rnd() * 0.5)
                tip = (bx + math.cos(ang) * ln, by_ + math.sin(ang) * ln)
                wb = head_h * 0.11
                d4.polygon([(bx - math.sin(ang) * wb, by_ + math.cos(ang) * wb), (bx + math.sin(ang) * wb, by_ - math.cos(ang) * wb), tip], fill=255)
            m |= cv.arr(im4)
        if hair_style == "topknot":
            im5, d5 = cv.mask()
            r = head_h * 0.15
            d5.ellipse([cx - r, head_top - r * 1.6, cx + r, head_top + r * 0.3], fill=255)
            cv.part(cv.arr(im5), hair_col)
        cv.part(m, hair_col, shade=max(1, int(hw * 0.35)))
        hl = mix(hair_col, pal.white, .35)
        for j in range(2 if hair_style in ("spiky", "messy", "long", "ponytail") else 0):
            x0 = cx - hw * (0.55 - 0.25 * j)
            for s_ in range(int(head_h * 0.14)):
                cv.px(x0 + s_ * 0.6, head_top + head_h * 0.05 + s_, hl)
        if hair_style == "topknot" and "topknot_pin" in extras:
            cv.px(cx - head_h * 0.25, head_top - head_h * 0.12, pal(ecol.get("topknot_pin"), "frost"), int(head_h * 0.5), max(1, int(u)))

    # ================= headwear =================
    if "headband" in extras:
        im, d = cv.mask()
        yb = head_top + head_h * 0.27
        d.rectangle([cx - hw - 1.5 * u, yb, cx + hw + 1.5 * u, yb + max(2, 2.5 * u)], fill=255)
        cv.part(cv.arr(im), pal(ecol.get("headband"), "red"), shade=1, hi=False)
    if "goggles" in extras:
        yb = head_top + head_h * 0.16
        cv.px(cx - hw - 1.5 * u, yb + 1 * u, pal.ink, int(2 * hw + 3 * u), max(2, int(2.5 * u)))
        for sgn in (-1, 1):
            im, d = cv.mask()
            r = head_h * 0.11
            gx = cx + sgn * hw * 0.42
            d.ellipse([gx - r, yb + 2 * u - r, gx + r, yb + 2 * u + r], fill=255)
            cv.part(cv.arr(im), pal(ecol.get("goggles"), "red"), shade=1, hi=False)
            cv.px(gx - r * 0.4, yb + 2 * u - r * 0.4, pal.white, max(1, int(u)), max(1, int(u)))
    if "glasses" in extras:
        for sgn in (-1, 1):
            ex = cx + sgn * hw * 0.42 - ew / 2 - 1
            for (x, y, w_, h_) in ((ex, ey - 1, ew + 2, 1), (ex, ey + eh, ew + 2, 1), (ex, ey - 1, 1, eh + 2), (ex + ew + 1, ey - 1, 1, eh + 2)):
                cv.px(x, y, pal.ink, w_, h_)
    if "hat_cone" in extras:
        im, d = cv.mask()
        d.polygon([(cx - hw * 2.0, head_top + head_h * 0.18), (cx + hw * 2.0, head_top + head_h * 0.18), (cx, head_top - head_h * 0.45)], fill=255)
        cv.part(cv.arr(im), pal(ecol.get("hat_cone"), "beige"))
    if "scarf" in extras:
        im, d = cv.mask()
        d.rounded_rectangle([cx - head_w * 0.42, neck_top + head_h * 0.02, cx + head_w * 0.42, sy + 3 * u], radius=2 * u, fill=255)
        capsule(d, (cx + head_w * 0.2, sy + 2 * u), (cx + head_w * 0.35 + (k % 2) * u, sy + torso_h * 0.4), 2 * u)
        cv.part(cv.arr(im), pal(ecol.get("scarf"), "red"))
    return cv.rgba


def sheet(look: dict, pal: Palette, seed: str) -> Image.Image:
    W, Hc, _ = cell_size(look)
    cols = max(n for _, n in ROWS.values())
    out = Image.new("RGBA", (W * cols, Hc * len(ROWS)), (0, 0, 0, 0))
    for anim, (row, n) in ROWS.items():
        for k in range(n):
            out.paste(Image.fromarray(frame(look, pal, anim, k, seed), "RGBA"), (k * W, row * Hc))
    return out


def preview(items: list[tuple[str, Image.Image, dict]], bg, scale: int = 3) -> Image.Image:
    """One contact sheet: per character outfit its idle, talk, walk, point and shout frames, scaled up."""
    from PIL import ImageFont
    font = ImageFont.load_default()
    rows = []
    for label, sh, look in items:
        if look.get("_prop"):
            strip = Image.new("RGBA", sh.size, bg + (255,))
            strip.alpha_composite(sh)
            strip = strip.resize((strip.width * scale * 2, strip.height * scale * 2), Image.NEAREST)
            lab = Image.new("RGBA", (max(strip.width, 200), 16), bg + (255,))
            ImageDraw.Draw(lab).text((4, 2), label, fill=(230, 234, 240, 255), font=font)
            rows += [lab, strip]
            continue
        W, Hc, _ = cell_size(look)
        picks = [(0, 0), (1, 1), (2, 0), (2, 2), (3, 0), (4, 0)]
        strip = Image.new("RGBA", (W * len(picks), Hc), bg + (255,))
        for j, (r, c) in enumerate(picks):
            strip.alpha_composite(sh.crop((c * W, r * Hc, (c + 1) * W, (r + 1) * Hc)), (j * W, 0))
        strip = strip.resize((strip.width * scale, strip.height * scale), Image.NEAREST)
        lab = Image.new("RGBA", (strip.width, 16), bg + (255,))
        ImageDraw.Draw(lab).text((4, 2), label, fill=(230, 234, 240, 255), font=font)
        rows += [lab, strip]
    w = max(r.width for r in rows)
    out = Image.new("RGBA", (w, sum(r.height for r in rows)), bg + (255,))
    y = 0
    for r in rows:
        out.alpha_composite(r, (0, y))
        y += r.height
    return out


def save(sh: Image.Image, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    sh.save(path, optimize=True)
    return path


# --- props: weapons and things ----------------------------------------------------------------------------------
#
#   look: {kind: sword, length: 46, blade: steel_l, edge: frost, guard: wings|cross|ring|disc|none, guard_color: ink,
#          grip: dusk, tassel: red, glow: glow, rust: 0..1, nicks: 0..4}
#         {kind: saber | spear | staff | dagger (sword options)}  {kind: talisman, paper: "#e8dcb0", ink: red, glyph: 0..9}
#         {kind: bottle, shape: round|tall|gourd, glass: ice, liquid: violet, cork: brown, glow: true}
#         {kind: crystal, color: glow, size: 12}   {kind: cube, color: frost, glow: glow, size: 14}
#         {kind: book, color: red, thick: 4}
# A prop sheet is one row of frames: frame 0 still, frames 1..3 a glow pulse (for things that glow), drawn pointing right.

PROP_FRAMES = 4


def prop_size(look: dict) -> tuple[int, int]:
    k = look.get("kind", "sword")
    if k in ("sword", "saber", "spear", "staff", "dagger"):
        L = int(look.get("length", {"spear": 70, "staff": 64, "dagger": 22}.get(k, 46)))
        return L + 8, max(14, int(L * 0.32)) | 1
    s = int(look.get("size", {"talisman": 16, "bottle": 14, "crystal": 12, "cube": 14, "book": 14}.get(k, 14)))
    return {"talisman": (s // 2 + 4, s + 4), "bottle": (s + 4, int(s * 1.5) + 4), "book": (s + 6, s // 2 + 6)}.get(k, (s + 6, s + 6))


def prop_frame(look: dict, pal: Palette, k: int = 0, seed: str = "p") -> np.ndarray:
    W, H = prop_size(look)
    cv = Canvas(W, H, pal)
    kind = look.get("kind", "sword")
    rnd = _rng(seed)
    pulse = [0.0, 0.5, 1.0, 0.5][k % 4]
    if kind in ("sword", "saber", "spear", "staff", "dagger"):
        L = W - 8
        cy = H // 2
        x0 = 3
        blade = pal(look.get("blade"), "steel_l")
        edge = pal(look.get("edge"), "frost")
        grip_len = max(4, int(L * (0.2 if kind != "spear" else 0.62 if kind == "staff" else 0.55)))
        gx = x0 + grip_len                       # guard position
        bw = max(2, int(H * (0.18 if kind in ("sword", "dagger") else 0.22 if kind == "saber" else 0.12)))
        # grip
        im, d = cv.mask()
        d.rectangle([x0, cy - max(1, bw // 2 - 1), gx, cy + max(1, bw // 2 - 1)], fill=255)
        cv.part(cv.arr(im), pal(look.get("grip"), "dusk"), shade=1, hi=False)
        for j in range(x0 + 1, gx, 3):
            cv.px(j, cy - max(1, bw // 2 - 1), mix(pal(look.get("grip"), "dusk"), pal.white, .3), 1, 1)
        cv.px(x0 - 1, cy - 1, pal(look.get("pommel"), "steel"), 2, 3)
        if look.get("tassel"):
            tc = pal(look.get("tassel"))
            for j in range(6):
                cv.px(x0 - 1 - j // 2, cy + 2 + j, tc, 1, 1)
                cv.px(x0 - j // 2, cy + 2 + j, mix(tc, pal.ink, .3), 1, 1)
        # blade
        if kind != "staff":
            im, d = cv.mask()
            tip = x0 + L
            if kind == "spear":
                d.rectangle([gx, cy - 1, tip - 10, cy + 1], fill=255)
                cv.part(cv.arr(im), pal(look.get("grip"), "dusk"), shade=1, hi=False)
                im, d = cv.mask()
                d.polygon([(tip - 12, cy - bw - 1), (tip, cy), (tip - 12, cy + bw + 1), (tip - 14, cy)], fill=255)
            elif kind == "saber":
                d.polygon([(gx, cy - bw // 2), (tip - 6, cy - bw // 2 - 2), (tip, cy - bw // 2 - 4), (tip - 3, cy + 1), (gx, cy + bw // 2 + 1)], fill=255)
            else:
                d.polygon([(gx, cy - bw // 2), (tip - bw, cy - bw // 2), (tip, cy), (tip - bw, cy + bw // 2), (gx, cy + bw // 2)], fill=255)
            m = cv.arr(im)
            cv.part(m, blade, shade=None, hi=False)
            ys, xs = np.where(m)
            top = {}
            for y_, x_ in zip(ys, xs):
                top[x_] = min(top.get(x_, 10 ** 6), y_)
            for x_, y_ in top.items():                       # the lit edge
                cv.px(x_, y_, edge)
            if kind in ("sword", "dagger"):
                for x_ in range(gx + 2, tip - bw - 1):     # fuller
                    cv.px(x_, cy, mix(blade, pal.ink, .35))
            rust = float(look.get("rust", 0))
            for _ in range(int(rust * L * 0.6)):
                x_ = int(gx + rnd() * (tip - gx - 4))
                y_ = int(cy - bw // 2 + rnd() * bw)
                if 0 <= y_ < H and m[y_, x_]:
                    cv.px(x_, y_, mix(blade, (120, 64, 40), .55))
            for n in range(int(look.get("nicks", 0))):
                x_ = int(gx + (n + 1) * (tip - gx) / (int(look.get("nicks", 0)) + 1))
                cv.px(x_, cy + bw // 2, pal.ink, 1, 1)
            if look.get("glow"):
                gc = pal(look.get("glow"))
                for x_ in range(gx + 3, tip - bw, 4):
                    if (x_ // 4 + k) % 2 == 0:
                        cv.px(x_, cy, mix(gc, pal.white, pulse * 0.5), 1, 1)
        else:
            im, d = cv.mask()
            d.rectangle([x0, cy - 1, x0 + L, cy + 1], fill=255)
            cv.part(cv.arr(im), pal(look.get("grip"), "dusk"), shade=1, hi=False)
            im, d = cv.mask()
            d.ellipse([x0 + L - 6, cy - 4, x0 + L + 2, cy + 4], fill=255)
            cv.part(cv.arr(im), pal(look.get("glow"), "glow"), shade=1)
        # guard
        guard = look.get("guard", "cross" if kind != "spear" else "none")
        gc = pal(look.get("guard_color"), "steel")
        im, d = cv.mask()
        if guard == "cross":
            d.rectangle([gx - 1, cy - bw - 2, gx + 1, cy + bw + 2], fill=255)
        elif guard == "ring":
            d.ellipse([gx - 3, cy - bw - 1, gx + 3, cy + bw + 1], fill=255)
        elif guard == "disc":
            d.ellipse([gx - 2, cy - bw - 3, gx + 2, cy + bw + 3], fill=255)
        elif guard == "wings":                              # two open wings (Small Black's guard)
            flap = [0, 1, 2, 1][k % 4]
            for sgn in (-1, 1):
                d.polygon([(gx + 1, cy + sgn * 1), (gx - 6, cy + sgn * (bw + 6 - flap)), (gx - 2, cy + sgn * (bw + 2)),
                           (gx - 8, cy + sgn * (bw + 3 - flap)), (gx + 2, cy + sgn * 2)], fill=255)
        cv.part(cv.arr(im), gc, shade=1)
    elif kind == "talisman":
        paper = pal(look.get("paper"), "#e8dcb0")
        im, d = cv.mask()
        d.rectangle([2, 2, W - 3, H - 3], fill=255)
        cv.part(cv.arr(im), paper, shade=1)
        ic = pal(look.get("ink"), "red")
        g_ = int(look.get("glyph", 0))
        cx = W // 2
        cv.px(cx - 1, 4, ic, 3, 1)
        for j in range(5, H - 5, 2):
            cv.px(cx - (1 if (j + g_) % 4 == 0 else 0), j, ic, 1 + ((j + g_) % 3 == 0), 1)
        cv.px(cx - 2, H - 7, ic, 5, 1)
        cv.px(cx - 1, H // 2, mix(ic, pal.white, pulse * .5), 3, 2)
    elif kind == "bottle":
        s = W - 4
        glass = pal(look.get("glass"), "ice")
        liq = pal(look.get("liquid"), "violet")
        shape = look.get("shape", "round")
        im, d = cv.mask()
        if shape == "tall":
            d.rounded_rectangle([3, H * 0.35, W - 4, H - 3], radius=2, fill=255)
        elif shape == "gourd":
            d.ellipse([3, H * 0.5, W - 4, H - 3], fill=255)
            d.ellipse([5, H * 0.28, W - 6, H * 0.58], fill=255)
        else:
            d.ellipse([2, H * 0.32, W - 3, H - 2], fill=255)
        body = cv.arr(im)
        im2, d2 = cv.mask()
        d2.rectangle([W // 2 - 2, 3, W // 2 + 1, H * 0.4], fill=255)
        neck = cv.arr(im2)
        cv.part(body | neck, glass, shade=1)
        lv = body.copy()
        lv[: int(H * 0.55)] = False
        lv &= ~_shift(_dilate(~body), 0, 0)
        cv.paint(lv, mix(liq, pal.white, pulse * .25 if look.get("glow") else 0))
        cv.px(W // 2 - 2, 2, pal(look.get("cork"), "brown"), 4, 3)
        cv.px(5, int(H * 0.6), pal.white, 1, 2)
    elif kind == "crystal":
        c = pal(look.get("color"), "glow")
        im, d = cv.mask()
        d.polygon([(W // 2, 2), (W - 3, H // 2), (W // 2, H - 3), (2, H // 2)], fill=255)
        cv.part(cv.arr(im), mix(c, pal.white, pulse * .3))
        cv.px(W // 2 - 1, H // 2 - 2, pal.white, 2, 2)
    elif kind == "cube":
        c = pal(look.get("color"), "frost")
        gl = pal(look.get("glow"), "glow")
        s = W - 6
        im, d = cv.mask()
        d.polygon([(3, 6), (3 + s * 0.6, 3), (W - 3, 6), (W - 3, H - 6), (3 + s * 0.4, H - 3), (3, H - 6)], fill=255)
        cv.part(cv.arr(im), c)
        cv.px(3, 6, mix(c, pal.white, .4), int(s * 0.6), 1)
        on = float(look.get("on", 0))
        if on:
            cv.px(W // 2 - 2, H // 2 - 2, mix(gl, pal.white, pulse * .5), 4, 4)
        else:
            cv.px(W // 2 - 1, H // 2 - 1, mix(c, pal.ink, .5), 2, 2)
    elif kind == "book":
        c = pal(look.get("color"), "red")
        im, d = cv.mask()
        d.rectangle([2, 3, W - 3, H - 3], fill=255)
        cv.part(cv.arr(im), c, shade=1)
        cv.px(3, H - 5, pal("#e8dcb0"), W - 7, 1)
        cv.px(5, 5, mix(c, pal.white, .4), W // 3, 1)
    return cv.rgba


def prop_sheet(look: dict, pal: Palette, seed: str) -> Image.Image:
    W, H = prop_size(look)
    out = Image.new("RGBA", (W * PROP_FRAMES, H), (0, 0, 0, 0))
    for k in range(PROP_FRAMES):
        out.paste(Image.fromarray(prop_frame(look, pal, k, seed), "RGBA"), (k * W, 0))
    return out
