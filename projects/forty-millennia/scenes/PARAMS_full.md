# Scene params, full: the header comment of every template (rebuilt by `factory assemble`)

## bust_test

```js
// TEST TEMPLATE (rework): Li Yao's own bust shot, drawn natively at the 5 px grid. NOT a crop and NOT a zoom: the same 216x384 grid as the wide shots.
// Place: Li Yao on his heap; skyline, ships and golem far behind (their usual wide-shot size: far things stay small), a mid heap in front of his waist, big junk close to the camera at the bottom.
// PARAMS: pose "talk"|"goggles", talk, mood, lensRed {t}, lensShips, x (head centre 108), top (92)
```

## closeup

```js
// CONTRACT. Dialogue close-up = an INTEGER NEAREST-NEIGHBOUR CAMERA ZOOM of the normal-scale shot (round 6). One sprite at every scale: the character is the same full-body
// rig as in the duo, drawn at the normal grid (216x384) in front of the Graveyard, then a crop (PW/zoom x PH/zoom) is magnified by an integer. Every pixel of the frame
// (background, figure) is therefore the same chunky pixel, nothing is re-drawn bigger. The caption is composited after the zoom at its normal size.
// A hip-high junk heap in front of the figure (source y = y0 + 76) lands on screen y ~226, so the caption band (y ~253..284) lies on junk, never on a body.
// PARAMS: who "liyao" (default) | "leung";  zoom (3; 2 or 3);  cx (source x centre of the crop, 104);  y0 (source top of the crop, gy-146);  gy (250);
// EP01: fx {...} = objects of fx_obj.js (flood behind the figure, cpu in the hand, west dust); poses of _chars.js (watch, goggles, shout, wail, fist, sit, spit, thumbs, grasp...)
//         pose ("stand"|"talk"|"point"|"laugh"), talk (bool), mood, dir (1|-1), look;  veil (0.3, haze over the backdrop before the zoom)
```

## duo

```js
// CONTRACT. Two-shot at the Graveyard dusk, full bodies on a ruined deck plate at y 248 (feet above the caption band, y ~253..284). 216x384 ×5.
// Backdrop = the wide Graveyard (same ridge, ships, golem) under a light haze veil; the near pile is replaced by the deck plate so both stand level.
// EP01: fx {cpu:{at:'leung'|'liyao'|'between', t}, westDust} = objects of fx_obj.js; liyao.pose may be 'sit' (on the heap/plate edge), leung.pose 'grasp' | 'thumbs' (see _chars.js)
// PARAMS: liyao: {x:66, pose:"stand"|"talk"|"point"|..., dir:1, mood, talk}, leung: {x:152, pose:"stand"|"talk"|"laugh"|"point", dir:-1, mood, talk}, gy (248), veil (0.3)
```

## graveyard

```js
// CONTRACT. The Artifact Graveyard at cold dusk, wide. Coarse grid 216x384, ×5 nearest (round 4: one pixel size for world and characters).
// Feet line GV.FEET = 246 (the casing platform of the near pile, x 82..128), above the caption band (y ~253..284).
// Light: pale moon upper right, violet swamp bounce, dead cyan glyph flicker; rim light on the figures (pale right, violet left).
// Layers back→front: sky(moon, clouds) → far ridge → swamp → mid ridge + spine peak → ships → golem → swamp bubbles → smoke → near pile (FEET) → glints → people → sparks → vignette.
// PARAMS: people: [{who:"liyao", x, gy, pose:"stand"|"crouch" (mini) | full-size poses, dir, full:true}] (default: mini Li Yao standing at x 104 on the platform);  ships, smoke: false to hide;  vig: 0..1
// EP01 additions (keep old params working): crop {zoom (2), cx, y0}: integer nearest zoom of this wide shot (same pixels, not redrawn bigger);
//   fx {...}: objects of fx_obj.js (junk flood, blast, Small Black, west dust, rain of junk), see its header;  people[].who: "liyao" | "leung" | "gang" (minis, poses in _chars.js);
//   plates: [{lines:[..], x:108, y, lh:12, t, until}] flat title plate (centre x), drawn AFTER the crop at normal size.
```

## hero_pose

```js
// hero_pose.html — DEBUG model sheet of the rig on a flat dusk backdrop (216x384 grid).
// PARAMS: figs: [{who:"liyao"|"leung", x, gy, pose, dir, mood, talk, walk, dig, t}], busts: [{who, x, top, k, dir, mood, talk, hand}], minis: [{x, gy, pose, dir}]
```

## sky

```js
// CONTRACT (sky.html). The sky over the Artifact Graveyard, the garbage ships and Li Yao on Small Black. Grid 216x384, ×5 nearest, the SAME pixel size and palette as graveyard.html (look at _world.js: sky(), gship(), smoke(), golem()).
// Frame: the swamp/ridge is only a dark strip at the very bottom (y > 330) or absent; the rest is sky. Light: pale moon upper right (x~170,y~40), violet swamp bounce from below, cyan/violet glyph glow of the ships. Caption band y ~253..284: no face or key detail there.
// Layers back→front: skyBg (sky gradient, moon, smoke bank on the horizon, far haze, essence waves) → skyObj (ships far→near, glyph shells, hatches, falling junk) → the rider (figure(), pose "ride") → vignette.
// MODES (P.mode):
//   "horizon"  beat 7: sky-framed, northern horizon at y~250 with smoke; a dozen black dots (far ships) drift in the smoke, a little buzz of the watch glint; calm, no rider.
//   "rise"     beat 19b: Li Yao on Small Black rises along the left of the frame (small, ~46 px, rider = mini ride pose), hulls overhead come into the top: camera steady, rider climbs (P.riseT 0..1 by time), ships big at the top.
//   "glyphs"   beat 20: one hull fills the top half from below: shell with tens of thousands of glyphs, five colours (cyan, violet, blue, ice, rose), pulsing in waves; belly shown.
//   "rain"     beat 22a: belly hatches of 3 ships open one by one (P.hatchT list), a rain of junk falls; essence field goes wild: bright ripples; ships drift apart.
//   "weave"    beat 22b: rider on the sword weaves through glow ripple / glyph shimmer waves (not a flat fill), near ship 1327's open hatch at right; rider moves along a smooth path (P.pathT).
// OTHER PARAMS: ships (count), dir (±1 mirror of the layout), veil (0..1 haze), t0 (time offset for the drift), only: "bg" | "obj" | "hero" (debug: only that layer over mid-grey).
// Anchors: rider x/y per mode in sky_obj.js; the rider is drawn with figure("liyao", x, gy, {pose:"ride"}) or the mini ride pose (see _chars.js), the sword sprite from fx_obj.js (swordProp).
```
