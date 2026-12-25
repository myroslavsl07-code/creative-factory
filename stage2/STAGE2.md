# STAGE2: how to put an episode of season 1 on the screen

You get a finished script (`epNN.yaml`: lines, speakers, pauses, `look` = what is in the frame). You write the pictures: `visual:` of every scene (template `stage2`) and its sounds `sfx:`. Lines, speakers and the order of scenes stay as they are. If a scene cannot be shown as written, find the nearest picture that tells the same thing and say so in your report.

## 1. What good looks like (the owner's rules)

The viewer holds a phone, TikTok is one swipe away. A separate critic will watch your draft and mark every second where a viewer leaves; the episode does not go on until those seconds are fixed.

0. **He must move like a man, hair and all**: the owner hates stiff dolls. No hero stands in one pose longer than 1.5 s: turn, step, lean, breath, a gesture on the word that matters.
1. **The first frame is already strange**: the pose, the mess, the threat are there at 0.0 s, nobody "comes in" first. Something moves within 0.3 s.
2. **One picture = one idea**, and the biggest thing in the frame is what the line is about. Read `look`: it names the framing, who is left, who is right, and the word on which it happens.
3. **Something changes every 1 to 1.5 s**: a pose on a word, a blow, a turn of the head, a new framing, a thing that flies. No scene stands still while somebody only talks.
4. **The one who listens plays too**: look, mood, a small act (flinch, nod, shrug, duck).
5. **At most two talks in a row in one place**, then an action or another place. `cuts: N` in the script = N changes of picture inside the scene (`then`).
6. Do not use the same framing twice in a row. Wide for a place and a fall, `two` for a talk, `close`/`face` for a feeling, `on:` for a hand or a thing.
7. **A blow**: wind-up, flash with a star, the result. The engine does this itself with `acts` and `on`. The picture NEVER shakes.
8. Cold palette. No yellow, no gold, nowhere. Red only as an accent.
9. Lying is a real pose (`bed`, `lie`, `side`, `prone`), never a turned standing figure.
10. The black fingers belong to Li Yao's RIGHT hand (the dead man's hand). They come from the season icon by themselves.
11. The last picture lives, with the plate ПРОДОЛЖЕНИЕ СЛЕДУЕТ (`plates`, section 9). The hero says "в следующей серии" inside his line.

**Frame.** The world is a grid 270 x 480 (every point is 4 x 4 pixels of the video), x to the right, y down. Captions lie on rows 326-352: no face, hand, number or sign there. The top line of the season is at y 47-76 (3 rows, x 40-230), the icon under it at x 14-66, y 85-146: no face, sign or number under them. Tall heroes (wei_te 250 high) need the point of the camera at y 188-200 with z 1.0-1.15, or their heads go under the line. The buttons of TikTok cover x > 232 at y > 190 and everything below y 385. So the action lives in x 20-230, y 66-322.

## 2. Tools

```
python -m factory.stage2 check EP.yaml                                     names, targets, words, dull scenes. No errors allowed, read the hints
python -m factory.stage2 sheet EP.yaml OUT.jpg --scenes 1-8 --cap          3 pictures of every scene + one after every change of picture, with captions
python -m factory.stage2 sheet EP.yaml OUT.jpg --scenes 4 --every 0.2 --cw 220 --cols 8        one scene as film: check a fight, a fall, a walk like this
python -m factory.stage2 video EP.yaml OUT.mp4 --w 540                     silent draft
python -m factory.stage2 cells CELLS.json OUT.jpg --cols 6 --cw 220        try loose pictures: {"base": {}, "dur": 3, "cells": [["label", {params}, t], ...]}
```
Look at the sheets with your own eyes (Read the image). **Whatever you have not seen is broken.** At most ~36 pictures on one sheet, or you will not see the hands.
Real word times are used when the episode has a voice (`voice/timeline.json` beside the storyboard), else estimated ones: tie events to words, not to seconds, and both work.

