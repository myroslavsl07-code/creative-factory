"""street: the slums at night, 450 wide for a pan. Left: Li Yao's crooked house (his window full of processors). Middle: crooked houses, neon signs without words. Right: level crossing, rails run to the far glowing bridge
cam -90 = the house, cam 0 = the lane, cam 90 = the crossing
python p_street.py [prev|full|post] [street_day]     street_day = the same street, same camera, by day: signs and windows are off, cold sun, shadow of the houses behind us lies under the captions"""
from lib import *
DAY = "street_day" in sys.argv
S = Place("street_day" if DAY else "street", horizon=200, floor=322, w=450, seed=21); R = S.r
if DAY:
    glow = emit
    def emit(c, k): return paint({"#6feaff": "#a9dcf0", "#8a7bff": "#a6a4e6", "#a99cff": "#b9b4ee", "#9fe4ff": "#c2e2f4"}.get(c, "#cfe0f8"), wear=.1, dirt=.2, rough=.25)      # lamps and neon are off: pale glass
    S.point = lambda *a, **k: None; _w, _p = wood, plaster; wood = lambda c, **k: _w({"#4d5c92": "#8296cc", "#333e6c": "#5a6a9e", "#2f3a66": "#6377ac"}.get(c, c), **k); plaster = lambda c, **k: _p({"#6c7fb2": "#a9bce6", "#58699e": "#8fa4d6"}.get(c, c), **k)
CY_, VI, ICE = "#6feaff", "#8a7bff", "#d3ecff"

def corr(g, o, U, V, n, amp, mat):
    """corrugated iron: from the corner o along U (n waves) and V"""
    o, U, V = Vector(o), Vector(U), Vector(V); N = U.cross(V).normalized() * amp; k = n * 4; A = []; B = []
    for i in range(k + 1): q = o + U * (i / k) + N * math.sin(i / k * n * math.tau); A.append(g.bm.verts.new(q)); B.append(g.bm.verts.new(q + V))
    for i in range(k): g.bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    g._set(A + B, mat, True)

def win(g, x, z, w, h, y, col=None, fr=None, bars=(2, 2), pw=2.4, shutter=None):
    """window on the front face (local y = y); col None = dark glass"""
    m = fr or paint("#1c2750"); g.box((x, y - .01, z), (w, .02, h), emit(col, pw) if col and not DAY else GL); f = .05
    for d in (-1, 1): g.box((x + d * (w / 2), y - .035, z - f / 2), (f, .07, h + f), m)
    for zz in (z - f / 2, z + h - f / 2): g.box((x, y - .037, zz), (w + f - .004, .07, f), m)
    for i in range(1, bars[0]): g.box((x - w / 2 + w * i / bars[0], y - .03, z), (.03, .03, h), m)
    for i in range(1, bars[1]): g.box((x, y - .031, z + h * i / bars[1]), (w, .03, .03), m)
    g.box((x, y - .07, z - .07), (w + .16, .14, .045), m)
    if shutter: g.box((x - w / 2 - shutter * .5, y - .05, z - .02), (shutter, .03, h + .04), m, 8)

GL = steel("#22305e", .2, .5); W1 = plaster("#6c7fb2", under="#2c3a70", peel=.5, cracks=.6, low=.4); W2 = wood("#4d5c92", plank=.17, vary=.5); W3 = brick("#4a5a96", stains=.55); W4 = plaster("#58699e", under="#263468", peel=.6, cracks=.4, low=.4); TIN = paint("#5a6da6", wear=.55, dirt=.6, rough=.45, metal=.4); TIN2 = rust("#56679c", "#43224a", .5); DK = paint("#1a2448", wear=.3); BM = wood("#333e6c", plank=0, vary=.3)

# ground: broken asphalt with puddles, pavement at the houses
S.floor(wet("#465580", puddles=.62, kind="asphalt", scale=.5), (-16, 16), (-7, 70))
g = S.geo("kerb"); [g.box((-4.4 + i * .82, 2.15 + .03 * math.sin(i * 2), -.02), (.8, .34, .13), concrete("#5b6c98", vary=.4), R.uniform(-2, 2), (R.uniform(-2, 2), R.uniform(-2, 2))) for i in range(5)]; g.done(.015)
S.box((-3.1, 3.4, -.02), (4.2, 2.3, .12), concrete("#47568a", cracks=.6), bevel=.01)

