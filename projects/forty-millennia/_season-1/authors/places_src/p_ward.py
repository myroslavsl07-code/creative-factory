"""ward: a hospital room at night. Bed by the window (head on the left), the empty screen of strength above it, bedside table, chair in the corner. Rain and snow fall behind the transparent panes: the engine draws them
ward       empty bed, the blanket is turned back          ward_sick  the blanket over a lying body, alone (transparent): place -> head of the sick one on the pillow -> ward_sick -> visitors"""
from lib_b import *
MODE = "sick" if "sick" in sys.argv else ""; sys.argv = [q for q in sys.argv if q != "sick"]
S = Place("ward" + ("_sick" if MODE else ""), horizon=200, floor=322, seed=33); R = S.r; no = Noise(14)
XL, XR, YB, H = -2.1, 2.12, 2.72, 3.05; wx, wz, ww, wh = 1.14, 1.02, 1.14, 1.42
low = tiles("#7f9ad6", .16, .16, "#26356c", .005, .14, .16, .3); up = plaster("#5d88cc", cracks=.10, peel=0., stains=.22, bump=.12)
S.wall((XL, YB), (XR, YB), 1.02, low, .1); S.wall((XL, YB), (XR, YB), H - 1.06, up, .1, holes=[(wx - XL, wz - 1.06, ww, wh)], z=1.06); S.box((0, YB - .065, 1.0), (4.3, .03, .07), paint("#3f5cae", wear=.1))
for x, y0, y1 in ((XL, -6.5, YB), (XR, YB, -6.5)): S.wall((x, y0), (x, y1), 1.02, low, .1); S.wall((x, y0), (x, y1), H - 1.06, up, .1, z=1.06)
S.box((0, YB - .07, 0), (4.3, .03, .1), paint("#23356f", wear=.1))
@material
def lino(a="#4a62ae", b="#3f55a0"):
    """clean hospital floor: large faint squares, waxed"""
    t = T("lino", a); p = t.n("NewGeometry", 0); x, y = t.sep(p, 0), t.sep(p, 1); c = t.n("TexChecker", 0, Vector=t.xyz(t.add(x, .3), y, .01), Color1=a, Color2=b, Scale=1.55); n = t.noise(p, 2.4, 5, .6); q = t.noise(p, 60, 2, .5); return t.out(t.shade(c, t.mul(t.mr(n, .3, .7, .82, 1.08), t.mr(q, .3, .7, .93, 1.05))), t.mr(n, .3, .7, .16, .34), normal=t.bump(n, .08, .01), Specular_IOR_Level=.6)
S.floor(lino(), x=(-2.4, 2.4), y=(-6.5, 3)); S.box((0, -1.8, H), (4.6, 9.4, .1), concrete("#5a70b4", .2, .1))
# ---- window: frame, panes are holes, the roofs of the city far below, curtains, radiator
fr = paint("#a9bcec", .35, .1, .15); S.window((wx, YB, wz), ww, wh, 0, fr, (2, 1), glassy=False)
for x, w_, h_, k in ((.35, .9, 1.9, 0), (1.35, .7, 2.6, 1), (2.1, 1.0, 1.5, 0), (2.9, .9, 2.9, 1), (3.9, 1.2, 2.0, 0), (-.4, .8, 2.3, 1)):
    S.box((x + 1.6, 13 + k, -.8), (w_, .8, h_ + .55), emit("#101c50" if k else "#0b1440", 1.), bevel=0)
    for i in range(4):
        for j in range(5):
            if R.random() < .28: S.box((x + 1.6 + (i - 1.5) * w_ * .22, 12.58 + k, -.6 + j * .42 + .3), (.09, .01, .13), emit("#8fd8ff", R.uniform(.7, 1.6)), bevel=0)
