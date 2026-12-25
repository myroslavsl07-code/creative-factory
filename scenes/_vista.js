// _vista.js: the backgrounds, third generation (user 22.12.2026: «задники хреновастенькие»). Built on composition, not on clutter:
//   one light (the moon), big readable silhouettes, air between the depths (far = pale and flat, near = dark), one landmark per place,
//   a calm floor for the people and a nearly black foreground under the captions. Needs _px.js, _world.js (gship).
// vistaBack(t, place, cam)  draws everything behind the people;  vistaFront(t, place, cam) the foreground and the air in front of them.
// VISTA[place] = {pal, moon:[x,y,r], land: landmark, lx, floor: deck|shore|trail|ridge, seed}.
// ---------- smooth motion (user 22.12.2026: «картинка дёргается») ----------
// The art keeps the 216x384 grid, but the main canvas is 1080x1920: a thing that MOVES is placed by screen pixels (1/5 of a grid pixel),
// so a slow camera glides instead of jumping 5 px at a time. sp() rounds a position: to 1/5 on the screen, to a whole pixel in a cached layer.
_cv.width = PW * 5; _cv.height = PH * 5; MAIN.setTransform(5, 0, 0, 5, 0, 0); MAIN.imageSmoothingEnabled = false;
window.CANVAS_ONLY = true;                                            // the whole picture is _cv: factory/scenes.py takes frames straight from it
const sp = (v) => g === MAIN ? Math.round(v * 5) / 5 : Math.round(v);
rect = function (x, y, w, h, c) { g.fillStyle = c; if (g === MAIN) g.fillRect(sp(x), sp(y), Math.round(w), Math.round(h)); else g.fillRect(x | 0, y | 0, w | 0, h | 0); };
pset = function (x, y, c) { g.fillStyle = c; if (g === MAIN) g.fillRect(sp(x), sp(y), 1, 1); else g.fillRect(x | 0, y | 0, 1, 1); };
contactShadow = function (cx, y, w) { g.fillStyle = "rgba(6,8,16,0.24)"; for (let j = -2; j <= 2; j++) { const k = Math.round(w * Math.sqrt(Math.max(0, 1 - (j * j) / 6.5))); g.fillRect(sp(cx) - k, y + j, 2 * k + 1, 1); } };
// a figure built of whole pixels is drawn at a whole position and carried by the fraction
const glide = (f) => function (x, y, ...a) { const X = Math.floor(x), Y = Math.floor(y); g.save(); g.translate(sp(x - X), sp(y - Y)); try { return f(X, Y, ...a); } finally { g.restore(); } };
gship = glide(gship); if (typeof swordProp === "function") swordProp = glide(swordProp); if (typeof bigShip === "function") bigShip = glide(bigShip); if (typeof _sword === "function") _sword = glide(_sword); if (typeof _sil === "function") _sil = glide(_sil);
const clock = (t) => window.CAM_T == null ? t : window.CAM_T;             // 30 fps, not the 12 fps drawing clock
const VX = 170, VW = PW + 2 * VX;                                   // cached layers are wider than the frame: real drawing, no mirrors
const VPAL = {
  night:  { sky: ["#0b0d1a", "#141a33", "#20305a", "#365487", "#5d86b8", "#9cc3e0"], fog: "#7fa9cf", dark: "#0c1020", rim: "#d8ecfa", glow: "#65d9f5", moon: "#e6f1fb" },
  violet: { sky: ["#0d0a1c", "#1c1538", "#33265f", "#54418f", "#8469bb", "#c3a8dd"], fog: "#9a86cf", dark: "#110d22", rim: "#f0e4ff", glow: "#a8b4ff", moon: "#f3ebff" },
  teal:   { sky: ["#071018", "#0c2230", "#12404f", "#1f6a74", "#48a3a0", "#a5dccb"], fog: "#6dbdb4", dark: "#081418", rim: "#dcfaf0", glow: "#65f5dc", moon: "#e8fbf4" },
  storm:  { sky: ["#090a10", "#141722", "#252a3a", "#3f4559", "#686c84", "#a59fb0"], fog: "#85869d", dark: "#0a0b12", rim: "#ffd9d2", glow: "#ff7a6b", moon: "#f2dcd8" },
};
const VISTA = {
  heaps:     { pal: "night",  moon: [150, 92, 44], land: "wreck", lx: 60, floor: "deck", seed: 3 },
  slab:      { pal: "night",  moon: [64, 84, 36],  land: "golem", lx: 160, floor: "deck", seed: 11 },
  lake:      { pal: "teal",   moon: [118, 78, 40], land: "swords", lx: 150, floor: "shore", seed: 21 },
  lakeshore: { pal: "teal",   moon: [118, 78, 40], land: "swords", lx: 150, floor: "shore", seed: 21 },
  road:      { pal: "violet", moon: [166, 104, 38], land: "gate", lx: 70, floor: "trail", seed: 31 },
  canyon:    { pal: "violet", moon: [108, 74, 34], land: "swords", lx: 96, floor: "trail", seed: 41 },
  dump:      { pal: "teal",   moon: [48, 96, 46],  land: "wreck", lx: 170, floor: "deck", seed: 51 },
  ridge:     { pal: "storm",  moon: [54, 118, 50], land: "spire", lx: 176, floor: "ridge", seed: 61 },
};
const _vc = {};
function vlayer(name, fn) {
  if (!_vc[name]) { const cv = document.createElement("canvas"); cv.width = VW; cv.height = PH; const lg = cv.getContext("2d", { willReadFrequently: true }); lg.imageSmoothingEnabled = false; const keep = g; g = lg; g.save(); g.translate(VX, 0); try { fn(cv); } finally { g.restore(); g = keep; } _vc[name] = cv; }
  return _vc[name];
}
const vput = (cv, cam, k) => g.drawImage(cv, sp(-cam * k) - VX, 0);
const vh = (i, j) => hash(i * 13 + 7, j * 29 + 3, 11);
const vn = (x, s) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hash(i, s, 2) * (1 - u) + hash(i + 1, s, 2) * u; };
const fbm = (x, s) => vn(x, s) * 0.55 + vn(x * 2.1, s + 1) * 0.28 + vn(x * 4.3, s + 2) * 0.17;

