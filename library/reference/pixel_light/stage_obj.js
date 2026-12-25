// stage_obj.js — OBJECTS + LIGHT layer of stage.html (layer "obj"). Props are drawn in daylight colours, then stNight() lays the night over
// everything (deep blue veil with soft holes at the lights, warm cast, fog, vignette) and stEmit() draws what glows (bulbs, card light, strip).
// stObj(t,P,Q,layer) layer: "back" (behind actors) | "mid" (the lobby counter: in front of an actor with z:"back") | "front" (in front of all).
// Params read from Q:
//   lights: {spot {x,y,r,k} one extra warm light (a lamp on a face), flicker 0..1 lamp flicker (default 0.12, corridor 0.5), darkness 0..1 (0 normal, 1 lights out; lamps fade by 1-darkness),
//            darkness_to, darkness_t (s), darkness_dur (s): ramp of darkness, lantern: "artem" (hand torch follows that actor)}
//   motel_out: car (default true), car_x (default 1000, the car faces left, its right end is at car_x). lobby: keys_missing [3] (key-board hooks with no key).
//   corridor: door plates are blank; numbers [".."] (optional) would write them.
//   lobby: card "clerk" (default: lies by the clerk) | "counter" | "gone"; card_t (s, the clerk slides it to the counter); card_gone_t (s, he takes it). The card carries a red hand-written mark, no digits.
//   room_door: door_from (start share of the opening, default 0), hand_t: Artem's arm reaches the handle (stage.html draws it).
//   road_night: car_x (-100), riders [{who, gone_t}] (heads in the car windows), speed / speed_to / speed_t / speed_dur (the car stops).
//   room_door: door_x (centre of the door, 640), door_open (0..1 = share of the door width that is open; with door_t: the end value, default 0.7),
//              door_t (s the door starts to move; use {word:}), door_dur (1.1 s); lock "off"|"red"|"green" (start state), lock_red_t / lock_green_t
//              (s or list of s: the card light turns red / green; later green wins), strip 0..1 (light under the closed door, default 0.9),
//              twitch [s,...] (the strip is crossed by a shadow for 0.6 s: someone moves inside), number "12" (plate over the door, optional).
//              Inside the opened door: a dark room, a bottle on the floor, the bathroom doorway with its light strip, the toe of a big work boot
//              by the bathroom door.
//   road_night: speed (px/s), headlights drawn on the car.
const WB = FY - 30; // wall base of interiors

function darkness(t, Q) { const L = Q.lights || {}; let d = L.darkness || 0; if (L.darkness_to !== undefined) d = lerp(d, L.darkness_to, smooth((t - (L.darkness_t || 0)) / (L.darkness_dur || 1.2))); return clamp(d); }
function lampK(t, Q, seed, P) { const L = Q.lights || {}; const f = L.flicker === undefined ? (P === "corridor" || P === "room_door" ? 0.5 : 0.12) : L.flicker; return flick(t, seed, f) * (1 - darkness(t, Q)); }
function doorOpenAt(t, Q) { if (Q.door_t !== undefined) return lerp(Q.door_from || 0, Q.door_open === undefined ? 0.7 : Q.door_open, smooth((t - Q.door_t) / (Q.door_dur || 1.1))); return clamp(Q.door_open || 0); }
function handlePos(t, Q) { const d = doorRect(Q), f = doorOpenAt(t, Q), sw = d.w * (1 - f); return { x: d.x + sw - 1.9 * DU, y: d.y + d.h * 0.48 + 0.7 * DU }; }
function lockState(t, Q) {
  const gr = tlist(Q.lock_green_t).filter((x) => t >= x), rd = tlist(Q.lock_red_t).filter((x) => t >= x);
  const ev = gr.length ? Math.max(...gr) : rd.length ? Math.max(...rd) : null;
  const c = gr.length ? "green" : rd.length ? "red" : (Q.lock || "off");
  return { c, pulse: ev === null ? 0 : Math.exp(-(t - ev) * 3) };
}
const DK = 1.12, DW = Math.round(198 * DK), DH = Math.round(450 * DK), DU = 10; // the door is drawn at 1.12x of the interior's design size 198 x 450
const doorRect = (Q) => { const dx = Q.door_x === undefined ? 640 : Q.door_x; return { x: dx - DW / 2, y: WB + 12 - DH, w: DW, h: DH }; };

// ---------------------------------------------------------------- props
function drawCar(x, gy, u, dir, o) {
  g.save(); g.translate(x, 0); g.scale(dir, 1);
  const R = (ux, uy, uw, uh, c) => blk(ux * u, gy - (uy + uh) * u, uw * u, uh * u, c);
  const body = "#2c3556", cab = "#232b48", win = "#10162c", rim = "#7d8cc4";
  R(0, 3, 60, 8, body); R(44, 11, 16, 1, body); R(0, 11, 8, 1, body);
  R(10, 11, 38, 2, cab); R(12, 13, 34, 3, cab); R(15, 16, 28, 3, cab); R(17, 19, 24, 2, cab);
  R(14, 12, 14, 6, win); R(30, 12, 15, 6, win); R(17, 18, 22, 1, win);
  R(16, 21, 24, 0.5, rim); R(0, 10.5, 60, 0.5, rim);
  R(-1, 3, 2, 4, "#161b30"); R(59, 3, 2, 4, "#161b30");
  for (const cx of [11, 49]) { pxDisc(cx * u, gy - 4 * u, 5 * u, "#0a0d1a", u); pxDisc(cx * u, gy - 4 * u, 2.6 * u, "#3a4366", u); pxDisc(cx * u, gy - 4 * u, 1 * u, "#0a0d1a", u); }
  R(1, 7, 3, 2, o && o.head ? "#f2e8b0" : "#3a3a48"); R(57, 7, 3, 2, o && o.head ? "#f2e8b0" : "#4a4a5c");
  if (!(o && o.head)) R(0, 7, 2, 2, "#d2463c");
  g.restore();
}
function wallLamp(x, y) { blk(x - 6, y - 36, 12, 24, "#1c1a22"); blk(x - 18, y - 12, 36, 6, "#2a2630"); blk(x - 12, y - 6, 24, 36, "#e8c27a"); blk(x - 12, y + 24, 24, 6, "#1c1a22"); blk(x - 18, y - 6, 6, 36, "#1c1a22"); blk(x + 12, y - 6, 6, 36, "#1c1a22"); }
function ceilLamp(x, y) { blk(x - 54, y, 108, 12, "#201c22"); blk(x - 30, y + 12, 60, 12, "#2c262c"); blk(x - 24, y + 24, 48, 6, "#e8d49a"); }
function doorSlab(x, y, w, h, u, col, panel, knobSide) {
  blk(x, y, w, h, col); blk(x, y, w, u, panel); blk(x, y + h - u, w, u, panel); blk(x, y, u * 0.7, h, panel); blk(x + w - u * 0.7, y, u * 0.7, h, panel);
  const pw = w - 5 * u, ph = h * 0.34; if (pw > 4) { blk(x + 2.5 * u, y + 3 * u, pw, ph, panel); blk(x + 2.5 * u + u * 0.6, y + 3 * u + u * 0.6, pw - 1.2 * u, ph - 1.2 * u, col); blk(x + 2.5 * u, y + h * 0.5, pw, h * 0.4, panel); blk(x + 2.5 * u + u * 0.6, y + h * 0.5 + u * 0.6, pw - 1.2 * u, h * 0.4 - 1.2 * u, col); }
  if (knobSide) { // a lever handle on a backplate (visible; Artem's hand closes round its end)
    const hy = y + h * 0.48 + 0.7 * u, ex = x + w - 1.9 * u; // same point as handlePos()
    blk(ex - 1.3 * u, hy - 3.2 * u, 2.6 * u, 6.4 * u, "#8a7340"); blk(ex - 0.9 * u, hy - 2.8 * u, 1.8 * u, 5.6 * u, "#b79a58"); // backplate
    blk(ex - 6.5 * u, hy - 0.9 * u, 6.8 * u, 1.8 * u, "#d8bd72"); blk(ex - 6.5 * u, hy + 0.5 * u, 6.8 * u, 0.5 * u, "#8a7340"); blk(ex - 6.5 * u, hy - 0.9 * u, 6.8 * u, 0.4 * u, "#f0dc9c"); // lever bar
  }
}

