// light.js — puts a figure into a place: its own layer, shade by the ambient light, a rim from the back light, an ink edge, a shadow on the floor.
"use strict";
const W = 270, H = 480;
const layer = (w = W, h = H) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
const MG = 14, _A = layer(W + MG * 2, H + MG * 2), _B = layer(W + MG * 2, H + MG * 2), _C = layer(W + MG * 2, H + MG * 2), _a = _A.getContext("2d", { willReadFrequently: true }), _b = _B.getContext("2d"), _c = _C.getContext("2d"), BW = W + MG * 2, BH = H + MG * 2;
// L: { amb: [top, bottom] multiply colours, rim: [{c, x, y, w, a}], ink, fill (glow from below) }. The layer has a margin: a figure cut by the frame gets no rim at the cut.
function lit(draw, L, out, o = {}) {
  _a.setTransform(1, 0, 0, 1, 0, 0); _a.globalCompositeOperation = "source-over"; _a.globalAlpha = 1; _a.clearRect(0, 0, BW, BH); _a.setTransform(1, 0, 0, 1, MG, MG);
  const G = g; g = _a; LX = L.x ?? -0.55; LY = L.y ?? -0.83; draw(); g = G;
  _a.setTransform(1, 0, 0, 1, 0, 0);
  const box = (o.box || [0, H]).map((v) => v + MG);
  if (L.amb) { const gr = _a.createLinearGradient(0, box[0], 0, box[1]); gr.addColorStop(0, L.amb[0]); gr.addColorStop(1, L.amb[1] || L.amb[0]); _c.globalCompositeOperation = "copy"; _c.drawImage(_A, 0, 0); _a.globalCompositeOperation = "multiply"; _a.fillStyle = gr; _a.fillRect(0, 0, BW, BH); _a.globalCompositeOperation = "destination-in"; _a.drawImage(_C, 0, 0); }
  for (const R of L.rim || []) {
    const w = Math.min(MG - 2, Math.max(0.9, R.w * (o.s || 1))); _b.globalCompositeOperation = "copy"; _b.globalAlpha = 1; _b.drawImage(_A, 0, 0);
    _b.globalCompositeOperation = "destination-out"; _b.drawImage(_A, -R.x * w, -R.y * w); if (w > 2) _b.drawImage(_A, -R.x * w * 0.5, -R.y * w * 0.5);
    _b.globalCompositeOperation = "source-in"; _b.fillStyle = R.c; _b.fillRect(0, 0, BW, BH);
    _a.globalCompositeOperation = "source-atop"; _a.globalAlpha = R.a ?? 0.85; _a.drawImage(_B, 0, 0); _a.globalAlpha = 1;
  }
  if (L.fill) { const gr = _a.createLinearGradient(0, box[1], 0, box[1] - (L.fill.h || 160)); gr.addColorStop(0, rgba(L.fill.c, L.fill.a)); gr.addColorStop(1, rgba(L.fill.c, 0)); _a.globalCompositeOperation = "source-atop"; _a.fillStyle = gr; _a.fillRect(0, 0, BW, BH); }
  if (o.hit) { _a.globalCompositeOperation = "source-atop"; _a.fillStyle = rgba("#ffffff", o.hit); _a.fillRect(0, 0, BW, BH); }
  _a.globalCompositeOperation = "source-over";
  if (o.grain !== 0) grain(_a, BW, BH);
  const ink = L.ink || "#070817"; _b.globalCompositeOperation = "copy"; _b.drawImage(_A, 0, 0); _b.globalCompositeOperation = "source-in"; _b.fillStyle = ink; _b.fillRect(0, 0, BW, BH);
  out.save(); out.globalAlpha *= (o.a ?? 1); const e = o.edge ?? 1; if (e) { out.save(); out.globalAlpha *= 0.85; for (const [x, y] of [[e, 0], [-e, 0], [0, e], [0, -e]]) out.drawImage(_B, x - MG, y - MG); out.restore(); }
  out.drawImage(_A, -MG, -MG); out.restore();
}
const BAY4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + 0.5) / 16 - 0.5);
function grain(ctx, w, h, step = 15, k = 0.9) { const im = ctx.getImageData(0, 0, w, h), d = im.data; for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i += 4) { if (!d[i + 3]) continue; const b = BAY4[(y & 3) * 4 + (x & 3)] * step * k; for (let c = 0; c < 3; c++) { const v = Math.round((d[i + c] + b) / step) * step; d[i + c] = v < 0 ? 0 : v > 255 ? 255 : v; } } ctx.putImageData(im, 0, 0); }
function floorShadow(out, x, gy, w, a = 0.5, c = "#05061a") { const gr = out.createRadialGradient(0, 0, 0, 0, 0, 1); gr.addColorStop(0, rgba(c, a)); gr.addColorStop(0.55, rgba(c, a * 0.6)); gr.addColorStop(1, rgba(c, 0)); out.save(); out.translate(x, gy); out.scale(w, w * 0.17); out.fillStyle = gr; out.fillRect(-1, -1, 2, 2); out.restore(); }
const LIGHT = {
  dusk: { x: 0.62, y: -0.78, amb: ["#a9b6ec", "#6a70b8"], rim: [{ c: "#d9f3ff", x: 0.8, y: -0.62, w: 5.4, a: 0.95 }, { c: "#8f7bff", x: -0.95, y: -0.1, w: 3.4, a: 0.5 }], ink: "#080a1e" },
};
