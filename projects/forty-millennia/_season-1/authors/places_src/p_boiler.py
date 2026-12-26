"""boiler: boiler house of the worst school at night. A huge red-hot (here blue-hot) boiler on the left, pipes with valves, an iron stair comes down from a snowy door on the top right
order for the engine: sky -> boiler -> the one on the stair (feet on the line stair, scale by row) -> boiler_mid (rail of the stair) -> steam (steam) -> heroes
python p_boiler.py [prev|full|post]"""
from lib import *
import bmesh
S = Place("boiler", horizon=200, floor=322, seed=30); R = S.r; XW, YB, H = 2.8, 4.9, 4.9; BX, BY, BZ, BR = -1.3, 2.5, 1.5, 1.08
ir = rust("#5a70ba", "#46407e", .4); ir2 = rust("#3d4f98", "#3a2f62", .5); dk = paint("#131a40", wear=.1, dirt=.3, rough=.45); st = steel("#a9bbe6", .3, .3); rl = paint("#a3b6ee", wear=.25, dirt=.35, rough=.4); vm = paint("#b42048", wear=.2, dirt=.3, rough=.4); pw = paint("#8fa3dc", wear=.35, dirt=.5, rough=.45); wrap = cloth("#a3b4e6", .5, dirt=.5)
hot, warm, faint = emit("#8fd0ff", 3.4), emit("#58a9ff", 2.4), emit("#2f63d8", .9)
# room of old brick, wet floor
wl = brick("#6072b8", w=.26, h=.1, bump=.8, stains=.65); DX, DZ, DW, DH = 2.12, 2.85, .86, 1.75
S.floor(wet("#5a6cae", puddles=.2, kind="concrete", scale=.6, dry=.75, bump=.4, dark=.5), (-5, 5), (-7, YB + .3)); S.wall((-XW - .3, YB), (XW + .3, YB), H, wl, t=.3, holes=[(DX + XW + .3, DZ, DW, DH)]); [S.wall((s * XW, -7), (s * XW, YB), H, wl, t=.3) for s in (-1, 1)]; S.box((0, -.8, H), (2 * XW + .6, 12, .2), concrete("#3d4c8e", stains=.6), bevel=0)
g = S.geo("beams"); [g.box((0, y, H - .28), (2 * XW, .22, .28), ir2) for y in (4.0, 1.4)]; g.done(.004)
# boiler: front with rivets, a round furnace that glows, slits, a halo of heat on the iron
@material
def heated():
    """iron that glows from the middle outwards"""
    t = T("heated", "#4d60a8"); p = t.obj(); o = t.n("TexCoord", 3); x, y = t.sep(o, 0), t.sep(o, 1); r = t.mt("SQRT", t.add(t.mul(x, x), t.mul(y, y))); n = t.noise(p, 3.4, 5, .6); k = t.mul(t.mr(r, .4, 1.02, 1., 0.), t.mr(n, .25, .75, .55, 1.25)); c = t.mul(k, k)
    return t.out(t.shade("#4d60a8", t.mr(t.noise(p, 2.2, 6, .7), .3, .7, .55, 1.15)), .5, .5, normal=t.n("Bump", Strength=.4, Distance=.02, Height=t.noise(p, 14, 5, .7)), emit="#3f8dff", power=t.mul(c, 1.9))
