"""airship_deck: the bridge of the ship of the universities. A wall of empty screens (one big, eight small), a long desk with lamps, a ship's wheel on the right"""
from lib_b import *
S = Place("airship_deck", horizon=200, floor=322, seed=41); R = S.r
XW, YB, H, KN = 1.98, 3.3, 3.95, 2.7; sec = [(-XW, 0), (-XW, KN)] + [(-XW + (1 - math.cos(a)) * 1.0, KN + math.sin(a) * (H - KN)) for a in [i / 6 * math.pi / 2 for i in range(1, 7)]]; sec = sec + [(-x, z) for x, z in sec[::-1]]
skin = paint("#33478a", wear=.3, dirt=.55, vary=.2); rib = paint("#4a609e", wear=.55, dirt=.5); dk = paint("#141d40", wear=.35); st = steel("#90a5d2", .32, .5); fr = paint("#2a3a78", wear=.7, rough=.35); scr = screen("#0d4f6c", .5, .03, .236); sc2 = screen("#0b4a66", .34, .03, .16); sc3 = screen("#1a2f7a", .36, .03, .16); ln = emit("#58c8f0", 1.5); bz = steel("#a4b8e2", .3, .3)
g = S.geo("skin"); ys = [-7, -3.2, -1.2, .7, 2.0, YB]
for ya, yb in zip(ys, ys[1:]):
    for (x0, z0), (x1, z1) in zip(sec, sec[1:]): g.quad([(x0, yb, z0), (x0, ya, z0), (x1, ya, z1), (x1, yb, z1)], skin)
g.done(0); g = S.geo("ribs")
for y in ys[2:4]:
    for (x0, z0), (x1, z1) in zip(sec, sec[1:]): a, b = Vector((x0, y, z0)), Vector((x1, y, z1)); n = Vector((-(b.z - a.z), 0, b.x - a.x)).normalized(); g.box((a + b) / 2 - n * .08, (.16, .15, (b - a).length + .03), rib, 0, (0, math.degrees(math.atan2(b.x - a.x, b.z - a.z))), mid=True)
g.done(.01); S.box((0, YB + .1, 0), (2 * XW + .3, .1, H + .2), paint("#18224a", wear=.3, dirt=.6), bevel=0)
S.floor(tiles("#3c4e80", .62, w=.93, rough=.1, vary=.3, dirt=.55, gap=.012, grout="#0a1024", shift=.5), (-XW - .1, XW + .1), (-7, YB + .1))
# screens: (x of the middle, z of the bottom, w, h); their glass stays empty
Q = [(0, 2.26, 2.36, 1.24)] + [(sx * 1.57, z, .6, .43) for sx in (-1, 1) for z in (2.88, 2.35, 1.82, 1.29)]; out = []; g = S.geo("frames"); G = S.geo("glass"); L_ = S.geo("lines"); YF = YB - .13
for i, (x, z, w, h) in enumerate(Q):
    f = .075 if i == 0 else .05; g.box((x, YB, z - f), (w + 2 * f, .22, h + 2 * f), bz if i else fr); g.box((x, YB - .02, z - .02), (w + .04, .2, h + .04), dk); [L_.box((x + dx, YF - .008, z + dz), (ww, .008, hh), ln) for dx, dz, ww, hh in ((0, 0, w, .012), (0, h - .012, w, .012), (-w / 2 + .006, .012, .012, h - .024), (w / 2 - .006, .012, .012, h - .024))]; G.box((x, YF + .005, z), (w, .02, h), scr if i == 0 else (sc2, sc3)[(i * 5 + 1) % 3 % 2]); a, b = S.px(x - w / 2, YF - .005, z + h), S.px(x + w / 2, YF - .005, z); out.append([round(a[0], 1), round(a[1], 1), round(b[0] - a[0], 1), round(b[1] - a[1], 1)])
    if i == 0: [g.ball((x + sx * (w / 2 + .035), YB - .115, z + zz), .02, st, 8) for sx in (-1, 1) for zz in (-.03, h / 2, h + .03)]
g.done(.012); G.done(0); L_.done(0); print("screens px", out)
# between the screens: dark plates, vents, a few lamps, cables
g = S.geo("plates"); [g.box((x, YB + .02, 1.05), (.66, .12, 1.02), fr) for x in (-.74, 0, .74)]; [g.box((x, YB - .05, 1.62 + j * .05), (.44, .02, .02), dk) for x in (-.74, .74) for j in range(6)]; g.done(.01)
led = [emit("#7fe8ff", 3), emit("#6f7cff", 3.5), emit("#c4ecff", 3)]
for sx in (-1, 1): S.neon((sx * 1.215, YB - .16, 2.36), (sx * 1.215, YB - .16, 3.4), "#8df0ff", 5, .014, holder=False)
for x0, x1, z0, z1, s_ in ((-1.24, -.9, 3.62, 3.62, .18), (1.24, .95, 3.6, 3.62, .16), (-1.24, -1.22, 2.95, 1.3, .0), (-1.25, -1.0, 2.2, 1.95, .12), (1.24, 1.0, 2.3, 2.0, .14)): S.cable((x0, YB - .16, z0), (x1, YB - .13, z1), s_, .02, cloth("#0d1330", 0))
S.pipe([(-XW + .12, -1, 3.02), (-XW + .12, YB, 3.02)], .055, rust("#4c62a4", amount=.35)); S.pipe([(XW - .12, -1, 3.02), (XW - .12, YB, 3.02)], .055, rust("#4c62a4", amount=.35)); S.pipe([(-.55, -1, 3.78), (-.55, YB, 3.78)], .06, paint("#4c62a4", wear=.5)); S.pipe([(.5, -1, 3.8), (.5, YB, 3.8)], .045, paint("#4c62a4", wear=.5))
# the desk under the screens
g = S.geo("desk"); top = paint("#22305e", wear=.4, rough=.35)
g.box((0, 2.78, 0), (3.7, .5, .74), fr); g.box((0, 2.72, .74), (3.8, .62, .05), rib); g.box((0, 2.92, .84), (3.6, .46, .05), top, 0, (28, 0)); [g.box((-1.55 + i * .62, 2.52, .1), (.54, .02, .56), dk) for i in range(6)]; g.done(.012)
g = S.geo("keys"); c, q = math.cos(rad(28)), math.sin(rad(28))
for i in range(44):
    for j in range(3):
        if R.random() < .3: x = -1.7 + i * .079; y = -.14 + j * .13; g.box((x, 2.92 + y * c - .03 * q, .92 + y * q), (.045, .03, .016), R.choice(led + [dk, dk]), 0, (28, 0))
