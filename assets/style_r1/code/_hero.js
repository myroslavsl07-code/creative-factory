// The people rig of «Сорок тысяч лет культивации»: ONE skeleton (hip, spine, two-bone legs and arms, a head in profile), two builds:
//   who: "liyao" (default) — a lean boy of 17: dark messy hair, dirt-yellow windbreaker, goggles, essence watch on the LEFT (far) wrist
//        "leung" — Fatty Leung: heavy, red face, nose sunk in fat, short hair, salvager vest
// NOTE: use zoom 1, 1.5 or 2 only (the integer scale keeps the pixels crisp; 1.15 or 1.4 give striped faces).
// person(g, o, t): o = {who, x, feet, scale (1.5 = 150 px tall), face: 1 | -1, pose, mood, talk, goggles, red, wind, light, rim}
//   x = centre of the body on the 540×960 grid, feet = y of the soles (default FEET 600), face 1 looks right.
//   pose: stand | crouch (hiding, peeking) | run | jump | ride (on the sword; add o.sword) | point | fist
//         or a list [[sec, pose, blendSec], ...] — poses blend smoothly.  speed: run cycle rate (7.5); air: px lifted (jump).
//   mood: neutral | smirk | shout | worried | angry | calm (a list [[sec, mood], ...] works); talk: true | [[sec, bool]].
//   goggles: "eyes" | "forehead" | "neck" (Li Yao); red: true — the red HUD overlay on the lens when worn on the eyes; wind: 0..1 hair and coat flutter.
//   arm: "down" | "point" | "fist" — overrides the near arm in stand/run;  watch: true (default for liyao) — cyan glow on the left wrist.
//   sprite outline: 1 logical px ink; rim: colour of the rim light (default steel-ice) on the side the light comes from (rimDir [dx, dy]).
// sword(g, o): «Малыш Чёрный»: {x, y (centre line of the blade), face, scale, ang (radians), glow}.
// rider(g, o, t): the sword plus Li Yao standing on it plus a cyan trail: {x, y (the blade top), face, scale, ang, trail 0..1, ...person params}
const BUILD = {
  liyao: { tw0: 14, tw1: 15, leg0: 9, leg1: 6.5, arm0: 6, arm1: 5, headR: 1, sh: 31, th: 24, shin: 24, ua: 17, fa: 17, belly: 0 },
  leung: { tw0: 26, tw1: 27, leg0: 12, leg1: 9, arm0: 9, arm1: 7.5, headR: 1.15, sh: 30, th: 24, shin: 23, ua: 17, fa: 16, belly: 10 },
};
const shoulderOf = (hip, lean, B) => [hip[0] + Math.sin(lean) * B.sh, hip[1] - Math.cos(lean) * B.sh];

