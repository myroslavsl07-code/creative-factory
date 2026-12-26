// _he_b.js — heroes of season 1, group B: Ding Lingdang, Zheng Dongming, professor Xie, the director, the headmistress, the examiner, the veteran, the conductor, the engineer, the armour, the father.
// Parts of the rig that a hero of this group needs on top of the common one are switched on by a field of his own (top.roll, handwrap, ...); without the field nothing changes.
"use strict";
// ---------- what the drawing functions of the clothes share (they are rebuilt by bent(), so their helpers must be global)
window.HEB = {
  // springs of a hero: k < 1 slower and heavier, k > 1 quicker; z: how it settles
  temper: (k, z = 1) => Object.fromEntries(Object.entries(TEMPER).map(([n, [f_, d, r]]) => [n, [f_ * k, d * z, r]])),
};
// ---------- sleeves rolled up to the elbow (top.roll), bandages on the hands and wrists (handwrap)
{
  const F0 = partF, H0 = partH;
  partF = function (c, B, z, tor, over) {
    const T = c.top; if (!T.roll) return F0(c, B, z, tor, over);
    const near = z.near, sk = near ? c.skin : far_(c.skin), R = near ? T.r : far_(T.r), K_ = near ? T.cuff || T.r : far_(T.cuff || T.r), e = B.aw[1], LR = (a, b) => (z.oL ? [a, b] : [b, a]), rw = Math.max(HAND_LEN * B.hs * 0.118, B.aw[2] * 0.8), u1 = T.roll, E = z.E, F = z.F;
    const arm = (u0) => {
      const A = limb(u0 ? F.at(u0, 0) : E, z.W, u0 ? [[0, e * 0.92, e * 0.84], [0.5, e * 0.8, e * 0.76], [0.86, rw * 1.08, rw * 1.04], [1, rw, rw]] : [[0, e * 0.86, e * 0.86], [0.28, ...LR(e * 0.96, e * 0.88)], [0.6, e * 0.8, e * 0.76], [0.88, rw * 1.08, rw * 1.04], [1, rw, rw]], u0 ? { flat0: z.re * z.f * 0.5, flat1: 2 } : { flat1: 2 }); line(A.p, sk.ink, 3.4); cel(A.p, sk, { sh: 7, dsh: 3, line: 0 });
      if (c.wrap) { const w = near ? c.wrap : far_(c.wrap), a = F.at(0.40, 0), b = F.at(1.03, 0), r0 = e * 0.9, Q = limb(a, b, [[0, r0, r0], [0.45, r0 * 0.94, r0 * 0.9], [1, rw * 1.16, rw * 1.16]], { flat0: -2, flat1: z.f > 0 ? 0.1 : 3 }); z.C = Q; line(Q.p, w.ink, 3.2); cel(Q.p, w, { sh: 6, dsh: 3, hl: 2, line: 0, in: () => { if (S > 0.3) for (let i = 0; i < 6; i++) { const u = (i + 0.4) / 6, p = Q.at(u + 0.09, r0 * 1.2), q = Q.at(u - 0.07, -r0 * 1.2); line(seg(p[0], p[1], q[0], q[1], Q.d[0] * 3, Q.d[1] * 3), w.d, 1.3, 0.85, 0.6); } } }); }
    };
    const sleeve = () => {
      const b = F.at(u1, 0), G_ = limb(E, b, [[0, z.re, z.re], [0.5, z.re * 1.03, z.re * 1.0], [1, z.re * 1.02, z.re * 1.0]], { flat1: 0, bulge: [...z.bi, 0.24 * z.bend] }); inkJoin(G_.p, R.ink, 3.6, { x: E[0], y: E[1], R: z.re * (z.bend > 0.6 ? 1.12 : 1.32), base: [z.U.p], over: over && tor ? tor : null });
      cel(G_.p, R, { sh: 9, dsh: 4, line: 0, in: () => { if (S < 0.2 || z.bend < 0.1) return; const si = z.si, f_ = (u, v, u2, v2, k, w) => { const p = G_.at(u, v), q = G_.at(u2, v2); crease(p[0], p[1], q[0], q[1], k, w, R.d, 0.8, R.l); }; f_(0.05, si * z.re, 0.7, si * z.re * 0.1, -4 * si, -5 * si); } });
      const h = z.re, C = limb(F.at(u1 - 0.10, 0), F.at(u1 + 0.06, 0), [[0, h * 1.12, h * 1.10], [1, h * 1.08, h * 1.06]], { flat0: -3, flat1: z.f > 0 ? 1 : 4 }); line(C.p, K_.ink, 3.2); cel(C.p, K_, { sh: 6, dsh: 3, hl: 2, line: 0, in: () => { if (S > 0.35) line(across(C, 0.55, h * 1.3, 4), K_.d, 1.3, 0.9, 0.6); } });
      if (z.f > 0.12) { const p = F.at(u1 + 0.06, 0); g.save(); g.translate(p[0], p[1]); g.rotate(F.ang); g.fillStyle = K_.ink; g.beginPath(); g.ellipse(0, 0, Math.max(2, h * z.f * 0.8), h * 0.98, 0, 0, TAU); g.fill(); g.restore(); }
    };
    if (z.f > 0.12) { sleeve(); arm(u1 + 0.05); } else { arm(); sleeve(); }
  };
  partH = function (c, B, z, clean) {
    H0(c, B, z, clean); if (!c.handwrap) return;
    const w = z.near ? c.handwrap : far_(c.handwrap), M = z.M, L = z.HL / 100, f_ = z.A.sh.f, curl = (f_[0][0] + f_[1][0] + f_[2][0]) / 3, bz = M[2][2], fist = clamp((curl - 34) / 30), x1 = mixn(43, mixn(25, 47, smooth((bz + 0.35) / 0.7)), fist), x0 = 4;
    const at3 = (x, a) => { const y = mixn(10.5, 20.5, clamp(x / 46)) * Math.cos(a), q = (x < 14 ? 8.4 : 7.6) * Math.sin(a); return [z.W[0] + (M[0][0] * x + M[1][0] * y + M[2][0] * q) * L, z.W[1] - (M[0][1] * x + M[1][1] * y + M[2][1] * q) * L]; };
    const P_ = []; for (const x of [x0, mixn(x0, x1, 0.5), x1]) for (let i = 0; i < 14; i++) P_.push(at3(x, i * TAU / 14)); const h = HEB.hull(P_), p = spl(h, true, 0.8); line(p, w.ink, 3); cel(p, w, { sh: 5, hl: 2, line: 0, in: () => { if (S < 0.26) return; const s = bz >= 0 ? 0 : Math.PI, n = 5; for (let i = 1; i < n; i++) { const x = mixn(x0, x1, i / n), a = at3(x + (i % 2 ? 4 : -3), s + 0.05), m = at3(x, s + Math.PI / 2), b = at3(x + (i % 2 ? -4 : 3), s + Math.PI - 0.05), q = new Path2D(); q.moveTo(a[0], a[1]); q.quadraticCurveTo(2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2, b[0], b[1]); line(q, w.d, 1.2, 0.85, 0.6); } } });
  };
  // the outline of a cloud of points
  HEB.hull = (P_) => { const a = [...P_].sort((p, q) => p[0] - q[0] || p[1] - q[1]), cr = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]), h = (L) => { const r = []; for (const p of L) { while (r.length > 1 && cr(r[r.length - 2], r[r.length - 1], p) <= 0) r.pop(); r.push(p); } r.pop(); return r; }; return [...h(a), ...h(a.reverse())]; };
}

// ==================== Дин Линдан ====================
Object.assign(HEB, {
  mir: (L, cx) => (L || []).map(([l, n]) => [{ ...l, b: -(l.b || 0) }, n.map(([x, y]) => [2 * cx - x, y])]),
  // an ear that sticks out; d: -1 the near one (to the left), 1 the other one
  ear: (sk, x, y, d, w = 1, h = 1) => at(x, y, 0, () => { cel(spl([[-3, -9], [6, -17], [17, -16], [22.5, -6], [20, 5], [12, 14], [4, 18.5], [-2, 14]]), sk, { sh: 4, line: 1.8 }); if (S > 0.3) { line(spl([[3, -8], [12, -11], [16.5, -4], [13.5, 5], [6, 11]], false), sk.d, 1.7, 0.85, 0.7); line(spl([[3, 1], [9, -2], [9.5, 4], [5, 8]], false), sk.s, 2, 0.95, 0.6); } }, d * w, h),
  // the outline of the face as head2 draws it
  face: (c, Y, Q, jaw) => spl(FACE(c).map(([x, y]) => [x + (x > 18 && y < 34 ? Y * 1.0 : y > 30 ? Y * 2.6 : 0), y + (y > 30 ? Q * 1.6 + jaw * clamp((y - 28) / 20) : Q * 0.4)])),
  // the far ear: it comes out from behind the cheek when the head turns to the viewer
  farEar: (c, Y, Q, jaw, h = 1) => { const k = smooth((-Y - 0.45) / 0.95); if (k < 0.05) return; g.save(); g.clip(holeP(HEB.face(c, Y, Q, jaw)), "evenodd"); HEB.ear(c.skin, 33.5 + Y, 0, 1, 0.78 * k, h); g.restore(); },
  smile: (E, k, w = 28) => { const m = E.m; if (m && (m.c || 0) > 2.2 && !m.grit) E.m = { ...m, w: Math.min(w, (m.w || 13) * k), c: m.c * 1.12 }; },
});
Object.assign(HAIR2, {
  ding: {
    pal: { out: "#05060f", line: "#090b18", deep: "#10121f", dark: "#171a2b", base: "#212639", mid: "#38405e", hi: "#5d6d96", spec: "#a9bfe6" },
    cap: [[33.5, -20], [35, -34], [25, -47], [6, -54], [-17, -54], [-37, -45], [-47, -30], [-47, -17], [-40, -14], [-32, -12], [-28.5, 0], [-25.5, 9], [-25, -6], [-22, -17], [-10, -24], [10, -26]],
    locks: {
      back: [
        { p: [[-32, -16], [-46, -14], [-55, -10], [-64, -7]], w: 18, b: 0.4 }, { p: [[-30, 6], [-43, 16], [-48, 24], [-56, 32]], w: 19, b: 0.5 }, { p: [[-26, 12], [-37, 25], [-40, 34], [-46, 45]], w: 16, b: 0.4 }, { p: [[-19, 15], [-27, 30], [-28, 40], [-31, 51]], w: 14, b: 0.3 }],
      crown: [
        { p: [[-30, -14], [-46, -18], [-58, -19], [-72, -18]], w: 18, b: 0.3, h: 0.4 }, { p: [[-28, -24], [-46, -32], [-58, -37], [-74, -41]], w: 21, b: 0.3, h: 0.6 }, { p: [[-22, -34], [-40, -49], [-51, -58], [-65, -67]], w: 21, b: 0.3, h: 0.7 },
        { p: [[-10, -38], [-24, -59], [-33, -72], [-44, -87]], w: 21, b: 0.25, h: 0.8 }, { p: [[4, -40], [-5, -62], [-11, -77], [-18, -96]], w: 21, b: 0.2, h: 0.8 }, { p: [[17, -38], [15, -59], [13, -75], [11, -95]], w: 20, b: 0.1, h: 0.8 }, { p: [[27, -33], [31, -52], [34, -66], [38, -84]], w: 17, b: -0.2, h: 0.7 }, { p: [[32, -27], [40, -39], [47, -49], [56, -61]], w: 13, b: -0.3, h: 0.5 },
        { p: [[-24, -18], [-41, -25], [-50, -32], [-60, -41]], w: 17, b: 0.3, h: 0.9 }, { p: [[-14, -24], [-30, -40], [-39, -51], [-49, -64]], w: 18, b: 0.3, h: 1 }, { p: [[-1, -27], [-13, -46], [-20, -59], [-28, -74]], w: 18, b: 0.25, h: 1 }, { p: [[11, -28], [5, -47], [2, -60], [-1, -76]], w: 17, b: 0.2, h: 1 }, { p: [[22, -28], [22, -44], [23, -56], [25, -70]], w: 15, b: -0.1, h: 0.9 }],
      side: [{ p: [[-27, -16], [-29, -6], [-27, 3], [-24.5, 15]], w: 9, b: 0.4, h: 0.5 }],
      bangs: [{ p: [[8, -25], [13, -22], [16, -17], [16.5, -11]], w: 7, b: -0.4, h: 0.4 }, { p: [[-6, -24], [-10, -20], [-12, -15], [-11.5, -9]], w: 7, b: 0.4, h: 0.4 }],
    },
    feel: { crown: [10, 4.6, 0.42, 0.05], back: [9, 4.2, 0.45, 0.07], side: [8, 4, 0.5, 0.1], bangs: [8, 4, 0.5, 0.1] },
    loose: { crown: 0.7, back: 0.8, side: 0.7, bangs: 0.8 },
    behind: (c, H_, N) => {
      const pal = H_.pal, cx = -3; HEB.ear(c.skin, -36, 0, -1, 0.85); HEB.ear(c.skin, 30, 0, 1, 0.85); const cr = N.crown || [], R = HEB.mir(cr.slice(0, 3), cx), all = [...cr.slice(0, 8), ...R, ...cr.slice(8), ...HEB.mir(cr.slice(8, 10), cx)];
      layerOf(N.back.slice(0, 1), pal, 0); layerOf(HEB.mir(N.back.slice(0, 1), cx), pal, 0); for (const [l, n] of all) lockOutline(l, n, pal);
      const m = spl([[-43, -14], [-36, -40], [-8, -53], [20, -48], [35, -30], [37, -12], [30, 4], [22, 12], [-4, 16], [-28, 12], [-38, 2]]); line(m, pal.out, 1.8, 1, 1.2); g.fillStyle = pal.dark; g.fill(m);
      const nl = [[-30, 2, -39, 27, 15], [28, 0, 35, 25, 15], [-21, 6, -26, 36, 16], [20, 5, 23, 35, 16], [-10, 8, -12, 40, 16], [10, 8, 10, 39, 16], [0, 9, -1, 43, 15], [-33, -12, -47, 12, 15], [31, -14, 43, 10, 15]].map(([x, y, x1, y1, w], i) => [{ w, b: i % 2 ? -0.3 : 0.3, h: 0.8 }, Array.from({ length: HN }, (_, j) => { const u = j / (HN - 1); return [mixn(x, x1, u), mixn(y, y1, u)]; })]); layerOf(nl, pal, 0);
      for (const [l, n] of all) lockBody(l, n, pal, 0);
      layerOf([[-20, -14, -32, 6], [16, -15, 27, 4], [-9, -10, -16, 13], [6, -10, 10, 13]].map(([x, y, x1, y1], i) => [{ w: 15, b: i % 2 ? -0.4 : 0.4, h: 0.9 }, Array.from({ length: HN }, (_, j) => { const u = j / (HN - 1); return [mixn(x, x1, u), mixn(y, y1, u)]; })]), pal, 0);
    },
  },
});
Object.assign(TOP, {
  // a short red jacket thrown open over a black top; on the back a white bell
  ding: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, u = T.under, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, fl = sw(3, 1.3), f2 = sw(5, 1.5), sk = c.skin, rb = T.rib, hw = -B.hiN;
    // the lining, the top and the skin over it
    g.fillStyle = r.ink; g.fill(cut([[a + 6, y + 30], [b - 4, y + 30], [B.waF + 8, w], [B.hiF + 2, H - 4], [B.hiN + 2, H], [B.waN - 6, w]]));
    const tp = spl([[a * 0.55, y + 4], [a * 0.8, y + 40], [B.waN, w], [B.hiN + 2, -16], [B.hiF - 2, -16], [B.waF, w], [b * 0.92, y + 42], [b * 0.62, y + 2], [6, y]]); cel(tp, u, { sh: 12, dsh: 5, line: 1.5, in: () => {
      if (S < 0.2) return; crease(-15, y + 68, 13, y + 73, 9, 5, u.d, 0.9, u.l); crease(14, y + 73, 37, y + 65, 7, 5, u.d, 0.9, u.l); crease(-22, w + 8, 12, w + 3, 7, 6, u.d, 0.8, u.l); crease(28, w - 12, 6, w - 4, -5, -6, u.d, 0.8, u.l); crease(27, w + 20, 2, w + 28, -5, -6, u.d, 0.8, u.l); } });
    g.fillStyle = sk.b; g.fill(cut([[-19, y - 12], [30, y - 12], [28, y + 12, -2], [9, y + 29, -7], [-15, y + 13, -6]])); g.fillStyle = sk.s; g.fill(cut([[-19, y - 12], [30, y - 12], [28, y + 2, 0], [8, y + 11, -3], [-17, y + 2, -3]])); line(cut([[-19, y - 2], [-15, y + 13, 1], [9, y + 29, 6], [28, y + 12, 7], [32, y - 3, 1]], false), u.ink, 3.4, 1, 0.9); line(cut([[-19, y], [-15, y + 15, 1], [9, y + 31, 6], [28, y + 14, 7], [32, y - 1, 1]], false), u.l, 1.8, 0.9, 0.6); if (S > 0.4) { line(seg(-10, y + 7, 5, y + 12, 1, 3), sk.d, 1.4, 0.8, 0.6); line(seg(24, y + 6, 14, y + 12, -1, 3), sk.d, 1.4, 0.8, 0.6); }
    // the belt
    cel(cut([[B.hiN - 1, -28], [B.hiF + 1, -30, -4], [B.hiF + 4, -11], [B.hiN - 4, -8, 4]]), T.belt, { sh: 5, hl: 2, line: 1.5 }); cel(cut([[-1, -32], [18, -32.5], [18, -9], [-1, -8]]), ramp("#a9bad6"), { sh: 4, hl: 3, line: 1.5 }); g.fillStyle = T.belt.d; g.fillRect(4, -26, 9, 11.5);
    // the far half of the jacket
    const fp = cut([[21, y - 9], [b + 2, y + 2, -6], [b + 6, y + 40, -3], [B.waF + 15, w, 4], [B.hiF + 9 + fl, H - 5, -4], [B.hiF - 6 + fl * 0.6, H + 1, -2], [31, w + 14, -4], [35, y + 66, 2], [26, y + 24, 0]]); TORSO = [fp]; cel(fp, { ...r, b: mixc(r.b, r.s, 0.42) }, { sh: 11, line: 1.9, in: () => { g.fillStyle = mixc(rb.b, rb.s, 0.4); g.fill(cut([[20, H - 14], [90, H - 23], [90, H + 20], [20, H + 20]])); line(seg(20, H - 14, 90, H - 23), r.ink, 1.5, 0.9); if (S < 0.2) return; crease(B.waF + 15, w - 24, 34, w - 4, -6, -7, r.d, 0.8); crease(B.waF + 17, w + 10, 32, w + 22, -5, -6, r.d, 0.8); crease(b + 6, y + 50, 36, y + 70, -6, -6, r.d, 0.8); } });
    // the near half
    const np = cut([[-13, y - 11], [a - 2, y + 2, -7], [a - 6, y + 42, -3], [B.waN - 14, w, 5], [B.hiN - 9 + fl, H - 3, -4], [B.hiN + 8 + f2 * 0.5, H + 6, 3], [-20 + fl * 0.6, H + 3, 3], [-17, w + 12, 4], [-20, y + 70, -3], [-6, y + 24, 0]]); TORSO.push(np);
    cel(np, r, { sh: 12, dsh: 5, hl: 5, line: 1.9, in: () => {
      g.fillStyle = rb.b; const h = cut([[a - 40, H - 21], [0, H - 11, 3], [0, H + 20], [a - 40, H + 20]]); g.fill(h); g.save(); g.clip(h); g.fillStyle = rb.s; g.fill(cut([[a - 40, H - 22], [B.hiN, H - 18], [B.hiN + 2, H + 20], [a - 40, H + 20]])); g.restore(); line(cut([[a - 40, H - 21], [0, H - 11, 3]], false), r.ink, 1.6);
      if (S < 0.2) return; for (let i = 0; i < 6; i++) line(seg(B.hiN - 4 + i * 5, H - 14 + i * 0.8, B.hiN - 5 + i * 5 + fl, H + 7), rb.d, 1.2, 0.75, 0.6);
      crease(a - 5, y + 58, -24, y + 82, 9, 9, r.d, 0.75, r.l); crease(B.waN - 14, w - 26, -20, w - 4, 9, 9, r.d, 0.75, r.l); crease(B.waN - 15, w + 2, -22, w + 20, 7, 8, r.d, 0.75, r.l); } });
    if (S > 0.3) { for (const L of [[[-6, y + 24], [-20, y + 70, 0], [-17, w + 12, 3], [-20 + fl * 0.6, H + 1, -3]], [[26, y + 24], [35, y + 66, 0], [31, w + 14, -2], [B.hiF - 6 + fl * 0.6, H, 4]]]) { line(cut(L, false), "#2b2f4c", 3.6, 0.95, 0.9); line(cut(L, false), "#b9c8e6", 1.7, 0.95, 0.7); } }
    // the far lapel
    const cy = y - 6; cel(cut([[21, cy - 3], [26, cy - 20, -3], [39, cy - 12, -3], [49, cy + 22, 3], [35, cy + 46, 0], [25, cy + 22, 0]]), { ...T.collar, b: mixc(T.collar.b, T.collar.s, 0.4) }, { sh: 7, line: 1.7 });
  },
  dingFront: (c, B, t, br) => { const T = c.top, cy = B.shY - br - 6; cel(cut([[-30, cy + 2], [-29, cy - 19, 4], [-16, cy - 20, 2], [-7, cy + 4, 3], [-5, cy + 28, 0], [-20, cy + 50, 0], [-37, cy + 22, 3]]), T.collar, { sh: 8, dsh: 3, hl: 3, line: 1.8, in: () => { if (S > 0.3) line(cut([[-26, cy - 14], [-18, cy - 13, 2], [-11, cy + 6, 3], [-9, cy + 26, 0], [-20, cy + 43, 0], [-32, cy + 21, 3]], false), T.collar.d, 1.4, 0.75, 0.6); } }); },
});
HEB.dingBack = (c, B, t, br, sw) => {
  const T = c.top, r = T.r, u = T.under, rb = T.rib, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, fl = sw(3, 1.3);
  cel(cut([[B.waN - 2, w + 10], [B.waF + 2, w + 10], [B.hiF, -14], [B.hiN, -14]]), u, { sh: 10, dsh: 4, line: 1.6 }); cel(cut([[B.hiN - 2, -29], [B.hiF + 2, -29, 4], [B.hiF + 4, -10], [B.hiN - 4, -10, 4]]), T.belt, { sh: 5, hl: 2, line: 1.5 });
  const p = cut([[-10, y - 14], [a - 2, y + 2, -7], [a - 6, y + 42, -3], [B.waN - 14, w, 5], [B.hiN - 9 + fl, H - 2, -4], [0 + fl, H + 6, 3], [B.hiF + 9 + fl, H - 4, 3], [B.waF + 15, w, 4], [b + 6, y + 42, 5], [b + 2, y + 2, -3], [20, y - 13, -7]]); TORSO = [p];
  cel(p, r, { sh: 13, dsh: 6, hl: 5, line: 1.9, in: () => {
    const h = cut([[a - 40, H - 19], [0, H - 11, 4], [b + 40, H - 21, 4], [b + 40, H + 20], [a - 40, H + 20]]); g.fillStyle = rb.b; g.fill(h); g.save(); g.clip(h); g.fillStyle = rb.s; g.fill(cut([[a - 40, H - 22], [B.hiN + 6, H - 22], [B.hiN + 8, H + 20], [a - 40, H + 20]])); g.restore(); line(cut([[a - 40, H - 19], [0, H - 11, 4], [b + 40, H - 21, 4]], false), r.ink, 1.6);
    if (S < 0.2) return; for (let i = 0; i < 15; i++) line(seg(B.hiN - 4 + i * 6.4, H - 12 - Math.abs(i - 7) * 0.5, B.hiN - 4 + i * 6.4 + fl, H + 7), rb.d, 1.2, 0.7, 0.6);
    crease(a + 8, y + 72, -14, y + 92, 8, 9, r.d, 0.75, r.l); crease(b - 8, y + 72, 14, y + 94, -8, -8, r.d, 0.75, r.l); crease(B.waN - 10, w - 6, -4, w + 14, 8, 9, r.d, 0.75, r.l); crease(B.waF + 11, w - 4, 6, w + 18, -7, -8, r.d, 0.75, r.l); } });
  // the bell of her name
  const bx = -1, by = y + 58, W = ramp("#dfe6f4", { sh: "#4a3a78" }); cel(cut([[bx - 6, by - 21], [bx - 5, by - 30, 3], [bx + 5, by - 30, 3], [bx + 6, by - 21, 3]]), W, { sh: 3, line: 1.6 }); cel(circP(bx, by, 22), W, { sh: 8, dsh: 3, hl: 3, line: 1.8, in: () => { line(seg(bx - 24, by + 1, bx + 24, by + 1, 0, 7), W.d, 2.2, 0.95, 0.9); g.fillStyle = r.sk || r.d; g.fill(circP(bx, by + 10, 3.6)); line(seg(bx, by + 10, bx, by + 24), r.d, 3, 1, 1); } });
  // the collar folded down
  cel(cut([[-34, y - 3], [-27, y - 19, 4], [3, y - 25, 5], [30, y - 19, 5], [38, y - 2, 4], [31, y + 9, 2], [3, y + 15, 7], [-27, y + 10, 7]]), T.collar, { sh: 7, dsh: 3, hl: 3, line: 1.8, in: () => { if (S > 0.3) line(cut([[-29, y + 4], [3, y + 9, 6], [33, y + 3, 6]], false), T.collar.d, 1.4, 0.75, 0.6); } });
};
// the inner side of a collar that stands away from the neck
HEB.dingCollar = (c, B, t, br) => { const cy = B.shY - br - 6, k = c.top.collar; g.fillStyle = k.ink; g.fill(wcut([[-29, cy - 18], [2, cy - 25, 4], [38, cy - 12, 4], [36, cy + 26], [-24, cy + 26]])); g.fillStyle = k.d; g.fill(wcut([[-27, cy - 16], [2, cy - 22, 4], [36, cy - 10, 4], [34, cy + 26], [-22, cy + 26]])); };
// the red thread with three little bells on her right ankle; they never ring
HEB.bells = (c, z) => {
  if (z.near !== FLIP > 0) return; const p = [mixn(z.k[0], z.ft[0], 0.865), mixn(z.k[1], z.ft[1], 0.865)], a = Math.atan2(z.ft[1] - z.k[1], z.ft[0] - z.k[0]) - Math.PI / 2, w = 14.5 * c.B.hs, R = ramp("#e02c48", { sh: "#3a0a34" }), M = ramp("#c3d2ea", { sh: "#3a4488" }), th = seg(-w, -1, w, -2.4, 0, 5.5);
  at(p[0], p[1], a, () => { line(th, R.ink, 6.4, 1, 1.4); line(th, R.b, 4, 1, 1.1); if (S > 0.5) line(seg(-w, -2, w, -3.4, 0, 5.5), R.l, 1.2, 0.8, 0.5); });
  const c0 = Math.cos(a), s0 = Math.sin(a), Pt = (x, y) => [p[0] + x * c0 - y * s0, p[1] + x * s0 + y * c0]; for (const [x, l, r] of [[-w * 0.72, 8, 5.4], [w * 0.74, 7, 5.2], [0.5, 10, 6.4]]) { const q = Pt(x, 1.4 + 2.6 * (1 - (x / w) ** 2)); line(seg(q[0], q[1], q[0], q[1] + l - r * 0.6), R.b, 2, 1, 0.8); cel(circP(q[0], q[1] + l, r), M, { sh: 2.6, hl: 1.6, line: 1.7 }); if (S > 0.4) line(seg(q[0] - r * 0.62, q[1] + l + 1.8, q[0] + r * 0.62, q[1] + l + 1.8, 0, 1.6), M.ink, 1.3, 0.95, 0.6); }
};
Object.assign(CAST, {
  ding_lingdang: {
    name: "ДИН ЛИНДАН", fem: 1, size: 0.965, B: { ...BUILD.slim, shN: -50, shF: 40, shY: -202, waN: -28, waF: 25, waY: -92, hiN: -42, hiF: 38, neckW: 11.5, head: [9, -274], th: 172, sn: 166, aw: [18.5, 16, 12.5], lw: [33, 25, 12], hs: 0.92 }, skin: SKIN("#d49c7c"), seed: 61, jaw: -0.2, fat: 0.2, noear: 1, hair2: "ding", hair: { style: "none", r: ramp("#1d2134") },
    eyes: { iris: "#a5563f", size: 1.11 }, brows: { thick: 1.85, c: "#0c0e1c" }, bounce: 0.8, handwrap: ramp("#dfe6f4", { sh: "#3a4488" }), wrap: ramp("#dfe6f4", { sh: "#3a4488" }),
    top: { k: "ding", hem: -40, r: ramp("#d13350", { sh: "#2a0c3c", sk: 0.42, dk: 0.64 }), under: ramp("#282c43"), belt: ramp("#3a3e5c"), rib: ramp("#8e2340", { sh: "#200a34" }), collar: ramp("#8e2340", { sh: "#200a34", lk: 0.2 }), cuff: ramp("#8e2340", { sh: "#200a34" }), roll: 0.2, loose: 1.2, back2: HEB.dingBack }, cape: HEB.dingCollar,
    bottom: { r: ramp("#3b4166"), tuck: 1, loose: 1.38 }, shoes: { k: "shoe", r: ramp("#2b2f49"), sole: ramp("#dfe6f4"), sock: SKIN("#d49c7c") }, legItem: HEB.bells,
    face2: (c, E, t, { Y, Q, jaw }) => { HEB.farEar(c, Y, Q, jaw); HEB.ear(c.skin, -32 - Y * 1.7, 1 - Q * 0.6, -1, 1); HEB.smile(E, 1.3, 27.5); },
  },
});

