"""mountain: the same mountain now, an excursion. Fog, ruins of the round machine (same place in the frame as in p_machine), cracked steps, a kiosk with plush hammers at the right"""
from lib import *
import numpy as np, cv2
from PIL import Image
ART = HERE + "/art/"; os.makedirs(ART, exist_ok=True); MU, MV = 150, 84

def art_sky():
    """white-blue fog with far peaks"""
    H, W = 780, 810; v, u = np.mgrid[0:H, 0:W].astype(np.float32); r = np.random.default_rng(4)
    def fbm(h, w, base, o, seed):
        q = np.random.default_rng(seed); s = np.zeros((h, w), np.float32); a = 1.; t = 0.
        for i in range(o): n = base * 2 ** i; s += a * cv2.resize(q.random((max(2, int(n * h / w) + 2), n + 2), np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .5
        return s / t
    k = np.clip(v / 640, 0, 1)[..., None]; im = np.array([70, 104, 186], np.float32) * (1 - k) + np.array([142, 178, 236], np.float32) * k; c = fbm(H, W, 3, 6, 2)[..., None]; im = im + (c - .5) * 120
    for sd, y0, amp, col, b in ((3, 300, 300, (96, 130, 206), 5), (12, 420, 230, (78, 110, 190), 4)):
        rg = fbm(12, W, 5, 6, sd)[6]; line = y0 - (rg - .42) * amp * 2.1; m = np.clip((v - line[None]) / 3, 0, 1) * np.clip(1 - (v - line[None]) / 330, .15, 1); im = im * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(ART + "mountain_sky.png")
art_sky()

S = Place("mountain", horizon=200, floor=322, seed=41); R = S.r
STEPS, Y0, RUN, RISE = 20, 10., 2.6, .4
def ax(y): return .035 * (y - Y0) if y > Y0 else 0.
def gz(y): return RISE * (math.floor((y - Y0) / RUN) + 1) if y > Y0 else 0.
S.picture((S.wx(135, 300), 300, S.wz(262, 300)), S.wx(270, 300) - S.wx(0, 300), S.wz(0, 300) - S.wz(262, 300), ART + "mountain_sky.png", power=.72)
ST = blocks("#5f72a8", w=1.6, h=.4, stains=.7); IR = rust("#51659c", "#46305e", .5); IR2 = rust("#46588e", "#46305e", .6); DK = paint("#1a2448", wear=.2); LF = leaf("#2f6a8c", .6); LF2 = leaf("#3a5a9c", .6)
# square, steps, some of them broken
S.floor(wet("#42507e", puddles=.42, kind="tiles", tile=1.1, scale=.5), (-14, 14), (-7, Y0 + .1), -.1); g = S.geo("dais"); dm = blocks("#3b487a", w=1.5, h=1.02, gap=.014, stains=.7, rough=.95)
[g.box((-4.5 + i * 1.5 + (.75 if j else 0), -.72 + j * 1.06, -.12), (1.47, 1.03, .12), dm, R.uniform(-1, 1), (R.uniform(-1, 1), R.uniform(-1, 1))) for i in range(7) for j in range(2)]; g.done(.02)
g = S.geo("steps"); wt = concrete("#6a7db4", stains=.6, cracks=.8, scale=.35)
for i in range(STEPS):
    y = Y0 + i * RUN; x = ax(y) - 22
    while x < ax(y) + 22: w = R.uniform(2.4, 5); dz = -R.uniform(.05, .3) if R.random() < .22 else 0; g.box((x + w / 2, y + RUN / 2, RISE * i + dz - .2), (w - .05, RUN + .02, RISE + .2), wt, 0, (R.uniform(-1.4, 1.4) if dz else 0, R.uniform(-2.4, 2.4) if dz else 0)); x += w
top = RISE * STEPS; ye = Y0 + STEPS * RUN; g.box((ax(ye), ye + 14, 0), (60, 28, top), ST); g.done(.05)
for i in range(STEPS): y = Y0 + i * RUN; [S.grass((ax(y) + a - 1.2, ax(y) + a + 1.2), (y - .2, y + .4), 46, .75, LF, RISE * i + .02, .5) for a in [R.uniform(-11, 11) for _ in range(3)]] if i < 9 else None

# ---- what is left of the machine: arcs of the rings, dead signs, three of them still breathe
D = 82.; k = F / (D - CY); C = Vector((S.wx(MU, D), D, S.wz(MV, D))); RR = 88 / k; GD, GL_ = paint("#24325f", wear=.2), emit("#8fe9ff", 5)
def arc(rad_, tube, a0, a1, mat, teeth=24, glyph=36, wide=.9, tilt=0, spin=0, at=C, lit=(), tw=0):
    g = S.geo("arc"); n = max(4, int(abs(a1 - a0) / 5)); P = lambda a, r_, d: (math.cos(a) * r_, d, math.sin(a) * r_); prof = [(-tube, -tube * wide), (tube, -tube * wide), (tube, tube * wide), (-tube, tube * wide)]; rg = []
    for i in range(n + 1): a = rad(a0 + (a1 - a0) * i / n); e = R.uniform(.55, 1.) if i in (0, n) else 1; rg.append([g.bm.verts.new(P(a + (R.uniform(-.05, .05) if i in (0, n) else 0), rad_ + q[0] * e, q[1])) for q in prof])
    for A, B in zip(rg, rg[1:]): [g.bm.faces.new((A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j])) for j in range(4)]
    g.bm.faces.new(rg[0]); g.bm.faces.new(rg[-1][::-1]); g._set([v for q in rg for v in q], mat); lo, hi = min(a0, a1), max(a0, a1)
    for cnt, r_, sx, sy, sz, y, m0 in ((teeth, rad_ + tube * 1.25, tube * 1.3, tube * wide * 2.5, .56, 0, mat), (glyph, rad_, tube * .7, .1, .5, -tube * wide - .06, GD)):
        for i in range(cnt):
            a = i / max(1, cnt) * 360 + (0 if m0 is mat else 180 / max(1, cnt)); a = a - 360 if a > hi else a
            if not lo + 2 < a < hi - 2 or (R.random() < .16): continue
            M = Matrix.Translation(P(rad(a), r_, y)) @ Euler((0, -rad(a), 0)).to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, rad_ * math.tau / cnt * sz, 1)); g._set(bmesh.ops.create_cube(g.bm, size=1, matrix=M)["verts"], GL_ if m0 is GD and i in lit else m0)
    ob = g.done(.05, at); ob.rotation_euler = Euler((rad(tilt), rad(tw), rad(spin)), "XYZ"); return ob
