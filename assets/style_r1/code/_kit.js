// Kit of «Сорок тысяч лет культивации»: drawing helpers on a 540×960 logical grid (the canvas is 1080×1920, scale k = 2·zoom).
// Included with <!--INCLUDE:_kit.js--> after `cx` is defined. Everything is a pure function of t. Light = smooth alpha gradients.
// Palette roles come from theme `scene` (C.ink, C.night, C.dusk, C.steel, C.ice, C.glow, C.violet, C.gold, C.white, C.haze, ...).
const C = (THEME && THEME.scene) || {};
const W = 540, H = 960, FEET = 600, TAU = Math.PI * 2;      // FEET: the line of the feet, above the caption band (66–74% = y 634–711)
let t0 = 0, CAM = { k: 2, x0: 0, y0: 0 };
const rect = (x, y, w, h, c, g = cx) => { const xa = Math.round(x), ya = Math.round(y), xb = Math.round(x + w), yb = Math.round(y + h); if (xb > xa && yb > ya) { g.fillStyle = c; g.fillRect(xa, ya, xb - xa, yb - ya); } };
const hash = (n) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const hex = (a) => "#" + a.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0")).join("");
const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return hex(A.map((v, i) => v + (B[i] - v) * k)); };
const rgba = (h, a) => `rgba(${rgb(h).join(",")},${Math.max(0, Math.min(1, a))})`;
const sm = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
const bell = (u) => (u <= 0 || u >= 1 ? 0 : Math.pow(Math.sin(Math.PI * u), 2));

// Camera: zoom z, focus (fx, fy) = the point of the 540×960 grid at the view centre.
function begin(g, P) {
  P = P || {};
  if (Array.isArray(P.cam)) for (const c of P.cam) if (t0 >= c.t) P = { ...P, ...c };
  const z = +P.zoom || 1, F = Array.isArray(P.focus) ? P.focus : [W / 2, H / 2], k = 2 * z, vw = W / z, vh = H / z;
  const x0 = clamp(F[0] - vw / 2, 0, W - vw), y0 = clamp(F[1] - vh / 2, 0, H - vh);
  CAM = { k, x0, y0 }; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920); g.setTransform(k, 0, 0, k, -x0 * k, -y0 * k); g.imageSmoothingEnabled = false;
  return CAM;
}
// A static layer drawn once per camera and kept (a pure function of its params).
const _lc = {};
function cached(key, draw, g = cx) {
  const kk = key + "|" + CAM.k + "|" + CAM.x0 + "|" + CAM.y0; let c = _lc[kk];
  if (!c) { c = document.createElement("canvas"); c.width = 1080; c.height = 1920; const h = c.getContext("2d"); h.setTransform(CAM.k, 0, 0, CAM.k, -CAM.x0 * CAM.k, -CAM.y0 * CAM.k); draw(h); _lc[kk] = c; }
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(c, 0, 0); g.restore();
}