const CARU = 12, CARY = 1470, carX = (Q) => Q.car_x === undefined ? -100 : Q.car_x;
// the car of road_night (side view, 720 x 252 px, facing right) with the riders' heads in its windows; a rider leaves the window at gone_t (fades)
function objRoad(t, Q) {
  const cx = carX(Q);
  drawCar(cx, CARY, CARU, 1, { head: true });
  for (const r of (Q.riders || [])) {
    const al = r.gone_t === undefined ? 1 : 1 - smooth((t - r.gone_t) / 0.4); if (al <= 0) continue;
    const ux = r.who === "artem" ? 36 : 22; g.save(); g.globalAlpha = al; g.beginPath(); g.rect(cx + 14 * CARU, CARY - 18 * CARU, 31 * CARU, 6 * CARU); g.clip();
    sprite(g, r.who, cx + ux * CARU - 12 * 3.5, CARY - 18 * CARU + 8, 3.5, false, 28, 16, 24, 18); g.restore();
  }
  // dark glass over the heads
  blk(cx + 14 * CARU, CARY - 18 * CARU, 31 * CARU, 6 * CARU, "rgba(8,12,30,0.35)");
}
function objMotel(t, Q, layer) {
  if (layer === "back") {
    const d = motelDoor(); wallLamp(d.x, d.top - 100);
    blk(d.x - 66, d.top - 6, 132, 12, "#2a1c14"); // lintel over the door
    blk(d.x - 70, FY - 14, 140, 14, "#2a2833"); // doorstep
    pineTree(790, FY + 40, 4, "#04050f", 0.9);
    if (Q.car !== false) drawCar(Q.car_x === undefined ? 1000 : Q.car_x, FY - 2, 6, -1, {});
  }

}
function objLobby(t, Q, layer) {
  const CT = FY - 170, CX = 560;
  if (layer === "back") {
    // key board on the wall
    const bx = 700, by = FY - 650; blk(bx, by, 264, 186, "#241912"); blk(bx + 9, by + 9, 246, 168, "#3a2a1e");
    const miss = Q.keys_missing || [3];
    for (let r = 0; r < 2; r++) for (let i = 0; i < 5; i++) { const hx = bx + 30 + i * 48, hy = by + 36 + r * 78; blk(hx, hy, 12, 12, "#8a7a52"); if (!miss.includes(r * 5 + i)) { blk(hx + 1, hy + 12, 9, 24, "#a8884a"); blk(hx - 6, hy + 36, 24, 18, "#6f6048"); } }
    // hanging bulb
    blk(757, 0, 6, 590, "#15131a"); blk(736, 590, 48, 18, "#26202a"); blk(742, 608, 36, 6, "#26202a"); blk(742, 614, 36, 30, "#e8c27a");
    // a framed notice on the left wall
    blk(180, 560, 90, 120, "#1c1713"); blk(192, 572, 66, 96, "#8d8f7a");
    for (let i = 0; i < 5; i++) blk(198, 584 + i * 16, 54 - (i % 3) * 8, 5, "#4a4a42");
  }
  if (layer === "mid") {
    blk(CX, CT, FW - CX, 24, "#6a4a34"); blk(CX, CT, FW - CX, 6, "#8a6446"); // top
    blk(CX, CT + 24, FW - CX, FY + 50 - CT - 24, "#3a281e");
    blk(CX, CT + 24, 12, FY + 50 - CT - 24, "#2a1c14");
    for (let x = CX + 36; x < FW; x += 150) { blk(x, CT + 54, 114, FY + 20 - CT - 54, "#2d2018"); blk(x + 9, CT + 63, 96, FY - 4 - CT - 54, "#3d2b20"); }
    blk(CX, FY + 50 - 12, FW - CX, 12, "#1a110c");
    // bell
    blk(636, CT - 9, 54, 9, "#6b5a2c"); blk(648, CT - 30, 30, 21, "#b8923a"); blk(657, CT - 39, 12, 9, "#8c6d28"); blk(654, CT - 27, 6, 12, "#e0c070");
    // old monitor + paper
    blk(900, CT - 12, 150, 12, "#1d1b22"); blk(948, CT - 36, 54, 24, "#1d1b22"); blk(906, CT - 168, 138, 126, "#24222a"); blk(918, CT - 156, 114, 96, "#16352f");
    // the key card with the written mark (no digits)
    const cs = Q.card === undefined ? "clerk" : Q.card; let cxp = cs === "counter" ? 640 : 790, show = cs !== "gone";
    if (Q.card_t !== undefined) { cxp = lerp(790, 640, smooth((t - Q.card_t) / 0.7)); show = true; }
    if (Q.card_gone_t !== undefined && t >= Q.card_gone_t) show = false;
    if (show) { blk(cxp, CT - 12, 66, 12, "#d8d4c0"); blk(cxp + 6, CT - 8, 28, 3, "#a22a2a"); blk(cxp + 12, CT - 5, 6, 3, "#a22a2a"); blk(cxp + 30, CT - 5, 20, 3, "#a22a2a"); }
  }
}
function objCorridor(t, Q, layer, P) {
  const nums = Q.numbers || []; // door plates are blank unless numbers are given
  if (layer === "back") {
    for (const lx of [200, 560, 900]) ceilLamp(lx, 460);
    if (P === "corridor") [0, 1, 2, 3].forEach((i) => { const n = nums[i];
      const cx = 150 + i * 270, w = 18 * U, h = 52 * U, y = WB - h;
      blk(cx - w / 2 - 12, y - 12, w + 24, h + 12, "#17110f");
      doorSlab(cx - w / 2, y, w, h, U, "#52331f", "#2e1c12", 1);
      const pw = n ? digitsW(n, 4) + 24 : 72; blk(cx - pw / 2, y - 66, pw, 44, "#8d7c4e"); blk(cx - pw / 2 + 6, y - 60, pw - 12, 32, "#7a6a42"); if (n) digits(n, cx - digitsW(n, 4) / 2, y - 56, 4, "#241912");
    });
  }
}
function interiorRoom(Q, d) { // the dark room seen through the opened door, in the opening rect d (design size 198 x 450; the gap is its right part)
  const X = (lx) => d.x + lx, Y0 = d.y, BOT = d.y + d.h, FL = BOT - 161; // FL: the far-wall base (= the floor edge line BOT-166 drawn below): the boot stands there, deep in the room, so it reads above the caption band
  blk(d.x, d.y, d.w, d.h, "#0a0c18");
  vgrad(d.x, BOT - 160, d.w, 160, [[0, "#10132a"], [1, "#1c2240"]]); // dark floor
  blk(d.x, BOT - 166, d.w, 6, "#1c2038");
  // bathroom doorway with a strip of light
  vgrad(X(140), Y0 + 54, 38, FL - Y0 - 54, [[0, "#a9c2c6"], [0.6, "#d6ecee"], [1, "#f6fbf6"]]);
  blk(X(134), Y0 + 54, 6, FL - Y0 - 54, "#0b0c14"); blk(X(134), Y0 + 48, 54, 6, "#0b0c14");
  blk(X(178), Y0 + 54, 20, FL - Y0 - 54, "#0f0f18"); blk(X(178), Y0 + 54, 4, FL - Y0 - 54, "#2e3050"); // the bathroom door swung into the room
  // the lit strip on the floor: a bright wedge widening toward the viewer (the floor is dark around it)
  g.save(); g.beginPath(); g.moveTo(X(140), FL); g.lineTo(X(178), FL); g.lineTo(X(206), BOT); g.lineTo(X(52), BOT); g.closePath(); g.clip();
  [["rgba(222,242,244,0.75)", 0, 40], ["rgba(200,228,232,0.58)", 40, 80], ["rgba(170,205,214,0.45)", 80, 120], ["rgba(150,190,200,0.36)", 120, 200]].forEach(([c, a0, a1]) => { g.fillStyle = c; g.fillRect(X(40), FL + a0 * (BOT - FL) / 161, 180, (a1 - a0) * (BOT - FL) / 161 + 1); });
  g.restore();
  // a work boot STANDS on the floor in front of the bathroom light, toe to the left: a drawn pixel sprite (u = 3.4 local px), shaft going up into the dark, laces on the front, thick sole + heel, rim light on the
  // edge facing the bathroom; its long shadow falls toward the viewer inside the lit strip
  g.save(); g.fillStyle = "rgba(8,5,12,0.8)"; g.beginPath(); g.moveTo(X(108), FL + 147); g.lineTo(X(192), FL + 147); g.lineTo(X(206), FL + 161); g.lineTo(X(96), FL + 161); g.closePath(); g.fill(); g.restore();
  const BOOT = [ // 31 x 33 px, toe at the left. o outline, b leather, B lit leather, d dark, s sole, l laces, c welt, r rim light, m mud
    "..................oooooooooooo.", ".................oddddddddddddo.", ".................obbbbbbbbbbbbro", ".................obbBBbbbbbbbbrr", ".................oblbbbbbbbbbbbr", ".................obbllbbbbbbbbbr", ".................oblbbbbbbbbbbbr",
    ".................obbllbbbbbbbbbr", ".................oblbbbbbbbbbbbr", "................obbbllbbbbbbbbbr", "................obbblbbbbbbbbbbr", "...............obbbbllbbbbbbbbbr", "...............obBbbbbbbbbbbbbbr", "..............obBBbbbbbbbbbbbbbr",
    ".............obBBBbbbbbbbbbbbbbr", "............obBBBBbbbbbbbbbbbbbbr", "..........ooobBBBbbbbbbbmbbbbbbbr", ".........obBBBbbbbbbbbbbbbbbbbbbr", "........obBBBBbbbbbbbbbbbbbbbbbbr", ".......obBBBBbbbbbbbbbbbbbbbbbmbr", "......obBBBBbbbbbbbbbbbbbbbbbbbbr", "......obBBBbbbbbbbbbbbbbbbbbbbbbr",
    "......obBbbbbbbmmbbbbbbbbbbbbbbr", "......obbbbbbbbbbbbbbbbbbbbbbbbbr", "......occccccccccccccccccccccccr", "......osssssssssssssssssssssssor", "......ossssssssssssssssssssssssr", "......oooooooooooosssssssssssoor", "..................ossssssssssor", "...................oooooooooooo."];
  const BC = { o: "#14100c", b: "#7a4a28", B: "#a8703c", d: "#2a160a", s: "#241810", l: "#e6d4a0", c: "#c4904f", r: "#cfe6e8", m: "#4e321a" }, ub = 2.8, bx = X(100), by = FL + 147 - 29 * ub; // soles on the floor line (BOT - 14 local = the heroes' soles, world y ~1416-1450)
  BOOT.forEach((row, j) => { for (let i = 0; i < row.length; i++) { const ch = row[i]; if (ch === ".") continue; blk(bx + i * ub, by + j * ub, ub + 1.2, ub + 1.2, BC[ch]); } });
  // the beer bottle lies on its side in front of the boot, GREEN glass with a pale label, neck to the left
  g.save(); g.translate(X(34), FL + 152); g.scale(0.95, 0.95);
  blk(0, -12, 18, 7, "#2f7a45"); blk(14, -18, 56, 18, "#2f7a45"); blk(64, -16, 6, 14, "#27623a"); // neck, body, base
  blk(18, -16, 4, 14, "#6fd08a"); blk(30, -14, 22, 10, "#d8cfa0"); blk(34, -11, 12, 3, "#8a2a2a"); blk(14, -4, 56, 3, "#17402a"); // highlight, label, shadow side
  blk(-2, -13, 4, 9, "#7a7a66"); blk(14, -18, 56, 2, "#b6f0c6"); // cap, top rim light
  g.restore();
}
function objRoomDoor(t, Q, layer) {
  if (layer !== "back") return;
  const d = doorRect(Q), f = doorOpenAt(t, Q);
  // ceiling lamp over the door area
  for (const lx of [d.x - 140, d.x + d.w + 220]) ceilLamp(lx, 460);
  // frame
  blk(d.x - 24, d.y - 24, d.w + 48, d.h + 24, "#17110f");
  // interior (only when open)
  if (f > 0.003) { g.save(); g.beginPath(); g.rect(d.x, d.y, d.w, d.h); g.clip(); g.translate(d.x, d.y); g.scale(DK, DK); interiorRoom(Q, { x: 0, y: 0, w: 198, h: 450 }); g.restore(); }
  else blk(d.x, d.y, d.w, d.h, "#06070d");
  // the slab, hinged on the left: width shrinks as the door opens toward the viewer
  const sw = d.w * (1 - f);
  doorSlab(d.x, d.y, sw, d.h, DU, "#52331f", "#2e1c12", sw > 90 ? 1 : 0);
  if (f > 0.01) blk(d.x + sw - 6, d.y, 6, d.h, "#7a5a3c"); // lit edge of the open door
  if (Q.number) { const uu = 5, dw = digitsW(Q.number, uu), pw = dw + 30; blk(d.x + d.w / 2 - pw / 2, d.y - 100, pw, 56, "#8d7c4e"); digits(Q.number, d.x + d.w / 2 - dw / 2, d.y - 100 + 14, uu, "#241912"); }
  // card reader on the wall right of the door
  const px = d.x + d.w + 54, py = d.y + 150; blk(px, py, 66, 126, "#2a2832"); blk(px + 6, py + 6, 54, 114, "#3c3948"); blk(px + 21, py + 36, 24, 6, "#0a0a10"); blk(px + 18, py + 72, 30, 30, "#07070b");
}

