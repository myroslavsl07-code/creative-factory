# Style round 1 (18.12.2026)
Built in `scenes/`: `_kit.js`, `_world.js`, `_hero.js` (Li Yao, Fatty Leung, sword «Малыш Чёрный», rider), `title_card`, `graveyard`, `garbage_ships`, `hero_pose` (debug), `PARAMS.md`.
All animated, `renderAt(t)` pure. Stills in `assets/`: `style_1_graveyard.png`, `style_2_ships.png`, `style_3_plate.png` (plate from scene, caption composited with PIL in the project font, as the pipeline draws it).
Known: «Э» of the font looks like «З»; style not approved (`approved: false`); no ships/swamp sfx yet; `title_card` text is HTML (pixel font) over the canvas.

## User verdict on round 1 (18.12.2026)
«стиль ужасный. Убого выглядит, лица даунские, И по цветам пиздец. Давай всё заного»
- Faces: crude primitive profile heads read as dumb/«даунские». Need anime faces (3/4 view, big eyes with iris +
  highlight, thin brows, small mouth, pointed chin, hair in sharp clumps with highlights), as in ref_concept_world.webp.
- Look: «убого» — flat rectangles as junk, blocky body rig, empty composition. Need dense, detailed pixel art.
- Colours: warm yellow/brown sky and rust rejected. Palette rebuilt on the 8 concept colours (cold dusk Graveyard).
- Font: Pixelify Cyr dropped («в»→«б», «Э»→«З»); Tiny5-fix (checked in neon-facts).
Round 1 stills moved to assets/style_r1/. Round 2 starts from zero.

