// _world.js — the Artifact Graveyard on the COARSE grid (216x384, one logical pixel = 5 screen px). Needs _px.js.
// Everything is small flat pixel blocks: junk pieces are 3-20 px, outlined with 1 px of ink, 2-3 tones each, a cyan dead-glyph ring on the plates.
// Static layers are drawn once into cached canvases (cacheLayer); only the swamp bubbles, ships, smoke, glints and sparks move with t.
// Light: pale moon upper right, violet swamp bounce from below, dead cyan glyph flicker.
const HZ = mix(C.steel_l, C.violet, 0.4);                   // lavender dusk haze
const GL = [];                                              // dead glyph points [{x,y,ph,haze}] that flicker
const _wc = {};
function cacheLayer(name, fn) {
  if (!_wc[name]) { const cv = document.createElement("canvas"); cv.width = PW; cv.height = PH; const lg = cv.getContext("2d", { willReadFrequently: true }); lg.imageSmoothingEnabled = false; const keep = g; g = lg; try { fn(); } finally { g = keep; } _wc[name] = cv; }
  return _wc[name];
}
const H1 = (i, j = 0) => hash(i * 7.31 + 1, j * 3.7 + 2, 5);
function PAL(h, dk = 0) { const m = (c) => mix(mix(c, HZ, h * 0.8), C.ink, dk); return { hi: m(C.frost), ice: m(C.ice), mid: m(C.steel_l), lo: m(C.steel), dk: m(C.dusk), dd: m(C.night), ink: m(C.ink), gd: mix(C.glow_d, HZ, h * 0.6), gl: mix(C.glow, HZ, h * 0.5), go: m(C.coat_d), vi: m(C.violet_d) }; }
const rotp = (cx, cy, a, pts) => pts.map(([u, v]) => [cx + u * Math.cos(a) - v * Math.sin(a), cy + u * Math.sin(a) + v * Math.cos(a)]);