// ==================== Чжэн Дунмин ====================
{
  // a ribbon round the locks that fall over the chest (HAIR2.x.fallTie); a paper that sticks out of the right sleeve (slip)
  const L0 = hair2fall, F0 = partF, H0 = partH; partH = function (c, B, z, clean) { if (c.top.bell && HEB.tucked(z) > 0.5) return; H0(c, B, z, clean); };
  hair2fall = function (H_, N) { L0(H_, N); H_.fallTie?.(H_, N); };
  // a wide open sleeve (top.bell: how wide it hangs at the wrist); its edge has the colour of top.cuff
  partF = function (c, B, z, tor, over) {
    const T = c.top, bell = T.bell && !z.bare; if (bell) HEB.bell(c, z); if (c.slip && z.near === FLIP > 0) c.slip(c, B, z); if (!bell) return F0(c, B, z, tor, over);
    const R = z.near ? T.r : far_(T.r), K_ = z.near ? T.cuff || T.r : far_(T.cuff || T.r), q = z.bell, { A, Bb, Pt, Pb, Cm, d, m, h } = q, E = z.E, re = z.re, p = new Path2D(), mouth = new Path2D(), Q = (a, b, k) => [mixn(a[0], b[0], k), mixn(a[1], b[1], k)];
    p.moveTo(...A); { const c1 = Q(A, Pt, 0.5); p.quadraticCurveTo(c1[0] + m[0] * 3, c1[1] + m[1] * 3, ...Pt); } p.quadraticCurveTo(...Cm, ...Pb); { const c2 = Q(Bb, Pb, 0.42); p.quadraticCurveTo(c2[0] - m[0] * 2, c2[1] - m[1] * 2 + h * 0.16, ...Bb); } p.quadraticCurveTo(Bb[0] - d[0] * re * 0.8, Bb[1] - d[1] * re * 0.8, E[0] - d[0] * re, E[1] - d[1] * re); p.quadraticCurveTo(A[0] - d[0] * re * 0.8, A[1] - d[1] * re * 0.8, ...A); mouth.moveTo(...Pt); mouth.quadraticCurveTo(...Cm, ...Pb);
    inkJoin(p, R.ink, 3.8, { x: E[0], y: E[1], R: re * (z.bend > 0.6 ? 1.12 : 1.32), base: [z.U.p], over: over && tor ? tor : null });
    cel(p, R, { sh: 11, dsh: 5, hl: 4, line: 0, in: () => {
      if (S > 0.2) { const F_ = (a, b, k, w) => crease(a[0], a[1], b[0], b[1], k, w, R.d, 0.8, R.l), e = Q(E, Bb, 0.7), sg = m[0] * d[1] - m[1] * d[0] > 0 ? 1 : -1; F_(Q(e, Q(Pt, Pb, 0.75), 0.12), Q(e, Q(Pt, Pb, 0.8), 0.92), 6 * sg, 9); F_(Q(E, Q(Pt, Pb, 0.42), 0.3), Q(E, Q(Pt, Pb, 0.45), 0.9), 4 * sg, 7); if (z.bend > 0.12) { const o = z.F.at(0.02, z.si * re), i = z.F.at(0.28, z.si * re * 0.1); crease(o[0], o[1], i[0], i[1], -4 * z.si, -5 * z.si, R.d, 0.8, R.l); } }
      const cw = T.cuffw || 12; line(mouth, K_.ink, cw + 3, 0.9, 1); line(mouth, K_.b, cw, 1, 1); if (S > 0.4) line(moved(mouth, -d[0] * 2.6, -d[1] * 2.6), K_.l, 1.4, 0.7, 0.5); } });
    if (z.f > 0.42) { const e = new Path2D(), b2 = 12 * z.f, M_ = Q(Pt, Pb, 0.5); e.moveTo(...Pt); e.quadraticCurveTo(...Cm, ...Pb); e.quadraticCurveTo(M_[0] - d[0] * b2, M_[1] - d[1] * b2, ...Pt); g.fillStyle = (T.lining || K_).ink; g.fill(e); line(e, K_.ink, 1.6, 1, 0.8); }
  };
}
Object.assign(HEB, {
  at7: (n, u) => { const x = clamp(u) * (HN - 1), i = Math.min(HN - 2, Math.floor(x)), k = x - i; return [mixn(n[i][0], n[i + 1][0], k), mixn(n[i][1], n[i + 1][1], k), Math.atan2(n[i + 1][1] - n[i][1], n[i + 1][0] - n[i][0])]; },
  move: (L, dx, dy, k = 1) => (L || []).map(([l, n]) => [{ ...l, b: (l.b || 0) * k }, n.map(([x, y]) => [x * k + dx, y + dy])]),
  // a flat ribbon bow on a tail at u of its middle lock
  bow: (n, u, w, r, d = 1) => { const [x, y, a] = HEB.at7(n, u); at(x, y, a - Math.PI / 2, () => { for (const k of [-1, 1]) cel(cut([[0, -2], [k * 13, -9, -3 * k], [k * 15, 3, -2 * k], [0, 3]]), r, { sh: 3, line: 1.5 }); for (const k of [-1, 1]) cel(cut([[-2, 2], [k * 5 - 3, 24 * d, k], [k * 5 + 4, 22 * d, 0], [3, 2]]), r, { sh: 2, line: 1.4 }); cel(cut([[-w, -5], [w, -5, 2], [w, 5], [-w, 5, -2]]), r, { sh: 3, hl: 2, line: 1.6 }); }); },
  // the hands are put into the opposite sleeves (the pose "sleeves"): 0 .. 1
  tucked: (z) => { const d = z.A.d, q = z.near ? 1 : -1; return z.A.t === "tuck" && !z.bare ? clamp((d[0] * q - 0.62) / 0.16) * clamp((d[1] + 0.2) / 0.1) * clamp((0.4 - d[1]) / 0.1) : 0; },
  // the shape of a wide sleeve: A, Bb the elbow, Pt, Pb the ends of its mouth, m the way up across the arm, h how far it hangs
  bell: (c, z) => {
    const w = c.top.bell, d = z.F.d, E = z.E, tu = HEB.tucked(z), ex = tu * (z.near ? 36 : 54), W_ = [mixn(E[0], z.W[0], 0.95) + d[0] * ex, mixn(E[1], z.W[1], 0.95) + d[1] * ex], u = z.near ? 0.55 : -0.55; let m = [d[1], -d[0]]; if (m[0] * u - m[1] < 0) m = [-m[0], -m[1]];
    const v = Math.abs(d[1]), t = window.CAM_T || 0, s_ = Math.sin(t * 2.1 + (z.near ? 0 : 1.7)) * w * 0.05, rc = z.rc * 1.12, h = w * (1 - 0.68 * v * v), ox = -Math.sign(m[0] || u) * w * 0.36 * v * v, Pt = [W_[0] + m[0] * rc, W_[1] + m[1] * rc], Pb = [W_[0] - m[0] * rc + ox + s_ - d[0] * h * 0.16, W_[1] - m[1] * rc + h * (1 - v * v * 0.9)], M_ = [(Pt[0] + Pb[0]) / 2, (Pt[1] + Pb[1]) / 2];
    z.bell = { A: [E[0] + m[0] * z.re, E[1] + m[1] * z.re], Bb: [E[0] - m[0] * z.re, E[1] - m[1] * z.re], Pt, Pb, Cm: [M_[0] + d[0] * 9, M_[1] + d[1] * 9], d, m, h, tu };
  },
  // hair gathered to the tie of a tail: pts is its outline, the top of it is hidden in the hair (no line there); ls: lines of the locks
  gather: (pal, L, R, ls, top = []) => { const p = cut([...L, ...[...R].reverse(), ...top]), a = L[0][1], b = L[L.length - 1][1], gr = g.createLinearGradient(0, a, 0, b); gr.addColorStop(0, pal.base); gr.addColorStop(0.7, pal.dark); g.fillStyle = gr; g.fill(p); g.save(); g.clip(p); for (const [x0, y0, x1, y1, b, w, c] of ls) line(seg(x0, y0, x1, y1, b, 0), pal[c || "line"], w || 1.6, 0.9, 0.6); g.restore(); line(cut(L, false), pal.out, 1.8, 1, 1); line(cut([...R], false), pal.out, 1.8, 1, 1); },
  // the insurance form: a white sheet with lines and a round violet stamp; it comes out of the end of the sleeve
  form: (c, B, z) => {
    const { Pt, Pb, d } = z.bell, W = ramp("#eef2fc", { sh: "#4a4a98", sk: 0.3 }), p = [mixn(Pt[0], Pb[0], 0.74), mixn(Pt[1], Pb[1], 0.74)], a = Math.atan2(d[1], d[0]), q = Math.sign((Pb[0] - Pt[0]) * -d[1] + (Pb[1] - Pt[1]) * d[0]) || 1;
    const tu = z.bell.tu; if (tu > 0.5) { p[0] = Pb[0] - d[0] * 16; p[1] = Pb[1] - 2; }
    at(p[0], p[1], tu > 0.5 ? Math.PI / 2 - 0.2 * Math.sign(d[0]) : a + 0.12 * q, () => { const h = (k) => k * q; cel(cut([[-22, h(-20)], [35, h(-22), 1], [38, h(17), 0], [-22, h(18), 2]]), W, { sh: 5, line: 1.7 }); if (S > 0.3) for (let i = 0; i < 4; i++) line(seg(8, h(-15 + i * 7), 31 - (i > 1 ? 13 : 0), h(-16 + i * 7)), "#8d97c4", 1.6, 0.8, 0.6); const o = circP(24, h(6), 9); g.fillStyle = "rgba(138,60,206,.28)"; g.fill(o); line(o, "#8a3cce", 3, 0.95, 1.1); if (S > 0.3) line(seg(19, h(6), 29, h(6)), "#8a3cce", 2, 0.95, 0.7); });
  },
  // a round of the brocade
  medal: (x, y, r, col, al = 0.5) => { if (S < 0.42) return; const p = wcirc(x, y, r); line(p, col, 1.7, al, 0.6); line(wcirc(x, y, r * 0.62), col, 1.2, al, 0.5); for (let i = 0; i < 4; i++) { const a = i * TAU / 4 + 0.4; line(wseg(x + Math.cos(a) * r * 0.1, y + Math.sin(a) * r * 0.1, x + Math.cos(a) * r * 0.56, y + Math.sin(a) * r * 0.56, 2, 1), col, 1.4, al, 0.5); } },
});
Object.assign(HAIR2, {
  zheng: {
    pal: { out: "#0c0719", line: "#140b26", deep: "#1f1338", dark: "#2b1b4e", base: "#3a2568", mid: "#573993", hi: "#8763cf", spec: "#cdbcf6" },
    cap: [[33.5, -19], [36, -34], [27, -48], [7, -55], [-18, -55], [-39, -45], [-49, -26], [-49, -4], [-45, 18], [-38, 34], [-28, 36], [-25, 22], [-27, 4], [-24, -14], [-8, -24], [12, -27]],
    locks: {
      back: [{ p: [[-34, 4], [-46, 20], [-47, 36], [-41, 52]], w: 24, b: 0.5 }, { p: [[-26, 16], [-36, 34], [-37, 46], [-31, 58]], w: 24, b: 0.4 }, { p: [[-38, -4], [-54, 14], [-58, 30], [-66, 42]], w: 12, b: 0.4, l: 1.4 }],
      crown: [
        { p: [[-36, -40], [-50, -46], [-58, -44], [-66, -36]], w: 8, b: 0.4, h: 0, l: 1.6 }, { p: [[-12, -50], [-20, -62], [-31, -66], [-43, -63]], w: 9, b: 0.4, h: 0, l: 1.7 }, { p: [[12, -50], [11, -62], [4, -69], [-7, -71]], w: 8, b: 0.4, h: 0, l: 1.7 },
        { p: [[-30, -24], [-52, -12], [-54, 12], [-41, 34]], w: 26, b: 0.7, h: 0.9 }, { p: [[-14, -34], [-46, -38], [-57, -10], [-49, 22]], w: 27, b: 0.7, h: 0.9 }, { p: [[4, -40], [-26, -56], [-50, -42], [-57, -8]], w: 28, b: 0.7, h: 1 }, { p: [[20, -38], [2, -58], [-24, -62], [-46, -46]], w: 26, b: 0.7, h: 1 }, { p: [[27, -31], [34, -42], [26, -52], [9, -58]], w: 14, b: -0.6, h: 0.7 }],
      side: [{ p: [[-20, -26], [-36, -14], [-42, 8], [-37, 32]], w: 20, b: 0.6, h: 0.8 }, { p: [[-24, 6], [-32, 24], [-29, 42], [-34, 60]], w: 9, b: 0.4, h: 0.3, l: 1.4 }],
      bangs: [{ p: [[8, -34], [-14, -28], [-26, -6], [-26, 24]], w: 17, b: 0.6, h: 0.8 }, { p: [[22, -32], [33, -24], [39, -7], [38, 17]], w: 12, b: -0.6, h: 0.6 }, { p: [[14, -36], [-4, -31], [-17, -13], [-15, 7]], w: 16, b: 0.6, h: 1 }, { p: [[17, -35], [22, -25], [25, -14], [22, -2]], w: 8, b: -0.4, h: 0.4, l: 1.3 }],
      fall: [{ p: [[-36, 40], [-46, 78], [-46, 122], [-34, 168]], w: 17, b: 0.5, h: 0.7 }, { p: [[-32, 42], [-34, 84], [-28, 128], [-26, 184]], w: 19, b: 0.4, h: 0.9 }, { p: [[-28, 42], [-24, 80], [-16, 116], [-14, 154]], w: 14, b: -0.4, h: 0.6 }, { p: [[-34, 48], [-38, 90], [-38, 130], [-48, 156]], w: 8, b: 0.4, h: 0, l: 1.4 }],
    },
    feel: { back: [5, 1.8, 0.5, 0.15], crown: [6, 2.2, 0.5, 0.08], side: [5.6, 1.9, 0.46, 0.13], bangs: [6, 2.1, 0.46, 0.12], fall: [4.2, 1.25, 0.44, 0.17] },
    fallTie: (H_, N) => { const n = N.fall[1][1], [x, y] = HEB.at7(n, 0.17); HEB.gather(H_.pal, [[-51, 16], [-49, 36, 2], [x - 9, y, 3]], [[-25, 20], [-24, 40, -2], [x + 9, y, -3]], [[-47, -2, x - 4, y, 6, 1.6], [-43, 0, x - 1, y, 5, 3, "mid"], [-37, -6, x + 1, y, 3, 1.6], [-33, 0, x + 4, y, 2, 2.6, "mid"], [-29, 0, x + 6, y, 0, 1.6]], [[-25, 20], [-27, 2, 1], [-31, 19, 1], [-35, -5, 1], [-39, 18, 1], [-44, -4, 1], [-47, 17, 1]]); HEB.bow(n, 0.18, 9.5, HEB.zr.rib, 0.8); },
    behind: (c, H_, N) => {
      const pal = H_.pal, cx = -3, cr = N.crown || [], fl = [cr[0], cr[2], ...HEB.mir(cr.slice(1, 2), cx)]; layerOf(N.back.slice(2), pal, 0); layerOf(HEB.mir(N.back.slice(2), cx), pal, 0); for (const [l, n] of fl) lockOutline(l, n, pal);
      const F = HEB.move(N.fall, 30, 4); layerOf(F, pal, 0); HEB.gather(pal, [[-24, 34], [-11, 60, 3]], [[19, 34], [5, 60, -3]], []);
      const m = spl([[-53, -8], [-44, -42], [-10, -58], [26, -52], [44, -22], [45, 6], [31, 32], [8, 52], [-14, 52], [-35, 36], [-50, 16]]); line(m, pal.out, 1.8, 1, 1.2); g.fillStyle = pal.dark; g.fill(m); for (const [l, n] of fl) lockBody(l, n, pal, 0);
      const mk = (x, y, xm, ym, x1, w, b) => [{ w, b, h: 0.9 }, restNodes([[x, y], [mixn(x, xm, 0.62), mixn(y, ym, 0.5)], [xm, ym], [x1, 62]])]; g.save(); { const k = new Path2D(m); k.addPath(cut([[-26, 30], [22, 30], [7, 66], [-13, 66]])); g.clip(k); } layerOf([mk(-39, -40, -47, 18, -11, 24, 0.6), mk(32, -44, 41, 16, 6, 24, -0.6), mk(-31, -48, -39, 14, -9, 24, 0.6), mk(24, -50, 33, 12, 4, 24, -0.6), mk(-22, -54, -30, 12, -7, 24, 0.5), mk(16, -56, 24, 10, 2, 24, -0.5), mk(-13, -58, -20, 10, -5, 22, 0.4), mk(8, -60, 14, 8, 0, 22, -0.4), mk(-4, -60, -8, 8, -3, 20, 0.4), mk(1, -60, 3, 10, -2, 18, -0.3)], pal, 0); g.restore();
      HEB.bow(F[1][1], 0.13, 10, HEB.zr.rib, 0.9);
    },
  },
});
HEB.zr = { rib: ramp("#a8b4e0", { sh: "#3a3488" }) };
// the lining of the robe: seen between its halves, behind the legs
HEB.zhengIn = (c, B, t, br, sw) => { const T = c.top, H = T.hem, f_ = (i, k = 1) => sw(i, 3.4 * k), r = T.lining; g.fillStyle = r.b; const p = wcut([[B.hiN, -20], [B.hiN - 18, 90, 3], [B.hiN - 34 + f_(2), H - 6, 2], [B.hiF + 26 + f_(7), H - 8, -6], [B.hiF + 14, 90, 2], [B.hiF, -20, 2]]); g.fill(p); line(p, r.ink, 2); };
Object.assign(TOP, {
  // a silk dressing gown over a dear shirt: a shawl collar, a thin sash, wide sleeves
  zheng: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, tr = T.trim, u = T.under, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 3.4 * k), rf = { ...r, b: mixc(r.b, r.s, 0.30) };
    // the shirt
    const sh = cut([[-16, y - 14], [26, y - 12], [b * 0.8, y + 12], [B.waF - 6, w - 10], [B.waF - 8, w + 34], [B.waN + 8, w + 34], [B.waN + 8, w - 10], [a * 0.7, y + 12]]); cel(sh, u, { sh: 12, dsh: 5, line: 1.6, in: () => { if (S < 0.2) return; for (const x of [-9, 0, 19, 27]) line(cut([[x, y + 4], [x * 1.05 + 1, w + 30, x < 8 ? 3 : -3]], false), u.s, 1.5, 0.8, 0.6); } });
    line(cut([[8, y - 6], [10, w + 30, -2]], false), u.d, 2, 0.9, 0.8); for (let i = 0; i < 4; i++) cel(circP(9.4, y + 24 + i * 25, 3.2), HEB.zr.rib, { sh: 1.4, hl: 1, line: 1.2 });
    // the near half of the robe
    const nh = cut([[-20, y - 13], [a - 2, y + 4, -8], [a - 7, y + 52, -3], [B.waN - 10, w + 2, 2], [B.hiN - 12, 14, 0], [B.hiN - 26 + f_(1, 0.6), 130, 3], [B.hiN - 42 + f_(2), H, 2], [B.hiN - 4 + f_(3), H + 12, -5], [-16 + f_(4), H + 4, 4], [-14 + f_(4, 0.6), 120, 3], [6, w + 26, 3], [10, w - 4, 0], [-14, y + 44, 3]]); TORSO = [nh];
    cel(nh, r, { sh: 17, dsh: 7, hl: 8, line: 2, in: () => { for (const [x, yy, R] of [[a + 12, y + 92, 12], [B.hiN + 2, 46, 13], [B.hiN - 6, 128, 13], [B.hiN + 16, 176, 12], [B.hiN - 12, 214, 13]]) HEB.medal(x, yy, R, r.h); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.78, r.h); F(a - 2, y + 60, -22, y + 92, 9, 11); F(B.waN - 8, w - 16, -8, w + 2, 9, 10); F(B.waN - 4, w + 30, B.hiN - 22 + f_(2, 0.7), 190, 7, 13); F(-12, w + 34, -26 + f_(3, 0.8), H - 6, 7, 11); } });
    // the far half lies over it
    const fh = cut([[27, y - 12], [b + 3, y + 4, -7], [b + 6, y + 52, -3], [B.waF + 11, w + 2, -2], [B.hiF + 12, 14, 0], [B.hiF + 22 + f_(8, 0.6), 130, -3], [B.hiF + 36 + f_(7), H - 2, -2], [B.hiF + 4 + f_(6), H + 10, 5], [24 + f_(5), H, -4], [18 + f_(5, 0.6), 120, -3], [-12, w + 24, -3], [-8, w - 6, 0], [30, y + 40, -2]]); TORSO.push(fh);
    cel(fh, rf, { sh: 15, dsh: 6, hl: 4, line: 2, in: () => { for (const [x, yy, R] of [[b - 6, y + 92, 12], [B.hiF - 6, 40, 13], [B.hiF + 6, 120, 13], [B.hiF - 8, 190, 12]]) HEB.medal(x, yy, R, r.h, 0.4); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.78, r.l); F(b, y + 60, 34, y + 90, -8, -9); F(B.waF + 8, w - 16, 22, w - 2, -8, -9); F(B.waF, w + 34, B.hiF + 16 + f_(7, 0.7), 190, -7, -13); F(6, w + 32, 34 + f_(6, 0.8), H - 6, -7, -11); } });
    // edges of the halves under the sash
    line(cut([[6, w + 30], [-13 + f_(4, 0.6), 120, -3], [-15 + f_(4), H, -3]], false), tr.b, 5, 1, 0.9); line(cut([[-10, w + 30], [19 + f_(5, 0.6), 120, 3], [25 + f_(5), H - 3, 3]], false), tr.b, 6, 1, 0.9);
    // the sash, its ends hang
    const sa = T.sash, kx = -10, ky = w + 12; cel(cut([[B.waN - 11, w + 2], [B.waF + 12, w - 1, -8], [B.waF + 12, w + 19, 0], [B.waN - 11, w + 24, 9]]), sa, { sh: 6, dsh: 3, hl: 3, line: 1.8, in: () => { if (S > 0.25) line(seg(B.waN - 11, w + 13, B.waF + 12, w + 9, 0, 9), sa.d, 1.7, 0.8, 0.6); } });
    for (const [x1, y1, k, i] of [[-14, 96, 5, 1], [4, 118, -4, 2]]) { const e = f_(i, 0.8); cel(cut([[kx - 6, ky + 4], [kx + x1 - 7 + e, ky + y1, k], [kx + x1 + 6 + e, ky + y1 + 3, 0], [kx + 6, ky + 4, -k]]), sa, { sh: 4, hl: 2, line: 1.6 }); const tx = kx + x1 + e, ty = ky + y1; cel(cut([[tx - 6, ty], [tx + 5, ty + 2], [tx + 7 + e * 0.3, ty + 22, 2], [tx - 8 + e * 0.3, ty + 20, 2]]), HEB.zr.rib, { sh: 3, line: 1.5, in: () => { if (S > 0.4) for (const q of [-3, 1, 4]) line(seg(tx + q, ty + 5, tx + q * 1.2 + e * 0.3, ty + 21), HEB.zr.rib.d, 1.1, 0.8, 0.5); } }); }
    for (const k of [-1, 1]) cel(cut([[kx, ky - 3], [kx + k * 17, ky - 12, -4 * k], [kx + k * 20, ky + 5, -3 * k], [kx, ky + 5]]), sa, { sh: 4, hl: 2, line: 1.6 }); cel(spl([[kx - 7, ky - 7], [kx + 6, ky - 7], [kx + 7, ky + 6], [kx - 6, ky + 8]]), sa, { sh: 4, hl: 2, line: 1.6 });
    // the shawl collar, the far side
    cel(spl([[22, y - 18, 1], [36, y - 8], [46, y + 18], [44, y + 48], [27, y + 88], [1, w + 1, 1], [-5, w - 6, 1], [15, y + 66], [26, y + 26], [27, y + 2]]), { ...tr, b: mixc(tr.b, tr.s, 0.3) }, { sh: 8, hl: 3, line: 1.8 });
  },
  zhengFront: (c, B, t, br) => {
    const T = c.top, tr = T.trim, u = T.under, y = B.shY - br, w = B.waY; cel(cut([[-15, y + 2], [-15, y - 17, 3], [-4, y - 12, 1], [8, y + 8, 0], [2, y + 20, 0]]), u, { sh: 5, line: 1.6 }); cel(cut([[31, y], [28, y - 15, -3], [20, y - 11, -1], [9, y + 8, 0], [16, y + 20, 0]]), { ...u, b: mixc(u.b, u.s, 0.4) }, { sh: 5, line: 1.6 });
    cel(spl([[-20, y - 20, 1], [-34, y - 11], [-45, y + 14], [-44, y + 46], [-25, y + 88], [5, w - 1, 1], [12, w - 8, 1], [-9, y + 64], [-19, y + 24], [-18, y - 4]]), tr, { sh: 9, dsh: 4, hl: 5, line: 1.8, in: () => { if (S > 0.3) line(spl([[-37, y - 2], [-40, y + 20], [-38, y + 48], [-20, y + 86], [2, w - 9]], false), tr.l, 1.6, 0.8, 0.6); } });
  },
});
HEB.zhengBack = (c, B, t, br, sw) => {
  const T = c.top, r = T.r, tr = T.trim, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 3.4 * k), sa = T.sash;
  const p = cut([[-10, y - 14], [a - 2, y + 4, -8], [a - 7, y + 52, -3], [B.waN - 10, w + 2, 2], [B.hiN - 12, 14, 0], [B.hiN - 26 + f_(1, 0.6), 130, 3], [B.hiN - 42 + f_(2), H, 2], [B.hiN * 0.45 + f_(3), H + 12, -6], [4 + f_(4), H + 4, 5], [B.hiF * 0.55 + f_(5), H + 12, -6], [B.hiF + 38 + f_(7), H, 5], [B.hiF + 22 + f_(8, 0.6), 130, 2], [B.hiF + 12, 14, 3], [B.waF + 11, w + 2, 0], [b + 6, y + 52, 2], [b + 3, y + 4, -3], [20, y - 13, -8]]); TORSO = [p];
  cel(p, r, { sh: 18, dsh: 8, hl: 7, line: 2, in: () => { for (const [x, yy, R] of [[-2, y + 66, 24], [B.hiN + 8, 40, 13], [B.hiF - 10, 60, 13], [0, 96, 13], [B.hiN - 4, 150, 13], [B.hiF + 6, 160, 13], [2, 206, 13]]) HEB.medal(x, yy, R, r.h); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.78, r.h); F(a + 4, y + 62, -18, y + 92, 9, 11); F(b - 4, y + 62, 20, y + 94, -8, -10); F(B.waN - 4, w - 12, 0, w + 2, 9, 10); F(-26, w + 32, -40 + f_(3, 0.8), H - 4, 7, 12); F(2, w + 34, 4 + f_(4, 0.8), H - 4, 5, 10); F(28, w + 32, 40 + f_(5, 0.8), H - 4, -7, -12); } });
  cel(cut([[B.waN - 11, w + 2], [B.waF + 12, w + 2, 6], [B.waF + 12, w + 22, 0], [B.waN - 11, w + 22, -6]]), sa, { sh: 6, dsh: 3, hl: 3, line: 1.8 });
  cel(spl([[-38, y - 1], [-29, y - 16], [3, y - 24], [34, y - 15], [43, y + 1], [34, y + 17], [3, y + 27], [-29, y + 18]]), tr, { sh: 9, dsh: 4, hl: 4, line: 1.8 });
};
Object.assign(CAST, {
  zheng_dongming: {
    name: "ЧЖЭН ДУНМИН", size: 1.045, B: { ...BUILD.lean, shN: -60, shF: 50, shY: -200, waN: -50, waF: 48, waY: -78, hiN: -49, hiF: 46, neckW: 16.5, head: [10, -271], th: 166, sn: 160, aw: [22.5, 19, 14.5], lw: [35, 25, 18] }, skin: SKIN("#f3d3c4"), seed: 71, jaw: 0.4, fat: 0.42, chin: 0.4, hair2: "zheng", hair: { style: "none", r: ramp("#3a2568") },
    eyes: { iris: "#9a78e0", size: 1.12, tilt: -0.07 }, brows: { thick: 0.95, c: "#2a1a4c", y: -8.5 }, temper: HEB.temper(0.8, 1.1), slip: HEB.form,
    top: { k: "zheng", hem: 252, long: 1, r: ramp("#8a5fcf", { sh: "#2a1258", sk: 0.42, dk: 0.64, lk: 0.3 }), trim: ramp("#4a3192", { sh: "#170a3c", lk: 0.3 }), sash: ramp("#33246c", { sh: "#120830", lk: 0.3 }), cuff: ramp("#4a3192", { sh: "#170a3c" }), under: ramp("#e9e8f8", { sh: "#4a4498", sk: 0.32 }), lining: ramp("#2b1a56", { sh: "#120830" }), loose: 1.34, bell: 58, back2: HEB.zhengBack }, cape: HEB.zhengIn,
    bottom: { r: ramp("#45406e") , loose: 1.12 }, shoes: { k: "shoe", r: ramp("#3a2a78", { sh: "#120830" }), sole: ramp("#c9d2ee"), sock: ramp("#e4e6f6") },
    face2: (c, E, t, { Y, Q }) => {
      const o = E.open ?? 0.86; if (!E.arc && o > 0.12) { E.open = o > 1.05 ? o * 0.86 : o * 0.62; E.low = Math.max(E.low || 0, 0.22); }
      const sk = c.skin; for (const [x, y, k, kx] of [[1.5, 8.5, 1, 4.2], [27, 8, 0.72, 3.2]]) at(x + Y * kx, y + Q * 3.2, 0, () => { g.fillStyle = rgba(sk.s, 0.5); g.fill(spl([[-10 * k, 5], [0, 7], [10 * k, 5.4], [7 * k, 10], [-1 * k, 11.6], [-8 * k, 9.4]])); if (S > 0.4) line(seg(-9 * k, 9.4, 8 * k, 9.6, 0, 2.6), sk.d, 1.3, 0.5, 0.6); });
      const m = E.m || {}; if ((m.c || 0) > 1.4 && S > 0.3) { const w = m.w || 13; for (const [x, k] of [[17 - w * 0.62 - 5, -1], [17 + w * 0.4 + 3, 1]]) line(seg(x + Y * 4.3, 30.4 + Q * 3.2, x + Y * 4.3, 35 + Q * 3.2, 2 * k, 0), sk.d, 2.6, 0.85, 0.8); }
    },
  },
});

