"""shuttle: glass cabin of the scarlet shuttle, seen from the nose. Two seats, ribs of the canopy, the scarlet tail behind. All the glass is transparent: sky, clouds and roofs belong to the engine
order for the engine: sky and clouds (they rush up) -> shuttle -> heroes at x = seats -> shuttle_fg (dashboard, hides them below the waist)
python p_shuttle.py [prev|full|post]"""
from lib import *
S = Place("shuttle", horizon=200, floor=322, seed=23); R = S.r
SX = .555; YA, RX, RZ, Z0 = 1.5, 1.62, 1.95, .84                               # seats; far rib: y, half width, height over the sill, sill
red = paint("#c4244e", wear=.05, dirt=.12, rough=.28); hull = paint("#d02a54", wear=.04, dirt=.1, rough=.3); dark = paint("#222b5c", wear=.1, dirt=.25, rough=.42); mid = paint("#3b4a86", wear=.1, dirt=.2, rough=.4); lite = paint("#c4d2f4", wear=.1, dirt=.15, rough=.35); st = steel("#a9bbe4", .25, .15); lea = paint("#2f3a78", wear=0, dirt=.2, rough=.38); lea2 = paint("#5f72bc", wear=0, dirt=.15, rough=.42); rub = paint("#0d1230", wear=0, dirt=.2, rough=.6)
def arc(y, rx, rz, n=40, a0=0., a1=180., z0=Z0): return [(rx * math.cos(rad(a0 + (a1 - a0) * i / n)), y, z0 + rz * math.sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
# ribs of the canopy: far one behind the seats, near one over the camera, long ones between them
g = S.geo("ribs"); g.tube(arc(YA, RX, RZ), .062, red, 10); g.tube(arc(YA - .07, RX - .055, RZ - .055), .026, lite, 8)
g.tube(arc(-.75, RX + .02, RZ + .12), .055, dark, 10); g.tube(arc(-.82, RX - .025, RZ + .075), .016, red, 8)
for a in (90, 42, 138):
    p = [(RX * math.cos(rad(a)), YA, Z0 + RZ * math.sin(rad(a))), ((RX + .06) * math.cos(rad(a)), .4, Z0 + (RZ + .1) * math.sin(rad(a))), ((RX + .02) * math.cos(rad(a)), -.75, Z0 + (RZ + .12) * math.sin(rad(a))), ((RX - .1) * math.cos(rad(a)), -2.2, Z0 + (RZ - .05) * math.sin(rad(a)))]
    g.tube(smooth(p), .034 if a == 90 else .028, red, 8)
for i in range(1, 12): a = rad(180 * i / 12); g.ball((RX * math.cos(a), YA - .06, Z0 + RZ * math.sin(a)), .017, st, 8)
g.done(0)
# rear window: two thin struts; the back of the ship and its tail
g = S.geo("struts"); [g.tube([(s * .92, YA, Z0), (s * .8, YA + .55, Z0 + 1.0), (s * .52, YA + 1.0, Z0 + 1.62)], .022, red, 8) for s in ()]; g.done(0)
g = S.geo("tail"); bk = [(1.5, 1.55, .86), (1.2, 2.6, .9), (.75, 4.0, .92), (.4, 5.4, .9)]
for (w0, y0, z0), (w1, y1, z1) in zip(bk, bk[1:]):
    g.quad([(-w0, y0, z0 - .25), (w0, y0, z0 - .25), (w1, y1, z1 - .25), (-w1, y1, z1 - .25)], hull); g.quad([(-w0 * .55, y0, z0), (w0 * .55, y0, z0), (w1 * .55, y1, z1), (-w1 * .55, y1, z1)], hull); [g.quad([(s * w0, y0, z0 - .25), (s * w1, y1, z1 - .25), (s * w1 * .55, y1, z1), (s * w0 * .55, y0, z0)], hull) for s in (-1, 1)]
g.done(0); g = S.geo("fin")
for s in (-1, 1): g.quad([(s * .1, 3.6, .9), (s * .05, 5.2, .9), (s * .035, 5.5, 2.42), (s * .055, 4.7, 2.42)], hull)
g.quad([(-.1, 3.6, .9), (.1, 3.6, .9), (.055, 4.7, 2.42), (-.055, 4.7, 2.42)], hull); g.quad([(-.104, 3.98, 1.45), (.104, 3.98, 1.45), (.094, 4.18, 1.72), (-.094, 4.18, 1.72)], lite)
for s in (-1, 1): g.quad([(0, 4.6, 2.36), (s * 1.12, 5.1, 2.3), (s * 1.12, 5.5, 2.3), (0, 5.6, 2.36)], hull); g.quad([(0, 4.58, 2.47), (s * 1.12, 5.08, 2.33), (s * 1.12, 5.5, 2.33), (0, 5.6, 2.47)], hull); g.quad([(0, 4.59, 2.36), (s * 1.12, 5.09, 2.3), (s * 1.12, 5.09, 2.335), (0, 4.59, 2.47)], lite); g.ball((s * 1.12, 5.2, 2.315), .06, lite, 10)
g.done(0)
# lower half: wall behind the seats, sides, floor
g = S.geo("tub"); g.box((0, YA + .02, 0), (3.3, .1, Z0 + .06), dark); g.box((0, YA - .05, Z0 - .02), (3.3, .16, .07), red); g.box((0, YA - .06, Z0 - .13), (3.2, .05, .03), lite); g.box((0, .4, -.1), (3.4, 2.4, .1), dark)
for i in range(-3, 4): g.box((i * .44, YA - .05, .12), (.36, .04, .5), mid); [g.ball((i * .44 + dx, YA - .075, z), .012, st, 6) for dx in (-.15, .15) for z in (.16, .58)]
for s in (-1, 1):
    g.box((s * 1.66, -.3, 0), (.1, 3.7, Z0 - .04), dark); g.box((s * 1.6, -.3, Z0 - .05), (.2, 3.7, .08), red); g.box((s * 1.59, -.3, Z0 - .13), (.05, 3.7, .03), lite); g.box((s * 1.56, .75, .3), (.12, .7, .34), mid); g.box((s * 1.5, .75, .36), (.03, .56, .2), rub)
g.done(.012)
# seats of the pilots
def pseat(x):
    g = S.geo("seat"); t = (-9, 0); g.box((0, .02, .32), (.62, .62, .2), lea); g.box((0, .3, .46), (.6, .15, 1.0), lea, 0, t); g.box((0, .215, .56), (.4, .06, .8), lea2, 0, t)
    for s in (-1, 1): g.box((s * .335, .23, .5), (.13, .25, .86), lea, 0, t); g.box((s * .335, .11, .53), (.05, .03, .78), lite, 0, t); g.box((s * .33, 0, .36), (.12, .6, .26), lea)
    g.box((0, .43, 1.42), (.46, .14, .32), lea, 0, t); g.box((0, .36, 1.47), (.3, .05, .22), lea2, 0, t); [g.box((s * .23, .36, 1.44), (.08, .2, .27), lea, s * 10, t) for s in (-1, 1)]; [g.box((s * .27, .3, 1.36), (.2, .17, .12), lea, s * -24, t) for s in (-1, 1)]
    g.done(.04, (x, .1, 0), 0, 3); b = S.geo("belts")
    f = lambda z: .185 + .158 * (z - .56) - .035
    for s in (-1, 1):
        for z0, x0, z1, x1 in ((1.4, .17, 1.0, .115), (1.0, .115, .62, .05)): b.quad([(s * (x0 + .035), f(z0), z0), (s * (x0 - .035), f(z0), z0), (s * (x1 - .035), f(z1), z1), (s * (x1 + .035), f(z1), z1)], cloth("#d42a56", 0))
        b.box((s * .115, f(1.0) - .012, .97), (.1, .02, .055), st, 0, t)
    b.box((0, .14, .57), (.14, .04, .1), st); b.done(.004, (x, .1, 0))
pseat(-SX); pseat(SX)
# console between the seats: throttle and the key of the engine
g = S.geo("console"); g.box((0, .15, 0), (.24, 1.1, .6), dark); g.box((0, .15, .6), (.2, 1.04, .03), mid); g.cyl((-.03, .02, .62), (-.045, -.1, .84), .014, st); g.ball((-.045, -.1, .86), .042, red, 12); g.cyl((.06, .05, .62), (.075, -.02, .76), .012, st); g.ball((.075, -.02, .775), .03, lite, 10); g.box((0, -.38, .5), (.17, .03, .1), rub); [g.ball((-.05 + i * .05, -.4, .55), .011, emit("#7fd4ff", 2.) if i == 2 else st, 8) for i in range(3)]; g.done(.012)
# two glints on the glass
g = S.geo("glint")
for x, z, l in ((-1.0, 2.02, .34), (-.9, 2.0, .2), (1.13, 1.78, .3)): g.quad([(x, YA - .1, z), (x + .022, YA - .1, z), (x + l * .62 + .022, YA - .1, z + l), (x + l * .62, YA - .1, z + l)], emit("#f4faff", 1.1))
g.done(0)
# dashboard: near layer. We look from the nose, so this is the back of the instruments: hoods, boxes, wires, all dark
g = S.geo("dash"); P = [(x / 12 * 1.5, -1.82 + .2 * (x / 12) ** 2, .62 + .07 * abs(x / 12) ** 2.5) for x in range(-12, 13)]; g.tube(P, .055, rub, 10); g.tube([(x, y + .052, z + .03) for x, y, z in P], .009, red, 6)
for a, b in zip(P, P[1:]): g.quad([(a[0], a[1], a[2]), (b[0], b[1], b[2]), (b[0], b[1] - .1, b[2] - .2), (a[0], a[1] - .1, a[2] - .2)], dark); g.quad([(a[0], a[1] - .1, a[2] - .2), (b[0], b[1] - .1, b[2] - .2), (b[0], b[1] - .02, -1.2), (a[0], a[1] - .02, -1.2)], rub)
g.tube([(x, y - .105, z - .2) for x, y, z in P], .016, mid, 8)
g.done(0); g = S.geo("boxes")
for i, (x, w, z0, h) in enumerate(((-.96, .3, .12, .22), (-.56, .36, .06, .3), (-.1, .3, .1, .24), (.34, .38, .04, .32), (.8, .34, .12, .22), (-.72, .4, -.3, .3), (-.16, .46, -.34, .3), (.42, .4, -.3, .26), (.92, .36, -.34, .32), (-1.1, .26, -.36, .3))):
    g.box((x, -1.95, z0), (w, .16, h), dark if i % 2 else mid); [g.box((x, -2.035, z0 + .05 + k * .035), (w * .6, .012, .012), rub) for k in range(3)]; [g.ball((x + a * (w / 2 - .025), -2.035, z0 + b), .009, st, 6) for a in (-1, 1) for b in (.025, h - .025)]
g.done(.012); g = S.geo("wires")
for x0, z0, x1, z1, c in ((-.82, .2, -.7, .3, red), (-.4, .3, -.24, .28, mid), (.04, .3, .16, .3, mid), (.52, .3, .64, .28, mid), (-.62, .08, -.7, -.02, mid), (.36, .06, .3, -.05, red), (.84, .12, .8, 0, mid), (-.14, .1, -.1, -.04, mid), (-.5, -.12, -.4, -.14, mid), (.1, -.16, .2, -.14, mid), (.64, -.14, .72, -.12, red)): g.tube(smooth([(x0, -2.03, z0), (x0 + (x1 - x0) * .2, -2.1, z0 - .06), (x1 - (x1 - x0) * .2, -2.1, min(z0, z1) - .05), (x1, -2.03, z1)]), .011, c, 6)
g.done(0); g = S.geo("yoke")
for s in (-1, 1):                                                              # steering horns and the hoods of two round instruments
    x = s * SX; g.cyl((x, -1.72, .58), (x, -1.62, .78), .026, dark); g.tube(smooth([(x - .16, -1.62, .93), (x - .165, -1.62, .83), (x - .1, -1.62, .775), (x + .1, -1.62, .775), (x + .165, -1.62, .83), (x + .16, -1.62, .93)]), .024, rub, 10); g.ball((x, -1.64, .78), .045, mid, 14); g.ball((x, -1.685, .78), .018, red, 10); [g.cyl((x + a * .16, -1.62, .86), (x + a * .158, -1.62, .95), .03, dark, seg=10) for a in (-1, 1)]
g.done(.006)
# light: day from above left, blue from below and behind
S.moon((-2.6, -1.6, 4.2), (0, 0, 0), "#f4f8ff", 3.4, 1.2); S.area((2.8, 1.5, 3.0), (0, 0, 1), (2, 2), "#8fb4ff", 160, gloss=False); S.area((0, 5.5, 2.5), (0, 0, 1.0), (4, 2), "#cfe2ff", 220, gloss=True); S.area((0, -4.8, 2.6), (0, .5, .9), (2.4, 1.2), "#b9c9ff", 75, 130, gloss=False); S.ambient("#8fb0f4", .45)
for x in (-SX, SX): print("seat px", [round(v, 1) for v in S.px(x, .25, 1.0)[:2]], "head", [round(v, 1) for v in S.px(x, .45, 1.65)[:2]])
S.finish(expo=1.0, contrast=1.4, haze_k=0, fg=4.0, floor_dark=.45, glow=.2, vig=.12, em_k=.3)
