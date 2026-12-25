// stage_util.js — shared helpers of stage.html (canvas, maths, pixel blocks, flicker, tiny digit font). Pure functions.
const FW = 1080, FH = 1920;
// CAMERA LIFT (rule «Text sits in the 9:16 safe zone», library/shorts_checklist.md B3): stage.html draws the world higher on screen (SHIFT, per view) so the
// feet land at screen y FEET_Y = 1310 and the captions (theme margin_v 0.23: y 1344..1498) lie on the floor below them, inside the safe zone (bottom 78% = 1498).
// World coordinates do not change; the floor is drawn down to WH so the bottom of the frame is floor, never empty.
const FEET_Y = 1310, WH = FH + 420;
const g = document.getElementById("c").getContext("2d");
const smooth = (v) => { v = clamp(v); return v * v * (3 - 2 * v); };
const hash = (n) => { const s = Math.sin(n * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
function blk(x, y, w, h, c) { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h)); }
// ---- pixel-locked gradients: a vertical gradient is flat bands of 12 px (no smooth blend); colours are interpolated by code
const BAY = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + 0.5) / 16); // 4x4 Bayer matrix, 0..1
function pcol(c) { if (c[0] === "#") { let h = c.slice(1); if (h.length === 3) h = h.split("").map((x) => x + x).join(""); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16), 1]; } const m = c.match(/[\d.]+/g).map(Number); return [m[0], m[1], m[2], m.length > 3 ? m[3] : 1]; }
function gradAt(stops, k) { let i = 0; while (i < stops.length - 2 && k > stops[i + 1][0]) i++; const [o0, c0] = stops[i], [o1, c1] = stops[i + 1], u = clamp((k - o0) / Math.max(1e-6, o1 - o0)), a = pcol(c0), b = pcol(c1); return a.map((v, j) => lerp(v, b[j], u)); }
function vgrad(x, y, w, h, stops) { x = Math.round(x); y = Math.round(y); const B = 12; for (let yy = 0; yy < h; yy += B) { const c = gradAt(stops, Math.min(1, (yy + B / 2) / h)); g.fillStyle = `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${Math.round(c[3] * 100) / 100})`; g.fillRect(x, y + yy, Math.round(w), Math.min(B, h - yy)); } }
function hgrad(x, y, w, h, stops) { x = Math.round(x); y = Math.round(y); const B = 12; for (let xx = 0; xx < w; xx += B) { const c = gradAt(stops, Math.min(1, (xx + B / 2) / w)); g.fillStyle = `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${Math.round(c[3] * 100) / 100})`; g.fillRect(x + xx, y, Math.min(B, w - xx), Math.round(h)); } }
// light falloff profile (1 at the lamp, 0 at the radius) and the stepped, pixel-locked glow: concentric flat steps on the sprite grid LP
function prof(d) { return d < 0.3 ? 1 - 0.28 * (d / 0.3) : d < 0.6 ? 0.72 - 0.42 * ((d - 0.3) / 0.3) : 0.3 * (1 - (d - 0.6) / 0.4); }
function stepq(v, n, cx, cy, seam = 0.12) { const s = v * n; let i = Math.floor(s); const fr = s - i; if (fr > 1 - seam && BAY[(cy & 3) * 4 + (cx & 3)] < (fr - (1 - seam)) / seam) i++; return i / n; } // n flat steps, a 1-2 cell Bayer seam between them
function pglow(x, y, rx, ry, rgb, a, op, n = 4) {
  const c = LP, x0 = Math.floor((x - rx) / c), x1 = Math.ceil((x + rx) / c), y0 = Math.floor((y - ry) / c), y1 = Math.ceil((y + ry) / c);
  g.save(); if (op) g.globalCompositeOperation = op; let last = -1;
  for (let cy = y0; cy < y1; cy++) for (let cx = x0; cx < x1; cx++) {
    const d = Math.hypot((cx * c + c / 2 - x) / rx, (cy * c + c / 2 - y) / ry); if (d >= 1) continue;
    const lv = stepq(prof(d), n, cx, cy, 0.0001); if (lv <= 0) continue;
    if (lv !== last) { g.fillStyle = `rgba(${rgb},${a * lv})`; last = lv; } g.fillRect(cx * c, cy * c, c, c);
  }
  g.restore();
}
// soft radial glow (alpha gradient, never dithered)
function glow(x, y, r, rgb, a, op) {
  const q = g.createRadialGradient(x, y, 0, x, y, r);
  q.addColorStop(0, `rgba(${rgb},${a})`); q.addColorStop(0.35, `rgba(${rgb},${a * 0.55})`); q.addColorStop(0.7, `rgba(${rgb},${a * 0.16})`); q.addColorStop(1, `rgba(${rgb},0)`);
  g.save(); if (op) g.globalCompositeOperation = op; g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore();
}
// lamp flicker 0..1 (1 = steady): smooth between random 14-per-second steps, rare deep dips; amt 0..1
function flick(t, seed, amt) {
  if (!amt) return 1;
  const s = t * 14, i = Math.floor(s), k = smooth(s - i);
  const v = (j) => { const h = hash(j * 1.7 + seed * 31.1); return h > 0.8 ? 0.25 + 0.4 * hash(j + seed) : 1 - 0.18 * hash(j * 3.3 + seed); };
  return 1 - amt * (1 - lerp(v(i), v(i + 1), k));
}
// 3x5 digit font, one glyph = 3 x 5 blocks
const DIG = { "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001", "8": "111101111101111", "9": "111101111001111" };
function digits(str, x, y, u, c) { let cx = x; for (const ch of String(str)) { const p = DIG[ch]; if (!p) { cx += 2 * u; continue; } for (let i = 0; i < 15; i++) if (p[i] === "1") blk(cx + (i % 3) * u, y + Math.floor(i / 3) * u, u, u, c); cx += 4 * u; } }
const digitsW = (str, u) => String(str).length * 4 * u - u;
// a sprite drawn on a temp canvas and tinted (for flat silhouette layers): tint rgba over the drawn pixels only
let _tmp = null;
function tinted(name, dx, dy, s, col, alpha, sx = 0, sy = 0, sw = null, sh = null) {
  const im = spriteImg(name); if (!im || !im.naturalWidth) return;
  sw = sw || im.naturalWidth; sh = sh || im.naturalHeight;
  const w = sw * s, h = sh * s;
  if (!_tmp) _tmp = document.createElement("canvas");
  if (_tmp.width !== w || _tmp.height !== h) { _tmp.width = w; _tmp.height = h; }
  const q = _tmp.getContext("2d"); q.clearRect(0, 0, w, h); q.imageSmoothingEnabled = false; q.drawImage(im, sx, sy, sw, sh, 0, 0, w, h);
  q.globalCompositeOperation = "source-atop"; q.globalAlpha = alpha; q.fillStyle = col; q.fillRect(0, 0, w, h); q.globalAlpha = 1; q.globalCompositeOperation = "source-over";
  g.drawImage(_tmp, Math.round(dx), Math.round(dy));
}
// one tall pine of the "pines" sheet (src 0,0,94,192, trunk foot at the bottom), tinted: x = left edge, footY = ground line
function pineTree(x, footY, s, col, alpha) { // two crops: the sheet keeps a stump and a trunk piece beside the apex
  tinted("pines", x + 30 * s, footY - 192 * s, s, col, alpha, 30, 0, 40, 64); tinted("pines", x, footY - 128 * s, s, col, alpha, 0, 64, 94, 128);
}
// a word-resolved event time may be a number or a list of numbers
const tlist = (v) => v === undefined || v === null ? [] : Array.isArray(v) ? v : [v];

