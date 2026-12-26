"""gate: open gates of the old school by day. Pillars, iron arch with the coat of arms, bars, three wide steps, the school in the haze"""
from lib import *
from PIL import Image, ImageDraw, ImageFilter
ART = HERE + "/art/"

def art_arms():
    """coat of arms: sword over an open book"""
    im = Image.new("RGB", (400, 480), (150, 24, 60)); d = ImageDraw.Draw(im); d.rectangle((200, 0, 400, 480), fill=(120, 16, 54)); ic = (226, 240, 255); sh = (150, 180, 232)
    d.polygon([(60, 262), (192, 296), (192, 408), (60, 372)], fill=ic); d.polygon([(340, 262), (208, 296), (208, 408), (340, 372)], fill=sh)
    for k in range(3): d.line([(82, 292 + k * 26), (172, 316 + k * 26)], fill=(120, 150, 210), width=7); d.line([(318, 292 + k * 26), (228, 316 + k * 26)], fill=(100, 128, 196), width=7)
    d.polygon([(200, 34), (224, 78), (224, 268), (200, 292)], fill=sh); d.polygon([(200, 34), (176, 78), (176, 268), (200, 292)], fill=ic); d.rectangle((128, 214, 272, 238), fill=ic); d.ellipse((184, 300, 216, 332), fill=ic); d.rectangle((192, 238, 208, 306), fill=ic); im.save(ART + "arms.png"); return ART + "arms.png"

def crown(S, at, r, n, mat, size=.16, flat=.8, blobs=7, seed=1):
    """tree or bush: a few rough round clumps with leaves standing out of them"""
    R = random.Random(seed); g = S.geo("crown"); C = [(at[0], at[1], at[2], r * .72)] + [(at[0] + R.uniform(-1, 1) * r * .75, at[1] + R.uniform(-1, .6) * r * .5, at[2] + R.uniform(-.7, .75) * r * flat, r * R.uniform(.34, .55)) for _ in range(blobs)]
    for x, y, z, q in C:
        v = bmesh.ops.create_icosphere(g.bm, subdivisions=3, radius=q * .93, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1, 1, flat, 1)))["verts"]
        for w in v: w.co += (w.co - Vector((x, y, z))) * R.uniform(-.16, .1)
        g._set(v, mat, True)
    for _ in range(int(n * 1.5)):
        c = R.choice(C); v = Vector((R.gauss(0, 1), R.gauss(0, 1) - .5, R.gauss(0, 1) + .2)).normalized() * c[3] * R.uniform(.9, 1.1); p = Vector(c[:3]) + Vector((v.x, v.y, v.z * flat)); s = size * R.uniform(.6, 1.2); E = Euler((R.uniform(-1.2, 1.2), R.uniform(-1.2, 1.2), R.uniform(0, 6.3))).to_matrix(); g.quad([p + E @ Vector(q) * s for q in ((-.5, 0, 0), (0, -.32, 0), (.5, 0, 0), (0, .32, 0))], mat)
    return g.done(0)

