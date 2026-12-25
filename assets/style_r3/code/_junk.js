// _junk.js — the Artifact Graveyard: recognisable junk objects (flying swords, casings with dead glyph lines, gears, crystal tubes, orbs),
// junk mountains built from them, the dead crystal golem, garbage ships, the sky, the violet swamp. Every object is a crisp sprite with a selective outline.
const HZ = mix(C.steel_l, C.violet, 0.4);                         // lavender dusk haze
const GLYPHS = [];                                                // [{x,y,ph,col}] dead glyph points that flicker
function PAL(h, dk = 0) { const m = (c) => mix(mix(c, HZ, h * 0.8), C.ink, dk); const mg = (c) => mix(mix(c, HZ, h * 0.8), C.ink, dk * 0.25); return { hi: m(C.frost), ice: m(C.ice), mid: m(C.steel_l), lo: m(C.steel), dk: m(C.dusk), dd: m(C.night), ink: m(C.ink), gd: mg(C.glow_d), gl: mg(C.glow), go: m(mix(C.coat_d, C.dusk, 0.3)), gh: m(C.coat), vi: m(C.violet_d) }; }
function jag(q, pts) { poly(q, pts); }
function objSword(q, L, p, sd) {
  const w = Math.max(3, L * 0.075), b = -L * 0.2, tip = L * (0.38 + 0.12 * hash(sd));
  const blade = (v) => { const br = hash(sd + 2) > 0.45; const pts = [[b, -w], [tip - 2, -w * 0.85]]; if (br) pts.push([tip + L * 0.02, -w * 0.4], [tip - L * 0.03, -w * 0.1], [tip + L * 0.035, w * 0.3], [tip - L * 0.02, w * 0.85]); else pts.push([tip + L * 0.1, 0], [tip - 2, w * 0.85]); pts.push([b, w]); poly(v, pts); };
  bevel(q, blade, [p.hi, p.ice, p.mid, p.lo], 0.2, -1, Math.max(1, w * 0.55));
  q.fillStyle = K(p.dk); q.fillRect(b + 3, -w * 0.18, (tip - b) * 0.78, Math.max(1.2, w * 0.3));           // fuller
  const n = 3 + Math.floor(hash(sd + 5) * 3); for (let i = 0; i < n; i++) { const gx = b + 8 + i * (tip - b) * 0.16; q.fillStyle = K(i === 1 ? p.gl : p.gd); q.fillRect(gx, -w * 0.12, Math.max(1.5, w * 0.7), Math.max(1, w * 0.2)); if (i === 1) GLYPHS.push({ lx: gx, ly: 0, q }); }
  bevel(q, (v) => poly(v, [[b - 2, -w * 2.3], [b + 4, -w * 2.7], [b + 5, w * 2.7], [b - 2, w * 2.3]]), [p.gh, p.go, p.dk, p.dd], 0.5, -1, 1);
  q.fillStyle = K(p.gd); q.beginPath(); q.arc(b + 1, 0, Math.max(1.2, w * 0.45), 0, TAU); q.fill();
  bevel(q, (v) => poly(v, [[b - L * 0.2, -w * 0.6], [b - 2, -w * 0.7], [b - 2, w * 0.7], [b - L * 0.2, w * 0.6]]), [p.mid, p.dk, p.dd], 0.2, -1, 1);
  for (let i = 0; i < 3; i++) { q.fillStyle = K(p.ink); q.fillRect(b - 5 - i * L * 0.05, -w * 0.7, 1, w * 1.4); }
  q.fillStyle = K(p.go); q.beginPath(); q.arc(b - L * 0.22, 0, w * 0.8, 0, TAU); q.fill();
}
function objPlate(q, L, p, sd) {
  const a = L * 0.5, b = L * 0.34, j = (i) => 1 + (hash(sd + i * 1.7) - 0.5) * 0.22;
  const pts = [[-a, -b * 0.7], [-a * 0.25, -b * j(1)], [a * 0.55, -b * 0.95 * j(2)], [a * j(3), -b * 0.2], [a * 0.82, b * 0.55 * j(4)], [a * 0.3, b * j(5)], [-a * 0.2, b * 0.82 * j(6)], [-a * 0.62, b * 0.95], [-a * j(7), b * 0.3]];
  const shape = (v) => poly(v, pts);
  bevel(q, shape, [p.hi, p.ice, p.mid, p.lo], 0.5, -1, Math.max(1, L * 0.028));
  q.save(); shape(q); q.clip();
  bevel(q, (v) => poly(v, pts.map(([x, y]) => [x * 0.7, y * 0.66])), [p.lo, p.dk, p.dd], -0.5, 1, Math.max(1, L * 0.03));
  q.fillStyle = K(p.dk); q.fillRect(-a * 0.7, b * 0.55, a * 1.1, 1.4);
  q.strokeStyle = K(p.ink); q.lineWidth = Math.max(1.1, L * 0.018); q.beginPath(); let cx_ = a * 0.05 + (hash(sd) - 0.5) * a * 0.4, cy_ = -b; q.moveTo(cx_, cy_); for (let i = 0; i < 6; i++) { cx_ += (hash(sd + i * 3) - 0.5) * L * 0.14; cy_ += L * 0.09; q.lineTo(cx_, cy_); } q.stroke();
  q.restore();
  // dead glyph: a ring with ticks and a trace line to a node (never a face)
  q.strokeStyle = K(p.gd); q.lineWidth = Math.max(1.2, L * 0.02); q.beginPath(); q.arc(-L * 0.12, 0, L * 0.11, 0, TAU); q.stroke();
  q.beginPath(); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + 0.3; q.moveTo(-L * 0.12 + Math.cos(a) * L * 0.11, Math.sin(a) * L * 0.11); q.lineTo(-L * 0.12 + Math.cos(a) * L * 0.16, Math.sin(a) * L * 0.16); } q.stroke();
  q.beginPath(); q.moveTo(-L * 0.01, 0); q.lineTo(L * 0.14, 0); q.lineTo(L * 0.14, -L * 0.1); q.lineTo(L * 0.28, -L * 0.1); q.stroke();
  q.fillStyle = K(p.gd); q.beginPath(); q.arc(-L * 0.12, 0, L * 0.035, 0, TAU); q.fill();
  q.fillStyle = K(p.gl); q.fillRect(L * 0.28 - 1, -L * 0.1 - 1.4, 2.6, 2.6);
  GLYPHS.push({ lx: L * 0.28, ly: -L * 0.1, q });
  [[-0.44, -0.18], [0.4, -0.16], [0.08, 0.27]].forEach(([bx, by]) => { q.fillStyle = K(p.hi); q.beginPath(); q.arc(bx * L, by * L, Math.max(1, L * 0.022), 0, TAU); q.fill(); });
}
function objGear(q, r, p, sd) {
  const n = 10 + Math.floor(hash(sd) * 4), pts = []; for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * TAU, rr = (i % 2 ? 0.8 : 1) * r; pts.push([Math.cos(a - 0.12) * rr, Math.sin(a - 0.12) * rr]); pts.push([Math.cos(a + 0.12) * rr, Math.sin(a + 0.12) * rr]); }
  const body = (v) => poly(v, pts); bevel(q, body, [p.hi, p.ice, p.mid, p.lo], 0.5, -1, Math.max(1, r * 0.08));
  q.fillStyle = K(p.dd); q.beginPath(); q.arc(0, 0, r * 0.62, 0, TAU); q.fill();
  bevel(q, (v) => { v.beginPath(); v.arc(0, 0, r * 0.5, 0, TAU); }, [p.mid, p.lo, p.dk], -0.5, 1, Math.max(1, r * 0.06));
  for (let i = 0; i < 4; i++) { const a = i * TAU / 4 + 0.4; q.fillStyle = K(p.ink); q.beginPath(); q.arc(Math.cos(a) * r * 0.32, Math.sin(a) * r * 0.32, r * 0.11, 0, TAU); q.fill(); }
  q.fillStyle = K(p.go); q.beginPath(); q.arc(0, 0, r * 0.14, 0, TAU); q.fill();
}
function objTube(q, L, p, sd) {
  const w = L * 0.22, body = (v) => capsule(v, [-L * 0.5 + w, 0], [L * 0.5 - w, 0], w, w);
  bevel(q, body, [p.hi, p.ice, p.mid, p.lo], 0.2, -1, Math.max(1, w * 0.3));
  q.fillStyle = K(p.dd); q.fillRect(-L * 0.3, -w * 0.62, L * 0.6, w * 1.24);
  bevel(q, (v) => poly(v, [[-L * 0.3, -w * 0.5], [-L * 0.12, -w * 0.62], [L * 0.28, -w * 0.4], [L * 0.3, w * 0.45], [-L * 0.1, w * 0.62], [-L * 0.3, w * 0.4]]), [p.gl, p.gd, p.vi], 0.2, -1, Math.max(1, w * 0.18));
  q.strokeStyle = K(p.hi); q.lineWidth = 1.2; q.beginPath(); q.moveTo(-L * 0.2, -w * 0.3); q.lineTo(L * 0.1, -w * 0.38); q.stroke();
  q.strokeStyle = K(p.ink); q.lineWidth = 1.2; q.beginPath(); q.moveTo(L * 0.02, -w * 0.6); q.lineTo(L * 0.07, 0); q.lineTo(L * 0.0, w * 0.6); q.stroke();
  [-0.34, 0.34].forEach((k) => { bevel(q, (v) => v.rect(k * L - L * 0.05, -w * 1.02, L * 0.1, w * 2.04), [p.gh, p.go, p.dk], 0.5, -1, 1); });
  GLYPHS.push({ lx: -L * 0.1, ly: 0, q });
}
function objOrb(q, r, p, sd) {
  bevel(q, (v) => { v.beginPath(); v.arc(0, 0, r, 0, TAU); }, [p.hi, p.ice, p.mid, p.lo, p.dk], 0.5, -0.8, Math.max(1, r * 0.2));
  q.fillStyle = K(p.gd); q.beginPath(); q.arc(r * 0.1, r * 0.1, r * 0.36, 0, TAU); q.fill(); q.fillStyle = K(p.gl); q.beginPath(); q.arc(r * 0.08, r * 0.14, r * 0.16, 0, TAU); q.fill();
  bevel(q, (v) => { v.beginPath(); v.ellipse(0, 0, r * 1.25, r * 0.3, -0.4, 0, TAU); }, [p.gh, p.go, p.dk], 0.3, -1, 1);
  GLYPHS.push({ lx: r * 0.08, ly: r * 0.14, q });
}
function objBeam(q, L, p, sd) { const w = Math.max(3, L * 0.09); bevel(q, (v) => poly(v, [[-L * 0.5, -w], [L * 0.5, -w * 0.9], [L * 0.46, w], [-L * 0.5, w * 0.9]]), [p.ice, p.mid, p.lo, p.dk], 0.1, -1, Math.max(1, w * 0.4)); for (let i = 0; i < 4; i++) { q.fillStyle = K(p.dd); q.fillRect(-L * 0.4 + i * L * 0.22, -w * 0.3, 2, w * 0.6); } q.fillStyle = K(p.go); q.fillRect(L * 0.1, -w, L * 0.06, w * 2); }
function objPipe(q, L, p, sd) { const w = Math.max(3, L * 0.08); q.save(); const c1 = [-L * 0.5, 0], c2 = [-L * 0.1, -L * 0.3 * (hash(sd) - 0.3)], c3 = [L * 0.1, L * 0.25], c4 = [L * 0.5, 0]; const pts = bezPts([c1, c2, c3, c4], 18); for (let i = 0; i < pts.length - 1; i++) { bevel(q, (v) => capsule(v, pts[i], pts[i + 1], w, w), [p.ice, p.mid, p.lo, p.dk], 0.1, -1, w * 0.4); } for (let i = 2; i < pts.length - 2; i += 5) { q.fillStyle = K(p.go); q.beginPath(); q.arc(pts[i][0], pts[i][1], w * 1.15, 0, TAU); q.fill(); } q.restore(); }
const OSC = { sword: 2.0, beam: 1.5, pipe: 1.2, tube: 1.15, gear: 0.7, orb: 0.55, plate: 1.0 };
const OBJ = { sword: objSword, plate: objPlate, gear: objGear, tube: objTube, orb: objOrb, beam: objBeam, pipe: objPipe };
// draw one object as a sprite onto gg at (x,y); L = size, ang radians
function putObj(gg, kind, x, y, L, ang, haze, sd, flip = 1, dk = 0) {
  L *= OSC[kind] || 1; const p = PAL(haze, dk), R_ = L * 0.75 + 6, sp = sprite(x - R_, y - R_, R_ * 2, R_ * 2, (q) => { q.translate(x, y); q.rotate(ang); q.scale(flip, 1); const at = GLYPHS.length; OBJ[kind](q, L, p, sd); for (let i = at; i < GLYPHS.length; i++) { const G = GLYPHS[i]; const ca = Math.cos(ang), sa = Math.sin(ang); GLYPHS[i] = { x: x + (G.lx * flip * ca - G.ly * sa), y: y + (G.lx * flip * sa + G.ly * ca), ph: hash(sd * 3.1 + i), haze, d: L }; } }, { lineK: 0.6 });
  blit(gg, sp);
}
// ---- mountains of junk
// m = {x0, x1, base (y of the foot), top: x→y of the ridge, seed, n, size:[a,b], haze, rim}
function mountain(gg, m) {
  const w = m.x1 - m.x0, hMax = m.base - Math.min(...Array.from({ length: 40 }, (_, i) => m.top(m.x0 + w * i / 39))) + 20, y0 = m.base - hMax;
  const cv_ = document.createElement("canvas"); cv_.width = W; cv_.height = H; const q = cv_.getContext("2d");
  const bot = m.bot || (() => m.base + 40);
  const ridge = (v) => { v.beginPath(); v.moveTo(m.x0, bot(m.x0)); for (let x = m.x0; x <= m.x1; x += 2) v.lineTo(x, m.top(x)); v.lineTo(m.x1, bot(m.x1)); for (let x = m.x1; x >= m.x0; x -= 4) v.lineTo(x, bot(x)); v.closePath(); };
  const p = PAL(m.haze);
  q.fillStyle = K(mix(p.dd, p.ink, 0.5)); ridge(q); q.fill();
  const objs = []; const kinds = m.kinds || ["plate", "plate", "sword", "sword", "gear", "tube", "orb", "beam", "pipe", "plate"];
  for (let i = 0; i < m.n; i++) { const h_ = (a) => hash(i * 7.31 + a + m.seed * 11); const x = m.x0 + h_(1) * w, tp = m.top(x), y = tp + 2 + Math.pow(h_(2), m.bias || 1.3) * (bot(x) - 6 - tp), L = m.size[0] + h_(3) * (m.size[1] - m.size[0]); objs.push({ x, y, L, ang: (h_(4) - 0.5) * 2.8, kind: kinds[Math.floor(h_(5) * kinds.length)], sd: i + m.seed * 100, flip: h_(6) > 0.5 ? 1 : -1 }); }
  objs.sort((a, b) => a.y - b.y);
  const layer = cv_.getContext("2d");
  objs.forEach((o) => { const near = (o.y - m.top(o.x)) / Math.max(1, bot(o.x) - m.top(o.x)); putObj(layer, o.kind, o.x, o.y, o.L, o.ang, m.haze, o.sd, o.flip, (m.dark || 0) * Math.min(1, near * 1.3)); });
  (m.props || []).forEach((o, i) => putObj(layer, o.kind, o.x, o.y, o.L / (OSC[o.kind] || 1), o.ang, m.haze, o.sd || 90 + i, o.flip || 1, o.dk || 0));
  // darken depth inside the pile (ambient occlusion): rows of ink with low alpha, banded
  q.save(); q.globalCompositeOperation = "source-atop"; for (let k = 0; k < 4; k++) { q.fillStyle = rgba(m.haze > 0.3 ? p.dd : C.ink, 0.1); q.fillRect(0, m.top(w / 2 + m.x0) + (m.base - m.top(w / 2 + m.x0)) * (0.35 + k * 0.17), W, H); } q.restore();
  // clip to the ridge
  if (!m.noclip) { q.save(); q.globalCompositeOperation = "destination-in"; ridge(q); q.fillStyle = "#000"; q.fill(); q.restore(); }
  // rim light along the ridge
  for (let x = m.x0; x < m.x1; x++) { const y = Math.round(m.top(x)), sl = m.top(x + 2) - m.top(x - 2); if (sl < 1.5 || hash(x * 1.7 + m.seed) > 0.8) { q.fillStyle = K(mix(HZ, C.frost, 0.45 * (1 - m.haze * 0.5))); q.fillRect(x, y, 1, 1); if (hash(x * 3.3) > 0.6) q.fillRect(x, y + 1, 1, 1); } }
  // atmospheric haze: stepped bands toward the top of the ridge
  q.save(); q.globalCompositeOperation = "source-atop"; const hz = m.fog == null ? 0.0 : m.fog; for (let k = 0; k < 5; k++) { q.fillStyle = rgba(HZ, hz * (1 - k / 5) * 0.28); q.fillRect(0, y0 + k * 22, W, 22); } q.restore();
  gg.drawImage(cv_, 0, 0);
  return objs;
}
// ---- the dead crystal golem seated on a ridge (x,y = seat point), scale sc, facing dir
function golem(gg, x, y, sc = 1, dir = -1, haze = 0.25, t = 0) {
  const p = PAL(haze), rust = mix(C.violet_d, C.dusk, 0.5), rustH = mix(C.violet, C.steel_l, 0.35);
  const S = 100 * sc, sp = sprite(x - S * 0.8, y - S * 1.5, S * 1.6, S * 1.8, (q) => {
    q.translate(x, y); q.scale(dir * sc, sc);
    const B = (path, tones, lx = 0.6, ly = -1, st = 2) => bevel(q, path, tones, lx, ly, st);
    // legs (seated, shins forward)
    B((v) => poly(v, [[-34, -10], [10, -16], [46, -8], [48, 8], [10, 10], [-34, 6]]), [p.ice, p.mid, p.lo, p.dk], 0.5, -1, 3);
    B((v) => poly(v, [[30, -10], [52, -4], [56, 14], [34, 16]]), [p.mid, p.lo, p.dk, p.dd]);
    q.fillStyle = K(p.go); q.fillRect(36, 8, 18, 4);
    // torso
    B((v) => poly(v, [[-30, -76], [24, -80], [34, -40], [26, -12], [-26, -14], [-38, -50]]), [p.hi, p.ice, p.mid, p.lo, p.dk], 0.6, -1, 3.5);
    q.fillStyle = K(rust); [[-26, -56, 14, 9], [8, -30, 16, 7], [-14, -24, 9, 6], [12, -70, 10, 14], [-30, -36, 8, 12]].forEach(([a, b, c, d]) => q.fillRect(a, b, c, d)); q.fillStyle = K(rustH); q.fillRect(-26, -56, 14, 2); q.fillRect(8, -30, 16, 2); q.fillRect(12, -70, 10, 2); q.fillStyle = K(rust); [[-22, -47, 2, 8], [16, -56, 2, 10], [-27, -24, 2, 7], [18, -23, 2, 9]].forEach(([a, b, c, d]) => q.fillRect(a, b, c, d));
    // chest crystal socket: dead crystal, one cracked
    B((v) => { v.beginPath(); v.ellipse(-2, -48, 13, 15, 0, 0, TAU); }, [p.go, p.dk, p.dd], 0.3, -1, 2);
    q.fillStyle = K(mix(p.gd, p.ink, 0.5)); poly(q, [[-2, -60], [6, -50], [2, -36], [-8, -40], [-8, -54]]); q.fill();
    q.fillStyle = K(p.gd); poly(q, [[-2, -60], [6, -50], [0, -48], [-4, -56]]); q.fill(); q.strokeStyle = K(p.ink); q.lineWidth = 1.1; q.beginPath(); q.moveTo(0, -58); q.lineTo(-3, -46); q.lineTo(2, -38); q.stroke();
    // pauldron + arms
    B((v) => { v.beginPath(); v.ellipse(-30, -70, 19, 14, -0.3, 0, TAU); }, [p.hi, p.ice, p.mid, p.lo, p.dk], 0.6, -1, 3);
    B((v) => { v.beginPath(); v.ellipse(24, -74, 15, 12, 0.3, 0, TAU); }, [p.ice, p.mid, p.lo, p.dk], 0.6, -1, 3);
    q.fillStyle = K(rust); q.fillRect(-42, -72, 10, 5);
    B((v) => capsule(v, [-34, -64], [-44, -26], 10, 8), [p.ice, p.mid, p.lo, p.dk], 0.6, -1, 3);        // near arm hangs, hand on knee
    B((v) => poly(v, [[-52, -30], [-36, -32], [-32, -10], [-50, -6]]), [p.mid, p.lo, p.dk, p.dd], 0.5, -1, 2);
    B((v) => capsule(v, [28, -66], [44, -46], 8, 6), [p.ice, p.mid, p.lo, p.dk], 0.6, -1, 2);            // far arm broken: stump + cables
    q.strokeStyle = K(p.gd); q.lineWidth = 1.4; q.beginPath(); q.moveTo(44, -46); q.quadraticCurveTo(52, -34, 46, -24); q.moveTo(42, -46); q.quadraticCurveTo(44, -32, 38, -26); q.stroke();
    // neck + head: slumped forward, boxy helmet, cracked, one dead eye
    q.save(); q.translate(2, -80); q.rotate(0.42); q.translate(-2, 84);
    B((v) => poly(v, [[-14, -82], [8, -82], [10, -90], [-12, -90]]), [p.lo, p.dk, p.dd], 0.4, -1, 1.5);
    B((v) => poly(v, [[-22, -92], [-18, -112], [-2, -120], [14, -112], [20, -94], [10, -86], [-14, -86]]), [p.hi, p.ice, p.mid, p.lo, p.dk], 0.6, -1, 3);
    B((v) => poly(v, [[-4, -120], [0, -134], [8, -118]]), [p.ice, p.mid, p.lo, p.dk], 0.5, -1, 2);          // crest
    q.fillStyle = K(p.dd); q.fillRect(-14, -102, 28, 8);                                                         // visor slit
    q.fillStyle = K(mix(p.gd, p.ink, 0.35)); q.fillRect(-12, -101, 7, 4); q.fillStyle = K(p.gd); q.fillRect(5, -101, 6, 3);
    q.strokeStyle = K(p.ink); q.lineWidth = 1.2; q.beginPath(); q.moveTo(8, -118); q.lineTo(3, -108); q.lineTo(9, -100); q.stroke();
    q.fillStyle = K(rust); q.fillRect(-20, -96, 8, 4); q.restore();
    GLYPHS.push({ x: x + dir * 8 * sc, y: y - 98 * sc, ph: 0.3, haze, d: 30, big: 1 });
  }, { lineK: 0.65 });
  blit(gg, sp);
}
// ---- garbage ship: dark turtle shell with scutes, a blunt head and glowing glyph rows underneath
function gship(gg, x, y, w, haze, t, seed = 0, dir = 1) {
  const p = PAL(haze), h = w * 0.27;
  const sp = sprite(x - w * 0.7, y - h * 1.9, w * 1.4, h * 3.4, (q) => {
    q.translate(x, y); q.scale(dir, 1);
    const shell = (v) => { v.beginPath(); v.moveTo(-w * 0.5, h * 0.1); v.bezierCurveTo(-w * 0.52, -h * 1.1, -w * 0.3, -h * 1.7, -w * 0.02, -h * 1.7); v.bezierCurveTo(w * 0.3, -h * 1.7, w * 0.5, -h * 1.0, w * 0.5, h * 0.1); v.closePath(); };
    // tail fin + blunt head (turtle)
    bevel(q, (v) => poly(v, [[-w * 0.48, -h * 0.1], [-w * 0.64, -h * 0.35], [-w * 0.6, h * 0.12], [-w * 0.46, h * 0.2]]), [p.lo, p.dk, p.dd], 0.4, -1, 2);
    bevel(q, (v) => smoothPath(v, [[w * 0.42, -h * 0.5], [w * 0.62, -h * 0.5], [w * 0.74, -h * 0.2], [w * 0.7, h * 0.1], [w * 0.46, h * 0.2]], true, 0.5), [p.lo, p.dk, p.dd, p.ink], 0.4, -1, 2.5);
    q.fillStyle = K(mix(C.glow, HZ, haze * 0.5)); q.fillRect(w * 0.62, -h * 0.28, 3, 2);
    bevel(q, shell, [p.mid, p.lo, p.dk, p.dd, p.ink], 0.5, -1, h * 0.22);
    q.save(); shell(q); q.clip();
    q.strokeStyle = K(p.ink); q.lineWidth = 1.2;
    for (let i = -4; i <= 4; i++) { q.beginPath(); q.moveTo(i * w * 0.12, h * 0.1); q.quadraticCurveTo(i * w * 0.1, -h * 0.9, i * w * 0.035, -h * 1.75); q.stroke(); }
    for (let j = 1; j < 4; j++) { q.beginPath(); q.moveTo(-w * 0.52, h * 0.1 - j * h * 0.42); q.quadraticCurveTo(0, h * 0.1 - j * h * 0.42 - h * 0.38, w * 0.52, h * 0.1 - j * h * 0.42); q.stroke(); }
    q.fillStyle = K(p.dk); for (let i = -4; i < 4; i++) for (let j = 0; j < 3; j++) q.fillRect(i * w * 0.12 + w * 0.045 - 1 + j * 0, -h * 0.3 - j * h * 0.42, 3, 1);
    q.restore();
    bevel(q, (v) => poly(v, [[-w * 0.52, h * 0.05], [w * 0.5, h * 0.05], [w * 0.42, h * 0.42], [w * 0.2, h * 0.58], [-w * 0.22, h * 0.58], [-w * 0.42, h * 0.42]]), [p.dk, p.dd, p.ink, p.ink], 0.4, -1, h * 0.12);
    q.fillStyle = K(p.dd); q.fillRect(-w * 0.1, -h * 1.7, w * 0.2, 3); q.fillRect(-w * 0.03, -h * 1.7 - 4, w * 0.06, 4);
  }, { lineK: 0.5 });
  blit(gg, sp);
  const rows = 3, cols = Math.max(7, Math.floor(w / 6));
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const k = (c + 0.5) / cols, xx = x + dir * (-w * 0.4 + k * w * 0.8), yy = y + h * 0.16 + r * h * 0.14, edge = Math.abs(k - 0.5) * 2; if (yy > y + h * 0.5 - edge * h * 0.22) continue;
    const on = hash(seed * 7 + r * 31 + c + Math.floor(t * 0.6 + hash(c + r) * 5)) > 0.3, col = (c + r) % 4 === 0 ? C.violet : C.glow;
    R(gg, xx - 1, yy, 2, 2, on ? mix(col, HZ, haze * 0.4) : mix(C.glow_d, C.night, 0.55 + haze * 0.2)); }
  glowEll(gg, x, y + h * 0.75, w * 0.34, h * 0.4, C.violet, 0.4 * (1 - haze * 0.4), 4);
  for (let i = 0; i < 4; i++) R(gg, x - w * 0.18 + i * w * 0.12 + Math.sin(t * 2 + i) * 1, y + h * 0.75 + ((t * 8 + i * 5) % 14), 1, 1, rgba(C.violet, 0.6 - (((t * 8 + i * 5) % 14) / 14) * 0.6));
}
// ---- sky: stepped bands, lavender haze at the horizon, a pale moon behind cloud streaks
function sky(gg, hor) {
  const cols = [C.ink, mix(C.ink, C.deep, 0.5), C.deep, mix(C.deep, C.night, 0.5), C.night, mix(C.night, C.dusk, 0.5), C.dusk, mix(C.dusk, C.steel, 0.45), C.steel, mix(C.steel, C.steel_l, 0.5), C.steel_l, mix(C.steel_l, HZ, 0.5), HZ, mix(HZ, C.ice, 0.35)];
  bands(gg, 0, hor + 4, cols, true);
  for (let i = 0; i < 70; i++) { const x = hash(i * 5.1) * W, y = hash(i * 2.3) * hor * 0.45; R(gg, x, y, 1, 1, rgba(C.white, 0.15 + hash(i) * 0.5)); }
  // moon (pale, a dim ring halo)
  const mx = 410, my = 120; glowPx(gg, mx, my, 74, C.ice, 0.22, 5); pdisc(gg, mx, my, 26, mix(C.ice, HZ, 0.15)); pdisc(gg, mx - 4, my - 3, 22, mix(C.frost, C.ice, 0.3)); pell(gg, mx + 8, my + 6, 9, 7, mix(C.ice, HZ, 0.3)); pdisc(gg, mx - 9, my + 7, 4, mix(C.ice, HZ, 0.35));
  // cloud streaks: two flat tones
  [[40, 200, 330, 7, 0.55], [250, 160, 380, 5, 0.4], [-20, 250, 360, 9, 0.65], [120, 100, 220, 4, 0.3], [330, 215, 300, 6, 0.5]].forEach(([x0, y0, len, th, a], i) => { for (let k = 0; k < 2; k++) { const c = k ? mix(HZ, C.frost, 0.25) : mix(C.steel_l, C.violet, 0.3); for (let x = 0; x < len; x++) { const yy = y0 + Math.sin(x * 0.035 + i * 2) * 3 + k * -th * 0.35, hh = th * (0.55 + 0.45 * Math.sin(Math.PI * x / len)) * (k ? 0.45 : 1); R(gg, x0 + x, yy - hh / 2, 1, Math.max(1, hh), rgba(c, a * (k ? 0.8 : 0.45))); } } });
}
// ---- swamp: violet banded water, glowing; live bubbles
function swampBase(gg, y0, y1) {
  const n = 16, cols = []; for (let i = 0; i < n; i++) cols.push(mix(mix(C.violet, C.violet_d, 0.35), C.swamp_d, Math.pow(i / (n - 1), 0.6)));
  bands(gg, y0, y1, cols, true);
  for (let i = 0; i < 260; i++) { const f = Math.pow(hash(i * 1.7), 0.8), y = y0 + f * (y1 - y0), x = hash(i * 9.3) * WB, l = 8 + hash(i * 4.4) * 40 * (f + 0.25); R(gg, x, y, l, 1 + (f > 0.5 ? 1 : 0), rgba(mix(C.violet, C.ice, 0.35), 0.16 + 0.3 * (1 - f))); R(gg, x + 3, y + 2, l * 0.6, 1, rgba(C.swamp_d, 0.35)); }
  // glow patches (toxic essence pools): stepped ellipses
  [[110, 560, 90, 14], [380, 590, 110, 18], [270, 700, 130, 26], [470, 820, 90, 30], [60, 880, 110, 34]].forEach(([x, y, rx, ry]) => glowEll(gg, x, y, rx, ry, C.violet, 0.28, 5));
}
function swampLive(gg, t, y0, y1) {
  for (let i = 0; i < 40; i++) { const per = 3 + hash(i * 3.1) * 3, ph = ((t / per + hash(i * 7.7)) % 1 + 1) % 1, x = 16 + hash(i * 2.9) * (W - 32), y = y0 + 16 + Math.pow(hash(i * 5.3), 0.8) * (y1 - y0 - 30), sc = 0.6 + 1.1 * (y - y0) / (y1 - y0);
    const r = (3.2 + hash(i) * 3.6) * sc * (0.45 + ph * 0.55);
    if (ph < 0.8) { const yy = y - ph * 7 * sc; pdisc(gg, x, yy, r + 1, rgba(C.ink, 0.55)); pdisc(gg, x, yy, r, rgba(mix(C.violet, C.violet_d, 0.45), 1)); pdisc(gg, x, yy + r * 0.25, r * 0.7, rgba(mix(C.violet_d, C.swamp_d, 0.4), 1));
      pline(gg, x - r, yy, x - r * 0.5, yy - r * 0.8, mix(C.ice, C.violet, 0.3)); pline(gg, x - r * 0.5, yy - r * 0.8, x + r * 0.2, yy - r, mix(C.ice, C.violet, 0.3)); R(gg, x - r * 0.45, yy - r * 0.45, Math.max(1, r * 0.4), Math.max(1, r * 0.3), C.frost); if (r > 3) R(gg, x + r * 0.3, yy + r * 0.35, 1, 1, C.glow); }
    else { const k = (ph - 0.8) / 0.2, rr = r * (1 + k * 2.4); pell(gg, x, y, rr, rr * 0.35, rgba(C.violet, 0.5 * (1 - k))); pell(gg, x, y, rr * 0.75, rr * 0.25, rgba(C.swamp_d, 0.7 * (1 - k))); if (k < 0.7) { R(gg, x - 2 - k * 3, y - 3 - k * 6, 1, 2, C.ice); R(gg, x + 2 + k * 3, y - 2 - k * 7, 1, 1, C.violet); R(gg, x, y - 5 - k * 8, 1, 1, C.frost); } } }
  glowEll(gg, 270, y0 + 6, 300, 20, C.violet, 0.12 + 0.03 * Math.sin(t * 0.8), 5);
}
// ---- smoke puffs (stepped, drifting up)
function smoke(gg, x, y, t, o = {}) { const n = o.n || 9, h = o.h || 90, col = o.col || C.smoke; for (let i = 0; i < n; i++) { const u = (((t * (o.sp || 0.06) + i / n) % 1) + 1) % 1, yy = y - u * h, xx = x + Math.sin(i * 2.1 + u * 3) * 8 * (1 + u) + (o.drift || 6) * u, r = (o.r0 || 5) + u * (o.r1 || 16), a = (o.a || 0.4) * Math.sin(Math.PI * Math.min(1, u * 1.1)); pdisc(gg, xx, yy, r, rgba(mix(col, HZ, u * 0.5), a * 0.7)); pdisc(gg, xx + r * 0.2, yy - r * 0.25, r * 0.65, rgba(mix(col, HZ, 0.25 + u * 0.5), a * 0.8)); } }
function glints(gg, t, amt = 1) { GLYPHS.forEach((G, i) => { if (G.x == null) return; const f = Math.sin(t * (1.2 + hash(i) * 2.2) + G.ph * 20) , on = f > 0.7 - 0.25 * amt; if (!on) return; const k = (f - 0.4) / 0.6; const r = G.big ? 5 : 2; glowPx(gg, G.x, G.y, r * 2.2, C.glow, 0.3 * k * (1 - G.haze * 0.5), 3); R(gg, G.x - 1, G.y - 1, 2, 2, mix(C.glow, C.white, 0.5 * k)); }); }

