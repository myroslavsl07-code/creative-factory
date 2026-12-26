"""exam: hall of the exam by day. Two giant strength machines like two eyes, a double door between them, rows of empty chairs
3 pictures: exam (whole) | exam_hit (left: Helian's blow took the wall away, the street and the snow are behind it; right: a hole of a fist through the machine and three walls, a ray of light in it)
            exam_hole (close-up of that hole: plaster, tiles, brick, and the snowy street at the end)
python p_exam.py [prev|full|post] [exam|exam_hit|exam_hole]"""
from lib import *
WHAT = sys.argv[2] if len(sys.argv) > 2 else None
XW, YB, H = 3.4, 5.2, 5.3; MX, MY, PZ = 1.17, 3.25, 1.36                         # half width, back wall, height; machines: x, y, middle of the ring on the plate

def street(S, y, power=1.):
    """snowy street in the white air behind a hole"""
    R = random.Random(5); g = S.geo("street"); sn = paint("#eaf2ff", wear=0, dirt=.06, rough=.8); hs = [paint(c, wear=0, dirt=.25, rough=.85) for c in ("#8298d8", "#a3b6ea", "#6d82c6", "#9488d2")]; dk = paint("#33437f", wear=0, dirt=.1, rough=.4)
    g.quad([(-30, y, -.12), (30, y, -.12), (30, y + 60, -.12), (-30, y + 60, -.12)], sn); g.quad([(-40, y + 50, -2), (40, y + 50, -2), (40, y + 50, 40), (-40, y + 50, 40)], emit("#cfe2ff", .95 * power)); x = -13.
    while x < 13:
        w = R.uniform(2.6, 4.2); h = R.uniform(4.2, 7.4); yy = y + 9 + R.uniform(0, 3); m = R.choice(hs); g.box((x + w / 2, yy + 2, -.12), (w - .15, 4, h), m); g.box((x + w / 2, yy + 2, h - .12), (w + .15, 4.3, .22), sn)
        for i in range(int(w / 1.1)):
            for j in range(int(h / 1.7)): q = x + .65 + i * 1.1; z = .9 + j * 1.7; g.box((q, yy - .01, z), (.52, .06, .84), dk); g.box((q, yy - .05, z - .1), (.66, .16, .1), sn)
        x += w
    for lx in (-5.2, 3.4): g.cyl((lx, y + 6, -.1), (lx, y + 6, 4.2), .07, dk, .05, seg=8); g.ball((lx, y + 6, 4.35), .26, sn, 12)
    g.done(0)

