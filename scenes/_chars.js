// _chars.js — Ли Яо and Толстяк Лян on the COARSE grid (216x384, one logical pixel = 5 screen px), after the neon-facts rig (round 4).
// Needs _px.js. Flat colour blocks, 2-3 tones, 1-px ink outline, no polygon folds. ONE fixed rig per character: bone lengths, IK arms and legs.
// Characters are drawn facing RIGHT and mirrored when o.dir = -1. x = centre column, gy = ground line under the feet.
//
// figure(who, x, gy, o)   who: "liyao" | "leung".   o: pose, t, dir (1|-1), mood, talk (bool), walk (phase 0..1 for run), look [dx,dy] (-1..1), rimL / rimR colours, shadow (default true)
//   liyao poses:  stand · talk (right hand open, raised) · point (right arm up-right, index finger) · run (o.walk = phase in cycles) · crouch (squat, right hand digs in the junk, o.dig 0..1 sways the hand)
//   leung poses:  stand · talk (right hand open, raised) · point · laugh (both hands on the belly, eyes ^ ^, belly bounces)
//   moods (face): calm | smug | shout | worry | grin (leung default) | laugh
// bust(who, x, y, o)      head + shoulders for dialogue, the SAME 5-px pixel, head drawn bigger. x = head centre, y = head top, o.k = head scale (default 2.2), o.dir, o.mood, o.talk, o.t, o.hand: "open"|"fist"|null (hand beside the chin)
// head(who, x, top, o)    just the head; o.k scale. Hair clump of chunky spikes, a face of a few pixels (2-px eyes, 1-2 px mouth).
// mini(x, gy, o)          Li Yao as a tiny ~44 px figure for wide shots: o.pose "stand" | "crouch"
// Returns joints for props: {head, hand, finger}.
window.RIG_ERRORS = window.RIG_ERRORS || [];
const HAIR = mix(C.night, C.dusk, 0.45), HAIR_HI = C.steel_l, SKIN = C.skin, SKIN_D = C.skin_d;
const BLUSH = mix(C.skin, C.red, 0.35), MOUTH = mix(C.skin_d, C.ink, 0.55);