S = Place("gate", horizon=200, floor=322, seed=12); Z = .48; YG = 2.7; PX = 1.24; PWD = .56; LF = PX - PWD / 2
stone = concrete("#8fa3d0", stains=.35, cracks=.25); br = brick("#7488cc", w=.26, h=.09, gap=.008, stains=.35); cap = concrete("#a9bbe2", stains=.35); iron = paint("#26346c", wear=.25, dirt=.3, rough=.35); lf = leaf("#4f9fe0", vary=.45); lf2 = leaf("#3c7fce", vary=.45)
# ground: paving, steps, alley
S.floor(tiles("#6b7fb4", .62, rough=.5, vary=.25, dirt=.45, gap=.01, grout="#33427a"), (-9, 9), (-7, 1.32)); S.stairs((0, 1.25, 0), 9, 3, .16, .32, mat=stone)
S.floor(tiles("#a3b5de", .7, rough=.5, vary=.15, dirt=.3, gap=.012, grout="#5a6ca4"), (-1.5, 1.5), (2.2, 40), Z + .002); S.floor(concrete("#3d6a9e", stains=.5), (-30, 30), (2.2, 60), Z - .004)
# pillars with lamps
for sx in (-1, 1):
    S.box((sx * PX, YG, Z), (PWD, PWD, 2.72), br, bevel=.01); S.box((sx * PX, YG, Z), (PWD + .16, PWD + .16, .34), stone, bevel=.03); S.box((sx * PX, YG, Z + 2.3), (PWD + .08, PWD + .08, .1), cap, bevel=.02); S.box((sx * PX, YG, Z + 2.72), (PWD + .22, PWD + .22, .12), cap, bevel=.03); S.box((sx * PX, YG, Z + 2.84), (PWD + .06, PWD + .06, .1), cap, bevel=.03)
    S.cyl((sx * PX, YG, Z + 2.94), (sx * PX, YG, Z + 3.04), .06, iron); g = S.geo("globe"); g.ball((sx * PX, YG, Z + 3.2), .19, emit("#dcecff", .85), 20); g.done(0)
    S.box((sx * PX, YG - PWD / 2 - .015, Z + 1.18), (.36, .03, .52), steel("#9fb4dc", .35, .4), bevel=.01)
    # fence on a stone base
    x0, x1 = sx * (PX + PWD / 2), sx * 5; S.box(((x0 + x1) / 2, YG, Z), (abs(x1 - x0), .3, .62), br, bevel=.01); S.box(((x0 + x1) / 2, YG, Z + .62), (abs(x1 - x0), .38, .07), cap, bevel=.015); g = S.geo("bars")
    for i in range(20): x = x0 + sx * (.1 + i * .16); g.cyl((x, YG, Z + .69), (x, YG, Z + 2.0), .018, iron, seg=6); g.cyl((x, YG, Z + 2.0), (x, YG, Z + 2.16), .034, iron, 0, seg=6)
    for z in (.86, 1.86): g.box(((x0 + x1) / 2, YG, Z + z), (abs(x1 - x0), .04, .05), iron)
    g.done(0)
    # leaf of the gate, open into the yard
    g = S.geo("leaf"); w = LF - .03; n = 7; top = lambda x: 1.9 + .36 * math.sin(x / w * math.pi / 2)
    for x in (.025, w - .025): g.box((x, 0, .04), (.05, .05, top(x) - .04), iron)
    for z in (.06, .7, 1.7): g.box((w / 2, 0, z), (w, .045, .05), iron)
    for i in range(1, n): x = w * i / n; g.cyl((x, 0, .06), (x, 0, top(x) + .06), .016, iron, seg=6); g.cyl((x, 0, top(x) + .06), (x, 0, top(x) + .2), .032, iron, 0, seg=6)
    g.tube([(w * i / 10, 0, top(w * i / 10)) for i in range(11)], .02, iron, 6)
    for i in range(3): cx = w * (i + .5) / 3; g.tube([(cx + math.cos(a) * w / 7, 0, .4 + math.sin(a) * w / 7) for a in [k / 16 * math.tau for k in range(17)]], .013, iron, 6)
    g.done(0, (sx * LF, YG + .06, Z), 58 if sx < 0 else 180 - 58)
# iron arch and the coat of arms
g = S.geo("arch"); A = lambda t, r: (math.cos(t) * LF * 1.02, YG, Z + 2.36 + math.sin(t) * r)
for r in (.62, .86): g.tube([A(math.pi * i / 22, r) for i in range(23)], .026, iron, 8)
for i in range(1, 11):
    if abs(i - 5.5) > 1.2: t = math.pi * i / 11; p, q = Vector(A(t, .62)), Vector(A(t, .86)); g.tube([(p + q) / 2 + Vector((math.cos(a) * .085, 0, math.sin(a) * .085)) for a in [k / 12 * math.tau for k in range(13)]], .012, iron, 6)
g.done(0)
def shield(cx, y, zc, w, h, pic):
    P = [(-.5, .5), (0, .56), (.5, .5), (.5, 0), (.42, -.2), (.25, -.38), (0, -.52), (-.25, -.38), (-.42, -.2), (-.5, 0)]; g = S.geo("shield")
    def plate(k, yy, m, uvs=False):
        v = [g.bm.verts.new((cx + a * w * k, yy, zc + b * h * k)) for a, b in P]; f = g.bm.faces.new(v[::-1])
        if uvs:
            for l in f.loops: l[g.uvl].uv = ((l.vert.co.x - cx) / w + .5, (l.vert.co.z - zc) / h + .5)
        return g._set(v, m), v
    rim = steel("#c6d6f4", .28, .25); _, a = plate(1.2, y + .03, rim); _, b = plate(1.13, y - .05, rim); n = len(P)
    for i in range(n): g.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    plate(.98, y - .06, picture(pic, .22, .4), True); g.done(0)
