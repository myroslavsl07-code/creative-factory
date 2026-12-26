"""tent: the headquarters tent from inside (it stands on the back of the hill beast). The way out in the middle shows the storm sky of the engine
tent        everything in its place          tent_empty   the same without the table and the lamp (their light stays)
tent_table  table with the map, alone        tent_lamp    lamp on its pole, alone
tent_em     the cloth lit by a bolt from outside (black = nothing): draw it with "lighter" for 2-3 frames"""
from lib_b import *
from PIL import Image, ImageDraw
def art():
    q = Image.new("RGB", (640, 384), "#1b3a86"); d = ImageDraw.Draw(q); r = np.random.default_rng(4); no = Noise(2); W, H = q.size; X, Y = np.meshgrid(np.arange(W), np.arange(H))
    cx, cy = 300, 196; dx, dy = (X - cx) / 1.18, Y - cy; w = 14 * no.fbm(X / 60., Y / 60., 0., 5); a = np.hypot(dx, dy) - 142 + w; b = np.hypot(dx - 62, dy + 34) - 104 + w * .7; isl = np.maximum(a, -b); im = np.array(q).astype(float); k = no.fbm(X / 90., Y / 90., 4., 4)[..., None]; im = im * (1 + .16 * k)
    for lvl, c in ((34, "#22479c"), (20, "#2a55b0"), (8, "#3466c4"), (0, "#a9c8f4"), (-14, "#c4dcfa"), (-32, "#93b4ea"), (-50, "#7c9fdc")): im = np.where((isl < lvl)[..., None], np.array(hx255(c)) * (1 + .08 * k), im)
    im = np.where((np.abs(isl) < 2.2)[..., None], np.array(hx255("#0e1c4c")), im); q = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(q)
    for x in range(40, W, 80): d.line([(x, 0), (x, H)], "#3f66b8", 2)
    for y in range(32, H, 80): d.line([(0, y), (W, y)], "#3f66b8", 2)
    P = [(196, 268), (212, 232), (206, 196), (222, 160), (250, 132)]
    for a_, b_ in zip(P, P[1:]):
        for t in np.arange(0, 1, .28): d.line([(a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t), (a_[0] + (b_[0] - a_[0]) * (t + .15), a_[1] + (b_[1] - a_[1]) * (t + .15))], "#0e1c4c", 7)
    x, y = P[-1]; d.line([(x - 17, y - 17), (x + 17, y + 17)], "#e0304c", 11); d.line([(x - 17, y + 17), (x + 17, y - 17)], "#e0304c", 11); d.ellipse([524, 40, 600, 116], outline="#a9c8f4", width=5); d.polygon([(562, 44), (572, 78), (562, 112), (552, 78)], "#dcebff"); d.rectangle([0, 0, W - 1, H - 1], outline="#d3e2fb", width=12); q.save(HERE + "/art/tent_map.png")
hx255 = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
os.makedirs(HERE + "/art", exist_ok=True); art()
S = Place("tent", horizon=200, floor=322, seed=81); R = S.r; no = Noise(9); r_ = np.random.default_rng(9)
XW, ZW, XR, ZR, YB = 2.02, 1.42, .10, 3.18, 3.35                                 # half width at the walls, height of the walls, ridge x z, back


@material
def canvas(color="#8ea4dc", back="#8fb0ff", tr=.5, axis=1, step=.92, wet=.35):
    """tent cloth: seams, damp streaks, light of the storm shines through it"""
    t = T("canvas", None); p = t.n("NewGeometry", 0); a = t.sep(p, axis); s = t.mr(t.mt("ABSOLUTE", t.add(t.mt("FRACT", t.mt("DIVIDE", t.add(a, 20.31), step)), -.5)), .455, .468, 0, 1, True); v = t.xyz(t.mul(t.sep(p, 0), 2.6), t.mul(t.sep(p, 1), 2.6), t.mul(t.sep(p, 2), .55)); n = t.noise(v, 1.3, 5, .62); m = t.noise(p, 2.1, 5, .6); w = t.mr(n, .46, .66, 0, wet, True)
    k = t.mul(t.mul(t.mr(m, .28, .72, .72, 1.12), t.mr(s, 0, 1, 1, .55)), t.mr(w, 0, 1, 1, .45)); c = t.shade(color, k); h = t.add(t.mul(t.noise(p, 90, 2, .5), .25), t.add(t.mul(t.noise(t.vm("MULTIPLY", p, (1., .5, 1.)), 4.2, 4, .6), 1.6), t.mul(s, .5))); b = t.bump(h, .7, .02)
    t.n("OutputMaterial", None, Surface=t.n("MixShader", i0=tr, i1=t.n("BsdfDiffuse", Color=c, Normal=b), i2=t.n("BsdfTranslucent", Color=t.shade(back, t.mul(t.mr(m, .28, .72, .75, 1.1), t.mr(s, 0, 1, 1, .3))), Normal=b))); return t.m


