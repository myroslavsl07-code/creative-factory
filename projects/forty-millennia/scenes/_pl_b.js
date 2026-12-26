/* places of group B (episodes 12-19) and the hill beast. LIGHT entries are matched to the lights of the renders */
{
Object.assign(LIGHT, {
  island_sky: { x: 0.5, y: -0.8, amb: ["#bccbf8", "#6c7cc8"], rim: [{ c: "#e6f3ff", x: 0.78, y: -0.62, w: 5.6, a: 0.95 }, { c: "#6f8dff", x: -0.9, y: -0.1, w: 3.4, a: 0.5 }], ink: "#070920" },
  lagoon: { x: 0.6, y: -0.76, amb: ["#aebff2", "#6474bc"], rim: [{ c: "#e6f3ff", x: 0.8, y: -0.6, w: 5.6, a: 0.95 }, { c: "#5fb4e8", x: -0.9, y: -0.15, w: 3.2, a: 0.45 }], ink: "#060818" },
  forge: { x: 0.8, y: -0.25, amb: ["#b6c4f2", "#6c7ac0"], rim: [{ c: "#a9e6ff", x: 0.95, y: -0.15, w: 6.4, a: 0.95 }, { c: "#c9d8ff", x: -0.6, y: -0.8, w: 3.8, a: 0.55 }], ink: "#070920" },
  airship_deck: { x: 0.0, y: -0.85, amb: ["#b2c4f2", "#5a6cb8"], rim: [{ c: "#a9e8ff", x: 0.6, y: -0.8, w: 5.4, a: 0.9 }, { c: "#a9e8ff", x: -0.6, y: -0.8, w: 5.4, a: 0.9 }], ink: "#060818" },
  hill: { x: 0.62, y: -0.72, amb: ["#b6c5f4", "#6878be"], rim: [{ c: "#e2f1ff", x: 0.82, y: -0.56, w: 5.4, a: 0.95 }, { c: "#7fb4ff", x: -0.85, y: -0.3, w: 3.4, a: 0.45 }], ink: "#070920" },
  jungle_night: { x: 0.12, y: -0.86, amb: ["#a4b6f0", "#4c5eb0"], rim: [{ c: "#b4d8ff", x: 0.76, y: -0.6, w: 5.4, a: 0.95 }, { c: "#a9c8ff", x: -0.76, y: -0.6, w: 5.0, a: 0.85 }], ink: "#050718" },
  cave: { x: -0.74, y: -0.5, amb: ["#a2b2ee", "#4a5aac"], rim: [{ c: "#d6e8ff", x: -0.86, y: -0.42, w: 6.0, a: 0.95 }, { c: "#7f8cff", x: 0.85, y: -0.4, w: 3.0, a: 0.45 }], ink: "#050718" },
  tent: { x: -0.7, y: -0.5, amb: ["#aebcf2", "#5464b0"], rim: [{ c: "#cdeeff", x: -0.85, y: -0.45, w: 5.6, a: 0.95 }, { c: "#8f9cff", x: 0.8, y: -0.55, w: 3.4, a: 0.5 }], ink: "#060818" },
  glade: { x: 0.05, y: -0.9, amb: ["#a2b4ee", "#4a5cae"], rim: [{ c: "#b4d8ff", x: -0.74, y: -0.62, w: 5.2, a: 0.95 }, { c: "#a9c8ff", x: 0.76, y: -0.6, w: 5.0, a: 0.85 }], ink: "#050718" },
  ward: { x: 0.5, y: -0.72, amb: ["#b4c6f6", "#5c6eb8"], rim: [{ c: "#d2e6ff", x: 0.84, y: -0.5, w: 5.4, a: 0.95 }, { c: "#8fdcff", x: -0.7, y: -0.7, w: 3.6, a: 0.55 }], ink: "#060818" },
  hill_top: { x: 0.6, y: -0.72, amb: ["#b6c5f4", "#6474bc"], rim: [{ c: "#e2f1ff", x: 0.82, y: -0.56, w: 5.4, a: 0.95 }, { c: "#a9dcff", x: -0.85, y: -0.25, w: 3.6, a: 0.55 }], ink: "#070920" },
  hill_burnt: { x: 0.6, y: -0.72, amb: ["#aebbf2", "#5c5cb4"], rim: [{ c: "#d6e6ff", x: 0.82, y: -0.56, w: 5.2, a: 0.95 }, { c: "#9c8cff", x: -0.7, y: 0.4, w: 3.4, a: 0.5 }], ink: "#060618" },
  airship_hatch: { x: 0.55, y: -0.7, amb: ["#b4c6f6", "#6070b8"], rim: [{ c: "#e6f3ff", x: 0.82, y: -0.58, w: 6.0, a: 0.95 }, { c: "#9cc2ff", x: -0.8, y: -0.5, w: 4.4, a: 0.7 }], ink: "#060818" },
});
Object.assign(PLACES, {
  // the opening shows sky and clouds of the engine. hatch = the opening [x, y, w, h], lever = middle of the red grip, edge = row of the edge where people jump off
  airship_hatch: { sky: "sky_dusk", clouds: [["cl_far", 104, 9]], light: "airship_hatch", moon: [200, 96], floor: 322, hy: 200, mist: "#5f86e0", motes: "#bfe0ff", hatch: [55, 78, 160, 181], lever: [198.8, 206.1], edge: 274 },
  // the sky is empty above row 104, the moon of the engine sinks behind the sea. island_sky_fg = near clouds, not in the main picture; nothing crosses its top and bottom, so a falling shot may scroll it up in a loop of 480 px.
  // island = [x, y, w, h], lagoon = its water
  island_sky: { sky: "sky_dusk", clouds: [], light: "island_sky", floor: 400, hy: 104, mist: "#6f97e6", motes: "#cfe6ff", island: [30, 215, 195, 123], lagoon: [88, 262, 118, 62] },
  // mirror = row where the black water begins behind the heroes; pools = wet mirrors on the sand in front (for a reflection of a hero) [x, y, w, h]
  lagoon: { sky: "sky_dusk", clouds: [["cl_far", 100, 1.2]], light: "lagoon", moon: [200, 96], floor: 322, hy: 200, mist: "#6f97e6", motes: "#bfe6ff", mirror: [230, 306], pools: [[62, 350, 208, 80]] },
  // poster = empty sheet for the face and the reward, anvil = middle of its top (the hammer hits here), fire = middle of the mouth of the furnace.
  // forge_anvil.webp / forge_anvil_2x.webp = the anvil alone: smith, then this layer, and he stands behind the anvil
  forge: { sky: "sky_dusk", clouds: [["cl_far", 104, 1.2]], light: "forge", floor: 322, hy: 200, mist: "#7d78dc", motes: "#9fdcff", poster: [72.4, 50.6, 45.1, 60.1], anvil: [229, 245.6], fire: [226.6, 223], over: "forge_anvil" },
  // screens = empty glass [x, y, w, h]: the big one first, then four on the left (top to bottom) and four on the right
  airship_deck: { sky: "sky_dusk", clouds: [], light: "airship_deck", floor: 322, hy: 200, mist: "#22409c", motes: "#a9ecff", screens: [[64.6, 68.4, 140.8, 74], [23.4, 79.7, 35.8, 25.7], [23.4, 111.3, 35.8, 25.7], [23.4, 143, 35.8, 25.7], [23.4, 174.6, 35.8, 25.7], [210.8, 79.7, 35.8, 25.7], [210.8, 111.3, 35.8, 25.7], [210.8, 143, 35.8, 25.7], [210.8, 174.6, 35.8, 25.7]], wheel: [225, 219] },
  // top = the highest point of the hill, tent = middle of its lit entrance, table = middle of its top (17 px per metre up there: a man is 30 px high), foot = left and right end of the hill at row 225
  hill: { sky: "sky_dusk", clouds: [["cl_far", 100, 1.2]], light: "hill", moon: [200, 96], floor: 322, hy: 200, mist: "#5f8ade", motes: "#bfe6ff", top: [124.5, 89.8], tent: [112.5, 55.2], table: [169, 74.5], foot: [-3, 252] },
  // order: sky_storm, bolt, jungle_night, the walking beast, jungle_night_mid (trees and bushes nearer than 15 m), heroes, rain, jungle_night_fg.
  // gap = the empty sky between the trees for the bolt and for the beast [x, y, w, h]
  jungle_night: { sky: "sky_storm", clouds: [], light: "jungle_night", floor: 322, hy: 200, mist: "#3f58c4", motes: "#9fc8ff", gap: [84, 14, 104, 196] },
  // rain = outline of the way out (the falling water: animate it inside, a paw may reach out of it), wall = clean wall for the shadow of the monster [x, y, w, h], puddle = outline of the mirror at the feet
  cave: { sky: "sky_storm", clouds: [], light: "cave", floor: 322, hy: 200, mist: "#2c46b0", motes: "#a9c6ff", wall: [110, 82, 158, 170], rain: [[40, 112], [32, 126], [20, 136], [18, 161], [5, 180], [0, 202], [0, 240], [20, 248], [53, 268], [62, 258], [70, 261], [74, 268], [90, 268], [99, 254], [106, 250], [104, 235], [107, 212], [102, 189], [105, 176], [98, 160], [101, 152], [100, 138], [92, 130], [88, 120], [80, 112], [60, 112]], puddle: [[28, 352], [35, 360], [76, 364], [176, 365], [208, 358], [233, 358], [257, 349], [264, 344], [244, 336], [220, 332], [98, 330], [38, 336], [31, 342]] },
  // tent = everything in its place. For a tent that rolls: tent_empty (no table, no lamp), its bolt, then tent_table and tent_lamp (whole frames, transparent) moved by the engine; tent_lamp_em = halo of the lamp, moves with it.
  // tent_em and tent_empty_em are NOT a lamp flicker: it is the cloth lit by a bolt from outside, draw it with "lighter" for 2-3 frames (alpha 1 = full flash) and keep it at 0 otherwise.
  // way = the way out, there the sky of the engine is seen; lamp = middle of its fire, lampfoot, table = middle of the front edge of the top, tablefoot; map = the island on the board [x, y, w, h]
  tent: { sky: "sky_storm", clouds: [], light: "tent", floor: 322, hy: 200, mist: "#2f42a4", motes: "#a9d2ff", empty: "tent_empty", way: [88, 150, 54, 122], lamp: [65.9, 150.3], lampfoot: [46.5, 302.3], table: [225.4, 243.1], tablefoot: [221.3, 299.7], map: [179, 197, 78, 43] },
  // order: sky_storm, bolt, glade, beast_lie or beast_up, glade_mid (roots, stump, mud nearer than 8.6 m), heroes, rain, glade_fg. print = the hand of the beast in the mud, full of water [x, y, w, h]
  glade: { sky: "sky_storm", clouds: [], light: "glade", floor: 322, hy: 200, mist: "#3f58c4", motes: "#9fc8ff", print: [52, 350, 172, 86], roots: [66, 226], stump: [240, 224] },
  // screen = empty glass of the strength above the bed, higher than the heads of standing heroes [x, y, w, h]; window = its two panes are transparent: rain and snow of the engine go behind the picture, clip them to this box.
  // The sick one: ward (the blanket is turned back), then his head at pillow (lying, face up, crown to the left, size x0.75 of a hero on the floor line), then ward_sick.webp (whole frame, transparent: the blanket over the body, the rail), then the visitors.
  // table = middle of the front edge of the bedside table, seat = middle of the seat of the chair in the corner, drip = the bag, foot = the end of the bed (somebody may lean on it)
  ward: { sky: "sky_dusk", clouds: [], light: "ward", floor: 322, hy: 200, mist: "#2c4cb0", motes: "#b4d8ff", screen: [57, 97, 76, 40], window: [174.3, 131.4, 64.8, 82.4], pillow: [44.3, 240], sick: "ward_sick", table: [184.6, 241.4], seat: [252.3, 261.2], drip: [46.5, 187], foot: [167, 246] },
  ward_r: { sky: "sky_dusk", clouds: [], light: "ward", floor: 322, hy: 200, mist: "#2c4cb0", motes: "#b4d8ff", window: [174.3, 131.4, 64.8, 82.4], pillow: [44.3, 240], sick: "ward_sick", table: [184.6, 241.4], seat: [252.3, 261.2], drip: [46.5, 187], foot: [167, 246] },   // the wall over the bed is empty: the round device hangs there (s1e19)
  // hill_top = on the top of the hill, at the table (the scene with the backpack): hill from afar, hill_top close by, both evening. table = middle of its top (the left half is taken by rolls of maps, the rest is free for the backpack),
  // lamp = its fire, way = the lit way into the tent [x, y, w, h], flag = the upper corner at the pole
  hill_top: { sky: "sky_dusk", clouds: [["cl_far", 100, 1.2]], light: "hill_top", moon: [200, 96], floor: 322, hy: 200, mist: "#5f8ade", motes: "#bfe6ff", table: [222, 239], lamp: [238.9, 161.2], way: [0, 163, 69.5, 113.7], flag: [28, 57] },
  // hill_burnt = the same frame after the blast: a white flash hides the change. The turf is torn off, under it is fur. fires = feet of the blue flames, fur = the bare patch where the beast can breathe (move this box up and down by 1-2 px) [x, y, w, h]
  hill_burnt: { sky: "sky_dusk", clouds: [["cl_far", 100, 1.2]], light: "hill_burnt", moon: [200, 96], floor: 322, hy: 200, mist: "#4a4cb4", motes: "#8fd8ff", fires: [[159, 220], [212, 293]], fur: [0, 285, 270, 195] },
});
// ---- the hill beast. All pictures are transparent whole frames with a _2x twin; px below are for the 1x picture
// <picture>_em = glow of its eyes alone (beast_up, beast_up_open, beast_lie_half, beast_lie_open, beast_eye_half, beast_eye_open): draw it with "lighter" and let it breathe; beast_pupil goes over the glow
globalThis.BEAST = {
  // lies dead, 270x480, the same camera as glade: sky_storm, glade, this at 0,0, glade_mid, heroes. The eye opens by swapping img -> half -> open (only the lid differs), at = middle of the eye
  lie: { img: "beast_lie", half: "beast_lie_half", open: "beast_lie_open", at: [135, 113.1] },
  // stands, seen to the waist, 450x480; its lower edge must be hidden by a _mid layer or by the frame. img = the eye on the forehead shut, two small eyes burn; open = the big eye is open, the small ones are dark.
  // tent = the tent of the headquarters with its red flag on the right shoulder: the same frame, drawn over img or open; rock it by 2-4 degrees round tentAt. at = middle of the eye on the forehead.
  // tried places [scale, x, y of the left upper corner]: jungle_night (between the place and jungle_night_mid), glade (between the place and glade_mid)
  up: { img: "beast_up", open: "beast_up_open", tent: "beast_up_tent", w: 450, h: 480, at: [225, 106.3], tentAt: [325, 197], in: { jungle_night: [0.62, -3.5, 4.1], glade: [0.95, -79, -9] } },
  // fist from above, 270x480, the arm goes up out of the frame: slide the picture down from y = -350. fist = its middle, low = the lowest point of the fingers. Turned by 90 degrees it reaches into the cave from the left
  hand: { img: "beast_hand", fist: [135, 262], low: [135, 347] },
  // the eye close up, 270x480: shut -> half -> open; the pupil is apart (beast_pupil, the same frame): draw it inside clipHalf or clipOpen, shift it by up to 14 px to look aside, squeeze it across to 0.4-1 round at. iris = radius of the ice
  eye: { shut: "beast_eye_shut", half: "beast_eye_half", open: "beast_eye_open", pupil: "beast_pupil", at: [135, 225.6], iris: 56.9,
    clipHalf: [[31, 232], [75, 232], [100, 233.5], [135, 233.5], [170, 232.5], [200, 231.5], [230, 228], [252, 224], [220, 242], [200, 249], [170, 259.5], [135, 263], [100, 259], [75, 251.5], [50, 242]],
    clipOpen: [[31, 222], [50, 200], [75, 188], [100, 183], [135, 181.5], [170, 185.5], [200, 197], [230, 213], [253, 227], [230, 235], [200, 247.5], [170, 261], [135, 265], [100, 262.5], [75, 256], [50, 242]] },
};
}
