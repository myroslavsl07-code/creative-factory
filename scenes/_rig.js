// rig.js — characters drawn in code. One vector rig, drawn on the 270x480 pixel grid at any size: a full figure, a bust,
// a face. Units: the head (chin to crown, no hair) is 100 high. x grows to where the character faces; `dir:-1` mirrors.
"use strict";                                                            // clamp() comes from the factory's _base.js
const TAU = Math.PI * 2, mixn = (a, b, k) => a + (b - a) * k;
const smooth = (k) => { k = clamp(k); return k * k * (3 - 2 * k); };
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const noise1 = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return mixn(hash(i + s * 57), hash(i + 1 + s * 57), u) * 2 - 1; };
// ---------- colour
const h2r = (h) => { h = h.replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)); };
const r2h = (c) => "#" + c.map((v) => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, "0")).join("");
const mixc = (a, b, k) => { const x = h2r(a), y = h2r(b); return r2h(x.map((v, i) => mixn(v, y[i], k))); };
const rgba = (h, a) => { const c = h2r(h); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; };
// ramp: ink line, deep shadow, shadow, base, light, highlight. Shadows go to cold violet, lights to cold white.
const ramp = (b, o = {}) => ({ ink: mixc(mixc(b, o.sh || "#1a1440", 0.62), "#05060f", 0.45), d: mixc(b, o.sh || "#1c1a4a", o.dk ?? 0.55), s: mixc(b, o.sh || "#24235c", o.sk ?? 0.34), b, l: mixc(b, o.li || "#dff2ff", o.lk ?? 0.28), h: mixc(b, o.li || "#f4fbff", o.hk ?? 0.62) });
const SKIN = (b = "#f3c9ad", o = {}) => ({ ink: mixc(b, "#4a1830", 0.72), d: mixc(b, "#5b2347", 0.52), s: mixc(b, "#8a3f63", 0.36), b, l: mixc(b, "#fff2ea", 0.45), h: "#fff8f2", ...o });
// ---------- paths
// spline through points; a point [x, y, 1] is a sharp corner
function spl(pts, closed = true, T = 1) {
  const p = new Path2D(), n = pts.length; if (!n) return p;
  p.moveTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = pts[(i - 1 + n) % n], b = pts[i], c = pts[(i + 1) % n], d = pts[(i + 2) % n];
    const first = !closed && i === 0, last = !closed && i === n - 2;
    const t1 = b[2] || first ? [(c[0] - b[0]) / 3, (c[1] - b[1]) / 3] : [(c[0] - a[0]) / 6 * T, (c[1] - a[1]) / 6 * T];
    const t2 = c[2] || last ? [(c[0] - b[0]) / 3, (c[1] - b[1]) / 3] : [(d[0] - b[0]) / 6 * T, (d[1] - b[1]) / 6 * T];
    p.bezierCurveTo(b[0] + t1[0], b[1] + t1[1], c[0] - t2[0], c[1] - t2[1], c[0], c[1]);
  }
  if (closed) p.closePath();
  return p;
}
// a tube along nodes [x, y, halfWidth]; ends rounded unless flat
function tube(nodes, o = {}) {
  const n = nodes.length, L = [], R = [];
  for (let i = 0; i < n; i++) {
    const a = nodes[Math.max(0, i - 1)], b = nodes[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], q = Math.hypot(dx, dy) || 1;
    const w = nodes[i][2], w2 = nodes[i][3] ?? w;
    L.push([nodes[i][0] - dy / q * w, nodes[i][1] + dx / q * w]); R.push([nodes[i][0] + dy / q * w2, nodes[i][1] - dx / q * w2]);
  }
  const out = [];
  const cap = (i, j) => { const a = nodes[i], b = nodes[j], q = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, k = i && o.hem ? o.hem : o.cap ?? 0.55; return [a[0] + (a[0] - b[0]) / q * a[2] * k, a[1] + (a[1] - b[1]) / q * a[2] * k]; };
  if (o.flat0) { L[0][2] = 1; R[0][2] = 1; } if (o.flat1 || o.hem) { L[n - 1][2] = 1; R[n - 1][2] = 1; }
  out.push(...L); if (!o.flat1) out.push(cap(n - 1, n - 2)); out.push(...R.reverse()); if (!o.flat0) out.push(cap(0, 1));
  return spl(out);
}
const shifted = (p, x, y) => { const q = new Path2D(); q.rect(-9999, -9999, 19998, 19998); q.addPath(p, new DOMMatrix([1, 0, 0, 1, x, y])); return q; };
// ---------- the pen: g = context, S = pixels per unit, LX/LY = where the light comes from
let g = null, S = 1, LX = -0.55, LY = -0.83, FLIP = 1;
const px = (n) => n / S;                                   // n grid pixels in units
const lw = (u, min = 1) => Math.max(u, min / S);
const moved = (p, x, y) => { const q = new Path2D(); q.addPath(p, new DOMMatrix([1, 0, 0, 1, x, y])); return q; };
// three flat tones: the edge away from the light is in shadow, the edge towards it catches a highlight
function cel(p, r, o = {}) {
  const lx = LX * FLIP, ly = LY, w = o.sh ?? 7, B = r[o.b || "b"];
  if (o.out) line(p, r.ink, (o.line ?? 1.6) * 2, o.la);               // a bent limb: the ink goes under the fill, so the fold of the outline does not show
  if (!w && !o.hl && !o.in) { g.fillStyle = B; g.fill(p); } else {
    g.save(); g.clip(p); g.fillStyle = w ? r[o.s || "s"] : B; g.fill(p);
    if (w) { if (o.dsh) { g.fillStyle = r.d; g.fill(p); g.fillStyle = r[o.s || "s"]; g.fill(moved(p, lx * o.dsh, ly * o.dsh)); } g.save(); const q = moved(p, lx * w, ly * w); g.clip(q); if (o.hl) { g.fillStyle = r[o.h || "l"]; g.fill(q); g.fillStyle = B; g.fill(moved(p, -lx * o.hl, -ly * o.hl)); } else { g.fillStyle = B; g.fill(q); } g.restore(); }
    else if (o.hl) { g.fillStyle = r[o.h || "l"]; g.fill(p); g.fillStyle = B; g.fill(moved(p, -lx * o.hl, -ly * o.hl)); }
    if (o.in) o.in(); g.restore();
  }
  if (o.line !== 0 && !o.out) line(p, r.ink, o.line ?? 1.6, o.la);
}
function line(p, c, w = 1.6, a = 1, min = 0.75) { g.save(); g.globalAlpha *= a; g.strokeStyle = c; g.lineWidth = lw(w, min); g.lineJoin = "round"; g.lineCap = "round"; g.stroke(p); g.restore(); }
const seg = (x0, y0, x1, y1, bx = 0, by = 0) => { const p = new Path2D(); p.moveTo(x0, y0); p.quadraticCurveTo((x0 + x1) / 2 + bx, (y0 + y1) / 2 + by, x1, y1); return p; };
const at = (x, y, rot, f, sx = 1, sy = 1) => { g.save(); g.translate(x, y); if (rot) g.rotate(rot); if (sx !== 1 || sy !== 1) g.scale(sx, sy); f(); g.restore(); };
// a hair lock: from a base segment to a tip, bent; its shadow side and a light streak
function lock(x0, y0, x1, y1, w, bend, r, o = {}) {
  const dx = x1 - x0, dy = y1 - y0, q = Math.hypot(dx, dy) || 1, nx = -dy / q, ny = dx / q, mx = x0 + dx * 0.45 + nx * bend, my = y0 + dy * 0.45 + ny * bend;
  const p = spl([[x0 - nx * w, y0 - ny * w], [mx - nx * w * 0.78, my - ny * w * 0.78], [x1, y1, 1], [mx + nx * w * 0.78, my + ny * w * 0.78], [x0 + nx * w, y0 + ny * w]]);
  g.fillStyle = r[o.b || "b"]; g.fill(p);
  const side = o.side ?? (nx * LX * FLIP + ny * LY > 0 ? -1 : 1);
  g.save(); g.clip(p);
  g.fillStyle = r.s; g.fill(spl([[x0, y0], [mx + nx * w * 0.12 * side, my + ny * w * 0.12 * side], [x1, y1, 1], [mx + nx * w * 2 * side, my + ny * w * 2 * side], [x0 + nx * w * 2 * side, y0 + ny * w * 2 * side]]));
  if (o.hl) { const k = o.hl, k2 = o.hl2 ?? k + 0.2, a = (u) => [mixn(mixn(x0, mx, u), mixn(mx, x1, u), u), mixn(mixn(y0, my, u), mixn(my, y1, u), u)], A = a(k), B = a(k2); g.fillStyle = r[o.hc || "l"]; const hw = w * 0.42; g.fill(spl([[A[0] - nx * hw * side * 1.5, A[1] - ny * hw * side * 1.5, 1], [B[0] - nx * hw * side * 0.7, B[1] - ny * hw * side * 0.7, 1], [A[0] + nx * hw * side * 0.1, A[1] + ny * hw * side * 0.1, 1]])); }
  g.restore();
  if (o.line !== 0) line(p, r.ink, o.line ?? 1.2, o.la ?? 0.9);
  return p;
}