function poseJ(name, t, o, B) {
  const bob = Math.sin(t * 2.2), ph = t * (o.speed || 7.5);
  let hip, lean, tilt = 0, fN, fF, hN, hF, tail = 3, fwd = 0;
  const hands = (S, n, f) => { hN = [S[0] + n[0], S[1] + n[1]]; hF = [S[0] + f[0], S[1] + f[1]]; };
  if (name === "crouch") {
    hip = [-8, -22 + bob * 0.5]; lean = 0.62; fN = [11, 0]; fF = [4, 0]; tilt = -0.42 + Math.sin(t * 1.3) * 0.04; fwd = 3;
    const S = shoulderOf(hip, lean, B); hands(S, [13, 18], [8, 20]);
  } else if (name === "run") {
    hip = [0, -43 + 2.5 * Math.cos(2 * ph)]; lean = 0.3; tilt = -0.2; fwd = 2; tail = 7 + 4 * Math.sin(ph * 2);
    const lg = (p) => [24 * Math.sin(p), -18 * Math.pow(Math.max(0, Math.cos(p)), 0.8)];
    fN = lg(ph); fF = lg(ph + Math.PI);
    const S = shoulderOf(hip, lean, B), ar = (p) => [7 + 17 * Math.sin(p + Math.PI), 19 - 8 * Math.max(0, Math.sin(p + Math.PI))];
    hands(S, ar(ph), ar(ph + Math.PI));
  } else if (name === "jump") {
    hip = [0, -62 - (o.air || 0) + bob * 0.4]; lean = 0.22; tilt = -0.15; fN = [21, -38 - (o.air || 0)]; fF = [-17, -26 - (o.air || 0)]; tail = 9;
    const S = shoulderOf(hip, lean, B); hands(S, [23, -7], [-16, 9]);
  } else if (name === "ride") {
    hip = [-2, -37 + bob * 0.5]; lean = 0.3; tilt = -0.12; fN = [11, 0]; fF = [-13, 0]; tail = 10 + 2 * Math.sin(t * 9);
    const S = shoulderOf(hip, lean, B); hands(S, [21, 6], [-17, 4]);
  } else {                                                    // stand, point, fist
    hip = [0, -47 + bob * 0.6]; lean = 0.04; fN = [8, 0]; fF = [-5, 0];
    const S = shoulderOf(hip, lean, B), sw = Math.sin(t * 1.7) * 0.8;
    hands(S, [4 + sw, 31], [-3 - sw, 31]);
    if (name === "point") hN = [S[0] + 31, S[1] - 1];
    if (name === "fist") hN = [S[0] + 15, S[1] - 7];
  }
  const S = shoulderOf(hip, lean, B);
  if (o.arm === "point") hN = [S[0] + 31, S[1] - 1]; else if (o.arm === "fist") hN = [S[0] + 15, S[1] - 7];
  return { hip, lean, tilt, fN, fF, hN, hF, tail, fwd };
}
function blendJ(a, b, u) {
  const L = (p, q) => (Array.isArray(p) ? p.map((v, i) => lerp(v, q[i], u)) : lerp(p, q, u)), r = {};
  for (const k in a) r[k] = L(a[k], b[k]); return r;
}
function jointsAt(spec, t, o, B) {
  if (!Array.isArray(spec)) return poseJ(spec || "stand", t, o, B);
  let cur = poseJ(spec[0][1], t, o, B);
  for (let i = 1; i < spec.length; i++) { const [ts, nm, dur] = spec[i]; if (t >= ts) cur = blendJ(cur, poseJ(nm, t, o, B), sm((t - ts) / (dur || 0.4))); }
  return cur;
}
const listAt = (spec, t, def) => { if (!Array.isArray(spec)) return spec == null ? def : spec; let v = spec[0][1]; for (const s of spec) if (t >= s[0]) v = s[1]; return v; };