Pictures to choose from, in `stage2/atlas/`: `poses.jpg` `arms.jpg` `moves.jpg` (0.18 s before, at, 0.3 s after the moment) `moods.jpg` `hands.jpg` `things.jpg` `heroes.jpg`, `names.json`, and `places/<place>.jpg`: left with the grid and the floor line (red), right with Li Yao for the size. Open the sheets once at the start, and every place of your episode. The two models as film (every half second): `film_s1e02_a.jpg`, `_b.jpg`, `film_s1e03_a.jpg`, `_b.jpg`: this density and this care is the norm. Finished models: `stage2/pictures/s1e02.yaml` (jokes, a feast, a throw) and `s1e03.yaml` + `scenes/eps/s1e03.js` (a kick, a hand and legs with their own will, own things and effects of the episode).

## 3. A scene

```yaml
- text: "Пять кусков — и ты мой."
  speaker: master
  pause_after: 0.2
  visual:
    template: stage2
    shot: table1            # neighbours with the same `shot` are one take: heroes and camera go on, nothing jumps
    params:
      place: restaurant     # needed in the first scene of a take
      cam: [[0, "two:ghost,ly"], [{word: "мой", shift: -0.1}, "close:ghost", 0.35]]
      cast:
        - {id: liyao_shirt, as: ly, x: 190, dir: -1, pose: stand, emo: suspect, look: ghost}
        - {id: master, as: ghost, ghost: true, x: 90, dir: 1, emo: smirk, look: ly,
           poses: [[{word: "Пять", shift: -0.1}, one, 0.25], [{word: "ты", shift: -0.05}, aim, 0.2]]}
      fx: [{k: glint, x: 120, y: 200, w: 60, h: 40}]
  sfx: [{sound: whoosh, at: {word: "ты", shift: -0.1}}]
```
**Time** is in seconds from the start of the SCENE, or a word of its line: `{word: "мой", shift: -0.1, edge: end, nth: 2}` works everywhere a time stands. A motion takes time: begin a pose 0.1-0.15 s before the word.
**The pause after a line is shared**: the voice is cut in the middle of the silence, so half of `pause_after` stays in its own scene and the other half opens the NEXT one. After the last word a scene lives `0.24 + pause_after / 2` s (with 2.8 it is 1.6 s, not 2.8), the first word of the next scene sounds at `0.18 + half of that pause`. What happens in a long silence: the first half in this scene, the end of it at the beginning of the next (same `shot`, or a cut in the middle: that works well). `check` counts it so. Leave `pause_after` as the script has it: the voice is made from the script.
**A take** (`shot`): the next scene names only what changes. A hero named again by the same `as` keeps his place and gets new `poses/emos/acts/look/way/dirs/hold`. `pose`, `emo`, `dir`, `look` in a later scene mean "from the start of this scene". A hero who first appears in a later scene of the take is not seen before it. Start a new `shot` for a new place, a jump in time, or a hard cut to another arrangement. A `cam` key with duration 0 (or absent in a new take) is a cut, with a duration it is a move.
**Another picture inside a scene** (`cuts`): `then: [{at: {word: ...}, place, cast, props, fx, cam, plates, ...}]`: a full scene of its own, seen from `at` to the end of the scene (or to the next one). Times inside are seconds of the SCENE too. The cast must be named anew.
The one who speaks opens his mouth by himself: the engine finds the hero by `speaker` (li_yao = any `liyao*`, master = `master`, helian = `helian*` ...). If somebody speaks with another's mouth (the dead man through Li Yao, Helian): `talk: 1` on the one whose mouth moves, `talk: 0` on the other.

## 4. cast: a hero