// ---------- junk objects (all coordinates in logical px) ----------
function sword(x, y, L, ang, h = 0, dk = 0) {
  const p = PAL(h, dk), ca = Math.cos(ang), sa = Math.sin(ang), ex = x + ca * L, ey = y + sa * L, gx = x + ca * L * 0.26, gy = y + sa * L * 0.26;
  let nx = sa, ny = -ca; if (ny > 0) { nx = -nx; ny = -ny; }
  const w = L > 40 ? 5 : L > 18 ? 3 : 1;
  line(gx, gy, ex, ey, p.ink, w + 2);
  line(gx, gy, ex, ey, p.lo, w); if (w > 1) line(gx + nx * (w >> 1), gy + ny * (w >> 1), ex + nx * (w >> 1), ey + ny * (w >> 1), w > 3 ? p.mid : p.ice, Math.max(1, w - 2));
  if (w > 1) line(gx + nx * (w >> 1), gy + ny * (w >> 1), ex + nx * (w >> 1), ey + ny * (w >> 1), p.hi, 1);
  line(x, y, gx, gy, p.ink, w + 1); line(x, y, gx, gy, p.dk, Math.max(1, w - 1));
  const gw = Math.max(3, Math.round(L * 0.1) * 2 + 1), px = -sa, py = ca;
  line(gx - px * gw, gy - py * gw, gx + px * gw, gy + py * gw, p.ink, 3); line(gx - px * gw, gy - py * gw, gx + px * gw, gy + py * gw, p.go, 1);
  if (L > 40) for (let i = 0; i < 4; i++) { const u = 0.42 + i * 0.12; pset(Math.round(x + ca * L * u), Math.round(y + sa * L * u), p.gd); }
  if (L > 60) GL.push({ x: Math.round(x + ca * L * 0.55), y: Math.round(y + sa * L * 0.55), ph: H1(Math.round(x + y)), haze: h });
}
function plate(x, y, L, ang, h = 0, dk = 0) {
  const p = PAL(h, dk), pts = [[-.5, -.2], [-.34, -.34], [.34, -.34], [.5, -.2], [.5, .2], [.34, .34], [-.34, .34], [-.5, .2]].map(([a, b]) => [a * L, b * L * (L > 30 ? 1.1 : 1)]);
  shape(rotp(x, y, ang, pts), p.mid, { dark: p.lo, hi: p.ice, edge: p.ink });
  shape(rotp(x, y, ang, pts.map(([a, b]) => [a * 0.68, b * 0.62])), p.dk, { dark: p.dd, edge: p.lo });
  const r = Math.max(2, Math.round(L * 0.11));
  if (L >= 12) { circ(Math.round(x), Math.round(y), r, p.gd); pset(x, y, p.gl); for (let i = 0; i < 4; i++) { const a = ang + i * Math.PI / 2; pset(Math.round(x + Math.cos(a) * (r + 2)), Math.round(y + Math.sin(a) * (r + 2)), p.gd); } line(x, y, x + Math.cos(ang + 0.9) * L * 0.34, y + Math.sin(ang + 0.9) * L * 0.34, p.ink, 1); GL.push({ x: Math.round(x), y: Math.round(y), ph: H1(Math.round(x * 3 + y)), haze: h, big: L > 40 }); }
  else pset(x, y, p.gd);
}
function gear(x, y, r, h = 0, dk = 0) {
  const p = PAL(h, dk); x = Math.round(x); y = Math.round(y);
  disc(x, y, r + 1, p.ink); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + 0.3; rect(Math.round(x + Math.cos(a) * (r + 1)) - 1, Math.round(y + Math.sin(a) * (r + 1)) - 1, 3, 3, p.lo); }
  disc(x, y, r, p.lo); disc(x - 1, y - 1, Math.max(1, r - 1), p.mid); if (r > 3) { disc(x, y, Math.max(1, r >> 1), p.dk); pset(x, y, p.ink); }
  pset(x - (r >> 1), y - (r >> 1), p.ice);
}
function tube(x, y, L, ang, h = 0, dk = 0) {
  const p = PAL(h, dk), ex = x + Math.cos(ang) * L, ey = y + Math.sin(ang) * L;
  line(x, y, ex, ey, p.ink, 6); line(x, y, ex, ey, p.lo, 4); line(x, y, ex, ey, p.mid, 2);
  line(x + Math.cos(ang) * 3, y + Math.sin(ang) * 3, ex - Math.cos(ang) * 3, ey - Math.sin(ang) * 3, p.vi, 2); pset(x + (ex - x) * 0.5, y + (ey - y) * 0.5, p.gl);
  disc(Math.round(x), Math.round(y), 3, p.ink); disc(Math.round(x), Math.round(y), 2, p.go); disc(Math.round(ex), Math.round(ey), 3, p.ink); disc(Math.round(ex), Math.round(ey), 2, p.go);
}
function orb(x, y, r, h = 0, dk = 0) { const p = PAL(h, dk); x = Math.round(x); y = Math.round(y); disc(x, y, r + 1, p.ink); disc(x, y, r, p.lo); disc(x - 1, y - 1, Math.max(1, r - 1), p.mid); pset(x - (r >> 1) - 1, y - (r >> 1) - 1, p.hi); if (r > 3) pset(x + 1, y + 1, p.gl); }
function beam(x, y, L, ang, h = 0, dk = 0) { const p = PAL(h, dk), ex = x + Math.cos(ang) * L, ey = y + Math.sin(ang) * L; line(x, y, ex, ey, p.ink, 5); line(x, y, ex, ey, p.lo, 3); line(x, y - 1, ex, ey - 1, p.mid, 1); }
function piece(kind, x, y, s, ang, h, dk) {
  switch (kind) { case "sword": return sword(x, y, s * 1.8, ang, h, dk); case "plate": return plate(x, y, s * 1.5, ang, h, dk); case "gear": return gear(x, y, Math.max(2, Math.round(s * 0.55)), h, dk);
    case "tube": return tube(x, y, s * 1.3, ang, h, dk); case "orb": return orb(x, y, Math.max(2, Math.round(s * 0.45)), h, dk); default: return beam(x, y, s * 1.6, ang, h, dk); }
}
// a junk mountain: dark base fill under top(x)..bot(x), then pieces sorted back to front
function mountain(m) {
  const p = PAL(m.haze, m.dark || 0);
  for (let x = m.x0; x <= m.x1; x++) { const t = Math.round(m.top(x)), b = Math.round(m.bot(x)); rect(x, t, 1, Math.max(1, b - t), m.haze > 0.3 ? mix(p.dk, p.lo, 0.3) : mix(p.dd, p.ink, 0.25)); if (t > 0) pset(x, t, p.ink); }
  const kinds = m.kinds || ["sword", "sword", "plate", "plate", "gear", "tube", "orb", "beam", "beam"], list = [];
  for (let i = 0; i < m.n; i++) {
    const x = m.x0 + H1(i, m.seed) * (m.x1 - m.x0), top = m.top(x), bot = m.bot(x), f = Math.pow(H1(i, m.seed + 9), m.bias || 1.0);
    list.push({ x, y: top + f * Math.max(1, bot - top) - 1, s: m.size[0] + H1(i, m.seed + 3) * (m.size[1] - m.size[0]), a: (H1(i, m.seed + 5) - 0.5) * 6.28, k: kinds[Math.floor(H1(i, m.seed + 7) * kinds.length)] });
  }
  list.sort((a, b) => a.y - b.y);
  for (const o of list) piece(o.k, o.x, o.y, o.s, o.a, m.haze, (m.dark || 0) + 0.12 * (o.y - m.top(o.x)) / Math.max(10, m.bot(o.x) - m.top(o.x)));
  (m.props || []).forEach((q) => piece(q.k, q.x, q.y, q.s, q.a, m.haze, q.dk || 0));
}
const nz = (x, s, f) => vnoise(x * f, s) * 2 - 1;
function vnoise(x, seed = 0) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hash(i, seed, 1) * (1 - u) + hash(i + 1, seed, 1) * u; }

