// _px.js — coarse pixel toolkit (from neon-facts: grid 216x384, shown x5 nearest). Everything integer; renderAt(t) pure; t quantised to 12 fps.
// Everything is integer; renderAt(t) is a pure function of t (t is quantised to 12 fps).
const PW = 216, PH = 384, FPS = 12;
const SC = (window.THEME && THEME.scene) || {};
const C = Object.assign({ ink: "#0e1019", white: "#ffffff", bg: "#27232a", panel: "#32313b", line: "#463c5e", muted: "#855395",
  cyan: "#5efdf7", magenta: "#ff5dcc", yellow: "#e8eaf0", blue: "#5f6ee7", night: "#27232a", green: "#8dd894", dgreen: "#4ab9a3" }, SC);
const _cv = document.createElement("canvas");
_cv.width = PW; _cv.height = PH;
_cv.style.cssText = "position:absolute;left:0;top:0;width:1080px;height:1920px;image-rendering:pixelated;image-rendering:crisp-edges";
document.body.appendChild(_cv);
let g = _cv.getContext("2d", { willReadFrequently: true });
g.imageSmoothingEnabled = false;
const MAIN = g;
// Draw fn() into its own transparent PW×PH layer (so a figure can get a rim light pass) and return that canvas.
const _layers = {};
function layer(name, fn) {
  const cv = _layers[name] || (_layers[name] = Object.assign(document.createElement("canvas"), { width: PW, height: PH }));
  const lg = cv.getContext("2d", { willReadFrequently: true }); lg.imageSmoothingEnabled = false; lg.setTransform(1, 0, 0, 1, 0, 0); lg.clearRect(0, 0, PW, PH);
  const keep = g; g = lg; try { fn(); } finally { g = keep; }
  return cv;
}
(function () {
  const st = document.createElement("style");
  st.textContent = `@font-face{font-family:PxFont;src:url(data:font/ttf;base64,${window.PXFONT_B64})}html,body{background:#0e1019}`;
  document.head.appendChild(st);
  document.fonts.load("8px PxFont");
})();

