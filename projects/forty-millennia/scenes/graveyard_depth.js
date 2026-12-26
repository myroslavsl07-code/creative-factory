// graveyard_depth.js — BACKGROUND + OBJECTS layer of the `depth` mode of graveyard.html (no crops: ONE horizon DH = 206, figures placed by depth).
// Called by the shell: depthShotV2(t, D, P) when P.depth.cast exists.   D = {spot, cast:[...]}; P.ships === "low" hangs three big turtle ships over the heaps; P.fx -> fxBack/fxFront (fx_obj.js).
// SPOTS (same sky, ridge, golem tower, ships, smoke and falling junk; only the ground below the horizon changes): lake | heaps | road | slab | dump.
// cast entry: {who: liyao|leung|gang, rig: full|mini|far, u (-1..1 across the standing surface) | [u0,u1] with n, gy | [gy0,gy1], pose, dir, mood, talk, h (far height 9|14|20|26), ...pose params passed to the rig}.
//   move {u1,t0,t1} -> {x1,t0,t1};  flyTo / riseFrom / riseTo {u,gy} -> [x,gy];  path [[u,gy]..] -> [[x,gy]..].  Heights follow H(gy) = 100*(gy-206)/42: full gy 244-250, mini gy 220-234, far gy 207-218.
// RIG CALLS used: figure(who,x,gy,o) (full), mini(x,gy,{who,pose,..}) (mini, who liyao|leung|gang), the far man is drawn HERE (farManV2) until _chars.js offers one.
// NEEDS from _chars.js (not guaranteed yet): mini poses sit/talk/ride/run/hustle/leap/kick/spit/cheer; full poses crouch/watch/goggles/shout/wail/fist/sit/talk/point/grasp/thumbs/climb.
const DHV = 206;
const SPOTV = {
  road: { vx: 150, rx: 120, w0: 14, k: 2.6 },
  lake: { vx: 56, rx: 100, w0: 12, k: 2.3 },
  heaps: { vx: 160, rx: 128, w0: 8, k: 1.9 },
  slab: { cx: 108, w: 130 },
  dump: { cx: 108, w: 120 },
  lakeshore: { cx: 76, w: 140 },     // a flat shore bank, wide water in the lower third
  gate: { vx: 150, rx: 120, w0: 14, k: 2.6 },   // the deck road runs through the factory gate
  canyon: { vx: 108, rx: 108, w0: 8, k: 1.5 },  // a narrow path between two tall heap walls
  ridge: { cx: 112, w: 130 },        // a high flat summit looking west
};
function spotCx(S, y) { return S.cx != null ? S.cx : S.vx + (S.rx - S.vx) * (y - DHV) / 40; }
function spotW(S, y) { return S.w != null ? S.w : S.w0 + (y - DHV) * S.k; }
function spotX(S, u, gy) { return Math.round(spotCx(S, gy) + u * spotW(S, gy) / 2); }
// the standing surface: a receding deck road / plank walk / trodden ridge path, a flat slab, or a fresh summit
function surfaceV2(spot) {
  const S = SPOTV[spot];
  if (spot === "slab" || spot === "dump" || spot === "ridge") { deckWide(spot); return; }
  if (spot === "lakeshore") {
    for (let y = 236; y <= 266; y++) { const hw = Math.round(128 - Math.max(0, y - 259) * 7 + nz(y, 7, 0.3) * 3), seam = (((y - DHV) * (y - DHV)) >> 5) % 3 === 0; rect(-2, y, hw + 3, 1, C.ink); rect(-1, y, hw + 1, 1, y > 258 ? mix(C.steel, C.dusk, 0.35 + (y - 258) * 0.03) : mix(mix(C.steel, C.steel_l, 0.5), HZ, Math.max(0, (246 - y) * 0.012))); if (seam && y <= 258) rect(-1, y, hw + 1, 1, mix(C.dusk, C.steel, 0.4)); rect(hw - 1, y, 2, 1, C.ice); }
    [[6, 262, 7], [34, 266, 8], [66, 268, 7], [98, 264, 7], [122, 262, 6], [128, 250, 7], [4, 240, 6]].forEach(([x, y, z], i) => piece(["plate", "tube", "gear", "beam"][i % 4], x, y, z, H1(i, 87) * 6, 0.05, 0.2));
    for (let i = 0; i < 14; i++) { const x = 8 + H1(i, 85) * 110, y = 238 + H1(i, 86) * 6; piece(i % 3 ? "plate" : "tube", x, y, 2, H1(i, 87) * 6, 0.1, 0.05); }
    return;
  }
  for (let y = DHV + 1; y <= 262; y++) {
    const c = Math.round(spotCx(S, y)), w = Math.round(spotW(S, y)), hz = Math.max(0, 0.4 - (y - DHV) * 0.01), x0 = c - (w >> 1);
    const base = spot === "lake" ? mix(C.steel, C.violet_d, 0.35) : spot === "heaps" ? mix(C.steel_l, C.coat_d, 0.4) : mix(mix(C.ice, C.steel_l, 0.55), HZ, hz * 0.6);
    rect(x0 - 1, y, w + 2, 1, mix(C.ink, HZ, hz * 0.5)); rect(x0, y, w, 1, spot === "road" ? base : mix(base, HZ, hz * 0.7));
    if (((y - DHV) * (y - DHV) >> 4) % 3 === 0) rect(x0, y, w, 1, mix(C.dusk, HZ, hz));
    rect(x0 + w - 2, y, 2, 1, mix(C.steel_l, HZ, hz));
  }
  for (let k = 0; k < 7; k++) { const y = DHV + 6 + k * k * 1.2 + k * 3; pset(Math.round(spotCx(S, y) - spotW(S, y) * 0.25 + (k % 2) * spotW(S, y) * 0.4), Math.round(y), C.glow_d); }
}

