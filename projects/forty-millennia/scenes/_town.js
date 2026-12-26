// _town.js — chapter 2 world on the COARSE grid (216x384, ×5): Morning Sun Village at night (exterior), the city of
// Floating Spear glowing far away, Li Yao's flat / workshop (interior), the hologram, the chip under the lens.
// Needs _px.js and _world.js (HZ, PAL, piece, smoke, vignette); castActor / castProp from _cast.js when present.
// Light: the city's violet-cyan glow from the far right, a cold moon, the cyan crystal lamp inside; warm only on skin.
// Everything is a closed-form function of t (hash-seeded), so every frame is the same picture on every run.
const TH = (i, j = 0) => hash(i * 5.17 + 3, j * 2.9 + 11, 7);
const smooth = (a) => { a = Math.max(0, Math.min(1, a)); return a * a * (3 - 2 * a); };
const _tc2 = {};
function cached(name, fn) {
  if (!_tc2[name]) { const cv = document.createElement("canvas"); cv.width = PW; cv.height = PH; const lg = cv.getContext("2d", { willReadFrequently: true }); lg.imageSmoothingEnabled = false; const keep = g; g = lg; try { fn(); } finally { g = keep; } _tc2[name] = cv; }
  return _tc2[name];
}

// ================= sky and the far city =================
function nightSky(hor, t) {
  vgrad(0, 0, PW, Math.round(hor * 0.55), C.ink, C.deep);
  vgrad(0, Math.round(hor * 0.55), PW, Math.round(hor * 0.45) + 1, C.deep, mix(C.dusk, C.violet_d, 0.45));
  for (let i = 0; i < 70; i++) {
    const x = Math.floor(TH(i, 1) * PW), y = Math.floor(TH(i, 2) * hor * 0.62), tw = Math.sin(t * (1.5 + TH(i, 4) * 2) + i) > 0.6;
    pset(x, y, TH(i, 3) > 0.86 ? (tw ? C.white : C.frost) : mix(C.steel_l, C.deep, 0.35 + TH(i, 5) * 0.4));
  }
  disc(34, 46, 9, mix(C.frost, C.ice, 0.3)); disc(37, 44, 8, mix(C.ice, C.deep, 0.15)); pset(30, 44, C.ice); pset(33, 49, C.steel_l);
  glowDisc(34, 46, 34, C.ice, 0.12);
}
function spearTower(x, base, top, t, s = 1) {          // Floating Spear: the giant spire of the city centre with floating rings
  glowDisc(x, top + (base - top) * 0.35, Math.round(90 * s), C.violet, 0.16);
  glowDisc(x, top + 8 * s, Math.round(40 * s), C.glow, 0.18);
  const w = Math.max(2, Math.round(7 * s));
  poly([[x - w, base], [x - Math.round(w * 0.35), top + 20 * s], [x, top], [x + Math.round(w * 0.35), top + 20 * s], [x + w, base]], mix(C.dusk, C.violet_d, 0.35));
  line(x - Math.round(w * 0.2), top + 6 * s, x - Math.round(w * 0.6), base, mix(C.steel, C.violet, 0.3), 1);
  pset(x, top, C.white); pset(x, top + 1, C.glow);
  for (let k = 0; k < 4; k++) {                         // floating rings, each turning
    const y = Math.round(top + (16 + k * 18) * s), rx = Math.round((9 + k * 4) * s), ry = Math.max(1, Math.round(2 * s));
    const ph = t * (0.6 + k * 0.15) + k;
    for (let a = 0; a < 28; a++) {
      const u = a / 28 * Math.PI * 2 + ph, px = Math.round(x + Math.cos(u) * rx), py = Math.round(y + Math.sin(u) * ry);
      if (Math.sin(u) < 0) pset(px, py, rgba(C.glow_d, 0.8)); else pset(px, py, (a + k) % 7 === 0 ? C.white : C.glow);
    }
  }
  for (let j = 0; j < 9; j++) pset(x + (j % 2 ? 1 : -1), Math.round(top + 24 * s + j * 9 * s), (Math.floor(t * 3) + j) % 3 ? C.glow : C.frost);
}
function cityFar(hor, t, o = {}) {                      // the skyline of Floating Spear across the horizon, glowing
  const s = o.s || 1, x0 = o.x0 || 0, spear = o.spearX == null ? 150 : o.spearX;
  glowDisc(spear, hor - 10, 150, C.violet_d, 0.35);
  haze(hor - 70, hor + 2, mix(C.violet_d, C.glow_d, 0.3), 0);
  {                                                     // drawn every frame: a camera may fly along it
    for (let i = 0; i < 90; i++) {                      // back row: soft lavender silhouettes
      const x = x0 - 60 + Math.floor(TH(i, 9) * (PW + 120)), w = 3 + Math.floor(TH(i, 8) * 7), h = Math.round((8 + TH(i, 7) * 34) * s) * (Math.abs(x - spear) < 40 ? 1.5 : 1);
      rect(x, Math.round(hor - h), w, Math.round(h), mix(mix(C.dusk, C.violet_d, 0.5), HZ, 0.35));
    }
    for (let i = 0; i < 66; i++) {                      // front row: darker towers with lit windows
      const x = x0 - 60 + Math.floor(TH(i, 19) * (PW + 120)), w = 4 + Math.floor(TH(i, 18) * 9), h = Math.round((6 + TH(i, 17) * 30) * s) * (Math.abs(x - spear) < 30 ? 1.7 : 1);
      const y = Math.round(hor - h);
      rect(x - 1, y - 1, w + 2, Math.round(h) + 1, mix(C.night, C.ink, 0.4)); rect(x, y, w, Math.round(h), mix(C.dusk, C.night, 0.4));
      rect(x, y, 1, Math.round(h), mix(C.steel, C.violet, 0.25));
      for (let yy = y + 2; yy < hor - 1; yy += 3) for (let xx = x + 1; xx < x + w - 1; xx += 2) if (TH(xx * 13 + yy, i) > 0.62) pset(xx, yy, TH(xx, yy) > 0.7 ? C.glow : TH(xx, yy) > 0.4 ? mix(C.ice, C.violet, 0.4) : C.violet);
      if (TH(i, 16) > 0.7) { line(x + (w >> 1), y - 1, x + (w >> 1), y - 5, mix(C.steel_l, C.violet, 0.3), 1); }
    }
  }
  spearTower(spear, hor - 2, Math.round(hor - 118 * s), t, s);
  for (let i = 0; i < 9; i++) {                         // flying ships and sword lights crossing the city
    const sp = 6 + TH(i, 22) * 10, u = ((t * sp / PW + TH(i, 21)) % 1 + 1) % 1, dirr = TH(i, 23) > 0.5 ? 1 : -1;
    const x = Math.round(dirr > 0 ? u * (PW + 40) - 20 : PW + 20 - u * (PW + 40)), y = Math.round(hor - 30 * s - TH(i, 24) * 70 * s);
    pset(x, y, i % 3 ? C.glow : C.red); pset(x - dirr, y, rgba(C.glow, 0.5)); pset(x - 2 * dirr, y, rgba(C.glow, 0.25));
  }
  for (let i = 0; i < 4; i++) {                         // search beams sweeping the clouds
    const a = Math.sin(t * 0.35 + i * 1.7) * 0.5 - Math.PI / 2, bx = spear + (i - 1.5) * 26, L = 120;
    glowPoly([[bx - 1, hor - 8], [bx + 1, hor - 8], [bx + Math.cos(a + 0.05) * L, hor - 8 + Math.sin(a + 0.05) * L], [bx + Math.cos(a - 0.05) * L, hor - 8 + Math.sin(a - 0.05) * L]], C.glow, 0.02, 0.1);
  }
}
function plant23(x, hor, t) {                           // Special Waste Treatment Plant No. 23: chimneys and smoke
  const k = [[0, 46, 7], [14, 58, 8], [30, 40, 6]];
  for (const [dx, h, w] of k) {
    const cx = x + dx;
    rect(cx - 1, hor - h - 1, w + 2, h + 1, C.ink); rect(cx, hor - h, w, h, mix(C.night, C.dusk, 0.4)); rect(cx, hor - h, 1, h, mix(C.steel, C.dusk, 0.5));
    rect(cx, hor - h + 6, w, 1, mix(C.red, C.night, 0.5)); pset(cx + (w >> 1), hor - h - 1, (Math.floor(t * 2) + dx) % 2 ? C.red : mix(C.red, C.ink, 0.5));
    for (let i = 0; i < 7; i++) {
      const u = ((t * 0.05 + i / 7 + dx * 0.01) % 1 + 1) % 1, yy = Math.round(hor - h - 3 - u * 90), xx = Math.round(cx + w / 2 + u * u * 46 + Math.sin(i * 2.3 + u * 4) * 3), r = Math.round(3 + u * 13);
      disc(xx, yy, r, rgba(mix(C.smoke, C.violet_d, 0.3 + u * 0.3), 0.36 * Math.sin(Math.PI * Math.min(1, u * 1.15))));
    }
  }
  rect(x - 8, hor - 22, 52, 22, mix(C.night, C.ink, 0.3)); rect(x - 8, hor - 22, 52, 1, C.steel);
  for (let i = 0; i < 8; i++) pset(x - 5 + i * 6, hor - 15, TH(i, 33) > 0.5 ? mix(C.red, C.night, 0.3) : C.dusk);
}

