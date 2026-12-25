// cast.js — who is who: the looks. Cold palette, no yellow and no gold.
"use strict";
const RUST = "#6d5a78";
// Small Black: a black, rusty, nicked flying sword, its guard two open black wings. Origin = the grip, the blade along +x.
function smallBlack(t, o = {}) {
  const r = ramp("#23273f", { lk: 0.34, hk: 0.75 }), gl = o.glow ?? 0.5, fl = Math.sin(t * (o.flap || 2.2)) * (o.flapA ?? 0.06);
  const bl = cut([[20, -12], [70, -13], [96, -15], [100, -9], [108, -15], [170, -15], [176, -8], [184, -14], [236, -13], [286, 2, -3], [240, 13, -3], [206, 14], [200, 8], [192, 14], [128, 15], [122, 9], [114, 15], [20, 13]]);
  cel(bl, r, { sh: 8, line: 1.8, in: () => { g.fillStyle = r.l; g.fill(cut([[20, -12], [286, 2, -2], [20, -7]])); g.fillStyle = rgba("#8a5a72", 0.5); for (const [x, y, a, b] of [[52, 5, 14, 5], [92, -4, 11, 5], [148, 6, 18, 4], [206, 0, 12, 6], [250, 5, 9, 4]]) { g.beginPath(); g.ellipse(x, y, a, b, 0.1, 0, TAU); g.fill(); } g.fillStyle = r.d; g.fillRect(26, -1.6, 196, 3.2); } });
  g.save(); g.globalCompositeOperation = "lighter"; g.globalAlpha = gl * (0.75 + 0.25 * Math.sin(t * 3)); for (let i = 0; i < 7; i++) { const x = 38 + i * 27; line(cut([[x, -4], [x + 6, 4], [x + 12, -4], [x + 12, 4]], false), "#65d9f5", 1.8, 1, 0.8); } g.restore();
  for (const k of [-1, 1]) at(16, 0, 0, () => { g.scale(1, k); g.rotate(fl * k * k); for (const [x, y, w, b] of [[-34, -66, 9, -7], [-14, -62, 9, -5], [6, -54, 8.5, -4], [24, -42, 8, -3]]) lock(-2, -6, x, y, w, b, r, { hl: 0.2, line: 1.4 }); cel(cut([[-12, 0], [-14, -16, 3], [14, -18, 3], [18, 0]]), r, { sh: 4, hl: 3, line: 1.6 }); });
  cel(cut([[-50, -6], [10, -7], [10, 7], [-50, 6]]), ramp("#39304c"), { sh: 4, line: 1.6 }); if (S > 0.25) for (let i = 0; i < 7; i++) line(seg(-46 + i * 8, -6, -40 + i * 8, 6), "#141226", 1.8, 0.9, 0.7); cel(spl([[-50, -8], [-60, -6], [-63, 0], [-60, 6], [-50, 8]]), r, { sh: 3, hl: 3, line: 1.5 });
}
const CAST = {
  liyao: {
    name: "ЛИ ЯО", B: BUILD.lean, skin: SKIN("#f4ccb0"), seed: 1, jaw: 0.6, hair: { style: "wild", r: ramp("#1b2142", { dk: 0.62, sk: 0.42, li: "#7fb4ff", lk: 0.3, hk: 0.62 }) }, eyes: { iris: "#3fb2f4", size: 1.08 }, brows: { thick: 1.5, c: "#0b0d20" },
    marks: [{ k: "soot", x: -12, y: 27 }], wear: [{ k: "goggles", r: ramp("#5b6484"), lens: "#e23350", up: 1 }], watch: "n",
    top: { k: "jacket", r: ramp("#d5dfee", { sh: "#262a6c", sk: 0.42, dk: 0.64 }), yoke: ramp("#5a6e9e", { sh: "#1a1c52", sk: 0.42 }), under: ramp("#20263f"), cuff: ramp("#46527a"), collar: ramp("#e2eaf5", { sh: "#262a6c", sk: 0.4 }), belt: ramp("#2a2440"), strap: ramp("#4a3550", { sh: "#140c2c" }), elbow: ramp("#5a6e9e"), band: "#c2314f", patch: "#7d93ba", trim: "#46527a", loose: 1.16 }, hood: ramp("#5a6e9e", { sh: "#1a1c52", sk: 0.42 }),
    bottom: { r: ramp("#2c3557"), tuck: 1, pocket: 1, loose: 1.05, pad: ramp("#56638a") }, shoes: { k: "boot", r: ramp("#2e2a47"), sole: ramp("#0f1122") },
    backItem: (t) => at(-26, -196, 1.98, () => smallBlack(t, { glow: 0.35 }), 0.92, 0.92),
  },
  leung: {
    name: "ТОЛСТЯК ЛЯН", B: BUILD.fat, skin: SKIN("#eeb59d"), seed: 2, fat: 1, jaw: 1, blush: 0.5, bignose: 1, hair: { style: "brush", r: ramp("#20233c") }, eyes: { iris: "#6b7392", shape: "narrow", size: 0.9 }, brows: { thick: 1.5 }, marks: [{ k: "stubble" }], wear: [{ k: "headband", r: ramp("#c23a52") }],
    top: { k: "tunic", r: ramp("#4d6f9e", { sh: "#17184c", sk: 0.42, dk: 0.62 }), trim: ramp("#a9bbd8"), belt: ramp("#33294a"), strap: ramp("#5a3a4e", { sh: "#160c2c" }), pad: ramp("#7f8fb4", { sh: "#1a1c50" }), patch: "#8a9ec4", sleeves: "short" }, muscle: 0.2, wrap: ramp("#8e8ba6"), bottom: { r: ramp("#2f3656"), tuck: 1 }, shoes: { k: "wrap", r: ramp("#6c6788") },
  },
  gang_a: { name: "", B: BUILD.lean, skin: SKIN("#dfae98"), seed: 5, jaw: -0.6, hair: { style: "hood", r: ramp("#3a4468") }, eyes: { iris: "#7f8fb0", shape: "narrow" }, brows: { thick: 1.1 }, wear: [{ k: "mask", r: ramp("#28304c") }], top: { k: "tunic", r: ramp("#3a4468"), trim: ramp("#6b7aa4"), belt: ramp("#241f38"), strap: ramp("#4a3a56"), hem: 58, loose: 1.2 }, bottom: { r: ramp("#262c48"), tuck: 1 }, shoes: { k: "wrap", r: ramp("#5d5a7a") } },
  gang_b: { name: "", B: BUILD.stocky, skin: SKIN("#d9a48c"), seed: 8, jaw: 1.6, chin: 2, hair: { style: "crop", r: ramp("#2a2438") }, eyes: { iris: "#5d6b8a", shape: "narrow" }, brows: { thick: 1.6 }, beard: { style: "goatee", r: ramp("#2a2438") }, marks: [{ k: "scar", x0: -16, y0: -6, x1: -4, y1: 26, b: 3, st: 1 }], top: { k: "vest", r: ramp("#59627f"), under: ramp("#8a94ae"), belt: ramp("#241f38"), sleeves: "none", chain: 0 }, muscle: 1, wrap: ramp("#7d7a96"), bottom: { r: ramp("#30344f"), tuck: 1 }, shoes: { k: "boot", r: ramp("#2b2740") } },
  gang_c: { name: "", B: BUILD.lean, skin: SKIN("#e9bfa6"), seed: 11, jaw: -0.4, hair: { style: "wild", r: ramp("#5a4668") }, eyes: { iris: "#7aa0c0" }, brows: { thick: 1 }, marks: [{ k: "soot", x: -10, y: 22 }], wear: [{ k: "headband", r: ramp("#4c7f9c") }], top: { k: "tunic", r: ramp("#5b5478"), trim: ramp("#9a93b8"), belt: ramp("#241f38"), pad: ramp("#6c7a9e"), sleeves: "short", hem: 40 }, wrap: ramp("#8e8ba6"), bottom: { r: ramp("#2c3150"), tuck: 1 }, shoes: { k: "wrap", r: ramp("#5d5a7a") } },
  wolf: { name: "", eyeGlow: "#ff2f55", claw: "#a3203f", B: BUILD.strong, skin: SKIN("#c9977f"), seed: 14, jaw: 1.4, hair: { style: "none", r: ramp("#1a1c30") }, eyes: { iris: "#ff3b5c", shape: "narrow" }, wear: [{ k: "pelt", r: ramp("#59607c"), eye: "#ff3b5c" }], top: { k: "vest", r: ramp("#2f3150"), under: ramp("#5a4a64"), belt: ramp("#8a2440"), sleeves: "none", chain: 1 }, muscle: 1, wrap: ramp("#6b2238"), bottom: { r: ramp("#23253a"), tuck: 1 }, shoes: { k: "boot", r: ramp("#1b1a2c") } },
};