g = S.geo("shell"); g.lathe((0, 0, 0), [(BR - .06, -2.6), (BR - .06, -.02), (BR + .05, -.02), (BR + .05, .1), (BR - .06, .12)], ir, 60); [g.lathe((0, 0, 0), [(BR - .055, -z), (BR + .02, -z), (BR + .02, -z - .1), (BR - .055, -z - .1)], ir2, 60) for z in (.8, 1.6, 2.3)]; o = g.done(0, (BX, BY, BZ), tilt=(90, 0))
g = S.geo("face"); g.lathe((0, 0, 0), [(BR - .05, .1), (BR - .2, .17), (.75, .25), (.5, .3), (.46, .3)], heated(), 60); bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0004); [setattr(f, "smooth", True) for f in g.bm.faces]; g.done(0, (BX, BY, BZ), tilt=(90, 0))
g = S.geo("rivets"); [g.ball((BX + math.cos(a) * (BR - .005), BY - .12, BZ + math.sin(a) * (BR - .005)), .036, st, 10) for a in [k / 30 * math.tau for k in range(30)]]; FZ = BZ; g.cyl((BX, BY - .33, FZ), (BX, BY - .31, FZ), .47, hot, seg=40)
for k in range(7): x = -.36 + k * .12; h = math.sqrt(.47 ** 2 - x * x); g.box((BX + x, BY - .37, FZ - h), (.04, .04, 2 * h), dk)
g.box((BX, BY - .38, FZ - .02), (.92, .04, .05), dk); n = 40; g.lathe((0, 0, 0), [(0, 0)], dk, 3) if False else None
for a in [k * math.pi / 4 + math.pi / 8 for k in range(8)]: c, s_ = math.cos(a), math.sin(a); g.box((BX + c * .76, BY - .262, BZ + s_ * .76), (.2, .03, .045), warm, 0, (0, math.degrees(-a) + 90), True)
g.done(0); g = S.geo("collar"); g.lathe((0, 0, 0), [(.47, .3), (.47, .44), (.5, .47), (.56, .47), (.59, .44), (.59, .28)], ir2, 44); [g.ball((math.cos(a) * .53, math.sin(a) * .53, .47), .024, st, 8) for a in [k / 14 * math.tau for k in range(14)]]; g.done(0, (BX, BY, FZ), tilt=(90, 0))
g = S.geo("leaf"); g.cyl((0, 0, 0), (0, .06, 0), .52, ir2, seg=36); g.cyl((0, -.03, 0), (0, 0, 0), .4, ir, seg=36); g.box((0, -.05, -.03), (.3, .05, .06), st); g.done(.004, (BX - .62 - .3, BY - .82, FZ), -76)
# brick foot, ash box, supports
g = S.geo("foot"); g.box((BX, BY + .9, 0), (1.9, 2.3, .52), brick("#7486cc", w=.26, h=.1, bump=.8, stains=.6)); g.box((BX, BY - .32, .12), (.8, .16, .26), dk); g.box((BX, BY - .41, .2), (.6, .02, .1), warm); g.done(.006)
# on the top: dome, chimney pipe, safety valve; scale on an elbow
g = S.geo("top"); g.lathe((BX - .1, BY + .8, BZ + BR - .12), [(.34, 0), (.34, .5), (.3, .62), (.18, .72), (.18, 2.4)], ir, 28); [g.lathe((BX - .1, BY + .8, BZ + BR + z), [(.345, 0), (.385, .01), (.385, .07), (.345, .08)], ir2, 28) for z in (.02, .3)]; g.done(0)
GX, GZ, GR = -.36, 2.92, .27; g = S.geo("gauge"); g.tube(smooth([(BX + .62, BY + .12, BZ + .84), (BX + .82, BY + .02, BZ + 1.05), (GX, BY - .05, GZ - .42), (GX, BY - .06, GZ - .2)]), .045, st, 10); g.cyl((GX, BY - .1, GZ), (GX, BY + .02, GZ), GR + .045, ir2, seg=36); g.cyl((GX, BY - .11, GZ), (GX, BY - .1, GZ), GR, emit("#0a3a54", .4), seg=36); tk = emit("#4fb0d8", .9)
g.tube([(GX + math.cos(k / 40 * math.tau) * (GR + .02), BY - .11, GZ + math.sin(k / 40 * math.tau) * (GR + .02)) for k in range(42)], .034, st, 10)
for k in range(19): a = math.radians(-135 + k * 15); L = .06 if k % 3 == 0 else .035; g.box((GX + math.sin(a) * GR * .83, BY - .118, GZ + math.cos(a) * GR * .83), (.014, .01, L), tk, 0, (0, math.degrees(a)), True)
g.done(0); gu = S.px(GX, BY - .11, GZ); gauge = [round(gu[0], 1), round(gu[1], 1), round(GR * 514.7 / (BY - .11 + 5.46), 1)]
# iron ring with a thick chain on the side of the boiler: he ties himself here
def link(g, c, d, e, L, w, t, m): g.tube([c + d * math.cos(q) * L / 2 + e * math.sin(q) * w for q in [k / 14 * math.tau for k in range(15)]], t, m, 6)
rx, ry, rz = BX + BR + .06, BY - .1, BZ + .05; g = S.geo("ring"); g.box((rx - .04, ry, rz - .08), (.08, .16, .16), ir2); g.tube([(rx + .05 + math.sin(a) * .03, ry - .02 + math.cos(a) * .1, rz - .07 + math.sin(a) * .1) for a in [k / 18 * math.tau for k in range(19)]], .026, rl, 8)
P = hang((rx + .05, ry - .04, rz - .16), (rx + .1, ry - .5, .05), 0, 12) + [(rx + .22, ry - .66, .05), (rx + .02, ry - .82, .05), (rx - .3, ry - .8, .05), (rx - .5, ry - .66, .05)]; pts = []
for a, b in zip(P, P[1:]): a, b = Vector(a), Vector(b); n = max(1, round((b - a).length / .1)); pts += [a + (b - a) * i / n for i in range(n)]
for i, (a, b) in enumerate(zip(pts, pts[1:])): d = (b - a).normalized(); u = d.cross(Vector((.3, 1, .2))).normalized(); link(g, (a + b) / 2, d, u if i % 2 else d.cross(u), .155, .046, .017, rl)
g.done(0)
# pipes with valves on the back wall and along the ceiling
S.pipe([(BX - .1, BY + .85, 3.4), (BX + 1.2, BY + .85, 3.4)], .001, dk, False); S.pipe([(-.55, YB - .3, 0), (-.55, YB - .3, 3.75), (1.35, YB - .3, 3.75), (1.35, YB - .3, H)], .1, pw); S.pipe([(.08, YB - .3, 0), (.08, YB - .3, 2.35), (.62, YB - .3, 2.35), (.62, YB - .3, H)], .085, pw); S.pipe([(-2.7, YB - .35, 4.02), (1.62, YB - .35, 4.1), (1.62, YB - .35, H)], .13, wrap); S.pipe([(BX + .5, BY + 1.7, BZ + .9), (BX + .5, BY + 1.7, 3.2), (-.1, YB - .5, 3.2)], .08, ir2)
def wheel(x, y, z, r, m):
    """big hand wheel on its own box"""
    g = S.geo("wheel"); g.tube([(x + math.cos(a) * r, y, z + math.sin(a) * r) for a in [k / 26 * math.tau for k in range(28)]], .026, m, 8); [g.tube([(x, y, z), (x + math.cos(a) * r, y, z + math.sin(a) * r)], .017, m, 6) for a in (.5, .5 + math.tau / 3, .5 + math.tau * 2 / 3)]; g.cyl((x, y - .03, z), (x, y + .05, z), .045, m, seg=14); g.cyl((x, y, z), (x, y + .24, z), .022, st, seg=8); g.box((x, y + .24, z - .11), (.24, .2, .22), ir2); g.done(0)
