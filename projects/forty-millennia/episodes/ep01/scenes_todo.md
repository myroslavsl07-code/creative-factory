# ep01 scenes_todo
(NOTE: lines 1-23 of the earlier file were overwritten by mistake; only the headings below were recovered. The per-scene lists under them are lost. The storyboarder should read storyboard.yaml and PARAMS_full.md instead.)

## The depth rule (all sections obey it)
## Spots (each = one backdrop, the same sky, ridge, golem tower, ships, smoke and horizon; the spot changes the FOREGROUND and MIDDLE ground only). The shell is graveyard.html with params `depth: {spot, cast: [...]}`, `fx: {...}`, `plates` (as before), `ships: "low"` (turtle ships hanging low over the heaps).
## graveyard_depth.js — kind: background + objects (new file, stub exists: `depthShotV2(t, D, P)`; move and extend the `depthShot` test code from graveyard.html: roadDraw, farMan, rubble in front)
## _chars.js — kind: character (extend; keep old poses working)
## fx_obj.js — kind: objects (extend)
## sky_bg.js, sky_obj.js — no change (scenes 12, 25-29 stay as drawn; no crop was used there).
## Scenes NOT drawable yet by existing code: every graveyard scene above (new `depth.cast` format). The old `closeup` and `duo` templates and the `crop` param of graveyard.html are unused and may be deleted.
## graveyard_depth.js — DONE by the storyboarder (first version; a drawer may refine)
Implemented: `depthShotV2(t, D, P)` with five spots (lake: plank walk to the left horizon beside water with bubbles; heaps: trodden ridge path; road: deck road; slab: Li Yao's flat deck slab with rivets and moon-lit edge; dump: flat fresh summit), surface drawn after the near pile, figures far to near with a double contact shadow, small rubble drawn AFTER fxFront (it covers fx and boots), `ships: "low"` (3 big hulls), tiny far salvagers on the ridge, falling junk, `plates` and `depth.cast` with `u`, `gy` ranges, `n` groups, `move/flyTo/riseFrom/riseTo/path` in `{u,gy}`. Rig calls used: `figure()`, `mini()` with `uMap`, `farMan(x,gy,h,t,dir,i,o)` of `_chars.js`.
Known weak spots to refine: the gang minis at gy 220-234 are small and cluster (spread them wider, 2 near ones at gy 234-238 so Leung is never hidden); the far-men group reads as 3-5 heads, not 10; the foreground junk is a dark band, add life (a falling piece, a glint) there; scene 1 far blast is not visible at the sheet moment (fx_obj.js `blast.at: far` position); scenes 9 and 10 differ by `ships: low`, junk rain and far men running, check they read as different moments.

## Story round v1 (19.12.2026: the story text was cut and reordered; scenes not listed here keep their params)
Order now: title+blast, place, hero intro (plate «ЛИ ЯО»), run, watch, sky horizon, goggles+ship 1327, rich district, run, gang, Leung threat, Li Yao answer, kick, chase (NEW), Leung stalls, curse+flood, Малыш Чёрный, sword rise, ship scale, hatches, rain flight, dump ends, talk block, deal, Wolf, ending.
- Scene 1 (title): the first 2 s must show action: far blast and junk falling from low ships (`rain from ships`) with Li Yao visible and not tiny; two plates share one place and swap at «Сезон».
- Scene 3 (intro): Li Yao big in the crouch at the slab, plate «ЛИ ЯО» over the empty sky above him, never over the body.
- Scene «Часы дрожат»: the watch glow must be the first thing seen, then the horizon scene shows the dozen ships coming (the cause of the trembling).
- Scene «Вот он! Корабль номер…»: one ship silhouette in the red lens carries the number 1327 as legible lens text.
- NEW scene «Держите его! Не отпускайте!»: Li Yao runs away left, Leung in front shouting, five gang minis running after him; the chase is visible.
- Scene «Малыш Чёрный, мой меч, ко мне!» then «Чёрный меч прорезал поток»: a black sword with a winged guard cuts a hole in the flood, he grabs it and rises; the sword must be seen BEFORE the ride.
- Scene «Люки открываются»: replaces the glyph scene; belly hatches open one by one, junk falls. The glyph scene and the weave scene are gone.
- Scene «Лечу туда, где сыплется лучшее!»: rain mode, Li Yao on the sword visibly weaving between falling junk (not standing still).
- Scene «Опять ты первый, щенок!»: starts with a silent second in which Li Yao LANDS on the fresh heap and sits (the win must be seen), then Leung walks in.
- Talk block (6 scenes «Школьник из секты» to «Молодец, парень»): ONE place, `spot: dump`, the same two positions (Li Yao left u -0.55, Leung right u 0.55), only mood/pose/talk change. No other backdrop in this block.
- Scene «Держи. Когда-то ты забрал…»: Li Yao hands the crystal processor to Leung (a visible handover: the chip goes from Li Yao's hand to Leung's grasp); in all later shots the chip stays in Leung's hand.
- Scene «Дикий Волк идёт с запада»: the west dust and lights are visible and Li Yao points at them before they are named.
- Scene «Молодец, парень! Уходим!»: the gang and Leung RUN off to the right, Li Yao stays on the heap (a silent second at the start, then the voice).
- Scene «Мой процессор!»: Li Yao alone on the heap, hands out to where the gang went, face visible.
- Scene «Скорее! Дикий Волк хуже Толстяка.» and last scene «Дикий Волк уже близко…»: Li Yao runs at a new heap, the west horizon shows a big dust cloud with lights, hold 1.5 s lit. Same goggles on the neck and same hair as in every earlier shot.
