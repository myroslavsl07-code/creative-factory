// _body.js — bodies. liyaoBust (coat, raised arm, essence watch), leungBust (heavy salvager, spade), liyaoCrouch (full body on the pile), bgBlur (dusk backdrop for close-ups).
// All shapes are crisp sprites (see _px.js). Light: moon/sky from the upper right (lx .6, ly -1), cyan glow of the watch, violet bounce from the swamp below.
const COAT = [C.coat, mix(C.coat_d, C.steel_l, 0.45), mix(C.coat_d, C.dusk, 0.35)];
const COAT_D = mix(C.coat_d, C.dusk, 0.7);
const B3 = (q, path, tones, lx = 0.6, ly = -1, sl = 2, sd) => bevel3(q, path, tones, lx, ly, sl, sd == null ? sl * 1.5 : sd);
const PANT = [C.steel, C.dusk, C.night];
function bsp(gg, ox, oy, sc, dir, R_, fn, o = {}) { const sp = sprite(ox - R_ * sc, oy - R_ * 1.3 * sc, R_ * 2 * sc, R_ * 1.5 * sc, (q) => { q.translate(ox, oy); q.scale(dir * sc, sc); fn(q); }, { lineK: 0.7, ...o }); blit(gg, sp); return sp; }
function lightBlit(gg, spr, lights) { (lights || []).forEach((Lg) => lightOn(gg, spr, Lg.x, Lg.y, Lg.r, Lg.col, Lg.a, Lg.steps, Lg.ry)); }

