"""hill_top: on the top of the hill, at the table of the headquarters (episodes 13, 14): lit tent on the left, table on the right, the dark jungle and the sea far below. Evening
hill_burnt: the same view after the backpack went off (python p_hill_top.py burnt): tent black with soot, table broken, the turf blown off. Under it there is no earth, there is fur"""
from lib_b import *
B = "burnt" in sys.argv; sys.argv = [q for q in sys.argv if q != "burnt"]
S = Place("hill_burnt" if B else "hill_top", horizon=200, floor=322, seed=71); R = S.r; no = Noise(17); r_ = np.random.default_rng(17)


@material
def canvas(color="#6c83c6", back="#7ea2f4", tr=.5, axis=1, step=.92, wet=.35, soot=0.):
    """tent cloth: seams, damp streaks, light inside shines through it. soot 0..1: black from below"""
    t = T("canvas", None); p = t.n("NewGeometry", 0); a = t.sep(p, axis); s = t.mr(t.mt("ABSOLUTE", t.add(t.mt("FRACT", t.mt("DIVIDE", t.add(a, 20.31), step)), -.5)), .455, .468, 0, 1, True); v = t.xyz(t.mul(t.sep(p, 0), 2.6), t.mul(t.sep(p, 1), 2.6), t.mul(t.sep(p, 2), .55)); n = t.noise(v, 1.3, 5, .62); m = t.noise(p, 2.1, 5, .6); w = t.mr(n, .46, .66, 0, wet, True)
    k = t.mul(t.mul(t.mr(m, .28, .72, .72, 1.12), t.mr(s, 0, 1, 1, .55)), t.mr(w, 0, 1, 1, .45)); h = t.add(t.mul(t.noise(p, 90, 2, .5), .25), t.add(t.mul(t.noise(t.vm("MULTIPLY", p, (1., .5, 1.)), 4.2, 4, .6), 1.6), t.mul(s, .5)))
    sk = t.mr(t.add(t.noise(p, 1.5, 6, .7), t.mul(t.sep(p, 2), -.09)), .24, .44, 1., 1 - soot, True) if soot else 1.; k = t.mul(k, sk)
    b = t.bump(h, .7, .02); t.n("OutputMaterial", None, Surface=t.n("MixShader", i0=tr, i1=t.n("BsdfDiffuse", Color=t.shade(color, k), Normal=b), i2=t.n("BsdfTranslucent", Color=t.shade(back, t.mul(t.mul(t.mr(m, .28, .72, .75, 1.1), t.mr(s, 0, 1, 1, .3)), sk)), Normal=b))); return t.m


