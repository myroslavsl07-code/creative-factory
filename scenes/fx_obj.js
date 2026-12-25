// fx_obj.js — OBJECTS layer (effects, props) for graveyard / closeup / duo / sky. Same 216x384 grid and cold palette as the graveyard.
// Shells call fxBack(t, F) before the characters and fxFront(t, F) after them; F = params.fx. All times are plain seconds from the scene start (negative = already running).
// renderAt(t) is pure: every effect is a closed-form function of t (hash-seeded parts), nothing is stepped.
// F keys:
//  blast {x,y,t,size 1..3,crack,chain,far}   flash disc + ring, parts like petals falling back and staying, smoke column that lingers 9-13 s. crack: cyan crack runs 0.6 s before t. chain: 3 blasts 0.15 s apart + a lifted chunk of heap. far: small.
//  flood {x,y,t,w,dir?,gy?,behind?,hy?,hole:{t,y?,hh?}}   torrent of junk from (x,y) over w px (dir 1 right default, 20% spill the other way), lands on the ground gy (246), dust crest. behind: a flowing wall of junk behind the figure (closeup), top edge near y.
//  sword {mode:"cut",t,grabT?,x?,y?,from?,dur?,riseTo?,riseT?,rideDir?}   Small Black streaks in from the right, cuts the flood hole, hangs at (x,y); with riseTo/riseT it climbs with the rider (smoothstep).
//  swordProp(x,y,ang,s,o{t,flip})  the prop itself (centre x,y; s=1: 46 px long, blade tip at +u; ang=0 tip right).
//  westDust {a,lights}   dust cloud on the west horizon (+ headlamps).
//  cpu {at:"leung"|"liyao"|"between",to,t0,t1,glint,x,y}   crystal CPU; follows the hand joint recorded from figure() (FXH), x/y override.
//  debrisT (graveyard 4b): debris falls near and bounces on the near heap.   collapseT (graveyard 10): heaps slump behind the leaping mini + 4 poison bubbles on the path (popped as it passes).
//  dust {t,clear}: dust over the dump thinning over 2.5 s.   shipsLeaving: the three horizon ships turn and drift away (pass ships:false to graveyard).
window.FXH = window.FXH || {};
(function () { if (typeof figure === "function" && !figure.__fx) { const f0 = figure; figure = function (who, x, gy, o) { const r = f0.apply(this, arguments); if (r && r.hand) FXH[who] = [r.hand[0], r.hand[1]]; return r; }; figure.__fx = 1; } })();

window.FXR = null;   // the riding mini: {x, gy, o}; Small Black is drawn right before him (under his feet)
(function () { if (typeof mini === "function" && !mini.__fx) { const m0 = mini; mini = function (x, gy, o) { o = o || {}; if ((o.who || "liyao") === "liyao" && o.pose === "ride") { FXR = { x, gy, o }; const F = (window.PARAMS && PARAMS.fx) || {}; if (F.sword && F.sword.mode === "cut") swordDraw(o.t || 0, F.sword, o.t || 0); } return m0.apply(this, arguments); }; mini.__fx = 1; } })();
const _fp = {}; const fpal = (h, dk) => _fp[h + "|" + dk] || (_fp[h + "|" + dk] = PAL(h, dk));
const fxStep = (a) => { a = Math.max(0, Math.min(1, a)); return a * a * (3 - 2 * a); };
const cl01 = (a) => Math.max(0, Math.min(1, a));
const FH = (i, j) => hash(i * 7.31 + 1, j * 3.7 + 2, 5);
const scaleHex = (c) => c;

// ---------- stepped smoke / dust: flat opaque discs in 3 tones on the grid, never blurred ----------
const SMT = [[mix(C.night, C.smoke, 0.4), mix(C.dusk, C.smoke, 0.7), mix(C.smoke, HZ, 0.35)], [mix(C.dusk, C.smoke, 0.5), mix(C.smoke, HZ, 0.4), mix(HZ, C.ice, 0.3)], [mix(C.smoke, HZ, 0.35), mix(HZ, C.ice, 0.25), mix(HZ, C.frost, 0.4)]];
function spuff(x, y, r, tone = 1, T = SMT) {
  x = Math.round(x); y = Math.round(y); r = Math.round(r); if (r < 1) return; const S = T[tone];
  disc(x, y, r, S[0]); if (r >= 2) disc(x + 1, y - 1, r - 1, S[1]); if (r >= 4) disc(x + 2, y - 2, Math.max(1, r - 3), S[2]);
}
function sglow(x, y, r, c, a) { x = Math.round(x); y = Math.round(y); disc(x, y, Math.round(r), rgba(c, a * 0.3)); disc(x, y, Math.round(r * 0.6), rgba(c, a * 0.45)); }