# Style round 2 (18.12.2026) — rebuilt from zero
Round 1 code kept only as reference in `assets/style_r1/code/`. New kit in `scenes/`:
- `_px.js` — core: 540×960 buffer shown ×2 nearest. Vector shapes are drawn into small sprites, then made crisp (alpha threshold, colour snapped to the registered palette) with a SELECTIVE outline (neighbour colour pulled toward ink). Thin lines are plotted pixel by pixel. Light = stepped discs (`glowPx`, `lightOn` follows a sprite's shape). `bevel`/`bevel3` = 3–5 tone shading by shifting the shape against the light.
- `_head.js` — anime heads in 3/4 view (dir ±1): Li Yao (smug/calm/shout/worried/grin; goggles; blink; two-tone iris + highlight; lash wing; layered hair strands) and Fatty Leung (round red face, small eyes, sunk nose, headband, shout/grin/worried). Small-scale LOD for full-body shots.
- `_body.js` — Li Yao bust (coat, raised hand with readable fingers, glowing essence watch), Leung bust (spade, pointing arm), Li Yao crouching full body, blurred dusk backdrop.
- `_junk.js` — junk objects (flying swords, casings with dead cyan ring glyphs, gears, crystal tubes, orbs, beams, pipes), junk mountains built of them, the golem, garbage ships (turtle shells, glyph rows), sky, violet swamp with bubbles, smoke, glyph flicker.
- Scenes: `closeup`, `graveyard`, `leung`, `hero_pose` (heads debug). Old `title_card`, `garbage_ships` removed (to rebuild in the new look).
Stills (test, not approved): `assets/style_1_closeup.png`, `style_2_graveyard.png`, `style_3_leung.png` (caption composited with Tiny5-fix, Э/в/Б checked: read correctly).
Known weak: Leung's head shape/hair is comic but blocky; the golem reads as a robot on a pedestal, the peak is not spine-shaped; coat folds are flat polygons; swords on the near pile are over-uniform; no per-frame cost optimisation yet (sprites rebuilt every frame).

## User verdict on round 2 (18.12.2026)
«по цветам тоже мне не очень нравится... подкорректируй палитру в сторону чего-то более холодного. И вот этот акцент
в виде желтой куртки тоже... желтый стоит убрать просто из палитры»
- Palette shifted colder: violet → blue-violet, haze steel-blue, swamp deep blue-violet, smoke bluer.
- No yellow / gold at all: roles `gold`/`gold_d` renamed `coat`/`coat_d` = dusty white-steel windbreaker.
- (Round 2 open points to fix in round 3: close-ups look vector not pixel; Leung boxy; golem; caption case.)

# Style round 3 (18.12.2026)
User: palette colder, no yellow at all. Theme: gold→coat/coat_d (dusty steel-white), swamp blue-violet. Code: all C.gold* replaced; golem rust now violet-steel.
Pixel feel: close-up scenes render on a 270×480 grid (`window.PXD = 2` before `_px.js`) so pixels are 4 px like real pixel art; plotted line widths scale with it. Backdrop drawn at 540 and scaled down.
Rework: Leung — rounder face, real messy hair + bangs over the headband, patched jacket; Li Yao — straighter hair strands, coat folds; golem — slumped head, peak is a vertebra spine (`spinePeak`).
Captions: `style_3_leung.png` (as written) vs `style_3_leung_upper.png` (UPPERCASE) for comparison.

## User verdict on round 3 (18.12.2026)
«модельки ужасные ... я хочу пиксель-арт, а не миллиард пикселей. Возьми за пример neon-facts 1940: модель не детализирована, довольно пиксельная и красивая». Palette (cold, no yellow) NOT in question.

# Style round 4 (18.12.2026) — everything from zero on the coarse grid
- Grid: `pixel_scale: 5`, 216×384 (one logical px = 5 screen px) for the world AND the characters; the PXD=2 high-res close-up path is gone. Round-3 stills in `assets/style_r3/`, round-3 code in `assets/style_r3/code/`.
- New kit: `_px.js` (copy of neon-facts: rect/line/disc/shape with ink outline + 1 shade row + highlight, layer() for rim light), `_font.js`, `_chars.js`, `_world.js`. Old `_head/_body/_junk` and the vector sprite pipeline deleted.
- Characters (`_chars.js`): one fixed rig each, IK arms/legs, flat colour blocks of 2-3 tones with a 1-px ink outline, no folds. Face = 2-px eyes + lid line, 1-2 px mouth, skin block with one shade row; hair = dome + chunky tufts radiating from it with 1-px highlight streaks; rim light by layer pass.
  Li Yao ~133 px: lean, steel-white windbreaker (coat/coat_d), dark trousers, worn boots, red-lens goggles pushed up on the crown, sharp brows. Poses stand/talk/point/run/crouch + bust (head drawn bigger, same pixel, white of the eye added at k>=1.8) + mini (46 px) for wide shots.
  Leung ~118 px: round, big belly, short legs, grimy steel jacket with patch/grime dots, dull red headband, small eyes, blush, friendly closed smile with a tooth line; poses stand/talk/laugh/point.
- Graveyard re-rasterised keeping the composition: moon + banded sky, three turtle ships (scute grid, window row, cyan glow), far/mid junk ridges built from 3-22 px swords/plates/gears/tubes/orbs/beams (dead cyan glyph rings flicker), vertebrae spine with the golem on it, violet swamp with bubbles, near pile with the platform. Smoke is translucent stepped discs.
- Stills: `assets/style_1_closeup.png`, `style_2_graveyard.png`, `style_3_duo.png` (captions composited with Tiny5-fix, normal case). Not approved.
- Known weak: crouch torso sheared, run is stiff, hand in the bust small, near pile dark and busy, caption of the duo overlaps the deck plate.

## User verdict on round 4 (18.12.2026)
«Направление хорошее... что-то среднее между первым [duo] и вторым [closeup]. Окружение все супер, решаем героев.» Round-4 stills are in `assets/style_r4/` (+ `_chars.js.bak`).

# Style round 5 (18.12.2026) — characters only, environment untouched
One face at every scale: close-up eyes (white + big iris, lid) now from head scale k>=1.2 (full body, reduced), thicker brows in close-ups, bigger visible ears (skin + inner shade). Leung gets eye whites too; his open mouth is about half the size.
Mini figure: white-eyed eyes, ears, hair in two tones (base + steel highlight), goggle lenses on the crown.
Coat broken into flat blocks: yoke band, lower panel, shade-side block, zip, pocket, collar, cuff bands (bust has the same). Open hand scales with s (palm, 3 fingers, thumb); arms hang with a slight elbow bend. Crouch: smaller lean, far arm drawn in front on the knee (no sheared blob). Run: body, face and legs all face the motion.
Close-up reframed: k 3.3, head top y 46, coat from ~y 125 to 252 (a third of the frame); a foreground junk pile from y 252 hides the body so the caption band lies on junk, never on a body. Duo: feet at 248 above the band, caption lies on the deck plate. Stills with the same names.
Known weak: crouch still a stiff block, run torso stays front-ish, Leung's open hand small, spikes of Li Yao are thin lines in the bust.

## User verdict on round 5 (18.12.2026)
Duo: Li Yao good (approved, unchanged); Leung "what is with his legs, why not the same style as the hero". Wide shot ok but "make it more pixelated, do not change pixelation on big vs small shots". Solo close-up: useless frame, fine if it ever appears. Round-5 stills in `assets/style_r5/`.

# Style round 6 (18.12.2026)
- Leung rebuilt on Li Yao's construction: same bone lengths (hip 58, neck 100), limb()/boot()/fist()/openHand() calls, head scale HK, head recipe (eye whites + iris, brows, ears, hair tufts), flat-block coat (yoke, lower panel, shade side, zip, pocket, hem, cuffs). Only rounder: torso/belly +-27, legs 12 px thick, rounder face. Li Yao untouched.
- Close-up is now an integer nearest-neighbour zoom (x3) of the normal-scale shot (whole frame incl. background), so its pixel detail equals the duo; the old `bust()` path (high-detail bigger head) is retired. Caption after the zoom; a hip-high heap keeps the band off the body.
- Wide graveyard left as is (low priority).

# Style round 7 (18.12.2026) — Leung's face only
User: Leung's face was awful, faces must be good too. Round-6 duo in `assets/style_r6/`.
Leung's face rebuilt on Li Yao's recipe, softer: same eye (white 5x4, centred 3-px iris, lid line, lower-lid shade), soft brows, rounded jaw (no boxy chin), 1 px of nose shade, no blush, small calm mouth (gentle smile; talk mouth 4x3 px max), eyes look toward Li Yao via `look`. Stray cyan pixel on his cheek was a spark particle drawn after the figures: sparks now draw before them. Checked 3 talk frames (t 0.1/0.5/1.2) side by side with Li Yao at x4. Rule to record in look.md (user asked): faces must look normal and likeable at every scale, same recipe for all characters.
