// _kino.js — the stage: a 270x480 pixel grid shown at 4x on a 1080x1920 canvas; places are 3D renders turned into pixels, heroes are the vector rig.
"use strict";
window.CANVAS_ONLY = true;
let P = PARAMS; const K = 4, _cv = document.getElementById("cv"), O = _cv.getContext("2d", { willReadFrequently: true }), F = layer(), f = F.getContext("2d", { willReadFrequently: true });
const IM = {}; document.querySelectorAll("img[data-n]").forEach((i) => { IM[i.dataset.n] = i; });
O.imageSmoothingEnabled = false;
const big = (src, w = W, h = H) => { const c = layer(w * K, h * K), x = c.getContext("2d"); x.imageSmoothingEnabled = false; x.drawImage(src, 0, 0, w * K, h * K); return c; };
const R4 = Math.round, q4 = (v) => R4(v * K) / K;                      // positions snap to screen pixels, not to grid pixels: slow motion stays smooth
const memos = [{}, {}, {}]; let memo = memos[0]; const once = (k, fn) => memo[k] || (memo[k] = fn());
const TINT = { cyan: "#5fd8ff", red: "#ff6f8c", violet: "#8a6cff", ice: "#dff4ff", crimson: "#ff2f55" }, tint = (c) => TINT[c] || c;
const wh = (i, s = 0) => hash(i * 3.17 + s * 17.3);
// ---------- places. floor: where the feet stand; light: LIGHT key; moon: for the rays; clouds: [strip, y, speed]
const PLACES = {
  slab: { sky: "sky_dusk", clouds: [["cl_far", 108, 1.2], ["cl_mid", 34, 2.4]], light: "dusk", moon: [200, 96], floor: 322, mist: "#7fa6ea", motes: "#8fd8ff" },
  lake: { sky: "sky_dusk", clouds: [["cl_far", 108, 1.2], ["cl_mid", 30, 2.4]], light: "swamp", moon: [200, 96], floor: 324, mist: "#a58cff", motes: "#c9a8ff" },
  canyon: { sky: "sky_dusk", clouds: [], light: "dusk", moon: [200, 96], floor: 320, mist: "#6f97dc", motes: "#8fd8ff" },
  dump: { sky: "sky_dusk", clouds: [["cl_far", 108, 1.2], ["cl_mid", 30, 2.4]], light: "dusk", moon: [200, 96], floor: 322, mist: "#7fa6ea", motes: "#8fe8ff" },
  road: { sky: "sky_dusk", clouds: [["cl_far", 108, 1.2], ["cl_mid", 34, 2.4]], light: "dusk", moon: [200, 96], floor: 320, mist: "#7fa6ea", motes: "#8fd8ff" },
  horizon: { sky: "sky_dusk", clouds: [["cl_far", 120, 1.2], ["cl_mid", 60, 2.4]], light: "dusk", moon: [200, 96], floor: 400, w: 450, mist: "#7fa6ea", motes: "#8fd8ff" },
  ridge: { sky: "sky_red", clouds: [["cl_red", 96, 2.2]], light: "red", moon: [135, 176], floor: 320, mist: "#c23560", motes: "#ff8aa8" },
  bridge: { sky: "sky_dusk", clouds: [["cl_far", 104, 1.2]], light: "dusk", moon: [200, 96], floor: 324, mist: "#6f97e6", motes: "#8fd8ff" },
  bridge_hit: { sky: "sky_dusk", clouds: [["cl_far", 104, 1.2]], light: "dusk", moon: [200, 96], floor: 324, mist: "#6f97e6", motes: "#8fd8ff" },
  rails: { sky: "sky_dusk", clouds: [["cl_far", 118, 1.2]], light: "train", floor: 322, mist: "#7fa6ea", motes: "#bff0ff" },
  school: { sky: "sky_day", clouds: [["cl_dayfar", 96, 1.0], ["cl_day", 30, 2.0]], light: "day", floor: 330, mist: "#e6f2ff", motes: "#ffffff" },
  godfall: { sky: "sky_red", clouds: [["cl_red", 96, 2.2]], light: "red", moon: [135, 176], floor: 330, mist: "#c23560", motes: "#ffb0c4" },
  sky: { sky: "sky_dusk", clouds: [["cl_far", 150, 3], ["cl_mid", 250, 7], ["cl_near", 330, 16]], light: "dusk", moon: [200, 96], floor: 400, mist: "#7fa6ea", motes: "#8fd8ff" },
};
Object.assign(LIGHT, {
  dusk: { x: 0.6, y: -0.8, amb: ["#c2cdf6", "#7f86cc"], rim: [{ c: "#dff4ff", x: 0.8, y: -0.62, w: 5.2, a: 0.95 }, { c: "#7d6bff", x: -0.95, y: -0.05, w: 3.2, a: 0.5 }], ink: "#070920" },
  swamp: { x: 0.6, y: -0.8, amb: ["#c4c6f6", "#9a78dc"], rim: [{ c: "#e6efff", x: 0.8, y: -0.62, w: 5.2, a: 0.92 }, { c: "#b07cff", x: -0.7, y: 0.6, w: 4.4, a: 0.75 }], fill: { c: "#8a4dff", a: 0.34, h: 130 }, ink: "#0b0626" },
  red: { x: 0, y: -1, amb: ["#94609c", "#543670"], rim: [{ c: "#ffb3c8", x: 0.55, y: -0.8, w: 5, a: 0.95 }, { c: "#ff4d78", x: -0.7, y: -0.6, w: 4.2, a: 0.85 }], ink: "#0a0418" },
  face: { x: 0.6, y: -0.8, amb: ["#d3dbfb", "#9aa0dc"], rim: [{ c: "#e6f6ff", x: 0.8, y: -0.55, w: 5, a: 0.95 }, { c: "#7d6bff", x: -0.95, y: 0, w: 3.4, a: 0.5 }], ink: "#070920" },
  under: { x: 0.15, y: 0.9, amb: ["#a4b2ee", "#7f95e0"], rim: [{ c: "#7ff0ff", x: 0.2, y: 0.85, w: 8, a: 0.95 }, { c: "#dff4ff", x: 0.8, y: -0.6, w: 3.6, a: 0.75 }], fill: { c: "#58d8ff", a: 0.24, h: 330 }, ink: "#070920" },
  train: { x: 0.85, y: -0.3, amb: ["#aebdf0", "#6f7cc4"], rim: [{ c: "#f2fdff", x: 0.95, y: -0.25, w: 9, a: 1 }, { c: "#5fd8ff", x: 0.4, y: 0.85, w: 4.5, a: 0.7 }], ink: "#060820" },
  ghost: { x: 0.2, y: -0.9, amb: ["#a9f0ff", "#5f86ff"], rim: [{ c: "#f4ffff", x: 0.7, y: -0.6, w: 6, a: 0.95 }, { c: "#58e6ff", x: -0.9, y: -0.2, w: 6, a: 0.85 }], ink: "#0e2a7c" },
  ghostly: { x: -0.6, y: -0.5, amb: ["#b9d4fb", "#7f92e0"], rim: [{ c: "#7ff0ff", x: -0.9, y: -0.35, w: 7.5, a: 0.95 }, { c: "#dff4ff", x: 0.8, y: -0.6, w: 3.6, a: 0.75 }], ink: "#070920" },
  day: { x: -0.6, y: -0.8, amb: ["#ffffff", "#ccd9f6"], rim: [{ c: "#ffffff", x: -0.8, y: -0.62, w: 5, a: 0.95 }, { c: "#8fb4f4", x: 0.95, y: 0.1, w: 3.4, a: 0.5 }], ink: "#141a44" },
  boom: { x: -0.7, y: -0.4, amb: ["#cfe0ff", "#8a90d8"], rim: [{ c: "#c9fbff", x: -0.95, y: -0.2, w: 7, a: 1 }, { c: "#dff4ff", x: 0.8, y: -0.6, w: 4, a: 0.8 }], ink: "#070920" },
});
let PL, FR, BLUR, ZOOM; const SETS = [PARAMS]; for (let q = PARAMS.then; q; q = q.then) SETS.push({ plates: undefined, _mouth: PARAMS._mouth, _shotT: PARAMS._shotT, ...q });
function useSet(i) { P = SETS[i]; memo = memos[i]; PL = PLACES[P.place] || PLACES.slab; FR = P.frame || (P.scene === "watch" || P.scene === "cpuhand" || P.scene === "find" || P.scene === "palm" ? "insert" : "wide"); BLUR = P.blur ?? { wide: 0, mid: 1.15, two: 0.9, close: 1.9, insert: 2.2 }[FR] ?? 0; ZOOM = P.zoom || { wide: 1, mid: 1.42, two: 1.26, close: 1.9, insert: 2.1 }[FR] || 1; }
useSet(0);
// ---------- background
function paintSky(c, t, cam) { c.drawImage(IM[PL.sky], 0, 0); }
function cloudStrip(ctx, n, y, off, k) { const im = IM[n]; if (!im) return; const w = im.width, x = ((off % w) + w) % w; ctx.drawImage(im, R4((x - w) * k), R4(y * k), w * k, im.height * k); if (x < W + 2) ctx.drawImage(im, R4(x * k), R4(y * k), w * k, im.height * k); }
function backdrop(t, cam) {
  if (FR === "wide") {
    O.drawImage(once("sky", () => big(IM[PL.sky])), 0, 0);
    for (const [n, y, v] of PL.clouds) cloudStrip(O, n, y, 200 + v * t - cam * 0.05, K);
    fleet(t, cam);
    const bw = PL.w || W; if (IM[P.place]) O.drawImage(once("bg", () => big(IM[P.place], bw)), -R4((cam + (bw - W) / 2) * K), 0);
    if (IM[P.place + "_em"]) { O.save(); O.globalCompositeOperation = "lighter"; O.globalAlpha = 0.34 + 0.24 * noise1(t * 1.3, 3) + 0.1 * noise1(t * 6, 5); O.drawImage(IM[P.place + "_em"], -R4((cam + (bw - W) / 2) * K), 0, bw * K, H * K); O.restore(); }
  } else {
    const b = once("bgz", () => {                                       // the same place, nearer and out of focus
      const a = layer(), x = a.getContext("2d"); x.drawImage(IM[PL.sky], 0, 0); for (const [n, y] of PL.clouds) cloudStrip(x, n, y, 200, 1); const bw = PL.w || W; if (IM[P.place]) x.drawImage(IM[P.place], -(bw - W) / 2 - (P.cam || 0), 0);
      const z = layer(), c = z.getContext("2d"), fc = P.focus || [135, 215], fx = clamp(fc[0], W / 2 / ZOOM + 3, W - W / 2 / ZOOM - 3), fy = clamp(fc[1], H * 0.46 / ZOOM + 3, H - H * 0.54 / ZOOM - 3); c.filter = `blur(${BLUR}px)`; c.imageSmoothingQuality = "high"; c.drawImage(a, W / 2 - fx * ZOOM, H * 0.46 - fy * ZOOM, W * ZOOM, H * ZOOM);
      const dx = W / 2 - fx * ZOOM, dy = H * 0.46 - fy * ZOOM; if (dy + H * ZOOM < H || dx > 0 || dx + W * ZOOM < W) { c.filter = `blur(${BLUR}px)`; c.globalCompositeOperation = "destination-over"; c.drawImage(a, 0, 0, W, H, -20, -20, W + 40, H + 40); c.globalCompositeOperation = "source-over"; }
      c.filter = "none"; const g2 = c.createLinearGradient(0, H * 0.5, 0, H); g2.addColorStop(0, "rgba(6,8,34,0)"); g2.addColorStop(1, "rgba(6,8,34,.62)"); c.fillStyle = g2; c.fillRect(0, 0, W, H); if (P.dim) { c.fillStyle = `rgba(6,8,34,${P.dim})`; c.fillRect(0, 0, W, H); } return big(z);
    }); O.drawImage(b, 0, 0); if (P.fleet) fleet(t, 0);
  }
}
function shipAt(ctx, n, x, y, s, flip, a = 1) { const im = IM[n], w = im.width * s, h = im.height * s; ctx.save(); ctx.globalAlpha = a; ctx.translate(R4(x * K), R4(y * K)); if (flip) ctx.scale(-1, 1); ctx.drawImage(im, -R4(w * K / 2), -R4(h * K / 2), R4(w * K), R4(h * K)); ctx.restore(); }
function fleet(t, cam) {
  const Q = P.fleet; if (!Q) return; const n = Q.n || 6, lv = Q.leave ? Math.max(0, (t - Q.leave[0]) / Q.leave[1]) ** 2 : 0;      // leave: [from, seconds] - they gather speed and go
  for (let i = 0; i < n; i++) { const k = wh(i, 41), s = (Q.s || 1) * (0.16 + 0.3 * (i / Math.max(1, n - 1)) ** 1.4), v = (Q.v ?? -5) * (0.5 + s * 2.2), sp = 340, x = ((wh(i, 7) * sp + i * 71 + v * t + (Q.x || 0)) % sp + sp) % sp - 35, y = (Q.y || 44) + (wh(i, 9) - 0.4) * (Q.h || 60) + Math.sin(t * 0.7 + i) * 0.8;
    if (lv < 3) shipAt(O, "ship_side", x - cam * s * 0.4 + Math.sign(v) * lv * (300 + 120 * k), y - lv * 34, s / (1 + lv * 0.9), v < 0, 1);
    O.save(); O.globalAlpha = 0.5 * (1 - s); O.globalCompositeOperation = "source-atop"; O.restore();
  }
}
// ---------- light at full resolution
function glow(x, y, r, c, a, sy = 1) { if (a <= 0.003) return; O.save(); O.globalCompositeOperation = "lighter"; O.translate(x * K, y * K); O.scale(1, sy); const R = r * K, q = O.createRadialGradient(0, 0, 0, 0, 0, R); q.addColorStop(0, rgba(c, a)); q.addColorStop(0.35, rgba(c, a * 0.42)); q.addColorStop(0.7, rgba(c, a * 0.1)); q.addColorStop(1, rgba(c, 0)); O.fillStyle = q; O.fillRect(-R, -R, R * 2, R * 2); O.restore(); }
function rays(t) {
  if (P.rays === false || !PL.moon) return; const [mx, my] = PL.moon, a0 = P.rays || (FR === "wide" ? 0.085 : 0.07); O.save(); O.globalCompositeOperation = "lighter"; O.translate(mx * K, my * K);
  for (let i = 0; i < 6; i++) { const an = 1.42 + i * 0.2 + Math.sin(t * 0.13 + i * 2) * 0.03, w = 0.035 + 0.03 * wh(i, 3), L = 2100, a = a0 * (0.55 + 0.45 * noise1(t * 0.35 + i * 9, 2)), q = O.createLinearGradient(0, 0, Math.cos(an) * L, Math.sin(an) * L); q.addColorStop(0.04, rgba("#bfe0ff", a)); q.addColorStop(0.75, rgba("#6fa0ff", 0)); O.fillStyle = q; O.beginPath(); O.moveTo(Math.cos(an - w * 0.3) * 120, Math.sin(an - w * 0.3) * 120); O.lineTo(Math.cos(an - w) * L, Math.sin(an - w) * L); O.lineTo(Math.cos(an + w) * L, Math.sin(an + w) * L); O.lineTo(Math.cos(an + w * 0.3) * 120, Math.sin(an + w * 0.3) * 120); O.fill(); } O.restore();
}
const FOGT = (c, s) => once("fog" + c + s, () => { const z = layer(256, 64), x = z.getContext("2d"), d = x.createImageData(256, 64), q = h2r(c); for (let y = 0; y < 64; y++) for (let i = 0; i < 256; i++) { let v = 0, a = 0.5, p = 4; for (let o = 0; o < 4; o++) { const X = i / 256 * p, Y = y / 64 * p * 0.5, xi = Math.floor(X), yi = Math.floor(Y), fx = smooth(X - xi), fy = smooth(Y - yi), h = (m, n) => hash((m % p) * 7.1 + n * 31.7 + o * 101 + s * 13); v += a * mixn(mixn(h(xi, yi), h(xi + 1, yi), fx), mixn(h(xi, yi + 1), h(xi + 1, yi + 1), fx), fy); a *= 0.55; p *= 2; } const e = Math.sin(Math.PI * y / 63) ** 1.3, k = (y * 256 + i) * 4; d.data[k] = q[0]; d.data[k + 1] = q[1]; d.data[k + 2] = q[2]; d.data[k + 3] = 255 * clamp((v - 0.42) * 2.6) * e; } x.putImageData(d, 0, 0); return z; });
function fog(ctx, t, y, h, a, v, c = PL.mist, s = 1) { const im = FOGT(c, s), w = 420, x = ((v * t) % w + w) % w; ctx.save(); ctx.globalAlpha = a; ctx.imageSmoothingEnabled = true; for (const k of [x - w, x]) ctx.drawImage(im, k, y, w, h); ctx.restore(); }
function motes(t, n = 26, c = PL.motes) { for (let i = 0; i < n; i++) { const v = 3 + wh(i, 5) * 7, y = H - ((wh(i, 1) * H + v * t * 1.4) % (H + 20)), x = wh(i, 2) * W + Math.sin(t * 0.5 + i) * 9 + noise1(t * 0.3 + i, 8) * 8, a = clamp(0.5 + 0.5 * Math.sin(t * (1 + wh(i, 6)) + i * 2)), big_ = FR !== "wide" && i % 3 === 0; f.fillStyle = rgba(c, a * 0.8); f.fillRect(x, y, 1, 1); if (big_) { f.fillStyle = rgba(c, a * 0.12); f.beginPath(); f.arc(x, y, 5 + wh(i, 9) * 7, 0, TAU); f.fill(); } else if (i % 4 === 0) glow(x + 0.5, y + 0.5, 6, c, a * 0.32); } }
const VIG = () => once("vig", () => { const c = layer(W * K, H * K), x = c.getContext("2d"), a = P.vig ?? 0.5, q = x.createRadialGradient(W * K / 2, H * K * 0.45, W * K * 0.5, W * K / 2, H * K * 0.47, H * K * 0.66); q.addColorStop(0, "rgba(4,4,24,0)"); q.addColorStop(1, `rgba(4,4,24,${a})`); x.fillStyle = q; x.fillRect(0, 0, W * K, H * K); const b = x.createLinearGradient(0, 0, 0, 260); b.addColorStop(0, `rgba(4,4,24,${a * 0.7})`); b.addColorStop(1, "rgba(4,4,24,0)"); x.fillStyle = b; x.fillRect(0, 0, W * K, 260); return c; });
function flushF() { O.drawImage(F, 0, 0, W * K, H * K); f.clearRect(0, 0, W, H); }
// ---------- the voice: how open the mouth is (a string of digits, 30 a second, put in by the render)
function talkAt(t) { const m = P._mouth; let o; if (m) { const i = Math.floor(t * 30), v = (k) => +(m[clamp(k, 0, m.length - 1)] || 0); o = (v(i - 1) + 2 * v(i) + v(i + 1)) / 36; } else o = clamp(0.5 + 0.7 * noise1(t * 7.3, 1)) * (noise1(t * 1.1, 4) > -0.6 ? 1 : 0); return { o: clamp(o * 0.95), w: noise1(t * 6.1, 2) }; }
// ---------- actors. keys: [[t, pose, emo], ...]; way: [[t, x, gy?], ...]; gait while moving
function actor(q, t, lt) {
  if ((q.untilT != null && t > q.untilT) || (q.fromT != null && t < q.fromT)) return;
  const c = CAST[q.id], ks = q.keys || [[-9, q.pose || "stand", q.emo || "calm"]]; let i = 0; while (i < ks.length - 1 && t >= ks[i + 1][0]) i++;
  const cur = ks[i], prev = ks[Math.max(0, i - 1)], k = i ? clamp((t - cur[0]) / (cur[3] || 0.36)) : 1; let x = q.x, gy = q.gy, moving = 0;
  if (q.way) { const w = q.way; let j = 0; while (j < w.length - 1 && t >= w[j + 1][0]) j++; const a = w[j], b = w[Math.min(j + 1, w.length - 1)], u = b[0] > a[0] ? clamp((t - a[0]) / (b[0] - a[0])) : 0; x = mixn(a[1], b[1], u); if (a[2] != null) gy = mixn(a[2], b[2] ?? a[2], u); moving = u > 0 && u < 1 && Math.abs(b[1] - a[1]) > 1 ? Math.sign(b[1] - a[1]) : 0; }
  let air = q.air; if (q.arcs) { for (const [a, b, x0, y0, x1, y1, h] of q.arcs) if (t >= a) { const u = clamp((t - a) / (b - a)); x = mixn(x0, x1, u); gy = mixn(y0, y1, u) - 4 * h * u * (1 - u); air = u < 1 || y1 < PL.floor - 4; } }
  let dir = q.dir || (moving || 1), thin = 1;
  for (const [a, d] of q.dirs || (q.turn != null ? [[-9, dir], [q.turn, -dir]] : [])) { const u = (t - a) / 0.13; if (u >= 0) { const was = dir; dir = u < 0.5 && a > 0 ? was : d; if (a > 0 && u < 1 && was !== d) thin = Math.max(0.62, Math.abs(1 - 2 * u)); } }   // a turn: the figure narrows and opens the other way
  const s = q.s || 0.27, xi = Math.floor(x), fx = x - xi, L = { ...LIGHT[q.light || P.light || (FR === "wide" ? PL.light : PL.light === "dusk" ? "face" : PL.light)] || LIGHT.face }, o = { x: xi, s, dir, thin, t, wind: q.wind ?? P.wind ?? 0.25, goggles: q.gog ? mixn(q.gog[2], q.gog[3], smooth((t - q.gog[0]) / q.gog[1])) : q.goggles, gogglesOn: q.gogglesOn, nolegs: FR === "close" || (FR === "mid" && !q.legs), nosword: q.nosword, tilt: q.tilt, nod: q.nod, lean: q.lean, blink: q.blink };
  if (q.y != null) o.y = q.y; else o.gy = gy ?? PL.floor; if (q.rise) { const u = clamp((t - q.rise[0]) / (q.rise[1] - q.rise[0])); o.gy = mixn(o.gy, q.rise[2], q.rise[3] ? u : smooth(u)); }
  if (moving && q.gait !== 0) { o.pose = q.gait || "run"; o.rate = q.rate; o.ph = q.ph; } else { o.pose = k < 1 ? prev[1] : cur[1]; if (k < 1) { o.pose2 = cur[1]; o.k = k; } if (CYC[o.pose]) { o.rate = q.rate; o.ph = q.ph; if (o.pose2) { o.pose = cur[1]; o.pose2 = null; } } }
  const Ea = EMO[prev[2]] || EMO.calm, Eb = EMO[cur[2]] || EMO.calm; o.E = k < 1 ? mixEmo(Ea, Eb, smooth(k)) : Eb; if (q.talk && !(q.quiet && t < q.quiet)) o.talk = talkAt(lt); if (q.gloom) o.E = { ...o.E, gloom: q.gloom }; if (q.tears || (q.tearsFrom != null && t >= q.tearsFrom && !(q.tearsUntil != null && t > q.tearsUntil))) o.E = { ...o.E, tears: 1 };
  if (q.hold && (q.holdT == null || t >= q.holdT)) { const H_ = HOLD[q.hold]; o[q.holdHand === "f" ? "holdF" : "holdN"] = { f: (w, an) => H_(w, an, t, q), under: q.hold !== "scrap" && q.hold !== "cpu" }; }
  if (q.shiver) o.x += 0;                                               // the picture never shakes
  if (FR === "wide" && !air && !q.ghost) { const c2 = f; floorShadow(c2, x, (o.gy ?? 322) - 1, s * (c.B.waF > 80 ? 190 : 130), 0.62); if (moving && o.pose === "run") for (let j = 0; j < 7; j++) { const u = (t * 2.6 + j / 7) % 1; f.fillStyle = rgba(PL.mist, 0.4 * (1 - u)); f.beginPath(); f.arc(x - dir * (10 + u * 34) + wh(j) * 6, (o.gy ?? 322) - 2 - u * 9 * wh(j, 3), 1 + u * 3.4, 0, TAU); f.fill(); } flushF(); }
  const A = once("actorLayer", () => layer()), a2 = A.getContext("2d"); a2.clearRect(0, 0, W, H);
  if (q.trail) for (let j = 3; j > 0; j--) { const oo = { ...o, x: xi - dir * j * 9 }; lit(() => figure(c, oo), L, a2, { s, x: oo.x, a: 0.12 * (4 - j), edge: 0 }); }
  lit(() => figure(c, o), L, a2, { s, x: xi, hit: q.hitT != null && t >= q.hitT ? clamp(1 - (t - q.hitT) / 0.12) * 0.5 : 0, box: q.box });
  if (q.ghost) ghostPut(A, q, t, R4(fx * K), o); else O.drawImage(A, R4(fx * K), 0, W * K, H * K);
  if (c.eyeGlow) { const py = o.y ?? (o.gy - (solve(c, o).low) * s), [hx, hy] = c.B.head, k = 0.75 + 0.25 * noise1(t * 3 + (c.seed || 0) + x, 4), br = Math.sin(t * 1.95 + (c.seed || 0)) * 2; for (const [ex, a] of [[1.5, 1], [27, 0.8]]) { const X = x + dir * (hx + ex) * s, Y = py + (hy + 9 - br) * s; f.fillStyle = rgba("#ffd9e2", 0.95 * k); f.fillRect(X - 5 * s * a, Y - 1.3 * s, Math.max(1, 10 * s * a), Math.max(1, 2.8 * s)); flushF(); glow(X, Y, Math.max(7, 46 * s), c.eyeGlow, 0.85 * k * a); glow(X, Y, Math.max(3, 14 * s), "#ffc4d2", 0.7 * k * a); } }
  if (q.glowc) glow(x, (o.gy ?? o.y) - 330 * s, 300 * s, tint(q.glowc), 0.16 + 0.05 * Math.sin(t * 5));
}
const HOLD = {
  scrap: (w, an, t, q) => { g.save(); g.translate(w[0] + 2, w[1] - 26); g.rotate(-0.3); const n = q.piece ?? 16; g.drawImage(IM.scrap, (n % 6) * CELL, Math.floor(n / 6) * CELL, CELL, CELL, -52, -52, 104, 104); g.restore(); },
  cpu: (w) => { g.drawImage(IM.cpu, w[0] - 46, w[1] - 84, 96, 96); },
  black: (w, an, t) => { g.save(); g.translate(w[0], w[1]); g.rotate(an); g.scale(1.05, 1.05); g.translate(22, 0); smallBlack(t, { glow: 1, flap: 7, flapA: 0.16 }); g.restore(); },
  pole: (w) => { cel(cut([[w[0] - 5, w[1] - 196], [w[0] + 5, w[1] - 196], [w[0] + 6, w[1] + 238], [w[0] - 6, w[1] + 238]]), ramp("#6a5f86"), { sh: 3, line: 1.6 }); },
  shovel: (w) => { HOLD.pole(w); cel(cut([[w[0] - 20, w[1] - 196], [w[0] + 20, w[1] - 196], [w[0] + 23, w[1] - 262, 3], [w[0], w[1] - 292, 4], [w[0] - 23, w[1] - 262, 4]]), ramp("#8fa1c4"), { sh: 7, hl: 4, line: 1.7 }); },
  hook: (w) => { HOLD.pole(w); const r = ramp("#a9bad6"); cel(cut([[w[0] - 7, w[1] - 190], [w[0] + 8, w[1] - 190], [w[0] + 10, w[1] - 250, 2], [w[0] + 44, w[1] - 262, 8], [w[0] + 52, w[1] - 226, 6], [w[0] + 60, w[1] - 274, -8], [w[0] + 2, w[1] - 282, -14]]), r, { sh: 5, hl: 3, line: 1.7 }); },
  axe: (w) => { HOLD.pole(w); cel(cut([[w[0] - 6, w[1] - 236], [w[0] + 40, w[1] - 262, -4], [w[0] + 58, w[1] - 214, 8], [w[0] + 36, w[1] - 164, 8], [w[0] + 4, w[1] - 186, -5]]), ramp("#b8c6dc"), { sh: 7, hl: 5, line: 1.8 }); },
};
// ---------- plates
function font(px_) { O.font = `${px_}px KinoPix`; }
// the font draws a small Й: a full-size И and a breve of the same pixels (an eighth of the size) over it
function cap(l, x, y, q) { O.fillText(l.replace(/Й/g, "И"), x, y); const w = O.measureText(l.replace(/Й/g, "И")).width, e = q / 8; for (let i = 0; i < l.length; i++) if (l[i] === "Й") { const a = x - w / 2 + O.measureText(l.slice(0, i).replace(/Й/g, "И")).width; O.fillRect(a + e * 1.5, y - e * 2.4, e, e); O.fillRect(a + e * 4.5, y - e * 2.4, e, e); O.fillRect(a + e * 2.5, y - e * 1.4, e * 2, e); } }
function plates(t) {
  for (const p of P.plates || []) {
    const a = t - (p.t || 0); if (a < 0 || (p.untilT != null && t > p.untilT)) continue; const kk = clamp(a / 0.32), e = 1 - (1 - kk) ** 3, out = p.untilT != null ? clamp((p.untilT - t) / 0.2) : 1;
    if (p.kind === "title") { title(p, a); continue; }
    const sz = p.size || 40, lh = sz * 1.45; font(sz); const w = Math.max(...p.lines.map((l) => O.measureText(l).width)) + 76, h = p.lines.length * lh + 44, x = (p.x ?? 135) * K, y = p.y * K;
    O.save(); O.globalAlpha = out; O.translate(x, y + h / 2); O.scale(e, 1); O.fillStyle = "rgba(6,9,34,.84)"; O.fillRect(-w / 2, -h / 2, w, h); O.fillStyle = "rgba(101,217,245,.10)"; O.fillRect(-w / 2, -h / 2, w, 16); O.fillStyle = tint(p.c) || "#65d9f5"; for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { O.fillRect(sx * w / 2 - (sx > 0 ? 40 : 0), sy * h / 2 - (sy > 0 ? 8 : 0), 40, 8); O.fillRect(sx * w / 2 - (sx > 0 ? 8 : 0), sy * h / 2 - (sy > 0 ? 28 : 0), 8, 28); } O.restore();
    O.save(); O.globalAlpha = out * clamp((a - 0.16) / 0.2); O.textAlign = "center"; O.textBaseline = "top"; font(sz); p.lines.forEach((l, i) => { const yy = y + 28 + i * lh, n = Math.floor(clamp((a - 0.16) / 0.45) * l.length + 0.5), s = l.slice(0, n) + " ".repeat(l.length - n); O.fillStyle = "#05061a"; cap(s, x + 4, yy + 4, sz); O.fillStyle = i ? "#a9c9e8" : "#f2f8ff"; cap(s, x, yy, sz); }); O.restore();
  }
}
function title(p, a) {
  const y0 = (p.y ?? 60) * K, sz = p.size || 78, e = clamp(a / 0.5); O.save(); O.textAlign = "center"; O.textBaseline = "top"; let y = y0;
  p.lines.forEach((l, i) => {
    const q = p.sizes?.[i] || sz; font(q); const u = clamp((a - i * 0.14) / 0.42), k = 1 - (1 - u) ** 3, dx = (1 - k) * (i % 2 ? 260 : -260); O.globalAlpha = k;
    O.shadowColor = "rgba(79,200,255,.95)"; O.shadowBlur = 34; O.fillStyle = "#0a1a52"; O.fillText(l, 540 + dx, y); O.shadowBlur = 0; O.lineJoin = "round"; O.lineWidth = 18; O.strokeStyle = "#050720"; O.strokeText(l, 540 + dx, y);
    O.fillStyle = "#2a5cc8"; O.fillText(l, 540 + dx, y + q * 0.09); const gr = O.createLinearGradient(0, y, 0, y + q); gr.addColorStop(0, "#ffffff"); gr.addColorStop(0.46, "#cfeaff"); gr.addColorStop(0.5, "#79bdf6"); gr.addColorStop(1, "#d8f2ff"); O.fillStyle = gr; O.fillText(l, 540 + dx, y); y += q * 1.42;
  });
  const w = 760 * smooth(e); O.globalAlpha = 0.9; O.fillStyle = "#65d9f5"; O.fillRect(540 - w / 2, y + 4, w, 4); O.fillRect(540 - w / 2, y0 - 30, w, 4); O.restore(); if (e > 0) glow(135, (y0 + y) / 2 / K, 120, "#4fa8ff", 0.12 * e, 0.5);
}
