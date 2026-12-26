"""hill: the round grassy hill with the headquarters on its top: a tent lit from inside, a table, a flag. Evening, a clearing in the jungle in front of it.
(the hill is the back of the beast: the same round shape as beast_lie)"""
from lib_b import *
S = Place("hill", horizon=200, floor=322, seed=51); R = S.r; no = Noise(5); r_ = np.random.default_rng(3)
HX, HY, RH, HH = -.6, 24., 7.3, 7.6                                           # middle, radius, height of the hill
def dome(X, Y): r = np.hypot(X - HX, (Y - HY) * 1.05) / RH * (1 + .035 * no(X * .35, Y * .35)); return HH * np.clip(1 - np.clip(r, 0, 1) ** 2.7, 0, 1) ** .72 + .18 * no.fbm(X * .7, Y * .7, 0, 3) * ss(1.0, .8, r)
def f(X, Y): return np.maximum(dome(X, Y) - .1, .10 * no.fbm(X * .5, Y * .5, 0, 4) * ss(.5, 3, np.hypot(X, Y)) + .25 * ss(3, 7, np.abs(X) - .12 * Y) * ss(2, 6, Y))
def soak(X, Y, Z): return np.clip(.16 + .3 * no.fbm(X * .9, Y * .6, 3., 4), 0, .42)
ground(f, wetsand("#26386e", "#0a1030", 1.2, .9, .1), x=(-18, 18), y=(-5.2, 40), nx=260, ny=360, col=soak)
# grass of the hill: 52 000 blades standing along the slope, the lower ones hang down like fur
n = 52000; a = r_.uniform(0, TAU, n); d = np.sqrt(r_.uniform(0, 1, n)) * .995; X, Y = HX + np.cos(a) * d * RH, HY + np.sin(a) * d * RH / 1.05; keep = np.sin(a) < .35; X, Y = X[keep], Y[keep]; e = .05; Z = dome(X, Y); gx, gy = (dome(X + e, Y) - Z) / e, (dome(X, Y + e) - Z) / e; N = nrm(np.stack([-gx, -gy, np.ones_like(gx) * .9], -1)); D = nrm(np.stack([-gx, -gy, -np.hypot(gx, gy) * .9 - .02], -1) + r_.normal(0, .25, (len(X), 3)))
tuft = ss(-.35, .45, no.fbm(X * 1.1, Y * 1.1, 4., 3)); blades(np.stack([X, Y, Z - .06], -1), (.2 + .36 * tuft) * r_.uniform(.6, 1.25, len(X)), vmat("#347aa8", "#62b0d8", .55, .35), D, N, .036, 2, .62, 1, col=np.clip(.25 + .6 * tuft + r_.normal(0, .15, len(X)), 0, 1.2))
bs = [bush((1.2, 1.1, .85), 420, .3, s, leaf_(("#235f86", "#1b4a72")[s % 2], .6)) for s in range(4)]
for x, y, k in ((-6.4, 21, .8), (-5.4, 20.4, 1.05), (-3.9, 18.2, .85), (4.6, 20.3, 1.1), (5.7, 21.6, .85), (2.7, 18.0, .75), (-1.6, 17.3, .6), (-4.8, 21.8, .7), (3.6, 21.9, .7), (1.2, 19.0, .5), (-2.6, 19.6, .5), (3.4, 17.6, .55), (.2, 17.1, .5), (-5.0, 18.6, .6)):
    z = float(dome(np.array(x), np.array(y))); put(bs[R.randrange(4)], (x, y - .1, z + .2 * k), R.uniform(0, 360), k * .9); R.random() < .4 and put(bs[R.randrange(4)], (x + .8 * k, y, float(dome(np.array(x + .8 * k), np.array(y))) + .1), R.uniform(0, 360), k * .55)