| field | meaning |
| --- | --- |
| `id`, `as` | who (heroes.jpg), and his name in this take |
| `x`, `gy`, `s` | feet x, feet row (default: the floor of the place), size (default 0.27: a man is about 186 high). Farther = smaller gy and s |
| `dir`, `dirs` | 1 looks right, -1 left, `front`, `back`, `side`; `dirs: [[t, -1, 0.26]]` turns |
| `pose`, `poses` | settled pose; `[[t, name, seconds of the change]]`. Combine: `"sitchair+eatN+tellF"` = legs of the first, then arms (a pose gives both arms, an arm name ends with N = near, F = far; with a number after it, `stirF27`, it is far too). `+ph=150` raises the pelvis |
| `emo`, `emos` | mood; `[[t, name, seconds]]` |
| `acts` | `[[t, name, {on, ...}]]`: t is the moment that counts (the blow lands). See below |
| `way` | `[[t, x, gy, s], ...]`: he walks there, runs if it is fast. `gait: walk, run, sneak, fly, hop`; `hop` with `legUp: alt` = he skips, the legs take turns |
| `look` | a hero's name, `cam`, `up`, `down`, `away`, `back`, `side`, `fwd`, or `[[t, what], ...]`. An array `[x, y]` = directions of the PICTURE: + right, - left, whatever his `dir` is |
| `stare` | `1` or the second from which his eyes do not wander: a still look into the camera with `look: cam` |
| `hold`, `holds` | a thing in a hand: `hold: can, holdHand: R` (R, L his own; N, F near, far); `holds: [[t, "can", "R"], [t2, null]]` |
| `in`, `out` | `[t, seconds]` fade; `fromT`, `untilT` appear, vanish at once |
| `ghost: true` | the blue ghost of the dead man; `ghost: {tear: [t, 0.5]}` torn like smoke and gathered |
| `lead` | the part the dead man leads: `arm`, `legs`, `mouth`, `eyes`, `all`, or `[[t, "arm"], [t2, null]]` |
| `leadA` | how strong the glow of the leading part is (default 1; 0.4 = only a shine, no lightning over a face) |
| `armR`, `armL` | an arm with its own will over the pose: an arm name or `[[t, "hushN", 0.2], [t2, null]]` |
| `dead` | black fingers other than the season's: `{v: [1,1,0,0,0], k: "grey"}` or `[[t, [..5 or 6 numbers 0..1], 0.5]]`: they blacken from the tip. 6th = the palm |
| `inside: "hel"` | he is the small one inside the body of `hel` (who is not at the wheel): beats, shouts; give him `dir: front`, pose `block`, mood `shout` |
| `portrait: "screen"` | his head and shoulders in a screen, a frame, a poster of the place (a field name or `[x, y, w, h]`); `pk` size, `px`, `py` shift |
| `clip` | he is seen only inside a box (field of the place or `[x, y, w, h]`) |
| `silh: 1`, `a`, `soft` | a flat dark silhouette (a shadow on a wall: big `s`, `a: 0.6, soft: 1.2, noshadow: 1`), alpha, blur |
| `under: mid` | drawn behind the front layer of the place (behind the desk, the table, the ropes) |
| `ord` | who covers whom: default = the feet row; higher = in front |
| `flesh` | skeleton: `[[t, 0..3, seconds]]` grows flesh back |
| `with` | clothes and body changes: `{noShin: "R"}` ... |
| also | `wink: t`, `halves: [t, 1.4]` (eyes blink one by one: two inside), `openAt: [t1, t2]` (he wakes: the near eye opens at t1, the far one at t2), `tears`, `tearsFrom`, `blush`, `gloom`, `shiver: [[t, 0..1]]`, `eyesGlow: "#7ff0ff"`, `gog: [t, seconds, from, to]` (goggles), `nosword`, `noshadow`, `air` (no floor under him), `gest: 0` (no hands of his own while he talks), `idle`, `beat` |

**acts** (moves.jpg). Blows need `on: "name"`: he steps in, hits, the other is hurt by himself (`react: "fly"` or `"none"` to change it, `pow: 1.5` harder, `part: "chest"`): jab cross hook upper punchdown slam kick spin push2 slap headbutt. `{at: [x, y]}` instead of `on`: the blow lands at a point of the world (a wall, a plate); `{star: 0}` = no star. Hurt: hurt1 hurt2 hurt3 hurtup shoved flinch recoil `fly {dist, h}` `faint {back: 1}` stumble. Dodges: duck leanback sidestep block. Jumps: `jump {dist, h}` `land {h}` (falls into the frame and lands at t) hop. Small: getup nod shake laugh sob snap clap knock bow stab throw catch stamp shrug `drop`. The time of the act is the hit: leave 0.4 s before it.
**Parts of a hero** for `at`, `on:` and so on: `name.handR` (hand fist palm elbow foot shoulder knee + R L N F), head face mouth eyes crown chin ear chest back belly hip feet over side.
Two may hold each other at the same time (an embrace, a scuffle): `j: "hel.back"` in an arm of one and `j: "ly.back"` in an arm of the other.
Moods (30): calm smile grin smirk laugh happy angry rage grit shock fear sad worry tired pain focus think suspect awe greedy cold sleep shout delight sly evil scorn shame hope freeze.
Chair: pose `sitchair` + prop `chair` at the same x; on furniture of the place `gy = seat row + 150*s`. `attable` = arms on a table. Floor: sit sitback squat kneel kneel1 beg bowfloor crawl lie prone side.