shield(0, YG - .06, Z + 2.86, .62, .78, art_arms())
# the school in the haze
YS = 34; wl = plaster("#b4c4ea", cracks=0, peel=0, stains=.15, bump=.05); gl = paint("#5470b4", wear=0, dirt=.2, rough=.3); S.box((0, YS + 4, 0), (30, 8, 9.4), wl, bevel=0); S.box((0, YS + 3.4, 0), (8.4, 8, 11.2), wl, bevel=0); g = S.geo("fac")
for x in (-3.9, 3.9): g.box((x, YS - .7, 0), (.5, .3, 11.2), cap)
g.box((0, YS + 3, 11.2), (9.2, 8.8, .5), cap); g.box((0, YS + 4, 9.4), (30.6, 8.8, .4), cap); v = [g.bm.verts.new(q) for q in ((-4.5, YS - 1.2, 11.7), (4.5, YS - 1.2, 11.7), (0, YS - 1.2, 13.7))]; g.bm.faces.new(v); g._set(v, cap)
for j in range(3):
    for i in range(12):
        x = -14 + i * 2.545
        if abs(x) > 4.4: g.box((x, YS - .03, 1.6 + j * 2.6), (1.3, .1, 1.7), gl)
    for x in (-2.3, 0, 2.3):
        if j or x: g.box((x, YS - .64, 1.6 + j * 2.6 + (.5 if j == 2 else 0)), (1.3, .1, 1.8), gl)
g.box((0, YS - .66, .4), (1.9, .12, 3.2), gl); g.cyl((0, YS - .75, 10.2), (0, YS - .6, 10.2), .62, cap, seg=24); g.done(0); S.cyl((0, YS, 13.5), (0, YS, 17.5), .07, cap); S.box((.95, YS, 16.0), (1.8, .05, 1.2), paint("#c8335c", wear=0, dirt=0), bevel=0)
# trees of the alley and behind the fence, hedge
tr = wood("#2c3664", plank=0, vary=0)
for i, y in enumerate((8, 13, 19, 26)):
    for sx in (-1, 1): x = sx * (2.7 + i * .12); S.cyl((x, y, Z), (x, y, Z + 2.4), .13, tr, .09); crown(S, (x, y, Z + 3.5), 1.55, 900, lf2 if i < 2 else lf, .3, .95, 6, i * 7 + sx)
S.cyl((-3.0, 4.6, Z), (-2.75, 4.6, Z + 3.2), .16, tr, .1); crown(S, (-2.7, 4.5, Z + 3.9), 1.7, 2600, lf, .2, .8, 9, 40); S.cyl((3.1, 5.2, Z), (3.0, 5.2, Z + 3.0), .15, tr, .1); crown(S, (2.9, 5.2, Z + 3.5), 1.5, 2200, lf, .2, .8, 9, 41)
for sx in (-1, 1): crown(S, (sx * 3.0, YG + .75, Z + .8), .95, 1500, lf2, .13, .6, 10, 50 + sx)
# near the camera: a stone post with a chain. A tree and a roof out of the frame keep the ground of the heroes in the shade
bl = concrete("#5a70b0", stains=.4, cracks=.2); g = S.geo("post"); g.lathe((.8, -2.35, 0), [(.17, 0), (.17, .06), (.12, .1), (.12, .3), (.16, .33), (.16, .38), (.09, .4)], bl, 24); g.ball((.8, -2.35, .5), .135, bl, 24); g.done(0); S.cable((.8, -2.35, .34), (2.6, -2.6, .34), .16, .02, iron)
sh = S.box((-2.6, -6.2, 5.0), (9, 5.2, .05), concrete(), bevel=0); sh.visible_camera = False; q = crown(S, (-3.0, -3.3, 5.2), 1.9, 900, lf2, .34, .25, 9, 62); q.visible_camera = False
# light: sun from the left behind the camera
S.moon((-4.2, -6.2, 8.6), (0, 0, 0), "#f2f7ff", 7.5, .8); S.area((-1.4, -5.4, 3.0), (.2, 1.5, 1), (2.4, 1.4), "#a9c0ff", 70, 120, gloss=False); S.ambient("#86aaf2", .5)
S.finish(expo=1.12, contrast=1.3, sat=1.25, haze="#cfe4ff", haze_from=9, haze_len=22, haze_k=.74, fg=4.0, floor_dark=.4, glow=.3, em_k=.25)
