// head.js — the head in a 3/4 view: face, expression, hair, beards, things worn on the head. Origin = middle of the skull, chin at y=50.
"use strict";
// eyes: open 0..1.2, low = lower lid up, ang = tilt of the lids; brow: in/out = height of its inner/outer end; look [x,y]; pup = pupil size
const EMO = {
  calm: { open: 0.86, brow: [0, 0], m: { w: 13, c: 0.5 } },
  smile: { open: 0.86, low: 0.3, brow: [-1, -1], m: { w: 17, c: 4.2 } },
  grin: { open: 0.9, low: 0.4, brow: [-1, -2.5], m: { w: 21, c: 5.5, o: 0.42, teeth: 1 } },
  smirk: { open: 0.76, low: 0.25, brow: [2.4, -3], m: { w: 17, c: 3, skew: 3.6 } },
  laugh: { open: 0, arc: 1, brow: [-3, -3], m: { w: 22, c: 6, o: 0.9, teeth: 1, tongue: 1 } },
  happy: { open: 0, arc: 1, brow: [-3, -2], m: { w: 16, c: 5 } },
  angry: { open: 0.74, ang: 0.16, brow: [5, -3.5], m: { w: 14, c: -3.4 }, vein: 1 },
  rage: { open: 1.02, ang: 0.14, pup: 0.7, brow: [6.5, -5], m: { w: 22, c: -2, o: 0.75, teeth: 2, grit: 0 }, vein: 1 },
  grit: { open: 0.8, ang: 0.14, brow: [5.5, -3], m: { w: 20, c: -1.6, grit: 1 } },
  shock: { open: 1.24, pup: 0.55, brow: [-6, -6], m: { w: 11, c: 0, o: 0.72 }, sweat: 1 },
  fear: { open: 1.18, pup: 0.5, brow: [-6, 1], m: { w: 16, c: -2.5, grit: 1 }, sweat: 1 },
  sad: { open: 0.66, brow: [-5, 2.5], look: [0.1, 0.5], m: { w: 12, c: -2.6 } },
  worry: { open: 0.86, brow: [-4, 1.6], m: { w: 11, c: -1.8 }, sweat: 1 },
  tired: { open: 0.42, brow: [-2, 1], m: { w: 12, c: -1.2 } },
  pain: { open: 0.1, ang: 0.12, brow: [5, -1], m: { w: 18, c: -2, grit: 1 }, sweat: 1 },
  focus: { open: 0.7, ang: 0.07, low: 0.15, brow: [3.4, -1.4], m: { w: 12, c: -0.4 } },
  think: { open: 0.68, look: [0.55, -0.55], brow: [2, -2.5], m: { w: 10, c: -0.8, skew: 1.4 } },
  suspect: { open: 0.5, low: 0.25, brow: [3.6, -3.4], m: { w: 13, c: -1.6, skew: -1.2 } },
  awe: { open: 1.16, pup: 1.18, brow: [-5, -4], m: { w: 10, c: 1.4, o: 0.36 } },
  greedy: { open: 1.08, pup: 1.1, spark: 1, brow: [-3, -4], m: { w: 23, c: 6.4, o: 0.6, teeth: 1, tongue: 1 } },
  cold: { open: 0.56, brow: [2.4, 0], m: { w: 11, c: -1.2 } },
  sleep: { open: 0, brow: [0, 0], m: { w: 10, c: 0.4 } },
  shout: { open: 0.92, ang: 0.1, brow: [4.4, -3.5], m: { w: 21, c: 0.6, o: 1, teeth: 1, tongue: 1 } },
};
const mixEmo = (a, b, k) => { const q = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[key], y = b[key]; if (key === "m") { q.m = {}; for (const z of new Set([...Object.keys(a.m), ...Object.keys(b.m)])) q.m[z] = mixn(a.m[z] ?? 0, b.m[z] ?? 0, k); } else if (Array.isArray(x) || Array.isArray(y)) q[key] = [0, 1].map((i) => mixn((x || [0, 0])[i], (y || [0, 0])[i], k)); else { const d = key === "open" ? 0.86 : key === "pup" ? 1 : 0; q[key] = mixn(x ?? d, y ?? d, k); } } return q; };