const fr = (t) => Math.floor(t * FPS + 1e-6);       // frame number
const T12 = (t) => fr(t) / FPS;                      // time quantised to 12 fps
const clampi = (v, a, b) => Math.max(a, Math.min(b, v));
const hash = (a, b = 0, c = 0) => { let h = (a * 374761393 + b * 668265263 + c * 2147483647) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// ---------- colour helpers ----------
const hex2 = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
const rgb2 = (a) => "#" + a.map((v) => clampi(Math.round(v), 0, 255).toString(16).padStart(2, "0")).join("");
const mix = (a, b, k) => { const x = hex2(a), y = hex2(b); return rgb2(x.map((v, i) => v + (y[i] - v) * k)); };
const darker = (c, k = 0.15) => mix(c, "#000000", k);
const nightOf = (c, k = 0.42) => mix(mix(c, C.night, k), "#0e1019", 0.12);   // «ночной ряд» палитры
const _nm = {};
const NIGHT = (c, on) => { if (!on) return c; return _nm[c] || (_nm[c] = nightOf(c)); };

// ---------- primitives ----------
function rect(x, y, w, h, c) { g.fillStyle = c; g.fillRect(x | 0, y | 0, w | 0, h | 0); }
function pset(x, y, c) { g.fillStyle = c; g.fillRect(x | 0, y | 0, 1, 1); }
function line(x0, y0, x1, y1, c, w = 1) {
  x0 = Math.round(x0); y0 = Math.round(y0); x1 = Math.round(x1); y1 = Math.round(y1);
  const dx = Math.abs(x1 - x0), dy = -Math.abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1;
  let err = dx + dy; g.fillStyle = c;
  const o = Math.floor(w / 2);
  for (;;) {
    g.fillRect(x0 - o, y0 - o, w, w);
    if (x0 === x1 && y0 === y1) break;
    const e2 = 2 * err;
    if (e2 >= dy) { err += dy; x0 += sx; }
    if (e2 <= dx) { err += dx; y0 += sy; }
  }
}
function disc(cx, cy, r, c) {                       // midpoint circle, no AA (filled)
  g.fillStyle = c;
  let x = r, y = 0, err = 1 - r;
  while (x >= y) {
    g.fillRect(cx - x, cy - y, 2 * x + 1, 1); g.fillRect(cx - x, cy + y, 2 * x + 1, 1);
    g.fillRect(cx - y, cy - x, 2 * y + 1, 1); g.fillRect(cx - y, cy + x, 2 * y + 1, 1);
    y++; if (err < 0) err += 2 * y + 1; else { x--; err += 2 * (y - x) + 1; }
  }
}
function circ(cx, cy, r, c) {                        // 1 px circle outline
  g.fillStyle = c;
  let x = r, y = 0, err = 1 - r;
  while (x >= y) {
    for (const [a, b] of [[x, y], [y, x], [-x, y], [-y, x], [x, -y], [y, -x], [-x, -y], [-y, -x]]) g.fillRect(cx + a, cy + b, 1, 1);
    y++; if (err < 0) err += 2 * y + 1; else { x--; err += 2 * (y - x) + 1; }
  }
}
function ell(cx, cy, rx, ry, c) {                    // filled ellipse by scanlines
  g.fillStyle = c;
  for (let y = -ry; y <= ry; y++) { const w = Math.round(rx * Math.sqrt(1 - (y * y) / (ry * ry + 0.0001))); g.fillRect(cx - w, cy + y, 2 * w + 1, 1); }
}
function poly(pts, c) {                              // scanline polygon fill, integer
  g.fillStyle = c;
  let y0 = Math.min(...pts.map((p) => p[1])), y1 = Math.max(...pts.map((p) => p[1]));
  for (let y = y0; y <= y1; y++) {
    const xs = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      if ((a[1] <= y && b[1] > y) || (b[1] <= y && a[1] > y)) xs.push(a[0] + ((y - a[1]) / (b[1] - a[1])) * (b[0] - a[0]));
    }
    xs.sort((p, q) => p - q);
    for (let i = 0; i + 1 < xs.length; i += 2) g.fillRect(Math.round(xs[i]), y, Math.round(xs[i + 1]) - Math.round(xs[i]) + 1, 1);
  }
}
function box(x, y, w, h, fill, ink = C.ink) {       // outlined rectangle
  rect(x, y, w, h, ink); rect(x + 1, y + 1, w - 2, h - 2, fill);
}
function rbox(x, y, w, h, fill, ink = C.ink) {      // rounded (corner pixels cut)
  rect(x + 1, y, w - 2, h, ink); rect(x, y + 1, w, h - 2, ink);
  rect(x + 2, y + 1, w - 4, h - 2, fill); rect(x + 1, y + 2, w - 2, h - 4, fill);
}
const BAYER = [[0, 2], [3, 1]];
const bayerOn = (x, y, level) => level * 4 > BAYER[y & 1][x & 1];        // ordered dither 2x2 (only for 1-bit "printer" art, never for light)
// LIGHT IS A SMOOTH GRADIENT, NEVER A DITHER GRID. The old dither* names are kept and now draw soft alpha light.
const rgba = (c, a) => { const [r, gg, b] = hex2(c); return `rgba(${r},${gg},${b},${clampi(a * 1000, 0, 1000) / 1000})`; };
function tint(x, y, w, h, c, a) { g.fillStyle = rgba(c, a); g.fillRect(x | 0, y | 0, w | 0, h | 0); }          // flat translucent veil
function vgrad(x, y, w, h, c0, c1) { const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, c0); gr.addColorStop(1, c1); g.fillStyle = gr; g.fillRect(x | 0, y | 0, w | 0, h | 0); }
function dither(x, y, w, h, c, level) { tint(x, y, w, h, c, level); }
function glowDisc(cx, cy, r, c, a) {                 // round soft light: a at the centre -> 0 at r
  const gr = g.createRadialGradient(cx + 0.5, cy + 0.5, 0, cx + 0.5, cy + 0.5, r);
  gr.addColorStop(0, rgba(c, a)); gr.addColorStop(0.45, rgba(c, a * 0.55)); gr.addColorStop(1, rgba(c, 0));
  g.fillStyle = gr; g.fillRect(cx - r, cy - r, 2 * r + 1, 2 * r + 1);
}
function ditherDisc(cx, cy, r, c, level) { glowDisc(cx, cy, r, c, Math.min(0.85, level * 2)); }
function glowPoly(pts, c, a0, a1 = 0) {              // light cone/beam: a0 at its top edge -> a1 at its bottom edge
  const y0 = Math.min(...pts.map((p) => p[1])), y1 = Math.max(...pts.map((p) => p[1]));
  const gr = g.createLinearGradient(0, y0, 0, y1 + 1); gr.addColorStop(0, rgba(c, a0)); gr.addColorStop(1, rgba(c, a1));
  g.fillStyle = gr; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill();
}
function ditherPoly(pts, c, level) { glowPoly(pts, c, Math.min(0.85, level * 2.2), 0); }
function shadow(fn) { /* flat shadow shifted +1,+1 : caller draws shapes in darker colour via fn */ fn(1, 1); }
function haze(y0, y1, c, base = 0.5) { const gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, rgba(c, base)); gr.addColorStop(1, rgba(c, 0)); g.fillStyle = gr; g.fillRect(0, y0, PW, y1 - y0); }
function contactShadow(cx, y, w, c, level) {         // flat shadow: darkens (−22%) whatever is under a flat ellipse
  const ry = 2, x0 = cx - w, wd = 2 * w + 1, tm = g.getTransform(), tx = Math.round(tm.e), ty = Math.round(tm.f), id = g.getImageData(x0 + tx, y - ry + ty, wd, 2 * ry + 1), d = id.data;
  for (let j = -ry; j <= ry; j++) for (let i = -w; i <= w; i++) {
    if ((i * i) / (w * w) + (j * j) / (ry * ry + 0.5) > 1) continue;
    const k = ((j + ry) * wd + (i + w)) * 4; d[k] *= 0.78; d[k + 1] *= 0.78; d[k + 2] *= 0.78;
  }
  g.putImageData(id, x0 + tx, y - ry + ty);
}

