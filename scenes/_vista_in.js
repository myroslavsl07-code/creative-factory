// _vista_in.js: the places of chapter 2 in the look of _vista.js (22.12.2026): Li Yao's workshop, Morning Sun Village, the flashbacks, the open sky,
// and the bridge that lets the old scenes play the pack actors: figure() and castActor() are redirected to packActor().
// Include AFTER _town.js / sky_bg.js, _vista.js and _pack.js; it replaces roomBg, roomFront, villageScene, skyBg, figure, castActor.
(function () {
  const POSE = { run: "walk", walk: "walk", leap: "jump", ride: "idle" };
  figure = function (who, x, gy, o) {
    o = o || {}; const t = clock(o.t || 0), id = who === "leung" ? "leung" : "liyao"; let a = POSE[o.pose] || "idle", q = { dir: o.dir || 1, talk: !!o.talk };
    let yy = gy; if (o.dig) { yy += 0.5 * Math.sin(clock(t) * 6 * o.dig); }
    contactShadow(sp(x), gy, 15, C.ink, 0.5);
    const r = packActor(g, id, a, t, x, yy, q);
    if (typeof FXH !== "undefined" && r) FXH[who] = r.hand; return r;
  };
  castActor = function (g0, id, anim, t, x, gy, o) { o = o || {}; t = clock(t); packActor(g0, id, anim === "walk" ? "walk" : "idle", t, x, gy, { dir: o.dir || (o.flip ? -1 : 1), fps: anim === "walk" ? 11 : undefined, talk: anim === "talk" }); return { head: [x, gy - 80] }; };
})();
const IN = VPAL.night, inC = (a, b, k) => mix(IN.sky[a], IN.sky[b], k);
function shelfSil(x, y, w, h, seed) {                                     // a tall case of books and boxes, one silhouette, a few spines catch the light
  rect(x - 2, y - 3, w + 4, h + 3, IN.dark); const cols = [inC(1, 2, 0.6), inC(2, 3, 0.3), "#3b3566", "#57324f", inC(3, 4, 0.2), inC(1, 2, 0.2)];
  for (let r = 0; r * 24 < h - 18; r++) { const yy = y + r * 24; rect(x, yy, w, 21, mix(IN.dark, IN.sky[1], 0.5)); let u = 1; let i = 0;
    while (u < w - 4) { const q = vh(i + r * 40, seed), bw = 2 + Math.floor(q * 4), bh = 11 + Math.floor(vh(i + r * 40, seed + 1) * 8), c = cols[Math.floor(vh(i + r * 40, seed + 2) * 6)]; if (vh(i + r * 40, seed + 3) > 0.14) { rect(x + u, yy + 21 - bh, bw, bh, c); rect(x + u, yy + 21 - bh, bw, 1, mix(c, IN.rim, 0.45)); if (bw > 3) rect(x + u + 1, yy + 24 - bh, bw - 2, 1, mix(c, IN.rim, 0.25)); } u += bw + (q > 0.9 ? 4 : 0); i++; }
    rect(x - 1, yy + 21, w + 2, 3, mix(IN.sky[2], IN.dark, 0.4)); rect(x - 1, yy + 21, w + 2, 1, mix(IN.sky[3], IN.sky[4], 0.3)); }
}
function skyInWindow(t, x, y, w, h) {                                      // the moon and the city of Floating Spear behind the glass
  const cv = vlayer("in|win" + x, () => { vsky({ seed: 77 }, IN); vmoon({ moon: [x + sp(w * 0.68), y + 38, 24] }, IN); vcloud({}, IN, y + 74, 20, 8, mix(IN.sky[2], IN.sky[4], 0.3), mix(IN.sky[4], IN.moon, 0.6)); });
  g.save(); g.beginPath(); g.rect(x - 60, y, w + 120, h); g.clip(); g.drawImage(cv, -VX, 0); g.globalAlpha = 0.9; cityFar(y + h - 4, t, { spearX: x + sp(w * 0.3), s: 0.75 }); g.globalAlpha = 1; fogBand(y + h - 40, y + h, IN.fog, 0.35); g.restore();
}
roomBg = function (t, P) {
  t = clock(t);
  const cam = P.cam || "room", F = 244, cv = camAt(t, P)[0], holo = cam === "holo", wx = holo ? 58 : 84, wy = 34, ww = 92, wh = 132;
  g.save(); g.translate(sp(-cv * 0.35), 0); skyInWindow(t, wx, wy, ww, wh); g.restore();
  vput(vlayer("in|wall" + cam, (c) => {                                     // the wall with a hole where the window is; light falls off from it
    const W0 = wx - 4, gr = (x, y) => { const d = Math.hypot(Math.max(0, Math.abs(x - wx - ww / 2) - ww / 2), Math.max(0, Math.abs(y - wy - wh / 2) - wh / 2)); return Math.max(0, 1 - d / 105); };
    for (let y = 0; y < F; y++) for (let x = -VX; x < PW + VX; x++) { const k = gr(x, y), n = fbm(x / 21, 60 + Math.floor(y / 26)) - 0.5; let q = 0.1 + k * k * 0.62 + n * 0.1; if (((x + 400) % 36) === 0 || y % 52 === 0) q -= 0.09; q = sp(q * 11 + (((x + y) & 1) ? 0.22 : -0.22)) / 11; pset(x, y, mix(IN.dark, inC(2, 3, 0.35), Math.max(0, q))); }
    g.save(); g.globalCompositeOperation = "destination-out"; rect(wx, wy, ww, wh, "#000"); g.restore();
    rect(W0, wy - 4, ww + 8, 4, IN.dark); rect(W0, wy, 4, wh, IN.dark); rect(wx + ww, wy, 4, wh, IN.dark); for (const u of [0.33, 0.66]) rect(wx + sp(ww * u), wy, 2, wh, IN.dark); for (const v of [0.3, 0.65]) rect(wx, wy + sp(wh * v), ww, 2, IN.dark);
    rect(wx - 8, wy + wh, ww + 16, 5, mix(IN.sky[2], IN.dark, 0.3)); rect(wx - 8, wy + wh, ww + 16, 1, IN.rim);
    for (let i = 0; i < 9; i++) { const x = wx - 4 + i * 12, k = i % 4; if (k === 0) { rect(x, wy + wh - 11, 6, 11, IN.dark); rect(x + 1, wy + wh - 7, 4, 6, "#7a8cf0"); } else if (k === 1) { rect(x, wy + wh - 6, 9, 6, IN.dark); } else if (k === 2) { disc(x + 3, wy + wh - 5, 4, IN.dark); disc(x + 3, wy + wh - 5, 2, "#65d9f5"); } }
    if (!holo) { shelfSil(4, 72, 52, 172, 3); shelfSil(-120, 60, 90, 184, 9); shelfSil(236, 66, 70, 178, 5); } else { shelfSil(168, 66, 62, 178, 3); shelfSil(-70, 72, 56, 172, 9); shelfSil(250, 60, 80, 184, 5); }
  }), cv, 1);
  g.save(); g.translate(sp(-cv), 0);
  // the wall of salvaged weapons: short, clean, on hooks
  const rx = holo ? 22 : 62 + 118, sw = [["rack_sword_a", 0], ["rack_sword_b", 13], ["rack_sword_c", 26]]; if (typeof castProp === "function") sw.forEach(([id, u], i) => { castProp(g, id, rx + u, 108 + i * 3, { ang: -Math.PI / 2, t }); }); rect(rx - 6, 80, 40, 2, IN.dark); rect(rx - 6, 80, 40, 1, mix(IN.sky[3], IN.sky[4], 0.4));
  // light shafts from the window with slow dust
  for (const u of [0, 0.34, 0.67]) { const x = wx + ww * u; glowPoly([[x, wy + 10], [x + 26, wy + 10], [x - 34, F + 24], [x - 84, F + 24]], IN.moon, 0.16, 0.02); }
  for (let i = 0; i < 26; i++) { const u = (t * (0.02 + 0.03 * vh(i, 501)) + vh(i, 502)) % 1, x = wx + vh(i, 503) * ww - u * 60, y = wy + 20 + u * 190; pset(sp(x + Math.sin(t + i) * 3), sp(y), rgba(IN.moon, 0.6 * Math.sin(Math.PI * u))); }
  g.restore();
  if (P.holo) { const k = smooth((t - (P.holo.t0 || 0)) / 0.8) * 0.72; g.fillStyle = rgba(IN.dark, k); g.fillRect(0, 0, PW, 244); }        // the room goes dark for the hologram
  // processors on ropes: two depths, back ones flat against the light, front ones big and dark with a cyan eye
  const R = P.ropes || {}, many = (R.n || 0) > 60, sway = (i) => Math.sin(t * 0.7 + i * 1.7) * 1.2;
  for (const [k, n, s, L, c] of [[0.6, many ? 46 : 26, 3, many ? 200 : 104, inC(2, 3, 0.2)], [1.15, many ? 26 : 13, 6, many ? 170 : 74, IN.dark]]) for (let i = 0; i < n; i++) {
    const x = -140 + (i + vh(i, 511 + s) * 0.8) * (500 / n) - cv * k, len = sp(14 + vh(i, 512 + s) * L), dx = sway(i + s); if (x < -12 || x > PW + 12) continue;
    const X = sp(x + dx), r = s; rect(X, 0, 1, len, IN.dark); rect(X - r, len, r * 2, r * 2, IN.dark); rect(X - r + 1, len + 1, r * 2 - 2, r * 2 - 2, c === IN.dark ? inC(1, 2, 0.5) : c); rect(X - r + 1, len, r * 2 - 2, 1, mix(c, IN.rim, 0.5));
    if (s > 3) { rect(X - 3, len + 4, 2, 2, IN.dark); rect(X + 1, len + 4, 2, 2, IN.dark); if (Math.sin(t * 1.3 + i * 2.1) > 0.35) { rect(X - 3, len + 4, 2, 2, IN.glow); rect(X + 1, len + 4, 2, 2, IN.glow); glowDisc(X, len + 5, 9, IN.glow, 0.35); } rect(X - 3, len + 9, 6, 1, IN.dark); } }
  vput(vlayer("in|floor" + cam, () => {
    for (let y = F; y < PH; y++) { const k = Math.min(1, (y - F) / 40); rect(-VX, y, VW, 1, mix(mix(inC(2, 3, 0.3), IN.dark, 0.25), IN.dark, Math.pow(k, 0.7))); }
    for (const y of [250, 258, 270]) rect(-VX, y, VW, 1, mix(IN.sky[1], IN.dark, 0.6)); for (let i = 0; i < 40; i++) rect(sp(-VX + vh(i, 521) * VW), [245, 251, 259][i % 3], 1, [5, 7, 11][i % 3], mix(IN.sky[1], IN.dark, 0.6));
    rect(-VX, F - 1, VW, 1, IN.dark); rect(-VX, F, VW, 1, mix(inC(3, 4, 0.3), IN.dark, 0.2)); g.save(); g.translate(wx + 10, 252); g.scale(1, 0.13); glowDisc(0, 0, 80, IN.moon, 0.55); g.restore();
    for (const [x, n] of holo ? [[158, 5], [-14, 6], [-60, 3]] : [[180, 8], [150, 5], [-40, 6], [252, 7]]) for (let i = 0; i < n; i++) { const w = 20 - (i % 3) * 3, y = F - 4 - i * 5, c = ["#3b3566", inC(2, 3, 0.4), "#57324f", inC(1, 2, 0.8)][(i + n) % 4]; rect(x - 1, y - 1, w + 2, 6, IN.dark); rect(x + (i % 2), y, w, 4, c); rect(x + (i % 2), y, w, 1, mix(c, IN.rim, 0.45)); }
    if (!holo) { rect(-2, F - 9, 62, 10, IN.dark); rect(-2, F - 8, 60, 7, inC(2, 3, 0.2)); rect(-2, F - 8, 60, 1, IN.rim); }
  }), cv, 1);
  mist(t, 236, 26, IN.fog, 0.12, 5, cv, 531);
  g.save(); g.translate(0, 0); roomFront(t, cam, cv); g.restore();
};
roomFront = function (t, cam, cv) {                                         // near clutter under the captions: one dark mass, thin rim, a few living glyphs
  vput(vlayer("in|front", (c) => { heap((x) => 336 - Math.pow(Math.abs(((x + 400) % 216) - 108) / 108, 2) * 40 - fbm(x / 30, 540) * 16, 541, 110, 14, 62, 0.8); lit(c, { top: mix(IN.sky[1], IN.sky[2], 0.25), bot: IN.dark, rim: mix(IN.sky[3], IN.sky[4], 0.5), rimA: 0.8, fall: 54, tone: 0.18, moonX: 104, inner: 0.28 }); }), cv || 0, 1.4);
  for (let i = 0; i < 12; i++) { const f = Math.sin(t * (0.8 + vh(i, 551)) + i * 3); if (f > 0) { const x = sp(vh(i, 552) * 360 - 70 - (cv || 0) * 1.4), y = 318 + sp(vh(i, 553) * 56); glowDisc(x, y, 5, IN.glow, 0.35 * f); rect(x, y, 2, 1, IN.glow); } }
};
const VC = VPAL.violet;
function block(x, y, w, seed, ww, wh, tone) {                                // a rental block: flat face, a grid of dead windows, tanks and pipes on the roof
  rect(x, y, w, PH - y, tone); rect(x + 4, y - 9, 12, 9, tone); rect(x + w - 16, y - 16, 4, 16, tone); if (seed % 2) { rect(x + (w >> 1), y - 26, 2, 26, tone); rect(x + (w >> 1) - 7, y - 22, 16, 2, tone); }
  for (let r = 0; y + 10 + r * (wh + 8) < 300; r++) for (let i = 0; i * (ww + 6) < w - ww - 6; i++) { const X = x + 6 + i * (ww + 6), Y = y + 10 + r * (wh + 8); rect(X, Y, ww, wh, "#000000"); rect(X - 1, Y + wh, ww + 2, 1, "#e0e0e0"); }
  for (let i = 0; i < 3; i++) { const X = x + sp(vh(i, seed) * (w - 6)); rect(X, y + 6, 2, 260, TN[3]); }
}
villageScene = function (t, P) {
  t = clock(t);
  const street = P.mode === "street", cv = camAt(t, P), cam = cv[0], V = { seed: 91, moon: street ? [58, 74, 30] : [112, 72, 36] }, S = VC.sky;
  g.save(); g.translate(0, sp(-cv[1] * 0.4));
  vput(vlayer("vil|sky" + street, () => { vsky(V, VC); vmoon(V, VC); }), cam, 0.04);
  vput(vlayer("vil|c1", () => vcloud(V, VC, 92, 22, 5, mix(S[2], S[4], 0.15), mix(S[4], VC.moon, 0.6))), cam - t * 1.4 / 0.06, 0.06); vput(vlayer("vil|c2", () => vcloud(V, VC, 140, 26, 15, mix(S[3], S[4], 0.35), mix(S[4], VC.moon, 0.6))), cam - t * 2.4 / 0.1, 0.1);
  g.save(); g.translate(sp(-cam * 0.16), 0); cityFar(204, t, { spearX: street ? 176 : 158, s: street ? 1.1 : 1.4 }); g.restore(); fogBand(150, 206, VC.fog, 0.4);
  if (!street) { g.save(); g.translate(sp(-cam * 0.3), 0); plant23(10, 208, t); g.restore(); }
  const L = (n, k, fn, o) => vput(vlayer("vil|" + n + street, (c) => { fn(); lit(c, Object.assign({ moonX: V.moon[0], rim: VC.rim }, o)); }), cam, k);
  L("far", 0.45, () => { for (let i = 0; i < 17; i++) block(-VX + i * 34, 188 - sp(vh(i, 601) * 30), 30, i, 4, 5, TN[1 + i % 3]); }, { top: mix(S[3], S[4], 0.3), bot: mix(S[4], S[3], 0.3), rimA: 0.5, fall: 90, tone: 0.3, inner: 0.1 });
  fogBand(176, 250, VC.fog, 0.36); mist(t, 214, 40, VC.fog, 0.3, 6, cam * 0.5, 611);
  const B = street ? [[-150, 96, 96], [-46, 122, 88], [52, 160, 62], [124, 84, 104], [240, 118, 90]] : [[-160, 150, 74], [-76, 176, 70], [4, 160, 62], [78, 204, 52], [142, 138, 78], [232, 168, 80]];
  L("near", 1, () => { B.forEach(([x, y, w], i) => block(x, y, w, i + 3, street ? 8 : 6, street ? 11 : 8, TN[(i * 2 + 1) % 4])); }, { top: mix(S[1], S[2], 0.75), bot: mix(S[1], VC.dark, 0.3), rimA: 0.85, fall: 150, tone: 0.34, inner: 0.1 });
  // a few living windows, and his: the bright one
  const wd = street ? [8, 11, 14, 19] : [6, 8, 12, 16], px = (b, i, r) => [sp(B[b][0] + 6 + i * wd[2] - cam), B[b][1] + 10 + r * wd[3]];
  [[0, 2, 3], [1, 1, 4], [1, 3, 1], [4, 2, 5], [3, 1, 2], [2, 0, 3]].forEach(([b, i, r], n) => { if (Math.sin(t * 0.7 + n * 9) > -0.93) { const [X, Y] = px(b, i, r); rect(X, Y, wd[0], wd[1], n % 2 ? "#7a6fd0" : "#5a62b8"); } });
  { const [X, Y] = px(street ? 3 : 4, street ? 2 : 1, street ? 3 : 2), f = 0.9 + 0.1 * Math.sin(t * 5); glowDisc(X + 4, Y + 5, street ? 46 : 34, VC.glow, 0.35 * f); glowDisc(X + 4, Y + 5, 16, "#65d9f5", 0.6 * f); rect(X - 1, Y - 1, wd[0] + 2, wd[1] + 2, VC.dark); rect(X, Y, wd[0], wd[1], "#c9f4ff"); if (street) { const b = sp(Math.sin(t * 1.3)); disc(X + 4 + b, Y + 5, 2, VC.dark); rect(X + 1 + b, Y + 7, 6, 4, VC.dark); } glowPoly([[X, Y + wd[1]], [X + wd[0], Y + wd[1]], [X + 26, 300], [X - 26, 300]], "#65d9f5", 0.16, 0.0); }
  if (street) { line(sp(40 - cam), 150, sp(126 - cam), 158, VC.dark, 1); for (let k = 0; k < 6; k++) { const x = 52 + k * 12 - cam, w = sp(Math.sin(t * 1.5 + k)); rect(sp(x + w), 153 + k, 7, 9, ["#54418f", "#33265f", "#8469bb"][k % 3]); rect(sp(x), 152 + k, 7, 1, VC.rim); } }
  mist(t, 262, 34, VC.fog, 0.3, 9, cam, 621);
  vput(vlayer("vil|street", () => { for (let y = 286; y < PH + 24; y++) rect(-VX, y, VW, 1, mix(mix(S[2], VC.dark, 0.35), VC.dark, Math.min(1, (y - 286) / 34))); rect(-VX, 286, VW, 1, mix(S[3], S[4], 0.4)); for (let i = 0; i < 12; i++) { const x = sp(-VX + vh(i, 631) * VW), y = 292 + sp(vh(i, 632) * 14), w = 16 + sp(vh(i, 633) * 28); ell(x, y, w >> 1, 2, mix(S[3], S[4], 0.3)); rect(x - (w >> 2), y, w >> 2, 1, VC.rim); } }), cam, 1);
  vput(vlayer("vil|fg", (c) => { heap((x) => 340 - Math.pow(Math.abs(((x + 400) % 216) - 108) / 108, 2) * 34 - fbm(x / 30, 640) * 16, 641, 110, 14, 62, 0.8); for (let i = 0; i < 40; i++) { const x = -VX + i * 14, h = 40 + sp(vh(i, 645) * 12); line(x, 352, x + sp((vh(i, 646) - 0.5) * 8), 352 - h, TN[0], 2); } for (const y of [316, 326]) line(-VX, y, PW + VX, y + 4, TN[0], 1); lit(c, { top: mix(S[1], S[2], 0.3), bot: VC.dark, rim: mix(S[3], S[4], 0.5), rimA: 0.8, fall: 56, tone: 0.18, moonX: V.moon[0], inner: 0.28 }); }), cam, 1.35);
  g.restore(); vignette(P.vig == null ? 0.4 : P.vig * 0.8);
};
// The open sky of chapter 1: the same moon and cloud banks as the Graveyard, the heaps far below.
const _skyBgOld = typeof skyBg === "function" ? skyBg : null;
if (_skyBgOld) skyBg = function (t, P) {
  t = clock(t);
  const rise = P.mode === "rise", dy = rise ? sp(110 * Math.min(1, window.CAM_T / 3) * Math.min(1, window.CAM_T / 3) * (3 - 2 * Math.min(1, window.CAM_T / 3))) : 0, V = { seed: 71, moon: [158, 84, 40] }, S = IN.sky, cam = typeof skyCam === "function" ? skyCam() : 0, w = P.mode === "horizon" ? 1.4 : 9;
  vput(vlayer("sky|0", () => { vsky(V, IN); vmoon(V, IN); }), cam, 0.04);
  for (let i = 0; i < 4; i++) { const cvs = vlayer("sky|c" + i, () => vcloud(V, IN, 76 + i * 52, 24 + i * 5, 81 + i * 7, mix(S[2 + (i > 1 ? 1 : 0)], S[4], 0.12 + i * 0.12), mix(S[4], IN.moon, 0.6))), sh = ((t * w * (0.5 + i * 0.5) + cam * (0.1 + i * 0.08)) % VW + VW) % VW; g.drawImage(cvs, sp(-sh) , 0); g.drawImage(cvs, sp(-sh) + VW, 0); }
  g.save(); g.translate(0, dy);
  vput(vlayer("sky|far", (c) => { heap((x) => 296 - fbm(x / 46, 73) * 46, 173, 70, 8, 40); lit(c, { top: mix(S[4], S[5], 0.2), bot: mix(S[4], S[3], 0.3), rim: IN.rim, rimA: 0.4, fall: 60, tone: 0.06, moonX: 158 }); }), cam, 0.2);
  fogBand(250, 330, IN.fog, 0.5); mist(t, 300, 36, IN.fog, 0.35, 7, cam * 0.3, 651);
  vput(vlayer("sky|near", (c) => { heap((x) => 346 - fbm(x / 38, 75) * 34, 175, 70, 12, 46, 1.2); lit(c, { top: mix(S[1], S[2], 0.8), bot: IN.dark, rim: IN.rim, rimA: 0.7, fall: 50, tone: 0.2, moonX: 158, inner: 0.22 }); }), cam, 0.6);
  g.restore();
};
