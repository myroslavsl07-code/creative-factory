// _px.js — core of the pixel-art kit (round 2). Logical grid 540×960 drawn into LO, blitted ×2 nearest to the 1080×1920 canvas.
// Vector shapes are drawn into small SPRITES, then made crisp: alpha is thresholded, every colour is snapped to a registered
// palette colour (K(hex) registers), and a selective outline (the neighbour's colour pulled toward ink) is added around the sprite.
// Thin lines (lashes, cracks) are PLOTTED pixel by pixel (plot/bez/pline), never anti-aliased.  Light = stepped (banded) discs.
const C = (THEME && THEME.scene) || {};
const WB = 540, PXD = window.PXD || 1, W = 540 / PXD, H = 960 / PXD, TAU = Math.PI * 2;
const LO = document.createElement("canvas"); LO.width = W; LO.height = H;
const g = LO.getContext("2d"); g.imageSmoothingEnabled = false;
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const hex = (a) => "#" + a.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0")).join("");
const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return hex(A.map((v, i) => v + (B[i] - v) * k)); };
const rgba = (h, a) => `rgba(${rgb(h).join(",")},${Math.max(0, Math.min(1, a))})`;
const hash = (n) => { const s = Math.sin(n * 127.1 + 3.7) * 43758.5453; return s - Math.floor(s); };
const vnoise = (x, seed = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hash(i + seed * 17.3) * (1 - u) + hash(i + 1 + seed * 17.3) * u; };
const sm = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
// ---- palette registry: every colour a sprite may contain
const REG = new Map(); const _snap = new Map();
function K(h) { const k = rgb(h); REG.set((k[0] << 16) | (k[1] << 8) | k[2], k); return h; }
Object.values(C).forEach(K);
function snap(r, gg, b) {
  const key = (r << 16) | (gg << 8) | b; let v = _snap.get(key);
  if (v !== undefined && REG.size === v.n) return v.c;
  let best = null, bd = 1e9;
  for (const [pk, c] of REG) { const d = 2 * (c[0] - r) ** 2 + 4 * (c[1] - gg) ** 2 + 3 * (c[2] - b) ** 2; if (d < bd) { bd = d; best = pk; } if (!d) break; }
  _snap.set(key, { c: best, n: REG.size }); return best;
}
// ---- sprite: draw(q) in WORLD coords inside box (x,y,w,h); returns a crisp canvas with a selective outline
function sprite(x, y, w, h, draw, o = {}) {
  x = Math.floor(x); y = Math.floor(y); w = Math.ceil(w); h = Math.ceil(h);
  if (!o.noclamp) { const x1 = Math.min(x + w, W + 1), y1 = Math.min(y + h, H + 1); x = Math.max(x, -1); y = Math.max(y, -1); w = Math.max(1, x1 - x); h = Math.max(1, y1 - y); }
  const pad = o.line === false ? 0 : 1, cw = w + pad * 2, ch = h + pad * 2;
  const c = document.createElement("canvas"); c.width = cw; c.height = ch; const q = c.getContext("2d", { willReadFrequently: true });
  q.translate(pad - x, pad - y); draw(q); q.setTransform(1, 0, 0, 1, 0, 0);
  const im = q.getImageData(0, 0, cw, ch), d = im.data, n = cw * ch, thr = o.thr || 128;
  const px = new Int32Array(n); // -1 transparent else packed rgb
  for (let i = 0; i < n; i++) { const a = d[i * 4 + 3]; if (a < thr) { px[i] = -1; continue; }
    let r = d[i * 4], gg = d[i * 4 + 1], b = d[i * 4 + 2]; if (a < 255) { r = Math.min(255, r * 255 / a); gg = Math.min(255, gg * 255 / a); b = Math.min(255, b * 255 / a); }
    px[i] = o.nosnap ? ((r << 16) | (gg << 8) | b) : snap(Math.round(r), Math.round(gg), Math.round(b)); }
  const out = new Int32Array(px);
  if (pad && o.line !== false) {
    const lc = o.lineCol, k = o.lineK == null ? 0.72 : o.lineK;
    for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) { if (px[j * cw + i] !== -1) continue;
      let best = -1, bl = 1e9; for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= cw || jj >= ch) continue; const v = px[jj * cw + ii]; if (v === -1) continue; const l = (v >> 16 & 255) + (v >> 8 & 255) + (v & 255); if (l < bl) { bl = l; best = v; } }
      if (best === -1) continue;
      if (lc) { const a = rgb(lc); out[j * cw + i] = (a[0] << 16) | (a[1] << 8) | a[2]; }
      else { const ink = rgb(C.ink), r = (best >> 16 & 255), gg = (best >> 8 & 255), b = best & 255; out[j * cw + i] = snap(Math.round(r + (ink[0] - r) * k), Math.round(gg + (ink[1] - gg) * k), Math.round(b + (ink[2] - b) * k)); } }
  }
  for (let i = 0; i < n; i++) { const v = out[i]; if (v === -1) { d[i * 4 + 3] = 0; } else { d[i * 4] = v >> 16 & 255; d[i * 4 + 1] = v >> 8 & 255; d[i * 4 + 2] = v & 255; d[i * 4 + 3] = 255; } }
  q.putImageData(im, 0, 0);
  return { c, x: x - pad, y: y - pad, w: cw, h: ch };
}
function blit(gg, s, dx = 0, dy = 0, alpha = 1) { if (alpha < 1) { gg.save(); gg.globalAlpha = alpha; } gg.drawImage(s.c, Math.round(s.x + dx), Math.round(s.y + dy)); if (alpha < 1) gg.restore(); }
// colour-tint a sprite toward a colour (haze for distance) — keeps it crisp
function tinted(s, col, k) { const c = document.createElement("canvas"); c.width = s.w; c.height = s.h; const q = c.getContext("2d", { willReadFrequently: true }); q.drawImage(s.c, 0, 0); const im = q.getImageData(0, 0, s.w, s.h), d = im.data, t = rgb(col);
  for (let i = 0; i < d.length; i += 4) if (d[i + 3]) { d[i] += (t[0] - d[i]) * k; d[i + 1] += (t[1] - d[i + 1]) * k; d[i + 2] += (t[2] - d[i + 2]) * k; const v = snap(Math.round(d[i]), Math.round(d[i + 1]), Math.round(d[i + 2])); d[i] = v >> 16 & 255; d[i + 1] = v >> 8 & 255; d[i + 2] = v & 255; }
  q.putImageData(im, 0, 0); return { ...s, c }; }