# ---- the round top: flat where people stand, then it falls away on all sides
CX_, CYY = .1, 1.0; HC = (.06, -.5, 1.42, 2.95)
def top(X, Y): r = np.hypot((X - CX_) * .92, np.where(Y > CYY, Y - CYY, (Y - CYY) * .35)); return -.0135 * np.clip(r - 2.6, 0, None) ** 2.35
def hole(X, Y): return np.hypot((X - HC[0]) / HC[2], (Y - HC[1]) / HC[3]) + .16 * no(X * .9, Y * .9, 5.) + .07 * no(X * 2.7, Y * 2.7, 1.)                                        # < 1: the turf is gone
def f(X, Y): z = top(X, Y) + .035 * no.fbm(X * .9, Y * .9, 0, 4) * ss(.6, 1.6, np.abs(X)); return z - (ss(1.06, .92, hole(X, Y)) * .16 if B else 0)
ground(f, soil("#1d2c5e" if B else "#26396e", "#0a1232", .4, .8, 1.2, .8), x=(-9, 9), y=(-5.2, 11), nx=300, ny=330, col=lambda X, Y, Z: np.clip(.32 + .3 * no.fbm(X, Y, 3., 4), 0, 1))
# grass: short and trodden on the way from the tent to the table, thick on the edge
G = vmat("#2f769f", "#64b4d8", .55, .35); n = 105000; Y = -4.7 + 12.2 * r_.uniform(0, 1, n) ** 1.25; X = r_.uniform(-1, 1, n) * (.34 * (Y + 5.46) + 1.1); path = np.minimum(np.hypot((X - .1) / 1.25, (Y + .6) / 2.6), np.abs(X + .55 + .22 * (Y - 2)) / .55 + 3 * ss(3.9, 4.4, Y)) + .30 * no(X * 1.3, Y * 1.3); h_ = .060 + .15 * ss(.75, 1.35, path) + .10 * ss(4, 6.5, Y); tf = ss(-.4, .5, no.fbm(X * 1.4, Y * 1.4, 4., 3)); keep = r_.uniform(0, 1, n) < .72 + .28 * ss(.6, 1.1, path)
if B: keep &= hole(X, Y) > 1.02
X, Y, h_, tf = X[keep], Y[keep], h_[keep], tf[keep]; blades(np.stack([X, Y, f(X, Y) - .01], -1), h_ * (.55 + .7 * tf) * r_.uniform(.6, 1.25, len(X)), G, None, (0, 0, 1), .0055 + .0011 * (Y + 5.46), 3, .62, 1, col=np.clip(.30 + .55 * tf + r_.normal(0, .08, len(X)), 0, 1.2) * (.62 if B else 1))
n = 70000; Y = -4.6 + 5.6 * r_.uniform(0, 1, n) ** .9; X = r_.uniform(-1, 1, n) * (.30 * (Y + 5.46) + .25); k = hole(X, Y) > 1.02 if B else np.ones(n, bool); X, Y = X[k], Y[k]; tf = ss(-.4, .5, no.fbm(X * 1.4, Y * 1.4, 4., 3)); blades(np.stack([X, Y, f(X, Y) - .01], -1), (.05 + .06 * tf) * r_.uniform(.6, 1.3, len(X)), G, None, (0, 0, 1), .0032 + .0011 * (Y + 5.46), 3, .70, 6, col=np.clip(.34 + .5 * tf + r_.normal(0, .06, len(X)), 0, 1.1) * (.62 if B else 1))    # short turf near the camera
# ---- far below: tops of the jungle in rows, the sea, a paler island on the horizon
lf, ld = leaf_("#1d5680", .6), leaf_("#143c66", .6); bb = [bush((1.7, 1.5, 1.0), 620, .34, s + 3, (ld, lf)[s % 2]) for s in range(4)]; pm = [palm(5.2, (l, .2), 11, 2.5, s + 2, lf) for s, l in enumerate((1., -.8))]
for y, z, k, st in ((13., -1.55, 1.25, 1.5), (18., -1.85, 1.6, 2.0), (25., -2.2, 2.1, 2.7), (35., -2.75, 2.8, 3.6), (50., -3.2, 3.6, 4.8)):
    w = .30 * (y + 5.46) + 2
    for x in np.arange(-w, w, st): put(bb[R.randrange(4)], (x + R.uniform(-.4, .4) * st, y + R.uniform(-1.5, 1.5), z + R.uniform(-.25, .35) * k), R.uniform(0, 360), k * R.uniform(.85, 1.15))
for x, y, z, k in ((3.9, 13.5, -4.4, 1.), (1.6, 19., -5.2, 1.05), (-7.6, 22, -5.0, 1.2), (9.6, 27, -5.2, 1.35)): put(pm[R.randrange(2)], (x, y, z), R.uniform(0, 360), k)
sea = put(grid("sea", np.stack([*np.meshgrid(np.linspace(-120, 120, 3), np.linspace(58, 900, 3), indexing="ij"), np.full((3, 3), -7.)], -1), water("#0d2168", .22, .5, .35, (.35, 1.6, 1.), .8), col=None))
# ---- the tent: ridge along y, the way in looks at us
TX, TY0, TY1, HW, HT, HS = -1.86, 3.5, 6.9, 1.72, 2.72, .42; tz = float(top(np.array(TX), np.array(TY0))) - .04; cv = dict(soot=.93, tr=.42, back="#3c52a4") if B else {}; Q = lambda P: put(P); wd, rp = wood("#5a6496", 0, rough=.7), cloth("#aebfe8", 0)
def tear(P, m, n, k=.0):
    """faces of a grid without the burnt holes"""
    F_ = quads(m, n)
    if not B: return F_
    c = P.reshape(-1, 3)[F_].mean(1); q = no.fbm(c[:, 0] * 1.15 + 3, c[:, 1] * 1.15, c[:, 2] * 1.15 + k, 4); return F_[q < .30]