// ==================== профессор Се ====================
Object.assign(HEB, {
  // scales of the wave pattern: rows of arcs between x0 and x1, the lowest one at y1
  waves: (x0, x1, y1, n, r, col, al) => { const K = S > 0.55 ? [1, 0.68, 0.36] : [1, 0.5], A = [[-0.98, -0.34], [-0.72, -0.72], [0, -1.03], [0.72, -0.72], [0.98, -0.34]]; for (let j = n - 1; j >= 0; j--) { const y = y1 - j * r * 0.62, a = al * (1 - j / n * 0.75); for (let x = x0 + (j % 2 ? r : 0); x < x1; x += r * 2) for (const k of K) line(wspl(A.map(([p, q]) => [x + p * r * k, y + q * r * k]), false), col, 2.1, a, 0.6); } },
  // a mane from behind: the same locks on both sides, combed down in the middle. o: { cx, skull, mid: [[x, y, xm, ym, x1, y1, w, b], ...] }
  mane: (c, N, pal, o) => {
    const cx = o.cx ?? -3, both = (L) => [...(L || []), ...HEB.mir(L || [], cx)], mk = ([x, y, xm, ym, x1, y1, w, b]) => [{ w, b, h: 0.9 }, restNodes([[x, y], [mixn(x, xm, 0.6), mixn(y, ym, 0.5)], [xm, ym], [x1, y1]])];
    layerOf(both(N.back), pal, 0); layerOf(both(N.low), pal, 0); layerOf(both(o.side ? N.side : []), pal, 0); const cr = both(o.crown ? o.crown(N.crown) : N.crown), md = (o.mid || []).map(mk); for (const [l, n] of [...cr, ...md]) lockOutline(l, n, pal); const m = spl(o.skull); line(m, pal.out, 1.8, 1, 1.2); g.fillStyle = pal.dark; g.fill(m); for (const [l, n] of [...md, ...cr]) lockBody(l, n, pal, 0);
  },
  // the edge of one half of an open mantle: a band with a light line
  band: (L, tr, w) => { const p = wspl(L, false); line(p, tr.ink, w + 4, 1, 1); line(p, tr.b, w, 1, 1); if (S > 0.3) line(p, tr.l, 1.6, 0.8, 0.6); },
  // the skin of the neck between the leaves of a collar (it hides the upper edge of the clothes)
  neck: (c, y, x = 6, w = 15) => { g.fillStyle = c.skin.s; g.fill(wcut([[x - w, y - 17], [x + w, y - 17], [x + w * 0.8, y - 5], [x + 1, y + 6], [x - w * 0.85, y - 5]])); },
  // an old face: hollow cheeks, folds by the mouth, crow's feet, a fold of the neck. k: how old
  old: (c, Y, Q, jaw, k) => { const sk = c.skin, x = Y * 3.6, y = Q * 2.8; g.save(); g.clip(HEB.face(c, Y, Q, jaw)); g.fillStyle = rgba(sk.s, 0.6 * k); g.fill(spl([[-22 + x, 18 + y], [-12 + x, 25 + y], [-3 + x, 40 + y + jaw * 0.6], [-12 + x, 38 + y + jaw * 0.6], [-24 + x, 28 + y]])); g.fill(spl([[33 + x * 0.8, 24 + y], [37 + x * 0.8, 22 + y], [35 + x * 0.8, 38 + y + jaw * 0.5], [30.5 + x * 0.8, 38 + y + jaw * 0.5]])); if (S > 0.28) for (const q of [[17.5, 24, 3.5, 38, -4, -1, 1.9], [29, 25, 31.5, 36, 2.6, 0, 1.7], [-17, 6, -27, 1, 0, -1, 1.4], [-17, 9, -28, 9, 0, 0.6, 1.4], [-16, 12, -26, 17, 0, 1, 1.4], [-10, -23, 24, -25, 0, -3, 1.6], [-7, -29, 21, -31, 0, -3, 1.4], [11, 44, 20, 44, 0, 2, 1.5]]) line(seg(q[0] + x, q[1] + y + (q[1] > 30 ? jaw : 0), q[2] + x, q[3] + y + (q[3] > 30 ? jaw * 0.8 : 0), q[4], q[5]), sk.d, q[6], 0.62 * k, 0.7); g.restore(); },
  // one scale of the wave pattern, large
  wave: (x, y, r, tr, li) => { const A = [[-1, 0], [-0.86, -0.5], [-0.5, -0.86], [0, -1], [0.5, -0.86], [0.86, -0.5], [1, 0]]; for (const [w, c] of [[5.4, tr.ink], [3.2, li]]) for (const k of [1, 0.7, 0.4]) line(wspl(A.map(([p, q]) => [x + p * r * k, y + q * r * k]), false), c, w, 1, 0.9); },
});
Object.assign(HAIR2, {
  xie: {
    pal: { out: "#0d101d", line: "#262c42", deep: "#414c6a", dark: "#5f6d8c", base: "#8796b5", mid: "#b4c2dc", hi: "#e2ebfa", spec: "#ffffff" },
    cap: [[31, -30], [30, -41], [22, -50], [5, -56], [-18, -55], [-39, -45], [-48, -26], [-48, -4], [-42, 14], [-34, 20], [-31, 8], [-30, -6], [-26, -20], [-14, -32], [8, -37]],
    locks: {
      back: [{ p: [[-34, 2], [-58, 22], [-70, 44], [-90, 60]], w: 27, b: 0.5 }, { p: [[-32, 10], [-46, 38], [-54, 60], [-70, 80]], w: 25, b: 0.45 }, { p: [[-26, 14], [-32, 42], [-32, 64], [-42, 88]], w: 22, b: 0.35 }],
      crown: [
        { p: [[29, -35], [42, -50], [46, -64], [43, -80]], w: 11, b: 0.4, h: 0.3, l: 1.4 }, { p: [[-18, -46], [-32, -76], [-44, -93], [-63, -108]], w: 11, b: 0.4, h: 0, l: 1.5 }, { p: [[6, -48], [4, -74], [-4, -92], [-18, -108]], w: 11, b: 0.3, h: 0, l: 1.5 },
        { p: [[-32, -14], [-62, -14], [-82, -2], [-102, 14]], w: 28, b: 0.6, h: 0.8 }, { p: [[-26, -28], [-56, -40], [-80, -40], [-104, -30]], w: 30, b: 0.6, h: 0.9 }, { p: [[-16, -38], [-42, -60], [-66, -70], [-92, -71]], w: 30, b: 0.6, h: 1 }, { p: [[-2, -42], [-18, -69], [-38, -86], [-62, -95]], w: 28, b: 0.55, h: 1 }, { p: [[12, -42], [6, -68], [-9, -88], [-30, -101]], w: 26, b: 0.5, h: 1 }, { p: [[24, -37], [28, -60], [19, -78], [2, -93]], w: 21, b: 0.5, h: 0.9 }],
      low: [{ p: [[-28, -10], [-56, 4], [-74, 24], [-94, 40]], w: 28, b: 0.6, h: 0.8 }],
      side: [{ p: [[-25, -20], [-40, 0], [-48, 20], [-64, 35]], w: 19, b: 0.5, h: 0.7 }, { p: [[-24, -8], [-32, 12], [-34, 28], [-45, 44]], w: 14, b: 0.45, h: 0.6 }],
      bangs: [{ p: [[16, -47], [27, -42], [35, -32], [38, -17]], w: 8, b: -0.5, h: 0.3, l: 1.3 }, { p: [[2, -46], [-10, -39], [-17, -29], [-17, -15]], w: 9, b: 0.5, h: 0.5, l: 1.2 }, { p: [[12, -46], [14, -38], [13, -30], [9, -22]], w: 6, b: 0.4, h: 0.3, l: 1.3 }],
    },
    feel: { back: [5.4, 1.7, 0.46, 0.17], crown: [6.2, 2.1, 0.46, 0.12], low: [5.8, 1.9, 0.46, 0.15], side: [6, 2, 0.46, 0.15], bangs: [6.5, 2.2, 0.46, 0.13] },
    behind: (c, H_, N) => HEB.mane(c, N, H_.pal, { cx: -3, side: 1, skull: [[-48, -8], [-38, -42], [-4, -56], [30, -44], [42, -10], [38, 24], [20, 46], [-4, 52], [-28, 46], [-44, 22]], mid: [[-20, -30, -34, 20, -52, 70, 26, 0.5], [14, -32, 28, 20, 46, 72, 26, -0.5], [-8, -34, -16, 26, -24, 84, 26, 0.4], [6, -36, 10, 24, 16, 80, 26, -0.4], [-2, -34, -4, 24, -6, 88, 22, 0.3]] }),
  },
});
// round glasses; a screen is always reflected in them. w.r the frame, w.c the light of the screen
WEAR.glasses_xie = (c, w, t, sway, o) => {
  const Y = o.Y || 0, R = w.r, C = w.c || "#7df0ff", x2 = 27.6 - Y * 0.6, k2 = 1 - 0.13 * Math.max(0, Y) - 0.05 * Math.min(0, Y);
  line(seg(-13, 6, -37, 1, 0, -2), R.ink, 5, 1, 1); line(seg(-13, 6, -37, 1, 0, -2), R.b, 2.6, 1, 0.8);
  const lens = (x, y, a, b, i) => {
    const p = new Path2D(); p.ellipse(x, y, a, b, 0, 0, TAU); g.save(); g.clip(p); g.fillStyle = "rgba(24,70,120,.30)"; g.fillRect(x - a, y - b, a * 2, b * 2);
    // the screen: a bright leaning window with running lines
    const X = (u, v) => [x + u * a, y + v * b], q = cut([X(-0.86, -0.92), X(0.78, -1), X(0.70, 0.34), X(-0.92, 0.42)]); g.save(); g.globalCompositeOperation = "lighter"; g.fillStyle = rgba(C, 0.50 + 0.05 * Math.sin(t * 9 + i)); g.fill(q); g.restore(); g.clip(q);
    if (S > 0.34) { const sc = (t * 0.55) % 1; for (let j = -1; j < 6; j++) { const v = -0.86 + (j + 1 - sc) * 0.25, n = Math.floor(t * 0.55) + j, l = 0.35 + 1.0 * hash(n * 3.7 + i); line(seg(...X(-0.70, v), ...X(-0.70 + l, v - 0.03)), "#0b4a78", 1.9, 0.62, 0.6); } } g.restore();
    g.save(); g.clip(p); g.fillStyle = "rgba(255,255,255,.72)"; g.fill(cut([X(0.18, -1.05), X(0.5, -1.05), X(0.06, 1.05), X(-0.26, 1.05)].map((z, j) => (j % 2 ? z : z)))); g.globalAlpha = 1; g.restore();
    line(p, R.ink, 5.2, 1, 1.5); line(p, R.b, 2.7, 1, 0.9); if (S > 0.4) { const h = new Path2D(); h.ellipse(x, y, a, b, 0, Math.PI * 1.05, Math.PI * 1.6); line(h, R.h, 1.6, 0.95, 0.6); }
  };
  lens(x2, 8.4, 10.4 * k2, 13.4, 5); lens(1.2, 9, 14.4, 14, 0); line(seg(15, 6.4, x2 - 9.6 * k2, 6, 0, -3.4), R.ink, 5, 1, 1.2); line(seg(15, 6.4, x2 - 9.6 * k2, 6, 0, -3.4), R.b, 2.6, 1, 0.8);
};
HEB.xieIn = (c, B, t, br, sw) => { const T = c.top, H = T.hem, f_ = (i, k = 1) => sw(i, 3.6 * k), r = T.lining, y = B.shY - br; const p = wcut([[B.shN + 10, y + 6], [B.waN - 8, B.waY], [B.hiN - 20, 40, 2], [B.hiN - 42, 170, 2], [B.hiN - 52 + f_(2), H - 6, 2], [B.hiF + 50 + f_(7), H - 8, -8], [B.hiF + 40, 170, 2], [B.hiF + 20, 40, 2], [B.waF + 10, B.waY, 0], [B.shF - 6, y + 6]]); g.fillStyle = r.b; g.fill(p); line(p, r.ink, 2); g.save(); g.clip(p); if (S > 0.2) for (const [x, k] of [[-0.5, 8], [0.1, 6], [0.6, -8]]) wcrease(B.hiF * x, 0, B.hiF * x * 1.8 + f_(4, 0.8), H, k, k * 1.3, r.d, 0.8, r.l); g.restore(); };
Object.assign(TOP, {
  // a professor's mantle thrown open over a vest: waves run along its hem
  xie: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, tr = T.trim, u = T.under, v = T.vest, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 3.6 * k), rf = { ...r, b: mixc(r.b, r.s, 0.30) };
    // the shirt and the vest
    const vs = cut([[-14, y - 10], [24, y - 10], [b - 4, y + 18], [B.waF + 3, w], [B.hiF + 1, -16, -2], [12, 4, 2], [-2, 5, 2], [B.hiN, -14, 2], [B.waN - 3, w, -2], [a + 8, y + 18]]); cel(vs, v, { sh: 12, dsh: 5, line: 1.7, in: () => {
      g.fillStyle = u.b; g.fill(cut([[-18, y - 16], [30, y - 16], [25, y + 14, 0], [9, y + 58, -2], [-13, y + 14, -2]])); g.fillStyle = u.s; g.fill(cut([[8, y - 16], [30, y - 16], [25, y + 14, 0], [10, y + 56, -2], [16, y + 12, 0]])); line(cut([[-13, y + 13], [9, y + 57, 2], [25, y + 13, 2]], false), v.l, 2, 0.8, 0.7); line(seg(9, y + 58, 9, 4), v.d, 2, 0.9, 0.8);
      if (S < 0.2) return; crease(-24, w - 18, 4, w - 6, 8, 7, v.d, 0.8, v.l); crease(26, w - 14, 12, w - 4, -6, -6, v.d, 0.8, v.l); } });
    HEB.neck(c, y); for (let i = 0; i < 4; i++) cel(circP(3, y + 74 + i * 24, 3.6), T.metal, { sh: 1.6, hl: 1, line: 1.2 });
    // the far half of the mantle
    const fh = cut([[24, y - 13], [b + 3, y + 3, -7], [b + 8, y + 54, -3], [B.waF + 17, w + 8, -2], [B.hiF + 25, 30, 0], [B.hiF + 42 + f_(8, 0.6), 170, -3], [B.hiF + 58 + f_(7), H + 2, -2], [B.hiF + 20 + f_(6), H + 13, 6], [B.hiF - 12 + f_(5), H + 2, -4], [B.hiF - 14 + f_(5, 0.6), 150, 2], [B.waF - 5, w + 24, 2], [34, y + 56, -2]]); TORSO = [fh];
    cel(fh, rf, { sh: 14, dsh: 6, hl: 4, line: 2, in: () => { HEB.waves(B.hiF - 40, B.hiF + 90, H + 4, 5, 22, r.h, 0.62); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.78, r.l); F(b + 2, y + 60, 38, y + 88, -8, -9); F(B.waF + 12, w - 6, B.waF, w + 18, -5, -8); F(B.hiF + 6, 10, B.hiF + 26 + f_(7, 0.7), 210, -7, -13); } });
    HEB.band([[27, y - 8], [34, y + 56, 2], [B.waF - 4, w + 24, 2], [B.hiF - 13 + f_(5, 0.6), 150, -2], [B.hiF - 11 + f_(5), H, -2]], { ...tr, b: mixc(tr.b, tr.s, 0.3) }, 11);
    // the near half
    const nh = cut([[-17, y - 14], [a - 3, y + 3, -8], [a - 9, y + 56, -3], [B.waN - 16, w + 8, 2], [B.hiN - 24, 30, 0], [B.hiN - 42 + f_(1, 0.6), 170, 3], [B.hiN - 60 + f_(2), H + 4, 2], [B.hiN - 22 + f_(3), H + 15, -6], [B.hiN + 12 + f_(4), H + 4, 4], [B.hiN + 18 + f_(4, 0.6), 150, 3], [B.waN + 13, w + 24, 2], [-20, y + 56, 2]]); TORSO.push(nh);
    cel(nh, r, { sh: 16, dsh: 7, hl: 7, line: 2, in: () => { HEB.waves(B.hiN - 96, B.hiN + 40, H + 8, 5, 23, r.h, 0.75); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.78, r.h); F(a - 4, y + 62, -26, y + 92, 9, 11); F(B.waN - 12, w - 8, B.waN + 6, w + 14, 8, 9); F(B.hiN - 8, 0, B.hiN - 30 + f_(2, 0.7), 215, 7, 13); F(B.hiN + 8, 30, B.hiN - 4 + f_(3, 0.8), 200, 6, 11); } });
    HEB.band([[-17, y - 8], [-20, y + 56, -2], [B.waN + 12, w + 24, -2], [B.hiN + 17 + f_(4, 0.6), 150, -3], [B.hiN + 11 + f_(4), H + 2, -3]], tr, 12);
  },
  xieFront: (c, B, t, br) => {
    const T = c.top, u = T.under, tr = T.trim, y = B.shY - br, r = T.r; cel(cut([[-15, y + 1], [-14, y - 20, 3], [-3, y - 14, 1], [8, y + 5, 0], [1, y + 17, 0]]), u, { sh: 5, line: 1.6 }); cel(cut([[29, y - 1], [26, y - 18, -3], [19, y - 13, -1], [9, y + 5, 0], [16, y + 17, 0]]), { ...u, b: mixc(u.b, u.s, 0.4) }, { sh: 5, line: 1.6 });
    for (const [k, d] of [[-1, 1], [1, 0.8]]) cel(cut([[8, y + 7], [8 + k * 19 * d, y - 1, -4 * k], [8 + k * 20 * d, y + 19, -3 * k], [8, y + 12, 0]]), T.tie, { sh: 4, hl: 2, line: 1.7 }); cel(spl([[3, y + 4], [13, y + 4], [13, y + 15], [3, y + 15]]), T.tie, { sh: 3, hl: 2, line: 1.6 });
    // the standing collar of the mantle
    cel(spl([[-21, y - 17, 1], [-34, y - 10], [-41, y + 8], [-35, y + 30, 1], [-23, y + 18], [-19, y + 2]]), tr, { sh: 7, dsh: 3, hl: 3, line: 1.8 }); cel(spl([[33, y - 13, 1], [42, y - 5], [46, y + 12], [40, y + 32, 1], [33, y + 17], [31, y + 2]]), { ...tr, b: mixc(tr.b, tr.s, 0.35) }, { sh: 6, line: 1.8 });
  },
});
HEB.xieBack = (c, B, t, br, sw) => {
  const T = c.top, r = T.r, tr = T.trim, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 3.6 * k);
  const p = cut([[-10, y - 14], [a - 3, y + 3, -8], [a - 9, y + 56, -3], [B.waN - 16, w + 8, 2], [B.hiN - 24, 30, 0], [B.hiN - 42 + f_(1, 0.6), 170, 3], [B.hiN - 60 + f_(2), H + 4, 2], [B.hiN * 0.5 + f_(3), H + 15, -7], [2 + f_(4), H + 6, 5], [B.hiF * 0.6 + f_(5), H + 15, -7], [B.hiF + 58 + f_(7), H + 4, 5], [B.hiF + 42 + f_(8, 0.6), 170, 2], [B.hiF + 25, 30, 3], [B.waF + 17, w + 8, 0], [b + 8, y + 56, 2], [b + 3, y + 3, -3], [20, y - 13, -8]]); TORSO = [p];
  cel(p, r, { sh: 18, dsh: 8, hl: 7, line: 2, in: () => { HEB.waves(B.hiN - 96, B.hiF + 100, H + 8, 7, 23, r.h, 0.75); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.78, r.h); F(a + 2, y + 62, -16, y + 98, 9, 12); F(b - 2, y + 62, 18, y + 98, -8, -11); F(-24, w - 10, -44 + f_(3, 0.8), H - 90, 8, 13); F(0, y + 90, 2 + f_(4, 0.8), H - 80, 4, 11); F(24, w - 10, 44 + f_(5, 0.8), H - 90, -8, -13); } });
  // a big wave on the back
  HEB.wave(1, y + 76, 25, tr, r.h); HEB.wave(-24, y + 98, 25, tr, r.h); HEB.wave(26, y + 98, 25, tr, r.h);
  cel(spl([[-37, y + 2], [-32, y - 18], [2, y - 27], [36, y - 17], [41, y + 3], [32, y + 15], [2, y + 21], [-28, y + 15]]), tr, { sh: 8, dsh: 4, hl: 4, line: 1.8 });
};
Object.assign(CAST, {
  xie_tingxian: {
    name: "СЕ ТИНСЯНЬ", size: 1.0, B: { ...BUILD.lean, shN: -53, shF: 43, shY: -203, waN: -33, waF: 30, waY: -84, hiN: -37, hiF: 34, neckW: 11, head: [13, -273], th: 172, sn: 166, aw: [18.5, 15, 12], lw: [28, 21, 15] }, skin: SKIN("#ecc8b4"), seed: 81, jaw: -1.0, chin: 2.4, nose: 2.6, hair2: "xie", hair: { style: "none", r: ramp("#8796b5") }, marks: [{ k: "wrinkle" }],
    eyes: { iris: "#3f8fb8", size: 1.02 }, brows: { thick: 1.9, c: "#7c89a6", y: -13 }, bounce: 0.6, temper: HEB.temper(1.08, 0.92), wear: [{ k: "glasses_xie", r: ramp("#8f9fc4", { sh: "#1c2250" }), ky: 3.8, kq: 3.2 }],
    top: { k: "xie", hem: 284, long: 1, r: ramp("#2fb3a4", { sh: "#0a2f58", sk: 0.42, dk: 0.64, lk: 0.28 }), trim: ramp("#1b5f78", { sh: "#071c40", lk: 0.4 }), cuff: ramp("#1b5f78", { sh: "#071c40", lk: 0.4 }), lining: ramp("#14415e", { sh: "#071c40" }), under: ramp("#e8eefb", { sh: "#44509a", sk: 0.32 }), vest: ramp("#3b4470", { sh: "#12163c" }), tie: ramp("#1f7f8e", { sh: "#0a2448" }), metal: ramp("#b8c8e4", { sh: "#3a4488" }), loose: 1.45, bell: 92, back2: HEB.xieBack }, cape: HEB.xieIn,
    bottom: { r: ramp("#454d78"), loose: 1.02 }, shoes: { k: "shoe", r: ramp("#2c3154"), sole: ramp("#8f9cc4"), sock: ramp("#5a6696") },
    face2: (c, E, t, { Y, Q, jaw }) => HEB.old(c, Y, Q, jaw, 1),
  },
});

// ==================== директор ====================
Object.assign(HEB, {
  // the wig by itself, origin: the middle of the skull it sits on. r: its colour (a ramp), t, sway(i, k); back: seen from behind. For a wig that flies away: at(x, y, turn, () => HEB.wig(ramp("#23273d"), t, sway), size)
  wig: (r, t = 0, sway = () => 0, back = 0) => {
    const s = (i, k = 1) => sway(i, 0.9 * k), big = cut([[37, -24], [48 + s(1), -42, -8], [44 + s(1), -66, -9], [22 + s(2), -86, -10], [-10 + s(3), -96, -10], [-42 + s(4), -87, -11], [-62 + s(5), -63, -11], [-69 + s(6), -36, -11], [-58 + s(6), -10, -11], [-43, -4, -4], [-34, -17, -3], [-16, -27, -3], [10, -31, -3]]);
    cel(big, r, { sh: 13, dsh: 6, hl: 7, line: 2, in: () => {
      for (const q of back ? [[-10, -92, -46, -20, 26, 6], [0, -92, 2, -24, -4, 0], [14, -88, 34, -26, -20, 4], [-30, -82, -62, -34, 14, 4], [28, -76, 44, -44, -7, 2]] : [[30, -30, -6, -88, 14, 10], [20, -32, -30, -84, 18, 8], [6, -31, -50, -70, 20, 4], [-8, -28, -62, -50, 18, 0], [-22, -23, -62, -26, 12, 2], [38, -34, 26, -74, 9, 4]]) { line(seg(...q), r.ink, 2.2, 0.75, 0.8); }
      for (const q of back ? [[-22, -80, -52, -38, 16, 4], [10, -84, 14, -40, -5, 0], [30, -66, 38, -40, -4, 2]] : [[12, -44, -20, -84, 14, 8], [-4, -42, -42, -72, 16, 4], [-20, -36, -58, -48, 14, 1], [28, -40, 12, -76, 10, 6]]) line(seg(...q), r.h, 3, 0.75, 0.9); } });
    if (!back) { const f = spl([[33, -28, 1], [26, -46], [6, -58], [-20, -56], [-40, -42], [-48, -20], [-38, -12, 1], [-26, -26], [-8, -33], [14, -33]]); cel(f, r, { sh: 8, dsh: 4, hl: 5, line: 1.8, in: () => { for (const q of [[24, -34, -30, -46, 0, -14], [12, -34, -40, -30, -2, -12]]) line(seg(...q), r.ink, 1.9, 0.75, 0.7); line(seg(20, -42, -26, -46, 0, -12), r.h, 2.6, 0.8, 0.8); } });
      cel(cut([[30, -34], [43 + s(7), -28, -4], [45 + s(8), -12, -5], [36 + s(8, 1.6), -7, -2], [39 + s(8), -16, 3], [34, -22, 3], [24, -28, 1]]), r, { sh: 4, hl: 3, line: 1.6 }); line(cut([[-43, -5], [-34, -17, -3], [-16, -27, -3], [10, -31, -3], [36, -24, 0]], false), r.ink, 3, 1, 1); }
  },
  // the bald skull over the outline of the face: k, how much shine
  bald: (c, Y, Q) => {
    const sk = c.skin, p = spl([[37 + Y, -8], [36.5 + Y, -26], [27 + Y, -45], [6, -56], [-18, -56], [-38, -46], [-49, -26], [-50, -6], [-46, 10], [-20, 12], [10, 6]]);
    g.save(); g.beginPath(); g.rect(-80, -80, 160, 67 + Q); g.clip(); cel(p, sk, { sh: 7, dsh: 3, hl: 5, line: 1.9 }); g.restore(); if (S > 0.28) { g.fillStyle = rgba(mixc(sk.l, "#ffffff", 0.55), 0.9); g.fill(spl([[-24, -45], [-10, -50], [2, -50], [-4, -45], [-17, -39]])); g.fill(circP(10, -48, 2.6)); for (const q of [[-8, -20, 24, -21, 0, -3], [-6, -26, 22, -27, 0, -3]]) line(seg(...q.map((v, i) => v + (i % 2 ? 0 : i < 4 ? Y * 3 : 0))), sk.s, 1.8, 0.95, 0.7); }
  },
});
WEAR.wig_director = (c, w, t, sway) => at(w.x ?? 4, (w.y ?? 0) - 4, (w.a ?? 0.27) + sway(9, 0.012), () => HEB.wig(w.r, t, sway));
Object.assign(HAIR2, {
  // what is left of his own hair: a grey fringe round the bald skull
  director: {
    pal: { out: "#10131f", line: "#1c2134", deep: "#262c42", dark: "#353d58", base: "#49526f", mid: "#6d7896", hi: "#a5b0cc", spec: "#e8eefb" },
    cap: [[-26, -8], [-28, -19], [-38, -25], [-50, -19], [-55, -2], [-52, 15], [-44, 28], [-37, 27], [-44, 14], [-46, 2], [-43, -10], [-33, -12]],
    locks: {
      back: [{ p: [[-38, 4], [-50, 12], [-54, 20], [-60, 27]], w: 17, b: 0.5 }, { p: [[-32, 12], [-40, 22], [-42, 30], [-46, 38]], w: 16, b: 0.4 }],
      crown: [],
      low: [{ p: [[-38, -20], [-51, -17], [-59, -9], [-68, -5]], w: 13, b: 0.5, h: 0.6 }, { p: [[-46, -8], [-56, -1], [-60, 8], [-68, 13]], w: 13, b: 0.5, h: 0.6 }],
      side: [{ p: [[-28, -15], [-29, -7], [-27.5, 0], [-26, 8]], w: 7, b: 0.4, h: 0.4 }],
    },
    feel: { back: [8, 3.4, 0.5, 0.1], low: [8, 3.4, 0.5, 0.1], side: [8, 3.6, 0.5, 0.1] },
    tie: (H_, N) => { g.fillStyle = HEB.dsk.ink; const p = spl([[34, -26], [26, -45], [6, -56], [-18, -56], [-38, -46], [-49, -26], [-50, -6], [-44, 12], [-20, 20], [10, 10]]); g.fill(p); g.fillStyle = HEB.dsk.b; g.fill(p); },
    behind: (c, H_, N, q, hsw) => {
      const pal = H_.pal, sk = c.skin, cx = -3; for (const d of [-1, 1]) cel(spl([[cx + d * 40, -6], [cx + d * 47, -8], [cx + d * 50, 1], [cx + d * 44, 14], [cx + d * 38, 14]]), sk, { sh: 4, line: 1.5 }); layerOf(N.low, pal, 0); layerOf(HEB.mir(N.low, cx), pal, 0);
      cel(spl([[-47, -8], [-41, -36], [-20, -53], [-3, -56], [14, -53], [35, -36], [41, -8], [37, 20], [20, 36], [-3, 40], [-26, 36], [-43, 20]]), sk, { sh: 8, dsh: 4, hl: 5, line: 1.8 }); g.fillStyle = rgba(mixc(sk.l, "#ffffff", 0.55), 0.9); g.fill(spl([[-26, -42], [-10, -48], [0, -46], [-8, -41], [-20, -34]]));
      const f = cut([[-49, -8], [-40, 2, -3], [-20, 7, -3], [-3, 8, -2], [14, 7, -2], [34, 2, -3], [43, -8, -3], [41, 16, -4], [30, 30, 0], [24, 22, 0], [16, 35, 0], [8, 26, 0], [-1, 37, 0], [-10, 26, 0], [-18, 35, 0], [-26, 23, 0], [-36, 30, 0], [-47, 16, -3]]); line(f, pal.out, 1.8, 1, 1.1); g.fillStyle = pal.base; g.fill(f); g.save(); g.clip(f); for (let i = -5; i < 6; i++) line(seg(cx + i * 8.6, 2, cx + i * 7.4, 34, i * 0.5, 0), i % 2 ? pal.mid : pal.line, i % 2 ? 2.4 : 1.4, 0.8, 0.6); g.restore();
      const w = (c.wear || []).find((x) => x.k === "wig_director"); if (w) at(-(w.x ?? 4) - 1, (w.y ?? 0) + 2, -(w.a ?? 0.27) + hsw(9, 0.012), () => { g.scale(-1, 1); HEB.wig(w.r, 0, (i, k = 1) => -hsw(i, k), 1); });
    },
  },
});
HEB.dsk = SKIN("#f0c6b4");
HEB.dirIn = (c, B, t, br, sw) => { const T = c.top, H = T.hem, f_ = (i, k = 1) => sw(i, 3.2 * k), r = T.lining, y = B.shY - br, p = wcut([[B.shN + 10, y + 6], [B.waN - 10, B.waY], [B.hiN - 22, 40, 2], [B.hiN - 40 + f_(2), H - 6, 2], [B.hiF + 38 + f_(7), H - 8, -8], [B.hiF + 26, 40, 2], [B.waF + 4, B.waY, 0], [B.shF - 6, y + 6]]); g.fillStyle = r.b; g.fill(p); line(p, r.ink, 2); };
Object.assign(TOP, {
  // the gown of the school over a vest that hardly closes on the belly; a tie
  director: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, tr = T.trim, u = T.under, v = T.vest, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 3.2 * k), rf = { ...r, b: mixc(r.b, r.s, 0.32) }, bl = br * 0.8;
    const vs = spl([[-16, y - 8, 1], [26, y - 8, 1], [b - 4, y + 18], [B.waF - 16, w - 46], [B.waF + bl, w - 4], [B.waF - 10, w + 38], [B.hiF - 12, 6], [8, 16], [B.hiN + 8, 6], [B.waN - 2, w + 30], [B.waN - 2 - bl * 0.4, w - 10], [a + 4, y + 40], [a + 12, y + 14]]); cel(vs, v, { sh: 17, dsh: 7, hl: 5, line: 1.8, in: () => {
      g.fillStyle = u.b; g.fill(cut([[-20, y - 16], [32, y - 16], [30, y + 14, 0], [16, y + 52, -3], [-12, y + 14, -3]])); line(cut([[-12, y + 13], [16, y + 51, 3], [30, y + 13, 3]], false), v.l, 2, 0.8, 0.7); line(cut([[16, y + 52], [30, w - 6, -7], [12, 16, -8]], false), v.d, 2.2, 0.9, 0.8);
      if (S < 0.2) return; for (const [x0, y0, x1, y1, k, m] of [[28, w - 34, -8, w - 44, 0, -6], [30, w - 6, -14, w - 10, 0, -6], [27, w + 22, -10, w + 26, 0, 5], [32, w - 32, 56, w - 40, 0, -4], [33, w - 6, 62, w - 10, 0, -4]]) crease(x0, y0, x1, y1, k, m, v.d, 0.75, v.l); } });
    for (const [x, yy] of [[25.5, w - 34], [28, w - 6], [24, w + 22]]) cel(circP(x, yy, 4.2), T.metal, { sh: 1.8, hl: 1.2, line: 1.3 }); HEB.neck(c, y, 7, 17);
    // the tie lies on the belly
    const tx = f_(9, 0.3); cel(cut([[4, y + 12], [19, y + 12], [29 + tx, w - 52, -3], [25 + tx, w - 32, 0], [14 + tx, w - 48, 0]]), T.tie, { sh: 4, hl: 3, line: 1.7, in: () => { if (S > 0.3) for (let i = 0; i < 4; i++) line(seg(0, y + 26 + i * 17, 34, y + 18 + i * 17), T.stripe, 4, 0.9, 0.8); } });
    // the far half
    const fh = cut([[25, y - 12], [b + 4, y + 4, -7], [b + 14, y + 48, -4], [B.waF + 11, w - 26, -3], [B.waF + 17, w + 26, -4], [B.hiF + 36, 70, -2], [B.hiF + 46 + f_(7), H, -2], [B.hiF + 12 + f_(6), H + 11, 5], [B.hiF - 8 + f_(5), H + 2, -3], [B.hiF + 2 + f_(5, 0.5), 90, 2], [B.waF - 10, w + 34, 5], [B.waF - 12, w - 32, 5], [40, y + 42, 0]]); TORSO = [fh];
    cel(fh, rf, { sh: 13, dsh: 6, hl: 3, line: 2, in: () => { line(cut([[B.hiF + 60 + f_(7), H - 10], [B.hiF + 12 + f_(6), H, 5], [B.hiF - 10 + f_(5), H - 9, -3]], false), tr.b, 13, 1, 1); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.72, r.l); F(b + 10, y + 56, 50, y + 84, -8, -9); F(B.hiF + 22, 10, B.hiF + 30 + f_(7, 0.7), 160, -7, -12); } });
    HEB.band([[29, y - 6], [42, y + 42, 0], [B.waF - 10, w - 32, -5], [B.waF - 8, w + 34, -5], [B.hiF + 3 + f_(5, 0.5), 90, -2], [B.hiF - 6 + f_(5), H, -2]], { ...tr, b: mixc(tr.b, tr.s, 0.3) }, 14);
    // the near half
    const nh = cut([[-17, y - 13], [a - 4, y + 4, -8], [a - 12, y + 56, -3], [B.waN - 19, w, 0], [B.hiN - 26, 36, 2], [B.hiN - 38 + f_(1, 0.6), 130, 2], [B.hiN - 48 + f_(2), H + 3, 2], [B.hiN - 10 + f_(3), H + 13, -6], [B.hiN + 20 + f_(4), H + 4, 4], [B.hiN + 26 + f_(4, 0.6), 110, 3], [B.waN + 24, w + 14, 3], [-32, y + 58, 0], [-20, y + 16, 2]]); TORSO.push(nh);
    cel(nh, r, { sh: 16, dsh: 7, hl: 6, line: 2, in: () => { line(cut([[B.hiN - 64 + f_(2), H - 10], [B.hiN - 10 + f_(3), H + 2, -6], [B.hiN + 26 + f_(4), H - 8, 4]], false), tr.b, 14, 1, 1); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.72, r.h); F(a - 6, y + 64, -36, y + 92, 9, 11); F(B.waN - 14, w - 4, B.waN + 14, w + 16, 8, 9); F(B.hiN - 10, 6, B.hiN - 26 + f_(2, 0.7), 170, 7, 13); F(B.hiN + 10, 30, B.hiN + 2 + f_(3, 0.8), 160, 6, 11); } });
    HEB.band([[-18, y - 6], [-21, y + 16, -2], [-32, y + 58, 0], [B.waN + 23, w + 14, -3], [B.hiN + 25 + f_(4, 0.6), 110, -3], [B.hiN + 19 + f_(4), H + 2, -3]], tr, 15);
  },
  directorFront: (c, B, t, br) => {
    const T = c.top, u = T.under, y = B.shY - br; cel(cut([[-17, y + 2], [-17, y - 14, 3], [-5, y - 9, 1], [9, y + 9, 0], [1, y + 22, 0]]), u, { sh: 5, line: 1.6 }); cel(cut([[33, y], [30, y - 13, -3], [22, y - 9, -1], [12, y + 9, 0], [20, y + 22, 0]]), { ...u, b: mixc(u.b, u.s, 0.4) }, { sh: 5, line: 1.6 });
    cel(cut([[2, y + 6], [20, y + 6, 2], [17, y + 21, 0], [5, y + 21]]), T.tie, { sh: 4, hl: 2, line: 1.7 });
  },
});
HEB.dirBack = (c, B, t, br, sw) => {
  const T = c.top, r = T.r, tr = T.trim, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 3.2 * k), ed = (d) => [[B.hiN - 47 + f_(2), H + d], [B.hiN * 0.5 + f_(3), H + 11 + d, -7], [2 + f_(4), H + 3 + d, 5], [B.hiF * 0.6 + f_(5), H + 11 + d, -7], [B.hiF + 45 + f_(7), H + d, 5]];
  const p = cut([[-10, y - 14], [a - 4, y + 4, -8], [a - 12, y + 56, -3], [B.waN - 19, w, 0], [B.hiN - 26, 36, 2], [B.hiN - 38 + f_(1, 0.6), 130, 2], ...ed(3), [B.hiF + 36 + f_(8, 0.6), 130, 2], [B.hiF + 24, 36, 2], [B.waF - 2, w, 2], [b + 13, y + 56, 0], [b + 4, y + 4, -3], [20, y - 13, -8]]); TORSO = [p];
  cel(p, r, { sh: 18, dsh: 8, hl: 7, line: 2, in: () => { line(cut(ed(-10), false), tr.b, 14, 1, 1); if (S < 0.2) return; const F = (...q) => crease(...q, r.d, 0.72, r.h); F(a, y + 64, -18, y + 96, 9, 12); F(b, y + 64, 22, y + 96, -8, -11); F(-28, w, -46 + f_(3, 0.8), H - 20, 8, 13); F(2, w + 10, 2 + f_(4, 0.8), H - 16, 4, 11); F(32, w, 48 + f_(5, 0.8), H - 20, -8, -13); } });
  const ex = 1, ey = y + 66; line(circP(ex, ey, 17), tr.ink, 8, 1, 1); line(circP(ex, ey, 17), tr.b, 5.4, 1, 1); for (let i = 0; i < 8; i++) { const an = i * TAU / 8; line(seg(ex + Math.cos(an) * 23, ey + Math.sin(an) * 23, ex + Math.cos(an) * 31, ey + Math.sin(an) * 31), tr.b, 3.6, 1, 0.9); }
  cel(spl([[-40, y + 2], [-34, y - 16], [2, y - 25], [38, y - 15], [44, y + 3], [34, y + 18], [2, y + 26], [-30, y + 18]]), tr, { sh: 8, dsh: 4, hl: 4, line: 1.8 });
};
Object.assign(CAST, {
  director: {
    name: "ДИРЕКТОР", size: 1.095, B: { ...BUILD.lean, shN: -60, shF: 52, shY: -190, waN: -60, waF: 79, waY: -62, hiN: -54, hiF: 56, neckW: 20, head: [13, -250], th: 140, sn: 134, up: 108, fo: 96, aw: [25, 21, 16], lw: [38, 28, 20], hs: 0.95, dp: 0.88 }, skin: HEB.dsk, seed: 23, jaw: 1.3, fat: 0.95, chin: 0.6, nose: 1.4, blush: 0.2, hair2: "director", hair: { style: "none", r: ramp("#49526f") },
    eyes: { iris: "#6d86b4", size: 0.98 }, brows: { thick: 1.35, c: "#2b3148", y: -7.6 }, bounce: 0.45, temper: HEB.temper(0.95, 0.9), wear: [{ k: "wig_director", r: ramp("#252a42", { sh: "#05060f", lk: 0.22 }) }],
    top: { k: "director", hem: 206, long: 1, r: ramp("#eaf1fc", { sh: "#3b478e", sk: 0.36, dk: 0.58 }), trim: ramp("#b51f45", { sh: "#3a0c3a", lk: 0.3 }), cuff: ramp("#b51f45", { sh: "#3a0c3a", lk: 0.3 }), lining: ramp("#6a2348", { sh: "#1d0a30" }), under: ramp("#e4ebfa", { sh: "#44509a", sk: 0.32 }), vest: ramp("#424b78", { sh: "#12163c" }), tie: ramp("#b51f45", { sh: "#3a0c3a" }), stripe: "#dfe6f6", metal: ramp("#b8c8e4", { sh: "#3a4488" }), loose: 1.3, bell: 62, cuffw: 24, back2: HEB.dirBack }, cape: HEB.dirIn,
    bottom: { r: ramp("#3c4468") }, shoes: { k: "shoe", r: ramp("#262a45", { lk: 0.4 }), sole: ramp("#565f88"), sock: ramp("#3c4468") },
    face2: (c, E, t, { Y, Q, jaw }) => { const sk = c.skin; HEB.bald(c, Y, Q); if (S > 0.28) { line(seg(-10 + Y * 3, 45 + Q * 2 + jaw * 0.5, 23 + Y * 3, 47 + Q * 2 + jaw * 0.5, 1, 7), sk.d, 1.8, 0.7, 0.8); for (const q of [[-14, 15, -3, 18, 0, 3], [21, 15.5, 33, 14.5, 0, 3], [2, 25, -3.5, 33, -3, 0]]) line(seg(q[0] + Y * 3.8, q[1] + Q * 3, q[2] + Y * 3.8, q[3] + Q * 3, q[4], q[5]), sk.d, 1.5, 0.6, 0.6); } },
  },
});
CAST.director_bald = { ...CAST.director, wear: [] };
CAST.director_red = { ...CAST.director, wear: [{ k: "wig_director", r: ramp("#b8492f", { sh: "#340a26", lk: 0.32 }) }] };