## 5. The camera

`cam: "mid:ly"` or keys `[[t, framing, seconds, ease, {options}], ...]`. Framings: `wide`, `full:a`, `knee:a`, `mid:a`, `close:a`, `face:a`, `two:a,b`, `group:a,b,c`, `on:a.handR` (options `z: 3`), or `{x, y, z}` = the point of the world in the middle and the zoom. Options: `k` 1.1 closer, `dx`, `dy` shift on the screen, `push: 0.03` slow push-in (there is always a little).
- The camera follows a hero who walks. A cut = 0 seconds, a quick move = 0.25-0.4, ease `io`, `o2`, `i2`, `b`.
- Beyond z 1.5 the background grows slower than the heroes. Fx and things that must sit on the background need z <= 1.5, or `bgzoom: 1`.
- `dx`, `dy` move the picture on the screen: `dy: 36` = everything 36 points lower (a hat, a raised hand, an octopus comes out from under the top line).
- A travel tells a story by itself: from a sleeping face along the blanket to the feet (s1e03, scene 17).
- At z 1.0 the picture is exactly the screen: the camera cannot go up, down or aside. For a travel z 1.1 and more.
- `close` puts the chin above the captions. In `mid`/`knee` keep hands with things above row 320.
- Never empty air on top of a tiny figure: if the figure is lower than 1/3 of the frame, come closer.

## 6. Things: props

`props: [{k: can, x, y, s: 0.27, rot, ...}]`: a thing with its own zero at x, y. Movement: `way: [[t, x, y, turn, size], ...]` with `arc: 60` (a throw), `spin`, `drop: [t, floor row, bounce]` (it falls and bounces), `bob`, `sway`; `at: "ly.handR", dx, dy` goes with a hero; `in, out, fromT, untilT, a, flip, ord, under, soft`; `scr: 1` = screen, not world.
In the hand (`hold`) or on the scene: can coin notebook pencil ticket insurance remote lamp cane badge mic mug plush phone money umbrella bag apple crableg claw crab shrimp hammer blade flagman paper key match flower bone box{text} amulet wig{c: red} ringstone{crack} cap capup{n} bun crutch card{text, env} teacup backpack mask knife snowball shovel horn candle boot helmet steelhand rope medal radio scope (and of the heroes: note_wei mic_anchor umbrella_shut tray_waiter punch).
Big (zero = middle of the bottom): chair{broken: t} stool table{w, h, cloth, text} armchair bench{w} bed{w} mattress{w} (striped, on the floor, with a pillow) mirror crack blanket{w, h, flat: t} crate barrel sack{text} anvil irondoor{open: 0..1} door rock heapcans{n, w, h} icepile{n, w, h} banner{text, w} dog{act: run|pull|stand|sit, mouth, bark: [t]}.
- `sword`: Small Black, the flying black sword that acts like a dog: `{k: sword, name: sword, way: [[t, x, y, angle], ...], carry: can, wag: 1, growl: 1}`.
- `sign`: words on a wall: `{k: sign, x, y, text: "ДВА|РЯДА", fs: 10, board: "#1b2a66", c, glow: 1}`.
- `screen`: words on an empty glass of the place: `{k: screen, box: "screen" | "screens.2" | "poster" | [x, y, w, h], text: "СИЛА 35|1:59", cs: ["#eaf6ff", "#ff7a96"], scan: 1, on: t}`; `text` may be keys `[[t, "..."], ...]`.
- `pic`: any picture of `scenes/bg`: `{k: pic, img: ward_sick, ord: 2}` as a layer of the place (dx, dy, a: numbers or keys, `under: mid`), or with `x, y, s, rot, way` as a thing (the beast, the shuttle), `loop: 480, vy: -900` an endless band, `add: 1` light, `imgs: [{t, img}]` changes.
- `palm`: his right hand on the whole screen: `{k: palm, days: 98, dead: [[0, [1,0,0,0,0]], [t, [1,1,0,0,0], 0.5]], rise: [0, 0.35], clench: t}` with `cam: {x: 135, y: 221, z: 1}`, `cast: []`, `blur: 1`. The number may count: `days: [[0, 98], [1.2, 57]]`. `deadc: "grey"|"white"`, `hand: "L"`, `who: helian`. The sleeve is that of `who`: `who: liyao_shirt` = a bare arm, `bone: 1` = the hand of the skeleton.
- `crush` = the hand flattens a can into a coin at `t` (`x, y` of the wrist, `s0` size, `who`, `bone`: then his face fits beside it, `cam: [[0, "close:ly", 0, io, {dx: 62}]]`); `page` = Wei Te's notebook page with ten boxes: `ticks: [t, ...]`, `strike: t`, `grip: 1.3` (a bigger hand); the pencil moves away after the last tick; `bigfist` = a huge fist flies at the viewer: `way: [[t, x, y, size]]`, `who`.