// ---- light helpers
function glow(g, x, y, r, col, a) {
  if (a <= 0 || r <= 0) return;
  const gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, rgba(col, a)); gr.addColorStop(1, rgba(col, 0));
  g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
}
function pool(g, x, y, rx, ry, col, a) { g.save(); g.translate(x, y); g.scale(rx / 10, ry / 10); glow(g, 0, 0, 10, col, a); g.restore(); }
function add(g, fn) { g.save(); g.globalCompositeOperation = "lighter"; fn(); g.restore(); }       // additive light
function vgrad(g, x, y, w, h, stops) { const gr = g.createLinearGradient(0, y, 0, y + h); stops.forEach(([p, c]) => gr.addColorStop(p, c)); g.fillStyle = gr; g.fillRect(x, y, w, h); }
function veil(g, x, y, r0, r1, a, col = C.ink) { const gr = g.createRadialGradient(x, y, r0, x, y, r1); gr.addColorStop(0, rgba(col, 0)); gr.addColorStop(1, rgba(col, a)); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
function shadow(g, x, y, rx, a = 0.5) { g.save(); g.translate(x, y); g.scale(rx / 8, 0.32); glow(g, 0, 0, 8, C.ink, a); g.restore(); }

// ---- pixel shapes
function limb(g, x0, y0, x1, y1, w, c) { const n = Math.max(Math.ceil(Math.abs(x1 - x0)), Math.ceil(Math.abs(y1 - y0)), 1); for (let i = 0; i <= n; i++) rect(x0 + (x1 - x0) * i / n - w / 2, y0 + (y1 - y0) * i / n - w / 2, w, w, c, g); }
function limbT(g, x0, y0, x1, y1, w0, w1, c) { const n = Math.max(Math.ceil(Math.abs(x1 - x0)), Math.ceil(Math.abs(y1 - y0)), 1); for (let i = 0; i <= n; i++) { const w = Math.max(1, Math.round(lerp(w0, w1, i / n))); rect(x0 + (x1 - x0) * i / n - w / 2, y0 + (y1 - y0) * i / n - w / 2, w, w, c, g); } }
function disc(g, x, y, r, c) { for (let j = -Math.ceil(r); j <= Math.ceil(r); j++) { const w = Math.sqrt(Math.max(0, r * r - j * j)); if (w >= 0.5) rect(x - w, y + j, w * 2, 1, c, g); } }
function ell(g, x, y, rx, ry, c) { for (let j = -Math.ceil(ry); j <= Math.ceil(ry); j++) { const w = rx * Math.sqrt(Math.max(0, 1 - (j * j) / (ry * ry))); if (w >= 0.5) rect(x - w, y + j, w * 2, 1, c, g); } }
function fillPoly(g, pts, c) {
  let y0 = 1e9, y1 = -1e9; for (const p of pts) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
  for (let y = Math.floor(y0); y <= Math.ceil(y1); y++) {
    const yy = y + 0.5, xs = [];
    for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; if ((a[1] <= yy && b[1] > yy) || (b[1] <= yy && a[1] > yy)) xs.push(a[0] + (yy - a[1]) / (b[1] - a[1]) * (b[0] - a[0])); }
    xs.sort((p, q) => p - q);
    for (let i = 0; i + 1 < xs.length; i += 2) { const xa = Math.round(xs[i]), xb = Math.round(xs[i + 1]); if (xb > xa) rect(xa, y, xb - xa, 1, c, g); }
  }
}
function ik(ax, ay, tx, ty, l1, l2, pvx, pvy) {
  let dx = tx - ax, dy = ty - ay, dist = Math.hypot(dx, dy) || 0.001; const mx = l1 + l2 - 0.02;
  if (dist > mx) { dx *= mx / dist; dy *= mx / dist; dist = mx; tx = ax + dx; ty = ay + dy; }
  const a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist), h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const bx = ax + dx / dist * a, by = ay + dy / dist * a, nx = -dy / dist, ny = dx / dist;
  const e1 = [bx + nx * h, by + ny * h], e2 = [bx - nx * h, by - ny * h];
  const d1 = (e1[0] - bx) * pvx + (e1[1] - by) * pvy, d2 = (e2[0] - bx) * pvx + (e2[1] - by) * pvy;
  return { j: d1 >= d2 ? e1 : e2, e: [tx, ty] };
}

// ---- a sprite with an outline and a rim light: fn(s) draws the figure on a clean canvas, then it is composited with a 1-px outline.
let _spr = null, _tin = null;
function sprite(g, fn, o = {}) {
  if (!_spr) { for (const n of ["_spr", "_tin"]) { const c = document.createElement("canvas"); c.width = 1080; c.height = 1920; if (n === "_spr") _spr = c; else _tin = c; } }
  const s = _spr.getContext("2d"), q = _tin.getContext("2d"), m = g.getTransform(), k = Math.hypot(m.a, m.b);
  s.setTransform(1, 0, 0, 1, 0, 0); s.clearRect(0, 0, 1080, 1920); s.setTransform(m); s.imageSmoothingEnabled = false; fn(s);
  const tint = (col) => { q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = "source-over"; q.clearRect(0, 0, 1080, 1920); q.drawImage(_spr, 0, 0); q.globalCompositeOperation = "source-in"; q.fillStyle = col; q.fillRect(0, 0, 1080, 1920); q.globalCompositeOperation = "source-over"; };
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  const ow = (o.ow == null ? 1 : o.ow) * k;
  if (ow > 0) { tint(o.out || C.ink); for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, 1], [-1, 1], [1, -1]]) g.drawImage(_tin, dx * ow, dy * ow); }
  g.drawImage(_spr, 0, 0);
  if (o.rim) {                                              // a 1-px rim on the edge that faces the light (o.rimDir = [dx, dy] towards the light)
    tint(o.rim); const [lx, ly] = o.rimDir || [-1, -1]; q.globalCompositeOperation = "destination-out"; q.drawImage(_spr, -lx * k, -ly * k); q.globalCompositeOperation = "source-over";
    g.globalAlpha = o.rimA == null ? 0.9 : o.rimA; g.drawImage(_tin, 0, 0); g.globalAlpha = 1;
  }
  g.restore();
}