// ---------- junk bit: eight kinds, varied sizes (cheap, for thousands) ----------
function bit(x, y, sz, ang, kind, p, gl, ar) {
  ar = ar || 0.6; x = Math.round(x); y = Math.round(y);
  const ca = Math.cos(ang), sa = Math.sin(ang), Q = (pts) => rotp(x, y, ang, pts);
  switch (kind) {
    case 0: { const w = sz / 2, h = Math.max(1.2, sz * 0.5 * ar + 0.5);
      poly(Q([[-w - 1, -h - 1], [w, -h - 1], [w + 1, -h], [w + 1, h + 1], [-w - 1, h + 1]]), p.ink); poly(Q([[-w, -h], [w - 1, -h], [w, -h + 1], [w, h], [-w, h]]), p.mid);
      if (sz >= 7) poly(Q([[-w + 2, -h + 2], [w - 2, -h + 2], [w - 2, h - 1], [-w + 2, h - 1]]), p.dk);
      pset(x - Math.round(w * 0.6 * ca) - 1, y - Math.round(h * 0.6) - 1, p.ice); if (sz >= 9) circ(x, y, Math.max(1, Math.round(h * 0.45)), p.gd); break; }
    case 1: { const r = Math.max(2, Math.round(sz * 0.32));
      for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + ang; rect(Math.round(x + Math.cos(a) * (r + 1)) - 1, Math.round(y + Math.sin(a) * (r + 1)) - 1, 2, 2, p.ink); }
      disc(x, y, r + 1, p.ink); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + ang; pset(Math.round(x + Math.cos(a) * (r + 1)), Math.round(y + Math.sin(a) * (r + 1)), p.lo); }
      disc(x, y, r, p.lo); disc(x - 1, y - 1, Math.max(1, r - 1), p.mid); if (r > 2) { disc(x, y, Math.max(1, r >> 1), p.dk); } pset(x - (r >> 1), y - (r >> 1) - 1, p.ice); break; }
    case 2: { const L = sz * 0.8, x0 = x - ca * L, y0 = y - sa * L, x1 = x + ca * L, y1 = y + sa * L;
      line(x0, y0, x1, y1, p.ink, 4); line(x0, y0, x1, y1, p.lo, 2); line(x0 - sa, y0 + ca, x1 - sa, y1 + ca, p.mid, 1);
      disc(Math.round(x0), Math.round(y0), 2, p.ink); disc(Math.round(x1), Math.round(y1), 2, p.ink); pset(Math.round(x0), Math.round(y0), p.go); pset(Math.round(x1), Math.round(y1), p.go); break; }
    case 3: { const L = sz * 1.1, x0 = x - ca * L, y0 = y - sa * L, x1 = x + ca * L, y1 = y + sa * L, gx = x0 + ca * L * 0.5, gy = y0 + sa * L * 0.5, gw = 2 + sz * 0.15;
      line(gx, gy, x1, y1, p.ink, 3); line(gx, gy, x1, y1, p.ice, 1); line(x0, y0, gx, gy, p.ink, 3); line(x0, y0, gx, gy, p.dk, 1);
      line(gx - sa * gw, gy + ca * gw, gx + sa * gw, gy - ca * gw, p.ink, 3); line(gx - sa * gw, gy + ca * gw, gx + sa * gw, gy - ca * gw, p.go, 1); break; }
    case 4: { const r = Math.max(2, Math.round(sz * 0.3)); disc(x, y, r + 1, p.ink); disc(x, y, r, p.lo); disc(x - 1, y - 1, Math.max(1, r - 1), p.mid); pset(x - (r >> 1) - 1, y - (r >> 1) - 1, p.hi); if (r > 3) pset(x + 1, y + 1, p.gl); break; }
    case 5: { const s = sz * 0.55; const pts = [[-s, s * ar], [s * 0.9, s * 0.5], [s * 0.2, -s * 1.1], [-s * 0.6, -s * 0.3]];
      poly(Q(pts.map(([a, b]) => [a * 1.25, b * 1.25])), p.ink); poly(Q(pts), p.lo); poly(Q([[pts[1][0] * 0.4, pts[1][1] * 0.4], [pts[2][0] * 0.8, pts[2][1] * 0.8], [0, -s * 0.1]]), p.ice); break; }
    case 6: { const L = sz * 0.6, x1 = x + ca * L, y1 = y + sa * L, x2 = x1 - sa * L * (ar + 0.3), y2 = y1 + ca * L * (ar + 0.3);
      line(x - ca * L, y - sa * L, x1, y1, p.ink, 4); line(x1, y1, x2, y2, p.ink, 4); line(x - ca * L, y - sa * L, x1, y1, p.lo, 2); line(x1, y1, x2, y2, p.lo, 2); pset(Math.round(x1), Math.round(y1) - 1, p.mid); break; }
    default: { const w = sz / 2, h = sz * 0.36, o = [[-.5, -.2], [-.34, -.34], [.34, -.34], [.5, -.2], [.5, .2], [.34, .34], [-.34, .34], [-.5, .2]].map(([a, b]) => [a * sz, b * sz]);
      poly(Q(o.map(([a, b]) => [a * 1.08, b * 1.14])), p.ink); poly(Q(o), p.mid); poly(Q(o.map(([a, b]) => [a * 0.66, b * 0.6])), p.dk);
      circ(x, y, Math.max(2, Math.round(sz * 0.11)), p.gd); pset(x, y, p.gl); pset(x - Math.round(w * 0.6), y - Math.round(h * 0.8), p.ice); break; }
  }
  if (gl) pset(x + 1, y - 1, C.glow);
}
const KINDS = [0, 0, 0, 5, 5, 3, 3, 1, 2, 6, 4, 0, 5];

// ---------- Small Black ----------
function swordProp(x, y, ang = 0, s = 1, o = {}) {
  const fl = o.flip == null ? 1 : o.flip, ca = Math.cos(ang), sa = Math.sin(ang), t = o.t || 0;
  const W = (u, v) => [x + u * fl * s * ca - v * s * sa, y + u * fl * s * sa + v * s * ca];
  const P = (pts) => pts.map(([u, v]) => W(u, v));
  const body = mix(C.ink, C.night, 0.45), body2 = mix(C.ink, C.deep, 0.6), rust = mix("#5b3f3c", C.coat_d, 0.25), rim = mix(C.dusk, C.ice, 0.35);
  // wings of the guard (feathered ends)
  for (const sg of [-1, 1]) {
    poly(P([[-14.5, sg * 1], [-11, sg * 2.4], [-8, sg * 7.6], [-9.5, sg * 10], [-13, sg * 7.5]]), C.ink);
    poly(P([[-14, sg * 1.2], [-11.2, sg * 2.8], [-8.6, sg * 7.4], [-10, sg * 9.4], [-12.8, sg * 7]]), sg < 0 ? body : body2);
    for (const [a, b, c2, d] of [[-9, 7.6, -6.6, 10.6], [-10.4, 8.4, -9, 11.6], [-12, 8, -12.2, 11]]) { const q = W(a, sg * b), r2 = W(c2, sg * d); line(q[0], q[1], r2[0], r2[1], C.ink, 2); line(q[0], q[1], r2[0], r2[1], body, 1); }
  }
  // grip + pommel
  const g1 = W(-21, 0), g2 = W(-14, 0); line(g1[0], g1[1], g2[0], g2[1], C.ink, 4); line(g1[0], g1[1], g2[0], g2[1], body, 2);
  for (let i = 0; i < 3; i++) { const q = W(-19.5 + i * 2.2, 0); pset(q[0], q[1], C.dusk); }
  const pm = W(-22, 0); disc(Math.round(pm[0]), Math.round(pm[1]), 2, C.ink); disc(Math.round(pm[0]), Math.round(pm[1]), 1, body2);
  // blade with three nicks on the lower edge
  const top = [[-11, -2.8], [16, -2.8], [23, 0]], low = [[23, 0], [16, 2.8], [14, 2.8], [13, 1.6], [12.4, 2.8], [9.6, 2.8], [8.8, 1.5], [8, 2.8], [3.4, 2.8], [2.6, 1.4], [1.8, 2.8], [-11, 2.8]];
  poly(P(top.concat(low).map(([u, v]) => [u * 1.0 + (u > 0 ? 0.6 : -0.6) * 0, v * 1.0 + (v > 0 ? 0.7 : -0.7)])), C.ink);
  poly(P(top.concat(low)), body);
  poly(P([[-11, 0.2], [20, 0.2], [23, 0], [16, 2.8], [-11, 2.8]]), body2);
  for (const [u, v, w] of [[-5, 0.4, 2], [3, -1.4, 1], [10, 1, 2], [0.5, 1.8, 1], [15, -0.6, 1]]) { const q = W(u, v); rect(Math.round(q[0]), Math.round(q[1]), w, 1, rust); }
  // top edge: moon rim + the thin cyan glint (a bright pixel slides along it)
  for (let u = -10; u <= 21; u++) { const q = W(u, -2.9); pset(q[0], q[1], u > 8 ? rim : C.glow_d); }
  const gu = -8 + ((t * 16) % 34); if (gu < 21) { const q = W(gu, -2.9); pset(q[0], q[1], C.glow); const q2 = W(gu + 1, -2.9); pset(q2[0], q2[1], mix(C.glow, C.white, 0.5)); }
}

