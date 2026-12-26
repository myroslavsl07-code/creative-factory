"""jungle_night: the jungle in a night storm. Dark trunks, wet leaves, puddles; the sky is empty (sky_storm of the engine, bolts and rain are drawn by the engine)
order for the engine: sky_storm -> bolt -> jungle_night -> the walking beast -> jungle_night_mid (trees and bushes nearer than 15 m) -> heroes -> rain -> jungle_night_fg"""
from lib_b import *
S = Place("jungle_night", horizon=200, floor=322, seed=61); R = S.r; no = Noise(6); r_ = np.random.default_rng(6)
def pool(X, Y): return sum(k * np.exp(-(((X - x + .3 * no(Y * 1.6, x)) / a) ** 2 + ((Y - y + .25 * no(X * 1.3, y)) / b) ** 2) ** 2) for x, y, a, b, k in ((.1, -2.35, 1.1, .5, 1.), (-.72, 1.25, .5, .26, .95), (.62, 1.9, .62, .34, .95), (-.35, 3.3, .75, .55, .95), (.45, 5.4, .95, .9, .95), (-.3, 9, 1.2, 1.6, .9)))
def f(X, Y): return .07 * no.fbm(X * .8, Y * .8, 0, 4) * ss(.3, 2., np.hypot(X * .7, Y)) + (.035 * no.ridge(X * 2.1, Y * 3.2, 4., 4) * ss(-.5, .8, no(X * .9, Y * 1.4, 9.)) + .02 * no.fbm(X * 6, Y * 7, 2., 3)) * (1 - np.clip(pool(X, Y) * 1.6, 0, 1)) + .55 * ss(1.2, 4.5, np.abs(X) - .10 * Y) * ss(-1, 3, Y) - .03 * np.clip(pool(X, Y), 0, 1)
ground(f, wetsand("#18244e", "#050920", 1.3, .55, .03), x=(-22, 22), y=(-5.2, 46), nx=360, ny=520, col=lambda X, Y, Z: np.clip(.34 + .75 * pool(X, Y) + .25 * no.fbm(X, Y * 1.6, 3., 4), 0, 1))
lf, ld, lp, lb = leaf_("#1e5580", .6, .22), leaf_("#143660", .6, .22), leaf_("#24648a", .6, .22), leaf_("#102a50", .5, .25); bk = bark("#33447e", .6, .8, moss="#1d5c80"); bd = bark("#263468", .6)
tr = [tree(8.6, .24, (2.4, 2.1, 1.5), s, 700, .42, (ld, lf)[s % 2], bd) for s in range(4)]; pm = [palm(h, (l, .2), 11, 2.7, s, lp, bd) for s, (h, l) in enumerate(((8.0, 1.2), (6.6, -1.1), (9.2, .5)))]; bb = [bush((1.5, 1.2, 1.1), 420, .38, s + 9, (ld, lf)[s % 2]) for s in range(3)]; pl = [plant(9, 1.4, .23, s, (lf, ld, lp)[s % 3], .8, tilt=(-70, -25)) for s in range(3)]; fr = [fern(12, 1.1, s, (lp, lf)[s % 2], .3) for s in range(2)]
# far: pale shapes in the rain, a gap in the middle where the beast walks and the bolt falls
for x, y, k in ((-9.5, 20, 1.1), (-7.2, 24, 1.15), (-12, 27, 1.25), (-5.6, 30, 1.0), (8.4, 19, 1.1), (6.8, 25, 1.15), (11.5, 26, 1.25), (5.4, 31, .95), (-2.6, 37, .85), (1.4, 38, .8), (3.4, 35, .9), (-9, 34, 1.3), (9, 35, 1.3)): put(tr[R.randrange(4)], (x, y, 0), R.uniform(0, 360), k); R.random() < .75 and put(pm[R.randrange(3)], (x + (1.6 if x < 0 else -1.6), y - 1.5, 0), R.uniform(0, 360), k * R.uniform(.85, 1.1))
for _ in range(34): y = R.uniform(17, 36); x = R.uniform(-.5, .5) * (y - CY) * .95; put(bb[R.randrange(3)], (x, y, .3), R.uniform(0, 360), R.uniform(.8, 1.3))
for o in bpy.context.scene.objects: o.visible_glossy = o.location.y < 12                 # puddles see the sky, not the far trees (their haze is added later)
# middle: trunks at both sides, bushes, creepers
for x, y, k in ((-3.5, 7.0, .95), (-4.9, 9.0, 1.05), (-2.75, 9.2, .8), (3.6, 6.4, .95), (5.0, 8.6, 1.05), (2.9, 9.0, .75)): put(tr[R.randrange(4)], (x, y, 0), R.uniform(0, 360), k)
put(pm[0], (-3.9, 5.2, .1), 10, .82); put(pm[1], (3.5, 5.0, .1), 15, .8)
for sx in (-1, 1):
    for x, y, k in ((1.95, 2.6, .5), (2.5, 3.6, .7), (2.7, 5.0, .75), (3.0, 6.4, .85), (2.4, 7.6, .6), (3.6, 8.2, 1.0), (1.7, 8.8, .5), (.8, 9.2, .42)): put(bb[R.randrange(3)], (sx * x + R.uniform(-.2, .2), y, .2), R.uniform(0, 360), k)
    for x, y, k in ((1.75, 1.75, .6), (2.15, 3.0, .8), (2.4, 4.4, .9), (1.75, 5.6, .6)): put((pl + fr)[R.randrange(5)], (sx * x + R.uniform(-.1, .1), y, .12), R.uniform(0, 360), k)