def machine(S, at, rot=0., tilt=(0, 0), dent=False, hole=False, face=0.):
    """giant sister of S.meter(): the same steel plate with a red ring and a round empty glass, but the plate hangs at the height of a man. -> [u, v, r] of the glass"""
    m = paint("#32498e", wear=.35, dirt=.35, rough=.42); m2 = paint("#26376f", wear=.3, dirt=.4, rough=.45); st = steel("#a9bcdd", .3, .4); dk = paint("#141c3a", wear=.1, dirt=.3); pl = paint("#9fb1dc", wear=.35, dirt=.4, rough=.38, metal=.25); red = emit("#c4204a", .8); g = S.geo("machine")
    g.box((0, .12, 0), (1.75, 1.25, .16), dk); g.box((0, .12, .16), (1.55, 1.05, .08), m2); g.box((0, .36, .24), (.86, .56, 2.2), m2)
    for x in (-1, 1):
        g.box((x * .7, .1, .24), (.17, .24, 2.24), m); g.box((x * .7, .1, .24), (.24, .32, .2), dk); g.box((x * .7, .1, 2.3), (.24, .32, .2), dk); g.tube(smooth([(x * .47, .5, .4), (x * .58, .62, 1.0), (x * .56, .6, 1.8), (x * .42, .5, 2.3)]), .04, dk, 8)
        for z in (.86, 1.86): g.cyl((x * .32, .12, z), (x * .32, -.24, z), .07, dk, seg=14); [g.cyl((x * .32, .02 - i * .05, z), (x * .32, -.002 - i * .05, z), .105, st, seg=16) for i in range(5)]
    g.box((0, .1, 2.5), (1.62, .34, .2), m); g.box((0, .08, 2.7), (.5, .24, .16), dk); [g.ball((x, -.085, 2.6), .03, st, 8) for x in (-.7, -.35, 0, .35, .7)]
    y = -.3
    if hole:                                                                       # plate as a frame round the small hole, cracks run from it
        r = .075; hw, z0, z1 = .56, .62, 2.1
        for a, b in (((-hw, z0), (-r, z1)), ((r, z0), (hw, z1)), ((-r, z0), (r, PZ - r)), ((-r, PZ + r), (r, z1))): g.box(((a[0] + b[0]) / 2, y, a[1]), (b[0] - a[0], .12, b[1] - a[1]), pl)
        g.box((0, y + .07, PZ - r), (2 * r, .012, 2 * r), emit("#f2f9ff", 9)); rr = random.Random(3)
        for i in range(14): a = i / 14 * math.tau + rr.uniform(-.15, .15); g.box((math.cos(a) * r * 1.02, y - .061, PZ + math.sin(a) * r * 1.02), (.05, .012, .035), dk, 0, (0, math.degrees(-a)), True)
        for i in range(7):
            a = i / 7 * math.tau + rr.uniform(-.3, .3); p = Vector((math.cos(a) * r, y - .064, PZ + math.sin(a) * r)); pts = [p]
            for k in range(rr.randint(2, 4)): a += rr.uniform(-.5, .5); p = p + Vector((math.cos(a), 0, math.sin(a))) * rr.uniform(.05, .12); pts.append(p)
            g.tube(pts, [.012 * (1 - k / len(pts)) + .002 for k in range(len(pts))], dk, 5)
    else: g.box((0, y, .62), (1.12, .12, 1.48), pl)
    if dent:                                                                       # the plate caved in: a dark bowl and rays
        for k, (q, c) in enumerate(((.3, "#5c70b4"), (.21, "#3a4b8c"), (.12, "#1a2450"))): g.cyl((0, y - .062 - k * .003, PZ), (0, y - .06, PZ), q, paint(c, wear=.2, dirt=.3, rough=.35), seg=26)
        rr = random.Random(8)
        for i in range(11): a = i / 11 * math.tau + rr.uniform(-.2, .2); L = rr.uniform(.42, .6); g.tube([(math.cos(a) * .22, y - .066, PZ + math.sin(a) * .22), (math.cos(a + .08) * L * .7, y - .066, PZ + math.sin(a + .08) * L * .7), (math.cos(a) * L, y - .066, PZ + math.sin(a) * L)], [.013, .009, .002], dk, 5)
    n = 32; g.tube([(math.cos(i / n * math.tau) * .33, y - .066, PZ + math.sin(i / n * math.tau) * .33) for i in range(n + 1)], .02, red, 8); [g.ball((x, y - .062, z), .032, dk, 8) for x in (-.48, .48) for z in (.71, 2.01)]
    c = (0, .06, 3.34); r = .56; g.cyl((0, .09, c[2]), (0, .3, c[2]), r + .02, dk, seg=40); g.box((0, .16, 2.74), (.3, .16, .3), dk); g.tube([(math.cos(i / 40 * math.tau) * r, .06, c[2] + math.sin(i / 40 * math.tau) * r) for i in range(41)], .062, st, 10); g.cyl((0, .08, c[2]), (0, .09, c[2]), r, emit("#0a3a54", .35), seg=40); tk = emit("#3f9fc4", .7)
    for i in range(24): a = i / 24 * math.tau; L = .1 if i % 6 == 0 else .06; g.box((math.sin(a) * r * .84, .072, c[2] + math.cos(a) * r * .84), (.022, .012, L), tk, 0, (0, math.degrees(a)), True)
    o = g.done(.012, at, rot, tilt=tilt); w = o.matrix_basis @ Vector(c); u, v = S.px(*w); return [round(u, 1), round(v, 1), round(r * 514.7 / (w[1] + 5.46), 1)]

