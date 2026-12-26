"""heart_room: the round room "Heart". A museum inside Li Yao: all the walls are hung with pictures in frames, the frames are empty (the engine draws the pictures), a ring of light under the dome, an arch on the left
order for the engine: sky -> heart_room -> pictures (frames, quads) -> heroes
python p_heart_room.py [prev|full|post]"""
from lib import *
import bmesh, json
S = Place("heart_room", horizon=200, floor=322, seed=32); R = S.r
CX, CY, RR, H = 0., .7, 2.7, 4.05
wall = plaster("#4349a4", under="#5a69b4", cracks=.04, peel=0, stains=.16, bump=.1, bricks=False); low = paint("#2a3478", wear=.05, dirt=.2, rough=.35); trim = paint("#7d8fdc", wear=.06, dirt=.2, rough=.35); fr = [paint(c, wear=.08, dirt=.2, rough=.3) for c in ("#9fb0ee", "#7f90dc", "#b9c6f6")]; dk = paint("#141a42", wear=0, dirt=.1, rough=.3); canvas = paint("#101640", wear=0, dirt=0, rough=.55)
flo = concrete("#4a59ac", stains=.35, bump=0, cracks=.3, rough=.13); inlay = concrete("#a9baf0", stains=.2, bump=0, cracks=.3, rough=.13); dark = concrete("#1c2560", stains=.2, bump=0, rough=.13); st = steel("#b9c6ea", .2, .15); glow = emit("#d6e8ff", 5)
P = lambda t, r, z: (CX + r * math.sin(t), CY + r * math.cos(t), z)
def ring(g, r0, z0, r1, z1, mat, a0=-math.pi, a1=math.pi, n=120, skip=None):
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        if not (skip and skip[0] < (a + b) / 2 < skip[1]): g.quad([P(a, r0, z0), P(b, r0, z0), P(b, r1, z1), P(a, r1, z1)], mat)
def done(g, sm=True):
    bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0005)
    if sm: [setattr(f, "smooth", True) for f in g.bm.faces]
    return g.done(0)
A0, A1, AH = -.86, -.52, 1.62   # arch on the left: angles and the height where the round top begins
g = S.geo("wall"); n = 240
for i in range(n):
    a, b = -math.pi + 2 * math.pi * i / n, -math.pi + 2 * math.pi * (i + 1) / n; m = (a + b) / 2; z = 0.
    if abs(m) > 1.95: continue
    if A0 < m < A1: t = (m - (A0 + A1) / 2) / ((A1 - A0) / 2); z = AH + RR * (A1 - A0) / 2 * math.sqrt(max(0, 1 - t * t))
    if z < 1.0: g.quad([P(a, RR, z), P(b, RR, z), P(b, RR, 1.0), P(a, RR, 1.0)], low); z = 1.0
    g.quad([P(a, RR, z), P(b, RR, z), P(b, RR, H), P(a, RR, H)], wall)