// ---- plotting (pixel-perfect)
const R = (gg, x, y, w, h, col) => { gg.fillStyle = col; gg.fillRect(Math.round(x), Math.round(y), w, h); };
function plot(gg, x, y, col, w = 1) { gg.fillStyle = col; const o = Math.floor(w / 2); gg.fillRect(Math.round(x) - o, Math.round(y) - o, w, w); }
function pline(gg, x0, y0, x1, y1, col, w = 1) { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1) * 2; let lx = NaN, ly = NaN; for (let i = 0; i <= n; i++) { const x = Math.round(x0 + (x1 - x0) * i / n), y = Math.round(y0 + (y1 - y0) * i / n); if (x !== lx || y !== ly) plot(gg, x, y, col, w); lx = x; ly = y; } }
function bezPts(p, n = 60) { const out = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; if (p.length === 4) out.push([u * u * u * p[0][0] + 3 * u * u * t * p[1][0] + 3 * u * t * t * p[2][0] + t * t * t * p[3][0], u * u * u * p[0][1] + 3 * u * u * t * p[1][1] + 3 * u * t * t * p[2][1] + t * t * t * p[3][1]]); else out.push([u * u * p[0][0] + 2 * u * t * p[1][0] + t * t * p[2][0], u * u * p[0][1] + 2 * u * t * p[1][1] + t * t * p[2][1]]); } return out; }
function pbez(gg, p, col, w = 1, wEnd = null) { const pts = bezPts(p, 90); let lx = NaN, ly = NaN; pts.forEach(([x, y], i) => { const ww = wEnd == null ? w : Math.max(1, Math.round(w + (wEnd - w) * i / pts.length)); const rx = Math.round(x), ry = Math.round(y); if (rx !== lx || ry !== ly) plot(gg, rx, ry, col, ww); lx = rx; ly = ry; }); }
function pdisc(gg, x, y, r, col) { for (let j = -Math.ceil(r); j <= Math.ceil(r); j++) { const w = Math.sqrt(Math.max(0, r * r - j * j)); if (w >= 0.5) { gg.fillStyle = col; gg.fillRect(Math.round(x - w), Math.round(y + j), Math.round(w * 2), 1); } } }
function pell(gg, x, y, rx, ry, col) { for (let j = -Math.ceil(ry); j <= Math.ceil(ry); j++) { const w = rx * Math.sqrt(Math.max(0, 1 - (j * j) / (ry * ry))); if (w >= 0.5) { gg.fillStyle = col; gg.fillRect(Math.round(x - w), Math.round(y + j), Math.round(w * 2), 1); } } }
// path helpers (smooth closed shape through points, Catmull-Rom → bezier)
function smoothPath(q, pts, closed = true, tension = 0.5) {
  const n = pts.length; q.beginPath(); q.moveTo(pts[0][0], pts[0][1]);
  const g_ = (i) => pts[closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))];
  for (let i = 0; i < (closed ? n : n - 1); i++) { const p0 = g_(i - 1), p1 = g_(i), p2 = g_(i + 1), p3 = g_(i + 2), t = tension / 3 * 2;
    q.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * t / 2, p1[1] + (p2[1] - p0[1]) * t / 2, p2[0] - (p3[0] - p1[0]) * t / 2, p2[1] - (p3[1] - p1[1]) * t / 2, p2[0], p2[1]); }
  if (closed) q.closePath();
}
function poly(q, pts) { q.beginPath(); pts.forEach(([x, y], i) => (i ? q.lineTo(x, y) : q.moveTo(x, y))); q.closePath(); }
// bevel shading: fill `path` (a function that builds the path) with tones[0] (lit) .. tones[n-1] (dark), each next tone shifted away from the light (lx,ly = direction TO the light)
function bevel(q, path, tones, lx = 1, ly = -1, step = 1.6) {
  q.save(); path(q); q.clip(); path(q); q.fillStyle = K(tones[0]); q.fill();
  for (let i = 1; i < tones.length; i++) { q.save(); q.translate(-lx * step * i, -ly * step * i); path(q); q.fillStyle = K(tones[i]); q.fill(); q.restore(); }
  q.restore();
}
// stepped pixel light: concentric discs of a small alpha, drawn additively (pixel-locked rings)
function glowPx(gg, x, y, r, col, a = 0.5, steps = 6) { gg.save(); gg.globalCompositeOperation = "lighter"; for (let i = 0; i < steps; i++) { const rr = r * (1 - i / steps); pdisc(gg, x, y, rr, rgba(col, a / steps * 1.0)); } gg.restore(); }
function glowEll(gg, x, y, rx, ry, col, a = 0.5, steps = 6) { gg.save(); gg.globalCompositeOperation = "lighter"; for (let i = 0; i < steps; i++) { const f = 1 - i / steps; pell(gg, x, y, rx * f, ry * f, rgba(col, a / steps)); } gg.restore(); }
// sky bands: hard colour bands with a 2-row checker seam (the one allowed dither seam)
function bands(gg, y0, y1, cols, seam = true, W = WB) { const n = cols.length, bh = (y1 - y0) / n; for (let i = 0; i < n; i++) { const ya = Math.round(y0 + i * bh), yb = Math.round(y0 + (i + 1) * bh); R(gg, 0, ya, W, yb - ya, cols[i]);
  if (seam && i < n - 1) for (let x = 0; x < W; x += 2) { R(gg, x, yb - 2, 1, 1, cols[i + 1]); R(gg, x + 1, yb - 1, 1, 1, cols[i + 1]); } } }