// ==================== директриса ====================
Object.assign(HEB, {
  // the big mug: white enamel, a dark rim, a chip on the edge; x, y: the middle of its handle, d: 1 the mug is to the right of the hand; it stays upright whatever the arm does
  mug: (x, y, rot = 0, d = 1, k = 1, t = window.CAM_T || 0) => {
    const W = ramp("#eef3fd", { sh: "#3b478e", sk: 0.34 }), R = ramp("#33406e", { sh: "#0c1036" });
    at(x, y, rot, () => {
      const h = new Path2D(); h.ellipse(8, -1, 12.5, 14, 0, 0, TAU); line(h, W.ink, 9, 1, 1.6); line(h, W.s, 5.6, 1, 1.1);
      const b = cut([[8, -29], [58, -29], [56, 18, 0], [49, 25, -3], [17, 25, 0], [10, 18, -3]]); cel(b, W, { sh: 11, dsh: 5, hl: 4, line: 2.1, in: () => { line(seg(6, 9, 60, 9, 0, 6), R.b, 5, 0.95, 1); line(seg(10, 17, 56, 17, 0, 6), R.b, 2, 0.7, 0.6); } });
      const e = new Path2D(); e.ellipse(33, -29, 25, 6.4, 0, 0, TAU); g.fillStyle = "#3a2430"; g.fill(e); line(e, R.b, 4.2, 1, 1.2); line(e, W.ink, 1.4, 0.9, 0.6); g.fillStyle = W.ink; g.fill(cut([[45, -25], [51, -26], [48, -19]]));
      if (S > 0.3 && Math.abs(rot) < 0.3) for (let i = 0; i < 2; i++) { const q = [], a = t * 1.5 + i * 2; for (let j = 0; j <= 5; j++) q.push([25 + i * 15 + Math.sin(a + j * 1.1) * (2 + j * 1.3), -38 - j * 9]); line(spl(q, false), "#b9cdf2", 2.6, 1, 0.6); }
    }, d * k, k);
  },
  // the mug in his or her right hand; the fingers go round the handle
  mugItem: (c, z, q) => {
    if (z.near !== q.nearR || c.nomug) return; const P = gripOf(z), w = P.fist, up = clamp((z.S[1] + 26 - z.W[1]) / 46), rot = -0.62 * up, sk = z.near ? c.skin : far_(c.skin), k = 0.92, d = z.A.d[0] < -0.25 ? -1 : 1; HEB.mug(w[0] - 2 * d, w[1] + 1, rot, d, k);
    at(w[0] - 2 * d, w[1] + 1, rot, () => { for (let i = 0; i < 3; i++) cel(spl([[-9, -8 + i * 8.4], [2, -9.4 + i * 8.4], [6, -5 + i * 8.4], [2, -1 + i * 8.4], [-9, -1.6 + i * 8.4]]), sk, { sh: 2.4, line: 1.5 }); }, d);
  },
  // a patch sewn on with big stitches
  patch: (x, y, w, h, a, r) => wat(x, y, a, () => { cel(cut([[-w, -h, 0], [w, -h * 0.9, -2], [w * 0.95, h, -1], [-w * 0.96, h * 0.94, -2]]), r, { sh: 3, line: 1.5 }); if (S > 0.3) for (const [x0, y0, x1, y1, n] of [[-w, -h, w, -h * 0.9, 4], [w, -h, w, h, 3], [-w, h, w, h, 4], [-w, -h, -w, h, 3]]) for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, X = mixn(x0, x1, u), Y = mixn(y0, y1, u), v = Math.abs(x1 - x0) > Math.abs(y1 - y0); line(v ? seg(X, Y - 3.4, X, Y + 3.4) : seg(X - 3.4, Y, X + 3.4, Y), "#e8eefb", 1.5, 0.9, 0.6); } }),
  // a woman's skirt from the waist to H; ks: how wide the hem is
  skirt: (B, r, H, f_, ks, inn) => { const w = B.waY, p = wcut([[B.waN - 2, w - 4], [B.hiN - 4, -8, 2], [B.hiN - 9 * ks, 90, 2], [B.hiN - 20 * ks + f_(2), H, 1], [B.hiN * 0.5 - 6 * ks + f_(3), H + 9, -5], [2 + f_(4), H + 3, 3], [B.hiF * 0.55 + 6 * ks + f_(5), H + 9, -5], [B.hiF + 20 * ks + f_(7), H, 3], [B.hiF + 9 * ks, 90, 1], [B.hiF + 4, -8, 2], [B.waF + 2, w - 4, 2]]); cel(p, r, { sh: 15, dsh: 6, hl: 5, line: 1.9, in: () => { if (S > 0.2) { const F = (...q) => wcrease(...q, r.d, 0.75, r.l); F(B.hiN * 0.55, 0, B.hiN * 0.7 - 4 * ks + f_(3, 0.8), H - 6, 6, 11); F(4, 6, 4 + f_(4, 0.8), H - 8, 4, 9); F(B.hiF * 0.6, 0, B.hiF * 0.75 + 4 * ks + f_(6, 0.8), H - 6, -6, -11); } inn?.(); } }); return p; },
});
HOLD.mug = (w) => HEB.mug(w[0] - 2, w[1] + 1, 0, 1, 0.92);
Object.assign(ARMS, { mugN: A_([76, 74, 98], [-0.8, 1, 0], "grip", [0.80, -0.34, 0.42], [0.1, 0.1, -0.98]), mugF: A_([108, 74, 66], [0.6, 1, -0.2], "cup", [-0.62, -0.42, 0.40], [-0.3, 0.1, -0.95], FR_), sipN: { a: "head", p: [6, 75, 74], e: [-0.8, 1, 0.1], t: "grip", d: [0.62, -0.62, 0.30], m: [0.2, 0.1, -0.97] }, sipF: { a: "head", p: [98, 46, 44], e: [0.7, 1, 0], t: "grip", d: [-0.72, -0.46, 0.3], m: [-0.2, 0.2, -0.95], z: "front" } });
Object.assign(P2, { mug: pz("mugN", "mugF", { ...LGS.stand, cr: 0.03, cu: 0.05, hr: 0.05 }), mug1: pz("mugN", "hangF", { ...LGS.stand, cr: 0.02, cu: 0.03, hr: 0.03 }), sip: pz("sipN", "hangF", { ...LGS.stand, cr: -0.02, hr: -0.08, hp: -0.3 }), sipL: pz("hangN", "sipF", { ...LGS.stand, cr: -0.02, hr: -0.08, hp: -0.3 }) });
Object.assign(HAIR2, {
  headmistress: {
    pal: { out: "#120c18", line: "#21161f", deep: "#352631", dark: "#4a3640", base: "#634a52", mid: "#87676c", hi: "#b8989a", spec: "#f0dfe2" },
    cap: [[33, -20], [35, -33], [26, -46], [7, -53], [-16, -53], [-36, -45], [-46, -28], [-46, -8], [-41, 6], [-35, 12], [-33, 2], [-32, -8], [-26, -18], [-10, -26], [12, -28]],
    locks: {
      back: [{ p: [[-36, 0], [-45, 14], [-45, 28], [-53, 40]], w: 11, b: 0.4, l: 1.3 }, { p: [[-31, 8], [-37, 24], [-35, 38], [-40, 54]], w: 10, b: 0.4, l: 1.3 }],
      crown: [
        { p: [[-34, -46], [-38, -58], [-48, -66], [-60, -66]], w: 8, b: 0.4, h: 0, l: 1.6 }, { p: [[-2, -48], [-6, -60], [-14, -66], [-25, -65]], w: 7, b: 0.4, h: 0, l: 1.7 },
        { p: [[-30, -4], [-42, -14], [-46, -28], [-40, -42]], w: 20, b: -0.5, h: 0.5 }, { p: [[-20, -20], [-36, -24], [-44, -34], [-42, -46]], w: 22, b: -0.5, h: 0.7 }, { p: [[0, -30], [-18, -42], [-32, -48], [-42, -48]], w: 24, b: 0.6, h: 0.9 }, { p: [[18, -31], [4, -48], [-14, -55], [-36, -52]], w: 23, b: 0.6, h: 1 }, { p: [[27, -20], [27, -43], [10, -55.5], [-14, -58]], w: 16, b: 0.5, h: 0.8 }],
      side: [{ p: [[-27, -14], [-33, 4], [-30, 22], [-35, 42]], w: 9, b: 0.45, h: 0.5, l: 1.3 }],
      bangs: [{ p: [[22, -29], [32, -24], [38.5, -10], [36, 13]], w: 10, b: -0.55, h: 0.6, l: 1.2 }, { p: [[6, -28], [-10, -25], [-19.5, -9], [-18, 13]], w: 12, b: 0.55, h: 0.8, l: 1.1 }, { p: [[13, -29], [15.5, -21], [13, -13], [17, -3]], w: 6, b: 0.4, h: 0.3, l: 1.4 }],
    },
    feel: { back: [6, 2.1, 0.46, 0.16], side: [6, 2.1, 0.46, 0.15], bangs: [6.4, 2.2, 0.46, 0.13] },
    // the bun with a pencil through it; x, y: its middle
    bun: (pal, x, y, d) => {
      const P_ = ramp("#4f9fb0", { sh: "#0e2a50" }), W = ramp("#d8c4cc", { sh: "#4a3a70" }); at(x, y, d > 0 ? -0.62 : -0.5, () => { cel(cut([[-46, -4], [40, -4], [40, 4], [-46, 4]]), P_, { sh: 2.6, hl: 1.4, line: 1.7 }); cel(cut([[40, -4], [54, 0], [40, 4]]), W, { sh: 2, line: 1.5 }); g.fillStyle = "#1a2040"; g.fill(cut([[49, -1.6], [55, 0], [49, 1.6]])); cel(cut([[-46, -4.4], [-54, -4.4, -2], [-54, 4.4, -3], [-46, 4.4]]), ramp("#b37aa0"), { sh: 2, line: 1.5 }); });
      const r = { ink: pal.out, d: pal.deep, s: pal.dark, b: pal.base, l: pal.mid, h: pal.hi }; cel(spl([[x - 22, y + 4], [x - 23, y - 12], [x - 10, y - 24], [x + 8, y - 24], [x + 21, y - 12], [x + 22, y + 5], [x + 10, y + 18], [x - 10, y + 19]]), r, { sh: 9, dsh: 4, hl: 4, line: 1.9, in: () => { for (const [a, b, c_, d_, k, m] of [[-20, 4, 14, -18, 6, -16], [-14, 14, 20, -4, 8, -8], [-6, 18, 20, 6, 6, 2], [-20, -8, 4, -22, 0, -8]]) line(seg(x + a, y + b, x + c_, y + d_, k, m), pal.line, 1.9, 0.9, 0.7); line(seg(x - 14, y - 8, x + 6, y - 18, -1, -7), pal.hi, 2.4, 0.85, 0.8); line(seg(x - 8, y + 4, x + 12, y - 8, 2, -7), pal.hi, 1.8, 0.6, 0.7); } });
      for (const [a, b, k] of [[-26, -26, -6], [24, -24, 5], [-28, 10, 3]]) line(seg(x + a * 0.7, y + b * 0.7, x + a * 1.25, y + b * 1.2, k, k), pal.out, 2.4, 1, 0.9);
    },
    knot: (H_, f, N) => {
      const k = N.crown[5]; if (k) { const r = ribbon(k[1], k[0].w, k[0].b), e = (t) => Math.pow(Math.min(1, t * 1.7), 0.7), A = (a, b) => ribStrip(r, 0.02, 1, (t) => a * e(t) + 0.1, (t) => b * e(t) + 0.1); line(A(0.62, -0.42), H_.pal.line, 1.2, 0.8, 0.8); for (const [a, b, col] of [[0.62, -0.42, "#7f88a2"], [0.6, -0.18, "#a9b3cc"], [0.52, 0.22, "#dbe3f3"]]) { g.fillStyle = col; g.fill(A(a, b)); } }
      H_.bun(H_.pal, -43, -50, 1);
    },
    behind: (c, H_, N) => { const pal = H_.pal, cx = -3; HEB.mane(c, { ...N, crown: [] }, pal, { cx, skull: [[-46, -10], [-37, -40], [-4, -54], [30, -42], [41, -10], [38, 12], [28, 25, 1], [19, 17], [8, 28, 1], [-3, 19], [-14, 28, 1], [-24, 17], [-34, 25, 1], [-44, 12]], mid: [[-38, 14, -40, -14, -10, -36, 22, -0.5], [32, 14, 34, -14, 4, -36, 22, 0.5], [-24, 21, -26, -8, -8, -34, 22, -0.4], [18, 21, 20, -8, 2, -34, 22, 0.4], [-3, 23, -4, -6, -3, -34, 20, 0.2]] }); H_.bun(pal, -3, -42, -1); },
  },
});
Object.assign(TOP, {
  // a jacket with patches over a plain long dress
  headmistress: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, u = T.under, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, J = 34, f_ = (i, k = 1) => sw(i, 3 * k), fl = sw(3, 1.6), rf = { ...r, b: mixc(r.b, r.s, 0.34) }, P1 = T.p1, P2_ = T.p2, P3 = T.p3;
    HEB.skirt(B, u, H, f_, 1);
    const bd = spl([[-15, y - 8, 1], [25, y - 8, 1], [b * 0.8, y + 14], [b * 0.96, y + 44], [B.waF, w - 12], [B.waF + 2, w + 6], [B.waN - 2, w + 8], [B.waN, w - 12], [a * 0.92, y + 46], [a * 0.74, y + 14]]); cel(bd, u, { sh: 12, dsh: 5, line: 1.7, in: () => { line(cut([[8, y - 4], [9, y + 50, 2], [4, w + 8, 1]], false), u.d, 2, 0.8, 0.8); if (S < 0.2) return; crease(-14, y + 66, 12, y + 72, 9, 5, u.d, 0.8, u.l); crease(15, y + 72, 36, y + 64, 7, 5, u.d, 0.8, u.l); crease(B.waN + 4, w - 20, 2, w - 6, 8, 7, u.d, 0.8, u.l); } });
    for (let i = 0; i < 4; i++) cel(circP(8.6 - i * 0.6, y + 26 + i * 22, 3), T.metal, { sh: 1.3, line: 1.2 }); HEB.neck(c, y, 6, 14);
    cel(cut([[B.waN - 3, w + 1], [B.waF + 3, w - 1, -4], [B.waF + 4, w + 13, 0], [B.waN - 4, w + 16, 5]]), T.belt, { sh: 4, hl: 2, line: 1.6 });
    // the far half of the jacket
    const fh = cut([[23, y - 11], [b + 3, y + 3, -7], [b + 9, y + 50, -3], [B.waF + 18, w + 4, 0], [B.hiF + 18 + fl, J - 4, -2], [B.hiF - 8 + fl, J + 3, 3], [B.waF - 2, w + 8, 1], [34, y + 58, 0], [27, y + 22, 0]]); TORSO = [fh]; cel(fh, rf, { sh: 13, dsh: 5, hl: 3, line: 1.9, in: () => { if (S < 0.2) return; crease(b + 6, y + 56, 38, y + 80, -7, -8, r.d, 0.75, r.l); crease(B.waF + 16, w + 4, 32, w + 24, -5, -7, r.d, 0.75, r.l); line(cut([[B.hiF + 26 + fl, J - 12], [B.hiF - 12 + fl, J - 5, 3]], false), r.d, 1.7, 0.8, 0.7); } }); HEB.patch(b - 3, y + 76, 11, 12, 0.12, P2_);
    // the near half
    const nh = cut([[-16, y - 12], [a - 3, y + 3, -8], [a - 10, y + 52, -3], [B.waN - 19, w + 4, 0], [B.hiN - 17 + fl, J, 0], [B.hiN + 10 + fl, J + 7, 3], [-24 + fl, J + 4, 2], [-20, w + 10, 1], [-25, y + 58, 0], [-14, y + 22, 0]]); TORSO.push(nh);
    cel(nh, r, { sh: 14, dsh: 6, hl: 6, line: 1.9, in: () => { if (S < 0.2) return; crease(a - 4, y + 60, -30, y + 84, 9, 10, r.d, 0.75, r.l); crease(B.waN - 17, w - 4, -26, w + 14, 8, 9, r.d, 0.75, r.l); crease(B.waN - 18, w + 26, -28, w + 44, 7, 8, r.d, 0.75, r.l); line(cut([[B.hiN - 24 + fl, J - 9], [B.hiN + 10 + fl, J - 2, 3], [-22 + fl, J - 5, 2]], false), r.d, 1.7, 0.8, 0.7); } });
    HEB.patch(a + 21, w - 26, 14, 13, -0.10, P1); HEB.patch(B.hiN + 5, -6, 15, 16, 0.10, P3);
    if (S > 0.3) for (const L of [[[-14, y + 22], [-25, y + 58, 0], [-20, w + 10, -1], [-24 + fl, J + 3, -2]], [[27, y + 22], [34, y + 58, 0], [B.waF - 2, w + 8, -1], [B.hiF - 8 + fl, J + 2, -2]]]) line(moved(cut(L, false), L[0][0] < 0 ? -4 : 4, 0), r.l, 1.4, 0.7, 0.6);
    cel(cut([[22, y - 14], [36, y - 9, -3], [50, y + 14, -2], [40, y + 40, 0], [26, y + 26, 0]]), { ...T.collar, b: mixc(T.collar.b, T.collar.s, 0.34) }, { sh: 7, line: 1.7 });
  },
  headmistressFront: (c, B, t, br) => {
    const T = c.top, u = T.under, y = B.shY - br; cel(cut([[-14, y + 2], [-13, y - 13, 3], [-3, y - 8, 1], [8, y + 7, 0], [0, y + 17, 0]]), T.white, { sh: 4, line: 1.5 }); cel(cut([[27, y], [25, y - 12, -3], [18, y - 8, -1], [9, y + 7, 0], [16, y + 17, 0]]), { ...T.white, b: mixc(T.white.b, T.white.s, 0.35) }, { sh: 4, line: 1.5 });
    cel(cut([[-17, y - 15], [-32, y - 9, 3], [-47, y + 16, 2], [-33, y + 42, 0], [-12, y + 25, 0]]), T.collar, { sh: 8, dsh: 3, hl: 3, line: 1.8, in: () => { if (S > 0.3) line(cut([[-42, y + 16], [-32, y + 36, 0], [-14, y + 21, 0]], false), T.collar.d, 1.4, 0.75, 0.6); } });
  },
});
HEB.hmBack = (c, B, t, br, sw) => {
  const T = c.top, r = T.r, u = T.under, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, J = 34, fl = sw(3, 1.6), f_ = (i, k = 1) => sw(i, 3 * k); HEB.skirt(B, u, T.hem, f_, 1);
  const p = cut([[-10, y - 13], [a - 3, y + 3, -8], [a - 10, y + 52, -3], [B.waN - 19, w + 4, 0], [B.hiN - 17 + fl, J, 0], [0 + fl, J + 8, 4], [B.hiF + 17 + fl, J, 4], [B.waF + 18, w + 4, 0], [b + 9, y + 52, 0], [b + 3, y + 3, -3], [19, y - 12, -8]]); TORSO = [p];
  cel(p, r, { sh: 15, dsh: 6, hl: 6, line: 1.9, in: () => { if (S < 0.2) return; line(seg(1, y + 30, 1 + fl, J + 8), r.d, 1.8, 0.8, 0.7); crease(a, y + 66, -18, y + 92, 9, 10, r.d, 0.75, r.l); crease(b, y + 66, 22, y + 92, -8, -9, r.d, 0.75, r.l); crease(B.waN - 14, w, -14, w + 22, 8, 9, r.d, 0.75, r.l); crease(B.waF + 14, w, 16, w + 24, -7, -8, r.d, 0.75, r.l); line(cut([[B.hiN - 22 + fl, J - 9], [0 + fl, J - 1, 4], [B.hiF + 22 + fl, J - 9, 4]], false), r.d, 1.7, 0.8, 0.7); } });
  HEB.patch(-20, y + 62, 17, 16, 0.14, T.p1); HEB.patch(26, w + 2, 15, 18, -0.10, T.p2); HEB.patch(-24, 0, 14, 13, -0.06, T.p3);
  cel(spl([[-35, y + 1], [-29, y - 15], [2, y - 22], [33, y - 14], [39, y + 2], [30, y + 16], [2, y + 23], [-27, y + 16]]), T.collar, { sh: 7, dsh: 3, hl: 3, line: 1.8 });
};
Object.assign(CAST, {
  headmistress: {
    name: "ДИРЕКТРИСА", fem: 1, size: 1.0, B: { ...BUILD.slim, shN: -51, shF: 41, shY: -200, waN: -33, waF: 29, waY: -88, hiN: -45, hiF: 40, neckW: 11.5, head: [12, -270], th: 170, sn: 162, aw: [19.5, 16.5, 12.5], lw: [32, 23, 15], hs: 0.93 }, skin: SKIN("#e6c0b0"), seed: 37, jaw: 0.1, chin: 0.8, nose: 1.3, hair2: "headmistress", hair: { style: "none", r: ramp("#634a52") },
    eyes: { iris: "#6fa3a0", size: 0.98, tilt: -0.02 }, brows: { thick: 1.0, c: "#3a2832", y: -7.6 }, lips: "#a8526e", temper: HEB.temper(0.84, 1.1), armItem: HEB.mugItem,
    top: { k: "headmistress", hem: 226, long: 1, r: ramp("#a3b6b2", { sh: "#223058", sk: 0.42, dk: 0.62 }), collar: ramp("#7a9094", { sh: "#1a2850" }), cuff: ramp("#7a9094", { sh: "#1a2850" }), elbow: ramp("#a88fc8", { sh: "#2a1a58" }), p1: ramp("#3f8f9c", { sh: "#0e2a50" }), p2: ramp("#a88fc8", { sh: "#2a1a58" }), p3: ramp("#c6d0e6", { sh: "#3a4488" }), under: ramp("#565a8c", { sh: "#131640" }), white: ramp("#e4eaf8", { sh: "#44509a" }), belt: ramp("#353964"), metal: ramp("#b8c8e4", { sh: "#3a4488" }), loose: 1.36, back2: HEB.hmBack },
    bottom: { r: ramp("#484c74"), loose: 0.72 }, shoes: { k: "shoe", r: ramp("#3a3450"), sole: ramp("#70799e"), sock: ramp("#484c74") },
    face2: (c, E, t, { Y, Q, jaw }) => { if (!E.arc && (E.open ?? 0.86) > 0.12 && (E.open ?? 0.86) < 1.05) E.open = (E.open ?? 0.86) * 0.74; HEB.bags(c, Y, Q, 1); if (S > 0.28) for (const q of [[18, 24.5, 4.5, 37, -3.6, -1, 2], [29, 26, 30.5, 35, 2, 0, 1.6], [-14, 8, -23, 9, 0, 0.8, 1.4], [-14, 11, -22, 15, 0, 1, 1.4], [-9, -20, 20, -22, 0, -2, 1.5], [-20, 20, -10, 33, -3, 1, 1.4]]) line(seg(q[0] + Y * 3.8, q[1] + Q * 3 + (q[1] > 20 ? jaw * 0.5 : 0), q[2] + Y * 3.8, q[3] + Q * 3 + (q[1] > 20 ? jaw * 0.8 : 0), q[4], q[5]), c.skin.d, q[6], 0.6, 0.6); },
  },
});
HEB.bags = (c, Y, Q, k) => { const sk = c.skin; for (const [x, y, m, kx] of [[1.5, 8.5, 1, 4.2], [27, 8, 0.72, 3.2]]) at(x + Y * kx, y + Q * 3.2, 0, () => { g.fillStyle = rgba(mixc(sk.s, "#7a5a9a", 0.3), 0.6 * k); g.fill(spl([[-10 * m, 5], [0, 7], [10 * m, 5.4], [7 * m, 11], [-1 * m, 12.6], [-8 * m, 10.4]])); if (S > 0.4) line(seg(-9 * m, 10, 8 * m, 10.4, 0, 3), sk.d, 1.5, 0.65 * k, 0.6); }); };
CAST.headmistress_nomug = { ...CAST.headmistress, nomug: 1 };