// ================= Morning Sun Village =================
function tenement(x, y, w, h, o = {}) {                 // a cracked rental block: most windows dead, cobwebs, pipes
  const wall = o.wall || mix(C.dusk, C.night, 0.35), dk = mix(wall, C.ink, 0.35), lt = mix(wall, C.steel_l, 0.25);
  rect(x - 1, y - 1, w + 2, h + 1, C.ink); rect(x, y, w, h, wall); rect(x, y, 2, h, lt); rect(x + w - 3, y, 3, h, dk);
  rect(x - 2, y - 3, w + 4, 3, C.ink); rect(x - 1, y - 2, w + 2, 1, mix(C.steel, wall, 0.4));
  for (let i = 0; i < 5; i++) {                         // cracks
    let cx = x + 3 + Math.floor(TH(x + i, 41) * (w - 6)), cy = y + Math.floor(TH(x + i, 42) * h * 0.8);
    for (let k = 0; k < 7; k++) { pset(cx, cy, dk); cx += TH(cx, cy) > 0.5 ? 1 : -1; cy += 1; }
  }
  const ww = o.ww || 6, wh = o.wh || 8;
  for (let yy = y + 6, r = 0; yy + wh < y + h - 4; yy += wh + 7, r++) for (let xx = x + 5, c = 0; xx + ww < x + w - 4; xx += ww + 6, c++) {
    const lit = o.lit && o.lit[0] === r && o.lit[1] === c;
    rect(xx - 1, yy - 1, ww + 2, wh + 2, C.ink);
    if (lit) {
      vgrad(xx, yy, ww, wh, mix(C.glow, C.white, 0.3), C.glow_d);
      glowDisc(xx + (ww >> 1), yy + (wh >> 1), 26, C.glow, 0.22);
      if (o.silhouette) { rect(xx + 2, yy + 3, 3, wh - 3, C.ink); disc(xx + 3, yy + 3, 1, C.ink); }
    } else if (TH(xx * 7 + yy, x) > 0.9) {
      rect(xx, yy, ww, wh, mix(C.violet_d, C.night, 0.4)); if (Math.sin((o.t || 0) * 7 + xx) > 0.85) rect(xx, yy, ww, wh, mix(C.violet, C.night, 0.3));
    } else {
      rect(xx, yy, ww, wh, mix(C.ink, C.night, 0.5)); pset(xx + 1, yy + 1, mix(C.steel, C.ink, 0.3));
      if (TH(xx, yy * 3) > 0.7) { line(xx, yy, xx + 3, yy + 3, mix(C.steel_l, C.ink, 0.5), 1); }   // cobweb / broken pane
    }
    rect(xx - 1, yy + wh + 1, ww + 2, 1, mix(C.steel, wall, 0.3));
  }
  if (o.pipe) { rect(x + w - 6, y, 2, h, mix(C.steel, C.ink, 0.3)); for (let yy = y + 8; yy < y + h; yy += 18) rect(x + w - 7, yy, 4, 2, C.steel); }
}
function lamp(x, gy, t, broken) {                       // a street lamp; a broken one flickers
  line(x, gy, x, gy - 44, C.ink, 3); line(x, gy, x, gy - 44, mix(C.steel, C.night, 0.3), 1);
  line(x, gy - 44, x + 8, gy - 48, C.ink, 3); rect(x + 6, gy - 49, 5, 3, C.steel);
  const on = !broken || (Math.sin(t * 11) + Math.sin(t * 3.3)) > 0.4;
  if (on) { glowPoly([[x + 6, gy - 46], [x + 11, gy - 46], [x + 26, gy], [x - 9, gy]], C.ice, 0.18, 0.03); pset(x + 8, gy - 46, C.white); glowDisc(x + 8, gy - 46, 10, C.ice, 0.3); }
}
// A drawn camera move (the user, 20.12.2026): a shot without the hero is never a still plate. The camera flies over
// the world and every layer moves at its own depth (parallax), at the same pixel size: no zoom, no crop.
// P.move: {from: [x, y], to: [x, y], t0, dur} in grid px of the near layer; far layers move less.
// The camera runs on the real clock (window.CAM_T, 30 fps), not on the 12 fps drawing clock: a fly-over never
// steps in bursts. `lin`: an even speed over the whole shot (factory/shots.py), no stop at a cut.
function camAt(t, P) {
  const m = P.move; if (!m) return [0, 0];
  const tt = window.CAM_T == null ? t : window.CAM_T, u = Math.max(0, Math.min(1, (tt - (m.t0 || 0)) / (m.dur || 5)));
  const p = m.lin ? u : smooth(u), f = m.from || [0, 0], to = m.to || [0, 0];
  return [f[0] + (to[0] - f[0]) * p, f[1] + (to[1] - f[1]) * p];
}
function depth(cam, k, fn) { g.save(); g.translate(Math.round(-cam[0] * k), Math.round(-cam[1] * k)); fn(); g.restore(); }
function villageScene(t, P) {
  const mode = P.mode || "wide", hor = mode === "street" ? 150 : 196, cam = camAt(t, P);
  rect(0, 0, PW, PH, C.ink);
  depth(cam, 0.04, () => { g.save(); g.translate(-12, -20); g.scale(1, 1); nightSky(hor + 20, t); g.restore(); rect(-200, hor, PW + 400, PH, mix(C.night, C.violet_d, 0.25)); });
  depth(cam, 0.18, () => cityFar(hor, t, { spearX: mode === "street" ? 168 : 146, s: mode === "street" ? 1.0 : 1.35 }));
  if (mode !== "street") depth(cam, 0.35, () => plant23(12, hor, t));
  depth(cam, 0.35, () => haze(hor - 30, hor + 40, mix(C.smoke, C.violet_d, 0.4), 0.0));
  const ground = 300;
  depth(cam, 0.6, () => vgrad(-200, hor, PW + 400, ground - hor + 60, mix(C.night, C.violet_d, 0.25), C.night));
  if (mode === "wide") {
    depth(cam, 0.55, () => { for (let i = -4; i < 11; i++) tenement(-6 + i * 33, hor - 18 - Math.floor(TH(i + 9, 50) * 26), 30, 70, { wall: mix(mix(C.dusk, HZ, 0.35), C.night, 0.2), ww: 4, wh: 5, t }); });
    depth(cam, 0.55, () => tint(-80, hor - 50, PW + 160, 120, mix(C.smoke, C.violet_d, 0.35), 0.22));
    depth(cam, 1.0, () => {
      tenement(-150, 176, 60, 140, { t, wall: mix(C.dusk, C.night, 0.5) }); tenement(-80, 160, 76, 150, { t, pipe: true });
      tenement(4, 168, 66, 140, { t, pipe: true }); tenement(140, 150, 72, 158, { t, lit: [3, 2], silhouette: false });
      tenement(76, 196, 58, 112, { t, wall: mix(C.dusk, C.night, 0.55) }); tenement(220, 172, 64, 136, { t }); tenement(292, 158, 70, 150, { t, pipe: true });
    });
  } else {
    depth(cam, 0.55, () => tint(-80, hor - 30, PW + 160, 80, mix(C.smoke, C.violet_d, 0.35), 0.25));
    depth(cam, 1.0, () => { tenement(-120, 110, 104, 200, { t, ww: 7, wh: 9 }); tenement(-10, 120, 92, 190, { t, pipe: true, ww: 7, wh: 9 }); tenement(110, 92, 110, 218, { t, lit: [4, 1], silhouette: true, ww: 8, wh: 10 }); tenement(226, 116, 96, 194, { t, ww: 7, wh: 9 }); });
  }
  depth(cam, 1.0, () => {
    vgrad(-200, ground, PW + 400, PH - ground + 60, mix(C.night, C.ink, 0.25), C.ink);
    for (let i = 0; i < 20; i++) { const x = -80 + Math.floor(TH(i, 60) * (PW + 200)), y = ground + 6 + Math.floor(TH(i, 61) * 60); line(x, y, x + 8 + TH(i, 62) * 14, y + 2, mix(C.night, C.steel, 0.25), 1); }
    for (const [px, py, pw] of [[-40, 322, 30], [30, 318, 34], [118, 334, 46], [176, 312, 26], [260, 326, 40]]) {
      ell(px, py, pw >> 1, 3, mix(C.violet_d, C.night, 0.35));
      for (let k = 0; k < pw - 6; k += 3) { const sh = Math.sin(t * 2 + k * 0.6) > 0.3; pset(px - (pw >> 1) + 3 + k, py - 1 + (k % 2), sh ? C.glow : mix(C.violet, C.night, 0.3)); }
      pset(px - 3, py, C.frost);
    }
    for (let i = 0; i < 14; i++) piece(["plate", "gear", "beam", "tube"][i % 4], -60 + i * 24 + TH(i, 70) * 8, ground + 2 + TH(i, 71) * 6, 5 + TH(i, 72) * 4, TH(i, 73) * 3, 0.15, 0.3);
    if (mode === "street") {
      line(70, 150, 112, 160, C.ink, 1);
      for (let k = 0; k < 4; k++) { const x = 76 + k * 9, sw = Math.sin(t * 1.4 + k) * 1; rect(x + sw, 152 + k * 2, 5, 7, [C.steel, C.coat_d, C.violet_d, C.smoke][k]); }
      lamp(96, ground, t, true);
    } else { lamp(110, ground, t, true); lamp(-60, ground, t, false); lamp(270, ground, t, true); }
  });
  depth(cam, 1.25, () => villageFront(t, mode, ground));
  for (let i = 0; i < 5; i++) { const x = ((t * (3 + i) + i * 60) % (PW + 80)) - 40; tint(Math.round(x), hor + 20 + i * 18, 60, 6, mix(C.smoke, C.violet_d, 0.3), 0.14); }
  vignette(P.vig == null ? 0.55 : P.vig);
}
function villageFront(t, mode, ground) {               // the near ground under the captions: a rubble bank, a broken fence, the district sign
  const dk = mix(C.night, C.ink, 0.55), mid = mix(C.night, C.dusk, 0.4);
  poly([[-200, 326], [-90, 324], [-40, 330], [0, 330], [30, 318], [64, 326], [96, 314], [130, 324], [170, 312], [216, 322], [270, 316], [320, 326], [420, 322], [420, 400], [-200, 400]], dk);
  for (let i = -8; i < 30; i++) piece(["plate", "beam", "gear", "tube", "sword", "orb"][i % 6], 4 + i * 10 + TH(i, 150) * 6, 326 + TH(i, 151) * 40, 6 + TH(i, 152) * 7, TH(i, 153) * 6, 0.0, 0.45);
  for (let i = -6; i < 9; i++) { const x = 6 + i * 13, h = 26 + Math.floor(TH(i, 155) * 10), lean = Math.round((TH(i, 156) - 0.5) * 6); line(x, 330, x + lean, 330 - h, C.ink, 3); line(x, 330, x + lean, 330 - h, mid, 1); }
  line(-72, 314, 112, 308, C.ink, 2); line(-72, 320, 112, 314, C.ink, 1);
  if (mode === "wide") {                                // the district sign, rusty, one letter hanging
    const x = 150, y = 300; line(x + 4, 340, x + 4, y + 12, C.ink, 3); line(x + 52, 340, x + 52, y + 12, C.ink, 3);
    rect(x - 2, y - 2, 64, 22, C.ink); rect(x - 1, y - 1, 62, 20, mix(C.coat_d, C.dusk, 0.5)); rect(x - 1, y - 1, 62, 1, mix(C.coat_d, C.frost, 0.3));
    for (let i = 0; i < 10; i++) pset(x + Math.floor(TH(i, 157) * 60), y + Math.floor(TH(i, 158) * 18), mix(C.red, C.dusk, 0.5));
    text("УТРЕННЕЕ", x + 30, y + 2, { size: 8, color: C.frost, align: "c" }); text("СОЛНЦЕ", x + 30 + Math.round(Math.sin(t * 2) * 0.6), y + 11, { size: 8, color: C.ice, align: "c" });
  }
  glowDisc(118, 336, 30, C.violet, 0.12);
}

