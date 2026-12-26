"""mansion_gate: tall iron gate of a rich white house on a snowy day. Closed bars with spear tips, silver crown, the white palace far behind them, on the right a stone pylon with an EMPTY sheet for the poster
python p_mansion_gate.py [prev|full|post]"""
from lib import *
S = Place("mansion_gate", horizon=200, floor=322, seed=27); R = S.r
YG = 1.45; GL, GR = -1.52, .5; PX0, PX1 = .56, 2.3; ZT = 3.05                    # gate: depth, edges; right pylon; height of the bars at the sides
snow = concrete("#e4ecfd", stains=.12, bump=.5, scale=.9, rough=.7); snow2 = concrete("#cfdcf8", stains=.25, bump=.8, scale=2.2, rough=.75); stone = tiles("#c3d0f2", .37, w=.74, grout="#5d6cae", gap=.007, rough=.6, vary=.16, dirt=.3, shift=.5); trim = paint("#c6d3f3", wear=0, dirt=.2, rough=.55); iron = paint("#161d48", wear=.1, dirt=.2, rough=.35); sv = steel("#d2e0fa", .18, .05); white = paint("#dfe8fc", wear=0, dirt=.12, rough=.6); glass_ = paint("#46599e", wear=0, dirt=0, rough=.12); fir = paint("#3c5296", wear=0, dirt=.4, rough=.8)
S.floor(snow, (-40, 40), (-7, 60)); road = S.geo("road"); road.quad([(GL, YG, .004), (GR, YG, .004), (-1.9, 36, .004), (-4.7, 36, .004)], snow2); road.done(0)
def heap(x0, x1, y, h, d=.35, n=9): g = S.geo("heap"); [g.ball((x0 + (x1 - x0) * (i + .5) / n + R.uniform(-.05, .05), y + R.uniform(-.06, .06), -.02), (x1 - x0) / n * R.uniform(.8, 1.2), snow, 12, h / ((x1 - x0) / n) * R.uniform(.7, 1.1)) for i in range(n)]; g.done(0)
def cap(x, y, z, w, d, h=.1): S.box((x, y, z), (w, d, h), snow, bevel=min(h, w, d) * .48)
# pylons
def pylon(x0, x1, zt=3.3):
    x, w = (x0 + x1) / 2, x1 - x0; S.box((x, YG + .25, 0), (w, .62, zt), stone, bevel=.012); S.box((x, YG + .25, 0), (w + .12, .76, .34), trim, bevel=.02); S.box((x, YG + .25, zt), (w + .16, .8, .14), trim, bevel=.03); S.box((x, YG + .25, zt + .14), (w + .04, .68, .1), trim, bevel=.03); cap(x, YG + .25, zt + .23, w + .02, .66, .17); cap(x, YG + .25, .33, w + .1, .74, .07)
