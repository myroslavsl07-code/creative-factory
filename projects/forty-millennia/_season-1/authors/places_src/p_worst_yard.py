"""worst_yard: yard of the worst school. Boiler house with a chimney on the left, crooked porch of the school in the middle, a hundred-year-old strength machine twice as tall as a man on the right, workshops behind the fence
5 pictures: worst_yard (day) | worst_yard_snow (winter day, the machine is a heap of iron) | worst_yard_night (winter night, the boiler house glows from inside) | worst_yard_burnt (winter day, the school is burnt, no roof, the boiler house is blown up)
            worst_meter (close-up of the scale of the machine, same day as worst_yard)
python p_worst_yard.py [prev|full|post] [one of the names]"""
from lib import *
import bmesh
WHAT = sys.argv[2] if len(sys.argv) > 2 else None
SX0, SX1, SY, SH = -1.55, 7.2, 15., 5.5; PX = .45; BX, BY, BH = -2.05, 9.5, 2.85; MX, MY = 1.27, 1.7; CHX, CHY = -3.15, 11.3
snowy = lambda: concrete("#e3ecff", stains=.08, bump=.3, scale=.6, rough=.8)
def smooth_done(g): bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0005); [setattr(f, "smooth", True) for f in g.bm.faces]; return g.done(0)
def cap(g, x, y, z, w, d, h, sn, R):
    """soft snow on top of a thing; x, y = middle"""
    n = max(4, int(w / .16)); hs = [h * R.uniform(.75, 1.15) for _ in range(n + 1)]; hs[0] = hs[-1] = h * .45; pr = [(-.5, 0), (-.5, .45), (-.4, .85), (-.2, 1), (.2, 1), (.4, .85), (.5, .45), (.5, 0)]
    for i in range(n):
        a, b = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n
        for (p, u), (q, v) in zip(pr, pr[1:]): g.quad([(a, y + p * d, z + hs[i] * u), (b, y + p * d, z + hs[i + 1] * u), (b, y + q * d, z + hs[i + 1] * v), (a, y + q * d, z + hs[i] * v)], sn)

def torus(g, c, R, r, mat, n=72, m=14):
    """ring that stands upright and looks at the camera"""
    V = [[g.bm.verts.new((c[0] + math.cos(i / n * math.tau) * (R + r * math.cos(j / m * math.tau)), c[1] + r * math.sin(j / m * math.tau), c[2] + math.sin(i / n * math.tau) * (R + r * math.cos(j / m * math.tau)))) for j in range(m)] for i in range(n)]
    for i in range(n):
        for j in range(m): g.bm.faces.new((V[i][j], V[i][(j + 1) % m], V[(i + 1) % n][(j + 1) % m], V[(i + 1) % n][j]))
    g._set([v for q in V for v in q], mat, True)

