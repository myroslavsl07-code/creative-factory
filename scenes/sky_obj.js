// sky_obj.js — OBJECTS + RIDER layer of sky.html. skyObj(t, P), skyRider(t, P).  Grid 216x384.
// Modes (P.mode): horizon | rise | glyphs | rain | weave   (see sky.html contract).
// Params read here: ships (count), dir (+-1 mirror of the layout), t0 (drift offset), riseT 0..1 (rise; default t/rdur), rdur (5),
//   pathT 0..1 (weave; default t/pdur), pdur (5), noRider, riderX/riderY (anchor override), junk:false (no falling junk),
//   hatchT: seconds (resolved from words) at which hatches start opening (0.4 s swing, light inside).
//     glyphs: list of up to 3 -> the front hatch ring hatches 0,1,7 open one by one; missing -> the ring stays sealed.
//     rain:   list, one per ship (hatch 0 of ship i); a NEGATIVE value = already open at t=0 (junk already in the air).
//     weave:  hatchT0 (default -1, open from the start; junk pours).
// glyphs P.view: 'ring' (close, glyph ring fills the frame, centre (108,160)) | 'belly' (low, hatches mid-frame, centre (106,150)) | default (106,104).
// glyphs hull centre is (106,104) (P.hullY): pass wc [[106,104]] to sky_bg. Hull centres equal the wave sources of sky_bg (_SKY_MODES.wc): glyphs (108,40); rain (40,70),(112,36),(176,84); weave (178,205),(70,80).
// bigShip(cx, cy, w, o): plump turtle hull, glyph shell in five colours pulsing in waves, belly with a ring of 8 hatches, stubby fins,
//   head + tail, moon rim upper right. o: {low 0..1 belly shown, ryk (hull height factor), open: {k: 0..1}, flip, seed, haze, t}.
//   Far ships reuse gship() of _world.js unchanged.
// Rider: own "ride" pose on the construction of mini() (coat, goggles on the crown, profile head: ONE eye, nose at the front edge)
//   standing on Small Black (black rusted sword, wing-shaped guard); only the sword tilts with the path, the body has real limbs.
const SKC = { cy: "#65d9f5", vi: "#7a8cf0", bl: "#4458b0", ic: "#a9c9e8", ro: "#e0566a" }, SKL = [SKC.cy, SKC.vi, SKC.bl, SKC.ic, SKC.ro];
const _sclamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const _sease = (u) => u * u * (3 - 2 * u);

const _GK = [[[0,0],[1,0],[2,0],[0,1],[2,1],[0,2],[1,2],[2,2]], [[0,1],[1,1],[2,1]], [[1,0],[0,1],[1,1],[2,1],[1,2]], [[0,0],[0,1],[0,2],[1,2],[2,2]], [[0,0],[1,1],[2,2],[2,0]], [[0,0],[1,0],[2,0],[1,1],[1,2]]];
// one glyph (3x3 solid strokes) in colour col at brightness level 0..2; level 2 gets a one-pixel stepped glow
function _glyph(x, y, kind, col, lvl, base) {
  const pts = _GK[kind % 6], k = [0.6, 0.85, 1][lvl];
  if (lvl === 2) { const hl = mix(base, col, 0.26); for (const [dx, dy] of pts) for (const [ex, ey] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) pset(x + dx + ex, y + dy + ey, hl); }
  const c = mix(base, col, k); for (const [dx, dy] of pts) pset(x + dx, y + dy, c);
}
function _hatch(hx, hy, rxh, ryh, o, p, seed) {
  hx = Math.round(hx); hy = Math.round(hy);
  if (o <= 0) {                       // closed round door with a lip and a seam
    ell(hx, hy, rxh + 1, ryh + 1, p.ink); ell(hx, hy, rxh, ryh, p.mid); ell(hx, hy, rxh - 1, Math.max(1, ryh - 1), p.lo);
    ell(hx, hy, Math.max(1, rxh - 2), Math.max(1, ryh - 2), p.dk); rect(hx - rxh + 2, hy, 2 * rxh - 3, 1, p.ink); pset(hx, hy - 1, SKL[seed % 5]);
    return;
  }
  const R = rxh * 1.35, Ry = ryh * 1.5, f = 0.35 + 0.65 * o;
  ell(hx, hy, R + 1, Ry + 1, p.ink); ell(hx, hy, R, Ry, p.mid);                         // the lip / rim of the opening
  ell(hx, hy, R - 1, Ry - 1, p.ink);
  ell(hx, hy, Math.max(1, (R - 2) * f), Math.max(1, (Ry - 2) * f), mix(C.ink, SKC.cy, 0.5 * o));
  ell(hx, hy, Math.max(1, (R - 3) * f * 0.7), Math.max(1, (Ry - 3) * f * 0.7), mix(SKC.ic, "#ffffff", 0.35));
  // the door leaf hangs open at the left edge
  shape([[hx - R - 1, hy - Ry * 0.5], [hx - R - 3 * o - 1, hy + Ry * 0.4 * o], [hx - R * 0.5, hy + Ry + 1], [hx - R + 1, hy + Ry * 0.4]], p.lo, { dark: p.dk, hi: p.mid, edge: p.ink });
}
function _cone(hx, hy, rxh, o) {
  const L = 230 * o;
  glowPoly([[hx - rxh, hy], [hx + rxh, hy], [hx + rxh * 6, hy + L], [hx - rxh * 6, hy + L]], SKC.cy, 0.12 * o, 0);
  glowPoly([[hx - rxh * 0.7, hy], [hx + rxh * 0.7, hy], [hx + rxh * 3.2, hy + L * 0.8], [hx - rxh * 3.2, hy + L * 0.8]], SKC.ic, 0.16 * o, 0);
}

