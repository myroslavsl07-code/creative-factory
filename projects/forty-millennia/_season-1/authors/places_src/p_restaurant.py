"""restaurant: the most expensive one. White marble, a window over the night city, a chandelier of ice, a mountain of seafood on ice at the right"""
from lib import *
from PIL import Image, ImageDraw, ImageFilter
ART = HERE + "/art/"; os.makedirs(ART, exist_ok=True)

def art_city():
    """night city from the top floor: calm, dark, small lights"""
    W, H = 1100, 900; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); r = random.Random(12)
    for y in range(H): k = (y / H) ** 1.25; d.line([(0, y), (W, y)], fill=(int(10 + 44 * k), int(15 + 74 * k), int(54 + 120 * k)))
    for _ in range(150): x, y = r.randrange(W), int(r.random() ** 1.6 * 480); q = r.choice((90, 130, 200)); d.rectangle((x, y, x + 2, y + 2), fill=(q, q + 20, min(255, q + 60)))
    gl = Image.new("RGB", (W, H)); e = ImageDraw.Draw(gl); e.ellipse((240, 90, 420, 270), fill=(90, 120, 190)); gl = gl.filter(ImageFilter.GaussianBlur(60)); im = Image.blend(im, Image.composite(im, im, None) if False else im, 0); im = Image.fromarray(__import__("numpy").clip(__import__("numpy").asarray(im).astype(int) + __import__("numpy").asarray(gl).astype(int), 0, 255).astype("uint8")); d = ImageDraw.Draw(im); d.ellipse((276, 126, 384, 234), fill=(206, 224, 250)); d.ellipse((300, 150, 340, 185), fill=(178, 200, 238)); d.ellipse((335, 185, 365, 212), fill=(184, 205, 240))
    for lay, (c, lo, hi, n) in enumerate((((40, 66, 150), 330, 600, 26), ((28, 46, 116), 230, 460, 22), ((16, 26, 74), 120, 300, 20))):
        for i in range(n):
            w = r.randrange(38, 92); x = int(i / n * W * 1.05) - 30 + r.randrange(-16, 16); h = r.randrange(lo, hi); d.rectangle((x, H - h, x + w, H), fill=tuple(int(v * r.uniform(.85, 1.12)) for v in c))
            if r.random() < .3: d.polygon([(x + w // 2 - 8, H - h), (x + w // 2 + 8, H - h), (x + w // 2, H - h - r.randrange(60, 140))], fill=c)
            for _ in range(r.randrange(4, 13)): a, b = x + r.randrange(5, w - 8), H - h + r.randrange(12, h - 6); d.rectangle((a, b, a + 4, b + 7), fill=r.choice(((120, 200, 240), (150, 180, 240), (110, 104, 214))))
    im.save(ART + "restaurant_city.png")
art_city()

@material
def marble(color="#c3d2f2", vein="#4a5f9e", rough=.12, scale=1., k=.75):
    t = T("marble", color); p = t.obj(); w = t.vm("ADD", p, t.n("VectorMath", at=dict(operation="SCALE"), i0=t.n("TexNoise", 1, Vector=p, Scale=1.3 * scale, Detail=5.), Scale=.9 / scale))
    a = t.mr(t.n("TexVoronoi", at=dict(feature="DISTANCE_TO_EDGE"), Vector=w, Scale=.95 * scale), 0, .055, 1, 0); b = t.mr(t.n("TexVoronoi", at=dict(feature="DISTANCE_TO_EDGE"), Vector=w, Scale=2.6 * scale), 0, .03, .45, 0)
    v = t.mul(t.mt("MAXIMUM", a, b), t.mr(t.noise(p, 1.1 * scale, 4), .4, .62)); c = t.shade(color, t.mr(t.noise(p, .8 * scale, 5), .3, .7, .72, 1.08))
    return t.out(t.mix(t.mul(v, k), c, vein), rough, Coat_Weight=.3, Coat_Roughness=.05)

S = Place("restaurant", horizon=200, floor=322, seed=5); R = S.r
XL, XR, YB, H = -2.75, 2.75, 5.8, 4.7; MB = marble(); MD = marble("#5f74ac", "#1f2c60", .14); SV = steel("#b9cdf2", .2, .15); CL = cloth("#c6d5f6", .55, dirt=.12); NV = paint("#1d2a58", wear=.05, dirt=.2, rough=.3)
# hall: marble floor with a dark border, two steps down to the camera with a strip of light under the edge
S.floor(tiles("#8ea3d6", .86, rough=.07, vary=.16, dirt=.18, gap=.006, grout="#2a3a74", shift=0.), (XL - .2, XR + .2), (-1.66, YB + .3)); S.floor(tiles("#6c82ba", .86, rough=.1, vary=.16, dirt=.2, gap=.006, grout="#1d2958"), (XL - .2, XR + .2), (-7, -1.6), -.2)
S.box((0, -1.68, -.075), (5.8, .12, .075), MB, bevel=.012); S.box((0, -1.655, -.21), (5.8, .08, .14), MD, bevel=0); S.box((0, -1.72, -.1), (5.6, .012, .012), emit("#7fd4ff", 2.2), bevel=0); g = S.geo("inlay"); [g.box((0, y, 0), (5.6, w, .004), MD) for y, w in ((-1.36, .09), (4.9, .16))]; g.done(0)
S.box((0, (YB - 7) / 2, H), (6, YB + 7.4, .1), concrete("#46589a", stains=.3), bevel=0)
for y in (3.4, 5.4, 1.2): S.box((0, y, H - .24), (5.6, .3, .26), MB, bevel=.02)
for sx in (-1, 1): S.wall((sx * (XR + .06), -7), (sx * (XR + .06), YB + .12), H, marble("#8fa3d4", "#33467f", .2, .8)); S.box((sx * (XR - .02), 0, 0), (.06, 14, .22), MD); S.box((sx * (XR - .03), 0, 2.75), (.08, 14, .09), MB)
# window over the whole back wall
S.box((0, YB, 0), (5.6, .3, .42), MB, bevel=.02); S.box((0, YB, 3.75), (5.6, .3, 1.1), MB, bevel=.02); S.picture((0, YB + 2.2, -.6), 7.9, 6.4, ART + "restaurant_city.png", power=.95)
g = S.geo("mull"); [g.box((x, YB, .42), (.05, .1, 3.35), NV) for x in (-1.0, -.02, 1.0)]; g.box((0, YB - .003, 2.7), (4.4, .1, .05), NV); g.done(.004)
def pillar(x, y, r, h):
    g = S.geo("pillar"); g.lathe((0, 0, 0), [(r * 1.5, 0), (r * 1.5, .14), (r * 1.28, .16), (r * 1.3, .26), (r * 1.06, .32), (r, .4), (r * .93, h - .5), (r * 1.1, h - .44), (r * 1.1, h - .36), (r * 1.0, h - .33), (r * 1.5, h - .12), (r * 1.6, h - .1), (r * 1.6, h)], MB, 26); return g.done(.006, (x, y, 0))
for sx in (-1, 1): pillar(sx * 1.98, 5.25, .27, H - .24); pillar(sx * 2.4, 2.6, .29, H - .24)
for sx, y, rr in ((-1, 5.25, .27), (1, 5.25, .27)): S.curtain((sx * 1.72, YB - .22, 3.72), (sx * 1.34, YB - .22, 3.72), 3.3, cloth("#3a4fa8", .4), folds=4, amp=.05)

# ---- chandelier of ice
CX, CY2, CZ = -.42, 2.7, 3.0; g = S.geo("chand"); ic = ice("#d8efff", "#5fa0ee", .08, .55, .25); rr = random.Random(2); cr = emit("#dff6ff", 9)
for r0, z, n, L in ((.8, .1, 26, .42), (.56, .34, 19, .62), (.3, .56, 12, .85)):
    g.tube([(math.cos(a) * r0, math.sin(a) * r0, z) for a in [i / 30 * math.tau for i in range(31)]], .035, ic, 8)
    for i in range(n): a = i / n * math.tau; l = L * rr.uniform(.62, 1.1); g.cyl((math.cos(a) * r0, math.sin(a) * r0, z - l), (math.cos(a) * r0, math.sin(a) * r0, z + .02), .006, ic, rr.uniform(.036, .052), 7)
    for i in range(n // 3): a = (i + .5) / (n // 3) * math.tau; g.cyl((math.cos(a) * r0, math.sin(a) * r0, z + .02), (math.cos(a) * r0, math.sin(a) * r0, z + .12), .018, ic, seg=8); g.ball((math.cos(a) * r0, math.sin(a) * r0, z + .17), .038, cr, 8, 1.6)
g.cyl((0, 0, -.62), (0, 0, .5), .012, ic, .13, 9); g.cyl((0, 0, .5), (0, 0, 1.1), .07, ic, .04, 9); [g.cyl((0, 0, 1.05), (math.cos(a) * .78, math.sin(a) * .78, .1), .012, SV, seg=6) for a in [i / 6 * math.tau for i in range(6)]]; g.cyl((0, 0, 1.0), (0, 0, 1.7), .02, SV, seg=8); g.done(0, (CX, CY2, CZ))

# ---- the mountain: round table, silver tray, ice, giant sea creatures
TX, TY, TZ = 1.0, 1.75, .74; g = S.geo("cloth"); n = 64; m2 = 9
ring = lambda k, z, f: [g.bm.verts.new((math.cos(a) * (k + f * math.sin(a * 13)), math.sin(a) * (k + f * math.sin(a * 13)), z)) for a in [i / n * math.tau for i in range(n)]]
RR = [ring(.001, .74, 0), ring(.8, .74, 0), ring(.83, .72, .004), ring(.85, .5, .02), ring(.87, .25, .035), ring(.9, .02, .05)]
for A, B in zip(RR, RR[1:]): [g.bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k])) for k in range(n)]
g._set([v for q in RR for v in q], CL, True); g.done(0, (TX, TY, 0)); S.cyl((TX, TY, TZ), (TX, TY, TZ + .035), .74, SV, .78, seg=40)
HH, HR = 1.12, .66
def on(a, t, out=0.): q = HR * (1 - t) ** .8 + out; return (TX + math.cos(rad(a)) * q, TY + math.sin(rad(a)) * q, TZ + .04 + HH * t)
g = S.geo("ice"); I1, I2 = ice("#bfe2ff", "#4f86dc", .1, .16, .4), ice("#e6f5ff", "#7fb4f2", .1, .22, .3); g.lathe((0, 0, 0), [(HR * .98, 0), (HR * .8, HH * .2), (HR * .52, HH * .5), (HR * .24, HH * .78), (.02, HH * .92)], I1, 20)
for i in range(150): t = R.random() ** 1.5 * .93; a = R.uniform(150, 390); q = HR * (1 - t) ** .8 * R.uniform(.9, 1.05); s = R.uniform(.05, .1); g.box((math.cos(rad(a)) * q, math.sin(rad(a)) * q, HH * t + .02), (s, s, s), R.choice((I1, I2, I2)), R.uniform(0, 90), (R.uniform(-40, 40), R.uniform(-40, 40)), True)
g.done(.008, (TX, TY, TZ + .035))
LB, LB2, OC, SH, PR, FI, EYE = paint("#3a6cf0", wear=0, dirt=.25, rough=.22, metal=0), paint("#7fa4f6", wear=0, dirt=.2, rough=.25, metal=0), paint("#8f6cf2", wear=0, dirt=.3, rough=.18, metal=0), paint("#dfe9ff", wear=0, dirt=.35, rough=.3, metal=0), paint("#8d8bff", wear=0, dirt=.2, rough=.2, metal=0), steel("#c3d6fa", .2, .25), paint("#050816", wear=0, dirt=0, rough=.05)
def lobster(at, s, rot, tilt):
    """faces up (+z), back to the camera (-y)"""
    g = S.geo("lobster"); g.tube([(0, 0, z) for z in (-.62, -.5, -.36, -.1, .1, .2, .3)], [.07, .09, .105, .13, .13, .1, .02], LB, 12)
    for i in range(6): g.tube([(0, -.004, -.6 + i * .085), (0, -.012, -.555 + i * .085)], [.1 + .006 * i, .083 + .006 * i], LB2 if i % 2 else LB, 12)
    for a in (-52, -26, 0, 26, 52): g.box((math.sin(rad(a)) * .1, 0, -.68 - math.cos(rad(a)) * .06), (.075, .02, .17), LB, 0, (0, a), True)
    for sx in (-1, 1):
        g.tube(smooth([(sx * .1, 0, .12), (sx * .27, -.03, .2), (sx * .3, -.05, .42)], 5), .032, LB, 8); g.tube([(sx * .3, -.05, .4), (sx * .33, -.06, .5), (sx * .35, -.06, .64), (sx * .31, -.06, .8), (sx * .27, -.06, .9)], [.04, .085, .1, .062, .008], LB, 10); g.tube([(sx * .27, -.06, .5), (sx * .21, -.06, .62), (sx * .2, -.06, .74), (sx * .235, -.06, .83)], [.03, .045, .036, .006], LB2, 8)
        g.tube(smooth([(sx * .04, -.05, .26), (sx * .12, -.12, .55), (sx * .34, -.14, .98)], 6), .009, LB2, 5); g.ball((sx * .055, -.09, .24), .026, EYE, 8)
        for i in range(4): g.tube(smooth([(sx * .1, 0, .06 - i * .07), (sx * .27, -.05, .08 - i * .1), (sx * .33, -.02, -.08 - i * .11)], 4), .014, LB, 5)
    return g.done(0, at, rot, tilt=tilt).__setattr__("scale", (s, s, s))
def fish(at, L, rot, tilt, m=FI):
    """nose to +x"""
    g = S.geo("fish"); g.tube([(x * L, 0, 0) for x in (.5, .46, .36, .2, 0, -.2, -.34, -.42)], [v * L for v in (.012, .055, .1, .135, .13, .085, .04, .028)], m, 12)
    g.quad([(-.4 * L, 0, -.02 * L), (-.56 * L, 0, -.17 * L), (-.5 * L, 0, 0), (-.4 * L, 0, .02 * L)], m); g.quad([(-.4 * L, 0, -.02 * L), (-.5 * L, 0, 0), (-.56 * L, 0, .17 * L), (-.4 * L, 0, .02 * L)], m); g.quad([(.12 * L, 0, .11 * L), (-.16 * L, 0, .07 * L), (-.14 * L, 0, .19 * L), (.04 * L, 0, .2 * L)], LB2)
    for sy in (-1, 1): g.ball((.37 * L, sy * .078 * L, .03 * L), .024 * L, EYE, 8)
    return g.done(0, at, rot, tilt=tilt)
def crab(at, s, rot, tilt):
    g = S.geo("crab"); g.ball((0, 0, 0), .2, PR, 18, .52); [g.ball((x, -.17, .06), .025, EYE, 8) for x in (-.05, .05)]
    for sx in (-1, 1):
        g.tube(smooth([(sx * .15, -.08, 0), (sx * .3, -.17, .05), (sx * .27, -.28, .1)], 4), .035, PR, 7); g.tube([(sx * .27, -.26, .1), (sx * .22, -.36, .12), (sx * .12, -.42, .12)], [.04, .07, .008], PR, 8); g.tube([(sx * .24, -.3, .15), (sx * .17, -.37, .19), (sx * .1, -.41, .17)], [.02, .032, .005], SH, 7)
        for i in range(3): g.tube(smooth([(sx * .17, -.02 + i * .07, 0), (sx * .33, 0 + i * .09, .08), (sx * .43, .01 + i * .11, -.12)], 4), .018, PR, 6)
    return g.done(0, at, rot, tilt=tilt).__setattr__("scale", (s, s, s))
def octopus(at, s, legs, rot=0):
    """legs = lists of points in local metres"""
    g = S.geo("octopus"); g.ball((0, 0, .2), .21, OC, 20, 1.15); g.ball((0, -.02, .02), .16, OC, 16, .8)
    for sx in (-1, 1): g.ball((sx * .1, -.15, .1), .045, SH, 10); g.ball((sx * .1, -.19, .1), .022, EYE, 8)
    for P in legs:
        Q = smooth(P, 6); m = len(Q); g.tube(Q, [.065 * (1 - .82 * i / m) for i in range(m)], OC, 9); [g.ball(Vector(Q[i]) + Vector((0, -.055 * (1 - .8 * i / m), -.012)), .02 * (1 - .6 * i / m), SH, 6) for i in range(3, m - 2, 2)]
    return g.done(0, at, rot).__setattr__("scale", (s, s, s))
def shell(at, s, rot, tilt):
    g = S.geo("shell"); [g.tube([(0, 0, 0), (math.sin(rad(a)) * .6, -.12, math.cos(rad(a)) * .6), (math.sin(rad(a)), 0, math.cos(rad(a)))], [.03, .13, .06], SH, 7) for a in range(-63, 64, 18)]; g.box((0, 0, -.06), (.36, .1, .14), SH, 0, (0, 0), True); return g.done(0, at, rot, tilt=tilt).__setattr__("scale", (s, s, s))
lobster((TX + .03, TY - .2, TZ + HH + .1), .86, 8, (-4, 6)); octopus(on(222, .34, .03), .92, [[(-.08, -.05, 0), (-.24, -.12, -.1), (-.4, -.1, -.3), (-.38, -.12, -.52), (-.27, -.13, -.56)], [(0, -.1, 0), (-.08, -.2, -.16), (-.16, -.2, -.42), (-.04, -.22, -.56), (.03, -.22, -.47)], [(.08, -.08, 0), (.22, -.16, -.1), (.36, -.14, -.02), (.42, -.12, .12), (.34, -.12, .18)], [(-.1, 0, .02), (-.3, -.02, .04), (-.44, -.02, .16), (-.4, -.04, .28), (-.31, -.04, .25)], [(.04, -.1, -.02), (.14, -.2, -.22), (.27, -.2, -.36), (.4, -.18, -.33)]])
fish(on(300, .33, .06), .78, 14, (0, -24)); fish(on(318, .12, .07), .7, 190, (0, 10), steel("#8fb0f0", .22, .2)); fish(on(262, .6, .05), .56, 200, (0, 34)); crab(on(276, .1, .12), .86, 4, (38, 0)); crab(on(334, .5, .02), .56, 40, (30, 0))
shell(on(246, .06, .1), .17, 0, (-24, -8)); shell(on(296, .03, .13), .14, 0, (-30, 16)); shell(on(200, .1, .06), .15, -30, (-20, 0)); shell(on(284, .53, .06), .13, 0, (-20, 10)); shell(on(340, .22, .06), .15, 30, (-20, 0)); shell(on(236, .72, .04), .12, 0, (-20, -20))
g = S.geo("prawns")
for a, t in ((250, .47), (262, .3), (312, .62), (290, .74), (330, .33), (214, .62), (270, .84)):
    c = Vector(on(a, t, .07)); a0 = R.uniform(0, 360); s = R.uniform(.075, .1); g.tube([c + Vector((math.cos(rad(a0 + k * 26)) * s, -.01, math.sin(rad(a0 + k * 26)) * s)) for k in range(9)], [.012, .026, .031, .032, .03, .026, .021, .015, .02], PR, 7)
g.done(0)

# ---- a laid table at the left, chair, another one far away
def dinner(x, y, r, far=False):
    g = S.geo("dinner"); g.lathe((0, 0, 0), [(r * 1.08, .03), (r * 1.03, .35), (r, .7), (r, .73), (.0, .73)], CL, 30); m = glass("#a9d4ff", .55)
    for a in (200, 300, 60): X, Y = math.cos(rad(a)) * r * .55, math.sin(rad(a)) * r * .55; g.lathe((X, Y, .73), [(.035, 0), (.036, .008), (.006, .012), (.006, .1), (.034, .13), (.04, .19), (.03, .23)], m, 10); g.cyl((X * 1.2 + .1, Y * 1.2, .732), (X * 1.2 + .1, Y * 1.2, .745), .1, SH, seg=20)
    g.cyl((0, 0, .73), (0, 0, .95), .014, SV, seg=8); g.cyl((0, 0, .95), (0, 0, 1.13), .016, SH, seg=8); g.ball((0, 0, 1.175), .022, emit("#8fe4ff", 14), 8, 1.9); g.done(0, (x, y, 0)); S.point((x, y - .02, 1.25), "#8fdcff", 7 if not far else 9, .04)
dinner(-1.3, 1.65, .44); S.chair((-.78, 2.0, 0), 118, paint("#2c3f86", wear=0, rough=.3), back=.62); dinner(-.95, 4.35, .4, True); S.chair((-1.45, 4.5, 0), -100, paint("#2c3f86", wear=0, rough=.3), back=.6)
# near the camera: silver bucket with a bottle on the lower step
g = S.geo("bucket"); g.lathe((0, 0, 0), [(.1, 0), (.12, .02), (.16, .3), (.175, .31), (.165, .3), (.12, .1)], SV, 24); g.tube([(math.cos(a) * .17, math.sin(a) * .17, .24) for a in [i / 20 * math.tau for i in range(21)]], .009, SV, 6); [g.box((R.uniform(-.09, .09), R.uniform(-.09, .09), .27), (.06, .06, .06), I2, R.uniform(0, 90), (R.uniform(-30, 30), 0), True) for _ in range(12)]; g.cyl((.02, 0, .12), (.1, -.02, .42), .042, paint("#22408f", wear=0, rough=.12), seg=14); g.cyl((.1, -.02, .42), (.135, -.03, .55), .04, paint("#22408f", wear=0, rough=.12), .015, 14); g.done(0, (.56, -2.5, -.2))
# ---- light
S.point((CX, CY2, CZ - .3), "#d6f0ff", 120, .35); S.point((CX, CY2, CZ + .5), "#b4defc", 90, .3); S.beam((CX, CY2, CZ - .2), (CX + .1, CY2 - .6, 0), .55, 1.5, "#a9dcff", .07)
S.spot((-.1, -.9, 4.3), (TX, TY, 1.3), "#e6f4ff", 760, 32, .6, .1); S.spot((2.5, 3.6, 3.6), (TX, TY, 1.4), "#7fb0ff", 260, 50, .6, .1); S.area((-2.2, -3.6, 3.2), (0, 2, 1), (1.6, 1.2), "#a9bcff", 34, 120, gloss=False); S.area((0, YB - .3, 2.2), (0, 0, .4), (3.8, 2.6), "#6f9cff", 50, 150, gloss=False); S.point((TX, TY - .1, TZ + .5), "#8fdcff", 5, .2); S.ambient("#4c66cc", .1)
S.finish(expo=1.3, contrast=1.7, haze="#2f50b8", haze_from=7.5, haze_len=8, haze_k=.18, fg=4.0, floor_dark=.4, glow=.42, em_k=.4)