# ---- Li Yao's house: three storeys, each one crooked in its own way
HX, HY = -2.62, 4.35
g = S.geo("h1"); w, d, h = 3.3, 2.6, 2.32; f = -d / 2; g.box((0, 0, 0), (w, d, h), W1)
g.box((-.62, f - .02, 0), (.86, .05, 1.9), paint("#2b3c78", wear=.6)); [g.box((-.62 + x, f - .04, 0), (.08, .08, 1.95), BM) for x in (-.47, .47)]; g.box((-.62, f - .042, 1.93), (1.1, .085, .09), BM); g.ball((-.3, f - .07, .95), .03, steel(), 8)
corr(g, (-1.3, f - .02, 2.18), (1.36, 0, 0), (0, -.62, -.2), 9, .022, TIN); [g.cyl((x, f - .02, 1.75), (x, f - .58, 1.98), .016, DK, seg=6) for x in (-1.24, 0)]
g.box((0, f - .03, h - .12), (w + .1, .1, .12), BM); g.done(.012, (HX, HY, .1), 0, tilt=(0, -.8))
g = S.geo("h2"); w, d, h = 3.05, 2.5, 2.05; f = -d / 2; g.box((0, 0, 0), (w, d, h), W2)                                                     # his room: the window with the garland of processors
win(g, .62, .55, 1.02, .98, f, "#2c5aa8", BM, (2, 1), .8); r = random.Random(4)
for k, (z0, sag) in enumerate(((1.47, .16), (1.4, .34), (1.45, .52), (1.33, .5))):
    for i in range(13): t = (i + .5 + r.uniform(-.25, .25)) / 13; s_ = r.uniform(.04, .066); g.box((.14 + .96 * t, f - .03 - k * .004, z0 - sag * (1 - (2 * t - 1) ** 2)), (s_, .012, s_), r.choice((emit("#4fdcff", 1.9), emit("#a9dcff", 1.7), emit("#7a74ff", 2.2))), 0, (0, r.uniform(-14, 14)), mid=True)
    g.tube([(.11 + 1.02 * t, f - .022, z0 + .03 - sag * (1 - (2 * t - 1) ** 2)) for t in [i / 16 for i in range(17)]], .006, DK, 5)
win(g, -.85, .6, .6, .8, f, None, BM, (1, 2)); g.box((-.02, f - .06, 0), (w + .24, .2, .1), BM); corr(g, (-1.52, f - .012, 1.55), (.42, 0, 0), (0, 0, .5), 4, .015, TIN)
for x in (-1.5, 1.5): g.box((x, f - .02, 0), (.1, .1, h), BM)
g.done(.012, (HX + .22, HY - .1, 2.38), 1.5, tilt=(0, 2.6))
g = S.geo("h3"); w, d, h = 2.5, 2.2, 2.2; f = -d / 2; g.box((0, 0, 0), (w, d, h), W3); win(g, -.5, .6, .7, .9, f, None, DK); win(g, .62, .6, .6, .9, f, VI, DK, pw=1.4); g.done(.012, (HX - .1, HY + .1, 4.4), -2, tilt=(0, -3.2))
# pipe, wires, box of the air conditioner, laundry
S.pipe([(-1.12, 3.02, .1), (-1.12, 3.02, 2.3), (-.98, 3.0, 2.5), (-.94, 3.0, 5.5)], .045, rust()); g = S.geo("ac"); g.box((0, 0, 0), (.62, .34, .44), TIN); g.cyl((-.08, -.18, .22), (-.08, -.19, .22), .17, DK, seg=20); [g.box((-.08, -.2, .22), (.33, .012, .014), TIN, 0, (0, a), True) for a in (0, 60, 120)]; g.done(.012, (-1.62, 3.0, 2.02), 0, tilt=(0, 3))

# ---- row of houses down the lane
def house(x, y, w, d, storeys, seed, roof=True):
    r = random.Random(seed); z = 0; tl = 0
    for i, (h, mat, wins) in enumerate(storeys):
        g = S.geo("house"); ww = w * (1 + r.uniform(-.06, .1) * (i > 0)); f = -d / 2; g.box((0, 0, 0), (ww, d, h + .06), mat); g.box((0, f - .04, h - .1), (ww + .12, .12, .1), BM)
        for wx, wz, a, b, c in wins: win(g, wx * ww, wz * h, a, b, f, c, DK, (2, 1) if a > .7 else (1, 2), r.uniform(1.7, 2.8))
        tl = r.uniform(1.2, 3.4) * (-1 if tl > 0 else 1); ox = r.uniform(-.1, .1); g.done(.015, (x + ox, y, z), r.uniform(-3, 3), tilt=(0, tl if i else tl * .4)); z += h
    if roof:
        g = S.geo("roof"); a = r.uniform(.25, .5); corr(g, (-w * .58, -d * .62, a), (w * 1.16, 0, 0), (0, d * 1.2, -.1), int(w * 6), .02, TIN2); g.box((0, 0, 0), (w * .9, d * .8, a - .05), BM); g.done(0, (x, y, z), r.uniform(-3, 3), tilt=(0, r.uniform(-5, 5)))
    return z
