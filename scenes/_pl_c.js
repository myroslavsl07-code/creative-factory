/* group C: places of the series 20-35. LIGHT entries are matched to the lights of the renders.
   LIGHT.train belongs to the rails scene, so the carriage has its own keys: train_day, train_night */
{
Object.assign(LIGHT, {
  train_day: { x: -0.7, y: -0.6, amb: ["#cad8fb", "#7c8ace"], rim: [{ c: "#ecf5ff", x: -0.85, y: -0.45, w: 5.6, a: 0.95 }, { c: "#8fb2ff", x: 0.85, y: -0.4, w: 3.2, a: 0.5 }], ink: "#070920" },
  train_night: { x: 0.1, y: -0.5, amb: ["#a9bcf0", "#5f6fbc"], rim: [{ c: "#cfe2ff", x: 0.75, y: -0.5, w: 5.4, a: 0.95 }, { c: "#cfe2ff", x: -0.75, y: -0.5, w: 4.6, a: 0.75 }], ink: "#060818" },
  office: { x: -0.65, y: -0.6, amb: ["#c6d3fa", "#7680c6"], rim: [{ c: "#e6f2ff", x: -0.85, y: -0.45, w: 5.4, a: 0.95 }, { c: "#9d95ff", x: 0.85, y: -0.5, w: 3.2, a: 0.5 }], ink: "#070920" },
  gate: { x: -0.6, y: -0.8, amb: ["#f4f8ff", "#a9b9ea"], rim: [{ c: "#ffffff", x: -0.8, y: -0.62, w: 5.2, a: 0.95 }, { c: "#8fb4f4", x: 0.95, y: 0.0, w: 3.4, a: 0.5 }], ink: "#0c1238" },
  locker: { x: 0.05, y: -0.97, amb: ["#c6d5fb", "#5565b6"], rim: [{ c: "#e4f3ff", x: 0.5, y: -0.86, w: 5.4, a: 0.95 }, { c: "#d3e8ff", x: -0.55, y: -0.84, w: 4.6, a: 0.8 }], ink: "#060818" },
  mansion: { x: -0.35, y: -0.6, amb: ["#b4c4f4", "#5a69b6"], rim: [{ c: "#dcebff", x: -0.82, y: -0.52, w: 5.4, a: 0.95 }, { c: "#8fd0ff", x: 0.92, y: -0.2, w: 4.4, a: 0.75 }], ink: "#060818" },
  shuttle: { x: -0.5, y: -0.8, amb: ["#eef4ff", "#9fb0e8"], rim: [{ c: "#ffffff", x: -0.75, y: -0.66, w: 5.4, a: 0.95 }, { c: "#a9ccff", x: 0.85, y: -0.45, w: 4.4, a: 0.75 }], ink: "#0a1034" },
  corridor_h: { x: 0.0, y: -0.9, amb: ["#dbe6ff", "#8794d6"], rim: [{ c: "#f2f8ff", x: 0.45, y: -0.88, w: 5.0, a: 0.95 }, { c: "#e6f1ff", x: -0.5, y: -0.86, w: 4.6, a: 0.8 }], ink: "#0a1034" },
  mansion_gate: { x: -0.5, y: -0.8, amb: ["#e6eeff", "#93a4e0"], rim: [{ c: "#ffffff", x: -0.75, y: -0.66, w: 5.2, a: 0.95 }, { c: "#a9c6ff", x: 0.85, y: -0.4, w: 3.8, a: 0.6 }], ink: "#0a1034" },
  exam: { x: -0.4, y: -0.8, amb: ["#c6d4fb", "#7382c8"], rim: [{ c: "#e6f1ff", x: -0.72, y: -0.66, w: 5.4, a: 0.95 }, { c: "#b9d2ff", x: 0.6, y: -0.78, w: 4.0, a: 0.65 }], ink: "#070920" },
  exam_hit: { x: -0.7, y: -0.55, amb: ["#c9d8fb", "#6f7fc6"], rim: [{ c: "#f2f8ff", x: -0.88, y: -0.4, w: 6.4, a: 1 }, { c: "#b9d2ff", x: 0.6, y: -0.78, w: 3.8, a: 0.55 }], ink: "#070920" },
  square: { x: 0.05, y: -0.8, amb: ["#a9bff4", "#5a6abc"], rim: [{ c: "#cfe6ff", x: 0.7, y: -0.7, w: 5.6, a: 0.95 }, { c: "#cfe6ff", x: -0.7, y: -0.7, w: 5.0, a: 0.85 }], ink: "#060818" },
  roof: { x: -0.2, y: -0.85, amb: ["#a4b8f2", "#5666b8"], rim: [{ c: "#d5e4ff", x: -0.62, y: -0.78, w: 5.8, a: 0.95 }, { c: "#9fc8ff", x: 0.8, y: -0.35, w: 4.6, a: 0.75 }], ink: "#060818" },
  heart_room: { x: 0.05, y: -0.95, amb: ["#b3bffa", "#6068c0"], rim: [{ c: "#dce8ff", x: 0.55, y: -0.84, w: 5.4, a: 0.95 }, { c: "#c2ccff", x: -0.6, y: -0.8, w: 4.6, a: 0.8 }], ink: "#070824" },
  worst_yard: { x: -0.55, y: -0.78, amb: ["#d6e2ff", "#7e90d6"], rim: [{ c: "#f4f9ff", x: -0.78, y: -0.62, w: 5.4, a: 0.95 }, { c: "#9db9f8", x: 0.85, y: -0.4, w: 3.8, a: 0.6 }], ink: "#0a1034" },
  worst_yard_snow: { x: -0.55, y: -0.78, amb: ["#e0eaff", "#8a9cde"], rim: [{ c: "#ffffff", x: -0.78, y: -0.62, w: 5.2, a: 0.95 }, { c: "#b4ccff", x: 0.85, y: -0.35, w: 4.2, a: 0.7 }], ink: "#0a1034" },
  worst_yard_night: { x: -0.7, y: -0.45, amb: ["#a0b6f0", "#4f60b2"], rim: [{ c: "#a9dcff", x: -0.9, y: -0.35, w: 6.2, a: 1 }, { c: "#a9c0ff", x: 0.7, y: -0.7, w: 4.2, a: 0.75 }], ink: "#060818" },
  worst_yard_burnt: { x: -0.55, y: -0.78, amb: ["#d2dbfb", "#7a86cc"], rim: [{ c: "#f2f6ff", x: -0.78, y: -0.62, w: 5.0, a: 0.9 }, { c: "#a9b6f4", x: 0.85, y: -0.4, w: 3.8, a: 0.6 }], ink: "#0a0e30" },
  heavy_hall: { x: 0.35, y: -0.85, amb: ["#a9b9f4", "#5463b8"], rim: [{ c: "#dfeaff", x: 0.72, y: -0.68, w: 5.6, a: 0.95 }, { c: "#a9b9ff", x: -0.7, y: -0.6, w: 4.2, a: 0.7 }], ink: "#060818" },
  silver_lab: { x: 0.25, y: -0.92, amb: ["#dbe5ff", "#7f8fd4"], rim: [{ c: "#ffffff", x: 0.6, y: -0.82, w: 5.4, a: 0.95 }, { c: "#cfe2ff", x: -0.7, y: -0.72, w: 4.8, a: 0.8 }], ink: "#0a1034" },
  boiler: { x: -0.75, y: -0.35, amb: ["#a3b8f2", "#5060b4"], rim: [{ c: "#b9e4ff", x: -0.94, y: -0.2, w: 6.6, a: 1 }, { c: "#b4c9ff", x: 0.72, y: -0.68, w: 4.6, a: 0.8 }], ink: "#060818" },
});
Object.assign(PLACES, {
  // crowd between the seats: train -> people of row 3 -> train_mid2 -> people of row 2 -> train_mid -> heroes -> train_fg. gy = feet, s = scale to the hero (his 0.27 = 1)
  train: { sky: "sky_dusk", clouds: [], light: "train_day", floor: 322, hy: 200, mist: "#9fbcf4", motes: "#dcebff", mid: "train_mid", mid2: "train_mid2", rows: [{ gy: 303, s: 0.845, under: "train_mid", x: [28, 70, 200, 242] }, { gy: 290, s: 0.737, under: "train_mid2", x: [42, 79, 191, 228] }] },
  // window = fogged glass [x, y, w, h]: drawing by a finger, reflections, lights that pass behind it
  train_night: { sky: "sky_dusk", clouds: [], light: "train_night", floor: 322, hy: 200, mist: "#22307c", motes: "#a9c6ff", window: [51, 146, 168, 82] },
  // portrait = canvas in the empty frame [x, y, w, h]; window = open window to the yard; the one in the armchair is drawn between office and office_mid: seat = middle of the cushion [x, y], s = his scale
  office: { sky: "sky_dusk", clouds: [], light: "office", floor: 322, hy: 200, mist: "#3a55b0", motes: "#cfe2ff", mid: "office_mid", portrait: [149, 115, 52, 65], window: [41, 134, 66, 90], seat: { x: 178, y: 258, s: 0.74 }, desk: [131, 242, 130, 64] },
  // under the open sky: the sky and the clouds are the ones of the place school
  gate: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "gate", floor: 322, hy: 200, mist: "#cfe2ff", motes: "#ffffff", arms: [112, 40, 46, 60] },
  // bench under the lamp: seat = height of the board, x from-to
  locker: { sky: "sky_dusk", clouds: [], light: "locker", floor: 322, hy: 200, mist: "#22347c", motes: "#bfe0ff", seat: { x: [62, 230], y: 276 }, lamp: [145, 112] },
  // order: mansion -> shadow of the father on the wall -> mansion_mid (all that stands before the wall) -> mansion_dish (plates and glasses alone; 2-4 px up for 2-3 frames = the table jumps) -> heroes -> mansion_fg
  // wall = clean white wall [x, y, w, h]; the shadow may grow out of the empty chair: chair = middle of its foot [x, y] and its height
  mansion: { sky: "sky_dusk", clouds: [], light: "mansion", floor: 322, hy: 200, mist: "#3a55b0", motes: "#bfdcff", mid: "mansion_mid", dish: "mansion_dish", wall: [58, 36, 212, 170], chair: { x: 176, y: 239, h: 100 } },
  // all the glass is transparent: the falling sky is drawn under the picture. In close frames draw shuttle_2x_fg over the heroes too, else their legs stand before the dashboard. seats = middles of the two seats [x, y of the head]; shuttle_fg (dashboard) hides the pilots below row 285
  shuttle: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "shuttle", floor: 322, hy: 200, mist: "#cfe2ff", motes: "#ffffff", seats: [[86, 170], [184, 170]] },
  // same pixels as corridor (door, signs). signs = empty dark plates in the same order as in corridor, the seventh hangs over the end door; light letters, "#e2f2ff" as in corridor
  corridor_h: { sky: "sky_dusk", clouds: [], light: "corridor_h", floor: 322, hy: 200, mist: "#8fa9e8", motes: "#f2f8ff", door: [103, 151, 64, 112], signs: [[10, 79, 49, 23], [211, 79, 49, 23], [42.7, 110.6, 36, 17], [191.2, 110.6, 36, 17], [60.3, 127.7, 29, 14], [180.5, 127.7, 29, 14], [112.3, 129, 45.4, 13]] },
  // fall: sky and clouds -> sky_city (comes from below, from +300 px to 0) -> the shuttle -> sky_city_fg (roofs and washing, comes from below faster, from +200 px to 0).
  // sky_city_dive and sky_city_fly = the scarlet shuttle alone on a transparent 270x480 picture, its middle is at [135, 240]: nose down with dead engines | level flight with blue jets (sky_city_fly_em flickers). Big frames: the same names with _2x
  sky_city: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "shuttle", floor: 480, hy: 200, mist: "#d3e6ff", motes: "#ffffff", ship: ["sky_city_dive", "sky_city_fly"] },
  // winter day. poster = empty light sheet for the smiling Helian [x, y, w, h]; watch = red eye of the camera over it [x, y]. No falling snow in the picture
  mansion_gate: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "mansion_gate", floor: 322, hy: 200, mist: "#dbe8ff", motes: "#ffffff", poster: [188.4, 120.7, 71.3, 103.1], watch: [190, 92] },
  // gauges = empty glasses of the two machines [middle x, y, radius]: Helian hits the left one, Li Yao the right one; rings = red rings on the plates (the fist lands here)
  exam: { sky: "sky_dusk", clouds: [], light: "exam", floor: 322, hy: 200, mist: "#4a66b4", motes: "#cfe4ff", gauges: [[66.3, 79.9, 32.9], [203.7, 79.9, 32.9]], rings: [[62.9, 195.9, 21], [207.1, 195.9, 21]] },
  // after the blows: gap = hole in the wall with the snowy street [x, y, w, h], snow flies from it to the right; the left machine lies outside, its glass is the first gauge; hole = the hole of a fist through the right machine [x, y]
  exam_hit: { sky: "sky_dusk", clouds: [], light: "exam_hit", floor: 322, hy: 200, mist: "#5f7ccc", motes: "#f2f8ff", gauges: [[38.3, 145.1, 20.2], [203.7, 79.9, 32.9]], gap: [0, 58, 98, 204], hole: [207.1, 195.9] },
  // the same hole very near: plaster, tiles, brick, at the end the street. street = its middle and radius [x, y, r]: an eye of the examiner may look through it
  exam_hole: { sky: "sky_dusk", clouds: [], light: "exam", floor: 480, hy: 200, mist: "#4a66b4", motes: "#cfe4ff", street: [135, 200, 36] },
  // night, winter. screen = glass of the scoreboard as big as a house [x, y, w, h], title = small dark sheet over it. Live crowd between the scoreboard and the barriers: square -> screen -> the one on the stage (feet row stage.y, scale stage.s, x stage.x) -> crowd by rows from the back -> square_mid (barriers) -> heroes. s = scale to the hero (his 0.27 = 1)
  square: { sky: "sky_dusk", clouds: [["cl_far", 104, 1.2]], light: "square", floor: 322, hy: 200, mist: "#2c44a4", motes: "#dcebff", mid: "square_mid", screen: [53.9, 36.5, 162.2, 108.9], title: [95.8, 15.1, 78.4, 11.2], stage: { x: [60, 210], y: 188, s: 0.296 }, rows: [{ gy: 248, s: 0.394 }, { gy: 256, s: 0.46 }, { gy: 265, s: 0.532 }, { gy: 275, s: 0.616 }, { gy: 286, s: 0.704 }] },
  // winter night, the town is seen from above. screen = glass of the far scoreboard, square = lit snow of the square in front of its stage (tiny dots of a crowd fit here) [x, y, w, h].
  // edge = top of the low parapet: the one who stands on the very edge has his feet at y, s = scale to the hero (his 0.27 = 1). The moon is behind: shadows fall to the viewer; shadow of a head lies at x = 135 + k*(hero x - 135) + dx, y
  roof: { sky: "sky_dusk", clouds: [], light: "roof", floor: 322, hy: 200, mist: "#2c44a4", motes: "#dcebff", screen: [108.5, 107, 100.7, 61.8], square: [62, 216, 180, 30], edge: { y: 250, s: 0.713 }, shadow: { dx: 44, y: 378, k: 1.46 } },
  // round museum room. frames = empty canvases from the biggest to the smallest: rectangles [x, y, w, h] that lie wholly inside; quads = the same canvases with perspective, corners from the top left clockwise [x, y, x, y, x, y, x, y]. The first five are for the pictures of the story, the rest for small things. door = passage of the arch on the left
  heart_room: { sky: "sky_dusk", clouds: [], light: "heart_room", floor: 322, hy: 200, mist: "#4a4fc0", motes: "#cfd8ff", door: [6, 152, 44, 126],
    frames: [[164.6, 60.3, 75.5, 68.3], [95, 56, 48.7, 49.5], [117.8, 137.4, 34.4, 36.4], [51.3, 72.6, 34.3, 37.2], [11.5, 66.7, 29.8, 41.6], [243.5, 84, 19.8, 31.1], [215.5, 163.3, 25, 25.5], [70.6, 134.9, 21, 21.4], [65.5, 177, 25.3, 22], [166.8, 151.9, 20.6, 23.8], [246, 151.2, 14.8, 17.2]],
    quads: [[164.6, 60.3, 240.2, 50.8, 240.2, 128.6, 164.6, 133.1], [95, 54.6, 143.7, 56, 143.7, 106.3, 95, 105.4], [117.8, 137.4, 152.2, 137.4, 152.2, 173.7, 117.8, 173.7], [51.3, 68.9, 85.5, 72.6, 85.5, 112.4, 51.3, 109.9], [11.5, 61, 41.3, 66.7, 41.3, 112.2, 11.5, 108.3], [243.5, 84, 263.3, 80.3, 263.3, 115.1, 243.5, 117.7], [215.5, 163.3, 240.5, 162.1, 240.5, 188.8, 215.5, 189.1], [70.6, 134, 91.6, 134.9, 91.6, 156.9, 70.6, 156.3], [65.5, 176.6, 90.8, 177, 90.8, 199, 65.5, 199], [166.8, 151.9, 187.5, 151.3, 187.5, 175.7, 166.8, 175.9], [246, 151.2, 260.8, 150.1, 260.8, 168.4, 246, 169.2]] },
  // yard of the worst school. gauge = empty glass of the hundred-year-old machine [middle x, y, radius], plate = its round plate for the fist, door = doorway of the boiler house, chimney = its top (smoke comes from here), sign = dark board over the crooked porch, all [middle x, y, w, h]; the board hangs at 6 degrees, its right end is lower
  worst_yard: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "worst_yard", floor: 322, hy: 200, mist: "#c3d6ff", motes: "#eef4ff", gauge: [226.3, 91.8, 35.9], plate: [227.1, 195.1, 14.8], door: [38, 210, 31.6, 67], chimney: [38, 43], sign: [145.3, 150, 51.4, 10.3] },
  // the same scale very near: gauge = its empty glass [middle x, y, radius]
  worst_meter: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "worst_yard", floor: 480, hy: 200, mist: "#c3d6ff", motes: "#eef4ff", gauge: [135, 175.8, 96] },
  // winter day: everything under snow, the machine is a heap of iron (heap = box round it). No falling snow in the picture
  worst_yard_snow: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "worst_yard_snow", floor: 322, hy: 200, mist: "#d3e2ff", motes: "#ffffff", heap: [160, 185, 110, 122], door: [38, 210, 31.6, 67], chimney: [38, 41], sign: [145.3, 150, 51.4, 10.3] },
  // winter night, the boiler house glows from inside: worst_yard_night_em may flicker; boom = middle of the boiler house for the explosion
  worst_yard_night: { sky: "sky_dusk", clouds: [["cl_far", 104, 1.2]], light: "worst_yard_night", floor: 322, hy: 200, mist: "#2c44a4", motes: "#dcebff", heap: [160, 185, 110, 122], door: [38, 210, 31.6, 67], chimney: [38, 41], boom: [34, 200] },
  // after the explosion: no roof, no boiler house, the chimney is broken (chimney = its broken top, thin smoke)
  worst_yard_burnt: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "worst_yard_burnt", floor: 322, hy: 200, mist: "#c0ccf6", motes: "#e6ecff", heap: [160, 185, 110, 122], chimney: [38, 145] },
  // everything weighs ten times more. All the main things lie between rows 90 and 290, so the place also works as a half of a split screen. lamps = their bulbs [x, y], ball = iron ball [middle x, y, radius]
  heavy_hall: { sky: "sky_dusk", clouds: [], light: "heavy_hall", floor: 322, hy: 200, mist: "#3a4fb0", motes: "#b9ccff", lamps: [[239, 147], [135, 160]], ball: [236, 249, 37] },
  // bath of liquid silver. The one in the bath is drawn between silver_lab and silver_lab_mid: x = middle, y = row of the silver (below it he is hidden), s = his scale (standing on the bottom he has his feet at feet), x0-x1 = inner width. All the main things lie between rows 65 and 305, so the place works as a half of a split screen
  // screen = empty monitor [x, y, w, h]; flask = tall flask with silver [middle x, y, half width, half height]; stream = falling silver [x, y from, y to]; lamp = surgical lamp [x, y]
  silver_lab: { sky: "sky_dusk", clouds: [], light: "silver_lab", floor: 322, hy: 200, mist: "#8fa9f0", motes: "#f2f8ff", mid: "silver_lab_mid", bath: { x: 168, y: 246, s: 0.826, feet: 285, x0: 92, x1: 244 }, screen: [60.4, 140.7, 49.7, 40.4], flask: [28, 200, 22, 54], stream: [122, 168, 234], lamp: [187, 111] },
  // night boiler house. furnace = blue-hot fire behind the grate [middle x, y, radius], gauge = empty glass of the pressure scale [middle x, y, radius], ring = iron ring with the chain (he ties himself here) [x, y], valves = hand wheels, steam = places where steam may break out [x, y]
  // door = snowy door on the top right [middle x, y, w, h]; landing = feet before it [x, y, scale]; stair = line of the feet from the top to the bottom [x, y, scale to the hero]: the one on the stair is drawn between boiler and boiler_mid (rail, boiler). boiler_em may flicker
  boiler: { sky: "sky_dusk", clouds: [], light: "boiler", floor: 322, hy: 200, mist: "#3452c0", motes: "#a9d4ff", mid: "boiler_mid", furnace: [48.8, 186.4, 31.2], gauge: [111.4, 93.4, 17.7], ring: [128, 190], valves: [[139, 167], [139, 209], [167, 112]], steam: [[139, 167], [167, 114], [50, 111], [92, 129]], door: [240, 79, 43, 87], landing: [236, 118, 0.559], stair: [[202.3, 116.2, 0.571], [137.9, 273.9, 0.606]] },
});
}
