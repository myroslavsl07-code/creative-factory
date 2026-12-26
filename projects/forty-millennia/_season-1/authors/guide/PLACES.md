# PLACES of season 1

A picture of each with a grid: `stage2/atlas/places/<place>.jpg`. All numbers are px of the 270 x 480 grid. Floor = feet row of a hero of size 0.27 (322 if nothing is said). A box is `[x, y, w, h]`. A field of a place may be named instead of numbers in `screen` (`box: "screens.2"`), `portrait`, `clip`, `slot`. Clear place for heroes: x 30-230.
The engine itself draws in the right order: sky, place, `_mid` layers, heroes, `_fg`. `under: mid` puts a hero or a thing behind the `_mid` layer.

## Episodes 1-11
| place | what, where |
| --- | --- |
| `slab` `lake` `canyon` `dump` `road` `horizon` `ridge` `rails` `school` `godfall` | the old places of episode 1 (floor: slab, dump, rails 322; lake 324; canyon, road, ridge 320; school, godfall 330): junkyard, black lake, canyon of scrap, road, edge of the world, railway crossing, school gate by day, the battle in the sky |
| `room` | Li Yao's room in the slums at night. On the mattress: `x: 50, gy: 300, s: 0.135, dir: 1, pose: bed`, camera `{x: 56, y: 268, z: 2.4}`. Stands at x 120-215 |
| `street`, `street_day` | street before his house, 450 wide: `cam: {x: ...}` from -90 (his house) to 90 (the crossing); `house_win [88, 42, 66, 60]` |
| `bridge_hit` | the railway bridge, floor 324 |
| `gym` | school gym, the machine of strength on the right: `gauge [230.8, 133.1, 23.2]` for fx `power`; the target plate at x ~226, y ~200 |
| `ring` | underground ring: place, crowd, ropes (`mid`), heroes, `_fg`. `screen [65, 62, 140, 54]` |
| `corridor`, `corridor_broken`, `corridor_open`, `corridor_broken_open` | the corridor in his head with the iron door. `door [103, 151, 64, 112]`, keyhole `[153, 205]`, light under the door `slot` at x 103-167, y 265; signs over the side doors `signs.0-5`. `_broken` = cracked walls, `_open` = the door is open |
| `backyard` | behind the ring; `poster [198, 130, 65, 88]` ОТБОР, lamp `[237, 105]` |
| `warehouse` | Sun Biao's store; lamp `[131, 74]` |
| `school_hall` | corridor of the school, windows on the left |
| `canteen` | big round table: who sits at it is `under: mid`, `x: 136, gy: 300, s: 0.216, dir: front`; `dome [135, 309, 112]`; `board [174, 126, 96, 27]` |
| `stairs`, `stairs_hole` | grand staircase with the results board `screen [161, 76, 91, 38]`; `_hole`: a hole in the dome `[112, 36, 66, 37]` with the airship over it |
| `mountain`, `machine` | the mountain for tourists now (kiosk with hammers `[160, 50, 110, 250]`) and the same place 40 000 years ago: the machine that breaks the sky, kneeling people (`mid`), core `[150, 84, 15]`; add rain |
| `restaurant`, `restaurant_after` | the dearest restaurant, a mountain of seafood on the table: `heap` x 140-265, y 90-300; people at the far tables: `fx: [{k: guests, z: back}]`; `_after`: somebody has flown into the ice, the octopus is gone |

## Episodes 12-19
| place | what, where |
| --- | --- |
| `airship_hatch` | open hatch over the night sea `hatch [55, 78, 160, 181]`, red lever `[198.8, 206.1]`, edge of the jump: row 274 |
| `island_sky` | the island from above, floor 400: for falling and parachutes; `island [30, 215, 195, 123]`, lagoon `[88, 262, 118, 62]`; near clouds `{k: pic, img: island_sky_fg, loop: 480, vy: -900}` |
| `lagoon` | shore of the black lagoon, water rows 230-306, a mirror on the sand `pools.0` |
| `forge` | camp smithy: `poster [72.4, 50.6, 45.1, 60.1]`, anvil top `[229, 245.6]`, fire `[226.6, 223]`. The smith stands at x 190 behind the anvil |
| `airship_deck` | bridge of the airship with 9 screens `screens.0` (big) .. `screens.8` |
| `hill`, `hill_top`, `hill_burnt` | the hill with the headquarters' tent from afar (a man there is 30 high); on its top at the table (`table [222, 239]` for the backpack); the same after the blast: fur under the turf |
| `jungle_night` | storm in the jungle, trees near = `mid`. The beast between: `{k: pic, img: beast_up, x: 136, y: 152, s: 0.62, under: mid}` |
| `glade` | the beast lies as a hill: `{k: pic, img: beast_lie, under: mid}` (`_half`, `_open` = its eye), hand print full of water |
| `cave` | clean wall for the shadow of the monster `wall [110, 82, 158, 170]`, puddle `x 30-260, y 330-365` |
| `tent`, `tent_empty` | headquarters in the storm; the map `map [179, 197, 78, 43]`; `bolt: t` lights the cloth |
| `ward` | hospital. The sick: `x: 98, gy: 256, s: 0.2, dir: 1, pose: bed` (`lie`: gy 252), `noshadow: 1, ord: 1` + `{k: pic, img: ward_sick, ord: 2}`; strength over the bed `screen [57, 97, 76, 40]`; chair in the corner `[252, 261]` |
The beast (pic): `beast_up`, `beast_up_open` (big eye open), `beast_up_tent` (tent on its shoulder, over it), `beast_lie/_half/_open`, `beast_hand` (a fist from above: `way` from y -110 to 240), `beast_eye_shut/_half/_open` + `beast_pupil` = the eye on the whole screen. `_em` = glow (`add: 1`).