function eye(c, E, near) {
  const f = c.eyes || {}, fem = c.fem, big = (f.size || 1) * (S < 0.4 ? 1.16 : 1), a = (near ? 11.4 : 8) * big * (fem ? 1.04 : 1), H = (fem ? 9.6 : f.shape === "narrow" ? 5 : 6.3) * big, o = clamp(E.open ?? 0.86, 0, 1.3), inn = near ? 1 : -1;   // inner corner: near eye → right
  const up = H * o, lo = H * 0.62 * (1 - (E.low || 0) * 0.75) * Math.min(1, 0.25 + o), ang = (E.ang || 0) * inn;
  const lash = c.lash || "#0c0d1a", iris = f.iris || "#58b7ea";
  g.save(); g.rotate(ang + (f.tilt ?? 0.05) * -inn * -1);
  if (E.arc || o < 0.12) {                                             // closed: happy arc or sleeping line
    const k = E.arc ? -1 : 0.8, p = spl([[-a, 1.5 * k * -1], [0, 5 * k], [a, 1.5 * k * -1]], false);
    line(p, lash, 2.6, 1, 1); if (!E.arc) line(seg(-a * 0.7, 4.8, a * 0.6, 4.4, 0, 1.6), c.skin.s, 1.2, 0.7);
    g.restore(); return;
  }
  const oc = [-inn * a, -0.4], ic = [inn * a * 0.93, 1.9 + (fem ? 0 : 0.5)];
  const top = fem ? [[oc[0], oc[1]], [-inn * a * 0.55, -up * 0.9], [inn * a * 0.05, -up], [inn * a * 0.62, -up * 0.55], ic] : [[oc[0], oc[1] - 1.4], [-inn * a * 0.66, -up * 0.86 - 0.4], [-inn * a * 0.1, -up * 0.98], [inn * a * 0.58, -up * 0.5], ic], bot = [[inn * a * 0.4, lo * 0.86], [-inn * a * 0.15, lo], [-inn * a * 0.68, lo * 0.72]];
  const sh = spl([...top.map((q, i) => i === 0 || i === 4 ? [...q, 1] : q), ...bot]);
  g.fillStyle = f.white || "#eef4ff"; g.fill(sh);
  g.save(); g.clip(sh);
  g.fillStyle = rgba("#7f8cc8", 0.55); g.fillRect(-a, -up - 2, a * 2, up * 0.62 + 1.6);
  const lk = E.look || [0, 0], ix = (near ? 1.3 : 0.6) + lk[0] * a * 0.42, iy = -0.6 + lk[1] * H * 0.45, rr = (fem ? 7.2 : f.shape === "narrow" ? 4.4 : 5.3) * big * (near ? 1 : 0.86), rx = rr * (near ? 0.9 : 0.8), ry = rr * 1.14, pk = E.pup ?? 1;
  g.fillStyle = mixc(iris, "#060718", 0.72); g.beginPath(); g.ellipse(ix, iy, rx * Math.min(1, 0.72 + pk * 0.3) + 0.8, ry * Math.min(1, 0.72 + pk * 0.3) + 0.8, 0, 0, TAU); g.fill();
  const gr = g.createLinearGradient(0, iy - ry, 0, iy + ry); gr.addColorStop(0, mixc(iris, "#070a22", 0.7)); gr.addColorStop(0.45, mixc(iris, "#0c1440", 0.18)); gr.addColorStop(1, mixc(iris, "#ffffff", 0.45));
  g.fillStyle = gr; g.beginPath(); g.ellipse(ix, iy, rx * Math.min(1, 0.72 + pk * 0.3), ry * Math.min(1, 0.72 + pk * 0.3), 0, 0, TAU); g.fill();
  g.fillStyle = f.pupil || "#04050f"; g.beginPath(); f.slit ? g.ellipse(ix, iy, rx * 0.2, ry * 0.86, 0, 0, TAU) : g.ellipse(ix, iy, rx * 0.42 * pk, ry * 0.46 * pk, 0, 0, TAU); g.fill();
  g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(ix - rx * 0.34, iy - ry * 0.4, Math.max(rx * 0.34, 0.6 / S), Math.max(ry * 0.3, 0.6 / S), 0, 0, TAU); g.fill();
  if (S > 0.6) { g.globalAlpha = 0.85; g.beginPath(); g.ellipse(ix + rx * 0.36, iy + ry * 0.42, rx * 0.17, ry * 0.15, 0, 0, TAU); g.fill(); g.globalAlpha = 1; }
  if (E.spark) { const r = rx * 0.95; g.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.28 : r, an = i * TAU / 8; g.lineTo(ix + Math.cos(an) * q, iy + Math.sin(an) * q); } g.fill(); }
  if (f.glow) { g.globalCompositeOperation = "lighter"; g.fillStyle = rgba(f.glow, 0.75); g.fillRect(-a, -H * 1.3, a * 2, H * 2.6); g.globalCompositeOperation = "source-over"; }
  g.restore();
  const th = fem ? 3.3 : 2.5, wing = fem ? 3.4 : 0.9;                  // upper lash line, thicker outside
  g.fillStyle = lash; g.fill(spl([[oc[0] - inn * wing, oc[1] + (fem ? -1.8 : 0.6), 1], [-inn * a * 0.55, -up * 0.9 - th * 0.72], [inn * a * 0.05, -up - th * 0.62], [inn * a * 0.62, -up * 0.55 - th * 0.36], [ic[0] + inn * 0.8, ic[1] - 0.2, 1], [inn * a * 0.6, -up * 0.5 + 0.5], [inn * a * 0.05, -up + th * 0.42], [-inn * a * 0.5, -up * 0.82 + th * 0.5], [oc[0], oc[1] + 1.3, 1]]));
  if (fem && S > 0.5) { line(seg(oc[0], oc[1] - 0.6, oc[0] - inn * 4.6, oc[1] - 4.4, 0, -0.6), lash, 1.3); line(seg(-inn * a * 0.72, -up * 0.75, -inn * a * 1.12, -up * 1.18), lash, 1.1); }
  if (S > 0.45) { line(spl([[-inn * a * 0.8, -up * 0.72 - 4], [0, -up - 4.2], [inn * a * 0.6, -up * 0.7 - 2.6]], false), c.skin.ink, 1, 0.5, 0.6); line(spl([[-inn * a * 0.8, lo * 0.7 + 0.4], [0, lo + 0.7]], false), lash, 1.1, 0.75, 0.6); }
  g.restore();
}
function mouth(c, E, talk) {
  const m = { ...(E.m || {}) }; let o = m.o || 0, w = m.w || 13, cv = m.c || 0; const sk = m.skew || 0;
  if (talk != null) { o = talk.o; w = mixn(w, 13 + talk.w * 7, 0.6); if (m.grit) m.grit = 0; if (!m.teeth) m.teeth = 1; }
  const x0 = 17 - w * 0.62, x1 = 17 + w * 0.4, y = 34.6, yl = y - cv * 0.42 + (sk < 0 ? sk * 0.3 : 0), yr = y - cv * 0.32 - Math.max(0, sk) * 0.55, ym = y + cv * 0.42;
  const dark = "#3b0d25", ink = c.skin.ink;
  if (m.grit > 0.5) { const p = spl([[x0, yl, 1], [15.5, ym - 3.4], [x1, yr, 1], [x1 - 1, yr + 5.2], [15.5, ym + 4.6], [x0 + 1, yl + 5]]); g.fillStyle = "#f2f6ff"; g.fill(p); g.save(); g.clip(p); line(seg(x0, yl + 2.6, x1, yr + 2.7, 0, cv * 0.3), "#6b7396", 1, 0.9, 0.6); if (S > 0.7) for (let i = 1; i < 6; i++) line(seg(mixn(x0, x1, i / 6), y - 5, mixn(x0, x1, i / 6), y + 7), "#8a93b8", 0.8, 0.55, 0.5); g.restore(); line(p, ink, 1.8, 1, 0.8); return; }
  if (o > 0.06) {
    const h = 3 + o * 14, p = spl([[x0, yl, 1], [15.5, ym - 1.4 - (m.teeth ? 0.6 : 0)], [x1, yr, 1], [mixn(x1, 16, 0.24), y + h * 0.66], [15.8, y + h], [mixn(x0, 16, 0.2), y + h * 0.66]]);
    g.fillStyle = dark; g.fill(p); g.save(); g.clip(p);
    if (o > 0.28) { g.fillStyle = "#c04a63"; g.beginPath(); g.ellipse(15.5, y + h * 1.02, w * 0.3, h * 0.4, 0, 0, TAU); g.fill(); }
    if (m.teeth) { g.fillStyle = "#f6f9ff"; g.fill(spl([[x0 - 2, yl - 2], [15.5, ym - 4], [x1 + 2, yr - 2], [x1, yr + 1.6 + o * 1.6], [15.5, ym + 1.2 + o * 2.2], [x0, yl + 1.6 + o * 1.6]])); if (m.teeth > 1.5) g.fillRect(x0, y + h - 3.6, w * 1.2, 6); }
    g.restore(); line(p, ink, 1.7, 1, 0.8);
  } else {
    line(spl([[x0, yl], [mixn(x0, x1, 0.3), mixn(yl, ym, 0.85)], [mixn(x0, x1, 0.62), ym], [x1, yr]], false), ink, 2.1, 1, 0.9);
    if (cv > 2.5 && S > 0.5) line(seg(x0 - 0.8, yl - 1.4, x0 - 0.4, yl + 1.6, -0.8, 0), ink, 1.3, 0.8, 0.6);
    if (S > 0.6) line(seg(13, y + 5.6 + cv * 0.2, 19, y + 5.4 + cv * 0.2, 0, 1), c.skin.s, 1.4, 0.8, 0.6);
  }
  if (c.lips) { g.save(); g.globalAlpha = 0.55; line(spl([[x0 + 1, yl + 0.4], [16, ym + 0.8], [x1 - 1, yr + 0.4]], false), c.lips, 2.2, 1, 0.8); g.restore(); }
}
const FACE = (c) => { const j = c.jaw || 0, f = c.fat || 0, ch = c.chin || 0, k = c.fem ? 1 : 0;   // the outline of the face; jaw: + wide, - narrow
  return [[-31, -32], [8, -43], [31, -30], [36.5 + f * 2, -9], [33.6 + f * 4, 3], [36.4 + f * 8 + j * 1.5, 14], [31.5 + f * 13 + j * 4 - k * 1.5, 30 + f * 2], [20 + f * 10 + j * 4 - k, 46.4 + ch * 0.8 + f * 4], [11 + f * 3, 50.6 + ch + f * 6], [1 - f * 4 - j * 2 + k, 47.4 + ch * 0.8 + f * 6], [-19 - f * 9 - j * 3 + k * 2, 34 + f * 6 + j * 2], [-31 - f * 8 - j * 2, 17 + f * 4], [-35 - f * 3, 0]]; };