done(g, False)
# plinth, rail, cornice with a hidden light, dome with ribs
g = S.geo("trim"); sk = (A0 - .03, A1 + .03)
for prof in ([(0, .0), (.05, .0), (.05, .16), (.02, .2), (0, .2)], [(0, .96), (.045, .98), (.045, 1.03), (0, 1.06)]): [ring(g, RR - a, z0, RR - b, z1, trim, -1.95, 1.95, 240, skip=sk) for (a, z0), (b, z1) in zip(prof, prof[1:])]
prof = [(0, H - .3), (.05, H - .28), (.05, H - .2), (.16, H - .1), (.2, H - .1), (.2, H - .02)]; [ring(g, RR - a, z0, RR - b, z1, trim, -1.95, 1.95, 160) for (a, z0), (b, z1) in zip(prof, prof[1:])]; done(g, False)
g = S.geo("cove"); ring(g, RR - .16, H, RR - .06, H, emit("#d6e8ff", 7), -1.95, 1.95, 160); done(g)
g = S.geo("dome"); K = 16; prof = [(RR - .02) * math.cos(i / K * math.pi / 2 * .97) for i in range(K + 1)]; zz = [H + .02 + 1.5 * math.sin(i / K * math.pi / 2) for i in range(K + 1)]; [ring(g, prof[i], zz[i], prof[i + 1], zz[i + 1], wall, n=120) for i in range(K)]; done(g)
g = S.geo("ribs")
for k in range(20): a = (k + .5) * math.pi / 10; g.tube([P(a, prof[i] - .02, zz[i]) for i in range(K)], .03, trim, 6)
g.done(0)
# arch: casing and a dark blue passage behind it
g = S.geo("arch"); am, ah = (A0 + A1) / 2, RR * (A1 - A0) / 2; pts = [P(A0, RR, z * AH / 6) for z in range(7)] + [P(am - (A1 - A0) / 2 * math.cos(t * math.pi / 16), RR, AH + ah * math.sin(t * math.pi / 16)) for t in range(1, 16)] + [P(A1, RR, AH - z * AH / 6) for z in range(7)]; g.tube(pts, .055, trim, 10); g.tube([P(math.atan2(x - CX, y - CY), RR + .02, z) for x, y, z in pts], .09, fr[1], 10); done(g)
g = S.geo("passage"); ring(g, RR + 1.3, 0, RR + 1.3, 3, emit("#3a62d8", .5), am - .5, am + .5, 12); [g.quad([P(a, RR, 0), P(a, RR + 1.3, 0), P(a, RR + 1.3, 3), P(a, RR, 3)], low) for a in (A0 - .02, A1 + .02)]; g.done(0)
# floor: dark stone with light rings, a compass star of thin rays
g = S.geo("floor"); rr = [(0, 1.02, dark), (1.02, 1.08, inlay), (1.08, 1.6, flo), (1.6, 1.64, inlay), (1.64, 2.3, dark), (2.3, 2.36, inlay), (2.36, 7.5, flo)]; [ring(g, a, 0, b, 0, m, n=120) for a, b, m in rr]; done(g, False)
g = S.geo("rays"); [g.quad([P(a - .008, 1.64, .002), P(a + .008, 1.64, .002), P(a + .006, 2.3, .002), P(a - .006, 2.3, .002)], inlay) for a in [k * math.pi / 12 for k in range(24)]]; g.done(0)
# frames: given in pixels (middle u, v, width, height), hung on the round wall flat, each with its own little lamp
quads = []; rects = []
def frame(u, v, w, h, mat, b=.055, lamp=True, crest=False):
    dx, dz = (u - 135) / 514.7, (200 - v) / 514.7; Y0 = -5.46; A = dx * dx + 1; B = 2 * (dx * -CX + (Y0 - CY)); C = CX * CX + (Y0 - CY) ** 2 - RR * RR; t = (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A); x, y, z = dx * t, Y0 + t, 1.294 + dz * t; a = math.atan2(x - CX, y - CY); k = t / 514.7; W, Hh = w * k / math.cos(a) / 1.0, h * k; D = .075 + (W * W / 8 / RR)
    g = S.geo("frame"); th = .05
    for s in (-1, 1): g.box((s * (W / 2 + b / 2), 0, -Hh / 2 - b), (b, th, Hh + 2 * b), mat); g.box((0, 0, s * (Hh / 2 + b / 2) - b / 2), (W, th, b), mat); g.box((s * (W / 2 + b * .86), -.02, -Hh / 2 - b), (b * .34, th, Hh + 2 * b), fr[2]); g.box((0, -.02, s * (Hh / 2 + b * .86) - b * .17), (W + b * 1.4, th, b * .34), fr[2])
    g.box((0, .012, -Hh / 2), (W, .02, Hh), canvas)
    if crest: g.lathe((0, 0, 0), [(.0, .0)], mat, 4) if False else None; g.ball((0, -.02, Hh / 2 + b * 1.5), b * 1.5, fr[2], 16, .8); [g.ball((s * b * 2.4, -.02, Hh / 2 + b * 1.15), b * .95, mat, 14, .8) for s in (-1, 1)]; [g.box((s * (W / 2 + b * .5), -.03, q * (Hh / 2 + b * .5) - b * .85), (b * 1.7, th, b * 1.7), fr[2]) for s in (-1, 1) for q in (-1, 1)]
    if lamp: top = Hh / 2 + b * (1.4 if not crest else 3.0); L = min(.34, W * .5); [g.cyl((s * L * .3, .02, top + .02), (s * L * .3, -.17, top + .1), .008, st) for s in (-1, 1)]; g.cyl((-L / 2, -.17, top + .1), (L / 2, -.17, top + .1), .026, st); g.cyl((-L / 2 + .02, -.18, top + .085), (L / 2 - .02, -.18, top + .085), .019, emit("#e2f0ff", 7))
    loc = (x - D * math.sin(a), y - D * math.cos(a), z); g.done(.004, loc=loc, rot=-math.degrees(a)); ca, sa = math.cos(-a), math.sin(-a)
    q = [S.px(loc[0] + ca * X, loc[1] + sa * X, loc[2] + Z)[:2] for X, Z in ((-W / 2, Hh / 2), (W / 2, Hh / 2), (W / 2, -Hh / 2), (-W / 2, -Hh / 2))]; quads.append([round(c, 1) for p in q for c in p]); x0, x1, y0, y1 = q[0][0], q[1][0], max(q[0][1], q[1][1]), min(q[2][1], q[3][1]); rects.append([round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)])
    if lamp: N = (math.sin(a), math.cos(a)); S.area((loc[0] - .3 * N[0], loc[1] - .3 * N[1], z + Hh / 2 + .3), (loc[0] + .05 * N[0], loc[1] + .05 * N[1], z - Hh * .1), (W * .8, .05), "#cfe2ff", 26 * W * Hh + 6, 130, gloss=False)
