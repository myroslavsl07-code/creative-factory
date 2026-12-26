// _head.js — anime heads in 3/4 view (facing right; dir -1 mirrors). Unit space: head centre (0,0), chin y≈48, 100 units = head height.
// drawHead(gg, {who:"liyao"|"leung", x, y, s (px per unit), dir, mood, lid, blink, look:[dx,dy], goggles:"forehead"|"eyes"|"none", t, light:[lx,ly], between: fn})
// moods liyao: smug | calm | shout | worried | grin;  leung: shout | grin | worried | calm.   Draw order: back hair → between() (body) → face → lashes/brows/mouth → front hair → goggles.
const SK = { base: C.skin, shade: C.skin_d, deep: mix(C.skin_d, C.swamp_d, 0.35), hi: mix(C.skin, C.white, 0.35), blush: mix(C.skin, C.red, 0.3) };
const HAIR = { hi: C.steel_l, mid: mix(C.dusk, C.steel, 0.35), base: C.dusk, deep: C.night, dark: C.deep };
function headCtx(o) { const s = o.s, dir = o.dir || 1, ox = o.x, oy = o.y; return { s, dir, ox, oy, U: (ux, uy) => [ox + dir * ux * s, oy + uy * s], bx: ox - 80 * s, by: oy - 95 * s, bw: 160 * s, bh: 200 * s }; }
function inUnit(q, H, fn) { q.save(); q.translate(H.ox, H.oy); q.scale(H.dir * H.s, H.s); fn(q); q.restore(); }
function lock(q, B0, c0, T, c1, B1) { q.beginPath(); q.moveTo(B0[0], B0[1]); q.quadraticCurveTo(c0[0], c0[1], T[0], T[1]); q.quadraticCurveTo(c1[0], c1[1], B1[0], B1[1]); q.closePath(); }
// tapered curved strand: spine = cubic [p0,c1,c2,p1], width w at the root → 0 at the tip; shift = sideways offset of the highlight
function strandPts(sp, w, n = 16, belly = 0.6) { const L = [], Rr = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t, x = u*u*u*sp[0][0]+3*u*u*t*sp[1][0]+3*u*t*t*sp[2][0]+t*t*t*sp[3][0], y = u*u*u*sp[0][1]+3*u*u*t*sp[1][1]+3*u*t*t*sp[2][1]+t*t*t*sp[3][1];
    const dx = 3*u*u*(sp[1][0]-sp[0][0])+6*u*t*(sp[2][0]-sp[1][0])+3*t*t*(sp[3][0]-sp[2][0]), dy = 3*u*u*(sp[1][1]-sp[0][1])+6*u*t*(sp[2][1]-sp[1][1])+3*t*t*(sp[3][1]-sp[2][1]), m = Math.hypot(dx, dy) || 1, nx = -dy / m, ny = dx / m;
    const ww = w * Math.pow(1 - t, 0.85) * (1 + belly * Math.sin(Math.PI * Math.min(1, t * 1.3)) * 0.3) / 2; L.push([x + nx * ww, y + ny * ww]); Rr.push([x - nx * ww, y - ny * ww]); } return L.concat(Rr.reverse()); }
function strand(q, sp, w, tones, hl = true) { const pts = strandPts(sp, w); q.beginPath(); pts.forEach(([x, y], i) => (i ? q.lineTo(x, y) : q.moveTo(x, y))); q.closePath(); q.fillStyle = K(tones[0]); q.fill();
  if (tones[1]) { const p2 = strandPts(sp, w * 0.5).map(([x, y]) => [x, y]); q.save(); q.beginPath(); pts.forEach(([x, y], i) => (i ? q.lineTo(x, y) : q.moveTo(x, y))); q.closePath(); q.clip(); q.translate(0.9 * w * 0.12, -0.9 * w * 0.1); q.beginPath(); p2.forEach(([x, y], i) => (i ? q.lineTo(x, y) : q.moveTo(x, y))); q.closePath(); q.fillStyle = K(tones[1]); q.fill(); q.restore(); }
  if (tones[2]) { const p3 = strandPts([[sp[0][0], sp[0][1]], sp[1], sp[2], sp[3]], w * 0.16, 14, 0); q.save(); q.beginPath(); pts.forEach(([x, y], i) => (i ? q.lineTo(x, y) : q.moveTo(x, y))); q.closePath(); q.clip(); q.translate(w * 0.18, -w * 0.06); q.beginPath(); p3.forEach(([x, y], i) => (i ? q.lineTo(x, y) : q.moveTo(x, y))); q.closePath(); q.fillStyle = K(tones[2]); q.fill(); q.restore(); } }