// The garbage ship: a plump turtle. view 0 = from the side (dome + thin underside), 1 = from below (big plastron, dome peeks).
// o: {view, open:{k:0..1}, flip, seed, haze, t, glyphs}. Returns hatch anchors [{x,y,k,open}].
function bigShip(cx, cy, w, o = {}) {
  const hz = o.haze || 0, p = PAL(hz, 0), t = o.t || 0, fl = o.flip ? -1 : 1, sd = o.seed || 0, open = o.open || {}, view = o.view == null ? 0.5 : o.view;
  cx = Math.round(cx); cy = Math.round(cy);
  const rx = Math.round(w * 0.46), hd = Math.round(w * 0.3 * (1 - 0.5 * view)), pry = Math.max(4, Math.round(w * (0.06 + 0.36 * view))), dcy = cy - Math.round(pry * 0.55);
  const vk = 1 - hz * 0.55;
  // tail and flippers (the plastron overlaps their roots)
  shape([[cx - fl * rx * 0.9, cy - 1], [cx - fl * rx * 1.18, cy - pry * 0.2 - 2], [cx - fl * rx * 1.02, cy + pry * 0.35]], p.dk, { dark: p.dd, edge: p.ink });
  const fw = w * 0.13;
  for (const [fx, ph] of [[-0.62, 1], [0.5, 0]]) {
    const bx = cx + fl * rx * fx, by = cy + pry * 0.8, sw = 0;
    shape([[bx - fw * 0.5, by - pry * 0.3], [bx + fw * 0.5, by - pry * 0.3], [bx + fl * fw * (fx < 0 ? -0.5 : 0.8) + sw, by + fw * 0.9], [bx + fl * fw * (fx < 0 ? -0.9 : 0.3) + sw, by + fw * 0.8]], p.lo, { dark: p.dk, hi: p.mid, edge: p.ink });
  }
  // head at the front edge: snout at the tip, nostril, eye in a socket
  const hs = w * 0.12, hx = cx + fl * rx * 0.98, hy = cy + pry * 0.05;
  shape([[hx - fl * hs * 0.9, hy - hs * 0.9], [hx + fl * hs * 0.6, hy - hs * 0.85], [hx + fl * hs * 1.35, hy - hs * 0.2], [hx + fl * hs * 1.35, hy + hs * 0.3], [hx + fl * hs * 0.6, hy + hs * 0.85], [hx - fl * hs * 0.9, hy + hs * 0.9]], p.mid, { dark: p.lo, hi: p.ice, edge: p.ink });
  rect(hx + fl * hs * 0.4 - 1, hy - hs * 0.4, 3, 3, p.ink); pset(hx + fl * hs * 0.4, hy - hs * 0.4 + 1, p.gl); pset(hx + fl * hs * 1.2, hy - hs * 0.05, p.ink);
  rect(hx - fl * hs * 0.1, hy + hs * 0.35, Math.max(2, hs * 1.2), 1, p.ink);          // jaw line
  // carapace dome with scute seams
  if (hd > 3) {
    const dome = (kx, ky, sh) => { const q = []; for (let a = 180; a <= 360; a += 6) q.push([cx + sh + Math.cos(a * Math.PI / 180) * rx * kx, dcy + Math.sin(a * Math.PI / 180) * hd * ky]); return q; };
    shape(dome(0.98, 1, 0), p.lo, { dark: p.dk, hi: p.mid, edge: p.ink });
    shape(dome(0.8, 0.8, rx * 0.1), mix(p.lo, p.mid, 0.4), { dark: p.lo, edge: mix(p.lo, p.mid, 0.4) });
    const sm = mix(p.dk, p.ink, 0.45);
    for (let i = -3; i <= 3; i++) { const u = i / 3.4; line(cx + u * rx * 0.98, dcy - 1, cx + u * rx * 0.7, dcy - hd * Math.sqrt(1 - u * u) * 0.97, sm, 1); }
    for (const r of [0.42, 0.74]) { let px0 = null; for (let a = 184; a <= 356; a += 5) { const x = cx + Math.cos(a * Math.PI / 180) * rx * 0.98 * r * 1.15, y = dcy + Math.sin(a * Math.PI / 180) * hd * r; if (px0) line(px0[0], px0[1], x, y, sm, 1); px0 = [x, y]; } }
    // glyphs on the scutes
    const sp = w > 110 ? 5 : 4;
    for (let y = dcy - hd + 3, row = 0; y < dcy - 3; y += sp, row++) for (let x = cx - rx + 4 + (row & 1) * 2; x < cx + rx - 4; x += sp) {
      const a = (x - cx) / (rx * 0.9), b = (y - dcy) / (hd * 0.88); if (a * a + b * b > 1) continue;
      const pid = Math.floor((x - cx + 300) / 17) + Math.floor((y - cy + 300) / 11) * 40 + sd * 5, hp = hash(pid, 3, 7), c = hash(x, y, sd);
      const ci = c > 0.78 ? Math.floor(c * 90) % 5 : Math.floor(hp * 5);
      const lv = Math.floor(_sclamp(0.5 + 0.55 * Math.sin(Math.hypot(x - cx, (y - dcy) * 1.5) * 0.1 - t * 1.6 + hp * 2.5)) * 2.99);
      if (hp < 0.1) continue; _glyph(x, y, Math.floor(c * 17) % 6, SKL[ci], hz > 0.3 ? Math.min(lv, 1) : lv, p.lo);
    }
  }
  // plastron (underside)
  ell(cx, cy, rx + 1, pry + 1, p.ink); ell(cx, cy, rx, pry, p.dk); ell(cx + 1, cy + 1, rx - 2, pry - 2, mix(p.dk, p.lo, 0.35));
  const gAnn = pry >= 14;
  if (gAnn) {                          // glyph ring band + plate seams
    ell(cx, cy, Math.round(rx * 0.8), Math.round(pry * 0.8), mix(p.dd, p.ink, 0.2)); ell(cx, cy, Math.round(rx * 0.76), Math.round(pry * 0.76), p.dd);
    for (let k = 0; k < 8; k++) { const a = Math.PI / 8 + k * Math.PI / 4; line(cx + Math.cos(a) * rx * 0.22, cy + Math.sin(a) * pry * 0.22, cx + Math.cos(a) * rx * 0.76, cy + Math.sin(a) * pry * 0.76, mix(p.dd, p.dk, 0.7), 1); }
    ell(cx, cy, Math.round(rx * 0.24), Math.round(pry * 0.24), p.dk); ell(cx, cy, Math.round(rx * 0.18), Math.round(pry * 0.18), p.dd);
    const sp = w > 110 ? 5 : 4;
    for (let y = cy - pry + 3, row = 0; y < cy + pry - 3; y += sp, row++) for (let x = cx - rx + 4 + (row & 1) * 2; x < cx + rx - 4; x += sp) {
      const a = (x - cx) / (rx * 0.93), b = (y - cy) / (pry * 0.92), d0 = a * a + b * b; if (d0 > 1) continue;
      const a2 = (x - cx) / (rx * 0.82), b2 = (y - cy) / (pry * 0.82); if (a2 * a2 + b2 * b2 < 1) continue;
      const ang = Math.atan2(y - cy, x - cx), pid = Math.floor((ang + 3.2) * 3) + sd * 5, hp = hash(pid, 5, 9), c = hash(x, y, sd + 3);
      const ci = c > 0.78 ? Math.floor(c * 90) % 5 : Math.floor(hp * 5);
      const lv = Math.floor(_sclamp(0.5 + 0.55 * Math.sin(Math.hypot(x - cx, (y - cy) * 1.2) * 0.1 - t * 1.6 + hp * 2.5)) * 2.99);
      _glyph(x, y, Math.floor(c * 17) % 6, SKL[ci], hz > 0.3 ? Math.min(lv, 1) : lv, p.dk);
    }
  } else {                              // thin underside seen from the side: lit window dots along the lower edge
    for (let x = -Math.floor(rx * 0.85); x <= rx * 0.85; x += 3) pset(cx + x, cy + Math.round(Math.sqrt(1 - Math.pow(x / rx, 2)) * pry * 0.7), hash(x + sd * 31, Math.floor(t * 0.5), 3) > 0.15 ? p.gl : p.gd);
  }
  // hatches: round doors on the plastron (front one = k 0)
  const hp2 = [], rh = Math.max(3, Math.round(w * 0.034 * (o.hk || 1))), ryh = Math.max(2, Math.round(rh * (0.45 + 0.35 * view)));
  const ring = gAnn ? 0.55 : 0.0;
  for (let k = 0; k < 8; k++) {
    const a = Math.PI / 2 + k * Math.PI / 4;
    const x = gAnn ? cx + Math.cos(a) * rx * ring : cx + Math.cos(a) * rx * 0.62, y = gAnn ? cy + Math.sin(a) * pry * ring : cy + pry * 0.35 + Math.sin(a) * pry * 0.12;
    hp2.push({ x, y, k, rh });
  }
  const show = gAnn ? hp2 : hp2.filter((q) => Math.sin(Math.PI / 2 + q.k * Math.PI / 4) > 0.2 || q.k === 0);
  show.sort((a, b) => a.y - b.y).forEach((q) => { const op = open[q.k] || 0; _hatch(q.x, q.y, op > 0 ? Math.round(rh * 1.2) : rh, op > 0 ? Math.round(ryh * 1.2) : ryh, op, p, q.k + sd); q.open = op; });
  // moon rim on the dome (upper right), violet bounce on the plastron edge (lower left)
  if (hd > 3) for (let a = 245; a <= 335; a += 3) { const x = cx + Math.cos(a * Math.PI / 180) * (rx * 0.98 - 0.5), y = dcy + Math.sin(a * Math.PI / 180) * (hd - 0.5); if (Math.pow((x - cx) / rx, 2) + Math.pow((y - cy) / pry, 2) > 1) pset(x, y, mix(p.ice, p.hi, 0.4)); }
  for (let a = 95; a <= 170; a += 4) pset(cx + Math.cos(a * Math.PI / 180) * (rx - 0.5), cy + Math.sin(a * Math.PI / 180) * (pry - 0.5), mix(p.lo, C.violet, 0.6));
  for (let a = 0; a <= 70; a += 4) pset(cx + Math.cos(a * Math.PI / 180) * (rx - 0.5), cy + Math.sin(a * Math.PI / 180) * (pry - 0.5), mix(p.lo, p.ice, 0.35));
  return hp2;
}