// ---------- sword + hole state ----------
function _inCU() { return !!(window.PARAMS && PARAMS.fx && PARAMS.fx.flood && PARAMS.fx.flood.at === "behind"); }   // the sword cuts the wall behind the cast
function _hasRide() { const c = window.PARAMS && PARAMS.depth && PARAMS.depth.cast; return !!(c && c.some((q) => q.pose === "ride")); }
function swordSpec(S) {
  if (!S) return null; const r = window.FXR, sp = Object.assign({}, S); if (!r) return sp;
  const o = r.o, rf = Array.isArray(o.riseFrom) ? o.riseFrom : [r.x, r.gy], tt = Array.isArray(o.riseTo) ? o.riseTo : rf;
  if (sp.x == null) { sp.x = rf[0]; sp.y = rf[1] + 1; sp.center = true; }
  if (!sp.riseTo) sp.riseTo = [tt[0], tt[1] + 1]; if (!sp.riseT) sp.riseT = o.riseT; if (sp.grabT == null) sp.grabT = o.grabT;
  return sp;
}
function swordState(u, S) {
  if (!S) return null;
  const cu = _inCU(), hx = S.x != null ? S.x : (cu ? 44 : 60), hy = S.y != null ? S.y : (cu ? 176 : 232);
  const dur = S.dur != null ? S.dur : (S.grabT != null ? Math.max(0.2, (S.grabT - S.t) * 0.9) : 0.4), from = S.from != null ? S.from : hx + 120;
  if (u < S.t) return { vis: false, x: from, y: hy, dur };
  const k = Math.min(1, (u - S.t) / dur), e = 1 - (1 - k) * (1 - k);
  let x = from + (hx - from) * e, y = hy, flip = -1;
  const arr = S.t + dur;
  if (u > arr) { y += Math.round(Math.sin((u - arr) * 3) * 1.2); const fs = S.grabT != null ? Math.max(arr, S.grabT - 0.1) : 1e9; flip = -1 + 2 * fxStep((u - fs) / 0.25); if (S.rideDir === -1) flip = -1; }
  if (S.riseTo && S.riseT && u > S.riseT[0]) { const r = (window.chEase || fxStep)((u - S.riseT[0]) / (S.riseT[1] - S.riseT[0])); const off = S.center ? 0 : 4, x0 = hx + off, y0 = hy; x = x0 + (S.riseTo[0] + off - x0) * r; y = y0 + (S.riseTo[1] + (S.center ? 0 : 2) - y0) * r; }
  return { vis: true, x, y, flip, dur, moving: u < arr, k, arr, hx, hy };
}
function swordDraw(u, S, t) {
  const st = swordState(u, swordSpec(S)); if (!st || !st.vis) return;
  if (st.moving) {   // black streak behind, white arc at the tip
    const len = 46 * (1 - st.k * 0.8);
    for (let i = 0; i < 3; i++) line(st.x + 22, st.y - 1 + i, st.x + 22 + len, st.y - 1 + i, i === 1 ? C.ink : C.night, 1);
    const tx = st.x - 24; line(tx + 2, st.y - 9, tx - 3, st.y - 3, C.white, 1); line(tx - 3, st.y - 3, tx - 4, st.y + 3, C.white, 1); line(tx - 4, st.y + 3, tx, st.y + 9, C.ice, 1);
  }
  swordProp(st.x, st.y, 0, 1, { t, flip: st.flip });
}
function fxHole(F) { const f = F.flood; if (!f || !f.hole) return null; const cu = _inCU(); return { t: f.hole.t, hy: f.hole.y != null ? f.hole.y : (F.sword && swordSpec(F.sword).y != null ? swordSpec(F.sword).y : (cu ? 176 : 232)), hh: f.hole.hh || (cu ? 15 : 12) }; }
function cutX(u, F, hole) {   // x left of which the tunnel is not yet open; the tunnel is open for x > cutX
  const st = swordState(u, swordSpec(F.sword));
  if (st && st.vis) { const sx = st.moving ? st.x : st.hx; return sx - 20; }
  if (u < hole.t) return 9999;
  return 250 - (u - hole.t) * 600;
}

