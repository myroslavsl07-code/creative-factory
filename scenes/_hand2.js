// hand.js — a real hand in 3D: bones, joints, the muscle of the thumb, nails, the lines of the palm. It is traced as a solid, then shaded in flat
// tones with an ink line, so it sits next to the drawn figure. Hand space (a right hand): x = to the fingertips, y = to the thumb, z = the back of the
// hand; the wrist is the origin, the hand is 100 long. View space: X right, Y up, Z to the viewer. A left hand is the same solid with y turned over.
"use strict";
const D2R = Math.PI / 180, v3 = { dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], x: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], len: (a) => Math.hypot(a[0], a[1], a[2]), n: (a) => { const q = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / q, a[1] / q, a[2] / q]; }, add: (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], mix: (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k], mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k] };
// where each finger grows from, its three bones, the radii at the four joints
const FNG = [
  { o: [48, 14.6, 1], l: [21.5, 13, 10], r: [5.8, 5.4, 4.8, 3.9] }, { o: [50, 4.6, 2.2], l: [24, 15, 10.5], r: [6.0, 5.6, 5.0, 4.0] },
  { o: [47, -5.4, 1.2], l: [22, 14, 10.5], r: [5.7, 5.3, 4.7, 3.85] }, { o: [42, -14.6, -0.8], l: [17, 10.2, 9.5], r: [5.0, 4.6, 4.1, 3.35] }];