house(-.55, 9.3, 2.5, 3, [(2.4, W4, [(.22, .28, .8, .95, None)]), (2.3, W2, [(-.2, .3, .7, 1., ICE), (.26, .3, .7, 1., None)])], 3)
house(-.2, 14.6, 2.6, 3, [(2.5, W3, []), (2.2, W4, [(.3, .3, .7, .9, CY_)])], 9); house(.1, 20, 2.8, 4, [(2.6, W4, []), (2.4, W3, [(.25, .3, .8, .9, ICE)]), (1.9, W2, [(.1, .3, .8, .8, VI)])], 5)
house(6.3, 10.2, 3.2, 3, [(2.35, W3, [(-.3, .34, .8, .9, None), (.05, .34, .7, .9, VI)])], 7); house(6.4, 16.5, 4, 4, [(2.5, W4, [(-.3, .34, .9, .9, ICE)])], 11); house(6.2, 27, 5, 5, [(2.7, W2, [(-.2, .3, 1.1, 1.1, CY_)])], 13)

g = S.geo('tank'); g.cyl((0, 0, .35), (0, 0, 1.2), .42, TIN, seg=18); g.cyl((0, 0, 1.2), (0, 0, 1.36), .46, DK, .05, 18); [g.box((x, yy, 0), (.06, .06, .4), BM) for x in (-.3, .3) for yy in (-.3, .3)]; g.done(.01, (-.05, 8.7, 4.9), 0, tilt=(0, 4)); S.pipe([(-.95, 8.4, 4.7), (-1.0, 8.4, 5.6), (-.82, 8.4, 5.72)], .07, TIN2)
# ---- signs: neon pictures, no words
def sign(at, w, h, draw, rot=0, frame=True, hang_=None):
    g = S.geo("sign"); g.box((0, .05, 0), (w, .1, h), DK)
    for a, b, q in ((-w / 2, 0, 0), (w / 2, 0, 0)): g.box((a, .05, 0), (.03, .13, h), paint("#33467f"))
    draw(g); g.done(.004, at, rot)
def bowl(g, m=emit(CY_, 9), v=emit("#a99cff", 9)):
    P = [(math.cos(a) * .3, -.02, .42 + math.sin(a) * .27) for a in [math.pi + i / 14 * math.pi for i in range(15)]]; g.tube([(-.3, -.02, .42)] + P + [(.3, -.02, .42)], .02, m, 6); g.cyl((-.36, -.02, .44), (.36, -.02, .44), .02, m, seg=6); g.cyl((-.12, -.02, .12), (.12, -.02, .12), .02, m, seg=6)
    for x in (-.14, 0, .14): g.tube([(x + math.sin(i * .9) * .035, -.02, .53 + i * .045) for i in range(7)], .015, v, 6)
def wrench(g, m=emit("#9fe4ff", 9)):
    g.cyl((-.17, -.02, .2), (.13, -.02, .56), .024, m, seg=6)
    for c, a0 in (((.2, .64), 80), ((-.24, .12), 260)): g.tube([(c[0] + math.cos(rad(a0 + a)) * .11, -.02, c[1] + math.sin(rad(a0 + a)) * .11) for a in range(0, 271, 27)], .02, m, 6)
sign((.62, 7.55, 3.0), 1.0, 1.06, bowl, -8); S.box((.3, 7.62, 4.1), (.9, .05, .05), DK); S.point((.62, 7.2, 3.5), CY_, 16)
sign((-.62, 2.75, 2.35), .72, .82, wrench, -4); S.box((-.95, 2.9, 3.12), (.75, .045, .045), DK); S.point((-.62, 2.4, 2.75), "#8fdcff", 9)