# ---- cloth: two slopes, two walls, the back
y = np.linspace(-6.2, YB, 150)[:, None]; u = np.linspace(0, 1, 46)[None]; bay = np.abs(np.sin(np.pi * (y + .35) / 1.85)); pull = lambda A, B: .5 + .5 * np.sin(A * 9 + B * 3)
for sx in (-1, 1):
    x0, x1 = sx * XW, XR; sag = np.sin(np.pi * u) * (.07 + .15 * bay); X = x0 + (x1 - x0) * u - sx * 0; Z = ZW + (ZR - ZW) * u - sag; X = np.broadcast_to(X, Z.shape); Y = np.broadcast_to(y, Z.shape); wr = .020 * no.fbm(X * 1.6, Y * 1.1, Z * 1.6, 4) + .012 * np.sin(Y * 21 + 4 * no(X * 2, Y * 2)) * np.exp(-u * 7) ; put(grid("roof", np.stack([X, Y, Z + wr], -1), canvas(axis=1), col=None))
    v = np.linspace(0, 1, 26)[None]; X = sx * (XW + .20 * (1 - v)) + sx * .05 * np.sin(np.pi * v) * bay + .028 * np.sin(y * 13 + 3 * no(y * 1.3, 0.)) * (1.1 - v); Z = ZW * v; put(grid("wall", np.stack([np.broadcast_to(X, (150, 26)), np.broadcast_to(y, (150, 26)), np.broadcast_to(Z, (150, 26))], -1), canvas(axis=1)))
OX, OW, OH = -.32, .56, 2.16                                                 # the way out: middle, half width at the ground, height
def half(z): return OW * np.clip(1 - np.clip(z / OH, 0, 1), 0, 1) ** .62 * (1 - .10 * np.sin(z * 5))
gx = np.linspace(-2.5, 2.5, 150); top = np.where(gx < XR, ZW + (ZR - ZW) * (gx + XW) / (XR + XW), ZW + (ZR - ZW) * (XW - gx) / (XW - XR)); top = np.where(np.abs(gx) > XW, ZW, top); t = np.linspace(0, 1, 90)[:, None]; Z = t * np.clip(top, 0.05, 9)[None]; X = np.repeat(gx[None], 90, 0); Y = YB + .03 * no.fbm(X * 1.5, Z * 1.5, 0., 4) + .025 * np.sin(X * 15 + 2 * no(X, Z * .7)) * (1 - t) ** .5 + .05 * np.exp(-((np.abs(X - OX) - half(Z)) / .12) ** 2)
P = np.stack([X, Y, Z], -1); F_ = quads(90, 150); c = P.reshape(-1, 3)[F_].mean(1); keep = (np.abs(c[:, 0] - OX) > half(c[:, 2])) | (c[:, 2] > OH); put(data("back", P, F_[keep], canvas(axis=0, step=.98), True))
cl = canvas(axis=2, step=9., tr=.35)
for sx in (-1, 1):                                                            # flaps, rolled aside and tied
    z = np.linspace(.0, OH, 40); q = np.stack([OX + sx * (half(z) + .035 + .05 * np.exp(-((z - 1.0) / .5) ** 2)), YB - .07 + 0 * z, z], -1); tube(q, .035 + .055 * np.exp(-((z - .55) / .5) ** 2) - .022 * np.exp(-((z - 1.02) / .05) ** 2), cl, 16, lambda a, u_: 1 + .16 * np.sin(a * 5 + u_ * 9)); tube([(OX + sx * (half(np.array(1.02)) - .03), YB - .16, 1.03), (OX + sx * (half(np.array(1.02)) + .1), YB - .18, 1.02), (OX + sx * (half(np.array(1.02)) + .2), YB - .08, 1.05)], .012, cloth("#c9d8ff", 0), 8)