arc(RR * .93, RR * .066, 96, 262, IR, lit=(17, 21)); arc(RR * .93, RR * .066, -92, 28, IR, lit=(33,)); arc(RR * .74, RR * .036, 118, 236, IR2, 0, 30, 1.3, 8, 34); arc(RR * .74, RR * .036, -70, -8, IR2, 0, 30, 1.3, 8, 34)
arc(RR * .52, RR * .042, 150, 330, IR, 16, 0, 1., -34, -30, C + Vector((-RR * .12, -3, -RR * .42)), tw=24); arc(RR * .93, RR * .066, 62, 90, IR, at=Vector((-6.4, 26, gz(26) - RR * .86)), spin=18, tw=-14)
g = S.geo("claws")
for sx in (-1, 1): Q = smooth([C + Vector((q[0] * RR, 1.2, q[1] * RR)) for q in [(sx * 1.32, -.95), (sx * 1.24, -.5), (sx * 1.08, -.12), (sx * .98, .16)][:4 if sx < 0 else 3]], 6); m = len(Q); g.tube(Q, [RR * (.13 - .085 * i / m) for i in range(m)], IR2, 8)
for a, b, s_ in (((-.86, .36), (-.5, -.5), .1), ((.8, .42), (.95, -.6), .16), ((-.7, .6), (-1.6, -.9), .2)): g.tube(hang(C + Vector((a[0] * RR, 0, a[1] * RR)), C + Vector((b[0] * RR, -2, b[1] * RR)), RR * s_, 10), RR * .014, DK, 5)
g.done(.05); S.box((C.x, D - 1, top - .1), (RR * 2.5, 9, 1.2), ST, bevel=.05); S.rubble((C.x - 3, D - 8, top), 7, 60, 1.3, concrete("#6a7db4", vary=.3), heap=.35); S.rubble((-4.2, 14.5, gz(14.5)), 1.5, 26, .42, concrete("#6a7db4", vary=.3), heap=.3)
# pillars: the left ones are broken, signs are dead
for y, sx, off, h in ((20.5, -1, 6.1, 4.6), (31, -1, 8.6, 7.0), (31, 1, 8.6, 3.6), (46.6, -1, 11.6, 5), (46.6, 1, 11.6, 7.4)):
    z = gz(y); x = ax(y) + sx * off; m = blocks("#5c6fa6", w=1.2, h=.6, stains=.7); S.column((x, y, z - .3), 1.15, h, m, base=False); S.box((x, y, z - .3), (1.4, 1.4, .3), m); S.rubble((x, y, z - .3 + h), .55, 12, .36, m, heap=.5); S.box((x, y - .6, z + 1.0), (.2, .06, min(2.1, h * .4)), GD, bevel=0); S.grass((x - .5, x + .5), (y - .7, y + .2), 60, .8, LF, z - .3 + h, .8)
