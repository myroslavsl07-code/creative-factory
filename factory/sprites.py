"""Sprite assets for scenes: a project's PNG packs baked into one script the scene pages can draw from.

    python -m factory sprites PROJECT

`PROJECT/sprites.yaml` says what to bake:

    root: C:/path/to/packs            # where `src` paths start (the user's own downloaded packs)
    sheet: {cell: [80, 64], rows: {idle: [0, 5], walk: [1, 8], ...}}   # layout of a character sheet
    characters:                       # layered character sheets, composed bottom to top
      artem: [skins/Male Skin2.png, clothes/Pants.png, ...]
    images:                           # single images: tiles, trees, props, background layers
      house: env/House Tiles.png

The result is `PROJECT/scenes/_sprites.js`: `<img>` elements with the PNGs as data URIs (the page is set
with `set_content`, it has no folder to load files from; an <img> in the document holds the `load` event
until it is decoded, so every frame can draw it) and `window.SPRITES` = {name: {w, h}} plus the sheet layout.
A scene includes it with `<!--INCLUDE:_sprites.js-->` and draws with `sprite(g, name, ...)` from it.
The packs stay where the user keeps them; only the baked script is in the project (gitignored).
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import yaml
from PIL import Image

JS_HELPERS = r"""
// Drawing helpers over the baked images. Nearest-neighbour only: pixel art is never smoothed.
function spriteImg(name) { return document.getElementById("spr-" + name); }
function sprite(g, name, dx, dy, scale = 1, flip = false, sx = 0, sy = 0, sw = null, sh = null) {
  const im = spriteImg(name); if (!im) return;
  sw = sw || im.naturalWidth; sh = sh || im.naturalHeight;
  g.save(); g.imageSmoothingEnabled = false;
  if (flip) { g.translate(dx + sw * scale, dy); g.scale(-1, 1); g.drawImage(im, sx, sy, sw, sh, 0, 0, sw * scale, sh * scale); }
  else g.drawImage(im, sx, sy, sw, sh, dx, dy, sw * scale, sh * scale);
  g.restore();
}
// One frame of a character sheet: anim name from SPRITE_SHEET.rows, t in seconds, fps of the cycle.
// (x, y) is the point between the feet; the cell's empty margin is the sheet's `foot` offset.
function actor(g, name, anim, t, x, y, scale = 4, flip = false, fps = 10, frame = null) {
  const S = window.SPRITE_SHEET, r = S.rows[anim] || S.rows.idle, [cw, ch] = S.cell;
  const n = r[1], k = frame === null ? Math.floor(t * fps) % n : Math.min(frame, n - 1);
  sprite(g, name, x - (cw / 2) * scale, y - (S.foot || ch) * scale, scale, flip, k * cw, r[0] * ch, cw, ch);
}
"""


def _uri(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def compose(paths: list[Path]) -> Image.Image:
    base = Image.open(paths[0]).convert("RGBA")
    for p in paths[1:]:
        layer = Image.open(p).convert("RGBA")
        if layer.size != base.size:
            raise ValueError(f"{p.name}: {layer.size} is not the size of {paths[0].name} {base.size}")
        base.alpha_composite(layer)
    return base


def bake(pdir: Path) -> Path:
    cfg = yaml.safe_load((pdir / "sprites.yaml").read_text(encoding="utf-8-sig"))
    root = Path(cfg.get("root") or pdir)
    out, meta = [], {}
    for name, layers in (cfg.get("characters") or {}).items():
        im = compose([root / p for p in layers])
        out.append((name, im))
    for name, src in (cfg.get("images") or {}).items():
        out.append((name, Image.open(root / src).convert("RGBA")))
    lines = ["// Baked by `python -m factory sprites` from sprites.yaml: do not edit by hand."]
    for name, im in out:
        meta[name] = {"w": im.width, "h": im.height}
        lines.append(f'document.write(\'<img id="spr-{name}" style="display:none" src="{_uri(im)}">\');')
    lines.append(f"window.SPRITES = {json.dumps(meta)};")
    lines.append(f"window.SPRITE_SHEET = {json.dumps(cfg.get('sheet') or {})};")
    lines.append(JS_HELPERS)
    f = pdir / "scenes" / "_sprites.js"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return f