frame(204, 95, 70, 74, fr[0], .075, crest=True)      # the biggest, over the right hero
frame(119, 82, 48, 50, fr[1]); frame(135, 156, 34, 36, fr[0]); frame(67, 92, 32, 40, fr[0]); frame(24, 88, 25, 46, fr[1]); frame(256, 100, 16, 34, fr[1], .045)
frame(230, 176, 22, 26, fr[0], .04, False); frame(80, 146, 20, 22, fr[1], .04, False); frame(77, 188, 24, 22, fr[0], .04, False); frame(178, 164, 20, 24, fr[1], .04, False); frame(256, 160, 12, 18, fr[0], .035, False)
print("frames:", json.dumps(rects)); print("quads:", json.dumps(quads))
# posts with a cord before the pictures: a museum at once
g = S.geo("posts"); pp = [P(a, 2.05, 0) for a in (.06, .42, .8, 1.2)]
for x, y, z in pp: g.lathe((x, y, 0), [(.13, 0), (.13, .02), (.1, .035), (.03, .05), (.022, .08), (.022, .84), (.04, .86), (.045, .9), (.03, .94), (0, .95)], st, 18)
for a, b in zip(pp, pp[1:]): g.tube(hang((a[0], a[1], .86), (b[0], b[1], .86), .16, 16), .022, cloth("#6a4fd0", .2, dirt=.1), 10)
g.done(0)
# light: glow of the cove from above, a soft pool in the middle, a cold fill
S.area((0, .6, H + .9), (0, .5, 0), (2.6, 2.6), "#a9c2ff", 190, 130, gloss=False); sp = S.spot((0, -.6, H + .8), (0, .2, 0), "#cfe0ff", 420, 36, .8, .2); sp.visible_glossy = False; S.area((-.4, -5.0, 3.0), (0, 1.0, 1.2), (2, 1.2), "#a9a4ff", 40, 130, gloss=False); pt = S.point((P(am, RR + .5, 1.6)), "#5f8cff", 30, .1); pt.visible_glossy = False; S.ambient("#4a50c8", .4)
if __name__ == "__main__": S.finish(expo=1.4, contrast=1.55, haze_k=0, fg=None, floor_dark=.45, glow=.45, em_k=.4, spot=[(135, 440, 420, 150, -.6)])