def old_meter(S, at, rot=0., k=1.):
    """hundred-year-old strength machine: cast iron, a round plate for the fist, a big round scale on top, a bell. -> [u, v, r] of the empty glass, [u, v, r] of the plate"""
    ir = rust("#4d62ae", "#4a3a74", .5); ir2 = rust("#394c94", "#3a2f62", .55); dk = paint("#141c3a", wear=.1, dirt=.3); st = rust("#a9bce8", "#5b4a86", .32); red = emit("#b01e44", .55); pad = paint("#5b6bb0", wear=.4, dirt=.6, rough=.7); g = S.geo("oldmeter")
    for z, w, d, h in ((0, 1.5, 1.1, .13), (.13, 1.32, .96, .11), (.24, 1.1, .8, .3)): g.box((0, .1, z), (w, d, h), ir2 if z else dk)
    g.box((0, .16, .54), (.72, .5, 1.5), ir2); g.box((0, -.1, .62), (.6, .04, .34), ir); g.box((0, .1, 2.04), (1.24, .62, .1), ir); g.box((0, .1, 2.14), (1.06, .5, .1), ir2)
    for s in (-1, 1):
        g.lathe((s * .5, 0, .54), [(.12, 0), (.12, .05), (.085, .1), (.075, .16), (.066, .75), (.075, 1.32), (.09, 1.38), (.12, 1.44), (.12, 1.5), (0, 1.5)], ir, 16); [g.tube([(s * .5 + math.cos(a) * .072, math.sin(a) * .072, .72), (s * .5 + math.cos(a) * .072, math.sin(a) * .072, 1.84)], .009, dk, 5) for a in [i * math.tau / 9 for i in range(9)]]
        sp = [(s * (.62 - .1 * t + math.cos(t * 4.4) * .15 * (1 - t * .55)), .1, 2.42 + t * .42 + math.sin(t * 4.4) * .15 * (1 - t * .55)) for t in [i / 22 for i in range(23)]]; g.tube(smooth(sp), .032, ir, 8)
    PZ = 1.36; g.cyl((0, -.06, PZ), (0, -.17, PZ), .37, st, seg=34); g.cyl((0, -.16, PZ), (0, -.2, PZ), .3, pad, seg=34); torus(g, (0, -.2, PZ), .2, .017, red, 40, 8); [g.ball((math.cos(i / 10 * math.tau) * .335, -.17, PZ + math.sin(i / 10 * math.tau) * .335), .022, dk, 8) for i in range(10)]
    c = (0, 0., 2.8); r = .5; g.box((0, .22, 2.2), (.46, .3, .22), ir2); g.cyl((0, .02, c[2]), (0, .3, c[2]), r + .07, ir2, seg=44); torus(g, c, r + .03, .065, ir); [g.ball((math.cos(i / 16 * math.tau) * (r + .035), -.062, c[2] + math.sin(i / 16 * math.tau) * (r + .035)), .021, st, 8) for i in range(16)]
    g.cyl((0, .0, c[2]), (0, .02, c[2]), r, emit("#0a3a54", .3), seg=44); tk = emit("#3f9fc4", .6)
    for i in range(24): a = i / 24 * math.tau; L = .09 if i % 6 == 0 else .05; g.box((math.sin(a) * r * .85, -.006, c[2] + math.cos(a) * r * .85), (.02, .012, L), tk, 0, (0, math.degrees(a)), True)
    g.lathe((0, .12, c[2] + r + .1), [(.26, 0), (.25, .03), (.2, .1), (.17, .2), (.1, .28), (.03, .3), (.03, .36), (0, .37)], st, 22); [g.ball((s * .3, .1, c[2] + r + .02), .05, ir, 10) for s in (-1, 1)]
    ck = paint("#c3d6f6", wear=0, dirt=0, rough=.3); g.tube([(-.42, -.008, c[2] + .2), (-.3, -.008, c[2] + .13), (-.27, -.008, c[2] + .03), (-.15, -.008, c[2] - .02)], [.006, .005, .004, .001], ck, 5); g.tube([(-.3, -.008, c[2] + .13), (-.2, -.008, c[2] + .16)], [.004, .001], ck, 5)
    o = g.done(.006, at, rot); f = lambda p, q: (lambda w: [round(v, 1) for v in (*S.px(*w)[:2], q * 514.7 / (w[1] + 5.46))])(o.matrix_basis @ Vector(p)); return f(c, r), f((0, -.2, PZ), .2)

