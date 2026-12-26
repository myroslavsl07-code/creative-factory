"""roof: roof of Li Yao's house on a winter night. Low parapet with snow, tall antennas on the left, exit booth on the right, far below the town and the square with the scoreboard
order for the engine: sky -> roof -> picture on the scoreboard (screen) -> heroes -> roof_fg
python p_roof.py [prev|full|post]"""
from lib import *
from mathutils import Matrix, Vector
from p_square import scoreboard
S = Place("roof", horizon=200, floor=322, seed=28); R = S.r
CAM = Vector((0, -5.46, 1.294)); TILT = 17.5; ROT = Matrix.Translation(CAM) @ Matrix.Rotation(math.radians(TILT), 4, "X") @ Matrix.Translation(-CAM); G = -32.
def rp(x, y, z): v = ROT @ Vector((x, y, z)); return S.px(v.x, v.y, v.z)
# the town is seen from above: it is built level, 32 m below the roof, and then turned round the camera, as if the camera looked down
BX, BY = 5., 98.; old = set(bpy.data.objects); sn = concrete("#dfe9ff", stains=.12, bump=.25, scale=.1, rough=.8); dk = paint("#151d48", wear=0, dirt=.3, rough=.6); lamp = emit("#d6e8ff", 7)
g = S.geo("ground"); g.box((0, 240, G - 1), (900, 700, 1), concrete("#3a4c98", stains=.5, bump=0, scale=.03, rough=.8)); g.box((BX, 78, G), (36, 34, .06), concrete("#b4ccff", stains=.3, bump=0, scale=.06, rough=.6)); g.done(0)
walls = [paint(c, wear=0, dirt=.35, rough=.85) for c in ("#2a3772", "#323f82", "#3a3480", "#263368", "#3b4a92")]; win = paint("#101840", wear=0, dirt=0, rough=.3); lit = [emit("#8fbcff", 1.5), emit("#b9a9ff", 1.1), emit("#d8e8ff", 1.9)]
g = S.geo("town"); boxes = []
def house(x, y, w, d, h):
    g.box((x, y, G), (w, d, h), R.choice(walls)); g.box((x, y, G + h), (w + .5, d + .5, .5), sn); g.box((x + R.uniform(-.25, .25) * w, y + R.uniform(-.2, .2) * d, G + h + .5), (R.uniform(1, 2), R.uniform(1, 2), R.uniform(.8, 1.8)), dk)
    n, m = max(2, int(w / 2.0)), max(2, int((h - 1.4) / 2.5))
    for i in range(n):
        for j in range(m): g.box((x - w / 2 + (i + .5) * w / n, y - d / 2 - .03, G + 1.5 + j * 2.5), (.95, .1, 1.35), R.choice(lit) if R.random() < .3 else win)
y = 60.
while y < 460:
    d = 9 + y * .02; x = -(24 + y * .42) + R.uniform(0, 6)
    while x < 24 + y * .42:
        w = R.uniform(9, 15) * (1 + y / 500); c = x + w / 2; x += w + R.uniform(2.5, 5)
        if y < BY + 10 and abs(c - BX) < 19 + w / 2: continue
        house(c, y, w, d, R.uniform(7, 14) if y < 130 or R.random() < .8 else R.uniform(16, 30))
    y += d + R.uniform(6, 9)
g.done(0); g = S.geo("lamps"); [g.ball((x, yy, G + 6), .3, lamp, 8) for yy in range(64, 96, 6) for x in (BX - 17, BX + 17)]; [g.ball((R.uniform(-150, 150), R.uniform(70, 400), G + 6), .34, lamp, 6) for _ in range(170)]; g.done(0)
W, H, Z, K = 20.5, 12.6, G + 7.6, 2.1; box, title = scoreboard(S, BX, BY, W, H, Z, K, 1.0, em=.6, rnd=random.Random(5), base=G)
g = S.geo("stage"); g.box((BX, BY - 6, G), (17, 5, 1.8), paint("#5468ae", wear=0, dirt=.2, rough=.5)); [g.box((BX + s * 10, BY - 8, G), (1.6, 1.6, 8), dk) for s in (-1, 1)]; [g.box((BX - 7.6 + i * 1.69, BY - 8.6, G + 1.8), (.8, .4, .4), lamp) for i in range(10)]; g.done(0)
for s in (-1, 1): S.beam((BX + s * 13.5, BY - 3, G + 2), (BX + s * 34, BY - 3, G + 62), .6, 4, "#a9ccff", .5)
glow = S.area((BX, BY - 4, G + 18), (BX, BY - 22, G), (18, 10), "#8cc6ff", 9000, 170, gloss=False); town = bpy.data.collections.new("town")
bpy.context.view_layer.update()
for o in set(bpy.data.objects) - old:
    o.matrix_world = ROT @ o.matrix_world
    if o.type == "MESH": town.objects.link(o)