// talk variants (o.talk = "hip" | "side" | "down" | "chest"; any string also moves the mouth): arm targets from the right shoulder sx
function chTalkVar(kind, sx, neckY, sn) {
  const b = Math.round(sn * 1.2), sy = neckY + 8;
  if (kind === "hip") return { tR: [sx + 24, sy + 18 + b], hR: [0.4, 1], tL: [sx - 2 * 16 - 6, sy + 36], hL: [-1, 0.1] };
  if (kind === "side") return { tR: [sx + 30, sy + 16 + b], hR: [0.2, 1] };
  if (kind === "down") return { tR: [sx + 12, sy + 32 + b], hR: [0.6, 0.6] };
  return { tR: [sx - 6, sy + 16 + b], hR: [0.7, 1] };        // chest
}
function _ik(r, t, l1, l2, hint) {
  let dx = t[0] - r[0], dy = t[1] - r[1], d = Math.hypot(dx, dy);
  const mx = l1 + l2 - 0.05, mn = Math.abs(l1 - l2) + 0.6;
  if (d > mx) { dx *= mx / d; dy *= mx / d; d = mx; }
  if (d < mn) { dx *= mn / d; dy *= mn / d; d = mn; }
  const ux = dx / d, uy = dy / d, a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(l1 * l1 - a * a, 0));
  let nx = -uy, ny = ux; if (nx * hint[0] + ny * hint[1] < 0) { nx = -nx; ny = -ny; }
  return { r: r.map(Math.round), m: [Math.round(r[0] + ux * a + nx * h), Math.round(r[1] + uy * a + ny * h)], e: [Math.round(r[0] + dx), Math.round(r[1] + dy)] };
}
// a limb of two thick segments: ink outline, shade on the far side, light on the near side
function limb(A, w, col, dk, hi) {
  const seg = [[A.r, A.m], [A.m, A.e]];
  for (const [a, b] of seg) line(a[0], a[1], b[0], b[1], C.ink, w + 2);
  for (const [a, b] of seg) line(a[0], a[1], b[0], b[1], dk, w);
  for (const [a, b] of seg) line(a[0] - 1, a[1], b[0] - 1, b[1], col, w - 2);
  if (hi) for (const [a, b] of seg) line(a[0] - 1, a[1], b[0] - 1, b[1], hi, 1);
  disc(A.m[0] - 1, A.m[1], (w >> 1) - 1, col);
}
function cuff(A, w, col, n = 4) {                         // a band near the hand
  const dx = A.e[0] - A.m[0], dy = A.e[1] - A.m[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
  line(A.e[0] - ux * n, A.e[1] - uy * n, A.e[0] - ux, A.e[1] - uy, col, w - 1);
  return [ux, uy];
}
function fist(p, s = 3) {
  rect(p[0] - s, p[1] - s, s * 2, s * 2, C.ink); rect(p[0] - s + 1, p[1] - s + 1, s * 2 - 2, s * 2 - 2, SKIN);
  rect(p[0] - s + 1, p[1] + s - 2, s * 2 - 2, 1, SKIN_D); pset(p[0] + s - 2, p[1] - s + 2, SKIN_D);
}
function openHand(p, s = 3) {                              // palm to the viewer: palm block, three fingers, thumb; every part scales with s
  const fw = Math.max(2, Math.round(s * 0.62)), fh = Math.max(3, Math.round(s * 1.1)), x0 = p[0] - s, y0 = p[1] - s + 1, pw = s * 2 + 1, ph = s * 2;
  rect(x0, y0, pw, ph, C.ink); rect(x0 + 1, y0 + 1, pw - 2, ph - 2, SKIN);
  const step = Math.floor((pw - 2) / 3);
  for (let i = 0; i < 3; i++) { const fx = x0 + 1 + i * step, h = fh + (i === 1 ? 1 : 0); rect(fx - 1 + (i ? 1 : 0), y0 - h, fw + 2 - (i ? 1 : 0), h + 1, C.ink); rect(fx + (i ? 1 : 0), y0 - h + 1, fw - 1 + (i ? 0 : 1), h, SKIN); }
  const tw = Math.max(2, Math.round(s * 0.6)); rect(x0 - tw - 1, p[1] - 1, tw + 2, Math.max(3, Math.round(s * 1.1)) + 1, C.ink); rect(x0 - tw, p[1], tw + 1, Math.max(3, Math.round(s * 1.1)) - 1, SKIN);
  rect(x0 + 1, y0 + ph - 2, pw - 2, 1, SKIN_D);
}
function pointer(e, m, s = 3) {                            // fist with the index finger along the arm (e = wrist, m = elbow)
  const dx = e[0] - m[0], dy = e[1] - m[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, nx = -uy, ny = ux;
  const P = (a, b) => [Math.round(e[0] + ux * a + nx * b), Math.round(e[1] + uy * a + ny * b)];
  const f0 = P(3, 0), f1 = P(11, 0);
  line(f0[0], f0[1], f1[0], f1[1], C.ink, 4); disc(e[0] + Math.round(ux * 2), e[1] + Math.round(uy * 2), s + 1, C.ink);
  line(f0[0], f0[1], f1[0], f1[1], SKIN, 2); disc(e[0] + Math.round(ux * 2), e[1] + Math.round(uy * 2), s, SKIN);
  pset(e[0] + Math.round(ux * 2 - nx * 2), e[1] + Math.round(uy * 2 - ny * 2), SKIN_D);
  return f1;
}
function boot(ax, ay, toe, big, col, hi) {                 // ankle (ax, ay); the sole is at ay+6; toe: +1 right, -1 left
  const S = (v) => (toe > 0 ? ax + v : ax - 1 - v), W = big ? 6 : 5, T = big ? 11 : 9;
  shape([[S(-W), ay - 3], [S(W - 1), ay - 3], [S(W), ay + 1], [S(T), ay + 3], [S(T), ay + 6], [S(-W), ay + 6]], col, { dark: C.ink, hi });
  rect(Math.min(S(-W + 1), S(T - 1)), ay + 5, Math.abs(T + W - 2) + 1, 1, C.ink);
  pset(S(T - 3), ay + 2, C.coat_d);                          // scuffed toe cap
}


// hair tufts radiating from a dome: centre (cx,cy) radius r (base units); list of [angle deg, length, half-base]; lean rotates every tip (a messy sweep)
function tufts(sh, cx, cy, r, list, lean = 0.25) {
  for (const [deg, h, b] of list) {
    const a = deg * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), at = a + lean, ct = Math.cos(at), st = Math.sin(at);
    const bx = cx + ca * r * 0.88, by = cy + sa * r * 0.88, nx = -sa * b, ny = ca * b;
    sh([[bx - nx, by - ny], [cx + ct * (r + h), cy + st * (r + h)], [bx + nx, by + ny]], HAIR);
  }
}
function mouthOpen(cx, top, w, h, o = {}) {              // an open mouth: ink outline, dark red inside, teeth row on top, tongue at the bottom
  rect(cx - (w >> 1) - 1, top - 1, w + 2, h + 2, C.ink); rect(cx - (w >> 1), top, w, h, mix(C.red, C.ink, 0.62));
  if (o.teeth !== false && h >= 3) rect(cx - (w >> 1), top, w, 1, C.white);
  if (o.tongue !== false && h >= 4) rect(cx - (w >> 1) + 2, top + h - 2, Math.max(2, w - 4), 2, mix(C.red, C.skin, 0.2));
}
function gogglesDown(X, Y, P, x, ey, k, o) {              // goggles over the eyes: strap, two lenses (translucent: the eyes stay readable), side glyph tab
  const cy = ey + 1, r = Math.max(3, P(3.2)), red = Math.min(o.lensK || 0, 0.25), lc = mix(C.steel_l, C.ice, 0.4);   // nearly clear cold glass, never pink
  const lw = X(-5.4) - r - 1, rw = X(5.4) + r + 1;                                                // the strap runs from the head edge to the lens, never across it
  rect(X(-13), cy - 1, lw - X(-13) + 1, 3, C.ink); rect(X(-13), cy, lw - X(-13) + 1, 1, C.steel); rect(rw, cy - 1, X(13) - rw + 1, 3, C.ink); rect(rw, cy, X(13) - rw + 1, 1, C.steel);
  for (const gx of [-5.4, 5.4]) {
    const cx = X(gx); circ(cx, cy, r + 1, C.ink);
    g.save(); g.globalAlpha = 0.07; disc(cx, cy, r, lc); g.restore();
    circ(cx, cy, r, mix(C.steel_l, C.red, red * 0.3)); pset(cx - 2, cy - r + 1, C.white); pset(cx - 3, cy - r + 2, C.white);
    if (o.lensShips) { rect(cx - 1, cy - r + 2, 3, 1, C.ink); pset(cx, cy - r + 1, C.ink); }   // ship hulls (dark, with a rim)
  }
  rect(X(-5.4) + r, cy - 1, X(5.4) - r - X(-5.4) - r + 1, 3, C.ink); rect(X(-5.4) + r + 1, cy, X(5.4) - r - X(-5.4) - r - 1, 1, C.steel);   // bridge
  const sx = X(11); rect(sx, cy - 3, 5, 7, C.ink); rect(sx + 1, cy - 2, 3, 5, C.steel); pset(sx + 2, cy - 1, C.glow); pset(sx + 2, cy + 1, C.glow); pset(sx + 3, cy, C.glow);   // glyph tab
  if (red > 0) {  }
}
// ---------------------------------------------------------------- HEADS
// base units: x centre 0, y from the crown of the skull 0 (hair spikes poke above it); k = scale. P rounds a length to pixels (>=1 if non-zero).
// o.mood: calm | smug | grin | shout | worry | wail | laugh;  o.fang (grin with one tooth), o.lick (tongue out of the corner), o.goggles: "up" (crown, default) | "down" | "none", o.lensK 0..1 (red), o.lensShips
function head(who, x, top, o = {}) {
  const k = o.k || 1, t = o.t || 0; let mood = o.mood || (who === "leung" ? "grin" : "calm");
  const MM = mood;                                                  // moods of both: calm smug grin shout(anger) worry(sad) wail laugh(joy) surprise effort sad joy anger
  if (who === "leung") mood = { anger: "shout", effort: "shout", sad: "worry", joy: "laugh" }[MM] || MM;
  const X = (v) => x + Math.round(v * k), Y = (v) => top + Math.round(v * k), P = (v) => Math.max(1, Math.round(v * k));
  const look = o.look || [0, 0], lx = look[0] > 0.3 ? 1 : look[0] < -0.3 ? -1 : 0, ly = look[1] > 0.3 ? 1 : look[1] < -0.3 ? -1 : 0;
  const noBlink = mood === "shout" || mood === "wail" || mood === "surprise" || mood === "joy" || mood === "effort" || mood === "anger" || o.noBlink;
  const blink = !noBlink && (o.blink !== undefined ? o.blink > 0.5 : (t % 4.1) > 3.95);
  let open = 0;
  if (o.talk) open = [0, 2, 1, 2, 0, 1, 2, 1][fr(t) % 8]; else if (mood === "shout" || mood === "laugh" || mood === "wail") open = 2;
  const sh = (pts, col, op) => shape(pts.map(([a, b]) => [X(a), Y(b)]), col, op || { dark: C.ink });
  const line2 = (ax, ay, bx, by, th) => line(X(ax), Y(ay), X(bx), Y(by), C.ink, th || 1);
  if (who === "leung") {
    const angry = mood === "shout", FACE = angry ? mix(SKIN, C.red, 0.17) : SKIN, FACE_D = angry ? mix(SKIN_D, C.red, 0.17) : SKIN_D;
    sh([[-15, 12], [-15, 5], [-11, 0], [-5, -3], [0, -3.5], [5, -3], [11, 0], [15, 5], [15, 12], [14, 22], [-14, 22]], HAIR);
    tufts(sh, 0, 8, 14, [[-160, 3, 3], [-130, 4, 3.5], [-100, 4, 3.5], [-70, 5, 3.5], [-40, 4, 3.5], [-15, 3, 3]], 0.3);
    rect(X(-17), Y(12), P(4), P(7), C.ink); rect(X(-16), Y(13), P(3), P(5), FACE); rect(X(-16), Y(14), 1, P(3), FACE_D); rect(X(13), Y(12), P(4), P(7), C.ink); rect(X(13), Y(13), P(3), P(5), FACE); rect(X(15), Y(14), 1, P(3), FACE_D);
    sh([[-12, 10], [12, 10], [14, 15], [13, 20], [9, 25], [4, 27], [-4, 27], [-9, 25], [-13, 20], [-14, 15]], FACE, { dark: FACE_D });
    // bangs, then a dull red headband over the roots
    sh([[-14, 6], [14, 6], [13, 12], [10, 10], [7, 13], [3, 10], [-1, 13], [-5, 10], [-9, 13], [-12, 11]], HAIR);
    rect(X(-14), Y(4), P(28), P(2), C.ink); rect(X(-13), Y(5), P(26), 1, mix(C.red, C.ink, 0.45));
    pset(X(-6), Y(5), C.red); pset(X(-5), Y(5), C.red);
    for (const [hx, hy] of [[-10, 0], [-4, -1], [3, -1], [9, 1], [-6, 8], [6, 8]]) { pset(X(hx), Y(hy), HAIR_HI); pset(X(hx) + 1, Y(hy), HAIR_HI); }
    if (angry) { glowDisc(x - P(8.5), Y(19.5), 7, C.red, 0.2); glowDisc(x + P(8.5), Y(19.5), 7, C.red, 0.2); }   // a smooth red flush on the cheeks
    // face (Li Yao's recipe, softer): eye white + iris + lid, brows, nose, mouth
    const lidM = mood === "smug" || mood === "suspicious", ey = Y(15), ew = P(4), eh = angry ? P(2.2) : lidM ? P(2.4) : mood === "surprise" ? P(4) : P(3), iw = P(2.2), ln = o.look ? lx : mood === "suspicious" ? 1 : 0, eyo = angry ? 1 : 0;
    for (const ex of [X(-8), X(4)]) {
      if (mood === "laugh" || blink) { rect(ex, ey + P(2), 1, 1, C.ink); rect(ex + 1, ey + P(1), ew - 2, 1, C.ink); rect(ex + ew - 1, ey + P(2), 1, 1, C.ink); continue; }
      rect(ex - 1, ey + eyo - 1, ew + 2, 1, C.ink); rect(ex, ey + eyo, ew, eh, C.white); rect(ex, ey + eyo + eh, ew, 1, FACE_D);
      const ix = ex + ((ew - iw) >> 1) + ln; rect(ix, ey + eyo, iw, eh, C.ink); pset(ix + 1, ey + eyo + (angry ? 0 : 1), C.white); rect(ix, ey + eyo + eh - 1, iw, 1, angry ? C.ink : C.steel);
      if (angry || lidM) rect(ex, ey + eyo, ew, 1, C.ink);                                    // heavy lid
    }
    const by = Y(11.5);
    if (angry) {                                                                            // furrowed: brows slant down to the nose, a crease between them
      line(X(-10), by - 2, X(-2), by + 2, C.ink, 2); line(X(10), by - 2, X(2), by + 2, C.ink, 2); rect(x, by - 1, 1, 4, FACE_D);
    } else if (mood === "surprise") { rect(X(-9), by - 3, P(6), 1, C.ink); rect(X(4), by - 3, P(6), 1, C.ink); pset(X(-9), by - 2, C.ink); pset(X(4) + P(6) - 1, by - 2, C.ink);
    } else if (mood === "smug") { rect(X(-10), by + 1, P(6), 1, C.ink); rect(X(4), by - 2, P(6), 1, C.ink); pset(X(4) + P(6), by - 1, C.ink);   // one brow lifted
    } else if (mood === "suspicious") { line(X(-10), by - 1, X(-3), by + 2, C.ink, 1); rect(X(3), by - 3, P(6), 1, C.ink); pset(X(3) - 1, by - 2, C.ink);
    } else if (mood === "worry") {                                                          // up and in
      line(X(-10), by + 2, X(-3), by - 2, C.ink, 1); line(X(10), by + 2, X(3), by - 2, C.ink, 1);
    } else { const up = 0; rect(X(-9), by + 1, P(2), 1, C.ink); rect(X(-9) + P(2), by - up, P(3), 1, C.ink); rect(X(8) - P(3) + 1, by - up, P(3), 1, C.ink); rect(X(8) - P(3) + 1 + P(3), by + 1, P(2), 1, C.ink); }
    if (angry) { rect(x - 1 + ln, Y(18), 3, 2, FACE); rect(x - 1 + ln, Y(19.5), 3, 1, FACE_D); pset(x - 3 + ln, Y(19.5), FACE_D); pset(x + 3 + ln, Y(19.5), FACE_D); }   // nose sunk between fat cheeks
    else pset(x + ln, Y(18.5), SKIN_D);
    const my = Y(21.5);
    if (angry) {
      if (open === 0) { rect(x - 2, my, 5, 1, C.ink); pset(x - 3, my + 1, C.ink); pset(x + 3, my + 1, C.ink); }                  // a tight, angry line
      else mouthOpen(x, my - 1, 5, 3, { tongue: false });                                                           // at most 5x3, dark inside, one row of teeth
    } else if (mood === "worry") {
      if (open === 0) { rect(x - 2, my, 4, 1, MOUTH); pset(x - 3, my + 1, MOUTH); pset(x + 2, my + 1, MOUTH); }
      else mouthOpen(x, my - 1, open === 1 ? 4 : 5, open === 1 ? 2 : 3, { tongue: false });
    } else if (mood === "surprise") { mouthOpen(x, my - 1, 3, 3, { tongue: false });
    } else if (mood === "smug" && open === 0) { rect(X(-3), my + 1, P(5), 1, MOUTH); rect(X(2), my, 2, 1, MOUTH); pset(X(2) + 2, my - 1, MOUTH); pset(X(-3) - 1, my + 1, MOUTH);
    } else if (mood === "suspicious" && open === 0) { rect(X(-3), my, P(5), 1, MOUTH); pset(X(2) + P(0) + 2, my + 1, MOUTH);
    } else if ((mood === "smug" || mood === "suspicious")) { mouthOpen(x, my - 1, 4, 2, { tongue: false });
    } else if (mood === "calm" && open === 0) { rect(X(-2), my, P(4), 1, MOUTH); }
    else if (open === 0 && mood !== "laugh") {                    // gentle closed smile
      rect(X(-3), my, P(6), 1, MOUTH); pset(X(-3) - 1, my - 1, MOUTH); pset(X(3) + P(0) + 0, my - 1, MOUTH);
    } else {
      const w = P(3), h = open === 1 && mood !== "laugh" ? P(1.2) : P(2);
      rect(x - (w >> 1) - 1, my - 1, w + 2, h + 2, C.ink); rect(x - (w >> 1), my, w, h, mix(C.red, C.ink, 0.55));
      if (h > 2) rect(x - (w >> 1) + 1, my + h - 1, Math.max(1, w - 2), 1, mix(C.red, C.ink, 0.2));
    }
    return;
  }
  // ---- Li Yao: lean face, messy dark hair in chunky spikes, goggles on the crown (or down over the eyes), sharp eyes
  const gog = o.goggles || "up";
  sh([[-13, 11], [-13, 5], [-9, 0], [-4, -3], [0, -3.5], [4, -3], [9, 0], [13, 5], [13, 11], [12, 21], [-12, 21]], HAIR);
  const sw = Math.floor(t * 2) % 2;
  tufts(sh, 0, 8, 14, [[-172, 4, 3.5], [-148, 6, 4.5], [-122, 5, 4.5], [-100, 7, 4.5], [-76, 6, 4.5], [-52, 7, 4.5], [-28, 6, 4.5], [-6, 4, 3.5]], 0.32 + sw * 0.08);
  rect(X(-14), Y(12), P(4), P(7), C.ink); rect(X(-13), Y(13), P(3), P(5), SKIN); rect(X(-13), Y(14), 1, P(3), SKIN_D); rect(X(10), Y(12), P(4), P(7), C.ink); rect(X(10), Y(13), P(3), P(5), SKIN); rect(X(12), Y(14), 1, P(3), SKIN_D);
  sh([[-10, 10], [10, 10], [10, 17], [8, 22], [4, 25], [-4, 25], [-8, 22], [-10, 17]], SKIN, { dark: SKIN_D });
  if (gog === "up") {                                              // a thin strap over the hair, two lenses (red accent) on the crown
    rect(X(-12), Y(5), P(24), 1, C.steel);
    for (const gx of [-4.5, 4.5]) { const cx = X(gx), cy = Y(3), r = Math.max(2, P(2.2)); disc(cx, cy, r + 1, C.ink); disc(cx, cy, r, C.steel_l); disc(cx, cy, Math.max(1, r - 1), C.red); pset(cx - 1, cy - 1, C.white); }
  } else if (gog === "down") rect(X(-13), Y(5), P(26), 1, C.steel);
  // fringe: heavy jagged bangs, stops above the brows
  sh([[-13, 7], [13, 7], [12, 14], [9, 11], [6, 14], [3, 10], [0, 14], [-3, 10], [-6, 14], [-9, 11], [-12, 13]], HAIR);
  for (const [hx, hy, n] of [[-9, -1, 3], [-4, -3, 4], [2, -3, 4], [8, 0, 3], [-7, 8, 2], [4, 8, 2]]) for (let i = 0; i < Math.round(n * k); i++) pset(X(hx) + (i >> 1), Y(hy) + Math.round(i / (k > 1.5 ? 1.4 : 1)), HAIR_HI);
  // brows and eyes: sharp, determined (inner end lower)
  const by = Y(13), sad = mood === "worry", bt = k >= 1.8 ? 2 : 1;
  const brow = (bx, dirn) => { rect(bx, by + (sad ? 1 : 0), P(3), bt, C.ink); rect(bx + (dirn > 0 ? P(3) : -P(2)), by + (sad ? 0 : 1) + (bt > 1 ? 1 : 0), P(2), bt, C.ink); };
  const hard = mood === "shout" || mood === "effort" || mood === "anger";
  if (hard) { line(X(-9), by - 1, X(-2), by + 2, C.ink, 2); line(X(9), by - 1, X(2), by + 2, C.ink, 2); }
  else if (mood === "surprise") { rect(X(-9), by - 3, P(4), 1, C.ink); rect(X(5), by - 3, P(4), 1, C.ink); pset(X(-9), by - 2, C.ink); pset(X(5) + P(4) - 1, by - 2, C.ink); }
  else if (mood === "sad") { line(X(-9), by + 2, X(-2), by - 1, C.ink, 1); line(X(9), by + 2, X(2), by - 1, C.ink, 1); }
  else if (mood === "joy") { rect(X(-8), by - 1, P(4), 1, C.ink); rect(X(4), by - 1, P(4), 1, C.ink); }
  else if (mood === "wail") { line(X(-9), by + 2, X(-2), by - 1, C.ink, 2); line(X(9), by + 2, X(2), by - 1, C.ink, 2); }
  else { brow(X(-8) + 1, 1); brow(X(7) - P(3) + 1, -1); }
  const ey = Y(16);
  for (const ex of [X(-7) + lx, X(3) + lx]) {
    const L = ex < x;
    if (mood === "wail") { const ew = P(4); rect(ex, ey + 1, ew, 1, C.ink); pset(L ? ex : ex + ew - 1, ey, C.ink); pset(L ? ex : ex + ew - 1, ey + 2, C.ink); pset(L ? ex : ex + ew - 1, ey + 3, C.ice); pset(L ? ex : ex + ew - 1, ey + 4, C.ice); continue; }
    if (mood === "joy") { const ew = P(4); pset(ex, ey + 2, C.ink); rect(ex + 1, ey + 1, ew - 2, 1, C.ink); pset(ex + ew - 1, ey + 2, C.ink); continue; }   // ^ ^ happy eyes
    if (mood === "surprise") { const ew = P(4), eh = P(4); rect(ex - 1, ey - 1, ew + 2, 1, C.ink); rect(ex, ey, ew, eh + 1, C.white); rect(ex, ey + eh + 1, ew, 1, SKIN_D); rect(ex + 1 + lx, ey + 1, 2, 2, C.ink); pset(ex + 1 + lx, ey + 1, C.white); continue; }
    if ((mood === "shout" && !o.eyesOpen) || mood === "effort") {                                                // eyes squeezed shut: > <
      const ew = P(4); line(L ? ex : ex + ew - 1, ey - 1, L ? ex + ew - 1 : ex, ey + 1, C.ink, 1); line(L ? ex : ex + ew - 1, ey + 3, L ? ex + ew - 1 : ex, ey + 1, C.ink, 1); continue;
    }
    if (blink) { rect(ex, ey + P(1), P(4), 1, C.ink); continue; }
    if (k >= 1.2) {                                                                       // close-up: white of the eye, big iris, lid
      const ew = P(4), eh = P(3), ix = ex + (L ? ew - P(2.2) : 0) + lx, iy = ey + 1 + (ly > 0 ? 1 : 0), ih = eh - (ly > 0 ? 1 : 0);
      rect(ex - 1, ey - 1, ew + 2, 2, C.ink); rect(ex, ey + 1, ew, eh, C.white); rect(ex, ey + eh, ew, 1, SKIN_D);
      rect(ix, iy, P(2.2), ih, C.ink); rect(ix + 1, iy + 1, P(0.8), P(0.8), C.white); rect(ix, ey + 1 + eh - 2, P(2.2), 1, C.steel);
      if (mood === "wail") { pset(ex + (L ? 0 : ew - 1), ey + eh + 1, C.ice); pset(ex + (L ? 0 : ew - 1), ey + eh + 2, C.ice); }   // a tear
      continue;
    }
    rect(ex, ey, P(4), 1, C.ink);                                                       // lid line
    rect(ex + (L ? 0 : P(1)), ey + 1, P(3), Math.max(1, P(2)), C.ink);             // iris block, 2-px eye
    pset(ex + (L ? 1 : P(1) + 1), ey + 1 + ly, C.white);
  }
  pset(x + lx, Y(19), SKIN_D); if (k > 1.5) pset(x + lx, Y(20), SKIN_D);
  const my = Y(22);
  if (mood === "wail") mouthOpen(x + lx, Y(20.6), P(4), P(3.4), { tongue: false, teeth: false });
  else if (mood === "surprise") mouthOpen(x + lx, Y(21), P(2.6), P(3), { tongue: false, teeth: false });
  else if (mood === "joy") mouthOpen(x + lx, Y(21), P(5), P(2.4), { tongue: true });
  else if (mood === "sad") { rect(x - 2 + lx, my + 1, 5, 1, C.ink); pset(x - 3 + lx, my + 2, C.ink); pset(x + 3 + lx, my + 2, C.ink); }
  else if (mood === "anger") { rect(x - 3 + lx, my, 7, 1, C.ink); pset(x - 4 + lx, my + 1, C.ink); pset(x + 4 + lx, my + 1, C.ink); }
  else if (mood === "effort") { rect(x - 3 + lx, my - 1, 7, 3, C.ink); rect(x - 2 + lx, my, 5, 1, C.white); pset(x + lx, my, C.ink); }
  else if (mood === "shout" && o.eyesOpen) mouthOpen(x + lx, Y(21.4), P(4), P(2.6), { tongue: false });
  else if (mood === "shout") mouthOpen(x + lx, Y(20.2), P(7), P(4.6), { tongue: true });
  else if (open === 0 && mood === "grin") {                                                // a wide grin with one fang
    const gx = x + lx;                                                                          // a small smile: one ink line, lifted corners
    rect(gx - 3, my, 7, 1, C.ink); pset(gx - 4, my - 1, C.ink); pset(gx + 4, my - 1, C.ink); rect(gx - 2, my + 1, 5, 1, SKIN_D);
  } else if (open === 0) {
    rect(X(-2) + lx, my, P(4), 1, MOUTH);
    if (mood === "smug") pset(X(3) + P(1) + lx, my - 1, MOUTH);
  } else if (open === 1) { rect(x + lx - 2, my, 4, 1, C.ink); rect(x + lx - 1, my + 1, 2, 1, MOUTH); }
  else { rect(x + lx - 2, my - 1, 5, 3, C.ink); rect(x + lx - 1, my, 3, 1, mix(C.red, C.ink, 0.5)); }
  if (o.lick) { const TG = mix(C.red, C.skin, 0.45); rect(x + lx + 2, my + 1, 4, 4, C.ink); rect(x + lx + 3, my + 1, 2, 3, TG); pset(x + lx + 3, my + 3, mix(TG, C.red, 0.4)); }
  if (gog === "down") gogglesDown(X, Y, P, x, ey, k, o);
  if (o.sweat) { const sy = Y(8) + (fr(t) % 3 === 0 ? 1 : 0); rect(X(10), sy, 2, 3, C.ink); rect(X(10), sy + 1, 1, 2, C.ice); pset(X(10), sy, C.white); }
}

// ---------------------------------------------------------------- FIGURES (full body)
const HK = 1.25;                                                        // head scale in the full-body rig (cute, not childish)
const LY = { hip: 58, neck: 100, sh: 12, UA: 23, FA: 21, w: 6 };       // Li Yao: lean, ~133 px with the hair
const LG = { hip: 58, neck: 100, sh: 16, UA: 23, FA: 21, w: 8 };        // Leung: stout, ~118 px
const chStep = (a, b, v) => { const u = clampi((v - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
function _legs(hipX, hipY, gy, ph, l1, l2, big, o) {                    // two IK legs
  const run = o.pose === "run", crouch = o.pose === "crouch", res = [];
  for (let i = 0; i < 2; i++) {
    const hx = hipX + (run || crouch ? 0 : (i ? 1 : -1) * (big ? 7 : 4));
    let ax = hx + (i ? 1 : -1) * (big ? 2 : 1) + (o.stance ? (i ? 1 : -1) * o.stance : 0), ay = gy - 6;
    if (run) { const f = ph * Math.PI * 2 + i * Math.PI; ax = hipX + Math.sin(f) * 15; ay = gy - 6 - Math.max(0, Math.cos(f)) * 11; }
    if (crouch) { ax = hipX + (i ? 13 : 0); ay = gy - 6; }
    res.push(_ik([hx, hipY], [ax, ay], l1, l2, [o.kneeOut ? (i ? 1 : -1) : 1, crouch ? -0.3 : 0.05]));
  }
  return res;
}
function chSeatBlock(x0, x1, seatY, gy) {                                 // a heap of scrap under a seated figure: a top plate at seatY, falling to the floor gy
  shape([[x0, seatY], [x1, seatY], [x1 + 3, seatY + 9], [x1 + 1, gy], [x0 - 4, gy], [x0 - 2, seatY + 12]], C.steel, { dark: C.dusk, hi: C.steel_l });
  rect(x0 + 1, seatY + 1, x1 - x0 - 1, 2, C.steel_l); rect(x0, seatY + 3, x1 - x0 + 1, 1, C.dusk);
  rect(x0 + 3, seatY + 10, 11, 6, C.dusk); rect(x0 + 3, seatY + 10, 11, 1, C.ink); rect(x0 + 17, seatY + 13, 9, 9, C.night); rect(x0 + 17, seatY + 13, 9, 1, C.steel);
  rect(x1 - 8, seatY + 7, 3, 12, C.ink); disc(x0 + 8, gy - 8, 4, C.dusk); circ(x0 + 8, gy - 8, 4, C.ink); pset(x1 - 3, seatY + 4, C.glow_d);
}
function neckGoggles(nx, neckY) {                                      // goggles pulled down to the neck: a strap round it and one flat frame resting on the collarbone (no dots)
  line(nx - 8, neckY - 1, nx - 7, neckY + 7, C.ink, 2); line(nx + 8, neckY - 1, nx + 7, neckY + 7, C.ink, 2);
  rect(nx - 9, neckY + 6, 19, 6, C.ink); rect(nx - 8, neckY + 7, 17, 4, C.steel); rect(nx - 8, neckY + 7, 17, 1, C.steel_l); rect(nx, neckY + 6, 1, 6, C.ink);
}
function watchOn(e, m, o) {                                            // the old watch on the wrist (wrist e, elbow m): worn strap, a disc with a cyan face
  const dx = e[0] - m[0], dy = e[1] - m[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, w = [Math.round(e[0] - ux * 5), Math.round(e[1] - uy * 5)];
  line(Math.round(e[0] - ux * 8), Math.round(e[1] - uy * 8), Math.round(e[0] - ux * 2), Math.round(e[1] - uy * 2), C.ink, 5); line(Math.round(e[0] - ux * 8), Math.round(e[1] - uy * 8), Math.round(e[0] - ux * 2), Math.round(e[1] - uy * 2), mix(C.coat_d, C.night, 0.5), 3);
  disc(w[0], w[1], 4, C.ink); disc(w[0], w[1], 3, C.steel_l); disc(w[0], w[1], 2, o.glow ? C.glow : C.glow_d);
  if (o.glow) { glowDisc(w[0], w[1], 8, C.glow, 0.55); disc(w[0], w[1], 1, C.white); }
  if (o.glint) { pset(w[0] - 1, w[1] - 1, C.white); pset(w[0] - 2, w[1], C.white); pset(w[0] - 1, w[1] + 1, C.white); pset(w[0], w[1] - 2, C.white); }
  return w;
}
function drawLiYao(x, gy, o) {
  const t = o.t || 0; let pose = o.pose || "stand";
  // pose phases that depend on time: wail (sits, then jumps up), hustle (goggles to the neck, rub, run)
  let lift = 0, drop = 0, sweat = false, lick = false;
  if (pose === "wail") { const wt = o.wailT == null ? 1e9 : o.wailT; if (t < wt) { pose = "sit"; sweat = true; } else { const u = (t - wt) / 0.3; drop = (1 - chStep(0, 0.55, u)) * 36; lift = (6 + (fr(t) % 4 < 2 ? 0 : 1)) * chStep(0.3, 0.8, u); pose = "wailup"; } }
  if (pose === "hustle") pose = (o.runT != null && t >= o.runT) ? "run" : (o.rubT != null && t >= o.rubT) ? "rub" : "stand";
  const hustled = o.pose === "hustle"; if (hustled && pose === "rub") lick = true;
  const run = pose === "run", cr = pose === "crouch", sit = pose === "sit", prof = run || cr, out = {};
  const bob = run ? (Math.sin(o.walk * Math.PI * 4) > 0 ? 0 : 1) : (o.bob === false ? 0 : Math.floor(t * 1.2) % 2);
  const seatY = gy - 30, hipY = (cr ? gy - 21 : sit ? seatY - 4 : gy - lift - LY.hip + (run ? 3 : 0) + drop + (pose === "ride" ? 10 : 0)) + 0, lean = cr ? 4 : run ? 5 : sit ? -3 : pose === "ride" ? 8 : 0;
  const neckY = hipY - (LY.neck - LY.hip) + (cr ? 12 : 0) + bob, nx = x + lean;
  // ---- legs
  let Lg;
  if (sit) {
    const hx = x - 3; Lg = [{ r: [hx - 2, hipY - 2], m: [x + 15, hipY - 4], e: [x + 12, gy - 6] }, { r: [hx, hipY], m: [x + 24, hipY], e: [x + 24, gy - 6] }];
    if (o.seat !== false) chSeatBlock(x - 30, x + 12, seatY, gy);
  } else if (cr) {                                                           // a clear squat: knees forward and up, shins back to flat feet, hips low
    Lg = [{ r: [x - 3, hipY - 1], m: [x + 20, hipY - 7], e: [x + 13, gy - 6] }, { r: [x, hipY + 1], m: [x + 26, hipY - 5], e: [x + 19, gy - 6] }];
  } else Lg = _legs(x, hipY, gy - lift, o.walk || 0, 26, 26, false, { pose, stance: pose === "ride" ? 9 : 0, kneeOut: pose === "ride" });
  for (const A of Lg) limb(A, 8, C.dusk, C.night, C.steel);
  Lg.forEach((A, i) => boot(A.e[0], A.e[1], prof || sit ? 1 : (i ? 1 : -1), false, C.night, C.steel));
  // ---- arm targets
  const shF = [nx - 2, neckY + 8], shN = [nx + (prof ? 2 : 0), neckY + 8];
  const shL = run ? shF : cr ? [nx - 5, neckY + 8] : [nx - LY.sh, neckY + 8], shR = run ? shN : cr ? [nx + 5, neckY + 8] : [nx + LY.sh, neckY + 8];
  let tL = [x - 13, hipY + 3], tR = [x + 13, hipY + 3], hL = [-1, 0.1], hR = [1, 0.1], hand = "fist", look = prof ? [1, 0] : o.look, mood = o.mood, gog = o.goggles;
  const jit = fr(t) % 2, raised = pose === "fist" || pose === "wailup";
  if (pose === "talk") { tR = [nx + 29, neckY + 9 + Math.round(Math.sin(t * 5) * 1.2)]; hR = [0.45, 1]; hand = "open"; }      // upper arm down and out, a visible elbow, forearm up, palm to the viewer
  if (pose === "point") { tR = [nx + LY.sh + 28, neckY + 8 - 10]; hR = [0.2, 1]; hand = "pointer"; }
  if (pose === "talk" && typeof o.talk === "string") { const V = chTalkVar(o.talk, nx + LY.sh, neckY, Math.sin(t * 5)); tR = V.tR; hR = V.hR; if (V.tL) { tL = V.tL; hL = V.hL; } }
  if (run) { const f = o.walk * Math.PI * 2; tL = [nx + 4 + Math.sin(f) * 14, neckY + 28 - Math.max(0, Math.cos(f)) * 8]; tR = [nx + 4 - Math.sin(f) * 14, neckY + 28 - Math.max(0, -Math.cos(f)) * 8]; hL = [0, 1]; hR = [0, 1]; }
  if (cr) { tL = [x + 21, hipY - 15]; tR = [x + 26 + Math.round((o.dig || 0) * 3), hipY - 13 + Math.round((o.dig || 0) * 6)]; hL = [0.5, 0.6]; hR = [0.6, 0.6]; }
  if (pose === "watch") { const b = o.buzz ? jit : 0; tR = [nx + 3 + b, neckY + 22]; hR = [1, 0.9]; look = o.look || [0, 1]; }                // wrist up in front of the chest, the watch on it
  if (pose === "goggles") { tR = [nx + 21, neckY - 5 + jit]; hR = [0.6, 1]; gog = "down"; }
  if (pose === "shout") { tL = [nx - 30, neckY - 14]; tR = [nx + 30, neckY - 14]; hL = [-1, 0.6]; hR = [1, 0.6]; mood = o.mood || "shout"; }
  if (pose === "wailup") { tL = [nx - 19, neckY - 12]; tR = [nx + 19, neckY - 12]; hL = [-0.7, 1]; hR = [0.7, 1]; mood = "wail"; }
  if (pose === "fist") { tR = [nx + 24, neckY - 2]; hR = [0.6, 1]; tL = [x - 8, hipY - 1]; hL = [-1, 0.1]; }                              // right fist up, left hand on the hip
  if (o.pose === "wail" && pose === "sit") mood = "worry";
  if (pose === "sit") { tL = [x - 19, seatY - 3]; tR = [x + 21, hipY - 6]; hL = [-0.3, 1]; hR = [0.3, 1]; }
  if (pose === "rub") { tL = [nx - 3, neckY + 30 + jit]; tR = [nx + 3, neckY + 30 - jit]; hL = [-0.4, 1]; hR = [0.4, 1]; }
  if (pose === "ride") { tL = [nx - 36, neckY + 30 + jit]; tR = [nx + 46, neckY + 16 - jit]; hL = [-0.6, 1]; hR = [0.1, 1]; look = o.look || [1, 0]; }   // leaning into the flight: one arm back and down, the other forward, knees bent
  const L = _ik(shL, tL, LY.UA, LY.FA, hL), R = _ik(shR, tR, LY.UA, LY.FA, hR);
  if (run) { limb(L, LY.w, C.coat_d, C.night, C.coat); cuff(L, LY.w, C.dusk); fist(L.e, 3); }
  // ---- torso: a short windbreaker, flat blocks (light front, shade on the right and at the hem)
  const T = neckY + 3, B = hipY + 8, hw = cr ? 11 : prof ? 9 : 12, CM = mix(C.coat, C.coat_d, 0.4);
  if (false) {
  } else {
    shape([[nx - hw, T], [nx + hw, T], [x + hw + 1, B], [x - hw - 1, B]], C.coat, { dark: C.coat_d, hi: C.frost });
    rect(nx - hw + 1, T + 3, hw * 2 - 1, 2, CM);                          // yoke band
    rect(x - hw, B - 11, hw * 2 + 1, 8, CM); rect(x - hw, B - 11, hw * 2 + 1, 1, C.coat_d);   // lower panel
    rect(x + hw - 3, T + 6, 3, B - T - 18, CM);                           // shade side block
    rect(x - hw, B - 3, hw * 2 + 1, 2, C.coat_d);
    rect(Math.round(x + lean * 0.5) + (prof ? 3 : 0), T + 7, 1, B - T - 10, C.coat_d);
    if (!prof) { rect(nx + 5, T + 12, 6, 1, C.coat_d); rect(nx + 5, T + 12, 1, 5, C.coat_d); rect(nx + 5, T + 16, 6, 1, C.coat_d); }
  }
  shape([[nx - 6, neckY - 1], [nx + 6, neckY - 1], [nx + 8, T + 5], [nx - 8, T + 5]], C.coat, { dark: C.coat_d, hi: C.frost });
  rect(nx - 2, neckY + 1, 5, 5, C.dusk);
  // hustle keeps the goggles on the crown like every pose (neckGoggles retired)
  const top = neckY - Math.round(25 * HK) + 3;
  rect(nx - 3, neckY - 4, 7, 6, C.ink); rect(nx - 2, neckY - 4, 5, 5, SKIN_D);
  const lk = o.lensRed ? clampi((t - o.lensRed.t) / 0.4, 0, 1) : 0;
  head("liyao", nx, top, { ...o, k: HK, look, mood, goggles: gog, lick: lick || o.lick, sweat: sweat || o.sweat, lensK: lk, lensShips: o.lensShips, eyesOpen: pose === "goggles", fang: false, noBlink: pose === "watch" ? false : undefined });
  out.head = [nx, top + 14];
  if (!run) limb(L, LY.w, C.coat, C.coat_d, C.frost), cuff(L, LY.w, C.coat_d), fist(pose === "wailup" ? [L.e[0], L.e[1] - 1] : L.e, pose === "wailup" ? 4 : 3);
  limb(R, LY.w, C.coat, C.coat_d, C.frost); cuff(R, LY.w, C.coat_d);
  if (hand === "open") { openHand([R.e[0], R.e[1] - 4], 4); out.hand = R.e; } else if (hand === "pointer") out.finger = pointer(R.e, R.m, 3); else fist(raised ? [R.e[0], R.e[1] - 1] : R.e, raised ? 4 : 3);
  if (pose === "watch") out.watch = watchOn(R.e, R.m, { glow: o.watchGlow || o.buzz, glint: o.buzz && jit });
  if (pose === "goggles") handGrab(R.e[0] - 2, R.e[1] - 3, 0.55);                                             // a small hand: index finger and thumb touch the strap at the glyph tab
  out.L = L; out.R = R; out.hand = out.hand || R.e;
  return out;
}
function drawLeung(x, gy, o) {                              // the SAME construction as Li Yao (bones, limb(), boot(), fist(), head recipe), only rounder and thicker
  const t = o.t || 0, pose = o.pose || "stand", laugh = pose === "laugh", out = {};
  const bob = laugh ? (fr(t) % 2) : (o.bob === false ? 0 : Math.floor(t * 1.2) % 2);
  let rise = 0, climbP = 1;
  if (o.climbT != null) { climbP = clampi((t - (o.climbT || 0)) / 0.6, 0, 1); rise = 112 * (1 - chStep(0, 1, climbP)); }
  const spit = pose === "spit", fwd = spit ? 5 : 0;
  const hipY = gy - LG.hip + rise, neckY = hipY - (LG.neck - LG.hip) + bob + (spit ? 4 : 0);
  const Lg = _legs(x, hipY, gy + rise, 0, 26, 26, true, { pose: "stand" });
  for (const A of Lg) limb(A, 12, C.night, C.deep, C.dusk);
  Lg.forEach((A, i) => boot(A.e[0], A.e[1], i ? 1 : -1, false, C.night, C.steel));
  const T = neckY + 3, B = hipY + 13, CM = mix(C.steel, C.dusk, 0.4), lean = spit ? 3 : 0;
  shape([[x - 14 + lean, T], [x + 14 + lean, T], [x + 22, T + 10], [x + 27, T + 24], [x + 27, T + 36], [x + 21, B], [x - 21, B], [x - 27, T + 36], [x - 27, T + 24], [x - 22, T + 10]], C.steel, { dark: C.dusk, hi: C.steel_l });
  rect(x - 13 + lean, T + 3, 27, 2, CM);                                      // yoke band
  rect(x - 21, B - 11, 43, 8, CM); rect(x - 21, B - 11, 43, 1, C.dusk); // lower panel
  rect(x + 21, T + 14, 5, B - T - 30, CM);                              // shade side block
  rect(x - 21, B - 3, 43, 2, C.dusk);                                   // hem band
  rect(x, T + 7, 1, B - T - 10, C.dusk);                                // zip
  rect(x - 12, T + 14, 7, 1, C.dusk); rect(x - 12, T + 14, 1, 6, C.dusk); rect(x - 12, T + 19, 7, 1, C.dusk);   // pocket
  rect(x + 7, T + 12, 7, 6, C.coat_d); rect(x + 7, T + 12, 7, 1, C.ink); rect(x + 7, T + 17, 7, 1, C.ink); rect(x + 7, T + 12, 1, 6, C.ink); rect(x + 13, T + 12, 1, 6, C.ink);   // patch
  for (const [gx, gyy] of [[-9, 24], [11, 28], [-5, 36], [6, 40], [-16, 32]]) rect(x + gx, T + gyy, 2, 1, C.night);   // grime
  shape([[x - 6 + lean, neckY - 1], [x + 6 + lean, neckY - 1], [x + 8, T + 5], [x - 8, T + 5]], C.steel, { dark: C.dusk, hi: C.steel_l });
  rect(x - 2 + lean, neckY + 1, 5, 5, C.coat_d);
  const top = neckY - Math.round(25 * HK) + 3;
  rect(x - 3 + lean, neckY - 4, 7, 6, C.ink); rect(x - 2 + lean, neckY - 4, 5, 5, SKIN_D);
  const mood = o.mood || (laugh ? "laugh" : pose === "spit" ? "shout" : "grin");
  head("leung", x + fwd, top, { ...o, k: HK, mood });
  out.head = [x + fwd, top + 14];
  const shL = [x - LG.sh, neckY + 8], shR = [x + LG.sh, neckY + 8];
  let tL = [x - 30, hipY + 2], tR = [x + 30, hipY + 2], hL = [-1, 0.1], hR = [1, 0.1], hand = "fist";
  if (pose === "talk") { tR = [x + LG.sh + 15, neckY + 9 + Math.round(Math.sin(t * 5) * 1.2)]; hR = [0.5, 1]; hand = "open"; }
  if (pose === "point") { tR = [x + LG.sh + 28, neckY + 8 - 10]; hR = [0.2, 1]; hand = "pointer"; }
  if (pose === "talk" && typeof o.talk === "string") { const V = chTalkVar(o.talk, x + LG.sh + 12, neckY, Math.sin(t * 5)); tR = V.tR; hR = V.hR; if (V.tL) { tL = [V.tL[0] - 6, V.tL[1]]; hL = V.hL; } }
  let handL = "fist";
  if (pose === "shrug") { tR = [x + LG.sh + 30, neckY + 20]; hR = [0.3, 1]; tL = [x - LG.sh - 30, neckY + 20]; hL = [-0.3, 1]; hand = "open"; handL = "open"; }
  if (pose === "fist") { tR = [x + LG.sh + 24, neckY + 2]; hR = [0.6, 1]; tL = [x - 24, hipY + 4]; hL = [-1, 0.2]; }
  if (pose === "shake") { const sh2 = Math.round(Math.sin(t * 14) * 2); tR = [x + LG.sh + 22 + sh2, neckY - 6 + (sh2 >> 1)]; hR = [0.6, 1]; tL = [x - 24, hipY + 4]; hL = [-1, 0.2]; }   // a fist shaken in anger
  if (pose === "cross") { tR = [x - 10, T + 36]; hR = [0.2, 1]; tL = [x + 12, T + 28]; hL = [0, 1]; }                                   // forearms folded across the belly, both fists show
  if (pose === "belt") { tR = [x + 22, hipY + 8]; hR = [1, 0.3]; tL = [x - 22, hipY + 8]; hL = [-1, 0.3]; handL = "belt"; hand = "belt"; }
  if (laugh) { tL = [x - 15, T + 42 + (fr(t) % 2)]; tR = [x + 15, T + 42 + (fr(t) % 2)]; hL = [-1, 0.3]; hR = [1, 0.3]; }
  if (pose === "grasp") { tR = [x + 17, T + 18]; hR = [0.3, 1]; tL = [x - 27, T + 40]; hL = [-1, 0.6]; out.cpu = [x + 17, T + 14]; }                  // the right fist closed at the chest (the CPU sits on it)
  if (pose === "thumbs") { tR = [x + LG.sh + 17, T + 6]; hR = [1, 0.5]; tL = [x - 22, T + 38]; hL = [-1, 0.6]; }
  if (spit) { tL = [x - 24, T + 30]; hL = [-1, 0.5]; tR = [x + 26, hipY + 2]; }
  if (o.climbT != null && climbP < 1) {                                       // both hands on the edge of the plate, then they let go
    const w = 1 - chStep(0.55, 1, climbP); const eh = [[x - 18, gy - 2], [x + 18, gy - 2]];
    tL = [tL[0] + (eh[0][0] - tL[0]) * w, tL[1] + (eh[0][1] - tL[1]) * w]; tR = [tR[0] + (eh[1][0] - tR[0]) * w, tR[1] + (eh[1][1] - tR[1]) * w];
    hL = [-0.6, 1]; hR = [0.6, 1];
  }
  const L = _ik(shL, tL, LG.UA, LG.FA, hL), R = _ik(shR, tR, LG.UA, LG.FA, hR);
  for (const A of [L, R]) { limb(A, LG.w, C.steel, C.dusk, C.steel_l); cuff(A, LG.w, C.dusk); }
  if (handL === "open") openHand([L.e[0], L.e[1] - 4], 4); else fist(L.e, 3);
  if (hand === "belt") { for (const A of [L, R]) { fist(A.e, 3); rect(A.e[0] - (A === L ? 2 : -1) - 0, A.e[1] - 2, 3, 2, C.ink); rect(A.e[0] - (A === L ? 1 : 0), A.e[1] - 2, 2, 1, SKIN); } }
  else if (hand === "open") { openHand([R.e[0], R.e[1] - 4], 4); out.hand = R.e; } else if (hand === "pointer") out.finger = pointer(R.e, R.m, 3); else fist(R.e, 3);
  if (pose === "thumbs") { rect(R.e[0] - 1, R.e[1] - 9, 5, 9, C.ink); rect(R.e[0], R.e[1] - 8, 3, 8, SKIN); pset(R.e[0] + 2, R.e[1] - 6, SKIN_D); fist(R.e, 3); }   // thumb up
  if (spit && o.spitT != null && t >= o.spitT) {                           // a small drop leaves the mouth and falls forward
    const u = t - o.spitT; if (u < 0.7) { const sx = x + fwd + 10 + u * 46, sy = top + 32 + u * 12 + u * u * 70; rect(sx, sy, 2, 2, C.ink); pset(sx, sy, C.ice); }
  }
  out.L = L; out.R = R; out.hand = out.hand || R.e; out.climbing = climbP < 1;
  return out;
}

// draw on its own layer (mirror for dir -1), add the rim light of the world: the pale sky from the upper right, a violet bounce from the left
function figure(who, x, gy, o = {}) {
  const dir = o.dir || 1; let res;
  const climbing = who === "leung" && o.climbT != null && (o.t || 0) < o.climbT + 0.6;
  if (o.shadow !== false && !climbing) { g.save(); g.translate(x, gy); const jmp = who === "liyao" && o.pose === "wail" && o.wailT != null && (o.t || 0) >= o.wailT; g.scale((who === "leung" ? 3.6 : 2.8) * (jmp ? 0.75 : 1), 0.4); glowDisc(0, 0, 9, C.ink, jmp ? 0.55 : 0.8); g.restore(); }
  if (o.shadow !== false && !climbing) { g.save(); g.globalAlpha = (o.pose === "wail" && o.wailT != null && (o.t || 0) >= o.wailT) ? 0.3 : 0.42; ell(x + 1, gy, who === "leung" ? 25 : 16, 3, C.ink); g.restore(); }
  const cv = layer("fig", () => {
    g.save(); if (climbing) { g.beginPath(); g.rect(0, 0, PW, gy); g.clip(); }                  // he comes up from BELOW the edge of the plate: nothing under it is seen
    if (dir < 0) { g.translate(2 * x, 0); g.scale(-1, 1); } res = who === "leung" ? drawLeung(x, gy, o) : drawLiYao(x, gy, o); g.restore();
  });
  rim(cv, o);
  g.drawImage(cv, 0, 0);
  if (dir < 0) for (const key of ["head", "hand", "finger", "cpu", "watch"]) if (res[key]) res[key] = [2 * x - res[key][0], res[key][1]];
  return res;
}
function rim(cv, o) {
  const lg = cv.getContext("2d", { willReadFrequently: true }), id = lg.getImageData(0, 0, PW, PH), d = id.data;
  const A = (xx, yy) => (xx < 0 || xx >= PW || yy < 0 || yy >= PH) ? 0 : d[(yy * PW + xx) * 4 + 3];
  const L = hex2(o.rimL || C.violet), Rr = hex2(o.rimR || C.ice), ink = hex2(C.ink), src = new Uint8ClampedArray(d);
  const isInk = (k) => src[k] === ink[0] && src[k + 1] === ink[1] && src[k + 2] === ink[2];
  for (let yy = 0; yy < PH; yy++) for (let xx = 1; xx < PW - 1; xx++) {
    const k = (yy * PW + xx) * 4; if (!src[k + 3] || isInk(k)) continue;
    const l = !A(xx - 2, yy) || (A(xx - 1, yy) && isInk(k - 4) && !A(xx - 3, yy));
    const r = !A(xx + 2, yy) || (A(xx + 1, yy) && isInk(k + 4) && !A(xx + 3, yy));
    const col = r ? Rr : l ? L : null; if (!col) continue;
    const kk = r ? (o.rimKR === undefined ? 0.5 : o.rimKR) : (o.rimKL === undefined ? 0.3 : o.rimKL);
    for (let c = 0; c < 3; c++) d[k + c] = src[k + c] + (col[c] - src[k + c]) * kk;
  }
  lg.putImageData(id, 0, 0);
}

// ---------------------------------------------------------------- BUST (dialogue close-up, the same 5-px pixel)
function bust(who, x, top, o = {}) {
  const k = o.k || 2.2, dir = o.dir || 1, t = o.t || 0;
  const cv = layer("bust", () => {
    g.save(); if (dir < 0) { g.translate(2 * x, 0); g.scale(-1, 1); }
    const leung = who === "leung", hy = top + Math.round(30 * k), hw = Math.round((leung ? 14 : 11) * k);   // hw: half the head width
    // shoulders and chest of the windbreaker / jacket: big flat blocks, cut by the frame at the bottom
    const col = leung ? C.steel : C.coat, dk = leung ? C.dusk : C.coat_d, hi = leung ? C.steel_l : C.frost, sw = hw + (leung ? 22 : 16);
    const nx = x + (o.lean || 0);
    // sleeves (behind the chest): fall from the shoulders, shaded on the outer side
    shape([[nx - sw + 6, hy + 6], [nx - sw - 14, hy + 30], [nx - sw - 26, PH + 4], [nx - sw + 2, PH + 4], [nx - sw + 8, hy + 40]], dk, { dark: C.ink, hi: col });
    shape([[nx + sw - 6, hy + 6], [nx + sw + 14, hy + 30], [nx + sw + 26, PH + 4], [nx + sw - 2, PH + 4], [nx + sw - 8, hy + 40]], dk, { dark: C.ink, hi: col });
    shape([[nx - 9 * k * 0.5, hy - 6], [nx + 9 * k * 0.5, hy - 6], [nx + sw, hy + 12], [nx + sw + 2, PH + 4], [nx - sw - 2, PH + 4], [nx - sw, hy + 12]], col, { dark: dk, hi });
    const cm = mix(col, dk, 0.4);
    rect(nx + sw - 20, hy + 16, 18, PH, cm); rect(nx - sw + 4, hy + 24, 2 * sw - 8, 4, cm); rect(nx - sw + 4, hy + 24, 2 * sw - 8, 1, dk);   // shade side, yoke band
    rect(nx, hy + 14, 1, PH - hy, dk);                                                     // zip
    if (!leung) { rect(nx + 8, hy + 40, 16, 1, dk); rect(nx + 8, hy + 40, 1, 14, dk); }
    else { for (const [gx, gyy] of [[-26, 30], [-12, 50], [16, 40], [24, 64], [-6, 74]]) rect(nx + gx, hy + gyy, 3, 1, C.night); rect(nx + 16, hy + 34, 14, 10, C.coat_d); rect(nx + 16, hy + 34, 14, 1, C.ink); }
    shape([[nx - 20, hy - 8], [nx + 20, hy - 8], [nx + 26, hy + 16], [nx - 26, hy + 16]], col, { dark: dk, hi });    // collar
    rect(nx - 8, hy - 6, 17, 5, C.ink); rect(nx - 7, hy - 6, 15, 5, SKIN_D);             // neck
    head(who, x, top, { ...o, k });
    // a hand raised beside the chin (talking gesture): forearm from below, big open palm
    if (o.hand) {
      const hx = x + hw + 22, hyy = hy - 6, s = 8;
      line(hx + 8, PH + 6, hx + 1, hyy + 14, C.ink, 17); line(hx + 8, PH + 6, hx + 1, hyy + 14, dk, 15); line(hx + 7, PH + 6, hx, hyy + 14, col, 11);
      rect(hx - 8, hyy + 12, 17, 4, C.ink); rect(hx - 7, hyy + 13, 15, 2, dk);
      if (o.hand === "open") openHand([hx, hyy], s); else fist([hx, hyy + 2], s);
    }
    g.restore();
  });
  rim(cv, o);
  g.drawImage(cv, 0, 0);
}

// ---------------------------------------------------------------- MINI Li Yao for wide shots (about 46 px)
function miniLegacy(x, gy, o = {}) {
  const t = o.t || 0, dir = o.dir || 1, cr = o.pose === "crouch", b = Math.floor(t * 1.2) % 2;
  const cv = layer("mini", () => {
    g.save(); if (dir < 0) { g.translate(2 * x, 0); g.scale(-1, 1); }
    const hy = cr ? gy - 11 : gy - 15 + b, ln = cr ? 5 : 0;      // hy: hem of the coat
    if (cr) { box(x - 3, gy - 12, 5, 11, C.dusk); box(x + 2, gy - 8, 8, 6, C.dusk); rect(x - 4, gy - 3, 6, 3, C.ink); rect(x + 7, gy - 3, 6, 3, C.ink); rect(x - 3, gy - 2, 3, 1, C.steel); rect(x + 8, gy - 2, 4, 1, C.steel); }
    else { box(x - 4, gy - 15, 4, 15, C.dusk); box(x, gy - 15, 4, 15, C.dusk); rect(x - 6, gy - 3, 6, 3, C.ink); rect(x, gy - 3, 7, 3, C.ink); rect(x - 5, gy - 2, 4, 1, C.steel); rect(x + 1, gy - 2, 5, 1, C.steel); }
    // coat: body, shade, zip, hem; sleeves
    box(x - 6 + ln, hy - 15, 13, 17, C.coat); rect(x + 4 + ln, hy - 14, 2, 15, C.coat_d); rect(x - 5 + ln, hy - 14, 1, 14, C.frost); rect(x - 6 + ln, hy, 13, 2, C.coat_d); rect(x + ln, hy - 12, 1, 12, C.coat_d);
    if (cr) { line(x + 5 + ln, hy - 11, x + 14, gy - 5, C.ink, 4); line(x + 5 + ln, hy - 11, x + 14, gy - 5, C.coat_d, 2); rect(x + 13, gy - 6, 3, 3, C.ink); pset(x + 14, gy - 5, SKIN); }
    else { box(x - 9, hy - 14, 4, 14, C.coat); box(x + 6, hy - 14, 4, 14, C.coat_d); rect(x - 8, hy, 2, 2, SKIN); rect(x + 7, hy, 2, 2, SKIN); }
    // head: 13 px wide, hair in two tones, face block with white-eyed eyes, ears, goggles on the crown
    const hx = x + ln, ht = hy - 29, H2 = mix(HAIR, C.steel, 0.55);
    for (const [sx, h2, dx] of [[-4, 4, -3], [0, 5, -1], [4, 4, 3]]) { shape([[hx + sx - 3, ht + 3], [hx + sx + dx, ht - h2], [hx + sx + 3, ht + 3]], HAIR); pset(hx + sx - 1, ht, H2); }
    shape([[hx - 7, ht + 12], [hx - 7, ht + 4], [hx - 4, ht], [hx + 4, ht], [hx + 7, ht + 4], [hx + 7, ht + 12]], HAIR);
    rect(hx - 5, ht + 1, 4, 2, H2); rect(hx + 1, ht + 1, 3, 1, H2);
    rect(hx - 6, ht + 5, 13, 11, C.ink); rect(hx - 5, ht + 6, 11, 9, SKIN); rect(hx - 5, ht + 14, 11, 1, SKIN_D);
    rect(hx - 7, ht + 8, 1, 3, SKIN); rect(hx + 7, ht + 8, 1, 3, SKIN);
    shape([[hx - 7, ht + 4], [hx + 7, ht + 4], [hx + 6, ht + 8], [hx + 3, ht + 7], [hx, ht + 9], [hx - 3, ht + 7], [hx - 6, ht + 8]], HAIR);
    rect(hx - 6, ht + 4, 4, 1, H2); rect(hx + 1, ht + 4, 4, 1, H2);
    rect(hx - 4, ht + 1, 3, 3, C.steel_l); rect(hx + 1, ht + 1, 3, 3, C.steel_l); rect(hx - 3, ht + 2, 1, 1, C.red); rect(hx + 2, ht + 2, 1, 1, C.red);
    rect(hx - 4, ht + 10, 3, 3, C.white); rect(hx + 1, ht + 10, 3, 3, C.white); rect(hx - 3, ht + 10, 2, 3, C.ink); rect(hx + 2, ht + 10, 2, 3, C.ink); pset(hx - 3, ht + 10, C.white); pset(hx + 2, ht + 10, C.white);
    rect(hx - 4, ht + 9, 3, 1, C.ink); rect(hx + 1, ht + 9, 3, 1, C.ink);
    g.restore();
  });
  rim(cv, o);
  g.drawImage(cv, 0, 0);
}

// ---------------------------------------------------------------- MINI for wide shots (about 46 px): Li Yao, Leung, the gang
// mini(x, gy, o): o.who "liyao" (default) | "leung" | "gang";  o.dir 1|-1;  o.pose:
//   liyao: stand · crouch · run · leap · kick · ride · sit · hustle      leung: stand · spit · run · hit      gang: stand · leap · run · cheer · freeze (stand + freezeT)
//   o.move {x1, t0, t1}: walks/runs from x to x1 (facing the motion; before t0 it stands, after t1 it stands);  o.goggles "down" (lenses over the eyes)
//   leap: o.path [[x,y],..] sampled at k/arcs of its length = the LANDING points (k = 0..arcs), o.arcs, o.t0, o.t1: each arc = a squash (22% of its time) then a jump of height o.h (16)
//   kick: o.kickT (airborne, leg thrust at Leung), o.flyTo [x,y], o.flyT: then he flies there backwards (still facing dir);  ride: o.grabT, o.riseFrom, o.riseTo, o.riseT [a,b], o.lean -1..1
//   hustle: o.rubT, o.runT (goggles at the neck, rubs hands + licks lips, then runs along move.x1 from runT)
//   leung: o.hitT (knocked back 3 px, a star), o.spitT (a drop);  gang: o.n figures over o.spread [x0,x1] (hash positions), o.leapT (staggered jumps), o.freezeT, tools (spade / rod)
const MQ = {
  liyao: { coat: () => C.coat, dk: () => C.coat_d, hi: () => C.frost, pants: () => C.dusk },
  gang: { coat: (i) => mix(C.coat, C.dusk, 0.3 + 0.12 * (i % 3)), dk: () => mix(C.coat_d, C.night, 0.35), hi: () => C.coat, pants: () => C.night },
  leung: { coat: () => C.steel, dk: () => C.dusk, hi: () => C.steel_l, pants: () => C.night },
};
const chEase = (u) => { u = clampi(u, 0, 1); return u * u * (3 - 2 * u); };
function chFin(v, d) { return Number.isFinite(v) ? v : d; }
function mLimb(A, w, col) {
  for (const [a, b] of [[A.r, A.m], [A.m, A.e]]) line(a[0], a[1], b[0], b[1], C.ink, w + 2);
  for (const [a, b] of [[A.r, A.m], [A.m, A.e]]) line(a[0], a[1], b[0], b[1], col, w);
}
function mBoot(ax, ay, toe) { const x0 = toe > 0 ? ax - 3 : ax - 4; rect(x0, ay, 7, 3, C.ink); rect(x0 + 1, ay + 1, 5, 1, C.steel); }
function mHeadLY(hx, ht, o) {                                  // Li Yao / gang head (13 px wide); o.s = face shift (0 front, 1-2 three-quarter), o.prof = a true profile
  const H2 = mix(HAIR, C.steel, 0.55), s = o.s || 0, gang = o.who === "gang", gog = gang ? "none" : (o.goggles || "up");
  if (o.prof) {                                                // PROFILE (facing right): ONE eye, the nose at the front edge, the ear behind the cheek
    for (const [sx, h2, dx] of [[-4, 4, -4], [-1, 5, -2], [2, 4, 1]]) { shape([[hx + sx - 3, ht + 3], [hx + sx + dx, ht - h2], [hx + sx + 3, ht + 3]], HAIR); pset(hx + sx - 1, ht, H2); }
    shape([[hx - 8, ht + 13], [hx - 8, ht + 4], [hx - 5, ht], [hx + 3, ht], [hx + 6, ht + 4], [hx + 6, ht + 13]], HAIR);
    rect(hx - 2, ht + 5, 9, 11, C.ink); rect(hx - 1, ht + 6, 7, 9, SKIN); rect(hx - 1, ht + 14, 7, 1, SKIN_D); rect(hx + 7, ht + 9, 1, 3, C.ink); pset(hx + 6, ht + 10, SKIN);
    shape([[hx - 3, ht + 4], [hx + 6, ht + 4], [hx + 5, ht + 8], [hx + 2, ht + 7], [hx - 3, ht + 9]], HAIR); rect(hx - 1, ht + 4, 5, 1, H2);
    rect(hx - 4, ht + 9, 3, 4, C.ink); rect(hx - 3, ht + 10, 1, 2, SKIN);
    if (gog === "up") { rect(hx - 2, ht + 1, 4, 3, C.steel_l); rect(hx - 1, ht + 2, 2, 1, C.red); }
    rect(hx + 1, ht + 10, 3, 3, C.white); rect(hx + 2, ht + 10, 2, 3, C.ink); pset(hx + 3, ht + 10, C.white); rect(hx + 1, ht + 9, 4, 1, C.ink);
    rect(hx + 3, ht + 13, 3, 1, MOUTH); if (o.open) rect(hx + 3, ht + 13, 3, 2, C.ink);
    return;
  }
  const ex0 = hx - 4 + s, ex1 = hx + 1 + s;
  for (const [sx, h2, dx] of [[-4, 4, -3], [0, 5, -1], [4, 4, 3]]) { shape([[hx + sx - 3, ht + 3], [hx + sx + dx, ht - h2], [hx + sx + 3, ht + 3]], HAIR); pset(hx + sx - 1, ht, H2); }
  shape([[hx - 7, ht + 12], [hx - 7, ht + 4], [hx - 4, ht], [hx + 4, ht], [hx + 7, ht + 4], [hx + 7, ht + 12]], HAIR);
  rect(hx - 5, ht + 1, 4, 2, H2); rect(hx + 1, ht + 1, 3, 1, H2);
  rect(hx - 6, ht + 5, 13, 11, C.ink); rect(hx - 5, ht + 6, 11, 9, SKIN); rect(hx - 5, ht + 14, 11, 1, SKIN_D);
  if (s <= 0) rect(hx - 7, ht + 8, 1, 3, SKIN);
  rect(hx + 7, ht + 8, 1, 3, SKIN);
  shape([[hx - 7, ht + 4], [hx + 7, ht + 4], [hx + 6, ht + 8], [hx + 3, ht + 7], [hx, ht + 9], [hx - 3, ht + 7], [hx - 6, ht + 8]], HAIR);
  rect(hx - 6, ht + 4, 4, 1, H2); rect(hx + 1, ht + 4, 4, 1, H2);
  if (gog === "up") { rect(hx - 4, ht + 1, 3, 3, C.steel_l); rect(hx + 1, ht + 1, 3, 3, C.steel_l); rect(hx - 3, ht + 2, 1, 1, C.red); rect(hx + 2, ht + 2, 1, 1, C.red); }
  for (const ex of [ex0, ex1]) { rect(ex, ht + 10, 3, 3, C.white); rect(ex + 1, ht + 10, 2, 3, C.ink); pset(ex + 1, ht + 10, C.white); rect(ex, ht + 9, 3, 1, C.ink); }
  const mm = o.mood, hardM = mm === "shout" || mm === "anger" || mm === "effort";
  if (hardM) { pset(ex0, ht + 8, C.ink); pset(ex0 + 1, ht + 8, C.ink); pset(ex1 + 1, ht + 8, C.ink); pset(ex1 + 2, ht + 8, C.ink); }
  if (mm === "surprise") { for (const ex of [ex0, ex1]) { rect(ex, ht + 7, 3, 1, C.ink); rect(ex, ht + 9, 3, 4, C.white); rect(ex + 1, ht + 10, 1, 2, C.ink); } }
  if (mm === "joy") { rect(ex0, ht + 8, 3, 1, C.ink); rect(ex1, ht + 8, 3, 1, C.ink); }
  if (mm === "sad") { pset(ex0, ht + 9, C.ink); pset(ex0 + 1, ht + 8, C.ink); pset(ex1 + 2, ht + 9, C.ink); pset(ex1 + 1, ht + 8, C.ink); }
  if (mm === "surprise") rect(hx - 1 + s, ht + 13, 2, 3, C.ink);
  else if (mm === "joy") { rect(hx - 2 + s, ht + 13, 5, 2, C.ink); rect(hx - 1 + s, ht + 13, 3, 1, C.white); }
  else if (mm === "sad") { rect(hx - 1 + s, ht + 14, 3, 1, C.ink); pset(hx - 2 + s, ht + 15, C.ink); pset(hx + 2 + s, ht + 15, C.ink); }
  else if (mm === "anger") { rect(hx - 2 + s, ht + 14, 5, 1, C.ink); pset(hx - 3 + s, ht + 15, C.ink); pset(hx + 3 + s, ht + 15, C.ink); }
  else if (mm === "effort") { rect(hx - 2 + s, ht + 13, 5, 3, C.ink); rect(hx - 1 + s, ht + 14, 3, 1, C.white); }
  else
  if (s > 0) pset(hx + 4 + s, ht + 12, SKIN_D);
  if (o.open) rect(hx - 1 + s, ht + 13, 3, 2, C.ink);
  else if (o.mood === "grin") { rect(hx - 2 + s, ht + 13, 5, 1, C.ink); pset(hx - 3 + s, ht + 12, C.ink); pset(hx + 3 + s, ht + 12, C.ink); rect(hx - 1 + s, ht + 14, 3, 1, C.white); }
  if (o.lick) { rect(hx + 2 + s, ht + 14, 2, 2, C.ink); pset(hx + 2 + s, ht + 14, mix(C.red, C.skin, 0.25)); }
  if (gog === "down") { rect(hx - 6, ht + 10, 13, 1, C.ink); for (const ex of [ex0, ex1]) { rect(ex - 1, ht + 8, 5, 6, C.ink); rect(ex, ht + 9, 3, 4, C.steel_l); pset(ex + 1, ht + 11, C.red); pset(ex, ht + 9, C.white); } }
  if (gang) rect(hx - 6, ht + 4, 13, 1, mix(C.dusk, C.ink, 0.4));                                  // a plain rag band instead of the goggles
}
function mHeadLeung(hx, ht, o) {                              // Leung's head (17 px wide): hair, red headband, round face, red cheeks when angry
  const angry = o.mood === "shout", FACE = angry ? mix(SKIN, C.red, 0.14) : SKIN, s = o.s || 0, CH = mix(C.red, SKIN, 0.45);
  for (const [sx, h2, dx] of [[-5, 3, -3], [0, 4, 0], [5, 3, 3]]) shape([[hx + sx - 3, ht + 3], [hx + sx + dx, ht - h2], [hx + sx + 3, ht + 3]], HAIR);
  shape([[hx - 9, ht + 12], [hx - 9, ht + 4], [hx - 5, ht], [hx + 5, ht], [hx + 9, ht + 4], [hx + 9, ht + 12]], HAIR);
  rect(hx - 8, ht + 5, 17, 12, C.ink); rect(hx - 7, ht + 6, 15, 10, FACE); rect(hx - 7, ht + 15, 15, 1, angry ? mix(SKIN_D, C.red, 0.3) : SKIN_D);
  rect(hx - 9, ht + 9, 1, 3, FACE); rect(hx + 9, ht + 9, 1, 3, FACE);
  shape([[hx - 9, ht + 4], [hx + 9, ht + 4], [hx + 8, ht + 8], [hx + 4, ht + 7], [hx, ht + 9], [hx - 4, ht + 7], [hx - 8, ht + 8]], HAIR);
  rect(hx - 9, ht + 3, 19, 2, C.ink); rect(hx - 8, ht + 4, 17, 1, mix(C.red, C.ink, 0.35)); pset(hx - 3, ht + 4, C.red);
  const ex0 = hx - 5 + s, ex1 = hx + 2 + s;
  for (const ex of [ex0, ex1]) { rect(ex, ht + 10, 3, 3, C.white); rect(ex + 1, ht + 10, 2, 3, C.ink); pset(ex + 1, ht + 10, C.white); rect(ex, ht + 9, 3, 1, C.ink); }
  if (angry) { line(ex0 - 1, ht + 8, ex0 + 3, ht + 9, C.ink, 1); line(ex1 + 3, ht + 8, ex1 - 1, ht + 9, C.ink, 1); rect(ex0 - 1, ht + 7, 3, 1, C.ink); rect(ex1 + 1, ht + 7, 3, 1, C.ink); for (const px of [-6, -5, 5, 6]) pset(hx + px, ht + 13, CH); }
  pset(hx + s, ht + 12, SKIN_D);
  if (o.open || angry) { rect(hx - 2 + s, ht + 13, 5, 2, C.ink); rect(hx - 1 + s, ht + 13, 3, 1, C.white); } else rect(hx - 2 + s, ht + 14, 5, 1, MOUTH);
}
function mTorso(S, hx, hy, who, ci) {                         // the coat: front block or a narrower side block (run, kick); hem at hy
  const Q = MQ[who], coat = Q.coat(ci), dk = Q.dk(), hi = Q.hi(), lean = S.lean || 0;
  if (who === "leung") {
    shape([[hx - 8 + lean, hy - 15], [hx + 8 + lean, hy - 15], [hx + 12, hy - 9], [hx + 15, hy - 3], [hx + 13, hy + 2], [hx - 13, hy + 2], [hx - 15, hy - 3], [hx - 12, hy - 9]], coat, { dark: dk, hi });   // a round belly: wider than the hips
    rect(hx + 8, hy - 11, 4, 10, dk); rect(hx - 11, hy - 1, 23, 2, dk); rect(hx, hy - 12, 1, 12, dk);
    return;
  }
  if (S.side) {
    shape([[hx - 5 + lean, hy - 15], [hx + 5 + lean, hy - 15], [hx + 5, hy + 2], [hx - 5, hy + 2]], coat, { dark: dk, hi });
    rect(hx - 5, hy - 1, 11, 2, dk); rect(hx + 3, hy - 12, 2, 10, dk);
    return;
  }
  box(hx - 6 + lean, hy - 15, 13, 17, coat); rect(hx + 4 + lean, hy - 14, 2, 15, dk); rect(hx - 5 + lean, hy - 14, 1, 14, hi); rect(hx - 6, hy, 13, 2, dk); rect(hx + lean, hy - 12, 1, 12, dk);
}
function mTool(h, kind, ang) {                                // a spade or a rod held in the hand h: the pole leans forward (+x)
  const a = ang == null ? 0.35 : ang, ux = Math.sin(a), uy = -Math.cos(a), x0 = h[0] - ux * 6, y0 = h[1] - uy * 6, x1 = h[0] + ux * 15, y1 = h[1] + uy * 15;
  line(x0, y0, x1, y1, C.ink, 3); line(x0, y0, x1, y1, C.steel, 1);
  if (kind === "spade") { rect(x1 - 3, y1 - 5, 7, 6, C.ink); rect(x1 - 2, y1 - 4, 5, 4, C.steel_l); rect(x1 - 2, y1 - 1, 5, 1, C.steel); }
  else { rect(x1 - 2, y1 - 2, 5, 4, C.ink); rect(x1 - 1, y1 - 1, 3, 2, C.steel_l); pset(x1, y1 - 1, C.glow_d); }
}
function chPathAt(path, u) {                                  // a point at fraction u of the polyline's length
  let L = 0; const seg = []; for (let i = 0; i + 1 < path.length; i++) { const d = Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]); seg.push(d); L += d; }
  let d = clampi(u, 0, 1) * L; for (let i = 0; i < seg.length; i++) { if (d <= seg[i] || i === seg.length - 1) { const k = seg[i] ? clampi(d / seg[i], 0, 1) : 0; return [path[i][0] + (path[i + 1][0] - path[i][0]) * k, path[i][1] + (path[i + 1][1] - path[i][1]) * k]; } d -= seg[i]; }
  return path[path.length - 1];
}
// the body of one mini figure from a pose description S: x, gy (feet line), dir, pose, ph (run phase), dy (hip lowered), air (px above the ground), lean, hands ...
function miniDraw(S) {
  const who = S.who, ci = S.ci || 0, Q = MQ[who], x = chFin(S.x, 0), gy = chFin(S.gy, 246) - Math.round(chFin(S.air, 0)), pose = S.pose, t = S.t || 0, dir = S.dir || 1;
  const cv = layer("mini", () => {
    g.save(); if (dir < 0) { g.translate(2 * x, 0); g.scale(-1, 1); }
    const run = pose === "run", w = who === "leung" ? 4 : 3, ph = chFin(S.ph, 0);
    const dyy = (S.dy || 0) + (run ? 1 + (Math.sin(ph * Math.PI * 4) > 0 ? 0 : 1) : 0);
    const hy = gy - 15 + dyy, hx = x, lean = S.lean || 0, side = run || pose === "kick";
    S.side = side; S.lean = lean;
    // ---- legs
    let feet = [[hx - 2, gy - 3], [hx + 2, gy - 3]], kneeH = [1, 0.1], kneeF = [1, 0.1];
    if (who === "leung") feet = [[hx - 4, gy - 3], [hx + 4, gy - 3]];
    if (pose === "crouch") feet = [[hx - 4, gy - 3], [hx + 5, gy - 3]];
    if (run) feet = [0, 1].map((i) => { const f = ph * Math.PI * 2 + i * Math.PI; return [hx + Math.sin(f) * 6, gy - 3 - Math.max(0, Math.cos(f)) * 4]; });
    if (pose === "air") feet = [[hx + 7, gy - 7], [hx - 6, gy - 4]];
    if (pose === "kick") { feet = [[hx + 15, hy - 11], [hx - 2, hy + 8]]; kneeH = [0.3, 1]; kneeF = [0.2, 1]; }
    if (pose === "ride") { feet = [[hx - 8 + lean * 2, gy - 3], [hx + 8 + lean * 2, gy - 3]]; kneeH = [-1, 0]; kneeF = [1, 0]; }
    if (pose === "sit") feet = [[hx + 9, gy - 3], [hx + 9, gy - 3]];
    if (pose === "cheer") feet = [[hx - 3, gy - 3], [hx + 3, gy - 3]];
    const legs = feet.map((f, i) => _ik([hx + (i ? 2 : -2) * (who === "leung" ? 1.6 : 1), pose === "sit" ? hy - 1 : hy + 1], f, 6.1, 6.1, i ? kneeF : kneeH));
    if (pose === "sit") { legs[0].m = [hx + 7, hy - 1]; legs[1].m = [hx + 8, hy]; }
    for (const A of legs) mLimb(A, w, Q.pants());
    legs.forEach((A) => mBoot(A.e[0], A.e[1], side || pose === "sit" ? 1 : 0));
    // ---- arms
    const sh = [[hx - 6 + lean, hy - 13], [hx + 6 + lean, hy - 13]], hang = who === "leung" ? 10 : 8;
    let tg = [[hx - hang, hy + 1], [hx + hang, hy + 1]], hint = [[-1, 0.2], [1, 0.2]];
    if (run) tg = [0, 1].map((i) => { const f = ph * Math.PI * 2 + i * Math.PI; return [hx + 1 - Math.sin(f) * 5, hy - 3 - Math.max(0, -Math.cos(f)) * 3]; }), hint = [[0.3, 1], [0.3, 1]];
    if (pose === "kick") tg = [[hx - 12, hy - 9], [hx - 10, hy - 4]], hint = [[-0.5, 1], [-0.5, 1]];
    if (pose === "ride") tg = [[hx - 15 + lean, hy - 8], [hx + 15 + lean, hy - 5]], hint = [[-0.3, 1], [0.3, 1]];
    if (pose === "sit") tg = [[hx - 12, hy + 1], [hx + 8, hy - 3]], hint = [[-0.5, 1], [0.5, 1]];
    if (pose === "crouch") tg = [[hx + 7, hy + 2], [hx + 10, hy + 3]], hint = [[0.5, 1], [0.5, 1]];
    if (pose === "air") tg = [[hx + 10, hy - 14], [hx + 9, hy - 10]], hint = [[0.2, 1], [0.2, 1]];
    if (pose === "cheer") { const j = fr(t) % 2; tg = [[hx - 8, hy - 26 - j], [hx + 8, hy - 26 + j]]; hint = [[-1, 0], [1, 0]]; }
    if (pose === "rub") tg = [[hx - 2, hy - 8 + (fr(t) % 2)], [hx + 2, hy - 9 - (fr(t) % 2)]], hint = [[-1, 0.7], [1, 0.7]];
    if (S.hands) tg = S.hands;
    const arms = [0, 1].map((i) => _ik(sh[i], tg[i], 6.4, 6.4, hint[i]));
    const far = (run || pose === "kick");                                           // the far arm sits behind the torso in the side poses
    if (far) { mLimb(arms[0], 3, Q.dk()); rect(arms[0].e[0] - 1, arms[0].e[1] - 1, 3, 3, SKIN); }
    mTorso(S, hx, hy, who, ci);
    if (S.neckGog) for (const gx of [-3, 3]) { rect(hx + gx - 2, hy - 13, 4, 3, C.ink); rect(hx + gx - 1, hy - 12, 2, 1, C.steel_l); pset(hx + gx, hy - 12, C.red); }
    if (!far) { mLimb(arms[0], 3, Q.coat(ci)); rect(arms[0].e[0] - 1, arms[0].e[1] - 1, 3, 3, SKIN); }
    mLimb(arms[1], 3, Q.coat(ci));
    if (S.tool) mTool(arms[1].e, S.tool, S.toolAng);
    rect(arms[1].e[0] - 1, arms[1].e[1] - 1, 3, 3, C.ink); rect(arms[1].e[0] - 1, arms[1].e[1] - 1, 3, 2, SKIN);
    // ---- head
    const hdx = S.hdx || 0, hdy = S.hdy || 0, ht = hy - 29 + hdy;
    const ho = { who, s: S.s || 0, mood: S.mood, open: S.open, goggles: S.goggles, lick: S.lick, prof: pose === "kick" };
    if (who === "leung") mHeadLeung(hx + lean + hdx, ht, ho); else mHeadLY(hx + lean + hdx, ht, ho);
    if (S.star) { const sx = hx + 4 + hdx, sy = ht - 3; rect(sx, sy - 1, 1, 3, C.white); rect(sx - 1, sy, 3, 1, C.white); pset(sx + 4, sy - 3, C.ice); pset(sx - 5, sy - 2, C.ice); }
    g.restore();
  });
  rim(cv, {});
  g.drawImage(cv, 0, 0);
}
function miniSeatBlock(x, gy) { shape([[x - 17, gy - 10], [x + 6, gy - 10], [x + 8, gy - 4], [x + 7, gy], [x - 19, gy], [x - 18, gy - 5]], C.steel, { dark: C.dusk, hi: C.steel_l }); rect(x - 15, gy - 9, 20, 1, C.steel_l); rect(x - 12, gy - 5, 6, 3, C.dusk); }
function miniOne(x0, gy0, o, ci) {
  const t = o.t || 0, who = o.who || "liyao", pose0 = o.pose || "stand"; let dir = o.dir || 1, x = x0, gy = gy0, pose = pose0;
  const S = { who, ci, t, dir, mood: o.mood, goggles: o.goggles };
  const cps = 2.3, mv = o.move; let moving = false, t0m = 0;
  if (pose0 === "hustle") {
    S.neckGog = true; S.goggles = "none";
    const rt = o.runT == null ? 1e9 : o.runT, ut = o.rubT == null ? 1e9 : o.rubT;
    if (t >= rt) pose = "run"; else if (t >= ut) { pose = "rub"; S.lick = true; S.mood = "grin"; } else pose = "stand";
  }
  if (mv) {
    const t0 = mv.t0 != null ? mv.t0 : (o.runT != null ? o.runT : 0), t1 = mv.t1 != null ? mv.t1 : t0 + Math.abs(mv.x1 - x0) / 72, u = clampi((t - t0) / Math.max(0.01, t1 - t0), 0, 1);
    x = x0 + (mv.x1 - x0) * u; if (mv.x1 !== x0 && u > 0) dir = Math.sign(mv.x1 - x0); moving = u > 0 && u < 1; t0m = t0;
    if (pose0 === "hustle") { if (pose === "run" && !moving) pose = "stand"; }
    else pose = moving ? "run" : "stand";
  }
  S.ph = (mv ? (t - t0m) : t) * cps;
  if (pose === "run") { S.s = 2; S.lean = 2; }
  if (who === "leung") {
    if (pose0 === "spit") { pose = "stand"; S.mood = "shout"; S.lean = 2; S.hdx = 3; S.hdy = 2; S.open = true; if (o.spitT != null && t >= o.spitT && t < o.spitT + 0.7) S.spit = t - o.spitT; }
    if (pose0 === "hit") { const ht = o.hitT == null ? 1e9 : o.hitT; x += -dir * 3 * chEase((t - ht) / 0.12); if (t >= ht) { S.hdy = 1; S.star = true; } pose = "stand"; }
  }
  if (who === "liyao") {
    if (pose0 === "leap" && o.path) {
      const A = o.arcs || 1, a0 = o.t0 == null ? 0 : o.t0, a1 = o.t1 == null ? 2 : o.t1, u = clampi((t - a0) / (a1 - a0), 0, 1), seg = Math.min(A - 1, Math.floor(u * A)), s = u * A - seg;
      const P0 = chPathAt(o.path, seg / A), P1 = chPathAt(o.path, (seg + 1) / A);
      dir = Math.sign(chPathAt(o.path, 1)[0] - o.path[0][0]) || dir;
      if (t <= a0) { x = P0[0]; gy = P0[1]; pose = "stand"; }
      else if (u >= 1) { x = P1[0]; gy = P1[1]; pose = "stand"; }
      else if (s < 0.22) { x = P0[0]; gy = P0[1]; pose = "crouch"; S.dy = Math.round(5 * Math.sin(s / 0.22 * Math.PI * 0.5)); S.s = 1; }
      else { const q = (s - 0.22) / 0.78, h = o.h || 16; x = P0[0] + (P1[0] - P0[0]) * q; gy = P0[1] + (P1[1] - P0[1]) * q - 4 * h * q * (1 - q); pose = "air"; S.s = 2; }
    } else if (pose0 === "kick") {
      const kt = o.kickT == null ? 1e9 : o.kickT, fT = o.flyT || 0.9, fl = o.flyTo, up = 26;
      if (t < kt - 0.32) pose = "stand";
      else if (t < kt) { const u = chEase((t - (kt - 0.32)) / 0.32); S.air = up * u; pose = u < 0.45 ? "crouch" : "kick"; S.dy = u < 0.45 ? 4 : 0; S.lean = u < 0.45 ? 0 : -3; S.s = 1; }
      else { pose = "kick"; S.lean = -3; S.air = up; if (fl) { const u = clampi((t - kt) / fT, 0, 1), e = 1 - (1 - u) * (1 - u); x = x0 + (fl[0] - x0) * e; S.air = up + (gy0 - up - fl[1]) * e - 8 * Math.sin(u * Math.PI); } }
    } else if (pose0 === "ride") {
      const gt = o.grabT == null ? 0 : o.grabT, rt = o.riseT || [gt + 0.2, gt + 1.6], rf = o.riseFrom || [x0, gy0], tt = o.riseTo || rf;
      const e = chEase((t - rt[0]) / (rt[1] - rt[0]));
      x = rf[0] + (tt[0] - rf[0]) * e; gy = rf[1] + (tt[1] - rf[1]) * e; S.lean = Math.round((o.lean || 0) * 3); S.s = 1; S.dy = 2; pose = "ride";
      if (t < gt) { pose = "stand"; S.dy = 0; S.hands = [[x - 8, gy - 12], [x + 5, gy - 44]]; }            // reaches up for the hilt
      else { const gu = clampi((t - gt) / 0.25, 0, 1); if (gu < 1) S.hands = [[x - 8 - 7 * gu, gy - 12 + 4 * gu], [x + 5 + 10 * gu, gy - 44 * (1 - gu) - 5 * gu]]; }
    } else if (pose0 === "sit") { pose = "sit"; S.s = 1; S.mood = o.mood || "grin"; }
  }
  S.x = x; S.gy = gy; S.dir = dir; S.pose = pose;
  if (pose === "sit") { if (o.seat !== false) { g.save(); if (dir < 0) { g.translate(2 * x, 0); g.scale(-1, 1); } miniSeatBlock(x, gy); g.restore(); } S.dy = 4; }
  miniDraw(S);
  if (S.spit != null) { const u = S.spit, sx = x + dir * (11 + u * 34), sy = gy - 32 + u * 8 + u * u * 55; rect(sx - 1, sy - 1, 3, 3, C.ink); pset(sx, sy, C.ice); }
}
function chHv(i, k) { return hash(i, 17 + k, 2); }
function miniGang(x, gy, o) {
  const n = o.n || 3, sp = o.spread || [x - 30, x + 30], t = o.t || 0, dir = o.dir || 1, ord = [];
  for (let i = 0; i < n; i++) ord.push([gy + Math.round((chHv(i, 3) - 0.5) * 8), i, sp[0] + (sp[1] - sp[0]) * ((i + 0.15 + 0.7 * chHv(i, 1)) / n), chHv(i, 1)]);
  ord.sort((a, b) => a[0] - b[0]);
  for (const [py, i, px, hs] of ord) {
    const pose = o.pose || "stand", S = { who: "gang", ci: i, t, dir, tool: i % 2 ? "rod" : "spade", toolAng: 0.3 };
    let xx = px, d = dir, air = 0;
    if (pose === "leap") {                                                       // crouched behind the heaps; each jumps out at its own time and lands ahead
      const lt = (o.leapT == null ? 0 : o.leapT) + i * 0.09 + hs * 0.12, u = (t - lt) / 0.55, hgt = 8 + Math.round(hs * 6), land = dir * (16 + Math.round(chHv(i, 5) * 14));
      if (u < 0) { S.pose = "crouch"; S.dy = 5; S.s = 1; }
      else if (u < 1) { S.pose = "air"; xx = px + land * chEase(u); air = 4 * hgt * u * (1 - u); S.s = 2; S.toolAng = 0.5; }
      else { S.pose = "stand"; xx = px + land; }
    } else if (pose === "run") {
      const mv = o.move || { x1: x + 40, t0: 0, t1: 1 }, t0 = (mv.t0 || 0) + hs * 0.18, t1 = (mv.t1 || 1) + hs * 0.18, u = clampi((t - t0) / (t1 - t0), 0, 1), x1 = px + (mv.x1 - x);
      xx = px + (x1 - px) * u; d = Math.sign(x1 - px) || dir; S.pose = u > 0 && u < 1 ? "run" : "stand"; S.ph = (t - t0) * 2.3 + hs; S.s = 2; S.lean = 2;
    } else if (pose === "cheer") { S.pose = "cheer"; air = fr(t + hs * 3) % 6 < 2 ? 1 : 0; S.tool = null; }
    else if (o.freezeT != null) {                                                // they chase until freezeT, then stop mid-step with a 1 px recoil
      const ft = o.freezeT, sp0 = 24; S.pose = "run"; S.s = 2; S.lean = 2;
      if (t < ft) { xx = px + d * sp0 * t; S.ph = t * 2.3 + hs; }
      else { const u = clampi((t - ft) / 0.17, 0, 1); xx = px + d * sp0 * ft - d * chEase(u); S.ph = ft * 2.3 + hs; }
    } else S.pose = "stand";
    S.x = xx; S.gy = py; S.dir = d; S.air = air;
    miniDraw(S);
  }
}
// depth layouts: positions may be {u, gy} (u = -1..1 across the surface); o.uMap(u, gy) -> x turns them into pixels (default: u 0 = x, 1 px per 100 u)
function chUx(o, x, v) { return v == null ? v : Array.isArray(v) ? v : (v.u != null ? [o.uMap ? o.uMap(v.u, v.gy) : x + v.u * 100, v.gy] : v); }
function mini(x, gy, o = {}) {
  if (o.move && o.move.u1 != null && o.move.x1 == null) o = { ...o, move: { ...o.move, x1: o.uMap ? o.uMap(o.move.u1, gy) : x + o.move.u1 * 100 } };
  if (o.flyTo && !Array.isArray(o.flyTo)) o = { ...o, flyTo: chUx(o, x, o.flyTo) };
  if (o.riseFrom && !Array.isArray(o.riseFrom)) o = { ...o, riseFrom: chUx(o, x, o.riseFrom) };
  if (o.riseTo && !Array.isArray(o.riseTo)) o = { ...o, riseTo: chUx(o, x, o.riseTo) };
  if (o.pose === "cheer" && (o.who || "liyao") !== "gang") o = { ...o, pose: "leap", leapT: 0 };
  if (o.pose === "talk") {                                            // a talking mini: stands, gestures with one small hand in front of the chest
    const t = o.t || 0, d = o.dir || 1, bob = Math.round(Math.sin(t * 5) * 1.2);
    miniOne(x, gy, { ...o, pose: "stand", talk: true }, 0);
    const hx = x + d * 7, hy = gy - 22 + bob; rect(hx - 1, hy - 1, 4, 4, C.ink); rect(hx, hy, 2, 2, SKIN);
    return;
  }
  const who = o.who || "liyao", pose = o.pose || "stand";
  if (who === "gang") return miniGang(x, gy, o);
  if (who === "liyao" && (pose === "stand" || pose === "crouch") && !o.move && !o.goggles && !o.mood) return miniLegacy(x, gy, o);
  return miniOne(x, gy, o, 0);
}

// ---------------------------------------------------------------- BUST (Li Yao from the waist up), drawn NATIVELY at the project's 5 px grid
// Not a magnified sprite: the SAME construction (head recipe with k = 2.3, torso blocks, IK arm with a 44+40 px bone pair, hand with fingers), just with more grid cells.
// bustLiYao(x, top, o): x = head centre, top = crown of the skull (the spikes poke above), o.pose "talk" | "goggles" | "stand", o.mood, o.talk, o.t, o.lensRed {t}, o.lensShips.
//   goggles: goggles down, right hand grips the goggle strap at the side tab (handGrab), a cast shadow of the arm lies on the sleeve and the torso;  talk: right hand open, palm to the viewer.
function handGrab(px, py, u = 1) {                            // a hand gripping a strap (facing left): index finger and thumb reach round it, three fingers curled behind; u scales every cell count (not a magnified sprite)
  const U = (v) => Math.round(v * u);
  for (let i = 0; i < 3; i++) { rect(px + U(8), py - U(6) + i * U(4), U(6), U(5), C.ink); rect(px + U(8), py - U(5) + i * U(4), U(5), U(3), SKIN); rect(px + U(8), py - U(3) + i * U(4), U(5), 1, SKIN_D); }
  rect(px - 1, py - U(7), U(11), U(15), C.ink); rect(px, py - U(6), U(9), U(13), SKIN); rect(px, py + U(4), U(9), U(3), SKIN_D);   // palm
  rect(px - U(13), py - U(7), U(15), U(6), C.ink); rect(px - U(12), py - U(6), U(14), U(4), SKIN); rect(px - U(12), py - U(3), U(14), 1, SKIN_D); pset(px - U(12), py - U(6), C.white);   // index finger, along the strap
  rect(px - U(10), py + 1, U(12), U(6), C.ink); rect(px - U(9), py + 2, U(11), U(4), SKIN); rect(px - U(9), py + U(5), U(11), 1, SKIN_D);   // thumb below it
}
function bustLiYao(x, top, o = {}) {
  const k = o.k || 3, f = k / HK, t = o.t || 0, pose = o.pose || "talk", jit = fr(t) % 2, S = (v) => Math.round(v * f);
  const cv = layer("bustly", () => {
    const neckY = top + Math.round(25 * k) - S(3), T = neckY + S(3), sh = S(12), UA = S(23), FA = S(21), w = S(6) + 1, hw = S(12);
    const hemY = T + S(40), CM = mix(C.coat, C.coat_d, 0.4);
    // trousers under the hem, torso
    shape([[x - hw, T], [x + hw, T], [x + hw + S(1), hemY + S(8)], [x - hw - S(1), hemY + S(8)]], C.coat, { dark: C.coat_d, hi: C.frost });
    rect(x - hw + 1, T + S(3), hw * 2 - 1, S(2), CM); rect(x - hw, hemY - S(3), hw * 2 + 1, S(10), CM); rect(x - hw, hemY - S(3), hw * 2 + 1, 1, C.coat_d);
    rect(x + hw - S(3), T + S(6), S(3), hemY - T - S(8), CM); rect(x - hw, hemY + S(6), hw * 2 + 1, S(2), C.coat_d); rect(x, T + S(7), 1, hemY - T, C.coat_d);
    rect(x + S(5), T + S(12), S(6), 1, C.coat_d); rect(x + S(5), T + S(12), 1, S(5), C.coat_d); rect(x + S(5), T + S(17), S(6), 1, C.coat_d);
    shape([[x - S(6), neckY - S(1)], [x + S(6), neckY - S(1)], [x + S(8), T + S(5)], [x - S(8), T + S(5)]], C.coat, { dark: C.coat_d, hi: C.frost });
    rect(x - S(2), neckY + S(1), S(5), S(5), C.dusk);
    rect(x - S(3), neckY - S(4), S(7), S(6), C.ink); rect(x - S(3) + 1, neckY - S(4), S(7) - 2, S(5), SKIN_D);
    const goggles = pose === "goggles";
    head("liyao", x, top, { ...o, k, goggles: goggles ? "down" : o.goggles, lensK: o.lensRed ? clampi((t - o.lensRed.t) / 0.4, 0, 1) : 0, lensShips: o.lensShips, eyesOpen: goggles, fang: false });
    // arms: shoulders, IK (upper arm + forearm of one width, a visible elbow), cast shadows, cuffs, hands
    const shL = [x - sh, neckY + S(8)], shR = [x + sh, neckY + S(8)];
    const cyEye = top + Math.round(16 * k) + 1, tabX = x + Math.round(11 * k) + 2;
    let tL = [x - S(14), hemY + S(2)], tR = [x + S(26), neckY + S(30)], hR = [0.4, 1];
    if (goggles) { tR = [tabX + 22 + jit, cyEye + 16]; hR = [0.6, 1]; }
    if (pose === "talk") tR = [x + S(26), neckY + S(26) + Math.round(Math.sin(t * 5) * 1.5)];
    const L = _ik(shL, tL, UA, FA, [-1, 0.2]), R = _ik(shR, tR, UA, FA, hR);
    for (const A of [L, R]) {                                                   // the arm's cast shadow on the coat (light from the upper right)
      g.save(); g.globalAlpha = 0.3;
      for (const [a, b] of [[A.r, A.m], [A.m, A.e]]) line(a[0] - 3, a[1] + 4, b[0] - 3, b[1] + 4, C.ink, w + 1);
      g.restore();
    }
    limb(L, w, C.coat, C.coat_d, C.frost); cuff(L, w, C.coat_d, S(4)); fist(L.e, S(3));
    limb(R, w, C.coat, C.coat_d, C.frost); cuff(R, w, C.coat_d, S(4));
    if (goggles) {
      g.save(); g.globalAlpha = 0.3; ell(R.e[0] - 6, R.e[1] + 12, 12, 3, C.ink); g.restore();         // the hand's shadow on the sleeve
      handGrab(R.e[0] - 6, R.e[1] - 8, 1.5);
    } else openHand(R.e, S(3) + 1);
  });
  rim(cv, o);
  g.drawImage(cv, 0, 0);
}

// ---------------------------------------------------------------- FAR MEN (natively drawn small figures, 9-26 px tall, the project's own 1-px pixel, never scaled)
// farMan(x, gy, h, t, dir, i, o): feet at (x, gy), h = total height (26 | 20 | 14 | 9), i = index (coat tone, spade or rod), o.pose: "stand" | "run" | "cheer" | "leap";
//   o.ph run phase (cycles; default t*2.3 + i), o.u 0..1 progress of a leap (arc height ~ h * 0.5), o.hz haze 0..0.3 (default from gy). Strong contrast on purpose: dark outline, lighter coat, a moon rim on the right, a held tool.
function farMan(x, gy, h, t, dir, i, o = {}) {
  const pose = o.pose || "stand", hz = o.hz != null ? o.hz : clampi((246 - gy) * 0.007, 0, 0.3), col = (c) => mix(c, HZ, hz);
  const hd = Math.max(3, Math.round(h * 0.24)), lg = Math.round(h * 0.38), bd = h - hd - lg, w = Math.max(3, Math.round(h * 0.3)), x0 = x - (w >> 1);
  const ph = o.ph != null ? o.ph : t * 2.3 + i, sw = Math.sin(ph * Math.PI * 2), hop = pose === "cheer" ? (fr(t * 1.5 + i) % 3 === 0 ? 1 : 0) : 0;
  const air = pose === "leap" ? Math.round(4 * h * 0.5 * (o.u || 0) * (1 - (o.u || 0))) : hop, yb = gy - air, top = yb - h, lean = pose === "run" ? Math.sign(dir || 1) : 0;
  contactShadow(x, gy, w + 6, C.ink, 0.4);
  g.save(); g.globalAlpha = 0.4; rect(x0 + 1, gy, w, 1, C.ink); g.restore();
  // legs: standing = two columns; run = a stride; leap = tucked together
  const legCol = col(C.night), inkc = col(C.ink);
  if (pose === "run" && h > 12) {
    const st = Math.max(1, Math.round(w * 0.5 * sw)), lift = sw > 0 ? 1 : 0;
    rect(x0 + (w >> 1) - 1 + st, gy - lg, 1, lg - lift, inkc); rect(x0 + (w >> 1) + st, gy - lg, 1, lg - lift, legCol);
    rect(x0 + (w >> 1) - 1 - st, gy - lg, 1, lg - (1 - lift), inkc); rect(x0 + (w >> 1) - st, gy - lg, 1, lg - (1 - lift), legCol);
  } else if (pose === "leap") { rect(x0 + 1, yb - lg, w - 2, lg - 1, legCol); rect(x0, yb - lg, 1, lg - 1, inkc); rect(x0 + w - 1, yb - lg, 1, lg - 1, inkc); }
  else { rect(x0, yb - lg, 1, lg, inkc); rect(x0 + w - 1, yb - lg, 1, lg, inkc); rect(x0 + 1, yb - lg, w - 2, lg, legCol); if (h > 12) rect(x0, yb - 1, w, 1, inkc); }
  // body (coat) with outline, moon rim on the right
  const bx = x0 + lean;
  rect(bx - 1, top + hd, w + 2, bd, inkc); rect(bx, top + hd, w, bd, col(mix(C.coat, C.dusk, 0.3 + 0.1 * (i % 3)))); rect(bx + w - 1, top + hd, 1, bd, col(C.frost));
  // head: outline, skin, hair cap
  rect(bx - 1, top, w + 2, hd + 1, inkc); rect(bx, top + 1, w, hd, col(SKIN)); rect(bx, top, w, Math.max(1, hd >> 1), col(HAIR));
  if (hd >= 4) { pset(bx + 1, top + hd - 1, inkc); pset(bx + w - 2, top + hd - 1, inkc); }
  // arms and the held tool
  const sy = top + hd + 1, ac = col(mix(C.coat, C.dusk, 0.15));
  if (h > 12) {
    if (pose === "cheer") { line(bx - 1, sy, bx - 3, sy - Math.round(h * 0.28), inkc, 1); line(bx + w, sy, bx + w + 2, sy - Math.round(h * 0.28), inkc, 1); pset(bx - 3, sy - Math.round(h * 0.28) - 1, col(SKIN)); pset(bx + w + 2, sy - Math.round(h * 0.28) - 1, col(SKIN)); }
    else if (pose === "leap") { line(bx + w, sy, bx + w + 2, sy - 3, inkc, 1); line(bx - 1, sy, bx - 3, sy - 2, inkc, 1); }
    else if (pose === "run") { line(bx + (w >> 1), sy + 1, bx + (w >> 1) + Math.round(sw * 2), sy + 4, inkc, 1); rect(bx + w + 1, top + 2, 1, h - 5, col(C.steel_l)); }
    else { rect(bx - 1, sy, 1, Math.max(2, bd - 2), ac); if (i % 2 === 0) rect(bx + w + 1, top + 2, 1, h - 3, col(C.steel_l)); else { rect(bx + w + 1, top + 4, 1, h - 7, col(C.steel_l)); pset(bx + w + 1, top + 3, col(C.glow_d)); } }
  } else if (i % 2 === 0) pset(bx + w + 1, top + 1, col(C.steel_l));
}