// ==================== экзаменаторша ====================
Object.assign(HEB, {
  // a string of beads that hangs from a to b; sag: how low, k: how thick
  beads: (a, b, sag, dx, r, k = 1) => { const m = [(a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + sag], P_ = (u) => { const v = 1 - u, c = [2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2]; return [v * v * a[0] + 2 * u * v * c[0] + u * u * b[0], v * v * a[1] + 2 * u * v * c[1] + u * u * b[1]]; }, L = []; for (let i = 0; i <= 14; i++) L.push(P_(i / 14)); const p = spl(L, false); line(p, r.ink, 4.6 * k, 1, 1.2); line(p, r.b, 2.6 * k, 1, 0.9); if (S > 0.5) { let s = 0; for (let i = 1; i < 60; i++) { const q = P_(i / 60), o = P_((i - 1) / 60); s += Math.hypot(q[0] - o[0], q[1] - o[1]); if (s > 7.4 * k) { s = 0; g.fillStyle = r.ink; g.fill(circP(q[0], q[1], 3.5 * k)); g.fillStyle = r.h; g.fill(circP(q[0], q[1], 2.3 * k)); } } } },
  // the peaked shoulder of her sleeve
  peak: (c, z) => { const r = z.near ? c.top.r : { ...c.top.r, b: mixc(c.top.r.b, c.top.r.s, 0.34) }, an = Math.atan2(z.E[1] - z.S[1], z.E[0] - z.S[0]) - Math.PI / 2, k = z.near ? 1 : 0.86; at(z.S[0], z.S[1], an, () => cel(cut([[-18 * k, 24], [-21 * k, -4, -3], [-14 * k, -19, -4], [2, -22, -2], [15 * k, -17, -3], [20 * k, -3, -3], [17 * k, 25, -2], [0, 34, -5]]), r, { sh: 7, dsh: 3, hl: 4, line: 1.8, in: () => { if (S > 0.3) for (const x of [-9, 0, 9]) line(seg(x * k, -14, x * 1.15 * k, 18, x * 0.2, 0), r.d, 1.5, 0.75, 0.6); } })); },
  exBack: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 2.4 * k); HEB.tube(c, B, H, f_, 1);
    const p = wcut([[-10, y - 15], [a - 1, y - 1, -6], [a - 6, y + 40, -3], [B.waN, w - 6, 5], [B.hiN - 8, -26, 4], [B.hiN - 9 + f_(1), 10, 1], [B.hiN * 0.4, 2, -2], [2, 24, 0], [B.hiF * 0.5, 2, 0], [B.hiF + 9 + f_(5), 10, -2], [B.hiF + 8, -26, 1], [B.waF, w - 6, 4], [b + 6, y + 40, 5], [b + 1, y - 1, -3], [18, y - 14, -6]]); TORSO = [p];
    cel(p, r, { sh: 13, dsh: 6, hl: 6, line: 1.9, in: () => { if (S < 0.2) return; for (const k of [-1, 1]) line(wcut([[1 + k * 26, y + 8], [1 + k * 15, w - 8, -4 * k], [1 + k * 22, -4, -3 * k]], false), r.d, 1.7, 0.8, 0.7); line(wseg(1, y + 8, 2, 18), r.d, 1.8, 0.85, 0.7); } });
    for (let i = 0; i < 6; i++) { const q = wcirc(1, y + 26 + i * 19, 2.9); line(q, r.ink, 2, 1, 1); g.fillStyle = T.metal.l; g.fill(q); }
    cel(wcut([[-17, y + 1], [-15, y - 27, 0], [3, y - 31, -3], [20, y - 26, -3], [23, y + 1, 0], [3, y + 6, 4]]), r, { sh: 5, hl: 3, line: 1.8 }); line(wcut([[-15, y - 27], [3, y - 31, -3], [20, y - 26, -3]], false), T.white.b, 5, 1, 1);
  },
  // a narrow skirt: from the hips to the calf
  tube: (c, B, H, f_, bk) => { const r = c.top.skirt, w = B.waY, p = wcut([[B.waN, w], [B.hiN - 6, -8, 3], [B.hiN - 6, 70, 1], [B.hiN - 1 + f_(2), H, 1], [2 + f_(3), H + 7, -4], [B.hiF + f_(5), H, -4], [B.hiF + 7, 70, 1], [B.hiF + 6, -8, 1], [B.waF, w, 3]]); cel(p, r, { sh: 13, dsh: 6, hl: 5, line: 1.9, in: () => { if (S < 0.2) return; const x = bk ? 2 : 13; line(wcut([[x, 10], [x + 1, 120, 1], [x + f_(4), H + 8]], false), r.d, 2, 0.85, 0.8); wcrease(B.hiN + 6, -4, B.hiN + 10, 120, 6, 5, r.d, 0.7, r.l); wcrease(B.hiF - 5, 0, B.hiF - 6, 130, -6, -5, r.d, 0.7, r.l); wcrease(-14, 100, -10, H - 6, 3, 4, r.d, 0.6, r.l); } }); },
});
Object.assign(HAIR2, {
  examiner: {
    pal: { out: "#10142a", line: "#2a3152", deep: "#414a70", dark: "#5e6a94", base: "#8490b6", mid: "#aab6d6", hi: "#dfe8fa", spec: "#ffffff" },
    cap: [[31, -25], [33, -36], [24, -47], [6, -53], [-16, -53], [-36, -45], [-46, -28], [-47, -8], [-43, 8], [-37, 13], [-34, 4], [-32, -8], [-27, -20], [-12, -31], [8, -35], [20, -33]],
    locks: {
      crown: [{ p: [[-33, -14], [-40, -9], [-43, 0], [-45, 14]], w: 13, b: -0.4, h: 0.4 }, { p: [[-20, -33], [-34, -32], [-43, -18], [-47, 4]], w: 17, b: -0.45, h: 0.7 }, { p: [[-2, -43], [-20, -48], [-38, -40], [-47, -14]], w: 16, b: -0.45, h: 0.9 }, { p: [[20, -42], [6, -54], [-18, -56], [-40, -40]], w: 13, b: -0.5, h: 1 }],
      side: [{ p: [[-34, -19], [-32, -6], [-28.5, 5], [-32, 17]], w: 5, b: 0.5, h: 0.2, l: 1.2 }],
    },
    feel: { side: [7, 2.4, 0.5, 0.12] },
    knob: (pal, x, y) => { const r = { ink: pal.out, d: pal.deep, s: pal.dark, b: pal.base, l: pal.mid, h: pal.hi }; cel(spl([[x - 17, y + 2], [x - 13, y - 13], [x + 3, y - 17], [x + 16, y - 9], [x + 17, y + 6], [x + 6, y + 16], [x - 9, y + 14]]), r, { sh: 7, dsh: 3, hl: 4, line: 1.8, in: () => { for (const q of [[-15, 4, 13, -10, 5, -12], [-9, 12, 16, 0, 5, -6]]) line(seg(x + q[0], y + q[1], x + q[2], y + q[3], q[4], q[5]), pal.line, 1.8, 0.9, 0.7); line(seg(x - 11, y - 6, x + 5, y - 13, -1, -5), pal.hi, 2.2, 0.85, 0.7); } }); line(seg(x - 20, y - 12, x + 22, y + 9), pal.out, 5, 1, 1); line(seg(x - 20, y - 12, x + 22, y + 9), "#c3d0e8", 2.6, 1, 0.8); },
    tie: (H_) => H_.knob(H_.pal, -47, 21),
    knot: (H_, f) => { const x = f.yaw * 0.6; line(cut([[15 + x, -34], [6 + x, -46, 2], [-10 + x, -55, 2]], false), H_.pal.line, 2, 0.95, 0.8); },
    behind: (c, H_, N) => { const pal = H_.pal; HEB.mane(c, { crown: [] }, pal, { cx: -3, skull: [[-45, -12], [-37, -40], [-4, -54], [30, -42], [40, -12], [35, 8], [20, 24], [-3, 29], [-26, 24], [-41, 8]], mid: [[-28, -28, -37, -4, -10, 19, 17, 0.4], [22, -28, 31, -4, 4, 19, 17, -0.4], [-17, -38, -26, -10, -7, 15, 19, 0.3], [11, -38, 20, -10, 1, 15, 19, -0.3], [-3, -42, -4, -16, -3, 14, 17, 0]] }); line(seg(-3, -54, -3, -32), pal.line, 1.8, 0.9, 0.7); H_.knob(pal, -3, 18); },
  },
});
// narrow glasses on a chain: she looks over them
WEAR.glasses_examiner = (c, w, t, sway, o) => {
  const Y = o.Y || 0, R = w.r, C = w.chain, x2 = 28 - Y * 0.6, k2 = 1 - 0.13 * Math.max(0, Y) - 0.05 * Math.min(0, Y), sx = sway(4, 2.4);
  HEB.beads([x2 + 10 * k2, 8], [22 - 20 * Math.max(0, Y), 76 - 5 * Math.max(0, Y)], 6, 13 + sx, C, 0.9); HEB.beads([-18, 6], [-30, 70], 12, -9 + sx, C);
  line(seg(-14, 4, -36, 1, 0, -2), R.ink, 4.4, 1, 1); line(seg(-14, 4, -36, 1, 0, -2), R.b, 2.1, 1, 0.8);
  const lens = (x, y, a, b, d) => {
    const P_ = [[-1.12 * d, -0.95, 1], [-0.2 * d, -0.72], [0.80 * d, -0.62], [0.96 * d, 0.1], [0.5 * d, 0.92], [-0.35 * d, 0.95], [-0.95 * d, 0.25]].map(([u, v, k]) => [x + u * a, y + v * b, k]), p = spl(P_); g.save(); g.clip(p); g.fillStyle = "rgba(150,205,255,.18)"; g.fillRect(x - a * 1.3, y - b * 1.3, a * 2.6, b * 2.6); g.fillStyle = "rgba(255,255,255,.55)"; g.fill(cut([[x + 0.62 * a, y - b * 1.1], [x + 0.86 * a, y - b * 1.1], [x + 0.36 * a, y + b * 1.1], [x + 0.12 * a, y + b * 1.1]])); g.restore(); line(p, R.ink, 3.8, 1, 1.2); line(p, R.b, 1.9, 1, 0.8); if (S > 0.4) line(spl(P_.slice(0, 3), false), R.h, 1.4, 0.95, 0.6);
  };
  lens(x2, 11, 10.6 * k2, 11, -1); lens(1.4, 11.6, 15.6, 11.6, 1); line(seg(15.6, 8.6, x2 - 9.8 * k2, 8, 0, -3), R.ink, 4, 1, 1.1); line(seg(15.6, 8.6, x2 - 9.8 * k2, 8, 0, -3), R.b, 2, 1, 0.8);
};
Object.assign(TOP, {
  // a dry black dress buttoned to the chin
  examiner: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 2.4 * k); HEB.tube(c, B, H, f_, 0);
    const p = cut([[-14, y - 14], [a, y - 1, -5], [a - 5, y + 40, -3], [B.waN, w - 6, 5], [B.hiN - 8, -26, 4], [B.hiN - 9 + f_(1), 8, 1], [-8, 4, -2], [14, 30, 0], [B.hiF - 8, 4, 0], [B.hiF + 8 + f_(5), 8, -2], [B.hiF + 8, -26, 1], [B.waF, w - 6, 4], [b + 7, y + 40, 5], [b + 1, y - 1, -3], [25, y - 13, -5]]); TORSO = [p];
    cel(p, r, { sh: 14, dsh: 6, hl: 6, line: 1.9, in: () => { g.fillStyle = r.l; g.fill(cut([[-4, y + 10], [26, y + 10], [20, w - 10, -2], [24, -8, 2], [14, 32, 0], [4, -8, 0], [6, w - 10, 2]])); line(cut([[-4, y + 10], [6, w - 10, -2], [4, -8, -2], [14, 30, 0]], false), r.d, 1.9, 0.9, 0.8); line(cut([[26, y + 10], [20, w - 10, 2], [24, -8, 2], [14, 30, 0]], false), r.d, 1.9, 0.9, 0.8); if (S < 0.2) return; crease(B.waN + 3, w - 34, -8, w - 14, 7, 6, r.d, 0.75, r.h); crease(B.waF - 2, w - 34, 22, w - 12, -5, -6, r.d, 0.75, r.h); crease(a + 8, y + 62, -12, y + 74, 8, 7, r.d, 0.7, r.h); crease(b - 2, y + 60, 26, y + 72, -6, -7, r.d, 0.7, r.h); } });
    for (let i = 0; i < 7; i++) { const yy = y + 20 + i * 18.5, d = 8.4 - i * 0.5; for (const k of [-1, 1]) { const q = circP(12.4 + i * 0.1 + k * d * (k > 0 ? 0.8 : 1), yy, 2.7); line(q, r.ink, 1.8, 1, 0.9); g.fillStyle = T.metal.l; g.fill(q); } }
  },
  examinerFront: (c, B, t, br) => {
    const T = c.top, r = T.r, y = B.shY - br; cel(cut([[-17, y + 1], [-14, y - 24, 0], [6, y - 20, 3], [25, y - 27, 3], [28, y, 0], [8, y + 9, -4]]), r, { sh: 6, hl: 3, line: 1.8 }); line(cut([[-14, y - 24], [6, y - 20, 3], [25, y - 27, 3]], false), r.ink, 8, 1, 1.2); line(cut([[-14, y - 24], [6, y - 20, 3], [25, y - 27, 3]], false), T.white.b, 5, 1, 1);
    const q = spl([[2, y - 4], [11, y - 13], [20, y - 4], [11, y + 7]]); line(q, T.metal.ink, 5, 1, 1.2); g.fillStyle = T.metal.b; g.fill(q); const s_ = spl([[6, y - 4], [11, y - 9.5], [16, y - 4], [11, y + 2.6]]); g.fillStyle = "#1d4f8e"; g.fill(s_); g.fillStyle = "#8fdcff"; g.fill(spl([[8, y - 5], [10.4, y - 8], [11.6, y - 6], [9, y - 3.4]]));
  },
});
Object.assign(CAST, {
  examiner: {
    name: "ЭКЗАМЕНАТОРША", fem: 1, size: 1.02, B: { ...BUILD.slim, shN: -46, shF: 37, shY: -206, waN: -28, waF: 24, waY: -94, hiN: -36, hiF: 31, neckW: 10.5, head: [12, -281], th: 178, sn: 170, aw: [16.5, 14, 11], lw: [28, 20, 14], hs: 0.92 }, skin: SKIN("#dfc3c0"), seed: 41, jaw: -0.5, chin: 2.2, nose: 1.7, hair2: "examiner", hair: { style: "none", r: ramp("#8490b6") },
    eyes: { iris: "#8ea6d8", size: 0.86, tilt: 0.07, shape: "narrow" }, brows: { thick: 0.62, c: "#454f74", y: -12.5 }, lips: "#7d4464", temper: HEB.temper(0.7, 0.7), wear: [{ k: "glasses_examiner", r: ramp("#3a4270", { sh: "#0b0f30" }), chain: ramp("#c3d0ea", { sh: "#3a4488" }) }], armItem: HEB.peak,
    top: { k: "examiner", hem: 214, long: 1, r: ramp("#3d3b5e", { sh: "#0f0f2e", lk: 0.2, hk: 0.45 }), skirt: ramp("#35345a", { sh: "#0d0d2a", lk: 0.2 }), cuff: ramp("#e6edfb", { sh: "#44509a", sk: 0.34 }), white: ramp("#e6edfb", { sh: "#44509a" }), metal: ramp("#b8c8e4", { sh: "#3a4488" }), loose: 1.0, back2: HEB.exBack },
    bottom: { r: ramp("#2c2d4c"), loose: 0.68 }, shoes: { k: "boot", r: ramp("#262845", { lk: 0.35 }), sole: ramp("#0f1230") },
    face2: (c, E, t, { Y, Q, jaw }) => { if (!E.arc && (E.open ?? 0.86) > 0.12) E.open = Math.min(0.9, (E.open ?? 0.86) * 0.80); HEB.old(c, Y, Q, jaw, 0.9); },
  },
});

// ==================== ветеран ====================
Object.assign(HEB, {
  // the round steel badge of the war disabled, a broken sword on it: the same as in the other half of the heroes
  badge: (R) => { if (typeof ha_badge === "function") return ha_badge(R); const m = ramp("#b4c2da", { sh: "#23285e", sk: 0.42, dk: 0.62 }), k = "#1b2145", f = R / 14; cel(circP(0, 0, R), m, { sh: 4, hl: 3, line: 2 }); line(circP(0, 0, R * 0.78), m.d, 1.4, 0.9, 0.6); g.fillStyle = k; g.fill(cut([[-1.9 * f, 5 * f], [-1.9 * f, -2.4 * f], [0.2 * f, -0.6 * f], [1.9 * f, -4 * f], [1.9 * f, 5 * f]])); g.fillRect(-5.2 * f, 4.4 * f, 10.4 * f, 2.1 * f); g.fillRect(-1.3 * f, 6 * f, 2.6 * f, 4 * f); at(3.2 * f, -7 * f, 0.62, () => { g.fillStyle = k; g.fill(cut([[-1.9 * f, 3 * f], [0.4 * f, 1.4 * f], [1.9 * f, 3.4 * f], [1.9 * f, -2.6 * f], [0, -5 * f], [-1.9 * f, -2.6 * f]])); }); },
  // where the crutch is in this frame: T: its top, P: its foot, G: the bar for the hand; the hand of the left arm goes to the bar if it is near it
  crutchQ: (c, q) => {
    const k = q.A.n.side === "L" ? "n" : "f", o = k === "n" ? "f" : "n", a = q.A[k], F_ = k === "n" ? q.nf : q.ff, w = (a.S[0] - q.A[o].S[0]) / 90, sd = clamp(w, -1, 1), L = c.crutch, m2 = (p, r, u) => [mixn(p[0], r[0], u), mixn(p[1], r[1], u)];
    const T0 = [a.S[0] + sd * 5, a.S[1] + 36], P0_ = [mixn(T0[0], F_[0], 0.8) + (sd > 0 ? 50 : 26) * sd, Math.min(0, F_[4] - F_[1] * 0.7)], h = -T0[1] / L;
    // he sits or kneels: the crutch leans on his shoulder; he lies: it lies near him
    const P1 = [a.S[0] + 58, 0], e = [a.S[0] + sd * 16 - P1[0], a.S[1] - 8], n = Math.hypot(e[0], e[1]) || 1, T1 = [P1[0] + e[0] / n * L, P1[1] + e[1] / n * L], T2 = [a.S[0] + 40, -9], P2_ = [a.S[0] + 40 + L, -5], u1 = 1 - smooth((h - 0.74) / 0.14), u2 = 1 - smooth((h - 0.26) / 0.16);
    const T = m2(m2(T0, T1, u1), T2, u2), P_ = m2(m2(P0_, P1, u1), P2_, u2), G = m2(T, P_, 0.31), W = [G[0] - 3, G[1] - 26], d = Math.hypot(a.W[0] - W[0], a.W[1] - W[1]), s = (1 - u1) * smooth(1.9 - d / 60);
    HEB.cr = { k, T, P: P_, mid: (q.A.n.S[0] + q.A.f.S[0]) / 2 }; return { ...q, A: { ...q.A, [k]: { ...a, W: [mixn(a.W[0], W[0], s), mixn(a.W[1], W[1], s), a.W[2]] } } };
  },
  crutch: (near, T, P_) => {
    const an = Math.atan2(P_[1] - T[1], P_[0] - T[0]) - Math.PI / 2, L = Math.hypot(P_[0] - T[0], P_[1] - T[1]), f_ = (r) => (near ? r : far_(r)), M = f_(ramp("#a9b8d6", { sh: "#262c66", sk: 0.4 })), D = f_(ramp("#3b3a5c", { sh: "#0d0e28" })), y1 = L * 0.62, yg = L * 0.31;
    at(T[0], T[1], an, () => {
      cel(cut([[-4.4, y1 - 26], [4.4, y1 - 26], [4, L - 8], [-4, L - 8]]), M, { sh: 3, hl: 2, line: 1.8 });
      for (const k of [-1, 1]) cel(cut([[k * 15.5, 4], [k * 10.4, 4], [k * 1.2, y1], [k * 6.4, y1 + 6, 0]]), M, { sh: 2.4, hl: 1.4, line: 1.8 });
      cel(cut([[-8, y1 - 12], [8, y1 - 12], [7, y1 + 4], [-7, y1 + 4]]), D, { sh: 3, line: 1.6 }); if (S > 0.4) for (let i = 0; i < 5; i++) { g.fillStyle = M.d; g.fill(circP(0, y1 + 24 + i * 15, 1.7)); }
      cel(spl([[-12.6, yg - 6], [12.6, yg - 6], [13.4, yg], [12, yg + 6], [-12, yg + 6], [-13.4, yg]]), D, { sh: 3, hl: 2, line: 1.7 });
      cel(spl([[-23, 3], [-21, -7], [-10, -5], [0, -2.4], [10, -5], [21, -7], [23, 3], [14, 11], [0, 9], [-14, 11]]), D, { sh: 5, hl: 3, line: 1.9 });
      cel(cut([[-7, L - 18], [7, L - 18], [9, L, -1], [-9, L, 2]]), D, { sh: 3, line: 1.7 });
    });
  },
  // the iron leg: the trouser ends over a steel cup, a hinge for a knee, a plate and a piston for a shin
  ironLeg: (c, B, I, near, F_, toe, fx) => {
    const P_ = c.bottom, r = near ? P_.r : { ...P_.r, b: mixc(P_.r.b, P_.r.s, 0.55), l: P_.r.b }, L = B.lw, hip = I.H, k = I.E, ft = I.W, rot = F_[2], f_ = (z) => (near ? z : { ...z, b: mixc(z.b, z.s, 0.34), l: z.b }), M = f_(ramp("#a3b3d2", { sh: "#20265e", sk: 0.42 })), D = f_(ramp("#59658f", { sh: "#10153c" })), m = (p, q, u) => [mixn(p[0], q[0], u), mixn(p[1], q[1], u)], a1 = Math.atan2(k[1] - hip[1], k[0] - hip[0]) - Math.PI / 2, a2 = Math.atan2(ft[1] - k[1], ft[0] - k[0]) - Math.PI / 2, L1 = Math.hypot(k[0] - hip[0], k[1] - hip[1]), L2 = Math.hypot(ft[0] - k[0], ft[1] - k[1]), sx = Math.abs(fx);
    at(ft[0], ft[1], rot, () => {
      cel(cut([[-14, -20], [10, -20, -3], [16, -8, 2], [38, 5, -3], [48, 15, -3], [48, 25, 0], [-20, 25, 0], [-20, 8, 0]]), M, { sh: 8, hl: 4, line: 1.9, in: () => { if (S > 0.26) { line(seg(27, 1, 26, 24), M.d, 2, 0.9, 0.8); line(seg(-20, 16, 48, 17), M.d, 1.7, 0.85, 0.7); for (const x of [-12, 4, 36]) { g.fillStyle = M.d; g.fill(circP(x, 11, 2)); } } } });
    }, B.hs * fx, B.hs);
    at(k[0], k[1], a2, () => {
      cel(cut([[-17 * sx - 2, 12], [-7 * sx - 1, 12], [-7 * sx - 1, L2 * 0.62], [-17 * sx - 2, L2 * 0.62]]), D, { sh: 4, hl: 2, line: 1.8 }); cel(cut([[-14.5 * sx - 1, L2 * 0.60], [-9.5 * sx - 1, L2 * 0.60], [-7 * sx, L2 - 14], [-11 * sx, L2 - 14]]), M, { sh: 2, line: 1.6 });
      cel(cut([[-9, 6], [13, 6, 0], [16, L2 * 0.30, -3], [10, L2 - 20, 3], [-6, L2 - 20, 0], [-8, L2 * 0.32, -2]]), M, { sh: 8, dsh: 4, hl: 5, line: 1.9, in: () => { for (const [y, h] of [[0.30, 9], [0.48, 8], [0.65, 7]]) { const p = new Path2D(); p.ellipse(3.6, L2 * y, 3.6, h, 0, 0, TAU); g.fillStyle = M.ink; g.fill(p); } } });
      cel(cut([[-11, L2 - 26], [13, L2 - 26], [12, L2 - 12], [-11, L2 - 12]]), D, { sh: 4, hl: 2, line: 1.7 });
    });
    at(hip[0], hip[1], a1, () => {
      const w0 = L[0] * 0.98, w1 = L[1] * 1.14;
      cel(cut([[-w1 * 0.86, L1 * 0.70], [w1 * 0.86, L1 * 0.70], [w1 * 0.60, L1 - 2, -2], [-w1 * 0.60, L1 - 2, -2]]), M, { sh: 8, dsh: 4, hl: 4, line: 1.9, in: () => { if (S > 0.26) for (const x of [-0.5, 0, 0.5]) { g.fillStyle = M.d; g.fill(circP(x * w1, L1 * 0.88, 2.2)); } } });
      cel(cut([[-w0, -6], [w0, -6], [w1 * 1.04, L1 * 0.74, -4], [w1 * 0.3, L1 * 0.79, 0], [-w1 * 0.4, L1 * 0.75, 0], [-w1 * 1.04, L1 * 0.79, 0]]), r, { sh: 13, dsh: 6, hl: near ? 4 : 0, line: 2, in: () => { if (S < 0.2) return; crease(-w0, 20, 4, 34, 6, 7, r.d, 0.8, r.l); crease(w0, 44, 0, 56, -5, -7, r.d, 0.8, r.l); } });
      cel(cut([[-w1 * 1.06, L1 * 0.62], [w1 * 1.06, L1 * 0.62, -2], [w1 * 1.05, L1 * 0.69, 0], [-w1 * 1.05, L1 * 0.69, 2]]), D, { sh: 3, hl: 2, line: 1.7 });
    });
    cel(circP(k[0], k[1], 17), M, { sh: 6, hl: 4, line: 2 }); cel(circP(k[0], k[1], 8), D, { sh: 3, line: 1.6 }); if (S > 0.3) line(seg(k[0] - 4, k[1] - 3, k[0] + 4, k[1] + 3), M.l, 2, 0.9, 0.8);
  },
  // the light place where a shoulder strap was: the stitches and a thread are left
  torn: (c, z) => {
    const d = z.S[0] < HEB.cr.mid ? 1 : -1, lift = clamp((z.S[1] + 60 - z.E[1]) / 160), r = z.near ? c.top.torn : far_(c.top.torn); if (lift > 0.75) return;
    at(z.S[0] + d * 15, z.S[1] - 17.5, d * (-0.30 - lift * 0.4), () => { cel(cut([[-20 * d, -5.5], [17 * d, -7], [18 * d, 6], [-19 * d, 8]]), r, { sh: 2, line: 1.4 }); if (S > 0.3) { for (let i = 0; i < 6; i++) line(seg((-15 + i * 6) * d, -3.4, (-12 + i * 6) * d, -3.6), "#dbe4f6", 1.5, 0.9, 0.7); for (let i = 0; i < 6; i++) line(seg((-15 + i * 6) * d, 5, (-12 + i * 6) * d, 4.6), "#dbe4f6", 1.5, 0.9, 0.7); } line(seg(-18 * d, 2, -26 * d, 15, 3 * d, 4 * d), "#dbe4f6", 1.8, 1, 0.8); });
  },
  vetBack: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 2.2 * k), p = wcut([[-9, y - 14], [a - 3, y + 3, -8], [a - 8, y + 48, -3], [B.waN - 10, w + 2, 5], [B.hiN - 16 + f_(1), H, -3], [0 + f_(2), H + 8, 4], [B.hiF + 15 + f_(3), H, 4], [B.waF + 9, w + 2, 3], [b + 8, y + 48, 5], [b + 3, y + 3, -3], [19, y - 13, -7]]); TORSO = [p];
    cel(p, r, { sh: 15, dsh: 7, hl: 6, line: 2, in: () => { if (S < 0.2) return; line(wseg(1, y + 12, 1 + f_(2), H + 8), r.d, 1.8, 0.85, 0.8); wcrease(a + 4, y + 62, -14, y + 88, 9, 10, r.d, 0.75, r.h); wcrease(b - 4, y + 62, 18, y + 88, -8, -9, r.d, 0.75, r.h); wcrease(B.waN, w - 16, -6, w - 4, 7, 7, r.d, 0.75, r.h); wcrease(B.waF, w - 16, 10, w - 4, -6, -7, r.d, 0.75, r.h); } });
    cel(wcut([[B.waN - 10, w + 2], [B.waF + 9, w + 2, -4], [B.waF + 11, w + 24, 0], [B.waN - 12, w + 25, 5]]), T.belt, { sh: 6, dsh: 3, hl: 2, line: 1.8 });
    cel(wspl([[-22, y + 2], [-20, y - 17], [2, y - 23], [25, y - 16], [28, y + 2], [3, y + 8]]), T.collar, { sh: 6, hl: 3, line: 1.8 });
  },
});
{
  const f0 = figure2, u0 = partU, l0 = leg2, pa = Actor.prototype.poseAt; figure2 = function (c, q, o) { return f0(c, c.crutch ? HEB.crutchQ(c, q) : q, o); };
  partU = function (c, B, z, tor, join) { if (c.crutch && HEB.cr && z.near === (HEB.cr.k === "n")) HEB.crutch(z.near, HEB.cr.T, HEB.cr.P); u0(c, B, z, tor, join); if (c.top.torn) HEB.torn(c, z); };
  leg2 = function (c, B, I, near, F_, toe, fx) { return c.ironleg && near !== (FLIP > 0) ? HEB.ironLeg(c, B, I, near, F_, toe, fx) : l0(c, B, I, near, F_, toe, fx); };
  // from behind the right foot stands on the right: the kit left the feet as from the front, and the legs crossed
  const st0 = Actor.prototype.stance; Actor.prototype.stance = function (foot, t) { const x = st0.call(this, foot, t), k = smooth((-Math.cos(this.psi(t)) - 0.2) / 0.4); if (k <= 0) return x; const X = this.W.x(t); return (foot === "R" ? x < X : x > X) ? X + (x - X) * (1 - 2 * k) : x; };
  // a pose may have other arms for the time he looks to the left (L: [near, far]): so the badge, the mug stay in the same hand; the left arm of a man with a crutch rests on it
  const _lr = new Map(), lr = (p, left, cr) => { const k = (left ? 1 : 0) + (cr ? 2 : 0); if (!(left && p.L) && !cr) return p; let m = _lr.get(p); if (!m) _lr.set(p, m = {}); if (m[k]) return m[k]; let [n, f] = left && p.L ? p.L.map(armRef) : [p.n, p.f]; if (cr) { if (left && hangs(n)) n = ARMS.crutchN; if (!left && hangs(f)) f = ARMS.crutchF; } return (m[k] = { ...p, n, f }); };
  Actor.prototype.poseAt = function (t) { const r = pa.call(this, t), cr = !!this.c.crutch; if (!cr && !r.p.L && !r.c.L) return r; const left = Math.sin(this.psi(t)) < 0; return { ...r, p: lr(r.p, left, cr), c: lr(r.c, left, cr) }; };
}
Object.assign(ARMS, {
  crutchN: A_([-4, 176, 40], [-1, 0.25, -0.5], "fist", [0.10, 1, 0.10], [0.72, 0, -0.69]), crutchF: A_([22, 176, 20], [0.8, 0.2, -1], "fist", [0.10, 1, 0.14], [-0.72, 0, 0.69]),
  // the right hand on the badge of the left breast: the finger taps
  tapN: { a: "chest", p: [-20, 0, 50], e: [-1, 0.7, 0.1], t: "point", d: [0.90, -0.34, 0.1], m: [0.3, 0.1, -0.95], wob: [5, 1.5, 9.5] }, tapF: { a: "chest", p: [31, 0, 46], e: [1, 0.6, 0], t: "point", d: [-0.92, -0.30, 0.1], m: [-0.3, 0.1, -0.95], z: "front", wob: [-5, 1.5, 9.5] },
});
P2.badge = pz("tapN", "hangF", { ...LGS.stand, cr: -0.02, hr: 0.02, L: ["hangN", "tapF"] }); P2.sip.L = ["hangN", "sipF"]; P2.mug.L = ["mugLN", "mugLF"]; P2.mug1.L = ["hangN", "mugLF"];
Object.assign(ARMS, { mugLF: ARMS.mugF, mugLN: ARMS.mugN });
Object.assign(HAIR2, {
  veteran: {
    pal: { out: "#141a30", line: "#4a5678", deep: "#66739a", dark: "#8794b8", base: "#b4c0dc", mid: "#d6e0f4", hi: "#f8fbff", spec: "#ffffff" },
    cap: [[29, -31], [33, -46], [24, -60], [4, -64.5], [-20, -62.5], [-42, -51], [-52, -30], [-49, -8], [-43, 8], [-36, 10], [-33, 0], [-31, -10], [-28, -22], [-20, -31], [-6, -36], [12, -38]],
    locks: {
      back: [{ p: [[-38, 2], [-46, 8], [-47, 14], [-50, 21]], w: 12, b: 0.4 }, { p: [[-32, 8], [-37, 17], [-37, 23], [-40, 30]], w: 11, b: 0.4 }],
      crown: [{ p: [[-38, -22], [-45, -23], [-50, -26], [-55, -30]], w: 13, b: 0.4, h: 0.5 }, { p: [[-34, -32], [-42, -36], [-47, -41], [-52, -47]], w: 14, b: 0.4, h: 0.6 }, { p: [[-26, -40], [-33, -46], [-37, -52], [-41, -59]], w: 14, b: 0.4, h: 0.7 }, { p: [[-15, -43], [-20, -51], [-23, -57], [-26, -65]], w: 14, b: 0.4, h: 0.8 }, { p: [[-4, -44], [-7, -53], [-9, -60], [-11, -67]], w: 14, b: 0.4, h: 0.8 }, { p: [[7, -43], [6, -53], [5, -60], [4, -66]], w: 14, b: 0.35, h: 0.8 }, { p: [[17, -42], [17, -51], [17, -57], [17, -63]], w: 13, b: 0.3, h: 0.7 }, { p: [[25, -37], [27, -45], [28, -51], [28, -57]], w: 10, b: -0.3, h: 0.5 }],
      side: [{ p: [[-38, -22], [-37, -6], [-32, 7], [-28.5, 20]], w: 14, b: -0.4, h: 0.5 }, { p: [[-33, -18], [-30, -4], [-26, 6], [-22.5, 15]], w: 8, b: -0.4, h: 0.4 }],
      beard: [],
      mous: [{ p: [[21, 27], [11, 28], [2, 34], [-4, 45]], w: 13, b: -0.55, h: 0.8 }, { p: [[17, 27], [8, 31], [2, 38], [1, 46]], w: 8, b: -0.4, h: 0.5 }, { p: [[22, 27], [28.5, 28], [33, 33.5], [35, 43]], w: 11, b: 0.55, h: 0.8 }],
    },
    feel: { back: [9, 3.6, 0.5, 0.08], crown: [10, 4.2, 0.5, 0.07], side: [9, 4, 0.5, 0.08], mous: [8, 3, 0.5, 0.09] },
    behind: (c, H_, N) => { const pal = H_.pal, cx = -3; HEB.mane(c, { ...N, crown: (N.crown || []).slice(0, 6) }, pal, { cx, skull: [[-49, -14], [-41, -48], [-4, -62], [34, -48], [44, -14], [38, 8], [30, 21, 1], [22, 16], [13, 26, 1], [4, 19], [-4, 28, 1], [-12, 19], [-20, 26, 1], [-28, 16], [-36, 21, 1], [-43, 8]], mid: [[-26, -38, -30, -14, -30, 12, 18, -0.3], [20, -38, 24, -14, 24, 12, 18, 0.3], [-12, -44, -14, -14, -13, 17, 18, -0.2], [8, -44, 9, -14, 7, 17, 18, 0.2]] }); },
  },
});
Object.assign(TOP, {
  // a black uniform with no shoulder straps
  veteran: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, f_ = (i, k = 1) => sw(i, 2.2 * k), R_ = FLIP > 0;
    const p = cut([[-15, y - 13], [a - 3, y + 3, -8], [a - 8, y + 48, -3], [B.waN - 10, w + 2, 5], [B.hiN - 16 + f_(1), H - 1, -3], [4 + f_(2), H + 8, 4], [B.hiF + 15 + f_(3), H - 2, 4], [B.waF + 9, w + 2, 3], [b + 8, y + 48, 5], [b + 3, y + 3, -3], [26, y - 12, -6]]); TORSO = [p];
    cel(p, r, { sh: 15, dsh: 7, hl: 6, line: 2, in: () => {
      line(cut([[24, y + 4], [27, y + 60, -2], [24, w + 6, 0], [25 + f_(2), H + 6, 0]], false), r.d, 2.2, 0.95, 0.9); if (S < 0.2) return;
      crease(a + 2, y + 66, -20, y + 92, 9, 10, r.d, 0.75, r.h); crease(b + 4, y + 68, 40, y + 92, -7, -8, r.d, 0.75, r.h); crease(B.waN - 2, w - 18, -12, w - 5, 8, 7, r.d, 0.75, r.h); crease(B.waF + 2, w - 18, 34, w - 5, -6, -7, r.d, 0.75, r.h); crease(B.waN - 4, w + 30, -14, H - 8, 6, 8, r.d, 0.75, r.h); } });
    // the pockets
    for (const [x, yy, k, h] of [[a + 32, y + 44, 1, 24], [b - 6, y + 43, 0.66, 24], [B.hiN + 14, w + 44, 1.05, 26], [B.hiF - 4, w + 43, 0.7, 26]]) { cel(cut([[x - 15 * k, yy], [x + 15 * k, yy], [x + 14 * k, yy + h, 0], [x - 14 * k, yy + h, 0]]), r, { sh: 4, line: 1.5 }); cel(cut([[x - 17 * k, yy - 6], [x + 17 * k, yy - 6], [x + 16 * k, yy + 5, 0], [x, yy + 10, 0], [x - 16 * k, yy + 5, 0]]), r, { sh: 3, hl: 2, line: 1.5 }); if (S > 0.3) { g.fillStyle = T.metal.b; g.fill(circP(x, yy + 3, 2.2)); } }
    for (let i = 0; i < 5; i++) { const yy = y + 20 + i * 25; cel(circP(15.4 + (i === 4 ? -0.6 : 0), yy > w - 4 ? yy + 16 : yy, 4), T.metal, { sh: 1.8, hl: 1.2, line: 1.4 }); }
    cel(cut([[B.waN - 10, w + 2], [B.waF + 9, w + 2, -4], [B.waF + 11, w + 24, 0], [B.waN - 12, w + 25, 5]]), T.belt, { sh: 6, dsh: 3, hl: 2, line: 1.8 }); cel(cut([[3, w + 3], [30, w + 3, -1], [30, w + 29, 0], [3, w + 29, 0]]), T.metal, { sh: 5, hl: 3, line: 1.8 }); if (S > 0.3) { g.fillStyle = T.belt.b; g.fill(cut([[9.5, w + 9.5], [24, w + 9.5], [24, w + 22.5], [9.5, w + 22.5]])); }
    at(R_ ? 37 : -20, y + 28, R_ ? 0.05 : -0.06, () => HEB.badge(15.5), R_ ? 0.9 : 1, 1);
  },
  veteranFront: (c, B, t, br) => {
    const T = c.top, r = T.collar, y = B.shY - br; cel(cut([[-20, y + 1], [-17, y - 17, 1], [7, y - 11, 4], [28, y - 19, 4], [31, y + 1, 0], [18, y + 9, -1], [12, y + 3, 0], [6, y + 9, 0]]), r, { sh: 6, hl: 3, line: 1.8 }); line(seg(11.6, y - 11, 12, y + 4), r.ink, 2, 0.95, 0.9); for (const [x, k] of [[-5, 1], [21.6, 0.72]]) cel(cut([[x - 7 * k, y - 8.6], [x + 7 * k, y - 6.4], [x + 7 * k, y + 1], [x - 7 * k, y - 1]]), T.torn, { sh: 1.6, line: 1.3 });
  },
});
Object.assign(CAST, {
  veteran: {
    name: "ВЕТЕРАН", size: 1.0, B: { ...BUILD.strong, shN: -60, shF: 50, shY: -200, waN: -42, waF: 40, waY: -84, hiN: -40, hiF: 37, neckW: 16, head: [15, -262], th: 164, sn: 158, aw: [23, 19, 15], lw: [32, 24, 17], hs: 1.02 }, skin: SKIN("#e2b8a4"), seed: 53, jaw: 1.2, chin: 1.0, nose: 1.8, hair2: "veteran", hair: { style: "none", r: ramp("#b4c0dc") },
    eyes: { iris: "#8fb0de", size: 0.86, tilt: -0.03, shape: "narrow" }, brows: { thick: 2.2, c: "#cfcbd6", y: -7.2 }, temper: HEB.temper(0.88, 1), crutch: 512, ironleg: "L",
    top: { k: "veteran", hem: 44, r: ramp("#3d4567", { sh: "#0a0d28", sk: 0.42, dk: 0.62, lk: 0.2, hk: 0.42 }), collar: ramp("#343b5a", { sh: "#090b24", lk: 0.2 }), cuff: ramp("#343b5a", { sh: "#090b24", lk: 0.2 }), torn: ramp("#7d8ab4", { sh: "#262c5e" }), belt: ramp("#2a2640", { sh: "#08081c", lk: 0.3 }), metal: ramp("#b8c8e4", { sh: "#3a4488" }), loose: 1.12, back2: HEB.vetBack },
    bottom: { r: ramp("#30364f", { sh: "#080a20" }), tuck: 1, loose: 1.02 }, shoes: { k: "boot", r: ramp("#232438", { lk: 0.36 }), sole: ramp("#0c0e22") },
    face2: (c, E, t, { Y, Q, jaw }) => {
      if (!E.arc && (E.open ?? 0.86) > 0.12) E.open = Math.min(0.92, (E.open ?? 0.86) * 0.82); HEB.old(c, Y, Q, jaw, 1.05); const sk = c.skin, L_ = FLIP < 0, sc = mixc(sk.l, "#ffffff", 0.25);
      // the scar of the left cheek
      const q = L_ ? [[-15, -12], [-12, 2], [-13, 16], [-9, 30]] : [[31.5, 14.5], [34, 20], [33.6, 26], [31, 31]], m = q.map(([x, y]) => [x + Y * 3.4, y + Q * 2.6 + (y > 24 ? jaw * 0.4 : 0)]); line(spl(m, false), sk.d, L_ ? 4.4 : 3.2, 0.9, 1.2); line(spl(m, false), sc, L_ ? 2.2 : 1.3, 1, 0.7); if (S > 0.4 && L_) for (const i of [1, 2]) line(seg(m[i][0] - 5, m[i][1] - 1, m[i][0] + 5, m[i][1] + 1), sk.d, 1.5, 0.8, 0.6);
    },
  },
});