def hall(name, hit=False):
    S = Place(name, horizon=200, floor=322, seed=29); R = S.r; wl = plaster("#6f82c2", under="#46549a", cracks=.25, peel=.05, stains=.3, bump=.15); lo = paint("#33427e", wear=.12, dirt=.35, rough=.45); tr = paint("#4d5fa6", wear=.1, dirt=.25, rough=.45); bk = brick("#6a7cc4", w=.26, h=.1, bump=.7, stains=.3)
    HX0, HX1, HZ = -3.35, -.7, 4.4; holes = [(HX0 / 2 + HX1 / 2 + XW, 0, HX1 - HX0, HZ)] if hit else []
    S.floor(wood("#3f4b88", plank=.13, along="v", vary=.3, rough=.6), (-XW - .2, XW + .2), (-7, YB + .3)); S.box((0, -.9, H), (2 * XW + .4, 13, .1), plaster("#46539a", stains=.3), bevel=0); S.wall((-XW, YB + .06), (XW, YB + .06), H, wl, holes=holes); [S.wall((s * (XW + .06), -7), (s * (XW + .06), YB + .1), H, wl, holes=[(9.2, 1.7, 2.0, 2.8), (6.2, 1.7, 2.0, 2.8)] if s < 0 else []) for s in (-1, 1)]
    segs = [(HX1, XW)] if hit else [(-XW, XW)]
    for a, b in segs: S.box(((a + b) / 2, YB - .015, 0), (b - a, .03, 1.12), lo, bevel=0); S.box(((a + b) / 2, YB - .03, 1.12), (b - a, .06, .07), tr); S.box(((a + b) / 2, YB - .025, 0), (b - a, .05, .16), tr)
    for s in (-1, 1): S.box((s * (XW - .015), -.9, 0), (.03, 12, 1.12), lo, bevel=0); S.box((s * (XW - .03), -.9, 1.12), (.06, 12, .07), tr)
    for y in (4.2, 1.6, -1.0): S.box((0, y, H - .34), (2 * XW, .22, .34), tr, bevel=.01)
    # door between the machines, two round windows in it, a stripe of light over it
    S.door((-.265, YB - .02, 0), .52, 2.28, mat=lo, frame=tr, handle=False); S.door((.265, YB - .02, 0), .52, 2.28, mat=lo, frame=tr, handle=False); g = S.geo("rounds")
    for x in (-.265, .265): g.cyl((x, YB - .09, 1.62), (x, YB - .1, 1.62), .125, emit("#8fb8ea", .7), seg=22); g.tube([(x + math.cos(k / 22 * math.tau) * .13, YB - .1, 1.62 + math.sin(k / 22 * math.tau) * .13) for k in range(23)], .018, steel(), 6); g.box((x * .2, YB - .12, .98), (.03, .05, .3), steel())
    g.done(0); S.box((0, YB - .06, 2.44), (1.34, .1, .12), tr)
    # machines
    if not hit: G = [machine(S, (-MX, MY, 0)), machine(S, (MX, MY, 0))]
    else: G = [machine(S, (-1.72, 8.3, -.34), 20, (-13, -13), dent=True), machine(S, (MX, MY, 0), hole=True)]
    for x in ((MX,) if hit else (-MX, MX)): S.box((x, MY - .55, .002), (1.9, .05, .004), paint("#c4244e", wear=.3, dirt=.3), bevel=0)
    print(name, "gauges:", G, "ring:", [[round(v, 1) for v in S.px(x, MY - .36, PZ)] for x in (-MX, MX)], "hole:", [round(v, 1) for v in S.px(MX, MY - .36, PZ)])
    # rows of empty chairs look at the machines, an aisle in the middle
    cm = paint("#5a6cb0", wear=.25, dirt=.3, rough=.45); cm2 = paint("#4a5b9e", wear=.25, dirt=.3, rough=.45)
    for j, y in enumerate((.86, 1.6, 2.28)):
        for s in (-1, 1):
            for i in range(4):
                x = s * (.62 + i * .56)
                if hit and s < 0: S.chair((x + R.uniform(-.16, .12), y + R.uniform(-.08, .3), .0 if (i + j) % 3 else .2), 180 + R.uniform(-70, 70), cm if i % 2 else cm2, seat=.46, w=.42, back=.46, tilt=(0, 0) if (i + j) % 3 else (R.choice((-88, 88)), 0)); continue
                S.chair((x, y + R.uniform(-.015, .015), 0), 180 + R.uniform(-3, 3), cm if (i + j) % 2 else cm2, seat=.46, w=.42, back=.46)
    if hit:
        street(S, YB + .5, .9); g = S.geo("crater"); rr = random.Random(4); [g.ball((-1.7 + math.cos(a) * 1.35, 8.2 + math.sin(a) * .8, -.12), rr.uniform(.28, .5), paint("#eaf2ff", wear=0, dirt=.06, rough=.8), 12, .7) for a in [k / 13 * math.tau for k in range(13)]]; g.done(0)
        g = S.geo("edge"); rr = random.Random(12)                                  # torn edge of the wall: bricks in steps, plaster on them, bent rods
        for k in range(46):
            z = k * .1
            if z < HZ: L = .1 + .3 * abs(math.sin(z * 2.1 + .6)) * rr.uniform(.5, 1.1); g.box((HX1 - L / 2 + .02, YB + .06, z), (L, .15, .096), bk)
            if k < 30: x = HX0 + k * .094; L = .1 + .34 * abs(math.sin(x * 2.3)) * rr.uniform(.5, 1.1); g.box((x + .045, YB + .06, HZ - L + .02), (.094, .15, L), bk)
        g.done(.004); g = S.geo("rods")
        for x, z, dx, dz in ((HX1 - .3, 3.5, -.5, .12), (HX1 - .25, 2.45, -.42, -.16), (HX1 - .2, .7, -.36, .1), (-1.6, HZ - .25, .1, -.5), (-2.4, HZ - .2, -.08, -.42)): g.tube(smooth([(x, YB + .06, z), (x + dx * .5, YB + .02, z + dz * .4), (x + dx, YB - .06, z + dz)]), .016, rust("#7f8fc0", "#4a2850", .4), 6)
        g.done(0); S.rubble((-1.75, YB - .25, 0), 1.3, 90, .16, bk); S.rubble((-1.7, 4.3, 0), 1.5, 60, .11, plaster("#8c9ddc")); S.rubble((-1.5, 2.6, 0), 1.3, 26, .06, plaster("#8c9ddc"))
        sn = concrete("#e8f0ff", stains=.08, bump=.5, rough=.75); g = S.geo("drift"); [g.ball((-2.0 + rr.uniform(-1.1, 1.1), YB - .35 + rr.uniform(-.5, .5), -.04), rr.uniform(.3, .62), sn, 14, rr.uniform(.2, .36)) for _ in range(15)]; [g.ball((-1.7 + rr.uniform(-1.2, 1.1), 3.7 + rr.uniform(-1.0, .5), -.02), rr.uniform(.12, .34), sn, 12, .14) for _ in range(18)]; g.done(0)
    # light: day from tall windows on the left, two cold tubes; after the blow the whole street shines in
    for x in (-1.35, 1.35): S.neon((x - .55, 2.1, H - .5), (x + .55, 2.1, H - .5), "#cfe6ff", 9 if not hit else 5, .03); S.area((x, 2.1, H - .55), (x, 2.4, 0), (1.2, .3), "#cfe2ff", 95 if not hit else 40, 150, gloss=False)
    S.area((-XW - .9, 2.2, 4.0), (.4, 2.0, .2), (2.0, 2.6), "#dbe9ff", 760 if not hit else 220, 110); S.area((-XW - .9, -.8, 4.0), (.2, -.2, .2), (2.0, 2.6), "#dbe9ff", 130, 110); S.area((-.3, -5.1, 2.7), (0, 2.6, 1.5), (2.2, 1.2), "#a9bcff", 105, 120, gloss=False); S.ambient("#5a74d6", .2)
    if hit:
        S.area(((HX0 + HX1) / 2, YB + .7, 2.6), (-.3, .6, .5), (2.5, 3.4), "#e2eeff", 480, 130, gloss=True); S.area((-2, YB + 5, 9), (-1, YB + 9, 0), (8, 6), "#f2f7ff", 1900, gloss=False)
        S.spot((MX + .05, MY + .1, PZ + .06), (.02, -1.0, .0), "#f0f8ff", 300, 8, .3, .02); S.beam((MX, MY - .37, PZ), (.02, -1.0, .02), .07, .16, "#dff0ff", 1.7)
    S.finish(expo=1.45 if not hit else 1.2, contrast=1.45, haze="#a9c4ff", haze_from=8.6, haze_len=8 if not hit else 30, haze_k=.16 if not hit else .3, fg=None, floor_dark=.35 if not hit else .5, glow=.45, em_k=.3 if not hit else .08, spot=[(135, 440, 420, 160, -.6)])