// ---------------------------------------------------------------- Li Yao bust (unit space of the head, like drawHead)
function liyaoBust(gg, o) {
  const s = o.s, dir = o.dir || 1, t = o.t || 0, wp = [o.x + dir * 70 * s, o.y + 62 * s];        // watch position in px
  const lights = [{ x: wp[0], y: wp[1], r: 58 * s, col: C.glow, a: 0.06, steps: 4 }];
  const pulse = 0.85 + 0.15 * Math.sin(t * 2.4);
  const part = (fn, lt = true) => { const sp = sprite(o.x - 180 * s, o.y - 100 * s, 360 * s, 400 * s, (q) => { q.translate(o.x, o.y); q.scale(dir * s, s); fn(q); }, { lineK: 0.7 }); blit(gg, sp); if (lt) lightBlit(gg, sp, lights); return sp; };
  // far arm: upper arm hanging behind
  const body = () => {
    part((q) => { B3(q, (v) => capsule(v, [64, 100], [92, 210], 19, 17), COAT, 0.6, -1, 4.5); });
    // torso + coat
    part((q) => {
      const tor = (v) => smoothPath(v, [[-70, 98], [-44, 78], [-16, 70], [22, 72], [52, 82], [74, 100], [86, 150], [90, 480], [-92, 480], [-84, 150]], true, 0.35);
      B3(q, tor, COAT, 0.6, -1, 4);
      q.save(); tor(q); q.clip();
      q.fillStyle = K(C.deep); poly(q, [[-12, 68], [22, 72], [14, 112], [-6, 106]]); q.fill();                    // dark undershirt in the V
      q.fillStyle = K(mix(C.steel, C.dusk, 0.5)); poly(q, [[-40, 80], [-30, 78], [38, 280], [24, 280]]); q.fill();          // strap
      q.fillStyle = K(C.steel_l); poly(q, [[-38, 80], [-34, 79], [30, 280], [27, 280]]); q.fill();
      q.fillStyle = K(C.ice); q.fillRect(-6, 150, 12, 8); q.fillStyle = K(C.steel); q.fillRect(-4, 152, 8, 4);                 // buckle
      q.strokeStyle = K(C.coat_d); q.lineWidth = 1.6; q.beginPath(); q.moveTo(-60, 132); q.quadraticCurveTo(-40, 150, -44, 190); q.moveTo(-70, 160); q.quadraticCurveTo(-50, 178, -56, 222); q.moveTo(46, 150); q.quadraticCurveTo(38, 180, 50, 210); q.stroke();
      q.fillStyle = K(COAT[2]); [[[-86, 170], [-66, 140], [-56, 190], [-76, 280], [-92, 280]], [[44, 140], [72, 124], [84, 180], [60, 280], [36, 280], [44, 200]]].forEach((pp) => { poly(q, pp); q.fill(); });
      q.fillStyle = K(COAT_D); [[[-4, 140], [8, 150], [4, 280], [-8, 280]], [[-50, 120], [-40, 118], [-20, 190], [-26, 210]], [[20, 120], [34, 118], [30, 200], [18, 220]]].forEach((pp) => { poly(q, pp); q.fill(); });
      q.fillStyle = K(COAT[0]); [[[-60, 150], [-54, 148], [-48, 200], [-56, 204]], [[50, 100], [60, 104], [68, 170], [58, 176]], [[10, 120], [16, 122], [14, 180], [8, 178]]].forEach((pp) => { poly(q, pp); q.fill(); });
      q.fillStyle = K(COAT[1]); poly(q, [[-30, 110], [-16, 140], [-22, 200], [-40, 150]]); q.fill();
      q.fillStyle = K(COAT[0]); poly(q, [[-62, 100], [-44, 92], [-50, 112], [-66, 120]]); q.fill();
      q.restore();
      // collar flaps
      B3(q, (v) => poly(v, [[-30, 52], [-12, 60], [0, 84], [-8, 100], [-40, 90], [-44, 66]]), COAT, 0.6, -1, 2.5);
      B3(q, (v) => poly(v, [[10, 62], [28, 50], [44, 72], [30, 98], [14, 92], [12, 76]]), COAT, 0.6, -1, 2.5);
      q.fillStyle = K(C.deep); poly(q, [[-8, 62], [10, 64], [12, 78], [-4, 84]]); q.fill();
    });
    // zip (plotted after) is drawn on gg directly
    const z0 = [o.x + dir * 8 * s, o.y + 104 * s], z1 = [o.x + dir * 14 * s, o.y + 230 * s];
    for (let i = 0; i <= 26; i++) { const k = i / 26; plot(gg, z0[0] + (z1[0] - z0[0]) * k, z0[1] + (z1[1] - z0[1]) * k, i % 2 ? C.steel_l : C.steel, 1); }
    plot(gg, z0[0], z0[1] + 8 * s, C.ice, 3);
  };
  const arm = () => {
    // near/raised arm: upper arm, forearm up to the wrist, cuff, fist, watch
    part((q) => { B3(q, (v) => capsule(v, [94, 214], [68, 82], 17, 12.5), COAT, 0.6, -1, 4); q.fillStyle = K(C.coat_d); q.fillRect(55, 76, 30, 6); });
    part((q) => { bevel(q, (v) => capsule(v, [70, 76], [70, 62], 14.5, 13.5), [C.frost, C.ice, C.steel, C.dusk], 0.6, -1, 2.2); q.fillStyle = K(C.dusk); q.fillRect(56, 68, 28, 2); });
    // open relaxed hand, back toward the viewer: palm, four fingers, thumb
    part((q) => {
      const HS = [SK.hi, SK.base, SK.shade];
      B3(q, (v) => smoothPath(v, [[56, 64], [55, 46], [56, 32], [64, 28], [78, 28], [86, 32], [86, 46], [84, 64]], true, 0.4), HS, 0.7, -1, 2, 3);
      [[59, 30, 30, -0.14], [67.4, 28, 34, -0.05], [75.8, 28, 31, 0.05], [83.4, 31, 24, 0.17]].forEach(([fx, fy, len, an]) => {
        const tx = fx + Math.sin(an) * len, ty = fy - Math.cos(an) * len; B3(q, (v) => capsule(v, [fx, fy], [tx, ty], 3.7, 3.0), HS, 0.7, -1, 1.2, 1.6);
        q.fillStyle = K(SK.hi); q.fillRect(tx - 1.6, ty + 0.8, 3.2, 2.4);                                      // nail
      });
      B3(q, (v) => capsule(v, [57, 54], [43, 42], 4.6, 3.4), HS, 0.7, -1, 1.2, 1.6);                            // thumb
      q.fillStyle = K(SK.hi); q.fillRect(41, 40, 3, 2.4);
      q.fillStyle = K(SK.shade); [[63, 33], [71, 32], [79, 33]].forEach(([kx, ky]) => q.fillRect(kx - 0.5, ky, 1, 3));      // knuckle creases
    });
    // the essence watch: dial on the wrist, glowing
    const wsp = part((q) => {
      bevel(q, (v) => { v.beginPath(); v.ellipse(70, 62, 13, 10, 0, 0, TAU); }, [C.frost, C.ice, C.steel_l, C.steel], 0.6, -1, 1.5);
      q.fillStyle = K(mix(C.glow_d, C.ink, 0.5)); q.beginPath(); q.ellipse(70, 62, 9.5, 7, 0, 0, TAU); q.fill();
      q.fillStyle = K(C.glow); q.beginPath(); q.ellipse(70, 62, 7, 5, 0, 0, TAU); q.fill();
      q.fillStyle = K(C.white); q.beginPath(); q.ellipse(70, 62, 3.6, 2.6, 0, 0, TAU); q.fill();
    }, false);
    // dial glyph ticks (animated)
    for (let i = 0; i < 8; i++) { const a = i / 8 * TAU + t * 1.2; plot(gg, wp[0] + Math.cos(a) * 8 * s * dir, wp[1] + Math.sin(a) * 5.5 * s, i % 2 ? C.white : C.glow, 1); }
    glowPx(gg, wp[0], wp[1], 62 * s * pulse, C.glow, 0.16, 6);
    // glyph motes drifting up from the dial
    for (let i = 0; i < 9; i++) { const u = (((t * 0.35 + i / 9) % 1) + 1) % 1, mx = wp[0] + dir * (Math.sin(i * 2.3 + t) * 16 + 10 * u) * s, my = wp[1] - u * 90 * s - 6; R(gg, mx, my, 1 + (i % 3 === 0), 1 + (i % 3 === 0), rgba(i % 2 ? C.glow : C.white, Math.sin(Math.PI * u))); }
  };
  const mood = o.mood || "smug";
  drawHead(gg, { ...o, who: "liyao", lights, between: () => { body(); } });
  arm();
}

