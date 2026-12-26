"""heavy_hall: Peng Hai's hall where everything weighs ten times more. Iron lamps hang at the height of a face on tight chains, beams and the floor sag, the punching bag has run down to the floor, an iron ball has sunk into the slabs
order for the engine: sky -> heavy_hall -> heroes
python p_heavy_hall.py [prev|full|post]"""
from lib import *
import bmesh
S = Place("heavy_hall", horizon=200, floor=322, seed=26); R = S.r; XW, YB, H = 2.75, 6.0, 4.5; BXX, BYY, BR = 1.62, 2.75, .6
st = steel("#8fa3d8", .35, .35); ir = rust("#5a70ba", "#46407e", .35); dk = paint("#131a40", wear=.1, dirt=.3, rough=.45); lea = cloth("#4a5ab0", .6, scale=5, dirt=.45); stone = concrete("#6b7cc0", stains=.5, cracks=.75, bump=.6)
sag = lambda x, y: .34 * (1 - math.exp(-((x * .8) ** 2 + ((y - .4) * .62) ** 2) / 2.2)) - .2 * math.exp(-((x - BXX) ** 2 + (y - BYY) ** 2) / .5)      # the floor is a bowl, its lowest point is under the heroes
def smooth_done(g): bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0005); [setattr(f, "smooth", True) for f in g.bm.faces]; return g.done(0)
def chain(g, a, b, mat, L=.13, w=.036, t=.012):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); n = max(1, int((b - a).length / (L * .74))); s = (b - a).length / n; u = d.cross(Vector((0, 1, 0))).normalized(); v = d.cross(u)
    for i in range(n): c = a + d * s * (i + .5); e = u if i % 2 else v; g.tube([c + d * math.cos(q) * L / 2 + e * math.sin(q) * w for q in [k / 14 * math.tau for k in range(15)]], t, mat, 6)
# floor: big slabs, broken and pressed in; every slab lies a little crooked
sl = [concrete(c, stains=.45, cracks=.7, bump=.5, rough=.5) for c in ("#5666b0", "#4d5ca4", "#6272bc")]; g = S.geo("floor"); T_ = .92
for i in range(-4, 5):
    for j in range(-7, 8):
        x0, y0 = i * T_ + (j % 2) * T_ / 2, j * T_ + .1; q = []
        for a, b in ((.012, .012), (T_ - .012, .012), (T_ - .012, T_ - .012), (.012, T_ - .012)): q.append(Vector((x0 + a, y0 + b, sag(x0 + a, y0 + b) + R.uniform(-.012, .012))))
        near = math.hypot(x0 + T_ / 2 - BXX, y0 + T_ / 2 - BYY) < .9
        if near:                                                                   # slab in pieces round the ball
            c = sum(q, Vector()) / 4 + Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), 0)); [g.quad([q[k] + Vector((0, 0, R.uniform(0, .06))), q[(k + 1) % 4] + Vector((0, 0, R.uniform(0, .06))), c + Vector((0, 0, -.07)), c + Vector((.002, .002, -.07))], R.choice(sl)) for k in range(4)]
        else: g.quad(q, R.choice(sl))
g.box((0, 0, -.6), (14, 26, .2), dk); g.done(0)
g = S.geo("cracks")
for k in range(16):
    a = k / 16 * math.tau + R.uniform(-.15, .15); r = BR * 1.0; pts = []
    for _ in range(6): x, y = BXX + math.cos(a) * r, BYY + math.sin(a) * r; pts.append((x, y, sag(x, y) + .012)); a += R.uniform(-.25, .25); r += R.uniform(.12, .3)
    g.tube(pts, [.022, .02, .016, .012, .008, .002], dk, 4)
g.done(0)
# walls of heavy blocks, bulging pillars, sagging beams with cracks
S.wall((-XW, YB), (XW, YB), H, blocks("#6374bc", w=.95, h=.46, bump=.8, stains=.5), t=.3); [S.wall((s * (XW + .1), -7), (s * (XW + .1), YB), H, blocks("#5868b0", w=.95, h=.46, bump=.8, stains=.5), t=.3) for s in (-1, 1)]; S.box((0, 0, H + .3), (7, 14, .1), dk)
g = S.geo("pillars")
for s in (-1, 1):
    for y in (1.35, 5.55): p = [(.3, 0), (.36, .02), (.36, .3), (.27, .36), (.25, .7), (.31, 1.5), (.33, 2.0), (.29, 2.6), (.24, 3.3), (.27, 3.6), (.38, 3.7), (.38, 4.0), (0, 4.0)]; g.lathe((s * (XW - .28), y, .1), p, stone, 20); g.tube([(s * (XW - .28) + math.cos(a) * .335 * (1 if s < 0 else -1), y - .335 * abs(math.sin(a)), 1.75 + .09 * math.sin(a * 5)) for a in [k / 12 * math.pi / 2 for k in range(13)]], .012, dk, 5)
g.done(0); wd = wood("#5464b0", plank=.5, vary=.3, rough=.7, bump=.6); g = S.geo("beams")
for y in (1.35, 3.45, 5.55):
    n = 24; z = lambda x: 3.98 - .42 * math.cos(x / XW * math.pi / 2) ** 1.2 if abs(x) < XW else 3.98
    for i in range(n): x0, x1 = -XW + 2 * XW * i / n, -XW + 2 * XW * (i + 1) / n; a, b = z(x0), z(x1); [g.quad(q, wd) for q in ([(x0, y - .18, a), (x1, y - .18, b), (x1, y - .18, b + .38), (x0, y - .18, a + .38)], [(x0, y - .18, a), (x0, y + .18, a), (x1, y + .18, b), (x1, y - .18, b)])]
    for x in (-.35, .1, .5): g.tube([(x, y - .185, z(x) + .01), (x + .03, y - .185, z(x) + .12), (x - .02, y - .185, z(x) + .2)], [.02, .012, .002], dk, 5)
