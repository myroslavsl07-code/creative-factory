"""warehouse: Sun Biao's store. Tall racks full of iron on both sides, one big lamp, cracked concrete floor, a roller gate at the end"""
from lib import *
S = Place("warehouse", horizon=200, floor=322, seed=14); R = S.r
XL, XR, YB, H = -2.75, 2.75, 6.6, 4.7
WL = blocks("#4a5a92", w=.8, h=.4, stains=.6); FR = paint("#2f4486", wear=.6, dirt=.5); FR2 = paint("#26376f", wear=.5, dirt=.5); DK = paint("#141c3a", wear=.3); ST, ST2, ST3 = steel("#a4b8e0", .3, .45), steel("#7f95c6", .36, .55), steel("#c9d8f6", .22, .3); RU, RU2 = rust("#5a6a9e", "#5a2a52", .55), rust("#4a5688", "#4a2450", .7); BM = wood("#434f7e", plank=0, vary=.4)
S.shell((XL, XR), YB, H, wall=WL, floor=concrete("#3d4a78", stains=.55, cracks=.95, rough=.5), ceil=concrete("#2c3864", cracks=.4), holes={"back": [(-.15, 3.35, 3.3, .72)]})
S.box((0, YB - .02, 0), (5.6, .06, .9), paint("#33478a", wear=.6), bevel=0); S.box((0, YB - .03, .9), (5.6, .07, .05), paint("#8fa8dc", wear=.4))
# a strip of windows over the gate, gate of corrugated steel
for i in range(4): S.window((-.15 - 1.65 + .4125 + i * .825, YB + .05, 3.35), .82, .72, bars=(2, 1), mat=paint("#223060"), glow="#a4c4ff", power=.85, sill=False)
g = S.geo("gate"); GX, GW, GH = -.15, 2.7, 2.75; m = paint("#4a63a8", wear=.6, dirt=.6, rough=.4, metal=.35)
for i in range(22): z = .06 + i * (GH - .06) / 22; g.box((GX, YB - .1, z), (GW, .05 + .025 * (i % 2), (GH - .06) / 22 - .006), m)
for x in (-1, 1): g.box((GX + x * (GW / 2 + .06), YB - .12, 0), (.14, .18, GH + .1), FR2)
g.box((GX, YB - .2, GH + .02), (GW + .5, .36, .36), FR2); g.box((GX, YB - .16, .34), (.34, .05, .05), DK); g.done(.006)
for y in (1.4, 3.9, 6.0): S.box((0, y, H - .34), (5.6, .22, .3), FR2, bevel=.01)
S.pipe([(-2.7, 4.8, 3.95), (2.7, 4.8, 3.95)], .07, RU)

# ---- iron things (local coordinates, base at z)
def gear(g, x, y, z, r, m, t=.07, n=12, flat=False):
    M = Matrix.Translation((x, y, z if flat else z + r * 1.14)) @ (Matrix() if flat else Euler((rad(90), 0, 0)).to_matrix().to_4x4())
    def P(p): return M @ Vector(p)
    g.cyl(P((0, 0, 0)), P((0, 0, t)), r, m, seg=28); g.cyl(P((0, 0, t)), P((0, 0, t + .012)), r * .72, DK, seg=24); g.cyl(P((0, 0, t)), P((0, 0, t + .03)), r * .34, m, seg=16); g.cyl(P((0, 0, t + .03)), P((0, 0, t + .036)), r * .16, DK, seg=12)
    for i in range(4): a = i / 4 * math.tau + .4; g.tube([P((math.cos(a) * r * .3, math.sin(a) * r * .3, t + .008)), P((math.cos(a) * r * .75, math.sin(a) * r * .75, t + .008))], r * .09, m, 6)
    for i in range(n):
        a = i / n * math.tau; c = P((math.cos(a) * r * 1.05, math.sin(a) * r * 1.05, t / 2)); e = Matrix.Translation(c) @ M.to_3x3().to_4x4() @ Euler((0, 0, a)).to_matrix().to_4x4() @ Matrix.Diagonal((r * .22, r * .24, t * .96, 1)); g._set(bmesh.ops.create_cube(g.bm, size=1, matrix=e)["verts"], m)
