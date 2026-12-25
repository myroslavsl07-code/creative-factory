"""Actors of a downloaded pack baked for the scenes: PROJECT/packs.yaml -> PROJECT/scenes/_pack.js.

    python -m factory.packactors PROJECT [--packs D:/creative-factory/packs]

Source: Xianxia Pixel Pack (CC0): frame-by-frame heroes at one body scale (~80 px), feet line and head column of every
animation in its pack.json. Each actor is recoloured into the project's cold palette (RECOLOR) and drawn 1:1 on the
scene grid, so the pixel size stays one. In a scene: `packActor(g, id, anim, t, x, gy, {dir, fps, frame, once})`.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

from .heads import SKINS, head

from . import project

SMOOTH = ("idle", "walk", "combo1", "combo2", "combo3")
FRAMED = ("jump", "fall", "dash", "cast", "block", "attack")


def _ramp(lum, stops):
    """lum 0..1 -> colour on a ramp of hex stops."""
    pts = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in stops], float)
    x = np.clip(lum, 0, 1) * (len(pts) - 1)
    i = np.minimum(x.astype(int), len(pts) - 2)
    f = (x - i)[..., None]
    return pts[i] * (1 - f) + pts[i + 1] * f


def disarmed(im: Image.Image) -> Image.Image:
    """The hero without the blade in his hand (his sword flies by itself): the grey steel and the outline that
    belongs only to it are cut out; pixels that touch cloth or skin stay."""
    a = np.asarray(im.convert("RGBA")).copy()
    rgb = a[..., :3].astype(int)
    mx, mn, on = rgb.max(-1), rgb.min(-1), a[..., 3] > 110
    steel = on & (mx > 58) & ((mx - mn) < mx * 0.3) & (rgb[..., 2] >= rgb[..., 0] - 6)
    dark = on & (mx <= 58)
    body = on & ~steel & ~dark

    def near(m, n):
        out = m.copy()
        for _ in range(n):
            p = np.pad(out, 1)
            out = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        return out
    thick = near(~near(~dark, 1), 2) & dark                      # trousers and boots are dark too, but not one pixel thin
    gone = steel & ~near(body, 1)
    gone |= dark & ~thick & near(gone, 2) & ~near(body, 1)
    leg = gone & near(thick, 3)                                  # where the blade crossed the trousers they are drawn shut
    a[leg, :3] = (26, 26, 32)
    a[gone & ~leg, 3] = 0
    for _ in range(2):                                           # crumbs of the outline left hanging in the air
        solid = a[..., 3] > 110
        p = np.pad(solid.astype(int), 1)
        k = sum(p[1 + dy: p.shape[0] - 1 + dy, 1 + dx: p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - 1
        a[solid & (k < 3), 3] = 0
    return Image.fromarray(a)


def head_of(f: np.ndarray, bx: int) -> tuple[int, int] | None:
    """(top row, middle column) of the head in one frame: the first rows at least 8 px wide near the spine."""
    solid = f[..., 3] > 110
    lo = max(0, bx - 22)
    band = solid[:, lo: bx + 26]
    rows = np.nonzero(band.sum(1) >= 8)[0]
    if not len(rows):
        return None
    top = int(rows[0])
    xs = np.nonzero(band[top + 2: top + 9].any(0))[0]
    return top, lo + int(round(xs.mean()))


def widened(im: Image.Image, w: int, bx: int, by: int, neck: int = 0) -> tuple[Image.Image, int]:
    """A fat man out of a strong one: the columns around the spine are doubled in every frame (by = extra px).
    Above the neck (px below the top of the figure) only the head is moved, so it keeps its shape."""
    n, h = im.width // w, im.height
    out = Image.new("RGBA", ((w + by) * n, h))
    for i in range(n):
        f, x = im.crop((i * w, 0, i * w + w, h)), i * (w + by)
        a = max(0, bx - by // 2)
        hd = head_of(np.asarray(f), bx)
        cut = hd[0] + neck if neck and hd else 0
        if cut:
            c0, c1 = max(0, hd[1] - 9), min(w, hd[1] + 9)
            out.paste(f.crop((0, 0, c0, cut)), (x, 0))
            out.paste(f.crop((c1, 0, w, cut)), (x + c1 + by, 0))
            out.paste(f.crop((c0, 0, hd[1] - 1, cut)), (x + c0 + by // 2 - 3, 0))         # the head: 3 px of fat at the back
            out.paste(f.crop((hd[1] - 4, 0, hd[1] - 1, cut)), (x + hd[1] - 4 + by // 2, 0))
            out.paste(f.crop((hd[1] - 1, 0, c1, cut)), (x + hd[1] - 1 + by // 2, 0))
        out.paste(f.crop((0, cut, a, h)), (x, cut))
        out.paste(f.crop((a, cut, a + by, h)).resize((2 * by, h - cut), 0), (x + a, cut))
        out.paste(f.crop((a + by, cut, w, h)), (x + a + 2 * by, cut))
    return out, w + by


# Heads drawn by hand (22.12.2026: «если что-то не сходится, рисуй сам»), looking right; stamped on every frame at the head's place.
INKS = {"k": "#0e1019", "h": "#1d2236", "H": "#3a4666", "r": "#a82f40", "R": "#e0566a", "s": "#e39a86", "l": "#f2b8a0", "d": "#b8685f",
        "c": "#d9606a", "w": "#e8eaf0", "W": "#9fb0c8", "b": "#5a1f2b", "t": "#e0b49e", "u": "#b98a78"}
LEUNG_HEAD = """
....k.kk..kk.k......
...khkhhkkhhkhkk....
..khhhhhhhhhhhhhk...
.khhHhhhHhhhhHhhhk..
.khhhhHhhhhHhhhhhhk.
khhrrrrrrrrrrrrrrrk.
kRrRrrrrRrrrrrRrrrk.
khhhdssssslsssslssk.
khhdssskkkksslkkksk.
khdssssswkkslswkksk.
.kdsssssssslllssssk.
.kdscccsssdllldcccsk
.kdsccccsssdddsccccsk
.kddsccssssssssscssk
..kdssssskkkkkksssdk
..kddsssssddddssssk.
...kdddsssssssssdkk.
....kkddddddddddk...
......kkkkkkkkkk....
"""
MASTER_HEAD = """
...kkkkkk....
..kwwwwwwk...
.kwwwwwwwwk..
.kwWwwwwttk..
.kwWwwttttuk.
.kWwwtWWtWWk.
.kWwuttktktk.
..kWuttttttuk
..kWuttttuuk.
..kWwwttttuk.
..kwwwwwwwwk.
..kwwwwbbwwk.
...kwwwwwwwk.
...kwwwwwwwk.
....kwwwwwk..
....kWwwwwk..
.....kwwwk...
.....kWwk....
......kk.....
"""


def stamp(f: np.ndarray, art: str, x0: int, y0: int, clear: int, open_mouth: bool = False) -> None:
    """A drawn head over the old one: the old head is wiped first (rows y0..y0+clear), then the art is laid 1:1."""
    rows = art.strip("\n").split("\n")
    if open_mouth:
        rows[14], rows[15] = "..kdsssssskwwwkssdk.", "..kddsssskbbbksssk.."
    H, w = f.shape[:2]
    f[max(0, y0): max(0, y0 + clear), max(0, x0 + 1): x0 + len(rows[0]) - 1, 3] = 0
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            y, x = y0 + dy, x0 + dx
            if ch != "." and 0 <= y < H and 0 <= x < w:
                f[y, x] = (*[int(INKS[ch][k: k + 2], 16) for k in (1, 3, 5)], 255)


def dressed(im: Image.Image, how: str, w: int, bx: int, anim: str) -> Image.Image:
    """What the book says and the pack does not have, painted on every frame (cast.yaml: outfits)."""
    a = np.asarray(im.convert("RGBA")).copy()
    H = a.shape[0]
    for i in range(im.width // w):
        f = a[:, i * w: i * w + w]
        hd = head_of(f, bx)
        if not hd:
            continue
        top, cx = hd
        rgb = f[..., :3].astype(int)
        r, gg, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        on = f[..., 3] > 110
        lum = 0.3 * r + 0.55 * gg + 0.15 * b
        skin = on & (r > 95) & (r > b * 1.12) & (r > gg * 1.12) & (gg > 48)
        Y, X = np.mgrid[0:H, 0:w]

        def put(m, stops, lo, span, f=f, lum=lum):
            f[m, :3] = np.clip(_ramp((lum[m] - lo) / span, stops), 0, 255).astype("uint8")
        if how == "liyao":                               # a windbreaker with sleeves, goggles with red lenses on the forehead
            coat = ["#456685", "#7394b4", "#a9c9e8", "#d6e2f2"]
            put(skin & (Y > top + 17) & (Y < top + 36) & (abs(X - bx) < 19), coat, 70, 150)
            red = on & (r > gg * 1.7) & (r > b * 1.35) & (r > 70)
            put(red & (Y > top + 16), ["#252b3b", "#456685"], 20, 90)
            put(red & (Y <= top + 16), ["#0e1019", "#252b3b"], 20, 90)              # the strap of the goggles
            y0 = top + 5
            for x0, ww in ((cx - 1, 5), (cx + 4, 5)):
                f[y0 - 1: y0 + 4, x0: x0 + ww + 1] = (14, 16, 25, 255)
                f[y0: y0 + 3, x0 + 1: x0 + ww] = (208, 52, 70, 255)
                f[y0, x0 + 1: x0 + 3] = (255, 176, 176, 255)
        elif how == "leung":                             # a scavenger, not a monk: hair, a red band, a red fat face, a closed jacket
            put(skin & (Y > top + 9) & (Y < top + 40) & (X - bx > -27) & (X - bx < 19), ["#1a2436", "#2e4a68", "#456685", "#7394b4"], 40, 170)
            org = on & (r > b * 1.9) & (gg > b * 1.2) & (Y > top + 12) & (Y < top + 46) & (abs(X - bx) < 16)
            put(org, ["#2e4a68", "#7394b4"], 30, 150)
            stamp(f, LEUNG_HEAD, cx - 10, top - 2, 13, open_mouth=anim == "cast")
        elif how == "old_man":                           # white topknot, a full white beard
            put(on & (lum < 78) & (lum > 22) & (Y < top + 3) & (abs(X - cx) < 9), ["#7f90a8", "#d6e2f2"], 18, 45)
            stamp(f, MASTER_HEAD, cx - 7, top - 1, 14)
    return Image.fromarray(a)


def unstaffed(im: Image.Image, w: int) -> Image.Image:
    """The hero without the pole he carries: in every frame the longest straight brown line is found and wiped;
    where it crossed the body the picture is closed from the side."""
    a = np.asarray(im.convert("RGBA")).copy()
    H = a.shape[0]
    for i in range(im.width // w):
        f = a[:, i * w: i * w + w]
        rgb = f[..., :3].astype(int)
        r, gg, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        on = f[..., 3] > 110
        Y, X = np.nonzero(on & (gg >= b) & (r < 200))
        best = (0, 0.0, 0.0)
        for ang in np.arange(0, 180, 1.5):
            c, sn = np.cos(np.radians(ang)), np.sin(np.radians(ang))
            d, u = X * c + Y * sn, -X * sn + Y * c
            q = np.round(d).astype(int)
            for v in np.unique(q):
                sel = abs(d - v) <= 1.2
                xs, ys = X[sel], Y[sel]
                air = np.ones(len(xs), bool)
                for z in (5, -5):
                    x1, y1 = np.round(xs + c * z).astype(int), np.round(ys + sn * z).astype(int)
                    ok = (x1 >= 0) & (x1 < w) & (y1 >= 0) & (y1 < H)
                    air &= ~np.where(ok, on[np.clip(y1, 0, H - 1), np.clip(x1, 0, w - 1)], False)
                n = len(np.unique(np.round(u[sel][air])))
                if n > best[0]:
                    best = (n, ang, float(v))
        n, ang, v = best
        if n < 24:
            continue
        c, sn = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        yy, xx = np.mgrid[0:H, 0:w]
        band = on & (abs(xx * c + yy * sn - v) <= 3.2)
        nx, ny = int(round(c * 6)), int(round(sn * 6))
        for y, x in zip(*np.nonzero(band)):
            p, q = (y - ny, x - nx), (y + ny, x + nx)
            ok = [0 <= m[0] < H and 0 <= m[1] < w and on[m] for m in (p, q)]
            if all(ok):
                f[y, x] = f[p if abs((y * sn + x * c) - v) % 2 < 1 else q]
            else:
                f[y, x, 3] = 0
    return Image.fromarray(a)


def outfitted(im: Image.Image, o: dict, w: int, bx: int, foot: int) -> Image.Image:
    """Any pack hero in a described outfit: cloth and trim by ramps, skin by tone, dark parts by `dark`, patterns:
    camo, plates (metal), sleeves (bare arms covered), bare (arms and legs shown), belt, coat (long tails), bells."""
    a = np.asarray(im.convert("RGBA")).copy()
    H = a.shape[0]
    ramp = {k: [str(c) for c in o[k]] for k in ("cloth", "trim", "dark") if o.get(k)}
    st, lt, dk = SKINS[(o.get("head") or {}).get("skin", o.get("skin", "light"))]
    for i in range(im.width // w):
        f = a[:, i * w: i * w + w]
        hd = head_of(f, bx)
        if not hd:
            continue
        top, cx = hd[0], hd[1] + int(o.get("cx", 0))
        rgb = f[..., :3].astype(int)
        r, gg, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        on = f[..., 3] > 110
        mx = rgb.max(-1)
        lum = 0.3 * r + 0.55 * gg + 0.15 * b
        Y, X = np.mgrid[0:H, 0:w]
        orange = (r > b * 1.9) & (gg > b * 1.15) & (mx > 60)                       # the monk's robe
        skin = on & (r > 105) & (r > gg * 1.2) & (r > b * 1.25) & (gg > 55) & ~orange
        red = on & (r > gg * 1.8) & (r > b * 1.5) & (r > 60) & ~skin & ~orange
        dark = on & (mx <= 52)
        cloth = on & ~skin & ~red & ~dark
        own = not o.get("head")                          # the pack's own head stays: only hair, skin and small things change
        body = Y > top + int(o.get("neck", 17)) if own else Y > -1
        if o.get("rough"):                               # the beggar's rags are nearly skin-coloured
            skin = on & (r > 150) & (r > gg * 1.25) & (gg > 85)
            cloth = on & ~skin & ~red & ~dark
        if o.get("clad"):                                # nothing of the body is bare
            cloth, skin = cloth | skin, skin & False

        def put(m, stops, lo, span, f=f, lum=lum):
            if m.any():
                f[m, :3] = np.clip(_ramp((lum[m] - lo) / span, stops), 0, 255).astype("uint8")
        blade = cloth & body & (mx - rgb.min(-1) < 26) & (mx > 105) & (abs(X - bx) > 9) & (Y > top + 30) if o.get("blade") else on & False
        cloth = cloth & ~blade
        if blade.any():                                  # a weapon keeps its metal
            put(blade, [str(c) for c in o["blade"]], 95, 120)
        put(cloth & body, ramp["cloth"], float(o.get("lo", 35)), float(o.get("span", 130)))
        put(red & body, ramp.get("trim", ramp["cloth"]), 20, 80)
        if "dark" in ramp:
            put(dark & body & (mx > 24), ramp["dark"], 20, 30)
        if o.get("sleeves"):
            put(skin & body & (Y < top + 38) & (abs(X - bx) < 24), ramp["cloth"], 60, 160)
            skin = skin & ~((Y < top + 38) & (abs(X - bx) < 24))
        put(skin & body, [dk, st, lt], 60, 150)
        if o.get("bare"):                                # training clothes: arms and shins are skin
            put((cloth | red) & (Y > top + 17) & (Y < top + 40) & (abs(X - bx) > 6), [dk, st, lt], 25, 90)
            put(on & (mx > 24) & (Y > foot - 24) & (Y < foot - 7), [dk, st, lt], 10, 60)
        if o.get("camo"):
            tones = [tuple(int(c[k: k + 2], 16) for k in (1, 3, 5)) for c in o["camo"]]
            v = np.sin(X * 0.55 + Y * 0.31) + np.sin(Y * 0.62 - X * 0.23) + np.sin((X + Y) * 0.17)
            for q, t in ((1.0, tones[0]), (-0.9, tones[1])):
                m = (cloth | dark) & ~blade & body & (mx > 24) & ((v > q) if q > 0 else (v < q))
                f[m, :3] = (np.array(t) * np.clip(0.55 + lum[m, None] / 190, 0.5, 1.25)).clip(0, 255).astype("uint8")
        if o.get("plates"):                              # seams and rivets of armour
            m = cloth & body & ((Y - top) % 9 == 0)
            f[m, :3] = (f[m, :3] * 0.55).astype("uint8")
            m = cloth & body & ((Y - top) % 9 == 1)
            f[m, :3] = np.minimum(255, f[m, :3].astype(int) + 46).astype("uint8")
        if o.get("coat"):                                # the long tails of an open coat behind the legs
            t = [tuple(int(c[k: k + 2], 16) for k in (1, 3, 5)) for c in ramp["cloth"]]
            for y in range(foot - 40, foot - 9):
                k = (y - foot + 40) / 31
                for x in range(int(bx - 13 - 6 * k), int(bx - 1 - 2 * k)):
                    if 0 <= x < w and f[y, x, 3] < 110:
                        f[y, x] = (*(t[0] if x % 5 else t[1]), 255)
                x = int(bx - 13 - 6 * k)
                if 0 <= x < w and f[y, x, 3] > 110:
                    f[y, x] = (14, 16, 25, 255)
        if o.get("bells"):                               # red thread with small bells round the ankles
            for x in range(w):
                y = foot - 9
                if f[y, x, 3] > 110:
                    f[y, x] = (176, 44, 60, 255) if x % 3 else (214, 226, 242, 255)
        if own:
            face = (Y <= top + int(o.get("neck", 17))) & on & (abs(X - cx) < 24)
            fs = face & (r > 95) & (r > gg * 1.12) & (r > b * 1.12) & (gg > 45)
            if o.get("skin"):
                put(fs, [dk, st, lt], 60, 150)
            if o.get("hair"):
                put(face & ~fs & (lum < 95) & ~red & ((Y < top + 8) | (X < cx)), o["hair"], 12, 55)
            if o.get("no_knot"):                         # a schoolboy of our days: no topknot
                f[(Y < top) & (abs(X - cx) < 14), 3] = 0
            if o.get("band"):
                put(face & red, o["band"], 20, 80)
            if o.get("short"):                           # the tail is cut, the hair stands up
                f[(Y < top + 27) & (X < cx - 7) & ~((abs(X - bx) < 11) & (Y > top + 16)), 3] = 0
                c0 = [int(o["hair"][0][k: k + 2], 16) for k in (1, 3, 5)]
                c1 = [int(o["hair"][-1][k: k + 2], 16) for k in (1, 3, 5)]
                for j, x in enumerate(range(cx - 9, cx + 8, 3)):
                    hh = (3, 5, 4, 6, 4, 3)[j % 6]
                    for q in range(hh):
                        for z in range(max(1, 3 - q)):
                            yy, xx = top + 3 - q, x + z - q // 2
                            if 0 <= yy < H and 0 <= xx < w:
                                f[yy, xx] = (*(c1 if q > 1 and z == 0 else c0), 255)
                for yy in range(top + 3, top + 13):
                    for xx in range(cx - 9, cx - 5):
                        if 0 <= xx < w and yy < top + 11 - (xx < cx - 7) * 2:
                            f[yy, xx] = (*c0, 255)
            if o.get("glasses"):
                for x0 in (cx - 1, cx + 4):
                    f[top + 9: top + 12, x0: x0 + 4] = (190, 214, 232, 255)
                    f[top + 10, x0 + 1: x0 + 3] = (40, 56, 84, 255)
                f[top + 10, cx - 6: cx - 1] = (150, 166, 188, 255)
            if o.get("eyes"):
                f[top + 10, cx + 3: cx + 5, :3] = [int(o["eyes"][k: k + 2], 16) for k in (1, 3, 5)]
            if o.get("goatee"):
                f[top + 15: top + 18, cx + 1: cx + 5] = (*[int(o["goatee"][k: k + 2], 16) for k in (1, 3, 5)], 255)
                f[top + 18, cx + 2: cx + 4] = (*[int(o["goatee"][k: k + 2], 16) for k in (1, 3, 5)], 255)
        if o.get("head"):
            f[on & (Y < top + 9) & (abs(X - cx) >= 8) & (X < cx + 16), 3] = 0          # what is left of the old neck and shoulders above the chin
            art, inks = head(o["head"])
            old = on & (Y < top + 16) & (abs(X - cx) < 12)
            if o["head"].get("keep_back"):
                old &= X > cx - 7
            f[old, 3] = 0
            y0 = top - 3 + int(o["head"].get("dy", 0))
            for dy, row in enumerate(art):
                for dx, ch in enumerate(row):
                    y, x = y0 + dy, cx - 9 + dx
                    if ch != "." and 0 <= y < H and 0 <= x < w:
                        f[y, x] = (*[int(inks[ch][k: k + 2], 16) for k in (1, 3, 5)], 255)
        if o.get("hammer"):                              # the staff becomes a smith's hammer
            z = np.nonzero((f[..., 3] > 110) & (X > cx + 12))
            if len(z[0]):
                y0, x0 = int(z[0].min()), int(z[1][z[0].argmin()])
                for y in range(max(0, y0 - 2), min(H, y0 + 13)):
                    for x in range(max(0, x0 - 11), min(w, x0 + 12)):
                        e = y in (max(0, y0 - 2), y0 + 12) or x in (x0 - 11, x0 + 11)
                        c = (14, 16, 25) if e else (148, 166, 192) if y < y0 + 1 else (96, 112, 140) if abs(x - x0) < 7 else (62, 76, 102)
                        f[y, x] = (*c, 255)
        crumbs(f)
        f[f[..., 3] < 200, 3] = 0
    return Image.fromarray(a)


def crumbs(f: np.ndarray, small: int = 70) -> None:
    """Wipes what hangs in the air: every island of pixels smaller than `small` that does not touch the figure."""
    on = f[..., 3] > 110
    seen = np.zeros(on.shape, int)
    k, size = 0, {}
    for y, x in zip(*np.nonzero(on)):
        if seen[y, x]:
            continue
        k += 1
        seen[y, x], stack, n = k, [(y, x)], 0
        while stack:
            cy, cx = stack.pop()
            n += 1
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    v, u = cy + a, cx + b
                    if 0 <= v < on.shape[0] and 0 <= u < on.shape[1] and on[v, u] and not seen[v, u]:
                        seen[v, u] = k
                        stack.append((v, u))
        size[k] = n
    if not size:
        return
    main = max(size, key=size.get)
    for q, n in size.items():
        if q != main and n < small:
            f[seen == q, 3] = 0


def beast(im: Image.Image, o: dict) -> Image.Image:
    """A monster of the pack in the tones of a demon beast of the book."""
    a = np.asarray(im.convert("RGBA")).copy()
    rgb = a[..., :3].astype(int)
    on = a[..., 3] > 110
    glow = on & (rgb[..., 2] > rgb[..., 0] * 1.5) & (rgb.max(-1) > 110)
    lum = 0.3 * rgb[..., 0] + 0.55 * rgb[..., 1] + 0.15 * rgb[..., 2]
    m = on & ~glow
    a[m, :3] = np.clip(_ramp((lum[m] - 15) / 150, o["fur"]), 0, 255).astype("uint8")
    if o.get("vein"):
        a[glow, :3] = [int(o["vein"][k: k + 2], 16) for k in (1, 3, 5)]
    a[~on, 3] = 0
    return Image.fromarray(a)


def recolor(im: Image.Image, how: str, foot: int = 0, w: int = 0, bx: int = 0) -> Image.Image:
    a = np.asarray(im.convert("RGBA")).astype(float)
    r, gg, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a[..., :3].max(-1)
    lum = (0.3 * r + 0.55 * gg + 0.15 * b)
    out = a[..., :3].copy()
    red = (r > 1.9 * gg) & (r > 1.9 * b) & (r > 60)
    brown = (r >= gg) & (gg >= b * 0.95) & (r > b * 1.18) & (mx > 38) & ~red
    skin = (r > 135) & (gg > 80) & (b > gg * 0.6) & (r > gg * 1.15)
    col = np.abs(np.arange(a.shape[1]) % w - bx)[None, :] if w else np.zeros((1, a.shape[1]))     # px away from the spine
    if how == "liyao":                                   # the brown vest -> his dusty white-steel jacket
        m = brown & ~skin & (mx < 112)
        m[max(0, foot - 27):] = False                    # the trousers and boots stay dark
        out[m] = _ramp((lum[m] - 24) / 62, ["#456685", "#7394b4", "#a9c9e8", "#d6e2f2"])
        out[red] = _ramp((lum[red] - 15) / 70, ["#7a1f2b", "#e2434f"])
    elif how == "leung":                                 # the orange robe -> patched steel work clothes
        m = (r > b * 2.1) & (gg > b * 1.25) & (mx > 60)
        q = np.pad(m, 4).astype(int)                     # a skin shadow and the staff are as orange as the robe: only wide patches are cloth
        H, W = m.shape
        across = sum(q[4:4 + H, 4 + d: 4 + d + W] for d in range(-4, 5))
        down = sum(q[4 + d: 4 + d + H, 4:4 + W] for d in range(-4, 5))
        core = m & (across >= 7) & (down >= 7)
        for _ in range(4):
            e = np.pad(core, 1)
            core = m & (e[1:-1, 1:-1] | e[:-2, 1:-1] | e[2:, 1:-1] | e[1:-1, :-2] | e[1:-1, 2:])
        m = core
        m[: max(0, foot - 64)] = False                   # nothing above the shoulders is cloth
        out[m] = _ramp((lum[m] - 25) / 130, ["#1a2436", "#2e4a68", "#456685", "#7394b4"])
    elif how in ("old_man", "anchor"):                   # the pale scholar robe -> dark steel (the master) or steel (the news)
        m = (b >= r) & (lum > 60)
        out[m] = _ramp((lum[m] - 70) / 150, ["#1a1e2e", "#2e3d58", "#456685"] if how == "old_man" else ["#2e3d58", "#7394b4", "#d6e2f2"])
    elif how == "singer":                                # the red fighting dress -> ice and violet
        out[red] = _ramp((lum[red] - 15) / 70, ["#4458b0", "#a9c9e8", "#e8eaf0"])
    elif how == "child":
        m = brown & ~skin & (mx < 112)
        out[m] = _ramp((lum[m] - 24) / 62, ["#2e3d58", "#6c7d98"])
        out[red] = _ramp((lum[red] - 15) / 70, ["#252b3b", "#3f5068"])
    elif how in ("gang", "wolf"):
        m = brown & ~skin
        if how == "gang":                                # the face stays a face
            m[: max(0, foot - 60)] = False
        if how == "wolf":                                # the breastplate glows orange in some frames: it is not skin
            y = np.arange(a.shape[0])[:, None]
            m |= (r > b * 1.12) & (mx > 38) & (col < 13) & (y > foot - 50) & (y < foot - 24)
        out[m] = _ramp((lum[m] - 20) / 120, ["#1c2233", "#3a4a66", "#6d86a3"] if how == "gang" else ["#15161f", "#33304a", "#5d5a86"])
        green = (gg > r * 1.1) & (gg > b * 1.1)
        out[green] = _ramp((lum[green] - 20) / 130, ["#252b3b", "#7394b4"])
    out = out * np.array([0.9, 0.95, 1.06]) + np.array([4, 6, 12])       # the cold night light on everything
    a[..., :3] = np.clip(out, 0, 255)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    return Image.fromarray(a.astype("uint8"))


def _uri(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


JS = r"""
// packActor: an actor of the downloaded pack, 1:1 on the grid. (x, gy) = the point between the feet. Returns {hand}.
function packActor(g, id, anim, t, x, gy, o) {
  o = o || {}; const A = window.PACK[id]; if (!A) return null;
  const S = A[anim] || A.idle, im = document.getElementById("pk-" + id + "-" + (A[anim] ? anim : "idle")), n = S.n, fps = o.fps || S.fps;
  const k = o.frame != null ? Math.min(o.frame, n - 1) : (o.once ? Math.min(n - 1, Math.max(0, Math.floor(t * fps))) : ((Math.floor(t * fps) % n) + n) % n), d = o.dir || 1;
  const live = typeof MAIN !== "undefined" && g === MAIN, P = live ? sp : Math.round;
  g.save(); g.imageSmoothingEnabled = false; g.translate(P(x), P(gy)); if (d < 0) g.scale(-1, 1);
  g.drawImage(im, k * S.w, 0, S.w, S.h, -S.bx, -S.fy, S.w, S.h);
  if (S === A.idle) {                                      // standing: one clean frame, the chest rises and falls by a fraction of a pixel
    const top = Math.round(S.fy * 0.6), up = live ? P(0.45 + 0.45 * Math.sin(t * 2.1 + S.w)) : 0;
    if (up) g.drawImage(im, 0, 0, S.w, top, -S.bx, -S.fy - up, S.w, top);
    if (o.talk && S.mouth && Math.sin(t * 17) + Math.sin(t * 11.3 + 1) > -0.2) { const m = S.mouth; g.fillStyle = "#3a1420"; g.fillRect(m[0], m[1] - up, m[2], m[3]); }
  }
  g.restore();
  return { hand: [x + d * 16, gy - 42] };
}
function packFx(g, id, t, x, y, o) {                       // one-shot effect strip centred at (x, y)
  o = o || {}; const S = window.PACKFX[id], im = document.getElementById("pkfx-" + id); if (!S || !im || t < 0) return;
  const k = Math.floor(t * (o.fps || 14)); if (k >= S.n) return; const s = o.scale || 1;
  g.save(); g.imageSmoothingEnabled = false; g.drawImage(im, k * S.w, 0, S.w, S.h, Math.round(x - S.w * s / 2), Math.round(y - S.h * s / 2), S.w * s, S.h * s); g.restore();
}
"""


def seated(im: Image.Image, bx: int, foot: int) -> tuple[Image.Image, int]:
    """Sitting cross-legged, made of the standing frame: the body comes down onto drawn folded legs."""
    a = np.asarray(im.convert("RGBA"))
    H, w = a.shape[:2]
    waist = foot - 37
    out = np.zeros((waist + 18, w, 4), "uint8")
    out[:waist] = a[:waist]
    Y, X = np.mgrid[0: waist + 18, 0:w]
    ink, mid, hi = (14, 16, 25, 255), (30, 34, 50, 255), (58, 68, 96, 255)
    u = (X - bx) / 23.0
    v = (Y - waist - 8) / 8.5
    leg = (u * u + v * v < 1) & (Y >= waist - 1)
    edge = leg & ~((X - bx) ** 2 / 21.0 ** 2 + (Y - waist - 8) ** 2 / 7.0 ** 2 < 1)
    out[leg] = mid
    out[leg & (Y < waist + 5) & (abs(X - bx) > 7)] = hi
    out[edge] = ink
    for x in range(bx - 15, bx + 16):                    # the shins cross
        y = waist + 12 - int(abs(x - bx) * 0.22)
        out[y, x] = ink
        out[y + 1, x] = hi
    for x0 in (bx - 19, bx + 12):                        # the boots
        out[waist + 11: waist + 16, x0: x0 + 8] = ink
        out[waist + 12, x0 + 1: x0 + 7] = hi
    lo = min(H, waist + 12)                              # the hands rest on the knees
    part = a[waist: lo]
    side = (part[..., 3] > 110) & (abs(np.arange(w)[None, :] - bx) >= 9) & (part[..., 0].astype(int) > 95)
    out[waist: lo][side] = part[side]
    return Image.fromarray(out), waist + 17


def _bake_mob(src: Path, meta: dict, aid: str, spec: dict, lines: list, table: dict) -> None:
    k = float(spec.get("scale", 1))
    for anim, key in (("idle", "idle"), ("walk", "move"), ("attack", "attack")):
        m, f = meta["characters"].get(f"{spec['mob']}_{key}"), src / "characters" / f"{spec['mob']}_{key}.png"
        if not m or not f.exists():
            continue
        im = Image.open(f).convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)      # the pack's beasts look left, ours look right
        w, h = m["cell"], im.height
        n = im.width // w
        im = _reversed(beast(im, spec["beast"]), w)
        if k != 1:
            w2, h2 = round(w * k), round(h * k)
            big = Image.new("RGBA", (w2 * n, h2))
            for i in range(n):
                big.paste(im.crop((i * w, 0, i * w + w, h)).resize((w2, h2), Image.NEAREST), (i * w2, 0))
            im, w, h = big, w2, h2
        if spec["beast"].get("face"):
            im = _ape_face(im, w, spec["beast"])
        rows = np.nonzero((np.asarray(im)[..., 3] > 110).any(1))[0]
        lines.append(f"document.write('<img id=\"pk-{aid}-{anim}\" style=\"display:none\" src=\"{_uri(im)}\">');")
        table[aid][anim] = {"w": w, "h": h, "n": n, "fps": 6, "bx": w // 2, "fy": int(rows[-1]) + 1}


def _reversed(im: Image.Image, w: int) -> Image.Image:
    n = im.width // w
    out = Image.new("RGBA", im.size)
    for i in range(n):
        out.paste(im.crop(((n - 1 - i) * w, 0, (n - i) * w, im.height)), (i * w, 0))
    return out


APE = """
...ffffffff...
..fFFFFFFFFf..
.fFFkkkkkkFFf.
fFkkYYYYYYkkFf
fFkYYYkkYYYkFf
fFkYYYkkYYYkFf
fFkkYYYYYYkkFf
.fFFkkkkkkFFf.
fFsskssssksFFf
fFswkssswkssFf
fFssssssssssFf
.fssskssksssf.
.fskkkkkkkksf.
.fskwkwwkwksf.
..fskkkkkksf..
...ffssssff...
"""


def _ape_face(im: Image.Image, w: int, o: dict) -> Image.Image:
    a = np.asarray(im).copy()
    ink = {"f": o["fur"][0], "F": o["fur"][2], "k": "#0e1019", "Y": o.get("eye", "#b9b36a"), "s": o.get("skin", "#7d5a68"), "w": "#e8eaf0"}
    rows = APE.strip("\n").split("\n")
    if o["face"] == "three":                             # two eyes and a third one on the forehead
        rows[2:8] = [".fFFFkkkkFFFf.", ".fFFkYYYYkFFf.", "fFFkYYkkYYkFFf", "fFFkYYkkYYkFFf", "fFFFkYYYYkFFFf", "fFFFFkkkkFFFFf"]
    for i in range(a.shape[1] // w):
        f = a[:, i * w: i * w + w]
        hd = np.nonzero((f[..., 3] > 110).sum(1) >= 8)[0]
        xs = np.nonzero((f[hd[0]: hd[0] + 12, :, 3] > 110).any(0))[0]
        z = int(o.get("big", 1))
        H = f.shape[0]
        yy, xx = np.mgrid[0:H, 0:w]
        fur = (f[..., 3] > 110) & (((xx * 7 + yy * 3 + (xx // 3) * 5) % 11) < 3)
        f[fur, :3] = (f[fur, :3] * 0.72).astype("uint8")
        x0, y0 = int(xs.mean()) - 7 * z + 4, int(hd[0]) - 1
        for dy, r in enumerate([q for q in rows for _ in range(z)]):
            for dx, c in enumerate([q for q in r for _ in range(z)]):
                if c != "." and 0 <= y0 + dy < f.shape[0] and 0 <= x0 + dx < w:
                    f[y0 + dy, x0 + dx] = (*[int(ink[c][k: k + 2], 16) for k in (1, 3, 5)], 255)
    return Image.fromarray(a)


def bake(name: str, packs: Path) -> Path:
    pdir = project.find(name)
    cfg = yaml.safe_load((pdir / "packs.yaml").read_text(encoding="utf-8"))
    src = next(packs.glob("xianxia/*/Xianxia_Pixel_Pack"))
    meta = json.loads((src / "pack.json").read_text(encoding="utf-8"))
    lines, table = ["// Baked by `python -m factory.packactors` from packs.yaml (Xianxia Pixel Pack, CC0): do not edit."], {}
    sets: dict[str, tuple[list, dict]] = {}
    core = (lines, table)
    for aid, spec in cfg["actors"].items():
        lines, table = sets.setdefault(spec["set"], ([lines[0]], {})) if spec.get("set") else core
        table[aid] = {}
        if spec.get("mob"):
            _bake_mob(src, meta, aid, spec, lines, table)
            continue
        for anim in SMOOTH + FRAMED:
            if anim not in spec.get("anims", SMOOTH + FRAMED):
                continue
            smooth = anim in SMOOTH
            key = f"xf_hero_{spec.get('smooth', spec['hero']) if smooth else spec['hero']}_{anim}"
            m = (meta["smooth_animations"] if smooth else meta["characters"]).get(key)
            f = src / "characters" / ("smooth" if smooth else "") / f"{key}.png"
            if not m or not f.exists():
                continue
            w, h = m["cell"] if isinstance(m["cell"], list) else (m["cell"], m["cell_h"])
            im = Image.open(f).convert("RGBA")
            n, fps = im.width // w, m.get("fps", 12)
            if anim == "idle":                           # the frames of a breath differ by stray pixels and flicker: one frame, moved in JS
                im, n = im.crop((0, 0, w, h)), 1
            if n > 16:                                   # a 45-frame idle: every third frame is the same breath
                keep = list(range(0, n, 3))
                new = Image.new("RGBA", (w * len(keep), h))
                for i, k in enumerate(keep):
                    new.paste(im.crop((k * w, 0, k * w + w, h)), (i * w, 0))
                im, n, fps = new, len(keep), 5
            bx = m["body_x"]
            if spec.get("disarm"):
                im = disarmed(im)
            if spec.get("wider"):
                im, w = widened(im, w, bx, int(spec["wider"]), int(spec.get("neck", 0)))
                bx += int(spec["wider"]) // 2
            if spec.get("unstaff"):
                im = unstaffed(im, w)
            if spec.get("recolor"):
                im = recolor(im, spec["recolor"], m["foot_y"], w, bx)
            pad = 6 if spec.get("dress") or spec.get("outfit") else 0
            if pad:
                tall = Image.new("RGBA", (im.width, h + pad))
                tall.paste(im, (0, pad))
                im, h = tall, h + pad
            if spec.get("dress"):
                im = dressed(im, spec["dress"], w, bx, anim)
            if spec.get("outfit"):
                im = outfitted(im, spec["outfit"], w, bx, m["foot_y"] + pad)
            fy, k = m["foot_y"] + pad, float(spec.get("scale", 1))
            if k != 1:                                   # a child: every frame made smaller on the same grid
                w2, h2 = round(w * k), round(h * k)
                small = Image.new("RGBA", (w2 * n, h2))
                for i in range(n):
                    small.paste(im.crop((i * w, 0, i * w + w, h)).resize((w2, h2), Image.NEAREST), (i * w2, 0))
                im, w, h, bx, fy = small, w2, h2, round(bx * k), round(fy * k)
            if anim == "idle" and spec.get("sit"):
                si, sf = seated(im, bx, fy)
                lines.append(f"document.write('<img id=\"pk-{aid}-sit\" style=\"display:none\" src=\"{_uri(si)}\">');")
                table[aid]["sit"] = {"w": w, "h": si.height, "n": 1, "fps": 1, "bx": bx, "fy": sf}
            lines.append(f"document.write('<img id=\"pk-{aid}-{anim}\" style=\"display:none\" src=\"{_uri(im)}\">');")
            table[aid][anim] = {"w": w, "h": h, "n": n, "fps": fps, "bx": bx, "fy": fy, **({"mouth": spec["mouth"]} if anim == "idle" and spec.get("mouth") else {})}
    lines, table = core
    fx = {}
    for fid, pat in (cfg.get("fx") or {}).items():
        d = next(p for p in packs.glob(pat) if p.is_dir())
        fr = [Image.open(p).convert("RGBA") for p in sorted(d.glob("*.png"))]
        w, h = fr[0].size
        strip = Image.new("RGBA", (w * len(fr), h))
        for i, p in enumerate(fr):
            strip.paste(p, (i * w, 0))
        if fid in (cfg.get("essence") or []):            # an explosion of essence is cold light, not fire
            q = np.asarray(strip).astype(float)
            lum = (0.3 * q[..., 0] + 0.55 * q[..., 1] + 0.15 * q[..., 2]) / 235
            q[..., :3] = _ramp(lum, ["#141a33", "#2f5fb0", "#65d9f5", "#d6fbff", "#ffffff"])
            strip = Image.fromarray(q.astype("uint8"))
        lines.append(f"document.write('<img id=\"pkfx-{fid}\" style=\"display:none\" src=\"{_uri(strip)}\">');")
        fx[fid] = {"w": w, "h": h, "n": len(fr)}
    lines += [f"window.PACK = {json.dumps(table)};", f"window.PACKFX = {json.dumps(fx)};", JS]
    for name_, (ls, tb) in sets.items():                 # a set is its own file, included after _pack.js where it is needed
        f = pdir / "scenes" / f"_pack_{name_}.js"
        f.write_text("\n".join([*ls, f"Object.assign(window.PACK, {json.dumps(tb)});"]), encoding="utf-8")
        print(f"{f.name}: {f.stat().st_size // 1024} KB, " + ", ".join(tb))
    out = pdir / "scenes" / "_pack.js"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"{out}: {out.stat().st_size // 1024} KB, " + ", ".join(f"{k} ({len(v)} anims)" for k, v in table.items()))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="factory.packactors")
    ap.add_argument("project")
    ap.add_argument("--packs", default="D:/creative-factory/packs")
    a = ap.parse_args(argv)
    bake(a.project, Path(a.packs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