// ---------- shaded shapes (outline, shade, rim highlight) ----------
function _spans(pts) {
  const sp = {}, y0 = Math.min(...pts.map((p) => p[1])), y1 = Math.max(...pts.map((p) => p[1]));
  for (let y = y0; y <= y1; y++) {
    const xs = [];
    for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; if ((a[1] <= y && b[1] > y) || (b[1] <= y && a[1] > y)) xs.push(a[0] + ((y - a[1]) / (b[1] - a[1])) * (b[0] - a[0])); }
    xs.sort((p, q) => p - q); sp[y] = [];
    for (let i = 0; i + 1 < xs.length; i += 2) sp[y].push([Math.round(xs[i]), Math.round(xs[i + 1])]);
  }
  return sp;
}
function _in(sp, x, y) { const s = sp[y]; if (!s) return false; for (const [a, b] of s) if (x >= a && x <= b) return true; return false; }
// outlined, shaded polygon: ink outline, 1 px darker shade on the right/bottom, highlight column on the left
function shape(pts, col, o = {}) {
  pts = pts.map((p) => [Math.round(p[0]), Math.round(p[1])]);
  const sp = _spans(pts), dk = o.dark || darker(col, 0.25), hi = o.hi;
  for (const y in sp) for (const [a, b] of sp[y]) for (let x = a; x <= b; x++) {
    const yy = +y, edge = !_in(sp, x - 1, yy) || !_in(sp, x + 1, yy) || !_in(sp, x, yy - 1) || !_in(sp, x, yy + 1);
    const shade = !_in(sp, x + 1, yy + 1) || !_in(sp, x + 1, yy) || !_in(sp, x, yy + 1) || !_in(sp, x + 2, yy);
    const lit = hi && (!_in(sp, x - 2, yy));
    pset(x, yy, edge ? (o.edge || C.ink) : shade ? dk : lit ? hi : col);          // o.edge: optional outline colour (a fringe over hair has no ink seam)
  }
}