// like actor(), but the grin is closed: the pack's white teeth (pure white pixels in the face rows) become a flat dark mouth line
const _flat = {};
function actorFlat(gg, name, anim, t, x, y, scale, flip, fps, frame) {
  const S = window.SPRITE_SHEET, r = S.rows[anim] || S.rows.idle, [cw, ch] = S.cell, n = r[1], k = frame === undefined ? Math.floor(t * fps) % n : frame % n, key = name + anim + k;
  let c = _flat[key];
  if (!c) {
    const im = spriteImg(name); if (!im || !im.naturalWidth) return;
    c = document.createElement("canvas"); c.width = cw; c.height = ch; const q = c.getContext("2d"); q.imageSmoothingEnabled = false; q.drawImage(im, k * cw, r[0] * ch, cw, ch, 0, 0, cw, ch);
    const d = q.getImageData(0, 0, cw, ch);
    const px = (xx, yy) => (yy * cw + xx) * 4, white = (i) => d.data[i + 3] > 200 && d.data[i] >= 245 && d.data[i + 1] >= 245 && d.data[i + 2] >= 245;
    let x0 = 999, x1 = -1, y0 = 999, y1 = -1;
    for (let yy = 18; yy < 34; yy++) for (let xx = 0; xx < cw; xx++) if (white(px(xx, yy))) { x0 = Math.min(x0, xx); x1 = Math.max(x1, xx); y0 = Math.min(y0, yy); y1 = Math.max(y1, yy); }
    if (x1 >= 0) { // the teeth become skin (the colour just left of them), the lowest row of them a thin dark closed-mouth line
      const sk = px(x0, y0 - 1);
      for (let yy = y0; yy <= y1; yy++) for (let xx = x0; xx <= x1; xx++) { const i = px(xx, yy), j = yy === y1 ? null : sk; if (j === null) { d.data[i] = 150; d.data[i + 1] = 84; d.data[i + 2] = 80; } else { d.data[i] = d.data[j]; d.data[i + 1] = d.data[j + 1]; d.data[i + 2] = d.data[j + 2]; } }
    }
    // eyes: two separate dots. artem / clerk: the dark band across the eyes (a row of navy in x 38..42) becomes skin; taya: the second pixel of each lash pair becomes eye white
    const navy = (i) => d.data[i + 3] > 200 && d.data[i] < 45 && d.data[i + 1] < 40 && d.data[i + 2] < 50;
    if (name === "taya") {
      for (let yy = 25; yy < 30; yy++) { let cnt = 0; for (let xx = 36; xx <= 42; xx++) if (navy(px(xx, yy))) cnt++; if (cnt >= 4) { for (let xx = 37; xx <= 42; xx++) if (navy(px(xx, yy)) && navy(px(xx - 1, yy))) { const i = px(xx, yy); d.data[i] = 251; d.data[i + 1] = 238; d.data[i + 2] = 232; } break; } }
    } else {
      for (let yy = 25; yy < 30; yy++) { let cnt = 0; for (let xx = 38; xx <= 42; xx++) if (navy(px(xx, yy)) || (d.data[px(xx, yy)] < 30 && d.data[px(xx, yy) + 1] < 30)) cnt++; if (cnt >= 3) { for (let xx = 38; xx <= 42; xx++) { const i = px(xx, yy), j = px(xx, yy - 1); if (d.data[i] < 45 && d.data[i + 1] < 40 && d.data[j] > 90) { d.data[i] = d.data[j]; d.data[i + 1] = d.data[j + 1]; d.data[i + 2] = d.data[j + 2]; } } break; } }
    }
    q.putImageData(d, 0, 0); _flat[key] = c;
  }
  const dx = x - (cw / 2) * scale, dy = y - (S.foot || ch) * scale;
  gg.save(); gg.imageSmoothingEnabled = false;
  if (flip) { gg.translate(dx + cw * scale, dy); gg.scale(-1, 1); gg.drawImage(c, 0, 0, cw * scale, ch * scale); } else gg.drawImage(c, dx, dy, cw * scale, ch * scale);
  gg.restore();
}
// forest scroll offset (px): speed, speed_to, speed_t, speed_dur make a smooth stop; a pure function of t
function roadOffset(t, Q) {
  const s0 = Q.speed === undefined ? 260 : Q.speed, s1 = Q.speed_to === undefined ? s0 : Q.speed_to, ts = Q.speed_t || 0, td = Q.speed_dur || 1.5;
  const n = Math.max(1, Math.ceil(t / 0.05)), dt = t / n; let off = 0;
  for (let i = 0; i < n; i++) off += lerp(s0, s1, smooth(((i + 0.5) * dt - ts) / td)) * dt;
  return off;
}

