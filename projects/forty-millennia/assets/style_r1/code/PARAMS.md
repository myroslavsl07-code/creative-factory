# Scenes of «Сорок тысяч лет культивации» (18.12.2026, style round 1)
Grid 540×960, canvas ×2 (`style.pixel_scale: 2`). Feet line FEET = 600 (the caption band is y 634–711, plates in y 70–330 of the top third).
Kit: `_kit.js` (helpers, camera, sprite outline + rim, glyphRing, smokePuffs, pagoda, plates), `_world.js` (junk mountains, swamp, explosion, garbage ship, turbulence),
`_hero.js` (people rig, sword, rider), `_font.js` (Pixelify Cyr). Light = smooth gradients, glyphs/essence glow cyan/violet (additive).
Camera: `zoom` only 1, 1.5 or 2 (other values give striped pixels), `focus: [x, y]`, `cam: [{t, zoom, focus}]` for a cut inside a scene.

## title_card — the opening plate (~3 s): night indigo, floating pagodas, big rotating glyph circle, violet motes
- `title: ["Сорок тысяч", "лет", "культивации"]` (1–3 lines, upper-cased, each shrinks to fit); `sub: "Сезон первый · Эпизод первый"` (or `season`/`episode` words); `t0` (0.25), `glow` (1).
- Font note: Pixelify Cyr draws «Э» like «З» (the font has no distinct Э).

## graveyard — the Artifact Graveyard (hazy yellow sky, smoke, junk mountains, purple swamp with bubbles, near ridge on FEET)
- `people: [{who: "liyao"|"leung", x, feet (600), scale (1.5), face 1|-1, pose, mood, talk, goggles, red, wind, arm, speed, air}]` (default: Li Yao crouching, x 270, scale 1.7). `people: []` — empty.
- `pile: {x, w, h} | false` — the rusty mound in FRONT of the people (hide behind it). Default {x 380, w 230, h 96}; style still: {x 225, w 250, h 84} with the hero at x 335 face -1.
- `explosion: {t, x, y}` — a glyph ring cracks red before t, then blast: flash, shock ring, debris arcs, smoke column.  `ships: n, ships_t` — n dark dots drifting in the north.
- `plates: [{lines, x, y, lh, t, t1, gold}]`, `zoom/focus/cam`. Light: sun upper right, steel-ice rim on characters.

## garbage_ships — sky shot: turtle-shell ships, glyph cells in five colours, hatches pouring junk, turbulence arcs, Li Yao on the sword
- `ships: [{x, y, w, h, haze, seed, hatches, open, junk, drift, fall}]` (default: one big, two far hazed), `open` (0.5: second the hatches open), `junk: false`, `turbulence: false`.
- `rider: {x, y | from, to, t0, t1, scale (1), face, ang} | false`. Default flies from [90, 560] to [290, 505] in 6 s.

## hero_pose — model sheet / debug: `people`, `sword`, `rider`, `bg: "dark"|"haze"`. Not for episodes.

## Rig (`_hero.js`) — poses and checks
- Poses: `stand`, `point`, `fist`, `crouch` (hiding, peek), `run` (cycle, `speed`), `jump` (`air`), `ride` (use `rider()`); a list `[[sec, pose, blend], ...]` blends. mood: neutral|calm|smirk|shout|worried|angry. goggles: eyes (+red HUD)|forehead|neck. Watch glows on the far (left) wrist.
- Checked at full size (18.12.2026): stand, crouch, run, jump, ride, Leung stand/fist/run, faces zoom ×4 (profile, one eye, nose at the front edge). Profile only: for a front view a new pose must be drawn.
- Weak spots: coat tail is a flat triangle; sword wings read as spiky bat wings; hands have no fingers; Leung has no neck by design. Use zoom 1/1.5/2.