// a downpour from one hatch: many pieces in a stream that widens and grows toward the bottom, outlined, with rust and metal highlights
function _junk(hx, hy, tOpen, t, seed, sk = 1) {
  const kinds = ["sword", "plate", "gear", "tube", "orb", "beam", "plate", "sword", "gear", "tube"], PER = 3.0, n = 64;
  const RUST = ["#b5532e", "#8a3a22", "#d9824a"];
  for (let i = 0; i < n; i++) {
    const t0 = tOpen + 0.1 + i * (PER / n), age0 = t - t0; if (age0 < 0) continue;
    const age = age0 % PER, h = hash(i, seed, 11), h2 = hash(i, seed, 12);
    const y = hy + 4 + 22 * age + 70 * age * age; if (y > PH + 14) continue;
    const grow = 0.85 + 1.1 * _sclamp((y - hy) / 260), x = hx + (h - 0.5) * (10 * sk + 70 * Math.min(1, age / 1.6)) + (h2 - 0.5) * 6;
    const kind = kinds[Math.floor(h * 10) % 10], s = (3.8 + h2 * 4.2) * grow;
    piece(kind, x, y, s, age * (h2 - 0.5) * 6 + h * 6, 0.0, 0.0);
    const rx2 = Math.round(x), ry2 = Math.round(y);
    if (h2 > 0.35) { pset(rx2 + 1, ry2, RUST[i % 3]); pset(rx2 - 1, ry2 + 1, RUST[(i + 1) % 3]); }
    pset(rx2 - 1, ry2 - 1, C.ice);
  }
  GL.length = 0;
}