## 7. Effects: fx

`fx: [{k: ring, at: "ly.belly", t: {word: ...}, r: 40}]`, `t` = when (without `t` it is there all the time and goes with its hero), `in/out/fromT/untilT` work for every effect, `z: sky | back | mid | front` (sky = behind the place, seen through windows).
light: flash is a param of the scene (`flash: t` or `[t, t2]`), `ring{r}` `glint{w,h}` `arcs{r}` (sparks of the hand) `bolt` `sparks` `impact{r}` `spot{x0,y0,x,y,w}` `heart{r,v}` `rise{w,h}` `lines` `boom` `riseout`
air: `rain{splash: row}` `snow{wind}` `steam{w,h}` `fire{w,h,red}` `dust{w}` `mist` `rush{dir: [0,-700]}` (falling, flying) `breath` `burst` = a cloud of butterflies, `swarm{from, to, n, dur}` = butterflies from a hero into another
break: `shards` `cracks{r,n}` `spill{item, n, vx, vy, floor}` `splash` `pile` `fall`
devices: `power{x, y, r, v: 0..1 or keys, text: "???"}` = THE round device of strength, always signed СИЛА; a glass of the place: `{k: power, x, y, r}` from `gauge` in PLACES.md; `dome{x, y, r, t, hit}` `tape{from, to, chain}` `chain{from, to, breakT}`
story: `zz` (sleep) `memory` (cold vignette of a memory) `slot{x, y, w, h, cross: [t0, t1], stand: x, standT: t}` = light under a door; somebody passes (`cross`), or comes and stops at the point x (`stand`) from the moment `standT`, `steps{who}` = blue footprints, `shade{side, x, t, a}` = a shadow comes over the frame, `glass{crack, frame}` = the whole screen is a mirror, `hud{...}`.
A number that changes is written as keys `[[t, value, ease]]`, the third is the NAME of the ease (`io`, `o`, `i`, `o2`, `b`), not seconds: `v: [[0, 0], [{word: "скидка"}, 0.6, o]]`. (In `poses/emos/dead/cam` the third is seconds.)
Butterflies = the dead man enters or leaves a body. Never use them for beauty.

## 8. People: crowd

`crowd: {k: people | pupils | ring | guild | vets, mode: cheer | stand | kneel | bow | gasp | run | sit | point, y0: 230, y1: 262, rows: 3, s0: 0.12, s1: 0.17, x0, x1, gap: 0.62, dark: 0.4, hole: [100, 170]}`: y0, s0 the far row. `mode` may be a list, everybody takes his own: `mode: [cheer, gasp, point]`. `place: 1` = the ready rows of `train` and `square`. `vx: -40` = the whole row runs (px of the world a second). `under: front` = in front of the layer of the place.
Guests at the far tables of `restaurant`, `restaurant_after`: `fx: [{k: guests, z: back}]`; `turn: t, to: x` = at this moment all of them look there and gasp. For another place name them yourself: `at: [[x, gy, s, dir, id, row of the table top], ...]`.

## 9. The season over the picture