// a drawn silhouette with sharp corners: points [x, y, bulge of the edge that comes to this point]
function cut(pts, closed = true) {
  const p = new Path2D(), n = pts.length; p.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i <= (closed ? n : n - 1); i++) { const a = pts[i - 1], b = pts[i % n], dx = b[0] - a[0], dy = b[1] - a[1], q = Math.hypot(dx, dy) || 1, k = b[2] || 0; p.quadraticCurveTo((a[0] + b[0]) / 2 + dy / q * k, (a[1] + b[1]) / 2 - dx / q * k, b[0], b[1]); }
  if (closed) p.closePath(); return p;
}

// a fold of cloth: a tapered crescent of shadow from p0 to p1, bent by b, w thick; and its lit lip
function crease(x0, y0, x1, y1, b, w, c, a = 0.85, lip) { const dx = x1 - x0, dy = y1 - y0, q = Math.hypot(dx, dy) || 1, nx = -dy / q, ny = dx / q, mx = (x0 + x1) / 2, my = (y0 + y1) / 2, p = new Path2D(); p.moveTo(x0, y0); p.quadraticCurveTo(mx + nx * b, my + ny * b, x1, y1); p.quadraticCurveTo(mx + nx * (b + w), my + ny * (b + w), x0, y0); g.save(); g.globalAlpha *= a; g.fillStyle = c; g.fill(p); g.restore(); if (lip && S > 0.4) line(seg(x0, y0, x1, y1, nx * (b - 2.4) * 1, ny * (b - 2.4) * 1), lip, 1.2, 0.55, 0.6); }
const blot = (x, y, a, b, r, c, al) => { g.save(); g.globalAlpha *= al; g.fillStyle = c; g.beginPath(); g.ellipse(x, y, a, b, r, 0, TAU); g.fill(); g.restore(); };