# ---- poles, ropes
wd, rp = wood("#5a6496", 0, rough=.7), cloth("#aebfe8", 0)
tube([(XR, -6, ZR - .09), (XR, YB, ZR - .09)], .045, wd, 12); tube([(XR, YB - .1, -.1), (XR + .01, YB - .1, ZR)], .05, wd, 14, lambda a, u_: 1 + .05 * np.sin(a * 3 + u_ * 14))
for sx in (-1, 1):
    tube([(sx * XW, -6, ZW), (sx * XW, YB, ZW)], .028, wd, 10)
    for yy in (-2.2, -.35, 1.5, 3.25): tube([(sx * (XW - .01), yy, -.1), (sx * (XW - .02), yy, ZW + .02)], .035, wd, 12); tube(curve([(sx * XW, yy, ZW), (sx * XW * .48, yy, ZW + .5 * (ZR - ZW) - .22), (XR, yy, ZR - .1)], 6), .020, wd, 8)
# ---- floor: trodden grass of the hill, a cloth to stand on
def f(X, Y): return .03 * no.fbm(X * 1.2, Y * 1.2, 0., 4) * ss(1.1, 1.8, np.abs(X)) + .02 * no.ridge(X * 2, Y * 2, 1., 3) * ss(1.2, 1.7, np.abs(X))
ground(f, soil("#2a3e72", "#0c1636", .4, .8, 1.4, .6), x=(-3, 3), y=(-5.2, 6), nx=200, ny=240, col=lambda X, Y, Z: np.clip(.35 + .3 * no.fbm(X, Y, 3., 4), 0, 1))
n = 15000; X, Y = r_.uniform(-2.6, 2.6, n), -2.8 + 7.6 * r_.uniform(0, 1, n); k = (np.abs(X) > 1.22 + .2 * no(X, Y * 1.4)) | (Y > 2.62 + .2 * no(X * 2, Y)); X, Y = X[k], Y[k]; blades(np.stack([X, Y, f(X, Y)], -1), r_.uniform(.05, .2, len(X)) * (1 + (Y > 3.3) * 1.2), vmat("#2a6a92", "#5aa4c8", .5, .3), None, (0, 0, 1), .008, 3, .8, 5, col=r_.uniform(.3, 1.05, len(X)))
yy, xx = np.meshgrid(np.linspace(-4.8, 2.62, 190), np.linspace(-1.28, 1.28, 90), indexing="ij"); zz = .012 + .010 * np.abs(no.ridge(xx * 1.1 + yy * .3, yy * .9, 2., 4)) + .012 * np.exp(-((np.abs(no(xx * .8 + yy * .5, yy * .55, 7.))) / .035) ** 2); put(grid("tarp", np.stack([xx + .04 * no(yy * 2, xx), yy + .05 * no(xx * 2, yy), zz], -1), cloth("#34488a", .35, 1.3, dirt=.55)))
# ---- things that stay: crates, bedrolls, gear
S.crate((-1.55, 2.55, 0), .5, 14); S.crate((-1.62, 2.6, .5), .4, -8); S.crate((-1.72, 1.92, 0), .4, 30); S.crate((1.62, 2.75, 0), .46, -12)
rl = cloth("#4a5ea6", .8, 1.6)
for i, (x_, y_, z_) in enumerate(((1.15, 2.95, .14), (1.42, 2.72, .13), (1.62, 2.72, .60))): a = np.array([x_ - .27, y_, z_]); b = np.array([x_ + .27, y_ + .05, z_]); tube([a, a * .5 + b * .5, b], [.13, .14, .13], rl, 20, lambda q, u_: 1 + .05 * np.sin(q * 2 + 1)); [tube([(a * (1 - k) + b * k) + [-.012, 0, 0], (a * (1 - k) + b * k) + [.012, 0, 0]], .147, rp, 20) for k in (.25, .75)]
S.barrel((-1.72, 1.35, 0), .2, .55); S.bucket((1.72, 1.9, 0)); sk = cloth("#6f82bd", .9, 1.2)
for x_, z_, l in ((1.36, 1.72, .5), (1.62, 1.6, .4)): tube([(x_, YB - .09, z_ + .16), (x_, YB - .13, z_), (x_ + .02, YB - .17, z_ - l * .5), (x_, YB - .15, z_ - l)], [.012, .05, .11, .05], sk, 14)
g = S.geo("rope"); [g.tube([(1.62 + .13 * math.cos(a), 1.35 + .13 * math.sin(a), .02 + a * .0045) for a in np.linspace(0, TAU * 4, 70)], .014, rp)]; g.done(0)
S.crate((-.90, -2.35, -.05), .42, 24)
base = set(bpy.context.scene.objects)
# ---- the table with the map (moves)
TX, TY, TZ = 1.12, 1.22, .76; tw = wood("#5e6aa2", .12, 1.4, rough=.55); g = S.geo("table"); g.box((0, 0, TZ - .045), (1.16, .62, .045), tw)
for sx in (-.47, .47):
    for a, b in ((-.26, .26), (.26, -.26)): g.tube([(sx, a, 0), (sx, b, TZ - .05)], .022, wd)