def iron_heap(S, at, sn=None):
    """what is left of the machine"""
    R = random.Random(26); ir = rust("#4d62ae", "#4a3a74", .5); ir2 = rust("#394c94", "#3a2f62", .55); dk = paint("#141c3a", wear=.1, dirt=.3); st = rust("#a9bce8", "#5b4a86", .32); x, y = at; g = S.geo("heap"); g.box((x, y + .1, 0), (1.45, 1.05, .13), dk); g.box((x - .05, y + .15, .13), (1.2, .85, .11), ir2, 4)
    for i in range(26): d = R.random() ** .6; a = R.uniform(0, math.tau); z = 1.25 * (1 - d) * R.uniform(.5, 1); g.box((x + math.cos(a) * d * .85, y + .1 + math.sin(a) * d * .5, z), (R.uniform(.2, .75), R.uniform(.1, .32), R.uniform(.03, .1)), R.choice([ir, ir2, st, ir2]), R.uniform(0, 180), (R.uniform(-50, 50), R.uniform(-55, 55)), True)
    g.done(.006); T_ = lambda loc, rot, tilt, f, nm: (lambda q: (f(q), q.done(.004, loc, rot, tilt=tilt)))(S.geo(nm))
    def dial(q):
        r = .5; torus(q, (0, 0, 0), r + .03, .062, ir); q.cyl((0, .06, 0), (0, .12, 0), r, dk, seg=40); gm = emit("#0c4562", .45); tk = emit("#5fb4dc", .8); ck = paint("#c3d6f6", wear=0, dirt=0, rough=.3); n = 40; ri = lambda i: 0 if not 3 <= i <= 14 else r * (.45 + .3 * ((i * 7) % 5) / 4)
        for i in range(n): a, b = i / n * math.tau, (i + 1) / n * math.tau; r0, r1 = ri(i), ri(i + 1); q.quad([(math.cos(a) * r0, .02, math.sin(a) * r0), (math.cos(a) * r, .02, math.sin(a) * r), (math.cos(b) * r, .02, math.sin(b) * r), (math.cos(b) * r1 + .0005, .02, math.sin(b) * r1)], gm)
        for i in range(24): a = i / 24 * math.tau; q.box((math.cos(a) * r * .86, .008, math.sin(a) * r * .86), (.018, .012, .06), tk, 0, (0, 90 - math.degrees(a)), True)
        for a0, L in ((2.6, .8), (3.6, .9), (4.5, .75), (5.6, .85)): q.tube([(math.cos(a0) * r * t + math.sin(a0) * .03 * (k % 2), .008, math.sin(a0) * r * t) for k, t in enumerate((.05, .3, .55, L))], [.007, .006, .005, .001], ck, 5)
    def gear(q, r=.24, n=12): q.cyl((0, 0, 0), (0, .07, 0), r, st, seg=26); q.cyl((0, -.01, 0), (0, .08, 0), r * .3, dk, seg=14); [q.box((math.cos(i / n * math.tau) * r * 1.08, .035, math.sin(i / n * math.tau) * r * 1.08), (.07, .07, .07), st, 0, (0, math.degrees(-i / n * math.tau)), True) for i in range(n)]
    def spring(q): q.tube([(math.cos(i * .7) * .09, math.sin(i * .7) * .09, i * .0105) for i in range(60)], .012, st, 6)
    def column(q): q.lathe((0, 0, 0), [(.12, 0), (.12, .05), (.085, .1), (.07, .16), (.064, 1.0), (.0, 1.02)], ir, 14)
    T_((x - .3, y - .5, .42), -16, (-42, 14), dial, "dial"); T_((x + .5, y - .5, .3), 20, (-30, 0), gear, "gear"); T_((x + .1, y - .1, 1.0), -30, (-62, 20), lambda q: gear(q, .17, 10), "gear"); T_((x + .3, y - .2, .75), 0, (14, 30), spring, "spring"); T_((x - .75, y - .1, .3), 0, (-24, -38), spring, "spring"); T_((x + .45, y + .2, .1), 0, (10, 34), column, "column"); T_((x - .2, y + .3, .2), 0, (6, -32), column, "column"); T_((x + .82, y - .45, .16), 10, (-70, 30), lambda q: q.lathe((0, 0, -.1), [(.26, 0), (.25, .03), (.2, .1), (.17, .2), (.1, .28), (0, .3)], st, 22), "bell")
    g = S.geo("bits"); [g.ball((x + R.uniform(-1.3, .9), y + R.uniform(-1.1, -.4), .03), .03, st, 8) for _ in range(16)]; [g.box((x + R.uniform(-1.3, .5), y + R.uniform(-1.0, -.5), .02), (R.uniform(.06, .22), .06, .025), ir, R.uniform(0, 180)) for _ in range(9)]
    if sn: [g.ball((x + dx, y + dy, z), r, sn, 14, .4) for dx, dy, z, r in ((-.5, .3, .42, .32), (.35, .25, .62, .3), (0, .4, .8, .26), (.8, .1, .2, .3))]
    g.done(0)

