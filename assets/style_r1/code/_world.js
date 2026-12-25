// The world of the Artifact Graveyard and the garbage ships. Needs _kit.js. All static layers are drawn through cached(); moving things are pure functions of t.
// ridgeY(x, seed, base, amp): a jagged ridge line; junkMountain(g, o): a silhouette of piled metal with plates, rods, broken swords, dead glyph rings and gears.
const ridgeY = (x, seed, base, amp) => base - amp * (0.5 * (Math.sin(x * 0.011 + seed) + 1) * 0.55 + 0.3 * Math.abs(Math.sin(x * 0.027 + seed * 2.3)) + 0.15 * hash(Math.floor(x / 7) + seed * 9));
function skyGrave(g, t, o = {}) {
  const top = mix(C.haze, C.rust_d, 0.55), mid = mix(C.haze, C.rust_d, 0.18), low = mix(C.haze_l, C.white, 0.18);
  const hh = o.h || 470; vgrad(g, 0, 0, W, hh, [[0, top], [0.45, mid], [0.8, C.haze], [1, low]]);
  const sx = o.sun_x == null ? 330 : o.sun_x, sy = o.sun_y == null ? 210 : o.sun_y;
  add(g, () => { glow(g, sx, sy, 190, C.haze_l, 0.3); glow(g, sx, sy, 62, C.white, 0.22); });
  disc(g, sx, sy, 22, mix(C.haze_l, C.white, 0.55 + 0.1 * Math.sin(t * 0.5)));
  for (let i = 0; i < 9; i++) { const sp = 3 + hash(i) * 5, xx = ((hash(i * 5) * (W + 360) + t * sp) % (W + 360)) - 180; glow(g, xx, 70 + hash(i * 2) * 270, 90 + hash(i * 3) * 80, i % 3 === 0 ? C.rust_d : C.smoke, 0.17); }   // drifting smoke banks
}
function junkMountain(g, o) {
  const x0 = o.x0 == null ? -20 : o.x0, x1 = o.x1 == null ? W + 20 : o.x1, base = o.base, amp = o.amp, seed = o.seed || 1, hz = o.haze || 0;
  const lit = mix(mix(C.rust, C.steel, o.steelMix == null ? 0.35 : o.steelMix), C.haze_l, hz), dark = mix(mix(C.rust_d, C.dusk, 0.5), C.haze, hz * 0.8);
  const pts = [[x0, o.bottom || base + 200]]; for (let x = x0; x <= x1; x += 6) pts.push([x, ridgeY(x, seed, base, amp)]); pts.push([x1, o.bottom || base + 200]);
  let ymin = 1e9; for (const p of pts) ymin = Math.min(ymin, p[1]);
  const gr = g.createLinearGradient(0, ymin, 0, base + 60); gr.addColorStop(0, lit); gr.addColorStop(1, dark);
  g.fillStyle = gr; g.beginPath(); pts.forEach(([px, py], i) => (i ? g.lineTo(px, py) : g.moveTo(px, py))); g.closePath(); g.fill();
  const n = o.detail == null ? 180 : o.detail, sc = o.sc || 1;
  for (let i = 0; i < n; i++) {
    const hs = (a) => hash(seed * 100 + i * 7.31 + a), px = x0 + hs(1) * (x1 - x0), ry = ridgeY(px, seed, base, amp), py = ry + hs(2) * hs(2) * (base + 40 - ry) * 0.95 + 2;
    if (py > base + 90) continue;
    const dep = clamp((py - ry) / Math.max(30, base - ry)), kind = hs(3), tone = mix(mix([C.rust, C.rust_d, C.steel, C.dusk, mix(C.rust, C.gold, 0.25)][Math.floor(hs(4) * 5)], C.ink, dep * 0.45), C.haze, hz * 0.9);
    const ang = (hs(5) - 0.5) * 2.2, ca = Math.cos(ang), sa = Math.sin(ang), L = (6 + hs(6) * 22) * sc, Wd = (2.5 + hs(7) * 6) * sc;
    const quad = (l, w, c) => fillPoly(g, [[-l, -w], [l, -w * 0.7], [l * 0.9, w], [-l * 0.8, w * 0.8]].map(([a, b]) => [px + a * ca - b * sa, py + a * sa + b * ca]), c);
    if (kind < 0.5) { quad(L, Wd, tone); const hl = mix(tone, C.haze_l, 0.28); limb(g, px - L * ca - Wd * sa, py - L * sa - Wd * ca, px + L * 0.9 * ca - Wd * 0.7 * sa, py + L * 0.9 * sa - Wd * 0.7 * ca, 1, hl); }
    else if (kind < 0.68) limb(g, px, py, px + ca * L * 2, py + sa * L * 2, 1 + (hs(8) > 0.6 ? 1 : 0), tone);
    else if (kind < 0.8) {                                                                   // a broken flying sword: blade, guard, stub
      const bl = L * 1.7, tx = px + ca * bl, ty = py + sa * bl;
      fillPoly(g, [[px - sa * 2, py + ca * 2], [px + sa * 2, py - ca * 2], [tx, ty]], mix(C.steel, tone, 0.5)); limb(g, px - sa * 6, py + ca * 6, px + sa * 6, py - ca * 6, 1, mix(C.gold, tone, 0.6));
    } else if (kind < 0.9) { for (let a = 0; a < 7; a++) { const an = a / 7 * TAU, ex = px + Math.cos(an) * (5 + sc * 2), ey = py + Math.sin(an) * (5 + sc * 2); rect(ex - 1, ey - 1, 2.5, 2.5, tone, g); } disc(g, px, py, 4.2 * sc, tone); disc(g, px, py, 1.6, mix(C.ink, tone, 0.4)); }     // a gear
    else { const r = (5 + hs(9) * 8) * sc; for (let a = 0; a < 26; a++) { const an = a / 26 * TAU; if (hs(a + 20) < 0.25) continue; rect(px + Math.cos(an) * r, py + Math.sin(an) * r * 0.9, 1.6, 1.6, mix(C.steel, C.haze, hz * 0.6), g); } if (hs(11) > 0.82) rect(px - 1, py - 1, 2, 2, mix(C.glow, C.steel, 0.6), g); }       // a dead glyph ring
  }
  // lit ridge edge
  for (let x = x0; x < x1; x += 3) { const a = ridgeY(x, seed, base, amp), b = ridgeY(x + 3, seed, base, amp); if (b >= a - 1) limb(g, x, a, x + 3, b, 1, mix(lit, C.haze_l, 0.45)); }
}
function swamp(g, y0, y1) {
  vgrad(g, 0, y0, W, y1 - y0, [[0, mix(C.swamp, C.haze, 0.5)], [0.1, mix(C.swamp, C.swamp_d, 0.3)], [0.5, mix(C.swamp, C.swamp_d, 0.7)], [1, C.swamp_d]]);
  for (let i = 0; i < 70; i++) { const yy = y0 + 4 + hash(i * 3) * (y1 - y0 - 6), xx = hash(i * 7) * W, ww = 10 + hash(i * 5) * 36; rect(xx, yy, ww, 1, mix(C.swamp, C.violet, 0.3 + hash(i) * 0.3), g); }
}
function swampLive(g, t, y0, y1) {
  for (let i = 0; i < 42; i++) {                                     // bubbles: a disc grows, pops into a ring and splash drops
    const per = 2.4 + hash(i * 3) * 2.4, u = (((t / per + hash(i * 7)) % 1) + 1) % 1, bx = hash(i * 11) * W, by = y0 + 6 + hash(i * 13) * (y1 - y0 - 12), r = 2 + hash(i * 17) * 5;
    if (u < 0.78) { const k = Math.sqrt(u / 0.78), rr = r * (0.3 + 0.7 * k); ell(g, bx, by, rr, rr * 0.55, mix(C.swamp, C.violet, 0.5)); ell(g, bx - rr * 0.1, by - rr * 0.1, rr * 0.7, rr * 0.38, mix(C.violet, C.ice, 0.25)); rect(bx - rr * 0.4, by - rr * 0.35, Math.max(1, rr * 0.4), 1, C.white, g); }
    else { const k = (u - 0.78) / 0.22; for (let a = 0; a < 6; a++) { const an = a / 6 * TAU; rect(bx + Math.cos(an) * r * (1 + k * 1.4), by + Math.sin(an) * r * 0.5 * (1 + k) - Math.sin(k * Math.PI) * 6, 1.5, 1.5, rgba(C.violet, 1 - k), g); } }
  }
  for (let i = 0; i < 26; i++) { const xx = ((hash(i * 5) * W + t * (3 + hash(i) * 5)) % (W + 60)) - 30, yy = y0 + 8 + hash(i * 9) * (y1 - y0 - 14); rect(xx, yy, 8 + hash(i * 2) * 20, 1, rgba(C.ice, 0.14 + 0.1 * Math.sin(t * 1.5 + i)), g); }      // sheen sliding on the surface
  add(g, () => { for (let i = 0; i < 6; i++) glow(g, hash(i * 3) * W, y0 + hash(i * 7) * (y1 - y0), 70, C.violet, 0.05 + 0.03 * Math.sin(t * 0.8 + i)); });
}
function vapor(g, t, y, a = 0.2) { for (let i = 0; i < 8; i++) { const u = (((t * 0.05 + i / 8) % 1) + 1) % 1; glow(g, hash(i * 5) * W + Math.sin(t * 0.4 + i) * 20, y - u * 90, 50 + u * 40, mix(C.violet, C.haze, 0.45), a * Math.sin(Math.PI * u)); } }
// a glyph array blowing up: o = {x, y, t: second of the blast}; before t the glyph ring cracks and flickers red-violet
function explosion(g, t, o) {
  const te = o.t == null ? 1.5 : o.t, x = o.x, y = o.y, dt = t - te;
  if (dt < 0) { const u = clamp(1 + dt / 1.6); add(g, () => { glyphRing(g, x, y - 4, 22, t * 3, C.red, 0.35 + 0.55 * u, { flat: 0.45, rings: 2, speed: 1.2 }); glow(g, x, y - 4, 40 + 20 * u, C.violet, 0.2 * u * (0.6 + 0.4 * Math.sin(t * 30))); }); return; }
  const k = clamp(dt / 2.2), fl = clamp(1 - dt / 0.22);
  smokePuffs(g, x, y, 260 * sm(clamp(dt / 3.5)), dt * 0.25 + 0.3, { n: 14, a: 0.6 * (1 - 0.4 * k), r0: 30, r1: 90, col: mix(C.smoke, C.rust_d, 0.35), drift: 50, speed: 0.12 });
  add(g, () => { glow(g, x, y - 10, 50 + 210 * sm(clamp(dt / 0.5)), C.gold, 0.8 * (1 - k)); glow(g, x, y - 8, 24 + 90 * sm(clamp(dt / 0.4)), C.white, 0.9 * fl); glow(g, x, y - 30, 40 + 80 * sm(clamp(dt / 0.7)), C.red, 0.5 * (1 - k)); if (dt < 1.6) glyphRing(g, x, y - 6, 20 + dt * 140, dt * 4, C.violet, 0.8 * (1 - dt / 1.6), { flat: 0.4, rings: 2 }); });
  for (let i = 0; i < 34; i++) {                                         // debris on ballistic arcs
    const an = -Math.PI / 2 + (hash(i * 3) - 0.5) * 2.4, sp = 90 + hash(i * 5) * 190, ux = Math.cos(an) * sp * dt, uy = Math.sin(an) * sp * dt + 0.5 * 190 * dt * dt, rr = (2 + hash(i * 7) * 6), rot = dt * (hash(i) - 0.5) * 9 + i;
    if (y + uy > y + 200) continue; const px = x + ux, py = y + uy, c = [C.rust, C.steel, C.rust_d, C.gold][i % 4];
    fillPoly(g, [[-rr, -rr * 0.4], [rr, -rr * 0.6], [rr * 0.7, rr * 0.5], [-rr * 0.8, rr * 0.4]].map(([a, b]) => [px + a * Math.cos(rot) - b * Math.sin(rot), py + a * Math.sin(rot) + b * Math.cos(rot)]), c);
    if (dt < 1.2) rect(px - 1, py - 1, 2, 2, rgba(C.gold, 1 - dt / 1.2), g);
  }
}
// ---- a garbage ship: a round turtle-shell hull, glyph arrays glowing in five colours on its back, hatches on the side. o = {x, y (waterline of the shell), w (half width), h (dome height), haze 0..1, seed, open 0..1 (hatches), junk 0..1}
const GL5 = () => [C.glow, C.violet, C.gold, C.red, C.white];
function ship(g, o, t) {
  const x = o.x, y = o.y, w = o.w, h = o.h, hz = o.haze || 0, sd = o.seed || 1, hull = mix(mix(C.dusk, C.steel, 0.35), C.haze_l, hz), hullD = mix(mix(C.night, C.dusk, 0.6), C.haze, hz * 0.85), rimC = mix(C.ice, C.haze_l, hz);
  const dome = [], n = 40; for (let i = 0; i <= n; i++) { const u = -1 + 2 * i / n; dome.push([x + u * w, y - h * Math.pow(1 - u * u, 0.62)]); }
  const bandH = h * 0.26, band = [[x - w, y], [x + w, y], [x + w * 0.93, y + bandH * 0.9], [x + w * 0.62, y + bandH * 1.35], [x - w * 0.62, y + bandH * 1.35], [x - w * 0.93, y + bandH * 0.9]];
  fillPoly(g, band, hullD);                                                                      // the hull band under the shell
  g.save(); g.beginPath(); dome.forEach(([px, py], i) => (i ? g.lineTo(px, py) : g.moveTo(px, py))); g.closePath(); const gr = g.createLinearGradient(x - w * 0.6, y - h, x + w * 0.5, y); gr.addColorStop(0, mix(hull, C.ice, 0.18 * (1 - hz))); gr.addColorStop(1, hullD); g.fillStyle = gr; g.fill(); g.clip();
  // shell plates: curved seams
  for (let r = 1; r <= 4; r++) { const k = r / 5; for (let i = 0; i <= 60; i++) { const u = -1 + 2 * i / 60, py = y - h * k * Math.pow(Math.max(0, 1 - u * u), 0.62); rect(x + u * w * (1 - 0.05 * k), py, 1.6, 1, rgba(C.ink, 0.28), g); } }
  for (let i = -5; i <= 5; i++) limb(g, x + i * w * 0.18, y, x + i * w * 0.07, y - h * 0.95, 1, rgba(C.ink, 0.22));
  // glyph cells in five colours (each region of the shell has its own colour)
  const cols = GL5(), step = Math.max(4, w / 26);
  g.globalCompositeOperation = "lighter";
  for (let gx = -0.94; gx < 0.95; gx += step / w) for (let gy = 0.08; gy < 0.96; gy += step / h * 1.05) {
    const yb = Math.pow(Math.max(0, 1 - gx * gx), 0.62); if (gy > yb * 0.94) continue;
    const reg = Math.floor((gx + 1) * 3.2) * 5 + Math.floor(gy * 5), hv = hash(reg * 2.7 + sd), col = cols[Math.floor(hv * 5)];
    if (hash(gx * 91 + gy * 57 + sd) < 0.42) continue;
    const px = x + gx * w, py = y - h * gy, tw = 0.5 + 0.5 * Math.sin(t * (1.5 + hv * 2) + gx * 9 + gy * 6 + sd);
    const sz = step > 6 ? 2.2 : 1.6; rect(px, py, sz, sz, rgba(mix(col, C.haze_l, hz * 0.5), (0.4 + 0.5 * tw) * (1 - hz * 0.45)), g);
    if (hash(gx * 13 + gy * 31 + sd) > 0.84) glow(g, px, py, step * 2.2, col, 0.18 * tw * (1 - hz * 0.5));
  }
  g.globalCompositeOperation = "source-over";
  g.restore();
  for (let i = 0; i < n; i++) limb(g, dome[i][0], dome[i][1], dome[i + 1][0], dome[i + 1][1], 1.5, rimC);                  // the lit top edge
  limb(g, x - w, y, x + w, y, 1, mix(C.ink, hullD, 0.4));
  // hatches on the band
  const nh = o.hatches == null ? 4 : o.hatches, op = o.open == null ? 1 : o.open;
  for (let i = 0; i < nh; i++) {
    const hx = x + (-0.62 + 1.24 * (i + 0.5) / nh) * w, hw = w * 0.1 * (0.6 + 0.4 * op), hy = y + bandH * 0.45;
    rect(hx - hw, hy, hw * 2, bandH * 0.65 * (0.3 + 0.7 * op), mix(C.ink, C.rust_d, 0.4 * (1 - hz)), g);
    if (op > 0.3) { add(g, () => glow(g, hx, hy + bandH * 0.4, hw * 2.4, C.gold, 0.22 * op * (1 - hz))); }
  }
  for (let i = 0; i <= 12; i++) rect(x - w * 0.9 + i * w * 0.15, y + 2, 2, 2, mix(C.steel, C.haze_l, hz), g);                  // rivets
  // junk pouring from the hatches
  if ((o.junk == null ? 1 : o.junk) > 0 && op > 0.4) for (let i = 0; i < nh; i++) {
    const hx = x + (-0.62 + 1.24 * (i + 0.5) / nh) * w, hw = w * 0.1;
    { const gr2 = g.createLinearGradient(0, y + bandH, 0, y + bandH + (o.fall || 380)); gr2.addColorStop(0, rgba(mix(C.rust, C.haze, hz * 0.6), 0.13 * op)); gr2.addColorStop(1, rgba(C.smoke, 0)); g.fillStyle = gr2; g.fillRect(hx - hw * 0.9, y + bandH, hw * 1.8, o.fall || 380); }
    for (let j = 0; j < 12; j++) { const u = (((t * (0.38 + 0.08 * hash(i * 3 + j)) + hash(i * 17 + j * 5 + sd)) % 1) + 1) % 1, py = y + bandH + u * (o.fall || 380), px = hx + (hash(i * 5 + j * 3) - 0.5) * hw * 1.6 + Math.sin(u * 7 + j) * 3 * u, r = (1.6 + hash(j + i * 9) * 3.2) * (w / 130 + 0.4), c = mix([C.rust, C.steel, C.rust_d, C.dusk][j % 4], C.haze, hz * 0.7 + u * 0.35);
      const rot = u * 12 + j; fillPoly(g, [[-r, -r * 0.5], [r, -r * 0.7], [r * 0.8, r * 0.5], [-r * 0.9, r * 0.6]].map(([a2, b2]) => [px + a2 * Math.cos(rot) - b2 * Math.sin(rot), py + a2 * Math.sin(rot) + b2 * Math.cos(rot)]), c); }
  }
}
function ridgeTurbulence(g, t, x0, y0, x1, y1, a = 0.5) {            // violent essence: braided violet and cyan arcs (drawn as dark-saturated lines so they read on the hazy sky)
  for (let i = 0; i < 6; i++) { let px = null; for (let s = 0; s <= 44; s++) { const u = s / 44, wx = lerp(x0, x1, u), wy = lerp(y0, y1, u) + Math.sin(u * 9 + t * 1.8 + i * 1.7) * (10 + 6 * i) * Math.sin(Math.PI * u); if (px) limb(g, px[0], px[1], wx, wy, 1.5, rgba(i % 2 ? mix(C.violet, C.swamp_d, 0.35) : mix(C.glow, C.dusk, 0.45), a * (0.25 + 0.6 * Math.sin(u * 3 + t + i) ** 2))); px = [wx, wy]; } }
  add(g, () => { for (let i = 0; i < 10; i++) { const u = (((t * 0.2 + hash(i)) % 1) + 1) % 1; glow(g, lerp(x0, x1, u), lerp(y0, y1, u) + Math.sin(u * 9 + t * 1.8 + (i % 6) * 1.7) * 14, 14, i % 2 ? C.violet : C.glow, 0.25 * a); } });
}