def helmet(g, x, y, z, s, m): g.lathe((x, y, z), [(s * .9, 0), (s, .25 * s), (s * .98, .8 * s), (s * .8, 1.3 * s), (s * .4, 1.62 * s), (.01, 1.7 * s)], m, 18); g.box((x, y - s * .93, z + .55 * s), (s * 1.3, .05, s * .22), DK); g.box((x, y, z + 1.45 * s), (.03, s * 1.7, s * .34), m)
def spring(g, x, y, z, r, h, m, n=5): g.tube([(x + math.cos(a) * r, y + math.sin(a) * r, z + .02 + h * k / (n * 10)) for k, a in enumerate([i / 10 * math.tau for i in range(n * 10 + 1)])], r * .2, m, 6)
def plates(g, x, y, z, w, h, m):
    for i in range(4): g.box((x + i * .045 - .06, y + .02, z), (.03, w, h * (1 - .07 * i)), m, 0, (0, 9 + i * 2))
def shield(g, x, y, z, w, h, m): g.box((x, y, z), (w, .035, h), m, 0, (-12, 0)); [g.ball((x + a * w * .4, y - .035 + (z + b * h) * 0 + .02 * b * 6, z + b * h), .018, DK, 6) for a in (-1, 1) for b in (.12, .85)]
def pipes(g, x, y, z, r, m, rows=3):
    for j in range(rows):
        for i in range(rows + 1 - j): c = (x + (i - (rows - j) / 2) * r * 2.05, z + r + j * r * 1.75); g.cyl((c[0], y - .2, c[1]), (c[0], y + .2, c[1]), r, m, seg=12); g.cyl((c[0], y - .205, c[1]), (c[0], y - .2, c[1]), r * .72, DK, seg=10)
def ingots(g, x, y, z, m):
    for j in range(3):
        for i in range(3 - j): g.box((x + (i - (2 - j) / 2) * .17, y, z + j * .085), (.155, .34, .08), m, 0)
def anvil(g, x, y, z, s, m): g.box((x, y, z), (.34 * s, .26 * s, .08 * s), m); g.box((x, y, z + .08 * s), (.18 * s, .16 * s, .14 * s), m); g.box((x, y, z + .21 * s), (.44 * s, .2 * s, .12 * s), m); g.cyl((x - .2 * s, y, z + .275 * s), (x - .42 * s, y, z + .3 * s), .055 * s, m, .012 * s, 10)
def rack(at, w, h, shelves, rot=0, d=.62):
    """shelves: bottom to top, each a list of (kind, x -.5...5, size, material)"""
    g = S.geo("rack"); n = len(shelves)
    for x in (-1, 1):
        for y in (-1, 1): g.box((x * (w / 2 - .035), y * (d / 2 - .035), 0), (.075, .075, h), FR)
        [g.tube([(x * (w / 2 - .035), -d / 2 + .04, z0), (x * (w / 2 - .035), d / 2 - .04, z0 + .5)], .014, FR, 5) for z0 in (.4, 1.2, 2.0)]
    for i, L in enumerate(shelves):
        z = .16 + i * (h - .2) / n; g.box((0, 0, z), (w, d, .035), BM); g.box((0, -d / 2 + .02, z - .06), (w, .035, .085), FR); z += .036
        for kind, x, s, mt in L:
            x *= w
            if kind == "gear": gear(g, x, -.08, z, s, mt)
            elif kind == "helmet": helmet(g, x, 0, z, s, mt)
            elif kind == "spring": spring(g, x, 0, z, s, s * 3.6, mt)
            elif kind == "plates": plates(g, x, 0, z, .4, s, mt)
            elif kind == "shield": shield(g, x, -.05, z, s, s * 1.15, mt)
            elif kind == "pipes": pipes(g, x, 0, z, s, mt)
            elif kind == "ingots": ingots(g, x, 0, z, mt)
            elif kind == "anvil": anvil(g, x, 0, z, s, mt)
            elif kind == "box": g.box((x, 0, z), (s, .4, s * .72), mt, R.uniform(-6, 6)); g.box((x, -.21, z + s * .3), (s * .4, .012, s * .16), DK)
            elif kind == "drum": g.lathe((x, 0, z), [(s, 0), (s, .1), (s * 1.06, .12), (s, .14), (s, .32), (s * 1.06, .34), (s, .36), (s, .46)], mt, 18)
    return g.done(.006, at, rot)