cu = cloth("#7f9ae0", .5, .8, dirt=.15); S.curtain((wx - ww / 2 - .30, YB - .16, 2.66), (wx - ww / 2 + .02, YB - .16, 2.66), 1.98, cu, 4, .04); S.curtain((wx + ww / 2 - .04, YB - .16, 2.66), (wx + ww / 2 + .32, YB - .16, 2.66), 1.98, cu, 4, .04); S.cyl((wx - ww / 2 - .36, YB - .16, 2.68), (wx + ww / 2 + .38, YB - .16, 2.68), .016, steel("#aebde6", .25, .2))
g = S.geo("rad"); [g.box((wx - .42 + i * .094, YB - .12, .16), (.07, .09, .62), fr) for i in range(10)]; g.box((wx, YB - .12, .20), (.96, .05, .05), fr); g.box((wx, YB - .12, .70), (.96, .05, .05), fr); g.done(.012)
# ---- bed along the wall, head on the left
BX0, BX1, BY0, BY1, BZ = -1.62, .42, 1.42, 2.34, .60; mt = steel("#aebde6", .25, .15); wh_ = paint("#c3d2f6", .3, .05, .1); sheet = cloth("#c9d8fa", .55, .7, dirt=.08); blk = cloth("#5f7fd8", .6, .9, dirt=.12); ym = (BY0 + BY1) / 2
S.box(((BX0 + BX1) / 2, ym, .30), (BX1 - BX0, .84, .07), mt); g = S.geo("legs")
for x in (BX0 + .16, BX1 - .16):
    for y in (BY0 + .08, BY1 - .08): g.cyl((x, y, .10), (x, y, .32), .022, mt); g.cyl((x, y - .02, .055), (x, y + .02, .055), .052, cloth("#141c40", 0), seg=16)
    g.box((x, ym, .16), (.03, .8, .03), mt)
g.done(.004)
for x, h_ in ((BX0 - .03, 1.12), (BX1 + .03, .92)): g = S.geo("board"); g.tube(smooth([(x, BY0 + .02, .12), (x, BY0 + .02, h_ - .12), (x, BY0 + .12, h_), (x, BY1 - .12, h_), (x, BY1 - .02, h_ - .12), (x, BY1 - .02, .12)], 5), .024, mt); g.box((x, ym, .40), (.03, .74, h_ - .50), wh_); g.done(.006)
g = S.geo("rail"); g.tube(smooth([(-.95, BY0 - .035, .36), (-.95, BY0 - .035, .74), (-.88, BY0 - .035, .80), (-.30, BY0 - .035, .80), (-.23, BY0 - .035, .74), (-.23, BY0 - .035, .36)], 5), .013, mt); [g.tube([(x, BY0 - .035, .40), (x, BY0 - .035, .79)], .008, mt) for x in (-.76, -.59, -.42)]; g.done(0); rail = bpy.context.scene.objects[-1]
def pad(x0, x1, y0, y1, z0, z1, mat, e=.07, n=(60, 36), f=None):
    """a soft block: top and sides in one skin"""
    u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(-1, 1, n[1]), indexing="ij"); a = lambda t: np.sign(t) * (1 - (1 - np.abs(t)) ** 1.0); X = (x0 + x1) / 2 + (x1 - x0) / 2 * np.clip(u * 1.18, -1, 1); Y = (y0 + y1) / 2 + (y1 - y0) / 2 * np.clip(v * 1.30, -1, 1); d = np.maximum(ss(.80, 1., np.abs(u)), ss(.70, 1., np.abs(v))); Z = z1 - (z1 - z0) * d ** 1.6 - e * .25 * ss(.6, .85, np.abs(u)) - e * .25 * ss(.5, .77, np.abs(v)) + (f(X, Y) if f else 0) * (1 - d); return put(grid("pad", np.stack([X, Y, Z], -1), mat))
