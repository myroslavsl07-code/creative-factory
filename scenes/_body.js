// body.js — the body in a 3/4 view: skeleton with two-bone IK, poses, walk and run cycles, clothes, hands. Origin = the pelvis; the head's centre is at y = -278.
"use strict";
const BUILD = {
  lean: { shN: -58, shF: 47, shY: -204, waN: -35, waF: 32, waY: -84, hiN: -38, hiF: 35, neckW: 14, head: [9, -276], th: 172, sn: 166, up: 120, fo: 106, aw: [22, 18.5, 14], lw: [32, 24, 17], hs: 1 },
  slim: { shN: -48, shF: 38, shY: -202, waN: -28, waF: 25, waY: -88, hiN: -37, hiF: 33, neckW: 11, head: [8, -272], th: 170, sn: 164, up: 114, fo: 102, aw: [17, 14.5, 11], lw: [30, 21, 14], hs: 0.9 },
  strong: { shN: -76, shF: 62, shY: -214, waN: -42, waF: 40, waY: -84, hiN: -43, hiF: 40, neckW: 21, head: [10, -286], th: 178, sn: 170, up: 126, fo: 112, aw: [31, 25, 18], lw: [38, 28, 20], hs: 1.16 },
  fat: { shN: -84, shF: 70, shY: -196, waN: -100, waF: 104, waY: -62, hiN: -84, hiF: 82, neckW: 30, head: [16, -252], th: 128, sn: 122, up: 108, fo: 96, aw: [37, 31, 22], lw: [50, 36, 26], hs: 1.14 },
  stocky: { shN: -70, shF: 58, shY: -198, waN: -54, waF: 54, waY: -76, hiN: -50, hiF: 48, neckW: 20, head: [12, -266], th: 146, sn: 142, up: 112, fo: 100, aw: [29, 24, 18], lw: [39, 29, 21], hs: 1.1 },
  child: { shN: -36, shF: 29, shY: -134, waN: -26, waF: 24, waY: -58, hiN: -27, hiF: 25, neckW: 10, head: [6, -196], th: 98, sn: 94, up: 74, fo: 64, aw: [14, 12, 9], lw: [21, 16, 12], hs: 0.74 },
};
const CYC = {   // eight keys of the thigh (+ forward) and the knee bend, degrees
  run: { th: [38, 22, 0, -26, -32, -6, 30, 52], kn: [16, 40, 30, 12, 46, 104, 112, 62], arm: 1.15, el: 96, lean: 0.24, bob: 13 },
  walk: { th: [23, 13, -1, -14, -19, -4, 16, 25], kn: [4, 15, 6, 4, 24, 54, 42, 10], arm: 0.9, el: 22, lean: 0.045, bob: 5 },
};
const cyc = (a, p) => { const n = a.length, x = ((p % 1) + 1) % 1 * n, i = Math.floor(x), f = x - i, q = (k) => a[(i + k + n) % n]; return 0.5 * (2 * q(0) + (q(1) - q(-1)) * f + (2 * q(-1) - 5 * q(0) + 4 * q(1) - q(2)) * f * f + (3 * q(0) - q(-1) - 3 * q(1) + q(2)) * f * f * f); };
function ik(s, w, a, b, sg) {
  const dx = w[0] - s[0], dy = w[1] - s[1]; let d = Math.hypot(dx, dy); const m = (a + b) * 0.997; let W = w;
  if (d > m) { W = [s[0] + dx / d * m, s[1] + dy / d * m]; d = m; }
  const k = Math.max(Math.abs(a - b) + 0.5, d), c = clamp((a * a + k * k - b * b) / (2 * a * k), -1, 1), an = Math.atan2(W[1] - s[1], W[0] - s[0]) + sg * Math.acos(c);
  return { e: [s[0] + Math.cos(an) * a, s[1] + Math.sin(an) * a], w: W };
}
const NECK = (c, B) => { const [hx, hy] = B.head, n = B.neckW; cel(spl([[hx - n - 12, hy + 26], [hx - n - 7, B.shY - 2], [-n - 16, B.shY + 10], [n + 18, B.shY + 10], [hx + n - 4, B.shY - 6], [hx + n - 2, hy + 40]]), c.skin, { sh: 0, line: 1.5, in: () => { g.fillStyle = c.skin.s; g.fill(spl([[hx - 40, hy + 10], [hx + 40, hy + 10], [hx + n + 6, hy + 60], [hx + 2, hy + 70], [hx - n - 12, hy + 52]])); } }); };
const TOP = {
  // an open windbreaker over a dark shirt, hood down, stand-up collar
  jacket: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, u = T.under || ramp("#1d2238"), y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = T.hem ?? 30, fl = sw(3, 1.2), f2 = sw(5, 1.4), Y = T.yoke || r;
    cel(spl([[a * 0.62, y + 2], [a * 0.92, y + 34], [B.waN - 2, w], [B.hiN - 1, 10], [B.hiF + 1, 10], [B.waF + 2, w], [b * 0.94, y + 34], [b * 0.62, y + 2], [6, y - 8]]), u, { sh: 12, line: 1.4, in: () => { g.fillStyle = u.d; g.fill(spl([[-20, y - 20], [44, y - 20], [40, y + 30], [12, y + 46], [-16, y + 24]])); if (S > 0.25) { crease(4, y + 66, 30, y + 84, 5, 5, u.d); crease(8, w - 6, 27, w - 22, -4, 5, u.d); crease(6, w + 22, 26, w + 8, -4, 5, u.d); line(seg(14, y + 40, 15, 4, 1, 0), u.l, 1.4, 0.5, 0.6); } } });
    if (T.belt) { cel(cut([[B.hiN - 3, -10], [B.hiF + 3, -12, -4], [B.hiF + 3, 6], [B.hiN - 3, 8, 4]]), T.belt, { sh: 4, line: 1.4 }); cel(cut([[8, -13], [26, -14], [26, 8], [8, 9]]), ramp("#a9bad6"), { sh: 3, hl: 2, line: 1.3 }); }
    // far panel
    const fp = cut([[20, y - 10], [b + 2, y + 2, -6], [b + 5, y + 40, -3], [B.waF + 11, w + 6, 4], [B.hiF + 18 + fl, hem - 8, -3], [B.hiF + 8 + fl, hem + 6, -3], [B.hiF - 5 + fl * 0.5, hem - 1, 2], [25, w + 40, -2], [24, y + 60, 2]]); TORSO = [fp]; cel(fp, { ...r, b: mixc(r.b, r.s, 0.45) }, { sh: 12, line: 1.9, in: () => {
      g.fillStyle = mixc(Y.b, Y.s, 0.5); g.fill(cut([[10, y - 30], [80, y - 20, 0], [80, y + 34, 0], [26, y + 42, 3], [18, y + 20, 0]])); line(cut([[80, y + 34], [26, y + 42, 3]], false), r.ink, 1.5, 0.9); if (S < 0.22) return;
      crease(B.waF + 12, w - 18, 27, w + 6, -7, 8, r.d); crease(B.waF + 14, w + 22, 26, w + 30, -5, 7, r.d); crease(B.hiF + 14, 0, 30, hem - 6, 6, 7, r.d); crease(b + 4, y + 52, 26, y + 72, 6, 7, r.d); } });
    // near panel
    const np = cut([[-10, y - 12], [a - 2, y + 2, -7], [a - 5, y + 42, -3], [B.waN - 11, w + 4, 5], [B.hiN - 19 + fl, hem - 4, -4], [B.hiN - 8 + f2, hem + 9, 3], [-18 + fl * 0.5, hem + 5, 4], [4, hem + 7, 3], [7, w + 30, 2], [9, y + 70, -2], [2, y + 20, -2]]);
    TORSO.push(np); cel(np, r, { sh: 13, dsh: 6, hl: 5, line: 1.9, in: () => {
      g.fillStyle = Y.b; const yk = cut([[a - 20, y - 20], [6, y - 30, 0], [8, y + 30, 0], [-22, y + 44, -3], [a - 14, y + 30, -5]]); g.fill(yk); g.save(); g.clip(yk); g.fillStyle = Y.s; g.fill(moved(yk, -8, 13)); g.fillStyle = Y.l; crease(a + 6, y + 4, -14, y - 4, -6, 5, Y.l, 0.7); g.restore(); line(cut([[8, y + 30], [-22, y + 44, -3], [a - 14, y + 30, -5]], false), r.ink, 1.6); line(cut([[8, y + 33.6], [-22, y + 47.6, -3], [a - 14, y + 33.6, -5]], false), r.l, 1.2, 0.9, 0.6);
      if (S < 0.22) return;
      crease(a - 4, y + 56, -14, y + 82, 9, 10, r.s, 0.9); crease(a, y + 72, -26, y + 98, 8, 7, r.d, 0.7, r.l); crease(B.waN - 10, w - 24, 2, w - 2, 10, 10, r.d, 0.75, r.l); crease(B.waN - 12, w + 2, -6, w + 20, 8, 9, r.d, 0.75, r.l); crease(B.waN - 12, w + 26, -14, w + 38, 6, 7, r.s, 0.9); crease(4, w - 16, B.waN + 12, w + 4, -5, 6, r.s, 0.8);
      crease(B.hiN - 12, -14, B.hiN - 6, hem + 2, 7, 8, r.d, 0.7); crease(-14, -10, -10, hem + 4, 5, 8, r.s, 0.9); crease(-4, w + 40, -2, hem, -4, 6, r.s, 0.9);
      blot(-30, 2, 13, 5, 0.3, "#3c3f6e", 0.2); blot(-12, y + 112, 9, 4, -0.4, "#3c3f6e", 0.18); blot(B.hiN + 4, hem - 10, 16, 6, 0.1, "#2c2f58", 0.26);
      const pk = (x, yy, ww, hh, k) => { cel(cut([[x, yy], [x + ww, yy - 2, 0], [x + ww, yy + hh, 0], [x, yy + hh + 2, 0]]), r, { sh: 5, line: 1.4 }); cel(cut([[x - 1.5, yy - 2], [x + ww + 1.5, yy - 4, 0], [x + ww + 1, yy + 8, 0], [x + ww / 2, yy + 13, 0], [x - 1, yy + 10, 0]]), k || r, { sh: 4, hl: 2, line: 1.4 }); if (S > 0.4) { g.fillStyle = "#c9d8f2"; g.fillRect(x + ww / 2 - 1.5, yy + 6, 3, 3); } };
      pk(-35, y + 62, 24, 25); pk(B.waN - 1, -34, 29, 34, Y);
      if (T.patch) { g.fillStyle = T.patch; const q = cut([[a + 9, w + 30], [a + 31, w + 25, 0], [a + 33, w + 45, 0], [a + 12, w + 50, 0]]); g.fill(q); line(q, r.ink, 1.1, 0.7, 0.6); if (S > 0.4) for (let i = 0; i < 5; i++) { line(seg(a + 10 + i * 5, w + 27 - i, a + 11 + i * 5, w + 33 - i), "#e8f0ff", 1.2, 0.9, 0.6); line(seg(a + 13 + i * 5, w + 47 - i, a + 14 + i * 5, w + 52 - i), "#e8f0ff", 1.2, 0.9, 0.6); } }
    } });
    if (S > 0.3) { line(cut([[4, y + 26], [10.5, y + 70, 2], [8.5, w + 30, -2], [5, hem + 4, -2]], false), "#38406a", 3.4, 0.95, 0.9); for (let i = 0; i < 26; i++) { const k = i / 25, X = 6 + Math.sin(k * 3) * 4.4, YY = mixn(y + 28, hem, k); g.fillStyle = i % 2 ? "#aebfe0" : "#5c6892"; g.fillRect(X - 1.6, YY, 3.2, 4); } } else line(cut([[2, y + 22], [9, y + 70, 2], [7, w + 30, -2], [4, hem + 2, -2]], false), r.l, 2.6, 0.9, 0.7);
    if (T.trim) line(cut([[B.hiN - 17 + fl, hem - 9], [B.hiN - 7 + f2, hem + 3, 3], [-18 + fl * 0.5, hem - 1, 4], [4, hem + 1, 3]], false), T.trim, 4, 1, 0.8);
    // collar, far side
    const cy = y - 8, cn = T.collar || r; cel(cut([[20, cy + 2], [25, cy - 26, -3], [38, cy - 24, 0], [39, cy + 6, -4], [27, cy + 34, 0], [21, cy + 18, 0]]), { ...cn, b: mixc(cn.b, cn.s, 0.4) }, { sh: 8, line: 1.7 });
  },
  jacketFront: (c, B, t, br) => {
    const T = c.top, r = T.r, cn = T.collar || r, y = B.shY - br, cy = y - 8, st = T.strap;
    if (st) { // the sword's strap across the chest, with a buckle and two little cases
      const A = [B.shN + 16, y - 4], Z = [B.waF + 13, B.waY + 30], n = [0.62, -0.78], Q = (u, k) => [mixn(A[0], Z[0], u) + n[0] * k + Math.sin(u * Math.PI) * 3, mixn(A[1], Z[1], u) - n[1] * k * -1 + Math.sin(u * Math.PI) * 5];
      const p = new Path2D(); for (let i = 0; i <= 12; i++) p.lineTo(...Q(i / 12, -7)); for (let i = 12; i >= 0; i--) p.lineTo(...Q(i / 12, 7)); p.closePath(); cel(p, st, { sh: 4, hl: 2, line: 1.7 });
      if (S > 0.3) { const pp = new Path2D(); for (let i = 0; i <= 12; i++) pp.lineTo(...Q(i / 12, 4.4)); line(pp, st.l, 1, 0.6, 0.6); }
      const bx = Q(0.33, 0); at(bx[0], bx[1], Math.atan2(Z[1] - A[1], Z[0] - A[0]), () => { cel(cut([[-9, -11], [9, -11], [9, 11], [-9, 11]]), ramp("#9fb0d0"), { sh: 4, hl: 3, line: 1.5 }); g.fillStyle = st.d; g.fillRect(-4.6, -6.4, 9.2, 12.8); });
      for (const u of [0.58, 0.8]) { const q = Q(u, 0); at(q[0], q[1], Math.atan2(Z[1] - A[1], Z[0] - A[0]) - 0.02, () => { cel(cut([[-10, -9], [11, -9], [11, 14, -2], [-10, 14, -2]]), ramp("#46406a"), { sh: 5, hl: 2, line: 1.5 }); cel(cut([[-11.5, -11], [12.5, -11], [12.5, 0], [0, 5], [-11.5, 0]]), ramp("#554d7e"), { sh: 3, line: 1.3 }); g.fillStyle = "#b9c8e6"; g.fillRect(-1.6, -1.6, 3.6, 3.6); }); }
    }
    cel(cut([[-32, cy + 4], [-27, cy - 27, 4], [-9, cy - 22, 2], [3, cy + 6, 4], [8, cy + 30, 0], [-9, cy + 27, 3], [-25, cy + 16, 2]]), cn, { sh: 9, dsh: 4, hl: 3, line: 1.8, in: () => { if (S > 0.25) { crease(-26, cy - 16, 0, cy + 14, -5, 6, cn.s, 0.9); line(cut([[-24, cy - 18], [-10, cy - 14, 2], [0, cy + 10, 3], [4, cy + 24, 0]], false), cn.d, 1.4, 0.6, 0.6); } } });
  },
  // a crossed work tunic with a belt; for the salvagers
  tunic: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, y = B.shY - br, a = B.shN, b = B.shF, w = B.waY, hem = T.hem ?? 44, fl = sw(3, 1.6), fat = B.waF > 80 ? 1 : 0, tr = T.trim || r;
    const body = spl([[-12, y - 12], [a * 0.72, y - 5], [a - 3, y + 12], [a - 2, y + 52], [B.waN - 5, w], [B.hiN - 9, 4], [B.hiN - 13 + fl, hem, 1], [B.hiN + 14 + fl, hem + 11], [-8 + fl, hem + 4], [18 + fl, hem + 12], [B.hiF + 10 + fl, hem - 5, 1], [B.hiF + 8, 0], [B.waF + 5, w], [b + 2, y + 52], [b + 3, y + 10], [b * 0.72, y - 5], [22, y - 10]]);
    TORSO = [body]; cel(body, r, { sh: 16, dsh: 7, hl: 6, line: 2, in: () => {
      // the lap of the tunic crosses over
      g.fillStyle = r.s; g.fill(cut([[b + 20, y], [16, y + 26, 0], [B.waN + 10, w - 6, -14], [B.waN + 26, w + 4, 0], [32, y + 66, 14], [b + 26, y + 60, 0]]));
      if (S > 0.2) {
        const F = (...q) => crease(...q, r.d, 0.78, r.l);
        F(a + 4, y + 58, a + 40, y + 78, 9, 10); F(a + 2, y + 78, a + 30, y + 98, 8, 8); F(b - 2, y + 62, b - 34, y + 80, -8, -9);
        if (fat) { F(B.waN + 4, w + 6, -14, w + 36, 16, 11); F(B.waF - 2, w + 4, 34, w + 36, -16, -11); F(-10, w + 40, 40, w + 40, 7, 7); F(B.waN + 18, w - 34, -10, w - 26, 9, 8); F(B.waF - 14, w - 36, 40, w - 26, -9, -8); }
        else { F(B.waN - 4, w - 16, 0, w + 6, 9, 9); F(B.waN - 5, w + 8, -6, w + 24, 7, 8); F(B.waF + 4, w - 12, 12, w + 6, -7, -8); }
        for (const [x, x1, k] of [[B.hiN + 10, B.hiN + 4, 5], [B.hiN * 0.36, B.hiN * 0.3, 4], [B.hiF * 0.3, B.hiF * 0.34, -4], [B.hiF - 8, B.hiF - 2, -5]]) crease(x, 14, x1 + fl, hem + 4, k, k * 1.6, r.d, 0.8);
      }
      if (T.patch) { g.fillStyle = T.patch; const q = cut([[a + 14, w - 40], [a + 42, w - 46, 0], [a + 44, w - 18, 0], [a + 18, w - 13, 0]]); g.fill(q); line(q, r.ink, 1.1, 0.7, 0.6); for (let i = 0; i < 5; i++) { line(seg(a + 16 + i * 6, w - 43 - i * 1.2, a + 16 + i * 6, w - 37 - i * 1.2), r.h, 1.3, 0.85, 0.6); line(seg(a + 20 + i * 6, w - 17 - i * 1.1, a + 20 + i * 6, w - 11 - i * 1.1), r.h, 1.3, 0.85, 0.6); } }
      blot(20, w + 12, 18, 7, 0.2, "#191a3e", 0.22); blot(B.hiN * 0.5, hem - 14, 20, 7, -0.1, "#191a3e", 0.24);
    } });
    const lap = [[-14, y - 10], [18, y + 34, 4], [B.waF * 0.62, w - 34, 6]]; line(cut([[24, y - 10], [18, y + 30, -2]], false), tr.ink, 10, 1, 1); line(cut([[24, y - 10], [18, y + 30, -2]], false), tr.s, 7, 1, 1); line(cut(lap, false), tr.ink, 11.6, 1, 1); line(cut(lap, false), tr.b, 8, 1, 1); if (S > 0.3) line(cut(lap.map(([x, yy, k]) => [x - 1.4, yy - 1.6, k]), false), tr.l, 2, 0.9, 0.6);
    const by = fat ? -4 : -14; if (T.belt) {
      cel(cut([[B.hiN - 11, by - 11], [B.hiF + 9, by - 14, -9], [B.hiF + 9, by + 8, 0], [B.hiN - 11, by + 12, 9]]), T.belt, { sh: 7, hl: 3, line: 1.7 }); if (S > 0.35) for (let i = 0; i < 9; i++) { g.fillStyle = "#a9b8d8"; const u = i / 8, X = mixn(B.hiN, B.hiF, u); g.fillRect(X, by - 2 + Math.sin(u * Math.PI) * 6, 2.6, 2.6); }
      cel(cut([[14, by - 14], [40, by - 16, 0], [41, by + 13, 0], [15, by + 16, 0]]), ramp("#9fb0d0"), { sh: 6, hl: 4, line: 1.6 }); g.fillStyle = T.belt.d; g.fillRect(20, by - 7, 14, 14); g.fillStyle = "#c33a52"; g.fillRect(24, by - 3, 6, 6);
      const po = T.pouch || ramp("#4a3f68"); cel(cut([[B.hiN + 4, by + 2], [B.hiN + 34, by + 6, 0], [B.hiN + 33, by + 38, 3], [B.hiN + 6, by + 35, 3]]), po, { sh: 7, hl: 2, line: 1.6 }); cel(cut([[B.hiN + 2, by], [B.hiN + 36, by + 4, 0], [B.hiN + 35, by + 18, 0], [B.hiN + 19, by + 24, 0], [B.hiN + 3, by + 15, 0]]), po, { sh: 4, line: 1.4 });
      if (fat) { at(B.hiF - 22, by + 8, 0.1, () => { cel(cut([[-5, 0], [5, 0], [5, 52], [-5, 52]]), ramp("#8494b8"), { sh: 3, hl: 2, line: 1.6 }); cel(cut([[-13, 48], [-4, 44, -3], [4, 44, 0], [13, 48, -3], [14, 66, -3], [5, 70, 0], [4, 58, 2], [-4, 58, 0], [-5, 70, 2], [-14, 66, -3]]), ramp("#9fb0d0"), { sh: 4, hl: 2, line: 1.6 }); }); }
    }
  },
  tunicFront: (c, B, t, br) => {
    const T = c.top, y = B.shY - br; if (T.strap) { const A = [B.shF - 6, y - 4], Z = [B.waN + 7, B.waY + 26], mx = (A[0] + Z[0]) / 2 + 10, my = (A[1] + Z[1]) / 2 + 16; for (const [c_, w_] of [[T.strap.ink, 19], [T.strap.b, 15.6]]) line(cut([A, [mx, my, 5], [Z[0], Z[1], 7]], false), c_, w_, 1, 1); line(cut([[A[0] - 2, A[1] - 4], [mx - 3, my - 5, 5], [Z[0] - 1, Z[1] - 6, 7]], false), T.strap.l, 2.2, 0.8, 0.7); line(cut([[A[0] + 3, A[1] + 5], [mx + 4, my + 5, 5], [Z[0] + 2, Z[1] + 6, 7]], false), T.strap.d, 3, 0.8, 0.7);
      for (const [u, k] of [[0.3, 0], [0.62, 1]]) at(mixn(A[0], Z[0], u) + 7, mixn(A[1], Z[1], u) + 11, 0.68, () => { if (k) { cel(cut([[-12, -12], [12, -12], [12, 14, -2], [-12, 14, -2]]), ramp("#5b4f80"), { sh: 5, hl: 2, line: 1.6 }); cel(cut([[-13.5, -14], [13.5, -14], [13.5, 1], [0, 6], [-13.5, 1]]), ramp("#6a5d92"), { sh: 3, line: 1.4 }); g.fillStyle = "#c9d8f2"; g.fillRect(-2, -3, 4, 4); } else { cel(cut([[-11, -12], [11, -12], [11, 12], [-11, 12]]), ramp("#9fb0d0"), { sh: 4, hl: 3, line: 1.6 }); g.fillStyle = T.strap.d; g.fillRect(-5, -7, 10, 14); } }); }
    if (T.pad) { cel(spl([[B.shN - 14, y + 34], [B.shN - 20, y + 6], [B.shN + 2, y - 18], [B.shN + 34, y - 14], [B.shN + 36, y + 8], [B.shN + 16, y + 34]]), T.pad, { sh: 9, dsh: 4, hl: 5, line: 1.9, in: () => { line(spl([[B.shN - 15, y + 20], [B.shN + 4, y - 4], [B.shN + 34, y - 2]], false), T.pad.d, 2.4, 0.9, 0.8); for (const [x, yy] of [[-8, 12], [10, -6], [26, -8]]) { g.fillStyle = T.pad.h; g.fillRect(B.shN + x, y + yy, 3.4, 3.4); } blot(B.shN + 8, y + 18, 9, 5, 0.4, "#5a3a5a", 0.5); } }); }
  },
  vest: (c, B, t, br, sw) => {
    const T = c.top, r = T.r, u = T.under || ramp("#9fb3cf"), y = B.shY - br, a = B.shN, b = B.shF, w = B.waY;
    const vp = spl([[a * 0.7, y - 2], [a, y + 26], [B.waN - 3, w], [B.hiN - 3, 14], [B.hiF + 3, 14], [B.waF + 3, w], [b, y + 26], [b * 0.7, y - 2], [6, y - 10]]); TORSO = [vp]; cel(vp, u, { sh: 13, dsh: 5, line: 1.7, in: () => { if (S > 0.2) { crease(0, y + 60, 26, y + 74, 5, 6, u.d, 0.8, u.l); crease(4, w - 4, 26, w - 18, -4, -6, u.d, 0.8, u.l); crease(4, w + 24, 26, w + 10, -4, -6, u.d, 0.8, u.l); } } });
    const D = (q, k) => cel(q, k, { sh: 12, dsh: 5, hl: 4, line: 1.9, in: () => { if (S < 0.2) return; crease(a + 10, y + 58, -12, y + 84, 8, 9, r.d, 0.75, r.l); crease(B.waN - 6, w - 14, -2, w + 6, 8, 9, r.d, 0.75, r.l); crease(B.waN - 6, w + 16, -6, w + 30, 6, 7, r.d, 0.75, r.l); crease(b - 8, y + 64, 26, y + 86, -7, -8, r.d, 0.75, r.l); crease(B.waF + 6, w - 8, 26, w + 10, -6, -7, r.d, 0.75, r.l); } });
    D(cut([[24, y - 6], [b * 0.84, y + 2, -2], [b * 0.98, y + 44, 4], [B.waF + 8, w, -3], [B.hiF + 8, 18, -2], [18, 24, 2], [22, w, 0], [22, y + 40, 0]]), { ...r, b: mixc(r.b, r.s, 0.4) }); D(cut([[-14, y - 8], [a * 0.84, y + 2, -3], [a * 0.98, y + 44, 5], [B.waN - 8, w, 3], [B.hiN - 9, 22, -2], [2, 27, 4], [8, w, 0], [-2, y + 40, 0]]), r);
    if (S > 0.3) { line(cut([[-13, y - 4], [-1, y + 40, 0], [8, w, 0], [2, 25, 0]], false), r.l, 2, 0.8, 0.6); for (let i = 0; i < 3; i++) { g.fillStyle = "#b3c2de"; g.fillRect(-4 + i * 2.6, y + 64 + i * 34, 4, 4); } }
    if (T.belt) { cel(cut([[B.hiN - 8, -8], [B.hiF + 8, -11, -6], [B.hiF + 8, 7, 0], [B.hiN - 8, 11, 6]]), T.belt, { sh: 5, hl: 2, line: 1.6 }); cel(cut([[8, -13], [28, -14], [28, 9], [8, 11]]), ramp("#9fb0d0"), { sh: 4, hl: 3, line: 1.5 }); }
    if (T.chain) for (let i = 0; i < 13; i++) { const k = i / 12, X = mixn(-20, 32, k), Y = y + 4 + Math.sin(k * Math.PI) * 44; cel(spl([[X - 3.4, Y], [X, Y - 3], [X + 3.4, Y], [X, Y + 3]]), ramp("#b8c6dc"), { sh: 1.6, line: 1.2 }); if (i === 6) cel(cut([[X - 5, Y + 3], [X + 5, Y + 3], [X, Y + 26, 3]]), ramp("#e8eefa"), { sh: 4, line: 1.4 }); }
  },
};
const FOOT = {
  boot: (r, sole) => { cel(cut([[-17, -46], [17, -46, -3], [18, -12, 2], [34, -2, 3], [46, 11, -4], [47, 20, -1], [-20, 21, 0], [-20, 0, -2]]), r, { sh: 8, hl: 3.4, line: 1.8 }); cel(cut([[-21, 18], [48, 17, 0], [48, 25, -2], [-21, 26, 0]]), sole || ramp("#11142a"), { sh: 0, line: 1.4 }); if (S > 0.26) { line(seg(-17, -36, 17, -37, 0, 3), r.d, 2, 0.8, 0.7); line(seg(-14, -8, 18, -13, 2, 5), r.d, 1.8, 0.7, 0.7); for (let i = 0; i < 3; i++) line(seg(12 + i * 4, -28 + i * 9, 20 + i * 5, -30 + i * 10), r.l, 1.7, 0.8, 0.6); } },
  wrap: (r, sole, c) => { cel(cut([[-15, -46], [15, -46, -2], [16, -10, 2], [32, 0, 3], [43, 13, -4], [44, 22, -1], [-18, 22, 0], [-18, 0, -2]]), r, { sh: 8, line: 1.8 }); if (S > 0.22) for (let i = 0; i < 6; i++) line(seg(-17, -40 + i * 9, 18 + (i > 3 ? (i - 3) * 8 : 0), -44 + i * 10, 0, 4), r.d, 1.7, 0.75, 0.7); cel(cut([[-20, 19], [45, 18, 0], [45, 26, -2], [-20, 26, 0]]), ramp("#23203a"), { sh: 0, line: 1.3 }); },
};
function leg(c, B, hip, k, foot, near, fr = 0) {
  const P = c.bottom, r = near ? P.r : { ...P.r, b: mixc(P.r.b, P.r.s, 0.55), l: P.r.b }, L = B.lw, lo = P.loose ?? 1, a = Math.atan2(foot[1] - k[1], foot[0] - k[0]) - Math.PI / 2, m = (p, q, u) => [mixn(p[0], q[0], u), mixn(p[1], q[1], u)], t1 = m(hip, k, 0.45), c1 = m(k, foot, 0.34), e = m(k, foot, P.tuck ? 0.72 : 0.95), sh = c.shoes;
  at(foot[0], foot[1], a * 0.75 + fr, () => FOOT[sh.k || "boot"](near ? sh.r : { ...sh.r, b: mixc(sh.r.b, sh.r.s, 0.55) }, sh.sole, c), B.hs, B.hs);
  cel(tube([[hip[0], hip[1] - 8, L[0]], [t1[0], t1[1], L[0] * 0.96 * lo], [k[0], k[1], L[1] * 1.04 * lo], [c1[0], c1[1], L[1] * 1.02 * lo], [e[0], e[1], L[2] * (P.tuck ? 1.24 : 1.1) * lo]], { flat1: 1 }), r, { sh: 13, dsh: 6, hl: near ? 4 : 0, line: 2, in: () => {
    if (S < 0.2) return; const d = Math.atan2(k[1] - hip[1], k[0] - hip[0]);
    for (const [u, x0, x1, b] of [[0.10, -30, 4, 9], [0.22, 30, 2, -7], [0.80, -28, 0, 8], [0.92, -26, 6, 9], [1.05, 26, 0, 8]]) { const q = [hip[0] + (k[0] - hip[0]) * u, hip[1] + (k[1] - hip[1]) * u]; crease(q[0] + x0, q[1] - 6, q[0] + x1, q[1] + 5, b * 0.6, b > 0 ? 7 : -7, r.d, 0.8, r.l); }
    for (const [u, a, b] of [[0.5, -20, 6], [0.64, 19, -2], [0.72, -18, 4]]) { const z = m(k, foot, u); crease(z[0] + a, z[1] - 6, z[0] + b, z[1] + 4, 5, 6, r.d, 0.8, r.l); }
    if (P.pocket && near) { const q = m(hip, k, 0.52); at(q[0] - 9, q[1], d - Math.PI / 2, () => { cel(cut([[-17, -20], [13, -20], [14, 22], [-17, 23]]), r, { sh: 4, line: 1.5 }); cel(cut([[-19, -24], [15, -24], [15, -9], [-2, -4], [-19, -9]]), r, { sh: 4, line: 1.5 }); }); }
  } });
  if (P.pad && near) at(k[0] + 4, k[1], Math.atan2(foot[1] - hip[1], foot[0] - hip[0]) - Math.PI / 2, () => cel(cut([[-15, -22], [17, -22, -4], [20, 6, -3], [2, 26, -4], [-15, 8, -3]]), P.pad, { sh: 6, hl: 4, line: 1.7 }));
}
// ---------- the whole figure. o: {x, gy (the floor) or y (pelvis), s, dir, pose, pose2, k (0..1 from pose to pose2), emo, t, talk, wind, hold, back}
function solve(c, o) {
  const B = c.B, t = o.t || 0, cy = CYC[o.pose];
  if (cy) {
    const p = (o.ph || 0) + t * (o.rate || (o.pose === "run" ? 1.45 : 0.92)), J = { cyc: 1, lean: cy.lean };
    const L = (ph) => { const th = cyc(cy.th, ph) * Math.PI / 180, kn = cyc(cy.kn, ph) * Math.PI / 180, k = [Math.sin(th) * B.th, Math.cos(th) * B.th], a = th - kn; return { k, f: [k[0] + Math.sin(a) * B.sn, k[1] + Math.cos(a) * B.sn], r: clamp(-a * 0.35 + (o.pose === "run" ? Math.max(0, kn - 0.8) * 0.5 : 0), -0.4, 0.9) }; };
    J.ln = L(p); J.lf = L(p + 0.5); J.low = Math.max(J.ln.f[1], J.lf.f[1]) + 24 * B.hs; J.bob = Math.abs(Math.sin(p * TAU)) * cy.bob;
    const A = (ph, S0, near) => { const a = -cyc(cy.th, ph) * cy.arm * Math.PI / 180, e = (cy.el + Math.max(0, a * 40)) * Math.PI / 180, f = a + e, k = near ? 1 : -1, zz = o.pose === "run" ? 0.16 : 0.05, E = [S0[0] + Math.sin(a) * B.up * 0.99 - (near ? 5 : -5), S0[1] + Math.cos(a) * B.up * 0.99, S0[2] + 10 * k], d = v3.n([Math.sin(f), Math.cos(f), zz * k]); return { E, W: v3.add(E, d, B.fo), d }; };
    J.A = A; J.p = p; return J;
  }
  const a = POSE[o.pose || "stand"], b = o.pose2 ? POSE[o.pose2] : a, k0 = clamp(o.k ?? 1), k = o.pose2 ? smooth(k0) * 0.45 + (1 - (1 - k0) ** 3) * 0.55 : 0, V = (p, q) => [mixn(p[0], q[0], k), mixn(p[1], q[1], k)], q = { a, b, k, lean: mixn(a.lean || 0, b.lean || 0, k), drop: mixn(a.drop || 0, b.drop || 0, k) };
  const ks = (B.th + B.sn) / 338; q.legs = [V(a.legs[0], b.legs[0]), V(a.legs[1], b.legs[1])].map((f) => [f[0] * (B.hiF / 35 * 0.5 + 0.5), f[1] * ks - q.drop * 0]); q.low = Math.max(q.legs[0][1], q.legs[1][1]) + 24 * B.hs; return q;
}
function figure(c, o) {
  const B = c.B, t = o.t || 0, q = solve(c, o), br = Math.sin(t * 1.95 + (c.seed || 0)) * 1.7, w = o.wind || 0, sw = (i, a = 1) => (Math.sin(t * 1.7 + i * 1.9 + (c.seed || 0)) * 1.5 + w * (4 + Math.sin(t * 6 + i * 1.7) * 2.4)) * a;
  const s = o.s, y = o.gy != null ? o.gy - q.low * s : o.y, lean = (q.lean || 0) + (o.lean || 0);
  S = s; FLIP = o.dir < 0 ? -1 : 1; g.save(); g.translate(o.x, y - (q.bob || 0) * s); g.scale(s * FLIP * (o.thin || 1), s); if (o.rot) g.rotate(o.rot);
  const A = armsOf(c, q, o, br, lean), zn = armShape(c, B, A.n, true), zf = armShape(c, B, A.f, false); let tor = null;
  const put = (z, h) => { if (h) h.f(h.under ? gripOf(z).fist : gripOf(z).palm, gripOf(z).an, c, z); };
  const hold = (near) => (near ? o.holdN : o.holdF);
  // hand and forearm: the cuff lies over the wrist; if the forearm comes to the viewer the hand comes out of the cuff; a pole or a sword goes between them
  const fore = (z, over) => { const h = hold(z.near), out = z.f > 0.42; if (!out) partH(c, B, z); partF(c, B, z, tor, over); partW(c, B, z); if (h && h.under) { put(z, h); partH(c, B, z, true); } else if (out) partH(c, B, z, true); if (h && !h.under) put(z, h); };
  const legs = (near) => { if (o.nolegs) return; const hip = near ? [B.hiN * 0.52, 2] : [B.hiF * 0.52, 0]; if (q.cyc) { const l = near ? q.ln : q.lf; leg(c, B, hip, [hip[0] + l.k[0], hip[1] + l.k[1]], [hip[0] + l.f[0], hip[1] + l.f[1]], near, l.r); } else { const f = q.legs[near ? 0 : 1], z = ik(hip, f, B.th, B.sn, -1); leg(c, B, hip, z.e, z.w, near); } };
  const upper = (f) => { g.save(); g.rotate(lean); f(); g.restore(); };
  const hd = (f) => upper(() => { const [hx, hy] = B.head; g.translate(hx, hy - br * 1.15 + (o.nod || 0)); g.rotate(-lean * 0.55 + (c.tilt || 0) + (o.tilt || 0) + Math.sin(t * 0.9 + (c.seed || 0) * 2) * 0.012); const k = B.hs === 0.74 ? 0.94 : 1; g.scale(k, k); f(); });
  const hs = HAIR[c.hair?.style] || HAIR.none, E = o.E || EMO[o.emo || "calm"], ho = { talk: o.talk, wind: w, goggles: o.goggles, gogglesOn: o.gogglesOn, blink: o.blink }, hsw = (i, a = 1) => (Math.sin(t * 1.9 + i * 1.7) * 1.3 + w * (-3 - Math.sin(t * 5.2 + i * 2.1) * 2)) * a;
  if (c.backItem && !o.nosword) upper(() => c.backItem(t, sw));
  if (A.n.z === "back") { partU(c, B, zn); fore(zn); }
  hd(() => { if (hs.back) hs.back(c, c.hair.r, t, hsw); });
  if (c.hood) upper(() => cel(spl([[-44, B.shY + 14 - br], [-54, B.shY - 14 - br], [-34, B.shY - 32 - br], [4, B.shY - 26 - br], [26, B.shY - 8 - br], [10, B.shY + 20 - br]]), c.hood, { sh: 8, line: 1.7 }));
  if (!A.ord) partU(c, B, zf); if (!A.ord && A.f.z !== "front") fore(zf);
  legs(false); legs(true);
  upper(() => { NECK(c, B); TOP[c.top.k](c, B, t, br, sw); }); tor = TORSO.map((p) => rotPath(p, lean));
  hd(() => head(c, E, t, ho));
  upper(() => { TOP[c.top.k + "Front"]?.(c, B, t, br, sw); c.chest?.(B, br, t, sw); });
  if (A.ord) { const Q = { nU: () => partU(c, B, zn, tor, 1), fU: () => partU(c, B, zf, tor, 1), nF: () => { partF(c, B, zn); partW(c, B, zn); }, fF: () => { partF(c, B, zf); partW(c, B, zf); }, nH: () => partH(c, B, zn), fH: () => partH(c, B, zf) }; for (const k of A.ord) Q[k](); }
  else { if (A.f.z === "front") fore(zf, true); if (A.n.z !== "back") { partU(c, B, zn, tor, 1); fore(zn); } }
  g.restore(); FLIP = 1; return { y, low: q.low };
}