// ==================== проводница ====================
{ const f0 = figure2; figure2 = function (c, q, o) { const p = HEB.o; HEB.o = o; f0(c, q, o); HEB.o = p; }; }
Object.assign(HEB, {
  // a ticket punch; k: 0 open .. 1 shut; origin: where the hand holds it, the jaws along +x
  punch: (k) => {
    const M = ramp("#a9b8d6", { sh: "#262c66", sk: 0.4 }), D = ramp("#3b3a5c", { sh: "#0d0e28" }), a = 0.16 * (1 - k); for (const d of [1, -1]) at(26, 0, a * d, () => { cel(cut([[-58, 11 * d], [-50, 16 * d, 0], [-20, 11 * d, -2 * d], [4, 4 * d, 1 * d], [4, -3 * d, 0], [-22, 4 * d, 2 * d]]), M, { sh: 3, hl: 2, line: 1.7 }); cel(cut([[-4, -5 * d], [26, 1 * d, 2 * d], [33, 1 * d, 0], [34, 11 * d, 0], [22, 13 * d, 0], [-2, 9 * d, 0]]), M, { sh: 3, hl: 2, line: 1.7 }); });
    cel(circP(26, 0, 6), D, { sh: 2, line: 1.6 }); at(50, 0, 0, () => cel(circP(3, 9, 4.6), D, { sh: 1.6, line: 1.4 }));
  },
  // the bag at her left hip; x: where, k: how wide it is drawn; arms: two steel arms stick out of it
  bag: (c, x, y, a, k, t, sw, far) => wat(x, y, a, () => {
    const r = far ? { ...c.bag, b: mixc(c.bag.b, c.bag.s, 0.3) } : c.bag, M = ramp("#b8c8e4", { sh: "#3a4488" }), s = sw(6, 1.2); if (c.arms) { const o = x < 0 ? -1 : 1, q = Math.sin(t * 2.3) * 0.02 + s * 0.004; at(o * -8, 26, o * 0.20 + q, () => HEB.steelArm(1, 0.80)); at(o * 22, 22, o * 0.50 + q * 1.6, () => HEB.steelArm(0, 0.84)); }
    // the tape of tickets
    const q = [[-24, 40], [-27 + s * 0.6, 62], [-23 + s * 1.4, 84], [-29 + s * 2.6, 108]], n = q.map(([X, Y]) => [X + 13, Y - 2]); cel(cut([...q, ...n.reverse()]), ramp("#e6edfb", { sh: "#44509a" }), { sh: 2, line: 1.5 }); if (S > 0.3) for (const [X, Y] of q.slice(1, 3)) line(seg(X, Y, X + 13, Y - 2), "#7f8fc0", 1.6, 0.9, 0.7);
    cel(cut([[-42, -14], [42, -14], [46, 46, -3], [38, 58, -4], [-38, 58, 0], [-46, 46, -4]]), r, { sh: 12, dsh: 5, hl: 4, line: 2 });
    cel(cut([[-45, -18], [45, -18], [46, 14, -2], [30, 30, -5], [-30, 30, 0], [-46, 14, -5]]), { ...r, b: mixc(r.b, r.l, 0.3) }, { sh: 9, dsh: 4, hl: 5, line: 1.9, in: () => { if (S > 0.3) line(cut([[-41, 10], [-28, 25, 4], [28, 25, 0], [41, 10, 4]], false), r.d, 1.6, 0.8, 0.7); } }); cel(cut([[-9, 20], [9, 20], [9, 38], [-9, 38]]), M, { sh: 4, hl: 2, line: 1.7 }); g.fillStyle = r.ink; g.fillRect(-3, 25, 6, 8);
  }, k),
  condBack: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, f_ = (i, k = 1) => sw(i, 2.6 * k), J = 24, d = FLIP; HEB.skirt(B, T.skirt, T.hem, f_, 0.42);
    const p = wcut([[-9, y - 13], [a - 2, y + 2, -8], [a - 5, y + 44, -3], [B.waN - 1, w, 5], [B.hiN - 11 + f_(1), J, 2], [0 + f_(2), J + 8, 5], [B.hiF + 11 + f_(3), J, 5], [B.waF + 1, w, 2], [b + 5, y + 44, 5], [b + 2, y + 2, -3], [18, y - 12, -7]]); TORSO = [p];
    cel(p, r, { sh: 14, dsh: 6, hl: 6, line: 1.9, in: () => { if (S < 0.2) return; for (const k of [-1, 1]) line(wcut([[1 + k * 24, y + 16], [1 + k * 14, w, -4 * k], [1 + k * 22, J, -3 * k]], false), r.d, 1.7, 0.8, 0.7); line(wcut([[B.waN - 2, w + 2], [0, w + 5, 2], [B.waF + 1, w + 2, 2]], false), T.white.b, 3, 1, 0.8); } });
    cel(wspl([[-30, y + 3], [-24, y - 14], [2, y - 21], [28, y - 13], [34, y + 4], [2, y + 18]]), T.collar, { sh: 6, hl: 3, line: 1.8 });
    cel(wcut([[d * 26 + 1, y - 9], [d * 38 + 1, y - 5], [-d * 44, w + 74, 2 * d], [-d * 56, w + 66, 0]]), T.strap, { sh: 3, hl: 2, line: 1.7 }); HEB.bag(c, -d * 52, 8, d * 0.05, 0.86, t, sw);
  },
});
HOLD.punch = (w, an, t, q) => { const u = (t * 0.9) % 1, k = u < 0.16 ? Math.sin(u / 0.16 * Math.PI) : 0; g.save(); g.translate(w[0], w[1]); g.rotate(an + 0.35); HEB.punch(k); g.restore(); };
P2.punch = pz("mugN", "hangF", { ...LGS.stand, cr: 0.02, cu: 0.03, hr: 0.06, hp: 0.25, L: ["hangN", "punchF"] });
ARMS.punchF = A_([104, 66, 62], [0.6, 1, -0.2], "grip", [0.55, -0.75, 0.34], [-0.72, -0.1, 0.65], FR_);
WEAR.kepi_conductor = (c, w, t, sway, o) => HEB.kepi(w.r, w.band, 0);
HEB.kepi = (r, D, back) => at(0, 0, back ? 0 : -0.05, () => {
  const M = ramp("#b8c8e4", { sh: "#3a4488" }); cel(spl([[-47, -24, 1], [-45, -46], [-42, -66], [-28, -77], [-3, -80], [23, -77], [34, -67], [38, -50], [41, -32, 1], [22, -22], [-3, -17], [-28, -18]]), r, { sh: 10, dsh: 4, hl: 5, line: 2, in: () => { const e = new Path2D(); e.ellipse(-4, -71, 33, 7, -0.03, 0, TAU); g.fillStyle = r.l; g.fill(e); line(e, r.d, 1.8, 0.9, 0.8); line(spl([[-52, -32], [-28, -26], [-3, -25], [22, -30], [46, -40]], false), D.b, 14, 1, 1); line(spl([[-52, -40], [-28, -34], [-3, -33], [22, -38], [46, -48]], false), "#dfe8fa", 2.6, 1, 0.8); } });
  if (back) return; cel(spl([[1, -20, 1], [22, -26], [41, -34, 1], [52, -28], [56, -20], [46, -14], [30, -15], [13, -12.5]]), D, { sh: 4, hl: 4, line: 1.9 });
  at(24, -47, -0.10, () => { cel(circP(0, 0, 9.6), M, { sh: 3, hl: 2, line: 1.7 }); if (S > 0.3) { line(circP(0, 0, 5), M.d, 1.6, 0.95, 0.7); for (let i = 0; i < 4; i++) line(seg(Math.cos(i * 0.785) * 5, Math.sin(i * 0.785) * 5, -Math.cos(i * 0.785) * 5, -Math.sin(i * 0.785) * 5), M.d, 1.1, 0.9, 0.5); } line(seg(-22, 3, -11, 0, 0, -3), M.b, 3.4, 1, 1); line(seg(11, 0, 17, 2, 0, -2), M.b, 3, 1, 0.8); }, 0.88, 1);
});
Object.assign(HAIR2, {
  conductor: {
    pal: { out: "#08101f", line: "#10243a", deep: "#17354c", dark: "#1f4a63", base: "#2d6680", mid: "#4a93ab", hi: "#8fd6e4", spec: "#e8fbff" },
    cap: [[34, -20], [37, -32], [28, -44], [6, -50], [-18, -50], [-37, -42], [-47, -26], [-48, -4], [-43, 12], [-34, 14], [-30, 0], [-28, -14], [-18, -24], [2, -26], [18, -22]],
    locks: {
      back: [{ p: [[-34, -4], [-50, 14], [-51, 36], [-38, 56]], w: 22, b: 0.55 }, { p: [[-26, 2], [-38, 20], [-38, 40], [-25, 57]], w: 20, b: 0.5 }, { p: [[-16, 4], [-24, 22], [-24, 40], [-14, 53]], w: 16, b: 0.4 }],
      crown: [{ p: [[-26, -30], [-45, -22], [-52, 4], [-46, 24]], w: 20, b: 0.5, h: 0.8 }],
      low: [{ p: [[-34, -16], [-46, 6], [-47, 30], [-33, 49]], w: 20, b: 0.55, h: 0.9 }],
      side: [{ p: [[-26, -24], [-33, 0], [-31, 26], [-17, 45]], w: 17, b: 0.55, h: 0.9 }, { p: [[31, -27], [40, -8], [41, 14], [34, 32]], w: 9, b: -0.5, h: 0.5 }],
      bangs: [{ p: [[4, -32], [-10, -24], [-20, -10], [-20, 8]], w: 13, b: 0.5, h: 0.6 }, { p: [[12, -33], [4, -22], [-6, -14], [-13, -4]], w: 13, b: 0.45, h: 0.7 }, { p: [[20, -33], [15, -21], [8, -13], [1, -7]], w: 12, b: 0.4, h: 0.7 }, { p: [[27, -31], [27, -19], [22, -11], [16, -7]], w: 11, b: 0.4, h: 0.6 }, { p: [[31, -30], [35, -18], [33, -9], [29, -5]], w: 9, b: 0.35, h: 0.5 }],
    },
    feel: { back: [6, 2.3, 0.46, 0.16], low: [6, 2.4, 0.46, 0.15], side: [6, 2.4, 0.46, 0.15], bangs: [8, 3.2, 0.5, 0.09] },
    behind: (c, H_, N, q) => { const pal = H_.pal; HEB.mane(c, { back: N.back, low: N.low, crown: N.crown }, pal, { cx: -3, skull: [[-48, -10], [-38, -40], [-4, -52], [31, -40], [42, -10], [44, 20], [34, 44], [18, 52], [-3, 53], [-24, 52], [-40, 44], [-50, 20]], mid: [[-22, -34, -40, 0, -24, 54, 24, 0.4], [16, -34, 34, 0, 18, 54, 24, -0.4], [-10, -40, -18, 0, -12, 56, 22, 0.3], [4, -40, 12, 0, 7, 56, 22, -0.3]] }); const w = (c.wear || []).find((x) => x.k === "kepi_conductor"); if (w) at(-3, 0, 0, () => { g.scale(-1, 1); HEB.kepi(w.r, w.band, 1); }); },
  },
});
Object.assign(TOP, {
  // the uniform of the night train: a short jacket in two rows of buttons, a skirt to the knee, a scarf
  conductor: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, f_ = (i, k = 1) => sw(i, 2.6 * k), J = 24, R_ = FLIP > 0; HEB.skirt(B, T.skirt, T.hem, f_, 0.42);
    const p = cut([[-15, y - 12], [a - 2, y + 2, -8], [a - 5, y + 44, -3], [B.waN - 1, w, 5], [B.hiN - 11 + f_(1), J - 2, 2], [10 + f_(2), J + 8, 5], [B.hiF + 11 + f_(3), J - 3, 5], [B.waF + 1, w, 2], [b + 6, y + 44, 5], [b + 2, y + 2, -3], [25, y - 11, -6]]); TORSO = [p];
    cel(p, r, { sh: 14, dsh: 6, hl: 6, line: 1.9, in: () => {
      line(cut([[33, y + 34], [30, w, 3], [32 + f_(2), J + 4, -2]], false), r.d, 2.2, 0.95, 0.9); line(cut([[36.4, y + 34], [33.4, w, 3], [35.4 + f_(2), J + 4, -2]], false), T.white.b, 1.8, 0.95, 0.7); line(cut([[B.hiN - 16, J - 9], [10, J + 1, 5], [B.hiF + 16, J - 10, 5]], false), T.white.b, 2.4, 1, 0.8);
      if (S < 0.2) return; crease(a + 6, y + 64, -14, y + 78, 8, 7, r.d, 0.75, r.h); crease(b - 2, y + 62, 34, y + 76, -6, -7, r.d, 0.75, r.h); crease(B.waN + 3, w - 16, -8, w - 3, 7, 6, r.d, 0.75, r.h); crease(B.waN, w + 12, -10, w + 30, 6, 8, r.d, 0.75, r.h); } });
    for (let i = 0; i < 4; i++) for (const [x, k] of [[-4 + i * 1.2, 1], [25 - i * 0.4, 0.8]]) cel(circP(x, y + 52 + i * 24, 3.8 * k), T.metal, { sh: 1.6, hl: 1.1, line: 1.4 });
    // the lapels, the scarf
    HEB.neck(c, y, 6, 14); g.fillStyle = T.white.b; g.fill(cut([[-10, y - 2], [22, y - 2], [12, y + 34, 0]])); cel(cut([[-15, y - 13], [-33, y - 6, 3], [-32, y + 16, 1], [8, y + 44, 2], [-9, y + 6, -2]]), T.collar, { sh: 6, hl: 3, line: 1.8 }); cel(cut([[24, y - 12], [37, y - 5, -3], [36, y + 16, -1], [13, y + 43, -1], [21, y + 6, 1]]), { ...T.collar, b: mixc(T.collar.b, T.collar.s, 0.34) }, { sh: 5, line: 1.8 });
    cel(R_ ? cut([[a + 19, y - 9], [a + 31, y - 12], [B.hiF + 7, 0, -4], [B.hiF - 4, 6, 0]]) : cut([[b - 6, y - 8], [b - 16, y - 11], [B.hiN - 6, -2, 4], [B.hiN + 6, 6, 0]]), T.strap, { sh: 3, hl: 2, line: 1.7 });
    if (!(HEB.o?.holdN || HEB.o?.holdF)) { const x = R_ ? B.hiN + 20 : B.hiF - 12; line(seg(x + 2, w + 26, x + f_(9, 0.4), 16, -4, 4), T.metal.b, 2.4, 1, 0.9); at(x + f_(9, 0.4), 22, 1.35, () => HEB.punch(0.6), 0.8); }
  },
  conductorFront: (c, B, t, br, sw) => {
    const T = c.top, s = T.scarf, y = B.shY - br, k = sw(2, 1.2); cel(cut([[10, y + 5], [22 + k, y + 28, 2], [12 + k, y + 36, 0], [4, y + 14, 0]]), { ...s, b: mixc(s.b, s.s, 0.3) }, { sh: 3, line: 1.6 }); cel(cut([[3, y + 6], [-1 + k, y + 33, -2], [-12 + k, y + 27, 0], [-4, y + 8, 0]]), s, { sh: 4, hl: 2, line: 1.6 }); cel(cut([[-16, y - 3], [-14, y - 17, 0], [5, y - 11, 4], [24, y - 18, 4], [26, y - 4, 0], [6, y + 9, -4]]), s, { sh: 5, hl: 3, line: 1.8 }); cel(spl([[-2, y + 2], [6, y - 3], [14, y + 2], [12, y + 12], [6, y + 15], [0, y + 12]]), s, { sh: 4, hl: 3, line: 1.7 });
  },
});
Object.assign(CAST, {
  conductor: {
    name: "ПРОВОДНИЦА", fem: 1, size: 0.99, B: { ...BUILD.slim, shN: -47, shF: 38, shY: -198, waN: -31, waF: 27, waY: -88, hiN: -41, hiF: 36, neckW: 11, head: [12, -268], th: 170, sn: 162, aw: [18, 15, 12], lw: [30, 21, 14], hs: 0.92 }, skin: SKIN("#ecc4b2"), seed: 61, jaw: -0.2, chin: 0.9, nose: 0.9, hair2: "conductor", hair: { style: "none", r: ramp("#2d6680") },
    eyes: { iris: "#5fc6d8", size: 1.0, tilt: 0.02 }, brows: { thick: 1.0, c: "#16303f", y: -8.6 }, lips: "#b3587a", blush: 0.2, temper: HEB.temper(0.86, 1), wear: [{ k: "kepi_conductor", r: ramp("#4c6cb0", { sh: "#141a52", sk: 0.42 }), band: ramp("#23284a", { lk: 0.4 }) }], glove: ramp("#e9effb", { sh: "#44509a", sk: 0.32 }),
    top: { k: "conductor", hem: 128, long: 1, r: ramp("#4c6cb0", { sh: "#141a52", sk: 0.42, dk: 0.62 }), skirt: ramp("#41609f", { sh: "#121748", sk: 0.42 }), collar: ramp("#5c7fc4", { sh: "#1a2260" }), cuff: ramp("#e4ebfa", { sh: "#44509a" }), white: ramp("#e4ebfa", { sh: "#44509a" }), scarf: ramp("#5fd0d8", { sh: "#14407a" }), strap: ramp("#5a4668", { sh: "#1a1238" }), metal: ramp("#b8c8e4", { sh: "#3a4488" }), loose: 1.04, back2: HEB.condBack }, bag: ramp("#6d5578", { sh: "#1f1540", sk: 0.42 }),
    backItem: (t, sw) => { if (FLIP > 0 && !HEB.q.back) HEB.bag(HEB.who, 57, 22, -0.06, 0.8, t, sw, 1); }, chest: (B, br, t, sw) => { if (FLIP < 0) HEB.bag(HEB.who, -46, 16, 0.05, 0.92, t, sw); },
    bottom: { r: ramp("#343a5e"), loose: 0.66 }, shoes: { k: "boot", r: ramp("#2b2d4e", { lk: 0.4 }), sole: ramp("#10132e") },
    face2: (c, E, t, { Y, Q }) => { if (!E.arc && (E.open ?? 0.86) > 0.12 && (E.open ?? 0.86) < 1.05) E.open = (E.open ?? 0.86) * 0.80; if (S > 0.3) { g.fillStyle = c.skin.d; g.fill(circP(-9 + Y * 3.6, 23 + Q * 2.8, 1.7)); } },
  },
});
{ const f0 = figure2; figure2 = function (c, q, o) { const p = HEB.who, z = HEB.q; HEB.who = c; HEB.q = q; f0(c, q, o); HEB.who = p; HEB.q = z; }; }
CAST.conductor_arms = { ...CAST.conductor, arms: 1 };

// ==================== инженер ====================
Object.assign(HEB, {
  // a round hole burnt through the cloth: a scorched halo, a black ragged edge, what is under it
  burn: (x, y, R, s = 0, fill = "#2a1f3e") => {
    const P_ = (k, w) => { const L = []; for (let i = 0; i < 11; i++) { const a = i * TAU / 11, q = R * k * (1 + w * 0.62 * (hash(i * 3.7 + s) - 0.5)); L.push([x + Math.cos(a) * q, y + Math.sin(a) * q]); } return L; };
    g.fillStyle = "rgba(38,28,66,.42)"; g.fill(wspl(P_(1.55, 0.3))); g.fillStyle = "#17122b"; g.fill(wspl(P_(1.12, 0.34))); g.fillStyle = fill; g.fill(wspl(P_(0.70, 0.3))); if (S > 0.4) { g.fillStyle = "rgba(255,255,255,.16)"; g.fill(wspl([[x - R * 0.4, y + R * 0.30], [x, y + R * 0.52], [x + R * 0.42, y + R * 0.26], [x, y + R * 0.36]])); }
  },
  // smoke over a hero (called from his field after): drawn after him in the light of the scene, rises straight up on the screen however he stands; the point HEB.smk is left by his drawing
  smoke: (A, q, t, s) => {
    const X = wX(q.X + q.d * HEB.smk[0] * q.s), Y = wY(q.gy + HEB.smk[1] * q.s), sg = X < wX(A.part("head", q)[0]) ? -1 : 1, n = 34, o = HEB.smk[2] ? 1 : 0, C = (u) => [X + (sg * ((o ? 16 : 0) + (o ? 40 : 6) * u + 46 * u * u) + Math.sin(u * 9 - t * 2.1) * 15 * u + Math.sin(u * 3.1 - t * 0.8) * 8 * u) * s, Y - 190 * Math.pow(u, 0.92) * s];
    for (const [k, col, al] of [[1, "#7c8cd8", 0.34], [0.64, "#e4ebff", 0.40]]) for (let i = 0; i < n; i++) { const u = (t * 0.26 + i / n) % 1, [x, y] = C(u), a = Math.pow(1 - u, 1.15), r = (4.2 + 17 * Math.pow(u, 0.8)) * (0.7 + 0.6 * hash(i * 3.3)); puff(x + (hash(i * 1.7) - 0.5) * 20 * u * s, y, Math.max(k > 0.9 ? 0.9 : 0.6, r * k * s), rgba(col, al * a)); }
    flushF();
  },
  // holes on the sleeves; the one on the right shoulder still smokes
  engArm: (c, z, q) => { const R_ = z.near === q.nearR, U = z.U, F = z.F, B_ = (L, u, v, r, s) => { const p = L.at(u, v); HEB.burn(p[0], p[1], r * (z.near ? 1 : 0.9), s); }; if (z.f < 0.6) B_(F, R_ ? 0.34 : 0.52, R_ ? 3 : -4, R_ ? 5 : 6.4, R_ ? 1 : 2); if (R_) { B_(U, 0.10, 1, 9, 4); HEB.smk = [...U.at(0.10, 1), z.near ? 0 : 1]; } else B_(U, 0.42, 3, 5.4, 6); },
  engLeg: (c, o) => { const R_ = o.near === (FLIP > 0), m = (a, b, u) => [mixn(a[0], b[0], u), mixn(a[1], b[1], u)], B_ = (p, dx, r, s) => HEB.burn(p[0] + dx, p[1], r * (o.near ? 1 : 0.9), s); if (R_) { B_(m(o.hip, o.k, 0.60), 5, 9, 11); B_(m(o.k, o.ft, 0.30), -5, 6.4, 12); } else { B_(m(o.hip, o.k, 0.84), -3, 7, 13); B_(m(o.k, o.ft, 0.52), 4, 8.4, 14); } },
  engBack: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, d = FLIP, p = wcut([[-9, y - 13], [a - 2, y + 2, -7], [a - 6, y + 48, -3], [B.waN - 7, w, 3], [B.hiN - 7, -4, -2], [B.hiN - 4, 18, -3], [1, 26, -2], [B.hiF + 4, 18, -2], [B.hiF + 7, -4, -3], [B.waF + 7, w, -2], [b + 6, y + 48, 3], [b + 2, y + 2, -3], [18, y - 12, -6]]); TORSO = [p];
    cel(p, r, { sh: 14, dsh: 6, hl: 5, line: 1.9, in: () => { if (S < 0.2) return; line(wseg(1, y + 8, 1, 24), r.d, 1.9, 0.85, 0.8); line(wcut([[a, y + 34], [1, y + 40, 3], [b, y + 34, 3]], false), r.d, 1.7, 0.8, 0.7); wcrease(a + 4, y + 66, -10, y + 90, 8, 9, r.d, 0.75, r.l); wcrease(b - 4, y + 66, 14, y + 90, -7, -8, r.d, 0.75, r.l); wcrease(B.waN - 4, w - 14, -4, w + 4, 8, 8, r.d, 0.75, r.l); wcrease(B.waF + 3, w - 14, 8, w + 4, -7, -7, r.d, 0.75, r.l); } });
    HEB.burn(1 + d * 18, y + 58, 10, 21); HEB.burn(1 - d * 20, y + 96, 7, 22); HEB.burn(1 + d * 9, w + 8, 6, 23); HEB.engBelt(c, B, 1);
    wat(1 + d * 22, -10, 0.12 * d, () => { const M = ramp("#a9b8d6", { sh: "#262c66" }); cel(cut([[-5, -44], [5, -44], [5, 6], [-5, 6]]), M, { sh: 3, hl: 2, line: 1.7 }); cel(cut([[-5, -42], [-13, -52, -2], [-11, -68, -2], [-4, -70, 0], [-4, -58, 0], [4, -58, 0], [4, -70, 0], [11, -68, 0], [13, -52, -2], [5, -42, -2]]), M, { sh: 4, hl: 2, line: 1.7 }); cel(cut([[-14, -14], [14, -14], [13, 14, -1], [-13, 14, 0]]), T.belt, { sh: 4, line: 1.7 }); });
    cel(wspl([[-31, y + 3], [-25, y - 13], [2, y - 19], [29, y - 12], [35, y + 4], [2, y + 17]]), T.collar, { sh: 6, hl: 3, line: 1.8 });
  },
  engBelt: (c, B, back) => { const T = c.top, w0 = -26; cel(wcut([[B.hiN - 6, w0], [B.hiF + 6, w0 - 1, back ? 3 : -4], [B.hiF + 8, w0 + 17, 0], [B.hiN - 8, w0 + 18, back ? -3 : 5]]), T.belt, { sh: 5, dsh: 2, hl: 2, line: 1.7 }); },
});
{ const f0 = figure2; let on = 0; figure2 = function (c, q, o) { const p = HEB.t; HEB.t = o.t; if (c.after && !on) { on = 1; const a0 = actorGlow; actorGlow = function (A, q, t, lead, s) { a0(A, q, t, lead, s); A.c.after?.(A, q, t, s); }; } f0(c, q, o); HEB.t = p; }; }
Object.assign(HAIR2, {
  engineer: {
    pal: { out: "#12101f", line: "#2a2538", deep: "#433d58", dark: "#645d7a", base: "#968ea6", mid: "#c0b9cc", hi: "#efeaf6", spec: "#ffffff" },
    cap: [[32, -24], [34, -36], [25, -48], [6, -54], [-16, -54], [-36, -45], [-46, -28], [-46, -8], [-41, 6], [-35, 10], [-33, 0], [-31, -10], [-27, -20], [-14, -28], [2, -30], [18, -29]],
    locks: {
      back: [{ p: [[-34, -2], [-50, 4], [-62, 4], [-76, -2]], w: 15, b: 0.4 }, { p: [[-30, 6], [-44, 16], [-54, 20], [-66, 20]], w: 13, b: 0.4 }],
      crown: [
        { p: [[-34, -14], [-56, -20], [-70, -30], [-88, -34]], w: 17, b: -0.35, h: 0.6 }, { p: [[-30, -26], [-52, -42], [-62, -56], [-80, -66]], w: 19, b: 0.4, h: 0.8 }, { p: [[-22, -34], [-38, -58], [-42, -76], [-58, -92]], w: 20, b: -0.35, h: 0.9 }, { p: [[-12, -38], [-20, -66], [-20, -86], [-32, -108]], w: 20, b: 0.4, h: 1 }, { p: [[-1, -39], [-4, -68], [0, -90], [-8, -118]], w: 20, b: -0.35, h: 1 }, { p: [[9, -38], [12, -66], [20, -84], [17, -110]], w: 19, b: 0.4, h: 0.9 }, { p: [[18, -36], [26, -58], [38, -72], [40, -94]], w: 17, b: -0.35, h: 0.8 }, { p: [[25, -31], [38, -46], [50, -54], [57, -70]], w: 14, b: 0.4, h: 0.6 }],
      side: [{ p: [[-34, -18], [-38, -6], [-36, 4], [-43, 14]], w: 11, b: 0.4, h: 0.4 }],
    },
    feel: { back: [8, 3, 0.4, 0.09], crown: [7.4, 2.7, 0.36, 0.10], side: [9, 4, 0.5, 0.08] },
    // the ends are burnt
    char: (L) => { for (const [l, n] of L || []) { const m = n.length - 1, a = n[m], b = n[m - 1], c = n[m - 2]; g.fillStyle = "#1a1430"; const dx = b[1] - a[1], dy = a[0] - b[0], k = l.w * 0.20 / (Math.hypot(dx, dy) || 1); g.fill(cut([[b[0] + dx * k, b[1] + dy * k], [a[0], a[1]], [b[0] - dx * k, b[1] - dy * k], [mixn(b[0], c[0], 0.3), mixn(b[1], c[1], 0.3)]])); } },
    knot: (H_, f, N) => H_.char(N.crown),
    behind: (c, H_, N) => { const pal = H_.pal, cx = -3; const cr = (N.crown || []).slice(0, 4), m = (N.crown || []).slice(4, 5); layerOf(m, pal, 0); HEB.mane(c, { ...N, crown: cr }, pal, { cx, skull: [[-46, -10], [-37, -41], [-4, -55], [30, -42], [41, -10], [38, 10], [33, 26, 1], [25, 16], [19, 24, 1], [13, 19], [5, 33, 1], [-4, 20], [-9, 25, 1], [-15, 18], [-24, 32, 1], [-30, 17], [-38, 23, 1], [-44, 10]], mid: [[-24, 14, -34, -18, -26, -58, 22, 0.4], [18, 14, 28, -18, 20, -58, 22, -0.4], [-14, 15, -20, -20, -16, -62, 20, -0.3], [8, 15, 14, -20, 10, -62, 20, 0.3]] }); H_.char([...cr, ...m, ...HEB.mir(cr, cx)]); },
  },
});
Object.assign(TOP, {
  // overalls with round burns, a belt for the tools
  engineer: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, R_ = FLIP > 0, p = cut([[-15, y - 12], [a - 2, y + 2, -7], [a - 6, y + 48, -3], [B.waN - 7, w, 3], [B.hiN - 7, -4, -2], [B.hiN - 4, 18, -3], [6, 26, -2], [B.hiF + 4, 18, -2], [B.hiF + 7, -4, -3], [B.waF + 7, w, -2], [b + 6, y + 48, 3], [b + 2, y + 2, -3], [25, y - 11, -6]]); TORSO = [p];
    cel(p, r, { sh: 14, dsh: 6, hl: 5, line: 1.9, in: () => {
      if (S < 0.2) return; crease(a + 4, y + 66, -12, y + 86, 8, 9, r.d, 0.75, r.l); crease(b + 2, y + 66, 36, y + 86, -6, -8, r.d, 0.75, r.l); crease(B.waN - 4, w - 16, -12, w + 4, 8, 8, r.d, 0.75, r.l); crease(B.waF + 3, w - 14, 28, w + 4, -6, -7, r.d, 0.75, r.l); crease(B.hiN - 4, 2, -8, 14, 6, 6, r.d, 0.75, r.l); } });
    // the open neck, the zip
    g.fillStyle = T.under.b; g.fill(cut([[-13, y - 8], [24, y - 8], [22, y + 20, 0], [14, y + 50, -2], [0, y + 20, -2]])); if (S > 0.3) for (let i = 0; i < 4; i++) line(seg(-4 + i * 3, y + 14 + i * 9, 24 - i * 2.4, y + 12 + i * 9, 0, 2), T.under.s, 2, 0.7, 0.8); HEB.neck(c, y, 6, 14); line(cut([[-12, y + 2], [0, y + 22, 1], [14, y + 50, 1], [22, y + 22, 1], [25, y + 2, 0]], false), r.ink, 3, 1, 1);
    line(cut([[14, y + 50], [15, w, 1], [11, 22, -1]], false), r.ink, 4, 1, 1); line(cut([[14, y + 50], [15, w, 1], [11, 22, -1]], false), T.metal.b, 1.8, 1, 0.8); cel(cut([[11, y + 50], [17.5, y + 50], [16.5, y + 63], [12, y + 63]]), T.metal, { sh: 1.5, line: 1.3 });
    // a pocket with a screwdriver and a pencil
    const px = R_ ? a + 28 : b - 9, pk = R_ ? 1 : 0.68; for (const [dx, col] of [[-7, "#6fc3d6"], [4, "#a88fc8"]]) cel(cut([[px + dx * pk - 3, y + 32], [px + dx * pk + 3, y + 32], [px + dx * pk + 3, y + 52], [px + dx * pk - 3, y + 52]]), ramp(col), { sh: 1.6, line: 1.4 }); cel(cut([[px - 15 * pk, y + 44], [px + 15 * pk, y + 44], [px + 14 * pk, y + 72, -1], [px - 14 * pk, y + 72, 0]]), r, { sh: 4, line: 1.6 });
    HEB.burn(R_ ? 33 : -26, y + 64, 9, 31, T.under.s); HEB.burn(R_ ? -20 : 34, y + 92, 7.4, 32); HEB.burn(R_ ? 24 : -4, w - 10, 6, 33); HEB.burn(R_ ? -10 : 24, w + 26, 8, 34, T.under.s); HEB.engBelt(c, B, 0);
    { const x = R_ ? B.hiN + 9 : B.hiF - 6, k = R_ ? 1 : 0.8; cel(cut([[x - 17 * k, -22], [x + 15 * k, -22], [x + 15 * k, 12, -3], [x - 16 * k, 13, 0]]), T.belt, { sh: 6, hl: 2, line: 1.8 }); cel(cut([[x - 19 * k, -25], [x + 17 * k, -25], [x + 16 * k, -8, -1], [x, -3, 0], [x - 18 * k, -8, 0]]), { ...T.belt, b: T.belt.l }, { sh: 4, line: 1.6 }); const h = R_ ? B.hiF - 5 : B.hiN + 8; line(circP(h, -2, 10), T.metal.ink, 6.4, 1, 1); line(circP(h, -2, 10), T.metal.b, 3.4, 1, 1); }
  },
  engineerFront: (c, B, t, br) => { const T = c.top, r = T.collar, y = B.shY - br; cel(cut([[-15, y - 13], [-33, y - 6, 3], [-30, y + 22, 2], [-4, y + 16, 0], [-10, y + 2, 0]]), r, { sh: 6, hl: 3, line: 1.8 }); cel(cut([[24, y - 12], [37, y - 5, -3], [38, y + 20, -2], [21, y + 17, 0], [23, y + 2, 0]]), { ...r, b: mixc(r.b, r.s, 0.34) }, { sh: 5, line: 1.8 }); },
});
Object.assign(CAST, {
  engineer: {
    name: "ИНЖЕНЕР", size: 0.967, B: { ...BUILD.lean, shN: -47, shF: 38, shY: -206, waN: -28, waF: 25, waY: -90, hiN: -34, hiF: 30, neckW: 9.5, head: [15, -284], th: 180, sn: 174, up: 126, fo: 112, aw: [16, 13.5, 10], lw: [26, 19, 14], hs: 0.98 }, skin: SKIN("#e8c0aa"), seed: 71, jaw: -0.8, chin: 1.5, nose: 2.0, hair2: "engineer", after: (A, q, t, s) => { if (HEB.smk) HEB.smoke(A, q, t, s); }, hair: { style: "none", r: ramp("#8a7daa") },
    eyes: { iris: "#4fd0c4", size: 1.1, tilt: 0 }, brows: { thick: 1.0, c: "#1c1630", y: -13 }, bounce: 0.35, temper: HEB.temper(1.18, 0.8), armItem: HEB.engArm, legItem: HEB.engLeg, glove: ramp("#4a4c70", { sh: "#12143a", lk: 0.24 }),
    top: { k: "engineer", hem: 20, r: ramp("#8cb0ba", { sh: "#1c3060", sk: 0.42, dk: 0.62 }), collar: ramp("#7a9ea9", { sh: "#182a58" }), cuff: ramp("#6d8f9c", { sh: "#182a58" }), under: ramp("#d9e2f2", { sh: "#5a66a0" }), belt: ramp("#4b4264", { sh: "#150f30", lk: 0.24 }), metal: ramp("#b8c8e4", { sh: "#3a4488" }), loose: 1.24, back2: HEB.engBack },
    bottom: { r: ramp("#8cb0ba", { sh: "#1c3060", sk: 0.42, dk: 0.62 }), tuck: 1, loose: 1.16 }, shoes: { k: "boot", r: ramp("#37385c", { lk: 0.3 }), sole: ramp("#10132e"), w: 1.06 },
    face2: (c, E, t, { Y, Q, jaw }) => {
      if (!E.arc && (E.open ?? 0.86) > 0.3) E.open = Math.min(1.2, (E.open ?? 0.86) * 1.14); const sk = c.skin, x = Y * 3.8, y = Q * 3; g.save(); g.clip(HEB.face(c, Y, Q, jaw)); const col = "rgba(40,44,92,.60)", M_ = (L) => { g.fillStyle = col; g.fill(spl(L.map(([X, Y_, k]) => [X + x, Y_ + y + (Y_ > 28 ? jaw * 0.6 : 0), k]))); };
      // smears of soot; round the eyes it is clean: there were goggles
      M_([[-30, -30], [-8, -36], [20, -36], [40, -26], [38, -12], [30, -17], [22, -10], [13, -16], [2, -10], [-8, -15], [-18, -8], [-30, -14]]); M_([[-32, 2], [-20, 14], [-14, 23], [-4, 25], [3, 30], [-2, 36], [-9, 33], [-13, 40], [-21, 31], [-27, 25], [-36, 14]]); M_([[31, 22], [40, 18], [40, 34], [33, 37], [29, 30]]); M_([[14, -2], [22, -1], [31, 17], [27, 23], [18, 20]]); M_([[8, 45], [18, 43], [26, 46], [20, 54], [10, 53]]);
      for (const [cx, cy, a, b] of [[1.2, 8.6, 17, 16.4], [27, 8.2, 11.8, 15]]) { const p = new Path2D(); p.ellipse(cx + x, cy + y, a, b, 0, 0, TAU); g.fillStyle = sk.b; g.fill(p); line(p, sk.s, 2, 0.9, 0.8); } g.restore();
      if (S > 0.3) for (const q of [[18, 26, 8, 36, -3, -1], [-14, -14, -4, -18, 0, -2]]) line(seg(q[0] + x, q[1] + y, q[2] + x, q[3] + y, q[4], q[5]), sk.d, 1.5, 0.6, 0.7);
    },
  },
});

