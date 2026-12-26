// _he_a.js — heroes of season 1, group A: Wei Te, Sun Biao, Peng Hai with and without the clown's mask, the Host, the old master, the neighbours,
// the waiter, the guide, the child; new hair for the salvagers and the pupils. Cold palette, no yellow and no gold.
"use strict";
// the figure that is being drawn now { c, q, o }: for a thing that depends on the whole of him (a prop in the other hand)
let HA_ = null; { const F0 = figure2; figure2 = function (c, q, o) { const p = HA_; HA_ = { c, q, o }; F0(c, q, o); HA_ = p; }; }
// a thing that is worn on the shoulder lies over the upper arm from every side: c.padItem(c, z, B, join)
{ const P0 = partU; partU = function (c, B, z, tor, join) { if (c.preItem && !z.near && HA_.q.back) c.preItem(c, z); P0(c, B, z, tor, join); c.padItem?.(c, z, B, join); }; }
// a head from behind drawn by the hero himself (a hood)
{ const B0 = headBack; headBack = function (c, H_, N, q, hsw, t) { if (c.headBack2) c.headBack2(c, q, hsw, t); else B0(c, H_, N, q, hsw, t); }; }
// no creases while a smooth leg is drawn (tights, bare legs): bottom.stripe switches them off, legItem on
{ const C0 = crease; crease = function (...a) { if (HA_ && HA_.nocr) return; C0(...a); }; }
// pose0: how a hero stands until the scene names a pose (the child hugs the hammer); hold0: the thing that is always in his hand (hold: null takes it away)
{ const F0 = heroOf; heroOf = function (q) {
  const c = F0(q), first = q.keys?.length ? q.keys[0][0] : q.poses?.length ? q.poses[0][0] : 99; if (c.pose0 && !q.pose && first > 0.12) q.pose = c.pose0;
  if (c.hold0 && q.hold === undefined) { if (!q.holds) q.hold = c.hold0; else if (q.holds[0]?.[0] === -99 && q.holds[0][1] == null) q.holds[0][1] = c.hold0; } return c;
}; }
// a steel shoulder of three plates; the origin is the joint of the shoulder, a = how wide the arm is
function ha_plate(a, st, tr) {
  const L = (dy, w, h) => cel(cut([[-w, dy], [-w * 0.6, dy - h, 5], [w * 0.6, dy - h, 2], [w, dy, 5], [w + 2, dy + 15, 1], [0, dy + 24, 7], [-w - 2, dy + 15, 7]]), st, { sh: 8, dsh: 4, hl: 4, line: 2 }); L(27, a * 1.03, 15); L(13, a * 1.12, 17);
  cel(cut([[-a * 1.18, 7], [-a * 0.95, -a * 0.66, a * 0.16], [0, -a * 1.2, a * 0.17], [a * 0.95, -a * 0.66, a * 0.17], [a * 1.18, 7, a * 0.16], [0, 20, 8]]), st, { sh: 11, dsh: 5, hl: 7, line: 2.2, in: () => { if (S > 0.3) { line(cut([[-a * 0.8, -a * 0.36], [0, -a * 0.72, a * 0.12], [a * 0.8, -a * 0.36, a * 0.12]], false), st.d, 2, 0.8, 0.7); line(seg(-a * 0.5, -a * 0.2, -a * 0.1, 2, 2, 0), st.d, 1.6, 0.8, 0.6); line(seg(a * 0.1, -a * 0.3, a * 0.34, -2, 2, 0), st.d, 1.4, 0.7, 0.6); } } });
  line(cut([[a * 1.12, 6], [0, 17, 8], [-a * 1.12, 6, 8]], false), tr.ink, 7, 1, 1); line(cut([[a * 1.12, 6], [0, 17, 8], [-a * 1.12, 6, 8]], false), tr.b, 4.6, 1, 0.9); if (S > 0.24) for (const x of [-0.86, 0, 0.86]) cel(circP(a * x, x ? -a * 0.24 : -a * 0.92, 4), st, { sh: 1.6, hl: 1.4, line: 1.4 });
}
// the same on the far shoulder: over the clothes, where the arm really is (called from the clothes, so the warp of the trunk is taken off)
function ha_farPlate(a, st, tr, k = 0.88) { const w = WP; WP = null; const one = (z, r, sx) => { const d = z.U.d; at(z.S[0], z.S[1] + 2, clamp(wrapA(Math.atan2(d[1], d[0]) - Math.PI / 2), -2.2, 2.2) * 0.62, () => ha_plate(r, st, tr), sx, 1); }; const G_ = HA_.q.G; one(G_.zf, a, k); if (!HA_.q.back && HA_.q.A.n.z === "back") one(G_.zn, a + 2, 1); WP = w; }
{
  // ---------- parts of a head (not used by the clothes: those are rewritten by the engine and see only globals)
  const EAR = [[-31, -2], [-38, -6], [-42.5, 0], [-41, 12], [-35, 20], [-29, 18]];
  const ear = (sk, f, k = 1) => at(-(f.yaw || 0) * 1.7, (f.pitch || 0) * -0.6, 0, () => { cel(spl(EAR.map(([x, y]) => [x < -35 ? -35 + (x + 35) * k : x, y * (0.5 + 0.5 * k)])), sk, { sh: 5, line: 1.6 }); line(spl([[-37 - (k - 1) * 6, 0], [-39 - (k - 1) * 7, 6], [-35.5, 11]], false), sk.s, 1.8, 0.9, 0.6); });
  const plain = (H_) => (H_.q_ ||= { ...H_, front: null });                                               // the same hair without its own way to draw the front
  const stat = (p, w, b, h, sx = 0, sy = 0) => { const n = restNodes(p); return [{ w, b, h }, n.map(([x, y], i) => { const u = (i / (HN - 1)) ** 2; return [x + sx * u, y + sy * u]; })]; };   // a lock that is not in the motion (the back of the head)
  const stubble = (sk, c, k) => ({ ink: mixc(sk.ink, c, 0.3), d: mixc(sk.d, c, k + 0.12), s: mixc(sk.s, c, k), b: mixc(sk.b, c, k), l: mixc(sk.l, c, k * 0.75), h: sk.h });
  const nose = (sk, Y, Q, line_, wing, dark, hp) => at(Y * 5, Q * 4.2, 0, () => { if (S > 0.32) { g.fillStyle = sk.s; g.fill(spl(dark)); line(spl(line_, false), sk.ink, 1.6, 0.9, 0.7); if (wing) line(spl(wing, false), sk.ink, 1.5, 0.8, 0.6); const p = line_[Math.floor(line_.length / 2)], h_ = hp || [p[0] - 4.6, p[1] - 1.5, 1.9, 2.4]; g.fillStyle = sk.l; g.beginPath(); g.ellipse(h_[0], h_[1], h_[2], h_[3], 0.3, 0, TAU); g.fill(); } else { g.fillStyle = sk.d; g.fillRect(23, 20, Math.max(6, 1 / S), Math.max(3.8, 1 / S)); } });
  // a face of its own shape over the common one: points as in FACE; fn paints on the skin. It turns and nods as the common one does
  const skull = (c, o, pts, fn, sk = c.skin) => { const { Y, Q, jaw } = o; cel(spl(pts.map(([x, y, k]) => [x + (x > 18 && y < 34 ? Y : y > 30 ? Y * 2.6 : 0), y + (y > 30 ? Q * 1.6 + jaw * clamp((y - 28) / 20) : Q * 0.4), k])), sk, { sh: 7, line: 1.8, in: () => { g.fillStyle = rgba(sk.s, 0.55); g.fill(spl([[-40, 6], [-27 + Y * 2, 20], [-14 + Y * 3, 37 + jaw * 0.4], [2 + Y * 3, 56 + jaw], [-20, 62 + jaw], [-52, 30]])); fn?.(); } }); };

  // ================= WEI TE
  const WSK = SKIN("#e4b097");
  Object.assign(HAIR2, {
    wei_te: {
      pal: { out: "#070816", line: "#0c0e22", deep: "#141830", dark: "#1a1f3c", base: "#262c4e", mid: "#3b446e", hi: "#5d6b9e", spec: "#9fb2dc" },
      cap: [[33, -27], [35, -38], [23, -49], [3, -56], [-19, -56], [-38, -47], [-49, -29], [-53, -5], [-49, 16], [-41, 25], [-38, 10], [-41, -8], [-35, -23], [-23, -34], [-7, -40], [12, -39], [24, -33]],
      locks: { crown: [
        { p: [[-44, 14], [-50, 15], [-55, 14], [-61, 11]], w: 16, b: -0.2, h: 0 }, { p: [[-46, 2], [-52, 1], [-58, -1], [-65, -6]], w: 19, b: -0.2, h: 0 }, { p: [[-46, -12], [-52, -15], [-58, -20], [-64, -27]], w: 21, b: -0.2, h: 0.5 }, { p: [[-41, -26], [-47, -32], [-52, -38], [-56, -47]], w: 22, b: -0.2, h: 0.8 }, { p: [[-32, -37], [-37, -45], [-40, -52], [-42, -61]], w: 23, b: -0.2, h: 0.9 },
        { p: [[-19, -43], [-21, -52], [-22, -60], [-22, -69]], w: 23, b: -0.2, h: 1 }, { p: [[-5, -45], [-5, -55], [-4, -63], [-1, -72]], w: 23, b: -0.2, h: 1 }, { p: [[9, -43], [12, -54], [15, -62], [20, -70]], w: 22, b: -0.25, h: 1 }, { p: [[21, -37], [27, -47], [33, -54], [41, -60]], w: 19, b: -0.3, h: 0.8 }] },
      loose: { crown: 0.45 },
      front(H_, N, f, strap) {
        const st = stubble(WSK, "#2a2f55", 0.46);
        cel(spl([[30, -31], [12, -40], [-8, -39], [-20, -30], [-25, -16], [-25, -2], [-28, 9], [-33, 4], [-38, -4], [-43, -3], [-45, 8], [-41, 21], [-37, 30], [-45, 24], [-50, 4], [-50, -18], [-41, -38], [-22, -51], [2, -53], [22, -46], [33, -35]]), st, { sh: 6, hl: 4, line: 1.4 }); ear(WSK, f, 1.06);
        if (S > 0.5) for (const q of [[-31, -14, -40, -20], [-29, -20, -37, -27], [-27, -8, -31, -11]]) line(seg(...q), st.d, 1.2, 0.5, 0.6);
        hair2front(plain(H_), N, f, strap);
      },
      behind(c, H_, N, q, hsw) {
        const st = stubble(WSK, "#2a2f55", 0.46), P_ = H_.pal, s = hsw(1) * 0.4;
        cel(spl([[-43, -6], [-38, -34], [-16, -51], [10, -51], [32, -36], [38, -10], [36, 16], [28, 36], [-3, 42], [-33, 37], [-41, 16]]), st, { sh: 7, hl: 4, line: 1.6 }); cel(spl([[35, -4], [42, -6], [45, 4], [39, 16], [33, 14]]), WSK, { sh: 4, line: 1.4 });
        const L = [stat([[-14, -44], [-19, -51], [-22, -57], [-24, -64]], 20, -0.2, 0.6, s), stat([[7, -44], [12, -51], [15, -57], [18, -64]], 20, 0.2, 0.6, s), stat([[-4, -46], [-4, -55], [-4, -62], [-3, -71]], 23, 0.2, 1, s)]; for (const [l, n] of L) lockOutline(l, n, P_);
        const m = spl([[-20, -46], [12, -46], [16, -20], [13, 8], [7, 34], [-3, 41], [-13, 34], [-19, 8], [-23, -20]]); line(m, P_.out, 1.8, 1, 1.2); g.fillStyle = P_.dark; g.fill(m); for (const [l, n] of L) lockBody(l, n, P_, 0);
        for (const [y, w, k] of [[-38, 22, 0.5], [-16, 20, 0], [7, 17, 0]]) layerOf([stat([[-9, y], [-17, y + 9], [-23, y + 18], [-28, y + 25]], w * 0.8, 0.3, k, s), stat([[3, y], [11, y + 8], [17, y + 16], [22, y + 23]], w * 0.8, -0.3, k, s), stat([[-3, y - 2], [-4, y + 11], [-3, y + 22], [-5, y + 33]], w, 0.4, k, s)], P_, 0, 0.7);
      },
    },
  });
  Object.assign(TOP, {
    // the uniform of the school, two sizes too small: it does not close on the chest, the buttons hold with their last strength, the seams are torn
    wei: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, cr = T.trim, u = T.under, sk = c.skin, si = ramp("#c6d3ea"), y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = 38, fl = sw(3, 1);
      const body = spl([[-34, y - 26], [a * 0.66, y - 15], [a + 2, y + 6], [a + 4, y + 54], [B.waN - 7, w], [B.hiN - 10, 0], [B.hiN - 15 + fl, hem, 1], [-6 + fl, hem + 9], [16 + fl, hem + 8, 1], [B.hiF + 13 + fl, hem - 4, 1], [B.hiF + 9, 0], [B.waF + 7, w], [b - 4, y + 52], [b - 2, y + 6], [b * 0.66, y - 15], [46, y - 24]]); TORSO = [body];
      cel(body, r, { sh: 18, dsh: 8, hl: 7, line: 2.2, in: () => {
        // the chest pushes the cloth
        crease(a + 14, y + 72, -14, y + 96, 20, 13, r.s, 0.95); crease(b - 10, y + 72, 30, y + 96, -16, -12, r.s, 0.95);
        if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.75, r.h); for (const [x0, y0, x1, y1, k, v] of [[a + 10, y + 50, -8, y + 86, 6, 8], [a + 12, y + 104, -6, y + 98, -7, -8], [b - 6, y + 52, 28, y + 86, -6, -8], [b - 14, y + 104, 26, y + 98, 6, 7], [B.waN - 4, w - 22, -4, w - 34, -5, -7], [B.waN - 6, w - 4, -2, w - 8, 6, 7], [B.waF + 4, w - 22, 26, w - 34, 5, 7], [B.waF + 6, w - 2, 26, w - 8, -5, -6]]) F(x0, y0, x1, y1, k, v); }
        // the neck of a bull and the undershirt in the opening that will not close
        const op = cut([[-46, y - 34], [58, y - 34], [46, y + 18, -5], [13, y + 82, -7], [7, y + 82, 0], [-26, y + 32, -5]]); g.fillStyle = sk.b; g.fill(op); g.save(); g.clip(op);
        g.fillStyle = sk.s; g.fill(cut([[-70, y - 50], [70, y - 50], [64, y - 12], [14, y - 3, 6], [-50, y - 16, 6]])); g.fill(cut([[-50, y - 20], [-22, y - 12], [-2, y + 20, 5], [-50, y + 30]])); if (S > 0.24) { crease(-20, y - 20, 1, y + 12, -4, -6, sk.d, 0.8); crease(34, y - 20, 17, y + 12, 4, 6, sk.d, 0.8); crease(-34, y + 2, 0, y + 14, 4, 4, sk.d, 0.8); crease(48, y + 2, 18, y + 14, -4, -4, sk.d, 0.8); }
        const us = cut([[-56, y - 6], [8, y + 30, -13], [66, y - 6, -13], [66, y + 95], [-56, y + 95]]); g.fillStyle = u.b; g.fill(us); g.save(); g.clip(us); g.fillStyle = u.s; g.fill(cut([[26, y - 30], [70, y - 30], [60, y + 90], [-10, y + 90], [14, y + 50, 8]])); line(seg(10, y + 34, 10, y + 78, -2, 0), u.d, 2.4, 0.9, 0.7); g.restore(); line(cut([[-56, y - 6], [8, y + 30, -13], [66, y - 6, -13]], false), u.ink, 6, 1, 1); line(cut([[-56, y - 6], [8, y + 30, -13], [66, y - 6, -13]], false), u.l, 3.4, 1, 0.8); g.restore();
        for (const [e, k] of [[[[-46, y - 34], [-26, y + 32, 5], [7, y + 82, 5]], 1], [[[58, y - 34], [46, y + 18, -5], [13, y + 82, -7]], 0]]) { line(cut(e, false), cr.ink, 10, 1, 1.4); line(cut(e, false), cr.b, 7, 1, 1.2); if (k && S > 0.4) line(moved(cut(e, false), -1.6, -1), cr.l, 1.4, 0.8, 0.6); }
        // three buttons that still hold, the cloth between them opens
        line(cut([[10, y + 80], [10, w - 8, 0]], false), r.ink, 1.8, 0.9, 0.8); for (const yy of [y + 95, y + 114]) { g.fillStyle = u.b; const q = cut([[10, yy - 9], [16.5, yy, 0], [10, yy + 9, 0], [3.5, yy, 0]]); g.fill(q); line(q, r.ink, 1.3, 0.9, 0.7); }
        line(cut([[B.hiN - 14 + fl, hem - 6], [-6 + fl, hem + 3], [16 + fl, hem + 2], [B.hiF + 12 + fl, hem - 10]], false), cr.b, 6, 1, 0.9); line(cut([[10, w + 12], [12 + fl, hem + 8, 2]], false), cr.b, 4.6, 1, 0.9);
        // torn seams: under the arm and on the side
        const rip = (P_, Q) => { const p = cut([...P_, ...Q]); g.fillStyle = u.d; g.fill(p); line(p, r.ink, 1.5, 0.95, 0.8); }; rip([[B.waF - 1, w - 48], [B.waF - 9, w - 32, 0], [B.waF - 2, w - 14, 0]], [[B.waF - 17, w - 25, 0], [B.waF - 15, w - 40, 0]]); rip([[B.hiN + 6, 2], [B.hiN + 1, 18, 0], [B.hiN + 6, 36, 0]], [[B.hiN - 5, 26, 0], [B.hiN - 4, 12, 0]]);
        if (S > 0.34) for (const [x, yy] of [[B.waF - 9, w - 38], [B.waF - 10, w - 28], [B.waF - 9, w - 20]]) line(seg(x - 7, yy + 1, x + 8, yy - 2), si.h, 1.5, 0.95, 0.7);
      } });
      g.fillStyle = sk.s; g.fill(cut([[-32, y - 32], [44, y - 32], [43, y - 17], [-29, y - 17]])); for (const yy of [y + 86, y + 105, y + 123]) cel(circP(10, yy, 5), si, { sh: 2, hl: 1.2, line: 1.5 });
      // the belt on its last hole
      cel(cut([[B.waN - 11, w - 6], [B.waF + 11, w - 8, -5], [B.waF + 13, w + 13, 0], [B.waN - 13, w + 16, 6]]), ramp("#2a2440"), { sh: 6, hl: 3, line: 1.7 }); cel(cut([[-6, w - 10], [22, w - 11], [22, w + 15], [-6, w + 16]]), si, { sh: 5, hl: 3, line: 1.6 }); g.fillStyle = "#2a2440"; g.fillRect(1, w - 4, 14, 13); g.fillStyle = si.b; g.fillRect(6, w - 1, 12, 5);
    },
    weiFront: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, cr = T.trim, y = B.shY - br, a = B.shN, b = B.shF;
      // the collar does not meet round such a neck
      for (const [P_, e, k] of [[[[-74, y + 6], [-66, y - 32, 6], [-46, y - 27, 2], [-27, y + 16, 4], [-32, y + 40, 0], [-53, y + 24, 3]], [[-65, y - 29], [-47, y - 24, 2], [-29, y + 16, 4], [-32, y + 36, 0]], 1], [[[74, y + 4], [71, y - 30, -4], [56, y - 28, 0], [45, y + 10, -4], [48, y + 34, 0], [62, y + 20, -2]], [[70, y - 28], [57, y - 25, 0], [47, y + 10, -4], [48, y + 30, 0]], 0]]) { cel(cut(P_), k ? r : { ...r, b: mixc(r.b, r.s, 0.3) }, { sh: 8, dsh: 3, hl: 3, line: 1.9 }); line(cut(e, false), cr.b, 5, 1, 1); }
      ha_farPlate(46, T.steel, T.trim);                                                                  // the far shoulder's steel (the near one hangs on the arm)
    },
  });
  // the notebook and the stub of a pencil in his fingers: hold "note_wei" in the near hand with the pose "note"; the one on the chest is gone then
  const pad = (open) => { const r = ramp("#3f86b8"); if (!open) { cel(cut([[-12, -14], [12, -14], [12, 15], [-12, 15]]), r, { sh: 4, hl: 2, line: 1.7 }); g.fillStyle = r.d; g.fillRect(-12, -14, 5, 29); g.fillStyle = "#eaf2ff"; g.fillRect(9.4, -11, 2, 24); g.fillRect(-3, -8, 9, 7); } else { cel(cut([[-20, -9], [0, -5], [21, -10], [23, 6], [1, 11], [-19, 7]]), r, { sh: 0, line: 1.7 }); cel(cut([[-17, -10], [0, -6, 2], [18, -11, 2], [20, 3], [1, 8, -2], [-16, 4, -2]]), ramp("#e6eefb"), { sh: 3, line: 1.2 }); line(seg(0, -6, 1, 8), "#5f7398", 1.4, 0.9, 0.7); if (S > 0.3) for (let i = 0; i < 3; i++) { line(seg(-13, -5 + i * 3.6, -3, -2.4 + i * 3.6), "#4a6fae", 1.2, 0.8, 0.6); line(seg(4, -2.4 + i * 3.6, 15, -5.4 + i * 3.6), "#4a6fae", 1.2, 0.8, 0.6); } } };
  const stub = () => { cel(cut([[-3.4, -11], [3.4, -11], [3.4, 7], [0, 14], [-3.4, 7]]), ramp("#3fb0c0"), { sh: 2, hl: 1.4, line: 1.4 }); g.fillStyle = "#dfd3dd"; g.fill(cut([[-3, 7], [3, 7], [0, 14]])); g.fillStyle = "#1a1f3c"; g.fill(cut([[-1.4, 10.6], [1.4, 10.6], [0, 14]])); };
  Object.assign(ARMS, { penWeiN: A_([140, 58, 120], [-0.8, 1, 0], "pinch", [0.72, 0.62, 0.30], [0.05, 0.5, -0.86], { wob: [3, 2, 17] }), padWeiF: A_([30, 122, 96], [0.8, 1, 0.1], "cup", [-0.40, -0.16, 0.90], [-0.1, -0.97, 0.1], FR_) }); P2.note = pz("penWeiN", "padWeiF", { ...LGS.stand, cr: 0.07, hr: 0.14, hp: 0.9 });
  HOLD.note_wei = (w, an, t, o) => {
    const q = o.fr, P_ = gripOf(q.G.zf).palm, nk = q.J.neck, m = ramp("#b9c7e0"), x = P_[0] + 4, y = P_[1] - 9; for (const dx of [44, 52]) { const p = seg(nk[0] + dx, nk[1] + 30 + dx * 0.1, x - 10, y - 4, -4, 26); line(p, m.ink, 4.4, 1, 1); line(p, m.b, 2.2, 1, 0.8); } at(x, y, -0.06, () => pad(1)); const k = Math.sin(t * 13) * 1.6; at(w[0] + 27 + k, w[1] + 17, -0.42, stub, 1.15, 1.35);
  };
  window.ha_pad = pad; window.ha_stub = stub;
  Object.assign(CAST, {
    wei_te: {
      name: "ВЭЙ ТЕ", size: 1.35, headk: 0.86, B: { ...BUILD.strong, shN: -110, shF: 92, shY: -224, waN: -60, waF: 56, waY: -86, hiN: -50, hiF: 47, neckW: 38, head: [13, -291], th: 172, sn: 160, up: 126, fo: 114, aw: [45, 37, 25], lw: [49, 36, 26], hs: 1.34 }, skin: WSK, seed: 52, muscle: 1, hair2: "wei_te", hair: { style: "none", r: ramp("#262c4e") },
      eyes: { iris: "#7fa6d8", size: 0.92, tilt: -0.05 }, brows: { thick: 1.9, c: "#171a30", y: -6 }, nonose: 1,
      face2: (c, E, t, o) => {
        const sk = c.skin, Y = o.Y, Q = o.Q;
        skull(c, o, [[-31, -32], [8, -43], [31, -30], [36.5, -9], [34.6, 2], [38, 12], [38.6, 28], [38, 42], [33.5, 54], [24, 59.5], [4, 60], [-6, 57.5], [-25, 47.5], [-34.5, 39.5], [-37, 30], [-37, 15], [-35, 0]], () => {
          at(Y * 3.6, Q * 2.6 + o.jaw, 0, () => { line(seg(13, 50, 13.4, 59), sk.d, 2.2, 0.9, 0.7); if (S > 0.4) { crease(-28, 18, -21, 44, -5, -6, sk.s, 0.95); line(seg(-15, 23, -6, 36, -3, 1), sk.s, 2, 0.8, 0.7); line(seg(34, 24, 33, 36, 2, 0), sk.s, 1.8, 0.8, 0.6); line(seg(4, 45, 21, 45, 0, 2), sk.s, 1.6, 0.7, 0.6); } });
        });
        nose(sk, Y, Q, [[24, 5], [28, 10], [27, 15], [33.5, 22], [31.5, 27], [26, 27.6], [23, 26]], [[18, 21], [16.4, 25], [19, 27.4]], [[23, 7], [27, 15], [33, 22], [30, 27.6], [20, 27.8], [23, 21]]);
      },
      top: { k: "wei", r: ramp("#eaf1fc", { sh: "#3b478e", sk: 0.36, dk: 0.58 }), trim: ramp("#b51f45", { sh: "#3a0c3a" }), under: ramp("#2b3354"), steel: ramp("#93a6c8", { sh: "#1c2154", sk: 0.48, dk: 0.68 }), sleeves: "short",
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, cr = T.trim, u = T.under, si = ramp("#c6d3ea"), y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = 38, fl = sw(3, 1);
          const p = cut([[-26, y - 24], [a + 8, y - 4, -7], [a - 3, y + 46, -5], [B.waN - 9, w + 2, 7], [B.hiN - 15 + fl, hem, -4], [0 + fl, hem + 9, 4], [B.hiF + 13 + fl, hem - 2, 4], [B.waF + 9, w + 2, 4], [b + 3, y + 46, 7], [b - 8, y - 4, -5], [26, y - 24, -7]]); TORSO = [p];
          cel(p, r, { sh: 17, dsh: 8, hl: 7, line: 2.2, in: () => {
            crease(a + 20, y + 40, -12, y + 92, 18, 14, r.s, 0.95); crease(b - 20, y + 40, 16, y + 92, -18, -14, r.s, 0.95); if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.75, r.h); for (const [x0, y0, x1, y1, k, v] of [[a + 8, y + 54, -14, y + 74, 8, 9], [b - 8, y + 54, 18, y + 74, -8, -9], [B.waN - 6, w - 20, -8, w - 30, -6, -7], [B.waF + 6, w - 20, 12, w - 30, 6, 7], [B.waN - 6, w - 2, -6, w - 6, 6, 7], [B.waF + 6, w - 2, 10, w - 6, -6, -7]]) F(x0, y0, x1, y1, k, v); }
            line(cut([[a + 4, y + 30], [0, y + 40, -4], [b - 4, y + 30, -4]], false), cr.ink, 6, 1, 1); line(cut([[a + 4, y + 30], [0, y + 40, -4], [b - 4, y + 30, -4]], false), cr.b, 4, 1, 0.9); line(seg(1, y + 40, 1 + fl, hem + 8), r.d, 2.2, 0.9, 0.7);
            // the seam of the back has opened
            const q = cut([[1, y + 46], [9, y + 62, 0], [6, y + 78, 0], [10, y + 92, 0], [1, y + 116, 0], [-8, y + 94, 0], [-5, y + 78, 0], [-8, y + 62, 0]]); g.fillStyle = u.b; g.fill(q); line(q, r.ink, 1.6, 1, 0.8); if (S > 0.3) for (const [k, e] of [[58, 2], [72, -2], [86, 1], [100, -1]]) line(seg(-9, y + k + e, 11, y + k - e), si.h, 1.7, 0.95, 0.7);
            line(cut([[B.hiN - 14 + fl, hem - 6], [0 + fl, hem + 3, 4], [B.hiF + 12 + fl, hem - 8, 4]], false), cr.b, 6, 1, 0.9);
          } });
          cel(cut([[B.waN - 12, w - 5], [B.waF + 12, w - 7, -5], [B.waF + 14, w + 14, 0], [B.waN - 14, w + 17, 6]]), ramp("#2a2440"), { sh: 6, hl: 3, line: 1.7 });
          cel(cut([[-58, y - 6], [-52, y - 32, 5], [0, y - 24, -6], [52, y - 32, -6], [58, y - 6, 5], [0, y + 6, 7]]), r, { sh: 8, dsh: 3, hl: 3, line: 1.9, in: () => line(cut([[-52, y - 29], [0, y - 21, -6], [52, y - 29, -6]], false), cr.b, 5, 1, 1) });
          ha_farPlate(46, T.steel, T.trim, 0.94);
        } },
      chest: (B, br, t, sw) => {
        if (HA_.o.holdN && HA_.q.A.n.t === "pinch") return; const y = B.shY - br, m = ramp("#b9c7e0"), X = 7 + sw(2, 1.6), Y = y + 62;
        for (const [ax, ay, k] of [[-37, y - 22, -9], [51, y - 24, 9]]) { const p = seg(ax, ay, X, Y - 15, k * 1.3, 11); line(p, m.ink, 5, 1, 1.1); line(p, m.s, 3, 1, 0.9); if (S > 0.3) for (let i = 1; i < 11; i++) { const e = i / 11, v = 1 - e, mx = (ax + X) / 2 + k * 1.3, my = (ay + Y - 15) / 2 + 11; g.fillStyle = m.h; g.fill(circP(v * v * ax + 2 * e * v * mx + e * e * X, v * v * ay + 2 * e * v * my + e * e * (Y - 15), 1.7)); } }
        at(X + 13 + sw(4, 0.5), Y + 5, -0.34 + sw(4, 0.02), () => { line(seg(-4, -22, 0, -10), m.ink, 2, 1, 0.8); ha_stub(); }); at(X, Y, 0.05 + sw(2, 0.012), () => { line(circP(0, -16, 3.6), m.ink, 2.6, 1, 0.8); ha_pad(); });
      },
      padItem: (c, z, B, join) => {
        if (S > 0.24) { const sk = z.near ? c.skin : far_(c.skin), a = B.aw[0], R = c.top.r; for (const v of z.near ? [-0.62, 0.02, 0.6] : [-0.2, 0.6]) { const p = cut([z.U.at(0.66, v * a - 5), [...z.U.at(0.46, v * a + 2), 0], [...z.U.at(0.66, v * a + 7), 0]]); g.fillStyle = sk.s; g.fill(p); line(cut([z.U.at(0.62, v * a - 5), [...z.U.at(0.46, v * a + 2), 0], [...z.U.at(0.62, v * a + 6), 0]], false), R.ink, 1.6, 0.95, 0.8); } }
        if (!z.near) return; const d = z.U.d, rot = wrapA(Math.atan2(d[1], d[0]) - Math.PI / 2); at(z.S[0], z.S[1], clamp(rot, -2.2, 2.2) * 0.62, () => ha_plate(48, c.top.steel, c.top.trim));
      },
      bottom: { r: ramp("#dfe8f7", { sh: "#3b478e", sk: 0.36 }) }, shoes: { k: "boot", r: ramp("#2a2440") },
      temper: { p: [3.6, 0.9, 0.2], pr: [3.2, 0.75, 0], cr: [2.7, 0.7, 0], tp: [3.4, 0.7, 0], tc: [2.9, 0.68, 0], hr: [2.4, 0.65, 0], hp: [2.6, 0.7, 0], yc: [3.6, 0.8, 0], yp: [3.0, 0.86, 0], yh: [3.9, 0.82, 0] },
    },
  });

  // ================= SUN BIAO
  // both eyes drawn by the hero himself: n / f = how the near and the far eye differ, a function after each
  // the hair from behind: one mass and long locks from the crown to the nape. o: len = where they end, w = how wide, out = how far they go to the sides, low: the lower edge of the mass
  const backMass = (H_, N, hsw, o) => {
    const P_ = H_.pal, s = hsw(1) * (o.sway ?? 1.1), mir = (L) => (L || []).map(([l, n]) => [{ ...l, b: -l.b }, n.map(([x, y]) => [-6 - x, y])]); if (o.side !== 0) { layerOf(N.back, P_, 1); layerOf(mir(N.back), P_, 1); }
    const m = spl([[-46, -10], [-41, -36], [-20, -54], [10, -55], [33, -40], [40, -12], ...(o.low || [[34, 20], [20, 36], [-3, 41], [-27, 36], [-42, 18]]).slice().sort((a, b) => b[0] - a[0])]); line(m, P_.out, 1.8, 1, 1.2); g.fillStyle = P_.dark; g.fill(m);
    const X = o.xs || [-37, 35, -25, 24, -13, 13, 0], L = X.map((x, i) => stat([[x * 0.5 - 2, -47 + Math.abs(x) * 0.34], [x * 1.04 - 1, -26 + Math.abs(x) * 0.2], [x * (o.out || 1.1) - 1, 6], [x * (o.out || 1.1) * 1.05 + (x < 0 ? -4 : 3), o.len - Math.abs(x) * 0.5 + (i % 3) * 4]], (o.w || 21), x < 0 ? 0.5 : -0.5, 0.9, s)); for (const q of L) layerOf([q], P_, 0, 0.7);
  };
  const eyes2 = (c, o, E, n, f, after) => {
    const { Y, Q } = o, EE = { ...E, open: (E.open ?? 0.86) * (o.blink ?? 1) }; for (const near of [true, false]) { const q = near ? n : f, b = near ? o.blinkN : o.blinkF, e = { ...EE, ...(q.E || {}), open: EE.open * (b ?? 1) * (q.open ?? 1) }; at(near ? 1.5 + Y * 4.2 : 27 + Y * 3.2, 8.5 + Q * 3.2, 0, () => { eye({ ...c, eyes: { ...c.eyes, ...q } }, e, near); after?.(near, e, q); }, near ? 1 - 0.03 * Y : 1 - 0.13 * Math.max(0, Y) - 0.05 * Math.min(0, Y), 1); }
  };
  const SSK = SKIN("#d8bdb4", { s: mixc("#d8bdb4", "#5c3f6e", 0.4), d: mixc("#d8bdb4", "#3f2a58", 0.6) });
  Object.assign(HAIR2, {
    sun_biao: {
      pal: { out: "#23283f", line: "#39405e", deep: "#5a6485", dark: "#77829f", base: "#9aa5c0", mid: "#b9c3d8", hi: "#dbe3f0", spec: "#f0f5fc" }, backLit: 1,
      cap: [[0, 0], [1, 0], [1, 1]],
      locks: {
        back: [{ p: [[-44, -2], [-53, 12], [-55, 26], [-61, 39]], w: 13, b: 0.4, h: 0.3 }, { p: [[-40, 10], [-47, 24], [-47, 38], [-53, 50]], w: 13, b: 0.4, h: 0 }, { p: [[-30, 20], [-35, 34], [-33, 46], [-38, 57]], w: 11, b: 0.3, h: 0 }],
        low: [{ p: [[-42, -24], [-51, -12], [-54, 2], [-60, 14]], w: 11, b: 0.5, h: 0.6 }, { p: [[-44, 2], [-50, 14], [-50, 27], [-55, 39]], w: 11, b: 0.4, h: 0.4 }, { p: [[-38, -14], [-47, -3], [-49, 11], [-55, 24]], w: 13, b: 0.5, h: 0.8 }],
        side: [{ p: [[-32, -18], [-35, -8], [-34, 2], [-36, 12]], w: 7.5, b: 0.4, h: 0.5 }],
        crown: [{ p: [[-45, -24], [-36, -49], [-10, -62], [15, -57]], w: 4.6, b: 0.4, h: 0.6 }, { p: [[-40, -31], [-22, -52], [4, -59], [28, -46]], w: 5.4, b: 0.4, h: 0.8 }, { p: [[-34, -36], [-13, -49], [9, -52], [31, -36]], w: 4.4, b: 0.4, h: 0.6 }],
      },
      loose: { crown: 0.8, back: 1.2, low: 1.0 },
      front(H_, N, f) { const P_ = H_.pal; layerOf(N.crown, P_, 0, 0.55); const m = cut([[-28, -14], [-33, -25, 1], [-35, -22, 0], [-38, -35, 1], [-41, -30, 0], [-45, -39, 1], [-52, -26, 3], [-55, -6, 3], [-51, 13, 3], [-43, 12, 0], [-41, -2, -3], [-36, -10, -2]]); line(m, P_.out, 1.4, 1, 1); g.fillStyle = P_.base; g.fill(m); layerOf(N.low, P_, 0, 0.6); layerOf(N.side, P_, 0, 0.5); },
      behind(c, H_, N, q, hsw) {
        const sk = c.skin, P_ = H_.pal, s = hsw(1) * 0.7; cel(spl([[-46, -10], [-40, -36], [-17, -55], [10, -55], [33, -38], [39, -11], [35, 14], [24, 32], [-3, 39], [-29, 32], [-41, 14]]), sk, { sh: 8, hl: 4, line: 1.7, in: () => { if (S > 0.4) { crease(-22, 14, -8, 34, 3, 4, sk.s, 0.9); crease(18, 14, 6, 34, -3, -4, sk.s, 0.9); line(seg(-14, 26, 10, 26, 0, 3), sk.s, 1.8, 0.8, 0.6); } } });
        cel(spl([[35, -4], [42, -6], [45, 4], [39, 17], [33, 15]]), sk, { sh: 4, line: 1.4 }); cel(spl([[-41, -4], [-48, -6], [-51, 4], [-46, 16], [-40, 14]]), sk, { sh: 4, line: 1.4 });
        layerOf([stat([[-34, -22], [-24, -48], [-4, -57], [16, -53]], 5, 0.4, 0.8, s), stat([[-37, -12], [-22, -36], [2, -44], [24, -40]], 4.6, 0.4, 0.6, s)], P_, 0, 0.5);
        { const m = cut([[-44, -14], [-41, -30, 1], [-37, -21, 0], [-32, -23, 1], [-28, -11, 0], [-20, -10, 1], [-15, -1, 0], [-6, -4, 1], [0, 4, 0], [8, -4, 1], [14, 1, 0], [20, -10, 1], [26, -9, 0], [30, -23, 1], [34, -19, 0], [38, -28, 1], [41, -12, 1], [36, 24, 2], [-4, 34, 4], [-40, 24, 4]]); line(m, P_.out, 1.4, 1, 1); g.fillStyle = P_.dark; g.fill(m); }
        layerOf([[-37, -12, -45, 34, 13], [33, -14, 40, 30, 13], [-30, 0, -36, 46, 14], [27, 0, 31, 44, 14], [-19, 8, -22, 52, 15], [16, 8, 18, 51, 15], [-7, 12, -9, 55, 15], [5, 12, 6, 55, 15]].map(([x0, y0, x1, y1, w], i) => stat([[x0, y0], [mixn(x0, x1, 0.5) + (x0 < 0 ? -2 : 2), mixn(y0, y1, 0.35)], [mixn(x0, x1, 0.8), mixn(y0, y1, 0.7)], [x1, y1]], w, x0 < 0 ? 0.4 : -0.4, i % 3 ? 0.6 : 0.2, s)), P_, 0, 0.6);
      },
    },
  });
  WEAR.sun_eyes = (c, w, t, sw, o) => { const E = c.E_ || {}, sick = FLIP > 0, bad = { iris: "#dfe6f1", pupil: "#c3cddd", white: "#cdd6e4", open: 0.9, E: { look: [0, 0] }, bad: 1 }, ok = {}; eyes2(c, o, E, sick ? bad : ok, sick ? ok : bad, (near, e, q) => { const a = near ? 11 : 7.6; if (q.bad && e.open > 0.3) { g.save(); g.globalAlpha *= 0.62; g.fillStyle = "#e9eef7"; g.beginPath(); g.ellipse(near ? 1.3 : 0.6, -0.4, near ? 4.4 : 3.6, 4.4 * Math.min(1, e.open), 0, 0, TAU); g.fill(); g.restore(); } if (S > 0.4) { line(seg(-a * 0.8, 7.4, a * 0.8, 7.2, 0, 3.4), c.skin.s, 1.7, 0.95, 0.6); line(seg(-a * 0.6, 11, a * 0.7, 10.6, 0, 2.6), c.skin.s, 1.3, 0.7, 0.6); } }); };
  // a steel badge with a broken sword and a bunch of keys: used by the clothes, so they are global
  window.ha_badge = (R) => { const m = ramp("#b4c2da", { sh: "#23285e", sk: 0.42, dk: 0.62 }), k = "#1b2145"; cel(circP(0, 0, R), m, { sh: 4, hl: 3, line: 2 }); line(circP(0, 0, R * 0.78), m.d, 1.4, 0.9, 0.6); const f = R / 14; g.fillStyle = k; g.fill(cut([[-1.9 * f, 5 * f], [-1.9 * f, -2.4 * f], [0.2 * f, -0.6 * f], [1.9 * f, -4 * f], [1.9 * f, 5 * f]])); g.fillRect(-5.2 * f, 4.4 * f, 10.4 * f, 2.1 * f); g.fillRect(-1.3 * f, 6 * f, 2.6 * f, 4 * f); at(3.2 * f, -7 * f, 0.62, () => { g.fillStyle = k; g.fill(cut([[-1.9 * f, 3 * f], [0.4 * f, 1.4 * f], [1.9 * f, 3.4 * f], [1.9 * f, -2.6 * f], [0, -5 * f], [-1.9 * f, -2.6 * f]])); }); };
  window.ha_keys = (sx) => { const m = ramp("#a9b7d2", { sh: "#23285e", sk: 0.42 }); line(circP(0, 7, 8), m.ink, 4.4, 1, 1); line(circP(0, 7, 8), m.l, 2, 1, 0.8); for (const [x, r, l, i] of [[-7, 0.42, 25, 0], [7, -0.34, 24, 1], [-3, 0.14, 30, 2], [3, -0.10, 27, 3]]) at(x, 12, r + sx * (0.03 + 0.012 * i), () => { cel(circP(0, 5, 4.8), i % 2 ? m : { ...m, b: mixc(m.b, "#4a5890", 0.35) }, { sh: 2, hl: 1.4, line: 1.5 }); cel(cut([[-1.8, 9], [1.8, 9], [1.8, l], [-1.8, l]]), m, { sh: 1.4, line: 1.4 }); g.fillStyle = m.b; g.fillRect(1.4, l - 7, 4, 2.6); g.fillRect(1.4, l - 3, 4, 2.6); line(seg(5.6, l - 7, 5.6, l), m.ink, 1, 0.8, 0.5); }); };
  Object.assign(TOP, {
    // the coat of a storekeeper, to the knees, a belt over it, a list in the pocket
    sun: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, u = T.under, fr = { ...r, b: mixc(r.b, r.s, 0.42), l: r.b }, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.4 * k), be = T.belt, pp = ramp("#d5deee");
      cel(cut([[B.hiN - 2, -10], [B.hiN - 16 + e(2), H - 10], [B.hiF + 14 + e(3), H - 12], [B.hiF + 2, -10]]), { ...r, b: r.d, s: r.d }, { sh: 0, line: 1.4 });
      cel(cut([[10, w + 6], [17, 40, -2], [20 + e(4), H - 5, -2], [B.hiF + 22 + e(3), H - 9, -3], [B.hiF + 14, 60, 2], [B.waF + 5, w + 6, 3]]), fr, { sh: 13, dsh: 6, line: 2, in: () => { if (S > 0.2) { crease(B.hiF - 4, 6, B.hiF + 8 + e(3), H, -6, -9, r.d, 0.7); crease(B.waF + 2, w + 18, 20, w + 38, -6, -7, r.d, 0.75); } } });
      const np = cut([[B.waN - 6, w + 4], [B.hiN - 9, 0, 3], [B.hiN - 24 + e(1), H, 3], [-14 + e(2), H + 9, -4], [13 + e(5), H + 2, -2], [14, 40, 2], [13, w + 4, 1]]); cel(np, r, { sh: 14, dsh: 6, hl: 5, line: 2, in: () => { if (S > 0.2) { crease(B.hiN + 2, 40, B.hiN - 9 + e(1), H + 2, 5, 9, r.d, 0.75, r.l); crease(-6, 60, -9 + e(2), H + 8, 4, 8, r.s, 0.95); crease(B.waN - 4, w + 18, -14, w + 40, 7, 8, r.d, 0.75, r.l); } line(cut([[B.hiN - 23 + e(1), H - 9], [-14 + e(2), H, -4], [12 + e(5), H - 7, -2]], false), r.d, 1.6, 0.8, 0.6); } });
      // a big patch pocket with the list of things that were given away
      if (S > 0.12) { cel(cut([[-29, -22], [-8, -24], [-9, 4], [-28, 4]]), pp, { sh: 4, line: 1.4 }); if (S > 0.3) for (let i = 0; i < 3; i++) line(seg(-26, -18 + i * 4, -13, -19 + i * 4), "#5f7398", 1.2, 0.8, 0.6); cel(cut([[-37, -8], [-3, -11], [-2, 28, 2], [-20, 34, 2], [-37, 29, 2]]), r, { sh: 6, dsh: 3, hl: 2, line: 1.7 }); line(seg(-36, -2, -3, -5), r.d, 1.4, 0.8, 0.6); }
      const body = spl([[-14, y - 11], [a * 0.74, y - 10], [a - 6, y + 9], [a - 9, y + 44], [B.waN - 8, w], [B.waN - 9, w + 11, 1], [B.waF + 7, w + 10, 1], [B.waF + 6, w], [b, y + 52], [b + 2, y + 14], [b * 0.74, y - 2], [22, y - 7]]); TORSO = [body];
      cel(body, r, { sh: 14, dsh: 6, hl: 6, line: 2, in: () => {
        if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.78, r.l); F(a, y + 48, a + 34, y + 70, 9, 10); F(a - 4, y + 74, a + 26, y + 92, 7, 8); F(b - 2, y + 58, 22, y + 82, -8, -9); F(B.waN - 6, w - 18, -4, w - 2, 7, 8); F(B.waF + 4, w - 16, 18, w - 3, -6, -7); }
        g.fillStyle = u.b; g.fill(cut([[-16, y - 20], [32, y - 20], [28, y + 10, -2], [13, y + 52, -3], [-6, y + 10, -3]])); g.fillStyle = u.s; g.fill(cut([[10, y - 20], [34, y - 20], [28, y + 10, -2], [13, y + 52, -3], [12, y + 10, 2]])); if (S > 0.3) { line(seg(10, y, 12, y + 46), u.d, 1.8, 0.9, 0.6); for (const k of [12, 26, 40]) { g.fillStyle = u.h; g.fill(circP(11, y + k, 1.7)); } }
        line(cut([[13, y + 50], [15, w + 12, -1]], false), r.ink, 1.9, 0.95, 0.8);
      } });
      for (const [L, k] of [[[[-15, y - 12], [-29, y + 6, 2], [-19, y + 15, 0], [-24, y + 22, 0], [12, y + 54, 3], [7, y + 28, 0], [-2, y + 6, 0]], 1], [[[30, y - 9], [39, y + 8, -2], [30, y + 15, 0], [34, y + 22, 0], [14, y + 54, -3], [19, y + 26, 0], [25, y + 6, 0]], 0]]) cel(cut(L), k ? r : fr, { sh: 5, dsh: 2, hl: 2.4, line: 1.7 });
      for (const yy of [y + 66, y + 92, w + 42, w + 78]) cel(circP(8, yy, 3.4), ramp("#39415f"), { sh: 1.2, hl: 1, line: 1.3 });
      cel(cut([[B.waN - 9, w + 3], [B.waF + 8, w + 1, -4], [B.waF + 9, w + 15, 0], [B.waN - 10, w + 18, 5]]), be, { sh: 5, hl: 2, line: 1.6 }); cel(cut([[4, w + 1], [22, w], [22, w + 18], [4, w + 19]]), ramp("#9fb0d0"), { sh: 4, hl: 2, line: 1.5 }); g.fillStyle = be.d; g.fillRect(8, w + 5, 10, 9);
    },
    sunFront: (c, B, t, br, sw) => {
      const r = c.top.r, u = c.top.under, y = B.shY - br, w = B.waY, R_ = FLIP > 0;                                                    // R_: his right side is the near one
      cel(cut([[-22, y + 4], [-19, y - 17, 3], [7, y - 6, 3], [2, y + 12, 0], [-8, y + 14, 2]]), u, { sh: 4, hl: 2, line: 1.6 }); cel(cut([[32, y + 4], [31, y - 14, -2], [12, y - 6, -2], [15, y + 11, 0], [25, y + 13, -2]]), { ...u, b: mixc(u.b, u.s, 0.4) }, { sh: 4, line: 1.6 });
      at(R_ ? 33 : -21, y + 48, R_ ? 0.05 : -0.08, () => ha_badge(14.5), R_ ? 0.92 : 1, 1); at(R_ ? -17 : 32, w + 15, 0, () => ha_keys(sw(3, 1)), R_ ? 1.1 : 1, 1.1);
    },
  });
  Object.assign(CAST, {
    sun_biao: {
      name: "СУНЬ БЯО", size: 0.92, B: { ...BUILD.lean, shN: -53, shF: 43, shY: -196, waN: -36, waF: 33, waY: -80, hiN: -39, hiF: 36, neckW: 10, head: [24, -259], th: 168, sn: 162, up: 116, fo: 104, aw: [20, 17, 13], lw: [29, 22, 16], hs: 0.98 }, skin: SSK, seed: 61, jaw: -1.6, noarm: "R", noeyes: 1, nonose: 1, hair2: "sun_biao", hair: { style: "none", r: ramp("#9aa5c0") },
      eyes: { iris: "#94a3bb", shape: "narrow", size: 1.02, white: "#dde4ef" }, brows: { thick: 1.25, c: "#c6cfe0", y: -5.4 }, wear: [{ k: "sun_eyes", ky: 0, kq: 0 }],
      face2: (c, E, t, o) => {
        const sk = c.skin, Y = o.Y, Q = o.Q, j = o.jaw; c.E_ = E;
        skull(c, o, [[-52, -6], [-49, -30], [-37, -48], [-17, -57], [5, -57], [25, -48], [35, -32], [36.4, -10], [32.6, 2], [37, 11], [33.4, 22], [30.6, 33], [27, 47], [18, 54], [6, 53], [-8, 43], [-21, 33], [-34, 31], [-45, 20]], () => {
          at(Y * 3.4, Q * 2.6, 0, () => {
            crease(-17, 20, 0, 44 + j, 5, 9, sk.s, 0.95); crease(-27, 12, -16, 30, -3, -5, sk.s, 0.8); if (S < 0.3) return;
            for (const q of [[-16, -20, 22, -22, 0, -3], [-13, -27, 27, -28, 0, -3], [-9, -34, 22, -35, 0, -3]]) line(seg(...q), sk.s, 1.8, 0.95, 0.6); line(seg(13, 27, 5, 43 + j, -4, 0), sk.d, 1.9, 0.9, 0.7); line(seg(32, 27, 31, 40 + j, 2.4, 0), sk.s, 1.7, 0.95, 0.6); line(seg(-12, 8, -20, 5, 0, -1), sk.s, 1.5, 0.9, 0.6); line(seg(-12, 11, -20, 13, 0, 1), sk.s, 1.5, 0.9, 0.6); line(seg(18, -9, 19, 0, 1, 0), sk.s, 1.6, 0.9, 0.6); line(seg(11, 47 + j, 21, 47 + j, 0, 2), sk.s, 1.5, 0.8, 0.6);
            const x = FLIP > 0 ? -3 : 29; line(seg(x + 4, -13, x + 1, -1, -1, 0), sk.d, 1.9, 0.8, 0.7); line(seg(x - 2, 16, x - 6, 27, -1, 0), sk.d, 1.9, 0.8, 0.7);
          });
        }); ear(sk, { yaw: Y, pitch: Q }, 1.12);
        nose(sk, Y, Q, [[24, 0], [30, 7], [31, 14], [35, 24], [32.5, 29], [27, 28], [23.6, 26.6]], [[19, 21], [17, 25], [19.6, 27.6]], [[22, 4], [29, 14], [34, 24], [31, 29], [20, 28], [23, 20]]);
      },
      top: { k: "sun", hem: 170, r: ramp("#77829c", { sh: "#1b1d50", sk: 0.4, dk: 0.62 }), under: ramp("#39456c"), belt: ramp("#3b3454"), cuff: ramp("#646f8b", { sh: "#1b1d50" }), loose: 1.2,
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.4 * k);
          cel(cut([[B.waN - 6, w + 4], [B.hiN - 12, 20, 3], [B.hiN - 26 + e(1), H, 3], [-3 + e(2), H + 9, -4], [B.hiF * 0.5 + e(4), H + 8, -3], [B.hiF + 25 + e(3), H - 2, -3], [B.hiF + 13, 20, 3], [B.waF + 6, w + 4, 3]]), r, { sh: 16, dsh: 7, hl: 6, line: 2, in: () => { crease(B.hiN + 4, 4, B.hiN - 9 + e(1), H + 2, 7, 10, r.d, 0.8, r.l); crease(B.hiF - 4, 4, B.hiF + 8 + e(3), H + 2, -7, -10, r.d, 0.8, r.l); line(seg(0, 24, -1 + e(2), H + 9), r.ink, 2, 0.95, 0.8); crease(2, 26, 4 + e(2), H + 9, 3, 6, r.d, 0.8); } });
          const p = cut([[-12, y - 16], [a - 1, y - 2, -6], [a - 6, y + 42, -3], [B.waN - 10, w + 2, 5], [B.waN - 10, w + 12, 0], [B.waF + 10, w + 12, 0], [B.waF + 10, w + 2, 0], [b + 6, y + 42, 5], [b + 1, y - 2, -3], [14, y - 16, -6]]); TORSO = [p];
          cel(p, r, { sh: 13, dsh: 6, hl: 5, line: 1.9, in: () => { for (const z of [[a + 6, y + 40, -10, y + 70, 8, 9], [b - 6, y + 40, 12, y + 70, -8, -9], [B.waN - 4, w - 16, -6, w - 2, 6, 7], [B.waF + 4, w - 16, 8, w - 2, -6, -7]]) crease(...z, r.d, 0.75, r.l); line(cut([[a, y + 24], [0, y + 34, -3], [b, y + 24, -3]], false), r.d, 1.8, 0.85, 0.7); line(seg(0, y + 34, 0, w), r.d, 1.6, 0.8, 0.6); } });
          cel(cut([[B.waN - 11, w + 2], [B.waF + 11, w, -4], [B.waF + 12, w + 15, 0], [B.waN - 12, w + 17, 5]]), T.belt, { sh: 5, hl: 2, line: 1.6 }); cel(cut([[-30, y - 6], [-25, y - 20, 3], [0, y - 14, -4], [25, y - 20, -4], [30, y - 6, 3], [0, y + 8, 5]]), r, { sh: 5, hl: 2, line: 1.7 });
        } },
      bottom: { r: ramp("#363e60") }, shoes: { k: "boot", r: ramp("#2f3148") },
      temper: { p: [4.0, 1.0, 0], pr: [3.4, 0.95, 0], cr: [3.0, 0.95, 0], cu: [3.4, 0.95, 0], tp: [3.8, 0.95, 0], tc: [3.2, 0.95, 0], hr: [2.8, 0.95, 0], hp: [3.0, 0.95, 0], ho: [3.6, 0.9, 0], yc: [3.8, 0.95, 0], yp: [3.4, 0.98, 0], yh: [4.0, 0.95, 0] },
    },
  });

  // ================= PENG HAI: the clown's mask and himself
  const RED = ramp("#b3203f", { sh: "#3a0c3a" }), BLU = ramp("#2f4c9e", { sh: "#14124a" }), MK = ramp("#e9effb", { sh: "#3b478e", sk: 0.30, dk: 0.52 }), PSK = SKIN("#b98873", { s: mixc("#b98873", "#5f2a56", 0.4), d: mixc("#b98873", "#3f1a48", 0.58) });
  // a red and blue check inside a path: rows of cells turned by rot
  const checks = (p, x, y, rot, k, n = 5) => { g.save(); g.clip(p); g.fillStyle = RED.b; g.fill(p); g.translate(x, y); g.rotate(rot); g.fillStyle = BLU.b; for (let i = -n; i < n; i++) for (let j = -n; j < n; j++) if ((i + j) & 1) g.fillRect(i * k, j * k, k + 0.3, k + 0.3); g.restore(); };
  const shadeIn = (p, dx, dy, a = 0.42) => { g.save(); g.clip(p); g.fillStyle = `rgba(16,12,62,${a})`; g.fill(shifted(p, -LX * FLIP * -dx, -LY * -dy), "evenodd"); g.fillStyle = "rgba(226,238,255,.20)"; g.fill(shifted(p, -LX * FLIP * 5, -LY * 5), "evenodd"); g.restore(); };
  const horn = (l, n) => {
    const r = ribbon(n, l.w, l.b), p = ribPath(r.L, r.R), z = n[HN - 1], y = n[HN - 2]; line(p, RED.ink, 4, 1, 1.4); g.fillStyle = RED.b; g.fill(p); g.fillStyle = BLU.b; for (let i = 0; i < 7; i++) for (let j = 0; j < 4; j++) if ((i + j) & 1) g.fill(ribStrip(r, i / 7, (i + 1) / 7, () => -1.02 + j * 0.51, () => -1.02 + (j + 1) * 0.51, 3));
    g.save(); g.clip(p); g.fillStyle = "rgba(16,12,62,.42)"; g.fill(ribStrip(r, 0, 1, () => -1.3, (u) => -0.95 + 0.9 * Math.sin(Math.min(1, u * 1.4) * Math.PI / 2))); g.fillStyle = "rgba(226,238,255,.20)"; g.fill(ribStrip(r, 0.05, 0.9, () => 1.1, () => 0.66)); g.restore();
    at(z[0], z[1], Math.atan2(z[1] - y[1], z[0] - y[0]) - Math.PI / 2, () => { cel(circP(0, 5, 8), ramp("#aebcd8", { sh: "#23285e" }), { sh: 3.4, hl: 2.4, line: 1.7 }); line(seg(-5, 7, 5, 7, 0, 1.6), "#23285e", 1.6, 1, 0.7); line(seg(0, 8, 0, 12.4), "#23285e", 1.6, 1, 0.7); });
  };
  const dome = (pts, rot) => { const p = spl(pts); line(p, RED.ink, 3.8, 1, 1.3); checks(p, -6, -36, rot, 13); shadeIn(p, 8, 8); };
  Object.assign(HAIR2, {
    clown: {
      pal: { out: "#140a26", line: "#140a26", deep: "#2a1030", dark: "#7a1c3c", base: "#b3203f", mid: "#cf4a62", hi: "#e58a98", spec: "#ffffff" }, cap: [[0, 0], [1, 0], [1, 1]],
      locks: { crown: [{ p: [[6, -44], [30, -70], [60, -74], [84, -50]], w: 42, b: 0.25, l: 1.7 }, { p: [[-22, -40], [-50, -64], [-78, -58], [-92, -28]], w: 46, b: -0.25, l: 1.8 }] },
      front(H_, N, f) {
        const X = f.yaw, L = N.crown; horn(L[0][0], L[0][1]);
        const pts = [[35, -20], [38, -34], [27, -50], [4, -59], [-20, -59], [-42, -48], [-54, -26], [-55, 0], [-48, 24], [-39, 30], [-36, 14], [-34, -4], [-26, -18], [-8, -24], [14, -25]].map(([x, y]) => [x + X * (y < -10 ? 1 : 0), y]);
        horn(L[1][0], L[1][1]); dome(pts, 0.32);
        cel(cut([[-40, 32], [-36, 12, 0], [-33, -5, 0], [-25, -18, 2], [-8, -24, 2], [14, -25, 1], [37, -19, 1], [39, -29, 0], [14, -36, -1], [-11, -34, -2], [-32, -25, -3], [-43, -6, -2], [-47, 14, 0], [-50, 28, 0]].map(([x, y, k]) => [x + X, y, k])), ramp("#d3dcf0", { sh: "#3b478e" }), { sh: 4, dsh: 2, hl: 2, line: 1.8 });
      },
      behind(c, H_, N, q, hsw) {
        const L = N.crown.map(([l, n]) => [{ ...l, b: -l.b }, n.map(([x, y]) => [-6 - x, y])]); cel(spl([[-30, 10], [30, 10], [22, 38], [-3, 44], [-26, 38]]), c.skin, { sh: 6, line: 1.5 }); for (const [l, n] of L) horn(l, n);
        dome([[-48, -4], [-43, -36], [-20, -57], [10, -58], [34, -43], [43, -12], [40, 14], [30, 28], [-3, 33], [-34, 28], [-46, 14]], -0.2); cel(cut([[-47, 10], [-34, 24, -2], [-3, 29, -3], [30, 24, -3], [42, 10, -2], [42, 21, 0], [31, 34, 2], [-3, 40, 3], [-35, 34, 3], [-47, 21, 2]]), ramp("#d3dcf0", { sh: "#3b478e" }), { sh: 4, hl: 2, line: 1.8 });
      },
    },
    peng_hai: {
      pal: { out: "#06060f", line: "#0a0a18", deep: "#100f22", dark: "#161530", base: "#1f1e3e", mid: "#35355e", hi: "#565a8c", spec: "#98a4d4" },
      cap: [[33, -23], [36.5, -36], [25, -49], [4, -56], [-19, -56], [-40, -46], [-50, -27], [-51, -4], [-46, 16], [-38, 20], [-35, 8], [-33, -6], [-27, -18], [-12, -27], [6, -31], [15, -24], [23, -30]],
      locks: {
        back: [{ p: [[-38, -8], [-55, 9], [-62, 28], [-76, 42]], w: 23, b: 0.55 }, { p: [[-32, 2], [-46, 22], [-50, 42], [-62, 58]], w: 23, b: 0.55 }, { p: [[-22, 10], [-30, 30], [-30, 48], [-38, 66]], w: 19, b: 0.4 }],
        crown: [{ p: [[-38, -42], [-55, -46], [-67, -47], [-80, -42]], w: 13, b: -0.3, h: 0, l: 1.3 }, { p: [[29, -38], [15, -56], [-13, -63], [-46, -60]], w: 21, b: 0.6, h: 1 }, { p: [[19, -39], [-2, -56], [-32, -59], [-65, -48]], w: 26, b: 0.6, h: 1 }, { p: [[7, -41], [-17, -51], [-44, -47], [-73, -29]], w: 27, b: 0.6, h: 1 }, { p: [[-8, -39], [-29, -41], [-52, -31], [-77, -9]], w: 27, b: 0.6, h: 1 }, { p: [[-22, -33], [-39, -27], [-56, -11], [-74, 11]], w: 26, b: 0.6, h: 1 }],
        low: [{ p: [[-33, -20], [-45, -9], [-56, 7], [-68, 27]], w: 24, b: 0.6, h: 0.8 }], side: [{ p: [[-31, -13], [-38, 0], [-39, 13], [-46, 27]], w: 13, b: 0.5, h: 0.6 }],
        bangs: [{ p: [[14, -33], [25, -23], [29, -11], [26, 3]], w: 5.4, b: -0.4, h: 0.4, l: 1.3 }],
      },
      behind(c, H_, N, q, hsw, strap) { backMass(H_, N, hsw, { len: 52, w: 23, out: 1.25, low: [[-46, 10], [-40, 30], [-26, 44], [-3, 49], [20, 44], [34, 28], [39, 8]] }); },
    },
  });
  // black eyes with a spark inside; w.hole: the eyes look out of the holes of a mask
  WEAR.peng_spark = (c, w, t, sw, o) => { const E = c.E_ || {}, op = (E.arc ? 0 : E.open ?? 0.86) * (o.blink ?? 1), lk = E.look || [0, 0]; if (op < 0.35 || S < 0.3) return; const tw = 0.82 + 0.18 * Math.sin(t * 5.1); for (const [x, y, k] of [[1.5 + o.Y * 4.2 + 1.3 + lk[0] * 5, 7.9 + o.Q * 3.2 + lk[1] * 3, 1], [27 + o.Y * 3.2 + 0.6 + lk[0] * 3.4, 7.4 + o.Q * 3.2 + lk[1] * 3, 0.84]]) at(x, y, 0.2, () => { const r = 4.3 * k * tw; g.fillStyle = "#bfeaff"; g.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.26 : r, a = i * TAU / 8; g.lineTo(Math.cos(a) * q, Math.sin(a) * q * 1.15); } g.fill(); g.fillStyle = "#ffffff"; g.fill(circP(0, 0, r * 0.26)); }); };
  WEAR.clown_nose = (c, w, t, sw, o) => { const j = (o.talk ? o.talk.o : 0) * 2.6; at(29, 21 + j * 0.5, 0, () => { cel(circP(0, 0, 9.6), RED, { sh: 4.4, dsh: 2, hl: 0, line: 1.9 }); g.fillStyle = "#f4c3cc"; g.beginPath(); g.ellipse(-3.2, -3.8, 2.7, 2.1, -0.6, 0, TAU); g.fill(); }); };
  // huge shoes, the laces are gone: only the empty holes and the tongue that sticks out
  FOOT2.clown = (r, sole, sh, toe) => {
    const a = clamp(sh, -1.1, 1.1), U = (x, y, k = 1) => ftR(x, y, a * k, 0, -2), T = (x, y) => ftR(x, y, -toe, 40, 22);
    cel(cut([U(4, -30), [...U(20, -40, 0.9), 3], [...U(30, -30, 0.7), 4], [26, -4, 3], [8, 0]]), { ...r, b: r.l }, { sh: 5, line: 1.7 });
    cel(cut([U(-17, -20), [...U(8, -20), -3], [26, -7, 2], [42, -4, 1], [...T(58, -13), 2], [...T(82, -11), -7], [...T(91, 8), -6], [...T(88, 21), -3], [40, 22], [-24, 22, 0], [-26, 6, -4]]), r, { sh: 9, dsh: 4, hl: 5, line: 2 });
    cel(cut([[-27, 18], [40, 19], [...T(92, 17), 0], [...T(91, 27), -3], [40, 27], [-27, 27, 0]]), sole || ramp("#d9e2f4"), { sh: 3, line: 1.6 });
    if (S > 0.2) { line(cut([[43, -3], [47, 9, 2], [43, 20, 2]], false), r.ink, 1.9, 0.95, 0.8); for (const [x, y, x1, y1] of [[14, -14, 27, -13], [22, -7, 34, -8], [30, 0, 41, -3]]) for (const [X, Y] of [[x, y], [x1, y1]]) { g.fillStyle = "#e9effb"; g.fill(circP(X, Y + 3, 2.7)); g.fillStyle = "#14081e"; g.fill(circP(X, Y + 3, 1.6)); } }
  };
  // broad stripes that run down the leg
  const stripes = (col, n = 3) => (c, o) => { const { hip, k, ft, L } = o, lo = (c.bottom.loose ?? 1) * 1.04, N = (a, b) => { const d = v2n([b[0] - a[0], b[1] - a[1]]); return [-d[1], d[0]]; }, n1 = N(hip, k), n2 = N(k, ft), nk = v2n([n1[0] + n2[0], n1[1] + n2[1]]), P_ = (p, m, w, v) => [p[0] + m[0] * w * v, p[1] + m[1] * w * v]; for (let i = 0; i < n; i++) { const v = -0.66 + i * 1.32 / (n - 1), q = spl([P_([hip[0], hip[1] - 14], n1, L[0] * lo, v), P_(k, nk, L[1] * lo, v), P_([mixn(k[0], ft[0], 0.45), mixn(k[1], ft[1], 0.45)], n2, L[1] * lo, v), P_(ft, n2, L[2] * lo * 0.9, v)], false); line(q, o.near ? col.b : col.s, 12.5, 1, 1.2); } };
  const PB = { ...BUILD.lean, shN: -57, shF: 46, shY: -208, waN: -35, waF: 32, waY: -86, hiN: -40, hiF: 37, neckW: 13, head: [9, -280], th: 176, sn: 170, up: 124, fo: 110, aw: [22, 19, 14.5], lw: [35, 32, 21], hs: 1.0 }, STR = { r: ramp("#d5def2", { sh: "#343f8a", sk: 0.36 }), loose: 1.16, tuck: 1, stripe: stripes(ramp("#3d57a6", { sh: "#17154e" })) }, LIVE = { p: [5.6, 0.62, 0.3], cr: [4.6, 0.46, 0.1], cu: [4.6, 0.48, 0], tp: [5.0, 0.5, 0], tc: [4.6, 0.46, 0], hr: [4.0, 0.42, 0.1], hp: [4.2, 0.46, 0], ho: [4.4, 0.5, 0], yc: [5.6, 0.6, 0], yh: [6.0, 0.62, 0] };
  window.ha_ruff = (rx, ry, r, front) => { const n = 9; for (const k of front ? [0, 8, 1, 7, 2, 6, 3, 5, 4] : [0, 8, 1, 7, 2, 6, 3, 5, 4]) { const a = Math.PI * (1 - k / (n - 1)), x = Math.cos(a) * rx, y = Math.sin(a) * ry * (front ? 1 : -1); cel(spl([[x * 0.72, y * 0.5 - 4], [x - 12, y + 3], [x - 7, y + 14], [x, y + 11], [x + 7, y + 14], [x + 12, y + 3]]), r, { sh: 5, dsh: 2, hl: 2, line: 1.7 }); } };
  Object.assign(TOP, {
    // a loose shirt, big trousers on braces, their waist is a hoop
    clown: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, pr = c.bottom.r, bl = T.blue, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, fl = sw(3, 2.2);
      at(6, y - 8, 0, () => ha_ruff(44, 9, T.ruff, 0));
      const body = spl([[-12, y - 12], [a * 0.74, y - 6], [a - 6, y + 12], [a - 9, y + 58], [B.waN - 16, w - 12], [B.waN - 10, w + 22, 1], [B.waF + 10, w + 20, 1], [B.waF + 15, w - 12], [b + 7, y + 56], [b + 6, y + 10], [b * 0.74, y - 5], [22, y - 10]]); TORSO = [body];
      cel(body, r, { sh: 15, dsh: 7, hl: 6, line: 2, in: () => { if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.75, r.h); F(a, y + 44, a + 34, y + 68, 9, 10); F(a - 4, y + 74, a + 30, y + 98, 8, 9); F(b, y + 54, b - 30, y + 76, -8, -9); F(B.waN - 12, w - 28, -8, w - 8, 9, 9); F(B.waF + 12, w - 26, 16, w - 8, -8, -9); } } });
      const h = cut([[B.waN - 21 + fl, w + 1], [B.waF + 20 + fl, w - 2, -8], [B.hiF + 20, 4, 3], [B.hiF + 13, 34, 2], [5, 46, 4], [B.hiN - 13, 36, 4], [B.hiN - 20, 6, 2]]); cel(h, pr, { sh: 13, dsh: 6, hl: 4, line: 2, in: () => { for (let i = 0; i < 5; i++) { const k = 0.06 + i * 0.22; line(cut([[mixn(B.waN - 19, B.waF + 18, k) + fl, w - 6], [mixn(B.hiN - 18, B.hiF + 17, k), 0, (0.5 - k) * 5], [mixn(B.hiN - 8, B.hiF + 8, k), 50]], false), bl.b, 12, 1, 1.2); } crease(B.hiN - 10, -30, 2, -4, 10, 10, pr.d, 0.6); crease(B.hiF + 12, -34, 12, -6, -9, -9, pr.d, 0.6); } });
      line(cut([[B.waN - 20 + fl, w + 4], [B.waF + 19 + fl, w + 1, -8]], false), bl.ink, 14, 1, 1.4); line(cut([[B.waN - 20 + fl, w + 4], [B.waF + 19 + fl, w + 1, -8]], false), bl.b, 10, 1, 1.2); line(cut([[B.waN - 18 + fl, w + 1], [B.waF + 17 + fl, w - 2, -8]], false), bl.l, 2, 0.8, 0.7);
      for (const [x0, x1, k] of [[a * 0.56, B.waN + 3, -4], [b * 0.66, B.waF - 5, 4]]) { line(cut([[x0, y + 4], [x1 + fl, w + 8, k]], false), bl.ink, 13, 1, 1.3); line(cut([[x0, y + 4], [x1 + fl, w + 8, k]], false), bl.b, 9.6, 1, 1.1); line(cut([[x0 - 2.6, y + 4], [x1 + fl - 2.6, w + 6, k]], false), bl.l, 1.8, 0.7, 0.6); cel(circP(x1 + fl, w + 10, 7), ramp("#d9e2f4"), { sh: 2.6, line: 1.7 }); }
      for (const yy of [y + 44, y + 76]) at(8, yy, 0, () => { const q_ = []; for (let i = 0; i < 24; i++) { const an = i * TAU / 24, q = i % 2 ? 10.2 : 12.2; q_.push([Math.cos(an) * q, Math.sin(an) * q]); } cel(cut(q_), bl, { sh: 5, hl: 3.4, line: 1.7 }); });
    },
    clownFront: (c, B, t, br, sw) => { at(6, B.shY - br - 9, 0, () => ha_ruff(48, 13, c.top.ruff, 1)); },
    // a soldier's jacket, a red belt over it
    peng: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, u = T.under, st = T.steel, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = 40, fl = sw(3, 1.4);
      const body = spl([[-12, y - 12], [a * 0.74, y - 8], [a - 4, y + 7], [a - 3, y + 52], [B.waN - 4, w], [B.hiN - 10, -4], [B.hiN - 17 + fl, hem, 1], [-6 + fl, hem + 8], [13 + fl, hem + 6, 1], [15 + fl, hem + 5, 1], [B.hiF + 15 + fl, hem - 5, 1], [B.hiF + 9, -4], [B.waF + 4, w], [b + 1, y + 50], [b + 4, y + 7], [b * 0.74, y - 7], [22, y - 10]]); TORSO = [body];
      cel(body, r, { sh: 14, dsh: 6, hl: 6, line: 2, in: () => {
        if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.78, r.l); F(a + 2, y + 50, a + 24, y + 62, 7, 8); F(B.waN - 4, w - 20, -4, w - 6, 7, 8); F(B.waF + 4, w - 18, 20, w - 6, -6, -7); F(B.waN - 4, w + 20, -8, w + 42, 7, 9); F(B.waF + 6, w + 18, 24, w + 40, -6, -8); F(B.hiN - 4, 0, B.hiN - 8 + fl, hem, 5, 7); }
        const op = cut([[-15, y - 20], [32, y - 20], [25, y + 16, -2], [11, y + 48, -2], [-6, y + 14, -3]]); g.fillStyle = u.b; g.fill(op); g.save(); g.clip(op); g.fillStyle = c.skin.s; g.fill(cut([[-15, y - 20], [32, y - 20], [22, y - 1], [9, y + 8, 3], [-6, y - 2, 3]])); g.fillStyle = u.s; g.fill(cut([[14, y + 4], [34, y - 10], [24, y + 24], [11, y + 48]])); g.restore();
        line(cut([[11, y + 46], [13, w, -1], [13 + fl, hem + 6, 1]], false), r.ink, 2, 0.95, 0.8); line(cut([[17, y + 46], [19, w, -1], [19 + fl, hem + 4, 1]], false), r.d, 1.4, 0.8, 0.6);
        for (const [x, ww] of [[-39, 26], [26, 18]]) { cel(cut([[x, y + 56], [x + ww, y + 54], [x + ww, y + 80, 1], [x, y + 82, 1]]), r, { sh: 4, line: 1.5 }); cel(cut([[x - 2, y + 52], [x + ww + 2, y + 50], [x + ww + 1, y + 60], [x + ww / 2, y + 66], [x - 1, y + 62]]), r, { sh: 4, hl: 2, line: 1.5 }); g.fillStyle = st.l; g.fill(circP(x + ww / 2, y + 60, 2.1)); }
        line(cut([[B.hiN - 16 + fl, hem - 7], [-6 + fl, hem + 1, -1], [12 + fl, hem - 1]], false), r.d, 1.5, 0.8, 0.6);
      } });
      g.fillStyle = c.skin.s; g.fill(cut([[-9, y - 17], [27, y - 17], [22, y - 5], [-5, y - 4]])); for (const yy of [y + 62, y + 88, w + 34, w + 62]) cel(circP(15, yy, 3.6), st, { sh: 1.4, hl: 1, line: 1.4 });
      // shoulder straps
      cel(cut([[a - 6, y + 9], [a + 1, y - 9, 4], [-22, y - 18, 0], [-19, y - 5, 0], [a + 12, y + 5, -2]]), T.cuff, { sh: 5, hl: 3, line: 1.7 }); cel(cut([[25, y - 17], [b * 0.84, y - 11], [b + 7, y + 7, 4], [b - 6, y + 6, 0], [26, y - 4, 0]]), T.cuff, { sh: 5, hl: 2, line: 1.7 }); if (S > 0.24) { g.fillStyle = st.l; g.fill(circP(-26, y - 11, 2.4)); g.fill(circP(31, y - 10, 2.2)); }
      const rd = T.red; cel(cut([[B.waN - 11, w - 8], [B.waF + 10, w - 10, -5], [B.waF + 11, w + 13, 0], [B.waN - 12, w + 16, 6]]), rd, { sh: 6, dsh: 3, hl: 3, line: 1.8 }); cel(cut([[-22, w + 10], [-10, w + 11], [-9 + sw(4, 1.5), w + 56, 1], [-15 + sw(4, 1.5), w + 62, 0], [-22 + sw(4, 1.5), w + 55, 0]]), rd, { sh: 4, hl: 2, line: 1.7 });
      cel(cut([[3, w - 13], [30, w - 14], [30, w + 17], [3, w + 18]]), st, { sh: 6, hl: 3, line: 1.8 }); line(cut([[9, w - 7], [24, w - 8], [24, w + 11], [9, w + 12]]), st.d, 1.8, 1, 0.8); line(seg(16.5, w - 5, 16.5, w + 9), st.d, 3, 1, 1);
    },
    pengFront: (c, B, t, br) => { const r = c.top.r, y = B.shY - br; cel(cut([[-32, y - 1], [-27, y - 31, 4], [-10, y - 25, 2], [2, y + 2, 3], [9, y + 40, 0], [-11, y + 28, 2], [-26, y + 13, 2]]), r, { sh: 8, dsh: 4, hl: 3, line: 1.8 }); cel(cut([[33, y - 2], [35, y - 28, -3], [24, y - 25, 0], [20, y + 2, -3], [13, y + 38, 0], [30, y + 24, -2], [36, y + 10, 0]]), { ...r, b: mixc(r.b, r.s, 0.4) }, { sh: 7, line: 1.7 }); if (S > 0.4) { line(cut([[-24, y - 26], [-11, y - 20, 2], [0, y + 4, 3], [5, y + 32, 0]], false), r.d, 1.5, 0.7, 0.6); } },
  });
  const ownE = (c, E) => { c.E_ = E; };
  Object.assign(CAST, {
    clown: {
      name: "КЛОУН", size: 1.08, B: { ...PB, lw: [39, 38, 27] }, skin: PSK, seed: 71, jaw: -0.6, noear: 1, nonose: 1, nomouth: 1, hair2: "clown", hair: { style: "none", r: RED }, eyes: { iris: "#2a2f5c", size: 1.0, white: "#d7e0f2" }, brows: { c: "rgba(0,0,0,0)" }, wear: [{ k: "peng_spark", ky: 0, kq: 0 }, { k: "clown_nose", ky: 5, kq: 4.2 }], glove: ramp("#e4ebf9", { sh: "#3b478e", sk: 0.34 }),
      face2: (c, E, t, o) => {
        ownE(c, E); const { Y, Q, jaw } = o, j = jaw * 0.62; skull(c, { Y, Q, jaw: j }, [[-34, -30], [8, -45], [33, -31], [39, -9], [36.6, 3], [39.6, 14], [37, 30], [27, 47], [12, 55], [-2, 52], [-22, 38], [-35, 19], [-38, 0]], () => {
          g.fillStyle = "rgba(52,48,128,.34)"; g.fill(cut([[-50, -60], [50, -60], [50, -22], [14, -28, 0], [-10, -26, 2], [-28, -14, 2], [-38, 14, 0], [-50, 14]]));
          at(Y * 3.9, Q * 3, 0, () => { for (const [x, y, k] of [[1.5, 8.6, 1], [27.6, 8, 0.74]]) { g.fillStyle = "#1a1640"; g.fill(spl([[x - 16.5 * k, y - 0.5], [x - 7 * k, y - 10.4], [x + 6 * k, y - 10.4], [x + 14.5 * k, y + 0.6], [x + 6 * k, y + 7.6], [x - 7 * k, y + 7.8]])); } for (const q of [[-14, -12, 11, -12, 0, -10], [20, -12, 36, -13, 0, -8]]) line(seg(...q), BLU.b, 3.6, 1, 1.1); });
          at(Y * 4, Q * 3 + j, 0, () => {
            const sm = cut([[-15, 21], [-9, 34, -3], [14, 47.5, -7], [31, 36, -5], [37, 21, -2], [28, 30.5, 2], [14, 36.5, 4], [-3, 30, 5]]); line(sm, RED.ink, 2.8, 1, 1); g.fillStyle = RED.b; g.fill(sm); line(cut([[-11, 26], [14, 42, -9], [34, 26, -6]], false), RED.d, 2.2, 1, 0.8); for (const [x, y] of [[-15, 21], [37, 21]]) { g.fillStyle = RED.b; g.fill(circP(x, y, 3)); }
            const te = spl([[-5, 17, 1], [-0.6, 25], [-5, 30.6], [-9.4, 25]]); g.fillStyle = "#2f6fd0"; g.fill(te); line(te, "#16245e", 1.4, 1, 0.8); g.fillStyle = "#cfe6ff"; g.fill(circP(-6.6, 25, 1.3));
          });
        }, MK);
      },
      top: { k: "clown", r: ramp("#b9c7e6", { sh: "#2f3a86", sk: 0.36, dk: 0.58 }), blue: ramp("#3d57a6", { sh: "#17154e" }), ruff: ramp("#e4ebf9", { sh: "#3b478e", sk: 0.34 }), cuff: ramp("#3d57a6", { sh: "#17154e" }), loose: 1.5,
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, pr = c.bottom.r, bl = T.blue, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, fl = sw(3, 2.2);
          const p = cut([[-10, y - 14], [a - 2, y, -7], [a - 8, y + 50, -4], [B.waN - 16, w - 4, 6], [B.waN - 12, w + 20], [B.waF + 12, w + 20], [B.waF + 16, w - 4], [b + 8, y + 50, 6], [b + 2, y, -4], [14, y - 14, -7]]); TORSO = [p]; cel(p, r, { sh: 14, dsh: 6, hl: 5, line: 2, in: () => { for (const z of [[a + 4, y + 46, -12, y + 74, 8, 9], [b - 4, y + 46, 14, y + 74, -8, -9], [B.waN - 10, w - 24, -8, w - 6, 8, 9], [B.waF + 10, w - 24, 10, w - 6, -8, -9]]) crease(...z, r.d, 0.75, r.h); } });
          const h = cut([[B.waN - 21 + fl, w + 1], [B.waF + 20 + fl, w - 1, -8], [B.hiF + 21, 4, 3], [B.hiF + 14, 34, 2], [0, 46, 4], [B.hiN - 14, 36, 4], [B.hiN - 21, 6, 2]]); cel(h, pr, { sh: 13, dsh: 6, hl: 4, line: 2, in: () => { for (let i = 0; i < 5; i++) { const k = 0.06 + i * 0.22; line(cut([[mixn(B.waN - 19, B.waF + 18, k) + fl, w - 6], [mixn(B.hiN - 18, B.hiF + 17, k), 0, (0.5 - k) * 5], [mixn(B.hiN - 8, B.hiF + 8, k), 50]], false), bl.b, 12, 1, 1.2); } line(seg(0, w + 30, 0, 44), pr.ink, 1.8, 0.9, 0.7); } });
          line(cut([[B.waN - 20 + fl, w + 4], [B.waF + 19 + fl, w + 2, -8]], false), bl.ink, 14, 1, 1.4); line(cut([[B.waN - 20 + fl, w + 4], [B.waF + 19 + fl, w + 2, -8]], false), bl.b, 10, 1, 1.2);
          for (const [x0, x1] of [[a * 0.6, B.waF - 4], [b * 0.6, B.waN + 4]]) { line(cut([[x0, y + 6], [x1 + fl, w + 8]], false), bl.ink, 13, 1, 1.3); line(cut([[x0, y + 6], [x1 + fl, w + 8]], false), bl.b, 9.6, 1, 1.1); cel(circP(x1 + fl, w + 9, 7), ramp("#d9e2f4"), { sh: 2.6, line: 1.7 }); }
          at(0, y - 10, 0, () => ha_ruff(46, 12, T.ruff, 1));
        } },
      bottom: { ...STR, loose: 1.3, tuck: 0, wide: 1.0 }, shoes: { k: "clown", r: RED, over: 1 }, temper: LIVE,
    },
    peng_hai: {
      name: "ПЭН ХАЙ", size: 1.08, B: PB, skin: PSK, seed: 71, jaw: -0.8, hair2: "peng_hai", hair: { style: "none", r: ramp("#1f1e3e") }, eyes: { iris: "#1b1e40", size: 1.1, tilt: 0.1 }, brows: { thick: 1.45, c: "#12122a", y: -6.6 }, nose: 1.5, wear: [{ k: "peng_spark", ky: 0, kq: 0 }],
      face2: (c, E, t, o) => { ownE(c, E); const sk = c.skin, Y = o.Y, Q = o.Q; skull(c, o, [[-31, -32], [8, -43], [31, -30], [36.8, -9], [33.4, 3], [37.4, 12], [34, 27], [25, 44], [15, 52.5], [4, 51], [-17, 36], [-30, 20], [-35, 0]], () => { at(Y * 3.6, Q * 2.6, 0, () => { crease(-22, 16, -2, 36, 5, 8, sk.s, 0.8); if (S > 0.4) { line(seg(33, 20, 32, 30, 1.6, 0), sk.s, 1.6, 0.9, 0.6); line(seg(12, 45 + o.jaw, 18, 45 + o.jaw, 0, 1.4), sk.s, 1.5, 0.8, 0.6); } }); }); ear(sk, { yaw: Y, pitch: Q }); },
      top: { k: "peng", r: ramp("#52688a", { sh: "#171a4c", sk: 0.42, dk: 0.64 }), under: ramp("#20264a"), steel: ramp("#b4c2da", { sh: "#23285e" }), red: RED, cuff: ramp("#3a4c6e", { sh: "#14164a" }), loose: 1.16,
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = 40, fl = sw(3, 1.4); const p = cut([[-10, y - 14], [a - 1, y + 1, -7], [a - 5, y + 46, -3], [B.waN - 8, w + 2, 5], [B.hiN - 18 + fl, hem, -4], [0 + fl, hem + 8, 4], [B.hiF + 16 + fl, hem - 2, 4], [B.waF + 8, w + 2, 4], [b + 5, y + 46, 5], [b + 1, y + 1, -3], [12, y - 14, -7]]); TORSO = [p];
          cel(p, r, { sh: 14, dsh: 6, hl: 5, line: 2, in: () => { for (const z of [[a + 6, y + 50, -12, y + 76, 8, 9], [b - 6, y + 50, 12, y + 76, -8, -9], [B.waN - 4, w - 20, -4, w - 6, 7, 8], [B.waF + 4, w - 20, 8, w - 6, -6, -7], [B.waN - 2, w + 18, -8, w + 44, 7, 9], [B.waF + 4, w + 18, 12, w + 44, -7, -9]]) crease(...z, r.d, 0.75, r.l); line(cut([[a, y + 28], [0, y + 38, -3], [b, y + 28, -3]], false), r.ink, 1.7, 0.9, 0.7); line(seg(0, w + 14, fl, hem + 8), r.ink, 1.8, 0.9, 0.7); } });
          cel(cut([[a - 5, y + 8], [a + 2, y - 8, 4], [-20, y - 16, 0], [-18, y - 4, 0]]), T.cuff, { sh: 5, hl: 3, line: 1.7 }); cel(cut([[20, y - 16], [b - 2, y - 8], [b + 6, y + 8, 4], [18, y - 4, 0]]), T.cuff, { sh: 5, hl: 2, line: 1.7 }); cel(cut([[B.waN - 11, w - 8], [B.waF + 11, w - 10, -5], [B.waF + 12, w + 13, 0], [B.waN - 12, w + 16, 6]]), T.red, { sh: 6, dsh: 3, hl: 3, line: 1.8 }); cel(cut([[-30, y - 4], [-26, y - 24, 3], [0, y - 17, -4], [26, y - 24, -4], [30, y - 4, 3], [0, y + 10, 6]]), r, { sh: 6, hl: 3, line: 1.8 });
        } },
      bottom: STR, shoes: { k: "boot", r: ramp("#1f2036") }, temper: LIVE,
    },
  });

  // ================= THE HOST: one man everywhere; under the ground he wears a half-mask
  const ASK = SKIN("#e8bda3", { s: mixc("#e8bda3", "#8a3f63", 0.33) });
  Object.assign(HAIR2, {
    anchor: {
      pal: { out: "#0f0a1c", line: "#171128", deep: "#241b3a", dark: "#30254a", base: "#40325f", mid: "#5c4b82", hi: "#8f7fbc", spec: "#d9d2f2" },
      cap: [[33, -22], [37.5, -36], [26, -50], [4, -57], [-19, -57], [-41, -47], [-51, -27], [-52, -4], [-47, 15], [-40, 17], [-36, 6], [-34, -8], [-27, -20], [-13, -28], [4, -30], [19, -28], [27, -24]],
      locks: {
        back: [{ p: [[-43, -4], [-52, 6], [-51, 15], [-49, 23]], w: 17, b: 0.5 }, { p: [[-36, 6], [-45, 16], [-43, 24], [-40, 32]], w: 15, b: 0.5 }],
        crown: [{ p: [[31, -30], [40, -41], [35, -53], [19, -59]], w: 14, b: 0.55, h: 0.9 }, { p: [[26, -38], [11, -54], [-15, -60], [-44, -51]], w: 22, b: 0.5, h: 1 }, { p: [[15, -40], [-5, -53], [-31, -54], [-54, -35]], w: 24, b: 0.5, h: 1 }, { p: [[3, -40], [-19, -47], [-41, -39], [-57, -16]], w: 24, b: 0.5, h: 1 }, { p: [[-11, -38], [-31, -36], [-47, -21], [-56, 2]], w: 23, b: 0.5, h: 1 }, { p: [[-26, -29], [-40, -18], [-50, -2], [-54, 18]], w: 20, b: 0.5, h: 0.9 }],
        side: [{ p: [[-32, -12], [-36, -2], [-35, 7], [-36, 14]], w: 8.5, b: 0.4, h: 0.5 }],
      },
      loose: { crown: 0.32, back: 0.6, side: 0.5 },
      behind(c, H_, N, q, hsw) { backMass(H_, N, hsw, { len: 29, w: 19, out: 0.98, sway: 0.25, side: 0, low: [[36, 12], [24, 26], [-3, 31], [-31, 26], [-42, 12]] }); },
    },
  });
  // the smile of the television: it stays on the face unless he is told to be afraid or angry; now and then a tooth flashes
  WEAR.anchor_smile = (c, w, t, sw, o) => {
    const E = c.E_ || {}, m = E.m || {}, k = smooth(((m.c ?? 0) + 2.4) / 2), Mx = { ...m, w: mixn(m.w ?? 13, 23, k), c: mixn(m.c ?? 0, Math.max(6, m.c ?? 0), k), o: mixn(m.o || 0, Math.max(0.36, m.o || 0), k), teeth: k > 0.4 ? 1 : m.teeth, skew: (m.skew || 0) * 0.6 };
    if (o.talk) { const T_ = o.talk; mouth(c, { ...E, m: { ...Mx, w: 24, grit: 0 } }, { o: Math.max(T_.o, 0.30 * k), w: Math.max(T_.w, 0.7) }); } else mouth(c, { ...E, m: Mx }, null);
    if (S > 0.3 && k > 0.6) { line(seg(-1, 27, -4, 38, -2.4, 0), c.skin.s, 1.8, 0.9, 0.7); line(seg(33, 26, 34.6, 36, 1.8, 0), c.skin.s, 1.6, 0.9, 0.6); const u = ((t + 2.2) % 4.3) / 0.55; if (u < 1) at(23, 35, u * 0.9, () => { const r = 13 * Math.sin(Math.PI * u); g.save(); g.fillStyle = "#ffffff"; g.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.16 : r, a = i * TAU / 8; g.lineTo(Math.cos(a) * q, Math.sin(a) * q); } g.fill(); g.restore(); }); }
  };
  // a microphone with a huge ball of fur: it looks at his mouth while it is near, else up and forward. hold: "mic_anchor", poses: mic, mic_say, mic_out
  const fur = (R, r, t) => {
    const n = 30, P_ = (k, amp, ph) => { const q = []; for (let i = 0; i < n * 2; i++) { const a = i * TAU / (n * 2) + ph, e = i % 2 ? 0.86 : 1 + amp * (0.5 + 0.7 * hash(i * 3.7 + ph * 10)), w_ = i % 2 ? 0 : Math.sin(t * 3.1 + i * 1.3) * 0.03; q.push([Math.cos(a + w_) * R * k * e, Math.sin(a + w_) * R * k * e]); } return cut(q); };
    const p = P_(1, 0.14, 0); line(p, r.ink, 3, 1, 1.2); g.fillStyle = r.s; g.fill(p); g.save(); g.clip(p); g.fillStyle = r.b; g.fill(moved(P_(0.88, 0.2, 0.3), LX * FLIP * R * 0.16, LY * R * 0.16)); g.fillStyle = r.l; g.fill(moved(P_(0.52, 0.32, 0.8), LX * FLIP * R * 0.34, LY * R * 0.34)); g.fillStyle = r.h; g.fill(moved(P_(0.2, 0.5, 0.1), LX * FLIP * R * 0.46, LY * R * 0.46)); g.restore();
    if (S > 0.3) for (let i = 0; i < 16; i++) { const a = hash(i * 5.3) * TAU, d = R * (0.3 + 0.55 * hash(i * 2.9)), x = Math.cos(a) * d, y = Math.sin(a) * d; line(seg(x, y, x + Math.cos(a) * R * 0.17, y + Math.sin(a) * R * 0.17 + 2, 1, 1), i % 3 ? r.d : r.h, 1.5, 0.75, 0.6); }
  };
  HOLD.mic_anchor = (w, an, t, o) => {
    const J = o.fr.J.head, mx = J.hx + 24, my = J.hy + 40, dx = mx - w[0], dy = my - w[1], d = Math.hypot(dx, dy), k = 1 - smooth((d - 120) / 60), v = v2n([mixn(0.34, dx / (d || 1), k), mixn(-0.94, dy / (d || 1), k)]), st = ramp("#39426b"), R = 36;
    at(w[0], w[1], Math.atan2(v[1], v[0]) + Math.PI / 2, () => { cel(cut([[-6.5, 34], [6.5, 34], [8, -26], [-8, -26]]), st, { sh: 4, hl: 2, line: 1.8 }); cel(cut([[-13, -14], [13, -14], [13, -33], [-13, -33]]), ramp("#e4ebf9", { sh: "#3b478e" }), { sh: 5, line: 1.7 }); g.fillStyle = "#2f6fd0"; g.fill(circP(0, -23.5, 5.6)); at(0, -33 - R * 0.86, 0, () => fur(R, ramp("#a3b2d6", { sh: "#28245f", sk: 0.42, dk: 0.64 }), t)); });
  };
  Object.assign(ARMS, { micN: { a: "head", p: [12, 162, 74], e: [-1, 0.75, 0.1], t: "grip", d: [0.80, -0.34, 0.44], m: [0.36, 0.2, -0.9] }, micF: { a: "head", p: [44, 160, 56], e: [1, 0.75, 0], t: "grip", d: [-0.80, -0.34, 0.44], m: [-0.36, 0.2, -0.9], z: "front" }, micOutN: A_([168, 56, 66], [-0.2, 1, 0], "grip", [0.92, -0.16, 0.36], [0.1, 0.5, -0.86]) });
  Object.assign(P2, { mic: pz("micN", "hangF", { ...LGS.stand, cr: 0.01 }), mic_say: pz("micN", "openF", { ...LGS.wide, cr: 0.0, tc: -0.08 }), mic_up: pz("micN", "upF2", { ...LGS.wide, cr: -0.05, hr: -0.06, hp: -0.15 }), mic_out: pz("micOutN", "hangF", { ...LGS.wide, cr: 0.07, tc: 0.12 }) });
  Object.assign(TOP, {
    // a strict suit: lapels, a white shirt, a tie, the corner of a handkerchief on his left side
    anchor: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, u = T.under, ti = T.tie, fr = { ...r, b: mixc(r.b, r.s, 0.42), l: r.b }, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = 54, fl = sw(3, 1), si = ramp("#aebcd8");
      cel(cut([[-22, y - 13], [38, y - 13], [32, y + 40], [22, w + 6], [4, w + 6], [-12, y + 40]]), u, { sh: 8, line: 1.4, in: () => { if (S > 0.3) { crease(-6, y + 40, 6, y + 64, 4, 5, u.s, 0.9); crease(26, y + 36, 18, y + 62, -4, -5, u.s, 0.9); } } });
      cel(cut([[7, y + 12], [15, y + 12], [21, w - 16], [12, w - 2], [3, w - 16]]), ti, { sh: 5, hl: 2, line: 1.6, in: () => { if (S > 0.3) for (let i = 0; i < 4; i++) line(seg(0, y + 34 + i * 22, 22, y + 22 + i * 22), ti.h, 2.6, 0.75, 0.7); } }); cel(cut([[3, y - 1], [18, y - 1], [16, y + 13, 1], [6, y + 13, 0]]), ti, { sh: 4, hl: 2, line: 1.6 });
      const fp = cut([[24, y - 11], [b + 1, y, -6], [b + 5, y + 42, -3], [B.waF + 6, w, 5], [B.hiF + 12 + fl, hem - 6, -3], [B.hiF - 2 + fl, hem + 6, -3], [24 + fl, hem - 2, -7], [12, w + 6, 3], [25, y + 52, -2]]); TORSO = [fp]; cel(fp, fr, { sh: 12, dsh: 5, line: 1.9, in: () => { if (S > 0.2) { crease(b - 2, y + 56, 30, y + 74, -7, -8, r.d, 0.75, r.l); crease(B.waF + 4, w - 12, 20, w + 2, -6, -7, r.d, 0.75, r.l); crease(B.hiF + 6, 6, B.hiF + 4, hem, -4, -6, r.d, 0.7); } } });
      const np = cut([[-13, y - 13], [a - 2, y, -7], [a - 6, y + 44, -3], [B.waN - 7, w, 6], [B.hiN - 16 + fl, hem - 2, -4], [-20 + fl, hem + 10, 4], [4 + fl, hem + 2, 7], [15, w + 8, -3], [3, y + 54, 2]]); TORSO.push(np); cel(np, r, { sh: 13, dsh: 6, hl: 5, line: 2, in: () => { if (S > 0.2) { crease(a, y + 50, -22, y + 72, 8, 9, r.d, 0.75, r.l); crease(B.waN - 4, w - 14, -4, w + 2, 7, 8, r.d, 0.75, r.l); crease(-4, w + 14, -26, w + 26, -4, -6, r.d, 0.7, r.l); crease(B.hiN - 6, 4, B.hiN - 8 + fl, hem, 5, 7, r.d, 0.7); } } });
      for (const [L, k] of [[[[-15, y - 13], [-34, y + 17, 2], [-22, y + 23, 0], [-29, y + 33, 0], [13, w + 1, 5], [3, y + 42, 0], [-6, y + 6, 0]], 1], [[[31, y - 12], [42, y + 15, -2], [32, y + 22, 0], [37, y + 31, 0], [14, w + 1, -5], [23, y + 42, 0], [28, y + 6, 0]], 0]]) cel(cut(L), k ? { ...r, b: mixc(r.b, "#6f86c8", 0.22) } : r, { sh: 5, dsh: 2, hl: 2.6, line: 1.8 });
      for (const [x, yy] of [[13, w + 9], [12, w + 34]]) cel(circP(x, yy, 3.8), si, { sh: 1.6, hl: 1, line: 1.4 }); cel(cut([[-39, w + 38], [-13, w + 36], [-12, w + 45], [-39, w + 48]]), r, { sh: 3, hl: 2, line: 1.5 }); cel(cut([[25, w + 36], [B.hiF + 7, w + 34], [B.hiF + 7, w + 43], [25, w + 45]]), fr, { sh: 3, line: 1.4 });
      const px_ = FLIP > 0 ? 38 : -34; at(px_, y + 50, 0, () => { cel(cut([[-10, 0], [-7, -11], [-1, -5], [5, -13], [9, 0]]), u, { sh: 3, line: 1.4 }); line(seg(-11, 1, 11, -1), r.ink, 2.6, 1, 0.9); });
    },
    anchorFront: (c, B, t, br) => { const u = c.top.under, y = B.shY - br; cel(cut([[-19, y + 1], [-16, y - 20, 3], [6, y - 9, 3], [4, y + 5, 0], [-7, y + 14, 0]]), u, { sh: 5, dsh: 2, hl: 2, line: 1.7 }); cel(cut([[32, y - 1], [30, y - 18, -3], [14, y - 9, -2], [15, y + 4, 0], [25, y + 12, 0]]), { ...u, b: mixc(u.b, u.s, 0.3) }, { sh: 4, line: 1.6 }); },
  });
  const suitBack = (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = 52, fl = sw(3, 1), p = cut([[-10, y - 15], [a - 1, y, -7], [a - 6, y + 45, -3], [B.waN - 9, w, 6], [B.hiN - 17 + fl, hem, -4], [0 + fl, hem + 8, 4], [B.hiF + 16 + fl, hem - 2, 4], [B.waF + 9, w, 4], [b + 6, y + 45, 6], [b + 1, y, -3], [12, y - 15, -7]]); TORSO = [p];
    cel(p, r, { sh: 14, dsh: 6, hl: 5, line: 2, in: () => { for (const z of [[a + 6, y + 46, -12, y + 72, 8, 9], [b - 6, y + 46, 12, y + 72, -8, -9], [B.waN - 4, w - 14, -8, w + 2, 6, 8], [B.waF + 4, w - 14, 10, w + 2, -6, -8]]) crease(...z, r.d, 0.75, r.l); line(seg(0, y - 6, 0, w + 20), r.d, 1.7, 0.85, 0.7); line(seg(0, w + 40, 2 + fl, hem + 8), r.ink, 2.2, 1, 0.8); } });
    cel(cut([[-27, y - 7], [-23, y - 26, 3], [0, y - 21, -4], [23, y - 26, -4], [27, y - 7, 3], [0, y + 2, 4]]), T.under, { sh: 5, line: 1.6 }); cel(cut([[-31, y - 3], [-26, y - 17, 3], [0, y - 11, -4], [26, y - 17, -4], [31, y - 3, 3], [0, y + 11, 6]]), r, { sh: 6, hl: 3, line: 1.8 });
  };
  const hostFace = (mask) => (c, E, t, o) => {
    ownE(c, E); const sk = c.skin, { Y, Q, jaw } = o; skull(c, o, [[-31, -32], [8, -43], [31, -30], [36.5, -9], [33.8, 3], [37.4, 13], [35.6, 28], [30, 44], [21, 54.5], [9, 55.5], [-3, 51], [-21, 37.5], [-31.5, 22], [-35, 0]], () => { at(Y * 3.6, Q * 2.6, 0, () => { crease(-23, 14, -5, 36, 5, 7, sk.s, 0.75); line(seg(15.5, 48 + jaw, 15.8, 54 + jaw), sk.d, 2, 0.85, 0.7); if (S > 0.4) { line(seg(-14, 6, -21, 3, 0, -1), sk.s, 1.4, 0.8, 0.6); line(seg(-14, 9, -21, 10, 0, 1), sk.s, 1.4, 0.8, 0.6); line(seg(-8, -22, 20, -23, 0, -2), sk.s, 1.5, 0.6, 0.6); } }); }); ear(sk, { yaw: Y, pitch: Q });
    if (mask) at(Y * 3.9, Q * 3.1, 0, () => { const m = ramp("#23284f", { sh: "#0c0a30" }), p = cut([[-37, -5], [-24, -13, 2], [2, -13, 3], [14, -4, 2], [20, -10, 2], [39, -11, 2], [40, 3, 1], [35, 17, 3], [24, 18, 3], [17, 9, -2], [10, 21, 3], [-10, 23, 4], [-27, 15, 3], [-38, 4, 1]]); g.fillStyle = "rgba(44,16,60,.35)"; g.fill(moved(p, 1, 3)); cel(p, m, { sh: 4, dsh: 2, hl: 2, line: 2 }); line(p, "#c3d0ea", 1.8, 0.95, 0.8); if (S > 0.3) for (const [x, y] of [[-30, 1], [-25, 7], [-18, 14], [33, 11], [35, 3]]) { g.fillStyle = "#dfe8f8"; g.fill(circP(x, y, 1.6)); } });
  };
  const HOST = {
    name: "ВЕДУЩИЙ", size: 1.02, pose0: "mic", hold0: "mic_anchor", B: { ...BUILD.lean, shN: -63, shF: 52, shY: -206, waN: -37, waF: 34, waY: -80, hiN: -39, hiF: 36, neckW: 15, head: [9, -278], aw: [23, 19, 14.5], lw: [32, 24, 17] }, skin: ASK, seed: 74, jaw: -0.5, nomouth: 1, hair2: "anchor", hair: { style: "none", r: ramp("#40325f") }, eyes: { iris: "#4f9be0", size: 1.0, tilt: 0.06 }, brows: { thick: 1.1, c: "#2c2140", y: -8 }, nose: 1.9, wear: [{ k: "anchor_smile", ky: 4.3, kq: 3.2 }],
    face2: hostFace(0), top: { k: "anchor", r: ramp("#2c3a72", { sh: "#0d0c36", sk: 0.42, dk: 0.62 }), under: ramp("#e9effb", { sh: "#3b478e", sk: 0.3 }), tie: ramp("#6fa8e8", { sh: "#1f2a78" }), cuff: ramp("#e9effb", { sh: "#3b478e", sk: 0.3 }), loose: 1.05, back2: suitBack },
    bottom: { r: ramp("#28346a", { sh: "#0d0c36" }) }, shoes: { k: "shoe", r: ramp("#1b1d38"), sole: ramp("#0c0e20"), sock: ramp("#1f2750") }, temper: { cr: [4.2, 0.55, 0.1], tp: [4.8, 0.58, 0], hr: [3.8, 0.5, 0.1], hp: [4.0, 0.55, 0], yh: [6, 0.66, 0] },
  };
  Object.assign(CAST, { anchor: HOST, anchor_mask: { ...HOST, name: "ВЕДУЩИЙ РИНГА", face2: hostFace(1) } });

  // ================= THE OLD MASTER of the junkyard: only in memories, and not at all like the dead man
  const OSK = SKIN("#cf9f8b", { s: mixc("#cf9f8b", "#6a2f5c", 0.38), d: mixc("#cf9f8b", "#451c4c", 0.56) });
  const burn = (x, y, r, rot, sk) => at(x, y, rot, () => { const p = spl([[-r * 1.5, -r * 0.1], [-r * 0.9, -r * 0.62], [-r * 0.1, -r * 0.42], [r * 0.7, -r * 0.7], [r * 1.5, -r * 0.2], [r * 1.1, r * 0.4], [r * 0.3, r * 0.36], [-r * 0.4, r * 0.72], [-r * 1.2, r * 0.42]]); g.save(); g.globalAlpha *= 0.8; g.fillStyle = mixc(sk.b, "#9c3f62", 0.42); g.fill(p); g.restore(); if (S > 0.4) { line(seg(-r * 0.9, -r * 0.14, r * 0.2, r * 0.02, 0, -r * 0.2), mixc(sk.b, "#f0b4be", 0.6), Math.max(1.2, r * 0.16), 0.75, 0.7); line(seg(r * 0.5, -r * 0.3, r * 1.0, -r * 0.1, 0, -r * 0.1), mixc(sk.s, "#7c2850", 0.5), Math.max(1.1, r * 0.13), 0.7, 0.6); } });
  Object.assign(HAIR2, {
    old_man: {
      pal: { out: "#1b2036", line: "#2c3450", deep: "#47506e", dark: "#646e8e", base: "#838dab", mid: "#a3adc6", hi: "#cbd4e6", spec: "#eef3fb" }, pal2: { out: "#262c46", line: "#3a4361", deep: "#59638a", dark: "#7c86a4", base: "#a2abc4", mid: "#c2cadc", hi: "#e2e8f4", spec: "#ffffff" },
      cap: [[32, -28], [34, -38], [23, -48], [3, -55], [-19, -55], [-38, -46], [-49, -29], [-52, -6], [-48, 12], [-42, 18], [-38, 8], [-37, -6], [-32, -18], [-20, -28], [-4, -33], [12, -33], [24, -29]],
      locks: {
        crown: [{ p: [[-41, 8], [-46, 12], [-48, 16], [-50, 21]], w: 15, b: 0.25, h: 0.2 }, { p: [[-44, -3], [-49, 0], [-53, 4], [-56, 9]], w: 18, b: 0.25, h: 0.3 }, { p: [[-43, -15], [-49, -15], [-54, -13], [-59, -9]], w: 19, b: 0.25, h: 0.6 }, { p: [[-39, -27], [-46, -30], [-52, -31], [-58, -29]], w: 21, b: 0.25, h: 0.8 }, { p: [[-31, -37], [-37, -42], [-43, -46], [-50, -47]], w: 22, b: 0.25, h: 1 },
          { p: [[-19, -43], [-24, -50], [-29, -55], [-36, -59]], w: 22, b: 0.25, h: 1 }, { p: [[-5, -45], [-8, -52], [-12, -58], [-18, -63]], w: 22, b: 0.25, h: 1 }, { p: [[9, -43], [8, -51], [5, -58], [0, -63]], w: 22, b: 0.25, h: 1 }, { p: [[21, -38], [23, -46], [21, -53], [17, -59]], w: 21, b: 0.25, h: 0.9 }, { p: [[28, -33], [33, -40], [33, -46], [30, -53]], w: 17, b: 0.25, h: 0.8 }],
        beard: [], mous: [{ p: [[25, 33], [31, 33.6], [36, 38], [38, 48]], w: 11, b: -0.5, h: 0.5 }, { p: [[24, 33.6], [13, 36.4], [4, 42], [-1, 53]], w: 12, b: 0.4, h: 0.2 }, { p: [[26, 32.4], [12, 32.6], [0, 37], [-9, 49]], w: 15, b: 0.5, h: 1 }],
      },
      loose: { crown: 0.45, mous: 0.6 },
      front(H_, N, f, strap) {
        const st = stubble(OSK, "#838dab", 0.62);
        cel(spl([[30, -31], [12, -40], [-8, -39], [-21, -30], [-26, -16], [-26, -2], [-27, 13], [-33, 8], [-37, -4], [-43, -3], [-45, 8], [-41, 22], [-37, 29], [-46, 23], [-50, 4], [-50, -18], [-41, -38], [-22, -51], [2, -53], [22, -46], [33, -35]]), st, { sh: 6, hl: 4, line: 1.4 }); ear(OSK, f, 1.26);
        if (S > 0.4) for (const q of [[-31, -14, -40, -18], [-29, -20, -38, -26], [-28, -8, -33, -10], [-28, 0, -30, 7]]) line(seg(...q), st.d, 1.3, 0.6, 0.6);
        hair2front(plain(H_), N, f, strap);
      },
      behind(c, H_, N, q, hsw, strap) {
        const st = stubble(OSK, "#838dab", 0.62), P_ = H_.pal, s = hsw(1) * 0.35; cel(spl([[-41, -6], [-48, -8], [-51, 3], [-46, 17], [-39, 15]]), OSK, { sh: 4, line: 1.4 }); cel(spl([[35, -4], [43, -7], [47, 4], [41, 18], [33, 15]]), OSK, { sh: 4, line: 1.4 });
        cel(spl([[-43, -6], [-38, -34], [-16, -51], [10, -51], [32, -36], [38, -10], [36, 16], [29, 36], [-3, 42], [-34, 37], [-41, 16]]), st, { sh: 7, hl: 4, line: 1.6 });
        const T_ = [-26, -9, 8, 24].map((x) => stat([[x * 0.8, -40], [x, -50 + Math.abs(x) * 0.2], [x * 1.08, -54 + Math.abs(x) * 0.24], [x * 1.14 - 2, -60 + Math.abs(x) * 0.3]], 22, x < 0 ? -0.25 : 0.25, 0.8, s)); for (const [l, n] of T_) lockOutline(l, n, P_);
        const lo = [[41, 6], [37, 17, -2], [33, 16, 0], [28, 24, -2], [23, 21, 0], [15, 28.5, -2], [10, 24, 0], [1, 30.5, -2], [-5, 25, 0], [-13, 30, -2], [-17, 23.5, 0], [-27, 27, -2], [-31, 20, 0], [-40, 20, -2], [-46, 4, -2]], m = cut([[-46, -10], [-41, -36, 3], [-20, -51, 5], [11, -51, 4], [34, -36, 5], [41, -10, 3], ...lo]); line(m, P_.out, 1.8, 1, 1.2);
        cel(m, { ink: P_.out, d: P_.deep, s: P_.dark, b: P_.base, l: P_.mid, h: P_.hi }, { sh: 11, dsh: 5, hl: 5, line: 0, in: () => { if (S > 0.24) for (const [x, y] of [[-24, -34], [-6, -38], [12, -36], [27, -26], [-34, -14], [-16, -18], [3, -20], [20, -14], [-26, 2], [-8, 0], [10, 0], [30, 2]]) { line(seg(x, y, x + (x + 3) * 0.12, y + 13, (x + 3) * 0.05, 0), P_.deep, 2, 0.8, 0.8); line(seg(x + 3.4, y - 2, x + 3.4 + (x + 3) * 0.12, y + 9, (x + 3) * 0.05, 0), P_.hi, 1.5, 0.75, 0.7); } } }); for (const [l, n] of T_) lockBody(l, n, P_, 0);
        strap?.();
      },
    },
  });
  WEAR.old_nose = (c, w, t, sw, o) => nose(c.skin, o.Y, o.Q, [[24.4, 4], [28.5, 10], [29, 14], [37.8, 20], [37.4, 28], [29.8, 31.4], [23.4, 29.4]], [[17.4, 20], [14.2, 25.6], [17.6, 30.6], [23, 30]], [[23, 7], [28, 14], [37.4, 21], [35.6, 29], [24, 31.4], [15.4, 29.8], [16.4, 22], [23, 18]], [27, 21.4, 3.4, 2.5]);
  Object.assign(TOP, {
    // a work shirt with the sleeves up and the leather apron of a smith to the knees
    old_man: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, L = T.leather, dk = { ...L, b: mixc(L.b, L.s, 0.45), l: L.b }, si = ramp("#a4b2cf", { sh: "#23285e" }), sk = c.skin, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.0 * k);
      const body = spl([[-24, y - 16], [a * 0.68, y - 13], [a + 3, y + 7], [a + 2, y + 54], [B.waN - 7, w], [B.hiN - 9, 2], [B.hiN - 9, 26, 1], [B.hiF + 9, 24, 1], [B.hiF + 9, 2], [B.waF + 7, w], [b - 1, y + 52], [b + 1, y + 6], [b * 0.68, y - 12], [34, y - 15]]); TORSO = [body];
      cel(body, r, { sh: 17, dsh: 8, hl: 7, line: 2.1, in: () => { if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.78, r.l); F(a + 4, y + 48, a + 34, y + 74, 9, 10); F(a + 2, y + 78, a + 30, y + 98, 8, 9); F(B.waN - 4, w - 20, B.waN + 26, w - 6, 7, 8); F(B.waN - 4, w + 8, B.waN + 22, w + 22, 6, 8); F(b - 4, y + 54, b - 22, y + 74, -6, -8); F(B.waF + 4, w - 18, B.waF - 10, w - 6, -5, -7); }
        g.fillStyle = sk.b; g.fill(cut([[-22, y - 26], [36, y - 26], [30, y + 4, -2], [12, y + 34, -2], [-8, y + 6, -3]])); g.fillStyle = sk.s; g.fill(cut([[-22, y - 26], [36, y - 26], [34, y - 6], [14, y + 4, 5], [-16, y - 4, 5]])); if (S > 0.4) { crease(-6, y + 2, 8, y + 22, -3, -4, sk.d, 0.7); crease(26, y + 2, 16, y + 22, 3, 4, sk.d, 0.7); } } });
      // the leather: the skirt goes with the legs, the bib lies on the chest
      const sk_ = cut([[B.waN + 7, w + 2], [B.hiN - 1, 0, 3], [B.hiN - 8 + e(1), H, 4], [4 + e(2), H + 11, -5], [B.hiF + 12 + e(3), H - 3, -4], [B.hiF + 11, 0, 3], [B.waF + 6, w + 2, 3]]); cel(sk_, L, { sh: 15, dsh: 7, hl: 6, line: 2.1, in: () => { if (S > 0.2) { crease(B.hiN + 14, 20, B.hiN + 6 + e(1), H + 4, 6, 10, L.d, 0.75, L.l); crease(12, 34, 8 + e(2), H + 10, -4, 9, L.d, 0.7, L.l); crease(B.hiF - 6, 14, B.hiF + 2 + e(3), H, -6, -10, L.d, 0.75); } line(cut([[B.hiN - 4 + e(1), H - 8], [4 + e(2), H + 2, -5], [B.hiF + 8 + e(3), H - 11, -4]], false), L.l, 1.5, 0.75, 0.6); for (const [x, yy, k] of [[-20, 74, 7], [22, 96, 5], [30, 30, 4]]) { g.fillStyle = rgba("#150a24", 0.5); g.fill(spl([[x - k, yy], [x - k * 0.2, yy - k * 0.7], [x + k, yy - k * 0.1], [x + k * 0.3, yy + k * 0.8]])); } } });
      const bib = cut([[-34, y + 40], [6, y + 46, -4], [44, y + 38, -4], [B.waF - 6, w - 30, 6], [B.waF + 5, w + 9, -2], [B.waN + 6, w + 11, 6], [B.waN + 14, w - 28, -2]]);
      for (const [x0, y0, x1, y1, k] of [[-30, y + 46, -27, y - 14, -2], [40, y + 44, 33, y - 13, 2]]) { line(seg(x0, y0, x1, y1, k, 0), L.ink, 13, 1, 1.3); line(seg(x0, y0, x1, y1, k, 0), k < 0 ? L.b : dk.b, 9.6, 1, 1.1); if (S > 0.3) line(seg(x0 - 2.6, y0, x1 - 2.6, y1, k, 0), L.l, 1.4, 0.7, 0.6); }
      cel(bib, L, { sh: 13, dsh: 6, hl: 6, line: 2.1, in: () => { line(cut([[-32, y + 47], [6, y + 53, -4], [43, y + 45, -4]], false), L.l, 1.5, 0.75, 0.6); if (S > 0.2) { crease(-30, y + 66, -6, y + 86, 7, 8, L.d, 0.75, L.l); crease(B.waF - 6, w - 24, 18, w - 12, -6, -7, L.d, 0.75, L.l); } for (const [x, yy, k] of [[28, y + 70, 6], [2, y + 92, 4]]) { g.fillStyle = rgba("#150a24", 0.5); g.fill(spl([[x - k, yy], [x - k * 0.2, yy - k * 0.7], [x + k, yy - k * 0.1], [x + k * 0.3, yy + k * 0.8]])); } } });
      for (const [x, yy] of [[-30, y + 48], [40, y + 46]]) cel(circP(x, yy, 6), si, { sh: 2.4, hl: 2, line: 1.6 });
      // the pocket with tongs and a small hammer, the strings round the waist
      const tl = (x, yy, rot, fn) => at(x, yy, rot, fn); tl(-12, w + 24, -0.16, () => { cel(cut([[-3.2, 0], [3.2, 0], [3.2, -28], [-3.2, -28]]), ramp("#7a5a78"), { sh: 2, line: 1.4 }); cel(cut([[-13, -27], [12, -27], [15, -33, 1], [12, -40], [-13, -40]]), si, { sh: 4, hl: 2, line: 1.6 }); }); tl(14, w + 24, 0.12, () => { cel(cut([[-6, 0], [-2, 0], [-2, -22], [-8, -36, 4], [-11, -34], [-8, -22, -2]]), si, { sh: 2, line: 1.4 }); cel(cut([[2, 0], [6, 0], [8, -22, -2], [11, -34], [8, -36], [2, -22, 4]]), si, { sh: 2, line: 1.4 }); });
      cel(cut([[-32, w + 20], [28, w + 17, -3], [30, w + 58, 2], [22, w + 66, 2], [-24, w + 69, 4], [-33, w + 61, 2]]), L, { sh: 8, dsh: 4, hl: 3, line: 1.9, in: () => { line(cut([[-32, w + 26], [29, w + 23, -3]], false), L.d, 1.6, 0.9, 0.7); line(seg(0, w + 24, 0, w + 68), L.d, 1.6, 0.8, 0.6); } }); for (const [x, yy] of [[-28, w + 24], [25, w + 21]]) cel(circP(x, yy, 3.4), si, { sh: 1.4, hl: 1, line: 1.3 });
      line(cut([[B.waN + 4, w + 7], [B.waF + 5, w + 4, -6]], false), L.ink, 10, 1, 1.2); line(cut([[B.waN + 4, w + 7], [B.waF + 5, w + 4, -6]], false), dk.b, 6.8, 1, 1); line(cut([[B.waN - 8, w + 1], [B.waN + 6, w + 7, 1]], false), L.ink, 8, 1, 1.1); line(cut([[B.waN - 8, w + 1], [B.waN + 6, w + 7, 1]], false), dk.b, 5, 1, 0.9);
    },
    old_manFront: (c, B, t, br) => { const r = c.top.r, y = B.shY - br; cel(cut([[-30, y + 5], [-26, y - 15, 3], [-4, y - 3, 3], [-1, y + 12, 0], [-13, y + 19, 2]]), r, { sh: 5, dsh: 2, hl: 2, line: 1.8 }); cel(cut([[43, y + 4], [40, y - 13, -3], [25, y - 3, -2], [22, y + 11, 0], [32, y + 18, -2]]), { ...r, b: mixc(r.b, r.s, 0.35) }, { sh: 5, line: 1.7 }); },
  });
  Object.assign(CAST, {
    old_man: {
      name: "СТАРЫЙ МАСТЕР", size: 0.97, B: { ...BUILD.stocky, shN: -88, shF: 72, shY: -204, waN: -60, waF: 57, waY: -78, hiN: -52, hiF: 49, neckW: 27, head: [17, -268], th: 152, sn: 146, up: 118, fo: 108, aw: [38, 31, 23], lw: [41, 31, 23], hs: 1.2 }, skin: OSK, seed: 77, muscle: 0.6, handk: 1.2, nonose: 1, hair2: "old_man", hair: { style: "none", r: ramp("#838dab") },
      eyes: { iris: "#8a5f6c", shape: "narrow", size: 1.08, tilt: -0.1 }, brows: { thick: 2.3, c: "#59638a", y: -3.6 }, marks: [{ k: "soot", x: -13, y: 21, a: 0.3 }], wear: [{ k: "goggles", r: ramp("#5b6484"), lens: "#e23350", up: 1 }, { k: "old_nose", ky: 0, kq: 0 }],
      face2: (c, E, t, o) => {
        const sk = c.skin, Y = o.Y, Q = o.Q, j = o.jaw;
        skull(c, o, [[-31, -32], [8, -43], [31, -30], [36.5, -9], [34.4, 2], [39, 12], [38.6, 26], [36, 40], [29, 51], [18, 56], [2, 56], [-10, 51], [-26, 40], [-34, 28], [-37, 13], [-35, 0]], () => {
          at(Y * 3.6, Q * 2.6, 0, () => { crease(-29, 16, -14, 44 + j, 5, 7, sk.s, 0.9); g.fillStyle = rgba("#c9566e", 0.22); g.beginPath(); g.ellipse(-9, 24, 11, 7, 0, 0, TAU); g.fill(); if (S < 0.3) return;
            for (const q of [[-13, 5, -23, 0, 0, -1], [-13, 9, -25, 8, 0, 0], [-12, 13, -23, 17, 0, 1], [36, 6, 38, 3, 0, 0], [36, 11, 38.6, 13, 0, 0]]) line(seg(...q), sk.s, 1.7, 0.95, 0.6); line(seg(-8, 16.4, 9, 17, 0, 3.4), sk.s, 1.8, 0.9, 0.6); line(seg(21, 16.6, 33, 16, 0, 2.8), sk.s, 1.6, 0.9, 0.6); line(seg(17, 23, 4, 34, -4, -1), sk.d, 1.9, 0.85, 0.7); line(seg(-12, -17, 26, -19, 0, -2), sk.s, 1.7, 0.8, 0.6); line(seg(-2, 53 + j, 18, 53 + j, 0, 2), sk.s, 1.6, 0.8, 0.6); });
        });
      },
      top: { k: "old_man", hem: 118, r: ramp("#8a98ba", { sh: "#1f2158", sk: 0.4, dk: 0.62 }), leather: ramp("#6d4a5c", { sh: "#1a0c34", sk: 0.44, dk: 0.64 }), sleeves: "short",
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, L = T.leather, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.0 * k);
          for (const [x0, x1, x2, k] of [[B.hiN - 8, B.hiN + 8, B.hiN - 14, 1], [B.hiF + 9, B.hiF - 8, B.hiF + 16, 3]]) cel(cut([[x0, w + 4], [x2 + e(k), H, 2], [x2 + (k < 2 ? 20 : -18) + e(k), H + 6, -2], [x1, w + 4, 1]]), L, { sh: 7, line: 1.9 });
          const p = cut([[-20, y - 18], [a + 3, y - 2, -7], [a - 1, y + 48, -4], [B.waN - 9, w, 5], [B.hiN - 11, 24, -3], [0, 30, 3], [B.hiF + 11, 22, 3], [B.waF + 9, w, -3], [b + 3, y + 48, 5], [b - 2, y - 2, -4], [20, y - 18, -7]]); TORSO = [p];
          cel(p, r, { sh: 16, dsh: 7, hl: 6, line: 2.1, in: () => { for (const z of [[a + 8, y + 46, -14, y + 74, 9, 10], [b - 8, y + 46, 16, y + 74, -9, -10], [B.waN - 4, w - 20, -8, w - 4, 7, 8], [B.waF + 4, w - 20, 10, w - 4, -7, -8], [B.waN - 2, w + 14, -10, w + 28, 6, 8]]) crease(...z, r.d, 0.78, r.l); line(cut([[a + 2, y + 24], [0, y + 33, -3], [b - 2, y + 24, -3]], false), r.d, 1.8, 0.85, 0.7); } });
          for (const [x0, x1, k] of [[-30, B.waF - 2, 6], [32, B.waN + 2, -6]]) { line(cut([[x0, y - 14], [x1, w + 6, k]], false), L.ink, 13, 1, 1.3); line(cut([[x0, y - 14], [x1, w + 6, k]], false), L.b, 9.6, 1, 1.1); line(cut([[x0 - 2.6, y - 14], [x1 - 2.6, w + 6, k]], false), L.l, 1.4, 0.7, 0.6); }
          cel(circP(1, (y + w) / 2 - 10, 6), ramp("#a4b2cf", { sh: "#23285e" }), { sh: 2.4, hl: 2, line: 1.6 });
          line(cut([[B.waN - 9, w + 5], [B.waF + 9, w + 3, -5]], false), L.ink, 11, 1, 1.2); line(cut([[B.waN - 9, w + 5], [B.waF + 9, w + 3, -5]], false), L.b, 7.6, 1, 1); for (const k of [-1, 1]) { line(seg(0, w + 9, k * 13 + e(4), w + 44 + k * 3, k * 5, 2), L.ink, 6.4, 1, 1); line(seg(0, w + 9, k * 13 + e(4), w + 44 + k * 3, k * 5, 2), L.b, 3.8, 1, 0.8); cel(spl([[0, w + 8], [k * 12, w - 3], [k * 24, w + 4], [k * 20, w + 15], [k * 9, w + 14]]), L, { sh: 3, line: 1.6 }); } cel(circP(0, w + 8, 6), L, { sh: 2, line: 1.6 });
          cel(cut([[-40, y - 4], [-35, y - 24, 4], [0, y - 17, -5], [35, y - 24, -5], [40, y - 4, 4], [0, y + 8, 6]]), r, { sh: 6, hl: 3, line: 1.8 });
        } },
      // the sleeve is rolled up over the elbow; the forearms and the hands are in old burns
      padItem: (c, z, B) => { const R = z.near ? c.top.r : far_(c.top.r), a = B.aw[0], q = { ...R, b: mixc(R.b, "#c9d5ee", 0.28), l: mixc(R.l, "#e6eefb", 0.4) }; for (const [u0, u1, k] of [[0.52, 0.70, 1.04], [0.42, 0.58, 1.12]]) { const L_ = limb(z.U.at(u0, 0), z.U.at(u1, 0), [[0, a * k, a * k], [1, a * k * 0.98, a * k * 0.98]], { flat0: -a * 0.1, flat1: a * 0.18, d: z.U.d }); cel(L_.p, q, { sh: 7, dsh: 3, hl: 3, line: 1.9 }); } },
      armItem: (c, z) => { const sk = z.near ? c.skin : far_(c.skin), e = 31, an = Math.atan2(z.F.d[1], z.F.d[0]), P_ = (u, v) => z.F.at(u, v * e), L = z.near ? [[0.30, 0.34, 10, 0.1], [0.62, -0.26, 9, -0.2], [0.88, 0.22, 6.5, 0.2]] : [[0.40, 0.1, 9.5, 0.1], [0.78, -0.12, 7, -0.2]]; for (const [u, v, r, k] of L) { const p = P_(u, v); burn(p[0], p[1], r, an + k, sk); } if (z.f <= 0.42) { const G_ = gripOf(z), h = G_.palm; burn(h[0], h[1], 8, G_.hand + 0.2, sk); } },
      bottom: { r: ramp("#3d4668") }, shoes: { k: "boot", r: ramp("#3a2f46") },
      temper: { p: [4.0, 0.9, 0.1], cr: [3.2, 0.8, 0], tp: [3.8, 0.8, 0], tc: [3.2, 0.8, 0], hr: [2.8, 0.75, 0], hp: [3.0, 0.8, 0], yc: [3.8, 0.85, 0], yp: [3.4, 0.9, 0], yh: [4.2, 0.85, 0] },
    },
  });

  // ================= THE NEIGHBOURS: aunt Mei; a passer-by with an umbrella
  const MSK = SKIN("#ecc2ae", { s: mixc("#ecc2ae", "#8c4470", 0.34) }), KER = ramp("#2b818c", { sh: "#0c1a4a", sk: 0.42 });
  const CURL = { out: "#171129", line: "#241a3a", deep: "#382a4c", dark: "#4a3a60", base: "#61507a", mid: "#7f6e98", hi: "#b3a6c6", spec: "#ece6f4" };
  // cloth with dots: a path, the middle of the pattern, a turn
  const dots = (p, r, col, x, y, rot, k, rad, o) => cel(p, r, { ...o, in: () => { g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = col; for (let i = -4; i < 5; i++) for (let j = -4; j < 5; j++) g.fill(circP((i + (j & 1) * 0.5) * k, j * k * 0.86, rad)); g.restore(); g.save(); g.fillStyle = "rgba(16,14,66,.34)"; g.fill(shifted(p, LX * FLIP * 9, LY * 9), "evenodd"); g.restore(); o?.in?.(); } });
  Object.assign(HAIR2, {
    aunt_mei: {
      pal: { out: "#0a1c2c", line: "#0e2c3c", deep: "#17485a", dark: "#1f6273", base: "#2b818c", mid: "#49a2a8", hi: "#8bcfcc", spec: "#dcf6f1" }, tailLit: 1, cap: [[0, 0], [1, 0], [1, 1]],
      locks: {
        tail: [{ p: [[-40, 14], [-58, 18], [-68, 29], [-73, 45]], w: 21, b: 0.5, h: 0.5 }, { p: [[-38, 18], [-49, 30], [-51, 45], [-60, 60]], w: 19, b: 0.4, h: 0.3 }],
        side: [{ p: [[-26, -18], [-39, -9], [-37, 7], [-26, 6]], w: 12, b: 0.9, h: 0.7 }],
        bangs: [{ p: [[0, -31], [-19, -26], [-21, -12], [-10, -10]], w: 14, b: -0.9, h: 0.8 }, { p: [[22, -32], [2, -29], [-3, -16], [7, -11]], w: 15, b: -0.9, h: 0.9 }, { p: [[14, -32], [32, -31], [38, -19], [29, -12]], w: 14, b: 0.9, h: 0.9 }],
      },
      loose: { tail: 0.9, side: 0.4, bangs: 0.35 },
      front(H_, N, f) {
        const X = f.yaw * 1.2; layerOf(N.side, CURL, 0, 0.7); ear(MSK, f, 1.02); at(-37 - f.yaw * 1.7, 22, 0, () => { cel(circP(0, 0, 4.4), ramp("#dfe8f8", { sh: "#3b478e" }), { sh: 1.6, hl: 1.4, line: 1.4 }); }); layerOf(N.bangs, CURL, 0, 0.7);
        const D = (pts) => pts.map(([x, y, k]) => [x + X, y, k]), dm = spl(D([[37, -25], [39, -38], [27, -53], [3, -61], [-22, -60], [-44, -48], [-56, -27], [-57, -2], [-50, 17], [-40, 21], [-36, 9], [-33, -5], [-25, -18], [-8, -28], [14, -33], [27, -32]])); line(dm, KER.ink, 3.6, 1, 1.3);
        dots(dm, KER, "#cfe9ee", -8, -36, 0.3, 17, 3.1, { sh: 10, hl: 6, line: 0, in: () => { if (S > 0.3) { crease(-48, 8, -30, -34, -8, -8, KER.d, 0.6, KER.l); crease(-52, -4, -14, -48, -9, -8, KER.d, 0.5, KER.l); } } });
        line(cut(D([[37, -25], [27, -32, -1], [14, -33, -1], [-8, -28, -1], [-25, -18, -2], [-33, -5, -1], [-36, 9, -1], [-40, 21, -1]]), false), KER.l, 3, 0.9, 0.8);
        cel(spl(D([[-54, 11], [-46, 7], [-40, 14], [-41, 24], [-50, 27], [-56, 20]])), KER, { sh: 5, hl: 3, line: 1.7 });
      },
      behind(c, H_, N, q, hsw) {
        const P_ = H_.pal, s = hsw(1) * 1.0; for (const [x, k] of [[-46, -1], [40, 1]]) { cel(spl([[x + k * -5, -4], [x + k * 3, -6], [x + k * 6, 4], [x, 17], [x + k * -7, 15]]), MSK, { sh: 4, line: 1.4 }); cel(circP(x, 22, 4.2), ramp("#dfe8f8", { sh: "#3b478e" }), { sh: 1.6, hl: 1.2, line: 1.3 }); }
        const L = [stat([[-34, 18], [-41, 24], [-39, 33], [-31, 34]], 13, -0.8, 0.6, s * 0.4), stat([[28, 18], [35, 24], [33, 33], [25, 34]], 13, 0.8, 0.6, s * 0.4), stat([[-14, 24], [-19, 33], [-13, 40], [-6, 36]], 13, -0.8, 0.6, s * 0.4), stat([[10, 24], [15, 33], [9, 40], [2, 36]], 13, 0.8, 0.6, s * 0.4)]; for (const l of L) layerOf([l], CURL, 0, 0.7);
        const dm = spl([[-47, -6], [-43, -36], [-21, -58], [11, -58], [34, -42], [42, -10], [38, 12], [26, 24], [-3, 29], [-32, 24], [-44, 12]]); line(dm, KER.ink, 3.6, 1, 1.3); dots(dm, KER, "#cfe9ee", -3, -22, -0.1, 17, 3.1, { sh: 11, hl: 6, line: 0, in: () => { if (S > 0.3) { crease(-38, -20, -8, 14, -7, -8, KER.d, 0.6, KER.l); crease(32, -20, 2, 14, 7, 8, KER.d, 0.6, KER.l); } } });
        dots(cut([[-28, 13], [-3, 19, -3], [22, 13, -3], [10 + s * 0.6, 42, 3], [-3 + s, 60, 0], [-16 + s * 0.6, 42, 0]]), KER, "#cfe9ee", -3, 30, 0, 17, 3.1, { sh: 7, line: 1.8 }); layerOf([stat([[-6, 14], [-18, 22], [-22, 36], [-28, 50]], 15, 0.4, 0.5, s), stat([[0, 14], [12, 22], [15, 36], [23, 48]], 15, -0.4, 0.5, s)], P_, 0, 0.8); cel(spl([[-12, 9], [-3, 5], [6, 9], [7, 18], [-3, 22], [-13, 18]]), KER, { sh: 5, hl: 3, line: 1.8 });
      },
    },
    umbrella: {
      pal: { out: "#0d0f22", line: "#141830", deep: "#212643", dark: "#2c3253", base: "#3a4166", mid: "#535c86", hi: "#8692bd", spec: "#d3dcf2" },
      cap: [[33, -23], [36.5, -36], [25, -50], [4, -57], [-19, -57], [-41, -47], [-51, -27], [-51, -4], [-46, 14], [-39, 16], [-35, 5], [-33, -8], [-27, -20], [-12, -28], [6, -30], [20, -27], [28, -23]],
      locks: {
        back: [{ p: [[-43, -4], [-51, 5], [-50, 14], [-47, 22]], w: 16, b: 0.4 }, { p: [[-36, 4], [-43, 13], [-41, 21], [-38, 28]], w: 13, b: 0.4 }],
        crown: [{ p: [[-14, -51], [-34, -53], [-50, -38], [-56, -14]], w: 21, b: 0.5, h: 0.8 }, { p: [[-15, -46], [-33, -44], [-46, -26], [-51, -1]], w: 23, b: 0.5, h: 1 }, { p: [[-17, -40], [-30, -33], [-40, -16], [-43, 3]], w: 20, b: 0.5, h: 0.8 }, { p: [[-14, -51], [8, -61], [31, -51], [38, -27]], w: 20, b: -0.5, h: 0.9 }, { p: [[-15, -47], [6, -54], [26, -45], [33, -21]], w: 23, b: -0.5, h: 1 }, { p: [[-16, -42], [2, -46], [18, -38], [24, -18]], w: 21, b: -0.5, h: 0.9 }],
        side: [{ p: [[-31, -13], [-35, -3], [-34, 5], [-35, 12]], w: 8, b: 0.4, h: 0.5 }],
      },
      loose: { crown: 0.4, back: 0.5, side: 0.5 },
      behind(c, H_, N, q, hsw) { cel(spl([[-41, -4], [-49, -7], [-52, 4], [-46, 18], [-39, 15]]), c.skin, { sh: 4, line: 1.4 }); backMass(H_, N, hsw, { len: 25, w: 19, out: 0.98, sway: 0.25, side: 0, low: [[36, 10], [24, 23], [-3, 28], [-31, 23], [-42, 10]] }); },
    },
  });
  // ---------- aunt Mei
  Object.assign(TOP, {
    // a house dress with small flowers, a white apron with frills, a big pocket
    aunt_mei: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, A = T.apron, u = T.under, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.4 * k), si = ramp("#9fb0d0"), sk = c.skin;
      const flow = (x, yy, k = 1) => { g.fillStyle = "#dfe6fa"; for (const [dx, dy] of [[-3, 0], [3, 0], [0, -3], [0, 3]]) g.fill(circP(x + dx * k, yy + dy * k, 2.3 * k)); g.fillStyle = "#5a63b4"; g.fill(circP(x, yy, 1.5 * k)); };
      cel(cut([[B.waN - 2, w + 2], [B.hiN - 14, 0, 5], [B.hiN - 27 + e(1), H, 6], [-14 + e(2), H + 13, 6], [26 + e(5), H + 12, 5], [B.hiF + 24 + e(3), H - 2, 5], [B.hiF + 14, 0, 6], [B.waF + 4, w + 2, 5]].reverse().map(([x, yy, k], i) => [x, yy, i ? 4 : 0])), r, { sh: 19, dsh: 9, hl: 7, line: 2.1, in: () => {
        if (S > 0.2) for (const z of [[B.hiN + 2, 60, B.hiN - 12 + e(1), H + 4, 8, 13], [-16, 158, -18 + e(2), H + 12, 5, 10], [22, 158, 24 + e(5), H + 12, -5, 10], [B.hiF - 4, 60, B.hiF + 8 + e(3), H, -8, -13]]) crease(...z, r.d, 0.75, r.l); for (const [x, yy] of [[-76, 40], [-82, 88], [-66, 128], [-88, 150], [-70, 186], [-46, 172], [-24, 196], [6, 178], [32, 198], [56, 176], [80, 192], [84, 146], [82, 96], [80, 44]]) flow(x + e(2, yy / H), yy);
        line(cut([[B.hiN - 25 + e(1), H - 14], [-14 + e(2), H - 1, -5], [26 + e(5), H - 2, -4], [B.hiF + 22 + e(3), H - 16, -4]], false), r.l, 2, 0.8, 0.7);
      } });
      // the apron over the skirt, its edge is a row of small waves
      const Y1 = 142, W0 = B.hiN - 13 + e(1, 0.8), W1 = B.hiF + 15 + e(3, 0.8), low = (x) => Y1 + 14 * (1 - ((x - (W0 + W1) / 2) / ((W1 - W0) / 2)) ** 2), ed = [], n = 9; for (let i = 0; i <= n; i++) { const x = mixn(W1, W0, i / n); ed.push([x, low(x), i ? 6 : 4]); }
      cel(cut([[B.waN + 8, w + 2], [B.waF + 4, w + 2, 0], [B.hiF + 12, 4, 5], ...ed, [B.hiN - 2, 4, 4]]), A, { sh: 16, dsh: 7, hl: 6, line: 2.1, in: () => { if (S > 0.2) for (const z of [[B.hiN + 18, 10, B.hiN + 6 + e(1, 0.8), Y1 + 4, 6, 10], [0, 60, -4 + e(2, 0.8), Y1 + 12, 4, 9], [B.hiF - 14, 10, B.hiF - 4 + e(3, 0.8), Y1 + 4, -6, -10]]) crease(...z, A.d, 0.7, A.h); line(cut([[W0 + 3, Y1 - 15], [(W0 + W1) / 2, Y1 - 1, -5], [W1 - 3, Y1 - 15, -5]], false), T.band.b, 4.6, 1, 0.9); } });
      const body = spl([[-22, y - 13], [a * 0.72, y - 11], [a + 1, y + 7], [a - 2, y + 44], [B.waN - 7, w - 8], [B.waN - 5, w + 12, 1], [B.waF + 7, w + 11, 1], [B.waF + 9, w - 10], [b + 16, y + 78], [b + 20, y + 58], [b + 10, y + 30], [b + 2, y + 6], [b * 0.7, y - 11], [30, y - 12]]); TORSO = [body];
      cel(body, r, { sh: 15, dsh: 7, hl: 6, line: 2.1, in: () => { if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.75, r.l); F(a + 4, y + 46, a + 30, y + 66, 8, 9); F(B.waN - 4, w - 22, B.waN + 24, w - 8, 7, 8); F(b + 12, y + 88, b - 8, y + 96, -5, -7); } for (const [x, yy] of [[a + 14, y + 22], [a + 8, y + 58], [-52, w - 18], [b - 2, y + 22], [b + 10, y + 52], [58, w - 14], [-26, y + 14], [36, y + 12]]) flow(x, yy, 0.9); } });
      // the bib over a big chest
      cel(cut([[-36, y + 34], [6, y + 41, -5], [48, y + 32, -5], [b + 13, y + 62, 5], [b + 8, y + 88, 5], [B.waF + 2, w + 10, -4], [B.waN + 8, w + 12, 0], [-52, y + 84, -5], [-48, y + 58, 5]]), A, { sh: 13, dsh: 6, hl: 6, line: 2, in: () => { if (S > 0.2) { crease(-44, y + 82, 0, y + 90, 9, 9, A.d, 0.8, A.h); crease(b + 6, y + 82, 14, y + 90, -8, -8, A.d, 0.8, A.h); crease(4, y + 52, 6, y + 84, 2, 5, A.s, 0.9); } line(cut([[-35, y + 42], [6, y + 49, -5], [48, y + 40, -5]], false), T.band.b, 4, 1, 0.9); } });
      // the skin in the opening of the collar
      g.fillStyle = sk.b; g.fill(cut([[-19, y - 24], [35, y - 24], [30, y + 4, -3], [10, y + 15, -4], [-14, y + 4, -4]])); g.fillStyle = sk.s; g.fill(cut([[-19, y - 24], [35, y - 24], [32, y - 5], [12, y + 3, 5], [-18, y - 5, 5]])); if (S > 0.4) { crease(-14, y - 3, 6, y + 4, 4, 3, sk.d, 0.6); }
      // the straps with frills
      for (const [x0, y0, x1, y1, k] of [[-33, y + 38, -39, y - 11, -1], [46, y + 36, 41, y - 11, 1]]) { const q = [], m = 4; for (let i = 0; i <= m; i++) q.push([mixn(x0, x1, i / m) + k * 14, mixn(y0, y1, i / m), i ? (k < 0 ? 6 : -6) : 0]); cel(cut([[x0 - k * 4, y0], ...q, [x1 - k * 4, y1, 0]]), A, { sh: 5, dsh: 2, hl: 2, line: 1.8 }); line(seg(x0, y0, x1, y1), A.d, 1.6, 0.85, 0.7); }
      // the pocket, the strings
      cel(cut([[-34, 14], [30, 12, -3], [32, 62, 3], [24, 72, 2], [-26, 74, 5], [-36, 64, 2]]), A, { sh: 9, dsh: 4, hl: 3, line: 1.9, in: () => line(cut([[-34, 22], [30, 20, -3]], false), T.band.b, 4, 1, 0.9) });
      line(cut([[B.waN - 6, w + 7], [B.waF + 7, w + 5, -7]], false), A.ink, 15, 1, 1.4); line(cut([[B.waN - 6, w + 7], [B.waF + 7, w + 5, -7]], false), A.b, 11, 1, 1.2); line(cut([[B.waN - 6, w + 9], [B.waF + 7, w + 7, -7]], false), T.band.b, 2.4, 1, 0.8);
    },
    aunt_meiFront: (c, B, t, br) => {
      const u = c.top.under, y = B.shY - br;
      cel(cut([[-31, y - 13], [-24, y - 17, 2], [-10, y + 6, -4], [9, y + 14, -3], [4, y + 30, 2], [-14, y + 30, 5], [-36, y + 10, 5]]), u, { sh: 6, dsh: 3, hl: 3, line: 1.9 }); cel(cut([[45, y - 12], [38, y - 17, -2], [27, y + 5, 4], [9, y + 14, 3], [16, y + 30, -2], [30, y + 28, -4], [47, y + 9, -5]]), { ...u, b: mixc(u.b, u.s, 0.25) }, { sh: 6, line: 1.8 }); cel(circP(9, y + 17, 4.6), ramp("#5a63b4"), { sh: 2, hl: 1.4, line: 1.5 });
    },
  });
  Object.assign(CAST, {
    aunt_mei: {
      name: "ТЁТЯ МЭЙ", fem: 1, size: 0.98, B: { ...BUILD.lean, shN: -67, shF: 54, shY: -188, waN: -62, waF: 64, waY: -70, hiN: -72, hiF: 69, neckW: 20, head: [13, -249], th: 140, sn: 132, up: 104, fo: 94, aw: [33, 27, 18.5], lw: [42, 32, 21], hs: 0.98 }, skin: MSK, seed: 86, nonose: 1, hair2: "aunt_mei", hair: { style: "none", r: ramp("#61507a") },
      eyes: { iris: "#8a6a94", size: 0.8, tilt: -0.05 }, brows: { thick: 1.05, c: "#4a3a60", y: -6.4 }, blush: 0.22,
      face2: (c, E, t, o) => {
        const sk = c.skin, Y = o.Y, Q = o.Q, j = o.jaw;
        cel(spl([[-24, 38], [30, 42], [31, 55 + j], [20, 63 + j * 0.8], [2, 64 + j * 0.8], [-16, 58 + j * 0.6]].map(([x, y]) => [x + Y * 1.8, y + Q])), sk, { sh: 6, line: 1.7 });
        skull(c, o, [[-31, -32], [8, -43], [31, -30], [36.5, -9], [35, 1], [40, 12], [41.4, 26], [38, 39], [29, 49], [16, 53], [2, 52], [-12, 48], [-28, 38], [-37.5, 26], [-39, 12], [-35, 0]], () => { at(Y * 3.6, Q * 2.6, 0, () => { if (S < 0.3) return; line(seg(-13, 7, -21, 3, 0, -1), sk.s, 1.5, 0.9, 0.6); line(seg(-13, 11, -22, 11, 0, 1), sk.s, 1.5, 0.9, 0.6); line(seg(15, 27, 5, 35, -3, -1), sk.s, 1.8, 0.95, 0.6); line(seg(33, 27, 35.4, 34, 2, 0), sk.s, 1.6, 0.9, 0.6); line(seg(11, 47 + j, 23, 46.6 + j, 0, 2), sk.s, 1.7, 0.9, 0.6); g.fillStyle = sk.d; g.fill(circP(0, 38 + j * 0.6, 1.9)); }); });
        nose(sk, Y, Q, [[25.4, 9], [27.6, 14], [28, 16], [33.4, 21], [32.4, 26.4], [28, 27.6], [24, 26.4]], [[19.6, 21.4], [18.4, 24.6], [20.6, 27]], [[26, 15], [33, 21], [31, 27], [24, 27.6], [19.4, 26], [22, 20]], [26.4, 20.6, 2.2, 1.9]);
      },
      top: { k: "aunt_mei", hem: 218, r: ramp("#7f7cc0", { sh: "#1c1758", sk: 0.4, dk: 0.62 }), apron: ramp("#e4ecfa", { sh: "#3b478e", sk: 0.32, dk: 0.54 }), under: ramp("#dfe8f8", { sh: "#3b478e", sk: 0.32, dk: 0.54 }), band: ramp("#6fa4d8"), sleeves: "short",
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, A = T.apron, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.4 * k), flow = (x, yy, k = 1) => { g.fillStyle = "#dfe6fa"; for (const [dx, dy] of [[-3, 0], [3, 0], [0, -3], [0, 3]]) g.fill(circP(x + dx * k, yy + dy * k, 2.3 * k)); g.fillStyle = "#5a63b4"; g.fill(circP(x, yy, 1.5 * k)); };
          cel(cut([[B.waF + 6, w + 2], [B.hiF + 18, 0, 5], [B.hiF + 40 + e(3), H, 3], [20 + e(5), H + 12, 5], [-22 + e(2), H + 12, 5], [B.hiN - 42 + e(1), H, 5], [B.hiN - 18, 0, 3], [B.waN - 6, w + 2, 5]]), r, { sh: 19, dsh: 9, hl: 7, line: 2.1, in: () => { if (S > 0.2) for (const z of [[B.hiN + 6, 20, B.hiN - 8 + e(1), H + 4, 9, 13], [-16, 40, -20 + e(2), H + 12, 5, 11], [18, 40, 20 + e(5), H + 12, -5, 11], [B.hiF - 6, 20, B.hiF + 8 + e(3), H + 2, -9, -13]]) crease(...z, r.d, 0.75, r.l); for (const [x, yy] of [[-78, 26], [-46, 44], [-14, 24], [22, 46], [56, 24], [84, 50], [-84, 82], [-52, 100], [-4, 86], [38, 104], [74, 92], [-72, 142], [-30, 150], [10, 138], [52, 154], [88, 140], [-86, 186], [-48, 196], [-8, 188], [30, 200], [72, 188]]) flow(x + e(2, yy / H), yy); line(cut([[B.hiN - 39 + e(1), H - 14], [0 + e(2), H, -5], [B.hiF + 37 + e(3), H - 14, -5]], false), r.l, 2, 0.8, 0.7); } });
          const p = cut([[-20, y - 16], [a + 2, y - 1, -7], [a - 3, y + 46, -4], [B.waN - 9, w - 6, 5], [B.waN - 8, w + 12, 0], [B.waF + 9, w + 12, 0], [B.waF + 10, w - 6, 0], [b + 4, y + 46, 5], [b - 1, y - 1, -4], [20, y - 16, -7]]); TORSO = [p];
          cel(p, r, { sh: 16, dsh: 7, hl: 6, line: 2.1, in: () => { for (const z of [[a + 8, y + 44, -14, y + 72, 9, 10], [b - 8, y + 44, 16, y + 72, -9, -10], [B.waN - 4, w - 22, -8, w - 6, 7, 8], [B.waF + 4, w - 22, 10, w - 6, -7, -8]]) crease(...z, r.d, 0.75, r.l); for (const [x, yy] of [[-54, y + 22], [-24, y + 40], [8, y + 18], [40, y + 36], [-48, y + 74], [-10, y + 84], [30, y + 80], [54, y + 62]]) flow(x, yy, 0.9); } });
          for (const [x0, x1, k] of [[-37, B.waF - 10, 5], [39, B.waN + 10, -5]]) { line(cut([[x0, y - 12], [x1, w + 4, k]], false), A.ink, 15, 1, 1.4); line(cut([[x0, y - 12], [x1, w + 4, k]], false), A.b, 11, 1, 1.2); line(cut([[x0 + 3, y - 12], [x1 + 3, w + 4, k]], false), A.s, 2.4, 0.8, 0.7); }
          line(cut([[B.waN - 9, w + 6], [B.waF + 10, w + 4, -7]], false), A.ink, 16, 1, 1.4); line(cut([[B.waN - 9, w + 6], [B.waF + 10, w + 4, -7]], false), A.b, 12, 1, 1.2);
          for (const k of [-1, 1]) { cel(cut([[k * 2, w + 10], [k * 14 + e(4), w + 82, k * 4], [k * 30 + e(4), w + 78, 0], [k * 10, w + 8, k * -4]]), A, { sh: 6, dsh: 3, line: 1.8 }); cel(spl([[0, w + 7], [k * 18, w - 13], [k * 42, w - 10], [k * 44, w + 12], [k * 20, w + 19]]), A, { sh: 7, dsh: 3, hl: 3, line: 1.9, in: () => crease(k * 6, w + 6, k * 30, w - 1, 3, 5, A.d, 0.7) }); } cel(spl([[-8, w], [8, w], [9, w + 14], [-9, w + 14]]), A, { sh: 4, line: 1.8 });
          cel(cut([[-39, y - 6], [-34, y - 22, 4], [0, y - 15, -5], [34, y - 22, -5], [39, y - 6, 4], [0, y + 14, 8]]), T.under, { sh: 6, dsh: 3, hl: 3, line: 1.9 });
        } },
      padItem: (c, z, B) => { const A_c = z.near ? c.top.under : far_(c.top.under), a = B.aw[0], L_ = limb(z.U.at(0.46, 0), z.U.at(0.60, 0), [[0, a * 1.14, a * 1.14], [1, a * 1.12, a * 1.12]], { flat0: -a * 0.12, flat1: a * 0.18, d: z.U.d }); cel(L_.p, A_c, { sh: 6, dsh: 3, hl: 3, line: 1.9 }); },
      bottom: { r: ramp("#5b5f94") }, shoes: { k: "shoe", r: ramp("#2b818c", { sh: "#0c1a4a" }), sole: ramp("#cfd9ee"), sock: ramp("#8f97c4") },
      temper: { p: [4.2, 0.6, 0.2], cr: [3.8, 0.6, 0.1], tp: [4.2, 0.6, 0], tc: [3.6, 0.6, 0], hr: [3.6, 0.55, 0.1], hp: [3.8, 0.6, 0], yc: [4.6, 0.62, 0], yp: [4.0, 0.62, 0], yh: [5.2, 0.66, 0] },
    },
  });

  // ---------- the passer-by. hold: "umbrella" (open, over the head), "umbrella_shut" (in the lowered hand); pose: "umbrella"
  Object.assign(ARMS, { umbrellaN: A_([86, 48, 100], [-0.5, 1, 0.1], "grip", [0.80, -0.34, 0.44], [0.36, 0.2, -0.9]) }); Object.assign(P2, { umbrella: pz("umbrellaN", "hangF", { ...LGS.stand, cr: 0.02 }), umbrella_say: pz("umbrellaN", "openF", { ...LGS.wide, cr: 0.01, tc: -0.06 }) });
  const UMB = ramp("#4668bd", { sh: "#120f48", sk: 0.44, dk: 0.64 }), STL = ramp("#b4c2da", { sh: "#23285e" });
  HOLD.umbrella = (w, an, t, o) => { const J = o.fr.J.head, L = Math.max(140, w[1] - (J.hy - 74)), cx = J.hx + clamp(w[0] - J.hx, -60, 60) + 4; at(w[0], w[1], Math.atan2(cx - w[0], L) + Math.sin(t * 1.7) * 0.012, () => {
    const R = 158, X = [-1, -0.80, -0.30, 0.30, 0.80, 1].map((v) => v * R), Yr = [0, 7, 12, 12, 7, 0].map((v) => -L + v - 6), T = [0, -L - 88];
    // inside: the far edge and the ribs
    const ins = cut([[-R, -L - 6], [0, -L - 34, 14], [R, -L - 6, 14], [R * 0.6, -L + 15, 6], [0, -L + 19, 4], [-R * 0.6, -L + 15, 4]]); cel(ins, { ...UMB, b: UMB.d, s: UMB.ink, l: UMB.s }, { sh: 0, line: 2 }); for (const x of [-0.72, -0.26, 0.26, 0.72]) line(seg(0, -L - 28, x * R, -L + 12), STL.s, 2, 0.9, 0.8);
    line(seg(0, 34, 0, -L - 60), STL.ink, 7.4, 1, 1.4); line(seg(0, 34, 0, -L - 60), STL.b, 4.4, 1, 1.1); line(seg(-1.2, 30, -1.2, -L - 50), STL.h, 1.3, 0.8, 0.6);
    const hk = new Path2D(); hk.moveTo(0, 14); hk.lineTo(0, 44); hk.quadraticCurveTo(0, 60, 13, 60); hk.quadraticCurveTo(25, 60, 24, 46); line(hk, "#120f2c", 12.4, 1, 1.4); line(hk, "#4b3a5e", 8.6, 1, 1.2); line(hk, "#7a6690", 2, 0.8, 0.7);
    // the cloth: five visible gores
    const q = [[T[0], T[1]]]; const dome = new Path2D(); dome.moveTo(-R, Yr[0]); dome.bezierCurveTo(-R * 0.94, -L - 52, -R * 0.5, T[1], T[0], T[1]); dome.bezierCurveTo(R * 0.5, T[1], R * 0.94, -L - 52, R, Yr[5]); for (let i = 5; i > 0; i--) dome.quadraticCurveTo((X[i] + X[i - 1]) / 2, (Yr[i] + Yr[i - 1]) / 2 - (Math.abs(X[i] - X[i - 1]) > R * 0.4 ? 17 : 11), X[i - 1], Yr[i - 1]); dome.closePath();
    cel(dome, UMB, { sh: 20, dsh: 9, hl: 9, line: 2.4, in: () => {
      const gore = (i, j, col, a) => { const p = new Path2D(), k = (v) => v / R; p.moveTo(T[0], T[1] - 4); p.quadraticCurveTo(X[i] * 0.86, T[1] + 14 + 22 * Math.abs(k(X[i])), X[i], Yr[i] + 4); p.lineTo(X[j], Yr[j] + 4); p.quadraticCurveTo(X[j] * 0.86, T[1] + 14 + 22 * Math.abs(k(X[j])), T[0], T[1] - 4); g.save(); g.globalAlpha *= a; g.fillStyle = col; g.fill(p); g.restore(); }; const lit = LX * FLIP > 0; gore(lit ? 0 : 4, lit ? 1 : 5, UMB.d, 0.55); gore(lit ? 1 : 3, lit ? 2 : 4, UMB.s, 0.55); gore(2, 3, UMB.l, 0.22); gore(lit ? 3 : 1, lit ? 4 : 2, UMB.l, 0.42);
      for (let i = 1; i < 5; i++) { const p = new Path2D(); p.moveTo(T[0], T[1]); p.quadraticCurveTo(X[i] * 0.86, T[1] + 14 + 22 * Math.abs(X[i] / R), X[i], Yr[i]); line(p, UMB.ink, 2, 0.9, 0.9); }
      for (const [d, wd, c_] of [[9, 5.4, "#c3d3f4"]]) { const p = new Path2D(); p.moveTo(X[0], Yr[0] - d); for (let i = 1; i < 6; i++) p.quadraticCurveTo((X[i] + X[i - 1]) / 2, (Yr[i] + Yr[i - 1]) / 2 - (Math.abs(X[i] - X[i - 1]) > R * 0.4 ? 17 : 11) - d, X[i], Yr[i] - d); line(p, c_, wd, 0.9, 1.1); }
    } });
    for (let i = 0; i < 6; i++) cel(circP(X[i], Yr[i] + 2, 3), STL, { sh: 1, line: 1.3 }); cel(cut([[-3.4, T[1] + 4], [3.4, T[1] + 4], [1.6, T[1] - 15], [-1.6, T[1] - 15]]), STL, { sh: 1.4, line: 1.6 });
  }); };
  HOLD.umbrella_shut = (w, an, t, o) => at(w[0], w[1], 0.16 + Math.sin(t * 1.5) * 0.02, () => { const hk = new Path2D(); hk.moveTo(0, 6); hk.lineTo(0, -14); hk.quadraticCurveTo(0, -30, 13, -30); hk.quadraticCurveTo(25, -30, 24, -17); line(hk, "#120f2c", 12.4, 1, 1.4); line(hk, "#4b3a5e", 8.6, 1, 1.2); cel(cut([[-5, 6], [5, 6], [14, 60, -3], [9, 150], [2, 182], [-2, 182], [-9, 150], [-14, 60, 0]]), UMB, { sh: 8, dsh: 4, hl: 4, line: 2, in: () => { line(seg(2, 14, 4, 168, 4, 0), UMB.d, 1.8, 0.9, 0.8); line(seg(-6, 40, -2, 150, -2, 0), UMB.d, 1.5, 0.8, 0.7); } }); line(seg(-14, 72, 14, 66, 0, 4), "#c3d3f4", 5, 1, 1.1); line(seg(0, 182, 0, 198), STL.ink, 5, 1, 1.2); line(seg(0, 182, 0, 197), STL.b, 2.6, 1, 0.9); });
  WEAR.umbrella_glasses = (c, w, t, sw, o) => { const m = "#0e1024"; for (const [x, a, k] of [[1.5, 13.6, 1], [27.4, 10.4, 0.8]]) { const p = cut([[x - a, 0.6], [x + a, 0.2], [x + a * 0.94, 15.4], [x - a * 0.9, 15.8]]); g.save(); g.clip(p); g.fillStyle = "rgba(160,214,255,.22)"; g.fill(p); g.fillStyle = "rgba(236,248,255,.62)"; g.fill(cut([[x - a * 0.7, 17], [x - a * 0.1, -1], [x + a * 0.24, -1], [x - a * 0.36, 17]])); g.restore(); line(p, m, 3.6, 1, 1.3); if (S > 0.4) line(p, "#5a6a9e", 1.2, 0.8, 0.5); } line(seg(15, 5, 17.4, 5, 0, -2), m, 3, 1, 1.1); line(seg(-12, 4, -35, 2), m, 3, 1, 1.1); };
  Object.assign(TOP, {
    // a rain coat with a turned-up collar and a belt, a pale scarf
    umbrella: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, be = T.belt, fr = { ...r, b: mixc(r.b, r.s, 0.42), l: r.b }, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.6 * k), bt = ramp("#232a4a");
      cel(cut([[B.hiN - 2, -10], [B.hiN - 18 + e(2), H - 8], [B.hiF + 18 + e(3), H - 12], [B.hiF + 2, -10]]), { ...r, b: r.d, s: r.d }, { sh: 0, line: 1.4 });
      cel(cut([[16, w + 6], [22, 60, -2], [24 + e(4), H - 4, -2], [B.hiF + 28 + e(3), H - 10, -4], [B.hiF + 17, 60, 3], [B.waF + 6, w + 6, 4]]), fr, { sh: 13, dsh: 6, line: 2, in: () => { if (S > 0.2) { crease(B.hiF, 6, B.hiF + 12 + e(3), H, -6, -10, r.d, 0.7); crease(B.waF + 4, w + 20, 26, w + 42, -6, -8, r.d, 0.75); } } });
      const np = cut([[B.waN - 7, w + 4], [B.hiN - 12, 0, 4], [B.hiN - 30 + e(1), H, 4], [-14 + e(2), H + 11, -5], [21 + e(5), H + 3, -3], [22, 60, 2], [20, w + 4, 1]]); cel(np, r, { sh: 15, dsh: 7, hl: 6, line: 2.1, in: () => { if (S > 0.2) { crease(B.hiN + 2, 40, B.hiN - 12 + e(1), H + 2, 5, 11, r.d, 0.75, r.l); crease(-4, 70, -8 + e(2), H + 10, 4, 10, r.s, 0.95); crease(B.waN - 4, w + 20, -12, w + 44, 7, 9, r.d, 0.75, r.l); } line(cut([[B.hiN - 29 + e(1), H - 10], [-14 + e(2), H + 1, -5], [20 + e(5), H - 7, -3]], false), r.d, 1.7, 0.85, 0.7); line(cut([[15, w + 8], [17, 60, -2], [16 + e(5), H, -2]], false), r.d, 1.6, 0.8, 0.6); } });
      cel(cut([[-38, -14], [-14, -24, -1], [-10, -8, 0], [-34, 3, 0]]), r, { sh: 4, hl: 2, line: 1.6 }); cel(cut([[B.hiF - 6, -16], [B.hiF + 11, -8], [B.hiF + 11, 8], [B.hiF - 6, 0]]), fr, { sh: 3, line: 1.5 });
      const body = spl([[-14, y - 12], [a * 0.74, y - 11], [a - 3, y + 8], [a - 5, y + 48], [B.waN - 9, w], [B.waN - 9, w + 12, 1], [B.waF + 9, w + 11, 1], [B.waF + 8, w], [b + 2, y + 52], [b + 4, y + 10], [b * 0.74, y - 6], [22, y - 9]]); TORSO = [body];
      cel(body, r, { sh: 15, dsh: 7, hl: 6, line: 2.1, in: () => { if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.78, r.l); F(a + 2, y + 48, a + 34, y + 70, 9, 10); F(a, y + 76, a + 28, y + 94, 7, 8); F(b, y + 60, 32, y + 82, -8, -9); F(B.waN - 6, w - 18, -8, w - 2, 7, 8); F(B.waF + 6, w - 16, 24, w - 3, -6, -7); } line(cut([[31, y + 14], [22, y + 60, -3], [21, w + 12, -1]], false), r.ink, 1.9, 0.95, 0.8); line(cut([[a - 2, y + 26], [a + 26, y + 34, -3], [-8, y + 30, -2]], false), r.d, 1.8, 0.85, 0.7); } });
      for (const [L, k] of [[[[-18, y - 12], [-36, y + 12, 2], [-22, y + 22, 0], [-28, y + 32, 0], [21, y + 66, 4], [14, y + 34, 0], [0, y + 4, 0]], 1], [[[32, y - 10], [44, y + 10, -2], [34, y + 18, 0], [38, y + 27, 0], [22, y + 66, -3], [24, y + 30, 0], [27, y + 4, 0]], 0]]) cel(cut(L), k ? { ...r, b: mixc(r.b, "#8fa0d0", 0.2) } : fr, { sh: 6, dsh: 3, hl: 3, line: 1.8 });
      for (const [x, yy] of [[8, y + 84], [32, y + 82], [9, w + 34], [30, w + 33], [8, 6]]) cel(circP(x, yy, 4.4), bt, { sh: 1.6, hl: 1.2, line: 1.5 });
      cel(cut([[B.waN - 10, w + 2], [B.waF + 10, w, -5], [B.waF + 11, w + 16, 0], [B.waN - 11, w + 19, 6]]), be, { sh: 5, hl: 3, line: 1.7 }); cel(cut([[8, w - 1], [28, w - 2], [28, w + 19], [8, w + 20]]), T.steel, { sh: 4, hl: 2, line: 1.6 }); g.fillStyle = be.d; g.fillRect(13, w + 4, 11, 10); cel(cut([[26, w + 5], [33, w + 5], [40 + e(4), w + 48, 3], [28 + e(4), w + 50]]), be, { sh: 4, line: 1.6 });
    },
    umbrellaFront: (c, B, t, br, sw) => {
      const r = c.top.r, k = c.top.scarf, y = B.shY - br; cel(spl([[-30, y - 2], [-29, y - 24], [-8, y - 23], [12, y - 16], [30, y - 21], [38, y - 8], [34, y + 9], [12, y + 15], [-14, y + 12]]), k, { sh: 8, dsh: 4, hl: 4, line: 1.9, in: () => { crease(-26, y - 12, 32, y - 6, 4, 9, k.d, 0.7, k.h); crease(-22, y + 2, 26, y + 6, 4, 6, k.d, 0.6, k.h); } });
      cel(cut([[-2, y + 8], [16, y + 8], [20 + sw(2, 1), y + 58, 2], [2 + sw(2, 1), y + 60]]), k, { sh: 6, dsh: 3, hl: 3, line: 1.8, in: () => { for (const d of [40, 46]) line(seg(-2, y + d, 24, y + d - 1), "#5b7cc4", 2.4, 1, 0.8); } }); cel(cut([[-32, y + 8], [-38, y - 24, 4], [-24, y - 34, 1], [-20, y - 12, -3], [-14, y + 12, -3]]), { ...r, b: mixc(r.b, "#8fa0d0", 0.2) }, { sh: 6, dsh: 3, hl: 3, line: 1.9 }); cel(cut([[42, y + 7], [46, y - 20, -3], [37, y - 28, 0], [33, y - 8, 2], [30, y + 10, 2]]), { ...r, b: mixc(r.b, r.s, 0.36) }, { sh: 5, line: 1.8 });
    },
  });
  Object.assign(CAST, {
    umbrella: {
      name: "ПРОХОЖИЙ", size: 1.0, pose0: "umbrella", hold0: "umbrella", B: { ...BUILD.lean, shN: -61, shF: 50, shY: -204, neckW: 11, head: [12, -276], aw: [23, 19, 14.5], lw: [30, 22, 16] }, skin: SKIN("#e3bba8", { s: mixc("#e3bba8", "#7a4270", 0.36) }), seed: 82, nonose: 1, hair2: "umbrella", hair: { style: "none", r: ramp("#3a4166") },
      eyes: { iris: "#6f8fb8", shape: "narrow", size: 0.96, tilt: -0.14 }, brows: { thick: 0.95, c: "#2a3052", y: -9 }, wear: [{ k: "umbrella_glasses", ky: 4, kq: 3.1 }],
      face2: (c, E, t, o) => {
        const sk = c.skin, Y = o.Y, Q = o.Q, j = o.jaw;
        skull(c, o, [[-31, -32], [8, -43], [31, -30], [36, -9], [33, 2], [35.6, 13], [33.4, 28], [29.4, 43], [22, 57], [12, 60], [2, 56], [-17, 40], [-30, 24], [-34.5, 10], [-35, 0]], () => { at(Y * 3.6, Q * 2.6, 0, () => { crease(-22, 14, -4, 42 + j, 4, 6, sk.s, 0.8); if (S < 0.3) return; line(seg(-7, 19, 8, 19.4, 0, 3), sk.s, 1.8, 0.95, 0.6); line(seg(21, 19, 32, 18.6, 0, 2.6), sk.s, 1.6, 0.95, 0.6); line(seg(15, 29, 7, 40 + j, -3, 0), sk.s, 1.8, 0.9, 0.6); line(seg(10, 52 + j, 20, 52 + j, 0, 2), sk.s, 1.6, 0.8, 0.6); line(seg(-8, -21, 22, -22, 0, -2), sk.s, 1.5, 0.7, 0.6); }); });
        ear(sk, { yaw: Y, pitch: Q }, 1.24); nose(sk, Y, Q, [[25, 4], [30, 11], [32, 17], [37.6, 25], [35, 30], [29, 30.4], [24, 28.4]], [[19.6, 23], [18, 27], [20.6, 29.6]], [[23, 7], [30, 15], [37, 25], [33, 30.6], [21, 29.6], [24, 21]], [29, 23.4, 2, 2.4]);
      },
      top: { k: "umbrella", hem: 184, r: ramp("#61709a", { sh: "#171850", sk: 0.42, dk: 0.62 }), belt: ramp("#3a3f66"), scarf: ramp("#cbd6ee", { sh: "#3b478e", sk: 0.34 }), steel: ramp("#b4c2da", { sh: "#23285e" }), cuff: ramp("#55638d", { sh: "#171850" }), loose: 1.24,
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.6 * k);
          cel(cut([[B.waN - 6, w + 4], [B.hiN - 13, 20, 3], [B.hiN - 34 + e(1), H, 3], [-3 + e(2), H + 11, -4], [B.hiF * 0.5 + e(4), H + 10, -3], [B.hiF + 33 + e(3), H - 2, -3], [B.hiF + 14, 20, 3], [B.waF + 6, w + 4, 3]]), r, { sh: 17, dsh: 8, hl: 6, line: 2.1, in: () => { crease(B.hiN + 4, 4, B.hiN - 12 + e(1), H + 2, 7, 11, r.d, 0.8, r.l); crease(B.hiF - 4, 4, B.hiF + 11 + e(3), H + 2, -7, -11, r.d, 0.8, r.l); line(seg(0, 30, -1 + e(2), H + 11), r.ink, 2, 0.95, 0.8); crease(2, 32, 4 + e(2), H + 11, 3, 7, r.d, 0.8); } });
          const p = cut([[-13, y - 16], [a - 1, y - 2, -6], [a - 4, y + 44, -3], [B.waN - 11, w + 2, 5], [B.waN - 11, w + 13, 0], [B.waF + 11, w + 13, 0], [B.waF + 11, w + 2, 0], [b + 5, y + 44, 5], [b + 2, y - 2, -3], [15, y - 16, -6]]); TORSO = [p];
          cel(p, r, { sh: 14, dsh: 6, hl: 5, line: 2, in: () => { for (const z of [[a + 6, y + 62, -10, y + 84, 8, 9], [b - 6, y + 62, 12, y + 84, -8, -9], [B.waN - 4, w - 16, -6, w - 2, 6, 7], [B.waF + 4, w - 16, 8, w - 2, -6, -7]]) crease(...z, r.d, 0.75, r.l); line(cut([[a - 2, y + 46], [0, y + 62, -5], [b + 3, y + 46, -5]], false), r.ink, 2, 0.95, 0.8); line(cut([[a - 2, y + 49], [0, y + 65, -5], [b + 3, y + 49, -5]], false), r.l, 1.2, 0.7, 0.6); } });
          cel(cut([[B.waN - 12, w + 2], [B.waF + 12, w, -4], [B.waF + 13, w + 16, 0], [B.waN - 13, w + 18, 5]]), T.belt, { sh: 5, hl: 3, line: 1.7 }); cel(cut([[-36, y - 1], [-32, y - 32, 4], [0, y - 26, -5], [32, y - 32, -5], [36, y - 1, 4], [0, y + 12, 7]]), { ...r, b: mixc(r.b, "#8fa0d0", 0.2) }, { sh: 7, dsh: 3, hl: 3, line: 1.9 });
        } },
      bottom: { r: ramp("#333b5e") }, shoes: { k: "shoe", r: ramp("#1f2340"), sole: ramp("#0c0e20"), sock: ramp("#2a3154") }, temper: { hr: [3.6, 0.5, 0.1], hp: [3.8, 0.55, 0], cr: [4.0, 0.6, 0.1], yh: [5.4, 0.62, 0] },
    },
  });

  // ================= THE WAITER of the dearest restaurant: his nose is higher than the guests
  const TSK = SKIN("#efcdbd", { s: mixc("#efcdbd", "#7d4a7c", 0.33) });
  Object.assign(HAIR2, {
    waiter: {
      pal: { out: "#080a18", line: "#0d1022", deep: "#141933", dark: "#1c2342", base: "#263056", mid: "#40508a", hi: "#7f95cf", spec: "#dfe8fb" },
      cap: [[33, -24], [36, -36], [25, -48], [5, -53], [-18, -54], [-39, -46], [-49, -28], [-50, -5], [-45, 13], [-39, 15], [-35, 4], [-33, -9], [-26, -21], [-10, -31], [8, -39], [14, -39], [24, -31]],
      locks: {
        back: [{ p: [[-42, -4], [-49, 4], [-48, 12], [-45, 20]], w: 15, b: 0.4 }], side: [{ p: [[-31, -14], [-36, -3], [-35, 7], [-37, 16]], w: 8, b: 0.4, h: 0.6 }],
        crown: [{ p: [[9, -49], [-16, -57], [-42, -46], [-53, -14]], w: 19, b: 0.4, h: 1 }, { p: [[10, -46], [-12, -50], [-36, -37], [-49, -5]], w: 21, b: 0.4, h: 1 }, { p: [[10, -42], [-10, -41], [-30, -26], [-41, 0]], w: 19, b: 0.4, h: 1 }, { p: [[12, -49], [26, -52], [37, -41], [38, -21]], w: 14, b: -0.4, h: 1 }, { p: [[12, -44], [24, -44], [32, -33], [34, -19]], w: 13, b: -0.4, h: 0.9 }],
      },
      loose: { crown: 0.2, back: 0.3, side: 0.3 },
      behind(c, H_, N, q, hsw) { cel(spl([[-41, -4], [-48, -7], [-51, 4], [-46, 17], [-39, 15]]), c.skin, { sh: 4, line: 1.4 }); backMass(H_, N, hsw, { len: 22, w: 18, out: 0.95, sway: 0.12, side: 0, low: [[36, 8], [24, 21], [-3, 26], [-31, 21], [-42, 8]] }); },
    },
  });
  WEAR.waiter_mous = (c, w, t, sw, o) => { const j = (o.talk ? o.talk.o : 0) * 1.6, m = "#151a34"; g.fillStyle = m; g.fill(spl([[23, 31 + j, 1], [14, 31.6 + j], [6, 33.4 + j], [0, 31 + j], [-1.6, 25.4 + j], [1.4, 24.6 + j, 1], [2.6, 29 + j], [7, 30.4 + j], [14, 28.6 + j], [22, 28.4 + j, 1]])); g.fill(spl([[24.6, 31 + j, 1], [30, 31.4 + j], [34.6, 32 + j], [38, 28.6 + j], [38, 24.6 + j], [36, 24.6 + j, 1], [35.2, 28 + j], [32, 29.2 + j], [28, 28.4 + j], [24.4, 28.4 + j, 1]])); };
  // a silver tray under a big silver bell; hold "tray_waiter", pose "tray"
  HOLD.tray_waiter = (w, an, t, o) => at(w[0] + 2, w[1] - 7, Math.sin(t * 1.3) * 0.012, () => {
    const m = ramp("#c3cfe6", { sh: "#232864", sk: 0.44, dk: 0.66 }); cel(cut([[-74, -4], [0, -12, 6], [74, -4, 6], [64, 5, 3], [0, 10, 5], [-64, 5, 5]]), m, { sh: 5, hl: 3, line: 2 }); const d = new Path2D(); d.moveTo(-54, -8); d.bezierCurveTo(-54, -70, -28, -84, 0, -84); d.bezierCurveTo(28, -84, 54, -70, 54, -8); d.quadraticCurveTo(0, 2, -54, -8); cel(d, m, { sh: 14, dsh: 6, hl: 8, line: 2.2, in: () => { const x = LX * FLIP > 0 ? 22 : -22; g.fillStyle = "rgba(255,255,255,.75)"; g.fill(spl([[x - 8, -22], [x - 6, -52], [x + 4, -66], [x + 5, -50], [x + 1, -20]])); line(cut([[-54, -17], [0, -8, -5], [54, -17, -5]], false), m.d, 2, 0.9, 0.8); } }); cel(circP(0, -89, 7), m, { sh: 3, hl: 2, line: 1.8 });
  });
  Object.assign(ARMS, { towelF: { a: "chest", p: [-2, 92, 50], e: [1, 0.55, 0], t: "fist", d: [-0.94, -0.06, 0.12], m: [-0.1, 0.25, -0.96], z: "front" }, trayN: A_([-44, 6, 100], [-0.9, 1, 0], "flat", [-0.62, -0.06, 0.78], [0.05, -0.97, 0.2]) });
  Object.assign(P2, { waiter: pz("backHandN", "towelF", { ...LGS.stand, cr: -0.06, hr: -0.05, hp: -0.35 }), waiter_out: pz("pointN", "towelF", { ...LGS.wide, cr: -0.03, hr: -0.04, hp: -0.3 }), tray: pz("trayN", "towelF", { ...LGS.stand, cr: -0.05, hr: -0.05, hp: -0.3 }) });
  Object.assign(TOP, {
    waiter: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, v = T.vest, A = T.apron, si = T.steel, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.2 * k);
      const body = spl([[-15, y - 12], [a * 0.72, y - 10], [a + 1, y + 7], [a, y + 46], [B.waN - 5, w], [B.hiN - 6, 4], [B.hiN - 6, 20, 1], [B.hiF + 6, 18, 1], [B.hiF + 6, 4], [B.waF + 4, w], [b, y + 46], [b + 1, y + 6], [b * 0.72, y - 9], [24, y - 11]]); TORSO = [body]; cel(body, r, { sh: 12, dsh: 6, hl: 5, line: 1.9, in: () => { if (S > 0.2) { crease(a + 4, y + 42, a + 26, y + 56, 6, 7, r.d, 0.7, r.h); crease(b - 2, y + 44, b - 14, y + 56, -5, -6, r.d, 0.7); line(seg(10, y + 12, 11, y + 74), r.d, 1.6, 0.85, 0.7); for (const yy of [y + 28, y + 48]) { g.fillStyle = r.d; g.fill(circP(14, yy, 2)); } } } });
      // the long apron: from the waist to the shins
      cel(cut([[B.waN - 2, w + 6], [B.waF + 4, w + 4, 0], [B.hiF + 8, 6, 3], [B.hiF + 15 + e(3), H - 4, 2], [6 + e(2), H + 9, 5], [B.hiN - 9 + e(1), H, 5], [B.hiN - 4, 6, 2]]), A, { sh: 14, dsh: 6, hl: 5, line: 2, in: () => { if (S > 0.2) for (const z of [[B.hiN + 12, 14, B.hiN + 3 + e(1), H + 2, 5, 10], [2, 70, 0 + e(2), H + 8, 4, 9], [B.hiF - 8, 14, B.hiF + 2 + e(3), H - 2, -5, -10]]) crease(...z, A.d, 0.7, A.h); line(cut([[B.hiN - 7 + e(1), H - 10], [6 + e(2), H - 1, -5], [B.hiF + 13 + e(3), H - 14, -5]], false), A.d, 1.6, 0.8, 0.6); } });
      // the vest
      const ve = cut([[a * 0.66, y - 6], [a * 0.36, y - 11, 0], [-8, y + 26, 3], [12, y + 72, 3], [22, y + 30, 3], [b * 0.66, y - 10, 2], [b * 0.82, y - 3, 0], [b * 0.70, y + 40, 6], [B.waF + 5, w - 4, -3], [B.waF + 7, w + 20, 0], [24, w + 22, 0], [15, w + 40, 0], [6, w + 24, 0], [-6, w + 44, 0], [B.waN - 9, w + 26, 2], [B.waN - 6, w - 2, 0], [a * 0.74, y + 42, -4]]);
      cel(ve, v, { sh: 11, dsh: 5, hl: 5, line: 2, in: () => { if (S > 0.2) { crease(a + 10, y + 60, -8, y + 84, 7, 8, v.d, 0.8, v.l); crease(B.waN - 2, w - 14, 0, w - 4, 6, 7, v.d, 0.8, v.l); crease(B.waF + 2, w - 14, 18, w - 5, -5, -6, v.d, 0.8, v.l); } line(cut([[12, y + 72], [9, w + 24, -1]], false), v.ink, 1.8, 0.95, 0.8); line(cut([[a * 0.40, y - 6], [-4, y + 28, 3], [12, y + 78, 3]], false), v.l, 1.5, 0.7, 0.6); cel(cut([[-34, w - 2], [-14, w - 5], [-13, w + 2], [-34, w + 5]]), v, { sh: 2, line: 1.3 }); } });
      for (const yy of [y + 84, y + 101, w + 3, w + 18]) cel(circP(5, yy, 3.4), si, { sh: 1.4, hl: 1, line: 1.3 });
    },
    waiterFront: (c, B, t, br) => {
      const T = c.top, r = T.r, v = T.bow, y = B.shY - br; cel(cut([[-19, y + 1], [-17, y - 22, 2], [4, y - 20, 3], [8, y - 6, 0], [2, y + 4, 0]]), r, { sh: 5, dsh: 2, hl: 2, line: 1.7 }); cel(cut([[31, y - 1], [30, y - 20, -2], [14, y - 19, -2], [12, y - 6, 0], [18, y + 4, 0]]), { ...r, b: mixc(r.b, r.s, 0.28) }, { sh: 4, line: 1.6 });
      for (const [k, w_] of [[-1, 21], [1, 17]]) cel(spl([[9, y + 2, 1], [9 + k * w_ * 0.6, y - 9], [9 + k * w_, y - 9, 1], [9 + k * (w_ - 2), y + 2], [9 + k * w_, y + 13, 1], [9 + k * w_ * 0.6, y + 12]]), v, { sh: 4, dsh: 2, hl: 2, line: 1.7 }); cel(spl([[4, y - 4], [13, y - 5], [14, y + 7], [4, y + 8]]), v, { sh: 3, hl: 1.6, line: 1.6 });
    },
  });
  Object.assign(CAST, {
    waiter: {
      name: "ОФИЦИАНТ", size: 1.06, pose0: "waiter", B: { ...BUILD.lean, shN: -53, shF: 43, shY: -212, waN: -30, waF: 27, waY: -90, hiN: -35, hiF: 32, neckW: 11.5, head: [6, -287], th: 180, sn: 174, up: 124, fo: 110, aw: [19, 16, 12.5], lw: [28, 21, 14.5], hs: 0.96 }, skin: TSK, seed: 88, nonose: 1, hair2: "waiter", hair: { style: "none", r: ramp("#263056") }, glove: ramp("#e4ebf9", { sh: "#3b478e", sk: 0.32, dk: 0.54 }),
      eyes: { iris: "#6a7fae", shape: "narrow", size: 0.98, tilt: 0.02 }, brows: { thick: 0.75, c: "#1c2342", y: -12.5 }, wear: [{ k: "waiter_mous", ky: 4.4, kq: 3.4 }],
      face2: (c, E, t, o) => {
        const sk = c.skin, Y = o.Y, Q = o.Q, j = o.jaw; if (!E.arc && (E.open ?? 0.86) < 1) { E.open = (E.open ?? 0.86) * 0.66; E.look = [E.look?.[0] || 0, (E.look?.[1] || 0) + 0.25]; }
        skull(c, o, [[-31, -32], [8, -43], [31, -30], [35.4, -9], [32, 2], [34.4, 13], [31.6, 28], [27, 45], [20.6, 59], [12, 62.5], [3, 59], [-14, 43], [-28, 26], [-34, 11], [-35, 0]], () => { at(Y * 3.6, Q * 2.6, 0, () => { crease(-24, 13, -4, 45 + j, 4, 8, sk.s, 0.9); if (S < 0.3) return; line(seg(-10, 0.6, 11, 0.2, 0, -3.4), sk.s, 2.2, 0.9, 0.7); line(seg(19, 0.4, 34, 0.4, 0, -2.8), sk.s, 2, 0.9, 0.7); line(seg(16, 27, 9, 38 + j, -3, 0), sk.s, 1.7, 0.9, 0.6); line(seg(9, 53 + j, 19, 53 + j, 0, 2), sk.s, 1.6, 0.8, 0.6); }); });
        ear(sk, { yaw: Y, pitch: Q }, 0.96); nose(sk, Y, Q, [[28.4, 9], [31.6, 12], [35.4, 15.6], [40.6, 18.6], [38.4, 24.6], [29.4, 26.6], [24, 25]], [[20, 20.6], [18.6, 24], [21, 26]], [[26, 11], [32, 13], [39.6, 19], [36, 25.6], [21, 26], [25, 19]], [31.6, 18.4, 1.8, 2.6]);
      },
      top: { k: "waiter", hem: 246, r: ramp("#e6edfb", { sh: "#3b478e", sk: 0.32, dk: 0.54 }), vest: ramp("#2d3468", { sh: "#0c0a34" }), apron: ramp("#dfe7f7", { sh: "#3b478e", sk: 0.33, dk: 0.55 }), bow: ramp("#1b2044"), steel: ramp("#b4c2da", { sh: "#23285e" }), cuff: ramp("#e6edfb", { sh: "#3b478e", sk: 0.32 }), loose: 1.2,
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, v = T.vest, A = T.apron, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 2.2 * k);
          for (const [x0, x1, x2, k, wd] of [[B.waN - 6, B.hiN - 8, B.hiN - 15, 1, 26], [B.waF + 7, B.hiF + 9, B.hiF + 17, 3, -24]]) cel(cut([[x0, w + 6], [x1, 0, 2], [x2 + e(k), H, 2], [x2 + wd + e(k), H + 7, -2], [x1 + wd * 0.9, 0, 1], [x0 + wd * 0.8, w + 6, 1]]), A, { sh: 7, dsh: 3, line: 1.9 });
          const p = cut([[-12, y - 15], [a - 1, y - 1, -6], [a - 3, y + 46, -3], [B.waN - 7, w, 5], [B.hiN - 7, 6, -2], [0, 12, 3], [B.hiF + 8, 4, 3], [B.waF + 7, w, -2], [b + 4, y + 46, 5], [b + 1, y - 1, -3], [14, y - 15, -6]]); TORSO = [p]; cel(p, r, { sh: 12, dsh: 6, hl: 5, line: 1.9 });
          cel(cut([[-22, y - 10], [a * 0.72, y - 3, -2], [a * 0.72, y + 40, -5], [B.waN - 8, w - 2, 4], [B.waN - 10, w + 26, 0], [0, w + 34, 4], [B.waF + 10, w + 24, 4], [B.waF + 8, w - 2, 0], [b * 0.76, y + 40, 4], [b * 0.76, y - 3, -5], [22, y - 10, -2], [0, y - 2, 4]]), v, { sh: 12, dsh: 5, hl: 5, line: 2, in: () => { for (const z of [[a + 12, y + 50, -8, y + 78, 7, 8], [b - 10, y + 50, 10, y + 78, -7, -8]]) crease(...z, v.d, 0.8, v.l); line(seg(0, y + 2, 0, w + 34), v.d, 1.8, 0.85, 0.7); line(cut([[B.waN - 6, w - 10], [0, w - 6, 3], [B.waF + 6, w - 10, 3]], false), v.ink, 5, 0.9, 1); cel(cut([[-7, w - 14], [7, w - 14], [7, w + 1], [-7, w + 1]]), T.steel, { sh: 2, line: 1.4 }); } });
          line(cut([[B.waN - 9, w + 24], [B.waF + 9, w + 22, -5]], false), A.ink, 11, 1, 1.2); line(cut([[B.waN - 9, w + 24], [B.waF + 9, w + 22, -5]], false), A.b, 7.6, 1, 1); for (const k of [-1, 1]) { cel(cut([[k * 2, w + 26], [k * 9 + e(4), w + 92, k * 3], [k * 20 + e(4), w + 90, 0], [k * 8, w + 25, k * -3]]), A, { sh: 4, line: 1.7 }); cel(spl([[0, w + 24], [k * 13, w + 11], [k * 28, w + 15], [k * 26, w + 30], [k * 12, w + 33]]), A, { sh: 5, dsh: 2, line: 1.8 }); } cel(circP(0, w + 24, 6), A, { sh: 2, line: 1.6 });
          cel(cut([[-25, y - 4], [-21, y - 21, 3], [0, y - 15, -4], [21, y - 21, -4], [25, y - 4, 3], [0, y + 5, 5]]), r, { sh: 5, dsh: 2, hl: 2, line: 1.7 });
        } },
      // the towel hangs over the far forearm while it is held across
      armItem: (c, z) => {
        if (z.near) return; const k = c.top.apron, m = z.near ? k : far_(k), F = z.F, a = F.at(0.26, 0), b = F.at(0.74, 0), flat = clamp((Math.abs(b[0] - a[0]) - 6) / 24); if (flat < 0.2) return; const L = a[0] < b[0] ? [a, b] : [b, a], up = 12, dn = 64 * flat + 8, sw = Math.sin(HA_.o.t * 1.6) * 1.6 + (HA_.q.hem || 0) * 10;
        cel(cut([[L[0][0] - 3, L[0][1] - up], [L[1][0] + 3, L[1][1] - up, 3], [L[1][0] + 5 + sw, L[1][1] + dn - 10, 2], [L[0][0] - 1 + sw, L[0][1] + dn, 2]]), m, { sh: 6, dsh: 3, hl: 3, line: 1.9, in: () => { crease((L[0][0] + L[1][0]) / 2, L[0][1] - 6, (L[0][0] + L[1][0]) / 2 + sw, L[0][1] + dn - 4, 3, 6, m.d, 0.7, m.h); line(seg(L[0][0] - 2 + sw, L[0][1] + dn - 10, L[1][0] + 5 + sw, L[1][1] + dn - 20), "#6f9ad8", 3, 1, 0.8); } });
      },
      bottom: { r: ramp("#242a4e") }, shoes: { k: "shoe", r: ramp("#171a34"), sole: ramp("#0c0e20"), sock: ramp("#1f2546") }, temper: { cr: [3.8, 0.8, 0], tp: [4.2, 0.85, 0], hr: [3.0, 0.8, 0], hp: [3.0, 0.85, 0], yh: [4.4, 0.85, 0] },
    },
  });

  // ================= THE GUIDE with a little flag, THE CHILD with a plush hammer
  const GSK = SKIN("#f5d2c2", { s: mixc("#f5d2c2", "#94508a", 0.30) }), SKY = ramp("#6cb1ea", { sh: "#1a2a78", sk: 0.40, dk: 0.62 }), WHT = ramp("#e6eefb", { sh: "#3b478e", sk: 0.32, dk: 0.54 });
  // the cap of the uniform lies on the hair a little to one side; back: seen from behind
  const guideCap = (back) => { const p = back ? cut([[-37, -36], [-31, -58, 5], [24, -61, 9], [33, -38, 5], [0, -33, 4]]) : cut([[-38, -45], [-22, -65, 6], [24, -66, 7], [35, -47, 6], [22, -42, 2], [-12, -40, 3]]); cel(p, SKY, { sh: 8, dsh: 3, hl: 5, line: 2 }); const b = back ? [[-37, -37], [0, -34, -4], [33, -39, -4]] : [[-37, -46], [-10, -41, -3], [22, -43, -2], [35, -48, -1]]; line(cut(b, false), WHT.ink, 7.4, 1, 1.2); line(cut(b, false), WHT.b, 4.4, 1, 1); if (!back) at(17, -53, 0.06, () => { cel(circP(0, 0, 6.6), ramp("#b9c8e4", { sh: "#23285e" }), { sh: 2.4, hl: 1.6, line: 1.5 }); g.fillStyle = "#23306e"; g.fillRect(-3.8, -3.4, 7.6, 3.2); g.fillRect(-1.1, -0.6, 2.2, 4.4); }); };
  Object.assign(HAIR2, {
    guide: {
      pal: { out: "#1f0f26", line: "#2c1634", deep: "#43224a", dark: "#582f5c", base: "#734270", mid: "#97618e", hi: "#cb9cbf", spec: "#f7e2f0" },
      cap: [[34, -21], [37, -36], [26, -50], [4, -57], [-19, -57], [-41, -47], [-52, -27], [-52, -4], [-47, 10], [-41, 12], [-37.5, 3], [-36, -6], [-33.5, -14], [-29, -21.5], [-22, -28], [-13, -32.5], [-3, -34.6], [8, -34.4], [18, -31.6], [26, -26.6]],
      locks: {
        tail: [{ p: [[-45, -30], [-76, -38], [-96, -8], [-84, 34]], w: 27, b: 0.6, h: 0.8 }, { p: [[-45, -26], [-70, -26], [-82, 6], [-101, 38]], w: 24, b: 0.5, h: 0.4 }, { p: [[-43, -23], [-60, -14], [-66, 16], [-72, 50]], w: 22, b: 0.5, h: 0.6 }],
        crown: [{ p: [[26, -47], [10, -59], [-16, -60], [-47, -40]], w: 21, b: 0.5, h: 0.9 }, { p: [[12, -50], [-6, -56], [-32, -51], [-54, -27]], w: 23, b: 0.5, h: 1 }, { p: [[-6, -50], [-24, -48], [-43, -35], [-55, -10]], w: 21, b: 0.5, h: 1 }, { p: [[-18, -46], [-34, -40], [-47, -22], [-51, 6]], w: 17, b: 0.5, h: 0.8 }],
        side: [{ p: [[-38, -32], [-43, -12], [-35, 8], [-39, 31]], w: 12, b: 0.6, h: 0.7 }, { p: [[-42, -26], [-47, -2], [-41, 16], [-48, 34]], w: 9, b: 0.5, h: 0.4 }],
        bangs: [{ p: [[-15, -46], [-31, -38], [-36, -22], [-33, -3]], w: 17, b: 0.6, h: 0.7 }, { p: [[-17, -46], [10, -48], [30, -34], [37, -7]], w: 21, b: -0.5, h: 0.9 }, { p: [[-18, -45], [4, -40], [18, -27], [22, -6]], w: 21, b: -0.5, h: 1 }, { p: [[-18, -43], [-6, -34], [3, -24], [5, -11]], w: 13, b: -0.4, h: 0.6 }],
      },
      loose: { tail: 1.15, side: 1.0, bangs: 0.7 },
      tie(H_, N) { at(-47, -27, -0.5, () => { cel(spl([[-6, -11], [6, -11], [7, 11], [-6, 11]]), WHT, { sh: 4, hl: 2, line: 1.6 }); }); },
      front(H_, N, f, strap) { hair2front(plain(H_), N, f, strap); at(f.yaw * 1.3, f.pitch * 0.6, 0, () => guideCap(0)); },
      behind(c, H_, N, q, hsw) {
        const P_ = H_.pal, s = hsw(1); backMass(H_, { ...N, back: null }, hsw, { len: 24, w: 21, out: 0.96, sway: 0.2, side: 0, low: [[37, 8], [25, 22], [-3, 27], [-31, 22], [-43, 8]] }); guideCap(1);
        layerOf([stat([[-10, -26], [-30, -14], [-34, 18], [-22, 52]], 25, 0.5, 0.6, s * 1.3), stat([[4, -26], [24, -14], [28, 16], [17, 48]], 25, -0.5, 0.6, s * 1.3), stat([[-3, -28], [-6, -4], [-2, 28], [-8, 66]], 28, 0.4, 0.9, s * 1.5)], P_, 0, 0.8); cel(spl([[-14, -33], [-3, -37], [9, -33], [9, -23], [-3, -20], [-14, -23]]), WHT, { sh: 5, hl: 2, line: 1.7 });
      },
    },
    child: {
      pal: { out: "#120c22", line: "#1c1230", deep: "#2c1f42", dark: "#3b2c55", base: "#4f3d6c", mid: "#6f5a8f", hi: "#a792c6", spec: "#ebe2f8" },
      cap: [[35, -20], [38, -36], [26, -51], [4, -58], [-20, -58], [-42, -48], [-53, -27], [-53, -3], [-49, 9], [-42.5, 12], [-38.5, 4], [-37, -5], [-34.5, -14], [-28, -22], [-18, -27], [-6, -29.4], [6, -30], [18, -28.6], [28, -25]],
      locks: {
        back: [{ p: [[-45, -6], [-55, 4], [-53, 13], [-59, 22]], w: 16, b: 0.5 }, { p: [[-40, 3], [-48, 13], [-45, 21], [-49, 29]], w: 14, b: 0.5 }],
        crown: [{ p: [[-20, -51], [-28, -64], [-41, -69], [-55, -60]], w: 13, b: 0.5, h: 0.5 }, { p: [[-13, -53], [-19, -70], [-14, -83], [0, -88]], w: 14, b: -0.5, h: 0.7 }, { p: [[-7, -53], [0, -66], [11, -71], [24, -66]], w: 12, b: -0.5, h: 0.5 }, { p: [[-14, -52], [-36, -53], [-54, -36], [-60, -11]], w: 24, b: 0.5, h: 0.9 }, { p: [[-14, -49], [-33, -42], [-47, -24], [-54, 0]], w: 25, b: 0.5, h: 1 }, { p: [[-10, -53], [12, -61], [34, -49], [41, -24]], w: 22, b: -0.5, h: 0.9 }],
        side: [{ p: [[-40, -24], [-45, -10], [-40, 3], [-43, 15]], w: 12, b: 0.5, h: 0.5 }],
        bangs: [{ p: [[-16, -47], [-33, -37], [-39, -21], [-35, -3]], w: 16, b: 0.5, h: 0.7 }, { p: [[-15, -49], [-26, -37], [-26, -21], [-18, -6]], w: 17, b: 0.4, h: 0.9 }, { p: [[-8, -52], [24, -47], [34, -32], [35, -13]], w: 18, b: -0.4, h: 0.7 }, { p: [[-10, -51], [10, -43], [18, -29], [21, -8]], w: 19, b: -0.4, h: 0.9 }, { p: [[-13, -50], [-5, -40], [-3, -25], [5, -12]], w: 18, b: -0.4, h: 1 }],
      },
      loose: { crown: 0.8, bangs: 0.6 },
      behind(c, H_, N, q, hsw) { const P_ = H_.pal, s = hsw(1); layerOf([stat([[8, -47], [17, -60], [30, -64], [44, -53]], 13, -0.5, 0.5, s * 1.5), stat([[1, -48], [6, -67], [1, -80], [-13, -86]], 14, 0.5, 0.7, s * 1.5), stat([[-6, -48], [-12, -60], [-22, -65], [-32, -62]], 10, 0.5, 0.5, s * 1.5)], P_, 0, 0.6); backMass(H_, N, hsw, { len: 28, w: 21, out: 1.03, sway: 0.5, low: [[37, 8], [24, 20], [-3, 25], [-31, 20], [-43, 8]] }); },
    },
  });
  // the flag of the tour: a cartoon dead man with a long beard. hold "flag_guide", poses "flag", "flag_say"
  const chibi = () => { const w_ = ramp("#f0f4fd", { sh: "#5a63a8", sk: 0.3 }), f_ = ramp("#cfd3f2", { sh: "#4b4a94", sk: 0.3 }); cel(circP(0, -23, 5.6), w_, { sh: 2, line: 1.6 }); cel(spl([[-17, 0], [-19, -10], [-10, -19], [0, -20.6], [10, -19], [19, -10], [17, 0]]), w_, { sh: 3, line: 1.7 }); cel(spl([[-14, -7], [0, -11], [14, -7], [15, 3], [8, 11], [-8, 11], [-15, 3]]), f_, { sh: 3, line: 1.5 }); cel(spl([[-15, 2], [-6, 7], [0, 5], [6, 7], [15, 2], [13, 14], [5, 24], [0, 29, 1], [-5, 24], [-13, 14]]), w_, { sh: 4, line: 1.6 }); for (const x of [-6.4, 6.4]) for (const k of [-1, 1]) line(seg(x - 3, -2 - 3 * k, x + 3, -2 + 3 * k), "#23285e", 2.2, 1, 1); line(seg(-4, 11.6, 4, 11.6, 0, 3), "#23285e", 1.9, 1, 0.9); };
  FOOT2.guide_pump = (r, sole, sh, toe, c) => {
    const a = clamp(sh, -1.1, 1.1), U = (x, y, k = 1) => ftR(x, y, a * k, 0, -2), T = (x, y) => ftR(x, y, -toe, 28, 23), so = c.shoes.sock;
    cel(cut([U(-9, -46), [...U(9, -46), -2], [...U(12, -12, 0.6), 2], [27, 6, 3], [36, 16, 0], [-15, 18, 0], [...U(-13, -4, 0.4), -2]]), so, { sh: 5, line: 1.6 });
    cel(cut([[-18, 12], [-7, 15, 0], [-9, 27, -2], [-17, 27, 0]]), sole, { sh: 3, line: 1.5 }); cel(cut([[-17, -3], [-9, 7, -3], [8, 11, -4], [23, 5, -3], [34, 8, 2], [...T(49, 17), -3], [...T(48, 25), -2], [28, 26], [10, 23, 2], [-6, 17, 1], [-18, 15, 0]]), r, { sh: 6, hl: 3, line: 1.8 });
  };
  HOLD.flag_guide = (w, an, t, o) => at(w[0], w[1], -0.03 + Math.sin(t * 2.1) * 0.02, () => {
    const J = o.fr.J.head, fx = clamp((J.hx - 8 - w[0]) / 34, -1, 1); line(seg(0, 34, 0, -196), STL.ink, 7, 1, 1.4); line(seg(0, 34, 0, -196), STL.b, 4, 1, 1.1); cel(circP(0, -199, 6), STL, { sh: 2.4, hl: 1.6, line: 1.7 }); at(0, -44, 0, () => {
    const n = 8, L = 104, H = 72, up = [], dn = [], y = (u) => Math.sin(t * 5.4 - u * 4.6) * 6.4 * u + u * 5; for (let i = 0; i <= n; i++) { const u = i / n; up.push([-u * L * 0.98, -146 + y(u)]); dn.unshift([-u * L * 0.98, -146 + H + y(u)]); } up[0][2] = 1; up[n][2] = 1; dn[0][2] = 1; dn[n][2] = 1; const p = spl([...up, ...dn]);
    cel(p, SKY, { sh: 7, dsh: 3, hl: 4, line: 2.1, in: () => { const q = spl([...up.map(([x, yy, k]) => [x * 0.88 - 6, yy + 7, k]), ...dn.map(([x, yy, k]) => [x * 0.88 - 6, yy - 7, k])]); g.fillStyle = WHT.b; g.fill(q); g.save(); g.clip(q); for (let i = 1; i < n; i++) { const u = i / n, k = Math.cos(t * 5.4 - u * 4.6); g.fillStyle = k > 0 ? "rgba(60,70,150,.16)" : "rgba(255,255,255,.35)"; g.globalAlpha = Math.abs(k); g.fillRect(-u * L - 7, -160, 14, 110); } g.restore(); } });
    const u = 0.5; at(-u * L * 0.96, -146 + H * 0.5 + y(u) - 1, (y(u - 0.12) - y(u + 0.12)) / (L * 0.24) * 0.9, chibi, 0.96, 0.96);
    }, fx || 0.02, 1);   // the cloth flies away from her face
  });
  Object.assign(ARMS, { flagUpN: A_([-40, -128, 70], [-1, 0.5, 0.1], "grip", [0.42, -0.30, 0.86], [0.86, 0.12, -0.36]), flagN: A_([-34, 0, 104], [-0.9, 1, 0.1], "grip", [0.42, -0.30, 0.86], [0.86, 0.12, -0.36]), hugN: A_([164, 78, 84], [-0.6, 1, 0.2], "cup", [0.86, -0.22, -0.46], [-0.2, 0.05, -0.97]), hugF: A_([48, 130, 40], [1, 0.5, -0.2], "cup", [-0.5, -0.3, 0.6], [-0.3, 0, -0.95]) });
  Object.assign(P2, { flag: pz("flagN", "hangF", { ...LGS.stand, cr: -0.01 }), flag_up: pz("flagUpN", "hangF", { ...LGS.wide, cr: -0.02 }), flag_say: pz("flagN", "openF", { ...LGS.wide, cr: 0, tc: -0.08 }), flag_point: pz("flagN", "pointF", { ...LGS.wide, cr: 0.02 }), hug: pz("hugN", "hugF", { ...LGS.stand, cr: -0.05, hr: 0.03 }) });
  // ---------- the guide
  Object.assign(TOP, {
    guide: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, u = T.under, si = T.steel, fr = { ...r, b: mixc(r.b, r.s, 0.36), l: r.b }, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 1.4 * k), hem = 14, fl = sw(3, 1.2);
      cel(cut([[B.waN - 2, w + 6], [B.waF + 3, w + 4, 0], [B.hiF + 9, 0, 5], [B.hiF + 8 + e(3), H - 3, 2], [0 + e(2), H + 6, 4], [B.hiN - 7 + e(1), H, 4], [B.hiN - 9, 0, 3]]), r, { sh: 13, dsh: 6, hl: 5, line: 2, in: () => { if (S > 0.2) { crease(B.hiN + 6, 30, B.hiN + 4 + e(1), H, 4, 7, r.d, 0.7, r.l); crease(B.hiF - 8, 30, B.hiF - 6 + e(3), H - 3, -4, -7, r.d, 0.7); } line(cut([[B.hiN - 8 + e(1), H - 9], [0 + e(2), H - 3, -4], [B.hiF + 9 + e(3), H - 12, -4]], false), u.b, 4.4, 1, 0.9); } });
      const body = spl([[-13, y - 11], [a * 0.72, y - 9], [a, y + 6], [a - 1, y + 38], [B.waN - 4, w - 4], [B.hiN - 9, -8], [B.hiN - 14 + fl, hem, 1], [-4 + fl, hem + 7], [B.hiF + 13 + fl, hem - 4, 1], [B.hiF + 9, -10], [B.waF + 4, w - 5], [b + 8, y + 62], [b + 11, y + 48], [b + 4, y + 24], [b, y + 5], [b * 0.72, y - 8], [21, y - 10]]); TORSO = [body];
      cel(body, r, { sh: 12, dsh: 6, hl: 5, line: 2, in: () => {
        if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.75, r.l); F(a + 4, y + 40, a + 24, y + 56, 6, 7); F(b + 6, y + 68, b - 10, y + 72, -4, -5); F(B.waN - 2, w - 14, -8, w - 4, 6, 7); F(B.waF + 2, w - 14, 14, w - 5, -5, -6); }
        g.fillStyle = u.b; g.fill(cut([[-13, y - 16], [26, y - 16], [22, y + 10, -2], [11, y + 40, -2], [-4, y + 12, -3]])); g.fillStyle = u.s; g.fill(cut([[10, y - 16], [28, y - 16], [22, y + 10, -2], [11, y + 40, -2], [10, y + 10]]));
        line(cut([[11, y + 38], [10, hem + 8, 2]], false), r.ink, 1.8, 0.95, 0.8); line(cut([[B.hiN - 13 + fl, hem - 6], [-4 + fl, hem + 1, -4], [B.hiF + 13 + fl, hem - 10, -4]], false), u.b, 4, 1, 0.9);
      } });
      for (const [L, k] of [[[[-13, y - 11], [-27, y + 8, 2], [-17, y + 16, 0], [-20, y + 24, 0], [10, y + 46, 3], [5, y + 24, 0], [-3, y + 6, 0]], 1], [[[26, y - 9], [34, y + 9, -2], [26, y + 16, 0], [28, y + 23, 0], [12, y + 46, -3], [16, y + 24, 0], [21, y + 5, 0]], 0]]) cel(cut(L), k ? u : { ...u, b: mixc(u.b, u.s, 0.3) }, { sh: 5, dsh: 2, hl: 2, line: 1.7 });
      for (const [x, yy] of [[1, y + 62], [18, y + 61], [0, y + 84], [17, y + 83], [-1, w + 8], [17, w + 7]]) cel(circP(x, yy, 3.6), si, { sh: 1.4, hl: 1, line: 1.3 }); cel(cut([[-31, y + 40], [-13, y + 39], [-13, y + 50], [-31, y + 51]]), u, { sh: 2, line: 1.4 }); if (S > 0.3) { line(seg(-28, y + 44, -16, y + 43.4), "#4a6fae", 1.5, 0.9, 0.7); line(seg(-28, y + 47.4, -19, y + 47), "#4a6fae", 1.3, 0.8, 0.6); }
    },
    guideFront: (c, B, t, br, sw) => {
      const k = c.top.scarf, y = B.shY - br, m = ramp("#3d6fc8"); cel(spl([[-17, y - 1], [-17, y - 14], [-2, y - 13], [12, y - 9], [25, y - 12], [27, y - 1], [18, y + 8], [-4, y + 9]]), k, { sh: 5, dsh: 2, hl: 2, line: 1.8, in: () => { for (const x of [-12, -2, 8, 18]) line(seg(x, y - 16, x - 4, y + 10), m.b, 3.4, 1, 0.9); } });
      cel(cut([[14, y + 1], [29 + sw(2, 1), y + 24, -2], [18 + sw(2, 1), y + 33, 0], [10, y + 6, -2]]), k, { sh: 4, line: 1.7, in: () => { line(seg(16, y + 14, 27, y + 12), m.b, 3.2, 1, 0.9); line(seg(18, y + 24, 30, y + 20), m.b, 3.2, 1, 0.9); } }); cel(cut([[12, y + 2], [10 + sw(2, 1), y + 30, 2], [-2 + sw(2, 1), y + 27, 0], [7, y + 2, -2]]), k, { sh: 4, line: 1.7, in: () => { line(seg(-2, y + 12, 16, y + 14), m.b, 3.2, 1, 0.9); line(seg(-4, y + 22, 14, y + 24), m.b, 3.2, 1, 0.9); } }); cel(spl([[5, y - 2], [16, y - 3], [18, y + 6], [7, y + 9]]), k, { sh: 3, hl: 2, line: 1.7 });
    },
  });
  Object.assign(CAST, {
    guide: {
      name: "ГИД", fem: 1, size: 0.96, pose0: "flag", hold0: "flag_guide", B: { ...BUILD.slim, shN: -49, shF: 39, shY: -203, waN: -28, waF: 25, waY: -93, hiN: -41, hiF: 37, neckW: 11, head: [8, -274], th: 172, sn: 166, aw: [17.5, 15, 11.5], lw: [29, 20, 10.5], hs: 0.9 }, skin: GSK, seed: 95, jaw: -0.3, hair2: "guide", hair: { style: "none", r: ramp("#734270") }, glove: ramp("#e4ebf9", { sh: "#3b478e", sk: 0.32, dk: 0.54 }),
      eyes: { iris: "#4a9ad8", size: 1.0, tilt: 0.04 }, brows: { thick: 1.0, c: "#4d2a50" }, blush: 0.2,
      top: { k: "guide", hem: 112, r: SKY, under: WHT, scarf: WHT, steel: STL, cuff: WHT, loose: 1.06,
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, u = T.under, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, H = T.hem, e = (i, k = 1) => sw(i, 1.4 * k), hem = 14, fl = sw(3, 1.2);
          cel(cut([[B.waN - 2, w + 6], [B.waF + 3, w + 6, 0], [B.hiF + 12, 0, 5], [B.hiF + 10 + e(3), H - 1, 2], [0 + e(2), H + 5, 3], [B.hiN - 10 + e(1), H, 3], [B.hiN - 12, 0, 2]]), r, { sh: 13, dsh: 6, hl: 5, line: 2, in: () => { line(seg(0, 20, 0 + e(2), H + 5), r.ink, 1.9, 0.95, 0.8); line(cut([[B.hiN - 10 + e(1), H - 8], [0 + e(2), H - 3, -3], [B.hiF + 11 + e(3), H - 9, -3]], false), u.b, 4.4, 1, 0.9); } });
          const p = cut([[-10, y - 14], [a - 1, y - 1, -6], [a - 3, y + 40, -3], [B.waN - 6, w - 4, 5], [B.hiN - 13 + fl, hem, -5], [0 + fl, hem + 6, 3], [B.hiF + 14 + fl, hem - 1, 3], [B.waF + 6, w - 4, -5], [b + 4, y + 40, 5], [b + 1, y - 1, -3], [12, y - 14, -6]]); TORSO = [p];
          cel(p, r, { sh: 13, dsh: 6, hl: 5, line: 2, in: () => { for (const z of [[a + 6, y + 38, -10, y + 60, 7, 8], [b - 6, y + 38, 11, y + 60, -7, -8], [B.waN - 2, w - 14, -6, w - 2, 5, 6], [B.waF + 2, w - 14, 7, w - 2, -5, -6]]) crease(...z, r.d, 0.75, r.l); line(seg(0, y - 4, 0, hem + 6), r.d, 1.6, 0.8, 0.7); line(cut([[B.hiN - 12 + fl, hem - 7], [0 + fl, hem - 1, -3], [B.hiF + 13 + fl, hem - 8, -3]], false), u.b, 4, 1, 0.9); } });
          cel(cut([[-25, y - 3], [-21, y - 17, 3], [0, y - 12, -4], [21, y - 17, -4], [25, y - 3, 3], [0, y + 10, 6]]), u, { sh: 5, dsh: 2, hl: 2, line: 1.8 });
        } },
      bottom: { r: ramp("#d3d9f0", { sh: "#4a4a94", sk: 0.36 }), loose: 0.94, stripe: () => { HA_.nocr = 1; } }, legItem: () => { HA_.nocr = 0; }, shoes: { k: "guide_pump", r: ramp("#3560b8", { sh: "#14124a" }), sole: ramp("#27468e", { sh: "#14124a" }), sock: ramp("#d3d9f0", { sh: "#4a4a94", sk: 0.36 }) },
      temper: { p: [5.4, 0.62, 0.3], cr: [4.6, 0.5, 0.1], tp: [5.0, 0.55, 0], hr: [4.2, 0.45, 0.1], hp: [4.2, 0.5, 0], yh: [6.0, 0.6, 0] },
    },
  });

  // the eye of a child: tall and round, a big iris, no lashes
  const kidEye = (c, E, near) => {
    const f = c.eyes, big = (f.size || 1) * (S < 0.4 ? 1.12 : 1), a = (near ? 11.2 : 8.2) * big, H = 10.4 * big, o = clamp(E.open ?? 0.86, 0, 1.2), inn = near ? 1 : -1, up = H * o, lo = H * 0.74 * (1 - (E.low || 0) * 0.7) * Math.min(1, 0.25 + o), lash = "#1a1228";
    at(0, 0, (E.ang || 0) * inn * 0.8, () => {
      if (E.arc || o < 0.12) { const k = E.arc ? -1 : 0.8; line(spl([[-a, -1.5 * k], [0, 5.4 * k], [a, -1.5 * k]], false), lash, 2.7, 1, 1); return; }
      const oc = [-inn * a, 1.6], ic = [inn * a * 0.92, 2.6], sh = spl([[...oc, 1], [-inn * a * 0.78, -up * 0.66], [-inn * a * 0.16, -up], [inn * a * 0.56, -up * 0.72], [...ic, 1], [inn * a * 0.46, lo * 0.88], [-inn * a * 0.1, lo], [-inn * a * 0.7, lo * 0.76]]); g.fillStyle = "#eef4ff"; g.fill(sh); g.save(); g.clip(sh); g.fillStyle = "rgba(127,140,200,.5)"; g.fillRect(-a, -up - 2, a * 2, up * 0.5 + 1.6);
      const lk = E.look || [0, 0], ix = (near ? 1.5 : 0.7) + lk[0] * a * 0.36, iy = -0.8 + lk[1] * H * 0.36, rr = 8.1 * big * (near ? 1 : 0.88), rx = rr * (near ? 0.9 : 0.78), ry = rr * 1.12, pk = E.pup ?? 1, k = Math.min(1, 0.74 + pk * 0.28), gr = g.createLinearGradient(0, iy - ry, 0, iy + ry), EL = (x, y, u, v) => { g.beginPath(); g.ellipse(x, y, u, v, 0, 0, TAU); g.fill(); };
      g.fillStyle = mixc(f.iris, "#060718", 0.72); EL(ix, iy, rx * k + 0.8, ry * k + 0.8); gr.addColorStop(0, mixc(f.iris, "#070a22", 0.62)); gr.addColorStop(0.5, mixc(f.iris, "#0c1440", 0.12)); gr.addColorStop(1, mixc(f.iris, "#ffffff", 0.5)); g.fillStyle = gr; EL(ix, iy, rx * k, ry * k); g.fillStyle = "#04050f"; EL(ix, iy, rx * 0.44 * pk, ry * 0.48 * pk);
      g.fillStyle = "#ffffff"; EL(ix - rx * 0.32, iy - ry * 0.42, Math.max(rx * 0.36, 0.6 / S), Math.max(ry * 0.3, 0.6 / S)); if (S > 0.6) { g.globalAlpha *= 0.85; EL(ix + rx * 0.38, iy + ry * 0.42, rx * 0.18, ry * 0.16); } g.restore();
      line(spl([[...oc], [-inn * a * 0.78, -up * 0.66], [-inn * a * 0.16, -up], [inn * a * 0.56, -up * 0.72], [...ic]], false), lash, 3, 1, 1); if (S > 0.45) { line(spl([[-inn * a * 0.66, lo * 0.82], [-inn * a * 0.05, lo + 0.5], [inn * a * 0.4, lo * 0.92]], false), lash, 1.2, 0.8, 0.6); line(spl([[-inn * a * 0.7, -up * 0.78 - 4], [0, -up - 4.2], [inn * a * 0.6, -up * 0.74 - 2.8]], false), c.skin.ink, 1, 0.4, 0.6); }
    });
  };
  // ---------- the child. The plush hammer is taller than he is; it is there in the poses "hug", "hug_point", "hug_up" (another pose = no hammer)
  HSH.plush = HSH.cup;
  const TEAL = ramp("#3d9db8", { sh: "#14235c", sk: 0.42, dk: 0.64 }), SHO = ramp("#36468a", { sh: "#0f0f3a", sk: 0.42, dk: 0.62 }), CSK = SKIN("#f7d5c6", { s: mixc("#f7d5c6", "#8f4c86", 0.28) }), PLB = ramp("#6fc4f4", { sh: "#23449c", sk: 0.36, dk: 0.6 });
  window.ha_plush = (x, y, rot, t) => at(x, y, rot, () => {
    cel(spl([[-20, -530], [20, -530], [21, -300], [23, -120], [27, -30], [20, -5], [0, 0], [-20, -5], [-27, -30], [-23, -120], [-21, -300]]), WHT, { sh: 13, dsh: 5, hl: 5, line: 2.2, in: () => {
      for (const [y0, y1] of [[-58, -30], [-84, -72], [-476, -458]]) { g.fillStyle = PLB.b; g.fill(cut([[-40, y0], [40, y0, 3], [40, y1], [-40, y1, -3]])); g.fillStyle = PLB.s; g.fill(cut([[-40, y0], [-12, y0], [-12, y1], [-40, y1]])); }
      if (S < 0.2) return; for (const [yy, k] of [[-110, 5], [-150, -4], [-236, 6], [-420, 5]]) crease(-26, yy - 8, 0, yy, k, 6, WHT.d, 0.7, WHT.l); line(seg(10, -8, 10, -500, 2, 0), WHT.d, 1.5, 0.85, 0.7); if (S > 0.3) for (let i = 0; i < 30; i++) line(seg(6.6, -20 - i * 16, 13.4, -23 - i * 16), WHT.d, 1.3, 0.8, 0.6);
    } });
    at(0, -500, Math.sin(t * 1.9 + 0.6) * 0.012, () => {
      const end = (px, py, rx, ry) => spl([0, 1, 2, 3, 4, 5, 6, 7].map((i) => [px + Math.cos(i * TAU / 8) * rx, py + Math.sin(i * TAU / 8) * ry]));
      cel(spl([[-84, -113], [-30, -119], [40, -118], [88, -111], [98, -92], [101, -58], [98, -22], [88, -4], [40, 3], [-30, 4], [-84, -2], [-92, -30], [-92, -84]]), PLB, { sh: 17, dsh: 8, hl: 7, line: 2.3, in: () => {
        g.save(); g.fillStyle = WHT.b; g.fill(cut([[70, -130], [112, -130], [112, 14], [70, 14], [70, -130, -9]])); g.fillStyle = WHT.s; g.globalAlpha *= 0.75; g.fill(cut([[88, -10], [96, -58, -4], [88, -108, -4], [112, -112], [112, 14]])); g.restore(); line(cut([[70, 14], [70, -130, -9]], false), PLB.ink, 1.9, 1, 0.8);
        if (S > 0.25) { crease(20, -6, 8, -20, 4, 8, PLB.d, 0.8, PLB.l); crease(-18, -6, -8, -18, -4, 8, PLB.d, 0.8, PLB.l); }
      } });
      cel(end(-84, -57, 21, 57), WHT, { sh: 8, dsh: 3, hl: 3, line: 2.1, in: () => { line(end(-85, -57, 13, 41), WHT.d, 1.5, 0.8, 0.7); } });
      at(2, -60, 0, () => { for (const x of [-25, 25]) { g.fillStyle = "#1c2456"; g.beginPath(); g.ellipse(x, -6, 6.6, 9.4, 0, 0, TAU); g.fill(); g.fillStyle = "#f4f8ff"; g.beginPath(); g.ellipse(x + 2.2, -10, 2.4, 3, 0, 0, TAU); g.fill(); } line(seg(-11, 8, 11, 8, 0, 9), "#1c2456", 3, 1, 1.1); g.fillStyle = "rgba(238,110,150,.55)"; for (const x of [-41, 41]) { g.beginPath(); g.ellipse(x, 8, 9, 5.4, 0, 0, TAU); g.fill(); } });
    });
  });
  // the hammer in his arms: it stands on the ground in front of him, the near arm goes over it, the fingers of the far hand come round the edge
  window.ha_hug = (t) => {
    const { q, c } = HA_; if (q.A.n.t !== "plush") return; const w = WP; WP = null; const y = -5 - 15 * (q.gait || 0), rot = 0.2 + Math.sin(t * 1.5) * 0.01 + (q.hem || 0) * 0.1, x = q.p[0] - 10 + 5 * clamp(q.cy / 0.5, 0, 1); ha_plush(x, y, rot, t);
    if (q.A.f.t === "plush" && q.A.f.z !== "front" && q.cy < 0.35) { const sk = far_(c.skin), h = (y - q.A.f.W[1]) / Math.cos(rot), ex = x + Math.sin(rot) * h + 21, ey = y - Math.cos(rot) * h + 5; for (let i = 0; i < 4; i++) at(ex + (i - 1.5) * -1.8, ey + (i - 1.5) * 8.4, rot + 0.06 * (i - 1), () => cel(spl([[6, -4.6], [-7, -4.9], [-12.4 + Math.abs(i - 1) * 1.5, 0], [-7, 4.6], [6, 4.6]]), sk, { sh: 3, hl: 1.4, line: 1.6 })); }
    WP = w;
  };
  Object.assign(ARMS, { hugN: A_([144, 60, 84], [-0.6, 1, 0.2], "plush", [0.90, -0.20, -0.36], [-0.2, 0.05, -0.97]), hugF: A_([84, 4, 4], [1, 0.5, -0.2], "plush", [-0.5, -0.3, 0.6], [-0.3, 0, -0.95]) });
  Object.assign(P2, { hug: pz("hugN", "hugF", { ...LGS.stand, cr: -0.05, hr: 0.05 }), hug_point: pz("hugN", "pointF", { ...LGS.stand, cr: -0.03, hr: 0.03 }), hug_up: pz("hugN", "upF2", { ...LGS.stand, cr: -0.05, hr: 0 }) });
  Object.assign(TOP, {
    child: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, u = T.stripe, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, fl = sw(3, 1.4), body = spl([[-10, y - 8], [a * 0.74, y - 5], [a - 1, y + 8], [a - 4, y + 40], [B.waN - 10, w + 8], [B.hiN - 13, 2], [B.hiN - 8 + fl, 17], [0 + fl, 22], [B.hiF + 7 + fl, 16], [B.hiF + 12, 0], [B.waF + 11, w + 8], [b + 5, y + 40], [b + 2, y + 8], [b * 0.74, y - 4], [18, y - 7]]); TORSO = [body];
      cel(body, r, { sh: 10, dsh: 5, hl: 4, line: 2, in: () => {
        for (const yy of [y + 30, y + 47]) line(cut([[a - 14, yy], [6, yy + 5, -4], [b + 16, yy - 2, -4]], false), u.b, 8.4, 1, 2);
        if (S > 0.2) { const F = (...q) => crease(...q, r.d, 0.75, r.l); F(a + 2, y + 44, a + 20, y + 62, 6, 7); F(b, y + 50, b - 18, y + 64, -5, -6); F(B.waN - 6, w + 10, -6, w + 24, 6, 7); F(B.waF + 8, w + 10, 16, w + 22, -5, -6); }
        line(cut([[B.hiN - 18 + fl, 4], [0 + fl, 10, -4], [B.hiF + 18 + fl, 3, -4]], false), r.ink, 1.7, 0.9, 0.8);
      } });
      cel(cut([[-13, w + 10], [22, w + 9], [31, w + 36, 0], [26, w + 48, 0], [-15, w + 49], [-22, w + 38, 0]]), r, { sh: 5, dsh: 2, hl: 2, line: 1.6 });
    },
    childFront: (c, B, t, br, sw) => {
      const T = c.top, r = T.r, y = B.shY - br; cel(spl([[-23, y - 2], [-24, y - 17], [-10, y - 14], [6, y - 9], [21, y - 13], [27, y - 4], [18, y + 8], [2, y + 12], [-13, y + 8]]), r, { sh: 6, dsh: 3, hl: 3, line: 1.8, in: () => { line(cut([[-20, y - 9], [2, y + 3, -5], [23, y - 7, -4]], false), r.d, 2, 0.8, 0.7); } });
      for (const [x, d] of [[-2, -1], [10, 1]]) { const e = sw(2 + d, 1.6); line(cut([[x, y + 8], [x + d + e, y + 32, d]], false), T.stripe.ink, 4.4, 1, 1); line(cut([[x, y + 8], [x + d + e, y + 32, d]], false), T.stripe.b, 2.6, 1, 0.8); }
    },
  });
  Object.assign(CAST, {
    child: {
      name: "РЕБЁНОК", size: 1.0, pose0: "hug", B: { ...BUILD.child, shN: -38, shF: 31, waN: -28, waF: 26, hiN: -29, hiF: 27, aw: [15, 13, 10], lw: [22, 15, 10.5] }, skin: CSK, seed: 103, headk: 1.12, bigear: 1.12, nonose: 1, nomouth: 1, noeyes: 1, hair2: "child", hair: { style: "none", r: ramp("#4f3d6c") }, hood: TEAL,
      eyes: { iris: "#5b8fdc", size: 1.04 }, brows: { thick: 0.8, c: "#3a2a52", y: -4.4 },
      face2: (c, E, t, o) => {
        const sk = c.skin, Y = o.Y, Q = o.Q;
        skull(c, o, [[-39, -18], [-30, -50], [0, -60], [30, -46], [37.4, -20], [36.4, -2], [38.2, 12], [34, 28], [23, 39], [8, 44.5], [-9, 41.5], [-25, 33], [-36, 18], [-41, -2]], () => { g.fillStyle = rgba("#ee5d72", 0.26 + (E.blush || 0)); for (const [x, y, r] of [[-9, 24, 11.5], [33, 23, 7]]) { g.beginPath(); g.ellipse(x + Y * 4, y + Q * 3, r, r * 0.58, 0, 0, TAU); g.fill(); } });
        at(Y * 5, Q * 4.2, 0, () => { if (S < 0.32) { g.fillStyle = sk.d; g.fillRect(24.6, 20, Math.max(4.4, 1 / S), Math.max(3, 1 / S)); return; } g.fillStyle = sk.s; g.beginPath(); g.ellipse(27.4, 21.4, 4, 2.7, 0, 0, TAU); g.fill(); line(seg(24, 23, 30.8, 22.6, 0, 2.2), sk.ink, 1.5, 0.85, 0.7); g.fillStyle = sk.l; g.beginPath(); g.ellipse(27, 19.4, 1.8, 1.3, 0, 0, TAU); g.fill(); });
        at(Y * 4.3 - 0.5, Q * 3.2 - 2.6, 0, () => mouth(c, E, HA_.o.talk));
        const b = HA_.o, op = (E.open ?? 0.86) * (b.blink ?? 1); at(1 + Y * 4.2, 9.4 + Q * 3.2, 0, () => kidEye(c, { ...E, open: op * (b.blinkN ?? 1) }, true), 1 - 0.03 * Y, 1); at(27.4 + Y * 3.2, 9 + Q * 3.2, 0, () => kidEye(c, { ...E, open: op * (b.blinkF ?? 1) }, false), 1 - 0.13 * Math.max(0, Y) - 0.05 * Math.min(0, Y), 1);
      },
      top: { k: "child", r: TEAL, stripe: WHT, cuff: WHT, loose: 1.14,
        back2: (c, B, t, br, sw) => {
          const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, fl = sw(3, 1.4), p = cut([[-9, y - 10], [a - 1, y, -6], [a - 5, y + 38, -3], [B.waN - 11, w + 8, 3], [B.hiN - 14 + fl, 15, -4], [0 + fl, 21, 3], [B.hiF + 15 + fl, 14, 3], [B.waF + 12, w + 8, -4], [b + 6, y + 38, 3], [b + 2, y, -3], [12, y - 10, -6]]); TORSO = [p];
          cel(p, r, { sh: 10, dsh: 5, hl: 4, line: 2, in: () => { for (const yy of [y + 36, y + 53]) line(cut([[a - 16, yy], [0, yy + 4, -3], [b + 18, yy, -3]], false), T.stripe.b, 8.4, 1, 2); crease(B.waN - 6, w + 12, -4, w + 26, 6, 7, r.d, 0.75, r.l); crease(B.waF + 8, w + 12, 8, w + 26, -6, -7, r.d, 0.75, r.l); line(cut([[B.hiN - 18 + fl, 3], [0 + fl, 9, -3], [B.hiF + 18 + fl, 2, -3]], false), r.ink, 1.7, 0.9, 0.8); } });
          cel(spl([[-30 + sw(1, 0.8), y - 14], [-39 + sw(1, 0.8), y + 6], [-22 + sw(1, 0.8), y + 31], [2 + sw(1, 0.8), y + 40], [26 + sw(1, 0.8), y + 30], [42 + sw(1, 0.8), y + 4], [33, y - 15], [2, y - 21]]), r, { sh: 9, dsh: 4, hl: 4, line: 2, in: () => { line(spl([[-26, y - 10], [2, y + 4], [30, y - 11]], false), r.d, 3, 0.8, 0.8); crease(-14, y + 10, 0, y + 28, 5, 8, r.d, 0.75, r.l); crease(20, y + 8, 8, y + 26, -5, -8, r.d, 0.75, r.l); } });
        } },
      chest: (B, br, t, sw) => { ha_hug(t); },
      preItem: () => { const { q, o } = HA_; if (q.A.n.t === "plush") ha_plush(q.p[0] + 26, -8, 0.1 + Math.sin(o.t * 1.5) * 0.01, o.t); },
      bottom: { r: { ...CSK, d: mixc(CSK.b, CSK.s, 0.7) }, loose: 0.98, stripe: () => { HA_.nocr = 1; } },
      // shorts over bare legs, a plaster on the knee
      legItem: (c, o) => {
        HA_.nocr = 0; const { hip, k, ft, near } = o, R = near ? SHO : far_(SHO), L = c.B.lw, m = (u) => [mixn(hip[0], k[0], u), mixn(hip[1], k[1], u)], an = Math.atan2(k[1] - hip[1], k[0] - hip[0]) - Math.PI / 2;
        cel(tube([[hip[0], hip[1] - 10, L[0] * 1.06], [...m(0.45), L[0] * 1.14], [...m(0.84), L[0] * 1.2]], { flat1: 1 }), R, { sh: 8, dsh: 4, hl: near ? 3 : 0, line: 2, in: () => { const q = m(0.74); at(q[0], q[1], an, () => { line(seg(-40, 0, 40, 0, 0, 2), WHT.b, 3.4, 1, 0.9); }); } });
        if (!near && !HA_.q.back) at(k[0] + 5, k[1] + 7, an * 0.5 + 0.35, () => { for (const z of [0.75, -0.75]) at(0, 0, z, () => cel(cut([[-11, -3.6], [11, -3.6, -1], [11, 3.6, -3], [-11, 3.6, -1], [-11, -3.6, -3]]), PLB, { sh: 2, line: 1.3 })); });
      },
      shoes: { k: "shoe", r: ramp("#dfe8f8", { sh: "#3b478e", sk: 0.32, dk: 0.54 }), sole: ramp("#4f78d8"), sock: ramp("#dfe8f8", { sh: "#3b478e", sk: 0.32 }) },
      temper: { p: [5.8, 0.6, 0.3], cr: [5.0, 0.5, 0.1], tp: [5.4, 0.55, 0], hr: [4.6, 0.42, 0.1], hp: [4.6, 0.5, 0], yh: [6.6, 0.55, 0] },
    },
  });

  // ================= NEW HAIR for the salvagers and the pupils (the heroes themselves are the old ones)
  const mir = (L) => (L || []).map(([l, n]) => [{ ...l, b: -l.b }, n.map(([x, y]) => [-6 - x, y])]);        // the same locks seen from behind
  const BUZZ = ramp(mixc("#b58a98", "#2a2146", 0.62), { sh: "#1a1030" });                                     // a shaved side
  const nape = (c) => { const sk = c.skin; g.fillStyle = sk.ink; g.fill(cut([[-19, 30], [15, 30], [17, 46, 2], [24, 57, -2], [-28, 57], [-20, 46, -2]])); g.fillStyle = sk.s; g.fill(cut([[-17, 30], [13, 30], [15, 46, 2], [21, 58, -2], [-25, 58], [-18, 46, -2]])); };
  Object.assign(HAIR2, {
    // the big one: shaved sides, a short thick strip on top
    gang_b: {
      pal: { out: "#07060e", line: "#0d0a17", deep: "#171225", dark: "#201932", base: "#2e2644", mid: "#4b406a", hi: "#8273ae", spec: "#d6cdf0" },
      cap: [[33, -25], [37.5, -37], [27, -50], [6, -56], [-18, -56], [-38, -48], [-49, -34], [-51, -23], [-44, -19], [-34, -20], [-25, -23], [-12, -28], [3, -30.6], [16, -29.6], [26, -27]],
      locks: {
        crown: [{ p: [[-20, -30], [-38, -36], [-51, -32], [-61, -20]], w: 18, b: 0.5, h: 0.8 }, { p: [[-8, -34], [-24, -47], [-41, -49], [-58, -41]], w: 21, b: 0.5, h: 1 }, { p: [[6, -36], [-8, -54], [-26, -60], [-46, -58]], w: 21, b: 0.5, h: 1 }, { p: [[18, -36], [10, -56], [-6, -65], [-25, -68]], w: 20, b: 0.5, h: 1 }, { p: [[28, -33], [29, -51], [19, -63], [3, -70]], w: 18, b: 0.5, h: 1 }, { p: [[31, -27], [41, -41], [35, -57], [18, -68]], w: 15, b: 0.5, h: 0.9 }],
      },
      loose: { crown: 0.45 },
      front(H_, N, f, strap) { cel(spl([[-30, -27], [-31.5, -12], [-34, 2], [-37, 13], [-45, 14], [-51, 0], [-52, -18], [-46, -34]]), BUZZ, { sh: 6, dsh: 3, line: 1.7, in: () => { if (S > 0.3) for (let i = 0; i < 34; i++) { g.fillStyle = "rgba(23,18,37,.5)"; g.fillRect(-52 + hash(i * 3.3) * 22, -26 + hash(i * 7.1) * 38, 1.5, 2.6); } } }); hair2front(plain(H_), N, f, strap); },
      behind(c, H_, N, q, hsw) { cel(spl([[-46, -22], [-43, 4], [-34, 24], [-16, 35], [6, 36], [24, 27], [36, 6], [40, -22], [0, -34]]), BUZZ, { sh: 9, dsh: 4, line: 1.8, in: () => { if (S > 0.3) for (let i = 0; i < 70; i++) { g.fillStyle = "rgba(23,18,37,.5)"; g.fillRect(-46 + hash(i * 3.3) * 86, -20 + hash(i * 7.1) * 56, 1.5, 2.6); } } }); layerOf(mir(N.crown), H_.pal, 0); backMass(H_, N, hsw, { len: 3, w: 20, out: 0.96, sway: 0.3, side: 0, low: [[38, -16], [24, -5], [-3, -1], [-31, -5], [-44, -16]] }); },
    },
    // the thin one: a wild mane that shoots up from under the headband
    gang_c: {
      pal: { out: "#150c1e", line: "#1f132b", deep: "#33223f", dark: "#463154", base: "#5f4a72", mid: "#816a98", hi: "#b8a2cd", spec: "#efe6f7" },
      cap: [[33, -20], [37, -34], [27, -49], [6, -56], [-18, -56], [-40, -46], [-50, -27], [-50, -4], [-44, 14], [-37, 17], [-34, 6], [-32, -6], [-26, -15], [-12, -19], [6, -21], [22, -20]],
      locks: {
        back: [{ p: [[-38, -12], [-56, 0], [-65, 16], [-79, 25]], w: 22, b: 0.55 }, { p: [[-36, -2], [-52, 16], [-57, 34], [-71, 47]], w: 22, b: 0.55 }, { p: [[-28, 8], [-38, 28], [-39, 46], [-50, 62]], w: 19, b: 0.45 }],
        crown: [{ p: [[30, -30], [43, -44], [47, -59], [41, -74]], w: 15, b: 0.5, h: 0.5, l: 1.2 }, { p: [[18, -38], [25, -60], [21, -78], [8, -93]], w: 19, b: 0.5, h: 0.6, l: 1.1 }, { p: [[2, -40], [-1, -65], [-13, -83], [-33, -94]], w: 22, b: 0.5, h: 0.7 }, { p: [[-14, -38], [-28, -60], [-46, -71], [-69, -73]], w: 24, b: 0.55, h: 0.8 }, { p: [[-26, -33], [-48, -45], [-67, -45], [-88, -34]], w: 24, b: 0.55, h: 0.9 }, { p: [[-32, -20], [-53, -23], [-69, -12], [-84, 4]], w: 23, b: 0.55, h: 0.9 }, { p: [[25, -33], [21, -53], [7, -66], [-13, -71]], w: 18, b: 0.55, h: 1 }, { p: [[8, -36], [-8, -53], [-29, -59], [-52, -54]], w: 21, b: 0.55, h: 1 }],
        side: [{ p: [[-32, -16], [-42, 0], [-40, 17], [-48, 37]], w: 15, b: 0.5, h: 0.6 }],
        bangs: [{ p: [[-16, -24], [-28, -13], [-32, 0], [-30, 14]], w: 16, b: 0.5, h: 0.7 }, { p: [[26, -25], [32, -16], [36, -8], [37, 2]], w: 11, b: -0.5, h: 0.4 }, { p: [[13, -26], [19, -16], [21, -8], [19, 2]], w: 14, b: -0.5, h: 0.7 }, { p: [[-2, -26], [-12, -14], [-15, -3], [-11, 8]], w: 16, b: 0.5, h: 0.9 }],
      },
      loose: { crown: 0.8, back: 1.1 },
      behind(c, H_, N, q, hsw) {
        nape(c); layerOf(mir(N.crown).slice(0, 6), H_.pal, 0); backMass(H_, N, hsw, { len: 54, w: 23, out: 1.12, sway: 0.9, low: [[36, 28], [21, 46], [-3, 52], [-28, 46], [-43, 26]] }); const r = (c.wear || []).find((x) => x.k === "headband")?.r; if (!r) return;
        cel(cut([[-49, -23], [-4, -15, -4], [42, -25, -4], [42, -13, 0], [-4, -2, 4], [-49, -11, 4]]), r, { sh: 3.6, hl: 2.4, line: 1.6 }); for (const [x1, y1, i, b] of [[-26, 40, 1, 6], [9, 47, 2, -5]]) lock(-5, -8, x1 + hsw(i, 2.4), y1 + hsw(i + 3, 0.8), 6.5, b, r, { line: 1.4 }); cel(spl([[-13, -16], [3, -17], [5, -2], [-12, -1]]), r, { sh: 3, hl: 2, line: 1.5 });
      },
    },
    // the first pupil: combed, a long fringe to one side
    pupil_a: {
      pal: { out: "#170d1c", line: "#22142a", deep: "#38243f", dark: "#4b3354", base: "#654a70", mid: "#876a94", hi: "#bda3c9", spec: "#f1e8f6" },
      cap: [[34, -21], [37.5, -35], [26, -50], [4, -57], [-19, -57], [-41, -47], [-52, -27], [-52, -4], [-47, 10], [-40.5, 13], [-37, 4], [-35.4, -6], [-32, -15], [-25, -22], [-13, -27], [1, -29.4], [15, -29], [27, -25.6]],
      locks: {
        back: [{ p: [[-44, -4], [-54, 6], [-52, 15], [-56, 24]], w: 17, b: 0.5 }, { p: [[-37, 6], [-46, 16], [-43, 24], [-46, 32]], w: 15, b: 0.5 }],
        crown: [{ p: [[19, -41], [5, -61], [-32, -58], [-55, -30]], w: 21, b: 0.5, h: 0.9 }, { p: [[15, -49], [-10, -53], [-38, -41], [-56, -12]], w: 23, b: 0.5, h: 1 }, { p: [[13, -45], [-9, -45], [-33, -31], [-50, 2]], w: 23, b: 0.5, h: 1 }],
        side: [{ p: [[-34, -20], [-41, -6], [-36, 7], [-40, 20]], w: 12, b: 0.5, h: 0.6 }],
        bangs: [{ p: [[14, -53], [31, -50], [39, -34], [37, -10]], w: 17, b: -0.5, h: 0.8 }, { p: [[17, -47], [3, -36], [-19, -28], [-36, -5]], w: 18, b: 0.45, h: 1 }, { p: [[18, -48], [15, -35], [0, -23], [-20, -7]], w: 19, b: 0.45, h: 1 }, { p: [[20, -48], [25, -34], [18, -20], [4, -8]], w: 18, b: 0.45, h: 0.9 }],
      },
      loose: { crown: 0.5, bangs: 0.7, back: 0.7 },
      behind(c, H_, N, q, hsw) { nape(c); backMass(H_, N, hsw, { len: 31, w: 21, out: 1.02, sway: 0.5, low: [[37, 12], [24, 26], [-3, 31], [-31, 26], [-43, 12]] }); },
    },
    // the second pupil: a brush of short thick spikes
    pupil_b: {
      pal: { out: "#0a0f20", line: "#0f162b", deep: "#19223d", dark: "#232f50", base: "#334268", mid: "#4d6292", hi: "#8ba3d3", spec: "#e0ebfb" },
      cap: [[34, -23], [38, -35], [27, -49], [6, -55], [-18, -55], [-40, -46], [-50, -28], [-51, -5], [-46, 10], [-39.5, 12], [-36, 3], [-35, -8], [-30, -19], [-18, -26], [-4, -30], [10, -31], [22, -28.6], [29, -26]],
      locks: {
        back: [{ p: [[-42, -8], [-53, -3], [-56, 5], [-64, 9]], w: 16, b: 0.4 }, { p: [[-39, 0], [-48, 9], [-48, 17], [-54, 23]], w: 14, b: 0.4 }],
        crown: [{ p: [[31, -30], [42, -42], [46, -53], [45, -65]], w: 14, b: 0.3, h: 0.5 }, { p: [[21, -36], [29, -56], [30, -69], [25, -82]], w: 17, b: 0.3, h: 0.6 }, { p: [[7, -40], [8, -62], [4, -76], [-6, -88]], w: 18, b: 0.3, h: 0.7 }, { p: [[-8, -40], [-15, -61], [-24, -73], [-38, -82]], w: 18, b: 0.3, h: 0.7 }, { p: [[-20, -36], [-34, -53], [-47, -61], [-63, -65]], w: 18, b: 0.3, h: 0.7 }, { p: [[-30, -27], [-47, -37], [-61, -38], [-76, -33]], w: 18, b: 0.3, h: 0.7 }, { p: [[-35, -15], [-51, -17], [-63, -10], [-73, 0]], w: 16, b: 0.3, h: 0.6 }, { p: [[28, -29], [30, -44], [25, -54], [16, -62]], w: 14, b: 0.4, h: 1 }, { p: [[14, -33], [11, -49], [2, -58], [-9, -64]], w: 16, b: 0.4, h: 1 }, { p: [[-3, -33], [-13, -47], [-26, -54], [-40, -56]], w: 16, b: 0.4, h: 1 }, { p: [[-18, -28], [-32, -38], [-45, -40], [-58, -36]], w: 16, b: 0.4, h: 1 }],
        side: [{ p: [[-33, -18], [-37, -8], [-35, 2], [-37, 11]], w: 9, b: 0.4, h: 0.5 }],
      },
      loose: { crown: 0.35, back: 0.5, side: 0.5 },
      behind(c, H_, N, q, hsw) { layerOf(mir(N.crown).slice(0, 7), H_.pal, 0); backMass(H_, N, hsw, { len: 27, w: 19, out: 1.0, sway: 0.25, low: [[36, 8], [24, 22], [-3, 27], [-31, 22], [-43, 8]] }); },
    },
  });
  // the hood from behind: it lies on the shoulders and swings; the face inside is in a cold shadow
  const hoodBack = (c, q, hsw, t) => {
    const r = c.hair.r, x = (q.hood?.[0] || 0) * 0.7 + hsw(1) * 0.5, y = (q.hood?.[1] || 0) * 0.5;
    cel(spl([[-8, -71], [16, -67], [39, -50], [50, -20], [50, 10], [46, 36], [53 + x, 63 + y], [33 + x, 79 + y], [0 + x, 86 + y], [-33 + x, 79 + y], [-55 + x, 62 + y], [-49, 34], [-53, 8], [-52, -22], [-38, -53]]), r, { sh: 13, dsh: 6, hl: 6, line: 2.1, in: () => {
      line(spl([[-6, -72], [2, -36], [1 + x * 0.4, 16], [0 + x, 86 + y]], false), r.d, 2, 0.85, 0.8); if (S < 0.2) return; if (S > 0.4) for (let i = 0; i < 9; i++) line(seg(4 - i * 0.2 + x * i * 0.08, -56 + i * 15, 9 + x * i * 0.08, -58 + i * 15), r.l, 1.3, 0.55, 0.6);
      crease(-50, 26, -16 + x, 52 + y, 9, 10, r.d, 0.8, r.l); crease(48, 24, 18 + x, 52 + y, -9, -10, r.d, 0.8, r.l); crease(-44 + x, 62 + y, -8 + x, 74 + y, 6, 8, r.d, 0.7, r.l); crease(44 + x, 62 + y, 10 + x, 74 + y, -6, -8, r.d, 0.7, r.l); crease(-40, -20, -30, 8, -6, 8, r.d, 0.6, r.l);
    } });
  };
  Object.assign(CAST, {
    gang_a: { ...CAST.gang_a, headBack2: hoodBack, face2: (c, E, t, { Y, Q }) => { g.fillStyle = "#1d2148"; g.fill(spl([[-38, -44], [0, -52], [33, -43], [37 + Y, -16], [36.6 + Y, -4 + Q * 2], [27 + Y * 3, -6 + Q * 3], [15 + Y * 3, -0.5 + Q * 3], [2 + Y * 3, -5.5 + Q * 3], [-14 + Y * 3, -3 + Q * 3], [-37, 9 + Q * 2]])); } },
    gang_b: { ...CAST.gang_b, hair2: "gang_b" }, gang_c: { ...CAST.gang_c, hair2: "gang_c" }, pupil_a: { ...CAST.pupil_a, hair2: "pupil_a" }, pupil_b: { ...CAST.pupil_b, hair2: "pupil_b" },
  });
}
