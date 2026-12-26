// _kscenes.js — shots with their own staging: the 3D fly-over, macro shots, the ride on the sword, the ships from below.
"use strict";
const WAY = (w, t) => { let j = 0; while (j < w.length - 1 && t >= w[j + 1][0]) j++; const a = w[j], b = w[Math.min(j + 1, w.length - 1)], u = b[0] > a[0] ? clamp((t - a[0]) / (b[0] - a[0])) : 0; return a.map((v, i) => i ? mixn(v, b[i], u) : u); };
// an arm in macro, in pixels of the grid. q: { w: the wrist, d, m, fa (to the elbow), size, sh, right, who, sleeve: how far from the wrist it starts, rc: half width there }
function bigArm(q, over) {
  const c = CAST[q.who || "liyao"], T = c.top, fa = v3.n(q.fa), D = [fa[0], fa[1]], u = Math.hypot(D[0], D[1]) || 1; D[0] /= u; D[1] /= u; const at_ = (k) => [q.w[0] + D[0] * k, q.w[1] + D[1] * k], sk = handSkin(c.skin), bare = T.sleeves === "none" || T.sleeves === "short";
  lit(() => {
    S = 1; g.save(); const L = q.size / 100; drawHand(q.w[0], q.w[1], q.size, q.shape || HSH[q.sh], q.d, q.m, q.right !== false, fa, sk, { lw: 2.3, lu: 1, res: 1, wrist: (q.sleeve + 12) / L, arm: Math.max(46, (q.sleeve + 30) / L), fat: q.fat || 1, view: [(-6 - q.w[0]) / L, (276 - q.w[0]) / L, (q.w[1] - 486) / L, (q.w[1] + 6) / L] });
    const a = at_(q.sleeve), z = at_(q.sleeve + 330), r = q.rc, F = limb(z, a, [[0, r * 1.75, r * 1.75], [0.5, r * 1.5, r * 1.5], [0.82, r * 1.30, r * 1.34], [0.93, r * 1.22, r * 1.18], [1, r, r]], { flat0: 0, flat1: 3 });
    if (bare) {
      cel(limb(z, at_(q.sleeve + q.wrap), [[0, r * 1.6, r * 1.6], [1, r * 1.12, r * 1.12]], { flat0: 0, flat1: 0 }).p, sk, { sh: 14, dsh: 6, line: 2.4 });
      const w = limb(at_(q.sleeve + q.wrap), a, [[0, r * 1.22, r * 1.22], [0.5, r * 1.10, r * 1.12], [1, r, r]], { flat0: 0, flat1: 6 }); cel(w.p, c.wrap, { sh: 13, dsh: 6, line: 2.4, in: () => { for (let i = 1; i < 7; i++) { const k = i / 7, p = w.at(k, r * 1.4), e = w.at(k + (i % 2 ? 0.12 : -0.10), -r * 1.4); line(seg(p[0], p[1], e[0], e[1], w.d[0] * 9, w.d[1] * 9), c.wrap.ink, 1.6, 0.8); line(seg(p[0], p[1] + 2, e[0], e[1] + 2, w.d[0] * 9, w.d[1] * 9), c.wrap.l, 1.1, 0.6); } } });
    } else {
      const R = T.r; cel(F.p, R, { sh: 15, dsh: 7, hl: 4, line: 2.4, in: () => { const K_ = (k, v, k1, v1, b, w) => { const p = F.at(k, v * r), e = F.at(k1, v1 * r); crease(p[0], p[1], e[0], e[1], b, w, R.d, 0.8, R.l); }; K_(0.90, 1.4, 0.80, 0.1, 9, 8); K_(0.84, -1.5, 0.76, -0.1, -9, -8); K_(0.76, 1.5, 0.66, 0.4, 9, 8); K_(0.70, -1.6, 0.60, -0.5, -9, -8); K_(0.94, -1.3, 0.87, -0.4, -6, -6); if (T.band && q.band) { g.save(); g.clip(strip(F, q.band, q.band + 0.05, r * 2, 8)); cel(F.p, ramp(T.band, { sh: "#1a0c38" }), { sh: 15, dsh: 7, line: 0 }); g.restore(); } } });
      const C = limb(at_(q.sleeve + 26), at_(q.sleeve - 5), [[0, r * 1.10, r * 1.10], [1, r * 1.03, r * 1.03]], { flat0: -6, flat1: 8 }); cel(C.p, T.cuff, { sh: 11, dsh: 5, hl: 3, line: 2.4, in: () => { for (const k of [0.22, 0.42, 0.62, 0.82]) line(across(C, k, r * 1.3, 8), T.cuff.d, 1.4, 0.75); } });
    }
    over?.(at_); g.restore();
  }, LIGHT[P.light || "face"], O_A(), { s: 1, x: 135, box: [120, 480] }); O.drawImage(once("armL", () => layer()), 0, 0, W * K, H * K);
}
const O_A = () => { const a = once("armL", () => layer()).getContext("2d"); a.clearRect(0, 0, W, H); return a; };
const SCENES = {
  // the opening: 285 frames of a real 3D flight, 30 a second
  fly(t) {
    O.drawImage(once("sky", () => big(IM.sky_dusk)), 0, 0); for (const [n, y, v] of [["cl_far", 118, 1.2], ["cl_mid", 60, 2.2]]) cloudStrip(O, n, y, 200 + v * t, K);
    const i = clamp(R4(t * 30) + (P.frame0 || 0), 0, 284), im = IM["fly" + String(i).padStart(4, "0")]; if (im) O.drawImage(im, 0, 0, W * K, H * K);
    glow(200, 96, 120, "#9fc8ff", 0.16); motes(t, 34, "#9fdcff"); flushF();
  },
  // the fleet comes over the city
  vista(t) { const m = P.move || { from: 0, to: 0 }, u = clamp(t / (m.dur || DURATION)), cam = mixn(m.from, m.to, u); backdrop(t, cam); if (P.fleetFront) { P = { ...P, fleet: P.fleetFront }; fleet(t, cam); P = SETS[0]; } rays(t); for (const q of P.fx || []) FX[q.k](q, t); fog(f, t, 300, 120, 0.4, 7); motes(t); flushF(); },
  watch(t, lt) {
    backdrop(t, 0); const pul = 0.5 + 0.5 * Math.sin(t * 9), c = CAST.liyao;
    const cx = 112, cy = 280, R = 47, ax = Math.cos(-0.62), ay = Math.sin(-0.62);
    bigArm({ w: [cx + ax * 44, cy + ay * 44], d: [ax * 0.98, ay * 0.98, 0.16], m: [0.20, 0.30, -0.93], fa: [-ax, -ay, 0], size: 330, sh: "soft", sleeve: 104, rc: 52 }, () => {
      const st = c.top.cuff, a0 = [cx - ax * 27, cy - ay * 27], a1 = [cx + ax * 27, cy + ay * 27], B_ = limb(a0, a1, [[0, 39, 39], [1, 38, 38]], { flat0: -6, flat1: 6 }); cel(B_.p, ramp("#2a3052"), { sh: 12, dsh: 6, hl: 3, line: 2.4, in: () => { for (const k of [-32, 32]) { const q = B_.at(0.5, k); g.fillStyle = "#8fa4d2"; g.fillRect(q[0] - 2, q[1] - 2, 4, 4); } } });
    });
    // the watch itself, drawn large
    const ringc = (r, col) => { f.fillStyle = col; f.beginPath(); f.arc(cx, cy, r, 0, TAU); f.fill(); }; ringc(R + 3, "#060716"); ringc(R + 1, "#5b688f"); f.save(); f.beginPath(); f.arc(cx, cy, R + 1, 0, TAU); f.clip(); f.fillStyle = "#c3d2ee"; f.beginPath(); f.arc(cx + 5, cy - 6, R + 1, 0, TAU); f.arc(cx - 2, cy + 3, R, 0, TAU, true); f.fill(); f.restore(); ringc(R - 6, "#2a3358"); ringc(R - 9, "#050a24");
    for (let i = 0; i < 24; i++) { const an = i * TAU / 24; f.save(); f.translate(cx, cy); f.rotate(an); f.fillStyle = i % 6 ? "#8fa4d2" : "#7ff0ff"; f.fillRect(R - 6, -0.8, 5, i % 6 ? 1.4 : 2.4); f.restore(); }
    f.save(); f.beginPath(); f.arc(cx, cy, R - 9, 0, TAU); f.clip(); const sw_ = t * 3.2; for (let i = 0; i < 18; i++) { f.fillStyle = rgba("#38d8ff", 0.34 * (1 - i / 18)); f.beginPath(); f.moveTo(cx, cy); f.arc(cx, cy, R, sw_ - i * 0.055 - 0.06, sw_ - i * 0.055); f.fill(); } f.strokeStyle = rgba("#4fdcff", 0.55); f.lineWidth = 1; for (const r of [12, 24, 36]) { f.beginPath(); f.arc(cx, cy, r, 0, TAU); f.stroke(); } f.beginPath(); f.moveTo(cx - R, cy); f.lineTo(cx + R, cy); f.moveTo(cx, cy - R); f.lineTo(cx, cy + R); f.stroke();
    for (let i = 0; i < 7; i++) { const u = clamp((t - (P.shipsT || 0)) * 0.24), x = cx - 26 + wh(i, 3) * 52, y = cy - 46 + wh(i, 4) * 14 + u * 26, k = 0.6 + 0.4 * Math.sin(t * 6 + i); f.fillStyle = rgba("#eafcff", k); f.beginPath(); f.ellipse(x, y, 4, 2.2, 0, Math.PI, 0); f.fill(); f.fillRect(x - 5, y, 10, 1); } f.fillStyle = "rgba(220,240,255,.16)"; f.beginPath(); f.ellipse(cx - 14, cy - 20, 26, 11, -0.7, 0, TAU); f.fill(); f.restore();
    for (let i = 0; i < 3; i++) { const u = (t * 1.3 + i / 3) % 1; f.strokeStyle = rgba("#7ff0ff", 0.75 * (1 - u)); f.lineWidth = 2 * (1 - u) + 0.6; for (const s of [-1, 1]) { f.beginPath(); f.arc(cx, cy, R + 9 + u * 34, (s > 0 ? 0 : Math.PI) - 0.5, (s > 0 ? 0 : Math.PI) + 0.5); f.stroke(); } }
    flushF(); glow(cx, cy, 120, "#4fd0ff", 0.34 + 0.2 * pul); glow(cx, cy, 44, "#bff6ff", 0.18 + 0.14 * pul); motes(t, 22); flushF();
  },
  // what he sees through the goggles
  pov(t) {
    O.drawImage(once("sky", () => big(IM.sky_dusk)), 0, 0); for (const [n, y, v] of [["cl_far", 150, 1.6], ["cl_mid", 210, 3]]) cloudStrip(O, n, y, 200 + v * t, K); const Q = P.scan; if (!Q) fleet(t, 0); else for (const [, x, y, w] of Q.slice(0, -1)) { glow(x, y, w * 0.8, "#6f9cff", 0.14); shipAt(O, "ship_side", x - t * 1.6, y, w / IM.ship_side.width * 0.94, true); }
    const x = 142 - t * 2.4, y = 196 + Math.sin(t * 0.8) * 1.5; glow(x, y, 120, "#6f9cff", 0.2); shipAt(O, "ship_low", x, y, 0.5, false); cloudStrip(O, "cl_sea", 330, 60 + 9 * t, K);
    const L = Q && Q[Q.length - 1], T = Q ? L[0] : P.hudT || 0; FX.hud({ x, y: y - 2, w: 214, h: 112, t: T, label: Q ? L[5] : P.label, tint: Q ? 0 : null }, t); if (Q) for (let i = 0; i < Q.length - 1; i++) FX.mark({ x: Q[i][1] - t * 1.6, y: Q[i][2], w: Q[i][3], h: Q[i][4], t: Q[i][0], untilT: Q[i + 1][0], label: Q[i][5] }, t);
  },
  // the processor on an open palm
  cpuhand(t, lt) {
    backdrop(t, 0); const c = CAST[P.who || "liyao"], bob = Math.sin(t * 1.6) * 2.2, l = P.who === "leung"; FX.glyphs({ x: 148, y: 276, r: 74, t: P.glyphT ?? 0, flat: 0.3 }, t);
    bigArm({ who: P.who, w: [86, 374], d: [0.95, -0.22, 0.32], m: [-0.06, -0.82, 0.57], fa: [-0.86, 0.48, -0.1], size: l ? 184 : 188, sh: "cup", fat: l ? 1.15 : 1, sleeve: l ? 10 : 14, rc: l ? 27 : 28, wrap: 74 });
    glow(150, 340, 74, "#5fd8ff", 0.26, 0.5);
    cpu(150, 208 + bob, 1.2, t); FX.sparks({ x: 150, y: 202 + bob, n: 14 }, t); FX.glint({ x: 150, y: 196 + bob, w: 120, h: 70, n: 4 }, t); motes(t, 24); flushF();
  },
  // a ship as big as the sky, a boy on a sword under it
  giant(t) { O.drawImage(once("sky", () => big(IM.sky_dusk)), 0, 0); for (const [n, y, v] of [["cl_far", 140, 2], ["cl_mid", 210, 5]]) cloudStrip(O, n, y, 200 + v * t, K); shipAt(O, "ship_side", 238 - t * 3, 96, 0.4, true); const x = 176 - t * 6.5, y = 176; glow(x - 20, y - 40, 230, "#5f8cff", 0.16); shipAt(O, "ship_low", x, y, 1.02, false); cloudStrip(O, "cl_sea", 330, 40 + 14 * t, K); rider(t, { way: [[0, 40, 352], [DURATION + (P._shotT || 0) + 1, 214, 322]], s: 0.13 }); fog(f, t, 380, 120, 0.7, 24); motes(t, 24); flushF(); },
  // the hatches open and the rain of scrap begins
  hatch(t) {
    O.drawImage(once("sky", () => big(IM.sky_dusk)), 0, 0); for (const [n, y, v] of [["cl_far", 230, 2], ["cl_mid", 262, 5]]) cloudStrip(O, n, y, 200 + v * t, K); const T = P.hatchT || 0, k = smooth((t - T) / 0.7), x = 132 - t * 2, y = 128; glow(x, y, 220, "#5f8cff", 0.18);
    shipAt(O, "ship_shut", x, y, 0.92, false, 1); if (k > 0) shipAt(O, "ship_open", x, y, 0.92, false, k);
    if (k > 0) { for (const [dx, dy] of [[-62, 30], [-4, 48], [56, 60]]) { glow(x + dx, y + dy, 70, "#bdf2ff", 0.5 * k, 0.7); O.save(); O.globalCompositeOperation = "lighter"; const q = O.createLinearGradient(0, (y + dy) * K, 0, 1700); q.addColorStop(0, rgba("#9fe4ff", 0.24 * k)); q.addColorStop(1, rgba("#9fe4ff", 0)); O.fillStyle = q; O.beginPath(); O.moveTo((x + dx - 16) * K, (y + dy) * K); O.lineTo((x + dx + 16) * K, (y + dy) * K); O.lineTo((x + dx + 44) * K, 1700); O.lineTo((x + dx - 44) * K, 1700); O.fill(); O.restore(); }
      for (let i = 0; i < 64; i++) { const ph = wh(i, 31) * 1.5, b = t - T - 0.25 - ph; if (b < 0) continue; const u = (b / 1.5) % 1, m = i + Math.floor(b / 1.5) * 64, h = [[-62, 30], [-4, 48], [56, 60]][i % 3], X = x + h[0] + (wh(m, 32) - 0.5) * (18 + 74 * u), Y = y + h[1] + 400 * u ** 1.6; scrap(f, BIGP[m % 15], X, Y, 0.2 + 0.62 * u * (0.5 + wh(m, 33)), wh(m, 34) * 6 + b * 5 * (m % 2 ? 1 : -1)); } flushF(); }
    cloudStrip(O, "cl_sea", 352, 40 + 14 * t, K); motes(t, 24); flushF();
  },
  // riding through the falling scrap
  ride(t, lt) { O.drawImage(once("sky", () => big(IM.sky_dusk)), 0, 0); for (const [n, y, v] of [["cl_far", 120, 14], ["cl_mid", 190, 34], ["cl_sea", 326, 90]]) cloudStrip(O, n, y, 200 + v * t, K); shipAt(O, "ship_low", 196 - t * 2, 66, 0.56, false); FX.fall({ x0: -10, x1: 290, n: 20, floor: 480, v: 430, z: [0.25, 0.5], dx: -60, g: 1.1 }, t); FX.lines({ kind: "side", n: 18 }, t); const D = P.dodge ? DODGE(P.dodge, t) : [0, 0, 0]; rider(t, { way: [[0, 118, 300], [9, 132, 292]], s: 0.4, talk: P.talk, lt, wind: 1.5, dx: D[0], dy: D[1], roll: D[2] });
    for (const [a, b, x0, y0, x1, y1, z] of P.rocks || []) { if (t < a || t > b) continue; const u = (t - a) / (b - a), x = mixn(x0, x1, u), y = mixn(y0, y1, u ** 1.15); for (let i = 1; i < 9; i++) puff(x - (x1 - x0) * 0.022 * i, y - (y1 - y0) * 0.022 * i, 13 - i, rgba(i < 3 ? CY : VI, 0.4 * (1 - i / 9))); scrap(f, 13, x, y, z, t * 7); scrap(f, 6, x + 12, y + 8, z * 0.8, -t * 6); flushF(); glow(x, y, 60, "#7fdcff", 0.35); }
    FX.fall({ x0: -40, x1: 40, n: 4, floor: 520, v: 640, z: [0.8, 1.5], dx: -30, g: 1.05 }, t + 3); FX.fall({ x0: 262, x1: 330, n: 5, floor: 520, v: 600, z: [0.8, 1.5], dx: -40, g: 1.05 }, t + 5); motes(t, 20); flushF(); },
  // something in the heap: a white cube full of blue light, a hand that reaches for it
  find(t) {
    backdrop(t, 0); const u = smooth(t / 0.7), pu = 0.5 + 0.5 * Math.sin(t * 3.1), cx = 150, cy = 236; glow(cx, cy, 210, "#4fb8ff", 0.34 + 0.12 * pu); O.save(); O.globalCompositeOperation = "lighter"; O.translate(cx * K, (cy - 8) * K); for (let i = 0; i < 9; i++) { const an = -Math.PI * (0.1 + 0.8 * (i + 0.5) / 9) + Math.sin(t * 0.5 + i) * 0.05, w_ = 0.05 + 0.04 * wh(i, 3), L = 1000 + 300 * wh(i, 4), q = O.createLinearGradient(0, 0, Math.cos(an) * L, Math.sin(an) * L), a_ = (0.16 + 0.12 * noise1(t * 0.9 + i * 5, 6)) * (0.4 + 0.6 * u); q.addColorStop(0, rgba("#bff2ff", a_)); q.addColorStop(1, rgba("#5fa0ff", 0)); O.fillStyle = q; O.beginPath(); O.moveTo(0, 0); O.lineTo(Math.cos(an - w_) * L, Math.sin(an - w_) * L); O.lineTo(Math.cos(an + w_) * L, Math.sin(an + w_) * L); O.fill(); } O.restore();
    const heap = (n, sd, y0, sp, z0) => { for (let i = 0; i < n; i++) { const x = 135 + (wh(i, sd) - 0.5) * 300, d = Math.abs(x - cx) / 150, y = y0 + d * sp + wh(i, sd + 1) * 22; scrap(f, BIGP[i % 15], x, y, z0 + wh(i, sd + 2) * 0.7, wh(i, sd + 3) * 6); } }; heap(30, 140, 286, -30, 1.0); flushF();
    { const A = O_A(), s = 1.22; lit(() => { S = 1; g.save(); g.translate(cx, cy); g.rotate(-0.10); g.scale(s, s); const w_ = 46, h_ = 40, e = 17, r = ramp("#c9d6ee", { sh: "#33407c", sk: 0.4 }), top_ = ramp("#eef5ff", { sh: "#6f86c4", sk: 0.4 }), sd_ = ramp("#8fa2cc", { sh: "#262f66", sk: 0.4 }); cel(cut([[-w_, -h_], [w_ - 6, -h_], [w_ - 6, h_], [-w_, h_]]), r, { sh: 9, hl: 4, line: 2.4 }); cel(cut([[-w_, -h_], [-w_ + e, -h_ - e], [w_ - 6 + e, -h_ - e], [w_ - 6, -h_]]), top_, { sh: 4, line: 2.2 }); cel(cut([[w_ - 6, -h_], [w_ - 6 + e, -h_ - e], [w_ - 6 + e, h_ - e], [w_ - 6, h_]]), sd_, { sh: 5, line: 2.2 });
      const c = "#6fe4ff"; for (const [a, b] of [[4.4, 0.9], [1.8, 1]]) { const col = a > 3 ? "#2f7fe8" : c; line(cut([[-w_ + 9, -h_ + 9], [w_ - 15, -h_ + 9], [w_ - 15, h_ - 9], [-w_ + 9, h_ - 9], [-w_ + 9, -h_ + 9]], false), col, a, b); line(circP(-3, 0, 17), col, a, b); line(circP(-3, 0, 9 + pu * 1.6), col, a, b); for (let i = 0; i < 6; i++) { const an = i * TAU / 6 + t * 0.6; line(seg(-3 + Math.cos(an) * 17, Math.sin(an) * 17, -3 + Math.cos(an) * 24, Math.sin(an) * 24), col, a, b); } } g.restore(); }, LIGHT.under, A, { s: 1, x: cx }); O.drawImage(once("armL", () => layer()), 0, 0, W * K, H * K); }
    glow(cx - 3, cy, 54, "#9ff0ff", 0.55 + 0.25 * pu); glow(cx + 6, cy - 46, 70, "#dff8ff", 0.3); heap(26, 240, 322, 0, 1.5); heap(20, 340, 372, 0, 1.7); heap(20, 440, 424, 0, 1.9); heap(16, 540, 468, 0, 2.0); flushF(); fog(f, t, 280, 90, 0.35, 8, "#8fc8ff"); flushF();
    { const k = smooth(clamp((t - 0.1) / 0.95)), x = mixn(-64, 24, k), y = mixn(476, 372, k); bigArm({ w: [x, y], d: [0.60, -0.74, 0.30], m: [0.42, 0.50, -0.76], fa: [-0.48, 0.86, -0.1], size: 150, sh: "open", sleeve: 14, rc: 24 }); } FX.sparks({ x: cx, y: cy - 40, n: 18 }, t); FX.glint({ x: cx, y: cy - 30, w: 130, h: 90, n: 4 }, t); motes(t, 30, "#bff2ff"); flushF();
  },
};
const DODGE = (w, t) => { let j = 0; while (j < w.length - 1 && t >= w[j + 1][0]) j++; const a = w[j], b = w[Math.min(j + 1, w.length - 1)], u = b[0] > a[0] ? smooth(clamp((t - a[0]) / (b[0] - a[0]))) : 0; return [1, 2, 3].map((i) => mixn(a[i], b[i], u)); };
function rider(t, q) {                                                  // Li Yao standing on Small Black in flight
  const [, x0_, y0_] = WAY(q.way, t), x = x0_ + (q.dx || 0), y = y0_ + (q.dy || 0), s = q.s, bob = Math.sin(t * 2.3) * 5 * s / 0.4, an = -0.12 + Math.sin(t * 1.7) * 0.05 + (q.roll || 0), L = LIGHT.dusk; for (let i = 1; i < 20; i++) puff(x - 40 * s / 0.4 * 0.9 - i * 9 * s / 0.4, y + bob + 6 * s / 0.4 + i * 1.6 * s / 0.4, (7 - i * 0.33) * s / 0.4, rgba(i < 4 ? WHT : i < 10 ? CY : VI, 0.5 * (1 - i / 20))); flushF(); glow(x - 40 * s / 0.4, y + bob + 8, 90 * s / 0.4, "#5fd8ff", 0.42);
  const A = once("actorLayer", () => layer()), a2 = A.getContext("2d"); a2.clearRect(0, 0, W, H);
  lit(() => { S = s; g.save(); g.translate(x, y + bob); g.rotate(an); g.scale(s, s); at(-150, 8, 0, () => smallBlack(t, { glow: 1, flap: 8, flapA: 0.2 }), 1.18, 1.18); g.restore(); const c = { ...CAST.liyao, backItem: null }; figure(c, { x, y: y + bob - 292 * s, s, dir: 1, pose: "surf", emo: q.emo || "laugh", E: q.talk ? EMO.shout : null, talk: q.talk ? talkAt(q.lt) : null, t, wind: q.wind || 1.2, goggles: q.goggles ?? 1, rot: an }); }, L, a2, { s, x }); O.drawImage(A, 0, 0, W * K, H * K);
}
// ---------- one frame
const NOFLOOR = { fly: 1, pov: 1, giant: 1, hatch: 1, ride: 1, find: 1, rails: 1, palm: 1 };
window.renderAt = (t0) => {
  LATE = []; const lt = t0, t = t0 + (PARAMS._shotT || 0); { let i = 0; while (i < SETS.length - 1 && t >= (SETS[i + 1].at ?? 1e9)) i++; useSet(i); } window.CAM_T = t; O.setTransform(1, 0, 0, 1, 0, 0); O.globalAlpha = 1; O.globalCompositeOperation = "source-over"; O.imageSmoothingEnabled = false; f.setTransform(1, 0, 0, 1, 0, 0); f.globalAlpha = 1; f.globalCompositeOperation = "source-over"; f.clearRect(0, 0, W, H);
  if (P.scene) SCENES[P.scene](t, lt); else {
    const m = P.move, cam = m ? mixn(m.from, m.to, clamp(t / (m.dur || DURATION))) : (P.cam || 0); backdrop(t, FR === "wide" ? cam : 0); rays(t); if (FR === "wide") { fog(f, t, 214, 110, 0.42, 6); flushF(); }
    const fx = P.fx || [], run = (z) => fx.forEach((q) => { if ((q.z || "front") === z) FX[q.k](q, t); }); run("back");
    const L = [...(P.cast || []).map((q) => [q.ord ?? q.gy ?? PL.floor, () => actor(q, t, lt)]), ...(P.swords || []).map((q) => [q.gy ?? 330, () => swordThing(q, t)]), ...(P.items || []).map((q) => [q.gy ?? 331, () => ITEMS[q.k](q, t)])]; L.sort((a, b) => a[0] - b[0]); let mid = false; for (const [z, fn] of L) { if (!mid && z >= (P.midY ?? 400)) { run("mid"); mid = true; } fn(); } if (!mid) run("mid");
    if (FR === "wide" && IM[P.place + "_fg"] && P.fg !== false) O.drawImage(once("fg", () => big(IM[P.place + "_fg"])), -R4(cam * K * 1.0), 0);
    LATE.forEach((q) => q()); LATE = []; if (FR === "wide") { fog(f, t + 9, 330, 120, 0.3, 11, PL.mist, 2); flushF(); } run("front"); motes(t, FR === "wide" ? 26 : 34); flushF();
  }
  if (P.flash != null) { const a = t - P.flash; if (a >= 0 && a < 0.2) { O.fillStyle = rgba("#e6f8ff", 0.5 * (1 - a / 0.2)); O.fillRect(0, 0, W * K, H * K); } }
  O.drawImage(VIG(), 0, 0); if (P.fade) { const a = clamp(P.fade[2] ? (t - P.fade[0]) / P.fade[1] : 1 - (t - P.fade[0]) / P.fade[1]); O.fillStyle = `rgba(3,3,16,${a})`; O.fillRect(0, 0, W * K, H * K); }
  plates(t); if (P !== PARAMS && PARAMS.plates) { const q = P; P = PARAMS; plates(t); P = q; }
};
const ITEMS = { cpu: (q, t) => { const [, x, y] = q.way ? WAY(q.way, t) : [0, q.x, q.y], arc = q.arc && q.way ? Math.sin(Math.PI * WAY(q.way, t)[0]) * q.arc : 0; if (q.untilT != null && t > q.untilT) return; cpu(x, y - arc + Math.sin(t * 2) * 0.8, q.s || 0.2, t); } };
window.addEventListener("load", () => { memos.forEach((m) => { for (const k in m) delete m[k]; }); window.renderAt(0); });     // pictures are ready only now