// ==================== доспех ====================
// An empty suit put together from plates of different suits. Nobody is inside: dark tubes between the plates, a black hole in the helmet.
// In the cast: armsOff: [t of the right arm, t of the left one] (null: stays), armsGone: [t, t] (somebody took the arm from the floor), fall: t (the whole suit goes to pieces). A time below zero: it happened before the shot.
Object.assign(HEB, {
  mt: (() => { const M = (b, sh = "#151a50") => ramp(b, { sh, sk: 0.44, dk: 0.66, lk: 0.46, hk: 0.85 }); return { steel: M("#9db0d4"), blue: M("#567ac0"), violet: M("#8377b8"), plum: M("#8e5880", "#1c1244"), dark: M("#49548a"), hole: { ...ramp("#15132f", { sh: "#05051a" }), ink: "#04040f" } }; })(),
  big: (near) => near !== (FLIP > 0),                                   // his left arm and left leg are the big ones
  pl: (p, r, o = {}) => cel(p, r, { sh: o.sh ?? 8, dsh: o.dsh ?? 4, hl: o.hl ?? 3.5, line: o.line ?? 2.2, in: () => { if (o.gl) line(o.gl, r.h, o.gw ?? 4, 0.7, 0.8); if (S > 0.2) o.in?.(r); } }),
  rv: (L, r, k = 2.6) => { if (S < 0.28) return; for (const [x, y] of L) { g.fillStyle = r.ink; g.fill(wcirc(x, y, k)); g.fillStyle = r.h; g.fill(wcirc(x - k * 0.25, y - k * 0.3, k * 0.5)); } },
  // the parts of an arm; each one hangs down from its joint at 0, 0
  arU: (b, L, R) => {
    const m = HEB.mt, k = b ? 1.5 : 1, w = 10.5 * k, r = R(b ? m.blue : m.violet), a = L * 0.26, z = L * 0.84; cel(tube([[0, -6, w], [0, L * 0.5, w * 0.96], [0, L + 2, w * 0.9]]), m.hole, { sh: 4, line: 2, in: () => { if (S > 0.25) for (let i = 0; i < 10; i++) line(seg(-w, L * i * 0.1, w, L * i * 0.1, 0, 5), "#37346e", 2, 0.9, 0.7); } });
    HEB.pl(cut([[-15 * k, a], [15 * k, a, 3], [13.5 * k, z, 2], [-13.5 * k, z, 3]]), r, { gl: seg(-7 * k, a + 7, -6.5 * k, z - 9), in: () => line(seg(-15 * k, z - 7, 15 * k, z - 7, 0, 5), r.d, 2, 0.9, 0.8) }); HEB.rv([[-9 * k, a + 7], [9 * k, a + 7]], r);
  },
  arF: (b, L, R) => {
    const m = HEB.mt, w = b ? 14 : 9.6; cel(tube([[0, 0, w], [0, L * 0.86, w * 0.8]]), m.hole, { sh: 4, line: 2 });
    if (b) {
      const r = R(m.steel), d = R(m.dark); HEB.pl(cut([[-21, L * 0.12], [21, L * 0.12, 4], [30, L * 0.42, 3], [25, L * 0.84, 2], [32, L * 1.03, -1], [-31, L * 1.03, 5], [-24, L * 0.84, -1], [-29, L * 0.42, 2]]), r, { sh: 11, dsh: 5, gl: seg(-14, L * 0.24, -13, L * 0.80, -4, 0), gw: 5, in: () => line(seg(-32, L * 0.92, 33, L * 0.92, 0, 7), r.d, 2.4, 0.9, 0.8) });
      HEB.pl(cut([[-31, L * 0.36], [32, L * 0.36, 5], [30.5, L * 0.56, 1], [-30.5, L * 0.56, 5]]), d, { sh: 9 }); HEB.rv([[-20, L * 0.485], [-4, L * 0.51], [13, L * 0.50], [25, L * 0.475]], d, 3);
    } else { const r = R(m.blue); HEB.pl(cut([[-13, L * 0.14], [13, L * 0.14, 2], [14, L * 0.40, 2], [10.4, L * 0.80, 1], [16, L * 0.99, -1], [-15, L * 0.99, 3], [-10.4, L * 0.80, -1], [-14, L * 0.40, 1]]), r, { sh: 7, gl: seg(-6, L * 0.24, -5, L * 0.76, -2, 0), gw: 3, in: () => line(seg(-15, L * 0.86, 15, L * 0.86, 0, 4), r.d, 2, 0.9, 0.8) }); }
    HEB.arE(b, R);
  },
  arE: (b, R) => { const m = HEB.mt, e = R(b ? m.plum : m.steel), q = b ? 20 : 13.5; HEB.pl(circP(0, 0, q), e, { sh: b ? 7 : 5, hl: 3 }); HEB.rv([[0, 0]], e, b ? 4 : 3); },
  arP: (b, R) => {
    const m = HEB.mt; if (b) {
      const d = R(m.dark), v = R(m.violet), r = R(m.plum); HEB.pl(cut([[-37, 26], [36, 24, 5], [30, 56, 2], [-32, 58, 7]]), d, { sh: 9 }); HEB.pl(cut([[-44, 6], [43, 4, 5], [38, 38, 3], [-40, 40, 8]]), v, { sh: 10, gl: seg(-32, 26, -18, 32, 0, 2), gw: 3 });
      HEB.pl(spl([[-51, 14], [-48, -14], [-28, -37], [4, -44], [34, -33], [49, -8], [48, 13], [26, 23], [-6, 27], [-34, 23]]), r, { sh: 14, dsh: 7, hl: 5, gl: seg(-33, -8, -8, -29, -5, -5), gw: 6, in: () => { line(spl([[-52, 4], [-32, 12], [-6, 16], [26, 12], [50, 3]], false), r.d, 2.4, 0.95, 0.9); line(spl([[-52, 7], [-32, 15], [-6, 19], [26, 15], [50, 6]], false), r.l, 1.6, 0.8, 0.7); } }); HEB.rv([[-36, 3], [-14, 8], [10, 8], [33, 2]], r, 3);
    } else { const d = R(m.dark), r = R(m.steel); HEB.pl(cut([[-20, 12], [20, 11, 3], [17, 35, 2], [-17, 36, 5]]), d, { sh: 6 }); HEB.pl(spl([[-27, 12], [-26, -8], [-12, -24], [8, -26], [24, -13], [28, 10], [14, 18], [-12, 20]]), r, { sh: 9, dsh: 4, gl: seg(-16, -4, -3, -15, -3, -3), gw: 4 }); HEB.rv([[-17, 8], [17, 7]], r); }
  },
  // a hand of steel, open, fingers down
  arH: (b, R) => { const m = HEB.mt, r = R(b ? m.steel : m.dark), k = b ? 1.55 : 1.06, sg = (x, y, w, h, a, f) => at(x, y, a, () => { HEB.pl(cut([[-w, 0], [w, 0, 1], [w * 0.9, h, 1], [-w * 0.9, h, 2]]), r, { sh: 2.4, dsh: 0, hl: 1.2, line: 1.5 }); f?.(h); }); g.save(); g.scale(k, k); sg(-14, 7, 4, 14, 0.62, (h) => sg(0, h - 1, 3.7, 12, -0.34)); for (let i = 0; i < 4; i++) sg(-11 + i * 7.4, 21 - Math.abs(i - 1.4), 3.7, 14, 0.13 - i * 0.09, (h) => sg(0, h - 1, 3.5, 13, 0.14)); HEB.pl(cut([[-13, -6], [13, -6, 2], [15.5, 22, 2], [-15.5, 22, 3]]), r, { sh: 5, dsh: 2, hl: 2, line: 1.9, in: () => line(seg(-16, 13, 16, 13, 0, 4), r.d, 1.8, 0.9, 0.7) }); g.restore(); },
  // an arm on its own: the shoulder end at 0, 0, the hand up; big: the left one
  steelArm: (big, k = 1) => at(0, 0, Math.PI, () => { const R = (r) => r, m = HEB.mt, q = big ? 1.5 : 1, L1 = 92, L2 = 98, bend = big ? 0.30 : -0.34; cel(wellP(0, -9, 13 * q, 6 * q), m.dark, { sh: 2, line: 2 }); HEB.arU(big, L1, R); at(0, L1, bend, () => { at(0, L2, bend * 0.3, () => HEB.arH(big, R)); HEB.arF(big, L2, R); }); HEB.arP(big, R); }, k, k),
  // the hole where an arm was
arHole: (b, R, far) => { const m = HEB.mt, r = R(b ? m.plum : m.steel), k = b ? 1.22 : 1, w = (far ? 11 : 19) * k, h = 24 * k, x = far ? 3 : 0, o = far ? -4 : 5; HEB.pl(wellP(x, 4, w + 8, h + 8), r, { sh: 6, dsh: 3, hl: 3 }); g.save(); g.clip(wellP(x, 4, w, h)); g.fillStyle = "#4b4a8e"; g.fillRect(-80, -80, 160, 160); g.fillStyle = "#1d1b45"; g.fill(wellP(x + o * 0.7, 1.5, w, h)); g.fillStyle = "#05040f"; g.fill(wellP(x + o * 1.5, -1, w, h)); g.restore(); line(wellP(x, 4, w, h), r.ink, 2, 1, 0.9); const L = []; for (let i = 0; i < 8; i++) { const a = (i + 0.5) * TAU / 8; L.push([x + Math.cos(a) * (w + 4), 4 + Math.sin(a) * (h + 4)]); } HEB.rv(far ? L.filter((_, i) => i % 2) : L, r, 2.4); },
});
const wellP = (x, y, a, b) => { const p = new Path2D(); p.ellipse(x, y, a, b, 0, 0, TAU); return p; };
Object.assign(HEB, {
  // the helmet: two halves of two helmets, the visor up, a black hole instead of a face
  helm: (Y, Q, t, back, vis = 0) => {
    const m = HEB.mt, R_ = FLIP > 0, x = Y * 5, y = Q * 4;
    if (back) {
      const L = m.steel, D = m.dark; HEB.pl(cut([[-50, 24], [-40, 14, 2], [36, 14, 4], [45, 24, 2], [52, 50, -3], [30, 60, 3], [-34, 60, 4], [-58, 50, 3]]), m.violet, { sh: 8, in: () => line(seg(-56, 40, 50, 40, 0, 9), m.violet.d, 2.2, 0.9, 0.8) });
      const p = spl([[-49, 26], [-53, -8], [-40, -42], [-4, -62], [32, -42], [45, -8], [41, 26], [20, 34], [-28, 34]]); HEB.pl(p, R_ ? L : D, { sh: 14, dsh: 7, hl: 5, in: (r) => { g.save(); g.beginPath(); g.rect(-3, -80, 80, 160); g.clip(); cel(p, R_ ? D : L, { sh: 14, dsh: 7, hl: 0, line: 0 }); g.restore(); line(seg(-3, -66, -3, 40), r.ink, 2.4, 1, 1); } }); HEB.rv([[-11, -30], [-12, -8], [-11, 14], [5, -30], [6, -8], [5, 14]], m.dark, 2.8);
      HEB.pl(cut([[-9, -44], [-8, -74, 0], [-3, -86, 1], [3, -73, 1], [4, -44, 0]]), m.plum, { sh: 4 }); return;
    }
    // the comb: a piece of it is broken off
    HEB.pl(cut([[-48, -22], [-61, -42, 2], [-53, -62, 2], [-38, -77, 2], [-24, -80, 0], [-21, -70, 0], [-13, -70, 0], [-9, -82, 0], [10, -82, 2], [27, -72, 2], [30, -56, 0], [0, -56, -3], [-30, -46, -2]]), m.plum, { sh: 7, dsh: 3, hl: 3, in: (r) => { for (const q of [[-62, -34, -44, -26], [-58, -56, -38, -38], [-42, -76, -28, -46], [2, -84, 0, -54], [16, -80, 13, -54]]) line(seg(...q), r.d, 2.2, 0.9, 0.8); } });
    // the plate over the nape
    HEB.pl(cut([[-44, 8], [-24, 14, 0], [-14, 52, 0], [-34, 62, 2], [-66, 50, 4], [-54, 28, -3]]), m.violet, { sh: 8, dsh: 4, in: (r) => line(seg(-60, 38, -16, 40, 0, 6), r.d, 2.2, 0.9, 0.8) });
    const bowl = spl([[-34, 48], [-49, 30], [-54, 0], [-48, -32], [-26, -56], [6, -63], [34, -52], [48, -24], [50, 8], [47, 36], [36, 58, 1], [14, 64], [-12, 58]]), N = R_ ? m.dark : m.steel, F = R_ ? m.steel : m.dark, sx = 19 + x * 1.5;
    HEB.pl(bowl, N, { sh: 14, dsh: 7, hl: 5, gl: seg(-38, -20, -22, -42, -4, -4), gw: 6, in: () => { g.save(); g.beginPath(); g.rect(sx, -90, 90, 180); g.clip(); cel(bowl, F, { sh: 14, dsh: 7, hl: 0, line: 0 }); g.restore(); line(seg(sx, -70, sx, -20, 2, 0), N.ink, 2.4, 1, 1); } });
    HEB.rv([[sx - 9, -50], [sx + 8, -48], [-42, 18], [-38, 34], [-22, 50]], N, 2.8);
    // the darkness
    const hole = spl([[-15 + x, -14 + y], [8 + x, -24 + y], [36 + x * 0.7, -20 + y], [45 + x * 0.4, -4 + y], [44 + x * 0.4, 24 + y], [36 + x * 0.6, 46 + y], [16 + x, 52 + y], [-3 + x, 43 + y], [-13 + x, 20 + y]]);
    g.save(); g.clip(bowl); line(hole, N.ink, 6.5, 1, 1.4); g.save(); g.clip(hole); g.fillStyle = "#4b4a8e"; g.fillRect(-90, -90, 190, 190); g.fillStyle = "#1d1b45"; g.fill(moved(hole, 5, 4)); g.fillStyle = "#05040f"; g.fill(moved(hole, 9, 8)); g.restore(); g.restore();
    // the visor, pushed up; it swings when he moves
    at(-20 + x * 0.6, -8 + y * 0.6, vis, () => { HEB.pl(cut([[-6, -9], [14, -24, 3], [44, -28, 3], [73, -14, 3], [78, -34, 0], [60, -52, 4], [26, -56, 4], [-2, -36, 5]]), m.blue, { sh: 8, dsh: 4, hl: 4, gl: seg(14, -42, 40, -47, 0, -3), gw: 3.5, in: (r) => { for (const [a, b] of [[14, -34], [30, -38], [46, -37], [60, -31]]) { g.fillStyle = "#07061a"; g.fill(cut([[a - 3, b - 6], [a + 4, b - 6, 1], [a + 3, b + 9, 1], [a - 4, b + 9, 1]])); } line(seg(8, -18, 74, -16, 0, -13), r.d, 2.2, 0.9, 0.8); } }); HEB.pl(circP(0, 0, 9), m.steel, { sh: 4, hl: 2 }); HEB.rv([[0, 0]], m.steel, 3); });
  },
  // the legs of two suits: the right one thin, the left one like a chimney
  plLeg: (c, B, I, near, F_, toe, fx) => {
    const m = HEB.mt, b = HEB.big(near), R = near ? (r) => r : far_, hip = I.H, k = I.E, ft = I.W, D = (p, q) => [Math.hypot(q[0] - p[0], q[1] - p[1]), Math.atan2(q[1] - p[1], q[0] - p[0]) - Math.PI / 2], [L1, a1] = D(hip, k), [L2, a2] = D(k, ft), sg = fx < 0 ? -1 : 1, s_ = b ? "L" : "R", mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], K_ = (n, p, fn) => HEB.pc(n + s_, p, fn);
    K_("shin", mid(k, ft), () => {
      cel(tube([[k[0], k[1], b ? 14 : 11], [ft[0], ft[1] - 2, b ? 12 : 9.6]]), m.hole, { sh: 4, line: 2 });
      at(ft[0], ft[1], F_[2], () => { const F0 = FLIP; FLIP *= sg; const T = (x, y) => ftR(x, y, -(toe || 0), 27, 23), r = R(b ? m.plum : m.steel); HEB.pl(cut([[-17, -28], [16, -28, 3], [21, -9, -1], [33, 3, 2], [...T(48, 14), 4], [...T(49, 24), 2], [27, 25, 0], [-21, 25, 0], [-21, 0, 1]]), r, { sh: 8, dsh: 4, hl: 3, in: () => { for (const [x0, y0, x1] of [[8, -10, 18], [20, -2, 28], [31, 5, 37]]) line(seg(x0 + 8, y0 - 4, x1 - 12, 26, 9, 2), r.d, 2.2, 0.95, 0.8); line(seg(-24, 19, 52, 19), r.d, 2.6, 0.9, 0.9); } }); HEB.rv([[-10, -16], [6, -17]], r); FLIP = F0; }, B.hs * fx * (b ? 1.22 : 1.02), B.hs * (b ? 1.22 : 1.02));
      at(k[0], k[1], a2, () => {
        if (b) { const r = R(m.violet), d = R(m.dark); HEB.pl(cut([[-19, L2 * 0.10], [20, L2 * 0.10, 4], [21, L2 * 0.40, 1], [28, L2 * 0.92, -3], [-28, L2 * 0.92, 6], [-22, L2 * 0.40, -3]]), r, { sh: 12, dsh: 6, gl: seg(-11, L2 * 0.24, -14, L2 * 0.72, -1, 0), gw: 5 }); HEB.pl(cut([[-26, L2 * 0.74], [26, L2 * 0.74, 5], [28.5, L2 * 0.94, 0], [-28.5, L2 * 0.94, 6]]), d, { sh: 9 }); HEB.rv([[-17, L2 * 0.865], [0, L2 * 0.885], [17, L2 * 0.865]], d, 3); HEB.rv([[12, L2 * 0.2]], r, 3); }
        else { const r = R(m.dark); HEB.pl(cut([[-13, L2 * 0.12], [13, L2 * 0.12, 2], [15, L2 * 0.36, 2], [9.5, L2 * 0.88, 0], [-11, L2 * 0.88, 2], [-18, L2 * 0.36, -2]]), r, { sh: 8, gl: seg(3, L2 * 0.24, 1, L2 * 0.74, 2, 0), gw: 3 }); }
      });
    });
    K_("thigh", mid(hip, k), () => {
      cel(tube([[hip[0], hip[1] - 6, 17], [k[0], k[1], b ? 15 : 12]]), m.hole, { sh: 4, line: 2 });
      at(hip[0], hip[1], a1, () => {
        if (b) { const r = R(m.steel); HEB.pl(cut([[-25, L1 * 0.04], [25, L1 * 0.02, 3], [25, L1 * 0.46, 2], [19, L1 * 0.88, 1], [-19, L1 * 0.88, 4], [-25, L1 * 0.44, 2]]), r, { sh: 11, dsh: 5, gl: seg(-13, L1 * 0.2, -11, L1 * 0.76, -2, 0), gw: 5, in: () => line(seg(-26, L1 * 0.76, 26, L1 * 0.76, 0, 6), r.d, 2.2, 0.9, 0.8) }); HEB.rv([[-12, L1 * 0.82], [11, L1 * 0.82]], r, 3); }
        else { const r = R(m.plum); HEB.pl(cut([[-19, L1 * 0.06], [20, L1 * 0.04, 3], [18, L1 * 0.48, 2], [13, L1 * 0.87, 1], [-13, L1 * 0.87, 3], [-18, L1 * 0.46, 2]]), r, { sh: 9, dsh: 4, gl: seg(-8, L1 * 0.2, -7, L1 * 0.72, -2, 0), gw: 4 }); }
      });
      at(k[0], k[1], (a1 + a2) / 2, () => { if (b) { const r = R(m.blue); HEB.pl(cut([[-21, -20], [20, -22, 3], [28, 0, 2], [18, 23, 2], [-17, 22, 3], [-24, 0, 2]]), r, { sh: 8, gl: seg(-10, -9, 8, -11, 0, -2), gw: 4 }); HEB.rv([[0, 4]], r, 4.4); } else { const r = R(m.steel); HEB.pl(spl([[-13, -13], [2, -17], [15, -12], [18, 4], [8, 17], [-9, 16], [-16, 2]]), r, { sh: 6, dsh: 3 }); HEB.rv([[1, 1]], r, 3); } });
    });
  },
  // ---- falling to pieces: every piece knows where it was; a closed formula, so any frame can be drawn by itself
  // n: the name, p: the middle of the piece in the figure; the floor is y = 0
  drop: { helm: [0.26, 118, 50, 1.2, 1], collar: [0.20, -96, 14, -2.9, 0], chestR: [0.12, -66, 30, -1.45, 0], chestL: [0.16, 74, 26, 1.52, 0], belly: [0.05, 12, 34, 0.2, 0], hips: [0.02, -30, 22, -0.24, 0], thighR: [0.07, -120, 20, -1.62, 0], thighL: [0.10, 116, 26, 1.44, 0], shinR: [0.13, -34, 24, 1.70, 1], shinL: [0.02, 42, 32, -1.50, 1], armR: [0, 64, 24, 0, 0], armL: [0, 78, 42, 0, 0] },
  fallOf: (n, p, t, o = {}) => {
    const [d0, dx, h, r1, over] = HEB.drop[n], u = t - (o.d ?? d0); if (u <= 0) return null; const G = 2500, H = Math.max(1, -h - p[1]), T1 = Math.sqrt(2 * H / G), A = Math.min(64, H * 0.12), v = Math.sqrt(2 * G * A), T2 = 2 * v / G, B_ = A * 0.2, v2 = Math.sqrt(2 * G * B_), T3 = 2 * v2 / G; let y;
    if (u < T1) y = G * u * u / 2; else if (u < T1 + T2) { const w = u - T1; y = H - (v * w - G * w * w / 2); } else if (u < T1 + T2 + T3) { const w = u - T1 - T2; y = H - (v2 * w - G * w * w / 2); } else y = H;
    const k = 1 - Math.pow(1 - clamp(u / (T1 + T2 + T3 * 0.6)), 2.2), r = (o.r ?? r1) * k, q = Math.max(0, u - T1 - T2 - T3); return { x: dx * k + (over ? dx * 0.2 * (1 - Math.exp(-q * 3)) : 0), y, r: r + (over ? Math.sin(q * 9) * 0.10 * Math.exp(-q * 3.2) : 0) };
  },
  pc: (n, p, fn) => { const s = HEB.pst; if (!s || s.fall == null) return fn(); const T = HEB.fallOf(n, p, s.fall); if (!T) return fn(); const N = g.getTransform(), X = new DOMMatrix().translate(p[0] + T.x, p[1] + T.y).rotate(T.r * 180 / Math.PI).translate(-p[0], -p[1]); g.save(); g.setTransform(s.M.multiply(X).multiply(s.M.inverse()).multiply(N)); fn(); g.restore(); },
  // an arm that has come off: it turns over and lies on the floor
  offArm: (z, u, b) => { const sg = z.S[0] < 0 ? -1 : 1, a0 = Math.atan2(z.W[1] - z.S[1], z.W[0] - z.S[0]) + Math.PI / 2, T = HEB.fallOf(b ? "armL" : "armR", z.S, u, { d: 0, r: wrapA(Math.PI / 2 * sg - a0) }); if (!T) return; at(z.S[0] + T.x * sg, z.S[1] + T.y, a0 + T.r, () => HEB.steelArm(b, 1)); },
});
{
  const f0 = figure2, u0 = partU, r0 = partF, h0 = partH, l0 = leg2, d0 = head2, k0 = headBack, V = () => { const v = clamp((HEB.q?.hsw || 0) * 0.012, -0.14, 0.24) + Math.sin((HEB.t || 0) * 1.9) * 0.012; return -Math.abs(v) * 0.6 + v * 0.4; };
  figure2 = function (c, q, o) {
    if (!c.plate) return f0(c, q, o); const A = typeof SH !== "undefined" && SH && SH.actors && SH.actors.find((a) => a.c === c), Q = A?.q || {}, T_ = (T) => (T < 0 ? T : SH.tau(T)), sec = (T) => (T == null || o.t < T_(T) ? null : o.t - T_(T)), st = (i) => (c.armless ? 99 : sec(Q.armsOff?.[i])), gone = (i) => c.armless || sec(Q.armsGone?.[i]) != null, p = HEB.pst;
    HEB.pst = { R: st(0), L: st(1), goneR: gone(0), goneL: gone(1), fall: sec(Q.fall), M: g.getTransform().translate(o.x, o.y).scale(o.s * q.d, o.s) }; f0(HEB.pst.fall == null ? c : { ...c, skin: HEB.none }, q, o); HEB.pst = p;
  };
  const side = (z) => (HEB.big(z.near) ? "L" : "R"), off = (z) => HEB.pst?.[side(z)] != null, ang = (l) => Math.atan2(l.d[1], l.d[0]) - Math.PI / 2;
  HEB.pauldron = (z) => { const b = HEB.big(z.near), R = z.near ? (r) => r : far_; HEB.pc("arm" + side(z), z.S, () => at(z.S[0] + (z.S[0] < 0 ? -1 : 1) * (b ? 11 : 4), z.S[1] - 3, clamp(wrapA(ang(z.U)), -1.9, 1.9) * 0.5, () => HEB.arP(b, R))); };
  HEB.shoulder = (z) => { if (!off(z)) return HEB.pauldron(z); const b = HEB.big(z.near), R = z.near ? (r) => r : far_; HEB.pc("chest" + side(z), z.S, () => at(z.S[0], z.S[1] + 4, 0, () => HEB.arHole(b, R, !z.near))); };
  const arm = (z) => { const s = side(z), u = HEB.pst?.[s]; if (u != null && !HEB.pst["gone" + s]) HEB.offArm(z, u, s === "L"); };
  partU = function (c, B, z, tor, join) { if (!c.plate) return u0(c, B, z, tor, join); const b = HEB.big(z.near), R = z.near ? (r) => r : far_; if (!z.near) HEB.zf = z; if (off(z)) { if (z.near) HEB.shoulder(z); arm(z); return; } HEB.pc("arm" + side(z), z.S, () => { at(z.S[0], z.S[1], ang(z.U), () => HEB.arU(b, z.U.L, R)); if (z.near) at(z.E[0], z.E[1], ang(z.F), () => HEB.arE(b, R)); }); if (z.near) HEB.shoulder(z); };
  partF = function (c, B, z, tor, over) { if (!c.plate) return r0(c, B, z, tor, over); if (off(z)) return; const b = HEB.big(z.near), R = z.near ? (r) => r : far_; HEB.pc("arm" + side(z), z.S, () => at(z.E[0], z.E[1], ang(z.F), () => HEB.arF(b, z.F.L, R))); };
  partH = function (c, B, z, clean) { if (!c.plate) return h0(c, B, z, clean); if (off(z)) return; const b = HEB.big(z.near), m = HEB.mt; HEB.pc("arm" + side(z), z.S, () => h0({ ...c, name: c.name + (b ? "L" : "R"), glove: b ? m.steel : m.dark }, B, { ...z, HL: z.HL * (b ? 1.5 : 1.08) }, clean)); };
  leg2 = function (c, B, I, near, F_, toe, fx) { if (!c.plate) return l0(c, B, I, near, F_, toe, fx); HEB.plLeg(c, B, I, near, F_, toe, fx); };
  const hp = () => { const f_ = HEB.q.J.head; return [f_.hx, f_.hy]; };
  head2 = function (c, E, t, o) { if (!c.plate) return d0(c, E, t, o); HEB.pc("helm", hp(), () => HEB.helm(clamp(o.yaw, -1.6, 1.6), clamp(o.pitch, -1.4, 1.4), t, 0, V())); };
  headBack = function (c, ...a) { if (!c.plate) return k0(c, ...a); HEB.pc("helm", hp(), () => HEB.helm(0, 0, 0, 1)); };
}
// draws in the figure's own coordinates from a function of the trunk
HEB.none = { ink: "rgba(0,0,0,0)", d: "rgba(0,0,0,0)", s: "rgba(0,0,0,0)", b: "rgba(0,0,0,0)", l: "rgba(0,0,0,0)", h: "rgba(0,0,0,0)" };
HEB.fig = (fn) => { const w = WP; WP = null; fn(); WP = w; };
Object.assign(HEB, {
  // the trunk: a hole inside, three rings of the belly, a breastplate of two halves, a collar
  arBody: (c, B, br, back) => {
    const m = HEB.mt, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, R_ = FLIP > 0, mid = (x, y_) => w1([x, y_]), N = R_ ? m.blue : m.steel, F = R_ ? m.steel : m.blue, d = back ? -1 : 1;
    HEB.pc("belly", mid(0, w + 30), () => { if (HEB.pst?.fall == null) cel(wcut([[-26, y + 12], [30, y + 12], [B.waF - 4, w, 0], [B.hiF - 4, 6, 0], [B.hiN + 4, 8, 4], [B.waN + 4, w, 0]]), m.hole, { sh: 6, line: 2 }); [[w - 14, w + 20, 3, m.dark], [w + 14, w + 50, 5, m.violet], [w + 44, w + 80, 8, m.dark]].forEach(([y0, y1, e, r]) => HEB.pl(wcut([[B.waN - 3 - e, y0], [B.waF + 3 + e, y0, 6], [B.waF + 5 + e, y1, 1], [B.waN - 5 - e, y1, 9]]), r, { sh: 9, dsh: 4 })); });
    HEB.pc("hips", mid(0, -8), () => { HEB.pl(wcut([[B.hiN - 9, -22], [B.hiF + 9, -22, 6], [B.hiF + 11, -2, 0], [B.hiN - 11, -2, 8]]), m.dark, { sh: 6 }); const T = (x0, x1, y1, r, k) => { HEB.pl(wcut([[x0, -8], [x1, -8, 3], [x1 + k, y1, 1], [(x0 + x1) / 2 + k, y1 + 9, 1], [x0 + k, y1 - 2, 1]]), r, { sh: 7, dsh: 4 }); HEB.rv([[x0 + 7, 0], [x1 - 7, 0]], r); }; T(-6, 14, 34, R_ ? m.steel : m.violet, 0); T(B.hiN - 13, -2, 46, R_ ? m.blue : m.plum, -4); T(10, B.hiF + 13, 42, R_ ? m.plum : m.blue, 4); });
    const sx = back ? 1 : 14, u = back ? 12 : 0;
    HEB.pc("chestL", mid(b * 0.6, y + 40), () => HEB.pl(wcut([[sx - 2, y - 6 + u], [28 - u, y - 12 + u * 1.3, 0], [b + 1 - u, y + 4 + u, back ? 1 : 4], [b + 5, y + 34, 2], [b - 3, y + 70, 2], [B.waF + 8, w - 4, 1], [sx - 2, w + 8, 4]]), F, { sh: 10, dsh: 5, hl: 4, gl: wseg(b - 14, y + 18, b - 15, y + 56, 3, 0), gw: 4, in: (r) => line(wseg(sx - 6, w - 14, B.waF + 14, w - 24, 0, 5), r.d, 2.2, 0.9, 0.8) }));
    HEB.pc("chestR", mid(a * 0.5, y + 40), () => HEB.pl(wcut([[-20, y - 12 + u], [sx, y - 5 + u, -2], [sx + 3, y + 40, 2], [sx, w + 9, 1], [B.waN - 8, w - 4, 5], [a + 4, y + 72, 2], [a - 5, y + 34, 3], [a + 1 + u, y + 4 + u, back ? 1 : 3]]), N, { sh: 15, dsh: 7, hl: 5, gl: wseg(a + 18, y + 20, a + 17, y + 62, -5, 0), gw: 6, in: (r) => line(wseg(B.waN - 14, w - 26, sx + 6, w - 13, 0, 5), r.d, 2.2, 0.9, 0.8) }));
    HEB.pc("chestR", mid(a * 0.5, y + 40), () => { HEB.rv([[sx - 7, y + 12], [sx - 5, y + 32], [sx - 5, y + 52], [sx - 6, y + 72], [sx - 8, y + 92]], N, 3); if (!back) { const px = R_ ? -20 : -16; wat(px, y + 56, -0.16, () => { HEB.pl(cut([[-15, -13], [14, -13, 0], [15, 13, 0], [-14, 13, 0]]), m.violet, { sh: 5, line: 2 }); HEB.rv([[-10, -8], [9, -8], [10, 8], [-9, 8]], m.violet, 2.4); }); } });
  },
  arCollar: (B, br, front) => { const m = HEB.mt, y = B.shY - br; HEB.pc("collar", w1([6, y]), () => { if (!front) { cel(wspl([[-34, y - 8], [-26, y - 24], [4, y - 30], [32, y - 24], [40, y - 10], [28, y + 6], [4, y + 12], [-22, y + 7]]), m.dark, { sh: 5, line: 2 }); g.fillStyle = "#07061a"; g.fill(wspl([[-27, y - 9], [-20, y - 20], [4, y - 25], [28, y - 19], [33, y - 10], [22, y], [4, y + 4], [-18, y]])); } else { HEB.pl(front === 2 ? wcut([[-33, y - 14], [-24, y - 4, -2], [1, y + 2, -3], [26, y - 4, -2], [35, y - 14, -2], [36, y + 6, 2], [22, y + 17, 2], [1, y + 21, 2], [-21, y + 17, 2], [-35, y + 6, 2]]) : wcut([[-35, y - 12], [-26, y - 2, -2], [4, y + 5, -3], [30, y - 3, -2], [41, y - 13, -2], [40, y + 6, 2], [24, y + 18, 2], [2, y + 23, 2], [-24, y + 17, 2], [-37, y + 6, 2]]), m.dark, { sh: 6, dsh: 3, hl: 3 }); HEB.rv([[-24, y + 7], [4, y + 14], [28, y + 6]], m.dark, 2.8); } }); },
});
Object.assign(TOP, {
  armor: (c, B, t, br, sw) => { HEB.arBody(c, B, br, 0); HEB.arCollar(B, br, 0); TORSO = [cut([[B.shN, B.shY], [B.shF, B.shY], [B.waF, B.waY], [B.waN, B.waY]])]; HEB.fig(() => { if (HEB.zf) HEB.shoulder(HEB.zf); }); },
  armorFront: (c, B, t, br) => HEB.arCollar(B, br, 1),
});
{
  const base = { name: "ДОСПЕХ", plate: 1, size: 1.2, B: { ...BUILD.strong, shN: -62, shF: 50, shY: -208, waN: -30, waF: 28, waY: -92, hiN: -36, hiF: 32, neckW: 12, head: [12, -290], th: 178, sn: 170, up: 122, fo: 108, aw: [18, 16, 12], lw: [26, 20, 16], hs: 1.05 }, skin: { ...ramp("#12102a", { sh: "#05051a" }), ink: "#04040f" }, seed: 5, noear: 1, nonose: 1, noeyes: 1, nomouth: 1, hair: { style: "none", r: ramp("#49548a") }, eyes: { iris: "#4b4a8e", size: 1 }, brows: { thick: 1, c: "#15132f", y: -10 }, bounce: 0.9, temper: HEB.temper(0.9, 0.7),
    top: { k: "armor", hem: 20, r: HEB.mt.steel, loose: 1, back2: (c, B, t, br, sw) => { HEB.arBody(c, B, br, 1); HEB.arCollar(B, br, 2); TORSO = [cut([[B.shN, B.shY], [B.shF, B.shY], [B.waF, B.waY], [B.waN, B.waY]])]; HEB.fig(() => { if (HEB.zf) HEB.shoulder(HEB.zf); }); } }, bottom: { r: HEB.mt.dark }, shoes: { k: "boot", r: HEB.mt.steel } };
  CAST.armor = base; CAST.armor_noarms = { ...base, armless: 1 };
}
// an arm of the suit as a thing: in a hand (HOLD.steel_arm, the big one: HOLD.steel_arm_big) and on the floor (props: { k: "steel_arm", x, y, big: 1, r: 90, s: 0.33 }; r: which way the hand points, 0 is up)
HOLD.steel_arm = (w, an, t) => at(w[0], w[1], an, () => { HEB.steelArm(0, 1); }); HOLD.steel_arm_big = (w, an, t) => at(w[0], w[1], an, () => { HEB.steelArm(1, 1); });
HEB.thing = (q, t, draw) => { const s = (q.s ?? 0.33) * CAM_.z, x = wX(q.x), y = wY(q.y ?? SH.floor), xi = Math.floor(x), yi = Math.floor(y), Lk = q.light || SH.P.light || SH.PL.light, L = LIGHT[Lk] || LIGHT.face, C = once("hebLayer", () => layer()), a2 = C.getContext("2d"); a2.clearRect(0, 0, W, H); if (!q.noshadow) { floorShadow(f, x + (q.sx ?? 0) * s, y, s * (q.sw ?? 160), 0.42, "#04051a"); flushF(); } const S0 = S; lit(() => { const F0 = FLIP; S = s; FLIP = 1; at(xi, yi, (q.r || 0) * Math.PI / 180, () => draw(), s * (q.flip ? -1 : 1), s); FLIP = F0; }, L, a2, { s, x: xi, box: [yi - 300 * s, yi + 40 * s], edge: 1 }); S = S0; O.save(); O.imageSmoothingEnabled = false; O.drawImage(C, R4((x - xi) * K), R4((y - yi) * K), W * K, H * K); O.restore(); };
PROPS.steel_arm = (q, t) => HEB.thing({ sx: 130 * Math.sin((q.r ?? 90) * Math.PI / 180), ...q, r: q.r ?? 90 }, t, () => HEB.steelArm(q.big ? 1 : 0, 1));

