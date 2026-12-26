"""lagoon: the shore of the lagoon at night. Wet sand in front, black water like a mirror, the jungle stands like a wall round the bay, the moon over it"""
from lib_b import *
S = Place("lagoon", horizon=200, floor=322, seed=21); R = S.r; no = Noise(7); WL = -.03

def shore(X): return .78 + .55 * np.sin(X * .75 + .9) - .34 * X + .16 * no.fbm(X * .8, 3.3)                    # y of the water line: the sand runs to the left along the jungle
def bay(Y): return -2.35 - .16 * (Y - 2) + .012 * (Y - 2) ** 2                                                      # x of the edge of the jungle on the left
def f(X, Y): d = np.maximum(shore(X) - Y, (bay(Y) + 1.25 - X) * .8); return WL + np.clip(d, -3, 1.) * .05 + .5 * ss(0, 4, bay(Y) - X) + .006 * no.fbm(X * 3, Y * 7, 0, 3) * ss(.2, .8, d)
def soak(X, Y, Z): d = np.maximum(shore(X) - Y, (bay(Y) + 1.25 - X) * .8); return np.clip(.62 * ss(1.15, -.1, d) + 1.2 * ss(-.12, .3, no.fbm(X * .5 + 4.1, Y * 1.25 + 2.2, 2., 3)) * ss(-.75, -1.5, Y) * ss(-.9, -.1, X + .5 * no(Y, 3.)) + .12, 0, 1)
ground(f, wetsand("#34447e", "#070d26", rough=.62), x=(-9, 9), y=(-5.2, 34), nx=260, ny=320, col=soak)
# the water: mirror; a broken line of foam where it meets the sand
t = T("mirror"); q = t.vm("MULTIPLY", t.n("TexCoord", 3), (.35, 1., 1.)); w = dashes(t, S, 24, 2.6, .42, .6); m = t.out("#040818", t.mr(w, 0, 1, .015, .05), normal=t.bump(t.add(t.noise(q, 1.6, 2, .5), t.mul(w, .12)), 1., .006), Specular_IOR_Level=.75)
S.floor(m, (-60, 60), (-5, 90), WL, .02)
xs = np.linspace(-4, 5, 420); ys = shore(xs) + .012 * no(xs * 9, 1.); keep = no.fbm(xs * 1.9, 8.) > -.02; g = S.geo("foam"); fm = emit("#9fc0ff", .22)
for i in range(len(xs) - 1):
    if keep[i]: a = .02 + .018 * no(xs[i] * 5, 4.); g.quad([(xs[i], ys[i] - a, WL + .006), (xs[i + 1], ys[i + 1] - a, WL + .006), (xs[i + 1], ys[i + 1] + a, WL + .006), (xs[i], ys[i] + a, WL + .006)], fm)
g.done(0)
# the jungle: three rows of trees round the bay
lf, ld, lp = leaf_("#245f86", .6), leaf_("#1b4470", .6), leaf_("#2a6c92", .6); tr = [tree(6.2, .2, (2.3, 2., 1.5), s, 800, .36, (lf, ld)[s % 2], flare=2.) for s in range(4)]; pm = [palm(h, (l, .2), 11, 2.5, s, lp, r=.13) for s, (h, l) in enumerate(((6.6, 1.), (5.4, -.9), (7.4, .5)))]; bs = [bush((1.3, 1.1, .95), 460, .32, s, (ld, lf)[s % 2]) for s in range(4)]
P = [(-3.3, 3.2), (-3.7, 6), (-4.1, 9), (-4.1, 12.5), (-3.2, 16.5), (-1.2, 20), (2.0, 22.5), (5.6, 24.5), (9.5, 26), (14, 27), (19, 28)]; C = curve([(x, y, 0) for x, y in P], 7)
for i, (x, y, _) in enumerate(C):                                                                 # a hedge of bushes four storeys high, trees and palms stick out of it
    k = 1.15 if y > 5 else .7; out = (-1, 0) if y < 14 else (0, 1)
    k *= float(np.interp(x, (-4, -1, 3, 9, 20), (1., .98, .74, .62, .66))); pass
    for j, z in enumerate((.35, 1.35, 2.4, 3.4) if y > 4 else (.3, 1.1)): o = .42 * j + R.uniform(-.25, .3); put(bs[R.randrange(4)], (x + out[0] * o + R.uniform(-.3, .3), y + out[1] * o + R.uniform(-.2, .2), z * k), R.uniform(0, 360), R.uniform(.85, 1.25) * k * (1 - .06 * j))
    if i % 3 == 0: put(tr[R.randrange(4)], (x + out[0] * 1.6 + R.uniform(-.5, .5), y + out[1] * 1.6, 0), R.uniform(0, 360), R.uniform(.62, .8) * k)
    if i % 3 == 1 and y > 4: put(pm[R.randrange(3)], (x + out[0] * .9, y + out[1] * .7, 0), R.uniform(-60, 60) - (0 if y < 14 else 90), R.uniform(.7, 1.) * k)