// a wide standing deck in the ramp's perspective (same scale rule as the road): back edge y 218, front edge y 258 running past both frame sides,
// plank seams converge on the vanishing point (108, DHV); its edges are overlapped by big near junk, so no figure ever stands on a small plate.
function deckWide(spot) {
  const V = { slab: { a: mix(C.ice, C.steel_l, 0.5), b: C.dusk, lip: C.steel }, dump: { a: mix(C.steel_l, C.coat_d, 0.35), b: C.deep, lip: mix(C.steel, C.coat_d, 0.4) }, ridge: { a: mix(C.steel_l, C.violet, 0.3), b: C.violet_d, lip: mix(C.steel, C.violet_d, 0.5) } }[spot];
  const Y0 = 218, Y1 = 258, xl = (y) => Math.round(40 - (y - Y0) * 1.15 + (spot === "slab" ? 0 : nz(y, 9, 0.3) * 2)), xr = (y) => Math.round(176 + (y - Y0) * 1.15 - (spot === "slab" ? 0 : nz(y, 10, 0.3) * 2));
  for (let y = Y0; y <= Y1; y++) {
    const a = xl(y), b = xr(y), hz = Math.max(0, (246 - y) * 0.014), w = b - a;
    rect(a - 1, y, w + 2, 1, C.ink); rect(a, y, w, 1, mix(V.a, HZ, hz));
    if ((((y - DHV) * (y - DHV)) >> 5) % 3 === 0) rect(a, y, w, 1, mix(V.b, HZ, hz + 0.1));            // plank seams across, spaced by depth
    for (let k = -9; k <= 9; k++) { const x = Math.round(108 + k * 17 * (y - DHV) / 24 + (spot === "slab" ? 0 : (k & 1) * 3)); if (x > a + 1 && x < b - 1 && (y + k * 3) % 11 !== 0) pset(x, y, mix(V.b, HZ, hz + 0.15)); }   // seams running to the vanishing point
    rect(b - 3, y, 3, 1, mix(C.steel_l, HZ, hz)); rect(a, y, 2, 1, mix(V.b, HZ, hz));
  }
  for (let y = Y1 + 1; y <= Y1 + 9; y++) { const a = xl(Y1) - (y - Y1), b = xr(Y1) + (y - Y1); rect(a - 1, y, b - a + 2, 1, C.ink); rect(a, y, b - a, 1, y < Y1 + 3 ? mix(V.lip, C.ice, 0.35) : mix(V.lip, C.dusk, 0.35 + (y - Y1) * 0.03)); }
  for (let x = 6; x < 216; x += 18) { circ(x, Y1 + 5, 2, C.ink); pset(x, Y1 + 5, C.glow_d); }
  // big near junk overlapping the edges: both sides and the front lip
  const J = [[6, 236, 7], [14, 250, 8], [4, 262, 8], [28, 262, 7], [60, 266, 7], [96, 268, 8], [134, 267, 7], [170, 266, 8], [198, 262, 7], [210, 250, 8], [204, 238, 7], [212, 228, 6], [10, 226, 6], [44, 268, 8], [152, 270, 8]];
  J.forEach(([x, y, z], i) => piece(["plate", "tube", "gear", "beam"][i % 4], x, y, z, H1(i, 41) * 6, 0.05, 0.2));
  if (spot !== "slab") for (let i = 0; i < 14; i++) { const x = 52 + H1(i, 81) * 112, y = 222 + H1(i, 82) * 6; piece(i % 3 ? "plate" : "gear", x, y, 2, H1(i, 83) * 6, 0.1, 0.05); }
}
function farManV2(x, gy, h, i, dir) {          // a natively drawn small man (h 9|14|20|26 px): strong outline, light coat edge, a tool, moon rim, haze fade
  const hz = clampi((246 - gy) * 0.006, 0, 0.25), col = (c) => mix(c, HZ, hz), hd = Math.max(3, Math.round(h * 0.24)), lg = Math.round(h * 0.36), bd = h - hd - lg, w = Math.max(4, Math.round(h * 0.3)), x0 = x - (w >> 1), top = gy - h;
  contactShadow(x, gy, (w >> 1) + 3, C.ink, 0.5);
  rect(x0 - 1, top + hd, w + 2, bd + lg + 1, C.ink);                                  // dark outline behind the body: reads on the pale road
  rect(x0 + 1, gy - lg, 1, lg, col(C.night)); rect(x0 + w - 2, gy - lg, 1, lg, col(C.night));
  rect(x0, top + hd, w, bd, col(mix(C.coat, C.dusk, 0.15 + 0.15 * (i % 3)))); rect(x0, top + hd, w, 1, col(C.frost));
  rect(x0 + w - 1, top + hd, 1, bd, col(C.frost));
  rect(x0 - 1, top - 1, w + 2, hd + 2, C.ink); rect(x0, top, w, hd, col(SKIN)); rect(x0, top, w, Math.max(1, hd >> 1), col(HAIR));
  if (hd >= 4) { pset(x0 + 1, top + hd - 1, C.ink); pset(x0 + w - 2, top + hd - 1, C.ink); }
  if (h >= 14) { const tx = x0 + (dir > 0 ? w + 1 : -2); rect(tx, top + 1, 1, h - 3, C.ink); rect(tx, top + 2, 1, h - 6, col(C.ice)); if (i % 2) rect(tx - 1, top + 1, 3, 1, col(C.steel_l)); }
}
function castList(D) {
  const out = []; let seq = 0;
  (D.cast || []).forEach((q) => {
    const n = q.n || 1, us = Array.isArray(q.u) ? q.u : [q.u == null ? 0 : q.u, q.u == null ? 0 : q.u], gs = Array.isArray(q.gy) ? q.gy : [q.gy == null ? 246 : q.gy, q.gy == null ? 246 : q.gy];
    for (let i = 0; i < n; i++) {
      const f = n === 1 ? 0.5 : (i + 0.15 + 0.7 * H1(i, 91 + seq)) / n;
      out.push({ ...q, i: seq++, u: us[0] + (us[1] - us[0]) * (n === 1 ? 0 : H1(i, 93 + seq) * 0.5 + f * 0.5), gy: Math.round(gs[0] + (gs[1] - gs[0]) * H1(i, 95 + seq)), h: q.h || (q.rig === "far" ? [9, 14, 20, 26][Math.min(3, Math.floor((Math.round(gs[0] + (gs[1] - gs[0]) * H1(i, 95 + seq)) - 207) / 3.2))] : 0) });
    }
  });
  return out;
}
function backdropV2(spot, t) {                     // what makes a place its own place: gate, canyon walls, west ridge, wide lake
  if (spot === "gate") {
    [[34, 62], [154, 182]].forEach(([a, b]) => { rect(a - 1, 118, b - a + 2, 136, C.ink); rect(a, 119, b - a, 134, mix(C.steel, C.dusk, 0.35)); rect(b - 5, 119, 4, 134, C.steel_l); for (let y = 126; y < 250; y += 12) { rect(a + 3, y, b - a - 8, 2, C.dusk); pset(a + 6, y + 1, C.glow_d); } });
    rect(30, 112, 156, 18, C.ink); rect(31, 113, 154, 16, mix(C.steel, C.dusk, 0.25)); rect(31, 113, 154, 2, C.ice); rect(31, 127, 154, 2, C.dusk);
    rect(66, 130, 84, 24, C.ink); rect(67, 131, 82, 22, mix(C.ink, C.dusk, 0.6)); rect(69, 133, 78, 1, C.glow_d);
    text("ЗАВОД", 108, 136, { size: 8, color: C.frost, align: "c" }); text("ДВАДЦАТЬ ТРИ", 108, 144, { size: 8, color: C.ice, align: "c" });
    return;
  }
  if (spot === "canyon") {
    g.drawImage(cacheLayer("gd_cany", () => { mountain({ x0: -2, x1: 98, top: (x) => 96 + x * 0.95 + nz(x, 3, 0.2) * 3, bot: () => 270, seed: 71, n: 380, size: [8, 18], haze: 0.05, bias: 0.8, dark: 0.3 }); mountain({ x0: 118, x1: PW + 2, top: (x) => 96 + (PW - x) * 0.95 + nz(x, 4, 0.2) * 3, bot: () => 270, seed: 72, n: 380, size: [8, 18], haze: 0.05, bias: 0.8, dark: 0.3 }); }), -PW * 9, 0);
    return;
  }
  if (spot === "ridge") {
    g.drawImage(cacheLayer("gd_ridge", () => { mountain({ x0: -2, x1: 90, top: (x) => 150 + nz(x, 5, 0.1) * 6 + x * 0.1, bot: () => 232, seed: 73, n: 260, size: [4, 10], haze: 0.5, bias: 0.8, dark: 0.1 }); mountain({ x0: -2, x1: PW + 2, top: (x) => 214 + nz(x, 6, 0.12) * 3, bot: () => 270, seed: 74, n: 260, size: [8, 16], haze: 0.1, bias: 0.9, dark: 0.2 }); }), -PW * 9, 0);
    return;
  }
  if (spot === "lakeshore") {
    for (let y = 236; y < PH; y++) { const k = (y - 236) / 148; rect(0, y, PW, 1, mix(mix(C.violet_d, C.swamp_d, 0.35), C.swamp_d, k)); }
    for (let i = 0; i < 40; i++) { const y = 240 + Math.round(H1(i, 61) * 130), x = Math.round(((H1(i, 62) * PW + t * (2 + H1(i, 63) * 3)) % PW)), w = 6 + Math.round(H1(i, 64) * 16); rect(x, y, w, 1, mix(C.violet_d, C.violet, 0.25 + 0.2 * H1(i, 65))); }
    for (let i = 0; i < 7; i++) { const ph = Math.sin(t * 1.1 + i * 2); if (ph > 0.1) { const bx = 90 + ((i * 29) % 110), by = 262 + ((i * 41) % 90); circ(bx, by, 3, C.violet); pset(bx - 1, by - 1, C.white); } }
    for (let y = 250; y < 330; y += 3) { const w = 4 + (y - 250) * 0.35; rect(Math.round(158 - w / 2 + Math.sin(t * 1.5 + y) * 2), y, Math.round(w), 1, mix(C.violet, C.frost, 0.25)); }   // the moon's broken reflection
    return;
  }
}
// Drawn camera (`move`, 30 fps clock window.CAM_T): every layer slides by its depth, same pixel size, no zoom. A cached layer is
// continued past both frame sides by its mirror image, so a fly-over never shows an edge.
function gCam(t, P) {
  const m = P.move; if (!m) return 0;
  const tt = window.CAM_T == null ? t : window.CAM_T, u = Math.max(0, Math.min(1, (tt - (m.t0 || 0)) / (m.dur || 5))), f = (m.from || [0])[0], to = (m.to || [0])[0];
  return f + (to - f) * (m.lin ? u : u * u * (3 - 2 * u));
}
function slide(cam, k, fn) { g.save(); g.translate(Math.round(-cam * k), 0); fn(); g.restore(); }
function wideDraw(cv, cam, k) {
  const dx = Math.round(-cam * k); g.drawImage(cv, dx, 0);
  if (dx > 0) { g.save(); g.translate(dx, 0); g.scale(-1, 1); g.drawImage(cv, 0, 0); g.restore(); }
  if (dx < 0) { g.save(); g.translate(dx + 2 * PW, 0); g.scale(-1, 1); g.drawImage(cv, 0, 0); g.restore(); }
}
// a long fly-over crosses the mirror line of the layers: an own heap stands there, so the symmetry never shows
function seamHeap(cam, k, low) {
  const cv = cacheLayer("gd_seam" + (low ? 1 : 0), () => mountain({ x0: 40, x1: 176, top: (x) => (low ? 322 : 216) + Math.abs(x - 108) * (low ? 0.5 : 0.95) + nz(x, 25, 0.15) * 5, bot: () => 392, seed: low ? 95 : 94, n: low ? 60 : 260, size: low ? [18, 38] : [7, 17], haze: 0, bias: 0.9, dark: low ? 0.3 : 0.2 }));
  for (const sx of [0, PW]) { const x = Math.round(sx - 108 - cam * k); if (x > -PW && x < PW) g.drawImage(cv, x, 0); }
}
function glintsBy(t, far) { const all = GL.slice(); GL.length = 0; all.forEach((q) => { if ((q.haze >= 0.3) === far) GL.push(q); }); glints(t); GL.length = 0; all.forEach((q) => GL.push(q)); }
function depthShotV2(t, D, P) {
  const cam = gCam(t, P);
  const S = SPOTV[D.spot] || SPOTV.road, spot = D.spot, F = P.fx || {};
  wideDraw(cacheLayer("gv_world", graveyardWorld), cam, 0.22);
  const sh = [[40, 102, 60, 0.45, 1, 3], [114, 76, 45, 0.6, 2, 2.2], [86, 127, 26, 0.78, 4, 1.6], [190, 60, 38, 0.55, 5, 2], [14, 52, 30, 0.65, 6, 2.4], [150, 140, 18, 0.85, 7, 1.2]];
  if (P.ships === "low") sh.push([20, 150, 74, 0.3, 8, 1.4], [112, 136, 84, 0.25, 9, 1.1], [176, 160, 62, 0.35, 10, 1.7]);
  sh.forEach(([x, y, w, hz, sd, sp]) => gship(x - cam * (0.1 + (1 - hz) * 0.3) + t * sp * 0.6 + Math.sin(t * 0.2 + sd) * 1.5, y + Math.round(Math.sin(t * 0.5 + sd) * 1), w, hz, t, sd));
  slide(cam, 0.22, () => golem(176, 116, 0.3, t)); slide(cam, 0.6, () => swampLive(t, 208, 384));
  g.save(); g.translate(Math.round(-cam * 0.3), 0);
  smoke(48, 160, t, { h: 44, a: 0.35 }); smoke(138, 176, t + 3, { h: 52, a: 0.3, sp: 0.045 }); smoke(16, 188, t + 6, { h: 40, a: 0.3 });
  for (let i = 0; i < 18; i++) { const u = (((t * (0.18 + 0.1 * H1(i, 71)) + H1(i, 72)) % 1) + 1) % 1, x = Math.round(20 + H1(i, 73) * 170), y = Math.round(100 + u * 96); rect(x, y, 1 + (i % 2), 1 + ((i >> 1) % 2), mix(C.steel_l, HZ, 0.3)); if (i % 3 === 0) pset(x, y - 1, C.glow_d); }
  [[30, 187], [47, 190], [118, 189], [150, 186], [96, 188]].forEach(([x, y], i) => { rect(x, y - 3, 1, 3, C.ink); pset(x, y - 4, mix(C.coat_d, HZ, 0.4)); if (i % 2) pset(x + 1, y - 4, C.glow_d); });
  g.restore();
  wideDraw(cacheLayer("gd_far", () => mountain({ x0: -2, x1: PW + 2, top: (x) => DHV + nz(x, 21, 0.18) * 2, bot: () => 262, seed: 31, n: 420, size: [3, 7], haze: 0.35, bias: 0.8, dark: 0.1 })), cam, 0.55);
  const seedOf = { lake: 41, heaps: 32, road: 32, slab: 51, dump: 61, gate: 32, canyon: 32, ridge: 62 }[spot] || 32;
  if (spot !== "lakeshore") wideDraw(cacheLayer("gd_mid_" + spot, () => {
    if (spot === "lake") { g.save(); g.beginPath(); g.rect(0, 0, 74, PH); g.rect(150, 0, 70, PH); g.clip(); }
    mountain({ x0: -2, x1: PW + 2, top: (x) => (spot === "dump" ? 218 : 224) + nz(x, 22, 0.14) * 3 + (spot === "slab" ? Math.max(0, 80 - Math.abs(x - 108)) * -0.22 : Math.abs(x - 108) * 0.03), bot: () => 270, seed: seedOf, n: 330, size: spot === "slab" ? [6, 14] : [5, 11], haze: 0.15, bias: 0.9, dark: 0.18 });
    if (spot === "lake") g.restore();
  }), cam, 0.85);
  if (spot !== "lakeshore" && spot !== "ridge") wideDraw(cacheLayer("gv_near", graveyardNear), cam, 1);
  if (spot === "canyon") { backdropV2(spot, t); wideDraw(cacheLayer("gd_cany"), cam, 1); }
  else if (spot === "ridge") { backdropV2(spot, t); wideDraw(cacheLayer("gd_ridge"), cam, 1); }
  else slide(cam, 1, () => backdropV2(spot, t));
  wideDraw(cacheLayer("gd_surf_" + spot, () => surfaceV2(spot)), cam, 1);
  const far2 = P.move && Math.max(Math.abs((P.move.from || [0])[0]), Math.abs((P.move.to || [0])[0])) > 30;
  if (far2) seamHeap(cam, 1, false);
  g.save(); g.translate(Math.round(-cam), 0);                       // people, effects and what lies at their feet
  if (spot === "lake") for (let k = 0; k < 6; k++) { const bx = 84 + ((k * 23) % 56), by = 226 + k * 3; const ph = Math.sin(t * 1.3 + k); if (ph > 0.2) { circ(bx, by, 2, C.violet); pset(bx - 1, by - 1, C.white); } }   // poison bubbles on the water beside the walk
  fxBack(t, F);
  // figures far to near, each with a strong contact shadow on ITS surface
  const list = castList(D).map((q) => ({ ...q, x: spotX(S, q.u, q.gy) })).sort((a, b) => a.gy - b.gy);
  const cv = (o, x, gy) => { const r = { ...o }; if (o.rig === "mini" && o.who === "gang") { r.n = 1; r.spread = [x, x]; } ["who", "rig", "u", "gy", "n", "h", "i"].forEach((k) => delete r[k]); if (o.rig === "mini" && o.who === "gang") { r.n = 1; r.spread = [x, x]; } if (o.move) r.move = { x1: spotX(S, o.move.u1, gy), t0: o.move.t0, t1: o.move.t1 }; ["flyTo", "riseFrom", "riseTo"].forEach((k) => { if (o[k]) r[k] = [spotX(S, o[k].u, o[k].gy), o[k].gy]; }); if (o.path) r.path = o.path.map(([u, y]) => [spotX(S, u, y), y]); return r; };
  list.forEach((q) => {
    const o = cv(q, q.x, q.gy);
    if (q.rig === "far") { contactShadow(q.x, q.gy, 5, C.ink, 0.5); farMan(q.x, q.gy, q.h || 14, t, q.dir || -1, q.i, o); return; }
    const w = q.rig === "full" ? 17 : 10; contactShadow(q.x, q.gy, w, C.ink, 0.5); contactShadow(q.x, q.gy, w - 2, C.ink, 0.5);
    if (q.rig === "full") figure(q.who, q.x, q.gy, { t, pose: "stand", dir: q.who === "leung" ? -1 : 1, walk: t * 1.8, ...o });   // walk = the run phase (a missing one crashes the rig: NaN)
    else mini(q.x, q.gy, { t, who: q.who, pose: "stand", dir: q.who === "liyao" ? 1 : -1, n: 1, uMap: (u, y) => spotX(S, u, y), ...o });
  });
  fxFront(t, F);
  // rubble IN FRONT of the boots: small pieces across the edge of the surface just below each pair of feet
  list.forEach((q, i) => { const far = q.rig === "far", sz = far ? (q.h >= 20 ? 2 : 0) : q.rig === "full" ? 4.2 : 3.2; if (!sz) return; [[-8, 1, "tube", 0.3], [7, 2, "plate", -0.2]].forEach(([dx, dy, k, a], j) => piece(k, q.x + dx * (far ? 0.5 : q.rig === "full" ? 1.4 : 1), q.gy + dy, sz, a + H1(i, j) * 0.3, far ? 0.3 : 0.05, 0.2)); });
  g.restore();
  if (spot !== "lakeshore") wideDraw(cacheLayer("gd_fg_" + spot, () => mountain({ x0: -2, x1: PW + 2, top: (x) => 332 + nz(x, 23, 0.1) * 6, bot: () => 392, seed: 33 + seedOf, n: 60, size: [18, 40], haze: 0, bias: 1.0, dark: 0.3 })), cam, 1.3);
  if (far2) seamHeap(cam, 1.3, true);
  slide(cam, 0.22, () => glintsBy(t, true)); slide(cam, 1, () => glintsBy(t, false)); sparks(t, 26);
}
