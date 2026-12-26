"""cave: a dead end. Left at the back the way out, closed by a wall of rain; the clean wall on the right is for the shadow of the monster; a puddle in front for its reflection"""
from lib_b import *
S = Place("cave", horizon=200, floor=322, seed=71); R = S.r; no = Noise(8); r_ = np.random.default_rng(8)
def air(X, Y, Z):
    hw = 2.2 - .10 * (Y - 0) * (Y < 0) * 0 + .15 * np.sin(Y * .9 + 1); top = 3.05 + .16 * np.sin(Y * 1.3); d1 = ((np.abs(X - .15) / hw) ** 2.6 + (np.abs(Z - .75) / (top - .75)) ** 2.6) ** (1 / 2.6); d1 = (d1 - 1) * 1.7
    d = smax(d1, Y - 3.1 - .10 * np.sin(X * 1.7 + .5) + .22 * np.clip(Z - 1.6, 0, 9) ** 1.5 * .6, .7); ax = -1.42 - .13 * (Y - 3)
    p = (((np.abs(X - ax - .10 * (Z - 1.)) / (.86 - .10 * (Z - .6))) ** 2.8 + (np.abs(Z - .8) / 1.92) ** 2.8) ** (1 / 2.8) - 1) * .8; p = smax(p, 2.0 - Y, .3); return smin(d, p, .28)
V, F_ = iso(air, (-3.2, -5.2, -.5), (3.2, 5.0, 3.9), .055, flip=True); N = vnorm(V, F_); x, y, z = V.T
calm = ss(-.5, .1, x) * ss(2.35, 2.75, y) * ss(3.0, 2.5, z); k = 1 - .84 * calm
V = V + N * ((.22 * no.ridge(x * .75, y * .75, z * .6, 4) + .16 * no.ridge(x * 1.7 + 3, y * 1.7, z * 1.5, 4) + .045 * no.ridge(x * 4.2, y * 4.2, z * 3.1, 3)) * k)[:, None]
rock = stone("#44558f", .72, .8, .0, bump=1.); put(data("cave", V, F_, rock, True))
def pool(X, Y): return np.exp(-(((X - .06 + .2 * no(Y * 1.4, 1.)) / 1.08) ** 2 + ((Y + .84 + .10 * no(X * 1.6, 5.)) / .56) ** 2) ** 2)
def run(X, Y): return np.exp(-((X + 1.28 - .55 * ss(2.4, -.4, Y) + .16 * np.sin(Y * 2.6 + 1)) / (.15 + .10 * ss(1.5, 3.2, Y) + .05 * no(Y * 2., 8.))) ** 2) * ss(-.6, -.2, Y)     # a stream runs in from the rain
def f(X, Y): w = np.clip(np.maximum(pool(X, Y), run(X, Y)), 0, 1); return .03 + .05 * no.fbm(X * 1.1, Y * 1.1, 2., 4) * (1 - w) + .5 * ss(1.35, 2.6, np.abs(X - .15)) + .35 * ss(2.4, 3.4, Y) * ss(-.7, -.2, X) - .09 * w + .02 * no.ridge(X * 3, Y * 3, 5., 3) * (1 - w)
ground(f, wetsand("#2c3a70", "#0a1130", 1.5, .5, .3), x=(-3, 3), y=(-5.2, 5), nx=420, ny=620, col=lambda X, Y, Z: np.clip(.2 + .5 * np.maximum(pool(X, Y), run(X, Y)) + .2 * no.fbm(X * 1.3, Y * 1.3, 3., 4), 0, 1))
put(grid("water", np.array([[(-3, -2.2, 0), (3, -2.2, 0)], [(-3, 4.6, 0), (3, 4.6, 0)]], float), mirror("#060c26", .62, .012, .0008, 5.)))
# boulders, stalactites
rk = [rockm(1., s, rock, 4, .38, (1., .9, .75)) for s in range(5)]
for i, (x_, y_, s) in enumerate(((1.72, 2.35, .42), (2.05, 1.5, .52), (1.28, 2.75, .24), (1.95, .55, .34), (-2.15, .9, .5), (-1.85, 1.9, .3), (-.42, 3.0, .26), (-.66, 2.72, .15), (1.5, 1.85, .16))): put(rk[i % 5], (x_, y_, f(np.array(x_), np.array(y_)) + s * .25), R.uniform(0, 360), s)
g = []
for i in range(46):
    big = i < 9; x_, y_ = (R.choice((-1, 1)) * R.uniform(.9, 2.1) + .2, R.uniform(.6, 2.6)) if big else (R.uniform(-2.0, 2.2), R.uniform(.2, 2.9)); l = R.uniform(.55, 1.05) if big else R.uniform(.12, .42); t = np.linspace(0, 1, 12); w = R.uniform(-.02, .02); q = np.stack([x_ + w * t, y_ + 0 * t, 3.32 - l * t - .12 * (abs(x_) > 1.4) - .22 * (abs(x_) > 1.8)], -1); g.append((tubep(q, .01 + l * (.17 if big else .13) * (1 - t) ** 1.25, 11, lambda a, u: 1 + .16 * np.sin(a * 3 + u * 5) + .08 * np.sin(u * 31 + a)).reshape(-1, 3), quads(12, 11, True)))