// ---- cache of static layers
const _cache = {};
function cached(key, w, h, draw) { let c = _cache[key]; if (!c) { c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")); _cache[key] = c; } return c; }
function present(cx) { cx.imageSmoothingEnabled = false; cx.setTransform(1, 0, 0, 1, 0, 0); cx.clearRect(0, 0, 1080, 1920); cx.drawImage(LO, 0, 0, 1080, 1920); }
// light that follows a sprite: stepped discs (col, alpha) from (x,y), clipped by the sprite's opaque pixels, composited additive onto gg
function lightOn(gg, spr, x, y, r, col, a = 0.5, steps = 5, ry = null) {
  const c = document.createElement("canvas"); c.width = spr.w; c.height = spr.h; const q = c.getContext("2d");
  for (let i = 0; i < steps; i++) { const f = 1 - i / steps; if (ry) pell(q, x - spr.x, y - spr.y, r * f, ry * f, rgba(col, a / steps)); else pdisc(q, x - spr.x, y - spr.y, r * f, rgba(col, a / steps)); }
  q.globalCompositeOperation = "destination-in"; q.drawImage(spr.c, 0, 0);
  gg.save(); gg.globalCompositeOperation = "lighter"; gg.drawImage(c, Math.round(spr.x), Math.round(spr.y)); gg.restore();
}
// tapered capsule from p0 to p1 (radii r0,r1) as a path
function capsule(q, p0, p1, r0, r1) { const dx = p1[0] - p0[0], dy = p1[1] - p0[1], m = Math.hypot(dx, dy) || 1, nx = -dy / m, ny = dx / m, a = Math.atan2(dy, dx);
  q.beginPath(); q.moveTo(p0[0] + nx * r0, p0[1] + ny * r0); q.lineTo(p1[0] + nx * r1, p1[1] + ny * r1); q.arc(p1[0], p1[1], r1, a + Math.PI / 2, a - Math.PI / 2, true); q.lineTo(p0[0] - nx * r0, p0[1] - ny * r0); q.arc(p0[0], p0[1], r0, a - Math.PI / 2, a + Math.PI / 2, true); q.closePath(); }

// three-tone bevel: dark edge away from the light, lit edge toward it, `base` everywhere else.  tones = [lit, base, dark]
function bevel3(q, path, tones, lx = 0.6, ly = -1, sl = 2, sd = 3) {
  q.save(); path(q); q.clip(); path(q); q.fillStyle = K(tones[2]); q.fill();
  q.save(); q.translate(lx * sd, ly * sd); path(q); q.clip(); q.translate(-lx * sd, -ly * sd); path(q); q.fillStyle = K(tones[0]); q.fill();
  q.save(); q.translate(-lx * sl, -ly * sl); path(q); q.clip(); q.translate(lx * sl, ly * sl); path(q); q.fillStyle = K(tones[1]); q.fill(); q.restore(); q.restore(); q.restore();
}
// a ramp of n interpolated colours through a list of stops
function ramp(stops, n) { const out = []; for (let i = 0; i < n; i++) { const u = i / (n - 1) * (stops.length - 1), k = Math.min(stops.length - 2, Math.floor(u)); out.push(mix(stops[k], stops[k + 1], u - k)); } return out; }