y = np.linspace(TY0 - .10, TY1, 90)[:, None]; u = np.linspace(0, 1, 40)[None]; bay = np.abs(np.sin(np.pi * (y - TY0) / 1.75))
for sx in (-1, 1):                                                            # two slopes that come down to a low wall, scalloped edge over it
    sg = np.sin(np.pi * u) * (.05 + .10 * bay) * (1.7 if B else 1); X = np.broadcast_to(TX + sx * (HW + .10) * (1 - u), (90, 40)); Yg = np.broadcast_to(y, (90, 40)); Z = tz + HS + (HT - HS) * u - sg + .016 * no.fbm(X * 1.6, Yg * 1.3, u * 3, 4); P = np.stack([X, Yg, Z], -1); put(data("roof", P, tear(P, 90, 40, sx), canvas(axis=1, **cv)))
    v = np.linspace(0, 1, 14)[None]; P = np.stack([np.broadcast_to(TX + sx * (HW + .02) + .02 * np.sin(y * 13), (90, 14)), np.broadcast_to(y, (90, 14)), np.broadcast_to(tz - .2 + (HS + .2) * v, (90, 14))], -1); put(data("wall", P, tear(P, 90, 14, 7.), canvas(axis=1, **cv)))
OX, OW, OH = TX + .10, .62, 1.98; half = lambda z: OW * np.clip(1 - np.clip(z / OH, 0, 1), 0, 1) ** .60 * (1 - .10 * np.sin(z * 5))
gx = np.linspace(TX - HW, TX + HW, 110); tp = HS + (HT - HS) * (1 - np.abs(gx - TX) / HW) - .03; t = np.linspace(0, 1, 70)[:, None]; Zr = t * np.clip(tp, .05, 9)[None]; X = np.repeat(gx[None], 70, 0); Yf = TY0 + .025 * no.fbm(X * 1.5, Zr * 1.5, 0., 4) + .025 * np.sin(X * 15 + 2 * no(X, Zr * .7)) * (1 - t) ** .5 - .06 * np.exp(-((np.abs(X - OX) - half(Zr)) / .12) ** 2); P = np.stack([X, Yf, Zr + tz], -1)
F_ = quads(70, 110); c = P.reshape(-1, 3)[F_].mean(1); keep = (np.abs(c[:, 0] - OX) > half(c[:, 2] - tz)) | (c[:, 2] - tz > OH); keep &= ~(B & (no.fbm(c[:, 0] * 1.3 + 9, c[:, 2] * 1.3, 2., 4) > .26)); put(data("front", P, F_[keep], canvas(axis=0, step=.98, **cv), True))
P = np.stack([X, Yf * 0 + TY1, Zr + tz], -1); put(data("back", P, tear(P, 70, 110, 3.), canvas(axis=0, step=.98, **cv), True)); cl = canvas(axis=2, step=9., **{"tr": .35, **cv})
for sx in (-1, 1): z = np.linspace(.0, OH, 40); tube(np.stack([OX + sx * (half(z) + .04 + .05 * np.exp(-((z - 1.0) / .5) ** 2)), TY0 - .10 + 0 * z, z + tz], -1), .035 + .060 * np.exp(-((z - .55) / .5) ** 2) - .022 * np.exp(-((z - 1.02) / .05) ** 2), cl, 16, lambda a, u_: 1 + .16 * np.sin(a * 5 + u_ * 9))
g = S.geo("val"); m = 13                                                      # scalloped border along the front slopes
for sx in (-1, 1):
    for i in range(m): a, b = i / m, (i + 1) / m; pt = lambda k, d: (TX + sx * (HW + .10) * (1 - k), TY0 - .13, tz + HS + (HT - HS) * k - d); g.quad([pt(a, .02), pt(b, .02), pt(b, .13), pt(a, .13)], cl); g.quad([pt(a, .13), pt(b, .13), pt(b * .7 + a * .3, .20), pt(a * .7 + b * .3, .20)], cl)
