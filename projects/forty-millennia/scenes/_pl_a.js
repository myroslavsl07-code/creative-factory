/* places of the fork: room, gym, ring, corridor. LIGHT entries are matched to the lights of the renders */
{
const CORR = { door: [103, 151, 64, 112], hole: [153, 205], slit: [104, 262, 62, 3], signs: [[10, 79, 49, 24], [211, 79, 49, 24], [42, 110, 36, 17], [191, 110, 36, 17], [60, 128, 29, 14], [180, 128, 29, 14]] };
Object.assign(LIGHT, {
  corridor: { x: 0.0, y: -0.9, amb: ["#a9bdf0", "#4a58ac"], rim: [{ c: "#cfe9ff", x: 0.45, y: -0.88, w: 4.6, a: 0.85 }, { c: "#b6dcff", x: -0.5, y: -0.86, w: 4.2, a: 0.7 }], fill: { c: "#7fd6ff", a: 0.10, h: 150 }, ink: "#060818" },
  corridor_open: { x: 0.0, y: -0.4, amb: ["#b2c6f4", "#6f86d0"], rim: [{ c: "#eefaff", x: 0.8, y: -0.35, w: 7.2, a: 1 }, { c: "#eefaff", x: -0.8, y: -0.35, w: 7.2, a: 1 }], fill: { c: "#a9e6ff", a: 0.18, h: 260 }, ink: "#060818" },
  gym: { x: -0.35, y: -0.85, amb: ["#ccdafc", "#8290cc"], rim: [{ c: "#eaf4ff", x: -0.5, y: -0.85, w: 5.4, a: 0.95 }, { c: "#6f8dff", x: 0.9, y: -0.2, w: 3.2, a: 0.45 }], ink: "#070920" },
  ring: { x: 0.05, y: -0.97, amb: ["#cddcff", "#5c6cb8"], rim: [{ c: "#e8f6ff", x: 0.55, y: -0.85, w: 5.6, a: 0.95 }, { c: "#d9efff", x: -0.55, y: -0.85, w: 5.0, a: 0.85 }, { c: "#7a5cff", x: -0.95, y: 0.1, w: 2.8, a: 0.4 }], ink: "#060818" },
  school_hall: { x: -0.75, y: -0.55, amb: ["#bccdfb", "#6a79c2"], rim: [{ c: "#e6f2ff", x: -0.85, y: -0.5, w: 5.8, a: 1 }, { c: "#7f8cff", x: 0.9, y: -0.3, w: 3.0, a: 0.45 }], ink: "#070920" },
  canteen: { x: 0.1, y: -0.95, amb: ["#c2d2fc", "#6b7ac2"], rim: [{ c: "#e4f3ff", x: 0.5, y: -0.86, w: 5.2, a: 0.95 }, { c: "#9fc2ff", x: -0.7, y: -0.6, w: 3.8, a: 0.6 }], ink: "#070920" },
  stairs: { x: -0.1, y: -0.9, amb: ["#c6d5fd", "#7282c8"], rim: [{ c: "#e6f2ff", x: -0.6, y: -0.8, w: 5.0, a: 0.9 }, { c: "#bfe2ff", x: 0.85, y: -0.35, w: 4.0, a: 0.7 }], ink: "#070920" },
  stairs_hole: { x: 0.0, y: -0.95, amb: ["#b9caf9", "#5f70bb"], rim: [{ c: "#e6f7ff", x: -0.35, y: -0.92, w: 6.0, a: 1 }, { c: "#bfe2ff", x: 0.85, y: -0.4, w: 4.2, a: 0.75 }], ink: "#060818" },
  street_day: { x: -0.5, y: -0.85, amb: ["#f4f8ff", "#a9bae8"], rim: [{ c: "#ffffff", x: -0.72, y: -0.7, w: 4.8, a: 0.95 }, { c: "#8fb4f4", x: 0.95, y: -0.1, w: 3.2, a: 0.45 }], ink: "#0c1238" },
  mountain: { x: -0.4, y: -0.9, amb: ["#dbe6ff", "#8d9dd4"], rim: [{ c: "#f2f8ff", x: -0.6, y: -0.8, w: 4.8, a: 0.85 }, { c: "#a9c4f8", x: 0.9, y: -0.2, w: 3.0, a: 0.45 }], ink: "#0a1030" },
  machine: { x: 0.12, y: -0.9, amb: ["#a4b8f0", "#56639f"], rim: [{ c: "#c4f6ff", x: 0.45, y: -0.85, w: 6.2, a: 1 }, { c: "#9fe4ff", x: -0.6, y: -0.75, w: 5.2, a: 0.85 }], ink: "#050716" },
  warehouse: { x: 0.0, y: -0.95, amb: ["#c9d9ff", "#6474bc"], rim: [{ c: "#eaf6ff", x: 0.3, y: -0.95, w: 5.6, a: 0.95 }, { c: "#a9c6ff", x: -0.7, y: -0.6, w: 3.8, a: 0.6 }], ink: "#060818" },
  backyard: { x: 0.55, y: -0.85, amb: ["#bccbf8", "#6470b8"], rim: [{ c: "#e2f2ff", x: 0.75, y: -0.68, w: 5.6, a: 0.95 }, { c: "#7f8cff", x: -0.9, y: -0.35, w: 3.2, a: 0.5 }], ink: "#070920" },
  restaurant: { x: -0.2, y: -0.9, amb: ["#d2e0ff", "#7f90d0"], rim: [{ c: "#f0f9ff", x: -0.45, y: -0.88, w: 5.4, a: 0.95 }, { c: "#7fb4ff", x: 0.9, y: -0.3, w: 3.6, a: 0.6 }], ink: "#070920" },
  street: { x: 0.6, y: -0.8, amb: ["#b9c8f6", "#6c78c0"], rim: [{ c: "#dff0ff", x: 0.8, y: -0.62, w: 5.4, a: 0.95 }, { c: "#6fdcff", x: -0.9, y: -0.3, w: 3.4, a: 0.55 }], ink: "#070920" },
  room: { x: 0.7, y: -0.6, amb: ["#c4d4fa", "#7480c4"], rim: [{ c: "#e2f1ff", x: 0.85, y: -0.5, w: 5.2, a: 0.95 }, { c: "#5fd8f2", x: -0.6, y: -0.8, w: 3.4, a: 0.5 }], ink: "#070920" },
});
Object.assign(PLACES, {
  // door = the iron door [x, y, w, h], hole = its keyhole, slit = light under it, signs = plates over the side doors (near -> far: left, right)
  corridor: { sky: "sky_dusk", clouds: [], light: "corridor", floor: 322, hy: 200, mist: "#141f5c", motes: "#7fb6ff", ...CORR },
  corridor_broken: { sky: "sky_dusk", clouds: [], light: "corridor", floor: 322, hy: 200, mist: "#141f5c", motes: "#7fb6ff", ...CORR },
  corridor_open: { sky: "sky_dusk", clouds: [], light: "corridor_open", floor: 322, hy: 200, mist: "#5f86d8", motes: "#e2f6ff", ...CORR },
  corridor_broken_open: { sky: "sky_dusk", clouds: [], light: "corridor_open", floor: 322, hy: 200, mist: "#5f86d8", motes: "#e2f6ff", ...CORR },
  gym: { sky: "sky_dusk", clouds: [], light: "gym", floor: 322, hy: 200, mist: "#4a66b4", motes: "#cfe4ff", gauge: [230.8, 133.1, 23.2] },
  gym_after: { sky: "sky_dusk", clouds: [], light: "gym", floor: 322, hy: 200, mist: "#4a66b4", motes: "#cfe4ff", gauge: [230.8, 133.1, 23.2] },   // the steel plate is torn off the machine   // gauge: middle and radius of the empty glass on the machine
  // live crowd: ring -> crowd -> mid (ropes, posts, canvas) -> heroes -> ring_fg. screen = empty glass [x, y, w, h]
  ring: { sky: "sky_dusk", clouds: [], light: "ring", floor: 322, hy: 200, mist: "#22307c", motes: "#cfeaff", mid: "ring_mid", screen: [65, 62, 140, 54] },
  // school_hall: the windows are holes, the sky is seen through them. windows = their corners [left-top x, y, right-top, right-bottom, left-bottom], near -> far: draw flashes there
  school_hall: { sky: "sky_dusk", clouds: [], light: "school_hall", floor: 322, hy: 200, mist: "#3f5cc0", motes: "#cfe4ff",
    windows: [[8.8, 66.2, 33.9, 92.8, 33.9, 235.2, 8.8, 243.9], [37.7, 96.8, 53.3, 113.4, 53.3, 228.4, 37.7, 233.9], [55.8, 116, 66.5, 127.4, 66.5, 223.8, 55.8, 227.6], [68.3, 129.2, 76, 137.5, 76, 220.5, 68.3, 223.2], [77.3, 138.8, 83.2, 145.1, 83.2, 218, 77.3, 220.1]] },
  // canteen: order canteen -> (who sits at the table: feet hidden by the cloth, scale about 0.8, feet row 300) -> canteen_mid (only the table) -> heroes. table = its box [x, y, w, h], dome = middle of the base and radius for the blue dome, board = empty dark glass, windows as in school_hall
  canteen: { sky: "sky_dusk", clouds: [["cl_far", 108, 1.2]], light: "canteen", floor: 322, hy: 200, mist: "#3550b4", motes: "#cfe4ff", mid: "canteen_mid", table: [69, 227, 135, 83], dome: [135, 309, 112], board: [174, 126, 96, 27], windows: [[14, 133, 54, 133, 54, 206, 14, 206], [68, 133, 109, 133, 109, 206, 68, 206]] },
  // stairs: screen = the empty glass of the board [x, y, w, h], windows = [x0, y0, x1, y1] left, middle, right (holes, the sky is seen through them), steps = lowest and highest row of the stairs
  stairs: { sky: "sky_dusk", clouds: [["cl_far", 108, 1.2]], light: "stairs", floor: 322, hy: 200, mist: "#4a68c8", motes: "#cfe4ff", screen: [161, 76, 91, 38], windows: [[52, 108, 89, 172], [111, 97, 159, 172], [181, 108, 218, 172]], steps: [292, 175] },
  // stairs_hole: the same from episode 11. hole = middle and radii of the hole in the dome, hatch = the lit hatch of the airship in it [x, y]
  stairs_hole: { sky: "sky_dusk", clouds: [["cl_far", 108, 1.2]], light: "stairs_hole", floor: 322, hy: 200, mist: "#4a68c8", motes: "#d9f0ff", screen: [161, 76, 91, 38], windows: [[52, 108, 89, 172], [111, 97, 159, 172], [181, 108, 218, 172]], steps: [292, 175], hole: [112, 36, 66, 37], hatch: [109, 35] },
  // street_day: the same street, same camera, by day. Sky and clouds are the ones of the place school
  street_day: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "street_day", floor: 322, hy: 200, w: 450, mist: "#cfe2ff", motes: "#ffffff", house_win: [88, 42, 66, 60] },
  // mountain: the same mountain now, same point of view as machine. kiosk = stall with plush hammers [x, y, w, h]
  mountain: { sky: "sky_dusk", clouds: [], light: "mountain", floor: 322, hy: 200, mist: "#a9c4f4", motes: "#dcebff", kiosk: [160, 50, 110, 250] },
  // machine: order machine -> machine_mid (only the kneeling people, own layer) -> rain -> heroes -> machine_fg. No rain in the picture itself: draw it over. core = the burning middle [x, y, r]
  machine: { sky: "sky_dusk", clouds: [], light: "machine", floor: 322, hy: 200, mist: "#3f63c0", motes: "#a9e8ff", mid: "machine_mid", core: [150, 84, 15], rain: true },
  // warehouse: lamp = the big lamp [x, y]
  warehouse: { sky: "sky_dusk", clouds: [], light: "warehouse", floor: 322, hy: 200, mist: "#2f4a9c", motes: "#cfe4ff", lamp: [131, 74] },
  // backyard: poster = the sheet ОТБОР [x, y, w, h], lamp = its lamp [x, y]
  backyard: { sky: "sky_dusk", clouds: [["cl_far", 96, 1.2]], light: "backyard", moon: [200, 96], floor: 322, hy: 200, mist: "#3f5cb4", motes: "#a9d4ff", poster: [198, 130, 65, 88], lamp: [237, 105] },
  // restaurant: heap = the mountain of seafood on the table [x, y, w, h]
  restaurant: { sky: "sky_dusk", clouds: [], light: "restaurant", floor: 322, hy: 200, mist: "#4f74cc", motes: "#e2f4ff", heap: [148, 92, 122, 152], guests: [[20, 296, 0.19, 1, "umbrella", 238], [57, 297, 0.19, -1, "waiter", 239], [99, 266, 0.14, -1, "aunt_mei", 228]] },
  restaurant_after: { sky: "sky_dusk", clouds: [], light: "restaurant", floor: 322, hy: 200, mist: "#4f74cc", motes: "#e2f4ff", heap: [148, 92, 122, 152], guests: [[20, 296, 0.19, 1, "umbrella", 238], [57, 297, 0.19, -1, "waiter", 239], [99, 266, 0.14, -1, "aunt_mei", 228]] },   // the octopus has gone from the heap, broken ice on the cloth
  // street: 450 wide, pan from Li Yao's house (cam -90) to the level crossing (cam 90); house_win = his window [x, y, w, h] in px of the 450 picture
  street: { sky: "sky_dusk", clouds: [["cl_far", 108, 1.2]], light: "street", moon: [200, 96], floor: 322, hy: 200, w: 450, mist: "#5f86d8", motes: "#9fe4ff", house_win: [88, 42, 66, 60] },
  room: { sky: "sky_dusk", clouds: [], light: "room", floor: 322, hy: 200, mist: "#2f4a9c", motes: "#a9ecff" },
});
}