// silhouette pieces in one flat colour (the light is added afterwards, on the whole layer)
function sil(k, x, y, s, a, c) {
  const P2 = (u, v) => [x + u * Math.cos(a) - v * Math.sin(a), y + u * Math.sin(a) + v * Math.cos(a)], po = (l) => poly(l.map(([u, v]) => P2(u * s, v * s).map(Math.round)), c);
  if (k === 0) { po([[-0.05, -0.05], [0.9, -0.05], [1, 0], [0.9, 0.05], [-0.05, 0.05]]); po([[0.12, -0.2], [0.18, -0.2], [0.18, 0.2], [0.12, 0.2]]); }          // a sword stuck blade up
  else if (k === 1) { const r = sp(s * 0.36); disc(sp(x), sp(y), r, c); for (let i = 0; i < 10; i++) { const q = a + i * Math.PI / 5; rect(sp(x + Math.cos(q) * r) - 2, sp(y + Math.sin(q) * r) - 2, 5, 5, c); } g.save(); g.globalCompositeOperation = "destination-out"; disc(sp(x), sp(y), sp(r * 0.45), "#000000"); g.restore(); }
  else if (k === 2) po([[-0.5, -0.28], [0.35, -0.34], [0.5, 0.1], [0.3, 0.34], [-0.45, 0.3]]);                         // a hull plate
  else if (k === 3) { po([[0, -0.045], [1, -0.045], [1, 0.045], [0, 0.045]]); po([[0.3, -0.045], [0.36, -0.045], [0.5, 0.25], [0.44, 0.25]]); po([[0.6, 0.045], [0.66, 0.045], [0.8, -0.22], [0.74, -0.22]]); }     // a broken girder
  else if (k === 4) { po([[-0.4, -0.4], [0.4, -0.4], [0.4, 0.4], [-0.4, 0.4]]); }                                        // a crate
  else { for (let i = 0; i < 3; i++) po([[-0.1 + i * 0.22, 0.4], [-0.02 + i * 0.22, 0.4], [0.06 + i * 0.26, -0.5 + i * 0.1], [0.0 + i * 0.26, -0.5 + i * 0.1]]); }       // bent pipes
}
// light a flat layer: rim on edges that face the moon, soft falloff down each column, a little tone noise in big patches
function lit(cv, o) {
  const cg = cv.getContext("2d", { willReadFrequently: true }), id = cg.getImageData(0, 0, VW, PH), d = id.data, top = hex2(o.top), bot = hex2(o.bot), rim = hex2(o.rim), src = new Uint8Array(VW * PH);
  for (let i = 0; i < VW * PH; i++) src[i] = d[i * 4 + 3] > 100 ? (d[i * 4] >> 4) + 1 : 0;                      // alpha + which tone the piece had
  const mx = o.moonX + VX;
  for (let x = 0; x < VW; x++) { let y0 = -1; const side = x < mx ? 1 : -1;
    for (let y = 0; y < PH; y++) { const i = y * VW + x, s = src[i]; if (!s) { if (y0 >= 0 && !src[Math.min(VW * PH - 1, i + VW * 2)]) y0 = -1; d[i * 4 + 3] = 0; continue; }
      if (y0 < 0) y0 = y;
      const k = Math.min(1, (y - y0) / o.fall), tone = ((s - 1) / 15 - 0.5) * (o.tone || 0.2);
      let c = [0, 1, 2].map((n) => top[n] + (bot[n] - top[n]) * k + tone * 90 * (1 - k * 0.5));
      const up = y > 0 ? src[i - VW] : 1, sd = src[i + side] , dg = y > 0 ? src[i - VW + side] : 1;
      const e = (!up ? 1 : (!sd ? 0.75 : (!dg ? 0.5 : (up !== s && o.inner ? o.inner : 0)))) * o.rimA * Math.max(0.15, 1 - Math.abs(x - mx) / 230);
      c = c.map((v, n) => v + (rim[n] - v) * e);
      d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; d[i * 4 + 3] = 255; } }
  cg.putImageData(id, 0, 0);
}
const TN = ["#101010", "#404040", "#707070", "#a0a0a0", "#d0d0d0"];     // piece tones, read back by lit()
function heap(topY, seed, n, smin, smax, bias) {                        // a ridge of junk: a solid body, big pieces on its line, few in the body
  for (let x = -VX; x < PW + VX; x++) { const y = sp(topY(x)); rect(x, y, 1, PH - y, TN[1]); }
  for (let i = 0; i < n; i++) { const x = -VX + vh(i, seed) * VW, s = smin + Math.pow(vh(i, seed + 1), 2.2) * (smax - smin), y = topY(x), on = i % 3 !== 0, kind = [0, 2, 3, 1, 2, 5, 4, 3][Math.floor(vh(i, seed + 2) * 8)];
    const a = kind === 0 || kind === 3 ? -Math.PI / 2 + (vh(i, seed + 3) - 0.5) * 1.7 : (vh(i, seed + 3) - 0.5) * 1.4;
    sil(kind, x, on ? y + s * 0.12 : y + s * 0.3 + Math.pow(vh(i, seed + 4), bias || 1) * 70, s, a, TN[Math.floor(vh(i, seed + 5) * 5)]); }
}
function landmark(k, x, base, c) {                                      // one huge readable thing per place, in the haze
  const po = (l, q) => poly(l.map(([u, v]) => [sp(x + u), sp(base + v)]), q || c);
  if (k === "wreck") { for (let i = 0; i <= 60; i++) { const u = i / 60 * Math.PI, w = Math.cos(u) * 74, h = Math.sin(u) * 62; rect(sp(x + w), sp(base - h * 0.95 + w * 0.18), 3, sp(h + 30), TN[(i >> 2) % 2 ? 2 : 1]); } po([[-92, 10], [-60, -22], [96, 8], [104, 22]], TN[2]); po([[74, 6], [120, -10], [128, 0], [118, 10], [80, 24]], TN[3]); for (let i = -4; i <= 4; i++) rect(x + i * 15, base - 4 + sp(i * 2.6), 5, 3, "#f0f0f0"); po([[-20, -50], [-6, -92], [0, -92], [-4, -48]], TN[1]); }
  else if (k === "golem") { po([[-34, 40], [-38, -20], [-26, -52], [26, -54], [38, -18], [36, 40]], TN[1]); po([[-14, -52], [-17, -84], [-8, -94], [12, -94], [18, -82], [14, -52]], TN[2]); po([[-38, -44], [-60, -30], [-66, 20], [-50, 24], [-40, -10]], TN[2]); po([[36, -46], [58, -26], [54, 30], [40, 30]], TN[1]); rect(x - 9, base - 78, 6, 3, "#f0f0f0"); rect(x + 5, base - 78, 6, 3, "#f0f0f0"); disc(x, base - 26, 9, TN[3]); disc(x, base - 26, 4, "#f0f0f0"); }
  else if (k === "swords") { [[-30, 128, -0.12, 15], [16, 168, 0.07, 20], [56, 104, 0.24, 12]].forEach(([dx, L, a, w], i) => { const q = (u, v) => [sp(x + dx + Math.sin(a) * u + Math.cos(a) * v), sp(base + 20 - Math.cos(a) * u + Math.sin(a) * v)]; poly([q(0, -w / 2), q(L * 0.66, -w / 2), q(L * 0.66, w / 2), q(0, w / 2)], TN[1 + i % 2]); poly([q(L * 0.66, -w * 1.5), q(L * 0.71, -w * 1.7), q(L * 0.71, w * 1.7), q(L * 0.66, w * 1.5)], TN[3]); poly([q(L * 0.71, -w * 0.25), q(L * 0.96, -w * 0.25), q(L * 0.96, w * 0.25), q(L * 0.71, w * 0.25)], TN[1]); const e = q(L, 0); disc(e[0], e[1], sp(w * 0.42), TN[3]); }); }
  else if (k === "gate") { po([[-64, 40], [-60, -92], [-40, -96], [-36, 40]], TN[1]); po([[36, 40], [40, -96], [60, -92], [64, 40]], TN[1]); po([[-78, -84], [-70, -112], [70, -112], [78, -84]], TN[2]); po([[-90, -112], [-60, -126], [60, -126], [90, -112]], TN[1]); for (let i = -4; i <= 4; i++) rect(x + i * 12 - 2, base - 101, 5, 6, "#f0f0f0"); po([[-36, -40], [36, -52], [36, -46], [-36, -34]], TN[2]); }
  else if (k === "ribs") { for (let i = 4; i >= 0; i--) { const w = 104 - i * 15, h = 176 - i * 22, cx = x + i * 7, th = 9 - i, pt = (q, u) => [sp(cx + Math.cos(u) * q * (w / 100)), sp(base + 40 - Math.pow(Math.sin(u), 0.8) * q * (h / 100))], o = [], n = []; for (let a = 0; a <= 32; a++) { const u = a / 32 * Math.PI; if (i % 2 && u > 1.15 && u < 1.45) continue; const c = th * (0.55 + 0.6 * Math.sin(u)); o.push([u, c]); }
      for (let a = 1; a < o.length; a++) if (o[a][0] - o[a - 1][0] < 0.15) poly([pt(100, o[a - 1][0]), pt(100, o[a][0] + 0.01), pt(100 - o[a][1], o[a][0] + 0.01), pt(100 - o[a - 1][1], o[a - 1][0])], TN[3 - (i % 2)]); } po([[-16, -128], [40, -136], [46, -128], [-12, -118]], TN[2]); }      // the ribcage of a dead beast-ship arches over the pass
  else if (k === "spire") { po([[-14, 40], [-5, -128], [0, -160], [5, -128], [16, 40]], TN[1]); [[-40, 22], [-84, 15], [-120, 9]].forEach(([v, w]) => { po([[-w, v], [w, v - 4], [w - 3, v + 3], [-w + 3, v + 6]], TN[3]); }); rect(x - 1, base - 164, 3, 4, "#f0f0f0"); }
}
function vsky(V, C2) {
  const S = C2.sky, hor = 208, n = 26;
  for (let i = 0; i < n; i++) { const u = i / (n - 1), q = Math.pow(u, 1.25) * (S.length - 1), a = Math.min(S.length - 2, Math.floor(q)), c = mix(S[a], S[a + 1], q - a), y0 = sp(u * hor * (n - 1) / n), y1 = sp((i + 1) / n * hor); rect(-VX, y0, VW, y1 - y0 + 1, c); if (i) for (let x = -VX; x < PW + VX; x += 2) pset(x + (i % 2), y0 - 1, c); }
  rect(-VX, hor, VW, PH - hor, S[S.length - 1]);
  if (!V.day) for (let i = 0; i < 150; i++) { const y = Math.pow(vh(i, V.seed), 1.6) * 130, b = vh(i, V.seed + 1); pset(sp(-VX + vh(i, V.seed + 2) * VW), sp(y), mix(S[1], C2.moon, 0.25 + b * 0.6)); }
}
function vmoon(V, C2) {
  const [mx, my, r] = V.moon; glowDisc(mx, my, r * 3, C2.moon, 0.32); glowDisc(mx, my, sp(r * 1.7), C2.moon, 0.28);
  disc(mx, my, r, mix(C2.moon, C2.fog, 0.18)); g.save(); g.beginPath(); g.arc(mx + 0.5, my + 0.5, r, 0, 7); g.clip(); disc(mx - sp(r * 0.12), my - sp(r * 0.12), r - 2, C2.moon);
  for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) { if (x * x + y * y > r * r) continue; const q = (fbm((x + 90 + 9 * vn(y / 7, 5)) / (r * 0.5), 71) + fbm((y + 90 + 9 * vn(x / 7, 6)) / (r * 0.4), 77)) / 2 + 0.12 * (x - y) / r; if (q > 0.56) pset(mx + x, my + y, mix(C2.moon, C2.fog, q > 0.66 ? 0.34 : 0.2)); }
  [[-0.45, 0.35, 0.1], [0.1, -0.55, 0.08], [0.5, 0.45, 0.09]].forEach(([u, v, q]) => { circ(sp(mx + u * r), sp(my + v * r), Math.max(2, sp(q * r)), mix(C2.moon, C2.fog, 0.28)); }); g.restore();
}
function vcloud(V, C2, y, h, seed, c, edge) {                            // a flat-bottomed bank of cloud with a lit upper edge
  for (let x = -VX; x < PW + VX; x++) { const q = vn(x / 74, seed) - 0.4; if (q <= 0) continue; const puff = Math.abs(Math.sin(x / 11 + seed)) * 3.4 + Math.abs(Math.sin(x / 23 + seed * 2)) * 4, hh = sp(Math.min(1, q * 3.2) * (h * 0.36 + puff)), y0 = y - hh; rect(x, y0, 1, hh + sp(Math.min(1, q * 4) * (2 + vn(x / 14, seed + 7) * 3)), c); pset(x, y0, edge); if (hh > 4) pset(x, y0 + 1, mix(edge, c, 0.55)); }
  for (let i = 0; i < 9; i++) { const x = sp(-VX + vh(i, seed + 60) * VW), w = 24 + sp(vh(i, seed + 61) * 60), yy = y + 5 + sp(vh(i, seed + 62) * 9); rect(x, yy, w, 1, c); rect(x + 6, yy + 1, w - 14, 1, mix(c, edge, 0.12)); }
}
function fogBand(y0, y1, c, a) { const gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, rgba(c, 0)); gr.addColorStop(0.75, rgba(c, a)); gr.addColorStop(1, rgba(c, a * 0.85)); g.fillStyle = gr; g.fillRect(0, y0, PW, y1 - y0); }
function mist(t, y, h, c, a, speed, cam, seed) { for (let i = 0; i < 7; i++) { const w = 60 + vh(i, seed) * 70, x = ((vh(i, seed + 1) * 420 + t * speed * (0.6 + vh(i, seed + 2)) - cam) % 420 + 420) % 420 - 100, yy = y + (vh(i, seed + 3) - 0.5) * h, gr = g.createRadialGradient(0, 0, 0, 0, 0, 1); g.save(); g.translate(sp(x), sp(yy)); g.scale(w, h * 0.55); gr.addColorStop(0, rgba(c, a)); gr.addColorStop(1, rgba(c, 0)); g.fillStyle = gr; g.fillRect(-1, -1, 2, 2); g.restore(); } }