`season` is written in the first scene and stays; later scenes name only what changes.
```yaml
season: {lines: ["В НЕМ ЖИВЕТ МЕРТВЕЦ", "ЗА ПОМОЩЬ ЗАБИРАЕТ ПО КУСКУ ТЕЛА"], icon: {k: palm, dead: [1, 0, 0, 0, 0], text: "ОСТАЛОСЬ 98 ДНЕЙ"}}
season: {icon: {dead: [[0, [1,0,0,0,0]], [{word: "по рукам"}, [1,1,0,0,0], 0.5]]}}        # a finger goes black during the scene
```
The line: `season.top_line` of the script as one or two strings, the rows (22 letters) are made by the engine; it fades out while a plate stands at the top. The icon text: exactly `season.corner`. Ё is written Е. Episodes 19-21: `deadc: grey`, no text. 22-27: `icon: {k: palm, dead: [1,1,1,1,0], deadc: grey, second: {dead: [1,1,1,1,1]}, text: ...}`. 33-35: `icon: {k: door, glow: 0.4}`. A clock (episode 32): `clock: {from: 60, t: 0.5}` runs on through the scenes, `stop: t`.
`plates: [{t: 0.2, y: 72, lines: ["ПРОДОЛЖЕНИЕ", "СЛЕДУЕТ"], size: 48}]` in the last scene, no head above y 120 under it. Other plates only if the script asks. A picture of `then` has its own plates: repeat them there, or the line on top comes back.
Scene params too: `dim: 0.3`, `fade: [t, seconds, 1]` (to black; without 1 = from black), `freeze: t` (the picture stops), `bolt: t` (lights up the lamps of the place), `wind: 1`, `gusts: [[t, 1]]`, `push`, `motes`, `light`, `blur: 0`, `fg: false`.

## 10. Places, heroes: PLACES.md, HEROES.md

## 11. Own code

What the engine does not have you draw yourself: `scenes/eps/<id>.js` runs before the episode is built (preview and factory alike).
```js
addItem("teapot", (t, q) => { cel(spl([[-20, 0], [0, -24], [20, 0], [0, 8]]), STEEL, { sh: 6, hl: 4, line: 1.7 }); }, { hand: 0 });   // units of a hero: a man is 690 high, a hand holds it at (0, 0), up is minus
addBig("stove", (t, q) => { cel(box4(-80, -200, 160, 200), DARKM, { sh: 16, hl: 5, line: 2.2 }); });                                  // zero = the middle of the bottom
FX.mine = (q, t) => { const u = t - (q.t || 0); if (u < 0 || u > 1) return; f.fillStyle = rgba("#bfe9ff", 1 - u); f.fillRect(q.x - 20 * u, q.y, 40 * u, 1); flushF(); };   // world units
```
Tools: `cel(path, ramp, {sh, dsh, hl, line, in})` a shaded shape; `cut([[x, y, bend], ...], closed)`, `spl(points)`, `box4(x, y, w, h)`, `circP(x, y, r)`, `tube([[x, y, r], ...])` paths; `line(path, colour, width)`, `seg(x0, y0, x1, y1)`; `WORD(text, x, y, size, colour)`; ramps STEEL DARKM PAPER BLUEL CRIM WOODC VIOL LEATH or `ramp("#5a6cae", {sh: "#191b56"})`; `glow(x, y, r, colour, strength)`. Everything must be a pure function of t: no Math.random, no Date; use `wh(i, seed)` or `hash(n)` for chance. Do not change the files of the engine: what is missing in it, write in the report.

## 12. Sounds: SOUNDS.md

`sfx: [{sound, at, level, dur, loop, source, music_stop}]`. Every blow, step into water, door, fall, thing on the floor has a sound at the same moment as the picture (the same `{word, shift}`). Not more than 3 at once. `music_stop` right before the last twist: silence works.

## 13. The way of work

`check` also looks for you: a face under the top line, behind the icon, under the captions or the plate, a speaker out of the frame, faces lying one on the other, "nobody moves for a second and a half". Clear every such hint, or know why it is meant to be so.

0. First lines of your file: `id: s1eNN`, `title`, `hold_sec: 1.6` (how long the last picture lives after the last word), then `scenes:` with `text`, `speaker`, `pause_after`, `cuts` copied from the script.