// ---------- flood ----------
const _fl = {};
function normFlood(f) {
  if (!f) return f; const o = Object.assign({}, f);
  if (o.at === "behind") { o.behind = true; if (o.x == null) o.x = 108; if (o.y == null) o.y = 164; if (o.gy == null) o.gy = 238; }
  else { if (o.x == null) o.x = 14; if (o.y == null) o.y = 200; if (o.gy == null) o.gy = 240; }
  return o;
}
function floodParts(F, f) {
  const key = [f.x, f.y, f.w, f.gy].join("|"); if (_fl[key]) return _fl[key];
  const w = f.w || 70, G0 = f.gy != null ? f.gy : 246, N = Math.min(1100, Math.round(w * 7.5)), L = [], HMAX = Math.min(26, w * 0.28);
  for (let i = 0; i < N; i++) {
    const r = Math.pow(FH(i, 1), 1.5), side = FH(i, 2) < 0.2 ? -1 : 1, big = FH(i, 14) < 0.06, l = big ? 0.5 + FH(i, 3) * 0.5 : FH(i, 3), D = Math.max(2, w * (side > 0 ? r : r * 0.35)), Ht = 3 + HMAX * Math.pow(1 - r, 0.6);
    const yL0 = G0 - (1 - l) * Ht, dp = Math.max(0, yL0 - 206) / 42, kind = big ? [7, 7, 3, 1, 0][Math.floor(FH(i, 10) * 5)] : KINDS[Math.floor(FH(i, 10) * KINDS.length)];
    const sz = big ? Math.min(15, 6 + 9 * dp) * (0.8 + 0.4 * FH(i, 7)) : Math.max(2.5, Math.min(13, (2.5 + 9 * dp) * (0.55 + 0.9 * FH(i, 7))));
    L.push({ side, D, l, tau: 0.04 + (1 - r) * 0.3 + FH(i, 4) * 0.55, sx: f.x + (FH(i, 5) - 0.5) * 10, sy: f.y + (FH(i, 6) - 0.5) * 8, yL: G0 - (1 - l) * Ht, vy0: -(30 + FH(i, 8) * 75) * (1 - 0.4 * r), a0: FH(i, 9) * 6.28, spin: (FH(i, 11) - 0.5) * 14, kind, sz, gl: FH(i, 12) < 0.12, ar: 0.3 + 0.7 * FH(i, 13), h: Math.round(((1 - l) * 0.3 + FH(i, 15) * 0.12) * 10) / 10, dk: Math.round((0.04 + l * 0.12 + FH(i, 16) * 0.12) * 20) / 20 });
  }
  L.sort((a, b) => a.l - b.l); return (_fl[key] = L);
}
function tunnelBand(u, F, hole, x1) {   // a clean tunnel: dark band with lit edges, drawn under the displaced parts
  const cx = Math.round(Math.max(0, cutX(u, F, hole))); if (cx > x1) return; const y0 = Math.round(hole.hy - hole.hh), y1 = Math.round(hole.hy + hole.hh);
  rect(cx, y0, x1 - cx, y1 - y0, mix(C.deep, C.ink, 0.55)); rect(cx, y0, x1 - cx, 1, C.ice); rect(cx, y0 + 1, x1 - cx, 1, C.steel_l); rect(cx, y1 - 1, x1 - cx, 1, C.steel); rect(cx, y1, x1 - cx, 1, C.ink);
  for (let x = cx + 3; x < x1; x += 9) pset(x, Math.round(hole.hy + (hash(x, 3, 3) - 0.5) * 8), C.glow_d);
}
function floodDraw(t, F, pass) {
  const f = normFlood(F.flood); if (!f) return;
  const u = t - f.t, hole = fxHole(F), dir = f.dir || 1;
  if (f.behind) return floodWall(t, F, pass, u, hole, f);
  if (u < 0) return;
  const Gr = 140, L = floodParts(F, f), w = f.w || 70, G0 = f.gy != null ? f.gy : 246;
  if (pass === 0 && hole) tunnelBand(u, F, hole, Math.min(216, Math.round(f.x + w * 0.9)));
  for (const p of L) {
    if ((pass === 0) === (p.l >= 0.6)) continue;
    const a = u - p.tau; if (a < 0) continue;
    const dsc = p.vy0 * p.vy0 + 2 * Gr * (p.yL - p.sy), aL = dsc > 0 ? (-p.vy0 + Math.sqrt(dsc)) / Gr : 0;
    let x = p.sx + p.side * dir * p.D * (1 - Math.exp(-a * 2.2)), y;
    if (a < aL) y = p.sy + p.vy0 * a + 0.5 * Gr * a * a; else { const b = a - aL; y = p.yL - Math.abs(Math.sin(b * 9)) * 3 * Math.exp(-b * 5); }
    const ang = p.a0 + p.spin * Math.min(a, aL + 0.3);
    if (hole) { const cx = cutX(u, F, hole); if (x > cx) { const dy = y - hole.hy, ad = Math.abs(dy); if (ad < hole.hh + 3) { const ramp = fxStep((x - cx) / 40), sg = (dy === 0 ? (p.a0 > 3 ? 1 : -1) : Math.sign(dy)); y += sg * ((hole.hh + 4 - ad) * ramp + 5 * Math.sin(Math.PI * Math.min(1, ramp)) * ramp); } } }
    bit(x, y, p.sz, ang, p.kind, fpal(p.h, p.dk), p.gl && a > aL, p.ar);
  }
  if (pass === 1) {
    if (u < 0.3) { const k = u / 0.3; sglow(f.x, f.y, 14 + 12 * k, C.glow, 0.5 * (1 - k)); if (u < 0.14) disc(Math.round(f.x), Math.round(f.y), Math.round(6 - u * 25), mix(C.white, C.glow, 0.3)); }
    const xf = f.x + dir * w * (1 - Math.exp(-2.2 * Math.max(0, u - 0.1))), fade = cl01(1.1 - (u - 1.5) / 3.5);
    for (let j = 0; j < 7; j++) { const cx = xf - dir * j * 5 + Math.sin(j * 2.1) * 2, rr = (4 + (j % 3) * 2) * (0.4 + 0.6 * fade) - j * 0.2, cy = G0 - 6 - (j % 4) * 2 - Math.min(10, u * 4) * (j / 7); if (rr >= 1.5) spuff(cx, cy, rr, 1); }
    for (let j = 0; j < 6; j++) { const a2 = u - j * 0.12; if (a2 < 0) continue; const cy = f.y - a2 * 14 + 4, cx = f.x + Math.sin(j * 2.3 + a2) * 3, rr = (4 + Math.min(a2 * 3, 6)) * cl01(1 - (u - 2) / 3); if (rr >= 1.5) spuff(cx, cy, rr, 1); }
    if (hole) { const cx = cutX(u, F, hole); if (cx < 240) for (let x = Math.max(0, Math.round(cx)); x < Math.min(216, f.x + w * 0.9); x += 2) { const ph = hash(x, Math.floor(u * 12), 3); if (ph > 0.55 && (u - hole.t) < 1.2) pset(x, hole.hy + Math.round((ph - 0.77) * 10), ph > 0.8 ? C.white : C.glow); } }
    if (!(window.PARAMS && (PARAMS.who || PARAMS.liyao || PARAMS.depth))) { g.save(); g.beginPath(); g.rect(0, 250, PW, PH - 250); g.clip(); g.drawImage(cacheLayer("gv_near", graveyardNear), 0, 0); g.restore(); }   // the flood stays behind the foreground heap/slab
  }
}
function floodWall(t, F, pass, u, hole, f) {
  const W0 = 216, ytop = (x, tt) => f.y - 44 + 5 * Math.sin(x * 0.05 + tt * 0.8) + 3 * Math.sin(x * 0.13 - tt * 1.4), bot = f.gy != null ? f.gy : 262, base = mix(C.dusk, C.steel, 0.35);
  if (pass !== 0) return;
  const cx = hole ? cutX(u, F, hole) : 9999;
  for (let x = 0; x < W0; x++) { const yt = Math.round(ytop(x, t)); if (hole && x > cx) { rect(x, yt, 1, Math.max(0, hole.hy - hole.hh - yt), base); rect(x, hole.hy + hole.hh, 1, bot - hole.hy - hole.hh, base); } else rect(x, yt, 1, bot - yt, base); }
  if (hole) tunnelBand(u, F, hole, 216);
  const M = 1500, items = [];
  for (let i = 0; i < M; i++) { const d = Math.pow(FH(i, 3), 0.9), sp = 22 + (1 - d) * 10, bx = ((FH(i, 1) * (W0 + 40) + t * sp) % (W0 + 40)) - 20; items.push({ i, d, bx }); }
  items.sort((a, b) => a.d - b.d);
  for (const q of items) {
    const i = q.i, x = q.bx, yt = ytop(x, t), big = FH(i, 14) < 0.05, y = yt + 2 + q.d * (bot - yt - 6), sz = big ? 14 + FH(i, 7) * 8 : Math.max(4, 12 - q.d * 6) * (0.6 + 0.8 * FH(i, 7));
    const kind = big ? [7, 7, 3, 1][i % 4] : KINDS[Math.floor(FH(i, 10) * KINDS.length)], ang = FH(i, 9) * 6.28 + t * (FH(i, 11) - 0.5) * 1.5;
    let yy = y + Math.round(Math.sin(t * 1.5 + i) * 1);
    if (hole && x > cx) { const dy = yy - hole.hy, ad = Math.abs(dy); if (ad < hole.hh + 3) { const ramp = fxStep((x - cx) / 40), sg = dy === 0 ? (i % 2 ? 1 : -1) : Math.sign(dy); yy += sg * ((hole.hh + 4 - ad) * ramp + 5 * Math.sin(Math.PI * Math.min(1, ramp)) * ramp); } }
    bit(x, yy, sz, ang, kind, fpal(Math.round((0.15 + 0.45 * (1 - q.d)) * 10) / 10, Math.round((0.0 + 0.1 * q.d) * 20) / 20), FH(i, 12) < 0.25, 0.3 + 0.7 * FH(i, 13));
  }
  for (let j = 0; j < 14; j++) { const px = ((j * 17 + t * 24) % 250) - 18; spuff(px, ytop(px, t) + 1, 3 + (j % 3), 1); }
  if (hole && cx < 230 && u - hole.t < 1.3) for (let x = Math.max(0, Math.round(cx)); x < 216; x += 2) { const ph = hash(x, Math.floor(u * 12), 3); if (ph > 0.6) pset(x, hole.hy + Math.round((ph - 0.8) * 12), ph > 0.85 ? C.white : C.glow); }
}

