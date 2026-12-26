// cast6.js — the heroes of «Мертвец в голове»: the old master Ou Yezi (alive and as a ghost) and the heir Helian Li; their hair, beard and clothes.
"use strict";
// a long lock that falls and waves: from (x0, y0) to (x1, y1), w wide at the root
const strand = (x0, y0, x1, y1, w, b, r, o = {}) => lock(x0, y0, x1, y1, w, b, r, { line: 1.3, hl: 0.25, ...o });
Object.assign(HAIR, {
  // white hair to the waist, a knot with a pin, two locks by the face
  sage: {
    back: (c, r, t, sw) => {
      const q = { ...r, b: r.s, s: r.d, l: r.b };
      for (const [x0, x1, y1, w, b, i] of [[-40, -92, 126, 17, 16, 1], [-30, -70, 168, 18, 13, 2], [-16, -44, 188, 18, 8, 3], [0, -16, 176, 17, 4, 4], [14, 14, 150, 14, -3, 5]]) strand(x0, -26, x1 + sw(i, 4.2), y1 + sw(i + 5, 2), w, b, q);
    },
    shade: () => { g.fill(cut([[-44, -50], [40, -50], [37, -28, 2], [18, -34, 3], [-2, -35, 2], [-22, -25, 3], [-32, -4, 2], [-40, 6, 0]])); },
    front: (c, r, t, sw) => {
      // the knot on the crown
      cel(spl([[-16, -66], [-24, -82], [-14, -97], [4, -100], [18, -90], [18, -74], [8, -62]]), r, { sh: 7, hl: 4, line: 1.5, in: () => { for (const q of [[-14, -90, 10, -70, -4, 0], [-2, -98, 14, -78, -3, 0], [-20, -78, 0, -66, -3, 0]]) line(seg(...q), r.d, 1.5, 0.8, 0.6); } });
      const pin = ramp("#b3264a"); cel(cut([[-40, -70], [34, -90], [35, -85], [-39, -65]]), pin, { sh: 1.6, line: 1.3 }); cel(spl([[-41, -73], [-48, -68], [-42, -61], [-35, -67]]), pin, { sh: 2, hl: 1.6, line: 1.3 }); line(seg(-43, -62, -45 + sw(9, 0.8), -38, 2, 0), pin.b, 1.7, 1, 0.7);
      cel(cut([[-22, -66], [16, -70, -2], [18, -61, 0], [-20, -57, 2]]), ramp("#3a3f66"), { sh: 3, hl: 2, line: 1.3 });
      const top = cut([[34, -20], [37, -34, -2], [28, -52, -3], [8, -64, -3], [-16, -64, -3], [-37, -50, -4], [-48, -26, -4], [-49, 2, -3], [-45, 24, -2], [-37, 14, 2], [-35, -6, -2], [-26, -24, -3], [-8, -34, -3], [12, -35, -2], [26, -29, -2]]);
      cel(top, r, { sh: 8, hl: 4, line: 1.6, in: () => { for (const q of [[20, -34, 4, -60, 5, 2], [4, -36, -10, -62, 5, 2], [-12, -32, -26, -56, 5, 1], [-26, -22, -40, -42, 4, 1], [-34, -8, -47, -20, 3, 1]]) line(seg(...q), r.d, 1.5, 0.75, 0.6); } });
      strand(-41, 4, -52 + sw(6, 2), 96 + sw(7, 1), 8, 7, r); strand(33, -26, 42 + sw(8, 2), 74 + sw(9, 1), 5.4, -6, r); strand(20, -38, 33 + sw(3, 1), -14, 3.6, -5, r, { hl: 0 });
    },
    browsOver: 1,
  },
  // platinum hair combed over to one side, shaved at the temple
  prince: {
    back: (c, r, t, sw) => { const a = sw(1, 0.8), b = sw(2, 0.9), p = cut([[-18, -40], [-46, -30, 3], [-66 + a, -8, -3], [-50, -4, 2], [-64 + a, 22, -3], [-46, 18, 2], [-54 + b, 46, -3], [-38, 38, 3], [-38 + b, 58, -2], [-24, 40, 2], [-14, 10, 0]]); g.fillStyle = r.s; g.fill(p); g.save(); g.clip(p); g.fillStyle = r.d; g.fill(cut([[-14, -30], [-34, 0, 2], [-40, 34, 2], [-34, 60, 0], [0, 40, 0]])); g.restore(); line(p, r.ink, 1.5); },
    shade: () => { g.fill(cut([[-44, -50], [42, -50], [38, -26, 0], [24, -31, 2], [2, -33, 2], [-18, -27, 2], [-29, -10, 2], [-38, 8, 0]])); g.fill(cut([[8, -40], [22, -40], [27, 2, 3], [18, -14, 2]])); },
    front: (c, r, t, sw) => {
      const a = sw(4, 0.6), b = sw(5, 0.7), d = sw(6, 0.6), top = cut([[35, -22], [42, -42, -3], [33 + d, -64, -4], [22, -62, 2], [17 + d, -84, -5], [2, -71, 4], [-16 + b, -91, -6], [-20, -70, 4], [-46 + b, -80, -6], [-40, -58, 4], [-69 + a, -56, -6], [-54, -38, 4], [-73 + a, -24, -5], [-52, -14, 3], [-60 + a, 6, -4], [-45, 6, 2], [-46, 24, -2], [-37, 17, 0], [-35, -4, -2], [-27, -23, -3], [-10, -33, -2], [10, -34, -2], [26, -29, -2]]);
      cel(top, r, { sh: 9, hl: 5, line: 1.7, in: () => { for (const q of [[24, -31, 6, -70, 6, 3], [10, -34, -12, -76, 7, 3], [-4, -34, -32, -68, 7, 3], [-16, -30, -50, -54, 6, 2], [-26, -22, -58, -34, 5, 1], [-32, -8, -54, -10, 3, 1]]) line(seg(...q), r.d, 1.8, 0.85, 0.7); for (const q of [[18, -40, 2, -66, 5, 3], [-10, -40, -32, -66, 6, 3], [-26, -34, -52, -46, 4, 2]]) line(seg(...q), r.h, 1.8, 0.8, 0.6); } });
      strand(14, -36, 25 + a, 6, 6.4, -7, r, { hl: 0.2 }); strand(27, -32, 41 + b, 4, 5, -6, r, { hl: 0.2 }); strand(3, -36, 8 + d, -10, 3.4, -4, r, { hl: 0 });
    },
  },
});
BEARD.sage = (c, r, t, sw, o) => {
  const k = (o.talk ? o.talk.o : 0) * 9, a = sw(1, 1.5), b = sw(2, 1.8), y = 44 + k;                                       // the chin goes down with the mouth
  const main = cut([[-31, 14], [-26, 36 + k * 0.5, 2], [-25, 64, -2], [-17 + a, 104, -3], [-2 + b, 146, -3], [6 + b, 150, 0], [13 + b, 120, 2], [24 + a, 84, -2], [30, 58, -3], [35, 30 + k * 0.5, -2], [35.5, 16, 0], [32, 36 + k * 0.7, 2], [25, y + 4, 2], [15.6, y + 2.5, 2], [6, y + 4, 2], [-8, 40 + k * 0.8, 3], [-21, 26, 2]]);
  cel(main, r, { sh: 8, hl: 4, line: 1.6, in: () => { for (const q of [[-18, 44, -6 + a, 104, 5, 0], [-4, 52, 3 + b, 134, 4, 0], [10, 50, 8 + b, 130, -2, 0], [22, 52, 15 + a, 104, -4, 0], [-24, 34, -20 + a, 76, 2, 0]]) line(seg(q[0], q[1] + k, q[2], q[3], q[4], 0), r.d, 1.5, 0.75, 0.6); } });
  for (const [x0, x1, y1, w, bd] of [[15, -19 + a * 0.6, 60 + k * 0.6, 3.6, 11], [19, 43 + a * 0.6, 56 + k * 0.6, 3.4, -9]]) strand(x0, 27, x1, y1, w, bd, r, { hl: 0.2 });       // the moustache
};
MARK.rune = (c, m) => { g.save(); g.globalCompositeOperation = "lighter"; const q = m.c || "#ff5a7e"; line(cut([[8, -34], [14, -26], [8, -18], [2, -26], [8, -34]], false), q, 2, 0.9, 0.8); line(seg(8, -40, 8, -12), q, 1.6, 0.8, 0.7); g.restore(); };
Object.assign(EMO, {
  delight: { open: 1.02, pup: 1.12, spark: 1, brow: [-5, -4], look: [0.45, -0.1], m: { w: 17, c: 4.6, o: 0.3, teeth: 1 } },
  sly: { open: 0.62, low: 0.35, ang: 0.08, brow: [3.6, -3.6], m: { w: 20, c: 4.4, skew: 2.6 } },
  evil: { open: 0.9, low: 0.2, ang: 0.18, pup: 0.55, brow: [6, -5], m: { w: 25, c: 6.6, o: 0.4, teeth: 1 } },
  scorn: { open: 0.5, low: 0.2, brow: [3, -3], look: [-0.1, 0.35], m: { w: 13, c: -2.6, skew: 2.4 } },
  shame: { open: 0.44, brow: [-5, 2.4], look: [0, 0.6], m: { w: 10, c: -2.4 } },
  hope: { open: 1.1, pup: 1.2, spark: 1, brow: [-5, -3], m: { w: 13, c: 2.4, o: 0.2 } },
  freeze: { open: 0, brow: [-4, 1], m: { w: 14, c: -1.4, grit: 1 } },
});
Object.assign(TOP, {
  // the ancient robe: crossed at the chest, to the ankles, a wide sash
  robe: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, tr = T.trim, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = T.hem ?? 296, f_ = (i, k = 1) => sw(i, 3.4 * k), u = T.under || ramp("#d5dcee");
    const sk = cut([[B.hiN + 2, w + 10], [B.hiN - 16, 40, 3], [B.hiN - 38 + f_(1, 0.6), 170, 3], [B.hiN - 58 + f_(2), hem + 6, 2], [B.hiN - 26 + f_(3), hem + 16, -4], [B.hiN + 8 + f_(4), hem + 6, 3], [-2 + f_(5), hem + 20, -4], [B.hiF - 8 + f_(6), hem + 6, 3], [B.hiF + 38 + f_(7), hem + 10, -4], [B.hiF + 26 + f_(8, 0.6), 160, 2], [B.hiF + 12, 40, 2], [B.hiF - 2, w + 10, 2]]);
    cel(sk, r, { sh: 20, dsh: 9, hl: 7, line: 2, in: () => { if (S < 0.14) return; const F = (x0, y0, x1, y1, k, v) => crease(x0, y0, x1, y1, k, v, r.d, 0.8, r.l); F(B.hiN + 8, 0, B.hiN - 24 + f_(2, 0.8), hem, 10, 14); F(B.hiN * 0.3, 0, B.hiN * 0.4 + f_(4, 0.8), hem + 4, 8, 13); F(6, 4, 4 + f_(5, 0.8), hem + 14, 6, 12); F(B.hiF - 6, 0, B.hiF + 12 + f_(7, 0.8), hem, -8, -13);
      line(cut([[B.hiN - 57 + f_(2), hem - 4], [B.hiN - 26 + f_(3), hem + 6, -4], [B.hiN + 8 + f_(4), hem - 4, 3], [-2 + f_(5), hem + 10, -4], [B.hiF - 8 + f_(6), hem - 4, 3], [B.hiF + 38 + f_(7), hem, -4]], false), tr.b, 9, 1, 1); } });
    const ov = cut([[12, w + 10], [22, 60, -3], [30 + f_(6, 0.7), 170, -3], [20 + f_(6), hem - 6, 0], [-6 + f_(5), hem + 2, 2], [-14 + f_(5, 0.7), 150, 3], [-18, 40, 2], [-20, w + 10, 0]]); cel(ov, r, { sh: 12, hl: 5, line: 1.8, in: () => line(cut([[13, w + 10], [22, 60, -3], [30 + f_(6, 0.7), 170, -3], [20 + f_(6), hem - 6, 0]], false), tr.b, 11, 1, 1) });
    const body = spl([[-12, y - 12], [a * 0.72, y - 6], [a - 5, y + 12], [a - 4, y + 54], [B.waN - 8, w], [B.hiN - 4, w + 40], [B.hiF + 4, w + 40], [B.waF + 8, w], [b + 4, y + 52], [b + 5, y + 10], [b * 0.72, y - 6], [22, y - 10]]); TORSO = [body];
    cel(body, r, { sh: 16, dsh: 7, hl: 6, line: 2, in: () => {
      g.fillStyle = u.b; g.fill(cut([[-14, y - 20], [30, y - 20], [22, y + 26, 0], [8, y + 44, 0]])); g.fillStyle = u.s; g.fill(cut([[6, y - 20], [30, y - 20], [22, y + 26, 0], [10, y + 40, 0]]));
      if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.78, r.l); F(a + 2, y + 56, a + 40, y + 82, 9, 10); F(a, y + 78, a + 30, y + 102, 8, 8); F(b - 2, y + 62, b - 34, y + 84, -8, -9); F(B.waN - 4, w - 20, 0, w + 2, 9, 9); F(B.waF + 4, w - 16, 14, w + 2, -7, -8); }
    } });
    const L1 = [[26, y - 12], [20, y + 30, -2], [6, y + 62, 2], [B.waN + 6, w + 4, 6]], L2 = [[-15, y - 12], [14, y + 34, 4], [B.waF + 2, w - 4, 6]];
    for (const L of [L1, L2]) { line(cut(L, false), tr.ink, 27, 1, 1); line(cut(L, false), tr.b, 23, 1, 1); if (S > 0.28) { line(cut(L.map(([x, yy, k]) => [x - 6, yy - 5, k]), false), tr.l, 2, 0.9, 0.6); line(cut(L.map(([x, yy, k]) => [x + 6, yy + 5, k]), false), tr.l, 1.6, 0.6, 0.6); line(cut(L, false), tr.d, 3, 0.9, 0.6); } }
    const sa = T.sash; cel(cut([[B.waN - 9, w - 8], [B.waF + 9, w - 10, -5], [B.hiF + 4, w + 34, 0], [B.hiN - 4, w + 38, 6]]), sa, { sh: 8, dsh: 4, hl: 4, line: 1.8, in: () => { if (S > 0.25) for (const [p, q] of [[4, 3], [15, 5], [26, 6]]) line(seg(B.waN - 10, w + p, B.waF + 10, w + p - 2, 0, q), sa.d, 1.8, 0.8, 0.6); } });
    const kx = 16, ky = w + 14; for (const [x1, y1, k, i] of [[-4, 118, 6, 1], [22, 138, -6, 2]]) { const e = f_(i, 0.8); cel(cut([[kx - 7, ky], [kx + x1 - 10 + e, ky + y1, k], [kx + x1 + 8 + e, ky + y1 + 8, 0], [kx + 7, ky, -k]]), sa, { sh: 5, hl: 2, line: 1.6 }); }
    cel(spl([[kx - 12, ky - 8], [kx + 10, ky - 10], [kx + 13, ky + 6], [kx + 2, ky + 13], [kx - 12, ky + 8]]), sa, { sh: 5, hl: 3, line: 1.6 }); const jx = B.hiN + 6; line(seg(jx, w + 34, jx - 2 + f_(3, 0.4), w + 66), sa.d, 2, 1, 0.7); at(jx - 2 + f_(3, 0.4), w + 78, 0, () => { line(circP(0, 0, 9), "#1c5a6e", 8, 1, 1); line(circP(0, 0, 9), "#7fe0e6", 5, 1, 1); });
  },
  // the uniform of the elite school: white, fitted, a high collar, crimson edges, the nimbus on the chest
  uniform: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, cr = T.trim, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = 42, fl = sw(3, 1.2), si = ramp("#c6d3ea");
    const body = spl([[-12, y - 14], [a * 0.74, y - 8], [a - 4, y + 6], [a - 1, y + 48], [B.waN - 2, w], [B.hiN - 9, 0], [B.hiN - 16 + fl, hem, 1], [-6 + fl, hem + 9], [16 + fl, hem + 8, 1], [B.hiF + 14 + fl, hem - 4, 1], [B.hiF + 8, 0], [B.waF + 2, w], [b, y + 46], [b + 4, y + 6], [b * 0.74, y - 8], [22, y - 12]]); TORSO = [body];
    cel(body, r, { sh: 14, dsh: 6, hl: 6, line: 2, in: () => {
      if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.7, r.h); F(a + 4, y + 54, a + 34, y + 76, 8, 8); F(b - 2, y + 58, b - 26, y + 78, -7, -7); F(B.waN - 2, w - 10, -4, w + 6, 6, 7); F(B.waF + 2, w - 10, 16, w + 4, -5, -6); }
      const q = cut([[-20, y - 20], [34, y - 20], [30, w - 6, -5], [22, w + 4, 0], [22, hem + 12, 0], [-14, hem + 12, 0], [-12, w + 4, 0], [-24, y + 40, 4]]); g.fillStyle = mixc(r.b, "#ffffff", 0.35); g.fill(q); line(q, cr.b, 4.6, 1, 0.9); line(moved(q, 2.6, 1), cr.d, 1.4, 0.8, 0.6);      // the front panel
      line(cut([[B.hiN - 15 + fl, hem - 6], [-6 + fl, hem + 3], [16 + fl, hem + 2], [B.hiF + 13 + fl, hem - 10]], false), cr.b, 5, 1, 0.9);
    } });
    for (let i = 0; i < 5; i++) for (const x of [-9, 19]) { const yy = y + 34 + i * 25, X = x + (i > 2 ? (x < 0 ? 3 : -2) : 0); cel(circP(X, yy, 4.2), si, { sh: 1.8, hl: 1, line: 1.3 }); }
    cel(cut([[B.waN - 7, w - 6], [B.waF + 7, w - 8, -4], [B.waF + 8, w + 10, 0], [B.waN - 8, w + 13, 5]]), ramp("#2a2440"), { sh: 5, hl: 2, line: 1.6 }); cel(cut([[-4, w - 9], [16, w - 10], [16, w + 11], [-4, w + 12]]), si, { sh: 4, hl: 3, line: 1.5 }); line(circP(6, w + 1, 5), cr.b, 2.4, 1, 0.8);
    for (const [x0, x1, k] of [[a - 8, a + 34, 1], [b - 24, b + 9, 0]]) { cel(cut([[x0, y + 9], [x0 + 3, y - 8, 4], [x1 - 2, y - 15, 0], [x1, y - 1, 0]]), ramp(cr.b), { sh: 5, hl: 3, line: 1.7 }); if (k) for (let i = 0; i < 6; i++) line(seg(x0 + 1 + i * 6.6, y + 8 - i * 1.8, x0 - 1 + i * 6.6, y + 20 - i * 1.6), si.b, 2.4, 1, 0.8); }
    const ex = a + 27, ey = y + 48; line(circP(ex, ey, 10), cr.ink, 6.4, 1, 1); line(circP(ex, ey, 10), cr.b, 4, 1, 0.9); for (let i = 0; i < 8; i++) { const an = i * TAU / 8; line(seg(ex + Math.cos(an) * 13, ey + Math.sin(an) * 13, ex + Math.cos(an) * 17, ey + Math.sin(an) * 17), cr.b, 2, 1, 0.7); }
    line(cut([[a + 6, y + 8], [a + 22, y + 62, 14], [-10, y + 40, 12]], false), si.ink, 4.6, 1, 0.9); line(cut([[a + 6, y + 8], [a + 22, y + 62, 14], [-10, y + 40, 12]], false), si.b, 2.8, 1, 0.8);
  },
  uniformFront: (c, B, t, br) => {
    const T = c.top, r = T.r, cr = T.trim, y = B.shY - br; cel(cut([[-25, y + 2], [-23, y - 27, 4], [4, y - 19, 3], [29, y - 25, 3], [32, y + 3, 3], [18, y + 10, 2], [4, y + 22, 0], [-12, y + 12, 2]]), r, { sh: 7, dsh: 3, hl: 3, line: 1.8, in: () => { line(cut([[-23, y - 24], [4, y - 16, 3], [29, y - 22, 3]], false), cr.b, 5, 1, 0.9); line(seg(4, y - 18, 4, y + 24), r.d, 2, 0.9, 0.7); } });
    for (const x of [-9, 17]) { g.fillStyle = cr.b; g.fill(cut([[x - 5, y - 4], [x + 4, y - 5], [x + 3, y + 4], [x - 4, y + 5]])); }
  },
});
// the wide sleeve of the robe hangs from the forearm
{ const P0 = partF; partF = function (c, B, z, tor, over) {
  if (c.top.drape && !z.bare) { const R = z.near ? c.top.r : far_(c.top.r), E = z.E, W_ = [mixn(z.E[0], z.W[0], 0.93), mixn(z.E[1], z.W[1], 0.93)], h = c.top.drape * (1 - 0.72 * Math.abs(z.F.d[1])), t = window.CAM_T || 0, s = Math.sin(t * 2.1 + (z.near ? 0 : 1.7)) * 4 * (h / 60), k = z.rc * 0.9;
    if (h > 14) { cel(cut([[E[0], E[1]], [mixn(E[0], W_[0], 0.15) + s * 0.4, mixn(E[1], W_[1], 0.15) + h * 0.55, 8], [W_[0] - 6 + s, W_[1] + h, 12], [W_[0] + 12 + s, W_[1] + h * 0.9, 0], [W_[0] + 4, W_[1] - k, -5]]), R, { sh: 11, dsh: 5, hl: 4, line: 2, in: () => { if (S > 0.2) { crease(mixn(E[0], W_[0], 0.4), mixn(E[1], W_[1], 0.4) + 6, W_[0] - 14 + s, W_[1] + h * 0.84, 7, 9, R.d, 0.8, R.l); crease(W_[0] - 4, W_[1] + 4, W_[0] + s, W_[1] + h * 0.8, 4, 7, R.d, 0.7); } line(cut([[W_[0] + 4, W_[1] - k], [W_[0] + 12 + s, W_[1] + h * 0.9, 5], [W_[0] - 6 + s, W_[1] + h, 0]], false), c.top.trim.b, 9, 1, 0.9); } }); } }
  P0(c, B, z, tor, over); }; }