// ================= Li Yao's flat and workshop =================
function processor(x, y, s, h) {
  if (s >= 4) {                                          // a near one: a real little skull of crystal, sockets, a glyph glint
    const body = mix(mix(C.steel, C.ice, 0.2), C.night, h), dk = mix(body, C.ink, 0.45);
    rbox(x - s - 1, y - 1, 2 * s + 3, 2 * s + 3, body); rect(x - s + 1, y + 2 * s - 1, 2 * s - 1, 2, dk);
    rect(x - (s >> 1) - 1, y + s - 2, 2, 3, C.ink); rect(x + (s >> 1), y + s - 2, 2, 3, C.ink); pset(x, y + s + 2, C.ink);
    for (let k = -1; k <= 1; k++) pset(x + k * 2, y + 2 * s, C.ink);
    pset(x - s + 1, y + 1, mix(body, C.frost, 0.5)); pset(x + (s >> 1), y + s - 1, C.glow_d);
    return;
  }                        // an old crystal processor hanging like a skull
  const body = mix(mix(C.steel, C.ice, 0.15), C.night, h), dk = mix(body, C.ink, 0.4);
  rect(x - s - 1, y - 1, 2 * s + 3, 2 * s + 3, C.ink); rect(x - s, y, 2 * s + 1, 2 * s + 1, body);
  rect(x - s, y + 2 * s, 2 * s + 1, 1, dk); rect(x + s, y, 1, 2 * s + 1, dk); pset(x - s, y, mix(body, C.frost, 0.4));
  if (s >= 2) { pset(x - (s >> 1) - 1, y + s - 1, C.ink); pset(x + (s >> 1), y + s - 1, C.ink); pset(x, y + s + 1, dk); }   // the «eye sockets»
  if (s >= 3) { rect(x - 1, y + 2 * s - 1, 3, 1, C.ink); }
}
function ropes(t, o = {}) {                             // dozens of processors on ropes from the ceiling, swaying
  const n = o.n || 34, x0 = o.x0 == null ? (o.camX ? -90 : 0) : o.x0, x1 = o.x1 || (o.camX ? PW + 90 : PW), y1 = o.y1 || 150, big = o.big || 0, camX = o.camX || 0;
  for (let i = 0; i < n; i++) {
    const depth = TH(i, 80), h = 0.35 - depth * 0.35, x = Math.round(x0 + TH(i, 81) * (x1 - x0)), len = Math.round(16 + TH(i, 82) * (y1 - 30) * (0.4 + depth * 0.6));
    const sw = Math.round(Math.sin(t * (0.7 + TH(i, 83) * 0.5) + i) * (1 + depth)), sh = Math.round(-camX * (0.35 + depth * 0.9));
    line(x + sh, 0, x + sh + sw, len, mix(mix(C.coat_d, C.smoke, 0.5), C.night, h), 1);
    processor(x + sh + sw, len + 1, (depth > 0.6 ? 3 : depth > 0.3 ? 2 : 1) + (big && depth > 0.45 ? 3 : 0), h);
    if (TH(i, 84) > 0.8) pset(x + sh + sw, len + 3, (Math.floor(t * 2) + i) % 3 ? C.glow_d : C.glow);
  }
}
function bookshelf(x, y, w, h) {
  rect(x - 1, y - 1, w + 2, h + 2, C.ink); rect(x, y, w, h, mix(C.night, C.ink, 0.3));
  const cols = [C.red, C.violet_d, C.dusk, C.steel, C.coat_d, mix(C.red, C.night, 0.4), C.glow_d, C.smoke];
  for (let sy = y + 3, r = 0; sy + 18 < y + h; sy += 22, r++) {
    let bx = x + 2;
    while (bx < x + w - 3) {
      const bw = 2 + Math.floor(TH(bx, sy) * 3), bh = 12 + Math.floor(TH(bx * 3, sy) * 7), c = cols[Math.floor(TH(bx, sy * 2) * cols.length)];
      if (TH(bx, r) > 0.9) { bx += 3; continue; }
      rect(bx, sy + 18 - bh, bw, bh, c); rect(bx, sy + 18 - bh, 1, bh, mix(c, C.frost, 0.25)); pset(bx, sy + 20 - bh, mix(c, "#e8dcb0", 0.6));
      bx += bw + (TH(bx, 9) > 0.8 ? 1 : 0);
    }
    rect(x, sy + 18, w, 2, mix(C.coat_d, C.dusk, 0.5)); rect(x, sy + 20, w, 1, C.ink);
  }
}
function paperStack(x, gy, n) {
  for (let i = 0; i < n; i++) { const w = 18 + Math.floor(TH(x, i) * 6), dx = Math.floor(TH(i, x) * 4) - 2, c = [C.red, C.violet_d, C.dusk, C.coat_d, C.steel][i % 5];
    rect(x + dx - 1, gy - (i + 1) * 4 - 1, w + 2, 5, C.ink); rect(x + dx, gy - (i + 1) * 4, w, 3, c); rect(x + dx, gy - (i + 1) * 4 + 2, w, 1, "#c8bc94"); }
}
function mattress(x, y, w) {                            // the worn straw mattress: bed, table and chair
  const straw = mix(C.coat_d, C.smoke, 0.35);
  rect(x - 1, y - 1, w + 2, 12, C.ink); rect(x, y, w, 10, straw); rect(x, y + 7, w, 3, mix(straw, C.ink, 0.35)); rect(x, y, w, 1, mix(straw, C.frost, 0.3));
  for (let i = 0; i < w; i += 3) pset(x + i, y + 2 + (i % 2) * 3, mix(straw, C.ink, 0.25));
  for (let i = 0; i < 6; i++) line(x + 4 + i * (w / 6), y + 10, x + 2 + i * (w / 6), y + 13, mix(straw, C.ink, 0.2), 1);
}
function workWindow(x, y, w, h, t) {                    // the window: the city of Floating Spear at night
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  g.translate(x - 20, y - 70);
  nightSky(150, t); cityFar(150, t, { spearX: 70, s: 0.7 });
  g.restore();
  rect(x - 3, y - 3, w + 6, 3, C.ink); rect(x - 3, y + h, w + 6, 4, C.ink); rect(x - 3, y, 3, h, C.ink); rect(x + w, y, 3, h, C.ink);
  rect(x + (w >> 1) - 1, y, 2, h, C.ink); rect(x, y + (h >> 1) - 1, w, 2, C.ink);
  rect(x - 4, y + h + 1, w + 8, 2, mix(C.steel, C.dusk, 0.4));
  line(x + 6, y + 4, x + 14, y + 12, rgba(C.frost, 0.4), 1); line(x + w - 12, y + (h >> 1) + 6, x + w - 6, y + (h >> 1) + 12, rgba(C.frost, 0.3), 1);
}
function crate(x, y, w, h) {
  rect(x - 1, y - 1, w + 2, h + 2, C.ink); rect(x, y, w, h, mix(C.coat_d, C.dusk, 0.45)); rect(x, y, w, 2, mix(C.coat_d, C.frost, 0.2));
  rect(x + 2, y + 4, w - 4, 1, mix(C.dusk, C.ink, 0.3)); rect(x + 2, y + h - 4, w - 4, 1, mix(C.dusk, C.ink, 0.3)); rect(x + w - 2, y, 2, h, mix(C.dusk, C.ink, 0.3));
  line(x + 3, y + 5, x + w - 4, y + h - 5, mix(C.dusk, C.ink, 0.2), 1);
}
function roomBg(t, P) {
  const cam = P.cam || "room", floor = 244, cv = camAt(t, P);
  g.save(); g.translate(Math.round(-cv[0] * 0.55), 0);
  // the back wall: peeling plaster in dusk tones, panel seams, damp stains
  vgrad(-PW, 0, PW * 3, floor, mix(C.night, C.ink, 0.25), mix(C.dusk, C.night, 0.25));
  const wallFx = cached("wall" + cam, () => {
    for (let x = 0; x < PW; x += 36) rect(x, 0, 1, floor, mix(C.night, C.ink, 0.35));
    for (let i = 0; i < 9; i++) { const x = Math.floor(TH(i, 90) * PW), y = Math.floor(TH(i, 91) * 200), r = 6 + Math.floor(TH(i, 92) * 12); disc(x, y, r, rgba(mix(C.dusk, C.steel, 0.3), 0.35)); circ(x, y, r, rgba(C.ink, 0.25)); }
    for (let i = 0; i < 6; i++) { let x = Math.floor(TH(i, 95) * PW), y = Math.floor(TH(i, 96) * 160); for (let k = 0; k < 14; k++) { pset(x, y, mix(C.night, C.ink, 0.5)); x += TH(x, y + k) > 0.5 ? 1 : -1; y += 1; } }
  });
  g.drawImage(wallFx, -PW, 0); g.drawImage(wallFx, 0, 0); g.drawImage(wallFx, PW, 0);
  g.restore();
  g.save(); g.translate(Math.round(-cv[0]), 0);              // the room itself moves with the camera
  const win = cam === "holo" ? null : cam === "bench" ? [140, 34, 64, 84] : [132, 40, 70, 96];
  if (win) {
    workWindow(win[0], win[1], win[2], win[3], t);
    glowPoly([[win[0], win[1] + win[3]], [win[0] + win[2], win[1] + win[3]], [win[0] + win[2] - 30, floor + 30], [win[0] - 70, floor + 30]], mix(C.ice, C.violet, 0.4), 0.13, 0.03);
    for (let i = 0; i < 14; i++) { const u = ((t * 0.04 + TH(i, 99)) % 1), x = Math.round(win[0] - 40 * u + TH(i, 98) * win[2]), y = Math.round(win[1] + win[3] + u * 100); pset(x, y, rgba(C.frost, 0.5 * Math.sin(Math.PI * u))); }
  }
  if (cam === "room") { bookshelf(4, 70, 50, 174); rackWall(62, 52, t); }
  if (cam === "bench") { bookshelf(-6, 96, 40, 148); rackWall(40, 60, t); }
  if (cam === "holo") { bookshelf(166, 70, 50, 174); rackWall(118, 52, t, true); }
  g.restore();
  const camX = cv[0];
  ropes(t, Object.assign({ camX }, P.ropes || (cam === "holo" ? { n: 40, y1: 120 } : { n: 34, y1: cam === "bench" ? 110 : 140 }), P.move ? { n: Math.round((P.ropes || {}).n * 1.6 || 60) } : {}));
  // floor: dark planks, scuffs, cables
  g.save(); g.translate(Math.round(-cv[0]), 0);
  vgrad(-PW, floor, PW * 3, PH - floor, mix(C.dusk, C.night, 0.6), C.ink);
  for (let y = floor + 6; y < PH; y += 9) rect(-PW, y, PW * 3, 1, mix(C.night, C.ink, 0.45));
  for (let i = 0; i < 40; i++) { const x = Math.floor(TH(i, 101) * PW * 3) - PW, y = floor + 3 + Math.floor(TH(i, 102) * 90); rect(x, y, 1, 8, mix(C.night, C.ink, 0.45)); }
  rect(-PW, floor, PW * 3, 1, C.ink); rect(-PW, floor - 1, PW * 3, 1, mix(C.steel, C.dusk, 0.3));
  if (cam === "room") { mattress(8, 250, 70); paperStack(150, 246, 6); paperStack(178, 246, 9); junkCorner(196, 246, 26); }
  if (cam === "bench") { paperStack(4, 246, 7); junkCorner(200, 246, 30); }
  if (cam === "holo") { mattress(0, 252, 52); junkCorner(10, 246, 24); paperStack(186, 246, 5); }
  g.restore();
  g.save(); g.translate(Math.round(-cv[0] * 1.3), 0); roomFront(t, cam); g.restore();
}
function roomFront(t, cam) {                            // the near floor under the captions: heaps of salvaged parts, rim-lit by the lamp
  glowDisc(110, 262, 70, C.glow, 0.08);
  const heap = (x0, x1, top, seed) => {
    const pts = [[x0, 384]]; for (let i = 0; i <= 10; i++) { const u = i / 10, x = x0 + (x1 - x0) * u; pts.push([x, Math.round(top + (1 - Math.sin(Math.PI * u)) * 40 + TH(i, seed) * 8)]); } pts.push([x1, 384]);
    poly(pts, mix(C.night, C.ink, 0.45));
    for (let i = 0; i < 26; i++) { const u = TH(i, seed + 1), x = x0 + u * (x1 - x0), y = top + (1 - Math.sin(Math.PI * u)) * 40 + 4 + TH(i, seed + 2) * 50; piece(["gear", "plate", "orb", "tube", "beam", "sword"][i % 6], x, y, 4 + TH(i, seed + 3) * 5, TH(i, seed + 4) * 6, 0.0, 0.3 + (y - top) / 200); }
    for (let i = 1; i < pts.length - 2; i++) line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rgba(C.glow, 0.35), 1);   // the lamp's rim on the heap
  };
  heap(-120, -16, 306, 160); heap(-20, 84, 300, 170); heap(132, 236, 294, 180); heap(232, 340, 304, 190);
  if (typeof castProp === "function" && cam !== "holo") { castProp(g, "book_a", 34, 300, {}); castProp(g, "book_b", 38, 291, {}); castProp(g, "elixir_c", 176, 288, { t }); castProp(g, "talisman_b", 196, 292, { t }); }
  for (let i = 0; i < 6; i++) pset(10 + i * 34, 318 + (i % 2) * 22, (Math.floor(t * 2) + i) % 3 ? C.glow_d : C.glow);
}
function rackWall(x, y, t, flip) {                      // the wall of salvaged treasures: swords, talismans, elixirs
  const has = typeof castProp === "function";
  rect(x - 2, y - 4, 66, 3, C.ink); rect(x - 1, y - 3, 64, 1, mix(C.coat_d, C.dusk, 0.4));
  if (has) {
    castProp(g, "rack_sword_a", x + 10, y + 26, { ang: -Math.PI / 2 + 0.08 });
    castProp(g, "rack_sword_b", x + 28, y + 24, { ang: -Math.PI / 2 - 0.05, t });
    castProp(g, "rack_sword_c", x + 46, y + 36, { ang: -Math.PI / 2 + 0.03 });
    castProp(g, "talisman_a", x + 4, y + 62, { t }); castProp(g, "talisman_b", x + 14, y + 66, { t: t + 0.3 }); castProp(g, "talisman_a", x + 56, y + 60, { t: t + 0.6, frame: 2 });
  }
  const sy = y + 86;                                    // the elixir shelf
  rect(x - 2, sy, 66, 3, C.ink); rect(x - 1, sy, 64, 1, mix(C.coat_d, C.frost, 0.2));
  if (has) {
    const ps = ["elixir_a", "elixir_b", "elixir_c", "elixir_b", "elixir_a"];
    ps.forEach((p, i) => { castProp(g, p, x + 6 + i * 12, sy - 9, { t: t + i * 0.37 }); });
  }
  glowDisc(x + 20, sy - 8, 22, C.violet, 0.12); glowDisc(x + 30, sy - 8, 16, C.glow, 0.1);
}
function junkCorner(x, gy, w) {
  for (let i = 0; i < 16; i++) { const u = TH(i, x), px = x - w + u * w * 1.4, py = gy - 2 - (1 - Math.abs(u - 0.5) * 2) * w * 0.7 * TH(i, 111); piece(["gear", "plate", "tube", "orb", "beam", "sword"][i % 6], px, py, 3 + TH(i, 112) * 5, TH(i, 113) * 6, 0.1, 0.15); }
}
function lampGlow(x, y, t) {                             // the cyan crystal lamp: the main light inside
  const f = 1 + Math.sin(t * 5.3) * 0.04 + Math.sin(t * 1.7) * 0.05;
  glowDisc(x, y, Math.round(80 * f), C.glow, 0.22); glowDisc(x, y, 26, C.glow, 0.35);
  rect(x - 2, y - 3, 5, 5, C.ink); rect(x - 1, y - 2, 3, 3, C.glow); pset(x, y - 2, C.white);
}