g.done(0); tube([(TX, TY0 - .16, tz + OH + .05), (TX, TY0 - .16, tz + HT + 1.15)], .032, wd, 12); tube([(TX, TY1 - .3, tz - .1), (TX, TY1 - .3, tz + HT)], .035, wd, 12); tube([(TX, TY0 - .2, tz + HT - .02), (TX, TY1, tz + HT - .02)], .035, wd, 10)
for sx in (-1, 1):
    for y_ in (TY0 - .1, TY0 + 1.75): e = np.array([TX + sx * (HW + 1.05), y_ - .35, float(top(np.array(TX + sx * (HW + 1.05)), np.array(y_ - .35)))]); (B and sx > 0) or tube([(TX + sx * (HW + .08), y_, tz + HS + .02), e + [0, 0, .10]], .010, rp, 6); tube([e - [0, 0, .1], e + [sx * .05, 0, .16]], .016, wd, 6)
rd = vmat("#5a1838" if B else "#c4204a", None, .7, .5); uu, vv = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 16), indexing="ij"); wv = np.sin(uu * 8.5 + vv * 1.2) * uu; cut = (.42 + .10 * np.sin(vv * 23) + .06 * np.sin(vv * 51)) if B else 1.
put(grid("flag", np.stack([TX + .03 + .98 * uu * cut, TY0 - .16 + .085 * wv, tz + HT + 1.10 - vv * .46 * (1 - .10 * uu) - .10 * uu ** 1.6 + .02 * wv], -1), rd, col=np.clip(.78 + .34 * np.cos(uu * 8.5 + vv * 1.2 + .5) * uu, 0, 1.2)))
S.crate((TX + 2.35, TY0 + .55, tz - .02), .55, 12); S.crate((TX + 2.30, TY0 + .6, tz + .52), .42, -14); S.crate((TX + 2.92, TY0 + .9, tz - .04), .46, 30)
# ---- table, lamp on a pole
BX, BY_, BZ = 1.06, 1.25, .78; tw = wood("#6d7cbc", .13, 1.2, rough=.5); ir = steel("#7486bc", .35, .5); bz0 = float(f(np.array(BX), np.array(BY_)))
def half_table(x0, x1, at, rot, tilt, legs):
    g = S.geo("table"); g.box(((x0 + x1) / 2, 0, BZ - .05), (x1 - x0, .68, .05), tw); g.box(((x0 + x1) / 2, 0, BZ - .13), (x1 - x0 - .06, .56, .08), wd)
    for sx in legs:
        for a, b in ((-.28, .28), (.28, -.28)): g.tube([(sx, a, 0), (sx, b, BZ - .06)], .026, wd)
    return g.done(.004, at, rot, tilt=tilt)
if B:
    def broken(x0, x1, piv, end, rot, a, legs): c, q = math.cos(rad(rot)), math.sin(rad(rot)); ca, sa = math.cos(rad(a)), math.sin(rad(a)); vx = end * ca + BZ * sa; half_table(x0, x1, (piv[0] - vx * c, piv[1] - vx * q, piv[2] - (-end * sa + BZ * ca)), rot, (0, a), legs)
    tw = wood("#3c4880", .13, 1.2, rough=.6); broken(-.70, -.05, (BX - .62, BY_, bz0 + .76), -.70, 6, 40, (-.52,)); broken(.02, .70, (BX + .52, BY_ + .12, bz0 + .74), .70, -10, -37, (.52,))
    for i in range(16): a = R.uniform(0, TAU); d = R.uniform(1.2, 2.5); x, y_ = .3 + math.cos(a) * d * .8, 1.2 + math.sin(a) * d * .5; S.box((x, y_, float(f(np.array(x), np.array(y_))) + .07), (R.uniform(.12, .5), R.uniform(.03, .09), .025), tw if i % 2 else wd, R.uniform(0, 180), (R.uniform(-30, 30), R.uniform(-30, 30)))