function ubez(gg, H, pts, col, w = 1, wEnd = null) { pbez(gg, pts.map(([x, y]) => H.U(x, y)), col, w, wEnd); }
function eyeShape(ex, ey, a, b, lid, side, tilt) { // side -1 near eye (outer = -x), +1 far eye (outer = +x)
  const O = [ex + side * a, ey - tilt], I = [ex - side * a, ey + 1.6], tp = b * 1.7 * (1 - lid * 0.85);
  return { O, I, up: [O, [ex + side * a * 0.75, ey - tp - tilt * 0.8], [ex - side * a * 0.3, ey - tp * 1.02], I], low: [I, [ex - side * a * 0.35, ey + b * 1.05], [ex + side * a * 0.45, ey + b * 1.0], O] };
}
function eyePath(q, E) { q.beginPath(); q.moveTo(...E.O); q.bezierCurveTo(...E.up[1], ...E.up[2], ...E.I); q.bezierCurveTo(...E.low[1], ...E.low[2], ...E.O); q.closePath(); }
function drawEye(q, E, ex, ey, a, b, look, col) {
  q.save(); eyePath(q, E); q.clip();
  q.fillStyle = K(col.white || C.white); q.fillRect(ex - a * 2, ey - b * 3, a * 4, b * 6);
  q.fillStyle = K(mix(C.skin_d, C.ice, 0.4)); q.fillRect(ex - a * 2, ey - b * 3, a * 4, b * 1.3); // lid shadow on the white
  const ix = ex + look[0] * a * 0.4, iy = ey + 0.4 + look[1] * b * 0.5, rx = a * (col.irx || 0.5), ry = b * (col.iry || 1.25);
  bevel(q, (qq) => { qq.beginPath(); qq.ellipse(ix, iy, rx, ry, 0, 0, TAU); }, [col.lit, col.mid, col.dark], 0, 1, ry * 0.42);
  q.fillStyle = K(C.ink); q.beginPath(); q.ellipse(ix, iy + 0.5, rx * 0.46, ry * 0.5, 0, 0, TAU); q.fill();
  q.fillStyle = K(C.white); q.beginPath(); q.ellipse(ix - rx * 0.38, iy - ry * 0.42, rx * 0.34, ry * 0.26, 0, 0, TAU); q.fill();
  q.beginPath(); q.ellipse(ix + rx * 0.45, iy + ry * 0.48, rx * 0.17, ry * 0.12, 0, 0, TAU); q.fill();
  q.restore(); return [ix, iy, rx, ry];
}
const EYE_LY = { white: C.white, lit: mix(C.glow, C.white, 0.15), mid: C.glow_d, dark: mix(C.glow_d, C.ink, 0.62) };
const EYE_LEUNG = { white: C.white, lit: mix(C.steel_l, C.skin, 0.3), mid: C.steel, dark: C.deep, irx: 0.62, iry: 1.1 };