1. Read the script to the end, then `season.md` (clothes and black fingers by episodes, heroes, last changes), this file, PLACES.md and HEROES.md for your names. Open the atlas sheets.
2. Write all scenes, one by one, with `look` as the plan. Vary framings. Give every scene an action.
3. `check` until there are no errors, then `sheet` for every 8 scenes. Look at every picture and ask: what is the biggest thing? is it clear without words? are hands, faces, things where they should be? does a thing hang in the air? is a face under a caption, the icon or the plate? is a hero cut by the edge? does a foot stand on the floor?
4. Fights, falls, walks, jumps: a film sheet (`--every 0.2`).
5. Then be the critic: `sheet --every 0.5 --cap` over the whole episode, go through it as a stranger who knows nothing, and write for every second where you would swipe why. Fix all of them. The usual reasons: the first frame is not strange; two similar pictures in a row; a talk without action; it is not clear who is who or what just happened; a joke has no picture.
6. Report: what you changed against the script and why, what the engine lacks, scenes you are not sure about.

## 14. Mistakes already made (do not repeat)

- A thing "in the mouth" or "in the hand" as a prop with big `dx`: dx, dy are world points, they grow with the zoom. Use `hold`, or `at` with dx up to 6.
- `arcs`, `ring`, `impact` with a radius from a wide shot in a close one: at z 2.5 divide it by 2.5.
- `pose: back` does not exist, `dir: back` does. There is no mood `dizzy`: `pain`.
- A hero named again in the same take with another `x` does not jump there: he needs `way`. For a jump start a new `shot`.
- Two heroes closer than 50 points overlap. A talk: 80-110 apart. A big one (wei_te) needs 100+.
- The ghost stands behind the shoulder of his host, both heads in the frame: x of the host 170-190, the ghost 80-100, or the other way round.
- `untilT`/`fromT` pairs for a change of clothes: the same x, pose, dir, and a flash over the moment.
- A big text on a table or a wall beyond the frame: check the width, a letter is as wide as the size `fs`.
- `season.icon` text without the word ОСТАЛОСЬ: nobody understands the number.
- A hero pressed under the top line or behind the icon: look at the first and the last frame of every scene.
- The same thing given to `hold` and as a prop: two things in the frame.
- A free thing in a close-up with world points: it flies out of the frame. For a thing at the edge of the screen (a microphone, a fist): `scr: 1` and screen points.
- `palm`, `crush`, `page`, `bigfist`, things with `scr: 1` or `ord: 900` and more lie in front of everything, also of the front layer of the place. A big hand or leg drawn by your own file needs `ord: 950`, else the front layer hides all below row 360.
- In a later scene of one take `t, at, fromT, untilT, from, until, way, keys` of fx and props are moved to its start by themselves; other times (`hit`, `flat`, `fold`) are not: count them from the first scene of the take.

## 15. What the critics found in the first seven episodes (avoid it from the start)

1. The first second is weak: a detail without a face, a fist that hangs still. The very first picture needs a face AND the danger, and it moves.
2. A thing hangs in the air without a hand (a telephone, a lamp, a suit, a cut-off sleeve). The hand is there from the first picture.
3. What is said is not seen. «По рукам» = a handshake; «три куска» = three fingers light up one after another; «Беру» = the pencil makes its tick on this very word. The act comes ON the word.
4. The main picture of a scene lives 0.1-0.8 s, or a flash covers it. An answer, a fright, the end of a fight stay at least 0.8 s after the flash.
5. Two standing figures talk longer than 1.5 s: here people leave. Something happens between them: a step round, a hand on a shoulder, a thing passes, a shadow grows over them.
6. The caption lies on what the line is about (feet, hands, a letter, keys). Lift that thing above row 320: `dy: -30`, or another framing.
7. The icon with the number lies on a face or on hair: the hero stands to the right of x 70 or lower than row 150 on the screen, in the first and in the last frame of the scene.
8. A gap between a man and what he lies or sits on: bed, chair, step. Look at it with `--cw 300`.
9. A finger points somewhere else; black fingers are lost on dark cloth: put them before something light.
10. Sides jump: who stood right in the last scene stands right in the next one, the table too, unless the camera went round.
11. Two of the same: the octopus on the head and again on the heap, three equal waiters in the crowd (`ids`, `mode` as a list).
12. An expensive or crowded place without people: 3-4 dark figures behind (`silh: 1`, or a `crowd` with `dark: 0.6`).
13. The last picture is weaker than the one before it. It shows a threat or a question, and something moves to the last frame.