function _silShape(x, y, w, c) {
  const h = Math.round(w * 0.4), rx = w >> 1;
  const q = []; for (let a = 180; a <= 360; a += 10) q.push([x + Math.cos(a * Math.PI / 180) * rx, y + Math.sin(a * Math.PI / 180) * h]);
  poly(q, c); ell(x, y + 1, rx + 2, 2, c);
  poly([[x + rx - 1, y - 2], [x + rx + 5, y - 2], [x + rx + 7, y + 1], [x + rx + 4, y + 3], [x + rx - 1, y + 2]], c);   // head
  poly([[x - rx, y - 1], [x - rx - 5, y - 2], [x - rx, y + 2]], c);                                              // tail
  poly([[x - rx * 0.5, y + 2], [x - rx * 0.7, y + 5], [x - rx * 0.3, y + 3]], c);                                // flipper
}
function _sil(x, y, w, i, al, dy, t) {           // readable silhouette: dark hull, steel outline, grid, rim, head with an eye
  x = Math.round(x); y = Math.round(y + dy); if (al <= 0) return;
  const c = mix(C.ink, C.night, 0.3), rc = mix(C.night, C.steel_l, 0.55), rx = w >> 1, h = Math.round(w * 0.4);
  g.globalAlpha = al;
  for (let j = 0; j < 22; j++) tint(x - rx - 7 - j, y - 1, 1, 3 - (j > 12 ? 1 : 0), "#d5dcf5", 0.34 * (1 - j / 22) * al);   // short smoke trail
  _silShape(x, y, w + 2, rc); _silShape(x, y, w, c);
  for (let k = -1; k <= 1; k++) line(x + k * rx * 0.45, y - 1, x + k * rx * 0.3, y - h * 0.9, mix(c, rc, 0.5), 1);
  for (let a = 235; a <= 330; a += 8) pset(x + Math.cos(a * Math.PI / 180) * (rx - 1), y + Math.sin(a * Math.PI / 180) * (h - 1), mix(rc, C.frost, 0.6));
  for (const [gx, gy2] of [[-0.45, 0.45], [0, 0.75], [0.45, 0.45], [-0.15, 0.3]]) { const ph = 0.5 + 0.5 * Math.sin((t || 0) * 2.2 + i * 1.7 + gx * 5); pset(x + gx * rx, y - gy2 * h, mix(c, SKL[(i + Math.round(gx * 4) + 5) % 5], 0.35 + 0.65 * ph)); }
  pset(x + rx + 3, y - 1, C.white); pset(x + rx + 3, y, mix(c, SKC.cy, 0.9));
  g.globalAlpha = 1;
}
const _dirx = (P, x) => (P.dir || 1) < 0 ? PW - x : x;
const _op = (t, t0) => _sease(_sclamp((t - t0) / 0.4));