const FLOORY = 226;
function vfloor(V, C2) {
  const kind = V.floor, a = mix(C2.sky[3], C2.dark, 0.2), b = mix(C2.sky[1], C2.dark, 0.55), Y1 = 262;
  if (kind === "shore") {                                                 // still water to the horizon, a walkway of old hull in front
    for (let y = 204; y < PH; y++) rect(-VX, y, VW, 1, mix(mix(C2.sky[4], C2.sky[3], 0.4), C2.dark, Math.min(0.9, Math.pow((y - 204) / 120, 0.7))));
  }
  for (let y = FLOORY; y <= Y1; y++) { const k = (y - FLOORY) / (Y1 - FLOORY);
    for (let x = -VX; x < PW + VX; x++) { const e = kind === "deck" ? 0 : sp(fbm(x / 26, V.seed + 40) * 9); if (y < FLOORY + e) continue; pset(x, y, y === FLOORY + e ? mix(a, C2.rim, 0.55) : mix(a, b, Math.min(1, k * 1.15 + (kind === "deck" ? 0 : (vn(x / 5, y) - 0.5) * 0.12)))); } }
  if (kind === "deck") { for (const y of [231, 238, 248]) rect(-VX, y, VW, 1, mix(b, C2.dark, 0.5)); for (let i = -26; i <= 26; i++) line(108 + i * 13, FLOORY + 1, 108 + i * 25, Y1, mix(b, C2.dark, 0.35), 1); for (let i = 0; i < 40; i++) { const x = -VX + vh(i, V.seed + 50) * VW, y = 228 + vh(i, V.seed + 51) * 28; rect(sp(x), sp(y), 3 + sp(vh(i, V.seed + 52) * 7), 1, mix(a, C2.rim, 0.25)); } }
  else for (let i = 0; i < 46; i++) { const x = sp(-VX + vh(i, V.seed + 50) * VW), y = sp(238 + vh(i, V.seed + 51) * 20), w = 2 + sp(vh(i, V.seed + 52) * 5); rect(x, y, w, 2, mix(b, C2.dark, 0.6)); rect(x, y - 1, w, 1, mix(a, C2.rim, 0.3)); }
  // moonlight lies on the floor under the moon
  g.save(); g.translate(V.moon[0], 236); g.scale(1, 0.16); glowDisc(0, 0, 96, C2.moon, 0.5); g.restore();
  rect(-VX, Y1 + 1, VW, 2, mix(a, C2.dark, 0.15)); rect(-VX, Y1 + 3, VW, PH - Y1, C2.dark); vgrad(-VX, Y1 + 3, VW, 34, mix(b, C2.dark, 0.35), C2.dark);
}
function vistaBack(t, place, cam) {
  t = clock(t);
  const V = VISTA[place] || VISTA.heaps, C2 = VPAL[V.pal], N = place + "|", moonX = V.moon[0], S = C2.sky;
  vput(vlayer(N + "sky", () => { vsky(V, C2); vmoon(V, C2); }), cam, 0.03);
  const cloud = (i, y, h, k, m) => vput(vlayer(N + "cl" + i, () => vcloud(V, C2, y, h, V.seed + i * 9, mix(S[2 + i % 2], S[4], m), mix(S[4], C2.moon, 0.6))), cam - t * (0.8 + i) * 6 * 0.1 / k, k);
  cloud(1, 74, 20, 0.05, 0.12); cloud(2, 128, 26, 0.08, 0.35);
  // ships: a few, sized by distance, with a light below (the story's garbage fleet)
  [[34, 60, 46, 0.62, 1], [186, 44, 30, 0.74, 2], [120, 134, 22, 0.86, 3]].forEach(([x, y, w, hz, sd]) => gship(x - cam * (1 - hz) * 0.35 + t * (1.6 - hz) * 1.6 + Math.sin(t * 0.3 + sd) * 1.5, y + Math.sin(t * 0.6 + sd) * 1.2, w, hz, t, sd));
  vput(vlayer(N + "far", (cv) => { heap((x) => 188 - fbm(x / 46, V.seed) * 46, V.seed + 100, 70, 8, 40); lit(cv, { top: mix(S[4], S[5], 0.25), bot: mix(S[5], S[4], 0.4), rim: C2.rim, rimA: 0.35, fall: 50, tone: 0.05, moonX }); }), cam, 0.16);
  fogBand(140, 206, C2.fog, 0.45);
  vput(vlayer(N + "land", (cv) => { landmark(V.land, V.lx, 196, TN[1]); lit(cv, { top: mix(S[3], S[4], 0.45), bot: mix(S[4], S[5], 0.35), rim: C2.rim, rimA: 0.6, fall: 120, tone: 0.2, moonX, inner: 0.16 }); }), cam, 0.28);
  // the landmark's own lamps breathe
  const lp = 0.55 + 0.45 * Math.sin(t * 1.7), LX = V.lx - cam * 0.28; if (V.land === "golem") { glowDisc(sp(LX), 170, 16, C2.glow, 0.45 * lp); glowDisc(sp(LX) - 6, 119, 7, C2.glow, 0.6 * lp); glowDisc(sp(LX) + 8, 119, 7, C2.glow, 0.6 * lp); }
  if (V.land === "spire") glowDisc(sp(LX), 33, 12, C2.glow, 0.7 * lp); if (V.land === "wreck") for (let i = -4; i <= 4; i++) glowDisc(sp(LX + i * 15 + 2), 193 + sp(i * 2.6), 6, C2.glow, 0.3 * (Math.sin(t * 2 + i * 2) > -0.4 ? 1 : 0.2));
  mist(t, 190, 30, C2.fog, 0.34, 5, cam * 0.3, 201);
  vput(vlayer(N + "mid", (cv) => { heap((x) => 214 - fbm(x / 38, V.seed + 5) * 44 - (place === "canyon" ? Math.pow(Math.min(1, Math.abs(x - 108) / 100), 1.4) * 110 : 0), V.seed + 200, 64, 14, 62, 1.4); lit(cv, { top: mix(S[2], S[3], 0.55), bot: mix(S[3], S[2], 0.25), rim: C2.rim, rimA: 0.8, fall: 60, tone: 0.2, moonX, inner: 0.22 }); }), cam, 0.55);
  fogBand(186, 232, C2.fog, 0.3);
  if (V.floor === "shore") { /* the moon's broken path on the water is drawn over the floor */ }
  vput(vlayer(N + "floor", () => vfloor(V, C2)), cam, 1);
  if (V.floor === "shore") for (let y = 208; y < 228; y += 2) { const w = 6 + (y - 208) * 0.9; rect(sp(moonX - cam * 0.05 - w / 2 + Math.sin(t * 1.6 + y) * 3), y, sp(w), 1, mix(S[4], C2.moon, 0.7)); }
  mist(t, 222, 16, C2.fog, 0.22, 9, cam * 0.9, 231);
  for (let i = 0; i < 12; i++) { const f = Math.sin(t * (1 + vh(i, 301) * 2) + i * 5); if (f > 0.3) { const x = sp((vh(i, 302) * 300 - 40 - cam * 0.55)), y = 186 + sp(vh(i, 303) * 34); rect(x, y, 2, 1, mix(C2.glow, C2.moon, f * 0.4)); } }      // dead glyphs wink in the heaps
}
function vistaFront(t, place, cam) {
  t = clock(t);
  const V = VISTA[place] || VISTA.heaps, C2 = VPAL[V.pal], S = C2.sky;
  for (let i = 0; i < 26; i++) { const u = ((t * (0.05 + 0.05 * vh(i, 311)) + vh(i, 312)) % 1), x = ((vh(i, 313) * 280 - cam * 1.1 + Math.sin(t + i) * 5) % 260 + 260) % 260 - 22, y = 268 - u * 170; if (Math.sin(Math.PI * u) > 0.25) pset(sp(x), sp(y), i % 3 ? C2.glow : C2.rim); }
  vput(vlayer(place + "|fg", (cv) => { heap((x) => 318 - Math.pow(Math.abs(((x + 400) % 216) - 108) / 108, 2) * 46 - fbm(x / 30, V.seed + 9) * 18, V.seed + 300, 120, 18, 84, 0.8); lit(cv, { top: mix(S[1], S[2], 0.35), bot: mix(C2.dark, S[1], 0.35), rim: mix(S[3], S[4], 0.6), rimA: 0.85, fall: 60, tone: 0.2, moonX: V.moon[0], inner: 0.34 }); }), cam, 1.45);
  for (let i = 0; i < 16; i++) { const f = Math.sin(t * (0.8 + vh(i, 321) * 1.6) + i * 3); if (f > 0) { const x = sp(vh(i, 322) * 420 - 100 - cam * 1.45), y = 312 + sp(vh(i, 323) * 62); glowDisc(x, y, 5, C2.glow, 0.35 * f); rect(x, y, 2, 1, mix(C2.glow, C2.moon, 0.3 * f)); } }
  mist(t, 292, 34, S[2], 0.3, 14, cam * 1.4, 261);
}