// ---------- sky, ships, golem, spine ----------
function sky(hor) {
  const cols = [C.ink, mix(C.ink, C.deep, 0.5), C.deep, mix(C.deep, C.night, 0.5), C.night, mix(C.night, C.dusk, 0.5), C.dusk, mix(C.dusk, C.steel, 0.45), C.steel, mix(C.steel, C.steel_l, 0.5), C.steel_l, mix(C.steel_l, HZ, 0.5), HZ, mix(HZ, C.ice, 0.35)];
  const bh = hor / cols.length;
  cols.forEach((c, i) => { const ya = Math.round(i * bh), yb = Math.round((i + 1) * bh); rect(0, ya, PW, yb - ya, c); if (i < cols.length - 1) for (let x = 0; x < PW; x += 2) { pset(x, yb - 2, cols[i + 1]); pset(x + 1, yb - 1, cols[i + 1]); } });
  rect(0, hor, PW, 90, HZ);
  for (let i = 0; i < 34; i++) { const x = Math.floor(H1(i, 1) * PW), y = Math.floor(H1(i, 2) * hor * 0.42); pset(x, y, i % 4 ? C.steel : C.ice); }
  // moon: stepped halo, disc, two craters
  const mx = 164, my = 46; glowDisc(mx, my, 30, C.ice, 0.0); for (let i = 0; i < 4; i++) disc(mx, my, 27 - i * 5, mix(C.dusk, C.steel, 0.12 * (i + 1)));
  disc(mx, my, 10, C.ink); disc(mx, my, 9, mix(C.ice, HZ, 0.2)); disc(mx - 1, my - 1, 8, mix(C.frost, C.ice, 0.35)); ell(mx + 3, my + 2, 3, 2, mix(C.ice, HZ, 0.4)); disc(mx - 3, my + 3, 1, mix(C.ice, HZ, 0.4));
  // thin cloud streaks (two flat tones)
  [[10, 78, 120, 2], [60, 62, 90, 2], [-10, 96, 140, 3], [120, 40, 80, 1], [100, 88, 110, 2]].forEach(([x0, y0, len, th], i) => { for (let x = 0; x < len; x++) { const yy = Math.round(y0 + Math.sin(x * 0.06 + i * 2) * 1.2); rect(x0 + x, yy, 1, th, mix(C.steel_l, C.violet, 0.28)); rect(x0 + x, yy - 1, 1, 1, mix(HZ, C.frost, 0.2)); } });
}
function gship(x, y, w, haze, t, sd) {
  const p = PAL(haze, 0), hh = Math.round(w * 0.3), tx = Math.round(x), ty = Math.round(y);
  // glow under the hull
  for (let i = 0; i < 3; i++) ell(tx, ty + hh + 4, Math.round(w * 0.4 * (1 - i * 0.28)), Math.max(1, 3 - i), mix(mix(C.steel, HZ, 0.5), C.glow, 0.2 + 0.18 * i));
  // flippers and tail
  shape([[tx - w * 0.45, ty + 2], [tx - w * 0.62, ty - 1], [tx - w * 0.4, ty - 3]], p.lo, { dark: p.ink, edge: p.ink });
  shape([[tx + w * 0.2, ty + hh - 1], [tx + w * 0.35, ty + hh + 5], [tx + w * 0.1, ty + hh + 1]], p.dk, { dark: p.ink, edge: p.ink });
  // turtle head, right
  shape([[tx + w * 0.38, ty - 2], [tx + w * 0.58, ty - 1], [tx + w * 0.62, ty + 2], [tx + w * 0.52, ty + 4], [tx + w * 0.36, ty + 3]], p.mid, { dark: p.lo, hi: p.ice, edge: p.ink });
  pset(tx + w * 0.55, ty + 1, p.ink); pset(tx + w * 0.55 + 1, ty + 1, p.gl);
  // hull: flat disc with a window row
  ell(tx, ty + 3, Math.round(w * 0.46), Math.max(4, Math.round(hh * 0.4)), p.ink); ell(tx, ty + 3, Math.round(w * 0.46) - 1, Math.max(3, Math.round(hh * 0.4) - 1), p.lo); rect(tx - Math.round(w * 0.4), ty + 3, Math.round(w * 0.8), 1, p.dk);
  for (let i = -Math.floor(w * 0.36); i <= w * 0.36; i += 3) pset(tx + i, ty + 4, hash(i + sd * 31, Math.floor(t * 0.5), 3) > 0.15 ? p.gl : p.gd);
  // shell dome with scute grid
  const sp = []; for (let a = 180; a <= 360; a += 10) sp.push([tx + Math.cos(a * Math.PI / 180) * w * 0.4, ty + 1 + Math.sin(a * Math.PI / 180) * hh]);
  shape(sp, p.lo, { dark: p.dk, hi: p.mid, edge: p.ink });
  for (let i = -3; i <= 3; i++) { const u = i / 3.4; line(tx + u * w * 0.4, ty + 1, tx + u * w * 0.3, ty + 1 - hh * Math.sqrt(1 - u * u) * 0.95, p.dk, 1); }
  for (const r of [0.4, 0.72]) for (let a = 190; a <= 350; a += 6) pset(tx + Math.cos(a * Math.PI / 180) * w * 0.4 * r * 1.25, ty + 1 + Math.sin(a * Math.PI / 180) * hh * r, p.dk);
  for (let a = 230; a <= 330; a += 8) pset(tx + Math.cos(a * Math.PI / 180) * w * 0.38, ty + 1 + Math.sin(a * Math.PI / 180) * (hh - 1), p.ice);   // moon-lit rim
}
function golem(x, y, haze, t) {            // slumped robot sitting on the top of the spine; (x,y) = the seat
  const p = PAL(haze, 0.05), s = 1;
  shape([[x - 16, y], [x + 16, y], [x + 14, y + 4], [x - 14, y + 4]], p.lo, { dark: p.dk, edge: p.ink });                    // seat plate
  shape([[x - 11, y - 20], [x + 11, y - 20], [x + 13, y], [x - 13, y]], p.mid, { dark: p.lo, hi: p.ice, edge: p.ink });       // torso
  shape([[x - 17, y - 21], [x - 9, y - 22], [x - 10, y - 14], [x - 18, y - 12]], p.lo, { dark: p.dk, hi: p.mid, edge: p.ink }); // shoulders
  shape([[x + 9, y - 22], [x + 17, y - 21], [x + 18, y - 12], [x + 10, y - 14]], p.lo, { dark: p.dk, hi: p.mid, edge: p.ink });
  line(x - 15, y - 12, x - 17, y - 2, p.ink, 4); line(x - 15, y - 12, x - 17, y - 2, p.lo, 2); line(x + 15, y - 12, x + 20, y - 4, p.ink, 4); line(x + 15, y - 12, x + 20, y - 4, p.lo, 2);
  const f = 0.55 + 0.45 * Math.sin(t * 1.3);                                                                                 // the dead core flickers
  rect(x - 3, y - 15, 7, 7, p.ink); rect(x - 2, y - 14, 5, 5, p.dk); rect(x - 1, y - 13, 3, 3, mix(C.glow_d, C.glow, f)); pset(x, y - 12, C.white);
  shape([[x - 7, y - 33], [x + 7, y - 33], [x + 8, y - 22], [x - 8, y - 22]], p.mid, { dark: p.lo, hi: p.ice, edge: p.ink });  // head, tilted down
  rect(x - 4, y - 29, 3, 2, p.ink); rect(x + 1, y - 29, 3, 2, p.ink); pset(x - 3, y - 29, p.gl); pset(x + 2, y - 29, p.gl);      // dim cyan eyes
  line(x + 4, y - 33, x + 6, y - 38, p.ink, 1); pset(x + 6, y - 39, p.gl);                                                  // bent antenna
}
function spine(x0, yb, yt, haze) {
  const p = PAL(haze, 0.1), n = 9;
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1), y = Math.round(yb - u * (yb - yt)), x = Math.round(x0 + Math.sin(u * 3.2) * 3 - u), w = Math.round(14 - u * 6), h = Math.round(5 - u * 1.2);
    for (const sd of [-1, 1]) shape([[x + sd * w * 0.3, y - 1], [x + sd * (w + 5 - u * 2), y - h - 5 + u * 2], [x + sd * (w * 0.1), y - h]], p.mid, { dark: p.lo, edge: p.ink });   // side shards
    ell(x, y, w, h, p.ink); ell(x, y, w - 1, h - 1, p.lo); ell(x - 1, y - 1, w - 3, Math.max(1, h - 2), p.mid); rect(x - w + 3, y - h + 1, Math.max(2, w >> 1), 1, p.ice);
    rect(x - 1, y - 1, 3, 2, p.ink); pset(x, y - 1, p.gd);
  }
}