pad(BX0 + .02, BX1 - .02, BY0, BY1, .37, BZ, sheet, .05, f=lambda X, Y: .008 * no.ridge(X * 3, Y * 3, 1., 3)); pad(BX0 + .05, BX0 + .56, BY0 + .10, BY1 - .06, BZ - .01, BZ + .15, cloth("#dbe6ff", .8, 1., dirt=.05), .10, (40, 40), lambda X, Y: -.055 * np.exp(-(((X + 1.30) / .16) ** 2 + ((Y - 1.86) / .20) ** 2)) + .012 * no.ridge(X * 4, Y * 4, 2., 3))
PIL = (-1.28, 1.80, BZ + .13)
def blanket(x0, x1, body, mat, seed=0):
    """cloth over the bed: top, then down over the near edge in folds"""
    m, n = 150, 110; nz = Noise(seed + 4); u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n), indexing="ij"); X = x0 + (x1 - x0) * u; L = (BY1 - BY0) + .03; q = v * (L + .34); top = q < L; Y = np.where(top, BY1 + .015 - q, BY0 - .018 - .02 * np.sin((q - L) * 9)); hang = np.clip(q - L, 0, 1)
    Z = np.where(top, BZ + .035, BZ + .035 - hang * 1.0) + np.where(top, .012 * nz.ridge(X * 2.6, Y * 2.6, 1., 4) + .010 * nz.fbm(X * 6, Y * 6, 2., 3), 0); r_ = ss(L - .10, L, q) * (q < L); Z = Z - .03 * r_; f = ss(0, .3, hang); Y = Y - f * (.030 * np.sin(X * 21 + 2.4 * nz(X * 3, 0.)) + .018 * np.sin(X * 47 + nz(X * 5, 1.) * 3)) - .02 * f; Z = Z + .02 * f * nz(X * 4, 3.)
    if body:                                                                  # chest, belly, legs, feet; the arm on the near side
        t = (X + 1.02) / 1.30; c = Y - 1.84; bump = .20 * np.exp(-(c / .24) ** 4) * ss(-.12, .06, t) * ss(.62, .30, t) + .13 * (np.exp(-((c - .09) / .10) ** 2) + np.exp(-((c + .09) / .10) ** 2)) * ss(.22, .5, t) * ss(1.08, .98, t) + .13 * (np.exp(-((c - .10) / .09) ** 2) + np.exp(-((c + .10) / .09) ** 2)) * np.exp(-((t - .97) / .065) ** 2) + .07 * np.exp(-((c + .33) / .07) ** 2) * ss(-.1, .05, t) * ss(.62, .5, t); Z = Z + np.where(top, bump, 0) * ss(0, .05, u)
    ed = ss(.045, 0., u) * .025; return put(grid("blanket", np.stack([X, Y, Z + ed], -1), mat, col=None))
