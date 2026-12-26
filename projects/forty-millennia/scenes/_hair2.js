// hair2.js — hair as locks with weight. A lock is a chain of seven nodes: the root sits on the skull, every next node is pulled to its place by a weaker
// and slower spring, drags in the air, leans with the wind and hangs down when the head tilts. The chains are worked out from the start of a shot
// in fixed steps (see bake in _act.js), so a frame is still a pure function of time. Units and origin are those of head.js.
"use strict";
const HAIR2 = {
  // Li Yao: thick hair swept back in big masses, thin ends; the fringe falls from under the goggles
  liyao: {
    pal: { out: "#080a19", line: "#0d1029", deep: "#151a38", dark: "#1b2247", base: "#26305c", mid: "#3b4b84", hi: "#5a77ba", spec: "#a3c2ef" },
    cap: [[32.9, -19.5], [35.3, -33.9], [25.7, -47.5], [5.7, -53.9], [-18.3, -53.9], [-39.1, -44.3], [-48.7, -25.9], [-48.7, -4.3], [-42.3, 15.7], [-35.1, 20.5], [-31.9, 10.1], [-30.3, -4.3], [-23.9, -15.5], [-10.3, -20.3], [9.7, -22.7]],
    // p: the way of the lock at rest, w: width at the root, b: which side bulges, h: strength of the highlight, l: how loose, dx/dy: how far it goes with a turn of the head
    locks: {
      back: [
        { p: [[-38.3, -19.5], [-55.9, -5.9], [-64.7, 11.7], [-75.9, 22.9]], w: 23.2, b: 0.55 },
        { p: [[-35.9, -10.7], [-52.7, 10.9], [-57.5, 30.9], [-69.5, 45.3]], w: 23.2, b: 0.55 },
        { p: [[-22.3, 7.7], [-27.1, 30.9], [-24.7, 48.5], [-30.3, 66.9]], w: 18.4, b: 0.35 },
        { p: [[-29.5, -0.3], [-42.3, 20.5], [-43.9, 42.1], [-55.9, 62.1]], w: 24, b: 0.5 }],
      crown: [
        { p: [[-38.3, -42.7], [-55.1, -48.3], [-67.1, -57.1], [-75.9, -69.1]], w: 13.6, b: -0.3, h: 0, l: 1.5 },
        { p: [[-19.9, -28.3], [-45.5, -26.7], [-60.7, -9.9], [-75.9, 1.3]], w: 27.2, b: 0.7, h: 1 },
        { p: [[-7.9, -48.3], [-17.5, -62.7], [-30.3, -72.3], [-48.7, -81.1]], w: 16.8, b: 0.3, h: 0, l: 1.4 },
        { p: [[-11.9, -35.5], [-37.5, -47.5], [-58.3, -37.9], [-78.3, -32.3]], w: 28, b: 0.7, h: 1 },
        { p: [[3.3, -37.1], [-18.3, -60.3], [-43.9, -61.9], [-68.7, -59.5]], w: 28, b: 0.7, h: 1 },
        { p: [[16.9, -47.5], [12.1, -64.3], [1.7, -73.9], [-15.1, -83.5]], w: 14.4, b: 0.3, h: 0, l: 1.5 },
        { p: [[17.7, -36.3], [6.5, -59.5], [-16.7, -68.3], [-39.9, -72.3]], w: 24.8, b: 0.7, h: 1 },
        { p: [[28.9, -30.7], [27.3, -52.3], [10.5, -65.1], [-7.9, -69.9]], w: 19.2, b: 0.7, h: 0.9 },
        { p: [[32.1, -29.1], [40.1, -44.3], [37.7, -57.9], [28.1, -70.7]], w: 12, b: 0.5, h: 0.5, l: 1.3 }],
      low: [{ p: [[-22.3, -19.5], [-43.1, -9.9], [-51.9, 10.9], [-63.1, 28.5]], w: 26.4, b: 0.7, h: 0.8 }],
      side: [
        { p: [[-28.7, -15.5], [-39.1, 2.9], [-38.3, 19.7], [-44.7, 40.5]], w: 16, b: 0.5, h: 0.5 },
        { p: [[-20.7, -18.7], [-30.3, -2.7], [-31.1, 13.3], [-34.3, 33.3]], w: 14.4, b: 0.5, h: 0.7 }],
      bangs: [
        { p: [[-12.7, -25.1], [-24.7, -13.1], [-29.5, 0.5], [-28.7, 16.5]], w: 18.4, b: 0.55, h: 0.6 },
        { p: [[28.1, -25.1], [35.3, -17.9], [40.1, -9.9], [42.5, -1.1]], w: 9.6, b: -0.5, h: 0.3 },
        { p: [[19.3, -25.1], [25.7, -14.7], [30.5, -5.1], [32.1, 7.7]], w: 14.4, b: -0.55, h: 0.6 },
        { p: [[-3.9, -25.1], [-15.9, -13.9], [-20.7, -1.9], [-20.7, 10.9]], w: 17.6, b: 0.55, h: 0.8 },
        { p: [[4.9, -25.1], [-4.7, -13.1], [-8.7, -2.7], [-7.9, 9.3]], w: 16, b: 0.55, h: 0.8 },
        { p: [[12.9, -25.1], [8.9, -11.5], [8.9, 2.1], [12.9, 20.5]], w: 13.6, b: 0.5, h: 0.9 }],
    },
    // how a layer moves: Hz at the root and at the tip, how it settles, how far a link may bend against its neighbour
    feel: { back: [6.0, 1.95, 0.50, 0.175], crown: [7.4, 2.6, 0.50, 0.11], low: [6.6, 2.1, 0.48, 0.14], side: [6.4, 2.0, 0.46, 0.15], bangs: [7.0, 2.4, 0.46, 0.12] },
    loose: { back: 1.25, crown: 0.85, low: 0.95, side: 1.15, bangs: 1.05 },
    turn: { back: [-3.4, -1.6], crown: [0.6, -0.6], low: [-1.4, -0.8], side: [-1.2, 0.8], bangs: [3.6, 2.4] },     // shift of a layer when the head turns (yaw 1) and nods (pitch 1)
  },
};
const HN = 7;
// points of a smooth way at equal distances
function restNodes(pts, n = HN) {
  const m = pts.length - 1, D = [], q = (i) => pts[Math.max(0, Math.min(m, i))];
  for (let s = 0; s < m; s++) for (let k = 0; k < 16; k++) { const t = k / 16, a = q(s - 1), b = q(s), c = q(s + 1), d = q(s + 2), f_ = (i) => 0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t * t * t); D.push([f_(0), f_(1)]); }
  D.push([pts[m][0], pts[m][1]]); const L = [0]; for (let i = 1; i < D.length; i++) L.push(L[i - 1] + Math.hypot(D[i][0] - D[i - 1][0], D[i][1] - D[i - 1][1]));
  const out = []; let j = 0; for (let i = 0; i < n; i++) { const z = L[L.length - 1] * i / (n - 1); while (j < L.length - 2 && L[j + 1] < z) j++; const u = (z - L[j]) / Math.max(1e-6, L[j + 1] - L[j]); out.push([mixn(D[j][0], D[j + 1][0], u), mixn(D[j][1], D[j + 1][1], u)]); } return out;
}
// how a layer moves when the hero does not say it himself: feel = [Hz at the root, Hz at the tip, how it settles, how far a link may bend against its neighbour]; long locks are slower
const FEEL = { back: [6.0, 1.95, 0.50, 0.175], crown: [7.4, 2.6, 0.50, 0.11], low: [6.6, 2.1, 0.48, 0.14], side: [6.4, 2.0, 0.46, 0.15], bangs: [7.0, 2.4, 0.46, 0.12], beard: [6.2, 1.8, 0.52, 0.13], mous: [7.0, 2.2, 0.5, 0.14], tail: [4.6, 1.35, 0.40, 0.24], fall: [5.0, 1.5, 0.46, 0.17] };
const LOOSE = { back: 1.25, crown: 0.85, low: 0.95, side: 1.15, bangs: 1.05, beard: 0.9, mous: 0.9, tail: 1.3, fall: 1.1 };
const TURN = { back: [-3.4, -1.6], crown: [0.6, -0.6], low: [-1.4, -0.8], side: [-1.2, 0.8], bangs: [3.6, 2.4], beard: [3.4, 2.6], mous: [4.2, 3.0], tail: [-3.0, -1.4], fall: [0.6, 0.6] };
function hairOf(name) { const H_ = HAIR2[name]; if (!H_.list) { H_.list = []; for (const k in H_.locks) for (const l of H_.locks[k]) { l.rest = restNodes(l.p); l.k = k; l.loose = (H_.loose?.[k] || LOOSE[k] || 1) * (l.l || 1); l.tv = H_.turn?.[k] || TURN[k] || [0, 0]; l.fe = l.f || H_.feel?.[k] || FEEL[k]; l.jaw = l.jaw ?? (k === "beard" ? 1 : k === "mous" ? 0.4 : 0); H_.list.push(l); } H_.beard = H_.locks.beard ? 1 : 0; H_.pal2 = H_.pal2 || H_.pal; } return H_; }
// ---------- the motion of the locks. xf: the head in the world { X, Y: origin of the figure, d: side it looks to (1 .. -1), hx, hy, r: the head in the figure, yaw, pitch }; one unit = one unit of the figure
const headPt = (f, l, q) => { const k = f.k || 1, x = (q[0] + f.yaw * l.tv[0]) * k, y = (q[1] + f.pitch * l.tv[1] + (f.jaw || 0) * (l.jaw || 0)) * k, c = Math.cos(f.r), s = Math.sin(f.r); return [f.X + f.d * (f.hx + x * c - y * s), f.Y + f.hy + x * s + y * c]; };
const headInv = (f, p) => { const x = (p[0] - f.X) / f.d - f.hx, y = p[1] - f.Y - f.hy, c = Math.cos(f.r), s = Math.sin(f.r), k = f.k || 1; return [(x * c + y * s) / k, (y * c - x * s) / k]; };
class HairSim {
  constructor(name, o = {}) { this.H = hairOf(name); this.o = { air: 2.2, grav: 620, ...o }; this.st = null; }
  reset(f) { this.st = this.H.list.map((l) => { const R = l.rest.map((q) => headPt(f, l, q)); return { p: R.map((a) => [...a]), v: R.map(() => [0, 0]), r: R, b: new Float64Array(HN) }; }); }
  // om: how fast the head turns round (radians a second): the locks fly out and trail
  step(f, wind, t, dt, om = 0) {
    const cx = f.X + f.d * f.hx, sd = f.d < 0 ? -1 : 1; if (this.sd && this.sd !== sd) this.st.forEach((s, k) => { const l = this.H.list[k]; for (let i = 0; i < HN; i++) { s.p[i][0] = 2 * cx - s.p[i][0]; s.v[i][0] *= -1; s.b[i] *= -1; } s.r = l.rest.map((q) => headPt(f, l, q)); }); this.sd = sd; const fly = Math.min(260, 0.42 * om * om), tr = clamp(om * 48, -1400, 1400);
    const o = this.o, gx = Math.sin(f.r) * f.d, gy = 1 - Math.cos(f.r);                      // the drawn shape already hangs; only a tilt adds weight
    this.H.list.forEach((l, k) => {
      const s = this.st[k], R = l.rest.map((q) => headPt(f, l, q)), lo = l.loose, [f0, f1, ze, lm] = l.fe, len = Math.hypot(l.rest[1][0] - l.rest[0][0], l.rest[1][1] - l.rest[0][1]);
      for (let i = 0; i < HN; i++) {
        if (!i) { s.p[0] = R[0]; s.v[0] = [(R[0][0] - s.r[0][0]) / dt, (R[0][1] - s.r[0][1]) / dt]; continue; }
        const u = i / (HN - 1), P0 = s.p[i - 1], p = s.p[i], v = s.v[i], sx = R[i][0] - R[i - 1][0], sy = R[i][1] - R[i - 1][1], tx = mixn(R[i][0], P0[0] + sx, 0.62), ty = mixn(R[i][1], P0[1] + sy, 0.62);
        const fr = mixn(f0, f1, Math.pow(u, 0.7)) / Math.sqrt(lo) * (o.stiff || 1), w = TAU * fr, kk = w * w, c = 2 * ze * w, rx = (R[i][0] - s.r[i][0]) / dt, ry = (R[i][1] - s.r[i][1]) / dt, W_ = wind(t, p[0], p[1]), ad = o.air * u * lo, G_ = o.grav * u * lo;
        v[0] += ((tx - p[0]) * kk - (v[0] - rx) * c - (v[0] - W_[0] - tr) * ad - gx * G_ + (p[0] - cx) * fly * u) * dt; v[1] += ((ty - p[1]) * kk - (v[1] - ry) * c - (v[1] - W_[1]) * ad + gy * G_) * dt; p[0] += v[0] * dt; p[1] += v[1] * dt;
        // a link bends against its neighbour only so much: the end never curls into a hook
        const a0 = Math.atan2(sy, sx), ex = p[0] - P0[0], ey = p[1] - P0[1]; let d = Math.atan2(ey, ex) - a0; d = Math.atan2(Math.sin(d), Math.cos(d)); const pv = i > 1 ? s.b[i - 1] : 0, lim = lm * (1.0 + 0.25 * lo), nd = pv + lim * Math.tanh((d - pv) / lim); let L = Math.hypot(ex, ey) || 1e-6;
        const L0 = Math.hypot(sx, sy) || len, a = a0 + nd, L1 = clamp(L, L0 * 0.94, L0 * 1.08), nx = P0[0] + Math.cos(a) * L1, ny = P0[1] + Math.sin(a) * L1; { const k = 0.25 * Math.min(1, Math.abs(d - nd) / (0.3 * lim)); v[0] += (nx - p[0]) / dt * k; v[1] += (ny - p[1]) / dt * k; } p[0] = nx; p[1] = ny; s.b[i] = nd; if (L1 !== L) { const vp = s.v[i - 1], ca = Math.cos(a), sa = Math.sin(a), vr = (v[0] - vp[0]) * ca + (v[1] - vp[1]) * sa; if (vr * (L - L1) > 0) { v[0] -= vr * ca; v[1] -= vr * sa; } }
        const vm = Math.hypot(v[0], v[1]), vx = 5200; if (vm > vx) { v[0] *= vx / vm; v[1] *= vx / vm; }
      }
      s.r = R;
    });
  }
  // the nodes in a flat array: [lock][node][x, y] of the world
  save() { const a = new Float32Array(this.H.list.length * HN * 2); let i = 0; for (const s of this.st) for (const p of s.p) { a[i++] = p[0]; a[i++] = p[1]; } return a; }
}
// ---------- drawing
const h2prof = (u, b) => Math.pow(1 - u, 0.78) * (1 + 0.30 * b * Math.sin(Math.PI * Math.min(1, u * 1.15)));
function h2dense(n_, m) { const n = n_.length - 1, o = [], q = (i) => n_[Math.max(0, Math.min(n, i))]; for (let k = 0; k <= m; k++) { const x = k / m * n, s = Math.min(n - 1, Math.floor(x)), t = x - s, a = q(s - 1), b = q(s), c = q(s + 1), d = q(s + 2), f_ = (i) => 0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t * t * t); o.push([f_(0), f_(1)]); } return o; }
function ribbon(nodes, w, b = 0, grow = 0, m = 26) {
  const D = h2dense(nodes, m), L = [], R = [], C = []; for (let i = 0; i <= m; i++) { const a = D[Math.max(0, i - 1)], z = D[Math.min(m, i + 1)]; let tx = z[0] - a[0], ty = z[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l; const u = i / m, nx = ty, ny = -tx, q = grow * (1 - Math.pow(u, 6)), hl = w * 0.5 * h2prof(u, b) + q, hr = w * 0.5 * h2prof(u, -b) + q; let [x, y] = D[i]; if (i === m) { x += tx * grow * 1.6; y += ty * grow * 1.6; } L.push([x + nx * hl, y + ny * hl]); R.push([x - nx * hr, y - ny * hr]); C.push([x, y, nx, ny, hl, hr]); } return { L, R, C, m };
}
const ribPath = (A, B) => { const p = new Path2D(); p.moveTo(A[0][0], A[0][1]); for (const q of A) p.lineTo(q[0], q[1]); for (let i = B.length - 1; i >= 0; i--) p.lineTo(B[i][0], B[i][1]); p.closePath(); return p; };
const ribAt = (r, u, v) => { const x = clamp(u) * r.m, j = Math.min(r.m - 1, Math.floor(x)), k = x - j, a = r.C[j], b = r.C[j + 1], c = (q) => mixn(a[q], b[q], k), h = v >= 0 ? c(4) * v : c(5) * v; return [c(0) + c(2) * h, c(1) + c(3) * h]; };
const ribStrip = (r, u0, u1, fa, fb, n = 16) => { const A = [], B = []; for (let i = 0; i <= n; i++) { const t = i / n, u = mixn(u0, u1, t); A.push(ribAt(r, u, fa(t))); B.push(ribAt(r, u, fb(t))); } return ribPath(A, B); };
function ribEdge(P_, col, w, a0) { const n = P_.length - 1; g.save(); g.lineCap = "round"; g.strokeStyle = col; const ga = g.globalAlpha; for (let i = 0; i < n; i++) { const u = i / n, x = clamp((u - a0) / 0.3), al = x * x * (3 - 2 * x); if (al <= 0.02) continue; g.globalAlpha = ga * al; g.lineWidth = Math.max(w * (1 - 0.45 * u), 0.55 / S); g.beginPath(); g.moveTo(P_[i][0], P_[i][1]); g.lineTo(P_[i + 1][0], P_[i + 1][1]); g.stroke(); } g.restore(); }
function lockOutline(l, n, pal, q = 0.9) { g.fillStyle = pal.out; const r = ribbon(n, l.w, l.b, Math.max(q, 0.62 / S)); g.fill(ribPath(r.L, r.R)); }
function lockBody(l, n, pal, tone) {
  const r = ribbon(n, l.w, l.b), P_ = ribPath(r.L, r.R), a = n[0], z = n[HN - 1], far = S < 0.34, gr = g.createLinearGradient(a[0], a[1], z[0], z[1]), c = tone ? [pal.deep, pal.dark, pal.deep] : [pal.dark, pal.base, pal.dark]; gr.addColorStop(0, c[0]); gr.addColorStop(0.35, c[1]); gr.addColorStop(1, c[2]); g.fillStyle = gr; g.fill(P_);
  g.save(); g.clip(P_); const s = (l.b || 0) >= 0 ? 1 : -1;
  g.fillStyle = tone ? pal.line : pal.deep; g.fill(ribStrip(r, 0.12, 1, () => -1.2 * s, (t) => s * (-1 + 0.95 * Math.sin(Math.min(1, t * 1.3) * Math.PI * 0.5))));                 // the hollow side is in shadow
  if (!tone) {
    g.fillStyle = pal.mid; g.fill(ribStrip(r, 0.10, 0.95, (t) => s * (1.02 - 0.05 * t), (t) => s * (1 - 0.62 * Math.sin(Math.PI * Math.pow(t, 0.7)))));                          // the bulging side takes the light
    if (l.h) { const u0 = 0.20, u1 = 0.20 + 0.26 * l.h; g.fillStyle = far ? mixc(pal.hi, pal.mid, 0.35) : pal.hi; for (const [v0, v1, d0, d1] of far ? [[0.88, 0.40, 0, 0]] : [[0.88, 0.52, 0, 0], [0.46, 0.20, 0.03, -0.05], [0.12, -0.06, 0.06, -0.11]]) { const A = ribAt(r, u0 + d0, s * (v0 + v1) / 2), B = ribAt(r, u1 + d1, s * (v0 + v1) / 2), C = ribAt(r, (u0 + u1) / 2, s * v0), D = ribAt(r, (u0 + u1) / 2, s * v1); g.beginPath(); g.moveTo(...A); g.quadraticCurveTo(...C, ...B); g.quadraticCurveTo(...D, ...A); g.fill(); } }
  }
  if (!far) { g.strokeStyle = pal.line; g.lineWidth = Math.max(0.36, 0.45 / S); g.globalAlpha *= 0.55; for (const v of [0.35, -0.3]) { g.beginPath(); for (let i = 0; i <= 12; i++) { const u = mixn(0.35, 0.9, i / 12), p = ribAt(r, u, v * s * (1 - u * 0.4)); i ? g.lineTo(...p) : g.moveTo(...p); } g.stroke(); } }
  g.restore(); ribEdge(r.L, pal.line, 0.62, 0.22); ribEdge(r.R, pal.line, 0.62, 0.22);
}
// the nodes of one frame, in the frame of the head: { back: [[nodes], ...], crown: ... }
function hairNodes(H_, a, f) { const out = {}; H_.list.forEach((l, k) => { const n = []; for (let i = 0; i < HN; i++) { const j = (k * HN + i) * 2; n.push(headInv(f, [a[j], a[j + 1]])); } (out[l.k] = out[l.k] || []).push([l, n]); }); return out; }
const layerOf = (L, pal, tone, q) => { if (!L) return; for (const [l, n] of L) lockOutline(l, n, pal, q); for (const [l, n] of L) lockBody(l, n, pal, tone); };
function hair2back(H_, N) { layerOf(N.tail, H_.pal, H_.tailLit ? 0 : 1); layerOf(N.back, H_.pal, H_.backLit ? 0 : 1); H_.tie?.(H_, N); }
// locks that fall over the chest are drawn over the clothes; a beard moves with the jaw
function hair2fall(H_, N) { layerOf(N.fall, H_.pal, 0); }
function hair2beard(H_, N) { const p = H_.pal2; H_.beardCap?.(H_, N); layerOf(N.beard, p, 0, 0.8); layerOf(N.mous, p, 0, 0.7); }
function hair2front(H_, N, f, strap) {
  if (H_.front) { H_.front(H_, N, f, strap); return; }
  const pal = H_.pal, dx = f.yaw * 0.6, cp = new Path2D(), n = H_.cap.length; { const c = H_.cap.map(([x, y]) => [x + dx * (y < -20 ? 1 : 0), y - f.pitch * 0.5]); let s0; for (let i = 0; i < n; i++) { const a = c[i], b = c[(i + 1) % n], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (!i) { cp.moveTo(...m); s0 = m; } else cp.quadraticCurveTo(a[0], a[1], m[0], m[1]); } cp.quadraticCurveTo(c[0][0], c[0][1], ...s0); cp.closePath(); }
  for (const [l, q] of N.crown || []) lockOutline(l, q, pal); line(cp, pal.out, 1.8, 1, 1.2); g.fillStyle = pal.dark; g.fill(cp); H_.inCap?.(H_, cp, f); for (const [l, q] of N.crown || []) lockBody(l, q, pal, 0);
  H_.knot?.(H_, f, N); strap?.(); layerOf(N.low, pal, 0, 0.75); layerOf(N.side, pal, 0, 0.75); layerOf(N.bangs, pal, 0, 0.75);
}
// the shadow the fringe throws on the face: the same locks, moved down
function hair2shade(N, dx, dy) { for (const k of ["bangs", "side"]) for (const [l, n] of N[k] || []) { const r = ribbon(n.map(([x, y]) => [x + dx, y + dy]), l.w * 1.06, l.b); g.fill(ribPath(r.L, r.R)); } }