function skyObj(t, P) {
  const m = P.mode || "horizon", tt = t + (P.t0 || 0);
  if (m === "horizon") {
    const n = P.ships == null ? 12 : P.ships, big = 4, BX = [150, 38, 205, 96];
    for (let i = 0; i < n; i++) {
      const dd = (P.dir || 1);
      if (i < big) { const e = _sease(_sclamp((t - 0.05 - i * 0.2) / 1.6)); g.globalAlpha = Math.max(0.001, e); const w = 74 - i * 10; gship(BX[i] + tt * 0.5 * dd, 146 + i * 22 + (i % 2) * 8 + (1 - e) * 10, w, 0.42 + i * 0.08, tt, i); g.globalAlpha = 1; }
      else { const k = i - big, e = _sease(_sclamp((t - 0.1 - k * 0.12) / 2.2)), far = k >= 5, x = 20 + k * (PW - 40) / Math.max(1, n - big) + (hash(i, 4, 1) - 0.5) * 6 + tt * (0.5 + hash(i, 6, 1) * 0.5) * dd - (1 - e) * 16 * dd;
        if (far) _sil(x, 304 + (k % 2) * 10, 15, i, e, (1 - e) * 8, tt); else _sil(x, 200 + (k % 3) * 14, 26 + (k % 3) * 4, i, e, (1 - e) * 10, tt); }
    }
    const pl = 0.5 + 0.5 * Math.sin(tt * 5.5), on = hash(Math.floor(tt * 3), 2, 9) > 0.25 ? 1 : 0.35;      // the watch buzz
    glowDisc(150, 322, 7, SKC.cy, 0.3 * pl * on); rect(149, 321, 2, 2, mix(SKC.cy, "#ffffff", 0.4 * pl)); pset(148, 321, mix(C.ink, SKC.cy, 0.6 * on)); pset(151, 322, mix(C.ink, SKC.cy, 0.6 * on));
    return;
  }
  const dx = (x) => _dirx(P, x), fl = (P.dir || 1) < 0, dr = () => 0;
  if (m === "rise") {         // one vast hull overhead: it fills the frame and runs past its edges; the hatches are bigger than the hero
    bigShip(dx(170) + dr(1), 20, 640, { haze: 0, t: tt, flip: fl, seed: 1, view: 0.75, hk: 1.8 });
    return;
  }
  if (m === "glyphs") {
    const ht = P.hatchT || [], open = {};[0, 7, 6].forEach((k, i) => { if (ht[i] != null) open[k] = _op(tt, ht[i]); });
    const hp = (P.view === 'ring' ? bigShip(dx(108), 160, 340, { haze: 0, t: tt, flip: fl, seed: 1, view: 0.72, open }) : P.view === 'belly' ? bigShip(dx(140), 70, 500, { haze: 0, t: tt, flip: fl, seed: 1, view: 0.85, open, hk: 1.5 }) : bigShip(dx(106), P.hullY == null ? 104 : P.hullY, 184, { haze: 0, t: tt, flip: fl, seed: 1, view: 0.7, open }));
    hp.forEach((q) => { if (q.open > 0) { _cone(q.x, q.y, Math.max(5, q.rh * 0.5), q.open); } });
    if (P.junk !== false) hp.forEach((q) => { if (q.open > 0) { if (q.x < 225) _junk(q.x, q.y + 2, ht[[0, 7, 6].indexOf(q.k)] + 0.3, tt, q.k + 3, Math.max(1, q.rh / 10)); } });
    return;
  }
  if (m === "rain") {
    const ht = P.hatchT || [-1.5, -1, -0.5], sp = Math.min(1, tt / 6) * 7;
    const L = [[112, 36, 104, 0, 0.3], [40, 70, 126, -1, 0.12], [176, 84, 150, 1, 0.0]];     // far -> near (wave sources of sky_bg)
    L.slice(0, P.ships || 3).forEach((s, i) => {
      const x = dx(s[0]) + s[3] * sp * (fl ? -1 : 1), y = s[1] + dr(i) * 0.5, h0 = ht[i] == null ? -1 : ht[i];
      const hp = bigShip(x, y, s[2], { haze: s[4], t: tt, flip: fl, seed: i + 2, view: 0.72, open: { 0: _op(tt, h0) } });
      _cone(hp[0].x, hp[0].y, Math.max(4, hp[0].rh * 0.5), _op(tt, h0));
      if (P.junk !== false) _junk(hp[0].x, hp[0].y + 2, h0 + 0.3, tt, i + 3);
    });
    return;
  }
  if (m === "weave") {
    const h0 = P.hatchT0 == null ? -1 : P.hatchT0;
    if ((P.ships || 2) > 1) bigShip(dx(70), 80, 96, { haze: 0.35, t: tt, flip: fl, seed: 3, view: 0.3 });
    const hp = bigShip(dx(178), 205, 130, { haze: 0, t: tt, flip: fl, seed: 7, view: 0.55, open: { 0: _op(tt, h0) } });
    _cone(hp[0].x, hp[0].y, Math.max(4, hp[0].rh * 0.5), _op(tt, h0));
    if (P.junk !== false) _junk(hp[0].x, hp[0].y + 2, h0 + 0.3, tt, 9);
  }
}