// ---- magic: rotating glyph rings (an ellipse when flat < 1), runes as short bright strokes
function glyphRing(g, x, y, r, t, col, a, o = {}) {
  const fl = o.flat == null ? 1 : o.flat, rings = o.rings || 3, sp = o.speed == null ? 0.25 : o.speed;
  g.save(); g.globalCompositeOperation = "lighter";
  glow(g, x, y, r * 1.25, col, a * 0.22 * (o.halo == null ? 1 : o.halo));
  for (let ri = 0; ri < rings; ri++) {
    const rr = r * (1 - ri * 0.24), dir = ri % 2 ? -1 : 1, n = Math.max(12, Math.round(rr * 0.9)), rot = t * sp * dir + ri * 1.3;
    for (let i = 0; i < n; i++) {
      const u = i / n, an = u * TAU + rot, hv = hash(i * 3.7 + ri * 11 + (o.seed || 0));
      const on = ri === 0 ? 1 : (hv > 0.35 ? 1 : 0);                          // outer ring is solid, inner ones are broken into runes
      if (!on) continue;
      const len = ri === 0 ? 1 : 1 + Math.round(hv * 3), px = x + Math.cos(an) * rr, py = y + Math.sin(an) * rr * fl;
      const tw = 0.55 + 0.45 * Math.sin(t * 2 + i * 1.9 + ri);
      rect(px, py, ri === 0 ? 2 : (ri === 1 && hv > 0.7 ? 4 : 1 + (len > 2)), ri === 1 && hv > 0.7 ? 2 : 2, rgba(col, Math.min(1, a * (0.7 + 0.5 * tw))), g);
    }
  }
  // star polygon
  const pts = o.star || 6, rot2 = -t * sp * 0.7;
  for (let i = 0; i < pts; i++) { const a0 = i / pts * TAU + rot2, a1 = ((i + 2) % pts) / pts * TAU + rot2, rr = r * 0.62; limb(g, x + Math.cos(a0) * rr, y + Math.sin(a0) * rr * fl, x + Math.cos(a1) * rr, y + Math.sin(a1) * rr * fl, 1, rgba(col, a * 0.5)); }
  rect(x - 1, y - 1, 3, 3, rgba(C.white, a * 0.8), g);
  g.restore();
}
function smokePuffs(g, x, y, hgt, t, o = {}) {                       // a smoke column that rises and widens
  const n = o.n || 12, col = o.col || C.smoke, a = o.a == null ? 0.3 : o.a, sp = o.speed || 0.07, drift = o.drift == null ? 30 : o.drift;
  for (let i = 0; i < n; i++) { const u = (((t * sp + i / n + (o.seed || 0)) % 1) + 1) % 1; const rr = (o.r0 || 16) + u * (o.r1 || 46); glow(g, x + Math.sin(i * 2.1 + u * 3) * 10 + u * drift, y - u * hgt, rr, col, a * Math.sin(Math.PI * Math.min(1, u * 1.1))); }
}
function pagoda(g, x, y, s, col, o = {}) {                           // a small silhouette: tiered roofs on a column, drawn upward from (x, y) = its base
  const tiers = o.tiers || 3;
  for (let i = 0; i < tiers; i++) {
    const w = (22 - i * 4) * s, yy = y - (i * 14 + 6) * s;
    fillPoly(g, [[x - w, yy], [x + w, yy], [x + w * 0.62, yy - 4 * s], [x - w * 0.62, yy - 4 * s]], col);
    fillPoly(g, [[x - w * 1.1, yy + 1 * s], [x - w, yy - 1 * s], [x + w, yy - 1 * s], [x + w * 1.1, yy + 1 * s]], col);
    rect(x - w * 0.5, yy, w, 9 * s, col, g);
  }
  rect(x - 0.6 * s, y - (tiers * 14 + 14) * s, 1.4 * s, 12 * s, col, g);
}

// ---- plates (text on a dark indigo plate with a cyan frame), in 540×960 units: [{lines, x, y, lh, t, t1, gold}]
function plates(list, t) {
  if (!document.getElementById("plates-css")) {
    const st = document.createElement("style"); st.id = "plates-css";
    st.textContent = `.plt { position: absolute; box-sizing: border-box; padding: 0 30px; text-align: center; white-space: nowrap; display: flex; flex-direction: column; justify-content: center;
      font-family: "Pixelify Cyr", monospace; font-weight: 500; letter-spacing: 1px; text-transform: uppercase; color: ${C.white}; background: ${C.night}; border: 6px solid ${C.glow}; box-shadow: 10px 10px 0 ${C.ink}, 0 0 28px ${rgba(C.glow, 0.45)}; opacity: 0; }
      .plt.gold { border-color: ${C.gold}; box-shadow: 10px 10px 0 ${C.ink}, 0 0 28px ${rgba(C.gold, 0.4)}; }`;
    document.head.appendChild(st);
  }
  (list || []).forEach((p, i) => {
    const lines = [].concat(p.lines || p.text || []), lh = p.lh || 34;
    let el = document.getElementById("plt" + i);
    if (!el) { el = document.createElement("div"); el.id = "plt" + i; el.className = "plt" + (p.gold ? " gold" : ""); for (const ln of lines) { const d = document.createElement("div"); d.textContent = ln; el.appendChild(d); } document.body.appendChild(el); }
    const a = clamp(Math.min((t - (p.t == null ? 0.3 : p.t)) / 0.3, ((p.t1 == null ? 1e9 : p.t1) - t) / 0.3));
    el.style.left = (p.x == null ? 270 : p.x) * 2 + "px"; el.style.top = (p.y == null ? 120 : p.y) * 2 + "px";
    el.style.height = (lh * lines.length + 8) * 2 + "px"; el.style.lineHeight = lh * 2 + "px"; el.style.fontSize = Math.round(lh * 1.5) + "px";
    el.style.opacity = a.toFixed(3); el.style.transform = `translate(-50%, ${Math.round((1 - a) * 16)}px)`;
  });
}