g.done(0)
for x in (-1.1, -.35, .62): S.cyl((x, 2.62, .86), (x - .05, 2.56, 1.06), .014, st); S.cyl((x - .05, 2.56, 1.05), (x - .055, 2.55, 1.1), .03, paint("#2f6fd0", wear=.1))
# the wheel: rim, hub, eight spokes with handles, on a column
WX, WY, WZ, r = 1.13, .92, 1.03, .39; wd = wood("#6a7cc0", plank=0, rough=.35); g = S.geo("wheel"); tl = rad(-20)
def w_(a, d, y=0.): x, z = math.cos(a) * d, math.sin(a) * d; return (WX + x * math.cos(tl) - y * math.sin(tl), WY + x * math.sin(tl) + y * math.cos(tl), WZ + z)
for rr, k, m in ((r, .034, wd), (r * .86, .012, st), (r * .3, .03, wd)): g.tube([w_(i / 40 * TAU, rr) for i in range(41)], k, m, 10)
for i in range(8): a = i / 8 * TAU + .2; g.cyl(w_(a, .06), w_(a, r), .017, wd, seg=8); g.cyl(w_(a, r + .02), w_(a, r + .17), .017, wd, .027, seg=8); g.ball(w_(a, r + .175), .029, wd, 10)
g.cyl(w_(0, 0, -.07), w_(0, 0, .09), .085, st, seg=18); g.done(0); g = S.geo("column"); g.box((WX + .05, WY + .2, 0), (.42, .4, .1), dk, -20); g.box((WX + .05, WY + .2, .1), (.24, .24, .98), fr, -20); g.box((WX + .05, WY + .18, 1.08), (.32, .3, .07), rib, -20); g.done(.012)
# the captain's chair on the left, seen from behind
cx, cy = -1.2, 1.35; lea = cloth("#2b3f8c", .5); g = S.geo("chair"); g.cyl((cx, cy, .04), (cx, cy, .44), .045, st, seg=12); g.cyl((cx, cy, 0), (cx, cy, .04), .27, dk, seg=20); g.box((cx, cy, .44), (.52, .5, .13), lea, 24); g.done(.03); g = S.geo("cback"); g.box((cx + .1, cy - .22, .5), (.5, .13, .78), lea, 24, (7, 0)); g.box((cx + .09, cy - .26, 1.27), (.32, .11, .18), lea, 24, (7, 0)); g.done(.045, seg=2); [S.box((cx + dx, cy + dy, .7), (.07, .4, .05), st, 24) for dx, dy in ((-.24, -.08), (.28, .13))]
# near the camera
S.crate((-.95, -2.55, 0), .5, 10, paint("#24346c", wear=.6), h=.42); S.hose([(-.6, -2.7, .02), (-.2, -2.45, .02), (.3, -2.7, .02), (.8, -2.3, .02), (1.4, -2.4, .02)], .026, cloth("#0f1634", 0)); S.hose([(-.6, -2.5, .02), (.0, -2.7, .02), (.5, -2.35, .02), (1.2, -2.6, .02)], .02, cloth("#16204a", 0))
# light: the screens light the room, two weak lamps under the ceiling
S.area((0, YB - .3, 2.9), (0, .4, .1), (2.3, 1.2), "#7fd8ff", 200, 160, gloss=False)
for sx in (-1, 1): S.area((sx * 1.55, YB - .3, 2.4), (sx * .2, .6, .4), (.6, 2.0), "#6f9cff", 40, 160, gloss=False)
S.shaft((0, YB - .15, 2.88), (1.18, 0, 0), (0, 0, .62), (0, -1, -.36), 4.2, "#7fd0ff", .018, soft=.35); S.lamp((-1.3, .55, 3.35), .22, "#cfeaff", 70, 80, .12, r=.15, glow=14); S.lamp((1.3, .75, 3.35), .22, "#cfeaff", 110, 80, .14, r=.15, glow=14, to=(1.1, .9, .6))
S.area((-.5, -5.3, 2.8), (.2, 1.4, .9), (2, 1.2), "#a9bcff", 60, 120, gloss=False); S.ambient("#4a62cc", .12)
S.finish(expo=2.05, contrast=1.5, haze="#2a48b0", haze_from=6.5, haze_len=8, haze_k=.16, fg=4.0, floor_dark=.4, glow=.5, edge=.3)