# ---- the crossing: rails, cross on a post, barrier
TX = 2.05; g = S.geo("rails"); st = steel("#b4c8ee", .22, .35)
for d_ in (-.72, .72): g.box((TX + d_, 24, 0), (.075, 62, .085), st)
g.done(.006); g = S.geo("bed"); [g.box((TX, y, -.015), (2.3, .24, .07), BM, R.uniform(-1.5, 1.5)) for y in [3.4 + i * .62 for i in range(56)]]; g.done(.008)
g = S.geo("deck"); [g.box((TX + x, .95, -.03), (.2, 4.3, .1), wood("#2f3a66", plank=0, vary=.4), R.uniform(-.5, .5)) for x in (-.5, -.28, -.06, .16, .38)]; g.done(.01)
g = S.geo("gravel"); [g.rock((TX + R.gauss(0, .95), R.uniform(3.3, 13), .0), R.uniform(.03, .085), concrete("#6478a8", vary=.5), R) for _ in range(420)]; g.done(0)
PX, PY = 3.12, 3.05; g = S.geo("cross"); g.cyl((0, 0, 0), (0, 0, 2.95), .045, steel("#7d90bc", .4), seg=12); wm = paint("#dfeaff", wear=.35, dirt=.3, rough=.5); bl = paint("#2f4fc0", wear=.3)
for a in (38, -38):
    g.box((0, -.07 - .012 * (a > 0), 2.62), (1.02, .024, .17), wm, 0, (0, a), True); [g.box((math.cos(rad(a)) * q, -.084 - .012 * (a > 0), 2.62 - math.sin(rad(a)) * q), (.2, .012, .172), bl, 0, (0, a), True) for q in (-.41, .41)]
g.box((0, -.05, 1.86), (.78, .06, .34), DK); [g.cyl((x, -.09, 2.03), (x, -.2, 2.03), .15, DK, seg=16) for x in (-.21, .21)]; [g.cyl((x, -.2, 2.03), (x, -.215, 2.03), .112, emit(CY_, 7) if x < 0 else paint("#0f1734"), seg=16) for x in (-.21, .21)]; g.done(.005, (PX, PY, 0), -6); S.point((PX - .3, PY - .5, 2.0), CY_, 14)
S.fence((3.9, 6.2, 0), (9, 6.2, 0), 1.5, "planks")

# ---- poles, wires, far bridge and the city
for x, y, h, tl in ((1.12, 5.6, 5.0, 3), (4.2, 7.8, 5.2, -4)): g = S.geo("pole"); g.cyl((0, 0, 0), (0, 0, h), .085, BM, .07, 10); g.box((0, 0, h - .5), (1.1, .07, .08), BM); [g.cyl((q, 0, h - .42), (q, 0, h - .3), .035, ICEI, seg=8) for ICEI in [paint("#a9c4ee")] for q in (-.48, .48)]; g.done(0, (x, y, 0), 4, tilt=(0, tl))
for a, b, s_ in (((.9, 5.6, 4.6), (-1.0, 4, 4.3), .3), ((1.8, 5.6, 4.6), (3.6, 7.8, 4.9), .35), ((.9, 5.6, 4.6), (3.4, 7.8, 4.8), .5), ((4.5, 7.8, 4.8), (7.5, 4, 5.4), .4), ((-1, 2.9, 2.3), (-.2, 7.8, 3.6), .4)): S.cable(a, b, s_, .011)
BR = concrete("#7f97cc", stains=.3); y = 62; g = S.geo("bridge"); g.box((4, y, 12.2), (90, 5, 1.5), BR); g.box((4, y - 2.4, 13.7), (90, .3, .7), BR)
for x in (-22, -6.5, 9, 24.5, 40): g.box((x, y, 0), (2.4, 3, 12.4), BR); g.cyl((x, y, 8.6), (x, y, 12.3), 1.6, BR, 4.2, 4)
g.done(.05, tilt=(0, 0)); S.box((4, y - 2.7, 13.05), (90, .12, .42), emit("#4fe6ff", 7), bevel=0); [S.box((x, y - 1.6, 5.4), (.26, .1, 5), emit("#4fe6ff", 6), bevel=0) for x in (-6.5, 9, 24.5)]
g = S.geo("city"); far = concrete("#8fa9e0", stains=.2); rr = random.Random(6)
for i in range(34): x = -34 + i * 2.7 + rr.uniform(-1, 1); hh = rr.choice((9, 12, 15, 18, 22, 26)) * rr.uniform(.8, 1.1); ww = rr.uniform(2.4, 5.5); g.box((x, 104 + rr.uniform(0, 14), 0), (ww, 4, hh), far); [g.cyl((x, 104, hh), (x, 104, hh + rr.uniform(4, 10)), .35, far, .02, 5) for _ in range(rr.random() < .35)]
g.done(0); g = S.geo("lights"); [g.box((rr.uniform(-34, 58), 103.7, rr.uniform(2, 17)), (.5, .1, .7), emit(rr.choice(("#bfe9ff", "#8fd8ff", "#a6a0ff")), 1.6)) for _ in range(130)]; g.done(0)