function person(g, o, t) {
  t = t || 0;
  const who = o.who || "liyao", B = BUILD[who] || BUILD.liyao, leung = who === "leung", F = o.face < 0 ? -1 : 1, S = o.scale || 1.5;
  const x = o.x == null ? 300 : +o.x, feet = o.feet == null ? FEET : +o.feet;
  const J = jointsAt(o.pose, t, o, B), mood = listAt(o.mood, t, "neutral"), talking = !!listAt(o.talk, t, false);
  const gog = o.goggles == null ? (leung ? "none" : "neck") : o.goggles, wind = o.wind == null ? 0 : +o.wind;
  const P = (p) => [x + F * p[0] * S, feet + p[1] * S];
  const PAL = leung
    ? { skin: mix(C.skin, C.red, 0.5), skinD: mix(C.skin, C.red, 0.75), cloth: mix(C.steel, C.haze, 0.35), clothD: mix(C.dusk, C.haze, 0.2), vest: C.rust_d, vestD: mix(C.rust_d, C.ink, 0.45), pants: mix(C.coat_d, C.ink, 0.35), hair: mix(C.ink, C.dusk, 0.35), boot: mix(C.ink, C.rust_d, 0.3) }
    : { skin: C.skin, skinD: mix(C.skin, C.rust, 0.35), cloth: C.coat, clothD: C.coat_d, vest: C.coat, vestD: C.coat_d, pants: mix(C.dusk, C.ink, 0.25), hair: mix(C.ink, C.dusk, 0.5), boot: mix(C.rust_d, C.ink, 0.4) };
  const hip = J.hip, lean = J.lean, sh = shoulderOf(hip, lean, B), nrm = [Math.cos(lean), Math.sin(lean)];
  const neck = [sh[0] + Math.sin(lean * 0.6) * 4, sh[1] - Math.cos(lean * 0.6) * 4], hc = [neck[0] + J.fwd + Math.sin(J.tilt) * 6, neck[1] - 11 * B.headR];
  const post = [];
  const edge = (a, b, w0, w1, col, dk) => { const A = P(a), Bp = P(b); limbT(g, A[0], A[1], Bp[0], Bp[1], w0 * S + 2, w1 * S + 2, dk); limbT(g, A[0], A[1], Bp[0], Bp[1], w0 * S, w1 * S, col); };
  const arm = (hand, far) => {
    const e = ik(sh[0], sh[1], hand[0], hand[1], B.ua, B.fa, -0.35, 1), sleeve = leung ? PAL.cloth : PAL.cloth, dk = far ? mix(PAL.clothD, C.ink, 0.35) : PAL.clothD;
    edge(sh, e.j, B.arm0, B.arm1, far ? mix(sleeve, C.ink, 0.28) : sleeve, dk);
    edge(e.j, e.e, B.arm1, B.arm1 * 0.9, far ? mix(sleeve, C.ink, 0.28) : sleeve, dk);
    const hp = P(e.e); disc(g, hp[0], hp[1], (leung ? 3.3 : 2.7) * S, far ? PAL.skinD : PAL.skin);
    if (far && !leung && o.watch !== false) { const wp = P([e.e[0] + (e.j[0] - e.e[0]) * 0.18, e.e[1] + (e.j[1] - e.e[1]) * 0.18]); rect(wp[0] - 2.2 * S, wp[1] - 1.4 * S, 4.4 * S, 2.8 * S, C.steel, g); rect(wp[0] - 1.1 * S, wp[1] - 0.8 * S, 2.2 * S, 1.6 * S, C.glow, g); post.push(() => add(cx, () => glow(cx, wp[0], wp[1], 5 * S, C.glow, 0.3 + 0.1 * Math.sin(t * 5)))); }
  };
  const leg = (foot, far) => {
    const e = ik(hip[0], hip[1], foot[0], foot[1], B.th, B.shin, 1, 0.1), col = far ? mix(PAL.pants, C.ink, 0.35) : PAL.pants, dk = mix(PAL.pants, C.ink, 0.5);
    edge(hip, e.j, B.leg0, B.leg1 + 0.7, col, dk); edge(e.j, [e.e[0] - 0.5, e.e[1] - 5], B.leg1 + 0.7, B.leg1, col, dk);
    const f = e.e, bc = far ? mix(PAL.boot, C.ink, 0.3) : PAL.boot;
    fillPoly(g, [[f[0] - 4.2, f[1] - 9], [f[0] + 3.2, f[1] - 9], [f[0] + 3.6, f[1] - 4], [f[0] + 11, f[1] - 2.5], [f[0] + 11.5, f[1] + 0.5], [f[0] - 4.2, f[1] + 0.5]].map(P), bc);
    const a = P([f[0] - 4.2, f[1] - 0.6]), b = P([f[0] + 11.5, f[1] + 0.6]); rect(Math.min(a[0], b[0]), a[1] - 1, Math.abs(b[0] - a[0]), 1.5 * S, C.ink, g);
  };
  // ---- the body, far parts first
  arm(J.hF, true); leg(J.fF, true);
  if (B.belly) { const bp = P([hip[0] + 10, hip[1] - 12]); ell(g, bp[0], bp[1], (B.belly + 11) * S * 0.55, 15 * S, PAL.vestD); ell(g, bp[0], bp[1] - 0.5 * S, (B.belly + 10) * S * 0.5, 14 * S, PAL.vest); }
  // coat tail flutters behind
  const hb = [hip[0] - nrm[0] * 7, hip[1] - 2], tl = J.tail + wind * 8;
  fillPoly(g, [P([hb[0], hb[1] - 3]), P([hb[0] - 4 - tl, hb[1] + 5 - tl * 0.2]), P([hb[0] - 3 - tl * 0.45, hb[1] + 14]), P([hip[0] + 6, hip[1] + 11]), P([hip[0] + 8, hip[1] - 1])], PAL.vestD);
  edge(hip, sh, B.tw0, B.tw1, PAL.vest, PAL.vestD);
  if (B.belly) fillPoly(g, [P([hip[0] - 9, hip[1] - 2]), P([hip[0] + 9 + B.belly, hip[1] - 6]), P([hip[0] + 8, hip[1] + 9]), P([hip[0] - 9, hip[1] + 9])], PAL.vest);
  else {
    const fr = (u, d) => P([hip[0] + (sh[0] - hip[0]) * u + nrm[0] * d, hip[1] + (sh[1] - hip[1]) * u + nrm[1] * d]);      // a point along the spine, d to the front
    for (let u = 0.04; u <= 0.98; u += 0.06) { const a = fr(u, B.tw0 / 2 - 1.2), b = fr(u + 0.06, B.tw0 / 2 - 1.2); rect(a[0], a[1], 1.4, (b[1] - a[1]) + 1, mix(PAL.cloth, C.haze_l, 0.35), g); }     // the lit front seam of the windbreaker
    const zA = fr(0.0, 3.4), zB = fr(0.95, 3.4); limb(g, zA[0], zA[1], zB[0], zB[1], 1, PAL.clothD);
    const pk = fr(0.28, 1.5); rect(pk[0] - 2, pk[1], 5 * S * 0.8, 1, PAL.clothD, g);
  }
  const cn = P([neck[0] - 0.5, neck[1] + 2]); if (!leung) { ell(g, cn[0], cn[1] + 2, 6.5 * S * 0.8, 4.5 * S * 0.8, PAL.clothD); ell(g, cn[0] + F, cn[1] + 1, 5.5 * S * 0.8, 3.6 * S * 0.8, PAL.cloth); }
  else ell(g, cn[0], cn[1] + 1, 7 * S * 0.8, 4.5 * S * 0.8, PAL.skinD);
  leg(J.fN, false);
  // ---- head (profile; local unit = 1, head centre hc)
  const R = B.headR, ca = Math.cos(J.tilt * F * 0), cs = Math.sin(J.tilt);
  const HP = (px, py) => { const rx = px * R, ry = py * R, a = J.tilt; return P([hc[0] + rx * Math.cos(a) - ry * Math.sin(a), hc[1] + rx * Math.sin(a) + ry * Math.cos(a)]); };
  const hp = (pts) => pts.map((p) => HP(p[0], p[1]));
  const ne = P([neck[0] + 1, neck[1] + 2]); limbT(g, ne[0], ne[1], HP(0, 6)[0], HP(0, 6)[1], 6 * S * R, 6 * S * R, PAL.skinD);            // the neck
  fillPoly(g, hp(leung ? [[-9, 2], [-10, -4], [-6, -9], [1, -11], [7, -9], [9, -5], [9.5, -1], [10.5, 1], [10, 3], [9, 4], [10, 6], [9, 8], [10, 10], [6, 12], [0, 13], [-6, 11], [-9, 7]]
    : [[-9, 3], [-9.5, -4], [-6, -9], [1, -11], [6, -9.5], [8.5, -6], [9, -2], [9.2, -0.5], [12, 2.2], [9.4, 3.2], [9, 5], [10, 6.2], [8.8, 7.6], [9.3, 9.6], [6.5, 11.5], [1, 12.2], [-4, 10.5], [-8, 6]]), PAL.skin);
  fillPoly(g, hp(leung ? [[-9, 2], [-4, 6], [0, 13], [-6, 11], [-9, 7]] : [[-9, 3], [-5, 4], [-3, 10], [-8, 6]]), PAL.skinD);             // the shade under the ear and jaw
  // hair
  const hw = wind * 5;
  if (leung) fillPoly(g, hp([[-10, 3], [-10.5, -5], [-6, -10.5], [1, -12.5], [7, -10], [9.5, -5.5], [7, -6.5], [3, -8], [-3, -7], [-6, -3], [-7, 3]]), PAL.hair);
  else {
    fillPoly(g, hp([[-10, 5], [-11, -3], [-8, -10], [-1, -13.5], [6, -12.5], [10, -7], [9.5, -4.5], [6.5, -6.5], [4.5, -2.8], [3, -7.5], [0, -4.5], [-2, -7.5], [-4, -2], [-6, -1], [-6.5, 4], [-8, 7]]), PAL.hair);
    for (const sp of [[[-8, -10], [-14 - hw, -13], [-4, -12.5]], [[-3, -13], [-6 - hw * 0.6, -19], [2, -13]], [[3, -13], [8, -18.5], [8, -10.5]], [[-9, -1], [-16 - hw * 1.8, -1 + hw * 0.3], [-9, 5]], [[-9, 4], [-15 - hw * 1.6, 7 + hw * 0.5], [-7, 8]]]) fillPoly(g, hp(sp), PAL.hair);
    const rc = mix(C.steel, C.ice, 0.3); for (const [a, b] of [[[-6, -11.5], [0, -13]], [[1, -13], [5.5, -12]], [[-11, -4], [-9, -9]]]) { const A = HP(a[0], a[1]), Bp = HP(b[0], b[1]); limb(g, A[0], A[1], Bp[0], Bp[1], 1, rc); }
  }
  // ear
  const ea = HP(-2.5, 2.5); ell(g, ea[0], ea[1], 1.9 * S * 0.8, 2.6 * S * 0.8, PAL.skinD);
  // face: eye, brow, nose shade, mouth
  const eye = HP(5.2, -1.6), bw = (dy0, dy1) => { const A = HP(2.6, -5 + dy0), Bp = HP(8.6, -5 + dy1); limb(g, A[0], A[1], Bp[0], Bp[1], Math.max(1, 1.2 * S * 0.8), mood === "angry" || leung ? C.ink : PAL.hair); };
  const blink = (Math.sin(t * 1.1 + 0.3) > 0.985) ? 0 : 1;
  if (gog !== "eyes") {
    ell(g, eye[0], eye[1], 2.1 * S * 0.8, (blink ? 1.5 : 0.5) * S * 0.8, C.white); if (blink) { rect(eye[0] + F * 0.9 * S * 0.8 - 0.8, eye[1] - 1.1 * S * 0.8, 1.6 * S * 0.8, 2.2 * S * 0.8, C.ink, g); rect(eye[0] + F * 1.1 * S * 0.8 - 0.4, eye[1] - 0.9 * S * 0.8, 0.8, 0.8, C.white, g); }
    rect(eye[0] - 2.2 * S * 0.8, eye[1] - 1.9 * S * 0.8, 4.4 * S * 0.8, 1, C.ink, g);                                                        // the lid line
    if (mood === "angry") bw(-1.4, 1.6); else if (mood === "worried") bw(1.2, -1.6); else if (mood === "smirk") bw(0.4, -0.8); else if (mood === "shout") bw(-1, 0.4); else bw(0, 0);
  } else { bw(-2, -1); }
  const nt = HP(leung ? 10.3 : 11.6, leung ? 1.6 : 2.2); rect(nt[0] - 1, nt[1] - 0.5, 2, 1.5, PAL.skinD, g);
  const mo = HP(6.6, 7.4), mw = 3.4 * S * 0.8, open = mood === "shout" ? 1 : (talking ? (0.5 + 0.5 * Math.sin(t * 13)) : 0);
  if (open > 0.15 && mood !== "smirk") { rect(mo[0] - (F > 0 ? 0 : mw), mo[1] - 1, mw, 1 + open * 2.6 * S * 0.8, C.ink, g); rect(mo[0] - (F > 0 ? 0 : mw) + F * 0, mo[1] - 1, mw, 1, mix(C.white, C.skin, 0.2), g); }
  else { rect(mo[0] - (F > 0 ? 0.5 : mw - 0.5), mo[1], mw, 1, mix(C.rust_d, C.ink, 0.4), g); if (mood === "smirk") rect(mo[0] + F * (mw - 0.5) - 0.5, mo[1] - 1, 1, 1, mix(C.rust_d, C.ink, 0.4), g); }
  // goggles
  if (!leung) {
    const strapC = mix(C.dusk, C.ink, 0.35), frameC = C.steel;
    if (gog === "eyes") {
      const a = HP(-10, -3.5), b = HP(5.4, -3.5); limb(g, a[0], a[1], b[0], b[1], 2.2 * S * 0.8, strapC);
      const L = HP(5.6, -1.7); ell(g, L[0], L[1], 4.1 * S * 0.8, 3.3 * S * 0.8, frameC); ell(g, L[0], L[1], 3 * S * 0.8, 2.3 * S * 0.8, o.red ? mix(C.red, C.ink, 0.15) : mix(C.ice, C.steel, 0.4));
      if (o.red) { rect(L[0] - 1.2 * S * 0.8, L[1] - 0.6, 2.4 * S * 0.8, 1, mix(C.red, C.white, 0.5), g); rect(L[0] - 1.6 * S * 0.8, L[1] + 0.6 * S * 0.8, 3.2 * S * 0.8, 1, mix(C.red, C.white, 0.35), g); }
      else { rect(L[0] - 1.4 * S * 0.8, L[1] - 1.2 * S * 0.8, 1.6 * S * 0.8, 1, C.white, g); }
      ell(g, eye[0], eye[1] + 0.5 * S, 1.1 * S * 0.8, 0.9 * S * 0.8, o.red ? mix(C.red, C.white, 0.4) : C.ink);
      if (o.red) post.push(() => add(cx, () => glow(cx, L[0], L[1], 7 * S, C.red, 0.3)));
    } else if (gog === "forehead") {
      const a = HP(-10.5, -6.5), b = HP(8.5, -6.2); limb(g, a[0], a[1], b[0], b[1], 2 * S * 0.8, strapC);
      const L = HP(4, -9.4); ell(g, L[0], L[1], 4 * S * 0.8, 3.1 * S * 0.8, frameC); ell(g, L[0], L[1], 2.9 * S * 0.8, 2.1 * S * 0.8, mix(C.ice, C.steel, 0.45)); rect(L[0] - 1.2 * S * 0.8, L[1] - 1 * S * 0.8, 1.6 * S * 0.8, 1, C.white, g);
    } else if (gog === "neck") {
      const a = HP(-8, 9.5), b = HP(5, 13.5); limb(g, a[0], a[1], b[0], b[1], 1.8 * S * 0.8, strapC);
      const L = HP(5.5, 14.8); ell(g, L[0], L[1], 3.8 * S * 0.8, 2.9 * S * 0.8, frameC); ell(g, L[0], L[1], 2.7 * S * 0.8, 1.9 * S * 0.8, mix(C.ice, C.steel, 0.5)); rect(L[0] - 1.2 * S * 0.8, L[1] - 0.8 * S * 0.8, 1.6 * S * 0.8, 1, C.white, g);
    }
  }
  // the near arm on top
  arm(J.hN, false);
  return post;
}
// sprite wrapper: draws people with the outline and rim, then their glows
function actor(g, o, t) {
  let post = [];
  const rim = o.rim === undefined ? mix(C.steel, C.ice, 0.55) : o.rim;
  if (o.shadow !== false) shadow(g, o.x == null ? 300 : o.x, (o.feet == null ? FEET : o.feet) + 1, 20 * (o.scale || 1.5), 0.5);
  sprite(g, (s) => { post = person(s, o, t); }, { rim, rimDir: o.rimDir || [-1, -1], ow: o.ow });
  post.forEach((f) => f());
}