g.tube([(-.47, 0, .36), (.47, 0, .36)], .018, wd); g.done(.004, (TX, TY, .015), -4)
S.picture((TX + .0, TY + .06, TZ + .02), 1.02, .61, HERE + "/art/tent_map.png", rot=-4, tilt=(-28, 0), rough=.85); S.box((TX, TY + .085, TZ + .012), (1.06, .02, .63), wd, -4, (-28, 0)); S.box((TX + .02, TY + .27, TZ + .012), (.5, .1, .3), rl, 6)
g = S.geo("mug"); g.lathe((TX - .46, TY - .17, TZ + .015), [(.038, 0), (.040, .09), (.035, .09), (.033, .01), (0, .01)], paint("#c9d8ff", .3), 16); g.ring((TX - .505, TY - .17, TZ + .06), .026, .007, paint("#c9d8ff", .3)) if hasattr(g, "ring") else None; g.done(0)
g = S.geo("radio"); g.box((TX + .40, TY - .16, TZ + .015), (.15, .07, .17), paint("#2c3a70", .4)); g.cyl((TX + .45, TY - .15, TZ + .18), (TX + .455, TY - .15, TZ + .44), .006, steel()); g.ball((TX + .37, TY - .2, TZ + .15), .011, emit("#7ff0ff", 7)); g.done(.006)
for x_, c in ((-.24, "#d8304c"), (-.13, "#5f8dff")): g = S.geo("pin"); g.cyl((TX + x_, TY - .2, TZ + .015), (TX + x_, TY - .2, TZ + .15), .004, steel()); g.quad([(TX + x_, TY - .201, TZ + .15), (TX + x_ + .065, TY - .201, TZ + .128), (TX + x_, TY - .201, TZ + .105)], cloth(c, 0)); g.done(0)
table = set(bpy.context.scene.objects) - base
# ---- the lamp on its pole (moves)
LX, LY, LZ = -1.12, 1.05, 1.96; ir = steel("#7486bc", .35, .5); g = S.geo("lamp"); g.tube([(LX, LY, 0), (LX + .01, LY, 2.18)], .026, wd)
for a in range(3): a = a * TAU / 3 + .5; g.tube([(LX, LY, .34), (LX + .27 * math.cos(a), LY + .27 * math.sin(a), .0)], .017, wd)
g.tube(smooth([(LX, LY, 2.16), (LX + .12, LY - .02, 2.22), (LX + .25, LY - .03, 2.18), (LX + .25, LY - .03, 2.12)]), .010, ir); lx, ly = LX + .25, LY - .03
g.lathe((lx, ly, LZ - .17), [(0, 0), (.075, 0), (.08, .025), (.055, .035)], ir, 20); g.lathe((lx, ly, LZ + .06), [(.06, 0), (.085, .005), (.05, .05), (.018, .075), (.018, .1), (0, .1)], ir, 20)
for a in range(5): a = a * TAU / 5; g.tube([(lx + .068 * math.cos(a), ly + .068 * math.sin(a), LZ - .14), (lx + .078 * math.cos(a), ly + .078 * math.sin(a), LZ - .04), (lx + .06 * math.cos(a), ly + .06 * math.sin(a), LZ + .065)], .005, ir)
g.done(.003); g = S.geo("fire"); g.ball((lx, ly, LZ - .04), .042, emit("#c9f2ff", 26)); fire = g.done(0); fire.visible_shadow = False; lamp = set(bpy.context.scene.objects) - base - table; print("lamp px", [round(v, 1) for v in S.px(lx, ly, LZ - .04)], "foot", [round(v, 1) for v in S.px(LX, LY, 0)], "table", [round(v, 1) for v in S.px(TX, TY - .3, TZ)], [round(v, 1) for v in S.px(TX, TY, 0)])
# ---- light: the lamp, a weak glow of the storm through the cloth
inside = [S.point((lx, ly, LZ - .04), "#a5e4ff", 165, .05), S.area((-.2, -4.9, 2.2), (0, 1.5, 1.0), (2.5, 1.2), "#8ea6ff", 40, 140, gloss=False), S.area((.55, -.1, 1.95), (TX, TY + .2, .85), (.3, .3), "#a9ccff", 14, 90, gloss=False)]
night = [S.area((-3.2, 6.2, 4.6), (0, 1.5, 1.4), (4, 4), "#5a7cff", 420, 150, gloss=False)]
S.ambient("#3450b8", .10); MODE = next((q for q in ("empty", "table", "lamp", "flash", "flashempty") if q in sys.argv), ""); sys.argv = [q for q in sys.argv if q != MODE]; post = dict(expo=1.7, contrast=1.35, haze_k=0, fg=4.0, floor_dark=.35, glow=.6, edge=.3, crease=.1)
if MODE == "empty":
    for o in table | lamp: o.visible_camera = o.visible_diffuse = o.visible_glossy = False; o.visible_shadow = o in lamp and o is not fire