// ---------------------------------------------------------------- the rider
function _pathPos(P, t) {
  if (P.mode === "rise") {
    const u = _sease(_sclamp(P.riseT != null ? P.riseT : t / (P.rdur || 5)));
    return { x: 30 + 22 * u + 4 * Math.sin(u * 3.1), y: 240 - 40 * u, u };
  }
  if (P.mode === "rain") { const u = _sclamp(P.pathT != null ? P.pathT : t / (P.pdur || 6)); return { x: 34 + 120 * u, y: 336 + 7 * Math.sin(u * 9), u }; }
  const u = _sclamp(P.pathT != null ? P.pathT : t / (P.pdur || 5));
  return { x: 62 + 38 * Math.sin(u * Math.PI * 2.2 - 0.6), y: 248 - 110 * u, u };
}
function skyRider(t, P) {
  const m = P.mode;
  if (P.noRider || !(m === "rise" || m === "weave" || m === "rain" || m === "glyphs")) return;
  if (m === "glyphs" || m === "rise" || m === "rain") return bigRider(t, P);
  const q = _pathPos(P, t), q2 = _pathPos(P, t + 0.1);
  const x = P.riderX != null ? P.riderX : _dirx(P, q.x), y = P.riderY != null ? P.riderY : q.y;
  const vx = _dirx(P, q2.x) - _dirx(P, q.x), vy = q2.y - q.y;
  const face = m === "rise" ? ((P.dir || 1) < 0 ? -1 : 1) : (Math.abs(vx) < 0.01 ? 1 : Math.sign(vx));
  const ang = _sclamp(Math.atan2(-vy, Math.abs(vx) + 2.2) * 0.6, -0.5, 0.5);
  for (let k = 14; k >= 1; k--) {           // cyan trail after the sword
    const tk = t - k * 0.06; if (P.riseT == null && P.pathT == null && tk < 0) continue;
    const qa = _pathPos(P, tk), a = (1 - k / 15) * 0.5; glowDisc(_dirx(P, qa.x) - face * 3, qa.y - 1, 2 + (1 - k / 14) * 2, SKC.cy, a * 0.55);
  }
  riderPose(x, y, face, ang, t);
}
// full-size Li Yao (rig of _chars.js, pose "ride") on Small Black: same pixel size as every other shot
function bigRider(t, P) {
  const m = P.mode, d = (P.dir || 1) < 0 ? -1 : 1;
  let x, gy;
  if (m === "rise") { const q = _pathPos(P, t); x = _dirx(P, q.x + 22); gy = q.y + 6; }
  else if (m === "rain") { const u = _sclamp(P.pathT != null ? P.pathT : t / (P.pdur || 3.2)); x = _dirx(P, 34 + 62 * _sease(u)); gy = 238 - 6 * Math.sin(u * 3); }
  else { const u = _sclamp(P.pathT != null ? P.pathT : t / (P.pdur || 5)); x = _dirx(P, 38 + 8 * u); gy = 240 + 3 * Math.sin(u * 6); }
  if (P.riderX != null) x = P.riderX; if (P.riderY != null) gy = P.riderY;
  for (let k = 12; k >= 1; k--) { const tk = t - k * 0.07, ux = x - d * (k * 3 + 12); glowDisc(ux, gy + 3, 2 + (1 - k / 12) * 2, SKC.cy, (1 - k / 13) * 0.28); }
  g.save(); if (d < 0) { g.translate(2 * x, 0); g.scale(-1, 1); }
  _sword(x - 14, gy - 5, 0.04, 1.5);
  g.restore();
  const res = figure("liyao", x, gy, { pose: "ride", dir: d, t, shadow: false }) || {};
  if (m === "rain") {            // one glowing piece falls toward his hand; he grabs it (catch at u ~0.85) and keeps it
    const dur = P.pdur || 3.2, Tc = (P.catchT || 0.85 * dur), hand = res.hand || [x + d * 50, gy - 60];
    const endR = [_dirx(P, 34 + 62) + d * 50, 238 - 6 * Math.sin(3 * 0.9) - 60];
    const k = _sclamp(t / Tc), e = k * k;
    const px = t >= Tc ? hand[0] : endR[0] + d * (1 - e) * 20, py = t >= Tc ? hand[1] - 1 : endR[1] - (1 - e) * 170;
    const pulse = 0.6 + 0.4 * Math.sin(t * 9);
    glowDisc(px, py, 14, SKC.cy, 0.30 * pulse); glowDisc(px, py, 8, SKC.ic, 0.35);
    plate(px, py, 12, t * 2, 0.0, 0.0); circ(Math.round(px), Math.round(py), 8, mix(C.ink, SKC.cy, 0.8)); GL.length = 0;
  }
}
function _sword(x, gy, ang, K = 1) {            // Small Black, drawn facing +x; S(u,v): u along the blade, v across (negative = up)
  const ca = Math.cos(ang), sa = Math.sin(ang), S = (u, v) => [x + ca * u * K + sa * v, gy - sa * u * K + ca * v];
  const BL = mix(C.ink, C.dusk, 0.35), BM = mix(C.dusk, C.steel, 0.3), BH = mix(C.ice, C.white, 0.5), RUST = mix("#b5532e", C.dusk, 0.15);
  const a = S(-12, 2), b = S(36, 2);
  line(a[0], a[1], b[0], b[1], C.ink, 8); line(a[0], a[1], b[0], b[1], BL, 6);
  const c = S(-4, -1), d = S(36, -1); line(c[0], c[1], d[0], d[1], BM, 1);                       // bevel
  const e = S(-4, -3), f = S(36, -3); line(e[0], e[1], f[0], f[1], BH, 1); const e2 = S(-4, -4), f2 = S(36, -4); line(e2[0], e2[1], f2[0], f2[1], mix(BH, BM, 0.5), 1);          // lit top edge
  shape([S(35, -3.5), S(46, 2), S(35, 7.5)], BL, { dark: C.ink, hi: BM, edge: C.ink });
  for (const [u, v] of [[4, 1], [12, 3], [20, 0], [27, 3], [32, 1], [-2, 4]]) { const r = S(u, v); rect(r[0], r[1], 2, 1, RUST); }
  for (const sd of [-1, 1]) shape([S(-1, 2 + sd * 2), S(-8, 2 + sd * 8), S(-16, 2 + sd * 10), S(-10, 2 + sd * 3)], BL, { dark: C.ink, hi: BH, edge: C.ink });     // wing guard
  for (const sd of [-1, 1]) shape([S(2, 2 + sd * 2), S(-3, 2 + sd * 6), S(-8, 2 + sd * 7), S(-4, 2 + sd * 2)], BM, { dark: C.ink, hi: BH, edge: C.ink });
  const pm = S(-17, 2); rect(pm[0] - 1, pm[1] - 1, 3, 3, C.ink); pset(pm[0], pm[1], RUST);
  return S;
}
function riderPose(x, y, face, ang, t) {
  const cv = layer("ride", () => {
    g.save(); if (face < 0) { g.translate(2 * x, 0); g.scale(-1, 1); }
    const S = _sword(x, y, ang), f0 = S(4, -3), f1 = S(19, -3), lean = 2;
    const hip = [x + 1, y - 15 + Math.round(Math.sin(t * 2.2) * 0.5)];
    const k0 = [hip[0] - 4, (hip[1] + f0[1]) / 2 - 1], k1 = [hip[0] + 4, (hip[1] + f1[1]) / 2];
    for (const [k, f, ox] of [[k0, f0, -1], [k1, f1, 1]]) {
      line(hip[0] + ox, hip[1], k[0], k[1], C.ink, 5); line(k[0], k[1], f[0], f[1], C.ink, 5);
      line(hip[0] + ox, hip[1], k[0], k[1], C.dusk, 3); line(k[0], k[1], f[0], f[1], C.dusk, 3);
      rect(f[0] - 3 + (ox > 0 ? 1 : 0), f[1] - 2, 6, 3, C.ink); rect(f[0] - 2 + (ox > 0 ? 1 : 0), f[1] - 1, 4, 1, C.steel);
    }
    line(x - 1 + lean, y - 27, x - 10 + lean, y - 21, C.ink, 4); line(x - 1 + lean, y - 27, x - 10 + lean, y - 21, C.coat_d, 2);
    rect(x - 12 + lean, y - 23, 3, 3, C.ink); rect(x - 11 + lean, y - 22, 2, 2, SKIN_D);
    const fw = Math.round(Math.sin(t * 3.1));
    shape([[x - 6, y - 13], [x - 12 + fw, y - 7], [x - 7, y - 9], [x - 5, y - 10]], C.coat_d, { dark: C.ink, edge: C.ink });
    shape([[x - 6, y - 13], [x + 7, y - 13], [x + 7 + lean, y - 29], [x - 6 + lean, y - 29]], C.coat, { dark: C.coat_d, hi: C.frost, edge: C.ink });
    rect(x + 4, y - 25, 2, 11, C.coat_d); rect(x + 1, y - 24, 1, 10, C.coat_d); rect(x - 6, y - 13, 13, 2, C.coat_d);
    line(x + 4 + lean, y - 27, x + 12 + lean, y - 22, C.ink, 4); line(x + 4 + lean, y - 27, x + 12 + lean, y - 22, C.coat, 2);
    rect(x + 12 + lean, y - 24, 3, 3, C.ink); rect(x + 12 + lean, y - 23, 2, 2, SKIN);
    const hx = x + 1 + lean, ht = y - 43;
    rect(hx - 1, y - 31, 3, 3, C.ink); rect(hx, y - 31, 2, 3, SKIN_D);
    shape([[hx - 6, ht + 9], [hx - 6, ht + 3], [hx - 2, ht], [hx + 4, ht + 1], [hx + 6, ht + 4], [hx + 4, ht + 5], [hx - 1, ht + 5], [hx - 2, ht + 8]], HAIR, { dark: mix(HAIR, C.ink, 0.3), edge: C.ink });
    shape([[hx - 6, ht + 2], [hx - 12, ht + 4], [hx - 7, ht + 6]], HAIR, { edge: C.ink }); shape([[hx - 6, ht + 6], [hx - 11, ht + 9], [hx - 6, ht + 9]], HAIR, { edge: C.ink });
    pset(hx - 3, ht + 1, HAIR_HI);
    rect(hx - 3, ht + 4, 9, 9, C.ink); rect(hx - 2, ht + 5, 8, 7, SKIN); rect(hx + 6, ht + 8, 2, 2, C.ink); pset(hx + 6, ht + 8, SKIN); pset(hx + 6, ht + 9, SKIN);
    rect(hx - 2, ht + 11, 7, 1, SKIN_D); rect(hx - 3, ht + 7, 2, 3, SKIN_D);
    rect(hx + 2, ht + 7, 3, 1, C.ink); rect(hx + 2, ht + 8, 3, 2, C.white); rect(hx + 3, ht + 8, 2, 2, C.ink); pset(hx + 3, ht + 8, C.white);
    rect(hx + 3, ht + 11, 2, 1, C.ink);
    rect(hx - 2, ht + 1, 5, 4, C.ink); rect(hx - 1, ht + 2, 3, 2, C.steel_l); pset(hx, ht + 2, C.red); rect(hx - 5, ht + 3, 3, 1, C.dusk);
    g.restore();
  });
  rim(cv, {});
  g.drawImage(cv, 0, 0);
}
