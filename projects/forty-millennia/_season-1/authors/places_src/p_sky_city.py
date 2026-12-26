"""sky_city: day sky over the crooked roofs, the scarlet shuttle falls and pulls out just above the washing lines
4 pictures: sky_city (far town in haze, the sky is transparent) | sky_city_fg (near roofs, washing on ropes: slide it up from below and the roofs rush at us)
            sky_city_dive, sky_city_fly (the shuttle alone, nose down / level flight, transparent: move and shake them freely)
python p_sky_city.py [prev|full|post] [sky_city|fg|dive|fly]"""
from lib import *
from lib import _mulhex
import shutil
WHAT = sys.argv[2] if len(sys.argv) > 2 else None
SUN = ((-3.0, -2.2, 3.4), (0, 0, 0), "#f4f8ff", 3.6, 1.0)

def far_town():
    S = Place("sky_city", horizon=200, floor=322, seed=230); R = S.r; G = -6.4
    wl = [paint(c, wear=0, dirt=.45, rough=.85) for c in ("#6d83c8", "#5a6cb2", "#8b9ddc", "#7a74c2", "#9db2e6", "#566aa6")]; rf = [paint(c, wear=.1, dirt=.4, rough=.6) for c in ("#4a5aa0", "#8ea6e4", "#655fae", "#b6c8f2", "#3f4c8c")]; win = paint("#1e2a62", wear=0, dirt=.2, rough=.25); lit = paint("#cfe4ff", wear=0, dirt=.1, rough=.4); st = steel("#a9bbe4", .3, .4)
    S.floor(paint("#4a5a9c", wear=0, dirt=.5), (-60, 60), (2, 190), G); g = S.geo("town"); w2 = S.geo("windows"); y = 5.2
    while y < 125:
        hw = .262 * (y + 5.46) + 2.5; x = -hw - R.uniform(0, 1.5); k = 1 + y * .012
        while x < hw:
            w = R.uniform(1.1, 2.5) * k; d = R.uniform(1.2, 2.0) * k; h = R.uniform(1.3, 3.1) + (R.random() < .1) * 1.4; h = min(h, 2.6) if y < 9 else h; cx, m, r = x + w / 2, R.choice(wl), R.choice(rf); a = R.uniform(-7, 7) if y < 40 else 0
            g.box((cx, y + d / 2, G), (w, d, h), m, a)
            if R.random() < .5:                                                  # pitched roof with eaves
                e, p = .1 * k, R.uniform(.35, .75) * k; z = G + h; X0, X1, Y0, Y1 = cx - w / 2 - e, cx + w / 2 + e, y - e, y + d + e; ym = (Y0 + Y1) / 2
                if R.random() < .6: g.quad([(X0, Y0, z), (X1, Y0, z), (X1, ym, z + p), (X0, ym, z + p)], r); g.quad([(X0, ym, z + p), (X1, ym, z + p), (X1, Y1, z), (X0, Y1, z)], r); [g.quad([(X, Y0, z), (X, ym, z + p), (X, ym, z + p), (X, Y1, z)], m) for X in (X0 + e, X1 - e)]
                else: g.quad([(X0, Y0, z), (cx, Y0, z + p), (cx, Y1, z + p), (X0, Y1, z)], r); g.quad([(cx, Y0, z + p), (X1, Y0, z), (X1, Y1, z), (cx, Y1, z + p)], r); g.quad([(X0 + e, Y0 + e, z), (X1 - e, Y0 + e, z), (cx, Y0 + e, z + p * .9), (cx, Y0 + e, z + p * .9)], m)
            else: g.box((cx, y + d / 2, G + h), (w + .1 * k, d + .1 * k, .09 * k), r, a); (y < 40) and [g.box((cx + R.uniform(-.35, .35) * w, y + R.uniform(.2, .8) * d, G + h + .08 * k), (R.uniform(.15, .4) * k, .25 * k, R.uniform(.15, .4) * k), R.choice(wl + [st]), R.uniform(0, 40)) for _ in range(R.randint(0, 3))]
            if y < 34:
                if R.random() < .6: q = cx + R.uniform(-.3, .3) * w; g.box((q, y + d * .6, G + h), (.16 * k, .16 * k, R.uniform(.5, .95) * k), m); g.box((q, y + d * .6, G + h + .9 * k), (.2 * k, .2 * k, .05 * k), r)
                if R.random() < .35: q = cx + R.uniform(-.35, .35) * w; H = R.uniform(.7, 1.3) * k; g.cyl((q, y + d * .4, G + h), (q, y + d * .4, G + h + H), .013 * k, st, seg=6); [g.cyl((q - .16 * k, y + d * .4, G + h + H - j * .12 * k), (q + .16 * k, y + d * .4, G + h + H - j * .12 * k), .01 * k, st, seg=6) for j in range(3)]
                if R.random() < .14: q = cx + R.uniform(-.2, .2) * w; g.cyl((q, y + d * .5, G + h + .3 * k), (q, y + d * .5, G + h + .85 * k), .26 * k, R.choice(rf), seg=14); g.cyl((q, y + d * .5, G + h + .85 * k), (q, y + d * .5, G + h + 1.02 * k), .28 * k, R.choice(rf), .02, seg=14); [g.cyl((q + u * .18 * k, y + d * .5 + v * .18 * k, G + h), (q + u * .18 * k, y + d * .5 + v * .18 * k, G + h + .32 * k), .02 * k, st, seg=6) for u in (-1, 1) for v in (-1, 1)]
            if y < 62:
                nx = max(2, int(w / (.42 * k))); nz = int(h / (.55 * k)); c, s = math.cos(rad(a)), math.sin(rad(a))
                for i in range(nx):
                    for j in range(nz):
                        if R.random() < .82: px, pz = (i + .5) / nx * w - w / 2, G + h - .32 * k - j * .55 * k; ly = -d / 2 - .012; P = lambda u, v: (cx + (px + u) * c - ly * s, y + d / 2 + (px + u) * s + ly * c, pz + v); f = .1 * k; w2.quad([P(-f, -f * 1.4), P(f, -f * 1.4), P(f, f * 1.4), P(-f, f * 1.4)], lit if R.random() < .1 else win)
            x += w + R.uniform(.12, .6) * k
        y += R.uniform(2.0, 2.6) * k
    # white towers of the rich districts in the haze: the one big thing, on the right
    tw = [paint(c, wear=0, dirt=.1, rough=.5) for c in ("#dbe8ff", "#b9ccf6", "#93abe8")]
    for x, w, z, yy in ((9.5, 2.4, 3.6, 92), (13.5, 3.0, 9.6, 100), (17.4, 2.2, 6.0, 90), (20.5, 3.2, 7.6, 104), (24.6, 2.6, 4.4, 96), (28, 3, 5.4, 110), (-19.5, 2.4, 2.4, 108), (-23.6, 2.8, 3.6, 112), (5.6, 2, 1.6, 104)):
        m = R.choice(tw); g.box((x, yy, G), (w, w, z - G), m); g.box((x, yy, z), (w * .6, w * .6, .9), m); g.cyl((x, yy, z + .9), (x, yy, z + 3.4), .09, m, .02, seg=6); [w2.quad([(x - w * .4, yy - w / 2 - .02, q), (x + w * .4, yy - w / 2 - .02, q), (x + w * .4, yy - w / 2 - .02, q + .35), (x - w * .4, yy - w / 2 - .02, q + .35)], win) for q in [z - 1 - .95 * j for j in range(9)]]
    g.done(0); w2.done(0)
    S.moon(*SUN); S.area((30, 20, 20), (0, 30, -4), (20, 20), "#7f9cff", 9000, gloss=False); S.ambient("#8fb0f4", .55)
    S.finish(expo=1.1, contrast=1.35, sat=1.2, edge=.32, haze="#cfe2ff", haze_from=9, haze_len=80, haze_k=.88, fg=None, floor_dark=.4, glow=0, vig=.1, em_k=0)