put(data("stal", *join(g), rock, True))
# near the camera: rocks in the corners
for x_, y_, z_, s in ((-1.05, -2.5, -.12, .34), (1.08, -2.35, -.14, .4), (-.78, -3.0, -.2, .2), (.74, -2.9, -.24, .22)): put(rk[R.randrange(5)], (x_, y_, z_), R.uniform(0, 360), s)
# outside: glowing mist, black palms, two sheets of falling water
def misty(top, low):
    t = T("mist"); z = t.sep(t.n("NewGeometry", 0), 2); k = t.mr(z, 0, 3.4); c = t.mix(k, low, top); return t.out("#000000", 1., emit=c, power=1.)
S.panel((-2.2, 8.5, 1.7), (7, 5), misty("#0c1850", "#3a62d8")) if hasattr(S, "panel") else put(grid("mist", np.array([[(-6, 8.5, -.5), (2, 8.5, -.5)], [(-6, 8.5, 5), (2, 8.5, 5)]], float), misty("#0c1850", "#3a62d8")))
blk = emit("#0c1640", 1.); pm = [palm(3.4, (.5, .1), 10, 1.5, s, blk, blk, r=.09) for s in range(2)]; put(pm[0], (-3.0, 7.6, -.2), 20, 1.); put(pm[1], (-1.75, 7.9, -.3), 160, .92); put(bush((1.2, .8, .6), 260, .3, 3, blk), (-2.6, 7.2, .1)); put(bush((.9, .8, .5), 260, .3, 4, blk), (-1.5, 7.3, .05))
@material
def curtain(seed, power, a, b, fx=26.):
    t = T("curtain"); p = t.n("NewGeometry", 0); x_, z_ = t.sep(p, 0), t.sep(p, 2); n = t.noise(t.xyz(t.mul(x_, fx), seed, t.mul(z_, .75)), 1., 3, .55); m = t.noise(t.xyz(t.mul(x_, fx * 3.3), seed + 5., t.mul(z_, 1.6)), 1., 2, .5); k = t.mr(t.add(t.mul(n, .7), t.mul(m, .3)), a, b, 0, 1, True)
    t.n("OutputMaterial", None, Surface=t.n("MixShader", i0=t.mul(k, .85), i1=t.n("BsdfTransparent"), i2=t.n("Emission", Color="#cfe4ff", Strength=power))); return t.m
for i, (yy, pw, a, b) in enumerate(((4.35, .3, .48, .70), (4.0, .95, .54, .72))): o = put(grid("rain", np.array([[(-3.4, yy, -.2), (.4, yy, -.2)], [(-3.4, yy, 4), (.4, yy, 4)]], float), curtain(3. + i * 7, pw, a, b, 22. + 12 * i))); o.visible_shadow = False; o.visible_diffuse = False
@material
def spray():
    t = T("spray"); p = t.n("NewGeometry", 0); x_, z_ = t.sep(p, 0), t.sep(p, 2); k = t.mul(t.mr(z_, .02, .62, .8, 0, True), t.mr(t.noise(t.xyz(t.mul(x_, 2.2), 0., t.mul(z_, 2.6)), 1., 4, .6), .3, .7, .25, 1.)); t.n("OutputMaterial", None, Surface=t.n("MixShader", i0=k, i1=t.n("BsdfTransparent"), i2=t.n("Emission", Color="#a9c9ff", Strength=.62))); return t.m
for yy in (3.9, 3.5): o = put(grid("spray", np.array([[(-3.4, yy, -.1), (-.4, yy, -.1)], [(-3.4, yy, .8), (-.4, yy, .8)]], float), spray())); o.visible_shadow = o.visible_diffuse = False
# light: comes in through the rain, falls on the floor and on the clean wall
S.area((-1.75, 3.7, 2.1), (-.5, .2, .1), (1.0, 1.6), "#a9ccff", 210, 110, gloss=False); S.area((-1.05, .4, 2.0), (.95, 3.1, 1.45), (.5, .9), "#8fb8ff", 88, 84, gloss=False); S.area((-1.3, -1.2, 2.6), (.2, .3, .4), (1.2, 1.2), "#9fb8ff", 34, 120, gloss=False); S.area((1.6, -4.6, 2.6), (.6, 1.5, 1.0), (2, 2), "#6f78e6", 26, 130, gloss=False); S.ambient("#3450b8", .12)
S.finish(expo=1.7, contrast=1.4, haze="#2f4cb0", haze_from=7, haze_len=9, haze_k=.18, fg=4.0, floor_dark=.3, glow=.55, edge=.3, crease=0)
if __name__ == "__main__":                                                   # outlines for the engine: the way out and the puddle, px of the 270 x 480 grid
    import cv2, post
    _, Z, _, _ = post.load(os.path.join(post.RAW, "cave" + ("_prev" if "prev" in sys.argv else "") + ".exr")); k = Z.shape[0] // 480; m = (Z > 9.2).astype(np.uint8); vv, uu = np.mgrid[0:Z.shape[0], 0:Z.shape[1]]; vv, uu = (vv + .5) / k, (uu + .5) / k
    d = (S.h) * F / np.maximum(vv - 200, 1e-3); wx, wy = (uu - 135) * d / F, d + CY; w = ((vv > 322) & (np.abs(d - Z) < .02) & (f(wx, np.minimum(wy, 9.)) < 0)).astype(np.uint8)
    for n, q in (("rain", m), ("puddle", w)):
        c = max(cv2.findContours(cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); print(n, (cv2.approxPolyDP(c, 1.6 * k, True)[:, 0] / k).round().astype(int).tolist())