if MODE in ("table", "lamp"):
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o not in (table if MODE == "table" else lamp): o.visible_camera = False
    post.update(fg=None, floor_dark=0)
if MODE.startswith("flash"):
    for o in (table | lamp if MODE == "flashempty" else {fire}): bpy.data.objects.remove(o)
    for l in inside + night: bpy.data.objects.remove(l)
    pm = [palm(4.6, (.7, .1), 11, 2.0, s, emit("#000000", 0.), emit("#000000", 0.)) for s in range(2)]; put(pm[0], (-3.3, 4.4, -.6), 30); put(pm[1], (2.9, 5.2, -.9), 200)
    S.ambient("#000000", 0.); S.moon((-3.2, 7.5, 5.2), (0, 0, 1.0), "#cfe0ff", 9., 1.5).visible_glossy = False; S.moon((4.5, 5., 5.0), (0, 0, 1.0), "#b9d2ff", 3.4, 2.).visible_glossy = False; post.update(fg=None, floor_dark=0, glow=.3, vig=0., contrast=1.15)
S.name = "tent" + ("_" + MODE if MODE else ""); FULL = len(sys.argv) < 2; S.finish(**post)
if not MODE and FULL:                                                         # the other pictures, then the layers of the bolt
    import subprocess, post as pp
    fgclean(S, .05, 1.1); B = HERE + "/bg/tent_"
    for m in ("empty", "table", "lamp", "flash", "flashempty"): subprocess.run([sys.executable, os.path.abspath(__file__), m], check=True)
    for m, n in (("flash", "em"), ("flashempty", "empty_em")): q = np.array(Image.open(B + m + ".webp").convert("RGBA")).astype(float) / 255; e = q[..., :3] * (q[..., 3:] > .5); e = np.clip((e - .08) * 1.08, 0, 1) * ss(.17, .5, e @ [.25, .6, .15])[..., None]; Image.fromarray((e * 255).astype(np.uint8)).save(B + n + ".webp", lossless=True, method=6)
    for t in ("table_em", "flash", "flash_2x", "flash_em", "flashempty", "flashempty_2x", "flashempty_em", "empty_fg", "empty_2x_fg"): os.path.exists(B + t + ".webp") and os.remove(B + t + ".webp")
