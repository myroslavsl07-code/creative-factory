// sky_bg.js — BACKGROUND layer of sky.html: skyBg(t, P). Needs _px.js, _world.js (HZ, H1, vnoise, mountain, swampBase, swampLive, glowDisc...). No ships, no people.
// Look = the approved graveyard sky, pixel-locked: the same stepped bands (ink -> deep -> night -> dusk -> steel -> steel_l -> HZ lavender), the same moon (164,46), stars, cloud streaks
// (2 thicknesses, drifting 1 px per 2 s, never over the moon). Smooth gradients only on big halos (moon, dust glow). Waves = hard 3-step rings on the 216x384 grid, no blur.
// ONE HORIZON LINE: y=250 in `horizon` and at the start of `rise` (rise: the ground — ridge of junk, smoke bank, swamp — sinks down by ease(t/sinkT); the sky bands stretch with it).
// MODES (P.mode):
//   horizon  (11)  smoke bank (3 tone steps, lit rim on the moon side, cyan glints), far ridge of junk, violet swamp with bubbles and a bent reflection below.
//   rise     (24)  same ground at y=250 at t=0, sinking; sky only afterwards.
//   glyphs   (25)  sky only, slightly darker; faint stepped rings around P.wc.
//   rain     (26)  stepped rings WILD (more bands, faster, brighter), sources P.wc.
//   weave    (27)  stepped rings calm+bright with glyph glints (small plus-shaped, 5 colours) around P.wc, interference gaps.
// OTHER PARAMS: veil (0..1 haze), t0 (time offset), moon (false hides), clouds (false), wc: [[x,y,amp?],...] wave sources (ship hull centres, logical px), waves (0..1), wild (0..1.5), hor, sinkT.
// Caption band y 253..284: rings are 1-3 px steps, no detail needed there.
const _SKY_MODES = {
  horizon: { hor: 250, dark: 0, waves: 0, wc: [] },
  rise:    { hor: 250, dark: 0, waves: 0, wc: [] },
  glyphs:  { hor: 400, dark: 0.12, waves: 0.55, wc: [[108, 40]] },
  rain:    { hor: 400, dark: 0.04, waves: 0, wild: 0, wc: [[40, 70], [112, 36], [176, 84]] },
  weave:   { hor: 400, dark: 0.04, waves: 1, wc: [[178, 205], [70, 80]] },
};
let _skyWave = null;
const _SKY_MOON = [164, 46];
function _skyBands(hor, dk, veil) {
  const cols = [C.ink, mix(C.ink, C.deep, 0.5), C.deep, mix(C.deep, C.night, 0.5), C.night, mix(C.night, C.dusk, 0.5), C.dusk, mix(C.dusk, C.steel, 0.45), C.steel, mix(C.steel, C.steel_l, 0.5), C.steel_l, mix(C.steel_l, HZ, 0.5), HZ, mix(HZ, C.ice, 0.35)]
    .map((c, i, a) => mix(mix(c, C.violet, 0.10 * Math.sin(Math.PI * i / a.length)), dk ? C.ink : c, dk));
  const N = 56, seg = cols.length - 1;   // fine 1-colour steps along the same stops: reads as a smooth gradient, still pixel-locked, no dither
  for (let i = 0; i < N; i++) {
    const u = (i + 0.5) / N * seg, k = Math.min(seg - 1, Math.floor(u)), c0 = mix(cols[k], cols[k + 1], u - k), c = veil ? mix(c0, HZ, veil * 0.4 * i / N) : c0, ya = Math.round(i * hor / N), yb = Math.round((i + 1) * hor / N);
    rect(0, ya, PW, yb - ya, c);
  }
  rect(0, Math.round(hor), PW, PH - Math.round(hor) + 2, mix(HZ, C.ice, 0.35 * 0.5));
}
function _skyWaves(t, srcs, strength, wild, calm) {
  if (!_skyWave) { _skyWave = document.createElement("canvas"); _skyWave.width = PW; _skyWave.height = PH; }
  const wg = _skyWave.getContext("2d", { willReadFrequently: true }), im = wg.createImageData(PW, PH), d = im.data;
  const cy = hex2(C.glow), vi = hex2(C.violet), ic = hex2(C.ice), mx = _SKY_MOON[0], my = _SKY_MOON[1];
  const sp = 0.8 + wild * 1.4, k0 = 0.2 + wild * 0.07, sg2 = 2 * (54 + 22 * wild) * (54 + 22 * wild);
  for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) {
    const md = Math.hypot(x - mx, (y - my) * 1.1); if (md < 30) continue;
    let s = 0, near = 0, hue = 0, ring = 0;
    for (let i = 0; i < srcs.length; i++) {
      const dx = x - srcs[i][0], dy = (y - srcs[i][1]) * 1.15, r = Math.sqrt(dx * dx + dy * dy), env = Math.exp(-(r * r) / sg2) * srcs[i][2];
      const ph = r * k0 - t * sp + i * 1.7 + vnoise(x * 0.04 + y * 0.03, 7) * 1.5, c = Math.cos(ph);
      s += c * env; ring += Math.max(0, c) * env; near += env; hue += Math.sin(ph * 0.5 + i) * env;
    }
    const agree = Math.max(0, Math.min(1, (s / Math.max(0.35, near) + 0.1) / 0.6)), v = ring * agree * strength * (0.6 + 0.5 * wild) * (md < 40 ? (md - 30) / 10 : 1);
    const step = v > 0.5 ? 3 : v > 0.3 ? 2 : v > 0.15 ? 1 : 0;      // hard steps, no blur
    if (!step) continue;
    const m = hue > 0 ? 1 : 0, col = m ? cy : vi, o = (y * PW + x) * 4, a = [0, 0.18, 0.34, 0.55][step];
    d[o] = step === 3 ? ic[0] * 0.4 + col[0] * 0.6 : col[0]; d[o + 1] = step === 3 ? ic[1] * 0.4 + col[1] * 0.6 : col[1]; d[o + 2] = step === 3 ? ic[2] * 0.4 + col[2] * 0.6 : col[2]; d[o + 3] = a * 255;
  }
  wg.putImageData(im, 0, 0); g.imageSmoothingEnabled = false; g.drawImage(_skyWave, 0, 0);
  if (calm) {   // deliberate glyph glints: a bright pixel with a dim plus around it, five colours, slow blink
    const cols = ["#65d9f5", "#7a8cf0", "#4458b0", "#a9c9e8", "#e0566a"];
    for (let i = 0; i < 46; i++) {
      const s0 = srcs[i % srcs.length], rr = 14 + H1(i, 61) * 80, an = H1(i, 62) * 6.283, x = Math.round(s0[0] + Math.cos(an) * rr), y = Math.round(s0[1] + Math.sin(an) * rr * 0.87);
      if (y < 0 || y > 250 || x < 3 || x > PW - 3 || Math.hypot(x - mx, y - my) < 34) continue;
      const b = Math.sin(t * (0.8 + H1(i, 63) * 1.6) + i * 2.3); if (b < 0.55) continue;
      const c = cols[i % 5]; pset(x, y, c); const dim = rgba(c, 0.4); pset(x - 1, y, dim); pset(x + 1, y, dim); pset(x, y - 1, dim); pset(x, y + 1, dim);
    }
  }
}
function _skyGroundStatic(H) {   // far ridge of junk + violet swamp, drawn once on a transparent canvas at horizon H
  mountain({ x0: -2, x1: PW + 2, top: (x) => H - 7 + nz(x, 41, 0.08) * 4 + nz(x, 42, 0.25) * 1.5, bot: () => H + 6, seed: 4, n: 90, size: [3, 8], haze: 0.8, bias: 1.0, dark: 0 });
  swampBase(H + 1, PH + 8);
  for (let i = 0; i < 3; i++) tint(0, H + 1 + i, PW, 1, HZ, 0.3 - i * 0.09);   // lavender bounce right under the horizon
}
function _skyBank(H, t) {      // smoke bank: 3 opaque tone steps (back to front), lit rim on the moon (right) side
  const tones = [mix(mix(C.smoke, HZ, 0.55), C.violet, 0.15), mix(C.smoke, HZ, 0.25), mix(C.smoke, C.ink, 0.45)];
  for (let L = 0; L < 3; L++) {
    const hgt = 40 - L * 10, base = H + 4 - L, sp = 0.03 + L * 0.02;
    for (let x = 0; x < PW; x++) {
      const xx = x * 0.05 + t * sp * 2 + L * 9, hh = hgt * (0.4 + 0.6 * vnoise(xx, 11 + L)) * (0.85 + 0.15 * vnoise(x * 0.17, 3 + L)), top = Math.round((base - hh) / 2) * 2;   // 2-px steps
      rect(x, top, 1, base - top, tones[L]);
      const lit = Math.max(0, Math.min(1, (x - 60) / 100));   // brighter on the right, toward the moon
      pset(x, top, mix(tones[L], C.ice, 0.25 + 0.55 * lit)); if (lit > 0.45 && L < 2) pset(x, top + 1, mix(tones[L], HZ, 0.35));
    }
  }
  // cyan glints under the bank, slow blink (dead glyph flicker of the graveyard)
  for (let i = 0; i < 6; i++) { const f = Math.sin(t * (1.2 + H1(i, 91) * 2) + i * 5); if (f < 0.55) continue; const x = Math.round(6 + H1(i, 92) * (PW - 12)), y = Math.round(H - 4 + H1(i, 93) * 8); rect(x, y, 2, 1, mix(C.glow, C.white, 0.3)); pset(x - 1, y, C.glow_d); pset(x + 2, y, C.glow_d); }
}
function skyBg(t, P) {
  const M = _SKY_MODES[P.mode] || _SKY_MODES.horizon, tt = t + (P.t0 || 0), veil = P.veil || 0;
  const ground = P.mode === "rise" || ((P.mode === "horizon" || !P.mode) && P.ground === true);   // horizon: dusk sky over a dim junk ridge (no water) unless ground:true
  const hz0 = (P.mode === "horizon" || !P.mode) && !ground;
  let H = P.hor || (hz0 ? 340 : M.hor), dy = 0;
  if (P.mode === "rise") { const k = Math.min(1, tt / (P.sinkT || 3)); dy = Math.round(k * k * (3 - 2 * k) * 110); }
  _skyBands(H + dy, M.dark, veil);
  // stars
  for (let i = 0; i < 34; i++) { const x = Math.floor(H1(i, 1) * PW), y = Math.floor(H1(i, 2) * Math.min(H, 250) * 0.42); pset(x, y, i % 4 ? C.steel : C.ice); }
  // dust glow rising behind the bank (large smooth halo)
  if (ground) { const gy = H + dy, gr = g.createLinearGradient(0, gy - 60, 0, gy); gr.addColorStop(0, rgba(C.violet, 0)); gr.addColorStop(1, rgba(mix(C.violet, C.ice, 0.35), 0.4)); g.fillStyle = gr; g.fillRect(0, gy - 60, PW, 60); }
  // sky-only modes: depth in the lower sky = violet horizon glow + a very hazy far ridge of junk peeking at the bottom
  if (hz0) _skyBank(H, tt);
  if (!ground) {
    const lg = g.createLinearGradient(0, 240, 0, PH); lg.addColorStop(0, rgba(C.violet, 0)); lg.addColorStop(1, rgba(mix(C.violet, C.ice, 0.3), 0.32)); g.fillStyle = lg; g.fillRect(0, 240, PW, PH - 240);
    const far = cacheLayer("skyFarRidge", () => mountain({ x0: -2, x1: PW + 2, top: (x) => 322 + nz(x, 51, 0.07) * 8 + nz(x, 52, 0.22) * 3, bot: () => PH + 4, seed: 6, n: 150, size: [4, 11], haze: 0.7, bias: 1.0, dark: 0 }));
    g.globalAlpha = 0.9; g.drawImage(far, 0, 0); g.globalAlpha = 1;
    for (let i = 0; i < 4; i++) tint(0, 318 + i * 2, PW, 2, HZ, 0.22 - i * 0.05);
  }
  // essence waves before clouds and moon, so both stay clean
  const W = P.waves == null ? M.waves : P.waves, wild = P.wild == null ? (M.wild || 0) : P.wild;
  if (W > 0) { const srcs = (P.wc || M.wc).map((s) => [s[0], s[1], s[2] == null ? 1 : s[2]]); if (srcs.length) _skyWaves(tt, srcs, W, wild, P.mode === "weave" || P.mode === "glyphs"); }
  // moon: 3 pixel-locked halo steps + disc + craters (as in sky())
  const [mx, my] = _SKY_MOON;
  if (P.moon !== false) {
    for (let i = 0; i < 3; i++) disc(mx, my, 27 - i * 6, rgba(mix(C.dusk, C.steel, 0.14 * (i + 1)), 0.55));
    disc(mx, my, 10, C.ink); disc(mx, my, 9, mix(C.ice, HZ, 0.2)); disc(mx - 1, my - 1, 8, mix(C.frost, C.ice, 0.35)); ell(mx + 3, my + 2, 3, 2, mix(C.ice, HZ, 0.4)); disc(mx - 3, my + 3, 1, mix(C.ice, HZ, 0.4));
  }
  // clouds: 2 thicknesses, drift 1 px / 2 s, off the moon disc
  if (P.clouds !== false) {
    const drift = Math.floor(tt * 0.5);
    [[10, 78, 120, 2], [60, 62, 90, 2], [-10, 96, 140, 3], [120, 40, 80, 1], [100, 88, 110, 2], [20, 130, 100, 2], [90, 150, 120, 3]].forEach(([x0, y0, len, th], i) => {
      if (y0 > H + dy - 24) return;
      for (let x = 0; x < len; x++) {
        const xx = x0 + x + drift, yy = Math.round(y0 + Math.sin(x * 0.06 + i * 2) * 1.2);
        if (Math.hypot(xx - mx, yy - my) < 14) continue;
        rect(xx, yy, 1, th, mix(C.steel_l, C.violet, 0.28)); pset(xx, yy - 1, mix(HZ, C.frost, 0.2));
      }
    });
  }
  // ground (horizon + rise): ridge of junk + swamp from a cached layer, shifted by dy; bank and swamp life per frame
  if (ground) {
    const gl = cacheLayer("skyGround250", () => _skyGroundStatic(250));
    g.drawImage(gl, 0, dy);
    const Hd = H + dy;
    if (P.mode === "horizon") {
      swampLive(tt, Hd + 1, PH + 8);
      for (let x = 0; x < PW; x++) { const hh = Math.round(2 + 6 * vnoise(x * 0.07 + tt * 0.05, 21)); tint(x, Hd + 6, 1, hh, mix(C.violet, HZ, 0.4), 0.3); }   // bent violet reflection of the bank
      for (let i = 0; i < 14; i++) { const y = Math.round(Hd + 14 + Math.pow(H1(i, 71), 1.2) * 90), x = Math.round(H1(i, 72) * PW + Math.sin(tt * 0.5 + i) * 2), l = Math.round(3 + H1(i, 73) * 10); rect(x, y, l, 1, mix(C.violet, C.ice, 0.35)); }   // ripples
    }
    _skyBank(Hd, tt);
  }
  if (veil > 0) haze(PH * 0.45, PH, HZ, veil * 0.5);
}