# the big tree on the left: trunk with fins, a strangler round it; a leaning trunk on the right
TX, TY = -1.95, 2.35; H = np.linspace(-.1, 8, 44); tube(np.stack([TX - .02 * H, TY + 0 * H, H], -1), .46 + .5 * np.exp(-(H + .1) * 1.5), bk, 64, lambda a, u: 1 + (.05 + .2 * np.exp(-u * 7)) * np.cos(a * 6 + u * 2) + .05 * no.fbm(np.cos(a) * 2, np.sin(a) * 2, u * 6, 4)); roots(S, (TX, TY, 0), 6, 1.15, .95, bk, 2, .22, a0=190, span=170)
t = np.linspace(0, 1, 60); tube(np.stack([TX + np.cos(t * 9 + 3.6) * (.53 + .28 * np.exp(-t * 9)), TY + np.sin(t * 9 + 3.6) * (.53 + .28 * np.exp(-t * 9)), t * 6.5], -1), .075 - .03 * t, bd, 8); tube(np.stack([TX + np.cos(-t * 6 + 5.2) * .52, TY + np.sin(-t * 6 + 5.2) * .52, t * 6.5], -1), .05, bd, 8)
P = curve([(2.25, 2.7, -.1), (2.05, 2.75, 1.2), (1.75, 2.9, 2.6), (1.65, 3.2, 4.2), (1.9, 3.4, 6.5)], 9); tube(P, np.linspace(.34, .2, len(P)), bk, 24, lambda a, u: 1 + .08 * np.cos(a * 5 + u * 4) + .25 * np.exp(-u * 12))
vines(S, [(x, y, z) for x, y, z in ((-1.35, 2.2, 5.), (-1.1, 2.6, 5.), (-1.62, 1.9, 5.), (1.45, 2.8, 5.), (1.28, 3.1, 5.), (1.75, 2.5, 5.), (.95, 3.4, 5.2), (-.7, 3.5, 5.2))], (1.2, 2.9), bd, .016, 1.4, 4, lf, .25, .15)
for i in range(12): put(bb[i % 3], (-3.2 + i * .58, R.uniform(1.6, 3.8), 5.35 + .10 * abs(i - 5.5) * -1 + R.uniform(-.1, .4)), R.uniform(0, 360), R.uniform(.55, .85))
gm = vmat("#1d4f7c", "#3a7fae", .4, .3); n = 6000; X, Y = r_.uniform(-7, 7, n), .4 + 12 * r_.uniform(0, 1, n) ** 1.5; keep = (np.abs(X) > .75 + .13 * Y + .5 * no(X, Y * .7)) & (pool(X, Y) < .3); X, Y = X[keep], Y[keep]; blades(np.stack([X, Y, f(X, Y)], -1), r_.uniform(.15, .5, len(X)), gm, None, (0, 0, 1), .014, 3, .7, 4, col=r_.uniform(.3, 1.1, len(X)))
S.rubble((1.25, .9, 0), .3, 12, .1, stone("#4a5c98", .6)); tube([(-1.5, 1.05, .06), (-.95, .85, .1), (-.35, .78, .06)], [.07, .06, .03], bd, 9)
# near the camera: wet leaves in the corners
q = plant(9, 1.05, .19, 5, lb, .8, tilt=(-70, -20)); put(q, (-1.05, -2.35, -.05), 20, .8); put(q, (1.08, -2.5, -.1), 110, .78); q = fern(12, .95, 6, lb, .3, 1.1); put(q, (-.82, -3.0, -.15), 0, .85); put(q, (.86, -3.05, -.18), 40, .8)
# light: a far flash behind the gap: rims on the trunks, a wet path on the mud; soft cold light from above; weak fill
S.area((.3, 13, 6.5), (0, 2, .4), (7, 4), "#9fc4ff", 5200, 150, gloss=False); S.area((.1, 8.0, 3.6), (TX, TY, 1.7), (1.2, 2.6), "#a9d2ff", 620, 60, gloss=False); S.area((-.5, 8.0, 3.8), (1.9, 2.9, 1.7), (1.2, 2.6), "#a9d2ff", 560, 60, gloss=False)
S.area((.1, 1.0, 5.2), (0, 1.0, 0), (1.8, 1.8), "#b4d0ff", 170, 120, gloss=False); S.area((-1.2, -5.2, 3.8), (0, 3, .8), (3, 2), "#7f9cff", 75, 140, gloss=False); S.ambient("#3450b8", .32); skydome(S, power=1.7, top="#0c1536", mid="#4a76d8", low="#9cc0ff")
S.finish(expo=2.0, contrast=1.42, cold=.4, sat=1.12, haze="#3a55c4", haze_from=10, haze_len=16, haze_k=.86, fg=4.0, layers={"_mid": 15.0}, floor_dark=.5, glow=.5, edge=.12, crease=0)