if MODE: before = set(bpy.context.scene.objects); blanket(-1.02, .36, True, blk, 3); blanket(-1.10, -.86, True, sheet, 3).location.z = .012; own = set(bpy.context.scene.objects) - before | {rail}
else: blanket(-.42, .38, False, blk, 3); g = blanket(-.50, -.22, False, sheet, 5); g.location.z = .016; [tube([(-.44 + .03 * k, BY1 - .03, BZ + .075 + .014 * k), (-.45 + .03 * k, 1.9, BZ + .085 + .014 * k), (-.44 + .03 * k, BY0 + .06, BZ + .06 + .01 * k)], .035, sheet if k else blk, 12) for k in (0, 1)]
# ---- screen of strength on an arm above the bed
SX, SZ, SW, SH = -.62, 2.27, 1.18, .62; g = S.geo("screen"); g.box((SX, YB - .16, SZ - .04), (SW + .10, .07, SH + .08), paint("#26346c", .35, .1)); g.box((SX, YB - .10, SZ + .2), (.2, .12, .2), mt); g.box((SX, YB - .20, SZ), (SW, .02, SH), paint("#060b20", .10, 0., .05)); g.done(.008)
for a, b in (((-1, 0), (1, 0)), ((-1, 1), (1, 1)), ((-1, 0), (-1, 1)), ((1, 0), (1, 1))): S.neon((SX + a[0] * SW / 2, YB - .212, SZ + a[1] * SH), (SX + b[0] * SW / 2, YB - .212, SZ + b[1] * SH), "#5fc8ff", 2.4, .006, holder=False)
S.box((SX + .44, YB - .06, 1.05), (.035, .03, SZ - 1.05), paint("#4c66b8", .3, .05)); S.box((-1.62, YB - .1, 1.32), (.5, .06, .14), paint("#8fa6e2", .3, .05)); S.box((-1.42, YB - .135, 1.375), (.025, .01, .025), emit("#ff2038", 3.), bevel=0); [S.cyl((-1.78 + i * .11, YB - .14, 1.40), (-1.78 + i * .11, YB - .18, 1.40), .022, mt) for i in range(4)]
# ---- drip, bedside table, chair in the corner
IX, IY = -1.50, 2.54; g = S.geo("drip"); g.cyl((IX, IY, .05), (IX, IY, 1.74), .013, mt); [g.tube([(IX, IY, .10), (IX + .22 * math.cos(a), IY + .22 * math.sin(a), .04)], .012, mt) for a in np.arange(5) * TAU / 5]; g.tube([(IX - .13, IY, 1.70), (IX, IY, 1.75), (IX + .13, IY, 1.70)], .008, mt); g.done(.002); g = S.geo("bag"); g.box((IX + .13, IY - .03, 1.38), (.13, .035, .27), glass("#9fd4ff", .35)); g.box((IX + .13, IY - .031, 1.39), (.11, .028, .16), emit("#5fc0ff", .8)); g.done(.02); S.hose([(IX + .13, IY - .03, 1.38), (IX + .14, IY - .05, 1.1), (IX + .24, IY - .14, .90), (-1.12, 2.2, .78)], .005, glass("#bfe4ff", .3))
NX, NY = .74, 2.32; g = S.geo("night"); g.box((NX, NY, .06), (.44, .42, .58), wh_); g.box((NX, NY - .01, .64), (.48, .46, .035), paint("#8fa6e2", .3, .05)); [g.box((NX, NY - .215, z), (.38, .015, .23), paint("#b3c5f2", .3, .05)) for z in (.11, .37)]; [g.box((NX, NY - .23, z), (.12, .02, .018), mt) for z in (.26, .52)]; g.done(.008); g = S.geo("cup"); g.lathe((NX + .13, NY - .06, .677), [(.03, 0), (.036, .11), (.031, .11), (.026, .01), (0, .01)], glass("#bfe4ff", .45), 16); g.done(0)
CX, CY_ = 1.60, 1.66; S.chair((CX, CY_, 0), -34, wood("#5f76bc", 0, rough=.4), .46, .44, .50)
# ---- near the camera: leaves of a pot on the right; a dead lamp on the ceiling
q = plant(8, .62, .13, 5, leaf_("#1f5277", .5, .25), .8, tilt=(-75, -30)); put(q, (.92, -2.6, .02), 20, .8); S.box((-.1, .9, H - .08), (1.5, .30, .08), paint("#8fa6e2", .3, .05), bevel=.01); S.box((-.1, .9, H - .095), (1.36, .20, .02), paint("#2c3f86", .2, 0.), bevel=0)
print("screen", [round(float(v), 1) for v in (*S.px(SX - SW / 2, YB - .21, SZ + SH), *S.px(SX + SW / 2, YB - .21, SZ))], "pillow", [round(float(v), 1) for v in S.px(*PIL)], "table", [round(float(v), 1) for v in S.px(NX, NY - .1, .677)], "seat", [round(float(v), 1) for v in S.px(CX, CY_ - .1, .46)], "window", [round(float(v), 1) for v in (*S.px(wx - ww / 2 + .055, YB, wz + wh - .055), *S.px(wx + ww / 2 - .055, YB, wz + .055))])
# ---- light: the moon through the window on the bed and the floor, a night lamp, the glow of the screen
S.patch((3.5, 9.2, 8.5), (.50, .84, .0), 1.10, .62, (2, 1), "#a9ccff", 135, 1.6, .05); S.area((wx - .1, YB - .3, 1.8), (-.6, .8, .3), (1.0, 1.3), "#a5ccff", 62, 150, gloss=False); S.area((SX, YB - .32, SZ + .3), (SX - .1, 1.4, .5), (.9, .5), "#8fdcff", 15, 140, gloss=False); S.area((-.3, -.6, 2.95), (-.2, .9, 0), (1.6, 1.0), "#b4d2ff", 36, 110, gloss=False); S.area((.2, -5.0, 2.4), (0, 1.5, 1.0), (2.5, 1.4), "#7ba2f0", 21, 140, gloss=False); S.area((1.3, -.4, 2.6), (CX, CY_, .5), (.6, .6), "#b4caff", 9, 70, gloss=False); S.ambient("#2a54b8", .15)
if MODE:
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o not in own: o.visible_camera = False
S.finish(expo=1.72, contrast=1.44, haze_k=0, fg=None if MODE else 4.0, floor_dark=0 if MODE else .62, glow=.5, edge=.3, crease=.1)
