// arm.js — arms as arms: the shoulder, the elbow and the wrist are points in 3D, the elbow goes where a human elbow goes, a forearm that comes to the
// viewer gets shorter. The sleeve grows out of the jacket (no line across the shoulder), the hand is the solid one of hand.js.
// Axes: x right (where the figure faces), y DOWN, z to the viewer. The near arm (screen left) is the character's right arm, the far one is the left.
"use strict";
let TORSO = [];                                                          // the silhouette of the clothes on the body: set by TOP.*, read by the joins
const HAND_LEN = 69;
const rotPath = (p, a) => { if (!a) return p; const q = new Path2D(), c = Math.cos(a), s = Math.sin(a); q.addPath(p, new DOMMatrix([c, s, -s, c, 0, 0])); return q; };
const holeP = (p) => { const q = new Path2D(); q.rect(-9999, -9999, 19998, 19998); q.addPath(p); return q; };
const circP = (x, y, r) => { const p = new Path2D(); p.arc(x, y, r, 0, TAU); return p; };
// ---------- poses. a: what the wrist is measured from (s = its shoulder, hip, head, chest, armN / armF = the other upper arm), p: the way from there,
// e: where the elbow looks, t: shape of the hand, d: where the fingers point, m: where the palm looks (or u: where the thumb looks), z: "back" / "front"
const REST = { n: { p: [-9, 218, 4], e: [-1, 0.15, -0.5], t: "relax", d: [0.12, 1, 0.06], m: [0.72, 0, -0.69] }, f: { p: [11, 216, 6], e: [0.5, 0.1, -1], t: "relax", d: [0.10, 1, 0.10], m: [-0.72, 0, 0.69] } };
const FISTS = { n: { p: [-12, 204, 14], e: [-1, 0.15, -0.5], t: "fist", d: [0.16, 1, 0.10], m: [0.72, 0, -0.69] }, f: { p: [18, 200, 18], e: [0.6, 0.1, -1], t: "fist", d: [0.14, 1, 0.14], m: [-0.72, 0, 0.69] } };
const HIPS = { n: { a: "hip", p: [-10, -16, 8], e: [-1, 0.05, -0.1], t: "hip", d: [0.84, 0.46, 0.28], m: [0.26, -0.40, -0.88] }, f: { a: "hip", p: [8, -18, 2], e: [1, 0.05, -0.1], t: "hip", d: [-0.40, 0.62, 0.66], m: [-0.70, -0.3, 0.2] } };
const POSE = {
  stand: { n: REST.n, f: REST.f, legs: [[-32, 338], [30, 330]] },
  ready: { n: { p: [46, 116, 80], e: [-1, 0.6, -0.2], t: "fist", d: [0.66, -0.56, 0.50], m: [0.55, 0.42, -0.72] }, f: { p: [66, 62, 66], e: [0.5, 1, -0.4], t: "fist", d: [0.60, -0.76, 0.26], m: [-0.76, -0.36, 0.54], z: "front" }, legs: [[-62, 334], [58, 326]], drop: 14, lean: 0.06 },
  akimbo: { n: HIPS.n, f: HIPS.f, legs: [[-40, 338], [38, 330]] },
  crossed: { n: { a: "armF", p: [-30, 2, 4], e: [-0.5, 1, 0.75], t: "tuck", d: [0.70, -0.24, -0.67], m: [-0.62, -0.1, -0.78] }, f: { a: "armN", p: [50, -2, 12], e: [0.62, 1, -0.2], t: "tuck", d: [-0.86, -0.34, 0.38], m: [-0.30, 0.20, -0.93], z: "front" }, ord: ["nU", "fF", "fH", "nH", "nF", "fU"], legs: [[-32, 338], [32, 330]] },
  hold: { n: { p: [90, 78, 86], e: [-0.5, 1, -0.1], t: "cup", d: [0.92, -0.14, 0.36], m: [-0.05, -0.90, 0.43] }, f: REST.f, legs: [[-32, 338], [32, 330]] },
  offer: { n: { p: [116, 64, 74], e: [-0.2, 1, -0.2], t: "cup", d: [0.95, -0.10, 0.28], m: [0, -0.90, 0.43] }, f: REST.f, legs: [[-40, 338], [38, 330]], lean: 0.05 },
  take: { n: { p: [62, 112, 84], e: [-0.8, 1, 0], t: "soft", d: [0.62, -0.62, 0.48], m: [0.5, 0.3, -0.8] }, f: { p: [78, 74, 66], e: [0.4, 1, -0.3], t: "cup", d: [0.94, -0.06, 0.34], m: [0, -0.90, 0.43], z: "front" }, legs: [[-32, 338], [32, 330]] },
  receive: { n: { p: [114, 100, 88], e: [-0.6, 1, 0], t: "cup", d: [0.93, -0.10, 0.36], m: [0, -0.90, 0.43] }, f: HIPS.f, legs: [[-32, 338], [32, 330]] },
  point: { n: { p: [184, 4, 62], e: [0, 1, -0.2], t: "point", d: [0.98, -0.05, 0.16], m: [0.05, 0.62, -0.78] }, f: HIPS.f, legs: [[-52, 336], [50, 328]], lean: 0.08 },
  jab: { n: { p: [122, 20, 88], e: [-0.3, 1, 0], t: "point", d: [0.97, -0.10, 0.20], m: [0.05, 0.55, -0.83] }, f: HIPS.f, legs: [[-52, 336], [50, 328]], lean: 0.06 },
  pointup: { n: HIPS.n, f: { p: [72, -146, 26], e: [1, 0.5, -0.1], t: "point", d: [0.40, -0.91, 0.08], m: [-0.40, -0.12, 0.91], z: "front" }, legs: [[-40, 338], [36, 330]], lean: -0.03 },
  fist: { n: { p: [70, 34, 90], e: [-0.7, 1, 0.1], t: "fist", d: [0.20, -0.95, 0.24], m: [-0.78, -0.08, 0.62] }, f: FISTS.f, legs: [[-40, 338], [38, 330]] },
  shrug: { n: { p: [-38, 72, 74], e: [0.2, 1, -0.3], t: "flat", d: [-0.82, -0.12, 0.56], m: [0.04, -0.92, 0.39], fx: 0.2 }, f: { p: [66, 68, 50], e: [-0.1, 1, -0.5], t: "flat", d: [0.84, -0.12, 0.52], m: [-0.04, -0.92, 0.39], z: "front", fx: 0.2 }, legs: [[-32, 338], [32, 330]] },
  thumb: { n: HIPS.n, f: { p: [70, 46, 62], e: [0.4, 1, -0.3], t: "thumb", d: [0.92, -0.08, 0.36], u: [0.04, -1, 0], z: "front" }, legs: [[-40, 338], [38, 330]] },
  watch: { n: { p: [66, 28, 90], e: [-0.7, 0.8, 0.2], t: "soft", d: [0.88, -0.34, 0.32], m: [0.1, 0.55, -0.83] }, f: REST.f, legs: [[-32, 338], [32, 330]] },
  brow: { n: { a: "head", p: [-40, 20, 52], e: [-0.9, 0.9, 0.2], t: "tuck", d: [0.46, -0.88, 0.05], m: [0.30, 0.1, -0.95] }, f: REST.f, legs: [[-32, 338], [32, 330]] },
  chin: { n: { a: "head", p: [6, 104, 62], e: [-0.4, 1, 0.1], t: "chin", d: [0.20, -0.97, 0.10], m: [0.30, -0.1, -0.95] }, f: { a: "chest", p: [-24, 34, 22], e: [0.6, 1, 0], t: "tuck", d: [-0.96, -0.1, 0.2], m: [0.1, 0.2, -0.97], z: "front" }, legs: [[-32, 338], [32, 330]] },
  nape: { n: { a: "head", p: [-26, 46, -26], e: [-1, -0.25, 0.3], t: "relax", d: [0.55, -0.80, -0.1], m: [0.3, 0.2, 0.9], z: "back" }, f: REST.f, legs: [[-32, 338], [32, 330]] },
  staff: { n: REST.n, f: { p: [62, 74, 44], e: [0.3, 1, -0.5], t: "grip", d: [0.86, -0.06, 0.50], u: [0, -1, 0], z: "front" }, legs: [[-40, 338], [40, 330]] },
  sword: { n: { p: [98, 96, 80], e: [-0.6, 0.8, -0.2], t: "grip", d: [0.84, 0.44, 0.30], u: [0.45, -0.89, 0] }, f: FISTS.f, legs: [[-60, 334], [58, 326]], drop: 12, lean: 0.06 },
  raise: { n: { p: [12, -206, 24], e: [-1, 0.1, 0.2], t: "grip", d: [0.25, -0.95, 0.15], m: [0.70, 0.1, 0.70] }, f: { p: [80, 62, 54], e: [0.5, 1, -0.3], t: "open", d: [0.88, -0.24, 0.40], m: [0, 0.92, 0.38], z: "front" }, legs: [[-56, 336], [54, 328]], drop: 8 },
  curse: { n: { p: [-20, -182, 36], e: [-1, 0.35, 0.1], t: "fist", d: [0.10, -0.99, 0.05], m: [0.74, 0, 0.67] }, f: { p: [78, 84, 66], e: [0.6, 1, -0.3], t: "fist", d: [0.72, -0.60, 0.34], m: [-0.62, -0.5, 0.6], z: "front" }, legs: [[-56, 336], [54, 328]], lean: -0.04 },
  call: { n: { p: [30, -210, 20], e: [-1, 0.05, 0.2], t: "claw", d: [0.12, -0.98, 0.16], m: [0.62, 0.1, 0.78] }, f: FISTS.f, legs: [[-56, 336], [54, 328]], drop: 8 },
  hero: { n: { p: [24, -206, 24], e: [-1, 0.05, 0.2], t: "grip", d: [0.60, -0.42, 0.68], u: [0.14, -0.99, 0] }, f: FISTS.f, legs: [[-56, 336], [54, 328]], drop: 8 },
  surf: { n: { p: [-116, 36, 72], e: [-0.3, 0.4, -1], t: "open", d: [-0.93, -0.18, 0.32], m: [-0.12, 0.93, 0.34] }, f: { p: [124, 10, 34], e: [0.2, 1, -0.3], t: "open", d: [0.95, -0.22, 0.22], m: [0.12, 0.93, 0.34], z: "front" }, legs: [[-76, 268], [84, 262]], drop: 60, lean: 0.12, side: 1 },
  crouch: { n: { p: [104, 176, 70], e: [-0.4, 0.4, -0.6], t: "cup", d: [0.86, 0.42, 0.28], m: [0.34, -0.82, 0.46] }, f: { p: [70, 180, 40], e: [0.8, 0.4, -0.5], t: "relax", d: [0.50, 0.85, 0.2], m: [-0.6, 0.2, 0.75] }, legs: [[-40, 206], [62, 200]], drop: 132, lean: 0.34 },
  leap: { n: { p: [-96, 92, 26], e: [-0.5, 0.2, -0.9], t: "fist", d: [-0.62, 0.74, 0.2], m: [0.55, 0.42, -0.72] }, f: { p: [116, -26, 66], e: [0.3, 1, -0.3], t: "fist", d: [0.84, -0.52, 0.12], m: [-0.42, -0.62, 0.66], z: "front" }, legs: [[-150, 196], [96, 190]], lean: 0.2 },
  hands: { n: { p: [122, 80, 90], e: [-0.4, 1, 0], t: "claw", d: [0.86, -0.42, 0.28], m: [0.3, 0.3, -0.9] }, f: { p: [84, 66, 60], e: [0.4, 1, -0.3], t: "claw", d: [0.80, -0.56, 0.2], m: [-0.3, -0.1, 0.95], z: "front" }, legs: [[-40, 338], [38, 330]] },
  rub: { n: { a: "chest", p: [-2, 26, 52], e: [-0.8, 1, 0.1], t: "tuck", d: [0.76, -0.60, 0.24], m: [0.40, 0.1, -0.91], wob: [6, -5, 9] }, f: { a: "chest", p: [44, 30, 30], e: [0.7, 1, -0.1], t: "tuck", d: [-0.30, -0.93, 0.2], m: [-0.40, 0.1, 0.91], z: "front", wob: [-4, 5, 9] }, legs: [[-32, 338], [32, 330]], lean: 0.06 },
  fear: { n: { a: "head", p: [-24, 118, 84], e: [-0.6, 1, 0.1], t: "stop", d: [0.10, -0.99, 0.05], m: [0.60, 0.05, 0.80] }, f: { a: "head", p: [62, 112, 44], e: [0.6, 1, -0.2], t: "stop", d: [0.24, -0.97, 0.05], m: [0.48, 0.05, 0.87], z: "front" }, legs: [[-58, 334], [30, 330]], lean: -0.14 },
  nose: { n: { a: "head", p: [2, 66, 72], e: [-0.6, 1, 0.1], t: "cup", d: [0.52, -0.84, 0.16], m: [0.52, 0.10, -0.85] }, f: { a: "head", p: [58, 74, 54], e: [0.6, 1, -0.1], t: "cup", d: [-0.30, -0.94, 0.16], m: [-0.62, 0.05, -0.78], z: "front" }, legs: [[-58, 334], [30, 330]], lean: -0.10 },
  pant: { n: { a: "hip", p: [4, 70, 60], e: [-1, -0.25, 0.1], t: "tuck", d: [0.42, 0.88, 0.22], m: [0.10, 0.2, -0.97] }, f: { a: "hip", p: [46, 66, 34], e: [0.9, -0.3, -0.2], t: "tuck", d: [0.30, 0.92, 0.2], m: [-0.1, 0.2, 0.97], z: "front" }, legs: [[-52, 306], [46, 300]], drop: 36, lean: 0.36 },
  tug: { n: { p: [112, 82, 78], e: [-0.5, 1, 0], t: "grip", d: [0.90, -0.14, 0.40], u: [0, -1, 0] }, f: { p: [128, 60, 46], e: [0.4, 1, -0.3], t: "grip", d: [0.92, -0.10, 0.36], u: [0, -1, 0], z: "front" }, legs: [[-34, 330], [96, 318]], drop: 14, lean: -0.20 },
  dig: { n: { p: [112, 176, 74], e: [-0.4, 0.4, -0.6], t: "claw", d: [0.72, 0.62, 0.28], m: [0.1, 0.7, -0.7], wob: [20, 17, 11] }, f: { p: [92, 184, 44], e: [0.8, 0.4, -0.5], t: "claw", d: [0.72, 0.64, 0.2], m: [-0.1, 0.7, 0.7], z: "front", wob: [-20, -17, 11] }, legs: [[-40, 206], [62, 200]], drop: 132, lean: 0.42 },
};
for (const k in POSE) for (const [s, right] of [["n", true], ["f", false]]) { const q = POSE[k][s]; if (q.u && !q.m) { const X = v3.n([q.d[0], -q.d[1], q.d[2]]), t = [q.u[0], -q.u[1], q.u[2]]; let b = v3.n(v3.x(X, t)); if (!right) b = v3.mul(b, -1); q.m = [-b[0], b[1], -b[2]]; } }
// ---------- the joints
function ik3(S0, W0, a, b, P) {
  let v = v3.add(W0, S0, -1), d = v3.len(v), W = W0; const m = (a + b) * 0.996; if (d > m) { W = v3.add(S0, v, m / d); v = v3.add(W, S0, -1); d = m; } if (d < Math.abs(a - b) + 4) d = Math.abs(a - b) + 4;
  const u = v3.n(v), c = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1), s = Math.sqrt(1 - c * c); let q = v3.add(P, u, -v3.dot(P, u)); if (v3.len(q) < 0.05) q = v3.x(u, [0, 0, 1]); q = v3.n(q);
  return { E: v3.add(v3.add(S0, u, a * c), q, a * s), W };
}
const DZ = (B) => B.dz ?? (B.shF - B.shN) * 0.36;
function anchorOf(k, B, near, S0, br) {
  const [hx, hy] = B.head, zs = (B.shF - B.shN) * 0.38; switch (k) {
    case "hip": return near ? [B.hiN, -8, DZ(B) * 0.9] : [B.hiF, -8, -DZ(B) * 0.4]; case "head": return [hx, hy - br * 1.15, 0]; case "chest": return [(B.shN + B.shF) / 2 + 6, B.shY + 64 - br, DZ(B)];
    case "armN": return [B.shN + 2, B.shY + 82 - br, zs + 14]; case "armF": return [B.shF + 4, B.shY + 82 - br, -zs + 20]; default: return S0; }
}
// both arms of a figure: shoulder S, elbow E, wrist W, the frame of the hand, its shape
function armsOf(c, q, o, br, lean) {
  const B = c.B, t = o.t || 0, zs = (B.shF - B.shN) * 0.38, ks = (B.up + B.fo) / 226, Rt = (p) => [p[0] * Math.cos(lean) - p[1] * Math.sin(lean), p[0] * Math.sin(lean) + p[1] * Math.cos(lean), p[2]], out = {};
  for (const near of [true, false]) {
    const s = near ? "n" : "f", S0 = near ? [B.shN + 9 + (B.sx || 0), B.shY + 17 - br, zs] : [B.shF - 7 - (B.sx || 0), B.shY + 15 - br, -zs];
    if (q.cyc) { const A = q.A(near ? q.p : q.p + 0.5, S0, near); out[s] = { S: Rt(S0), E: Rt(A.E), W: Rt(A.W), d: Rt(A.d), m: near ? [0.4, 0.05, -0.92] : [-0.4, 0.05, 0.92], sh: HSH[o.pose === "run" ? "fist" : "relax"], t: o.pose === "run" ? "fist" : "relax", z: near ? "front" : "back" }; continue; }
    const a = q.a[s], b = q.b[s], k = q.k, at_ = (x) => { const A = anchorOf(x.a, B, near, S0, br), g_ = x.a ? 1 : ks, w = x.wob ? Math.sin(t * x.wob[2]) : 0; return [A[0] + x.p[0] * g_ * (B.waF > 80 ? x.fx ?? 1 : 1) + (x.wob ? x.wob[0] * w : 0), A[1] + x.p[1] * g_ + (x.wob ? x.wob[1] * w : 0), A[2] + x.p[2] * g_]; };
    const Wt = v3.mix(at_(a), at_(b), k), up_ = clamp((S0[1] - Wt[1]) / 190); S0[1] -= up_ * 15; S0[0] += (near ? 1 : -1) * up_ * 7; Wt[1] += Math.sin(t * 1.9 + (c.seed || 0) + (near ? 0 : 1)) * 0.9;
    const J = ik3(S0, Wt, B.up, B.fo, v3.mix(a.e, b.e, k)); let d = v3.mix(v3.n(a.d), v3.n(b.d), k), m = v3.mix(v3.n(a.m), v3.n(b.m), k); if (v3.len(d) < 0.25) d = k > 0.5 ? b.d : a.d; if (v3.len(m) < 0.25) m = k > 0.5 ? b.m : a.m;
    const h = k > 0.5 ? b : a; out[s] = { S: Rt(S0), E: Rt(J.E), W: Rt(J.W), d: Rt(d), m: Rt(m), sh: a.t === b.t ? HSH[a.t] : mixHand(HSH[a.t], HSH[b.t], smooth(clamp(k * 1.25))), t: h.t, z: h.z || (near ? "front" : "back") };
  }
  out.ord = q.cyc ? null : (q.k > 0.5 ? q.b : q.a).ord; return out;
}
// ---------- one part of an arm as a closed outline. prof: [[u, half width to the left of the way, half width to the right], ...]
function limb(a, b, prof, o = {}) {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), d = L > 1.5 ? [dx / L, dy / L] : (o.d || [0, 1]), n = [d[1], -d[0]], A = [], Z = [], at_ = (u, v) => [a[0] + dx * u + n[0] * v, a[1] + dy * u + n[1] * v];
  for (const [u, l, r] of prof) { A.push(at_(u, l)); Z.unshift(at_(u, -r)); }
  const bu = (v) => { if (!o.bulge) return 1; const q = Math.hypot(v[0], v[1]) || 1, k = Math.max(0, (v[0] * o.bulge[0] + v[1] * o.bulge[1]) / q); return 1 + o.bulge[2] * k * k; };
  const cap = (c, l, r, s, k) => [[l * 0.72, 0.70], [0, 1], [-r * 0.72, 0.70]].map(([v, w]) => { const m = (l + r) / 2 * k, q = [n[0] * v + d[0] * s * w * m, n[1] * v + d[1] * s * w * m], z = bu(q); return [c[0] + q[0] * z, c[1] + q[1] * z]; });
  const p0 = prof[0], p1 = prof[prof.length - 1], out = [...A];
  if (o.flat1 != null) { A[A.length - 1][2] = 1; Z[0][2] = 1; if (o.flat1) out.push([b[0] + d[0] * o.flat1, b[1] + d[1] * o.flat1]); } else out.push(...cap(b, p1[1], p1[2], 1, o.cap1 ?? 0.95));
  out.push(...Z); if (o.flat0 != null) { A[0][2] = 1; Z[Z.length - 1][2] = 1; if (o.flat0) out.push([a[0] - d[0] * o.flat0, a[1] - d[1] * o.flat0]); } else out.push(...cap(a, p0[1], p0[2], -1, o.cap0 ?? 0.95).reverse());
  return { p: spl(out), d, n, L, at: at_, ang: Math.atan2(d[1], d[0]) };
}
// ink of a part that grows out of another one: no line where it does, only a thin seam
function inkJoin(p, ink, w, J) {
  if (!J) { line(p, ink, w); return; }
  if (J.seam) { g.save(); g.clip(circP(J.x, J.y, J.R)); line(p, J.seam, J.sw ?? 2.2, 0.9, 1.1); g.restore(); }
  g.save(); g.clip(holeP(circP(J.x, J.y, J.R)), "evenodd"); line(p, ink, w); g.restore();
  g.save(); for (const b of J.base) g.clip(holeP(b), "evenodd"); line(p, ink, w); g.restore();
  if (J.over) { g.save(); const u = new Path2D(); for (const b of J.over) u.addPath(b); g.clip(u); line(p, ink, w); g.restore(); }
}
const strip = (F, u0, u1, h, bulge) => { const a = F.at(u0, h), b = F.at(u0, -h), c = F.at(u1, -h), d = F.at(u1, h), p = new Path2D(), k = [F.d[0] * bulge, F.d[1] * bulge]; p.moveTo(a[0], a[1]); p.quadraticCurveTo((a[0] + b[0]) / 2 + k[0], (a[1] + b[1]) / 2 + k[1], b[0], b[1]); p.lineTo(c[0], c[1]); p.quadraticCurveTo((c[0] + d[0]) / 2 + k[0], (c[1] + d[1]) / 2 + k[1], d[0], d[1]); p.closePath(); return p; };
const across = (F, u, h, bulge) => { const a = F.at(u, h), b = F.at(u, -h); return seg(a[0], a[1], b[0], b[1], F.d[0] * bulge, F.d[1] * bulge); };
const far_ = (r) => ({ ...r, b: mixc(r.b, r.s, 0.42), l: r.b });
// everything about the look of one arm, worked out once per frame
function armShape(c, B, A, near) {
  const T = c.top, bare = T.sleeves === "none" || T.sleeves === "short", aw = B.aw, m = c.muscle || 0, fat = B.waF > 80 ? 1 : 0, lo = 1 + ((T.loose ?? 1.14) - 1) * 0.45, S0 = A.S, E = A.E, W = A.W;
  const dU = v3.n([E[0] - S0[0], E[1] - S0[1], 0]), dF = v3.n([W[0] - E[0], W[1] - E[1], 0]), cr = dU[0] * dF[1] - dU[1] * dF[0], dt = dU[0] * dF[0] + dU[1] * dF[1], bend = clamp((1 - dt) / 1.3), oL = cr > 0;   // oL: the point of the elbow is on the left of the way
  let bi = [dU[0] - dF[0], dU[1] - dF[1]]; const bl = Math.hypot(bi[0], bi[1]); bi = bl > 0.12 ? [bi[0] / bl, bi[1] / bl] : [0, 0];
  const LR = (out, inn) => (oL ? [out, inn] : [inn, out]), z = { bare, m, fat, bend, oL, si: oL ? -1 : 1, bi, S: S0, E, W, near, A };
  const lF = v3.len(v3.add(W, E, -1)); z.f = (W[2] - E[2]) / lF;
  if (bare) {
    const a = aw[0], e = aw[1], w = aw[2]; z.rs = a; z.re = e * (m > 0.5 ? 0.84 : 0.92); z.rw = Math.max(HAND_LEN * B.hs * 0.105, w * (fat ? 0.80 : 0.72));
    z.U = limb(S0, E, m > 0.5 ? [[0, a * 0.94, a * 0.94], [0.20, ...LR(a * 1.08, a * 0.98)], [0.44, ...LR(a * 0.94, a * 0.94)], [0.68, ...LR(a * 0.86, a * 0.98)], [1, z.re, z.re]] : [[0, a * 0.95, a * 0.95], [0.3, a * 0.98, a * 0.98], [0.7, ...LR(a * 0.88, a * 0.93)], [1, z.re, z.re]], { cap0: 0.86 });
    z.F = limb(E, W, m > 0.5 ? [[0, z.re, z.re], [0.24, ...LR(e * 1.08, e * 1.0)], [0.52, ...LR(e * 0.92, e * 0.84)], [0.80, z.rw * 1.22, z.rw * 1.16], [1, z.rw, z.rw]] : [[0, z.re, z.re], [0.26, ...LR(e * 1.0, e * 0.96)], [0.6, e * 0.82, e * 0.80], [0.86, z.rw * 1.14, z.rw * 1.1], [1, z.rw, z.rw]], { flat1: 2, bulge: [...bi, 0.20 * bend] });
  } else {
    z.rs = aw[0] * 0.95 * lo; z.re = aw[1] * 0.96 * lo; const rm = aw[1] * 0.90 * lo, rc = Math.max(aw[2] * 0.96 * lo, HAND_LEN * B.hs * 0.16); z.rc = rc;
    z.U = limb(S0, E, [[0, z.rs * 0.98, z.rs * 0.98], [0.3, z.rs * 1.02, z.rs * 1.0], [0.62, z.rs * 0.95, z.rs * 0.94], [1, z.re, z.re]], { cap0: 0.84 });
    z.F = limb(E, W, [[0, z.re, z.re], [0.22, ...LR(z.re * 1.05, z.re * 0.98)], [0.55, rm * 0.98, rm * 0.96], [0.77, rc * 1.24, rc * 1.20], [0.86, rc * 1.10, rc * 1.08]], { flat1: 0, bulge: [...bi, 0.24 * bend] });
    z.C = limb([mixn(E[0], W[0], 0.845), mixn(E[1], W[1], 0.845)], [mixn(E[0], W[0], 0.985), mixn(E[1], W[1], 0.985)], [[0, rc * 1.10, rc * 1.10], [1, rc * 1.0, rc * 1.0]], { flat0: -2.4, flat1: z.f > 0 ? 0.1 : 2 + rc * 0.45 * Math.min(0.8, -z.f), d: [dF[0], dF[1]] });
  }
  z.HL = HAND_LEN * B.hs * (c.handk || 1); z.M = handFrame(A.d, A.m, near); return z;
}
const elbowPatch = (z, r) => { const o3 = v3.n(v3.add(z.E, v3.mul(v3.add(z.S, z.W), 0.5), -1)); if (o3[2] < -0.75 || z.bend < 0.02) return; const x = z.E[0] + o3[0] * z.re * 0.62, y = z.E[1] + o3[1] * z.re * 0.62, an = Math.atan2(z.F.d[1] + z.U.d[1], z.F.d[0] + z.U.d[0]), q = 0.62 + 0.38 * Math.max(0, o3[2]);
  at(x, y, Number.isFinite(an) ? an : 0, () => { cel(spl([[-14, -11 * q], [0, -14 * q], [14, -11 * q], [16, 0], [14, 11 * q], [0, 14 * q], [-14, 11 * q], [-16, 0]]), r, { sh: 4, line: 1.2 }); if (S > 0.5) for (let i = 0; i < 9; i++) { const a = i * TAU / 9; line(seg(Math.cos(a) * 11.5, Math.sin(a) * 10 * q, Math.cos(a + 0.3) * 12, Math.sin(a + 0.3) * 10.6 * q), r.l, 1.1, 0.8, 0.6); } }); };