rack((1.93, 2.55, 0), 1.7, 3.5, [[("anvil", -.27, 1.15, ST2), ("drum", .22, .2, RU)], [("gear", -.25, .25, ST), ("gear", .12, .19, RU), ("box", .4, .3, FR2)], [("helmet", -.33, .16, ST3), ("helmet", -.08, .16, ST), ("shield", .27, .46, ST2)], [("pipes", -.22, .07, ST2), ("spring", .16, .1, ST3), ("ingots", .4, 1, ST)], [("gear", -.2, .24, RU2), ("box", .22, .38, RU)]], -7)
rack((-1.95, 3.3, 0), 1.7, 3.5, [[("drum", -.25, .22, RU2), ("ingots", .18, 1, ST2)], [("pipes", -.24, .075, ST2), ("gear", .2, .25, ST)], [("plates", -.3, .5, ST2), ("shield", 0, .44, RU), ("helmet", .32, .16, ST3)], [("box", -.24, .36, RU), ("gear", .2, .22, RU2)], [("spring", -.2, .11, ST), ("drum", .24, .2, RU)]], 8)
rack((2.35, 4.9, 0), 1.5, 3.5, [[("box", -.2, .4, RU), ("drum", .2, .2, ST2)], [("gear", -.2, .24, ST2), ("box", .25, .36, RU2)], [("ingots", -.2, 1, ST2), ("gear", .2, .22, RU)], [("box", -.1, .44, RU2)], [("drum", -.2, .2, RU)]], -10); rack((-2.4, 5.4, 0), 1.4, 3.5, [[("box", 0, .4, RU)], [("drum", -.2, .22, ST2)], [("gear", .1, .26, RU)], [("box", 0, .4, RU2)], []], 10)

# ---- work table of the storekeeper at the left: vice, ledger, kettle; swords in a drum
S.table((-1.52, 1.72, 0), (1.05, .6, .82), 6, mat=wood("#4d5b90", plank=.16, vary=.4), legs=FR2, t=.06, leg=.09); g = S.geo("vice"); g.box((0, 0, 0), (.2, .16, .07), ST2); g.box((-.07, 0, .07), (.07, .15, .15), ST); g.box((.07, 0, .07), (.07, .15, .15), ST); g.cyl((.1, 0, .13), (.26, 0, .13), .018, ST3, seg=8); g.cyl((.25, -.08, .13), (.25, .08, .13), .012, ST3, seg=6); g.box((-.38, -.04, 0), (.3, .22, .05), paint("#6b7fc0", wear=.1), 12); g.box((-.38, -.04, .05), (.28, .2, .006), paint("#cfdcf8", wear=0), 12); g.done(.006, (-1.35, 1.72, .825), 4)
S.barrel((-.9, 2.85, 0), .2, .6, RU); g = S.geo("blades")
for i in range(6): a = i / 6 * math.tau; x, y = math.cos(a) * .1, math.sin(a) * .08; g.box((x, y, .35), (.055, .014, .62), ST3, R.uniform(-30, 30), (math.sin(a) * 9, math.cos(a) * 9)); g.cyl((x * 1.9, y * 1.9, .98), (x * 2.5, y * 2.5, 1.2), .02, DK, seg=6); g.box((x * 1.85, y * 1.85, .96), (.15, .035, .025), ST2, R.uniform(-30, 30))
g.done(.003, (-.9, 2.85, 0))
# chain with a hook from the beam
g = S.geo("chain"); [g.tube([(.92 + (math.cos(a) * .03 if k % 2 else 0), 3.3 + (0 if k % 2 else math.cos(a) * .03), 4.4 - k * .085 + math.sin(a) * .055) for a in [i / 8 * math.tau for i in range(9)]], .012, ST2, 5) for k in range(21)]; g.tube([(.92 + math.cos(rad(a)) * .1, 3.3, 2.46 + math.sin(rad(a)) * .1) for a in range(90, -181, -30)], .022, ST, 7); g.box((.92, 3.3, 2.55), (.12, .09, .13), FR); g.done(0)