function stObj(t, P, Q, layer) {
  if (layer === "back" && (P === "corridor" || P === "room_door" || P === "lobby")) { blk(0, FY - 4, FW, 3, "rgba(170,160,215,0.16)"); blk(0, FY - 1, FW, 40, "rgba(120,110,170,0.11)"); } // a lighter skirting line and a floor strip at the feet line: legs and boots read on the dark floor
  if (P === "motel_out") objMotel(t, Q, layer);
  else if (P === "lobby") objLobby(t, Q, layer);
  else if (P === "corridor") objCorridor(t, Q, layer, P);
  else if (P === "room_door") objRoomDoor(t, Q, layer);
  else if (P === "road_night") { if (layer === "back") objRoad(t, Q); }
}

// ---- THE LIGHT TABLE: every source has ONE strength here (1 = a ceiling lamp); what it lights scales with it (cone/pool/cast/rim/dust). Tune by eye here only.
const KREF = 0.95; // strength 1.0 = this much of the veil lifted at the lamp
const LIGHT = {
  lamp: 1.0,        // ceiling / wall lamp, lobby bulb
  bath: 0.55,       // lit bathroom seen through the room door: x door_open (pool length, width and brightness all grow with it)
  card: 0.15,       // card-lock indicator (red / green)
  moon: 0.4,        // moon outside (and the cold light at the lobby entrance)
  torch: 0.7,       // hand torch
  // DEPTH of each source relative to the actors (who stand in the foreground): "back" = behind them (door glow, door pool, wall indicator): it lights the floor and walls, never lies over an actor (the
  // actors' silhouettes cover it; on them it is only a capped tint / rim on the edges facing it); "front" = above or in front of them (ceiling lamp, moon, torch, headlights toward the camera): lights the actors too.
  depth: { lamp: "front", moon: "front", torch: "front", headlight: "front", bath: "back", card: "back", motelDoor: "back", lobbyDoor: "back" },
  headlight: 0.9, spot: 0.7, motelDoor: 0.35, lobbyDoor: 0.2, // motel entrance pool, cold pool at the lobby door
  stepsVeil: 5, stepsCast: 5, // flat steps of the shade and of the warm cast (the last ones faint)
  cone: { R: 0.95, hw0: 36, hwK: 0.8, lateral: 1.4, fall: 1.3 }, // cone: reach = r*R, half-width = hw0 + depth*hwK, radial falloff (1-d)^fall
};
// ---------------------------------------------------------------- lights: [{x,y,r,k,col,cone,dust,moon}] or a pool {f(x,y)->0..1,k,col,pool}
// ALL light is pixel-locked: a buffer of LP x LP world-px cells (LP = the sprite scale), 5 flat steps, a 1-2 cell Bayer seam between steps, scaled nearest-neighbour.
function stLights(t, P, Q, A) {
  const out = [], kk = (s) => lampK(t, Q, s, P), dk = darkness(t, Q);
  if (P === "motel_out") { const d = motelDoor(); out.push({ x: d.x, y: d.top - 70, r: 600, k: KREF * LIGHT.lamp * kk(1), col: "255,190,100", cone: 1, dust: 1 }); out.push({ x: 800, y: 300, r: 1400, k: KREF * LIGHT.moon * 0.74, col: "110,140,255", moon: 1 }); }
  if (P === "lobby") { out.push({ x: 760, y: 650, r: 780, k: KREF * LIGHT.lamp * kk(2), col: "255,194,110", cone: 1, dust: 1 }); out.push({ x: 470, y: 790, r: 420, k: KREF * LIGHT.moon * 0.68, col: "120,150,255", moon: 1 }); }
  if (P === "corridor") [200, 560, 900].forEach((x, i) => out.push({ x, y: 540, r: 700, k: KREF * LIGHT.lamp * kk(3 + i), col: "255,205,130", cone: 1, dust: 1 }));
  if (P === "room_door") { const d = doorRect(Q); [d.x - 140, d.x + d.w + 220].forEach((x, i) => out.push({ x, y: 540, r: 760, k: KREF * LIGHT.lamp * kk(3 + i), col: "255,205,130", cone: 1, dust: 1 })); const ls = lockState(t, Q); if (ls.c !== "off") out.push({ x: d.x + d.w + 87, y: d.y + 237, r: 170, k: KREF * LIGHT.card * 3 * (0.7 + 0.3 * ls.pulse), col: ls.c === "red" ? "255,60,50" : "90,255,120", lock: 1, z: LIGHT.depth.card }); }
  if (P === "road_night") { out.push({ x: carX(Q) + 840, y: 1420, r: 760, k: KREF * LIGHT.headlight, col: "255,236,170" }); out.push({ x: 300, y: 300, r: 1400, k: KREF * LIGHT.moon * 0.8, col: "110,140,255", moon: 1 }); }
  if (P === "room_door" && Q.clue_light && doorOpenAt(t, Q) > 0.3) { const d = doorRect(Q); out.push({ x: d.x + 165, y: d.y + 0.87 * d.h, r: 230, k: KREF * 0.95 * Q.clue_light, col: "200,226,236", z: "back" }); } // light on the clue: it comes from the bathroom behind the boot
  const L = Q.lights || {};
  if (L.spot) out.push({ x: L.spot.x, y: L.spot.y, r: L.spot.r || 420, k: L.spot.k === undefined ? LIGHT.spot : L.spot.k, col: "255,215,150" });
  if (L.lantern && A) { const a = A.find((o) => o.who === L.lantern); if (a) { const h = torchHead(a); out.push({ x: h.x, y: h.y, r: 520, k: KREF * LIGHT.torch / 0.7 * 0.7, col: "255,170,80" }); } }
  stPools(t, P, Q).forEach((p) => out.push(p));
  out.forEach((l) => { l.rgb = l.col.split(",").map(Number); if (!l.z) l.z = LIGHT.depth.lamp; });
  return out;
}
// trapezoid pools of light on the floor before a lit opening: narrow at the threshold, widening toward the viewer
function trapPool(x0, x1, ytop, len, spread, s) { // s = the pool's strength (never above its source), len / spread = its reach; it fades with distance from the threshold
  return (x, y) => { if (y < ytop || y > ytop + len) return 0; const tz = (y - ytop) / len, sp = spread * Math.sqrt(tz), l = x0 - sp, r = x1 + sp, u = (x - l) / (r - l); if (u < 0 || u > 1) return 0; return s * Math.pow(1 - tz, 1.9) * Math.pow(clamp(Math.min(u, 1 - u) * (r - l) / 120), 0.9); };
}
function stPools(t, P, Q) {
  const out = [];
  if (P === "room_door") { const d = doorRect(Q), f = doorOpenAt(t, Q); if (f > 0.003) out.push({ pool: 1, z: LIGHT.depth.bath, cx: d.x + d.w * (1 - f / 2), k: 1, col: "170,215,225", f: trapPool(d.x + d.w * (1 - f), d.x + d.w, d.y + d.h - 30, 60 + 230 * f, 40 + 170 * f, KREF * LIGHT.bath * f) }); }
  if (P === "motel_out") { const d = motelDoor(); out.push({ pool: 1, z: LIGHT.depth.motelDoor, cx: d.x, k: 1, col: "255,200,120", f: trapPool(d.x - 50, d.x + 50, FY - 14, 170, 130, KREF * LIGHT.motelDoor * lampK(t, Q, 1, P)) }); }
  if (P === "lobby") out.push({ pool: 1, z: LIGHT.depth.lobbyDoor, cx: 135, k: 1, col: "130,160,255", f: trapPool(80, 190, FY - 30, 150, 110, KREF * LIGHT.lobbyDoor) });
  return out;
}
// the fist of an actor, found in the sprite itself (the skin-coloured pixels of the front arm, below the chest): the torch sits IN it and moves with the walk
let _TNOW = 0; const _fist = {};
function handPos(a) {
  const S = window.SPRITE_SHEET, [cw, ch] = S.cell, key = a.who + a.anim + a.fr + (a.flip ? "f" : "");
  let f = _fist[key];
  if (!f) {
    const c = lowCanvas(cw, ch), q = c.getContext("2d", { willReadFrequently: true }); q.imageSmoothingEnabled = false; drawCell(q, a);
    const D = q.getImageData(0, 0, cw, ch).data, dir = a.flip ? -1 : 1; let yt = 999, yb = -1; for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) if (D[(j * cw + i) * 4 + 3] > 128) { yt = Math.min(yt, j); yb = Math.max(yb, j); }
    const sk = []; for (let j = Math.floor(yt + 0.45 * (yb - yt)); j <= yb - 0.25 * (yb - yt); j++) for (let i = 0; i < cw; i++) { const u = (j * cw + i) * 4, R = D[u], G = D[u + 1], B = D[u + 2]; if (D[u + 3] > 128 && R > 190 && G > 140 && G < 205 && B > 105 && B < 175 && R - B > 40) sk.push([i, j]); }
    if (sk.length) { const mx = Math.max(...sk.map((p) => (p[0] - cw / 2) * dir)), fr = sk.filter((p) => (p[0] - cw / 2) * dir >= mx - 5); f = [fr.reduce((s, p) => s + p[0], 0) / fr.length - cw / 2, fr.reduce((s, p) => s + p[1], 0) / fr.length - (S.foot || ch)]; } else f = [dir * 4, -17];
    _fist[key] = f;
  }
  return { x: a.x + f[0] * a.scale, y: a.y + f[1] * a.scale };
}
const torchHead = (a) => { const h = handPos(a), dir = a.flip ? -1 : 1; return { x: h.x + dir * 10, y: h.y - 70 }; }; // the flame of the torch, above the fist
function lampP(l, x, y) {
  if (l.f) return l.f(x, y) * l.k;
  const dx = x - l.x, dy = y - l.y;
  if (l.cone) { // a cone from the lamp down: radial falloff (steps narrow and dim toward the edge and the bottom), no light above the lamp, never a flat cut
    if (dy <= 0) return 0; const C = LIGHT.cone, d = Math.hypot(dx, dy) / (l.r * C.R); if (d >= 1) return 0;
    const hw = C.hw0 + dy * C.hwK, e = 1 - Math.abs(dx) / hw; if (e <= 0) return 0;
    return Math.pow(1 - d, C.fall) * l.k * 0.86 * clamp(e * C.lateral);
  }
  const dd = Math.hypot(dx, dy), d = dd / l.r; if (d >= 1) return 0;
  return prof(d) * l.k * (l.moon ? 1 : 0.86);
}
function holeAt(L, x, y) { let r = 0; for (const l of L) r += lampP(l, x, y); return Math.min(1, r); }