// ---------------------------------------------------------------- Fatty Leung bust: heavy, red-faced, salvager clothes, a spade
function leungBust(gg, o) {
  const s = o.s, dir = o.dir || 1, t = o.t || 0;
  const lights = o.lights || [];
  const part = (fn) => { const sp = sprite(o.x - 190 * s, o.y - 110 * s, 380 * s, 420 * s, (q) => { q.translate(o.x, o.y); q.scale(dir * s, s); fn(q); }, { lineK: 0.7 }); blit(gg, sp); lightBlit(gg, sp, lights); return sp; };
  const SH = [C.ice, C.steel_l, mix(C.steel, C.dusk, 0.4)], VEST = [C.steel, C.dusk, C.night];
  const between = () => {
    // spade behind him: wooden shaft, steel blade above the far shoulder
    part((q) => { B3(q, (v) => capsule(v, [-24, 300], [-78, -30], 5.5, 5), [mix(C.coat_d, C.coat, 0.3), mix(C.coat_d, C.dusk, 0.3), mix(C.coat_d, C.ink, 0.55)], 0.6, -1, 1.4, 2);
      B3(q, (v) => smoothPath(v, [[-98, -28], [-58, -30], [-52, -62], [-76, -98], [-100, -62]], true, 0.3), [C.frost, C.steel_l, C.dusk], 0.6, -1, 3, 5); q.fillStyle = K(C.ice); q.fillRect(-90, -88, 2, 40);
      q.fillStyle = K(C.dusk); q.fillRect(-86, -34, 20, 5); q.fillStyle = K(C.coat_d); q.fillRect(-84, -22, 12, 6); });
    // torso: soft shoulders, belly, patched work shirt under an open vest
    part((q) => {
      const tor = (v) => smoothPath(v, [[-92, 112], [-62, 82], [-26, 72], [34, 74], [74, 84], [100, 112], [112, 190], [118, 480], [-116, 480], [-110, 190]], true, 0.4);
      B3(q, tor, SH, 0.6, -1, 4, 6);
      q.save(); tor(q); q.clip();
      B3(q, (v) => poly(v, [[-96, 104], [-34, 76], [-18, 118], [-30, 210], [-50, 300], [-120, 300]]), VEST, 0.6, -1, 3, 5);
      B3(q, (v) => poly(v, [[48, 78], [104, 108], [118, 200], [114, 300], [34, 300], [30, 180], [38, 112]]), VEST, 0.6, -1, 3, 5);
      q.strokeStyle = K(C.ink); q.lineWidth = 1.4; q.beginPath(); q.moveTo(-34, 78); q.quadraticCurveTo(-18, 160, -34, 298); q.moveTo(40, 80); q.quadraticCurveTo(28, 160, 34, 298); q.stroke();
      q.fillStyle = K(mix(C.coat_d, C.dusk, 0.2)); q.fillRect(-92, 150, 28, 22); q.fillRect(66, 196, 24, 18); q.strokeStyle = K(C.steel_l); q.lineWidth = 1; q.setLineDash([3, 2]); q.strokeRect(-92, 150, 28, 22); q.strokeRect(66, 196, 24, 18); q.setLineDash([]);
      q.fillStyle = K(mix(C.violet_d, C.dusk, 0.3)); q.fillRect(-84, 214, 22, 18); q.fillStyle = K(C.glow_d); q.fillRect(-80, 218, 14, 2); q.fillRect(-80, 224, 9, 2); q.fillStyle = K(C.steel_l); q.fillRect(56, 236, 26, 3); q.fillRect(56, 244, 26, 3);
      q.strokeStyle = K(C.ink); q.lineWidth = 1.3; q.strokeRect(-92, 190, 34, 26); q.strokeRect(58, 232, 34, 26);
      q.fillStyle = K(C.steel_l); poly(q, [[-34, 78], [-18, 74], [-10, 100], [-30, 96]]); q.fill(); poly(q, [[26, 78], [44, 82], [38, 104], [20, 98]]); q.fill();
      q.fillStyle = K(C.ice); [[-24, 124], [-24, 164], [-24, 204]].forEach(([bx, by]) => { q.fillRect(bx, by, 4, 4); });
      q.fillStyle = K(mix(C.steel_l, C.dusk, 0.35)); poly(q, [[-22, 84], [34, 86], [20, 130], [-4, 130]]); q.fill(); q.fillStyle = K(mix(C.steel, C.dusk, 0.5)); poly(q, [[-20, 130], [20, 130], [26, 480], [-26, 480]]); q.fill();   // shirt between the vest panels
      q.fillStyle = K(SH[2]); [[-6, 150], [8, 190], [-4, 230]].forEach(([fx, fy]) => q.fillRect(fx - 10, fy, 24, 2));
      q.restore();
    });
  };
  drawHead(gg, { ...o, who: "leung", lights, between });
  // the pointing arm in front (toward the target = +x of the head's unit space)
  part((q) => {
    B3(q, (v) => capsule(v, [74, 130], [100, 196], 24, 21), SH, -0.6, -1, 4, 6);
    B3(q, (v) => capsule(v, [100, 196], [118, 128], 20, 15), SH, -0.6, -1, 3, 5);
    q.fillStyle = K(C.steel); q.fillRect(108, 112, 14, 8);
  });
  part((q) => {
    const sk = mix(C.skin, C.red, 0.3), HS = [mix(C.skin, C.white, 0.18), sk, mix(C.skin_d, C.red, 0.38)];
    B3(q, (v) => smoothPath(v, [[104, 118], [120, 106], [134, 112], [134, 134], [114, 140]], true, 0.4), HS, -0.6, -1, 2, 3);
    B3(q, (v) => capsule(v, [128, 108], [166, 86], 5.2, 3.8), HS, -0.6, -1, 1.4, 2);
    [[112, 126], [120, 130], [128, 128]].forEach(([fx, fy]) => { q.fillStyle = K(mix(C.skin_d, C.swamp_d, 0.4)); q.fillRect(fx, fy - 8, 1, 7); });
    B3(q, (v) => capsule(v, [108, 120], [120, 104], 4.4, 3.6), HS, -0.6, -1, 1.2, 1.8);
    q.fillStyle = K(C.white); q.fillRect(164, 85, 3, 2);
  });
}