# ---- the lamp and the cracked floor
def crater(cx, cy, n, L, seed):
    r = random.Random(seed); g = S.geo("cracks"); m = paint("#070b1e", wear=0, dirt=0, rough=1.)
    for i in range(n):
        a = i / n * math.tau + r.uniform(-.2, .2); p = Vector((cx + math.cos(a) * .07, cy + math.sin(a) * .05, .004)); l = L * r.uniform(.55, 1.15); k = 7; w = .034; P = [p]
        for j in range(k): a += r.uniform(-.42, .42); p = p + Vector((math.cos(a), math.sin(a) * .85, 0)) * l / k; P.append(p)
        for j in range(k): A, B = P[j], P[j + 1]; d = (B - A).normalized(); q = Vector((-d.y, d.x, 0)); w0, w1 = w * (1 - j / k), w * (1 - (j + 1) / k) + .002; g.quad([A - q * w0, A + q * w0, B + q * w1, B - q * w1], m)
        if r.random() < .7: j = r.randrange(2, 5); b = a + r.choice((-.9, .9)); A = P[j]; B = A + Vector((math.cos(b), math.sin(b) * .85, 0)) * l * .3; q = Vector((-math.sin(b), math.cos(b), 0)); g.quad([A - q * .014, A + q * .014, B + q * .002, B - q * .002], m)
    g.done(0); s = S.geo("slabs"); c = concrete("#6272a2", vary=.3)
    for i in range(n + 3): a = r.uniform(0, math.tau); q = L * r.uniform(.08, .32); s.box((cx + math.cos(a) * q, cy + math.sin(a) * q * .85, -.02), (r.uniform(.1, .24), r.uniform(.08, .2), .05), c, r.uniform(0, 180), (r.uniform(-9, 9), r.uniform(-9, 9)))
    s.done(.004)
crater(.18, 1.25, 11, 1.35, 5); crater(-.95, .35, 8, .8, 9); crater(1.0, -.55, 8, .75, 12); S.rubble((.35, 1.5, 0), .5, 16, .05, concrete("#6272a2", vary=.35), heap=0)
LP = S.lamp((-.05, 1.9, H), 1.55, "#d2ecff", 760, 104, .11, r=.34, glow=26); g = S.geo("tube"); g.ball(LP - Vector((0, 0, .06)), .1, emit("#e4f6ff", 24), 14, .8); g.done(0).visible_shadow = False; S.spot((-.05, .9, 3.2), (2.0, 2.5, 1.5), "#d6eaff", 420, 84, .8, .15); S.spot((-.05, .9, 3.2), (-1.9, 3.1, 1.5), "#d6eaff", 420, 84, .8, .15); S.area((-.1, 5.3, 4.2), (-.15, YB, 1.2), (2.4, .2), "#b9d2ff", 90, 130, gloss=False)
# ---- near the camera
g = S.geo("nearjunk"); gear(g, 0, 0, 0, .3, RU2, .1, 12, True); gear(g, .1, .08, .11, .2, ST2, .07, 10, True); g.done(.004, (.62, -2.42, 0)); g = S.geo("nearchain"); [g.tube([(-.72 + k * .05 + math.cos(a) * .035, -2.35 + math.sin(k * .7) * .12 + (0 if k % 2 else math.sin(a) * .022), .02 + (math.sin(a) * .02 if k % 2 else 0)) for a in [i / 8 * math.tau for i in range(9)]], .009, ST2, 5) for k in range(15)]; g.done(0); S.crate((-.78, -2.85, 0), .46, 18, h=.36); S.planks((1.0, .75, 0), 3, .9, 65, BM)
# ---- light
for i in range(4): x = -.15 - 1.65 + .4125 + i * .825; S.shaft((x, YB - .05, 3.7), (.38, 0, 0), (0, 0, .33), (.16, -.75, -.62), 4.6, "#9fc0ff", .035)
S.moon((-1.6, YB + 7, 9.2), (0, 1.5, 0), "#cfe0ff", 4, .9); S.area((-.6, -5.4, 3.0), (0, 2.6, 1), (2, 1.2), "#9fb2ff", 56, 120, gloss=False); S.area((1.0, -1.6, 3.4), (2.0, 2.6, 1.4), (1.6, .5), "#d9eaff", 46, 110); S.area((-1.0, -1.6, 3.4), (-1.9, 3.2, 1.4), (1.6, .5), "#d9eaff", 46, 110); S.area((2.5, .4, 3.8), (1.6, 3, 1), (.6, 1.4), "#7f6cff", 16, 120, gloss=False); S.ambient("#4c62c8", .2)
print("lamp px", S.px(*LP))
S.finish(expo=1.75, contrast=1.55, haze="#3552bc", haze_from=7.2, haze_len=7, haze_k=.24, fg=4.0, floor_dark=.62, glow=.45, em_k=.45)