// ---------- blast ----------
function blastOne(bx, by, tb, k, o, t) {
  const u = t - tb; if (u < 0) return; bx = Math.round(bx); by = Math.round(by);
  const n = Math.round(10 + 8 * k), pcol = fpal(0.05, 0.3), pc2 = fpal(0.1, 0.18);
  if (u < 0.45) sglow(bx, by - 3, 14 * k + 8, C.glow, 0.7 * (1 - u / 0.45));
  // big dark metal petals flying out in an arc, they fall back and stay
  for (let i = 0; i < n; i++) {
    const ang = -Math.PI / 2 + (FH(i + o.sd, 1) - 0.5) * 2.7, v = (30 + 48 * FH(i + o.sd, 2)) * (0.55 + 0.32 * k), vx = Math.cos(ang) * v, vy = Math.sin(ang) * v, ly = 1 + FH(i + o.sd, 3) * 7, G = 110;
    const ul = (-vy + Math.sqrt(vy * vy + 2 * G * ly)) / G, uu = Math.min(u, ul), x = bx + vx * uu, y = by + vy * uu + 0.5 * G * uu * uu, big = i % 3 === 0;
    bit(x, y, (big ? 8 + k * 3 : 4 + k) * (0.7 + 0.5 * FH(i + o.sd, 4)), FH(i + o.sd, 5) * 6.28 + uu * 7 * (FH(i + o.sd, 6) - 0.5), [0, 3, 7, 5, 0, 1][Math.floor(FH(i + o.sd, 7) * 6)], big ? pcol : pc2, false, 0.4 + 0.5 * FH(i + o.sd, 8));
  }
  // stepped smoke column: dark at the foot, lighter above
  const np = Math.round(14 * k + 8), Hc0 = 26 + 14 * k;
  for (let j = 0; j < np; j++) {
    const a = u - (0.08 + j * 0.16 / (0.6 + 0.4 * k)); if (a < 0) continue;
    const Lf = 9 + FH(j + o.sd, 8) * 4, hf = FH(j + o.sd, 2), hh = Hc0 * (0.6 + 0.7 * hf) * (1 - Math.exp(-a * 0.5)), x = bx + (FH(j + o.sd, 9) - 0.5) * (6 + 6 * k) + Math.sin(j * 2.3 + a * 0.35) * 2 * (1 + a * 0.3) * k + a * 0.8, y = by - 2 - hh;
    const grow = Math.min(5 + 7 * k, (2 + k * 1.2) + a * (0.9 + 0.3 * k)) * (0.65 + 0.7 * FH(j + o.sd, 11)), fade = a > Lf - 3 ? Math.max(0, (Lf - a) / 3) : 1, r = grow * (0.5 + 0.5 * fade);
    if (r >= 1.5) spuff(x, y, r, hh / Hc0 > 0.75 ? 2 : (hh / Hc0 > 0.35 ? 1 : 0));
  }
  // core flash, pixel-locked for 3 frames, afterglow core, and a shockwave ring racing across the junk
  if (u < 3 / 12) {
    const fr = Math.floor(u * 12), R = [Math.round(10 * k + 5), Math.round(7 * k + 4), Math.round(4 * k + 3)][fr];
    disc(bx, by - 2, Math.round(R * 1.6) + 1, fr < 2 ? C.glow : C.glow_d); disc(bx, by - 2, R + 1, mix(C.white, C.glow, 0.25)); disc(bx, by - 2, R, C.white);
    if (fr < 2) for (const [dx, dy] of [[1, 0], [-1, 0], [0, -1], [1, -1], [-1, -1], [1, 0.4], [-1, 0.4]]) line(bx, by - 2, bx + dx * (R * 2.4 + 6), by - 2 + dy * (R * 2.4 + 6), C.white, 2);
  } else if (u < 0.75) { const f = (u - 0.25) / 0.5, R = Math.round(6 * k * (1 - f)); if (R >= 1) { disc(bx, by - 2, R + 2, C.glow_d); disc(bx, by - 2, R + 1, C.glow); disc(bx, by - 2, R, mix(C.white, C.glow, 0.4)); } }
  if (o.ring !== false && u > 0.05 && u < 0.9) {
    const f = (u - 0.05) / 0.85, rx = Math.min(112, 6 + 64 * k * (1 - (1 - f) * (1 - f))), ry = Math.max(2, rx * 0.2), c1 = f < 0.4 ? C.white : (f < 0.7 ? C.ice : C.glow_d), c2 = f < 0.5 ? C.glow : C.violet_d;
    for (let q = 0; q < 6.2832; q += 1 / Math.max(6, rx)) { const px = Math.round(bx + Math.cos(q) * rx), py = Math.round(by + 4 + Math.sin(q) * ry); pset(px, py, c1); pset(px, py + 1, c2); if (f < 0.5 && Math.sin(q) > 0) pset(px, py + 2, C.violet_d); }
  }
}
function blastDraw(t, F) {
  let B = F.blast; if (!B) return; if (B.x == null) B = Object.assign({}, B, B.at === "far" ? { x: 150, y: 197, far: true } : { x: 48, y: 201 });

  const k = B.far ? 0.45 : [0, 1.0, 1.7, 2.4][B.size || 1] || 1;
  if (B.crack) {
    const a = (t - (B.t - 0.6)) / 0.6;
    if (a > 0 && t < B.t + 0.05) { const len = Math.round(18 * k * Math.min(1, a)); for (let i = 0; i <= len; i++) { const x = B.x - 9 * k + i, y = B.y - 3 + Math.round(Math.sin(i * 0.9) * 1.5 + (i % 7 === 3 ? 1 : 0)); pset(x, y, i > len - 3 ? C.white : C.glow); pset(x, y + 1, C.glow_d); } sglow(B.x, B.y - 3, 10 * k, C.glow, 0.5 * Math.min(1, a)); }
  }
  if (B.chain === "horizon") {   // a wide chain of blasts along the horizon: small columns of fire and smoke, one after another
    ((window.PARAMS && PARAMS.depth && PARAMS.depth.spot === "canyon") ? [56, 72, 88, 104, 120, 136, 152, 166] : [16, 44, 72, 100, 128, 156, 184, 206]).forEach((x, i) => { const order = [0, 4, 2, 6, 1, 5, 3, 7][i]; blastOne(x, 203 + (i % 2) * 2, B.t + order * 0.28, 0.75 * (B.size || 1) * (0.8 + 0.4 * FH(i, 77)), { sd: i * 40, ring: false }, t); });
  } else if (B.chain) {
    [[-20, 1, 0, 0.8], [0, 0, 0.15, 1.2], [20, 2, 0.3, 0.9]].forEach(([dx, sd, dt, kk], i) => blastOne(B.x + dx, B.y + (i === 1 ? -2 : 1), B.t + dt, kk * (B.size === 3 ? 1.15 : 1), { sd: sd * 50 }, t));
    const u = t - B.t - 0.1; if (u > 0) { const pc = fpal(0.05, 0.3); for (let i = 0; i < 30; i++) { const x0 = B.x - 32 + FH(i, 31) * 64, y0 = B.y + FH(i, 32) * 14 - 4, vy = -(18 + FH(i, 33) * 44), G = 100, ul = (-vy + Math.sqrt(vy * vy + 2 * G * (4 + FH(i, 34) * 6))) / G, uu = Math.min(u, ul);
      bit(x0 + (FH(i, 35) - 0.5) * 30 * uu, y0 + vy * uu + 0.5 * G * uu * uu, 5 + FH(i, 36) * 8, FH(i, 37) * 6.28 + uu * 3 * (FH(i, 38) - 0.5), [0, 3, 7, 5, 1][Math.floor(FH(i, 39) * 5)], pc, false, 0.4 + 0.5 * FH(i, 40)); }
      for (let j = 0; j < 8; j++) { const a = u - j * 0.12; if (a < 0) continue; const r = (6 + Math.min(a, 4)) * cl01(1 - (a - 6) / 4); if (r >= 1.5) spuff(B.x - 24 + j * 7, B.y - 4 - Math.min(a, 3) * 8, r, j % 3); } }
  } else blastOne(B.x, B.y, B.t, k, { sd: 0 }, t);
}