function head(c, E, t, o = {}) {
  const sk = c.skin, sway = (i, a = 1) => (Math.sin(t * 1.9 + i * 1.7) * 1.3 + (o.wind || 0) * (2.6 + Math.sin(t * 5.2 + i * 2.1) * 1.7)) * a, face = spl(FACE(c)), hs = HAIR[c.hair?.style] || HAIR.none;
  // ear (near side), then the face over it
  const ear = spl([[-31, -2], [-38, -6], [-42.5, 0], [-41, 12], [-35, 20], [-29, 18]]);
  if (!c.noear) { cel(ear, sk, { sh: 5 }); line(spl([[-37, 0], [-39, 6], [-35.5, 11]], false), sk.s, 1.8, 0.9, 0.6); if (c.earpoint) cel(spl([[-37, -4], [-47, -17, 1], [-40, 4]]), sk, { sh: 3 }); }
  cel(face, sk, { sh: 7, line: 1.8, in: () => {
    if (hs.shade) { g.fillStyle = sk.s; g.globalAlpha = 0.95; hs.shade(c, t, sway); g.globalAlpha = 1; }                       // the shadow the fringe throws on the forehead
    g.fillStyle = rgba(sk.s, 0.55); g.fill(spl([[-36, 6], [-27, 20], [-14, 36], [2, 49], [-20, 52], [-46, 30]]));               // the side plane under the cheekbone
    if (c.blush || E.blush) { g.fillStyle = rgba(c.blushc || "#ee5d72", (c.blush || 0) + (E.blush || 0)); for (const [x, y, r] of [[-8, 22, 12], [31, 22, 8]]) { g.beginPath(); g.ellipse(x, y, r, r * 0.55, 0, 0, TAU); g.fill(); } }
    if (E.gloom || c.gloom) { const gr = g.createLinearGradient(0, -34, 0, 24); gr.addColorStop(0, "rgba(10,8,40,.92)"); gr.addColorStop(1, "rgba(10,8,40,0)"); g.globalAlpha = E.gloom || c.gloom; g.fillStyle = gr; g.fillRect(-50, -60, 110, 90); g.globalAlpha = 1; }
    for (const m of c.marks || []) MARK[m.k](c, m);
  } });
  // nose
  const nf = c.nose || 1; if (S > 0.32) { g.fillStyle = sk.s; g.fill(spl([[24, 9], [29.4 * (0.985 + nf * 0.015), 20.6, 0], [28, 24.4], [20.6 - nf, 24.8, 1], [24.6, 21]])); line(spl([[25.4, 8.6], [29.6 * (0.985 + nf * 0.015), 20.8], [27.6, 24.6], [23, 25]], false), sk.ink, 1.5, 0.85, 0.7); g.fillStyle = sk.l; g.beginPath(); g.ellipse(25.4, 19, 1.7, 2.4, 0.3, 0, TAU); g.fill(); } else { g.fillStyle = sk.d; g.fillRect(24, 20, Math.max(5, 1 / S), Math.max(3.4, 1 / S)); }
  if (c.bignose) { cel(spl([[19, 12], [28, 10], [36, 20], [32, 28], [20, 28], [15, 21]]), { ...sk, b: mixc(sk.b, "#e0566a", 0.35), s: mixc(sk.s, "#a02c4e", 0.3) }, { sh: 4, line: 1.4 }); }
  const bl = o.blink ?? blink(t, c.seed || 0), EE = { ...E, open: (E.open ?? 0.86) * bl };
  at(1.5, 8.5, 0, () => eye(c, EE, true)); at(27, 8, 0, () => eye(c, EE, false));
  if (!hs.browsOver) brows(c, E);
  mouth(c, E, o.talk);
  if (c.beard) BEARD[c.beard.style](c, c.beard.r, t, sway, o);
  hs.front?.(c, c.hair.r, t, sway, o);
  if (hs.browsOver) { g.save(); g.globalAlpha = 0.95; brows(c, E); g.restore(); }
  for (const w of c.wear || []) WEAR[w.k](c, w, t, sway, o);
  if (E.sweat && S > 0.3) at(-21, -14 + ((t * 0.5) % 1) * 5, 0, () => { g.fillStyle = "#bfe9ff"; g.fill(spl([[0, -7, 1], [3.6, 1], [0, 5], [-3.6, 1]])); line(spl([[0, -7, 1], [3.6, 1], [0, 5], [-3.6, 1]]), "#3a78b0", 1, 0.9, 0.6); });
  if (E.vein && S > 0.3) at(-17, -29, 0.2, () => { for (let i = 0; i < 4; i++) at(0, 0, i * TAU / 4, () => line(seg(2, -2, 6.5, -6.5, i % 2 ? 2 : -2, 1), "#d3344f", 2, 1, 0.8)); });
  if (E.tears) for (const [x, y] of [[-2, 15], [29, 14]]) { g.fillStyle = rgba("#bfe9ff", 0.9); g.fill(spl([[x - 2, y], [x + 2, y], [x + 1.6, y + 20], [x - 1, y + 22]])); }
}
const blink = (t, s = 0) => { const k = t + hash(s + 3) * 3.1, per = 3.4, u = (k % per) / 0.17; return u < 1 ? Math.abs(u * 2 - 1) : 1; };
function brows(c, E) {
  const b = E.brow || [0, 0], bw = c.brows || {}, th = (bw.thick ?? 1) * (c.fem ? 2.1 : 3.3), col = bw.c || c.hair?.r?.b || "#15182b", y = bw.y ?? -6.4;
  g.fillStyle = col;
  const n = (x0, y0, x1, y1, k) => { g.fill(spl([[x0, y0 - th * 0.5, 1], [mixn(x0, x1, 0.55), mixn(y0, y1, 0.5) - 2.6 - th * 0.55 * k], [x1, y1, 1], [mixn(x0, x1, 0.5), mixn(y0, y1, 0.5) - 1.6 + th * 0.45 * k], [x0, y0 + th * 0.5, 1]])); };
  n(12, y + b[0], -13, y - 1 + b[1], 1); n(20.6, y - 0.6 + b[0], 36, y - 2 + b[1], 0.9);
}
const MARK = {
  scar: (c, m) => { line(seg(m.x0, m.y0, m.x1, m.y1, m.b || 0, 0), c.skin.d, 3.2, 0.95, 1); line(seg(m.x0, m.y0, m.x1, m.y1, m.b || 0, 0), c.skin.l, 1, 0.8, 0.5); if (m.st) for (let i = 1; i < 4; i++) { const x = mixn(m.x0, m.x1, i / 4), y = mixn(m.y0, m.y1, i / 4); line(seg(x - 3, y - 1, x + 3, y + 1), c.skin.d, 1.2, 0.9, 0.6); } },
  soot: (c, m) => { g.fillStyle = rgba("#1c1d3a", m.a ?? 0.42); at(m.x, m.y, m.r || -0.3, () => { g.fill(spl([[-9, -1], [0, -3.4], [10, -1], [3, 2.6], [-7, 2.8]])); }); },
  wrinkle: (c) => { for (const q of [[-14, -20, 20, -22, 0, -3], [-12, -27, 24, -28, 0, -3], [-14, 15, -4, 19, 0, 3], [6, 27, 3, 40, -3, 0], [31, 27, 30, 38, 2, 0], [-19, 8, -14, 14, -1, 1]]) line(seg(...q), c.skin.s, 1.7, 0.95, 0.6); },
  stubble: (c, m) => { g.fillStyle = rgba(m.c || "#28305a", 0.34); g.fill(spl([[-30, 16], [-16, 26], [2, 28], [17, 30], [33, 26], [34, 40], [12, 56], [-22, 42]])); },
  patch: (c, m) => at(m.x, m.y, m.r || 0, () => { cel(spl([[-9, -3.6], [9, -3.6], [10, 0], [9, 3.6], [-9, 3.6], [-10, 0]]), ramp("#e6d6d2"), { sh: 0, line: 1.2 }); g.fillStyle = "#c9a9a6"; g.fillRect(-3.4, -3, 6.8, 6); }),
  glyph: (c, m) => { g.save(); g.globalCompositeOperation = "lighter"; for (const q of [[-20, 2, -26, 26, -3, 0], [-26, 14, -14, 18, 0, 2], [-22, 22, -10, 34, 0, 3]]) line(seg(...q), m.c, 2, 0.9, 0.8); g.restore(); },
};