for x, y, k in ((-7.5, 15, 1.2), (-6.0, 21, 1.4), (-2.8, 26, 1.25)): put(tr[R.randrange(4)], (x, y, 0), R.uniform(0, 360), k); put(pm[R.randrange(3)], (x + 1.8, y + .5, 0), R.uniform(0, 360), k); [put(bs[R.randrange(4)], (x + q, y, 3.8 * k), 0, 1.9) for q in (-1.5, 1, 3)]
# the thing of the place: two palms that lean over the water on the left; stones; a drift log
put(palm(4.7, (1.55, .1), 12, 2.0, 5, lp, bark("#5a6ca6", .3), .12, 2, .62, .042), (-2.35, 2.1, .1), 4); put(palm(3.7, (.95, -.1), 11, 1.7, 8, lp, bark("#5a6ca6", .3), .1, 1, .55, .04), (-2.25, 2.9, .1), -14)
st = stone("#4a5c98", .55); rk = [rockm(1., s, st, rough=.42) for s in range(3)]
for x, y, k, r in ((1.75, 1.35, .3, 20), (2.12, 1.6, .2, 70), (1.42, .98, .13, 0), (-1.72, .9, .16, 40)): put(rk[r % 3], (x, y, .0), r, k)
tube([(.72, -2.5, .06), (1.0, -2.2, .1), (1.35, -2.0, .13), (1.8, -1.9, .2)], [.05, .1, .12, .13], bark("#3a4a86", .5, deep=.6), 10, lambda a, u: 1 + .12 * np.sin(a * 3 + u * 6)); tube([(1.05, -2.2, .16), (.98, -2.32, .34), (.86, -2.36, .46)], [.045, .03, .012], bark("#3a4a86", .5), 7)
fr = fern(12, .95, 3, leaf_("#1d4e78"), .3, 1.1); put(fr, (-1.02, -2.7, -.04), 20); put(fr, (-.86, -3.05, -.1), 80, .8)
# light: moon from behind, weak blue from the camera side
S.moon((2.2, 8.4, 6.8), (0, 0, 0), "#dcebff", 7, 1.5).visible_glossy = False; S.area((-4, 9, 15), (2, 20, 0), (12, 8), "#a9c6ff", 7000, 120, gloss=False); S.area((-2.5, -5.2, 4.4), (0, 4, .6), (3, 2), "#8fa8ff", 30, 140, gloss=False); S.ambient("#3f58c8", .22); skydome(S, power=.62, moon=(200, 96), mpow=5)
S.finish(expo=1.7, contrast=1.35, haze="#4a72d0", haze_from=10, haze_len=22, haze_k=.56, fg=4.0, floor_dark=.4, glow=.5, edge=.22, crease=0, spot=[(165, 229, 120, 6, 1.1)])