g.done(0)
# lamps: heavy iron hats, chains tight as strings
def lamp(x, y, z, k=1., power=60, beam=.22):
    g = S.geo("lamp"); zt = 3.98 - .42 * math.cos(x / XW * math.pi / 2) ** 1.2; g.lathe((x, y, z), [(.36 * k, 0), (.37 * k, .02), (.35 * k, .05), (.22 * k, .2 * k), (.12 * k, .3 * k), (.09 * k, .42 * k), (.0, .43 * k)], ir, 26); g.lathe((x, y, z + .004), [(.34 * k, 0), (.2 * k, .17 * k), (0, .2 * k)], paint("#b9cdfa", wear=0, dirt=0, rough=.5), 24); g.ball((x, y, z + .05 * k), .1 * k, emit("#d9ebff", 7), 16)
    chain(g, (x, y, z + .42 * k), (x, y, zt), st, .15 * k, .045 * k, .015 * k); g.done(0); S.spot((x, y, z - .02), (x, y - .04, 0), "#cfe2ff", power, 118, .5, .1).visible_glossy = False; S.beam((x, y, z), (x, y, .05), .33 * k, .95 * k, "#a9c6ff", beam)
lamp(1.42, 1.55, 2.02, 1.15, 420, .12); lamp(.02, 4.3, 2.06, 1.0, 330)
# punching bag that has run down to the floor
g = S.geo("bag"); bx, by = -1.5, 2.9; z0 = sag(bx, by); g.lathe((bx, by, z0), [(0, .0), (.34, .01), (.45, .08), (.47, .2), (.4, .4), (.27, .66), (.19, 1.0), (.155, 1.4), (.15, 1.75), (.12, 1.8), (0, 1.82)], lea, 26); [g.lathe((bx, by, z0), [(r + .006, z), (r + .012, z + .03), (r + .004, z + .06)], dk, 26) for r, z in ((.21, .9), (.16, 1.38), (.43, .3))]; chain(g, (bx, by, z0 + 1.8), (bx, by, 3.7), st, .14, .04, .014); g.done(0)
# iron ball sunk into the floor, a ring and a piece of chain on it
g = S.geo("ball"); bz = sag(BXX, BYY) + .36; g.ball((BXX, BYY, bz), BR, paint("#4a5daa", wear=.3, dirt=.5, rough=.34, metal=.5), 40); g.tube([(BXX - .14 + math.cos(a) * .11, BYY - .26, bz + BR * .97 + math.sin(a) * .11) for a in [k / 18 * math.tau for k in range(19)]], .028, st, 8); g.lathe((BXX - .14, BYY - .26, bz + BR * .82), [(.13, 0), (.12, .05), (.07, .08), (0, .09)], dk, 16); smooth_done(g)
g = S.geo("links"); P = [(BXX - .3, BYY - .5, bz + .3), (BXX - .62, BYY - .62, sag(BXX - .6, BYY - .6) + .1), (BXX - 1.0, BYY - .75, sag(BXX - 1.0, BYY - .75) + .04), (BXX - 1.25, BYY - .55, sag(BXX - 1.2, BYY - .5) + .04)]; [chain(g, a, b, st, .2, .06, .02) for a, b in zip(P, P[1:])]; g.done(0)
S.rubble((BXX - .1, BYY - .62, sag(BXX, BYY - .7)), .75, 26, .11, sl[0], .05)
# rack at the back wall: the bars are bent like bows
g = S.geo("rack")
for x in (-.98, .82): g.box((x, YB - .45, .3), (.1, .1, 1.5), dk)
for k, z in enumerate((.85, 1.3, 1.72)): g.tube([(-1.25 + 2.35 * i / 14, YB - .52, z - .2 * abs(i / 7 - 1) ** 2 + .02) for i in range(15)], .026, st, 8); [g.cyl((x, YB - .52, z - .17), (x + s * .1, YB - .52, z - .185), .24 - .03 * k, ir, seg=22) for x, s in ((-1.13, -1), (.98, 1))]
g.done(.004)
# light
S.area((.2, 3.6, 3.9), (.2, 5.9, 1.4), (3, .4), "#8fa9ff", 170, 140, gloss=False); S.area((-.5, -5.0, 3.0), (0, 1.8, 1.2), (2, 1.2), "#9aa6ff", 62, 120, gloss=False); S.area((-2.2, .4, 2.9), (-1.5, 2.9, .8), (.8, .8), "#b9cfff", 70, 110, gloss=False); S.area((2.4, -.2, 3.0), (1.5, 2.7, .6), (.8, .8), "#b9cfff", 120, 110, gloss=False); S.ambient("#4a5ccc", .2)
if __name__ == "__main__": S.finish(expo=1.45, contrast=1.55, haze="#3a55b8", haze_from=8, haze_len=14, haze_k=.22, fg=None, floor_dark=.4, glow=.5, em_k=.45, spot=[(135, 450, 700, 160, -.45)])