// where the arm grows from: the body for the near one, nothing for the far one behind the body
const shoulderJoin = (z, r, tor) => ({ x: z.S[0], y: z.S[1], R: z.rs * 1.42, base: tor, seam: mixc(r.ink, r.d, 0.55) });
function partU(c, B, z, tor, join) {
  const T = c.top, near = z.near, U = z.U;
  if (tor && near) { g.save(); const u = new Path2D(); for (const b of tor) u.addPath(b); g.clip(u); g.globalAlpha *= 0.30; g.fillStyle = "#0a0828"; g.fill(moved(U.p, -LX * FLIP * 7, -LY * 6)); g.fill(moved(z.F.p, -LX * FLIP * 7, -LY * 7)); g.restore(); }
  if (z.bare) {
    const sk = near ? c.skin : far_(c.skin), a = B.aw[0], so = -z.si; line(U.p, sk.ink, 3.4);
    cel(U.p, sk, { sh: 8, dsh: z.m > 0.5 ? 3.5 : 0, line: 0, in: () => {
      if (S < 0.3) return; const K_ = (u, v, u1, v1, b, w, al) => { const p = U.at(u, v), q = U.at(u1, v1); crease(p[0], p[1], q[0], q[1], b, w, sk.s, al ?? 0.9); };
      if (z.m > 0.5) { K_(0.30, so * a * 1.05, 0.50, so * a * 0.10, 6 * so, 5 * so); K_(0.34, z.si * a * 1.0, 0.52, z.si * a * 0.18, -6 * so, -4 * so); K_(0.56, z.si * a * 0.30, 0.92, z.si * a * 0.42, 4, 3.4, 0.8); }
      if (z.bend > 0.25) { K_(0.98, z.si * z.re * 1.0, 0.80, z.si * z.re * 0.20, 4, 3.4, 0.9); }
      if (c.claw && near) for (const [u, k] of [[0.06, 1], [0.17, 1.15], [0.28, 0.95]]) { const p = U.at(u, a * 0.60 * k), q = U.at(u + 0.10, a * 0.05), r = U.at(u + 0.15, -a * 0.62 * k), s = U.at(u + 0.06, -a * 0.02); g.fillStyle = c.claw; g.fill(cut([p, [q[0], q[1], 3], [r[0], r[1], 3], [s[0], s[1], -2]])); }
    } });
    if (T.sleeves === "short") {
      const R = near ? T.r : far_(T.r), u1 = z.fat ? 0.60 : 0.54, e1 = U.at(u1, 0), Q = limb(z.S, e1, [[0, a * 1.04, a * 1.04], [0.45, a * 1.10, a * 1.10], [1, a * 1.13, a * 1.13]], { cap0: 0.84, flat1: a * 0.20 }), J = join && tor ? { ...shoulderJoin(z, R, tor), R: a * 1.5 } : null; inkJoin(Q.p, R.ink, 3.6, J);
      cel(Q.p, R, { sh: 9, dsh: 4, line: 0, in: () => { if (S < 0.3) return; line(across(Q, 0.90, a * 1.3, a * 0.20), R.d, 1.3, 0.9, 0.7); for (const [u, v, u2, v2, b, w] of [[0.30, 1.0, 0.86, 0.30, 5, 5], [0.42, -1.0, 0.92, -0.28, -5, -4], [0.12, -0.9, 0.50, -0.2, -4, -4]]) { const p = Q.at(u, v * a), q = Q.at(u2, v2 * a); crease(p[0], p[1], q[0], q[1], b, w, R.s, 0.9); } } });
    }
    return;
  }
  const R = near ? T.r : far_(T.r); inkJoin(U.p, R.ink, 3.6, join && tor ? shoulderJoin(z, R, tor) : null);
  cel(U.p, R, { sh: 9, dsh: 4, line: 0, in: () => {
    const h = z.rs * 1.5, ye = 0.44; if (T.yoke) { const Y = near ? T.yoke : far_(T.yoke); g.save(); g.clip(strip(U, -0.8, ye, h, 4)); cel(U.p, Y, { sh: 9, dsh: 4, line: 0 }); g.restore(); line(across(U, ye, h, 4), R.ink, 1.5, 0.95); line(across(U, ye + 3.2 / Math.max(20, U.L), h, 4), R.l, 1.2, 0.8, 0.6); }
    if (T.band) { const b0 = 0.55, b1 = 0.74, K_ = ramp(T.band, { sh: "#1a0c38" }); g.save(); g.clip(strip(U, b0, b1, h, 4)); cel(U.p, near ? K_ : far_(K_), { sh: 9, dsh: 4, line: 0 }); g.restore(); line(across(U, b0, h, 4), R.ink, 1.2, 0.8); line(across(U, b1, h, 4), R.ink, 1.2, 0.8); }
    if (S < 0.2) return; const F_ = (u, v, u1, v1, b, w, col) => { const p = U.at(u, v), q = U.at(u1, v1); crease(p[0], p[1], q[0], q[1], b, w, col || R.d, 0.8, R.l); }, si = z.si;
    if (z.bend > 0.10) { F_(1.0, si * z.re * 1.02, 0.78, si * z.re * 0.02, 4 * si, 5 * si); F_(0.92, si * z.re * 1.04, 0.66, si * z.re * 0.25, 4 * si, 4 * si); } else { F_(0.92, z.re, 0.98, -z.re * 0.1, 4, 4); }
    if (T.elbow) elbowPatch(z, near ? T.elbow : far_(T.elbow));
  } });
}
function partF(c, B, z, tor, over) {
  const T = c.top, near = z.near, F = z.F, J = { x: z.E[0], y: z.E[1], R: z.re * (z.bend > 0.6 ? 1.12 : 1.32), base: [z.U.p], over: over && tor ? tor : null };
  if (z.bare) {
    const sk = near ? c.skin : far_(c.skin), e = B.aw[1], so = -z.si; inkJoin(F.p, sk.ink, 3.4, J);
    cel(F.p, sk, { sh: 7, dsh: z.m > 0.5 ? 3 : 0, line: 0, in: () => { if (S < 0.3 || z.m <= 0.5) return; const p = F.at(0.04, so * e * 0.30), q = F.at(0.52, so * e * 0.10); crease(p[0], p[1], q[0], q[1], 5 * so, 4 * so, sk.s, 0.85); } });
    if (c.wrap) { const w = near ? c.wrap : far_(c.wrap), a = F.at(z.fat ? 0.46 : 0.42, 0), r0 = e * (z.fat ? 0.95 : 0.98), Q = limb(a, F.at(1.0, 0), [[0, r0, r0], [0.5, mixn(r0, z.rw * 1.16, 0.55), mixn(r0, z.rw * 1.16, 0.55)], [1, z.rw * 1.10, z.rw * 1.10]], { flat0: -2, flat1: z.f > 0 ? 0.1 : 3 }); z.C = Q; line(Q.p, w.ink, 3.2); cel(Q.p, w, { sh: 6, dsh: 3, line: 0, in: () => { if (S > 0.35) for (let i = 1; i < 6; i++) { const u = i / 6, p = Q.at(u, r0 * 1.2), q = Q.at(u + (i % 2 ? 0.10 : -0.10), -r0 * 1.2); line(seg(p[0], p[1], q[0], q[1], Q.d[0] * 4, Q.d[1] * 4), w.d, 1.2, 0.85, 0.6); } } }); }
    return;
  }
  const R = near ? T.r : far_(T.r), si = z.si; inkJoin(F.p, R.ink, 3.6, J);
  cel(F.p, R, { sh: 9, dsh: 4, line: 0, in: () => {
    if (T.elbow) elbowPatch(z, near ? T.elbow : far_(T.elbow)); if (S < 0.2) return;
    const F_ = (u, v, u1, v1, b, w, col) => { const p = F.at(u, v), q = F.at(u1, v1); crease(p[0], p[1], q[0], q[1], b, w, col || R.d, 0.8, R.l); }, e = z.re, r = z.rc;
    if (z.bend > 0.10) { F_(0.02, si * e * 1.02, 0.26, si * e * 0.10, -4 * si, -5 * si); F_(0.14, si * e * 1.02, 0.38, si * -e * 0.1, -4 * si, -4 * si); }
    F_(0.64, r * 1.25, 0.76, -r * 0.2, 4, 4); F_(0.70, -r * 1.25, 0.80, r * 0.3, -4, -4); F_(0.80, r * 1.2, 0.86, -r * 0.5, 3, 3); F_(0.46, -r * 1.3, 0.58, -r * 0.1, -4, -4, R.s);
  } });
  const cf = T.cuff || R, C = near ? cf : far_(cf); line(z.C.p, C.ink, 3.2); cel(z.C.p, C, { sh: 6, dsh: 3, line: 0, in: () => { if (S > 0.4) line(across(z.C, 0.30, r_(z) * 1.4, 2), C.d, 1.2, 0.8, 0.6); } });
  if (z.f > 0.12) { const e = z.C.at(1, 0); g.save(); g.translate(e[0], e[1]); g.rotate(z.F.ang); g.beginPath(); g.ellipse(0, 0, Math.max(1.6, z.rc * z.f * 0.95), z.rc * 0.98, 0, 0, TAU); g.fillStyle = C.d; g.fill(); g.strokeStyle = C.ink; g.lineWidth = lw(1.5); g.stroke(); g.fillStyle = C.ink; g.beginPath(); g.ellipse(0.6, 0, Math.max(1, z.rc * z.f * 0.68), z.rc * 0.80, 0, 0, TAU); g.fill(); g.restore(); }
}
const r_ = (z) => z.rc || z.rw;
// the hand. clean: only what is outside the sleeve (drawn over a thing it holds)
const _hs = new Map(), handSkin = (k) => { let q = _hs.get(k); if (!q) _hs.set(k, q = { ...k, b: mixc(k.b, k.l, 0.42), s: mixc(k.s, k.b, 0.22), d: mixc(k.d, k.s, 0.25) }); return q; };
function partH(c, B, z, clean) {
  const sk0 = handSkin(c.skin), sk = z.near ? sk0 : { ...sk0, b: mixc(sk0.b, sk0.s, 0.28) }, fa = v3.n(v3.add(z.E, z.W, -1)); drawHand(z.W[0], z.W[1], z.HL, z.A.sh, z.A.d, z.A.m, z.near, fa, c.glove || sk, { key: c.name + (z.near ? "n" : "f"), wrist: clean ? 3 : 24, fat: z.fat ? 1.16 : z.m > 0.5 ? 1.08 : 1, dark: z.A.dark, dk: z.A.dk });
}
function partW(c, B, z) {                                              // a watch on the wrist: the band goes round, the dial sits on the back of the hand's side
  if (c.watch !== (z.near ? "n" : "f")) return; const F = z.F, r = (z.rc || z.rw) * 1.04, p = [mixn(z.E[0], z.W[0], 0.93), mixn(z.E[1], z.W[1], 0.93)], b = z.M[2], bx = b[0], by = -b[1], bz = b[2], st = ramp("#2a3052");
  at(p[0], p[1], F.ang, () => { const q = spl([[-6.5, -r, 1], [6.5, -r * 0.98, 1], [9, 0], [6.5, r * 0.98, 1], [-6.5, r, 1], [-4, 0]]); cel(q, st, { sh: 5, line: 1.5 }); });
  if (bz < -0.30) return; const v = bx * -F.d[1] + by * F.d[0], w = Math.max(0.34, Math.min(1, bz + 0.25)), R = 9.4; at(p[0] - F.d[1] * v * r * 0.86, p[1] + F.d[0] * v * r * 0.86, F.ang, () => { g.scale(1, w); cel(circP(0.8, 0, R), ramp("#8b97b8"), { sh: 3, hl: 2, line: 1.4 }); g.fillStyle = c.watchOn ? "#d8fbff" : "#65d9f5"; g.beginPath(); g.arc(0.8, 0, R * 0.66, 0, TAU); g.fill(); g.fillStyle = "#0c2a44"; g.fillRect(-0.2, -4.6, 1.7, 5.2); g.fillRect(-0.2, -0.9, 5.0, 1.7); });
}
// where a thing in the hand goes: the middle of the grip and of the open palm, the way of the thumb
function gripOf(z) { const L = z.HL / 100, M = z.M, v = (a, b, c) => [z.W[0] + (M[0][0] * a + M[1][0] * b + M[2][0] * c) * L, z.W[1] - (M[0][1] * a + M[1][1] * b + M[2][1] * c) * L]; const u = [M[1][0], -M[1][1]]; return { fist: v(43, 0, -13), palm: v(48, 0, -9), an: Math.atan2(u[1], u[0]), hand: Math.atan2(-M[0][1], M[0][0]) }; }