def hole():
    """very near: the examiner looks into the hole. The walls are 6 times bigger than life"""
    S = Place("exam_hole", horizon=200, floor=322, seed=290); R = S.r; cz = 1.294
    def wall(y, r, mat, core, t=.35, seed=1, W=9, crack=None, chips=30):
        """a wall with a torn round hole: rays of triangles from the ragged edge to a big ring"""
        rr = random.Random(seed); g = S.geo("w"); n = 44; rad_ = [r * (1 + .1 * math.sin(3 * a + seed) + rr.uniform(-.09, .09)) for a in [k / n * math.tau for k in range(n)]]; P = [(math.cos(k / n * math.tau) * q, math.sin(k / n * math.tau) * q) for k, q in enumerate(rad_)]; Q = [(math.cos(k / n * math.tau) * W, math.sin(k / n * math.tau) * W) for k in range(n)]; I = [(x * .8, z * .8) for x, z in P]
        for k in range(n):
            j = (k + 1) % n; g.quad([(P[k][0], y, cz + P[k][1]), (Q[k][0], y, cz + Q[k][1]), (Q[j][0], y, cz + Q[j][1]), (P[j][0], y, cz + P[j][1])][::-1], mat); g.quad([(P[k][0], y, cz + P[k][1]), (P[j][0], y, cz + P[j][1]), (I[j][0], y + t, cz + I[j][1]), (I[k][0], y + t, cz + I[k][1])], core)
        for k in range(chips): a = rr.uniform(0, math.tau); q = r * rr.uniform(.86, 1.02); g.rock((math.cos(a) * q, y + rr.uniform(.05, t), cz + math.sin(a) * q), r * rr.uniform(.05, .13), core, rr)
        if crack:
            for i in range(13):
                a = i / 13 * math.tau + rr.uniform(-.2, .2); p = Vector((math.cos(a) * r * .98, y - .012, cz + math.sin(a) * r * .98)); pts = [p]
                for k in range(rr.randint(4, 8)): a += rr.uniform(-.42, .42); p = p + Vector((math.cos(a), 0, math.sin(a))) * r * rr.uniform(.14, .34); pts.append(p)
                m = len(pts); g.tube(pts, [r * .017 * (1 - k / m) + .002 for k in range(m)], crack, 5)
        g.done(0)
    dk = paint("#10163a", wear=0, dirt=.2); ck = paint("#26326e", wear=0, dirt=.2); wall(.9, 1.22, plaster("#93a4dc", under="#5f6fb4", cracks=.2, peel=0, stains=.25, bump=.2), brick("#7f90d2", w=.5, h=.22, bump=.8), .45, 3, crack=ck, chips=26); wall(4.4, 1.08, tiles("#dbe6fc", .5, grout="#6f80be", gap=.03, rough=.2, vary=.1), concrete("#a9b9ea"), .45, 7, crack=ck, chips=20); wall(8.4, 1.02, brick("#5f6ec2", w=.8, h=.34, gap=.05, bump=.9, stains=.35), concrete("#6373b8"), .5, 11, crack=ck, chips=20)
    # the street: small houses, a lamp, white ground
    g = S.geo("far"); sn = paint("#eef5ff", wear=0, dirt=.05, rough=.8); g.quad([(-9, 12, -.4), (9, 12, -.4), (9, 40, 1.1), (-9, 40, 1.1)], sn); g.quad([(-20, 41, -4), (20, 41, -4), (20, 41, 16), (-20, 41, 16)], emit("#b9d6ff", .95))
    for x, w, h, c in ((-2.75, 1.5, 2.5, "#6d82d0"), (-1.25, 1.3, 1.7, "#9aaeea"), (.15, 1.25, 2.15, "#8a7fd2"), (1.6, 1.5, 2.9, "#5f76c6")):
        g.box((x, 30, .2), (w, 1.5, h), paint(c, wear=0, dirt=.2, rough=.8)); g.quad([(x - w * .6, 29.1, .2 + h), (x + w * .6, 29.1, .2 + h), (x, 29.1, .85 + h), (x, 29.1, .85 + h)], sn); g.box((x, 29.2, h + .12), (w * 1.2, .3, .16), sn); [g.box((x + d * w * .24, 29.22, .75 + k * .85), (.3, .06, .42), paint("#26356f", wear=0)) for d in (-1, 1) for k in range(int((h - .4) / .85))]
    g.cyl((-.62, 17, -.4), (-.62, 17, 2.15), .045, dk, seg=8); g.ball((-.62, 17, 2.22), .13, sn, 12); g.done(0)
    S.area((0, 13.5, 1.6), (0, 0, cz), (3, 3), "#e6f1ff", 900, 140, gloss=False); S.area((0, 10, 6), (0, 26, 0), (8, 3), "#ffffff", 2600, gloss=False); S.area((-2.0, -3.4, 3.6), (.2, .9, 1.2), (1.6, 1.2), "#a9bcff", 210, 130, gloss=False); S.area((2.2, 2.2, 3.0), (0, 4.4, 1.2), (.8, .8), "#b9ceff", 210, gloss=False); S.area((-2.0, 6.2, 3.0), (0, 8.4, 1.2), (.8, .8), "#a9c4ff", 170, gloss=False); S.ambient("#4a62cc", .16)
    print("exam_hole street px:", [round(v, 1) for v in S.px(0, 8.4, cz)[:2]], round(.8 * 514.7 / 13.86, 1)); S.finish(expo=1.15, contrast=1.4, haze_k=0, fg=None, floor_dark=.35, glow=.35, vig=.42, em_k=.2, spot=[(135, 440, 420, 170, -.6)])

if __name__ == "__main__":
    if WHAT in (None, "exam"): hall("exam")
    if WHAT in (None, "exam_hit"): hall("exam_hit", True)
    if WHAT in (None, "exam_hole"): hole()