## Episodes 20-35
| place | what, where |
| --- | --- |
| `train` (day), `train_night` | carriage; crowd between the seats: `crowd: {k: people, place: 1}`; night: seats `gy: 318, pose: sitchair`, x 56 dir 1 / x 216 dir -1; fogged `window [51, 146, 168, 82]` |
| `office` | the director's office; behind the desk: `x: 178, gy: 288, s: 0.2, dir: -1, pose: "sitchair+one", under: mid, noshadow: 1`; `portrait [149, 115, 52, 65]` |
| `gate` | school gate by day; `arms [112, 40, 46, 60]` the crest |
| `locker` | locker room; on the bench: `gy: 316, pose: sitchair`, x 62-230 |
| `mansion` | dining room of Helian's father: clean wall for the shadow `wall [58, 36, 212, 170]`; the table = `mid`, plates `mansion_dish` |
| `mansion_gate` | winter day; `poster [188.4, 120.7, 71.3, 103.1]` smiling Helian, camera eye `[190, 92]` |
| `corridor_h` | the corridor in Helian's head, white; signs `signs.0-6`: `{k: screen, box: "signs.0", text: "ОТЕЦ"}` |
| `shuttle` | cabin of the scarlet shuttle: `x: 86` and `184, gy: 289, pose: sitchair, noshadow: 1` + `{k: pic, img: shuttle_fg, ord: 999}`; the sky falls behind the glass |
| `sky_city` | the slums from above (floor 480); the shuttle: `{k: pic, img: sky_city_dive|sky_city_fly, x, y, s, rot, way}`; roofs near `sky_city_fg` |
| `worst_yard`, `_snow`, `_night`, `_burnt` | yard of the worst school. By day the hundred-year-old machine: `gauge [226.3, 91.8, 35.9]`, plate for the fist `[227.1, 195.1]`; sign over the porch `[145.3, 150, 51.4, 10.3]` (6 degrees); chimney `[38, 43]`; night: the boiler house glows, explosion at `[34, 200]`; burnt: no roof, no boiler house |
| `worst_meter` | the same gauge on the whole screen: `gauge [135, 175.8, 96]` |
| `heavy_hall`, `silver_lab` | training: everything weighs ten times more (ball `[236, 249, 37]`); the bath of liquid silver: `x: 150-168, gy: 330, s: 0.22, under: mid`, `screen [60.4, 140.7, 49.7, 40.4]` |
| `exam`, `exam_hit`, `exam_hole` | exam hall with two machines `gauges.0` (Helian), `gauges.1` (Li Yao), plates `[62.9, 195.9]`, `[207.1, 195.9]`; after the blows: a hole in the wall; the hole of a fist very near, street behind at `[135, 200, 36]` |
| `square` | night square, winter; scoreboard `screen [53.9, 36.5, 162.2, 108.9]`, `title`; on the stage: `gy: 188, s: 0.08, under: mid2`; crowd `{k: people, place: 1}` |
| `roof` | winter night over the town; on the edge: `gy: 250, s: 0.19, dir: back`; far scoreboard `screen [108.5, 107, 100.7, 61.8]` |
| `boiler` | night boiler house: ring with the chain `[128, 190]`, furnace `[48.8, 186.4, 31.2]`, gauge `[111.4, 93.4, 17.7]`, door on top `[240, 79]`; on the stair: `x: 215, gy: 240, s: 0.2, under: mid` |
| `heart_room` | round museum of his memories: empty canvases `frames.0-10` for `portrait` and `screen`; arch on the left |