# pines in the fog
def pine(x, y, h, z=0):
    g = S.geo("pine"); g.cyl((0, 0, 0), (0, 0, h * .3), h * .025, DK, seg=7); n = 6
    for i in range(n): q = i / n; z0 = h * (.16 + .8 * q); r_ = h * .2 * (1 - q) + .06 * h * .4; v = g.cyl((0, 0, z0 - h * .05), (0, 0, z0 + h * .19), r_, LF2, .01, 9); [setattr(w, "co", w.co + Vector((R.uniform(-.1, .1) * r_, R.uniform(-.1, .1) * r_, R.uniform(-.16, .06) * r_))) for w in v]
    g.done(0, (x, y, z), R.uniform(0, 360), tilt=(R.uniform(-3, 3), R.uniform(-3, 3)))
for x, y, h in ((-9.4, 27, 8), (-12.5, 34, 10), (12.6, 33, 11), (9.6, 24, 7), (15.5, 41, 12), (-17, 44, 13), (18.6, 47, 12), (-14.8, 50, 10)): pine(x, y, h, gz(y) - .5)

# ---- kiosk with plush hammers
def hammer(at, s, col, col2, rot=0, tilt=(0, 0), face=False, up=True):
    """soft fat hammer; at = lower end of the handle, s = whole length"""
    g = S.geo("hammer"); a, b, sm, ey = cloth(col, .5, dirt=.12), cloth(col2, .5, dirt=.12), cloth("#1c2a60", 0), paint("#070b1c", wear=0, dirt=0, rough=.15); g.tube([(0, 0, z * s) for z in (0, .02, .1, .35, .6, .7)], [.05 * s, .085 * s, .095 * s, .08 * s, .085 * s, .085 * s], b, 14); L = .37 * s
    g.tube([(x * L, 0, .78 * s) for x in (-1, -.97, -.86, -.5, 0, .5, .86, .97, 1)], [.03 * s, .13 * s, .19 * s, .195 * s, .185 * s, .195 * s, .19 * s, .13 * s, .03 * s], a, 20)
    for x in (-.56, .56): g.tube([(x * L - .012 * s, 0, .78 * s), (x * L + .05 * s * (1 if x > 0 else -1), 0, .78 * s)], [.202 * s, .202 * s], b, 20)
    for i in range(5): g.box((0, -.09 * s, (.14 + i * .1) * s), (.05 * s, .02 * s, .014 * s), sm)
    if face: [g.ball((x * s, -.182 * s, .81 * s), .026 * s, ey, 10) for x in (-.07, .07)]; g.tube([(math.cos(rad(q)) * .045 * s, -.187 * s, (.77 + math.sin(rad(q)) * .035) * s) for q in range(200, 341, 20)], .008 * s, ey, 6); [g.ball((x * s, -.172 * s, .775 * s), .02 * s, cloth("#b48cff", 0), 8, .7) for x in (-.115, .115)]
    return g.done(0, at, rot, tilt=tilt)