// ---------- west dust ----------
function gradRect(x, y, w, h, stops, horiz) { const gr = horiz ? g.createLinearGradient(x, 0, x + w, 0) : g.createLinearGradient(0, y, 0, y + h); stops.forEach(([o, c, al]) => gr.addColorStop(o, rgba(c, al))); g.fillStyle = gr; g.fillRect(x, y, w, h); }
function westDustDraw(t, F) {
  const D = F.westDust; if (!D) return; const A = D.a == null ? 0.7 : D.a, gw = 0.6 + 0.4 * cl01(t / 4), S = A * gw;
  const dust = mix(C.steel_l, C.violet, 0.38), core = mix(C.steel, C.violet_d, 0.5), W = 70 + 60 * S, TOP = 206 - (40 + 50 * S);
  // soft wall rising from behind the western ridge: it fades by itself on every side (no rectangle, no stripes)
  const lay = layer("westdust", () => {
    for (let i = 0; i < 11; i++) {
      const fr = ((FH(i, 1) + t * (0.5 + FH(i, 2)) / 140) % 1 + 1) % 1, cx = -10 + FH(i, 3) * W * 0.9 + Math.sin(t * 0.3 + i) * 3, cy = 206 - FH(i, 4) * (206 - TOP) * 0.8, r = (22 + FH(i, 5) * 30) * (0.6 + 0.5 * S);
      const gr = g.createRadialGradient(cx, cy, 1, cx, cy, r); gr.addColorStop(0, rgba(i % 3 ? core : dust, 0.55 * (0.5 + S))); gr.addColorStop(0.55, rgba(core, 0.28 * (0.5 + S))); gr.addColorStop(1, rgba(core, 0)); g.fillStyle = gr; g.fillRect(cx - r, cy - r, r * 2, r * 2);
    }
    g.globalCompositeOperation = "destination-in"; const m = g.createLinearGradient(0, 0, W + 20, 0); m.addColorStop(0, "rgba(0,0,0,1)"); m.addColorStop(0.6, "rgba(0,0,0,0.9)"); m.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = m; g.fillRect(0, 0, PW, PH);
    const v = g.createLinearGradient(0, TOP - 10, 0, 212); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(0.35, "rgba(0,0,0,1)"); v.addColorStop(0.8, "rgba(0,0,0,1)"); v.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = v; g.fillRect(0, 0, PW, PH); g.globalCompositeOperation = "source-over";
  });
  g.drawImage(lay, 0, 0);
  // a pale lit haze at the foot where the men stand, so their silhouettes read
  gradRect(0, 190, 100, 26, [[0, HZ, 0], [0.6, mix(HZ, C.ice, 0.2), 0.45 * (0.4 + S)], [1, HZ, 0]], false);
  // the gang on the western ridge: dark silhouettes 16-20 px tall (men with spades and rods), a lamp on every head
  const mound = 216; if (D.men !== false) for (let x = 0; x < 78 + 20 * S; x++) { const y = mound - 2 + Math.round(1.5 * Math.sin(x * 0.4) + 2 * hash(x >> 1, 5, 1)); rect(x, y, 1, 5, mix(C.deep, C.ink, 0.4)); if (hash(x, 6, 1) > 0.8) pset(x, y, C.steel); }
  const men = [[6, 0], [14, 2], [22, 1], [31, 0], [39, 2], [48, 1], [56, 0], [64, 2], [72, 1]];
  if (D.men !== false) men.forEach(([x0, k], i) => {
    if (x0 > 60 + 20 * S) return; const h = 16 + (i % 3) * 2, x = Math.round(x0 + t * 1.2), y = 214 + (k === 1 ? 1 : 0) - (k === 2 ? 1 : 0), bob = Math.round(Math.abs(Math.sin(t * 4 + i * 2)));
    const body = C.ink, sw = Math.round(Math.sin(t * 4 + i * 2) * 1.5);
    rect(x - 1, y - h - bob, 3, 3, body); rect(x - 2, y - h + 3 - bob, 5, Math.round(h * 0.4), body);                 // head, shoulders and torso
    rect(x - 1 + sw, y - Math.round(h * 0.4), 2, Math.round(h * 0.4), body); rect(x + 1 - sw, y - Math.round(h * 0.4), 2, Math.round(h * 0.4), body);   // legs
    rect(x - 3, y - h + 5 - bob, 1, Math.round(h * 0.3), body);                                                       // an arm
    rect(x + 4, y - h + 3 - bob, 1, 6, C.steel); rect(x + 3, y - h - bob, 1, 3, C.steel); pset(x + 3, y - h + 4 - bob, C.steel_l);     // moon rim on the right edge
    if (i % 2) { line(x + 4, y - Math.round(h * 0.55), x + 6, y - h - 4, body, 1); line(x + 4, y - Math.round(h * 0.55), x + 6, y - h - 4, C.steel, 1); } else { line(x + 5, y - 3, x + 5, y - h - 5, body, 1); rect(x + 4, y - h - 8, 3, 3, body); pset(x + 6, y - h - 8, C.steel_l); }   // rod / spade
    if (D.lights) { const on = Math.sin(t * 2.3 + i * 1.7) > -0.8; if (on) { const lx = x + 1, ly = y - h + 1 - bob; rect(lx, ly, 2, 1, C.white); pset(lx + 1, ly - 1, C.white); rect(lx + 2, ly, 7, 1, C.glow); rect(lx + 3, ly + 1, 5, 1, C.glow_d); } }
  });
  if (D.lights) [[20, 204], [46, 205], [74, 204], [96, 205]].forEach(([x, y], i) => { if (x > 70 + 40 * S) return; const xx = Math.round(x + t * 1.5), on = Math.sin(t * 1.9 + i * 2.3) > -0.7; if (!on) return; rect(xx - 1, y - 1, 3, 3, C.ink); rect(xx, y, 2, 2, C.white); rect(xx - 3, y, 8, 1, C.glow); rect(xx + 3, y + 1, 7, 1, C.glow_d); });   // far vehicle lamps in the dust
}