const THB = { o: [11, 9, -4], l: [23, 16.5, 13], r: [7.8, 6.6, 6.0, 4.7] };
// f: [knuckle, middle joint, end joint, spread] of the four fingers in degrees; th: directions of the three bones of the thumb; tn: where its nail looks
const HSH = {
  relax: { f: [[20, 26, 14, 3], [26, 34, 18, 0], [32, 38, 20, -3], [36, 40, 20, -8]], th: [[0.80, 0.42, -0.42], [0.90, 0.06, -0.44], [0.95, -0.08, -0.30]], tn: [0.1, 0.9, 0.35] },
  soft: { f: [[34, 44, 24, 2], [42, 52, 28, 0], [48, 56, 30, -2], [52, 58, 30, -5]], th: [[0.80, 0.36, -0.48], [0.86, -0.10, -0.50], [0.90, -0.24, -0.36]], tn: [0.2, 0.9, 0.2] },
  open: { f: [[2, 8, 5, 10], [0, 7, 5, 1], [3, 9, 5, -9], [6, 12, 6, -21]], th: [[0.60, 0.74, -0.30], [0.66, 0.74, -0.14], [0.80, 0.60, -0.02]], tn: [-0.4, 0.5, 0.75] },
  stop: { f: [[-4, 6, 4, 5], [-6, 5, 4, 0], [-4, 7, 4, -5], [0, 10, 6, -13]], th: [[0.64, 0.70, -0.32], [0.74, 0.66, -0.16], [0.88, 0.48, -0.04]], tn: [-0.4, 0.5, 0.75] },
  flat: { f: [[6, 12, 6, 4], [8, 14, 7, 0], [10, 16, 8, -4], [12, 20, 9, -10]], th: [[0.70, 0.64, -0.32], [0.82, 0.54, -0.18], [0.92, 0.38, -0.05]], tn: [-0.3, 0.6, 0.7] },
  cup: { f: [[20, 26, 16, 6], [18, 26, 16, 0], [20, 28, 17, -6], [24, 32, 18, -14]], th: [[0.60, 0.66, -0.46], [0.70, 0.52, -0.48], [0.82, 0.30, -0.48]], tn: [-0.2, 0.8, 0.5] },
  fist: { f: [[84, 100, 62, -2], [87, 102, 64, 0], [88, 102, 64, 2], [86, 100, 62, 5]], th: [[0.70, 0.42, -0.58], [0.42, -0.34, -0.84], [0.12, -0.98, -0.12]], tn: [0.45, 0.1, -0.88] },
  grip: { f: [[62, 92, 48, 0], [66, 94, 50, 0], [70, 94, 50, 2], [74, 92, 50, 5]], th: [[0.72, 0.42, -0.55], [0.55, -0.18, -0.82], [0.32, -0.86, -0.40]], tn: [0.6, 0.15, -0.78] },
  point: { f: [[2, 6, 3, 1], [80, 98, 60, 0], [86, 100, 62, 2], [85, 98, 60, 5]], th: [[0.72, 0.42, -0.55], [0.55, -0.30, -0.78], [0.36, -0.92, -0.16]], tn: [0.45, 0.2, -0.85] },
  thumb: { f: [[84, 100, 62, -2], [87, 102, 64, 0], [88, 102, 64, 2], [86, 100, 62, 5]], th: [[0.44, 0.84, -0.32], [0.10, 0.99, -0.10], [-0.16, 0.98, 0.04]], tn: [-0.95, -0.2, 0.25] },
  hip: { f: [[30, 34, 16, 3], [34, 38, 18, 0], [38, 40, 18, -3], [42, 42, 18, -8]], th: [[0.42, 0.84, -0.34], [0.30, 0.92, -0.24], [0.42, 0.88, -0.18]], tn: [-0.7, 0.3, 0.6] },
  tuck: { f: [[14, 24, 14, 3], [16, 26, 15, 0], [18, 28, 16, -3], [22, 30, 16, -7]], th: [[0.78, 0.50, -0.38], [0.90, 0.30, -0.32], [0.96, 0.16, -0.22]], tn: [0, 0.9, 0.4] },
  claw: { f: [[-2, 34, 24, 10], [-4, 36, 26, 1], [0, 36, 26, -8], [4, 38, 26, -19]], th: [[0.58, 0.70, -0.42], [0.72, 0.52, -0.46], [0.88, 0.22, -0.42]], tn: [-0.2, 0.8, 0.5] },
  chin: { f: [[34, 46, 22, 0], [66, 84, 44, 0], [76, 92, 50, 2], [80, 92, 50, 5]], th: [[0.68, 0.58, -0.44], [0.86, 0.34, -0.38], [0.96, 0.16, -0.22]], tn: [-0.1, 0.9, 0.4] },
  pinch: { f: [[42, 46, 26, 0], [48, 54, 30, 0], [58, 64, 34, 2], [64, 66, 36, 4]], th: [[0.70, 0.42, -0.58], [0.88, 0.02, -0.48], [0.96, -0.10, -0.26]], tn: [0.1, 0.8, 0.3] },
};
const mixHand = (a, b, k) => ({ f: a.f.map((q, i) => q.map((v, j) => mixn(v, b.f[i][j], k))), th: a.th.map((q, i) => v3.n(v3.mix(q, b.th[i], k))), tn: v3.mix(a.tn, b.tn, k) });
// ---------- the solid
const _P = new Float64Array(64 * 12); let _pn = 0;
function cone(a, b, r1, r2) { const i = _pn++ * 12, x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2], l2 = x * x + y * y + z * z, rr = r1 - r2; _P[i] = a[0]; _P[i + 1] = a[1]; _P[i + 2] = a[2]; _P[i + 3] = x; _P[i + 4] = y; _P[i + 5] = z; _P[i + 6] = l2; _P[i + 7] = 1 / l2; _P[i + 8] = rr; _P[i + 9] = l2 - rr * rr; _P[i + 10] = r1; _P[i + 11] = r2; }
function dcone(i, px_, py, pz) {
  i *= 12; const ax = px_ - _P[i], ay = py - _P[i + 1], az = pz - _P[i + 2], bx = _P[i + 3], by = _P[i + 4], bz = _P[i + 5], l2 = _P[i + 6], il2 = _P[i + 7], rr = _P[i + 8], a2 = _P[i + 9];
  const y = ax * bx + ay * by + az * bz, z = y - l2, qx = ax * l2 - bx * y, qy = ay * l2 - by * y, qz = az * l2 - bz * y, x2 = qx * qx + qy * qy + qz * qz, y2 = y * y * l2, z2 = z * z * l2, k = (rr > 0 ? 1 : -1) * rr * rr * x2;
  if ((z > 0 ? 1 : -1) * a2 * z2 > k) return Math.sqrt(x2 + z2) * il2 - _P[i + 11];
  if ((y > 0 ? 1 : -1) * a2 * y2 < k) return Math.sqrt(x2 + y2) * il2 - _P[i + 10];
  return (Math.sqrt(x2 * a2 * il2) + y * rr) * il2 - _P[i + 10];
}
const smn = (a, b, k) => { const h = k - Math.abs(a - b); return h > 0 ? Math.min(a, b) - h * h / (4 * k) : Math.min(a, b); };
function buildHand(sh, fa, fat, arm) {                                       // sh: shape, fa: from the wrist to the elbow (hand space), fat: thickness
  _pn = 0; const w = fat || 1, H = { J: [], ball: [] };
  const M = [[[9, 5, 0], 6.4, 6.1], [[8, 1.8, 0.4], 6.8, 6.3], [[8, -2, 0], 6.6, 5.9], [[9, -6, -0.8], 6.2, 5.3]];
  for (let i = 0; i < 4; i++) cone(M[i][0], [FNG[i].o[0] - 1, FNG[i].o[1], FNG[i].o[2] - 0.6], M[i][1] * w, M[i][2] * w);       // 0..3: the palm
  cone([12, -8.5, -4.2], [33, -13, -3.8], 6.6 * w, 5.4 * w);                                                                    // 4: the edge under the little finger
  const tj = [THB.o]; for (let i = 0; i < 3; i++) tj.push(v3.add(tj[i], sh.th[i], THB.l[i]));
  cone([13, 7, -4.6], v3.add(tj[0], sh.th[0], 15), 7.4 * w, 7.0 * w);                                                           // 5: the muscle of the thumb
  cone([2, 0, 0], v3.mul(fa, arm || 46), 8.6 * w, (arm ? 10.6 : 9.4) * w);                                                                           // 6: the wrist
  for (let i = 0; i < 3; i++) cone(tj[i], tj[i + 1], THB.r[i] * (i ? 1 : 0.86) * w, THB.r[i + 1] * w);                          // 7..9: the thumb
  H.J.push(tj); H.dir = [sh.th];
  for (let q = 0; q < 4; q++) {                                                                                                // 10..21: the fingers
    const F = FNG[q], [a, b, c, s] = sh.f[q], ex = [Math.cos(s * D2R), Math.sin(s * D2R), 0], an = [a, a + b, a + b + c], j = [F.o], dd = [];
    for (let i = 0; i < 3; i++) { const t = an[i] * D2R, d = [ex[0] * Math.cos(t), ex[1] * Math.cos(t), -Math.sin(t)]; dd.push(d); j.push(v3.add(j[i], d, F.l[i])); cone(j[i], j[i + 1], F.r[i] * w, F.r[i + 1] * w); }
    H.J.push(j); H.dir.push(dd); H["ex" + q] = ex; H["an" + q] = an;
  }
  for (const j of H.J) { const c = v3.mul(v3.add(v3.add(v3.add(j[0], j[1]), j[2]), j[3]), 0.25); H.ball.push([...c, Math.max(...j.map((p) => v3.len(v3.add(p, c, -1)))) + 7 * w]); }
  H.w = w; H.tn = sh.tn; return H;
}
let _id = 0;
function dhand(H, x, y, z) {
  let p = dcone(0, x, y, z); p = smn(p, dcone(1, x, y, z), 5); p = smn(p, dcone(2, x, y, z), 5); p = smn(p, dcone(3, x, y, z), 5); p = smn(p, dcone(4, x, y, z), 5); p = smn(p, dcone(5, x, y, z), 6);
  const ws = dcone(6, x, y * 0.86, z * 1.12) * 0.9; p = smn(p, ws, 7); let best = p, id = 0, m = p;
  for (let q = 0; q < 5; q++) {
    const b = H.ball[q], bx = x - b[0], by = y - b[1], bz = z - b[2], lo = Math.sqrt(bx * bx + by * by + bz * bz) - b[3]; if (lo > best + 3) continue;
    const i = 7 + q * 3; let d = dcone(i, x, y, z); d = smn(d, dcone(i + 1, x, y, z), 1.4); d = smn(d, dcone(i + 2, x, y, z), 1.2);
    if (d < m) { m = d; id = q === 0 ? 5 : q; }
    const u = smn(p, d, q === 0 ? 6 : 3.4); if (u < best) best = u;
  }
  _id = id; return best;
}
// ---------- the picture of a hand. M: [fingers, thumb, back] in view space; s: pixels per unit of the hand; r: ramp of the skin; L: the light in view space
// ink, base, shadow, deep shadow, nail, nail in shadow
const DEAD = { black: ["#03040c", "#20243f", "#12142a", "#090a18", "#5a6796", "#333c62"], grey: ["#23273c", "#8d95b4", "#666e92", "#474d70", "#c4cce2", "#98a0be"], white: ["#5f86b8", "#eef8ff", "#c3e2fb", "#97c6ee", "#ffffff", "#e2f4ff"] };
// how far a point of a finger lies from its tip: 0 the tip, 1 the knuckle (a finger dies from the tip down)
function alongF(H, q, x, y, z) { const J = H.J[q], L = q ? FNG[q - 1].l : THB.l, all = L[0] + L[1] + L[2]; let best = 1e9, a = 0, s = 0; for (let i = 0; i < 3; i++) { const A = J[i], D = H.dir[q][i], u0 = (x - A[0]) * D[0] + (y - A[1]) * D[1] + (z - A[2]) * D[2], u = Math.max(0, Math.min(L[i], u0)), dx = x - A[0] - D[0] * u, dy = y - A[1] - D[1] * u, dz = z - A[2] - D[2] * u, d = dx * dx + dy * dy + dz * dz; if (d < best) { best = d; a = s + (i === 2 ? Math.min(L[i] + 5, Math.max(0, u0)) : u); } s += L[i]; } return 1 - a / all; }
const _spr = new Map(), _box = new Map(); let _sprN = 0;
const PALMLINE = [[[15, 1], [24, 4], [32, 11], [37, 18]], [[17, -6], [28, -5], [37, 1], [43, 9]], [[33, -16], [38, -9], [43, -2], [47, 5]]];
const NEED_SS = (s) => (s > 0.45 ? 2 : 3);
function handSprite(sh, M, fa, s, r, L, o = {}) {
  const key = [o.key || "", o.wrist ?? 26, o.arm || 0, ...M.flat().map((v) => Math.round(v * 26)), ...fa.map((v) => Math.round(v * 14)), Math.round(s * 60), r.b, r.ink, Math.round(L[0] * 5), Math.round(L[1] * 5), o.fat || 1, o.dark ? (Array.isArray(o.dk) ? o.dk[1] : o.dk) + o.dark.map((v) => Math.round(v * 24)).join("_") : "", ...sh.f.flat().map((v) => Math.round(v / 3)), ...sh.th.flat().map((v) => Math.round(v * 12))].join();
  let id_ = key, H = null; const cutTo = (B) => { if (!o.view) return B; const G = 20, V = o.view, c = [Math.max(B[0], Math.floor(V[0] / G) * G), Math.min(B[1], Math.ceil(V[1] / G) * G), Math.max(B[2], Math.floor(V[2] / G) * G), Math.min(B[3], Math.ceil(V[3] / G) * G), B[4], B[5]]; id_ = c.some((v, i) => v !== B[i]) ? key + "|" + c.slice(0, 4).map(Math.round).join() : key; return c; };      // a big hand is drawn only where it is seen, in steps of 20: when it travels, the picture must grow with it
  const known = _box.get(key); if (known) { cutTo(known); const hit = _spr.get(id_); if (hit) return hit; }
  H = buildHand(sh, fa, o.fat, o.arm); const SS = NEED_SS(s), k = s * SS, [ex, ey, ez] = M; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z1 = -1e9, z0 = 1e9;
  const V = (p) => [ex[0] * p[0] + ey[0] * p[1] + ez[0] * p[2], ex[1] * p[0] + ey[1] * p[1] + ez[1] * p[2], ex[2] * p[0] + ey[2] * p[1] + ez[2] * p[2]];
  const box = (p, q) => { const v = V(p); x0 = Math.min(x0, v[0] - q); x1 = Math.max(x1, v[0] + q); y0 = Math.min(y0, v[1] - q); y1 = Math.max(y1, v[1] + q); z0 = Math.min(z0, v[2] - q); z1 = Math.max(z1, v[2] + q); };
  const wst = o.wrist ?? 26; for (const j of H.J) for (const p of j) box(p, 9 * H.w); box([8, 8, 0], 11 * H.w); box([10, -10, 0], 11 * H.w); box(v3.mul(fa, wst), 12 * H.w);
  const pad = 3 / s + 2; x0 -= pad; x1 += pad; y0 -= pad; y1 += pad; { const B = [x0, x1, y0, y1, z0, z1]; _box.set(key, B); [x0, x1, y0, y1] = cutTo(B); } const w = Math.max(1, Math.ceil((x1 - x0) * k)), h = Math.max(1, Math.ceil((y1 - y0) * k)), N = w * h, Z = new Float32Array(N).fill(-1e6), I = new Uint8Array(N), T = new Uint8Array(N), NX = new Float32Array(N), NY = new Float32Array(N), NZ = new Float32Array(N);
  const AL = o.dark ? new Float32Array(N) : null; const RX = [ex[0], ey[0], ez[0]], RY = [ex[1], ey[1], ez[1]], RZ = [ex[2], ey[2], ez[2]], eps = Math.max(0.12, 0.3 / k), lh = [v3.dot(RX, [0, 0, 0]), 0, 0];
  lh[0] = RX[0] * L[0] + RY[0] * L[1] + RZ[0] * L[2]; lh[1] = RX[1] * L[0] + RY[1] * L[1] + RZ[1] * L[2]; lh[2] = RX[2] * L[0] + RY[2] * L[1] + RZ[2] * L[2];
  const B2 = []; for (let i = 0; i < _pn; i++) { const q = i * 12, a = V([_P[q], _P[q + 1], _P[q + 2]]), e = V([_P[q] + _P[q + 3], _P[q + 1] + _P[q + 4], _P[q + 2] + _P[q + 5]]), r_ = Math.max(_P[q + 10], _P[q + 11]) + (i < 7 ? 2.6 : 1.6) + (i === 6 ? 1.6 : 0); B2.push(a[0], a[1], a[2], e[0] - a[0], e[1] - a[1], e[2] - a[2], 1 / Math.max(1e-6, (e[0] - a[0]) ** 2 + (e[1] - a[1]) ** 2), r_ * r_, r_); }
  const bn = B2.length, top = (vx, vy) => { let m = -1e9; for (let i = 0; i < bn; i += 9) { const ax = vx - B2[i], ay = vy - B2[i + 1]; let u = (ax * B2[i + 3] + ay * B2[i + 4]) * B2[i + 6]; const u0 = u < 0 ? 0 : u > 1 ? 1 : u, dx = ax - B2[i + 3] * u0, dy = ay - B2[i + 4] * u0; if (dx * dx + dy * dy < B2[i + 7]) { const zt = B2[i + 2] + Math.max(B2[i + 5] * u0, Math.abs(B2[i + 5]) * (B2[i + 6] > 0.02 ? 1 : u0) * (B2[i + 5] > 0 ? 1 : 0)) + B2[i + 8]; if (zt > m) m = zt; } } return m; };
  const fine = s > 0.42, ths = o.sh ?? 0.10, thd = o.dp ?? -0.42;
  for (let j = 0; j < h; j++) { const vy = y1 - (j + 0.5) / k; let start = z1;
    for (let i = 0; i < w; i++) {
      const vx = x0 + (i + 0.5) / k, ox = RX[0] * vx + RY[0] * vy, oy = RX[1] * vx + RY[1] * vy, oz = RX[2] * vx + RY[2] * vy; let z = Math.min(z1, top(vx, vy)), d = 0, ok = 0; if (z < -1e8) continue;
      for (let q = 0; q < 40 && z > z0; q++) { d = dhand(H, ox + RZ[0] * z, oy + RZ[1] * z, oz + RZ[2] * z); if (d < eps) { ok = 1; break; } z -= d * 0.94; }
      if (!ok) continue; const px_ = ox + RZ[0] * z, py = oy + RZ[1] * z, pz = oz + RZ[2] * z; if (px_ * fa[0] + py * fa[1] + pz * fa[2] > wst) continue; const n = j * w + i, id = _id;
      const e = 0.35, a = dhand(H, px_ + e, py - e, pz - e), b = dhand(H, px_ - e, py - e, pz + e), c = dhand(H, px_ - e, py + e, pz - e), dd = dhand(H, px_ + e, py + e, pz + e);
      let nx = a - b - c + dd, ny = -a - b + c + dd, nz = -a + b - c + dd; const q = Math.hypot(nx, ny, nz) || 1; nx /= q; ny /= q; nz /= q;
      Z[n] = z; I[n] = id + 1; NX[n] = nx; NY[n] = ny; NZ[n] = nz; if (AL && id) AL[n] = alongF(H, id === 5 ? 0 : id, px_, py, pz);
      const li = nx * lh[0] + ny * lh[1] + nz * lh[2], ao = dhand(H, px_ + nx * 6, py + ny * 6, pz + nz * 6) / 6; let t = li < thd || ao < 0.30 ? 3 : li < ths || ao < 0.52 ? 2 : 1;
      if (fine) {
        if (id === 0 || (id === 5 && px_ < 30)) { if (s > 1.2 && nz > 0.35 && t < 3) for (let m = 1; m < 4; m++) { const F = FNG[m].o, u = clamp((F[0] - 4 - px_) / 20), dy = py - F[1] * (1 - u * 0.30); if (px_ > F[0] - 24 && px_ < F[0] - 4 && Math.abs(dy) < 0.55 * (1 - u * 0.6)) t = t === 1 ? 2 : 3; }
          if (nz < -0.25 && t < 3) for (const P_ of PALMLINE) for (let m = 0; m < P_.length - 1; m++) { const A = P_[m], B = P_[m + 1], bx = B[0] - A[0], by = B[1] - A[1], u = clamp(((px_ - A[0]) * bx + (py - A[1]) * by) / (bx * bx + by * by)), dx = px_ - A[0] - bx * u, dy = py - A[1] - by * u; if (dx * dx + dy * dy < 0.42) t = 3; } }
        else {
          const J = H.J[id === 5 ? 0 : id], D = H.dir[id === 5 ? 0 : id]; let bk; const e3 = D[2]; if (id === 5) { const d0 = v3.dot(H.tn, e3); bk = v3.n(v3.add(H.tn, e3, -d0)); } else { const an = H["an" + (id - 1)][2] * D2R, xx = H["ex" + (id - 1)]; bk = [xx[0] * Math.sin(an), xx[1] * Math.sin(an), Math.cos(an)]; }
          const qx = px_ - J[2][0], qy = py - J[2][1], qz = pz - J[2][2], u = (qx * e3[0] + qy * e3[1] + qz * e3[2]) / (id === 5 ? THB.l[2] : FNG[id - 1].l[2]), v = qx * bk[0] + qy * bk[1] + qz * bk[2], sd = v3.x(e3, bk), ww = qx * sd[0] + qy * sd[1] + qz * sd[2], rr = (id === 5 ? THB.r[2] : FNG[id - 1].r[2]) * H.w;
          if (o.nails !== 0 && u > 0.30 && u < 1.24 && v > rr * 0.30) { const a_ = Math.abs(ww) / (rr * 0.70), b_ = u < 0.52 ? (0.52 - u) / 0.20 : 0, dn = a_ * a_ * a_ * a_ + b_ * b_; if (dn < 1) t = t === 1 ? 4 : t === 2 ? 5 : 3; else if (dn < 1.75 && t < 3 && s > 0.8) t = 3; }
          for (let m = 1; m < 3; m++) { const Q = J[m], e1 = D[m], u1 = (px_ - Q[0]) * e1[0] + (py - Q[1]) * e1[1] + (pz - Q[2]) * e1[2]; if (Math.abs(u1) < 0.55 && t < 3 && s > 0.55) { const e0 = D[m - 1], cx = v3.x(e0, e1); const bend = v3.len(cx); const nb = nx * (e1[0] - e0[0]) + ny * (e1[1] - e0[1]) + nz * (e1[2] - e0[2]); if (id !== 5 && nz * (id === 5 ? 0 : 1) < 0 && bend < 0.6 && nb > -0.2) t = t === 1 ? 2 : 3; } }
        }
      }
      T[n] = t;
    } }
  // ---------- ink: the outer line, where one finger passes over another, where they touch
  const C = document.createElement("canvas"); C.width = w; C.height = h; const c = C.getContext("2d"), im = c.createImageData(w, h), d = im.data, K_ = new Uint8Array(N), lw_ = (o.lw ?? 1.6) * SS * (o.lu ?? S), R0 = Math.max(0.5 * SS, lw_ / 2), R1 = Math.max(0.42 * SS, lw_ * 0.38);
  const stamp = (i, j, R, v) => { const q = Math.ceil(R), R2 = R * R; for (let b = -q; b <= q; b++) for (let a = -q; a <= q; a++) if (a * a + b * b <= R2) { const X = i + a, Y = j + b; if (X >= 0 && Y >= 0 && X < w && Y < h && K_[Y * w + X] < v) K_[Y * w + X] = v; } };
  const jump = 3.2;
  for (let j = 0; j < h - 1; j++) for (let i = 0; i < w - 1; i++) { const n = j * w + i; for (const m of [n + 1, n + w]) { const a = I[n], b = I[m]; if (!a && !b) continue; const mi = m % w, mj = (m - mi) / w;
    if (!a !== !b) { const P_ = a ? [i, j, n] : [mi, mj, m], hx = (NX[P_[2]]) ; stamp(P_[0], P_[1], R0, 3); }
    else { const dz = Z[n] - Z[m], g1 = Math.abs(dz) * 1; const back = (a === 1 || b === 1) && NZ[n] > 0.1; if (g1 > ((a === 1 && b === 1) || back ? 7 : jump)) stamp(dz > 0 ? mi : i, dz > 0 ? mj : j, R1, 3); else if (a !== b) { const dt = NX[n] * NX[m] + NY[n] * NY[m] + NZ[n] * NZ[m]; if (a > 1 && b > 1 ? dt < 0.80 : dt < 0.45 && !back) stamp(i, j, R1 * 0.86, a > 1 && b > 1 ? 3 : 2); } } } }
  const hexc = (q) => h2r(q), col = [null, hexc(r.b), hexc(r.s), hexc(r.d), hexc(o.nail || mixc(r.b, "#fff4f2", 0.5)), hexc(mixc(r.s, "#fff4f2", 0.28))], ink = hexc(r.ink), ik2 = hexc(mixc(r.ink, r.d, 0.45));
  const DK = o.dark && (Array.isArray(o.dk) ? o.dk : DEAD[o.dk || "black"] || DEAD.black).map(hexc), DI = [5, 1, 2, 3, 4, 0];                    // a dead finger: the same tones in another colour, blended in as it dies
  for (let n = 0, q = 0; n < N; n++, q += 4) { const v = K_[n]; let t = v === 3 ? ink : v === 2 ? ik2 : col[T[n]]; if (!t) continue; if (DK) { const fi = DI[(I[n] || 1) - 1], k = o.dark[fi] || 0; if (k > 0 && T[n]) { const u = v === 3 || v === 2 ? DK[0] : DK[T[n]], m = fi !== 5 && AL[n] > 0.985 ? clamp(o.dark[5] || 0) : k >= 1 ? 1 : fi === 5 ? k : clamp((k * 1.22 - AL[n]) / 0.14); if (m > 0) t = m >= 1 ? u : [0, 1, 2].map((i) => t[i] + (u[i] - t[i]) * m); } } d[q] = t[0]; d[q + 1] = t[1]; d[q + 2] = t[2]; d[q + 3] = 255; }
  c.putImageData(im, 0, 0); const out = { c: C, x: x0, y: -y1, w: w / k, h: h / k }; if (_sprN++ > 700) { _spr.clear(); _sprN = 0; } _spr.set(id_, out); return out;
}
// frame of a hand from where the fingers point and where the palm looks (screen axes: x right, y DOWN, z to the viewer). right: the character's right hand
function handFrame(d, n, right) { const X = v3.n([d[0], -d[1], d[2]]); let b = [-n[0], n[1], -n[2]]; const k = v3.dot(b, X); b = v3.n(v3.add(b, X, -k)); const y = v3.x(b, X); return [X, right ? y : v3.mul(y, -1), b]; }
// draw a hand at the wrist (x, y): size = length in units; fa3 = from the wrist to the elbow, screen axes
function drawHand(x, y, size, sh, d, n, right, fa3, r, o = {}) {
  const M = handFrame(d, n, right), f = v3.n([fa3[0], -fa3[1], fa3[2]]), fa = [v3.dot(f, M[0]), v3.dot(f, M[1]), v3.dot(f, M[2])], u = size / 100, L = v3.n([LX * FLIP, -LY, o.lz ?? 0.55]);
  const q = handSprite(sh, M, fa, u * (o.res ?? S), r, L, { ...o, lu: (o.res ?? S) }); g.save(); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(q.c, x + q.x * u, y + q.y * u, q.w * u, q.h * u); g.restore(); return M;
}