else:
    half_table(-.70, .70, (BX, BY_, bz0), -3, (0, 0), (-.56, .56)); mp = cloth("#c9d8ff", .4, .8, dirt=.1); S.picture((BX - .26, BY_ - .368, bz0 + BZ - .36), .60, .36, HERE + "/art/tent_map.png", rot=-3, tilt=(4, 0), rough=.9); [tube([(BX + x_, BY_ + y_, bz0 + BZ + .035 + dz), (BX + x_ + .30, BY_ + y_ + .05, bz0 + BZ + .035 + dz)], .030, mp, 12) for x_, y_, dz in ((-.62, .20, 0), (-.60, .13, 0), (-.61, .165, .052))]
    g = S.geo("glass"); [g.cyl((BX + .50 + dx, BY_ - .10, bz0 + BZ), (BX + .50 + dx, BY_ - .08, bz0 + BZ + .15), .030, paint("#1c2858", .3)) for dx in (0, .075)]; g.done(.004)
LX, LY = 1.72, 1.9; lz0 = float(f(np.array(LX), np.array(LY))); g = S.geo("lamp"); tl = .30 if B else 0.; pt = lambda h: (LX + tl * h, LY, lz0 + h * (1 - tl * .15)); g.tube([pt(-.1), pt(2.10)], .028, wd); ln = pt(2.0); lx, ly, lz = ln[0] - .24, ln[1] - .03, ln[2] - .10; g.tube(smooth([pt(2.08), (ln[0] - .12, LY - .02, ln[2] + .14), (lx, ly, ln[2] + .10), (lx, ly, ln[2] + .02)]), .010, ir)
g.lathe((lx, ly, lz - .17), [(0, 0), (.075, 0), (.08, .025), (.055, .035)], ir, 20); g.lathe((lx, ly, lz + .06), [(.06, 0), (.085, .005), (.05, .05), (.018, .075), (.018, .1), (0, .1)], ir, 20); [g.tube([(lx + .068 * math.cos(a), ly + .068 * math.sin(a), lz - .14), (lx + .078 * math.cos(a), ly + .078 * math.sin(a), lz - .04), (lx + .06 * math.cos(a), ly + .06 * math.sin(a), lz + .065)], .005, ir) for a in np.arange(5) * TAU / 5]; g.done(.003)
if not B: g = S.geo("fire"); g.ball((lx, ly, lz - .04), .045, emit("#c9f2ff", 24)); g.done(0).visible_shadow = False; S.point((lx, ly, lz - .04), "#a5e4ff", 120, .05); S.point((OX, TY0 + 1.3, tz + 1.35), "#a5e4ff", 120, .15); S.point((TX + .3, TY0 + .6, tz + .5), "#8fd4ff", 40, .2)
# ---- after the blast: fur of the beast, the turf stands round it in torn flaps, blue embers
if B:
    n = 110000; Y = -4.85 + 7.4 * r_.uniform(0, 1, n) ** 1.1; X = r_.uniform(-1, 1, n) * np.minimum(.30 * (Y + 5.46) + .9, 2.7); k = hole(X, Y) < 1.05; X, Y = X[k], Y[k]; sw = no.fbm(X * .55, Y * .55, 9., 3); a = -math.pi / 2 - .35 + 1.5 * sw; D = np.stack([np.cos(a), np.sin(a), -.05 + 0 * a], -1); tf = .5 + .5 * no(X * 2.6 + 3 * sw, Y * 1.3); lk = ss(-.2, .6, no.fbm(X * 3.1, Y * 1.0, 2., 2)); z = f(X, Y) + .02 + .10 * ss(1., .4, hole(X, Y))
    blades(np.stack([X, Y, z], -1), (.17 + .20 * tf) * r_.uniform(.7, 1.25, len(X)), vmat("#2c2b78", "#9a97ee", .45, .15), D, (0, 0, 1), .0046 + .0010 * (Y + 5.46), 4, .80, 3, col=np.clip(.40 + .80 * tf * (.5 + .7 * lk), 0, 1.4) * r_.uniform(.75, 1.2, len(X)))
    sl = soil("#5f6fa6", "#1c2856", .1, .9, 2.6, 1., .6); th = np.linspace(0, TAU, 18)[:-1]
    for i, a in enumerate(th):
        a = a + R.uniform(-.1, .1); c, q = math.cos(a), math.sin(a); rr = np.linspace(.4, 1.6, 200); hh = hole(HC[0] + c * HC[2] * rr, HC[1] + q * HC[3] * rr); e = rr[np.argmax(hh > 1.03)]; bx, by = HC[0] + c * HC[2] * e, HC[1] + q * HC[3] * e
        if by < -1.9: continue
        o = nrm(np.array([[c * 1.9, q * 2.1, 0]]))[0]; s_ = np.array([-o[1], o[0], 0]); W = R.uniform(.38, .60); L = R.uniform(.50, .85); m, k = 22, 18; uu, vv = np.meshgrid(np.linspace(-1, 1, m), np.linspace(0, 1, k), indexing="ij"); jag = .92 - .30 * np.abs(uu) ** 3. + .22 * no(uu * 2.4 + i * 7, 0. * uu, i * 1.) + .13 * no(uu * 8 + i, 0. * uu, i * 3.); ph = np.radians(18) + np.radians(R.uniform(95, 150)) * vv ** 1.1; dv = 1 / (k - 1); ax = np.cumsum(np.cos(ph), 1) * dv * L; az = np.cumsum(np.sin(ph), 1) * dv * L
        P = np.array([bx, by, float(top(np.array(bx), np.array(by))) - .06]) + o * (ax * jag)[..., None] + np.array([0, 0, 1.]) * (az * jag)[..., None] + s_ * (uu * W * (1 - .25 * vv))[..., None] + .03 * no(uu * 4 + i, vv * 4)[..., None]; ob = put(grid("flap", P, sl)); q_ = ob.modifiers.new("s", "SOLIDIFY"); q_.thickness = .07; q_.offset = 0
        Vn = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)).reshape(-1, 3); Vn = nrm(Vn); up = np.array([0, 0, 1.]); Vn = Vn * np.sign((Vn * (o * -1 + 0)).sum(-1))[:, None]; j = r_.integers(0, m * k, 900); blades(P.reshape(-1, 3)[j] + r_.normal(0, .015, (900, 3)), .10 * r_.uniform(.6, 1.4, 900), G, None, -Vn[j], .008, 2, .5, i, col=r_.uniform(.2, .75, 900))    # grass on its outer side
        nb = 420; ii = r_.uniform(0, m - 1.001, nb); i0 = ii.astype(int); w_ = (ii - i0)[:, None]; eg = P[i0, -1] * (1 - w_) + P[i0 + 1, -1] * w_; dr = nrm(P[i0, -1] - P[i0, -4]); blades(eg - dr * .03 + r_.normal(0, .012, (nb, 3)), r_.uniform(.09, .20, nb), G, np.broadcast_to(np.array([0, -.3, -1.]), (nb, 3)), dr + r_.normal(0, .25, (nb, 3)), .0085, 3, .45, i + 50, col=r_.uniform(.55, 1.2, nb))    # its fringe over the torn edge
        for _ in range(14): b0 = P[R.randrange(3, m - 3), -1 - R.randrange(4)]; tube(curve([b0, b0 + np.array([R.uniform(-.05, .05), R.uniform(-.05, .05), -.06]) - o * .05, b0 + np.array([R.uniform(-.1, .1), R.uniform(-.1, .1), -R.uniform(.14, .26)]) - o * .08], 4), .0055, cloth("#8c9ad0", 0), 5)
        g = S.geo("ember"); [g.ball(tuple(P[R.randrange(m), -1 - R.randrange(3)] + np.array([0, 0, .01])), R.uniform(.005, .011), emit("#8fe4ff", 14), 6) for _ in range(4)]; g.done(0)
    g = S.geo("ember2"); [g.ball((x, y_, float(f(np.array(x), np.array(y_))) + R.uniform(.03, .10)), R.uniform(.004, .010), emit("#8fe4ff", 14), 6) for x, y_ in [(R.uniform(-2.2, 2.2), R.uniform(1.6, 4.2)) for _ in range(40)]]; g.done(0)
    def flame(x, y_, z, h, k=3):
        for i in range(k):                                                    # flat tongues with one common round foot, the short ones in front
            a, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 26), indexing="ij"); l = h * (1 - .27 * i) * R.uniform(.9, 1.08); dx = (0, -.20, .17)[i % 3] * h; hw = h * (.20 - .035 * i) * np.sqrt(np.clip(np.minimum(v / .16, 1), 0, 1)) * (1 - v) ** .72 * (1 + .25 * np.sin(v * 9 + i * 2)); mid = dx * v ** .6 + .055 * h * np.sin(v * 5.5 + i * 2.1) * v
            o = put(grid("flame", np.stack([x + mid + a * hw, y_ - .025 * i + 0 * a, z + l * v], -1), emit(("#2f8cff", "#5cc4ff", "#b4f0ff")[min(i, 2)], (1.1, 1.5, 1.9)[min(i, 2)]))); o.visible_shadow = False
        S.point((x, y_ - .1, z + h * .5), "#5fc0ff", 60 * h, .1)
    flame(BX - .05, BY_ + .02, bz0 + .20, .36); flame(TX + 2.30, TY0 + .5, tz + .92, .36, 2); flame(TX + .98, TY0 - .22, tz + .02, .34, 2); S.point((.4, 2.7, .5), "#5fc0ff", 46, .25); S.point((-1.4, 3.0, .4), "#5fc0ff", 22, .2)