// ---------- cpu: a fist-sized crystal processor ----------
function cpuDraw(t, F) {
  const Q = F.cpu; if (!Q) return;
  const hd = (who, dx, dy) => { const h = FXH[who]; return h ? [h[0] + dx, h[1] + dy] : null; };
  let p, held = true;
  if (Q.x != null) p = [Q.x, Q.y];
  else if (Q.at === "between") { const a = hd("liyao", 1, -4) || [80, 212], b = hd(Q.to || "leung", 0, -4) || [140, 214], k = fxStep((t - (Q.t0 || 0)) / Math.max(0.2, (Q.t1 || 0.9) - (Q.t0 || 0))); p = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - Math.sin(Math.PI * k) * 12]; held = k >= 1; }
  else p = hd(Q.at, 0, -5) || (Q.at === "leung" ? [140, 214] : [80, 212]);
  const w = 12, h = 10, x = Math.round(p[0]), y = Math.round(p[1]) - (held ? 2 : 0), x0 = x - 6, y0 = y - 5;
  const body = mix(C.violet_d, C.glow, 0.18), edge = mix(C.ice, C.glow, 0.3);
  rect(x0 - 1, y0 - 1, w + 2, h + 2, C.ink); poly([[x0, y0 + 2], [x0 + 2, y0], [x0 + w - 3, y0], [x0 + w - 1, y0 + 2], [x0 + w - 1, y0 + h - 1], [x0, y0 + h - 1]], body);
  rect(x0, y0, w - 2, 1, edge); rect(x0, y0 + 1, 1, h - 2, edge); rect(x0 + w - 1, y0 + 2, 1, h - 3, C.glow_d); rect(x0 + 1, y0 + h - 2, w - 2, 1, mix(C.violet_d, C.deep, 0.5));   // lit rim top-left, shaded bottom-right
  rect(x0 + 3, y0 + 3, 6, 5, C.ink); rect(x0 + 4, y0 + 4, 4, 3, mix(C.glow_d, C.violet_d, 0.4)); rect(x0 + 5, y0 + 5, 2, 1, C.white); pset(x0 + 4, y0 + 5, C.glow); pset(x0 + 7, y0 + 5, C.glow); pset(x0 + 5, y0 + 4, C.glow); pset(x0 + 6, y0 + 6, C.glow);   // the bright core
  for (let i = 0; i < 4; i++) { pset(x0 + 2 + i * 3, y0 + h, C.steel_l); pset(x0 + 2 + i * 3, y0 + h + 1, C.ink); }   // pins
  rect(x0 + w - 4, y0 + 1, 3, 2, C.ink); pset(x0 + w - 5, y0 + 2, C.ink);   // scorched corner
  if (held) { for (const a of [2, 5, 8]) { rect(x0 + a, y0 + h + 1, 2, 3, C.ink); rect(x0 + a, y0 + h + 1, 2, 2, C.skin); } rect(x0 - 2, y0 + 5, 2, 3, C.ink); rect(x0 - 2, y0 + 5, 1, 2, C.skin); }   // only the fingertips and thumb touch the edge
  if (Q.glint) { const ph = (t % 1.2); if (ph > 0.3 && ph < 0.3 + 3 / 12) { const s = Math.floor((ph - 0.3) * 12), sz = [1, 3, 2][s]; for (let i = -sz; i <= sz; i++) { pset(x0 + 3 + i, y0 + 1, i ? C.glow : C.white); pset(x0 + 3, y0 + 1 + i, i ? C.glow : C.white); } } }
}

