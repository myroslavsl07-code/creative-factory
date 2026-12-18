# Pixel-locked light: settings that worked

The user's rule is in `library/look.md` («In a scene drawn on a pixel grid… light is part of that grid»). This file
keeps what was tuned with the user on 18.12.2026 (project lights-on, scene `stage`, four rounds of test stills),
so the next pixel project starts from here and not from zero. A working copy of the code:
`library/reference/pixel_light/` (`stage_obj.js` has the light; `stage_util.js` the helpers). Copy the functions
into the project's own scene; never include the reference folder directly.

## Grid
- Light buffer cell `LP` = the sprite scale (8 screen px; 10 in a closer view). Light is computed per cell and
  drawn with `imageSmoothingEnabled = false`.
- Vignette (`stVignette`): its own 12 px grid, 6 steps, max alpha 0.62.
- Glows (`pglow`): 3–4 flat steps. Background gradients (`vgrad`, `hgrad`): flat 12 px bands, never smooth.

## Strength table (`LIGHT` at the top of the light code, `KREF = 0.95`)
| source | strength |
|---|---|
| ceiling / wall lamp | 1.0 |
| lit room / bathroom through a door | 0.55 × door_open (0.3 was invisible) |
| card-lock / small indicator | 0.15 |
| moon | 0.4 (× 0.7–0.8 by place) |
| hand torch | 0.7 |
| car headlight | 0.9 |
| spot | 0.7 |
| lit entrance pool | 0.35; a cold pool at a door 0.2 |
Everything a source lights takes its strength from this table. Tune only here.

## Light buffer (`stNight`)
- All sources summed per cell, then quantized ONCE (`stepq`): the shade (night veil) 5 steps, the warm cast 5
  steps, no dither seam. Overlapping cones merge into one stepped shape.
- Shade colour from deep blue (8,6,32) to violet (30,14,58); lamps warm amber (255,205,130); moon (110,140,255).
- Cast weights: 0.2 lamp, 0.06 moon, 0.3 pool.

## Cone (`lampP`, `LIGHT.cone`)
- reach R = r × 0.95; half-width = 36 + 0.8 × depth below the lamp; lateral falloff clamp(e × 1.4);
  radial falloff (1 − d)^1.3; nothing above the lamp. Result: a teardrop that fades out, no horizontal cut.
- Rejected: an oval glow (reads as a blob), a hard trapezoid with a flat bottom, a Bayer seam 2+ px wide
  (blotchy checkered edges), each cone quantized separately (rectangles where they overlap).

## Characters (`litCell`, `drawActor`): each actor lit at sprite resolution from its alpha
- Rim: only the top peaks of hair and shoulders (upper 36% of the body) plus the lamp-side edge in the upper
  40%; alpha 0.18 + 0.5 × I (I = light at head height); colour = sprite colour mixed 50% with the lamp colour.
  None outside the cone, never on the far side or the bottom (a full outline read as a halo/sticker).
- Coloured reflex: edge pixels facing the source within ±7 sprite px of its height, Bayer-sparse, alpha 0.5,
  sprite colour tinted toward the source, zero at 520 px. (A continuous stripe read as a sticker.)
- AO: lower legs × 0.5 / 0.68 / 0.84 over 3 / 3 / 4 rows, slightly bluer.
- Floor shadow (`floorShadow`): stepped ellipse of 3 layers (alpha 0.2 / 0.2 / 0.22) pushed away from the lamp.
  Wall shadow: the silhouette at alpha 0.26, 3 sprite px away from the lamp, interiors only.
- Feet in a pool: tint within 24 rows of the sole, at most 0.32 of the pool strength,
  sprite × 0.75 + pool × 0.5, alpha ≤ 0.55 — the boot keeps its colour (overwriting burnt it to white).
- A limb or prop added over a sprite (an arm on a handle: `armPx`, `pxLine`) is drawn into the sprite cell
  BEFORE lighting, in square pixels, so it gets the same veil, AO and rim (a stroked arm read as a pale rod).

## Pools from openings (`trapPool`, `stPools`)
- Trapezoid from the threshold toward the viewer: length 60 + 230 × door_open px, spread 40 + 170 × door_open
  px, fading with distance; never brighter than KREF × source × door_open; colour of the light inside (cold
  white-cyan for a bathroom), it only tints the carpet and the feet.

## Depth of a source
- Every source has `z: back | front`. Back sources (doorway glow, its floor pool, windows) are drawn with the
  floor/background before the actors, so feet and legs cover them; on the actors they only add the capped tint
  and a back rim. Front sources may be drawn over the actors. (18.12.2026: the bathroom pool was drawn over the
  heroes' feet.)
- Order in `renderAt`: background, back props, actor floor/wall shadows, props, then `stNight` (veil, back-source
  pools and glows), then the actors. `litCell` applies the veil and the warm cast per sprite pixel from FRONT
  sources only; a back source adds only a tint (alpha ≤ 0.4, fading toward the legs) on the one edge pixel facing it.
  Anything that must stay behind a counter etc. is clipped, since actors now come after the veil.

## Coloured source on its surroundings
- The indicator throws a stepped pixel highlight in its colour on the jamb next to it (a 24 px strip, clipped).

## Dust (`stDust`)
- 16 motes per cone lamp, 4 px (half a sprite pixel), alpha ≤ 0.65 in thirds, slow sine drift with a fade, a
  pure function of t, drawn only where the cone light is above 0.25.