# ---- near the camera
fr = fern(12, .95, 3, ld, .3, 1.1); put(fr, (-1.06, -2.75, -.14), 10, .9)
if not B: put(fr, (1.12, -2.8, -.16), 130, .8)
def pxr(*b): p = [S.px(x, b[2], z) for x in b[:2] for z in b[3:]]; return [round(float(v), 1) for v in (min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p) - min(q[0] for q in p), max(q[1] for q in p) - min(q[1] for q in p))]
print("table", [round(float(v), 1) for v in S.px(BX, BY_ - .1, bz0 + BZ)], "lamp", [round(float(v), 1) for v in S.px(lx, ly, lz - .04)], "way", pxr(OX - OW, OX + OW, TY0, tz, tz + OH), "flag", [round(float(v), 1) for v in S.px(TX, TY0, tz + HT + 1.1)])
# ---- light: the moon from the right behind, the evening from above
S.moon((3.4, 5.2, 4.6), (0, 0, 0), "#dcebff", 5.5 if B else 5.0, 1.5).visible_glossy = False; S.area((-1.6, -5.2, 4.0), (0, 2, .6), (3, 2), "#8fa8ff", 105 if B else 55, 140, gloss=False); S.area((.2, .6, 5.5), (.1, .3, 0), (3.4, 3.4), "#a9c0ff", 210 if B else 60, 120, gloss=False); S.ambient("#3f58c8", .30); skydome(S, power=.5, moon=(200, 96), mpow=4)
S.finish(expo=1.6, contrast=1.4, haze="#4a72d8", haze_from=14, haze_len=40, haze_k=.62, fg=3.6, floor_dark=.45, glow=.5, edge=.25, crease=0)