// ---------- debris, rain, collapse, bubbles (placed by depth: junk size grows with (y - 206)/42, horizon 206) ----------
const dpt = (y) => Math.max(0, y - 206) / 42;
function debrisDraw(t, F) {
  if (F.debrisT == null) return; const u = t - F.debrisT, pc = fpal(0.05, 0.12);
  for (let i = 0; i < 7; i++) {
    const a = u - i * 0.13; const x = 24 + FH(i, 1) * 168, gy = 214 + FH(i, 2) * 26; if (a < 0) continue;
    const fall = Math.sqrt(2 * (gy + 20) / 160), b = a - fall, sz = 3 + 9 * dpt(gy) * (0.7 + 0.6 * FH(i, 4)); let y; if (b < 0) y = gy - ((fall - a) * (fall - a) * 80); else y = gy - Math.abs(Math.sin(b * 8)) * 7 * Math.exp(-b * 3.2) * (0.4 + dpt(gy));
    if (b >= 0 && b < 0.6) { const k = b / 0.6; spuff(x - 2, gy - 2, (1.5 + k * 3) * (0.5 + dpt(gy)), 1); spuff(x + 3, gy - 1, (1 + k * 3) * (0.5 + dpt(gy)), 1); }
    bit(x, y, sz, FH(i, 5) * 6.28 + Math.min(a, fall) * 5, [0, 3, 7, 5, 1][i % 5], pc, false, 0.5);
  }
}
function rainDraw(t, F) {   // junk falling out of the ships' bellies and landing at different depths
  const R = F.rain; if (!R) return; const low = window.PARAMS && PARAMS.ships === "low", ships = R.ships || [[40, 102, 60], [114, 76, 45], [86, 127, 26]], pc = fpal(0.1, 0.1);
  ships.forEach(([sx, sy, w], si) => {
    const by = sy + w * 0.3 + 6 + (low ? 45 : 0), n = Math.round(4 + w / 10);
    for (let k = 0; k < n; k++) {
      const h = FH(si * 31 + k, 61), per = 2.0 + FH(si * 31 + k, 62) * 1.6, ph = (((t + h * 9) / per) % 1 + 1) % 1, x0 = sx + (FH(si * 31 + k, 63) - 0.5) * w * 0.6, yL = 212 + FH(si * 31 + k, 64) * 32, xL = x0 + (FH(si * 31 + k, 65) - 0.5) * 26;
      const e = ph * ph, y = by + (yL - by) * e, x = x0 + (xL - x0) * ph, sz = (2.5 + 7 * dpt(yL)) * (0.5 + 0.5 * ph);
      if (ph < 0.94) { pset(Math.round(x), Math.round(y) - 3, C.steel); pset(Math.round(x), Math.round(y) - 5, C.steel_l); bit(x, y, sz, h * 6.28 + ph * 9, [0, 3, 1, 5, 6][k % 5], pc, false, 0.5); }
      else spuff(xL, yL - 1, (1.5 + (ph - 0.94) * 40) * (0.5 + dpt(yL)), 1);
    }
  });
}
function _collapseStart(F) { return F.collapseT == null ? 1e9 : F.collapseT; }
function bubblesDraw(t, F) {   // swamp water only (the lake spot): small bubbles that burst into a ring at the surface
  if (F.collapseT == null || !(window.PARAMS && PARAMS.depth && PARAMS.depth.spot === "lake")) return;
  [[44, 219], [70, 224], [150, 221], [176, 227]].forEach(([x, y], i) => {
    const u = t - (F.collapseT + (x - 20) / 170 * 1.4 - 0.2), per = 2.4, ph = ((t / per + i * 0.37) % 1 + 1) % 1, k0 = 0.6 + dpt(y);
    if (u < 0) { const gr = Math.max(2, Math.round(2 * k0 + (i % 2))), yy = y - Math.round(ph * 3); ell(x, y, 4 + Math.round(ph * 2), 1, mix(C.violet, C.violet_d, 0.5)); disc(x, yy - gr, gr + 1, C.ink); disc(x, yy - gr, gr, mix(C.violet, C.violet_d, 0.4)); pset(x - 1, yy - gr - 1, C.ice); }
    else if (u < 0.5) { const k = u / 0.5, rx = Math.round((3 + k * 7) * k0), ry = Math.max(1, Math.round((1 + k * 2) * k0)); ell(x, y, rx, ry, mix(C.ice, C.violet, k)); ell(x, y, Math.max(0, rx - 1), Math.max(0, ry - 1), mix(C.violet_d, C.swamp_d, 0.3)); if (k < 0.8) { pset(x - 3, y - 2 - Math.round(k * 5), C.ice); pset(x + 3, y - 3 - Math.round(k * 5), C.glow); } }
  });
}
function collapseDraw(t, F) {   // heaps slump chunk by chunk, left to right, behind the running figure; sizes by depth
  if (F.collapseT == null) return; const pc = fpal(0.0, 0.14);
  for (let c = 0; c < 8; c++) {
    const cx = 28 + c * 22, a = t - (F.collapseT + c * 0.2 - 0.3); if (a < 0) continue; const top = 214 + (c % 3) * 7, k = 0.5 + dpt(top);
    for (let j = 0; j < 8; j++) { const n = c * 8 + j, bx = cx + (FH(n, 1) - 0.5) * 18, by = top + FH(n, 2) * 6, e = fxStep(a / (0.9 + FH(n, 3) * 0.5)), dx = (FH(n, 4) - 0.3) * 14, dy = (5 + FH(n, 5) * 9) * k;
      bit(bx + dx * e, by + dy * e + (a > 0.9 ? Math.abs(Math.sin((a - 0.9) * 7)) * -2 * Math.exp(-(a - 0.9) * 4) : 0), (4 + FH(n, 6) * 5) * (0.6 + k), FH(n, 7) * 6.28 + e * 3 * (FH(n, 4) - 0.5), [0, 7, 3, 5, 6][j % 5], pc, false, 0.5); }
    for (let j = 0; j < 3; j++) { const b2 = a - j * 0.12; if (b2 < 0) continue; const n = c * 3 + j, r = (3 + 3 * FH(n, 21) + b2 * 2) * k * cl01(1 - (b2 - 0.8) / 1.6); if (r >= 1.5) spuff(cx + (FH(n, 22) - 0.5) * 22, top - b2 * 5 - FH(n, 23) * 5, r, j % 2); }
  }
}

// ---------- dump dust, leaving ships ----------
const DUT = [[mix(C.steel, C.violet_d, 0.5), mix(C.steel_l, C.violet, 0.35), mix(HZ, C.ice, 0.3)]];
function dustDraw(t, F) {
  const D = F.dust; if (!D) return; const u = t - (D.t || 0), A = D.clear ? 1 - fxStep(u / 2.5) : 1;
  for (let i = 0; i < 26; i++) { const x = ((FH(i, 1) * 280 + t * (3 + FH(i, 2) * 4)) % 280) - 30, y = 150 + FH(i, 3) * 110 - u * 4 * FH(i, 4), rx = Math.round((14 + FH(i, 5) * 16) * A), ry = Math.round((6 + FH(i, 6) * 7) * A);
    if (rx >= 3 && ry >= 2) { ell(Math.round(x), Math.round(y), rx, ry, DUT[0][0]); ell(Math.round(x + 1), Math.round(y - 1), Math.max(1, rx - 3), Math.max(1, ry - 1), DUT[0][1]); if (rx > 12) ell(Math.round(x + 3), Math.round(y - 3), rx - 9, Math.max(1, ry - 3), DUT[0][2]); } }
}
function shipsLeavingDraw(t, F) {
  if (!F.shipsLeaving) return;
  [[40, 102, 60, 0.45, 1, 3, -26, -18], [114, 76, 45, 0.6, 2, 2.2, 6, -26], [86, 127, 26, 0.78, 4, 1.6, 12, -16]].forEach(([x, y, w, hz, sd, sp, dx, dy], i) => {
    const e = fxStep((t - 0.3) / 5.5), turn = fxStep((t - 0.4 - i * 0.3) / 1.2);
    const cv = layer("fxship" + i, () => gship(60 + w, 80, w, hz, t, sd));
    const sx = (1 - 2 * turn), cx = x + t * sp * 0.25 + Math.sin(t * 0.2 + sd) * 1.5 + dx * e, cy = y + Math.round(Math.sin(t * 0.5 + sd) * 1) + dy * e;
    g.imageSmoothingEnabled = false; g.save(); g.translate(Math.round(cx), Math.round(cy)); g.scale(sx, 1); g.drawImage(cv, -(60 + w), -80); g.restore();
  });
}

// ---------- entry points ----------
function fxBack(t, F) {
  F = F || {};
  westDustDraw(t, F); shipsLeavingDraw(t, F); rainDraw(t, F); bubblesDraw(t, F); collapseDraw(t, F); debrisDraw(t, F);
  blastDraw(t, F);
  floodDraw(t, F, 0);
  if (F.sword && F.sword.mode === "cut" && !_hasRide()) swordDraw(t, F.sword, t);
}
function fxFront(t, F) {
  F = F || {};
  floodDraw(t, F, 1); cpuDraw(t, F); dustDraw(t, F);
}