// ---------- text: Press Start 2P (PxFont) rasterised to 1 bit ----------
const _tc = document.createElement("canvas"); _tc.width = 400; _tc.height = 60;
const _tg = _tc.getContext("2d", { willReadFrequently: true });
const _tcache = {}, _capTop = {};
function glyphs(str, size) {
  const key = size + "|" + str;
  if (_tcache[key]) return _tcache[key];
  const ready = document.fonts.check(size + "px PxFont");
  _tg.clearRect(0, 0, 400, 60); _tg.font = size + "px PxFont"; _tg.textBaseline = "top"; _tg.fillStyle = "#fff";
  _tg.fillText(str, 2, 2);
  const w = Math.min(400, Math.ceil(_tg.measureText(str).width) + 4);
  const d = _tg.getImageData(0, 0, w, 60).data, pts = [];
  let minx = 999, maxx = -1, miny = 999, maxy = -1;
  for (let y = 0; y < 60; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] >= 128) { pts.push([x, y]); minx = Math.min(minx, x); maxx = Math.max(maxx, x); miny = Math.min(miny, y); maxy = Math.max(maxy, y); }
  const res = { pts, minx, maxx, miny, maxy, w: maxx - minx + 1, h: size };
  if (ready) _tcache[key] = res;
  return res;
}
// text(str, x, y, {size, color, outline, align:'l|c|r', shadow})  y = top of the line box
function text(str, x, y, o = {}) {
  const size = o.size || 8, col = o.color || C.white;
  const gl = glyphs(str, size);
  if (!gl.pts.length) return 0;
  let ox = x - gl.minx;
  if (o.align === "c") ox = x - Math.floor(gl.w / 2) - gl.minx; else if (o.align === "r") ox = x - gl.w - gl.minx;
  let ct = _capTop[size];
  if (ct === undefined) { ct = glyphs("Н", size).miny; if (document.fonts.check(size + "px PxFont")) _capTop[size] = ct; }
  const oy = y - ct;
  const col2 = col;
  if (o.outline) { g.fillStyle = o.outline; for (const [px, py] of gl.pts) for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, 1], [-1, 1], [1, -1]]) g.fillRect(ox + px + a, oy + py + b, 1, 1); }
  if (o.shadow) { g.fillStyle = o.shadow; for (const [px, py] of gl.pts) g.fillRect(ox + px + 1, oy + py + 1, 1, 1); }
  g.fillStyle = col2; for (const [px, py] of gl.pts) g.fillRect(ox + px, oy + py, 1, 1);
  return gl.w;
}
// letter-spaced text (readable pixel labels): gap px between letters; outline drawn for the whole word first, then the fill
function textSp(str, x, y, o = {}) {
  const size = o.size || 16, gap = o.gap === undefined ? 2 : o.gap, ch = [...str];
  const ws = ch.map((c) => (c === " " ? Math.round(size * 0.4) : glyphs(c, size).w));
  const total = ws.reduce((a, b) => a + b, 0) + gap * (ch.length - 1);
  let x0 = o.align === "c" ? x - Math.floor(total / 2) : o.align === "r" ? x - total : x;
  const pass = (outlineOnly) => { let cx = x0; ch.forEach((c, i) => { if (c !== " ") text(c, cx, y, outlineOnly ? { size, color: o.outline || C.ink, outline: o.outline || C.ink } : { size, color: o.color || C.white }); cx += ws[i] + gap; }); };
  if (o.outline !== false) pass(true);
  pass(false);
  return total;
}
function textW(str, size = 8) { return glyphs(str, size).w; }
function wrap(str, size, maxw) {
  const words = str.split(" "), lines = []; let cur = "";
  for (const w of words) { const t = cur ? cur + " " + w : w; if (textW(t, size) <= maxw || !cur) cur = t; else { lines.push(cur); cur = w; } }
  if (cur) lines.push(cur); return lines;
}

// ---------- sound word: one word, jitter of the whole word ±1 at 12 fps, held ~0.5 s ----------
function soundWord(str, cx, cy, t, t0, o = {}) {
  const k = fr(t) - Math.round(t0 * FPS); const hold = o.hold || 7;
  if (k < 0 || k > hold) return;
  const size = o.size || 16, col = o.color || C.yellow;
  const jx = Math.floor(hash(k, 1, 1) * 3) - 1, jy = Math.floor(hash(k, 2, 2) * 3) - 1;
  text(str, cx + jx, cy + jy, { size, color: col, outline: C.ink, align: "c" });
}

// ---------- green wave: a soft diagonal band of green light that recolours what is under it ----------
// maskFn(x,y) -> true where the object is. p 0..1 progress. Smooth (no dither, no sparkles): strength peaks in the band centre.
function greenWave(x0, y0, w, h, p, maskFn, o = {}) {
  if (p <= 0 || p >= 1) return;
  const bandW = o.band || 12, total = w + h + bandW * 2, pos = -bandW + p * total;
  const id = g.getImageData(x0, y0, w, h), d = id.data, dk = hex2(C.dgreen), lt = hex2(C.green);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    if (maskFn && !maskFn(x0 + x, y0 + y)) continue;
    const s = x + (h - y) * 0.5;
    const dd = s - pos; if (dd < 0 || dd > bandW) continue;
    const i = (y * w + x) * 4, lum = (d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11) / 255;
    if (o.keep !== undefined && lum > o.keep) continue;          // keep: light pixels (text) are not recoloured
    const u = dd / bandW, str = Math.sin(u * Math.PI) * (o.strength || 0.85);   // 0 at the edges, max in the middle
    for (let c = 0; c < 3; c++) { const tgt = dk[c] + (lt[c] - dk[c]) * (0.35 + lum * 0.65); d[i + c] = d[i + c] + (tgt - d[i + c]) * str; }
  }
  g.putImageData(id, x0, y0);
}

// ---------- scene boilerplate ----------
function clear(c = C.bg) { rect(0, 0, PW, PH, c); }
function debugOn() { return !!(window.PARAMS && PARAMS.debug); }