KX, KY = 1.33, 1.75; W_, D_ = 1.62, 1.0; WH, BL, VI, CY_ = "#d3e0fa", "#4f78e0", "#8a6cf0", "#6fc4f4"; g = S.geo("kiosk"); pw, pb = paint(WH, wear=.2, dirt=.3, rough=.5, metal=0), paint(BL, wear=.25, dirt=.3, rough=.45, metal=0); yf = -D_ / 2
for i in range(9): g.box((-W_ / 2 + W_ * (i + .5) / 9, yf, 0), (W_ / 9 - .004, .06, .92), pw if i % 2 else pb)
g.box((-W_ / 2, 0, 0), (.05, D_, .92), pb); g.box((0, yf - .05, .92), (W_ + .14, .36, .055), pw); g.box((0, D_ / 2, 0), (W_, .05, 2.2), paint("#2a3f86", wear=.2, metal=0))
for x in (-1, 1): g.box((x * (W_ / 2 - .02), yf + .02, .9), (.07, .07, 1.28), pw); g.box((x * (W_ / 2 - .02), D_ / 2 - .05, 0), (.07, .07, 2.4), pw)
for z in (1.28, 1.72): g.box((0, D_ / 2 - .16, z), (W_ - .08, .28, .035), pw)
n = 9                                                                                              # striped awning with a wavy edge
for i in range(n):
    x0, x1 = -W_ / 2 - .12 + (W_ + .24) * i / n, -W_ / 2 - .12 + (W_ + .24) * (i + 1) / n; m = pb if i % 2 else pw; g._set([g.bm.verts.new(p) for p in ()], m) if False else None
    q = [g.bm.verts.new(p) for p in ((x0, yf - .34, 2.08), (x1, yf - .34, 2.08), (x1, D_ / 2, 2.52), (x0, D_ / 2, 2.52))]; g.bm.faces.new(q); g._set(q, m)
    e = [(x0, yf - .345, 2.09), (x0, yf - .345, 1.97)] + [((x0 + x1) / 2 - math.cos(a) * (x1 - x0) / 2, yf - .345, 1.97 - math.sin(a) * .075) for a in [j / 6 * math.pi for j in range(1, 6)]] + [(x1, yf - .345, 1.97), (x1, yf - .345, 2.09)]; q = [g.bm.verts.new(p) for p in e]; g.bm.faces.new(q[::-1]); g._set(q, m)
g.done(.004, (KX, KY, 0), -5)
def kp(x, y, z): c, q = math.cos(rad(-5)), math.sin(rad(-5)); return (KX + x * c - y * q, KY + x * q + y * c, z)
for i, (x, s, a, b, t) in enumerate(((-.62, .5, CY_, WH, 8), (-.27, .43, VI, WH, -6), (.08, .5, WH, BL, 5), (.43, .44, BL, WH, -8), (.72, .48, CY_, VI, 6))): p = kp(x, yf - .2, 1.93 - s); hammer(p, s, a, b, -5, (0, t), True); S.cable((p[0], p[1], 2.1), (p[0], p[1], 1.86), 0, .008)
for i, x in enumerate((-.6, -.3, 0, .3, .6)): hammer(kp(x, .33, 1.755), .36, (BL, WH, VI, CY_, WH)[i], (WH, CY_, WH, BL, VI)[i], R.uniform(-14, 14))
for i, x in enumerate((-.5, -.1, .34)): hammer(kp(x, -.42, .975), .3, (WH, CY_, VI)[i], (VI, WH, WH)[i], R.uniform(-20, 20))
hammer(kp(-.02, .1, 2.2), 1.12, CY_, WH, -5, (0, -16), True)                                         # the big one on the roof = the sign of the shop
hammer((.36, 1.72, -.02), .82, VI, WH, 6, (-9, 10), True)