// ---------- swamp ----------
function swampBase(y0, y1) {
  const n = 18, bh = (y1 - y0) / n;
  for (let i = 0; i < n; i++) { const c = mix(mix(C.violet, C.violet_d, 0.35), C.swamp_d, Math.pow(i / (n - 1), 0.6)), ya = Math.round(y0 + i * bh), yb = Math.round(y0 + (i + 1) * bh); rect(0, ya, PW, yb - ya, c); if (i < n - 1) for (let x = 0; x < PW; x += 2) { pset(x, yb - 1, mix(c, C.swamp_d, 0.35)); } }
  for (let i = 0; i < 120; i++) { const f = Math.pow(H1(i, 21), 0.8), y = Math.round(y0 + f * (y1 - y0)), x = Math.round(H1(i, 22) * PW), l = Math.round(3 + H1(i, 23) * 16 * (f + 0.3));
    rect(x, y, l, 1, tinted_(mix(C.violet, C.ice, 0.35), 0.35 + 0.35 * (1 - f))); rect(x + 2, y + 1, Math.round(l * 0.6), 1, mix(C.violet_d, C.swamp_d, 0.5)); }
  [[44, 224, 36, 4], [152, 236, 44, 5], [108, 280, 52, 8], [188, 328, 36, 10], [24, 348, 44, 12]].forEach(([x, y, rx, ry]) => { for (let i = 0; i < 4; i++) ell(x, y, Math.round(rx * (1 - i * 0.22)), Math.max(1, Math.round(ry * (1 - i * 0.22))), mix(C.violet_d, C.violet, 0.15 + 0.1 * i)); });
}
const tinted_ = (c, a) => mix(C.violet_d, c, a);
function swampLive(t, y0, y1) {
  for (let i = 0; i < 16; i++) {
    const per = 3 + H1(i, 31) * 3, ph = ((t / per + H1(i, 32)) % 1 + 1) % 1, x = Math.round(8 + H1(i, 33) * (PW - 16)), y = Math.round(y0 + 8 + Math.pow(H1(i, 34), 0.8) * (y1 - y0 - 12)), sc = 0.6 + 1.0 * (y - y0) / (y1 - y0);
    const r = Math.max(1, Math.round((1.6 + H1(i, 35) * 1.6) * sc * (0.5 + ph * 0.5)));
    if (ph < 0.8) { const yy = Math.round(y - ph * 3 * sc); disc(x, yy, r + 1, C.ink); disc(x, yy, r, mix(C.violet, C.violet_d, 0.45)); pset(x - (r >> 1), yy - (r >> 1), C.ice); if (r > 2) pset(x + 1, yy + 1, C.glow); }
    else { const k = (ph - 0.8) / 0.2, rr = Math.round(r * (1 + k * 2.2)); ell(x, y, rr, Math.max(1, rr >> 2), mix(C.violet_d, C.violet, 0.6 * (1 - k))); if (k < 0.6) { pset(x - 2, y - 2 - Math.round(k * 4), C.ice); pset(x + 2, y - 3 - Math.round(k * 4), C.violet); } }
  }
}
function smoke(x, y, t, o = {}) { const n = o.n || 6, h = o.h || 44; for (let i = 0; i < n; i++) { const u = (((t * (o.sp || 0.06) + i / n) % 1) + 1) % 1, yy = Math.round(y - u * h), xx = Math.round(x + Math.sin(i * 2.1 + u * 3) * 3 * (1 + u) + 3 * u), r = Math.round(2 + u * (o.r1 || 6)), a = (o.a || 0.4) * Math.sin(Math.PI * Math.min(1, u * 1.1)); if (a < 0.05) continue; disc(xx, yy, r, rgba(mix(C.smoke, HZ, 0.3 + u * 0.5), a * 0.55)); } }
function glints(t) { GL.forEach((G, i) => { const f = Math.sin(t * (1.2 + H1(i) * 2.2) + G.ph * 20); if (f < 0.55) return; const k = (f - 0.4) / 0.6; rect(G.x - 1, G.y - 1, 2, 2, mix(C.glow, C.white, 0.4 * k)); if (G.big && k > 0.6) { pset(G.x - 2, G.y, C.glow_d); pset(G.x + 2, G.y, C.glow_d); pset(G.x, G.y - 2, C.glow_d); pset(G.x, G.y + 2, C.glow_d); } }); }
function sparks(t, n = 14) { for (let i = 0; i < n; i++) { const u = (((t * (0.05 + 0.07 * H1(i, 41)) + H1(i, 42)) % 1) + 1) % 1, px = Math.round(H1(i, 43) * PW + Math.sin(t * 0.8 + i) * 3), py = Math.round(272 - u * (170 + 30 * H1(i, 44))); if (Math.sin(Math.PI * u) > 0.4) pset(px, py, i % 3 ? C.glow : C.violet); } }
function vignette(a) { const gr = g.createRadialGradient(108, 190, 100, 108, 200, 260); gr.addColorStop(0, rgba(C.ink, 0)); gr.addColorStop(1, rgba(C.ink, a)); g.fillStyle = gr; g.fillRect(0, 0, PW, PH); }