wheel(.08, YB - .62, 1.92, .2, vm); wheel(.08, YB - .62, 1.1, .17, rl); wheel(.62, YB - .6, 2.95, .19, rl)
g = S.geo("collars"); [g.cyl((.08, YB - .3, z), (.08, YB - .3, z + .05), .12, ir2, seg=16) for z in (.3, 1.5, 2.2)]; g.done(.01)
# door on the top right: snow and night light behind it; landing and a steep iron stair
S.box((DX, YB + 1.6, DZ - .4), (3, .05, 3.2), emit("#7fb0ff", 1.0), bevel=0); sn = concrete("#e3ecff", stains=.08, bump=.3); g = S.geo("landing"); LZ_, LY0 = DZ, 3.95; g.box((2.05, (LY0 + YB) / 2, LZ_ - .08), (1.7, YB - LY0, .08), ir2); [g.box((x, YB - .16, DZ), (.09, .12, DH + .06), dk) for x in (DX - DW / 2 - .02, DX + DW / 2 + .02)]; g.box((DX, YB - .16, DZ + DH), (DW + .14, .12, .1), dk); g.box((DX, YB - .3, DZ), (DW, .5, .05), sn); g.box((DX + .55, YB - .55, DZ), (.06, .8, DH - .05), ir, 14)
A, B = Vector((1.25, 4.1, LZ_)), Vector((.05 + .0, 3.55, 0.)); NS = 14; SW = .74; dv = (B - A); side = Vector((-dv.y, dv.x, 0)).normalized() * SW / 2
if side.y > 0: side = -side
for i in range(1, NS): c = A.lerp(B, i / NS); g.box((c.x, c.y, c.z - .02), (.2, SW, .035), rl, math.degrees(math.atan2(dv.y, dv.x)))
for s_ in (-1, 1): g.tube([A + side * s_ + Vector((0, 0, -.05)), B + side * s_ + Vector((0, 0, .02))], .05, ir2, 6)
g.tube([(2.75, LY0 + .05, 0), (2.75, LY0 + .05, LZ_)], .06, ir2, 8); g.tube([(1.3, LY0 + .05, 0), (1.3, LY0 + .05, LZ_)], .06, ir2, 8); g.done(.003)
g = S.geo("rail"); up = Vector((0, 0, .92)); a, b = A + side, B + side; g.tube([(2.78, LY0 + .03, LZ_ + .92), (a.x, a.y, a.z + .92), b + up, b + Vector((-.06, -.02, .72))], .032, rl, 8); g.tube([(2.78, LY0 + .03, LZ_ + .48), a + up * .5, b + up * .5], .02, rl, 6); [g.tube([a.lerp(b, t), a.lerp(b, t) + up], .022, rl, 6) for t in (0, .25, .5, .75, .97)]; [g.tube([(x, LY0 + .03, LZ_), (x, LY0 + .03, LZ_ + .92)], .022, rl, 6) for x in (1.75, 2.25, 2.72)]; g.done(0)
stair = [[round(v, 1) for v in S.px(*(A.lerp(B, t)))[:2]] + [round(5.46 / (A.lerp(B, t).y + 5.46), 3)] for t in (0, 1)]; land = [round(v, 1) for v in S.px(DX - .2, 4.3, LZ_)[:2]] + [round(5.46 / 9.76, 3)]
# heap of coal with a shovel on the right in the shade, bucket
S.rubble((2.2, 2.6, 0), .95, 150, .2, paint("#1c2552", wear=.3, dirt=.2, rough=.35), .75, .8); g = S.geo("shovel"); g.tube([(1.72, 2.0, .35), (2.3, 2.75, 1.55)], .022, wood("#7f90cc", plank=0), 8); g.box((1.62, 1.88, .18), (.26, .03, .34), st, 30, (-28, 0), True); g.done(0)
# light: the furnace, hot slits, the night door, dim lamp over the stair
S.area((BX, BY - .5, FZ), (BX + .5, -1.0, .2), (.9, .9), "#6fb6ff", 210, 170, gloss=False); S.area((BX + .2, BY - .6, .5), (BX + .6, 0, 0), (.9, .3), "#6fb6ff", 70, 160, gloss=False); S.area((DX, YB + .3, DZ + 1.0), (.9, 3.4, .8), (.8, 1.6), "#a9c8ff", 420, 120, gloss=False); S.area((.6, 1.8, H - .5), (.6, 4.6, 1.8), (2.6, .5), "#7f9cff", 330, 140, gloss=False); S.area((2.3, .4, 3.2), (1.0, 3.9, 1.4), (1, .6), "#a9bfff", 150, 110, gloss=False); S.area((.6, -5.0, 3.0), (.3, 2, 1.2), (2, 1.2), "#8f9cff", 42, 120, gloss=False); S.ambient("#4456c8", .22)
print("furnace:", [round(v, 1) for v in S.px(BX, BY - .2, FZ)[:2]], round(.47 * 514.7 / (BY + 5.26), 1), "gauge:", gauge, "ring:", [round(v, 1) for v in S.px(rx + .05, ry, rz - .1)[:2]], "stair:", stair, "landing:", land, "door:", [round(v, 1) for v in (*S.px(DX, YB, DZ + DH / 2)[:2], DW * 49.7, DH * 49.7)], "steam:", [[round(v) for v in S.px(*p)[:2]] for p in ((.08, YB - .5, 1.92), (.62, YB - .5, 2.95), (BX - .1, BY + .5, 2.75), (BX + .62, BY + .1, BZ + .9))])
if __name__ == "__main__": S.finish(expo=1.15, contrast=1.45, haze="#3556c8", haze_from=8, haze_len=14, haze_k=.22, fg=None, layers={"_mid": LY0 + 5.46 - .32}, floor_dark=.6, glow=.5, em_k=.45, spot=[(135, 450, 700, 180, -.7)])