// ================= props on the bench, the hologram, the lens =================
function cube(x, y, t, on, s = 1) {                     // the projector; on = 0..1 how blue it glows
  if (typeof castProp === "function") castProp(g, "projector", x, y, { t, scale: s, frame: 0 });
  if (on > 0) {
    glowDisc(x, y, Math.round(40 * on), C.glow, 0.45 * on);
    const k = Math.round(6 * s);
    tint(x - k, y - k, 2 * k, 2 * k, C.glow, 0.55 * on); pset(x - 2, y - 2, C.white);
  }
}
function partsFly(t, o) {                               // dismantling (dir 1) or assembling (dir -1): hundreds of parts, closed form
  const t0 = o.t0 || 0, dur = o.dur || 2.4, n = o.n || 70, cx = o.x, cy = o.y, dir = o.dir || 1;
  let p = smooth((t - t0) / dur); if (dir < 0) p = 1 - p;
  for (let i = 0; i < n; i++) {
    const row = Math.floor(i / 14), col = i % 14, tx = cx - 54 + col * 8 + (row % 2) * 3, ty = cy + 10 + row * 6;
    const lift = Math.sin(Math.PI * smooth((t - t0 - i * 0.012) / dur)) * (20 + TH(i, 120) * 30);
    const x = cx + (tx - cx) * p + Math.sin(i * 1.7) * 6 * (1 - Math.abs(p * 2 - 1)), y = cy + (ty - cy) * p - lift;
    const k = i % 5;
    if (k === 0) { pset(x, y, C.glow); pset(x + 1, y, C.glow_d); } else if (k === 1) rect(x, y, 2, 2, C.steel_l); else if (k === 2) { rect(x, y, 3, 1, C.frost); } else if (k === 3) pset(x, y, C.ice); else { rect(x, y, 2, 1, C.violet); }
  }
  if (p > 0.02 && p < 0.98) glowDisc(cx, cy - 6, 30, C.glow, 0.25);
}
function handsGlow(x, y, t, a) {                        // his hands wrapped in light, a blur
  if (a <= 0) return;
  for (let i = 0; i < 6; i++) { const u = t * 9 + i * 1.1, hx = x + Math.cos(u) * 7, hy = y + Math.sin(u * 1.3) * 4; glowDisc(Math.round(hx), Math.round(hy), 8, C.glow, 0.35 * a); pset(Math.round(hx), Math.round(hy), C.white); }
}
function airDigits(str, x, y, t, t0, o = {}) {           // the sword writes in the air: a glowing trail
  const p = smooth((t - t0) / (o.dur || 0.8)); if (p <= 0) return;
  g.save(); g.beginPath(); g.rect(0, 0, Math.round(x - 30 + 60 * p + 30), PH); g.clip();
  glowDisc(x, y + 6, 26, C.glow, 0.25 * p);
  text(str, x, y, { size: o.size || 16, color: C.frost, outline: C.glow_d, align: "c" });
  g.restore();
}
function holoLayer(name, fn, a, t) {                    // anything drawn by fn becomes a cyan hologram: tint, scanlines, flicker
  const cv = layer(name, fn), lg = cv.getContext("2d", { willReadFrequently: true });
  lg.save(); lg.globalCompositeOperation = "source-atop"; lg.fillStyle = rgba(C.glow, 0.55); lg.fillRect(0, 0, PW, PH);
  lg.fillStyle = rgba(C.frost, 0.18); for (let y = (Math.floor(t * 4) % 3); y < PH; y += 3) lg.fillRect(0, y, PW, 1);
  lg.globalCompositeOperation = "destination-out"; lg.fillStyle = "rgba(0,0,0,0.35)"; for (let y = 1; y < PH; y += 3) lg.fillRect(0, y, PW, 1);
  lg.restore();
  a = Math.min(1, a * 1.25); const fl = 0.95 + 0.05 * Math.sin(t * 2.3);
  g.save(); g.globalAlpha = a * fl; g.drawImage(cv, 0, 0); g.restore();
}
function holoRing(x, y, t, a) {
  for (let k = 0; k < 2; k++) for (let i = 0; i < 36; i++) {
    const u = i / 36 * Math.PI * 2 + t * (k ? -1.4 : 1.1), rx = 16 + k * 7, ry = 4 + k * 2, px = Math.round(x + Math.cos(u) * rx), py = Math.round(y + Math.sin(u) * ry);
    pset(px, py, rgba(i % 6 === 0 ? C.white : k ? C.glow_d : C.glow, a));
  }
}
function holoNews(t, x, base, a, o = {}) {
  glowPoly([[x - 5, base], [x + 5, base], [x + 62, base - 196], [x - 62, base - 196]], C.glow, 0.03 * a, 0.16 * a);
  holoRing(x, base - 4, t, a);
  holoLayer("holoN", () => {
    const cx0 = x + 8, cy0 = base - 150;                // the chart floats above-right of the anchor, never over his face
    rect(cx0, cy0, 54, 44, mix(C.night, C.glow_d, 0.3));
    for (let i = 0; i < 6; i++) { const h = 6 + Math.round(TH(i, 130) * 26 + Math.sin(t + i) * 2); rect(cx0 + 4 + i * 8, cy0 + 40 - h, 5, h, i % 3 === 2 ? C.red : C.glow); }
    line(cx0 + 2, cy0 + 26, cx0 + 50, cy0 + 6, C.frost, 1); pset(cx0 + 50, cy0 + 6, C.white);
    if (typeof castActor === "function") castActor(g, o.who || "anchor", o.talk === false ? "idle" : "talk", t, x - 20, base - 8, {});
  }, a, t);
  if (o.ticker) {                                      // the numbers of the news, readable: not tinted
    const list = o.ticker, k = Math.floor((t - (o.tickT != null ? o.tickT : o.t0 || 0)) / (o.step || 1.6)), it = list[Math.max(0, Math.min(list.length - 1, k))];
    if (it) {
      const up = it[0] !== "-", col = up ? C.glow : C.red, y = base - 172, ax = x + Math.round(textW(it, 16) / 2) + 10;
      text(it, x, y, { size: 16, color: col, outline: C.ink, align: "c" });
      for (let k = 0; k < 5; k++) rect(ax - k, up ? y + 2 + k : y + 12 - k, 2 * k + 1, 1, col);       // ▲ / ▼ drawn, the font has none
    }
  }
}
function holoStage(t, x, base, a) {
  glowPoly([[x - 5, base], [x + 5, base], [x + 90, base - 210], [x - 90, base - 210]], C.violet, 0.03 * a, 0.14 * a);
  holoRing(x, base - 4, t, a);
  holoLayer("holoS", () => {
    for (let r = 0; r < 7; r++) for (let i = 0; i < 26; i++) {         // a hundred thousand fans: rows of waving lights
      const px = x - 88 + i * 7 + (r % 2) * 3, py = base - 30 - r * 7 + Math.round(Math.sin(t * 6 + i * 0.7 + r) * 1.5);
      pset(px, py, (i + r) % 3 ? C.glow : C.violet); pset(px, py + 1, C.ink);
    }
    for (let k = 0; k < 3; k++) { const w = 70 - k * 18, y = base - 62 - k * 12; rect(x - w / 2, y, w, 12, mix(C.dusk, C.steel, 0.3)); rect(x - w / 2, y, w, 1, C.frost); }
    for (let i = 0; i < 6; i++) { const ang = -Math.PI / 2 + Math.sin(t * 0.9 + i) * 0.5, bx = x - 40 + i * 16; glowPoly([[bx, base - 92], [bx + 2, base - 92], [bx + Math.cos(ang + 0.06) * 120, base - 92 + Math.sin(ang + 0.06) * 120], [bx + Math.cos(ang - 0.06) * 120, base - 92 + Math.sin(ang - 0.06) * 120]], C.frost, 0.3, 0.0); }
    if (typeof castActor === "function") castActor(g, "lu_yinxi", "talk", t, x, base - 86, { fps: 3 });
    rect(x - 18, base - 120, 36, 4, C.frost); for (let s = 0; s < 6; s++) pset(x - 16 + s * 6, base - 121, C.white);   // the crystal zither
  }, a, t);
  for (let i = 0; i < 10; i++) {                        // notes rising from the stage, drawn
    const u = ((t * 0.5 + TH(i, 140)) % 1), nx = Math.round(x - 60 + TH(i, 141) * 120), ny = Math.round(base - 120 - u * 70), c = rgba(i % 2 ? C.glow : C.violet, 1 - u);
    rect(nx, ny + 4, 3, 2, c); rect(nx + 2, ny, 1, 5, c); rect(nx + 3, ny, 2, 1, c);
  }
}
function chipLens(t, P) {                               // the chip under the magnifier: three crystal layers of glyph arrays
  vgrad(0, 0, PW, PH, C.ink, mix(C.night, C.violet_d, 0.3));
  const cx = 108, cy = 140, R = 84;
  rect(0, 262, PW, 122, mix(C.coat_d, C.dusk, 0.55)); rect(0, 262, PW, 1, mix(C.coat_d, C.frost, 0.3)); rect(0, 263, PW, 1, C.ink);
  for (let i = 0; i < 425; i++) {                       // the 425 parts in rows on the bench
    const r = Math.floor(i / 34), c = i % 34, x = 6 + c * 6 + (r % 2) * 2, y = 268 + r * 9, k = (i * 7) % 5;
    if (k === 0) { rect(x, y, 3, 2, C.steel_l); pset(x, y, C.frost); } else if (k === 1) { pset(x, y, C.glow); pset(x + 1, y, C.glow_d); } else if (k === 2) rect(x, y, 2, 2, C.violet_d); else if (k === 3) rect(x, y + 1, 4, 1, C.ice); else disc(x + 1, y + 1, 1, C.steel);
  }
  glowDisc(108, 300, 90, C.glow, 0.08);
  glowDisc(cx, cy, 140, C.glow_d, 0.25);
  g.save(); g.beginPath(); g.arc(cx + 0.5, cy + 0.5, R, 0, Math.PI * 2); g.clip();
  vgrad(cx - R, cy - R, 2 * R, 2 * R, mix(C.night, C.glow_d, 0.35), mix(C.ink, C.violet_d, 0.4));
  const layers = [[C.glow, 0, 1], [C.violet, 9, 0.8], [C.frost, -9, 0.65]];
  const reveal = P.layers == null ? 3 : P.layers;
  layers.forEach(([col, off, a], L) => {
    if (L >= reveal) return;
    const rot = t * 0.05 * (L % 2 ? -1 : 1);
    g.save(); g.translate(cx + off, cy + off); g.rotate(rot); g.globalAlpha = a;
    for (let i = 0; i < 12; i++) for (let j = 0; j < 12; j++) {
      const x = -66 + i * 12, y = -66 + j * 12;
      if (TH(i + L * 31, j) > 0.55) { rect(x, y, 9, 1, col); }
      if (TH(j + L * 17, i) > 0.6) { rect(x, y, 1, 9, col); }
      if (TH(i * j + L, 3) > 0.86) { g.strokeStyle = col; g.lineWidth = 1; g.beginPath(); g.arc(x + 0.5, y + 0.5, 3, 0, Math.PI * 2); g.stroke(); pset(x, y, C.white); }
    }
    g.restore();
  });
  const pulse = (t * 0.7) % 1;
  g.strokeStyle = rgba(C.white, 0.5 * (1 - pulse)); g.beginPath(); g.arc(cx, cy, 10 + pulse * 80, 0, Math.PI * 2); g.stroke();
  g.restore();
  for (let k = 0; k < 4; k++) circ(cx, cy, R + k, k < 2 ? C.ink : k === 2 ? C.steel_l : C.steel);
  circ(cx, cy, R + 4, C.ink);
  line(cx + 60, cy + 62, cx + 96, cy + 130, C.ink, 9); line(cx + 60, cy + 62, cx + 96, cy + 130, mix(C.coat_d, C.dusk, 0.3), 6); line(cx + 59, cy + 62, cx + 93, cy + 128, C.coat_d, 1);
  glowPoly([[cx - 60, cy - 60], [cx - 40, cy - 72], [cx - 76, cy - 20]], C.frost, 0.25, 0.0);
  if (P.dizzy) { const a = smooth((t - (P.dizzyT || 0)) / 1.5); g.save(); g.globalAlpha = 0.25 * a; g.translate(cx, cy); g.rotate(t * 0.8); g.drawImage(_cv, -cx, -cy); g.restore(); }
}
// Life in a held room shot (user 20.12.2026: «чуть больше движений»): dust motes drift through the lamp light and
// glint when they pass the beam; a pure function of t, so a shot across several lines never restarts it.
function dust(t, cam) {
  const lx = cam === "holo" ? 30 : 112, ly = 200;
  for (let i = 0; i < 46; i++) {
    const sp = 0.6 + TH(i, 401) * 1.4, ph = TH(i, 402) * 400;
    const x = Math.round(((TH(i, 403) * 300 - 40 + Math.sin((t + ph) * 0.35) * 14 + (t * sp * 1.5)) % 300 + 300) % 300 - 40);
    const y = Math.round(40 + ((TH(i, 404) * 210 - t * sp * 2.2) % 210 + 210) % 210 + Math.sin((t + ph) * 0.9) * 3);
    const near = Math.max(0, 1 - Math.hypot(x - lx, y - ly) / 120);
    const a = 0.12 + near * 0.55 * (0.6 + 0.4 * Math.sin(t * 3 + i));
    pset(x, y, rgba(near > 0.4 ? C.glow : C.frost, a));
  }
}