// ==================== отец Хэлиана ====================
// A huge black figure, seen only from behind or as a shadow on a wall. Wide stiff shoulders, a collar up to the ears, a ring with a red stone on the right fist.
// In the cast: crack: t (the stone breaks at this moment; without it the stone is broken already, 99: whole). father_shadow lies on the wall behind the furniture (between the place and its mid layer), cut by the field wall of the place.
Object.assign(ARMS, { loomN: A_([-26, 188, 24], [-1, 0.2, -0.3], "fist", [-0.04, 1, 0.12], [0.78, 0, -0.62]), loomF: A_([34, 186, 14], [1, 0.2, -0.3], "fist", [0.06, 1, 0.12], [-0.72, 0, 0.69]), fatherUpN: A_([-74, -58, 66], [-1, 0.5, 0.1], "fist", [0.10, -0.98, 0.18], [0.66, 0.05, 0.75]), fatherUpF: A_([112, -54, 34], [1, 0.5, -0.1], "fist", [-0.04, -0.98, 0.18], [-0.66, 0.05, 0.75], FR_), fatherSlamN: A_([-46, 128, 84], [-1, 0.4, 0.1], "fist", [0.26, 0.92, 0.3], [0.7, -0.2, -0.68]), fatherSlamF: A_([86, 126, 46], [1, 0.4, -0.1], "fist", [0.2, 0.94, 0.28], [-0.7, -0.2, 0.68], FR_) });
P2.father = pz("loomN", "loomF", { ...LGS.wide, cr: 0.02, hr: 0.05, hp: 0.2 }); P2.father_up = pz("fatherUpN", "loomF", { ...LGS.wide, cr: -0.04, hr: 0.03, L: ["loomN", "fatherUpF"] }); P2.father_slam = pz("fatherSlamN", "loomF", { ...LGS.wide, cr: 0.10, hr: 0.10, hp: 0.4, L: ["loomN", "fatherSlamF"] });
Object.assign(HEB, {
  // where the ring sits on a hand: the middle of the first bone of the ring finger, on its back; x, y in the figure, b: where the stone looks
  ringAt: (z) => {
    const sh = z.A.sh, F = FNG[2], a = sh.f[2][0] * D2R, w = sh.f[2][3] * D2R, ex = [Math.cos(w), Math.sin(w), 0], d = [ex[0] * Math.cos(a), ex[1] * Math.cos(a), -Math.sin(a)], b = [ex[0] * Math.sin(a), ex[1] * Math.sin(a), Math.cos(a)], M = z.M, u = z.HL / 100, V = (p) => [M[0][0] * p[0] + M[1][0] * p[1] + M[2][0] * p[2], -(M[0][1] * p[0] + M[1][1] * p[1] + M[2][1] * p[2]), M[0][2] * p[0] + M[1][2] * p[1] + M[2][2] * p[2]], c = v3.add(v3.add(F.o, d, F.l[0] * 0.42), b, F.r[0] * 0.9), p = V(c), B_ = V(b); return { x: z.W[0] + p[0] * u, y: z.W[1] + p[1] * u, b: B_, l: V(v3.x(d, b)) };
  },
  gem: ["#ff2f4f", "#ff9aa6", "#a30f3a", "#5c0a30"],
  // the stone; a: the way across the finger, k: size, cr: 0 whole .. 1 broken, bw: how much of the band is seen (0: a shadow, the stone alone)
  ring: (x, y, a, k, cr, flat, bw = 0.6) => at(x, y, a, () => {
    const [b, l, d, i] = HEB.gem, m = bw ? ramp("#a3b2d2", { sh: "#14183c" }) : ramp("#171b48"), w = 11 + 8 * bw; if (bw) cel(cut([[-w, -3.6], [w, -3.6, 1], [w, 4.2, 0], [-w, 4.2, 1]]), m, { sh: 3, hl: 1.4, line: 2 }); cel(spl([[-12, 0], [-9, -9], [0, -11.6], [9, -9], [12, 0], [9, 8.4], [0, 10.6], [-9, 8.4]]), m, { sh: 3, hl: 1.6, line: 2 }); const p = cut([[-8, -4], [-3.4, -8.4], [3.6, -8.4], [8.4, -4], [8.4, 3], [3.6, 7.4], [-3.4, 7.4], [-8, 3]]); g.fillStyle = d; g.fill(p);
    g.save(); g.clip(p); g.fillStyle = b; g.fill(cut([[-8, -9], [8, -9], [5, 4], [-6, 5]])); g.fillStyle = l; g.fill(cut([[-6, -6], [0.6, -7], [-1.6, -1.6], [-6.4, -0.4]])); g.restore(); line(p, i, 1.6, 1, 0.8);
    if (cr > 0) { g.save(); g.clip(p); line(cut([[-3, -10], [0.4, -4, 0], [-3, 0.4, 0], [2.4, 4, 0], [0, 10, 0]], false), "#2a0420", 3.2, cr, 1.2); line(cut([[-2, -10], [1.4, -4, 0], [-2, 0.4, 0], [3.4, 4, 0], [1, 10, 0]], false), "#ffd9de", 1.1, 0.9 * cr, 0.7); line(cut([[-3, 0.4], [-9, 3, 0]], false), "#2a0420", 2.4, cr, 1); line(cut([[1, -4], [8, -6, 0]], false), "#2a0420", 2.2, cr, 1); g.restore(); }
  }, k * (flat ?? 1), k),
  fatherArm: (c, z, q) => { if (z.near !== q.nearR) return; const R = HEB.ringAt(z), f = Math.max(0, R.b[2]), out = 5 * (1 - f), w = Math.hypot(R.l[0], R.l[1]), a = w > 0.3 ? Math.atan2(R.l[1], R.l[0]) : Math.atan2(R.b[0], -R.b[1]); HEB.rg = [R.x + R.b[0] * out, R.y + R.b[1] * out, Math.abs(a) > Math.PI / 2 ? a - Math.PI * Math.sign(a) : a, 0.78 + 0.22 * f, w]; if (!HEB.flat) HEB.ring(HEB.rg[0], HEB.rg[1], HEB.rg[2], 0.92, HEB.crk ?? 1, HEB.rg[3], w); },
  fatherGlow: (A, q, t, s) => { if (!HEB.rg) return; const X = wX(q.X + q.d * HEB.rg[0] * q.s), Y = wY(q.gy + HEB.rg[1] * q.s), k = 0.8 + 0.2 * noise1(t * 2.6, 7), T = A.q.crack, u = T == null ? 9 : t - T; glow(X, Y, Math.max(5, 46 * s), "#ff3355", 0.34 * k); if (u >= 0 && u < 0.4) { glow(X, Y, 150 * s, "#ff9aa6", 0.9 * (1 - u / 0.4)); for (let i = 0; i < 16; i++) { const a = wh(i, 41) * TAU, v = (40 + 220 * wh(i, 42)) * s, d = v * (1 - Math.exp(-u * 7)); puff(X + Math.cos(a) * d, Y + Math.sin(a) * d + 160 * s * u * u, Math.max(0.6, (1.6 + 3 * wh(i, 43)) * s * (1 - u / 0.4)), i % 3 ? "#ff5570" : "#ffe3e6"); } flushF(); } },
  // the coat: back and front
  fatherCoat: (c, B, br, sw, back) => {
    const T = c.top, r = T.r, H = T.hem, e = (i, k = 1) => sw(i, 3.2 * k), y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, m = back ? 1 : 10;
    const p = wcut([[-16, y - 10], [a + 4, y + 2, -6], [a - 2, y + 60, -2], [B.waN - 16, w, 5], [B.hiN - 30, 60, 2], [B.hiN - 54 + e(1, 0.6), 190, 2], [B.hiN - 72 + e(2), H, 2], [B.hiN * 0.4 + e(4), H + 12, -5], [m + e(3), H + 6, -3], [B.hiF * 0.5 + e(5), H + 12, -3], [B.hiF + 66 + e(7), H, -5], [B.hiF + 48 + e(8, 0.6), 190, 2], [B.hiF + 26, 60, 2], [B.waF + 14, w, 2], [b + 2, y + 60, 5], [b - 4, y + 2, -2], [22, y - 10, -6]]); TORSO = [p];
    cel(p, r, { sh: 24, dsh: 11, hl: 6, line: 2.2, in: () => {
      if (S < 0.1) return; for (const [x, x1, k, col] of [[-34, -62, 12, r.d], [-18, -30, 8, r.d], [22, 34, -7, r.d], [36, 60, -12, r.d]]) { g.fillStyle = col; g.fill(wcut([[x, 20], [x + 5, 16], [x1 + 16 + e(3, 0.7), H + 16, k], [x1 - 4 + e(3, 0.7), H + 16, 0]])); line(wseg(x, 18, x1 - 4 + e(3, 0.7), H + 14, k * 0.4, 0), r.l, 1.8, 0.7, 0.6); }
      line(wcut([[m, w + 26], [m + 3, 110, 1], [m + e(3), H + 12, 2]], false), r.ink, back ? 5 : 3.4, 1, 1.1); if (back) line(wseg(m, y + 10, m, w), r.d, 2.4, 0.9, 0.8); wcrease(a + 10, y + 96, -16, w - 6, 8, 9, r.d, 0.75, r.l); wcrease(b - 8, y + 96, 18, w - 6, -7, -8, r.d, 0.75, r.l); } });
    // a half belt with two steel buttons
    HEB.pl(wcut([[B.waN - (back ? 6 : 17), w - 2], [B.waF + (back ? 6 : 15), w - 2, 5], [B.waF + (back ? 7 : 16), w + 19, 0], [B.waN - (back ? 7 : 18), w + 19, 7]]), T.belt, { sh: 5, dsh: 2, hl: 2, line: 2 }); for (const x of back ? [B.waN + 6, B.waF - 6] : []) wat(x, w + 11, 0, () => cel(circP(0, 0, 6.4), T.metal, { sh: 2.4, hl: 1.6, line: 1.8 })); if (!back) for (let i = 0; i < 4; i++) for (const x of [m - 15, m + 15]) wat(x, y + 44 + i * 26, 0, () => cel(circP(0, 0, 4.6), T.metal, { sh: 2, hl: 1.2, line: 1.6 }));
  },
  // over both arms: the stiff mantle and the collar
  fatherTop: (c, B, br, sw, back) => {
    const T = c.top, r = T.mantle, e = (i, k = 1) => sw(i, 1.6 * k), y = B.shY - br, a = B.shN, b = B.shF;
    HEB.pl(wcut([[-30, y - 6], [a - 4, y - 14, -4], [a - 56, y - 34, 3], [a - 50, y + 8, 3], [a - 34, y + 66, 3], [a - 8 + e(1), y + 122, 3], [back ? 1 : 8, y + 144, 9], [b + 8 + e(2), y + 122, 9], [b + 34, y + 66, 3], [b + 50, y + 8, 3], [b + 56, y - 34, 3], [b + 4, y - 14, 3], [32, y - 6, -4]]), r, { sh: 18, dsh: 9, hl: 6, line: 2.4, in: () => { for (const [x0, y0, x1, y1, k] of [[a - 8, y + 4, a + 2, y + 118, -10], [b + 8, y + 4, b - 4, y + 118, 10], [-26, y + 14, -34, y + 134, -6], [28, y + 14, 36, y + 134, 6]]) wcrease(x0, y0, x1, y1, k, k * 0.8, r.d, 0.8, r.l); line(wcut([[a - 52, y - 24], [a - 44, y + 10, 3], [a - 29, y + 62, 3], [a - 4 + e(1), y + 114, 3], [back ? 1 : 8, y + 135, 9], [b + 4 + e(2), y + 114, 9], [b + 29, y + 62, 3], [b + 44, y + 10, 3], [b + 52, y - 24, 3]], false), T.trim, 2.6, 0.9, 0.9); if (back) line(wseg(1, y + 10, 1, y + 144), r.d, 2.2, 0.9, 0.8); } });
    if (back) HEB.pl(wspl([[-64, y - 96, 1], [-32, y - 79], [1, y - 74], [34, y - 79], [66, y - 96, 1], [55, y - 44], [45, y - 4], [30, y + 13], [1, y + 19], [-28, y + 13], [-43, y - 4], [-53, y - 44]]), T.collar, { sh: 13, dsh: 6, hl: 5, line: 2.4, in: (k) => { line(wcut([[-60, y - 90], [-33, y - 73, -3], [1, y - 68, -3], [35, y - 73, -3], [62, y - 90, -3]], false), T.trim, 2.8, 0.95, 1); line(wseg(1, y - 70, 1, y + 22), k.d, 2.2, 0.9, 0.8); wcrease(-44, y + 4, -34, y - 60, -5, -6, k.d, 0.7, k.l); wcrease(46, y + 4, 36, y - 60, 5, 6, k.d, 0.7, k.l); } });
    else { HEB.pl(wcut([[-42, y + 12], [-56, y - 40, -2], [-62, y - 88, -2], [-34, y - 66, 2], [-6, y - 40, 3], [8, y + 6, 3], [6, y + 34, 0], [-24, y + 26, 3]]), T.collar, { sh: 12, dsh: 6, hl: 5, line: 2.4, in: () => line(wcut([[-58, y - 82], [-34, y - 60, 2], [-9, y - 36, 3], [4, y + 8, 3]], false), T.trim, 2.8, 0.95, 1) }); HEB.pl(wcut([[48, y - 72], [54, y - 34, 2], [46, y + 10, 2], [22, y + 28, 3], [8, y + 34, 0], [10, y + 4, 0], [22, y - 34, 3]]), { ...T.collar, b: mixc(T.collar.b, T.collar.s, 0.4) }, { sh: 10, dsh: 5, line: 2.4, in: () => line(wcut([[45, y - 66], [25, y - 32, -3], [13, y + 6, -3]], false), T.trim, 2.8, 0.95, 1) }); }
  },
  // the shadow on the wall: the same figure, flat, soft, a little restless like the light of candles; only the stone is alive
  wall: (A, t) => {
    const v = A.vis(t); if (v <= 0.01) return; const q = A.at(t), qq = A.q, z = CAM_.z, s = q.s * z, x = wX(q.X), gy = wY(q.gy), C = once("hebWall", () => layer()), X = C.getContext("2d"), D = once("hebWall2", () => layer()), Y = D.getContext("2d"), fl = 0.6 * noise1(t * 3.1, 5) + 0.4 * noise1(t * 8.3, 2), wl = qq.wall || SH.PL.wall, G0 = g, S0 = S;
    X.setTransform(1, 0, 0, 1, 0, 0); X.globalCompositeOperation = "source-over"; X.clearRect(0, 0, W, H); const k = 1 + 0.012 * fl, sk = (qq.skew ?? 0.04) + 0.012 * fl; X.setTransform(k, 0, -sk, k, x - x * k + sk * gy, gy - gy * k); g = X; HEB.flat = 1; HEB.rg = null; figure2(A.c, q, { x, y: gy, s, t: q.tau, E: A.emo(q.tau), blink: 1, nolegs: 0 }); HEB.flat = 0; g = G0; S = S0; X.setTransform(1, 0, 0, 1, 0, 0); X.globalCompositeOperation = "source-in"; X.fillStyle = qq.color || "#0c1240"; X.fillRect(0, 0, W, H);
    Y.globalCompositeOperation = "copy"; Y.filter = `blur(${(qq.blur ?? 1.1) * Math.max(1, z * 0.8)}px)`; Y.drawImage(C, 0, 0); Y.filter = "none"; const box = wl && [wX(wl[0]), wY(wl[1]), wl[2] * z, (qq.wall || !SH.PL.chair ? wl[3] : SH.PL.chair.y - wl[1]) * z]; O.save(); if (box) { O.beginPath(); O.rect(box[0] * K, box[1] * K, box[2] * K, box[3] * K); O.clip(); } O.imageSmoothingEnabled = false; O.globalAlpha = v * ((qq.a ?? 0.86) + 0.03 * fl); O.drawImage(D, 0, 0, W * K, H * K);
    if (HEB.rg) { const [rx, ry, ra, rf] = HEB.rg, px_ = x + q.d * rx * s, py = gy + ry * s, qx = k * px_ - sk * py + (x - x * k + sk * gy), qy = k * py + gy - gy * k, T = qq.crack, u = T == null ? 9 : t - T, L = once("hebWall3", () => layer()), l = L.getContext("2d"); l.clearRect(0, 0, W, H); g = l; S = s; at(qx, qy, 0, () => at(0, 0, ra, () => HEB.ring(0, 0, 0, qq.stone ?? 1.5, clamp(u / 0.06), rf, 0)), s * q.d, s); g = G0; S = S0; O.globalAlpha = v; O.drawImage(L, 0, 0, W * K, H * K); glow(qx, qy, Math.max(7, 74 * s), "#ff3355", (0.5 + 0.12 * fl) * v); if (u >= 0 && u < 0.45) { glow(qx, qy, 190 * s, "#ff9aa6", 0.9 * (1 - u / 0.45)); for (let i = 0; i < 20; i++) { const a = wh(i, 41) * TAU, d = (40 + 260 * wh(i, 42)) * s * (1 - Math.exp(-u * 7)); puff(qx + Math.cos(a) * d, qy + Math.sin(a) * d + 160 * s * u * u, Math.max(0.6, (1.6 + 3 * wh(i, 43)) * s * (1 - u / 0.45)), i % 3 ? "#ff5570" : "#ffe3e6"); } flushF(); } }
    O.restore();
  },
});
{
  // the mantle and the collar go over the arms; the stone may break in the middle of a shot
  const f0 = figure2; figure2 = function (c, q, o) { if (!c.father) return f0(c, q, o); const A = typeof SH !== "undefined" && SH && SH.actors && SH.actors.find((a) => a.c === c), T = A?.q.crack, p = HEB.crk; HEB.crk = T == null ? 1 : clamp((o.t - SH.tau(T)) / 0.06); f0(c, q, { ...o, over: (Z) => { o.over?.(Z); Z.w_(() => HEB.fatherTop(c, c.B, q.br, Z.sw, q.back)); } }); HEB.crk = p; };
  // shadows are not drawn among the people but on the wall, right after the place
  const on = () => { const d0 = drawActor2, b0 = placeBack; drawActor2 = function (A, t) { if (!A.c.shadow) d0(A, t); }; placeBack = function (t) { const r = b0(t); for (const A of SH.actors) if (A.c.shadow) HEB.wall(A, t); return r; }; }; if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", on); else on();
}
Object.assign(HAIR2, { father: {
  pal: { out: "#05061a", line: "#0b0d26", deep: "#10132f", dark: "#181c40", base: "#22284f", mid: "#36406f", hi: "#5a689e", spec: "#8f9fd0" },
  cap: [[31, -26], [33, -38], [24, -50], [4, -56], [-18, -55], [-38, -44], [-49, -24], [-50, 0], [-44, 22], [-36, 30], [-33, 14], [-32, 0], [-28, -14], [-14, -26], [4, -30], [20, -30]],
  locks: { back: [{ p: [[-36, 0], [-46, 14], [-46, 28], [-40, 40]], w: 18, b: 0.3 }], crown: [{ p: [[24, -40], [4, -54], [-22, -52], [-42, -34]], w: 13, b: 0.3, h: 0.7 }, { p: [[28, -34], [6, -44], [-20, -40], [-42, -18]], w: 12, b: 0.3, h: 0.5 }], side: [{ p: [[-30, -14], [-34, 0], [-36, 12], [-40, 24]], w: 12, b: 0.3 }] }, feel: { back: [9, 4, 0.2, 0.03], crown: [10, 4, 0.1, 0.02], side: [10, 4, 0.2, 0.03] },
  behind: (c, H_, N) => { const pal = H_.pal, p = spl([[-49, -6], [-42, -40], [-6, -58], [30, -42], [42, -6], [38, 28], [22, 48], [-4, 54], [-30, 48], [-45, 26]]); line(p, pal.out, 3.4, 1, 1.2); g.fillStyle = pal.deep; g.fill(p); g.save(); g.clip(p); g.fillStyle = pal.base; g.fill(moved(p, LX * FLIP * 9, LY * 9)); for (const [x, k] of [[-34, -9], [-21, -6], [-8, -2], [6, 2], [19, 6], [31, 9]]) { line(seg(-4 + x * 0.42, -56, x, 50, k * 1.4, 0), pal.deep, 3, 0.95, 0.9); line(seg(-2 + x * 0.42, -52, x + 4, 30, k * 1.4, 0), pal.mid, 1.6, 0.7, 0.6); } line(spl([[-32, -32], [-12, -44], [10, -43]], false), pal.hi, 4, 0.6, 0.8); g.restore(); },
} });
Object.assign(TOP, { father: (c, B, t, br, sw) => HEB.fatherCoat(c, B, br, sw, 0), fatherFront: () => {} });
{
  const D = "#070820", f = { name: "ОТЕЦ", father: 1, size: 1.18, B: { ...BUILD.strong, shN: -84, shF: 68, shY: -220, waN: -46, waF: 42, waY: -92, hiN: -44, hiF: 40, neckW: 19, head: [8, -290], th: 180, sn: 172, up: 130, fo: 114, aw: [28, 23, 17], lw: [34, 26, 19], hs: 1.12 }, skin: SKIN("#5a5f8c", { ink: "#070820", d: "#1c2046", s: "#2c3260", l: "#6a70a0", h: "#8a90bc" }), seed: 47, jaw: 3, chin: 2, nose: 2, noeyes: 1, nonose: 1, nomouth: 1, hair2: "father", hair: { style: "none", r: ramp("#22284f") }, eyes: { iris: "#070820", size: 1 }, brows: { thick: 0.6, c: D, y: -10 }, bounce: 0.14, temper: HEB.temper(1.4, 0.95), armItem: HEB.fatherArm, after: HEB.fatherGlow,
    top: { k: "father", hem: 306, long: 1, r: ramp("#1f2449", { sh: "#04051a", sk: 0.5, dk: 0.75, lk: 0.2, hk: 0.4 }), mantle: ramp("#272d58", { sh: "#05061e", sk: 0.5, dk: 0.72, lk: 0.2, hk: 0.42 }), collar: ramp("#2f3667", { sh: "#070822", sk: 0.5, dk: 0.72, lk: 0.22, hk: 0.45 }), trim: "#8696cc", belt: ramp("#151938", { sh: "#030414", lk: 0.24 }), metal: ramp("#a9b8d6", { sh: "#262c66" }), cuff: ramp("#2f3667", { sh: "#070822" }), loose: 1.3, back2: (c, B, t, br, sw) => HEB.fatherCoat(c, B, br, sw, 1) }, bottom: { r: ramp("#12152f", { sh: "#03040f" }), tuck: 1 }, shoes: { k: "boot", r: ramp("#14172f", { sh: "#03040f", lk: 0.3 }), sole: ramp("#05060f"), w: 1.1 }, glove: ramp("#2a2f55", { sh: "#070822", lk: 0.24 }),
    face2: (c, E, t, { Y, Q, jaw }) => { E.sweat = E.vein = E.tears = 0; g.fillStyle = D; g.fill(HEB.face(c, Y, Q, jaw)); } };
  CAST.father = f; CAST.father_shadow = { ...f, shadow: 1, after: null };
}