// ---- poses of the characters. The pack has ONE view (three-quarter, facing right: idle / walk / run ...); the other views are DRAWN (assets/sprites/make_views.py, sheet `<who>_v`, same 80x64 cell):
//   front (faces the camera, breathes) | front_talk (mouth moves) | back (back to the camera: looking at a door / into a room) | back_arm (back, right arm left out: the reach arm is drawn over it) |
//   profile (head turned to the other person, mouth shut; faces right, `flip` faces left) | profile_talk (same, the mouth moves)
const VIEW_ANIMS = { front: ["front", 2], front_talk: ["front_talk", 2], back: ["back", 2], back_arm: ["back_arm", 2], profile: ["profile", 1], profile_talk: ["profile", 2] };
const STRIDE = { walk: 22, run: 34 }; // sprite px of ground one full cycle (two steps) of the pack's walk / run covers: a walk's frame follows the DISTANCE walked, so the feet are always in step with the ground
const frameCount = (anim) => VIEW_ANIMS[anim] ? VIEW_ANIMS[anim][1] : (window.SPRITE_SHEET.rows[anim] || window.SPRITE_SHEET.rows.idle)[1];
function frameOf(anim, t, dist, scale, fps) { // the frame number of a pose at second t (a pure function): by distance for walk / run, by time for the rest
  const n = frameCount(anim);
  if (anim === "walk" || anim === "run") return Math.floor(((dist / (STRIDE[anim] * scale)) % 1 + 1) % 1 * n) % n;
  if (anim === "front" || anim === "back" || anim === "back_arm") return Math.floor(t * 1.1) % n; // slow breathing
  if (anim === "front_talk" || anim === "profile_talk") return (Math.floor(t * 5.5 + 1.3 * Math.sin(t * 2.1)) + (Math.floor(t * 1.7) % 2)) % 2; // a talking mouth: open / shut, uneven
  if (anim === "profile") return 0;
  return fps === 0 ? 0 : Math.floor(t * (fps || 8)) % n;
}
// one frame of an actor drawn into a sprite-resolution canvas (cell 80x64, feet on the bottom row, flipped when it faces left)
function drawCell(gg, a) { // the face of a standing / walking figure is drawn (make_views.py): `_v` = drawn views, `_w` = the pack's idle / walk / run with a redrawn head; suffix by expression
  const S = window.SPRITE_SHEET, [cw, ch] = S.cell, v = VIEW_ANIMS[a.anim], sx = a.face || "";
  if (v) { const k = a.fr % v[1]; sprite(gg, a.who + "_v" + sx, 0, 0, 1, a.flip, k * cw, S.views[v[0]][0] * ch, cw, ch); return; }
  const r = S.rows[a.anim] || S.rows.idle;
  if (a.anim === "idle" || a.anim === "walk" || a.anim === "run") { sprite(gg, a.who + "_w" + sx, 0, 0, 1, a.flip, (a.fr % r[1]) * cw, r[0] * ch, cw, ch); return; }
  (a.mouth === "flat" ? actorFlat : actor)(gg, a.who, a.anim, 0, cw / 2, S.foot || ch, 1, a.flip, 0, a.fr);
}