// ---- the flying sword «Малыш Чёрный»: black, rusty, a nick in the edge, the guard is two spread black wings
function swordShape(s, S, t, o = {}) {
  const P = (px, py) => [px * S, py * S], bl = mix(C.ink, C.dusk, 0.38), bl2 = mix(C.ink, C.dusk, 0.62), rs = C.rust, rsd = C.rust_d;
  // wings of the guard (the far one a little darker and smaller), swept back
  const wing = (sy, k, col) => { const p = [[-17, 0], [-21, sy * 5 * k], [-33, sy * 9 * k], [-41, sy * 8 * k], [-35, sy * 14 * k], [-46, sy * 16 * k], [-37, sy * 20 * k], [-47, sy * 26 * k], [-33, sy * 23 * k], [-26, sy * 27 * k], [-22, sy * 19 * k], [-15, sy * 7 * k], [-12, 0]]; fillPoly(s, p.map((q) => P(q[0], q[1])), col); };
  wing(-1, 1, bl); wing(1, 0.82, mix(bl, C.ink, 0.35));
  for (const sy of [-1]) for (const [a, b] of [[[-20, -3], [-34, -9.5]], [[-17, -2], [-30, -17]], [[-15, -1], [-24, -22]]]) { const A = P(a[0], a[1]), Bp = P(b[0], b[1]); limb(s, A[0], A[1], Bp[0], Bp[1], 1, mix(C.steel, bl, 0.5)); }
  // hilt: grip, pommel
  fillPoly(s, [[-18, -2.2], [-36, -2], [-36, 2], [-18, 2.6]].map((q) => P(q[0], q[1])), rsd);
  for (let i = 0; i < 5; i++) { const a = P(-21 - i * 3.2, -2.4), b = P(-19.5 - i * 3.2, 2.6); limb(s, a[0], a[1], b[0], b[1], 1, mix(C.ink, rsd, 0.4)); }
  disc(s, -38.5 * S, 0, 3.2 * S, bl2); disc(s, -38.8 * S, -0.3 * S, 1.4 * S, rs);
  // blade: a long flat blade seen a little from above (top face), the cutting edge is the lower one with a nick
  fillPoly(s, [[-18, -5], [30, -4.6], [66, -2.2], [88, 0.4], [60, 3.2], [47.5, 4.4], [44, 6.6], [40.5, 4.6], [30, 5.2], [-18, 5.6]].map((q) => P(q[0], q[1])), bl);
  fillPoly(s, [[-18, -5], [30, -4.6], [66, -2.2], [88, 0.4], [66, -0.8], [30, -1.6], [-18, -1.6]].map((q) => P(q[0], q[1])), bl2);                      // the lit top face
  limb(s, -16 * S, -4.6 * S, 66 * S, -2.2 * S, 1, mix(C.steel, C.ice, 0.4));                                                                               // the bright back edge
  limb(s, 6 * S, 0.3 * S, 74 * S, 0.1 * S, 1, mix(C.ink, bl, 0.5));                                                                                          // the fuller
  for (const [a, b, c, d, col] of [[4, 1, 18, 3.4, rs], [30, -3.5, 40, -1.5, rsd], [52, 1.4, 62, 2.6, rs], [10, -4, 14, -3, rsd], [-14, -1, -8, 3, rsd]]) fillPoly(s, [[a, b], [c, b + 0.2], [c, d], [a + 1, d - 0.5]].map((q) => P(q[0], q[1])), col);   // rust patches
  fillPoly(s, [[-17, -5.2], [-12, -5.2], [-12, 5.8], [-17, 5.8]].map((q) => P(q[0], q[1])), mix(C.ink, C.dusk, 0.15));                                       // the shoulder under the guard
  rect(-1.6 * S, -0.4 * S, 3 * S, 1.2 * S, mix(C.glow, C.ink, 0.35), s);                                                                                     // a worn dead glyph in the fuller
}
function sword(g, o, t) {
  t = t || 0; const F = o.face < 0 ? -1 : 1, S = o.scale || 1.5, gl = o.glow == null ? 0.6 : o.glow;
  if (gl > 0) add(g, () => { glow(g, o.x + F * 20 * S, o.y + 6 * S, 56 * S, C.glow, 0.18 * gl); glow(g, o.x - F * 20 * S, o.y + 2, 26 * S, C.glow, 0.18 * gl); });
  g.save(); g.translate(o.x, o.y); g.rotate((o.ang || 0) * F); g.scale(F, 1);
  const m = g.getTransform();
  sprite(g, (s) => { swordShape(s, S, t, o); }, { rim: mix(C.steel, C.ice, 0.6), rimDir: [-1, -1], rimA: 0.6, ow: 1 });
  g.restore();
}
function rider(g, o, t) {
  const F = o.face < 0 ? -1 : 1, S = o.scale || 1.2, ang = o.ang || 0, tr = o.trail == null ? 1 : o.trail;
  if (tr > 0) add(g, () => {                                          // essence trail: a few fading streaks behind the blade
    for (let i = 0; i < 4; i++) { const ln = (60 + 40 * hash(i)) * S * tr, yy = o.y + (i - 1.5) * 3 * S, ph = (t * 1.5 + i * 0.3) % 1, bx = o.x - F * 38 * S; const gr = g.createLinearGradient(bx, 0, bx - F * ln, 0); gr.addColorStop(0, rgba(i % 2 ? C.violet : C.glow, 0.5)); gr.addColorStop(1, rgba(C.glow, 0)); g.fillStyle = gr; g.fillRect(Math.min(bx, bx - F * ln), yy - ang * F * ln * 0.5 - 1, ln, 2); }
    for (let i = 0; i < 9; i++) { const u = (((t * 0.9 + hash(i * 3)) % 1) + 1) % 1; rect(o.x - F * (40 + u * 70) * S, o.y + (hash(i * 7) - 0.5) * 16 * S + u * 6, 2, 2, rgba(i % 3 ? C.glow : C.violet, 0.8 * (1 - u)), g); }
  });
  g.save(); g.translate(o.x, o.y); g.rotate(ang * F); g.translate(-o.x, -o.y);
  sword(g, { x: o.x, y: o.y + 5 * S, face: F, scale: S, ang: 0, glow: 0.7 }, t);
  actor(g, { ...o, pose: "ride", feet: o.y, shadow: false, wind: o.wind == null ? 1 : o.wind, goggles: o.goggles || "eyes" }, t);
  g.restore();
}
