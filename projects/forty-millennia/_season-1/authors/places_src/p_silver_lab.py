"""silver_lab: white laboratory with a glass bath full of liquid silver, tubes, a round surgical lamp over it, a tall flask with silver on the left
order for the engine: sky -> silver_lab -> the one in the bath (he is cut off at the row bath.y by the next layer) -> silver_lab_mid (front of the bath and the floor before it) -> heroes
python p_silver_lab.py [prev|full|post]"""
from lib import *
import bmesh
S = Place("silver_lab", horizon=200, floor=322, seed=27); R = S.r; XW, YB, H = 2.75, 4.7, 3.45; TX, TY, TA, TB = .42, 1.15, 1.08, .5; Z0, ZL, ZT = .2, .74, .84
wh = tiles("#a9baee", .3, w=.3, grout="#6478c4", gap=.008, rough=.12, vary=.12, dirt=.15); pn = paint("#c3d0f8", wear=.02, dirt=.12, rough=.3); st = steel("#c9d6f6", .18, .1); dk = paint("#1a2354", wear=.05, dirt=.2, rough=.3); md = paint("#5f72c0", wear=.05, dirt=.2, rough=.3); rub = paint("#2a3678", wear=0, dirt=.2, rough=.5); blue = emit("#5fb0ff", 2.6)
def smooth_done(g, **k): bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0004); [setattr(f, "smooth", True) for f in g.bm.faces]; return g.done(0, **k)
@material
def quicksilver(waves=1.):
    """liquid metal: a mirror with long lazy waves"""
    t = T("quicksilver", "#e6eeff"); p = t.obj(); q = t.vm("MULTIPLY", p, (1., 1., .55)); h = t.add(t.noise(q, 2.1 * waves, 2, .35, 1.0), t.mul(t.noise(q, 5 * waves, 2, .4, .6), .2)); return t.out("#d3deff", .12, metal=.72, normal=t.n("Bump", Strength=.9, Distance=.09, Height=h))
qs = quicksilver(); qs2 = quicksilver(1.7)
# room: white tiles, light panels in the ceiling, dark glossy floor
S.floor(tiles("#4a5cb0", .6, grout="#1a2356", gap=.01, rough=.2, vary=.15, dirt=.2), (-4, 4), (-7, YB + .3)); S.wall((-XW, YB), (XW, YB), H, wh); [S.wall((s * XW, -7), (s * XW, YB), H, wh) for s in (-1, 1)]; S.box((0, -.6, H), (2 * XW + .4, 12, .1), pn, bevel=0)
S.box((0, YB - .07, 0), (2 * XW, .05, .14), md); S.box((0, YB - .08, 1.06), (2 * XW, .04, .07), md); [S.box((s * (XW - .08), -.6, 1.06), (.04, 10.4, .07), md) for s in (-1, 1)]
g = S.geo("panels")
for x in (-1.3, 1.3):
    for y in (.9, 3.2): g.box((x, y, H - .03), (1.5, .75, .03), emit("#a9c9ff", 1.15)); g.box((x, y, H - .02), (1.62, .87, .02), md)
g.done(0); [S.area((x, y, H - .08), (x, y, 0), (1.5, .75), "#dfeaff", 62, 160, gloss=True) for x in (-1.3, 1.3) for y in (.9, 3.2)]
# bath: a long tank with round ends, glass walls between steel hoops; the silver stands behind the glass
def ell(n=64, k=1.):
    """points of a stadium: straight sides, round ends"""
    L = TA - TB; pts = []
    for i in range(n): a = i / n * math.tau; c, s_ = math.cos(a), math.sin(a); pts.append(((L if c >= 0 else -L) + c * TB * k, s_ * TB * k))
    return pts
def band(g, k0, z0, k1, z1, mat, n=64): p, q = ell(n, k0), ell(n, k1); [g.quad([(TX + p[i][0], TY + p[i][1], z0), (TX + p[(i + 1) % n][0], TY + p[(i + 1) % n][1], z0), (TX + q[(i + 1) % n][0], TY + q[(i + 1) % n][1], z1), (TX + q[i][0], TY + q[i][1], z1)], mat) for i in range(n)]
g = S.geo("silver"); band(g, .93, Z0, .93, ZL, qs); smooth_done(g); g = S.geo("surface"); nx, ny = 46, 14
for i in range(nx):
    for j in range(ny):
        P = lambda a, b: (lambda u, v: (TX + (TA - TB) * u + TB * .95 * u * math.sqrt(max(0, 1 - v * v)) , TY + TB * .95 * v, ZL + .012 * math.sin(u * 9 + v * 4) + .01 * math.sin(v * 7 - u * 5)))(a / nx * 2 - 1, b / ny * 2 - 1); g.quad([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], qs2)