// ---------------------------------------------------------------- Li Yao crouching on a pile (full body; figure px at scale sc, feet origin (x, feet))
function liyaoCrouch(gg, o) {
  const sc = o.scale || 1, dir = o.dir || 1, X = o.x, Y = o.feet, t = o.t || 0;
  const wrist = [30, -58], wpx = [X + dir * wrist[0] * sc, Y + wrist[1] * sc];
  const lights = [{ x: wpx[0], y: wpx[1], r: 26 * sc, col: C.glow, a: 0.22, steps: 3 }];
  const P_ = (fn, dk = false) => { const sp = bsp(gg, X, Y, sc, dir, 80, fn); lightBlit(gg, sp, lights); return sp; };
  // contact shadow
  glowEll(gg, X + dir * 10 * sc, Y + 1, 40 * sc, 6 * sc, C.ink, 0.5, 4);
  const lp = (arr) => arr.map(([x, y]) => [x, y]);
  // far arm (behind torso): resting on the far knee
  P_((q) => { bevel(q, (v) => capsule(v, [4, -76], [22, -58], 5.5, 5), [COAT[2], COAT_D, mix(COAT_D, C.ink, 0.4)], 0.6, -1, 1.5); bevel(q, (v) => capsule(v, [22, -58], [36, -48], 5, 4.2), [COAT[2], COAT_D, mix(COAT_D, C.ink, 0.4)], 0.6, -1, 1.5); q.fillStyle = K(SK.shade); q.beginPath(); q.arc(38, -46, 4, 0, TAU); q.fill(); });
  // far leg
  P_((q) => { bevel(q, (v) => capsule(v, [-10, -30], [27, -48], 8.5, 6.8), [C.dusk, C.night, C.deep, C.ink], 0.6, -1, 2); bevel(q, (v) => capsule(v, [27, -48], [25, -7], 6.8, 5.4), [C.dusk, C.night, C.deep, C.ink], 0.6, -1, 2);
    bevel(q, (v) => poly(v, [[19, -9], [29, -9], [40, -1], [40, 2], [19, 2]]), [C.steel, C.dusk, C.night, C.deep], 0.6, -1, 1.2); q.fillStyle = K(C.steel_l); q.fillRect(19, 0, 21, 1.5); });
  // coat tail behind
  P_((q) => { bevel(q, (v) => poly(v, [[-14, -44], [8, -34], [2, -8], [-30, -4], [-34, -24]]), [COAT[1], COAT[2], COAT_D], 0.6, -1, 3); });
  // torso (leaning forward), coat
  P_((q) => {
    B3(q, (v) => smoothPath(v, [[-16, -34], [-18, -56], [-8, -76], [6, -86], [18, -78], [20, -62], [14, -38], [4, -26]], true, 0.4), COAT, 0.6, -1, 3);
    q.fillStyle = K(COAT_D); poly(q, [[-12, -34], [8, -30], [10, -24], [-14, -26]]); q.fill();
    q.strokeStyle = K(C.coat_d); q.lineWidth = 1; q.beginPath(); q.moveTo(-6, -70); q.quadraticCurveTo(-8, -52, -6, -34); q.moveTo(8, -74); q.quadraticCurveTo(12, -58, 8, -38); q.stroke();
    q.fillStyle = K(mix(C.steel, C.dusk, 0.4)); poly(q, [[-10, -80], [-6, -80], [14, -38], [10, -38]]); q.fill();                  // strap
    B3(q, (v) => poly(v, [[0, -90], [14, -88], [20, -76], [8, -74]]), COAT, 0.6, -1, 1.5);                                   // collar
  });
  // near leg: thigh forward, shin down, boot
  P_((q) => { B3(q, (v) => capsule(v, [-8, -32], [17, -52], 9, 7.2), PANT, 0.6, -1, 2.4); B3(q, (v) => capsule(v, [17, -52], [15, -8], 7.2, 5.8), PANT, 0.6, -1, 2.4);
    q.strokeStyle = K(C.steel_l); q.lineWidth = 1; q.beginPath(); q.moveTo(20, -52); q.lineTo(18, -10); q.stroke();
    bevel(q, (v) => poly(v, [[9, -11], [19, -11], [32, -2], [33, 2], [9, 2]]), [C.steel, C.dusk, C.night, C.deep], 0.6, -1, 1.4); q.fillStyle = K(C.steel_l); q.fillRect(9, 0, 24, 1.6); q.fillStyle = K(C.ice); q.fillRect(9, -9, 10, 1.5); });
  // head
  const hs = 0.3 * sc, hx = X + dir * 15 * sc, hy = Y - 106 * sc;
  drawHead(gg, { who: "liyao", x: hx, y: hy, s: hs, dir, mood: o.mood || "calm", look: o.look || [0.6, 0.1], goggles: o.goggles || "forehead", t, blink: o.blink || 0, lights });
  // near arm resting on the knee, hand + watch
  P_((q) => { B3(q, (v) => capsule(v, [6, -78], [20, -58], 6.2, 5.6), COAT, 0.6, -1, 1.8); B3(q, (v) => capsule(v, [20, -58], [31, -56], 5.6, 4.6), COAT, 0.6, -1, 1.6);
    q.fillStyle = K(C.coat_d); q.fillRect(28, -61, 4, 10); bevel(q, (v) => smoothPath(v, [[31, -60], [37, -58], [39, -53], [34, -51], [31, -54]], true, 0.4), [SK.hi, SK.base, SK.shade], 0.6, -1, 1); });
  R(gg, wpx[0] - dir * 1, wpx[1] - 1, 3, 3, C.white); glowPx(gg, wpx[0], wpx[1], 13 * sc, C.glow, 0.3, 3);
}

