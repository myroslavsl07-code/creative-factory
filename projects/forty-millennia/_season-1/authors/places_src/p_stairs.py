"""stairs: the main staircase of the school. Wide marble steps with a crimson carpet, tall arched windows, a dome over them, an empty board on chains at the right
stairs = whole | stairs_hole = from episode 11: the dome is broken through, the belly of the airship hangs in the hole, light falls from its hatch, stones on the steps
python p_stairs.py [prev|full|post] [name]"""
from lib import *
XW, YB, Z0 = 3.05, 8.3, 4.15; YC, RX, RY, RZ = 4.7, 2.98, 3.5, 2.35                                 # side walls, back wall, foot of the dome; middle and radii of the dome
N, RISE, RUN, Y0, SW = 12, .152, .36, 1.75, 1.62; ZL, YL = N * RISE, Y0 + N * RUN; CW = .6         # steps; SW = half width between the rails; landing; CW = half width of the carpet
HOLE = (112, 36, 66, 37)                                                                           # px: middle and radii of the hole

def build(name, hole=False):
    S = Place(name, horizon=200, floor=322, seed=5); R = S.r
    MB = concrete("#8ea4dc", stains=.28, bump=.12, scale=.8, rough=.35); WL = blocks("#7d93d0", w=1.15, h=.52, gap=.008, stains=.3, bump=.25); RIB = concrete("#a3b6e8", stains=.2, bump=.1); DM = concrete("#7086c8", stains=.35, bump=.12); DK = paint("#1a2450"); ST = steel("#a9bce8", .25, .3)
    RED = concrete("#b8264e", stains=.25, bump=.15, rough=1.); RED2 = concrete("#e2587e", stains=.1, bump=.1, rough=1.); FR = paint("#a9bdf0", wear=.05, dirt=.2)
    # ---- floor, walls
    S.floor(tiles("#6076b8", .8, rough=.09, vary=.22, dirt=.3, gap=.008, grout="#101a44"), (-XW - .3, XW + .3), (-7, YB + .3))
    WIN = ((-1.72, 1.0, 1.7), (0, 1.3, 2.0), (1.72, 1.0, 1.7)); WZ = ZL + .22                          # x, width, height without the arch
    S.wall((-XW - .1, YB + .06), (XW + .1, YB + .06), Z0 + .12, WL, t=.12, holes=[(x + XW + .1, WZ, w, h) for x, w, h in WIN])
    g = S.geo("arch")
    for x, w, h in WIN:
        r = w / 2; zc = WZ + h - r; n = 14
        for i in range(n):                                                                         # corners over the arch
            a, b = math.pi * i / n, math.pi * (i + 1) / n; g.quad([(x + r * math.cos(b), YB - .002, zc + r * math.sin(b)), (x + r * math.cos(a), YB - .002, zc + r * math.sin(a)), (x + r * math.cos(a), YB - .002, WZ + h + .01), (x + r * math.cos(b), YB - .002, WZ + h + .01)], WL)
        g.tube([(x + r, YB - .03, WZ)] + [(x + r * math.cos(math.pi * i / n), YB - .03, zc + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(x - r, YB - .03, WZ)], .055, FR, 6)
        g.box((x, YB + .02, WZ), (.045, .05, h - .02), FR); [g.box((x, YB + .02, WZ + q * (h - r)), (w, .045, .04), FR) for q in (.33, .66, 1)]; g.box((x, YB - .08, WZ - .1), (w + .22, .22, .1), RIB)
    g.done(0)
    for x in (-2.62, -.93, .93, 2.62): S.box((x, YB - .05, ZL), (.26, .16, Z0 - ZL), RIB, bevel=.02); S.box((x, YB - .07, Z0 - .2), (.38, .22, .2), RIB, bevel=.02); S.box((x, YB - .07, ZL), (.36, .22, .2), RIB, bevel=.02)
    for sx in (-1, 1):
        S.wall((sx * (XW + .06), -7), (sx * (XW + .06), YB + .1), Z0 + .12, WL, t=.12)
        for y in (2.2, 4.6, 7.0): S.box((sx * (XW - .06), y, 0), (.14, .42, Z0), RIB, bevel=.02)
    # flat part of the ceiling round the dome, cornice
    g = S.geo("ceil"); n = 72
    for i in range(n):
        a, b = i / n * math.tau, (i + 1) / n * math.tau; q = []
        for t in (a, b):
            c, s = math.cos(t), math.sin(t); k = 1 / max(abs(c) / (XW + .1), abs(s) / (YB + .1 - YC) if s > 0 else abs(s) / 8.); q.append(((RX * c, YC + RY * s, Z0), (c * k, YC + s * k, Z0)))
        g.quad([q[0][0], q[1][0], q[1][1], q[0][1]], DM)
    for rr, z, r in ((1.0, Z0 + .02, .085), (1.03, Z0 - .07, .06), (.985, Z0 + .16, .04)): g.tube([(RX * rr * math.cos(i / n * math.tau), YC + RY * rr * math.sin(i / n * math.tau), z) for i in range(n + 1)], r, RIB, 8)
    g.done(0)
    # ---- the dome: ribs, rings and sunk panels, one fine net so that a hole can be torn in it
    nt, nf = 192, 60; hu, hv, ha, hb = HOLE; r2 = random.Random(3); ph = [r2.uniform(0, 6.28) for _ in range(5)]
    def torn(x, y, z):
        if not hole or y < YC: return 9.
        u, v = S.px(x, y, z); a = math.atan2((v - hv) / hb, (u - hu) / ha); return math.hypot((u - hu) / ha, (v - hv) / hb) / (1 + .1 * math.sin(3 * a + ph[0]) + .08 * math.sin(7 * a + ph[1]) + .06 * math.sin(13 * a + ph[2]))
    def dome(t, f, k=1.): return (RX * k * math.cos(f) * math.cos(t), YC + RY * k * math.cos(f) * math.sin(t), Z0 + RZ * k * math.sin(f))
    g = S.geo("dome"); V = {}
    for i in range(nt):
        for j in range(nf + 1):
            a, b = (i % 8) / 8, (j % 10) / 10; sunk = 1.035 if .2 < a < .82 and .14 < b < .88 and j < 56 else 1.; V[i, j] = g.bm.verts.new(dome(i / nt * math.tau, j / nf * math.pi / 2, sunk))
    A, B = [], []
    for i in range(nt):
        for j in range(nf):
            q = [V[i, j], V[(i + 1) % nt, j], V[(i + 1) % nt, j + 1], V[i, j + 1]]; c = sum((p.co for p in q), Vector()) / 4
            if torn(*c) < 1: continue
            f = g.bm.faces.new(q); (A if .2 < ((i + .5) % 8) / 8 < .8 and .14 < ((j + .5) % 10) / 10 < .86 else B).append(f)
    g.mats += [DM, RIB]
    for f in B: f.material_index = 1
    for v in [v for v in g.bm.verts if not v.link_faces]: g.bm.verts.remove(v)
    o = g.done(0); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .13; q.offset = 1
    # ---- steps, carpet with rods, landing
    g = S.geo("steps"); c = S.geo("carpet")
    for i in range(N):
        y = Y0 + RUN * i; z = RISE * i; g.box((0, y + RUN / 2 + .5, z), (2 * SW + .3, RUN + 1.0, RISE), MB); g.box((0, y - .015, z + RISE - .035), (2 * SW + .3, .05, .035), RIB)
        c.box((0, y - .05, z), (2 * CW, .02, RISE + .008), RED); c.box((0, y + RUN / 2 - .05, z + RISE), (2 * CW, RUN + .02, .012), RED); c.cyl((-CW - .05, y + RUN - .07, z + RISE + .02), (CW + .05, y + RUN - .07, z + RISE + .02), .011, ST, seg=8)
        for d in (-1, 1): c.box((d * (CW - .05), y - .062, z), (.05, .004, RISE + .01), RED2); c.box((d * (CW - .05), y + RUN / 2 - .05, z + RISE + .012), (.05, RUN + .02, .003), RED2)
    g.box((0, (YL + YB) / 2, 0), (2 * XW, YB - YL, ZL - .002), MB); g.box((0, YL + .02, ZL - .16), (2 * XW, .1, .16), RIB); g.done(.008); YE_ = -1.75; c.box((0, (Y0 + YE_) / 2, 0), (2 * CW, Y0 - YE_, .014), RED); c.box((0, YE_ + .06, .0155), (2 * CW - .1, .06, .003), RED2)                                  # the carpet ends in front of the heroes: red stays an accent
    for d in (-1, 1): c.box((d * (CW - .05), (Y0 + YE_) / 2, .014), (.05, Y0 - YE_ - .02, .003), RED2)
    c.box((0, (YL + YB) / 2 - .1, ZL), (2 * CW, YB - YL - .3, .012), RED); c.done(.003)
    # ---- rails: a post with a ball lamp, balusters, sloping handrail
    prof = [(.05, 0), (.05, .05), (.028, .08), (.055, .2), (.05, .3), (.024, .46), (.03, .56), (.05, .6), (.05, .64)]
    for d in (-1, 1):
        x = d * SW; g = S.geo("rail"); g.box((x, Y0 - .16, 0), (.34, .34, 1.02), MB); g.box((x, Y0 - .16, 1.02), (.42, .42, .07), RIB); g.box((x, Y0 - .16, 0), (.42, .42, .14), RIB); g.lathe((x, Y0 - .16, 1.09), [(.09, 0), (.05, .05), (.04, .1), (.1, .14)], RIB, 14)
        for i in range(N): g.lathe((x, Y0 + RUN * (i + .5), RISE * (i + 1)), prof, MB, 10)
        a, b = Vector((x, Y0 + .02, RISE + .64)), Vector((x, YL + .02, ZL + .72)); L = (b - a).length; an = math.degrees(math.atan2(b.z - a.z, b.y - a.y)); g.box((a + b) / 2, (.19, L, .1), RIB, 0, (an, 0), True); g.box((x, YL + .14, ZL), (.3, .3, .92), MB); g.box((x, YL + .14, ZL + .92), (.36, .36, .06), RIB)
        for i in range(5): g.lathe((x + d * (.34 + i * .27), YL + .12, ZL), prof, MB, 10)
        g.box((d * (SW + XW) / 2, YL + .12, ZL + .64), (XW - SW, .19, .1), RIB); g.done(.01); b = S.geo("ball"); on = not (hole and d < 0); b.ball((x, Y0 - .16, 1.36), .135, emit("#bfe2ff", 1.15) if on else glass("#4a63b0", .4), 18); ob = b.done(0); ob.visible_shadow = False
        if on: S.point((x, Y0 - .16, 1.36), "#bfe2ff", 14, .12)
        S.box((d * 2.42, YL - .02, 0), (.72, .1, 1.42), DK); S.box((d * 2.42, YL - .05, 1.42), (.92, .12, .1), RIB)                                                         # door under the landing
    # ---- the board: empty dark glass in a steel frame on two chains
    bx, by, bz, bw, bh = 1.36, 4.4, 2.92, 1.74, .74; g = S.geo("board"); g.box((bx, by, bz - .07), (bw + .16, .12, bh + .14), paint("#33458e", wear=.1)); g.box((bx, by - .062, bz), (bw, .02, bh), screen("#0a2a4e", .3, .03))
    for d in (-1, 1): g.box((bx + d * (bw / 2 + .03), by - .075, bz - .02), (.022, .02, bh + .04), emit("#8fe4ff", 3)); g.box((bx, by - .075, bz + (bh + .02 if d > 0 else -.04)), (bw + .08, .02, .022), emit("#8fe4ff", 3))
    for d in (-1, 1): [g.tube([(bx + d * .62 + math.cos(a) * .022 * (k % 2), by + math.cos(a) * .022 * (1 - k % 2), bz + bh + .1 + k * .06 + math.sin(a) * .036) for a in [q / 8 * math.tau for q in range(9)]], .008, ST, 4) for k in range(44)]
    g.done(.004)
    (u0, v1), (u1, v0) = S.px(bx - bw / 2, by - .07, bz), S.px(bx + bw / 2, by - .07, bz + bh); print("screen px [x, y, w, h]:", [round(q, 1) for q in (u0, v0, u1 - u0, v1 - v0)]); print("windows px:", [[round(q, 1) for q in (*S.px(x - w / 2, YB, WZ + h), *S.px(x + w / 2, YB, WZ))] for x, w, h in WIN])
    # ---- light
    S.moon((-1.9, 9, 6.2) if not hole else (-1.1, 4.4, 6.2), (0, 0, 0), "#b9d4ff", 5.5, 1.2)
    for x, w, h in WIN: S.area((x, YB - .1, WZ + h / 2), (x * .7, 2, .4), (w, h), "#7faaff", 34, 140, gloss=False); S.shaft((x, YB - .1, WZ + h / 2), (w / 2, 0, 0), (0, 0, h / 2), (.2, -1, -.68), 4.2, "#8fb8ff", .035, (2, 3), .15)
    for i in range(8): a = (i + .5) / 8 * math.tau; S.area((RX * .86 * math.cos(a), YC + RY * .86 * math.sin(a), Z0 + .1), (0, YC, Z0 + RZ), (.7, .3), "#86b4ff", 15 if not hole else 9, 150, gloss=False)
    S.area((-.5, -5.0, 2.6), (0, 3, 1.2), (2.2, 1.2), "#8fa4ff", 85, 120, gloss=False); S.ambient("#4c62c8", .1)
    # ---- the airship over the hole
    if hole: ship(S, R, torn, dome, RIB, DM, ST)
    fin = dict(expo=1.35, contrast=1.3, haze="#2f50b8", haze_from=8, haze_len=9, haze_k=.22, fg=None, floor_dark=.5, glow=.5, em_k=.45)
    S.finish(**fin)

def ship(S, R, torn, dome, RIB, DM, ST):
    """belly of the airship seen through the hole, light from its hatch, bent rods and stones"""
    HU = paint("#33428c", vary=.35, wear=.25, dirt=.5, rough=.38); HB = paint("#6478bc", wear=.35, dirt=.4); LT = emit("#8fe8ff", 6)
    c = Vector((-.35, 30, 12.6)); r = Vector((4.3, 17., 4.2)); w0 = math.pi * 1.1; f = lambda a, t: c + Vector((r.x * math.cos(t) * math.sin(a), -r.y * math.sin(t), -r.z * math.cos(t) * math.cos(a)))      # a = round the belly, t = along to the bow
    g = S.geo("hull"); na, nt = 40, 44; V = {(i, j): g.bm.verts.new(f((i / na - .5) * w0, j / nt * 1.5 - .25)) for i in range(na + 1) for j in range(nt + 1)}; [g.bm.faces.new((V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1])) for i in range(na) for j in range(nt)]; g._set(list(V.values()), HU, True); g.done(0)
    g = S.geo("ribs"); dn = Vector((0, 0, -.05))
    for j in range(2, nt, 4): g.tube([f((i / 24 - .5) * w0, j / nt * 1.5 - .25) + dn for i in range(25)], .1, HB, 6)
    for i in (6, 13, 20, 27, 34): g.tube([f((i / na - .5) * w0, j / 30 * 1.5 - .25) + dn for j in range(31)], .22 if i == 20 else .08, HB, 6)
    [g.ball(f((i / na - .5) * w0, j / 44 * 1.5 - .25) + dn * 2, .1, LT, 6) for i in (8.5, 31.5) for j in range(1, 44, 3)]; g.done(0)
    # hatch: where the ray through the middle of the hole meets the hull
    d = 14.; q = lambda d: Vector((-.044 * d, d + CY, S.h + .325 * d))
    while sum(((q(d) - c)[i] / r[i]) ** 2 for i in range(3)) > 1: d += .05
    h = q(d); n = Vector([(h - c)[i] / r[i] ** 2 for i in range(3)]).normalized(); U = Vector((1, 0, 0)); U = (U - n * U.dot(n)).normalized(); W = n.cross(U); g = S.geo("hatch"); P = [h + n * .12 + U * x * 1.0 + W * y * .85 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g.quad(P, emit("#74ccff", .6)); [g.tube([a, b], .13, HB, 6) for a, b in zip(P, P[1:] + P[:1])]; g.done(0)
    # light: on the hull from below, from the hatch down through the hole
    S.area((-4, 14, 3), (0, 20, 9), (4, 4), "#6f9cff", 480, 160, gloss=False); S.area((5, 13, 4), (2, 20, 9), (3, 3), "#7f8cff", 330, 160, gloss=False)
    S.beam((-.42, 7.1, 5.55), (.05, 3.0, .2), .5, 1.25, "#b4e8ff", .3, .8); S.spot((-.35, 6.4, 5.35), (.05, 3.3, .6), "#cfeeff", 1300, 36, .5, .08)
    # torn edge: bent rods; stones on the steps
    E = []; nt, nf = 192, 60
    for i in range(0, nt, 3):
        for j in range(nf - 1):
            a, b = (torn(*dome(i / nt * math.tau, k / nf * math.pi / 2)) for k in (j, j + 1))
            if (a < 1) != (b < 1): E.append((Vector(dome(i / nt * math.tau, (j + (a < 1)) / nf * math.pi / 2, 1.02)), a < 1))
    mid = sum((e for e, _ in E), Vector()) / len(E); g = S.geo("rods"); R.shuffle(E)
    for e, _ in E[:15]: k = R.uniform(.1, .28); t = (mid - e).normalized(); g.tube(smooth([e - t * .1, e + t * k * .6, e + t * k + Vector((R.uniform(-.06, .06), 0, -k * R.uniform(.3, .9)))], 4), .014, ST, 5)
    g.done(0); g = S.geo("stones"); M = [concrete("#8ea4dc", vary=.4), DM]
    for _ in range(80):
        x = R.choice((-1, 1)) * R.uniform(CW + .12, SW - .22); i = R.randrange(N); y = Y0 + RUN * (i + R.uniform(.15, .8)); q = R.choice((.03, .04, .05, .07, .1)); g.rock((x, y, RISE * (i + 1) + q * .45), q, R.choice(M), R, .7)
    for x, y, q in ((-1.12, 1.35, .15), (-.92, 1.1, .08), (-1.42, 1.2, .1), (1.25, 1.3, .12), (1.02, 1.42, .07), (-1.25, .85, .05), (1.4, .95, .06)): g.rock((x, y, q * .5), q, M[0], R, .75)
    for x, y, rz, t in ((-1.15, 2.7, 24, (34, 12)), (1.1, 3.9, -30, (28, -10)), (-1.0, 4.9, 60, (22, 20))): z = RISE * (int((y - Y0) / RUN) + 1); g.box((x, y, z + .02), (.52, .42, .13), RIB, rz, t); g.box((x, y, z + .1), (.34, .26, .1), DM, rz, t)
    g.done(.012)

if __name__ == "__main__":
    for n, h in (("stairs", False), ("stairs_hole", True)):
        if len(sys.argv) < 3 or sys.argv[2] == n: build(n, h)
