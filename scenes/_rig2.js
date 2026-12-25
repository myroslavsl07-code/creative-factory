// _rig2.js — the drawing of a hero of any build for one solved frame q: the trunk bends and turns, clothes bend with it, legs and arms are real joints.
// Everything here works in the LOCAL frame of the figure: he looks to the right, a mirror is put on by the caller (q.d = 1 or -1). The motion is in _sim2.js.
// Units: those of _body.js; y = 0 is the ground, up is minus. Yaw 0 = he looks at the viewer, YA0 = the drawn 3/4 view, PI / 2 = profile, PI = his back.
"use strict";
// ---------- curves. keys: [[t, value, ease of the way to this key], ...]; a value is a number or a list
const EZ = { l: (u) => u, io: (u) => u * u * (3 - 2 * u), io5: (u) => u * u * u * (u * (u * 6 - 15) + 10), i: (u) => u * u * u, i2: (u) => u * u, o: (u) => 1 - (1 - u) ** 3, o2: (u) => 1 - (1 - u) ** 2, o5: (u) => 1 - (1 - u) ** 5, b: (u) => 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2, bb: (u) => 1 + 3.6 * (u - 1) ** 3 + 2.6 * (u - 1) ** 2, a: (u) => u * u * (2.7 * u - 1.7), h: () => 0 };
const mixv = (a, b, k) => (Array.isArray(a) ? a.map((v, i) => mixn(v, b[i], k)) : mixn(a, b, k)), wrapA = (a) => Math.atan2(Math.sin(a), Math.cos(a));
function key(t, ks) { if (t <= ks[0][0]) return ks[0][1]; let i = 0; while (i < ks.length - 1 && t >= ks[i + 1][0]) i++; if (i === ks.length - 1) return ks[i][1]; const a = ks[i], b = ks[i + 1], u = (t - a[0]) / (b[0] - a[0]); return mixv(a[1], b[1], EZ[b[2] || "io"](clamp(u))); }
// a smooth curve through the keys (no stops at the keys)
function flow(t, ks) { const n = ks.length - 1; if (t <= ks[0][0]) return ks[0][1]; if (t >= ks[n][0]) return ks[n][1]; let i = 0; while (t >= ks[i + 1][0]) i++; const q = (j) => ks[Math.max(0, Math.min(n, j))], h = ks[i + 1][0] - ks[i][0], u = (t - ks[i][0]) / h, one = (g_) => { const a = g_(q(i)[1]), b = g_(q(i + 1)[1]), m0 = i ? (b - g_(q(i - 1)[1])) / (ks[i + 1][0] - ks[i - 1][0]) : 0, m1 = i + 1 < n ? (g_(q(i + 2)[1]) - a) / (ks[i + 2][0] - ks[i][0]) : 0, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * a + (u3 - 2 * u2 + u) * h * m0 + (3 * u2 - 2 * u3) * b + (u3 - u2) * h * m1; }; const v = ks[0][1]; return Array.isArray(v) ? v.map((_, j) => one((x) => x[j])) : one((x) => x); }
const bump = (t, a, b) => { const u = (t - a) / (b - a); return u <= 0 || u >= 1 ? 0 : Math.sin(Math.PI * u) ** 2; };
// a spring that follows a value: f = how fast (Hz), z = how it settles (< 1 swings over), r < 0 = goes back a little before it goes
class Spring {
  constructor(f, z, r = 0) { this.f = f; this.z = z; this.r = r; this.y = null; }
  set(x) { this.x = Array.isArray(x) ? [...x] : [x]; this.y = [...this.x]; this.v = this.x.map(() => 0); this.one = !Array.isArray(x); return x; }
  get() { return this.one ? this.y[0] : [...this.y]; }
  step(x_, dt, sf = 1) { if (this.y === null) return this.set(x_); const x = this.one ? [x_] : x_, f = this.f * sf, k1 = this.z / (Math.PI * f), w = TAU * f, k2 = Math.max(1 / (w * w), dt * dt / 2 + dt * k1 / 2, dt * k1), k3 = this.r * this.z / w; for (let i = 0; i < x.length; i++) { const xd = (x[i] - this.x[i]) / dt; this.x[i] = x[i]; this.y[i] += dt * this.v[i]; this.v[i] += dt * (x[i] + k3 * xd - this.y[i] - k1 * this.v[i]) / k2; } return this.get(); }
}
// ---------- the measures of a build
const YA0 = 0.735, SNY = Math.sin(YA0), CSY = Math.cos(YA0), HYW = 0.35, FARY = -8;
function geo(c) {
  const B = c.B; if (c.G_ && c.G_.B === B) return c.G_; const sx = B.sx || 0, fat = B.waF > 80, dp = B.dp ?? (fat ? 0.86 : 0.533 + 0.12 * clamp((B.waF - B.waN) / 67 - 1, 0, 1.5));
  return (c.G_ = { B, fat, k: (B.shF - B.shN) / 105, SPN: -B.shY, XC: (B.shN + B.shF) / 2, SR: (B.shF - B.shN - 16 - 2 * sx) / 2 / CSY / 1.02, dp, hn: Math.hypot(CSY, dp * SNY), hw0: Math.max(B.waF - B.waN, B.hiF - B.hiN) / 2 * 1.15, hw1: (B.shF - B.shN) / 2 * 1.105, hip: 27 * (B.hiF - B.hiN) / 73, nx: B.head[0] - 8, ny: B.head[1] + 40, hs: B.hs, LEG: B.th + B.sn, PH: B.th + B.sn + 24 * B.hs, ks: (B.th + B.sn) / 338, ka: (B.up + B.fo) / 226, hk: B.hs < 0.8 ? 0.94 : 1, TALL: B.th + B.sn + 24 * B.hs - B.head[1] + 52 });
}
const halfW = (G, p) => Math.hypot(Math.cos(p), G.dp * Math.sin(p)) / G.hn;
// ---------- the trunk. q: { p: the pelvis, pr / cr: lean of the pelvis and of the chest, cu: how bent the back is, st: stretch, cy / py: yaw of the chest and the pelvis (added to YA0), br: breath, hem, fl, hl, back }
function spineOf(G, q) {
  const n = 16, C = [[0, 0]], T = [], L = G.SPN * q.st / n; for (let i = 0; i <= n; i++) { const u = i / n; T.push(mixn(q.pr, q.cr, u * u * (3 - 2 * u)) + (q.cu || 0) * Math.sin(Math.PI * u)); } for (let i = 0; i < n; i++) { const a = (T[i] + T[i + 1]) / 2; C.push([C[i][0] + Math.sin(a) * L, C[i][1] - Math.cos(a) * L]); }
  return { C, T, n, q, G, w: 1 / Math.sqrt(q.st), wy: clamp(Math.abs(Math.sin(YA0 + q.cy)) / SNY), leg: null };
}
// a point of the trunk (as drawn upright, origin in the pelvis) in the figure; yawed: x already stands for the turned body
function spineAt(sp, x, y, yawed) {
  const q = sp.q, G = sp.G; if (y > 0 && sp.leg) return skirtAt(sp, x, y); const u = clamp(-y / G.SPN), i = Math.min(sp.n - 1, Math.floor(u * sp.n)), k = u * sp.n - i, ks = u * u * (3 - 2 * u); let th = mixn(sp.T[i], sp.T[i + 1], k), cx = mixn(sp.C[i][0], sp.C[i + 1][0], k), cy = mixn(sp.C[i][1], sp.C[i + 1][1], k);
  if (!yawed) { const ph = YA0 + mixn(q.py, q.cy, ks), hw = mixn(G.hw0, G.hw1, ks), dx = x - G.XC, e = 1 - Math.min(1, (dx / hw) ** 2); x = G.XC * sp.wy + dx * halfW(G, ph) + (q.back ? -12 : 27) * G.k * (Math.sin(ph) - SNY) * e + (dx < 0 ? -1 : 1) * Math.min(1, Math.abs(dx) / hw) * q.br * 1.2 * Math.sin(Math.PI * clamp((u - 0.35) / 0.65)); }
  x *= sp.w; if (y > 0) { const h = Math.min(1.4, y / 40); x *= 1 + (q.fl || 0) * h; th += q.hem * h * 0.5; const ex = y * q.st; cx = -Math.sin(th) * ex + q.hem * 14 * h * h; cy = Math.cos(th) * ex; } else if (-y > G.SPN) { const ex = -y - G.SPN; cx += Math.sin(th) * ex; cy -= Math.cos(th) * ex; }
  return [q.p[0] + cx + x * Math.cos(th), q.p[1] + cy + x * Math.sin(th) + (q.hl || 0) * clamp((x - G.XC) / 40, -1, 1) * -(1 - ks)];
}
// a long skirt or a robe goes with the legs: sp.leg = { n: [hip, knee, ankle], f: [...] } in the figure
const legPt = (L, u) => { const [a, b, c] = L, A = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, B = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1, d = u * (A + B), k = clamp((u * (A + B) / A - 0.82) / 0.36), d1 = [(b[0] - a[0]) / A, (b[1] - a[1]) / A], d2 = [(c[0] - b[0]) / B, (c[1] - b[1]) / B], e = [mixn(d1[0], d2[0], smooth(k)), mixn(d1[1], d2[1], smooth(k))], q = Math.hypot(e[0], e[1]) || 1; return { p: d < A ? [a[0] + d1[0] * d, a[1] + d1[1] * d] : [b[0] + d2[0] * (d - A), b[1] + d2[1] * (d - A)], d: [e[0] / q, e[1] / q] }; };
const smin = (a, b, k) => { const h = clamp(0.5 + 0.5 * (b - a) / k); return mixn(b, a, h) - k * h * (1 - h); }, smax = (a, b, k) => -smin(-a, -b, k);
function skirtAt(sp, x, y) {
  const q = sp.q, G = sp.G, u = y / G.LEG, a = legPt(sp.leg.n, u), b = legPt(sp.leg.f, u), D = v2n([a.d[0] + b.d[0], a.d[1] + b.d[1]]), N = [D[1], -D[0]], an = a.p[0] * N[0] + a.p[1] * N[1], bn = b.p[0] * N[0] + b.p[1] * N[1], l = smin(an, bn, 14), r = smax(an, bn, 14), m = (an + bn) / 2, M = [(a.p[0] + b.p[0]) / 2, (a.p[1] + b.p[1]) / 2], x0 = -G.hip * CSY - 12 * u, x1 = G.hip * 0.92 * CSY + 12 * u, w = halfW(G, YA0 + q.py) * sp.w * (1 + (q.fl || 0) * u);
  const v = x <= x0 ? l + (x - x0) * w : x >= x1 ? r + (x - x1) * w : mixn(l, r, (x - x0) / (x1 - x0)), k = v - m + q.hem * 60 * u * u, P_ = [M[0] + N[0] * k, M[1] + N[1] * k], lim = (sp.gy ?? 0) + 2 - (x > G.XC ? 5 : 0); if (P_[1] > lim) { P_[0] += (x > (x0 + x1) / 2 ? 1 : -1) * (P_[1] - lim) * 0.35; P_[1] = lim + (P_[1] - lim) * 0.06; } return P_;
}
const v2n = (a) => { const q = Math.hypot(a[0], a[1]) || 1; return [a[0] / q, a[1] / q]; };
// the pens that draw through the trunk
let WP = null; const w1 = (p) => { if (!WP) return p; const q = WP(p[0], p[1]); return p.length > 2 ? [q[0], q[1], p[2]] : q; };
function wcut(pts, closed = true) {
  if (!WP) return cut(pts, closed); const p = new Path2D(), n = pts.length; p.moveTo(...WP(pts[0][0], pts[0][1]));
  for (let i = 1; i <= (closed ? n : n - 1); i++) { const a = pts[i - 1], b = pts[i % n], dx = b[0] - a[0], dy = b[1] - a[1], q = Math.hypot(dx, dy) || 1, k = b[2] || 0, mx = (a[0] + b[0]) / 2 + dy / q * k, my = (a[1] + b[1]) / 2 - dx / q * k, m = Math.max(2, Math.min(12, Math.ceil(q / 16))); for (let j = 1; j <= m; j++) { const u = j / m, v = 1 - u; p.lineTo(...WP(v * v * a[0] + 2 * u * v * mx + u * u * b[0], v * v * a[1] + 2 * u * v * my + u * u * b[1])); } }
  if (closed) p.closePath(); return p;
}
const wspl = (pts, closed = true, T = 1) => spl(pts.map(w1), closed, T), wcirc = (x, y, r) => { const q = w1([x, y]); return circP(q[0], q[1], r); };
const wseg = (x0, y0, x1, y1, bx = 0, by = 0) => { if (!WP) return seg(x0, y0, x1, y1, bx, by); const p = new Path2D(), mx = (x0 + x1) / 2 + bx, my = (y0 + y1) / 2 + by; p.moveTo(...WP(x0, y0)); for (let j = 1; j <= 6; j++) { const u = j / 6, v = 1 - u; p.lineTo(...WP(v * v * x0 + 2 * u * v * mx + u * u * x1, v * v * y0 + 2 * u * v * my + u * u * y1)); } return p; };
const wcrease = (x0, y0, x1, y1, ...r) => { const a = w1([x0, y0]), b = w1([x1, y1]); crease(a[0], a[1], b[0], b[1], ...r); }, wblot = (x, y, ...r) => { const a = w1([x, y]); blot(a[0], a[1], ...r); };
const wat = (x, y, rot, fn, sx = 1, sy = 1) => { if (!WP) return at(x, y, rot, fn, sx, sy); const p = WP(x, y), q = WP(x + 1, y), w = WP; WP = null; at(p[0], p[1], rot + Math.atan2(q[1] - p[1], q[0] - p[0]), fn, sx, sy); WP = w; };
const wrect = (x, y, w, h) => { if (!WP) { g.fillRect(x, y, w, h); return; } wat(x + w / 2, y + h / 2, 0, () => g.fillRect(-w / 2, -h / 2, w, h)); };
// a drawing function rewritten so that it draws with these pens: the same picture, but it bends
const _wf = new Map(); function bent(fn) { let q = _wf.get(fn); if (!q) { const src = fn.toString().replace(/^\s*(?:function\s*)?(\w+)\s*\(/, (m, n) => (n === "function" ? m : "function (")); q = (0, eval)("(" + src.replace(/\b(cut|spl|seg|crease|blot|at)\(/g, "w$1(").replace(/\bcircP\(/g, "wcirc(").replace(/g\.fillRect\(/g, "wrect(").replace(/\.lineTo\(\.\.\.Q\(([^()]*(?:\([^()]*\))?[^()]*)\)\)/g, ".lineTo(...w1(Q($1)))") + ")"); _wf.set(fn, q); } return q; }
// ---------- the joints of a frame
function ankleOf(G, F_) { const [x, h, r] = F_, gy = F_[4] ?? 0, k = G.hs, px_ = (r > 0 ? 30 : -14) * k * (F_[5] ?? 1), vx = -px_, vy = -25 * k, c = Math.cos(r), s = Math.sin(r); return [x + px_ + vx * c - vy * s, gy - h + vx * s + vy * c]; }
function joints(c, q) {
  const G = geo(c), B = c.B, sp = spineOf(G, q), pc = YA0 + q.cy, pp = YA0 + q.py, J = { sp }, up = (y) => y - q.br * 1.1, zs = G.SR * 0.68 / SNY, X0 = G.XC * sp.wy;
  J.SN = [...spineAt(sp, X0 - G.SR * Math.cos(pc), up(B.shY + 17), 1), zs * Math.sin(pc)]; J.SF = [...spineAt(sp, X0 + G.SR * 1.04 * Math.cos(pc), up(B.shY + 15), 1), -zs * Math.sin(pc)];
  const hx = G.hip * Math.cos(pp), R = (x, y) => [q.p[0] + x * Math.cos(q.pr) - y * Math.sin(q.pr), q.p[1] + x * Math.sin(q.pr) + y * Math.cos(q.pr)]; J.HN = R(-hx, 2 + q.hl); J.HF = R(hx * 0.92, -q.hl);
  J.AN = q.nd ? [...q.nd] : ankleOf(G, q.nf); J.AF = q.fd ? [...q.fd] : ankleOf(G, q.ff);
  const wh_ = clamp(Math.abs(Math.sin(YA0 + (q.cy + q.hyw) / 2)) / SNY), pv = spineAt(sp, G.nx * wh_, up(G.ny), 1), cs = Math.cos(q.hr), sn = Math.sin(q.hr), ox = 8 * wh_; J.head = { hx: pv[0] + ox * cs + 40 * sn + q.ho[0], hy: pv[1] + ox * sn - 40 * cs + q.ho[1], r: q.hr }; J.neck = pv; return J;
}
const HV = {}; const handVec = (n) => (typeof n === "string" ? HV[n] || (HV[n] = [...HSH[n].f.flat(), ...HSH[n].th.flat(), ...HSH[n].tn]) : n), handOf = (v) => ({ f: [0, 1, 2, 3].map((i) => v.slice(i * 4, i * 4 + 4)), th: [0, 1, 2].map((i) => v3.n(v.slice(16 + i * 3, 19 + i * 3))), tn: v.slice(25, 28) });
// ---------- the face that turns: the features slide over the skull. The same looks as head() of _head.js
function head2(c, E, t, o) {
  const sk = c.skin, Y = clamp(o.yaw, -1.6, 1.6), Q = clamp(o.pitch, -1.4, 1.4), jaw = o.talk ? o.talk.o * 4.2 : (E.m?.o || 0) * 3, N = o.N, H_ = N && hairOf(c.hair2), hs = N ? {} : HAIR[c.hair?.style] || HAIR.none, sway = o.sway;
  const F0 = FACE(c).map(([x, y]) => [x + (x > 18 && y < 34 ? Y * 1.0 : y > 30 ? Y * 2.6 : 0), y + (y > 30 ? Q * 1.6 + jaw * clamp((y - 28) / 20) : Q * 0.4)]), face = spl(F0);
  if (!c.noear) at(-Y * 1.7, Q * -0.6, 0, () => { const k = c.bigear || 1; cel(spl([[-31, -2], [-38 * k, -6 * k], [-42.5 * k, 0], [-41 * k, 12], [-35, 20], [-29, 18]]), sk, { sh: 5 }); line(spl([[-37, 0], [-39, 6], [-35.5, 11]], false), sk.s, 1.8, 0.9, 0.6); if (c.earpoint) cel(spl([[-37, -4], [-47, -17, 1], [-40, 4]]), sk, { sh: 3 }); });
  cel(face, sk, { sh: 7, line: 1.8, in: () => {
    if (hs.shade) { g.save(); g.fillStyle = sk.s; g.globalAlpha *= 0.95; g.translate(Y * 2, Q); hs.shade(c, t, sway); g.restore(); }
    g.fillStyle = rgba(sk.s, 0.55); g.fill(spl([[-36, 6], [-27 + Y * 2, 20], [-14 + Y * 3, 36 + jaw * 0.4], [2 + Y * 3, 49 + jaw], [-20, 52 + jaw], [-46, 30]]));
    if (c.blush || E.blush) { g.fillStyle = rgba(c.blushc || "#ee5d72", (c.blush || 0) + (E.blush || 0)); for (const [x, y, r] of [[-8, 22, 12], [31, 22, 8]]) { g.beginPath(); g.ellipse(x + Y * 4, y + Q * 3, r, r * 0.55, 0, 0, TAU); g.fill(); } }
    if (E.gloom || c.gloom) { const gr = g.createLinearGradient(0, -34, 0, 24); gr.addColorStop(0, "rgba(10,8,40,.92)"); gr.addColorStop(1, "rgba(10,8,40,0)"); g.save(); g.globalAlpha *= E.gloom || c.gloom; g.fillStyle = gr; g.fillRect(-50, -60, 110, 90); g.restore(); }
    for (const m of c.marks || []) at(Y * 3.4, Q * 2.6, 0, () => MARK[m.k](c, m));
    if (N) { g.fillStyle = sk.s; g.save(); g.globalAlpha *= 0.92; hair2shade(N, 1.6 - LX * FLIP * 1.5, 5); g.restore(); }
  } });
  c.face2?.(c, E, t, { Y, Q, jaw });                                                                  // paint of a hero under the features (a clown's mask, a scar)
  if (!c.nonose) at(Y * 5, Q * 4.2, 0, () => { const nf = c.nose || 1, w = 29.4 * (0.985 + nf * 0.015); if (S > 0.32) { g.fillStyle = sk.s; g.fill(spl([[24, 9], [w, 20.6, 0], [28, 24.4], [20.6 - nf, 24.8, 1], [24.6, 21]])); line(spl([[25.4, 8.6], [w + 0.2, 20.8], [27.6, 24.6], [23, 25]], false), sk.ink, 1.5, 0.85, 0.7); g.fillStyle = sk.l; g.beginPath(); g.ellipse(25.4, 19, 1.7, 2.4, 0.3, 0, TAU); g.fill(); } else { g.fillStyle = sk.d; g.fillRect(24, 20, Math.max(5, 1 / S), Math.max(3.4, 1 / S)); } if (c.bignose) cel(spl([[19, 12], [28, 10], [36, 20], [32, 28], [20, 28], [15, 21]]), { ...sk, b: mixc(sk.b, "#e0566a", 0.35), s: mixc(sk.s, "#a02c4e", 0.3) }, { sh: 4, line: 1.4 }); });
  const EE = { ...E, open: (E.open ?? 0.86) * (o.blink ?? 1) }, E1 = o.blinkN != null ? { ...EE, open: EE.open * o.blinkN } : EE, E2 = o.blinkF != null ? { ...EE, open: EE.open * o.blinkF } : EE;
  if (!c.noeyes) { at(1.5 + Y * 4.2, 8.5 + Q * 3.2, 0, () => eye(o.eyeN ? { ...c, eyes: { ...c.eyes, ...o.eyeN } } : c, E1, true), 1 - 0.03 * Y, 1); at(27 + Y * 3.2, 8 + Q * 3.2, 0, () => eye(o.eyeF ? { ...c, eyes: { ...c.eyes, ...o.eyeF } } : c, E2, false), 1 - 0.13 * Math.max(0, Y) - 0.05 * Math.min(0, Y), 1); }
  const br = () => at(Y * 3.9, Q * 3, 0, () => brows(c, E)), slide = (kx, ky, fn) => at(Y * kx, Q * ky, 0, fn); if (!hs.browsOver && !H_?.browsOver) br();
  if (!c.nomouth) slide(4.3, 3.2, () => mouth(c, E, o.talk));
  if (c.beard && !(H_ && H_.beard)) slide(3.6, 2.6, () => BEARD[c.beard.style](c, c.beard.r, t, sway, { talk: o.talk }));
  if (H_ && H_.beard) hair2beard(H_, N);
  const G_ = (c.wear || []).find((x) => x.k === "goggles");
  if (N) hair2front(H_, N, o.f, G_ && (() => goggleStrap(G_, Y, Q, o))); else slide(1.2, 0.8, () => hs.front?.(c, c.hair.r, t, sway, o));
  if (hs.browsOver || H_?.browsOver) { g.save(); g.globalAlpha *= 0.95; br(); g.restore(); }
  for (const w of c.wear || []) if (w.k === "goggles") goggles2(w, Y, Q, o); else slide(w.ky ?? 3, w.kq ?? 2, () => WEAR[w.k](c, w, t, sway, { ...o, Y, Q }));
  if (E.sweat && S > 0.3) at(-21 + Y * 3, -8 + ((t * 0.5) % 1) * 6, 0, () => { const d = spl([[0, -7, 1], [3.6, 1], [0, 5], [-3.6, 1]]); g.fillStyle = "#bfe9ff"; g.fill(d); line(d, "#3a78b0", 1, 0.9, 0.6); });
  if (E.vein && S > 0.3 && !N) at(-17, -29, 0.2, () => { for (let i = 0; i < 4; i++) at(0, 0, i * TAU / 4, () => line(seg(2, -2, 6.5, -6.5, i % 2 ? 2 : -2, 1), "#d3344f", 2, 1, 0.8)); });
  if (E.tears) for (const [x, y, i] of [[-2 + Y * 4, 15 + Q * 3, 0], [29 + Y * 3, 14 + Q * 3, 1]]) { const u = (t * 0.7 + i * 0.4) % 1, l = 10 + 12 * u; g.fillStyle = rgba("#bfe9ff", 0.9); g.fill(spl([[x - 1.8, y], [x + 1.8, y], [x + 1.5, y + l], [x, y + l + 3], [x - 1.5, y + l]])); g.fillStyle = rgba("#ffffff", 0.9); g.fillRect(x - 0.7, y + l - 1, 1.6, 2); }
}
const GOGY = (o) => mixn(8, -25.5, o.goggles ?? 1);
function goggleStrap(w, Y, Q, o) { const y = GOGY(o) + Q * 1.6, k = o.goggles ?? 1, p = new Path2D(); p.moveTo(-10, y - 6); p.quadraticCurveTo(-32, y - 5 + (1 - k) * 2, -47, y + 4); p.lineTo(-45, y + 11); p.quadraticCurveTo(-31, y + 4, -10, y + 4); p.closePath(); g.fillStyle = w.strap || "#12152a"; g.fill(p); line(p, "#070919", 1, 0.9, 0.6); const q = new Path2D(); q.moveTo(-10, y - 4.6); q.quadraticCurveTo(-32, y - 3.6, -46, y + 5); line(q, "#3c466e", 1.2, 0.9, 0.6); }
function goggles2(w, Y, Q, o) {
  const up = o.goggles ?? 1, y = GOGY(o) + Q * 1.8, sc = mixn(1.06, 0.96, up), fr = w.r, L = w.lens || "#e0364f", X = Y * 3.4; g.fillStyle = "#12152a"; g.fill(cut([[-14 + X, y - 5], [42 + X * 0.7, y - 4], [41 + X * 0.7, y + 5], [-14 + X, y + 5]])); g.fillStyle = fr.d; g.fillRect(12.4 + X, y - 4, 6, 5.6);
  const lens = (x, a, b, r) => at(x + X, y - 1, r, () => {
    g.fillStyle = "rgba(6,7,24,.42)"; g.fill(moved(spl([[-a - 4, 1], [-a * 0.6, -b - 4], [a * 0.6, -b - 4], [a + 4, 0], [a * 0.7, b + 4], [-a * 0.7, b + 4]]), -1, 3.4));
    cel(spl([[-a - 4.2, 0.6], [-a * 0.62, -b - 4], [a * 0.62, -b - 4], [a + 4.2, 0], [a * 0.72, b + 4.2], [-a * 0.72, b + 4.2]]), fr, { sh: 4, hl: 2.4, line: 1.7 }); const p = spl([[-a, 0.5], [-a * 0.55, -b], [a * 0.55, -b], [a, 0], [a * 0.62, b], [-a * 0.62, b]]), gr = g.createLinearGradient(-a, -b, a, b); gr.addColorStop(0, mixc(L, "#ffd9e4", 0.42)); gr.addColorStop(0.42, L); gr.addColorStop(1, mixc(L, "#1a0426", 0.68)); g.fillStyle = gr; g.fill(p);
    const sl = (o.f ? o.f.r * 9 : 0) - Y * 3; g.save(); g.clip(p); g.translate(sl, 0); g.fillStyle = "rgba(255,240,248,.8)"; g.fill(spl([[-a * 0.75, -b * 0.2, 1], [-a * 0.2, -b * 1.1, 1], [a * 0.12, -b * 1.1, 1], [-a * 0.5, b * 0.5, 1]])); g.globalAlpha *= 0.45; g.fill(spl([[a * 0.2, -b * 1.1, 1], [a * 0.34, -b * 1.1, 1], [-a * 0.24, b * 0.9, 1], [-a * 0.36, b * 0.7, 1]])); if (w.on || o.gogglesOn) { g.globalAlpha = 1; g.globalCompositeOperation = "lighter"; g.fillStyle = rgba(L, 0.7); g.fill(p); } g.restore(); line(p, "#1a0713", 1.2, 0.9, 0.6);
  });
  lens(27, 9.4 * sc * (1 - 0.1 * Math.max(0, Y)), 7.8 * sc, 0.05); lens(0, 13.2 * sc, 9 * sc, -0.05);
}
// ---------- feet that bend: the shaft follows the shin (sh), the sole the ground, the toes stay down when the heel comes up (toe). FOOT2[k](r, sole, sh, toe, c)
const ftR = (x, y, a, ox, oy) => { const c = Math.cos(a), s = Math.sin(a), X = x - ox, Y = y - oy; return [ox + X * c - Y * s, oy + X * s + Y * c]; };
const FOOT2 = {
  boot: (r, sole, sh, toe) => {
    const a = clamp(sh, -1.1, 1.1), U = (x, y, k = 1) => ftR(x, y, a * k, 0, -2), T = (x, y) => ftR(x, y, -toe, 29, 23);
    cel(cut([U(-17, -50), [...U(17, -50), -3], [...U(18, -14, 0.55), 2], [32, -2, 3], [...T(46, 10), -4], [...T(47.5, 20), -1], [29, 21], [-20, 21, 0], [...U(-20, -2, 0.35), -2]]), r, { sh: 8, hl: 3.4, line: 1.8 });
    cel(cut([[-21, 18], [29, 18], [...T(48.5, 17), 0], [...T(48.5, 25), -2], [29, 26], [-21, 26, 0]]), sole || ramp("#11142a"), { sh: 0, line: 1.4 });
    if (S > 0.26) { line(seg(...U(-17, -38), ...U(17, -39), 0, 3), r.d, 2, 0.8, 0.7); line(seg(-14, -6, 20, -10, 2, 5), r.d, 1.8, 0.7, 0.7); for (let i = 0; i < 3; i++) { const p = U(11 + i * 3, -30 + i * 8, 1 - i * 0.3), q = U(19 + i * 5, -32 + i * 9, 1 - i * 0.35); line(seg(...p, ...q), r.l, 1.7, 0.8, 0.6); } }
  },
  wrap: (r, sole, sh, toe) => {
    const a = clamp(sh, -1.1, 1.1), U = (x, y, k = 1) => ftR(x, y, a * k, 0, -2), T = (x, y) => ftR(x, y, -toe, 27, 23);
    cel(cut([U(-15, -50), [...U(15, -50), -2], [...U(16, -12, 0.55), 2], [30, 0, 3], [...T(43, 12), -4], [...T(44, 21), -1], [27, 22], [-18, 22, 0], [...U(-18, -1, 0.35), -2]]), r, { sh: 8, line: 1.8 });
    if (S > 0.22) for (let i = 0; i < 6; i++) { const k = i > 3 ? 0.3 : 1 - i * 0.16; line(seg(...U(-17, -42 + i * 9, k), ...U(18 + (i > 3 ? (i - 3) * 8 : 0), -46 + i * 10, k), 0, 4), r.d, 1.7, 0.75, 0.7); }
    cel(cut([[-20, 19], [28, 19], [...T(45, 18), 0], [...T(45, 26), -2], [28, 26], [-20, 26, 0]]), sole || ramp("#23203a"), { sh: 0, line: 1.3 });
  },
  shoe: (r, sole, sh, toe, c) => {                                                                    // a low shoe, a sock over it
    const a = clamp(sh, -1.1, 1.1), U = (x, y, k = 1) => ftR(x, y, a * k, 0, -2), T = (x, y) => ftR(x, y, -toe, 28, 23), so = c.shoes.sock || ramp("#c9d6ee");
    cel(cut([U(-13, -46), [...U(13, -46), -2], [...U(15, -8, 0.6), 0], [16, 8, 0], [-16, 8, 0], [...U(-15, -8, 0.4), 0]]), so, { sh: 6, line: 1.5 });
    cel(cut([[-18, -6], [4, -6, 4], [18, -8, 0], [32, 3, 3], [...T(46, 11), -4], [...T(47, 20), -1], [28, 21], [-20, 21, 0]]), r, { sh: 7, hl: 3, line: 1.8 }); cel(cut([[-21, 18], [28, 18], [...T(48, 17), 0], [...T(48, 25), -2], [28, 26], [-21, 26, 0]]), sole || ramp("#e6eefb"), { sh: 0, line: 1.4 }); if (S > 0.26) for (let i = 0; i < 3; i++) line(seg(12 + i * 6, -5 + i * 4, 20 + i * 6, -9 + i * 5), r.l, 1.8, 0.9, 0.6);
  },
  bare: (r, sole, sh, toe, c) => { const a = clamp(sh, -1.1, 1.1), sk = c.skin, U = (x, y, k = 1) => ftR(x, y, a * k, 0, -2), T = (x, y) => ftR(x, y, -toe, 28, 23); cel(cut([U(-11, -48), [...U(11, -48), 0], [...U(13, -12, 0.6), 2], [30, 6, 3], [...T(45, 15), -4], [...T(46, 24), -2], [28, 25], [-17, 25, 0], [...U(-17, 6, 0.35), -3]]), sk, { sh: 6, line: 1.7 }); if (S > 0.3) for (let i = 0; i < 4; i++) { const p = T(33 + i * 3.4, 15 + i * 0.6), q = T(35 + i * 3.2, 21); line(seg(...p, ...q), sk.d, 1.2, 0.8, 0.6); } },
};
const KNEE = [0.78, -0.06, 0.62];
function leg2(c, B, I, near, F_, toe, fx) {                                                            // I: { H, E, W }: the hip, the knee, the ankle; fx: how the foot is turned (-1 .. 1: the side it looks to, narrow when it looks at the viewer)
  const P_ = c.bottom, r = near ? P_.r : { ...P_.r, b: mixc(P_.r.b, P_.r.s, 0.55), l: P_.r.b }, L = B.lw, lo = P_.loose ?? 1, hip = I.H, k = I.E, ft = I.W, rot = F_[2], a = Math.atan2(ft[1] - k[1], ft[0] - k[0]) - Math.PI / 2, m = (p, q, u) => [mixn(p[0], q[0], u), mixn(p[1], q[1], u)], tk = P_.tuck, t1 = m(hip, k, 0.45), c1 = m(k, ft, 0.34), e = m(k, ft, tk ? 0.77 : 0.93), sh = c.shoes, sg = fx < 0 ? -1 : 1, da = wrapA(a - rot) * sg;
  const foot = () => at(ft[0], ft[1], rot, () => { const F0 = FLIP; FLIP *= sg; (FOOT2[sh.k || "boot"] || FOOT2.boot)(near ? sh.r : { ...sh.r, b: mixc(sh.r.b, sh.r.s, 0.55) }, sh.sole, da, toe || 0, c); FLIP = F0; }, B.hs * (sh.w || 1) * fx, B.hs * (sh.w || 1)); if (!sh.over) foot();
  cel(tube([[hip[0], hip[1] - 8, L[0]], [t1[0], t1[1], L[0] * 0.96 * lo], [k[0], k[1], L[1] * 1.04 * lo], [c1[0], c1[1], L[1] * 1.02 * lo], [e[0], e[1], L[2] * (tk ? 1.24 : P_.wide || 1.1) * lo]], { flat1: 1 }), r, { sh: 13, dsh: 6, hl: near ? 4 : 0, line: 2, in: () => {
    if (P_.stripe) P_.stripe(c, { hip, k, ft, near, r, L, m }); if (S < 0.2) return; const d = Math.atan2(k[1] - hip[1], k[0] - hip[0]);
    for (const [u, x0, x1, b] of [[0.10, -30, 4, 9], [0.22, 30, 2, -7], [0.80, -28, 0, 8], [0.92, -26, 6, 9], [1.05, 26, 0, 8]]) { const q = m(hip, k, u); crease(q[0] + x0, q[1] - 6, q[0] + x1, q[1] + 5, b * 0.6, b > 0 ? 7 : -7, r.d, 0.8, r.l); }
    for (const [u, x, b] of [[0.5, -20, 6], [0.64, 19, -2], [0.72, -18, 4]]) { const z = m(k, ft, u); crease(z[0] + x, z[1] - 6, z[0] + b, z[1] + 4, 5, 6, r.d, 0.8, r.l); }
    if (P_.pocket && near) { const q = m(hip, k, 0.52); at(q[0] - 9, q[1], d - Math.PI / 2, () => { cel(cut([[-17, -20], [13, -20], [14, 22], [-17, 23]]), r, { sh: 4, line: 1.5 }); cel(cut([[-19, -24], [15, -24], [15, -9], [-2, -4], [-19, -9]]), r, { sh: 4, line: 1.5 }); }); }
  } });
  if (sh.over) foot(); if (P_.pad && near) at(k[0] + 3, k[1], (Math.atan2(ft[1] - k[1], ft[0] - k[0]) + Math.atan2(k[1] - hip[1], k[0] - hip[0])) / 2 - Math.PI / 2, () => cel(cut([[-15, -22], [17, -22, -4], [20, 6, -3], [2, 26, -4], [-15, 8, -3]]), P_.pad, { sh: 6, hl: 4, line: 1.7 }));
  c.legItem?.(c, { hip, k, ft, near, rot, fx });
}
// ---------- the figure of one frame. o: { x, y: the ground under him on the picture, s, t, E, talk, blink, holdN, holdF, only: "arm" | "head" ... }
const LONG = (c) => (c.top.hem ?? 0) > 90 || c.top.k === "robe" || c.top.long;
function figure2(c, q, o) {
  const B = c.B, G = geo(c), J = q.J, t = o.t, s = o.s, d = q.d; S = s; FLIP = d < 0 ? -1 : 1; g.save(); g.translate(o.x, o.y); g.scale(s * d, s);
  const A = {}; for (const k of ["n", "f"]) { const a = q.A[k], up = clamp((a.S[1] - a.W[1]) / 190), S0 = [a.S[0] + (k === "n" ? 7 : -7) * up, a.S[1] - 15 * up, a.S[2]], I = ik3(S0, a.W, B.up, B.fo, a.e); A[k] = { S: S0, E: I.E, W: I.W, d: a.d, m: a.m, sh: handOf(a.h), t: a.t, z: a.z, dark: a.dark, dk: a.dk }; }
  const zn = armShape(c, B, A.n, true), zf = armShape(c, B, A.f, false), warp = (x, y) => spineAt(J.sp, x, y); let tor = null; q.G = { zn, zf }; zn.rightArm = q.nearR !== false; zf.rightArm = !zn.rightArm;
  const put = (z, h) => { const P_ = gripOf(z); h.f(h.under ? P_.fist : P_.palm, P_.an, c, z, P_); }, hold = (near) => (near ? o.holdN : o.holdF), cut_ = (near) => c.noarm && (near ? q.nearR : !q.nearR) === (c.noarm === "R");
  const stump = (z) => { const T = c.top, R = z.near ? T.r : far_(T.r), a = z.S, sw = (q.slv?.[z.near ? 0 : 1] || 0), kx = a[0] + (z.near ? -4 : 4) + sw * 26, ky = a[1] + 62; cel(spl([[a[0] - z.rs, a[1] - 4], [a[0], a[1] - z.rs * 0.8], [a[0] + z.rs, a[1] - 4], [mixn(a[0], kx, 0.6) + z.rs * 0.7, a[1] + 36], [kx + 8, ky], [kx - 8, ky], [mixn(a[0], kx, 0.6) - z.rs * 0.7, a[1] + 36]]), R, { sh: 8, dsh: 4, line: 1.8, in: () => { crease(a[0] - 8, a[1] + 10, kx - 2, ky - 8, 5, 5, R.d, 0.8, R.l); } }); cel(spl([[kx - 11, ky - 5], [kx, ky - 10], [kx + 11, ky - 4], [kx + 9, ky + 8], [kx - 8, ky + 9]]), R, { sh: 5, line: 1.7 }); for (const e of [-1, 1]) cel(cut([[kx - 3, ky + 5], [kx + 3, ky + 5], [kx + e * 10 + sw * 14, ky + 26], [kx + e * 2 + sw * 14, ky + 29]]), R, { sh: 4, line: 1.5 }); };
  const partU_ = (z, ...r) => (cut_(z.near) ? stump(z) : partU(c, B, z, ...r)), fore = (z, over) => { if (cut_(z.near)) return; const h = hold(z.near), out = z.f > 0.42; if (!out) partH(c, B, z); partF(c, B, z, tor, over); partW(c, B, z); c.armItem?.(c, z, q); if (h && h.under) { put(z, h); partH(c, B, z, true); } else if (out) partH(c, B, z, true); if (h && !h.under) put(z, h); };
  // legs first in numbers: a long skirt needs them
  const LG = {}; for (const near of [true, false]) { const h = near ? J.HN : J.HF, F_ = near ? q.nf : q.ff, a = near ? J.AN : J.AF, w = clamp(F_[3] || 0), kd = (near ? q.nk : q.fk) || KNEE, I = ik3([h[0], h[1], 0], [a[0], a[1], 0], B.th, B.sn, kd), sh = Math.atan2(I.W[1] - I.E[1], I.W[0] - I.E[0]) - Math.PI / 2; LG[near ? "n" : "f"] = { H: h, E: I.E, W: I.W, F_: [F_[0], F_[1], mixn(F_[2], sh + F_[2], w)], toe: (1 - w) * clamp(F_[2], 0, 1.2) * 0.92 * clamp(1 - F_[1] / 26), fx: near ? q.nfx ?? 1 : q.ffx ?? 1 }; }
  q.LG = LG; const legOf = (near) => { if (o.nolegs) return; const l = LG[near ? "n" : "f"]; leg2(c, B, l, near, l.F_, l.toe, l.fx); }; if (LONG(c)) { J.sp.leg = { n: [LG.n.H, LG.n.E, LG.n.W], f: [LG.f.H, LG.f.E, LG.f.W] }; J.sp.gy = 0; }
  const f_ = J.head, hk = q.hk || 1, hk0 = G.hk * (c.headk || 1), hd = (fn) => at(f_.hx, f_.hy, f_.r, () => { const F0 = FLIP; FLIP *= hk; fn(); FLIP = F0; }, hk * hk0, hk0), H_ = c.hair2 && hairOf(c.hair2), N = H_ && hairNodes(H_, q.hair, q.hf, hk0), hc = Math.cos(f_.r), hs = Math.sin(f_.r), hp = (x, y) => { x *= hk; return [f_.hx + x * hc - y * hs, f_.hy + x * hs + y * hc]; };
  const hsw = (i, a = 1) => (Math.sin(t * 1.9 + i * 1.7) * 1.3 + (q.hsw || 0) * (0.7 + 0.6 * hash(i * 3.1))) * a, sw = (i, a = 1) => (q.hem * 15 + Math.sin(t * 1.7 + i * 1.9) * 1.1) * a, w_ = (fn) => { WP = warp; fn(); WP = null; }, hs_ = H_ ? null : HAIR[c.hair?.style] || HAIR.none;
  const face = () => (q.hb ? headBack(c, H_, N, q, hsw, t) : head2(c, o.E, t, { yaw: q.hy, pitch: q.hp, talk: o.talk, blink: o.blink, blinkN: o.blinkN, blinkF: o.blinkF, eyeN: o.eyeN, eyeF: o.eyeF, N, f: q.hf, goggles: o.goggles ?? q.gog, gogglesOn: o.gogglesOn, sway: hsw })), hairBack = () => hd(() => { if (N) hair2back(H_, N); else hs_.back?.(c, c.hair.r, t, hsw); });
  const Z = { A, zn, zf, legOf, hd, H_, N, sw, w_, fore, hp, face, partU_, hairBack, warp };
  if (q.back) return figureBack(c, q, o, Z);
  if (c.backItem && !o.nosword) w_(() => bent(c.backItem)(t, sw));
  if (A.n.z === "back") { partU_(zn); fore(zn); }
  if (!q.hb) hairBack();
  if (c.hood) w_(() => { const [ox, oy] = q.hood, y = B.shY; cel(wspl([[-44 + ox * 0.5, y + 14], [-55 + ox, y - 14 + oy], [-35 + ox, y - 33 + oy], [4 + ox * 0.6, y - 26 + oy * 0.6], [26, y - 8], [10, y + 20]]), c.hood, { sh: 8, line: 1.7 }); });
  if (c.cape) w_(() => bent(c.cape)(c, B, t, q.br, sw));
  if (!o.ord) partU_(zf); if (!o.ord && A.f.z !== "front") fore(zf);
  legOf(false); if (q.legTop !== "n") legOf(true);
  if (c.bone?.N) boneNeck(hp, (x, y) => spineAt(J.sp, x, y, 1), G.nx + 6, B); else { const hx = G.nx + 8, n = B.neckW, W_ = (x, y) => spineAt(J.sp, x, y, 1); cel(spl([hp(-n - 12, 26), W_(hx - n - 7, B.shY - 2), W_(-n - 16, B.shY + 10), W_(n + 18, B.shY + 10), W_(hx + n - 4, B.shY - 6), hp(n - 2, 40)]), c.skin, { sh: 0, line: 1.5, in: () => { g.fillStyle = c.skin.s; g.fill(spl([hp(-40, 10), hp(40, 10), hp(n + 6, 60), hp(2, 70), hp(-n - 12, 52)])); } }); }
  w_(() => bent(TOP[c.top.k])(c, B, t, q.br, sw)); tor = TORSO;
  if (q.legTop === "n") legOf(true);
  hd(face);
  w_(() => { const F_ = TOP[c.top.k + "Front"]; if (F_) bent(F_)(c, B, t, q.br, sw); if (c.chest) bent(c.chest)(B, q.br, t, sw, q); });
  if (H_ && N && (N.tail || N.fall)) hd(() => hair2fall(H_, N));
  if (o.ord) { const Q = { nU: () => partU_(zn, tor, 1), fU: () => partU_(zf, tor, 1), nF: () => { partF(c, B, zn); partW(c, B, zn); }, fF: () => { partF(c, B, zf); partW(c, B, zf); }, nH: () => partH(c, B, zn), fH: () => partH(c, B, zf) }; for (const k of o.ord) Q[k](); }
  else { if (A.f.z === "front") fore(zf, true); if (A.n.z !== "back") { partU_(zn, tor, 1); fore(zn); } }
  o.over?.(Z); g.restore(); FLIP = 1;
}
// the head from behind: the hair hangs over the nape, the strap of the goggles goes round
function headBack(c, H_, N, q, hsw, t) {
  cel(spl([[-24, -30], [10, -40], [33, -28], [37, 2], [33, 26], [18, 42], [-4, 44], [-24, 34], [-32, 6]]), c.skin, { sh: 6, line: 1.6 }); if (!c.noear) cel(spl([[34, -4], [41, -6], [44, 4], [38, 16], [32, 14]]), c.skin, { sh: 4, line: 1.4 }); const w = (c.wear || []).find((x) => x.k === "goggles"), strap = w && (() => { const p = new Path2D(); p.moveTo(-46, -8); p.quadraticCurveTo(0, 2, 37, -13); p.lineTo(37, -5); p.quadraticCurveTo(0, 11, -45, 1); p.closePath(); g.fillStyle = w.strap || "#12152a"; g.fill(p); line(p, "#070919", 1, 0.9, 0.6); });
  if (!N) { const r = c.hair?.r; if (r && c.hair.style !== "none") { const m = spl([[-44, -8], [-40, -38], [-14, -55], [14, -55], [36, -38], [40, -8], [34, 18], [20 + hsw(1), 34], [-6 + hsw(2), 38], [-30 + hsw(3), 28]]); cel(m, r, { sh: 8, hl: 4, line: 1.6, in: () => { for (const x of [-24, -8, 10, 24]) line(seg(x, -40, x * 1.2, 26, x * 0.1, 0), r.d, 1.6, 0.8, 0.7); } }); } strap?.(); return; }
  if (H_.behind) { H_.behind(c, H_, N, q, hsw, strap); return; }
  const pal = H_.pal, M = (L, f_) => (L || []).map(([l, n]) => [{ ...l, b: f_ ? -l.b : l.b }, n.map(([x, y]) => (f_ ? [-6 - x, y] : [x, y]))]), O_ = (L, dx, dy) => (L || []).map(([l, n]) => [l, n.map(([x, y]) => [x + dx, y + dy])]);
  layerOf(M(N.back, 1), pal, 1); const m = spl([[-46, -12], [-34, -44], [2, -54], [30, -43], [38, -16], [34, 10], [27, 30], [12, 50], [-10, 54], [-30, 46], [-44, 22]]); line(m, pal.out, 1.8, 1, 1.2); g.fillStyle = pal.deep; g.fill(m);
  layerOf(N.back, pal, 0); layerOf(M(N.low, 1), pal, 0); layerOf(O_(N.side, 58, -4), pal, 0);
  const B_ = N.back || [], sw = B_.length ? clamp(B_.reduce((a, [l, n]) => a + n[HN - 1][0] - l.rest[HN - 1][0], 0) / B_.length, -40, 40) * 0.6 : 0, ln = H_.nape || 48, L = [-27, -4, 19, -16, 8, 30].map((x, i) => [{ w: 20, b: i % 2 ? 0.4 : -0.4, h: 0.7 }, [...Array(HN).keys()].map((j) => { const u = j / (HN - 1); return [x * (1 + 0.12 * u) + sw * u * u, -10 + u * (i < 3 ? ln + 12 : ln + 5 * (i % 2)) - Math.abs(x) * 0.18 * u]; })]); layerOf(L.slice(0, 3), pal, 0); layerOf(L.slice(3), pal, 0);
  hair2front(H_, { crown: N.crown || [], low: N.low, side: [], bangs: [] }, { yaw: 0, pitch: 0 }, strap);
}
// the back of the figure: no buttons, the hood to the viewer; a long robe falls to the feet
function figureBack(c, q, o, Z) {
  const { A, zn, zf, legOf, hd, N, sw, w_, fore, hp, face, partU_, hairBack } = Z, B = c.B, T = c.top, y = B.shY, a = B.shN, b = B.shF, w = B.waY, lng = LONG(c); partU_(zf); if (A.f.z !== "front") fore(zf); if (A.n.z !== "front") fore(zn); legOf(false); legOf(true);
  if (c.bone?.N) boneNeck(hp, (x, y_) => spineAt(q.J.sp, x, y_, 1), 0, B); else { const n = B.neckW, W_ = (x, y_) => spineAt(q.J.sp, x, y_, 1); cel(spl([hp(-n - 8, 26), W_(-n - 12, y + 2), W_(n + 10, y + 2), hp(n + 2, 34)]), c.skin, { sh: 0, line: 1.5 }); }
  if (T.back2) { w_(() => bent(T.back2)(c, B, t_(o), q.br, sw)); } else w_(() => {
    const fl = sw(3, 1.2), R = T.r, Y_ = T.yoke || R, tr = T.trim, H = T.hem ?? (lng ? 296 : 32);
    if (lng) { const e = (i, k = 1) => sw(i, 3 * k), p = wcut([[B.hiN - 4, w + 10], [B.hiN - 16, 60, 3], [B.hiN - 38 + e(1, 0.6), 170, 3], [B.hiN - 54 + e(2), H + 4, 2], [B.hiN * 0.4 + e(4), H + 14, -5], [B.hiF * 0.4 + e(5), H + 14, -4], [B.hiF + 38 + e(7), H + 6, -4], [B.hiF + 26 + e(8, 0.6), 160, 2], [B.hiF + 12, 40, 2], [B.hiF, w + 10, 2]]); cel(p, R, { sh: 20, dsh: 9, hl: 7, line: 2, in: () => { for (const [x, k] of [[-0.7, 12], [-0.25, 8], [0.25, -8], [0.7, -12]]) wcrease(B.hiF * x, 0, B.hiF * x * 1.5 + e(3, 0.8), H, k, k * 1.3, R.d, 0.8, R.l); } }); if (tr) line(wcut([[B.hiN - 53 + e(2), H - 6], [B.hiN * 0.4 + e(4), H + 4, -5], [B.hiF * 0.4 + e(5), H + 4, -4], [B.hiF + 37 + e(7), H - 4, -4]], false), tr.b, 9, 1, 1); }
    const hem = lng ? w + 40 : Math.min(H, 44), p = wcut([[-8, y - 14], [a - 2, y + 2, -7], [a - 5, y + 42, -3], [B.waN - 11, w + 4, 5], [B.hiN - 17 + fl, hem, -4], [0 + fl, hem + 9, 4], [B.hiF + 14 + fl, hem - 2, 4], [B.waF + 11, w + 4, 4], [b + 5, y + 42, 4], [b + 2, y + 2, -3], [18, y - 13, -6]]); TORSO = [p];
    cel(p, R, { sh: 13, dsh: 6, hl: 5, line: 1.9, in: () => { if (T.yoke) { const k = wcut([[a - 20, y - 24], [b + 20, y - 24], [b + 20, y + 34], [0, y + 46, -4], [a - 20, y + 34, -4]]); g.fillStyle = Y_.b; g.fill(k); line(k, R.ink, 1.6); } for (const z of [[a + 8, y + 62, -10, y + 84, 8, 9], [b - 8, y + 62, 8, y + 86, -8, -8], [B.waN - 4, w - 14, 0, w + 6, 8, 9], [B.waF + 4, w - 10, 6, w + 8, -6, -7], [-6, w + 20, -4, hem, 5, 7]]) wcrease(...z, R.d, 0.75, R.l); } });
    const be = T.sash || T.belt; if (be) cel(wcut([[B.waN - 11, w + (lng ? 0 : 60)], [B.waF + 10, w + (lng ? 0 : 60), -5], [B.waF + 12, w + (lng ? 30 : 78), 0], [B.waN - 13, w + (lng ? 32 : 80), 6]]), be, { sh: 6, dsh: 3, line: 1.7 });
    if (T.strap) { const s_ = !q.nearR ? wcut([[a + 12, y - 2], [a + 26, y - 8], [B.waF + 12, w + 22], [B.waF + 8, w + 36]]) : wcut([[b - 12, y - 2], [b - 26, y - 8], [B.waN - 12, w + 22], [B.waN - 8, w + 36]]); cel(s_, T.strap, { sh: 4, hl: 2, line: 1.7 }); }
    if (c.hood) { const [ox, oy] = q.hood; cel(wspl([[-34 + ox, y - 16], [-46 + ox, y + 8 + oy], [-26 + ox, y + 40 + oy], [2 + ox, y + 50 + oy], [30 + ox, y + 38 + oy], [44 + ox, y + 6 + oy], [30, y - 20], [0, y - 26]]), c.hood, { sh: 9, dsh: 4, hl: 3, line: 1.8 }); } }); const tor = TORSO;
  if (c.backItem && !o.nosword) w_(() => bent(c.backItem)(o.t, sw)); if (A.f.z === "front") fore(zf, true); partU_(zn, tor, 1); if (A.n.z === "front") fore(zn); if (!q.hb) hairBack(); hd(face); o.over?.(Z); g.restore(); FLIP = 1;
}
const t_ = (o) => o.t;