pylon(PX0, PX1); pylon(-2.6, GL - .06)
for x in (-1.86,): S.cyl((x, YG + .2, 3.6), (x, YG + .2, 3.78), .14, trim, seg=20); S.ball((x, YG + .2, 4.0), .26, sv, 20) if hasattr(S, "ball") else None
# the gate: two closed leaves, bars with spear tips rising to the middle
g = S.geo("bars"); sn = S.geo("barsnow"); mid = (GL + GR) / 2; n = 15; top = lambda x: ZT + .62 * math.cos((x - mid) / (GR - GL) * math.pi) ** 1.5
for i in range(n + 1):
    x = GL + (GR - GL) * i / n; t = top(x) if 0 < i < n else ZT; thick = .032 if i in (0, n) or i in (n // 2, n // 2 + 1) else .017; g.cyl((x, YG, .05), (x, YG, t), thick, iron, seg=8); g.lathe((x, YG, t), [(.012, 0), (.042, .05), (.03, .1), (.002, .25)], iron, 8)
    if i < n: xm = x + (GR - GL) / n / 2; g.cyl((xm, YG, .05), (xm, YG, .95), .012, iron, seg=6); g.lathe((xm, YG, .95), [(.01, 0), (.028, .03), (.002, .14)], iron, 6)
for z in (.12, .82, 2.05, 2.78): g.box((mid, YG, z), (GR - GL, .045, .05), iron); sn.box((mid, YG - .004, z + .048), (GR - GL - .02, .05, .026), snow)
for a, b in zip(range(24), range(1, 25)): p, q = [GL + (GR - GL) * k / 24 for k in (a, b)]; g.tube([(p, YG, top(p) - .22), (q, YG, top(q) - .22)], .024, iron, 6); sn.tube([(p, YG - .004, top(p) - .19), (q, YG - .004, top(q) - .19)], .014, snow, 6)
for s in (-1, 1):                                                              # curls
    for cx in (mid + s * .3, mid + s * .76): [g.tube([(cx + r * .012 * 10 * math.cos(rad(a)) * (1 - a / 900), YG, 2.42 + d * .16 + r * .12 * math.sin(rad(a)) * (1 - a / 900)) for a in range(0, 541, 30)], .011, iron, 6) for d in (-1, 1) for r in (1,)]
g.box((mid, YG - .02, .05), (.07, .05, top(mid) - .1), iron); g.box((mid, YG - .06, 1.12), (.2, .05, .3), iron); g.done(.002); sn.done(.004)
# silver crown in a ring: the same crown as on the chair of the father
c = Vector((mid, YG - .07, 3.02)); CK = .78; cr = paint("#eaf1ff", wear=0, dirt=.08, rough=.3, metal=.3); g = S.geo("crown"); g.tube([c + Vector((.36 * CK * math.cos(rad(a)), 0, .36 * CK * math.sin(rad(a)))) for a in range(0, 361, 12)], .03, cr, 8); g.cyl(c + Vector((0, .02, 0)), c + Vector((0, .045, 0)), .35 * CK, iron, seg=32)
P = [(-.22, -.14), (-.24, .13), (-.115, .01), (0, .22), (.115, .01), (.24, .13), (.22, -.14)]; P = [(x * CK, z * CK) for x, z in P]
for a, b in zip(P, P[1:]): g.quad([c + Vector((a[0], -.01, -.14 * CK)), c + Vector((b[0], -.01, -.14 * CK)), c + Vector((b[0], -.01, b[1])), c + Vector((a[0], -.01, a[1]))], cr)
[g.ball(c + Vector((x * CK, -.02, z * CK + .025)), .034, cr, 10) for x, z in ((-.24, .13), (0, .22), (.24, .13))]; g.box(c + Vector((0, -.02, -.2 * CK)), (.46 * CK, .03, .045), cr); g.done(0)
# poster: an empty light sheet in a steel frame, a lamp over it, a camera watches the visitors
QX, QZ, QW, QH = 1.175, .98, .94, 1.36; yb = YG - .06; S.box((QX, yb - .02, QZ - .05), (QW + .1, .05, QH + .1), sv, bevel=.01); S.box((QX, yb - .05, QZ), (QW, .02, QH), paint("#c2d2f6", wear=0, dirt=.12, rough=.6), bevel=0); cap(QX, yb - .03, QZ + QH + .045, QW + .1, .1, .05)
a, b = S.px(QX - QW / 2, yb - .06, QZ + QH), S.px(QX + QW / 2, yb - .06, QZ); print("poster:", [round(v, 1) for v in (a[0], a[1], b[0] - a[0], b[1] - a[1])])
g = S.geo("camera"); g.box((.74, yb - .06, 2.72), (.1, .1, .12), iron); g.cyl((.74, yb - .1, 2.76), (.72, yb - .26, 2.72), .018, iron); g.box((.7, yb - .34, 2.62), (.11, .28, .11), sv, 12, (14, 0)); g.cyl((.668, yb - .49, 2.63), (.664, yb - .51, 2.62), .04, iron, seg=14); g.done(.008); S.box((.665, yb - .517, 2.612), (.022, .01, .022), emit("#ff2a4a", 4), bevel=0)
# behind the bars: white palace, clipped firs, frozen fountain
MX, MY = -3.36, 40.; g = S.geo("palace"); w2 = S.geo("glass"); f = MY - .06
g.box((MX, MY + 3, 0), (15.6, 6, 6.6), white); g.box((MX, MY + 2.6, 0), (6.4, 6.4, 8.0), white); g.box((MX, MY + 2.2, .0), (6.8, 6.2, .9), trim)
for i in range(6): x = MX - 2.6 + i * 1.04; g.cyl((x, f - 1.5, .9), (x, f - 1.5, 6.4), .21, white, .18, seg=14); g.box((x, f - 1.5, 6.4), (.5, .5, .16), trim)
g.box((MX, f - 1.0, 6.55), (6.6, 1.9, .5), trim); g.quad([(MX - 3.5, f - 2.0, 7.05), (MX + 3.5, f - 2.0, 7.05), (MX, f - 2.0, 8.9), (MX, f - 2.0, 8.9)], white); [g.quad([(MX + s * 3.6, f - 2.1, 7.05), (MX, f - 2.1, 9.02), (MX, f + 1, 9.02), (MX + s * 3.6, f + 1, 7.05)][::s], snow) for s in (-1, 1)]
g.box((MX, MY + 3, 6.6), (16.2, 6.6, .3), trim); g.box((MX, MY + 3, 6.9), (15.8, 6.2, .22), snow)
for s in (-1, 1):
    for i in range(3):
        for z, h in ((1.1, 2.3), (4.1, 1.7)): x = MX + s * (3.95 + i * 1.5); w2.quad([(x - .38, f, z), (x + .38, f, z), (x + .38, f, z + h), (x - .38, f, z + h)], glass_); g.box((x, f - .05, z - .14), (1.0, .14, .14), snow); g.box((x, f - .05, z + h), (1.0, .14, .16), trim)
for i in range(3): x = MX - 1.5 + i * 1.5; w2.quad([(x - .42, MY - .68, 1.0), (x + .42, MY - .68, 1.0), (x + .42, MY - .68, 4.4), (x - .42, MY - .68, 4.4)], glass_)
g.done(0); w2.done(0)
g = S.geo("firs")
for x, y, h in ((-3.1, 7.0, 2.3), (1.25, 7.6, 2.2), (-4.0, 11.0, 2.4), (1.05, 12.0, 2.4), (-5.0, 16.0, 2.5), (.9, 17.5, 2.5), (-6.0, 22, 2.6), (.6, 24, 2.6), (-7, 29, 2.7), (.2, 31, 2.7), (-9.5, 30, 3.4), (2.6, 29, 3.4), (3.2, 20, 3.0)):
    g.cyl((x, y, 0), (x, y, .3), .07, iron)
    for k in range(4): z = .22 + k * h * .2; r = .62 * (1 - k * .2) * h / 2.4; g.cyl((x, y, z), (x, y, z + h * .34), r, fir, r * .12, seg=11); g.cyl((x + .01, y - .02, z + h * .085), (x, y, z + h * .35), r * .78, snow, r * .1, seg=11)
g.done(0)
g = S.geo("fountain"); fx, fy_ = -1.86, 19.; g.lathe((fx, fy_, 0), [(1.5, 0), (1.5, .4), (1.35, .4), (1.3, .3), (.2, .3), (.14, 1.1), (.75, 1.25), (.7, 1.32), (.1, 1.3), (.08, 1.9), (.36, 2.0), (.3, 2.06), (0, 2.06)], trim, 24); [g.cyl((fx + .72 * math.cos(a), fy_ + .72 * math.sin(a), 1.25), (fx + .72 * math.cos(a), fy_ + .72 * math.sin(a), R.uniform(.55, .95)), .05, ice("#cfeaff"), .004, seg=6) for a in [k / 11 * math.tau for k in range(11)]]; g.done(0)
heap(-2.6, GL + .1, YG - .22, .16, n=5); heap(PX0 - .05, PX1, YG - .24, .2, n=8)
g = S.geo("steps"); pr = paint("#93a7dd", wear=0, dirt=.2, rough=.9)          # footprints lead to the gate and turn back
for t0, x0, x1, y0, y1 in ((0, -.72, -.5, -2.9, 1.0), (1, .02, .5, .95, -2.6)):
    for i in range(11):
        t = i / 10; s_ = (-1) ** i; x, y = x0 + (x1 - x0) * t + s_ * .085, y0 + (y1 - y0) * t + R.uniform(-.03, .03); d = 1 if y1 > y0 else -1; a = math.atan2(x1 - x0, y1 - y0) * d + R.uniform(-.12, .12)
        for k, rx, ry in ((.06, .044, .075), (-.075, .034, .042)): n = 12; ps = [(x + (rx * math.cos(q) * math.cos(a) + (k * d + ry * math.sin(q)) * math.sin(a)), y + (-rx * math.cos(q) * math.sin(a) + (k * d + ry * math.sin(q)) * math.cos(a)), .004) for q in [j / n * math.tau for j in range(n)]]; [g.quad([(x + k * d * math.sin(a), y + k * d * math.cos(a), .004)] * 1 + [ps[j], ps[(j + 1) % n], ps[(j + 2) % n]], pr) for j in range(0, n, 2)]
g.done(0)
# light: sun on the garden, the wall behind us keeps the visitors in the shade
o = S.box((0, -9.5, 0), (34, .5, 12.5), iron); o.visible_camera = False; S.moon((-2.2, -3.2, 3.1), (0, 0, 0), "#f6f9ff", 5.2, 1.4); S.area((-2.5, -4.6, 5.2), (.4, 1.4, 1.0), (4, 2.4), "#a9c0ff", 260, 140, gloss=False); S.area((2.8, -2, 3.6), (0, 1.2, 1.4), (2, 2), "#c9d6ff", 70, gloss=False); S.ambient("#8fb0f4", .55)
S.finish(expo=1.12, contrast=1.45, sat=1.1, haze="#cfe0ff", haze_from=9, haze_len=50, haze_k=.42, fg=None, floor_dark=.55, glow=.15, em_k=.5, spot=[(135, 392, 800, 118, -.52), (135, 480, 800, 150, -.6)])