// ---------- the Graveyard (wide) ----------
const GV = { HOR: 132, FEET: 246 };
const farTop = (x) => 156 + nz(x, 1, 0.07) * 8 + nz(x, 2, 0.2) * 3 - Math.max(0, 1 - Math.abs(x - 36) / 28) * 16;
const midTop = (x) => 188 - Math.pow(Math.max(0, 1 - Math.abs(x - 175) / 26), 1.3) * 100 + nz(x, 5, 0.12) * 6 + nz(x, 6, 0.3) * 2 - Math.max(0, 1 - Math.abs(x - 16) / 48) * 36;
const midBot = (x) => 208 + nz(x, 11, 0.15) * 3 + nz(x, 12, 0.4) * 1;
const nearTop = (x) => 243 + Math.pow(Math.abs(x - 78) / 70, 2) * (x < 78 ? 17 : 44) + Math.max(0, x - 134) * 0.9 + nz(x, 9, 0.12) * 3;
function graveyardWorld() {
  sky(GV.HOR + 24);
  mountain({ x0: -2, x1: PW + 2, top: farTop, bot: () => 208, seed: 1, n: 150, size: [3, 8], haze: 0.8, bias: 1.0, dark: 0 });
  for (let i = 0; i < 6; i++) tint(0, 162 + i * 2, PW, 2, HZ, 0.1 + 0.025 * i);
  swampBase(200, 384);
  mountain({ x0: -2, x1: PW + 2, top: midTop, bot: midBot, seed: 3, n: 230, size: [5, 13], haze: 0.45, bias: 1.1, dark: 0.12, props: [{ k: "sword", x: 120, y: 188, s: 56, a: -1.25, dk: 0.1 }, { k: "plate", x: 58, y: 182, s: 28, a: 0.3, dk: 0.1 }, { k: "sword", x: 36, y: 176, s: 38, a: -1.9, dk: 0.1 }, { k: "tube", x: 88, y: 192, s: 22, a: 0.9, dk: 0.1 }] });
  spine(175, 190, 114, 0.35);
  for (let i = 0; i < 4; i++) tint(0, 205 + i * 1, PW, 1, HZ, 0.3 - i * 0.07);
  for (let x = 0; x < PW; x += 2) { const y = Math.round(midBot(x)) + 2, hh = Math.round(1 + 4 * H1(x, 51)); rect(x, y, 1, hh, mix(C.violet_d, C.violet, 0.2 + 0.25 * H1(x, 52))); }   // dim bent reflection of the ridge
}
function graveyardNear() {
  mountain({ x0: -2, x1: 190, top: nearTop, bot: () => 392, seed: 7, n: 330, size: [8, 22], haze: 0, bias: 1.0, dark: 0.22, props: [
    { k: "plate", x: 105, y: 253, s: 46, a: 0.04 }, { k: "sword", x: 28, y: 282, s: 70, a: -1.1 }, { k: "plate", x: 132, y: 284, s: 32, a: -0.25, dk: 0.1 }, { k: "tube", x: 56, y: 262, s: 34, a: 0.35, dk: 0.1 },
    { k: "sword", x: 152, y: 330, s: 58, a: -0.4, dk: 0.3 }, { k: "plate", x: 24, y: 340, s: 38, a: 0.4, dk: 0.3 }] });
}
function graveyard(t, o = {}) {
  g.drawImage(cacheLayer("gv_world", graveyardWorld), 0, 0);
  if (o.ships !== false) [[40, 102, 60, 0.45, 1, 3], [114, 76, 45, 0.6, 2, 2.2], [86, 127, 26, 0.78, 4, 1.6]].forEach(([x, y, w, hz, sd, sp]) => gship(x + t * sp * 0.25 + Math.sin(t * 0.2 + sd) * 1.5, y + Math.round(Math.sin(t * 0.5 + sd) * 1), w, hz, t, sd));
  golem(176, 116, 0.3, t);
  swampLive(t, 208, 384);
  if (o.smoke !== false) { smoke(48, 160, t, { h: 44, a: 0.35 }); smoke(138, 176, t + 3, { h: 52, a: 0.3, sp: 0.045 }); smoke(16, 188, t + 6, { h: 40, a: 0.3 }); }
  g.drawImage(cacheLayer("gv_near", graveyardNear), 0, 0);
  glints(t); sparks(t);
}

// a ruined deck plate the characters stand on (two-shot): top edge at y, from x0 to x1, thickness th
function slab(x0, x1, y, th = 22) {
  const p = PAL(0, 0.05);
  shape([[x0, y + 3], [x0 + 5, y], [x1 - 5, y], [x1, y + 3], [x1 - 3, y + th], [x0 + 3, y + th]], p.mid, { dark: p.lo, hi: p.ice, edge: p.ink });
  rect(x0 + 4, y + 1, x1 - x0 - 8, 1, p.ice); rect(x0 + 3, y + 9, x1 - x0 - 6, 1, p.lo);
  for (let x = x0 + 12; x < x1 - 8; x += 22) { circ(x, y + 14, 3, p.gd); pset(x, y + 14, p.gl); rect(x + 6, y + 13, 8, 1, p.gd); GL.push({ x, y: y + 14, ph: H1(x), haze: 0, big: true }); }
  for (let x = x0 + 6; x < x1 - 4; x += 14) pset(x, y + 4, p.dk);
  line(x0 + 40, y + 2, x0 + 47, y + th - 2, p.ink, 1); line(x1 - 50, y + 2, x1 - 44, y + 9, p.ink, 1);
}