let _VL = null, _CL = null, _BASE = 0.76, _NOVEIL = false;
function lowCanvas(W, H) { const c = document.createElement("canvas"); c.width = W; c.height = H; return c; }
function stNight(t, P, Q, A, L) {
  const dk = darkness(t, Q), exterior = P === "motel_out" || P === "road_night";
  const base = clamp((exterior ? 0.80 : 0.72) + 0.12 * dk, 0, 0.97); _BASE = base;
  const W = Math.ceil(FW / LP), H = Math.ceil(WH / LP);
  if (!_VL || _VL.width !== W) { _VL = lowCanvas(W, H); _CL = lowCanvas(W, H); }
  const vc = _VL.getContext("2d"), cc = _CL.getContext("2d"), vi = vc.createImageData(W, H), ci = cc.createImageData(W, H), V = vi.data, C = ci.data;
  for (let cy = 0; cy < H; cy++) for (let cx = 0; cx < W; cx++) {
    const x = cx * LP + LP / 2, y = cy * LP + LP / 2; let sm = 0, ca = 0, cr = 0, cg = 0, cb = 0;
    for (const l of L) { const p = lampP(l, x, y); if (p <= 0.004) continue; sm += p; const w = p * (l.moon ? 0.06 : l.pool ? 0.3 : 0.2); ca += w; cr += l.rgb[0] * w; cg += l.rgb[1] * w; cb += l.rgb[2] * w; }
    const qh = Math.min(1, stepq(Math.min(1, sm) / 0.9, LIGHT.stepsVeil, cx, cy, 0.0001)), i = (cy * W + cx) * 4;
    // hue shift: the deepest shade is cold blue-violet, the half-lit steps lean violet
    V[i] = lerp(8, 30, qh); V[i + 1] = lerp(6, 14, qh); V[i + 2] = lerp(32, 58, qh); V[i + 3] = 255 * base * (1 - qh);
    if (ca > 0.004) { const qc = stepq(Math.min(1, ca / 0.22), LIGHT.stepsCast, cx + 1, cy + 2, 0.0001) * 0.22; C[i] = cr / ca; C[i + 1] = cg / ca; C[i + 2] = cb / ca; C[i + 3] = 255 * qc; }
  }
  vc.putImageData(vi, 0, 0); cc.putImageData(ci, 0, 0);
  g.save(); g.imageSmoothingEnabled = false; g.drawImage(_VL, 0, 0, W * LP, H * LP); g.globalCompositeOperation = "screen"; g.drawImage(_CL, 0, 0, W * LP, H * LP); g.restore();
}
// dust motes: single pixels drifting slowly (pure function of t), seen only where a lamp's cone lights them
function stDust(t, P, Q, L) {
  const m = LP / 2; L.forEach((l, li) => { if (!l.dust) return;
    for (let i = 0; i < 16; i++) {
      const h1 = hash(i * 3.1 + li * 17), h2 = hash(i * 7.7 + li * 5), h3 = hash(i * 1.9 + li * 9), sp = 3 + 5 * h3, H = l.r * 0.9;
      const fr = ((t * sp + h2 * H) % H) / H, x = l.x + (h1 - 0.5) * l.r * 1.3 + 22 * Math.sin(t * 0.33 + i * 2.1) , y = l.y + 20 + fr * H;
      const lp = lampP(l, x, y) / Math.max(0.05, l.k); if (lp < 0.25) continue;
      const a = Math.round(clamp(lp * 0.8) * clamp(Math.sin(Math.PI * fr) * 2) * (0.55 + 0.45 * Math.sin(t * 1.7 + i * 4)) * 3) / 3 * 0.65; if (a <= 0) continue;
      g.fillStyle = `rgba(255,228,170,${a})`; g.fillRect(Math.round(x / m) * m, Math.round(y / m) * m, m, m);
    } });
}
// ---- characters in the light: drawn at SPRITE resolution (alpha of the sprite -> rim, reflex, occlusion), then scaled nearest-neighbour