function drawPerson(gg, o) { if (o.who === "leung") return leungBust(gg, o); return (o.pose === "bust") ? liyaoBust(gg, o) : liyaoCrouch(gg, o); }

// ---------------------------------------------------------------- dusk backdrop for close-ups: simplified, out-of-focus (flat tones, big stepped bokeh)
function bgBlur(gg, t, o = {}) {
  const hor = o.hor || 470, cols = ramp([C.ink, C.deep, C.night, C.dusk, C.steel, C.steel_l, HZ], 22);
  bands(gg, 0, hor, cols, false);
  // far ridges: flat soft tones (no outlines, no detail = out of focus)
  [[hor - 10, 0.55, 3, 60, 0.012], [hor + 30, 0.4, 5, 40, 0.02]].forEach(([y0, k, sd, amp, f], i) => { gg.fillStyle = K(mix(HZ, C.dusk, k)); gg.beginPath(); gg.moveTo(0, 960); for (let x = 0; x <= WB; x += 3) gg.lineTo(x, y0 - 40 * vnoise(x * f * 3, sd) - amp * 0.3 * vnoise(x * 0.05, sd + 1)); gg.lineTo(WB, 960); gg.fill(); });
  // swamp glow at the bottom
  swampBase(gg, hor + 50, 960);
  glowEll(gg, 300, hor + 70, 320, 60, C.violet, 0.35, 6);
  // moon haze + ship silhouettes (blurry dark blobs with glow dots)
  glowPx(gg, 420, 140, 120, C.ice, 0.2, 6); pdisc(gg, 420, 140, 30, mix(C.ice, HZ, 0.35));
  [[110, 250, 110], [330, 200, 70]].forEach(([x, y, w], i) => { gg.fillStyle = K(mix(C.dusk, C.night, 0.4)); gg.beginPath(); gg.ellipse(x + Math.sin(t * 0.3 + i) * 3, y, w * 0.5, w * 0.18, 0, Math.PI, TAU); gg.fill(); gg.fillRect(x - w * 0.5 + Math.sin(t * 0.3 + i) * 3, y, w, 5); for (let k = 0; k < 7; k++) R(gg, x - w * 0.4 + k * w * 0.13, y + 7, 2, 2, k % 3 ? mix(C.glow, C.steel, 0.35) : mix(C.violet, C.steel, 0.3)); });
}