Object.assign(POSE, {
  // the arm lives its own life: it pulls the boy, he leans back
  pulled: { n: { p: [168, -34, 60], e: [0, 1, -0.2], t: "fist", d: [0.96, -0.22, 0.16], m: [0.05, 0.62, -0.78] }, f: { p: [-60, 96, 70], e: [0.4, 1, -0.5], t: "open", d: [-0.5, 0.7, 0.5], m: [0.3, 0.6, 0.7], z: "front" }, legs: [[-6, 330], [88, 326]], drop: 14, lean: -0.24 },
  cocked: { n: { p: [-104, -8, 40], e: [-0.8, 0.9, 0.2], t: "fist", d: [0.35, -0.90, 0.24], m: [0.8, 0.2, -0.55] }, f: { p: [112, 20, 50], e: [0.3, 1, -0.3], t: "stop", d: [0.55, -0.82, 0.2], m: [0.7, 0.2, 0.68], z: "front" }, legs: [[-74, 332], [64, 326]], drop: 16, lean: -0.12 },
  punch: { n: { p: [214, 2, 34], e: [0, 1, -0.2], t: "fist", d: [0.99, 0.0, 0.10], m: [0.02, 0.72, -0.69] }, f: { p: [-70, 70, 60], e: [0.2, 1, -0.7], t: "fist", d: [-0.55, 0.55, 0.62], m: [0.4, 0.5, 0.76], z: "front" }, legs: [[-96, 330], [78, 324]], drop: 20, lean: 0.16 },
  lookhand: { n: { p: [58, 26, 100], e: [-0.8, 1, 0.1], t: "claw", d: [0.10, -0.97, 0.22], m: [-0.62, 0.05, 0.78] }, f: { p: [70, 70, 66], e: [0.6, 1, -0.2], t: "soft", d: [0.1, -0.92, 0.38], m: [-0.7, 0, 0.7], z: "front" }, legs: [[-40, 338], [38, 330]] },
gripwrist: { n: { p: [112, 6, 96], e: [-0.5, 1, 0], t: "fist", d: [0.34, -0.91, 0.24], m: [-0.70, -0.06, 0.70] }, f: { p: [66, 26, 100], e: [0.7, 1, -0.1], t: "grip", d: [-0.95, -0.12, 0.28], m: [0.20, 0.30, -0.93], z: "front" }, legs: [[-52, 336], [46, 328]], lean: -0.10 },
  head: { n: { a: "head", p: [-46, 6, 40], e: [-1, 0.4, 0.1], t: "claw", d: [0.42, -0.90, 0.10], m: [0.80, 0.2, -0.56] }, f: { a: "head", p: [52, 2, 24], e: [1, 0.4, -0.1], t: "claw", d: [-0.30, -0.94, 0.12], m: [-0.80, 0.2, 0.56], z: "front" }, legs: [[-50, 334], [46, 328]], lean: 0.05 },
  swat: { n: { p: [70, -34, 96], e: [-0.7, 0.8, 0], t: "open", d: [0.40, -0.88, 0.24], m: [0.62, 0.2, -0.76], wob: [46, 34, 13] }, f: { p: [112, 4, 60], e: [0.6, 0.9, -0.2], t: "open", d: [0.62, -0.74, 0.2], m: [-0.3, 0, 0.95], z: "front", wob: [-34, 30, 11] }, legs: [[-52, 334], [44, 328]], lean: -0.14 },
  looks: { n: REST.n, f: { p: [90, -40, 60], e: [0.4, 1, -0.3], t: "open", d: [0.62, -0.76, 0.2], m: [-0.2, -0.1, 0.97], z: "front" }, legs: [[-40, 338], [38, 330]], lean: -0.05 },
  arms: { n: { p: [-128, 30, 60], e: [-0.3, 1, -0.3], t: "open", d: [-0.86, -0.42, 0.28], m: [0.1, -0.85, 0.5] }, f: { p: [136, 14, 40], e: [0.2, 1, -0.4], t: "open", d: [0.88, -0.40, 0.24], m: [-0.1, -0.85, 0.5], z: "front" }, legs: [[-46, 338], [44, 330]] },
  loom: { n: { p: [128, 66, 110], e: [-0.4, 0.9, -0.1], t: "claw", d: [0.88, 0.26, 0.40], m: [0.1, 0.92, 0.38] }, f: { p: [146, 40, 70], e: [0.3, 1, -0.4], t: "claw", d: [0.90, 0.20, 0.36], m: [-0.1, 0.94, 0.32], z: "front" }, legs: [[-46, 338], [44, 330]], lean: 0.16 },
});
for (const k in POSE) for (const [s, right] of [["n", true], ["f", false]]) { const q = POSE[k][s]; if (q.u && !q.m) { const X = v3.n([q.d[0], -q.d[1], q.d[2]]), t = [q.u[0], -q.u[1], q.u[2]]; let b = v3.n(v3.x(X, t)); if (!right) b = v3.mul(b, -1); q.m = [-b[0], b[1], -b[2]]; } }
Object.assign(CAST, {
  master: { name: "ОУ ЕЦЗЫ", B: { ...BUILD.lean, shN: -64, shF: 52 }, skin: SKIN("#e6c4b2"), seed: 21, jaw: -0.7, chin: 2, nose: 2.6, hair: { style: "sage", r: ramp("#dfe7f6", { sh: "#3a4488", sk: 0.40, dk: 0.62 }) }, eyes: { iris: "#6fd8f4", shape: "narrow", size: 1.0 }, brows: { thick: 2.3, c: "#f0f5ff", y: -7.4 }, beard: { style: "sage", r: ramp("#e6edfa", { sh: "#3a4488", sk: 0.40, dk: 0.62 }) }, marks: [{ k: "wrinkle" }],
    top: { k: "robe", r: ramp("#7f8db4", { sh: "#1c1e56", sk: 0.42, dk: 0.64 }), trim: ramp("#2b3160", { sh: "#0c0e30" }), sash: ramp("#9c2447", { sh: "#2a0c38" }), cuff: ramp("#2b3160", { sh: "#0c0e30" }), loose: 1.9, drape: 74 }, bottom: { r: ramp("#3a4270") }, shoes: { k: "wrap", r: ramp("#5a5f86") } },
  helian: { name: "ХЭЛИАН ЛИ", B: { ...BUILD.lean, shN: -63, shF: 52, neckW: 15 }, skin: SKIN("#f6d9c6"), seed: 31, jaw: -0.2, hair: { style: "prince", r: ramp("#cdd8f0", { sh: "#3c3f86", sk: 0.42, dk: 0.64 }) }, eyes: { iris: "#e0355c", shape: "narrow", size: 1.06 }, brows: { thick: 1.15, c: "#8f9cc8" },
    top: { k: "uniform", r: ramp("#eaf1fc", { sh: "#3b478e", sk: 0.36, dk: 0.58 }), trim: ramp("#b51f45", { sh: "#3a0c3a" }), cuff: ramp("#b51f45", { sh: "#3a0c3a" }), loose: 1.0 }, bottom: { r: ramp("#dfe8f7", { sh: "#3b478e", sk: 0.36 }) }, shoes: { k: "boot", r: ramp("#2a2440") } },
});