// Artem's arm on the door lever, drawn INTO the sprite-resolution cell (so it is lit, shaded and veiled like the rest of his body): square pixels, no strokes.
// A real two-bone arm (upper arm 6.5 px, forearm 6 px) solved by inverse kinematics from his right shoulder (cell 44.5, 35.5 on the back_arm pose) to the lever: the ELBOW is always bent and drops below the line
// shoulder-hand, the hand closes round the lever; it rises from his side (hand_t, 0.5 s). Sleeve in the shirt's colours, dark outline, orange cuff, skin fist with a thumb (the pack's palette).
function pxLine(c, x0, y0, x1, y1, w, col) { c.fillStyle = col; const n = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) * 2) + 1; for (let k = 0; k <= n; k++) { const u = k / n; c.fillRect(Math.round(lerp(x0, x1, u) - w / 2), Math.round(lerp(y0, y1, u) - w / 2), w, w); } }
function armPose(a, t, Q) { // -> {S, E, H} in cell px
  const hp = handlePos(t, Q), S = [44.5, 35.5], LU = 6.5, LF = 6, k = smooth((t - Q.hand_t) / 0.5);
  const H0 = [47.5, 46.5], T = [Math.max(50.5, 40 + (hp.x - a.x) / a.scale - 0.5), 64 + (hp.y - a.y) / a.scale], H = [lerp(H0[0], T[0], k), lerp(H0[1], T[1], k)]; // lever in cell px (feet = row 64)
  let dx = H[0] - S[0], dy = H[1] - S[1], d = Math.hypot(dx, dy); const mx = LU + LF - 0.4, mn = Math.abs(LU - LF) + 0.8; const dc = Math.min(mx, Math.max(mn, d)), u = [dx / d, dy / d];
  const Hc = [S[0] + u[0] * dc, S[1] + u[1] * dc], p = (LU * LU - LF * LF + dc * dc) / (2 * dc), h = Math.sqrt(Math.max(0, LU * LU - p * p)), n = [-u[1], u[0]];
  const bend = k < 0.001 ? 1 : 1; // the elbow always falls to the side of gravity (down in the picture)
  return { S, H: Hc, E: [S[0] + u[0] * p + n[0] * h * bend, S[1] + u[1] * p + n[1] * h * bend] };
}
function armPx(c, a, t, Q, dx, dy) {
  const P = armPose(a, t, Q), S = P.S, E = P.E, H = P.H, O = "#13131c";
  pxLine(c, S[0], S[1], E[0], E[1], 5, O); pxLine(c, E[0], E[1], H[0], H[1], 5, O);            // dark outline
  pxLine(c, S[0], S[1], E[0], E[1], 3, "#e5dad1"); pxLine(c, E[0], E[1], H[0], H[1], 3, "#e5dad1"); // sleeve (the shirt's light tone)
  pxLine(c, S[0] + 0.5, S[1] + 1, E[0] + 0.5, E[1] + 1, 1, "#a38982"); pxLine(c, E[0] + 0.5, E[1] + 1, H[0], H[1] + 1, 1, "#a38982"); // shaded underside
  pxLine(c, E[0], E[1], E[0] + 0.5, E[1] + 0.5, 1, "#bfb0a8");                                   // the crease of the elbow
  pxLine(c, lerp(H[0], E[0], 0.3), lerp(H[1], E[1], 0.3), lerp(H[0], E[0], 0.12), lerp(H[1], E[1], 0.12), 3, "#cf5a00"); // orange cuff
  const hx = Math.round(H[0]), hy = Math.round(H[1]); // fist round the lever: skin, outline, thumb on top
  c.fillStyle = O; c.fillRect(hx - 3, hy - 3, 6, 6); c.fillStyle = "#f4cfa9"; c.fillRect(hx - 2, hy - 2, 4, 4); c.fillStyle = "#cc8b7e"; c.fillRect(hx - 2, hy, 4, 1); c.fillRect(hx - 2, hy + 1, 4, 1); c.fillStyle = "#f4cfa9"; c.fillRect(hx - 2, hy - 3, 2, 1);
}
const _cells = [], mkc = (w, h) => lowCanvas(w, h);
function litCell(a, idx, t, L, P, Q) {
  const S = window.SPRITE_SHEET, [cw, ch] = S.cell, s = a.scale;
  const e = _cells[idx] || (_cells[idx] = { b: mkc(cw, ch), o: mkc(cw, ch), z: mkc(cw, ch) });
  const bc = e.b.getContext("2d", { willReadFrequently: true }); bc.clearRect(0, 0, cw, ch); bc.imageSmoothingEnabled = false;
  drawCell(bc, a);
  const dx = a.x - (cw / 2) * s, dy = a.y - (S.foot || ch) * s;
  if (Q.hand_t !== undefined && a.who === "artem" && P === "room_door" && t >= Q.hand_t && a.anim === "back_arm") armPx(bc, a, t, Q, dx, dy);
  const d = bc.getImageData(0, 0, cw, ch), D = d.data;
  const al = (i, j) => i >= 0 && j >= 0 && i < cw && j < ch && D[(j * cw + i) * 4 + 3] > 128;
  let yb = -1, yt = 999; for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) if (al(i, j)) { yb = Math.max(yb, j); yt = Math.min(yt, j); }
  const oc = e.o.getContext("2d"), oi = oc.createImageData(cw, ch), O = oi.data;
  const put = (i, j, rgb, A) => { const k = (j * cw + i) * 4; if (A * 255 > O[k + 3]) { O[k] = rgb[0]; O[k + 1] = rgb[1]; O[k + 2] = rgb[2]; O[k + 3] = A * 255; } };
  const q3 = (v, n = 4) => Math.round(clamp(v) * n) / n;
  // nearest lamp (not pools, not the lock)
  const hy = a.y - (yb - yt) * s * 0.8; let best = null, bp = 0;
  for (const l of L) { if (l.pool || l.lock) continue; const p = lampP(l, a.x, hy) * (l.moon ? 0.6 : 1); if (p > bp) { bp = p; best = l; } }
  const lock = L.find((l) => l.lock), hgt = yb - yt;
  let side = 0, I = 0; if (best) { side = Math.abs(best.x - a.x) < 25 ? 0 : Math.sign(best.x - a.x); I = clamp((bp - 0.12) / 0.4); }
  const lside = a.flip ? -side : side; // sprite pixels are already mirrored: a world side is a world side
  let lkSide = 0, lw = 0; if (lock) { lkSide = Math.sign(lock.x - a.x); lw = Math.pow(clamp(1 - Math.abs(lock.x - a.x) / 520), 1.4) * Math.min(1, lock.k / 0.4); }
  const pools = L.filter((l) => l.pool); let hcx = 0, hn = 0; for (let j = yt; j < yt + 8; j++) for (let i = 0; i < cw; i++) if (al(i, j)) { hcx += i; hn++; } hcx = hn ? hcx / hn : cw / 2;
  for (let j = yt; j <= yb; j++) for (let i = 0; i < cw; i++) {
    if (!al(i, j)) continue; const k = (j * cw + i) * 4, up = !al(i, j - 1), rel = (j - yt) / Math.max(1, hgt), rowsUp = yb - j;
    // ambient occlusion: the lower legs darker (stepped, cold)
    const m = rowsUp < 3 ? 0.8 : rowsUp < 6 ? 0.88 : rowsUp < 10 ? 0.95 : 1; if (m < 1) { D[k] *= m; D[k + 1] *= m; D[k + 2] *= Math.min(1, m + 0.1); }
    if (rowsUp === 0) { D[k] = Math.min(255, D[k] + 22); D[k + 1] = Math.min(255, D[k + 1] + 20); D[k + 2] = Math.min(255, D[k + 2] + 26); } // a lighter pixel row at the soles
    if (rowsUp < 9 && D[k] + D[k + 1] + D[k + 2] < 230) { const lf = 1 + 0.55 * (1 - rowsUp / 9); D[k] = Math.min(255, D[k] * lf + 14); D[k + 1] = Math.min(255, D[k + 1] * lf + 10); D[k + 2] = Math.min(255, D[k + 2] * lf + 12); } // legs and boots read on the dark floor: the dark pixels of the lowest rows are lifted a step
    if ((a.anim === "back" || a.anim === "back_arm") && rel < 0.3 && ((up && (i + j) % 2 === 0) || (!al(i + 1, j) && j % 2 === 0 && rel < 0.22))) put(i, j, [Math.min(255, D[k] * 0.6 + 90), Math.min(255, D[k + 1] * 0.6 + 100), Math.min(255, D[k + 2] * 0.6 + 140)], 0.35); // a few cool rim pixels on the top and on the doorway side of a back-view head (never an outline)
    if (best && I > 0.05) { // rim: the sprite's own colour warmed and lifted, 1 px, only on edges facing the lamp (top of hair/shoulders; the lamp side)
      const pr = [D[k], D[k + 1], D[k + 2]], wr = best.moon ? [140, 170, 255] : best.rgb, rc = pr.map((v, n) => Math.min(255, (v * 0.5 + wr[n] * 0.5) * 1.15));
      const away = side && (i - hcx) * side < -2;
      const peak = up && !al(i - 1, j - 1) && !al(i + 1, j - 1);
      if (rel < 0.36 && !away && (side ? up : peak)) put(i, j, rc, q3(0.18 + 0.5 * I, 6));
      else if (side && rel < 0.4 && !up && !al(i + side, j) && !al(i + side, j - 1)) put(i, j, rc, q3(0.15 + 0.4 * I, 6));
    }
    if (lock && lw > 0.05 && lkSide && rowsUp > 6 && !al(i + lkSide, j)) { // reflex: a few dim pixels on the edge facing the lock, only near the indicator's height, fading with distance, a green tint of the sprite colour
      const vy = Math.abs(dy + (j + 0.5) * s - lock.y) / (7 * s), wgt = (1 - vy) * lw;
      if (wgt > 0.08 && BAY[(j & 3) * 4 + (i & 3)] < wgt * 1.4) put(i, j, [D[k] * 0.45 + lock.rgb[0] * 0.55 * 0.8, D[k + 1] * 0.45 + lock.rgb[1] * 0.55 * 0.8, D[k + 2] * 0.45 + lock.rgb[2] * 0.55 * 0.8], 0.5);
    }
    if (pools.length && rowsUp < 30) { // a source BEHIND the actor: only a capped tint on the edge facing it (the body itself stays dark, it covers the glow)
      let pp = 0, pc = null, pcx = 0; for (const l of pools) { const v = lampP(l, dx + (i + 0.5) * s, dy + (j + 0.5) * s); if (v > pp) { pp = v; pc = l.rgb; pcx = l.cx; } }
      const fs = Math.sign(pcx - a.x) || 1;
      if (pp > 0.04 && !al(i + fs, j)) put(i, j, [D[k] * 0.6 + pc[0] * 0.5, D[k + 1] * 0.6 + pc[1] * 0.5, D[k + 2] * 0.6 + pc[2] * 0.5].map((v) => Math.min(255, v)), Math.min(0.4, pp * 2.2) * (1 - rowsUp / 40)); }
  }
  if (!_NOVEIL) { // the actor is veiled and lit at SPRITE resolution by the sources in front of / above it (same cells and steps as the wall behind); sources behind it do not touch its body
    for (let j = yt; j <= yb; j++) for (let i = 0; i < cw; i++) {
      if (!al(i, j)) continue; const k = (j * cw + i) * 4, wcx = Math.floor((dx + (i + 0.5) * s) / LP), wcy = Math.floor((dy + (j + 0.5) * s) / LP), px = (wcx + 0.5) * LP, py = (wcy + 0.5) * LP;
      let sm = 0, ca = 0, cr = 0, cg = 0, cb = 0; for (const l of L) { if (l.z === "back") continue; const p = lampP(l, px, py); if (p <= 0.004) continue; sm += p; const w = p * (l.moon ? 0.06 : 0.2); ca += w; cr += l.rgb[0] * w; cg += l.rgb[1] * w; cb += l.rgb[2] * w; }
      const qh = Math.min(1, stepq(Math.min(1, sm) / 0.9, LIGHT.stepsVeil, wcx, wcy, 0.0001)), va = _BASE * (1 - qh), vc = [lerp(8, 30, qh), lerp(6, 14, qh), lerp(32, 58, qh)];
      for (let n = 0; n < 3; n++) D[k + n] = D[k + n] * (1 - va) + vc[n] * va;
      if (ca > 0.004) { const qc = stepq(Math.min(1, ca / 0.22), LIGHT.stepsCast, wcx + 1, wcy + 2, 0.0001) * 0.22 * 1.0, cc = [cr / ca, cg / ca, cb / ca]; for (let n = 0; n < 3; n++) D[k + n] = 255 - (255 - D[k + n]) * (255 - cc[n] * qc * 1.0) / 255; }
    }
  }
  bc.putImageData(d, 0, 0); oc.putImageData(oi, 0, 0);
  // silhouette for the faint shade on the wall behind
  const zc = e.z.getContext("2d"); zc.clearRect(0, 0, cw, ch); zc.globalCompositeOperation = "source-over"; zc.drawImage(e.b, 0, 0); zc.globalCompositeOperation = "source-in"; zc.fillStyle = "rgb(4,3,20)"; zc.fillRect(0, 0, cw, ch); zc.globalCompositeOperation = "source-over";
  return { e, dx, dy, w: cw * s, h: ch * s, side, lside };
}
let _OV = [];
function flushOverlays() {
  for (const o of _OV) { g.save(); g.imageSmoothingEnabled = false; if (o.clipY !== undefined) { g.beginPath(); g.rect(0, 0, FW, o.clipY); g.clip(); } g.globalAlpha = o.alpha; g.drawImage(o.c, o.dx, o.dy, o.w, o.h); g.restore(); }
  _OV = [];
}
// contact shadow on the floor: stepped pixel ellipse (rows of one sprite pixel), pushed away from the lamp
function floorShadow(a, side) {
  const s = a.scale, rx = 15 * s, ox = -side * 1.5 * s; g.save();
  for (const [f, al] of [[1, 0.2], [0.72, 0.2], [0.46, 0.22]]) { g.fillStyle = `rgba(2,2,16,${al})`;
    for (let j = 0; j < 4; j++) { const dn = (j - 1.5) / 2, half = Math.round(rx * f * Math.sqrt(Math.max(0, 1 - dn * dn)) / s) * s; g.fillRect(Math.round(a.x + ox - half), Math.round(a.y - 2 * s + j * s), half * 2, s); } }
  g.restore();
}
// the CONTACT shadow right under the soles: a tight, dark stepped ellipse (drawn after the night layer so it stays crisp), apart from the longer cast shadow of floorShadow
function contactShadow(a) {
  const s = a.scale; g.save();
  for (const [hw, al] of [[12, 0.3], [9, 0.3], [6, 0.3]]) { g.fillStyle = `rgba(2,1,10,${al * a.alpha})`; for (let j = -1; j <= 1; j++) { const w = (j === 0 ? hw : hw - 3) * s; g.fillRect(Math.round(a.x - w), Math.round(a.y + j * s), Math.round(w * 2), s); } }
  g.restore();
}
// fog drifting low over the ground (pure sin of t), stepped
function stFog(t, P, Q) {
  const ext = P === "motel_out" || P === "road_night", a = ext ? 0.09 : 0.04;
  for (let i = 0; i < 4; i++) { const cx = ((i * 460 + t * (9 + i * 3)) % 1900) - 400, cy = (P === "road_night" ? 1250 : FY - 30) + (i % 2) * 90 - 40; pglow(cx, cy, 640, 200, "120,140,200", a, "screen", 3); }
}
// vignette: flat steps on a 12 px grid
let _VG = null;
function stVignette() {
  const c = 12, W = FW / c, H = FH / c; if (!_VG) _VG = lowCanvas(W, H); const x = _VG.getContext("2d"), im = x.createImageData(W, H);
  for (let cy = 0; cy < H; cy++) for (let cx = 0; cx < W; cx++) { const d = Math.hypot(cx * c + c / 2 - FW / 2, cy * c + c / 2 - FH * 0.52), k = clamp((d - 420) / 830), q = stepq(k * k * 0.62 / 0.62, 6, cx, cy, 0.0001) * 0.62, i = (cy * W + cx) * 4; im.data[i] = 0; im.data[i + 1] = 0; im.data[i + 2] = 8; im.data[i + 3] = 255 * q; }
  x.putImageData(im, 0, 0); g.save(); g.imageSmoothingEnabled = false; g.drawImage(_VG, 0, 0, FW, FH); g.restore();
}
function stEmit(t, P, Q, A) {
  const dk = darkness(t, Q);
  if (P === "motel_out") { const d = motelDoor(), k = lampK(t, Q, 1, P); blk(d.x - 6, d.top - 76, 12, 24, `rgba(255,236,170,${0.2 + 0.8 * k})`); }
  if (P === "lobby") { const k = lampK(t, Q, 2, P); blk(742, 614, 36, 30, `rgba(255,232,160,${0.15 + 0.85 * k})`); pglow(760, 630, 90, 90, "255,220,140", 0.5 * k, "screen"); blk(918, FY - 170 - 156, 114, 96, `rgba(70,150,120,${0.35 * (1 - dk)})`); }
  if (P === "corridor" || P === "room_door") {
    const xs = P === "room_door" ? [doorRect(Q).x - 140, doorRect(Q).x + doorRect(Q).w + 220] : [200, 560, 900];
    xs.forEach((x, i) => { const k = lampK(t, Q, 3 + i, P); blk(x - 24, 484, 48, 6, `rgba(255,236,170,${0.12 + 0.88 * k})`); });
  }
  if (P === "room_door") roomEmit(t, Q);
  if (P === "road_night") { // headlight beam: a soft wedge ahead of the nose
    const x = carX(Q) + 60 * CARU - 10, y = CARY - 8 * CARU; const q = g.createLinearGradient(x, 0, FW, 0); q.addColorStop(0, "rgba(255,240,180,0.55)"); q.addColorStop(1, "rgba(255,240,180,0.02)");
    g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = q; g.beginPath(); g.moveTo(x, y); g.lineTo(FW + 60, y - 240); g.lineTo(FW + 60, y + 150); g.lineTo(x, y + 30); g.closePath(); g.fill(); g.restore();
    pglow(x, y + 10, 120, 120, "255,240,180", 0.7, "screen");
  }
  if (P === "road_night" && Q.far_light_t !== undefined) { const k = smooth((t - Q.far_light_t) / 1.2) * flick(t, 5, 0.1); blk(924, 1204, 12, 12, `rgba(255,220,140,${k})`); pglow(930, 1210, 70, 70, "255,200,110", 0.55 * k, "screen"); }
  // hand torch
  const Lt = Q.lights || {};
  if (Lt.lantern && A) { const a = A.find((o) => o.who === Lt.lantern); if (a) { const h = torchHead(a), fl = flick(t, 9, 0.15); pglow(h.x, h.y, 150, 150, "255,200,110", 0.5 * fl, "screen"); } }
}
function roomEmit(t, Q) {
  const d = doorRect(Q), f = doorOpenAt(t, Q), sw = d.w * (1 - f), ls = lockState(t, Q);
  // card light
  const px = d.x + d.w + 54, lx = px + 21, ly = d.y + 150 + 72;
  if (ls.c !== "off") { const col = ls.c === "red" ? "255,60,50" : "90,255,120"; const a = 0.7 + 0.3 * ls.pulse; blk(lx + 3, ly + 3, 24, 24, `rgba(${col},${a})`); pglow(lx + 15, ly + 15, 110, 110, col, 0.45 * a, "screen"); }
  else blk(lx + 3, ly + 3, 24, 24, "#242030");
  // strip of light under the closed door; shadow of feet crosses it on a twitch
  if (f < 0.02) {
    let s = Q.strip === undefined ? 0.9 : Q.strip; const y = d.y + d.h - 2, x0 = d.x + 6, w = d.w - 12;
    let sh = null; for (const tw of tlist(Q.twitch)) { const k = (t - tw) / 0.6; if (k >= 0 && k <= 1) { s *= 0.55 + 0.45 * Math.abs(k - 0.5) * 2; sh = lerp(0.1, 0.85, k); } }
    blk(x0, y - 3, w, 3, `rgba(230,225,170,${s * 0.55})`); blk(x0, y, w, 6, `rgba(230,225,170,${s * 0.9})`); // soft: a fading core, no hard slab
    pglow(d.x + d.w / 2, y + 6, 160, 70, "230,220,150", 0.35 * s, "screen");
    if (sh !== null) blk(x0 + sh * w - 21, y - 1, 42, 8, "#0a0a0f");
    for (let i = 0; i < 3; i++) blk(x0, y + 6 + i * LP, w, LP, `rgba(230,220,150,${0.2 * s * (1 - i / 3)})`); // light spilled on the floor: 3 flat rows
  } else {
    // light of the bathroom in the opened gap, brightens the room floor
    g.save(); g.beginPath(); g.rect(d.x + sw, d.y, d.w - sw, d.h); g.clip();
    pglow(d.x + 156 * DK, d.y + 200 * DK, 150 * DK, 150 * DK, "190,225,230", 0.22 * smooth(f * 4), "screen"); g.restore();
  }
}