# headquarters: ridge tent with light inside, a flag, a long table with a map, a lamp on a pole
TX, TY = HX - .55, HY - 1.2; tz = HH - .12; cv = cloth("#8fa6e0", .5, stripe="#5870c0", stripe_w=.42); W, L_, HT = 2.0, 2.0, 2.75; g = S.geo("tent"); q = lambda x, y, z: (TX + x, TY + y, tz + z)
m = 12; sag = lambda t: .10 * math.sin(t * math.pi)
for sx in (-1, 1): [g.quad([q(sx * W * (1 - t0) - sx * sag(t0), -L_, HT * t0), q(sx * W * (1 - t1) - sx * sag(t1), -L_, HT * t1), q(sx * W * (1 - t1) - sx * sag(t1), L_, HT * t1), q(sx * W * (1 - t0) - sx * sag(t0), L_, HT * t0)], cv) for t0, t1 in [(i / m, (i + 1) / m) for i in range(m)]]
g.done(0); g = S.geo("flap"); fl = cloth("#7088d0", .6)
for sx in (-1, 1): g.quad([q(sx * W * .98, -L_, 0), q(sx * .62, -L_ - .18, 0), q(sx * .06, -L_ - .04, HT * .9), q(sx * .02, -L_, HT * .98)], fl)
g.done(0); S.box(q(0, .4, .02), (2.6, .05, 1.9), emit("#8fe4ff", 2.6), bevel=0); S.point(q(0, -1.2, .9), "#8fdcff", 260, .3); S.point(q(0, -2.9, .8), "#8fdcff", 90, .3)
S.cyl(q(0, -L_ - .02, 0), q(0, -L_ - .02, HT + 1.35), .045, steel()); g = S.geo("flag"); rd = cloth("#a3173a", .5); P = [(TX + .04 + i * .12, TY - L_ + .10 * math.sin(i * 1.1), tz + HT + 1.3 - .012 * i * i) for i in range(10)]; [g.quad([(a[0], a[1], a[2] - .56 + .03 * i), (b[0], b[1], b[2] - .56 + .03 * (i + 1)), b, a], rd) for i, (a, b) in enumerate(zip(P, P[1:]))]; g.done(0)
bx, by = HX + 2.35, HY - 2.6; bz = float(dome(np.array(bx), np.array(by))) - .02; wd = wood("#7388d0", plank=.2); g = S.geo("table"); g.box((bx, by, bz + .86), (2.3, .95, .12), wd); [g.box((bx + x, by + y, bz - .5), (.13, .13, 1.4), wd) for x in (-1., 1.) for y in (-.35, .35)]; g.box((bx - .1, by, bz + .98), (1.3, .7, .03), emit("#bcd8ff", .5)); g.box((bx + .75, by, bz + .98), (.3, .3, .34), paint("#1b2750")); g.done(.01)
S.cyl((bx + 1.6, by, bz - .4), (bx + 1.6, by, bz + 2.3), .05, steel()); S.box((bx + 1.6, by, bz + 2.3), (.26, .26, .34), emit("#a9ecff", 7), bevel=.02); S.point((bx + 1.35, by - .4, bz + 2.2), "#8fdcff", 150, .2)
# the jungle round the clearing
lf, ld, lp = leaf_("#245f86", .6), leaf_("#183f6a", .6), leaf_("#2a6c92", .6); tr = [tree(8., .24, (2.6, 2.3, 1.7), s, 800, .42, (ld, lf)[s % 2]) for s in range(4)]; pm = [palm(h, (l, .2), 11, 2.7, s, lp) for s, (h, l) in enumerate(((7.5, 1.1), (6.2, -1.)))]; bb = [bush((1.5, 1.2, 1.1), 420, .36, s + 9, (ld, lf)[s % 2]) for s in range(3)]; pl = [plant(9, 1.3, .2, s, (lf, ld)[s % 2], .8, tilt=(-70, -25)) for s in range(2)]
for sx in (-1, 1):
    for x, y, k in ((3.6, 6.5, .72), (4.6, 9.5, .85), (6.2, 13, .95), (8.2, 17, 1.0), (10.2, 21, 1.05), (12, 27, 1.1), (14.5, 31, 1.15), (10, 32, 1.1), (6.4, 34, 1.1), (2.5, 36, 1.0)): put(tr[R.randrange(4)], (sx * x + R.uniform(-.4, .4), y, 0), R.uniform(0, 360), k * R.uniform(.9, 1.08)); (R.random() < .5 and y > 8) and put(pm[R.randrange(2)], (sx * (x - .5), y - 1, 0), R.uniform(0, 360), k)
    for y in [3.4 + i * 1.7 for i in range(15)]: put(bb[R.randrange(3)], (sx * (2.55 + .33 * y + R.uniform(-.2, .5)), y, .35), R.uniform(0, 360), R.uniform(.55, .85) * (1 + .02 * y)); y < 12 and put(pl[R.randrange(2)], (sx * (2.1 + .30 * y), y - .4, 0), R.uniform(0, 360), R.uniform(.5, .8))
gm = vmat("#2a6490", "#4f9ac4", .6, .3); n = 9000; X, Y = r_.uniform(-8, 8, n), .5 + 16 * r_.uniform(0, 1, n) ** 1.5; path = np.abs(X + .5 * np.sin(Y * .35) - .1) / (.9 + .05 * Y); keep = (no.fbm(X * .8, Y * .5, 7., 2) + .55 * path > .35); X, Y = X[keep], Y[keep]; blades(np.stack([X, Y, f(X, Y)], -1), r_.uniform(.12, .42, len(X)), gm, None, (0, 0, 1), .014, 3, .6, 4, col=r_.uniform(.3, 1.1, len(X)))
n = 2600; X, Y = r_.uniform(-1.2, 1.2, n), r_.uniform(-3.6, -.7, n); keep = np.abs(X + .1) + .22 * no(X * 2, Y * 2) > .62 + .1 * Y + .3; X, Y = X[keep], Y[keep]; blades(np.stack([X, Y, f(X, Y)], -1), r_.uniform(.08, .26, len(X)), vmat("#1d4a72", "#2f7099", .6, .3), None, (0, 0, 1), .008, 3, .7, 5, col=r_.uniform(.3, 1., len(X)))
fr = fern(12, .95, 3, ld, .3, 1.1); put(fr, (-1.02, -2.75, -.12), 10, .9); put(fr, (1.08, -2.8, -.14), 130, .8)
# light: the moon from the right behind, blue evening from above, weak fill
S.moon((3.4, 5.2, 5.2), (0, 0, 0), "#dcebff", 9, 1.5).visible_glossy = False; S.area((-10, 8, 16), (-1, 23, 4), (6, 6), "#a9c4ff", 13000, 120, gloss=False); S.area((-1.6, -5.2, 4.0), (0, 3, .6), (3, 2), "#8fa8ff", 110, 140, gloss=False); S.ambient("#3f58c8", .3); skydome(S, power=.5, moon=(200, 96), mpow=4)
q0 = S.px(TX, TY - L_, tz + 1.2); q1 = S.px(bx, by - .4, bz + 1.0); q2 = S.px(HX, HY, HH); print("tent", [round(v, 1) for v in q0], "table", [round(v, 1) for v in q1], "top", [round(v, 1) for v in q2], "left/right foot", round(S.px(HX - RH, HY, 0)[0]), round(S.px(HX + RH, HY, 0)[0]))
S.finish(expo=1.5, contrast=1.4, haze="#4a72d8", haze_from=12, haze_len=26, haze_k=.5, fg=4.0, floor_dark=.4, glow=.5, edge=.3, crease=0)