def yard(name, snow=False, night=False, state="whole", close=False):
    S = Place(name, horizon=200, floor=322, seed=25); R = random.Random(251); burnt = state == "burnt"; sn = snowy(); dk = paint("#0f1536", wear=0, dirt=.2, rough=.7); char = concrete("#1f2650", stains=.6, bump=.9, rough=.9); wd = wood("#5c6bb0", plank=.14, vary=.5, gap=.008, rough=.8); wd2 = wood("#5a6cc0", plank=.12, vary=.5, along="v", gap=.012, rough=.85); con = concrete("#7f90cc", stains=.6, cracks=.6, bump=.5); iron = rust("#4d62ae", "#4a3a74", .5)
    # ground
    if not snow:
        S.floor(wet("#7185c4", puddles=.42, kind="asphalt", scale=.5, dry=.75, bump=.5, dark=.42), (-14, 14), (-7, 40)); g = S.geo("cracks"); wh = concrete("#a9b9ea", stains=.8, bump=.2)
        for i in range(9):
            x, y = R.uniform(-3, 3), R.uniform(1.2, 9); a = R.uniform(0, math.tau); pts = [(x, y, .002)]
            for _ in range(6): a += R.uniform(-.7, .7); x += math.cos(a) * .4; y += math.sin(a) * .4; pts.append((x, y, .002))
            g.tube(pts, [.018, .016, .014, .012, .01, .006, .002], dk, 4)
        ar = [(-1.6 + math.cos(t) * 2.6, 7.2 - math.sin(t) * 2.9) for t in [math.pi * i / 40 for i in range(41)]]; [g.quad([(a[0], a[1], .003), (b[0], b[1], .003), (b[0], b[1] - .1, .003), (a[0], a[1] - .1, .003)], wh) for i, (a, b) in enumerate(zip(ar, ar[1:])) if R.random() < .72]; g.done(0)
        g = S.geo("weeds"); gm = leaf("#4f7fd0", vary=.5)
        for _ in range(26):
            x, y = R.choice([(R.uniform(-3.4, -1.9), R.uniform(8.6, 9.4)), (R.uniform(-1.4, 4), R.uniform(14, 14.8)), (MX + R.uniform(-.9, .9), MY - .5 + R.uniform(-.1, .1))]); [g.quad([(x + dx, y, 0), (x + dx + .02, y, 0), (x + dx * 2.2 + .01, y, h), (x + dx * 2.2, y, h)], gm) for dx, h in [(R.uniform(-.09, .09), R.uniform(.1, .34)) for _ in range(6)]]
        g.done(0)
    else:
        g = S.geo("snowfield"); nx, ny = 90, 80; f = lambda x, y: .05 * math.sin(x * 1.1 + y * .5) + .04 * math.sin(y * 1.5 - x * .6) + .02 * math.sin(x * 3.1 + 1) * math.sin(y * 2.3) + (.22 * max(0, min(1, (y - 12.8) / 1.8)) if y < 15 else 0) + .3 * max(0, 1 - abs(y - 9.1) / .8) * (1 if x < BX - .1 else 0); V = [[(-9 + 18 * i / nx, -4.8 + 24 * (j / ny) ** 1.3) for i in range(nx + 1)] for j in range(ny + 1)]; P = lambda i, j: (*V[j][i], f(*V[j][i]) + R.uniform(-.004, .004) - .06)
        Q = [[P(i, j) for i in range(nx + 1)] for j in range(ny + 1)]; gm = concrete("#dbe5fb", stains=.75 if burnt else .12, bump=.45, scale=1.2, rough=.8)
        for i in range(nx):
            for j in range(ny): g.quad([Q[j][i], Q[j][i + 1], Q[j + 1][i + 1], Q[j + 1][i]], gm)
        smooth_done(g); S.floor(sn, (-60, 60), (15, 80), -.02)
    # workshops behind the fence: saw-tooth roofs, thin stacks
    g = S.geo("shops"); ws = paint("#6478c4", wear=.1, dirt=.4, rough=.8); wg = paint("#aec4f2", wear=0, dirt=.3, rough=.3)
    for i in range(6):
        x = -14.5 + i * 2.7; y = 27.; g.box((x + 1.35, y + 3, 0), (2.7, 6, 4.6), ws); v = [(x, y, 4.6), (x + 2.7, y, 4.6), (x, y, 6.5)]; w = [(a, b + 6, c) for a, b, c in v]; g.quad([v[0], v[1], v[2], v[2]], ws) if False else None
        m = bmesh.ops.create_vert; A = [g.bm.verts.new(p) for p in v + w]; g._set(A, sn if snow else ws); [g.bm.faces.new([A[k] for k in q]) for q in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2))]; [setattr(fc, "material_index", 0) for fc in g.bm.faces[-4:]] if False else None
        g.box((x + .75, y - .03, 4.75), (.9, .06, .9), wg); g.box((x + 1.35, y - .03, 1.6), (1.7, .06, 1.6), wg)
        if snow: g.quad([(x, y - .1, 6.62), (x + 2.75, y - .1, 4.72), (x + 2.75, y + 6, 4.72), (x, y + 6, 6.62)], sn)
    for x, h in ((-9.2, 9.8), (-3.6, 8.6)): g.cyl((x, 29, 0), (x, 29, h), .3, ws, .22, seg=14)
    g.done(0); g = S.geo("fence"); x = -8.
    while x < SX0 + .4: h = 2.0 + R.uniform(-.16, .16); (R.random() < .06 and x > -4) or g.box((x, 18, 0), (.2, .05, h), wd2, 0, (0, R.uniform(-3, 3))); x += .225
    g.box((-4, 18.06, .5), (9, .06, .1), wd); g.box((-4, 18.06, 1.5), (9, .06, .1), wd); g.done(0)
    # school
    wl = plaster("#93a3da" if not burnt else "#5c68a4", under="#5364ac" if not burnt else "#2f3868", cracks=.55, peel=.42 if not burnt else .7, stains=.6 if not burnt else .95, bump=.6, bricks=True, low=.5); cols = [-.78, PX, 1.72, 2.96, 4.2, 5.44, 6.68]; W_, Z1, Z2, WH = .8, 1.15, 3.5, 1.35; H = SH if not burnt else 5.02
    holes = [(x - SX0, Z1, W_, WH) for x in cols if x != PX] + [(x - SX0, Z2, W_, WH) for x in cols] + [(PX - SX0, .5, 1.24, 2.0)]; S.wall((SX0, SY), (SX1, SY), H, wl, t=.3, holes=holes); tr = paint("#b9c8f2" if not burnt else "#39437a", wear=.4, dirt=.5, rough=.6); g = S.geo("schooltrim"); g.box(((SX0 + SX1) / 2, SY - .17, 0), (SX1 - SX0 + .1, .1, .42), con)
    if not burnt: S.box(((SX0 + SX1) / 2, SY + 2.6, 0), (SX1 - SX0 - .3, 4., SH - .1), dk); g.box(((SX0 + SX1) / 2, SY - .2, SH - .14), (SX1 - SX0 + .3, .2, .16), tr); g.box(((SX0 + SX1) / 2, SY - .17, 2.98), (SX1 - SX0 + .1, .08, .12), tr)
    gl = [paint(c, wear=0, dirt=.2, rough=.12) for c in ("#2c3f86", "#5f7fcc", "#1a2660")]; boards = {(1, 1.72), (2, -.78), (1, 4.2), (2, 4.2)}
    for f, z in ((1, Z1), (2, Z2)):
        for x in cols:
            if x == PX and f == 1: continue
            g.box((x, SY - .2, z - .1), (W_ + .2, .22, .08), tr); snow and cap(g, x, SY - .22, z - .02, W_ + .16, .16, .09, sn, R)
            if burnt:
                for q in range(5): g.box((x + R.uniform(-.38, .38), SY - .158, z + WH + R.uniform(-.1, .3)), (R.uniform(.25, .5), .012, R.uniform(.35, .75)), char)
                if R.random() < .6: g.box((x + R.uniform(-.1, .1), SY - .02, z + R.uniform(.3, .8)), (W_, .05, .05), dk, 0, (0, R.uniform(-40, 40)))
                continue
            g.box((x, SY + .06, z), (W_, .03, WH), gl[2] if (f, x) in boards else R.choice(gl)); g.box((x, SY + .02, z), (.05, .05, WH), tr); g.box((x, SY + .02, z + WH * .62), (W_, .05, .05), tr); [g.box((x + s * (W_ / 2 - .02), SY + .02, z), (.05, .05, WH), tr) for s in (-1, 1)]
            if (f, x) in boards: [g.box((x + R.uniform(-.04, .04), SY - .19, z + .24 + q * .42), (W_ + .34, .035, .17), wd, 0, (0, R.uniform(-13, 13))) for q in range(3)]
    if burnt:                                                                      # broken top of the walls, bare black ribs of the roof, sooty inner wall with the sky in its windows
        x = SX0
        while x < SX1: w = R.uniform(.16, .5); h = max(0, .5 * math.sin(x * 1.7) + R.uniform(-.1, .5)); h > .05 and g.box((x + w / 2, SY, H), (w, .3, h), wl); x += w
        S.wall((SX0 + .3, SY + 5.4), (SX1, SY + 5.4), 4.2, char, t=.3, holes=[(x - SX0, Z2 - .4, W_ * 1.2, 1.2) for x in cols]); S.box(((SX0 + SX1) / 2, SY + 2.8, 2.7), (SX1 - SX0 - .4, 5, .2), char)
        for i in range(8):
            x = SX0 + .5 + i * 1.14; b = R.choice([1., 1., .55, .8]); p, q = Vector((x, SY + .1, H - .1)), Vector((x + R.uniform(-.25, .25), SY + 2.7, H + 1.75)); g.tube([p, p + (q - p) * b], .07, dk, 5); (R.random() < .6) and g.tube([(x, SY + 5.2, H - .4), (x + .1, SY + 2.7, H + 1.7)], .07, dk, 5)
        g.tube([(SX0 + .9, SY + 2.7, H + 1.72), (SX0 + 3.6, SY + 2.7, H + 1.62)], .07, dk, 5); g.tube([(SX0 + 5.1, SY + 2.7, H + 1.7), (SX1, SY + 2.7, H + 1.75)], .07, dk, 5)
    else:
        rf = paint("#5368b8", wear=.35, dirt=.6, rough=.5); a, b = Vector((0, SY - .42, SH)), Vector((0, SY + 2.7, SH + 1.55)); mi = (a + b) / 2; ln = (b - a).length; tl = math.degrees(math.atan2(b.z - a.z, b.y - a.y)); XM, XL = (SX0 + SX1) / 2, SX1 - SX0 + .5; g.done(.004); g = S.geo("roof"); g.box((XM, mi.y, mi.z), (XL, ln, .06), rf, 0, (tl, 0), True); [g.box((SX0 - .2 + i * .52, mi.y - .02, mi.z + .05), (.035, ln, .06), rf, 0, (tl, 0), True) for i in range(18)]
        for x, t, w, h in ((-.4, .35, .9, .7), (2.4, .55, 1.1, .8), (4.3, .3, .7, .9)): p = a + (b - a) * t; g.box((x, p.y - .02, p.z + .07), (w, h, .03), dk, 0, (tl, 0), True); [g.box((x + R.uniform(-.1, .1), p.y - .03, p.z + .1 + q * .16), (w * 1.2, .13, .03), wd, 0, (tl, R.uniform(-8, 8)), True) for q in (-1, 1)]
        br = brick("#6f82cc", w=.26, h=.09, bump=.7, stains=.5); [(g.box((x, SY + 2.2, SH + .8), (.5, .5, 1.5), br), g.box((x, SY + 2.2, SH + 2.3), (.62, .62, .1), con), snow and cap(g, x, SY + 2.2, SH + 2.4, .56, .56, .14, sn, R)) for x in (-.6, 3.7)]
        if snow:
            for x0, x1 in ((SX0 - .22, .9), (1.3, 3.1), (3.4, SX1 + .2)): g.box(((x0 + x1) / 2, mi.y - .05, mi.z + .13), (x1 - x0, ln + .06, .16), sn, 0, (tl, 0), True)
            ice = paint("#dcebff", wear=0, dirt=0, rough=.12); [g.cyl((x, SY - .44, SH + .02), (x, SY - .44, SH - R.uniform(.12, .5)), .035, ice, .004, seg=6) for x in [SX0 + R.uniform(0, SX1 - SX0) for _ in range(34)]]
        g.tube([(SX0 + .06, SY - .3, SH - .05), (SX0 + .1, SY - .24, SH - .4), (SX0 + .02, SY - .22, 3.4), (SX0 + .24, SY - .26, 3.25), (SX0 + .2, SY - .22, .5), (SX0 - .02, SY - .45, .3)], .06, iron, 10)
    g.done(.004)
    # porch: nothing on it is straight
    pw2 = paint("#c3d0f6", wear=.45, dirt=.45, rough=.7); cn = rust("#8fa3e2", "#5b4a96", .4); g = S.geo("porch"); g.box((PX, SY - .85, 0), (2.5, 1.45, .5), con); [g.box((PX + .1 * i, SY - 1.7 - i * .3, 0), (2.0 + .1 * i, .32, .36 - i * .12), con, 1.5 * i) for i in range(3)]
    if not burnt:
        g.tube([(PX - 1.1, SY - 1.4, .5), (PX - .98, SY - 1.38, 1.6), (PX - 1.12, SY - 1.4, 2.75)], .085, pw2, 8); g.tube([(PX + 1.1, SY - 1.4, .5), (PX + 1.24, SY - 1.4, 1.5), (PX + 1.2, SY - 1.4, 2.42)], .085, pw2, 8); g.box((PX, SY - .8, 2.62), (2.9, 1.6, .13), dk, 0, (6, 9), True); g.box((PX + .02, SY - .85, 2.74), (3.1, 1.75, .07), cn, 0, (6, 9), True); [g.box((PX - 1.4 + q * .35, SY - .87, 2.74 + (1.4 - q * .35) * .158 + .05), (.05, 1.75, .05), cn, 0, (6, 9), True) for q in range(9)]
        snow and g.box((PX, SY - .85, 2.82), (3.05, 1.72, .17), sn, 0, (6, 9), True)
        g.tube([(PX - 1.02, SY - 1.4, 1.15), (PX - 1.05, SY - .2, 1.2)], .05, pw2, 6); g.tube([(PX + 1.18, SY - 1.4, 1.35), (PX + 1.12, SY - .2, 1.0)], .05, pw2, 6)
        g.box((PX - .3, SY - .03, .5), (.6, .06, 1.96), wd2); g.box((PX + .34, SY - .12, .48), (.58, .06, 1.92), wd2, 17, (0, 4)); g.box((PX, SY + .1, .5), (1.2, .04, 1.96), dk)
        g.box((PX - .05, SY - .36, 3.24), (2.2, .06, .56), pw2, 0, (0, -6), True); g.box((PX - .05, SY - .4, 3.24), (2.06, .05, .42), paint("#26346e", wear=.12, dirt=.3, rough=.5), 0, (0, -6), True); [g.tube([(PX - .05 + s * .85, SY - .3, 3.18 + (.09 if s > 0 else -.09) * -1 + .2), (PX - .05 + s * .8, SY - .2, 3.75)], .012, dk, 5) for s in (-1, 1)]
    else:
        g.box((PX + .3, SY - 1.2, .95), (2.7, 1.5, .08), wd, 6, (-10, 24), True); g.tube([(PX - 1.1, SY - 1.4, .5), (PX - 1.0, SY - 1.38, 1.7)], .06, dk, 8); g.box((PX, SY + .25, .5), (1.24, .04, 2.0), dk); [g.box((PX + R.uniform(-1.6, 2.4), SY - R.uniform(1.0, 2.6), R.uniform(.1, .5)), (R.uniform(.8, 2.0), .11, .11), dk, R.uniform(-60, 60), (0, R.uniform(-22, 22)), True) for _ in range(12)]
    g.done(.004); a = S.px(PX - .05, SY - .43, 3.24); sign = [round(a[0], 1), round(a[1], 1), round(2.0 * 25.7, 1), round(.4 * 25.7, 1)]
    # boiler house with its chimney
    bk = brick("#7486cc" if not burnt else "#46528e", w=.26, h=.1, bump=.8, stains=.6); g = S.geo("boilerhouse"); BL = -7.
    if not burnt:
        S.wall((BL, BY), (BX, BY), BH, bk, t=.25, holes=[(-2.82 - BL, 0, .92, 1.95), (-4.0 - BL, 1.0, .8, .8)]); S.wall((BX, BY), (BX, BY + 3.4), BH, bk, t=.25); g.box(((BL + BX) / 2, BY + 1.6, BH), (BX - BL + .5, 3.9, .12), iron, 0, (3, 0)); g.box(((BL + BX) / 2, BY - .32, BH - .06), (BX - BL + .5, .06, .16), wd)
        snow and cap(g, (BL + BX) / 2, BY + 1.5, BH + .08, BX - BL + .5, 3.9, .26, sn, R)
        inside = emit("#4f9fff", 2.4) if night else dk; g.box((-4.35, BY + 1.2, .02), (4.4, .05, 2.6), inside); g.box((-2.82 - .42, BY - .32, .02), (.86, .06, 1.92), iron, 62); g.box((-4.0, BY + .02, 1.36), (.8, .04, .05), iron); g.box((-4.0, BY + .02, 1.0), (.05, .04, .8), iron); g.box((-2.82, BY - .16, 1.96), (1.1, .06, .1), con)
        g.done(.004); g = S.geo("chimney"); g.lathe((CHX, CHY, 0), [(.5, 0), (.48, 3.0), (.42, 6.1), (.48, 6.15), (.48, 6.4), (.36, 6.42), (.34, 6.0)], bk, 20); [g.lathe((CHX, CHY, z), [(.5 - z * .012, 0), (.5 - z * .012, .07)], iron, 20) for z in (3.4, 4.6, 5.6)]
        g.tube([(BX - .1, 11.4, 2.3), (BX + .22, 11.6, 2.3), (BX + .22, 11.6, 3.0), (BX + .26, 13.6, 3.0), (BX + .26, 13.6, 2.4), (SX0 + .1, SY - .2, 2.4)], .1, cloth("#a9b9ea", .5, dirt=.5), 10)
        if snow: g.lathe((CHX, CHY, 6.42), [(.47, 0), (.46, .06), (.36, .08)], sn, 20)
    else:
        x = BL
        while x < BX: w = R.uniform(.2, .45); h = max(.15, .9 + .55 * math.sin(x * 2.2 + 1) + R.uniform(-.25, .3)); g.box((x + w / 2, BY, 0), (w, .25, h), bk); x += w
        g.lathe((CHX, CHY, 0), [(.5, 0), (.49, 2.2), (.47, 2.9), (.0, 2.6)], bk, 20); [g.box((CHX + math.cos(a) * .42, CHY + math.sin(a) * .42, 2.8), (.2, .16, R.uniform(.1, .6)), bk, math.degrees(a)) for a in [k * .7 for k in range(9)]]; [g.box((-3.4 + R.uniform(-1.4, 1.6), BY - R.uniform(-.6, 1.7), R.uniform(.1, .4)), (R.uniform(.5, 1.7), .1, .1), dk, R.uniform(-70, 70), (0, R.uniform(-25, 25)), True) for _ in range(12)]; S.rubble((-3.0, BY - .7, 0), 1.7, 90, .28, bk, .32); S.cyl((-2.35, BY - .9, .35), (-1.75, BY - 1.5, .4), .32, iron)
    g.done(.004); door = [round(v, 1) for v in (*S.px(-2.82, BY, 1.0)[:2], .92 * 34.4, 1.95 * 34.4)]; ch = [round(v, 1) for v in S.px(CHX, CHY, 6.4 if not burnt else 2.9)[:2]]
    # hoop without a net
    if True:
        hx, hy = -1.6, 7.; pw = paint("#b4c4f2", wear=.5, dirt=.5, rough=.6); lean = 0 if not burnt else 9; g = S.geo("hoop"); g.tube([(0, .35, 0), (0, .35, 2.7), (0, .05, 3.2)], .055, iron, 10); [g.box((0, 0, 2.86 + i * .175), (1.16, .04, .165), pw, 0, (0, R.uniform(-1.2, 1.2))) for i in range(5)]; g.box((0, -.03, 3.0), (.46, .012, .04), wh if not snow else iron); g.box((0, -.03, 3.34), (.46, .012, .04), iron); [g.box((s * .23, -.03, 3.0), (.04, .012, .36), iron) for s in (-1, 1)]
        g.tube([(math.sin(t) * .225, -.28 - math.cos(t) * .225, 2.93 - (.16 * max(0, math.cos(t)))) for t in [k / 24 * math.tau for k in range(25)]], .016, iron, 8); g.box((0, -.05, 2.9), (.12, .1, .08), iron); snow and cap(g, 0, 0, 3.73, 1.16, .1, .09, sn, R); g.done(0, (hx, hy, 0), 6, tilt=(0, -2.5 - lean))
    fields = dict(door=door, chimney=ch, sign=sign)
    # the machine
    if close: fields["gauge"], _ = old_meter(S, (0., -2.78, -1.38))
    elif state == "whole" and not snow: fields["gauge"], fields["plate"] = old_meter(S, (MX, MY, 0), -7)
    else: iron_heap(S, (MX, MY), sn)
    g = S.geo("wires"); wm = paint("#1c2450", wear=0, dirt=0); g.tube(hang((SX0 + .3, SY - .2, 4.9), (-6., 7.5, 5.6), .7, 24), .014, wm, 5); g.tube(hang((SX0 + .3, SY - .2, 4.7), (-6., 7.9, 5.2), .8, 24), .014, wm, 5); not burnt and g.done(0)
    # light
    if night:
        S.moon((2.2, 2.6, 3.4), (0, 0, 0), "#a9c0ff", 1.35, 1.2); S.area((-2.82, BY - .35, 1.1), (-1.4, 3.0, 0), (1.0, 1.9), "#6fbaff", 260, 150, gloss=False); S.area((-4.0, BY - .3, 1.45), (-2.4, 3.5, 0), (.8, .8), "#6fbaff", 90, 150, gloss=False); S.area((-.5, -5.0, 3.0), (0, 2, 1), (2, 1.2), "#8f9cff", 26, 120, gloss=False); S.point((PX - .2, SY - 1.2, 2.3), "#9fc4ff", 10, .08); S.ambient("#4256c8", .32)
        S.finish(expo=1.5, contrast=1.5, haze="#3a56c0", haze_from=12, haze_len=40, haze_k=.4, fg=None, floor_dark=.55, glow=.6, em_k=.55, spot=[(135, 450, 700, 170, -.62)])
    else:
        if close: S.area((-1.9, -5.0, 2.6), (.1, -2.8, 1.3), (1.2, 1.0), "#dfe9ff", 34, 130, gloss=True); S.area((1.8, -4.6, 1.0), (0, -2.8, 1.2), (.8, .8), "#8f9cff", 9, 130, gloss=False)
        for q in () if close else (S.box((-16.4, -9.6, 0), (34, .5, 9.5), dk), S.box((11.2, -9.6, 0), (21, .5, 8.3), dk), S.box((-3.6, -9.6, 9), (1.1, .5, 1.7), dk), S.box((-.9, -9.6, 9), (.7, .5, 1.1), dk)): q.visible_camera = False
        S.moon((-2.4, -3.2, 3.2), (0, 0, 0), "#eef4ff", 5.4 if not snow else 3.4, 3.4); S.area((-2.4, -4.6, 4.8), (.4, 1.6, 1.2), (3.4, 2.2), "#a9bcff", 150, 140, gloss=False); S.ambient("#86a6f0" if not burnt else "#8f9be6", .5)
        S.finish(expo=1.15, contrast=1.45, sat=1.1, haze="#b9cdfb", haze_from=11, haze_len=40, haze_k=.4, fg=None, floor_dark=.35 if not snow else .6, glow=.15, em_k=.4, spot=[(135, 430, 420, 145, -.5)] if not snow else [(135, 450, 700, 175, -.66)])
    print(name, fields)

V = {"worst_yard": {}, "worst_yard_snow": dict(snow=True, state="heap"), "worst_yard_night": dict(snow=True, night=True, state="heap"), "worst_yard_burnt": dict(snow=True, state="burnt"), "worst_meter": dict(close=True)}
if __name__ == "__main__": [yard(n, **k) for n, k in V.items() if WHAT in (None, n)]