def garment(g, parts, at, mat, wind=.3, n=5, rnd=random):
    """a wet thing on a rope: parts = quads [(u, v) x4] in metres from the peg line, v goes down; the wind lifts the lower edge to the right"""
    x0, y0, z0 = at; ph = rnd.uniform(0, 6)
    def P(u, v): return (x0 + u + wind * v * v * 1.1, y0 + .05 * math.sin(u * 9 + v * 6 + ph) * (.3 + v) - wind * .25 * v, z0 - v * (1 - wind * .25 * v) + .012 * math.sin(u * 13 + ph))
    for a, b, c, d in parts:
        q = lambda i, j: tuple((a[k] * (1 - i) + b[k] * i) * (1 - j) + (d[k] * (1 - i) + c[k] * i) * j for k in (0, 1))
        for i in range(n):
            for j in range(n): g.quad([P(*q(i / n, (j + 1) / n)), P(*q((i + 1) / n, (j + 1) / n)), P(*q((i + 1) / n, j / n)), P(*q(i / n, j / n))], mat[(i + j * 0) % len(mat)] if isinstance(mat, (list, tuple)) else mat)
SHIRT = [[(-.21, 0), (.21, 0), (.2, .52), (-.2, .52)], [(-.36, .2), (-.21, .0), (-.2, .17), (-.29, .3)], [(.21, .0), (.36, .2), (.29, .3), (.2, .17)]]; PANTS = [[(-.17, 0), (.17, 0), (.18, .2), (-.18, .2)], [(-.18, .2), (-.01, .2), (-.05, .66), (-.17, .66)], [(.01, .2), (.18, .2), (.17, .66), (.05, .66)]]; SHORTS = [[(-.16, 0), (.16, 0), (.18, .14), (-.18, .14)], [(-.18, .14), (-.01, .14), (-.03, .27), (-.2, .27)], [(.01, .14), (.18, .14), (.2, .27), (.03, .27)]]
SOCK = [[(-.05, 0), (.05, 0), (.05, .2), (-.05, .2)], [(-.05, .2), (.05, .2), (.13, .28), (-.04, .3)]]; TOWEL = lambda w, h: [[(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]]

def near_roofs():
    S = Place("sky_city_fg", horizon=200, floor=322, seed=231); R = S.r; st = steel("#a9bbe4", .3, .4); br = brick("#5564a8", bump=.6, stains=.5); dk = paint("#2a356e", wear=.1, dirt=.4, rough=.6)
    def metal(x0, x1, ya, za, yb, zb, col, step=.115):                               # ribbed iron roof between two horizontal edges
        m = paint(col, wear=.25, dirt=.5, rough=.45); m2 = paint(_mulhex(col, .78), wear=.25, dirt=.5, rough=.45); g = S.geo("roof"); n = int((x1 - x0) / step); d = Vector((0, yb - ya, zb - za)); L = d.length; a = math.degrees(math.atan2(zb - za, yb - ya))
        g.quad([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], m2); [g.box((x0 + (i + .5) * step, (ya + yb) / 2, (za + zb) / 2), (step * .42, L, .035), m if i % 5 else m2, 0, (a, 0), mid=True) for i in range(n)]; [g.box((x0 + R.uniform(.1, .9) * (x1 - x0), ya + (yb - ya) * k, za + (zb - za) * k + .03), (R.uniform(.25, .45), .4, .015), m2, R.uniform(-8, 8), (a, 0)) for k in (.3, .62)]; g.done(.004)
    # left house: ridge, chimney, bent antenna
    metal(-2.6, -.62, -.7, -1.35, .75, -.52, "#7f95da"); S.box((-1.6, .78, -.54), (2.0, .1, .07), dk, bevel=.02); S.box((-1.6, -.66, -2.6), (1.9, .1, 1.24), plaster("#5a6ab4"), bevel=0); S.box((-1.02, .5, -1.0), (.3, .3, 1.02), br, bevel=.008); S.box((-1.02, .5, .02), (.38, .38, .07), dk, bevel=.01); [S.cyl((-1.02 + d, .5, .09), (-1.02 + d, .5, .2), .05, st) for d in (-.08, .09)]
    g = S.geo("antenna"); g.cyl((-1.36, .62, -.7), (-1.33, .62, .62), .014, st); [g.cyl((-1.34 - w, .62, z), (-1.34 + w, .62, z + .02), .009, st, seg=6) for w, z in ((.26, .55), (.21, .45), (.17, .35), (.12, .25))]; g.done(0)
    # right house: flat roof, water tank on legs, stove pipe
    fl = concrete("#6a7cc0", stains=.5); S.box((1.75, 1.0, -2.6), (2.0, 2.6, 1.62), plaster("#6f82ca"), bevel=.01); S.box((1.75, 1.0, -.99), (2.08, 2.7, .07), fl, bevel=.015); [S.box((1.12 + i * .42, -.31, -1.62), (.24, .04, .34), dk, bevel=.005) for i in range(3)]
    g = S.geo("tank"); tm = paint("#93a9e8", wear=.3, dirt=.4, rough=.4); c = Vector((1.22, .95, -.36)); g.cyl(c, c + Vector((0, 0, .66)), .34, tm, seg=22); g.lathe(c + Vector((0, 0, .66)), [(.37, 0), (.36, .03), (.06, .2), (.02, .24)], dk, 22); [g.cyl(c + Vector((0, 0, z)), c + Vector((0, 0, z + .03)), .35, dk, seg=22) for z in (.06, .33, .6)]; [g.cyl(c + Vector((u * .25, v * .25, -.6)), c + Vector((u * .22, v * .22, .02)), .025, st) for u in (-1, 1) for v in (-1, 1)]; g.done(.004)
    g = S.geo("pipe"); g.cyl((1.02, .1, -.95), (1.02, .1, -.3), .045, st); g.lathe((1.02, .1, -.3), [(.05, 0), (.1, .02), (.02, .1)], dk, 12); g.done(0)
    # low roofs of the yard
    metal(-1.6, 1.4, -.9, -2.35, .9, -1.72, "#6373be"); metal(-.75, 1.2, .8, -1.76, 1.9, -1.36, "#8478cc"); S.box((.2, 2.0, -4), (2.4, .1, 2.6), dk, bevel=0); S.box((-.1, 1.0, -4), (3.4, .1, 2.2), dk, bevel=0); S.box((0, -.75, -4), (3.4, .1, 1.62), dk, bevel=0)
    # washing: two ropes between the houses, wind to the right
    wt = cloth("#e6eeff", .15, dirt=.05); bl = cloth("#7fa0f0", .15, dirt=.05); vi = cloth("#9a86ea", .15, dirt=.05); nv = cloth("#3a4a98", .15, dirt=.05); rd = cloth("#d42a56", .1, dirt=.05); ic = cloth("#a9d8f6", .15, dirt=.05); g = S.geo("rope"); w = S.geo("washing")
    A, B = (-1.02, .32, -.36), (1.02, .1, -.42); r1 = hang(A, B, .13, 20); g.tube(r1, .008, wt, 6); A2, B2 = (-1.7, -.95, -.74), (1.9, -.95, -.62); r2 = hang(A2, B2, .16, 24); g.tube(r2, .009, wt, 6)
    def on(r, x): return min(r, key=lambda p: abs(p.x - x))
    for x, parts, m, wd in ((-.72, SHIRT, wt, .34), (-.27, PANTS, bl, .3), (.03, SOCK, vi, .5), (.17, SOCK, vi, .5), (.45, TOWEL(.34, .46), ic, .36), (.8, SHORTS, rd, .4)): p = on(r1, x); garment(w, parts, (x, p.y - .012, p.z), m, wd, rnd=R)
    for x, parts, m, wd in ((-1.05, TOWEL(.6, .62), wt, .3), (-.38, SHIRT, nv, .3), (.12, PANTS, wt, .28), (.55, SHIRT, bl, .3), (1.05, TOWEL(.5, .6), vi, .3)): p = on(r2, x); garment(w, parts, (x, p.y - .012, p.z), m, wd, rnd=R)
    for r, xs in ((r1, (-.88, -.57, -.4, -.14, .03, .17, .3, .6, .68, .92)), (r2, (-1.3, -.8, -.55, -.2, -.02, .26, .4, .72, .84, 1.26))): [g.box((x, on(r, x).y - .02, on(r, x).z - .035), (.018, .03, .06), dk) for x in xs]
    import bmesh; bmesh.ops.remove_doubles(w.bm, verts=list(w.bm.verts), dist=.0006); [setattr(f, "smooth", True) for f in w.bm.faces]; g.done(0); w.done(0)
    S.moon(*SUN); S.area((4, -3, 2), (0, 0, -1), (3, 3), "#7f9cff", 160, gloss=False); S.ambient("#8fb0f4", .5); S.finish(expo=1.0, contrast=1.35, haze_k=0, fg=None, floor_dark=.4, glow=0, vig=0, em_k=0); rename("sky_city_fg", "sky_city")

def rename(a, b):
    """the near roofs are the usual layer _fg of the place"""
    f = HERE + "/bg/" + a + "_2x.webp"
    if os.path.exists(f): shutil.move(f, HERE + "/bg/" + b + "_2x_fg.webp")
    f = HERE + "/bg/" + a + "_em.webp"; os.path.exists(f) and os.remove(f)

def ship(name, pitch, yaw, roll, jets, at=(0, 7.4, .28)):
    """the shuttle from outside: glass bubble with scarlet ribs, two engines on short wings, T-tail. Matches p_shuttle.py"""
    S = Place(name, horizon=200, floor=322, seed=5); red = paint("#d0264f", wear=.04, dirt=.12, rough=.26); red2 = paint("#8f1f48", wear=.05, dirt=.15, rough=.35); wt = paint("#e2eafc", wear=.04, dirt=.1, rough=.3); dk = paint("#202a5c", wear=.1, dirt=.2, rough=.4); gl = paint("#9cc8fa", wear=0, dirt=0, rough=.04); st = steel("#a9bbe4", .2, .1); ob = []
    def loft(g, ST, mat, n=26, half=None):                                         # ST = (x, half width, up, down, z of the axis)
        rings = [[(x, w * math.cos(k / n * math.tau), z + (u if math.sin(k / n * math.tau) > 0 else dn) * math.sin(k / n * math.tau)) for k in range(n)] for x, w, u, dn, z in ST]
        V = [[g.bm.verts.new(p) for p in r] for r in rings]
        for A, B in zip(V, V[1:]): [g.bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k])) for k in range(n)]
        g._set([v for r in V for v in r], mat, True)
        if half: i = len(g.mats); g.mats.append(half); [setattr(f, "material_index", i) for r in V for v in r for f in v.link_faces if f.calc_center_median().z < -.17]
    g = S.geo("hull"); loft(g, [(-2.72, .05, .06, .04, .34), (-2.6, .17, .17, .12, .32), (-2.1, .36, .34, .28, .2), (-1.3, .66, .5, .45, .06), (-.4, .84, .54, .56, 0), (.5, .88, .5, .56, 0), (1.3, .78, .4, .5, -.04), (1.9, .56, .26, .36, -.1), (2.24, .3, .13, .19, -.14), (2.36, .04, .02, .03, -.15)], red, half=wt); ob.append(g.done(0))
    g = S.geo("canopy"); loft(g, [(-.42, .1, .3, .02, .36), (-.3, .42, .55, .02, .36), (0, .6, .74, .02, .34), (.5, .68, .8, .02, .3), (1.0, .64, .68, .02, .24), (1.45, .5, .44, .02, .16), (1.78, .26, .2, .02, .08), (1.9, .05, .04, .02, .04)], gl); ob.append(g.done(0)); g = S.geo("ribs")
    for x, w, u, z in ((0., .61, .75, .34), (.95, .655, .71, .245)): g.tube([(x, w * math.cos(rad(a)), z + u * math.sin(rad(a))) for a in range(0, 181, 9)], .036, red, 8); g.tube([(x + .045, w * math.cos(rad(a)), z + u * math.sin(rad(a))) for a in range(0, 181, 9)], .014, wt, 6)
    g.tube(smooth([(-.36, 0, .78), (0, 0, 1.09), (.5, 0, 1.11), (1.0, 0, .93), (1.45, 0, .61), (1.8, 0, .27)]), .024, red, 8); g.tube([(x, sy * w, z) for sy in (1,) for x, w, z in ((-.35, .42, .38), (0, .62, .36), (.5, .7, .31), (1.0, .66, .25), (1.45, .52, .17), (1.8, .26, .08))], .03, red2, 8); g.tube([(x, -w, z) for x, w, z in ((-.35, .42, .38), (0, .62, .36), (.5, .7, .31), (1.0, .66, .25), (1.45, .52, .17), (1.8, .26, .08))], .03, red2, 8); ob.append(g.done(0))
    g = S.geo("tail")                                                              # fin with a white stripe, T on the top
    def slab(P, t, m): [g.quad([(x, sy * t, z) for x, z in (P if sy < 0 else P[::-1])], m) for sy in (-1, 1)]; [g.quad([(a[0], -t, a[1]), (b[0], -t, b[1]), (b[0], t, b[1]), (a[0], t, a[1])], m) for a, b in zip(P, P[1:] + P[:1])]
    slab([(-2.62, .34), (-1.35, .46), (-2.2, 1.76), (-2.82, 1.76)], .05, red); slab([(-2.68, .84), (-1.68, .9), (-1.86, 1.2), (-2.73, 1.18)], .054, wt)
    for sy in (-1, 1): g.quad([(-2.1, 0, 1.8), (-2.55, sy * 1.12, 1.74), (-2.98, sy * 1.12, 1.74), (-2.95, 0, 1.8)][::sy], red); g.quad([(-2.1, 0, 1.72), (-2.55, sy * 1.12, 1.69), (-2.98, sy * 1.12, 1.69), (-2.95, 0, 1.72)][::-sy], red2); g.quad([(-2.1, 0, 1.72), (-2.55, sy * 1.12, 1.69), (-2.55, sy * 1.12, 1.74), (-2.1, 0, 1.8)][::sy], wt); g.box((-2.77, sy * 1.12, 1.66), (.5, .05, .14), wt)
    ob.append(g.done(0)); g = S.geo("wings")
    for sy in (-1, 1):
        for z, m in ((.06, red), (-.04, red2)): g.quad([(.35, sy * .7, z), (-.02, sy * 1.42, z), (-.86, sy * 1.42, z), (-1.05, sy * .6, z)][::sy if z > 0 else -sy], m)
        g.quad([(.35, sy * .7, -.04), (-.02, sy * 1.42, -.04), (-.02, sy * 1.42, .06), (.35, sy * .7, .06)][::sy], wt); y = sy * 1.56
        g.cyl((-1.12, y, 0), (.22, y, 0), .27, red, .25, seg=22); g.cyl((.22, y, 0), (.3, y, 0), .265, wt, .24, seg=22); g.cyl((.3, y, 0), (.31, y, 0), .19, dk, .19, seg=18); g.cyl((-1.12, y, 0), (-1.42, y, 0), .25, st, .19, seg=22); g.cyl((-1.421, y, 0), (-1.43, y, 0), .155, emit("#dff6ff", 7) if jets else dk, seg=18); g.cyl((-.52, y, 0), (-.4, y, 0), .278, wt, seg=22)
        if jets: g.lathe((0, 0, 0), [(.001, 0), (.002, .001)], dk, 4); [g.cyl((-1.43, y, 0), (-1.43 - L, y, 0), r, emit(c, p), .012, seg=16) for L, r, c, p in ((1.25, .15, "#2f86ff", 1.5), (.75, .085, "#bfe6ff", 5))]
        [g.cyl((x, sy * .42, -.5), (x, sy * .56, -.78), .025, st) for x in (-.5, .7)]; g.tube(smooth([(-1.1, sy * .56, -.76), (-.6, sy * .56, -.79), (.8, sy * .56, -.79), (1.12, sy * .56, -.68)]), .035, dk, 8)
    ob.append(g.done(0)); M = Matrix.Translation(at) @ Euler((0, rad(pitch), 0)).to_matrix().to_4x4() @ Euler((0, 0, rad(yaw))).to_matrix().to_4x4() @ Euler((rad(roll), 0, 0)).to_matrix().to_4x4()
    for o in ob: o.matrix_world = M
    S.moon(*SUN); S.area((4, 3, -2), (0, 7.4, 0), (4, 4), "#8fb4ff", 420, gloss=False); S.area((-2, 0, 4), (0, 7.4, .6), (3, 2), "#e2efff", 300); S.ambient("#8fb0f4", .5); S.finish(expo=1.0, contrast=1.35, haze_k=0, fg=None, glow=.35 if jets else .05, vig=0, em_k=1. if jets else 0)
    if not jets: f = HERE + "/bg/" + name + "_em.webp"; os.path.exists(f) and os.remove(f)

if __name__ == "__main__":
    if WHAT in (None, "sky_city"): far_town()
    if WHAT in (None, "fg"): near_roofs()
    if WHAT in (None, "dive"): ship("sky_city_dive", 58, -30, 14, False, (0, 8.2, .3))
    if WHAT in (None, "fly"): ship("sky_city_fly", -6, -24, 6, True, (.32, 8.9, .2))