smooth_done(g)
g = S.geo("hoops")
for z0, z1, k in ((.0, .1, 1.16), (.1, Z0, 1.08), (Z0 - .02, Z0 + .06, 1.1), (ZT - .04, ZT + .02, 1.09)): band(g, k, z0, k, z1, st if z0 > .15 else dk); band(g, k, z1, .9, z1, st if z0 > .15 else dk)
g.done(0); g = S.geo("ribs"); pp = ell(64, 1.03); [g.box((TX + pp[i][0], TY + pp[i][1], Z0), (.045, .045, ZT - Z0), st) for i in (0, 8, 24, 32, 40, 56)]; [g.box((TX + x, TY - TB * 1.03, Z0), (.045, .045, ZT - Z0), st) for x in (-.28, .28)]; [g.box((TX + x, TY + TB * 1.03, Z0), (.045, .045, ZT - Z0), st) for x in (-.28, .28)]; g.done(.004)
# tall flask with silver on the left: steel caps, glass, bubbles
CX, CY, CR = -1.72, 2.7, .36; g = S.geo("flask"); g.lathe((CX, CY, 0), [(.5, 0), (.5, .12), (.46, .18), (.46, .46), (.42, .5), (.36, .5)], st, 32); g.lathe((CX, CY, 2.55), [(.36, 0), (.42, 0), (.46, .04), (.46, .28), (.34, .42), (.16, .48), (.16, .8), (0, .8)], st, 32); g.lathe((CX, CY, .5), [(CR - .03, 0), (CR - .03, 1.55), (0, 1.56)], qs, 32)
[g.box((CX + math.cos(a) * .44, CY + math.sin(a) * .44, .46), (.035, .035, 2.12), st) for a in [k * math.pi / 3 + .3 for k in range(6)]]; g.done(.004); g = S.geo("gas"); g.lathe((CX, CY, 2.07), [(CR - .04, 0), (CR - .04, .48), (0, .48)], emit("#4f9fff", .75), 28); g.done(0); g = S.geo("flaskglass"); g.lathe((CX, CY, .5), [(CR + .01, 0), (CR + .01, 2.06)], glass("#cfe2ff", .93, .06, .03), 32); smooth_done(g)
# tubes: from the flask to the bath, a tap with a falling stream of silver, bundles to the ceiling
g = S.geo("tubes"); g.tube(smooth([(CX + .3, CY - .3, .32), (CX + .62, CY - .75, .1), (-1.1, 1.5, .06), (-.95, 1.1, .14), (TX - TA - .02, TY - .05, .3)]), .055, rub, 12); g.tube(smooth([(CX + .34, CY - .22, .34), (CX + .8, CY - .4, .1), (-.9, 1.9, .06), (-.8, 1.45, .2), (TX - TA + .02, TY + .16, .34)]), .04, blue, 10)
tp = (TX - TA + .5, TY + .2); g.tube(smooth([(CX + .1, CY, 3.02), (CX + .3, CY - .1, 3.2), (-1.0, 2.1, 3.12), (tp[0] - .1, tp[1] + .4, 2.6), (tp[0], tp[1] + .1, 2.2), (tp[0], tp[1], 1.86)]), .055, st, 12); g.cyl((tp[0], tp[1], 1.74), (tp[0], tp[1], 1.92), .085, md, seg=18); g.cyl((tp[0], tp[1], 1.71), (tp[0], tp[1], 1.75), .1, st, seg=18); g.tube([(tp[0], tp[1], 1.74), (tp[0] + .004, tp[1], 1.4), (tp[0] - .004, tp[1], 1.0), (tp[0], tp[1], ZL - .02)], [.05, .03, .036, .075], qs2, 12)
for k, x in enumerate((1.62, 1.78, 1.94)): g.tube(smooth([(x, YB - .1, 3.4), (x, YB - .14, 2.2), (x + .02, YB - .3, 1.4), (x - .2 + .05 * k, 2.6, .5), (TX + TA + .06 - .1 * k, TY + .3 + .05 * k, .3)]), .036, (rub, blue, st)[k], 10)
g.done(0)
# surgical lamp over the bath
g = S.geo("lamp"); LX, LY, LZ = TX + .25, TY + .1, 2.42; g.lathe((0, 0, 0), [(.0, .2), (.2, .19), (.5, .1), (.56, .02), (.54, -.02), (.5, .0), (0, .02)], pn, 36); [g.cyl((math.cos(a) * r, math.sin(a) * r, -.02), (math.cos(a) * r, math.sin(a) * r, .02), .105, emit("#eef6ff", 6), seg=18) for a, r in [(0, 0)] + [(k * math.pi / 3, .33) for k in range(6)]]; g.done(0, (LX, LY, LZ), tilt=(-13, 8)); g = S.geo("arm"); g.tube([(LX, LY, LZ + .16), (LX + .1, LY + .1, LZ + .42), (LX + .5, LY + .5, LZ + .52), (LX + .62, LY + .6, H)], .04, st, 12); g.ball((LX + .1, LY + .1, LZ + .42), .07, st, 12); g.done(0)
S.spot((LX, LY, LZ - .06), (TX, TY, .6), "#e6f0ff", 210, 84, .7, .3).visible_glossy = False; S.beam((LX, LY, LZ - .02), (TX + .02, TY, ZL), .5, .95, "#cfe2ff", .16)
# monitor and cabinet on the back wall
SX0, SX1, SZ0, SZ1 = -1.44, -.48, 1.66, 2.44; S.box(((SX0 + SX1) / 2, YB - .16, SZ0 - .06), (SX1 - SX0 + .12, .1, SZ1 - SZ0 + .12), dk, bevel=.02); g = S.geo("screen"); y = YB - .22; g.quad([(SX0, y, SZ0), (SX1, y, SZ0), (SX1, y, SZ1), (SX0, y, SZ1)], screen("#0d3f66", .3, lines=.03, cells=.16)); g.done(0); a, b = S.px(SX0, y, SZ1), S.px(SX1, y, SZ0); scr = [round(v, 1) for v in (a[0], a[1], b[0] - a[0], b[1] - a[1])]
g = S.geo("cab"); g.box((2.25, YB - .3, 0), (.85, .5, 1.02), pn); [g.box((2.25 + s * .2, YB - .56, .1), (.36, .02, .84), wh if False else md) for s in (-1, 1)]; g.box((2.25, YB - .3, 1.02), (.95, .6, .04), st)
for x, h, r in ((1.95, .3, .07), (2.16, .2, .1), (2.4, .36, .06)): g.lathe((x, YB - .35, 1.06), [(r, 0), (r, h * .6), (r * .35, h * .8), (r * .35, h), (0, h)], glass("#a9ccff", .5, .1, .05), 16); g.lathe((x, YB - .35, 1.065), [(r * .9, 0), (r * .9, h * .35), (0, h * .35)], blue, 16)
g.done(.004)
metal = bpy.data.collections.new("metal"); [metal.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and any(m and m.name.startswith("quicksilver") for m in o.data.materials)]
for at, sz, pw in (((-2.2, -4.2, 2.2), (.9, 3.2), 64), ((.6, -5.4, .2), (3.0, .5), 24), ((2.6, -3.6, 1.8), (.5, 3.0), 46), ((.4, -5.2, 3.6), (3.4, .8), 50)): w = S.area(at, (TX, TY, .5), sz, "#ffffff", pw, 170, gloss=True); w.light_linking.receiver_collection = metal
S.area((-.4, -5.0, 3.0), (0, 1.6, 1.0), (2.4, 1.4), "#a9baff", 60, 120, gloss=False); S.ambient("#6f86e8", .25)
u, v = S.px(TX, TY, 0)[:2]; print("bath: x", round(u, 1), "surface row", round(S.px(TX, TY, ZL)[1], 1), "scale", round(5.46 / (TY + 5.46), 3), "left", round(S.px(TX - TA, TY, ZT)[0], 1), "right", round(S.px(TX + TA, TY, ZT)[0], 1), "front top row", round(S.px(TX, TY - TB, ZL)[1], 1), "screen", scr, "flask", [round(q, 1) for q in S.px(CX, CY - CR, 1.3)[:2]])
if __name__ == "__main__": S.finish(expo=1.0, contrast=1.4, haze_k=0, fg=None, layers={"_mid": TY + 5.46}, floor_dark=.45, glow=.4, em_k=.08, spot=[(135, 450, 700, 165, -.6)])
