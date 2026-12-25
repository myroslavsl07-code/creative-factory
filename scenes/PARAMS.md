# Scenes of «Сорок тысяч лет культивации» (style round 4, 18.12.2026)
Coarse grid 216×384, ×5 nearest (`pixel_scale: 5`, as neon-facts): world and characters share ONE pixel size. Kit: `_font.js` (Tiny5), `_px.js` (copy of the neon-facts toolkit), `_chars.js` (rigs), `_world.js` (Graveyard).
Light: pale moon upper right, violet swamp bounce, dead cyan glyph flicker. Rim light on figures: pale right, violet left. No camera zoom. Caption band y ≈ 253..284 (logical).
## graveyard — wide Artifact Graveyard. `people:[{who:"liyao", x, gy, pose:"stand"|"crouch", dir}]` = mini Li Yao (46 px); `full:true` draws the full rig instead. `ships`, `smoke`: false hides; `vig`. FEET GV.FEET = 246 (casing platform x 82..128).
## closeup — INTEGER ZOOM of the normal-scale shot (round 6). The full-body figure + Graveyard are drawn on the 216×384 grid, a crop (PW/zoom × PH/zoom) is magnified ×2/×3 nearest. `who: liyao|leung`, `zoom`(3), `cx`(104), `y0`, `gy`(250), `pose`, `talk`, `mood`, `dir`, `veil`. A hip-high heap hides the body below screen y≈249 so the caption never lies on a body.
## duo — two full bodies on a deck plate (feet y 248). `liyao:{pose,dir,mood,talk}`, `leung:{pose,dir,mood,talk}`, `gy`, `veil`.
## hero_pose — debug sheet: `figs:[{who,x,gy,pose,dir,mood,talk,walk,dig}]`, `busts:[...]`, `minis:[...]`.
Rig poses — liyao: stand, talk, point, run (`walk` = phase 0..1), crouch (`dig` 0..1). leung: stand, talk, laugh, point. `figure(who,x,gy,o)`, `bust(who,x,top,o)`, `mini(x,gy,o)` in `_chars.js`.
Weak spots: crouch torso is a sheared block; run is a 3/4-front body with profile legs; open hand is small in the bust; no title card / sky shot yet.

**Rule: one sprite at every scale.** A character is drawn once, at the normal grid. Close-ups are integer nearest-neighbour camera zooms of the whole frame (background included), never a re-drawn bigger head; captions are composited after the zoom at their normal size. `bust()` in `_chars.js` is legacy (round 4-5), do not use. Leung is built on Li Yao's construction (same bones, limb(), boot(), fist(), head recipe), only rounder: wider torso/belly, legs 12 px, same boots.

## Chapter 2 kit (20.12.2026): `_town.js` + `village`, `workshop`, `memory`
- `village` — Morning Sun Village at night, the city of Floating Spear (spire with floating rings, flying lights, search beams), plant No. 23. `mode: wide|street`, `move: {from:[x,y], to:[x,y], t0, dur}` = a DRAWN camera fly-over (parallax by depth, no zoom), `plates`.
- `workshop` — Li Yao's flat. ONE framing per place: `cam: room` (the living room) and `cam: holo` (the workshop: the crate at right, the hologram rises from the cube); `cam: chip` = the one close view (the chip under the lens, `layers`, `dizzy`). Params: `hero {x, pose, mood, talk, dig}` | false, `cube {x, y, lit | onT}`, `sword` (Small Black, flies in), `digits`, `parts` (teardown dir 1 / assembly −1), `hands`, `holo {kind: news|stage, ticker}`, `actors` (castActor), `ropes {n, y1, big}`, `move` (fly-over of the processors), `memory`.
- `memory` — flashback at the Graveyard in cold sepia: `beat: drop|carry|gift|last`, `t0`. No rotated «lying» sprites (look.md: a new pose is drawn, never a turned standing figure).
- Every template takes `_shotT` (set by the factory for `visual.shot`, never by hand): t runs on the shot's clock; the camera (`move`) runs on the real 30 fps clock (`window.CAM_T`), linear when `lin`. `workshop` moves the whole room with the camera (wall 0.55, room 1.0, front heaps 1.3) and has drifting dust in the lamp light; `holo.tickT` = the ticker's own start.
- Generated cast and props come from `cast.yaml` → `scenes/_cast.js` (`castActor`, `castProp`): `python -m factory cast sprites forty-millennia`.

<!-- factory assemble: everything below this line is rebuilt from the header comment of every scenes/*.html; write above it -->

Index of the templates (the first line of each header). The full header of one template: the
`## <template>` section of `PARAMS_full.md` in this folder — read that one section, not the file.

- `bust_test`: TEST TEMPLATE (rework): Li Yao's own bust shot, drawn natively at the 5 px grid. NOT a crop and NOT a zoom: the same 216x384 grid as the wide shots.
- `closeup`: CONTRACT. Dialogue close-up = an INTEGER NEAREST-NEIGHBOUR CAMERA ZOOM of the normal-scale shot (round 6). One sprite at every scale: the character is the same 
- `duo`: CONTRACT. Two-shot at the Graveyard dusk, full bodies on a ruined deck plate at y 248 (feet above the caption band, y ~253..284). 216x384 ×5.
- `graveyard`: CONTRACT. The Artifact Graveyard at cold dusk, wide. Coarse grid 216x384, ×5 nearest (round 4: one pixel size for world and characters).
- `hero_pose`: hero_pose.html — DEBUG model sheet of the rig on a flat dusk backdrop (216x384 grid).
- `sky`: CONTRACT (sky.html). The sky over the Artifact Graveyard, the garbage ships and Li Yao on Small Black. Grid 216x384, ×5 nearest, the SAME pixel size and palette