// a spine of the dead giant: vertebrae and shard spikes climbing the peak (x0,y0 base → y1 top)
function spinePeak(gg, x0, yb, yt, haze) {
  const p = PAL(haze, 0.1), n = 10;
  for (let i = 0; i < n; i++) { const u = i / (n - 1), y = yb - u * (yb - yt), x = x0 + Math.sin(u * 3.2) * 7 - u * 2, w = 30 - u * 18, h = 12 - u * 4;
    const sp = sprite(x - w - 10, y - h - 20, w * 2 + 20, h * 2 + 40, (q) => {
      q.translate(x, y); q.rotate(Math.sin(u * 3.2) * 0.12);
      bevel(q, (v) => poly(v, [[-w * 0.5, -h * 0.2], [-w * 1.15, -h * 2.4 - 8 * (1 - u)], [-w * 0.2, -h * 0.4]]), [p.hi, p.ice, p.mid, p.lo], 0.5, -1, 1.5);
      bevel(q, (v) => poly(v, [[w * 0.5, -h * 0.2], [w * 1.2, -h * 2.0 - 6 * (1 - u)], [w * 0.2, -h * 0.4]]), [p.hi, p.ice, p.mid, p.lo], 0.5, -1, 1.5);
      bevel(q, (v) => { v.beginPath(); v.ellipse(0, 0, w * 0.62, h, 0, 0, TAU); }, [p.hi, p.ice, p.mid, p.lo, p.dk], 0.5, -1, h * 0.28);
      q.fillStyle = K(p.dd); q.fillRect(-w * 0.2, -h * 0.35, w * 0.4, h * 0.7); q.fillStyle = K(p.gd); q.fillRect(-1, -1, 2, 2);
    }, { lineK: 0.6 });
    blit(gg, sp); }
}