// ================= LI YAO =================
function liyaoHair(H, which) { // strands, back to front; light from the upper right
  const T3 = [HAIR.deep, HAIR.base, HAIR.mid], T4 = [HAIR.deep, HAIR.base, HAIR.hi], T2 = [HAIR.dark, HAIR.deep, HAIR.base];
  if (which === "back") return [
    [[[-24, -52], [-46, -50], [-50, -20], [-44, 8]], 22, T2], [[[-28, -30], [-52, -12], [-52, 20], [-44, 40]], 18, T2], [[[-20, -20], [-40, 10], [-42, 34], [-32, 58]], 16, T2], [[[-8, -40], [-34, 0], [-30, 30], [-18, 62]], 14, T2],
  ];
  if (which === "top") return [
    [[[-30, -52], [-36, -60], [-40, -68], [-42, -78]], 20, T3], [[[-14, -58], [-16, -68], [-16, -78], [-12, -86]], 20, T4], [[[6, -60], [6, -70], [10, -78], [16, -82]], 18, T3], [[[24, -56], [26, -64], [32, -70], [40, -70]], 16, T4], [[[38, -46], [44, -50], [48, -54], [52, -52]], 10, T3],
  ];
  return [  // fringe: roots under the goggle strap
    [[[18, -46], [34, -44], [42, -28], [36, -8]], 17, T4], [[[4, -48], [20, -42], [25, -26], [20, -4]], 15, T3], [[[-10, -50], [6, -42], [8, -26], [3, -10]], 14, T4], [[[-24, -48], [-12, -40], [-12, -24], [-17, -6]], 13, T3], [[[-36, -42], [-34, -26], [-26, -4], [-20, 26]], 11, T3],
  ];
}
function liyaoHead(gg, o) {
  const bl = (spr) => { blit(gg, spr); (o.lights || []).forEach((Lg) => lightOn(gg, spr, Lg.x, Lg.y, Lg.r, Lg.col, Lg.a, Lg.steps, Lg.ry)); };
  const H = headCtx(o), s = o.s, mood = o.mood || "smug", small = s * PXD < 0.9;
  const blink = o.blink || 0, look = o.look || [0.55, 0.2];
  const lidBy = { smug: 0.4, calm: 0.12, shout: -0.1, worried: 0.05, grin: 0.28 }[mood] ?? 0.2, lid = Math.min(1, Math.max(0, (o.lid ?? lidBy) + blink * 1.2));
  const BR = { smug: { n: [[-12, -12], [-3, -15.5], [9, -14.5]], f: [[19, -20.5], [26, -23], [32, -18]] }, calm: { n: [[-14, -13], [-3, -17], [10, -15]], f: [[19, -17], [26, -19], [32, -15]] }, shout: { n: [[-14, -9], [-2, -12], [11, -18]], f: [[20, -20], [27, -17], [32, -11]] }, worried: { n: [[-14, -16], [-3, -15], [10, -10]], f: [[19, -11], [26, -14], [32, -18]] }, grin: { n: [[-14, -14], [-3, -18], [10, -16]], f: [[19, -18], [26, -22], [32, -17]] } }[mood];
  const wide = mood === "shout" ? -1.2 : 0;
  const nE = eyeShape(1, 2, 11.5, 6.2, lid, -1, 1.2 + wide), fE = eyeShape(26.5, 2.4, 6.4, 5.6, lid, 1, 0.8 + wide);
  const bk = sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => {
    bevel(u, (v) => smoothPath(v, [[-40, -30], [-36, -54], [-16, -66], [8, -68], [30, -60], [42, -42], [36, -14], [20, 0], [-10, 8], [-30, 8]], true), [HAIR.mid, HAIR.base, HAIR.deep], 0.7, -1, 3);
    liyaoHair(H, "back").forEach(([sp, w, tn]) => strand(u, sp, w, tn));
  }));
  bl(bk);
  bl(sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => { u.fillStyle = K(SK.shade); poly(u, [[-12, 30], [-11, 76], [18, 78], [19, 38]]); u.fill();
    u.fillStyle = K(SK.deep); u.beginPath(); u.moveTo(-12, 34); u.quadraticCurveTo(4, 56, 19, 42); u.lineTo(19, 56); u.quadraticCurveTo(4, 70, -12, 52); u.fill();
    u.fillStyle = K(SK.base); poly(u, [[13, 56], [15, 76], [18, 78], [19, 50]]); u.fill(); })));
  if (o.between) o.between(H);
  const faceP = (v) => smoothPath(v, [[-27, -34], [-14, -48], [10, -52], [26, -42], [33, -26], [34, -8], [33, 8], [31, 22], [28, 34], [22, 46], [15, 50], [6, 47], [-6, 41], [-17, 33], [-24, 21], [-28, 5], [-30, -14]], true);
  const face = sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => {
    u.fillStyle = K(SK.base); faceP(u); u.fill();
    u.save(); faceP(u); u.clip();
    u.fillStyle = K(SK.hi); u.fillRect(31.6, -30, 4, 60);
    u.fillStyle = K(SK.shade); liyaoHair(H, "front").forEach(([sp, w]) => { u.save(); u.translate(1.2, 5.5); const pts = strandPts(sp, w * 1.05); u.beginPath(); pts.forEach(([x, y], i) => (i ? u.lineTo(x, y) : u.moveTo(x, y))); u.closePath(); u.fill(); u.restore(); });
    u.fillStyle = K(SK.shade); u.beginPath(); u.rect(-40, -60, 90, 22); u.fill();
    u.fillStyle = K(SK.shade); u.beginPath(); u.ellipse(-25, 16, 8, 24, 0.15, 0, TAU); u.fill();
    u.fillStyle = K(SK.blush); u.beginPath(); u.ellipse(-1, 20, 5, 1.6, 0, 0, TAU); u.fill();
    u.fillStyle = K(SK.shade); u.beginPath(); u.moveTo(-18, 34); u.quadraticCurveTo(4, 48, 24, 44); u.lineTo(22, 50); u.lineTo(-20, 50); u.fill();
    u.restore();
    bevel(u, (v) => { v.beginPath(); v.ellipse(-27, 6, 5, 9.5, 0.1, 0, TAU); }, [SK.base, SK.shade, SK.deep], 1, -0.3, 2);
    if (blink < 0.9) { drawEye(u, nE, 1, 2, 11.5, 6.2, look, EYE_LY); drawEye(u, fE, 26.5, 2.4, 6.4, 5.6, look, EYE_LY); }
  }));
  bl(face);
  // plotted details
  const ink = C.ink, lash = mix(C.ink, C.swamp_d, 0.25), lw = small ? 1 : Math.max(1, Math.round(s * 0.7)), cr = mix(C.skin_d, C.swamp_d, 0.45);
  if (blink >= 0.9) { ubez(gg, H, [nE.O, [-4, 8], nE.I], lash, lw); ubez(gg, H, [fE.O, [24, 8], fE.I], lash, lw); }
  else {
    ubez(gg, H, nE.up, lash, lw, lw); ubez(gg, H, fE.up, lash, lw, lw);
    if (!small) { ubez(gg, H, [[nE.O[0] + 1, nE.O[1] + 0.5], [nE.O[0] - 3, nE.O[1] - 0.5], [nE.O[0] - 6.5, nE.O[1] - 3.4]], lash, lw, 1);   // the lash wing
      ubez(gg, H, [[fE.O[0] - 1, fE.O[1]], [fE.O[0] + 1.6, fE.O[1] - 0.5], [fE.O[0] + 3, fE.O[1] - 2]], lash, 1);
      ubez(gg, H, nE.low, mix(C.skin_d, C.ink, 0.45), 1); ubez(gg, H, fE.low, mix(C.skin_d, C.ink, 0.45), 1);
      ubez(gg, H, [[nE.O[0] + 1, nE.O[1] - 5.5 - lid * 0], [-1, -10.5 + lid * 5], [nE.I[0] - 1, nE.I[1] - 5.5 + lid * 4]], cr, 1); }
  }
  const bw = small ? 1 : Math.max(1, Math.round(s * 0.7));
  ubez(gg, H, BR.n, mix(C.ink, C.deep, 0.25), bw, 1); ubez(gg, H, BR.f, mix(C.ink, C.deep, 0.25), bw, 1);
  // nose + mouth
  ubez(gg, H, [[21, 5], [23, 14], [26, 18.5]], mix(C.skin_d, C.dusk, 0.12), 1); pbez(gg, [H.U(21.5, 20), H.U(24.5, 21.6), H.U(27.5, 19.5)], cr, 1);
  plot(gg, ...H.U(27, 12.5), SK.hi, small ? 1 : 2);
  const my = 33;
  if (mood === "shout") inUnit(gg, H, (u) => { u.fillStyle = K(mix(C.ink, C.swamp_d, 0.5)); u.beginPath(); u.moveTo(10, 29); u.quadraticCurveTo(18, 27, 27, 28); u.quadraticCurveTo(25, 43, 17, 42); u.quadraticCurveTo(10, 39, 10, 29); u.fill(); u.fillStyle = K(C.white); u.fillRect(11.5, 28.6, 14, 3); u.fillStyle = K(mix(C.red, C.swamp_d, 0.4)); u.beginPath(); u.ellipse(18, 39, 5, 2.6, 0, 0, TAU); u.fill(); });
  else if (mood === "grin") { inUnit(gg, H, (u) => { u.fillStyle = K(mix(C.ink, C.swamp_d, 0.5)); u.beginPath(); u.moveTo(11, 30); u.quadraticCurveTo(19, 33, 29, 26.5); u.quadraticCurveTo(23, 38, 16, 36); u.quadraticCurveTo(11, 34, 11, 30); u.fill(); u.fillStyle = K(C.white); u.fillRect(13, 30.4, 11, 2.2); }); ubez(gg, H, [[10, 30], [19, 33], [29, 26]], ink, 1); }
  else if (mood === "worried") { ubez(gg, H, [[12, 35], [19, 31.5], [25, 34]], ink, 1); plot(gg, ...H.U(18.5, 37), SK.deep); }
  else { const k = mood === "smug" ? 1 : 0.15;
    ubez(gg, H, [[11.5, my - 0.4], [18.5, my + 2.4 - k * 0.4], [27.5, my - 4.2 * k - 0.3]], ink, small ? 1 : Math.max(1, Math.round(s * 0.7)), 1);
    if (mood === "smug" && !small) ubez(gg, H, [[26, my - 0.8], [29.5, my - 2.6], [30.2, my - 6]], mix(C.skin_d, C.swamp_d, 0.5), 1);
    if (mood === "smug") { plot(gg, ...H.U(29, my - 5.8), cr); plot(gg, ...H.U(28.2, my - 4.4), cr); plot(gg, ...H.U(19, my + 4.4), SK.shade, small ? 1 : 2); }
    else plot(gg, ...H.U(19, my + 4.4), SK.shade, small ? 1 : 2); }
  plot(gg, ...H.U(25, 42), SK.hi, small ? 1 : 2);
  if (!small) ubez(gg, H, [[-25, 21], [-12, 38], [8, 47], [20, 50]], mix(C.skin_d, C.swamp_d, 0.5), 1);
  // cap + top strands, fringe, then goggles over all
  bl(sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => {
    bevel(u, (v) => smoothPath(v, [[-38, -22], [-42, -48], [-24, -62], [2, -66], [28, -60], [42, -44], [38, -30], [30, -40], [10, -46], [-10, -44], [-28, -34]], true), [HAIR.base, HAIR.deep, HAIR.dark], 0.8, -1, 3.5);
    liyaoHair(H, "top").forEach(([sp, w, tn]) => strand(u, sp, w, tn));
  })));
  bl(sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => { liyaoHair(H, "front").forEach(([sp, w, tn]) => strand(u, sp, w, tn)); })));
  if ((o.goggles || "forehead") === "forehead") {
    bl(sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => {
      bevel(u, (v) => { smoothPath(v, [[-44, -52], [-26, -60], [-4, -60], [16, -58], [34, -54], [43, -46], [37, -40], [16, -45], [-4, -48], [-26, -48], [-42, -44]], true); }, [C.steel_l, C.steel, C.dusk, C.night], 0.5, -1, 1.5);
      [[-3, -57, 13, 11], [29, -52, 7.6, 9.6]].forEach(([lx, ly, rx, ry]) => {
        bevel(u, (v) => { v.beginPath(); v.ellipse(lx, ly, rx + 2.4, ry + 2.4, 0, 0, TAU); }, [C.frost, C.ice, C.steel, C.dusk], 0.8, -1, 1.2);
        u.fillStyle = K(mix(C.glow_d, C.ink, 0.62)); u.beginPath(); u.ellipse(lx, ly, rx, ry, 0, 0, TAU); u.fill();
        u.fillStyle = K(mix(C.glow_d, C.ink, 0.3)); u.beginPath(); u.ellipse(lx + rx * 0.12, ly + ry * 0.25, rx * 0.78, ry * 0.62, 0, 0, TAU); u.fill();
        u.fillStyle = K(C.glow); u.beginPath(); u.ellipse(lx + rx * 0.2, ly + ry * 0.58, rx * 0.5, ry * 0.16, 0, 0, TAU); u.fill();
        u.fillStyle = K(C.frost); poly(u, [[lx - rx * 0.62, ly - ry * 0.5], [lx - rx * 0.18, ly - ry * 0.72], [lx - rx * 0.5, ly + ry * 0.12], [lx - rx * 0.78, ly + ry * 0.05]]); u.fill();
        u.fillStyle = K(C.red); u.fillRect(lx + rx * 0.3, ly - ry * 0.15, 2.6, 1.7);
      });
      u.fillStyle = K(C.steel); u.fillRect(15, -59, 6, 3.5);
    })));
  }
  return H;
}