# ---- things on the ground; near the camera -> _fg
S.barrel((-1.2, 2.55, .1), .27, .84); S.crate((-3.55, 2.5, .1), .5, 12); S.bucket((-2.35, 2.55, .1), .14, .26); S.cans((-1.0, 1.75, 0), 5, .25); S.rubble((.55, 6.3, 0), .7, 36, .11); S.grass((-.6, 1.0), (5.6, 7.4), 420, .42, bunch=26); S.grass((2.95, 6), (3.3, 6), 520, .4, bunch=34)
S.crate((-1.36, -2.55, 0), .5, 16, h=.42); S.cans((-1.3, -2.5, .42), 3, .12); S.rubble((.1, -2.6, 0), .5, 9, .05, concrete("#3c4a78", vary=.4), heap=0); S.rubble((1.5, -2.5, 0), .4, 24, .12, concrete("#3c4a78", vary=.4)); S.cans((-.3, -2.3, 0), 4, .16)
# ---- light: moon behind on the right, weak fill from the camera, cyan of the signs
if DAY:
    S.moon((-3.4, -5.2, 7.2), (0, 0, 0), "#f0f6ff", 7.5, .6); S.ambient("#9fc2ff", 1.1)
    g = S.geo("behind"); r = random.Random(12); x = -14
    while x < 9: w = r.uniform(1.6, 2.8); g.box((x + w / 2, -9.6, 0), (w + .5, 1, r.uniform(12.6, 13.9)), BM, 0, (0, r.uniform(-3, 3))); x += w
    g.done(0)
    a, b = Vector((-.92, 3.4, 4.15)), Vector((1.0, 5.55, 4.2)); S.cable(a, b, .16, .009); P = hang(a, b, .16, 40)                                                            # washing over the lane: this is what tells the day
    for i, (k, w, h, c) in enumerate(((5, 5, .62, "#dfe9ff"), (12, 4, .5, "#7f9cf0"), (18, 6, .72, "#eef4ff"), (26, 4, .46, "#a79cf0"), (32, 4, .58, "#d3e2ff"))):
        q = S.geo("wash"); m = cloth(c, .4, dirt=.1); n = 8; T0 = [P[k].lerp(P[k + w], j / n) for j in range(n + 1)]; V = [[q.bm.verts.new(t + Vector((math.sin(j * 1.7 + i) * .012 * l, .03 * math.sin(j * 1.3 + i) * l, -h * l / 5))) for j, t in enumerate(T0)] for l in range(6)]
        [q.bm.faces.new((V[l + 1][j], V[l + 1][j + 1], V[l][j + 1], V[l][j])) for l in range(5) for j in range(n)]; q._set([v for r_ in V for v in r_], m, True); q.done(0)
else: S.moon((5, 12, 9), (0, 0, 0), "#c9dcff", 3.4, 1.); S.area((-1.5, -5.4, 4.2), (-.6, 4, 1.4), (4, 2), "#9fb4ff", 190, 130, gloss=False); S.area((-1.9, 1.2, 4.2), (-2.4, 3.2, 1.6), (1.6, .6), "#b9d0ff", 34, 120, gloss=False); S.ambient("#3a55c0", .34)
print("window px", [round(v, 1) for v in (*S.px(-1.96, 3.0, 4.0), *S.px(-.9, 3.0, 2.9))], "cross px", S.px(PX, PY, 2.62), "bridge line px", S.px(4, 59.3, 13.2))
if DAY: S.finish(18, expo=1.3, contrast=1.22, haze_from=12, haze_len=26, haze_k=.72, haze="#c6dcff", fg=None, floor_dark=.6, glow=.3, em_k=.2, cold=.58, sat=1.08)
else: S.finish(18, expo=1.5, contrast=1.35, haze_from=11, haze_len=16, haze_k=.62, haze="#5f8fe0", fg=None, floor_dark=.5, glow=.5, em_k=.6, spot=[(395, 338, 90, 34, -.4)])