# ---- signs of an excursion: flags, rope on posts, bin, coin telescope
P = hang(kp(-.95, -.8, 2.2), (-3.0, 6.5, 3.6), .42, 26); g = S.geo("flags"); g.tube(P, .012, DK, 5); fm = [cloth(c, .3, dirt=.1) for c in (WH, BL, CY_, VI)]
for i in range(1, 26, 1): p, q = P[i], P[i + 1] if i < 26 else P[i]; d = (q - p) * .8; v = [g.bm.verts.new(t) for t in (p, p + d, p + d / 2 - Vector((0, 0, .26 + .1 * i / 26)))]; g.bm.faces.new(v); g._set(v, fm[i % 4])
g.done(0); st = steel("#a9bde6", .3, .3); pts = [(-3.3, 6.0), (-1.9, 6.2), (-.5, 6.3), (.9, 6.3), (2.3, 6.2), (3.7, 6.0)]
for x, y in pts: S.cyl((x, y, -.1), (x, y, .92), .055, st); g = S.geo("knob"); g.ball((x, y, .97), .085, st, 12); g.cyl((x, y, -.1), (x, y, -.04), .2, st, seg=18); g.done(0)
for a, b in zip(pts, pts[1:]): S.cable((*a, .86), (*b, .86), .2, .035, cloth("#4a68cc", .4))
g = S.geo("scope"); m = paint("#3f63bc", wear=.4, rough=.35); g.cyl((0, 0, 0), (0, 0, .06), .2, m, seg=20); g.cyl((0, 0, .05), (0, 0, 1.12), .055, m, seg=12); g.box((0, 0, 1.1), (.13, .2, .16), m); g.cyl((0, -.26, 1.31), (0, .2, 1.4), .1, m, .13, 18); g.cyl((0, .2, 1.4), (0, .205, 1.401), .115, steel("#cfe2ff", .1, .1), seg=18); g.done(.006, (-1.72, 2.3, -.1), 28)
S.grass((-2.4, 2.4), (7.4, 9.8), 900, .4, LF, -.1, .4, 40); S.grass((-3, -1.6), (1.2, 4.5), 200, .3, LF, -.1, .4, 12); S.rubble((-1.0, -2.45, -.1), .4, 14, .11, concrete("#3a4878", vary=.4), heap=.1); S.grass((-1.2, -.5), (-2.6, -2.1), 60, .22, LF, -.1); g = S.geo("cup"); g.cyl((.62, -2.3, -.05), (.74, -2.22, -.05), .035, pw, .05, 12); g.done(0)
# ---- light: grey-blue day, sun is lost in the fog on the left
S.moon((-5, 16, 13), (0, 0, 0), "#dce9ff", 2.2, 12.); S.area((0, 1.5, 9), (0, 4, 0), (9, 9), "#b9d0ff", 520, 170, gloss=False); S.area((-1.2, -5.2, 3.2), (.6, 2, 1), (3, 2), "#c2d6ff", 110, 130, gloss=False); S.area((-.2, -2.3, 3.3), (KX, 1.2, 1.4), (1.2, .8), "#e6f0ff", 66, 80, gloss=False); S.point(kp(0, -.1, 1.95), "#e2f4ff", 14, .12); S.ambient("#6f90e0", .5)
print("machine px", S.px(*C), "kiosk px", [round(v) for v in (*S.px(*kp(-.95, yf, 2.95)), *S.px(*kp(.95, yf, 0)))])
S.finish(20, expo=1.05, contrast=1.45, haze="#92b2f0", haze_from=9, haze_len=42, haze_k=.66, fg=4.0, floor_dark=.55, glow=.4, vig=.2, em_k=.6)