// ================= FATTY LEUNG =================
function leungHead(gg, o) {
  const bl = (spr) => { blit(gg, spr); (o.lights || []).forEach((Lg) => lightOn(gg, spr, Lg.x, Lg.y, Lg.r, Lg.col, Lg.a, Lg.steps, Lg.ry)); };
  const H = headCtx(o), s = o.s, mood = o.mood || "shout", small = s * PXD < 0.9, blink = o.blink || 0, look = o.look || [0.5, 0.1];
  const sk = mix(C.skin, C.red, 0.3), skD = mix(C.skin_d, C.red, 0.38), skH = mix(C.skin, C.white, 0.18), skDeep = mix(skD, C.swamp_d, 0.35), skB = mix(C.skin, C.red, 0.5);
  const SKt = [skH, sk, skD];
  const lidv = { shout: -0.05, grin: 0.35, worried: 0.1, calm: 0.2 }[mood] ?? 0.1, lid = Math.min(1, lidv + blink * 1.2);
  const nE = eyeShape(2, 1.5, 8.6, 5.6, lid, -1, mood === "shout" ? -2 : 0.5), fE = eyeShape(28.5, 1.8, 5.6, 5.0, lid, 1, mood === "shout" ? -2 : 0.5);
  const hairBack = sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => { bevel(u, (v) => smoothPath(v, [[-38, -10], [-38, -44], [-18, -58], [10, -60], [32, -54], [40, -30], [34, -6], [12, -2], [-28, 4]], true), [HAIR.mid, HAIR.base, HAIR.deep], 0.7, -1, 3); }));
  bl(hairBack);
  // thick neck
  bl(sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => { u.fillStyle = K(skD); poly(u, [[-16, 30], [-18, 80], [30, 82], [29, 34]]); u.fill(); u.fillStyle = K(skDeep); u.beginPath(); u.moveTo(-16, 36); u.quadraticCurveTo(8, 64, 29, 44); u.lineTo(29, 62); u.quadraticCurveTo(8, 80, -16, 60); u.fill(); u.fillStyle = K(sk); poly(u, [[22, 62], [25, 80], [30, 82], [29, 54]]); u.fill(); })));
  if (o.between) o.between(H);
  const faceP = (v) => smoothPath(v, [[-26, -34], [-10, -46], [10, -50], [24, -42], [32, -28], [36, -10], [40, 8], [43, 24], [38, 40], [26, 51], [10, 55], [-4, 53], [-16, 46], [-27, 34], [-33, 16], [-34, -2], [-31, -18]], true);
  const face = sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => {
    u.fillStyle = K(sk); faceP(u); u.fill();
    u.save(); faceP(u); u.clip();
    u.fillStyle = K(skH); u.fillRect(39.2, 0, 6, 30);                                       // lit far edge
    u.fillStyle = K(skH); u.beginPath(); u.ellipse(-6, -20, 14, 4, -0.1, 0, TAU); u.fill();       // forehead sheen
    u.fillStyle = K(mix(sk, skD, 0.6)); u.beginPath(); u.ellipse(-31, 16, 8, 26, 0.15, 0, TAU); u.fill();      // near side in shade
    u.fillStyle = K(skB); u.beginPath(); u.ellipse(-8, 22, 11, 7, 0, 0, TAU); u.fill(); u.beginPath(); u.ellipse(33, 22, 5, 6.5, 0, 0, TAU); u.fill();   // red cheeks
    u.fillStyle = K(skD); u.beginPath(); u.ellipse(8, 58, 36, 12, 0, 0, TAU); u.fill();          // double chin
    u.fillStyle = K(skD); poly(u, [[-34, -34], [-10, -30], [20, -34], [44, -30], [44, -50], [-34, -50]]); u.fill();   // headband shade
    u.restore();
    bevel3(u, (v) => { v.beginPath(); v.ellipse(-31, 6, 5, 9, 0.1, 0, TAU); }, [skH, sk, skD], 0.6, -1, 1.4, 2.2); u.strokeStyle = K(skDeep); u.lineWidth = 1; u.beginPath(); u.arc(-31, 6, 2.2, 0.6, 4.2); u.stroke();
    // nose: a round pad sunk between the cheeks
    bevel(u, (v) => { v.beginPath(); v.ellipse(25.5, 15, 6.6, 5.6, 0, 0, TAU); }, [skH, sk, sk, skD], 0.6, -1, 1.5);
    u.fillStyle = K(skDeep); u.fillRect(26.5, 18.6, 3, 1.6); u.fillRect(21.4, 18.2, 2.6, 1.5);
    // eyes: small but round-ish, readable
    if (blink < 0.85) { drawEye(u, nE, 2, 1.5, 8.6, 5.6, look, EYE_LEUNG); drawEye(u, fE, 28.5, 1.8, 5.6, 5.0, look, EYE_LEUNG); }
  }));
  bl(face);
  const ink = C.ink, lash = mix(C.ink, C.swamp_d, 0.3), lw = small ? 1 : Math.max(1, Math.round(s * 0.7));
  if (blink >= 0.85) { ubez(gg, H, [nE.O, [-1, 6], nE.I], lash, lw); ubez(gg, H, [fE.O, [27, 6], fE.I], lash, lw); } else { ubez(gg, H, nE.up, lash, lw, lw); ubez(gg, H, fE.up, lash, lw, lw); }
  const bw = small ? 1 : Math.max(1, Math.round(s * 1.0));
  const BRL = { shout: [[[-9, -9], [2, -5], [11, -3]], [[22, -5], [29, -9], [35, -12]]], grin: [[[-9, -11], [2, -14], [11, -10]], [[22, -11], [29, -14], [35, -10]]], worried: [[[-9, -4], [2, -11], [11, -14]], [[22, -14], [29, -10], [35, -5]]], calm: [[[-9, -9], [2, -12], [11, -9]], [[22, -9], [29, -12], [35, -9]]] }[mood] || [];
  BRL.forEach((b) => ubez(gg, H, b, mix(C.ink, C.deep, 0.3), bw, 1));
  ubez(gg, H, [[17, 8], [19, 14], [20, 19]], skDeep, 1);
  if (mood === "shout") inUnit(gg, H, (u) => { u.fillStyle = K(mix(C.ink, C.swamp_d, 0.5)); u.beginPath(); u.moveTo(8, 32); u.quadraticCurveTo(21, 29, 33, 33); u.quadraticCurveTo(33, 52, 20, 53); u.quadraticCurveTo(8, 51, 8, 32); u.fill(); u.fillStyle = K(C.white); u.beginPath(); u.moveTo(9.4, 32); u.quadraticCurveTo(21, 29.4, 32, 33); u.lineTo(31.4, 38); u.quadraticCurveTo(21, 36, 10, 38); u.fill(); u.fillStyle = K(mix(C.red, C.swamp_d, 0.35)); u.beginPath(); u.ellipse(20, 49, 8, 4, 0, 0, TAU); u.fill(); u.fillStyle = K(mix(C.red, C.white, 0.15)); u.fillRect(15, 44.5, 10, 2); });
  else if (mood === "grin") { inUnit(gg, H, (u) => { u.fillStyle = K(mix(C.ink, C.swamp_d, 0.5)); u.beginPath(); u.moveTo(8, 33); u.quadraticCurveTo(20, 40, 33, 31); u.quadraticCurveTo(29, 46, 20, 45); u.quadraticCurveTo(10, 44, 8, 33); u.fill(); u.fillStyle = K(C.white); u.fillRect(11, 34, 19, 3); }); }
  else if (mood === "worried") ubez(gg, H, [[10, 44], [20, 38], [31, 43]], ink, 1);
  else ubez(gg, H, [[10, 40], [20, 43], [31, 38]], ink, 1);
  // short messy hair, headband across the forehead
  const T = [HAIR.deep, HAIR.base, HAIR.mid];
  bl(sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => {
    bevel(u, (v) => smoothPath(v, [[-34, -22], [-36, -46], [-18, -58], [8, -60], [28, -52], [36, -36], [32, -26], [20, -32], [4, -34], [-14, -33], [-26, -28]], true), [HAIR.mid, HAIR.base, HAIR.deep], 0.7, -1, 3);
    [[[[-32, -44], [-42, -50], [-50, -52], [-56, -48]], 13], [[[-26, -52], [-34, -62], [-38, -70], [-36, -78]], 14], [[[-12, -56], [-16, -66], [-14, -76], [-8, -82]], 15], [[[4, -58], [4, -68], [10, -76], [18, -78]], 14], [[[18, -54], [26, -62], [34, -64], [42, -60]], 13], [[[30, -44], [38, -48], [44, -46], [48, -40]], 10]].forEach(([sp, w]) => strand(u, sp, w, T));
  })));
  // headband: a rolled dirty cloth across the forehead, tied knot at the back
  bl(sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => {
    bevel(u, (v) => smoothPath(v, [[-38, -26], [-16, -32], [12, -33], [36, -32], [42, -28], [38, -19], [12, -21], [-16, -20], [-38, -17]], true), [C.steel_l, C.steel, C.dusk], 0.5, -1, 1.8);
    u.fillStyle = K(C.coat_d); u.fillRect(-4, -31, 10, 11);
    bevel(u, (v) => poly(v, [[-44, -34], [-56, -44], [-58, -30], [-50, -24], [-44, -28]]), [C.steel_l, C.steel, C.dusk], 0.5, -1, 1.5);
  })));
  bl(sprite(H.bx, H.by, H.bw, H.bh, (q) => inUnit(q, H, (u) => { [[[[-16, -34], [-14, -26], [-12, -18], [-8, -10]], 10], [[[2, -34], [4, -26], [4, -18], [8, -10]], 9], [[[20, -33], [22, -26], [24, -18], [28, -12]], 8]].forEach(([sp, w]) => strand(u, sp, w, T)); })));
  // sweat drop of effort at the shout
  if (mood === "shout" && !small) { const dt = ((o.t || 0) % 1.6) / 1.6; plot(gg, ...H.U(-30 - dt * 4, -18 + dt * 22), C.ice, 2); }
  return H;
}
function drawHead(gg, o) { return o.who === "leung" ? leungHead(gg, o) : liyaoHead(gg, o); }