glow.light_linking.receiver_collection = town; near = bpy.data.collections.new("near")
a, b = rp(BX - W / 2, BY - .3 * K, Z + H), rp(BX + W / 2, BY - .3 * K, Z); print("screen:", [round(v, 1) for v in (a[0], a[1], b[0] - a[0], b[1] - a[1])])
# the roof: snow with soft waves, parapet with a snow cap
snow = concrete("#dbe6ff", stains=.1, bump=.35, scale=1.6, rough=.8); g = S.geo("snow"); nx, ny = 60, 44; hs = [[.035 * math.sin(i * .37 + j * .21) + .03 * math.sin(j * .5 - i * .13) + R.uniform(-.004, .004) + (.16 * max(0, (j / ny - .82) / .18) ** 2) for i in range(nx + 1)] for j in range(ny + 1)]
P = lambda i, j: (-3 + 6 * i / nx, -4.6 + 6.65 * j / ny, hs[j][i] - .03)
for i in range(nx):
    for j in range(ny): g.quad([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], snow)
import bmesh; bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0005); [setattr(f, "smooth", True) for f in g.bm.faces]; g.done(0)
br = brick("#4a5aa6", "#3b4a92", "#232d66", bump=.5, stains=.5); g = S.geo("parapet"); g.box((0, 2.2, -.6), (8, .3, 1.0), br); g.box((0, 2.2, .4), (8.2, .44, .07), concrete("#6f80c4", stains=.4, bump=.2)); g.done(.01)
g = S.geo("cap"); n = 70; cap = [(-4 + 8 * i / n, .085 + .03 * math.sin(i * .5) + .02 * math.sin(i * 1.3)) for i in range(n + 1)]
for (x0, h0), (x1, h1) in zip(cap, cap[1:]):
    pr = [(-.24, 0), (-.23, .6), (-.13, 1), (.13, 1), (.23, .6), (.24, 0)]; [g.quad([(x0, 2.2 + a, .46 + h0 * u), (x1, 2.2 + a, .46 + h1 * u), (x1, 2.2 + b, .46 + h1 * v), (x0, 2.2 + b, .46 + h0 * v)], snow) for (a, u), (b, v) in zip(pr, pr[1:])]
bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0005); [setattr(f, "smooth", True) for f in g.bm.faces]; g.done(0)
# antennas: a tall mast with "herringbones", a second one smaller, a dish, guy wires
st = paint("#b9c9f2", wear=.1, dirt=.25, rough=.4); du = paint("#2a3672", wear=.2, dirt=.3, rough=.45)
def yagi(g, x, y, z, L, n, a, k=1.): ca, sa = math.cos(a), math.sin(a); g.tube([(x - ca * L * .5, y - sa * L * .5, z), (x + ca * L * .5, y + sa * L * .5, z)], .02 * k, st, 6); [g.tube([(x + ca * L * t, y + sa * L * t, z - w), (x + ca * L * t, y + sa * L * t, z + w)], .0125 * k, st, 6) for t, w in ((-.48 + .96 * i / (n - 1), .3 * k * (1 - .6 * i / (n - 1))) for i in range(n))]
g = S.geo("mast"); g.tube([(-1.32, 1.5, 0), (-1.32, 1.5, 3.55)], .032, st, 10); g.box((-1.32, 1.5, 0), (.34, .34, .16), du); yagi(g, -1.24, 1.5, 3.3, 1.35, 8, .5); yagi(g, -1.32, 1.5, 2.72, 1.0, 6, -.35); g.tube([(-1.62, 1.5, 2.2), (-1.02, 1.5, 2.2)], .012, st, 6); [g.tube([(-1.62 + .15 * i, 1.5, 2.05), (-1.62 + .15 * i, 1.5, 2.35)], .008, st, 6) for i in range(5)]
for x, y in ((-2.6, 1.9), (-.62, 2.1), (-1.5, .2)): g.tube([(-1.32, 1.5, 2.45), (x, y, .45 if y > 1 else .02)], .005, st, 5)
g.tube([(-2.05, 1.9, 0), (-2.05, 1.9, 2.5)], .025, st, 8); yagi(g, -2.0, 1.9, 2.4, .9, 6, .2); g.done(0)
g = S.geo("dish"); g.lathe((0, 0, 0), [(.0, .0), (.12, .012), (.22, .045), (.3, .09), (.31, .1), (.3, .102), (.21, .06), (.11, .026), (0, .014)], paint("#aebfee", wear=.1, dirt=.35, rough=.5), 28); g.cyl((0, 0, .02), (0, 0, .28), .008, st); g.ball((0, 0, .29), .026, du, 10); g.done(0, loc=(-1.32, 1.38, 1.5), tilt=(-60, 0))
# exit booth on the right with a metal door, a lamp over it; vent pipes
wl = plaster("#5262ac", under="#7f8cc4", cracks=.2, peel=.15, stains=.5, bricks=True); g = S.geo("booth"); g.box((2.35, 1.35, 0), (1.5, 1.6, 2.25), wl); g.box((2.32, 1.32, 2.25), (1.75, 1.85, .09), du); g.box((2.32, 1.32, 2.34), (1.7, 1.8, .13), sn); g.done(.02)
g = S.geo("vents"); g.tube([(.98, 1.75, 0), (.98, 1.75, .62)], .07, st, 14); g.lathe((.98, 1.75, .62), [(.0, .16), (.08, .13), (.14, .04), (.145, .0), (.0, .01)], du, 18); g.lathe((.98, 1.75, .7), [(.0, .12), (.07, .1), (.12, .03), (.0, .03)], sn, 18); g.done(0)
S.cable((-1.32, 1.5, 3.0), (4.5, 6, 5.6), .5, .012, du, 24) if False else None
g = S.geo("wires"); [g.tube(hang(p, q, s, 22), .009, du, 5) for p, q, s in (((-1.32, 1.5, 3.45), (2.0, 1.2, 2.5), .5), ((-1.32, 1.5, 3.1), (-4.5, 5, 3.4), .4))]; g.done(0)
S.lamp((1.52, 1.1, 2.06), .02, "#a9d4ff", 26, 120, .25, .07, "#2a3672", to=(1.1, .5, 0), glow=5) if False else None
g = S.geo("bulkhead"); g.box((1.57, 1.0, 1.93), (.06, .16, .1), du); g.ball((1.52, 1.0, 1.98), .055, emit("#cfe6ff", 6), 14); g.done(0); S.point((1.36, .9, 1.9), "#bcdcff", 3.5, .08)
# light: moon from behind on the left, glow of the town from below, a soft cold fill
S.moon((-.6, 3.2, 3.2), (0, 0, 0), "#c3d6ff", 1.35, 1.2); S.area((0, 7, 1.2), (0, 0, .6), (9, 2.4), "#6f9cff", 90, 170, gloss=False); S.area((-.6, -5.0, 3.0), (0, .4, .6), (2, 1.2), "#8f9cff", 12, 120, gloss=False); S.ambient("#4256c8", .22)
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.split(".")[0] in ("mast", "dish", "wires", "vents", "booth", "bulkhead", "parapet", "cap"): near.objects.link(o)
w = S.area((-2.6, -2.6, 3.4), (-.6, 1.6, 1.9), (1.6, 1.6), "#cfe0ff", 46, 150, gloss=False); w.light_linking.receiver_collection = near
h = 1.72; print("shadow of a head of the hero in the middle:", [round(v, 1) for v in S.px(h * .6 / 3.2, -h, 0)[:2]], "k", round(5.46 / (5.46 - h), 2)); print("edge:", [round(v, 1) for v in S.px(0, 2.2, .55)[:2]], "scale", round(5.46 / 7.66, 3))
if __name__ == "__main__": S.finish(expo=1.2, contrast=1.45, haze="#3a5cc8", haze_from=90, haze_len=330, haze_k=.7, fg=None, floor_dark=.4, glow=.55, em_k=.6, spot=[(135, 425, 420, 135, -.75)])
