"""beast.py: the hill beast (series 14-18): head, body in two poses, fist, close eye. Used by p_beast_lie.py, p_beast_up.py, p_beast_hand.py, p_beast_eye.py
Head space: 1 = half of its width, the face looks to -y, z up, x right. The skin is a formula (iso), fur and grass are blades that grow on it."""
from lib_b import *
from lib import _mulhex
no = Noise(21)
EYE = np.array([0., -.98, .66])                                               # middle of the eyelid on the forehead
slit = lambda x: .535 + .14 * (x / .46) ** 2                                  # line of the closed lid; the fold above it makes the almond
span = lambda x: .345 * np.clip(1 - (x / .46) ** 2, 0, 1)


def head_sdf(X, Y, Z, open_=0., eyes=True):
    P = (X, Y, Z); d = ell(P, (0, .12, .36), (1.0, .95, .92)); d = smin(d, ell(P, (0, -.30, .05), (.86, .72, .80)), .25)
    for s in (-1, 1): d = smin(d, capsule(P, (s * .76, -.66, .33), (s * .15, -.95, .14), .20, .15), .13); d = smin(d, ell(P, (s * .66, -.58, -.18), (.30, .34, .28)), .15)
    d = smin(d, ell(P, (0, -.78, -.42), (.60, .44, .40)), .16); d = smin(d, ell(P, (0, -.56, -.76), (.72, .54, .34)), .13); d = smin(d, capsule(P, (0, -.93, .16), (0, -1.10, -.06), .11, .13), .09); d = smin(d, ell(P, (0, -1.13, -.13), (.28, .13, .12)), .07)
    for s in (-1, 1):
        d = smax(d, -ell(P, (s * .125, -1.25, -.16), (.075, .11, .05)), .03); d = smax(d, -ell(P, (s * .40, -1.06, -.01), (.19, .20, .115)), .07)
        if eyes: d = smin(d, ell(P, (s * .39, -.86, -.01), (.135, .10, .10)), .02)
    zm = -.55 - .13 * (X / .58) ** 2 + .05 * np.exp(-(X / .12) ** 2); m = smax(np.abs(Z - zm) - .020, np.abs(X) - .60, .05); m = smax(m, Y + .5, .05); d = smax(d, -smax(m, -d - .075, .02), .025)
    d = smin(d, ell(P, (0, -.70, .69), (.52, .30, .32)), .08); zs = slit(X); zu = zs + span(X) + .035; ax = np.abs(X); fold = smax(np.abs(Z - zu) - .012, ax - .47, .04); bag = smax(np.abs(Z - (.385 + .26 * (X / .46) ** 2)) - .010, ax - .36, .06)
    for g, dp in ((fold, .045), (bag, .025)): d = smax(d, -smax(smax(g, Y + .5, .05), -d - dp, .02), .025)
    if open_ <= 0: g = smax(np.abs(Z - zs) - .011, ax - .47, .03); d = smax(d, -smax(smax(g, Y + .5, .05), -d - .09, .02), .012)
    else: g = smax(smax(zs - .03 * open_ - Z, Z - zs - open_ * span(X), .012), ax - .455, .02); d = smax(d, -smax(g, Y + .5, .05), .028)
    return d


def wrinkle(V, N):
    """folds of old skin: rings round the lid, furrows on the muzzle and between the brows"""
    x, y, z = V.T; q = np.hypot(x / 1.4, z - .70); ring = np.sin(q * 44 + 1.2 * no(x * 3, y * 3, z * 3)) * np.exp(-((q - .44) / .12) ** 2) * (y < -.4) * ss(.35, .6, z + .3 * (np.abs(x) > .3)); w = (z - slit(x)) / np.maximum(span(x), .05); lid = .7 * np.sin((z - slit(x)) * 105) * np.exp(-((w - .62) / .30) ** 2) * (np.abs(x) < .42) * (y < -.5)
    mz = np.sin((z + .9 * np.abs(x)) * 34 + 2 * no(x * 2, z * 2)) * np.exp(-(((np.abs(x) - .42) / .16) ** 2 + ((z + .22) / .20) ** 2)) * (y < -.5); fr = np.sin(x * 62) * np.exp(-((x / .16) ** 2 + ((z - .27) / .13) ** 2)) * (y < -.6)
    return .015 * ring + .010 * lid + .014 * mz + .016 * fr + .022 * no.ridge(x * 2.4, y * 2.4, z * 2.4, 4) + .010 * no.ridge(x * 7, y * 7, z * 7, 3)


@material
def hide(color="#46548c", light="#8c9fd8", wet=.45):
    """bare skin like old stone: dark in folds, worn pale on the bulges, moss in the shade of the grass"""
    t = T("hide", color); p = t.n("TexCoord", 0); p = t.obj(); a = t.noise(p, 2.2, 6, .62); b = t.noise(p, 15., 6, .7); pt = t.n("NewGeometry", 7); k = t.mr(pt, .44, .56, 0, 1, True); c = t.mix(k, _mulhex(color, .38), t.mix(t.mr(b, .35, .7, 0, .8), color, light)); c = t.shade(c, t.mr(a, .3, .7, .68, 1.12)); v = t.crack(p, 3.4, .035, .9)
    lid = t.n("Attribute", 2, at=dict(attribute_name="c")); v = t.mul(v, t.mr(lid, 0, 1, 1, .12)); c = t.mix(t.mul(lid, .55), c, t.shade("#6a5cb4", t.mr(b, .3, .7, .85, 1.1)))
    h = t.add(t.mul(a, .5), t.add(t.mul(b, .42), t.mul(v, -.35))); return t.out(t.shade(c, t.mr(v, 0, 1, 1, .5)), t.mr(b, .3, .7, .82 - wet * .4, .82 - wet), normal=t.bump(h, .8, .05), Specular_IOR_Level=.5)


@material
def iris_(power=.36, pupil=True):
    """ice: the ball of the eye in its own space, the iris looks to -y"""
    t = T("iris"); p = t.n("TexCoord", 3); x, z = t.sep(p, 0), t.sep(p, 2); r = t.mt("SQRT", t.add(t.mul(x, x), t.mul(z, z))); a = t.mt("ARCTAN2", z, x); ray = t.noise(t.xyz(t.mul(a, 5.2), t.mul(r, 1.6), 0.), 2.2, 4, .6); web = t.noise(p, 7., 5, .65)
    ic = t.mix(t.mr(t.add(ray, t.mul(web, .35)), .5, .98), "#1f6cc4", "#d2f4ff"); rim = t.mr(r, .60, .70, 0, 1, True); core = t.mr(r, .16, .42, 0, 1, True); c = t.mix(rim, t.mix(core, "#9fe2ff", ic), "#0b1c4a"); c = t.mix(t.mr(r, .72, .80, 0, 1, True), c, "#5f78b8"); e = t.mul(t.mr(r, .68, .58, .05, 1.), power)
    if pupil: q = t.mt("SQRT", t.add(t.mul(t.mul(x, 3.1), t.mul(x, 3.1)), t.mul(z, z))); m = t.mr(q, .40, .46, 1, 0, True); h = t.mr(q, .44, .62, 1, 0, True); c = t.mix(t.mul(h, .75), c, "#3a1030"); c = t.mix(m, c, "#c80018"); e = t.fmix(m, e, .24)
    return t.out(c, .08, emit=c, power=e, Specular_IOR_Level=.8, Coat_Weight=.6, Coat_Roughness=.03)


def mat3(rz=0., rx=0., ry=0.): return np.array(Euler((rad(rx), rad(ry), rad(rz))).to_matrix())


def coat(W, D, V, F_, N, n, keep, bare, crown, flow, L=.17, w=.012, seed=0, s=1., k=5., bend=(.75, .62), hair="#2f74a4", tip="#62b0d8"):
    """fur and grass on a mesh: bare (per vertex 0..1) = naked skin, crown(P) 0..1 = grass instead of fur, flow(P, N) = where it lies"""
    r = np.random.default_rng(seed); A = np.linalg.norm(np.cross(V[F_[:, 1]] - V[F_[:, 0]], V[F_[:, 2]] - V[F_[:, 0]]), axis=1); f = r.choice(len(F_), n, p=A / A.sum()); u, v = r.random(n), r.random(n); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; e = lambda a, K: a.reshape(-1, *[1] * (K.ndim - 1)); mix = lambda K: K[F_[f, 0]] * e(1 - u - v, K) + K[F_[f, 1]] * e(u, K) + K[F_[f, 2]] * e(v, K)
    P, Q, b = mix(V), nrm(mix(N)), mix(bare); g = (b < .35 + .3 * r.random(n)) & keep(P); P, Q = P[g], Q[g]; c = crown(P); fl = nrm(flow(P, Q)); tuft = .5 + .5 * no(P[:, 0] * k, P[:, 1] * k, P[:, 2] * k); z = r.random(len(P))
    for g, l, m, w_, bd in ((c < z, L, fur_(), w, bend[0]), (c >= z, L * 1.18, vmat(hair, tip, .55, .35), w * .92, bend[1])):
        if g.any(): blades(W(P[g]), l * s * (.55 + .7 * tuft[g]) * r.uniform(.7, 1.25, g.sum()), m, D(fl[g]), D(nrm(Q[g] + [0, 0, .12])), w_ * s, 3, bd, seed + 1, col=.35 + .75 * tuft[g] * r.uniform(.7, 1.2, g.sum()))
    return P[c > .8], Q[c > .8]


def head(at, s, pitch=0., yaw=0., open_=0., glow=0., grass=1., seed=0, step=.026, roll=0., long=1., hair="#2f74a4", tip="#62b0d8", lashes=False, box=((-1.35, -1.55, -1.3), (1.35, 1.3, 1.5)), pupil=True, power=.36, tusks=True):
    """head at a point (its space origin), s = metres per unit. open_ 0..1 = eye on the forehead; glow > 0: the two small eyes shine. -> dict with the world point of the big eye"""
    r = np.random.default_rng(seed); M = mat3(yaw, pitch, roll); at = np.asarray(at, float); W = lambda V: V * s @ M.T + at; D = lambda N: N @ M.T
    V, F_ = iso(lambda X, Y, Z: head_sdf(X, Y, Z, open_), *box, step); N = vnorm(V, F_); V = V + N * wrinkle(V, N)[:, None]; N = vnorm(V, F_); q_ = np.hypot(V[:, 0] / .47, (V[:, 2] - .715) / .20); put(data("head", W(V), F_, hide(), col=ss(1.02, .80, q_) * (V[:, 1] < -.5)))
    x, y, z = V.T; face = ss(1.02, .80, np.sqrt((x / .80) ** 2 + ((z + .18) / .74) ** 2)) * ss(-.15, -.45, y); lid = ss(1.12, .92, np.sqrt((x / .62) ** 2 + ((z - .69) / .39) ** 2)) * ss(-.25, -.5, y); chin = ss(-.62, -.95, z) * ss(-.1, -.4, y) * .6; bare = np.clip(np.maximum(face * (1 - chin), lid), 0, 1)
    # ---- fur: runs from the face back and down; on the crown it is grass
    crown = lambda P: ss(.25, .62, P[:, 2] + .10 * no(P[:, 0] * 4, P[:, 1] * 4, 3.)); flow = lambda P, N: np.stack([P[:, 0] * .8, .35 + 0 * P[:, 0], -.75 + .9 * crown(P) * (P[:, 2] > .9)], -1)
    coat(W, D, V, F_, N, int(52000 * grass), lambda P: P[:, 1] < .95, bare, crown, flow, .17 * long, .012, seed, s, 5., (.75, .62), hair, tip)
    # ---- tusks, eyes
    bone = vmat("#aebde4", "#e8f0ff", .35, 0.)
    for sx in (-1, 1) if tusks else (): q = curve([(sx * .36, -.98, -.72), (sx * .40, -1.16, -.52), (sx * .45, -1.17, -.30), (sx * .43, -1.10, -.12)], 6); me = grid("tusk", W(tubep(q, .095 * (1 - np.linspace(0, 1, len(q)) ** 1.6) + .006, 14, lambda a, u_: 1 + .04 * np.sin(u_ * 40)).reshape(-1, 3)).reshape(len(q), 14, 3), bone, True, col=np.repeat(np.linspace(.2, 1.1, len(q))[:, None], 14, 1)); put(me)
    lash = vmat("#070b22", "#141f50", .5, 0.); f0 = lambda X, Y, Z: head_sdf(X, Y, Z, open_); yy = np.linspace(-1.35, -.5, 220); front = lambda u, w: yy[np.argmax(f0(np.full(220, u), yy, np.full(220, w)) < 0)]
    for u in np.linspace(-.38, .38, 8) if lashes else ():                                       # lashes: closed they lie on the lower lid, open they stand up
        t = np.linspace(0, 1, 7); l = .20 * (1 - .35 * abs(u) / .41) * (1 + .16 * math.sin(u * 37.))
        if open_ < .3: z0 = slit(u) + (open_ * span(u) if open_ > 0 else 0); q = [(u * (1 + .30 * k), front(u * (1 + .30 * k), z0 - .02 - l * k) - .012 - .05 * k * (1 - k) - .02 * k, z0 - l * k) for k in t]
        else: z0 = slit(u) + open_ * span(u) + .02; y0 = front(u, z0 + .03); q = [(u * (1 + .22 * k), y0 + .02 - l * .55 * math.sin(k * 1.9), z0 + l * .75 * k ** 1.5) for k in t]
        put(data("lash", W(tubep(q, .0135 * (1 - t) + .003, 6).reshape(-1, 3)), quads(7, 6, True), lash))
    if glow:
        for sx in (-1, 1): g = S_ball(W(np.array([sx * .385, -.945, -.015])), .062 * s, emit("#bdf0ff", glow)); g.scale = (.085 * s, .045 * s, .036 * s); g.rotation_euler = (0, rad(sx * -14), 0)
    if open_ > 0: ball = S_ball((0, 0, 0), 1., iris_(power, pupil)); C = W(np.array([0, -.592, .705])); m = Matrix((*[(*(M[i] * .36 * s), C[i]) for i in range(3)], (0, 0, 0, 1))); ball.matrix_world = m; bm = bmesh.new(); bm.from_mesh(ball.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > .60], context="VERTS"); bm.to_mesh(ball.data); bm.free()   # the top of the ball would stick out of the brow
    return dict(eye=W(EYE), at=W, rot=D, crown=W(np.array([0, .1, 1.28])))


def S_ball(c, r, m, sub=5): b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.); V = np.array([v.co[:] for v in b.verts]); F_ = np.array([[v.index for v in q.verts] for q in b.faces]); b.free(); o = put(data("ball", V, F_, m), c, 0, 1.); o.scale = (r, r, r); return o
def fur_(): return vmat("#1c2a66", "#5a74c0", .5, .12)


# ------------------------------------------------------------------ fist: raised, the arm goes down (-z), the fingers look to -y; 1 = half of its width
def fist_sdf(X, Y, Z, arm=(0., .55, -3.4), r1=1.02):
    P = (X, Y, Z); d = ell(P, (0, .32, .0), (.98, .72, .80)); d = smin(d, capsule(P, (0, .34, -.45), arm, .74, r1), .28)
    for i, x in enumerate((-.73, -.25, .24, .70)): q = (.62, .70, .66, .54)[i]; a = capsule(P, (x * .92, .18, q - .10), (x, -.42, q - .02), .24, .27); a = smin(a, capsule(P, (x, -.42, q - .02), (x * .99, -.62, q - .62), .27, .235), .05); a = smin(a, capsule(P, (x * .99, -.62, q - .62), (x * .96, -.20, -.40), .235, .20), .05); d = smin(d, a, .045)
    t = capsule(P, (-.92, .10, -.42), (-.74, -.62, -.50), .27, .25); t = smin(t, capsule(P, (-.74, -.62, -.50), (.02, -.88, -.36), .25, .20), .07); return smin(d, t, .05)


def fist(at, s, M, arm=(0., .55, -3.4), r1=1.02, n=60000, seed=5, green=None, step=.034, long=1.):
    """M = 3x3 rotation, arm = far end of the forearm in the space of the fist (its cut end must stay out of the frame)"""
    at = np.asarray(at, float); W = lambda V: V * s @ M.T + at; D = lambda N: N @ M.T; a = np.asarray(arm, float); lo = np.minimum((-1.35, -1.35, -1.), a - r1 - .1); hi = np.maximum((1.35, 1.3, 1.15), a + r1 + .1)
    V, F_ = iso(lambda X, Y, Z: fist_sdf(X, Y, Z, arm, r1), lo, hi, step); N = vnorm(V, F_); x, y, z = V.T; kn = np.exp(-((z - .62) / .16) ** 2) * ss(.3, -.2, y); V = V + N * (.020 * no.ridge(x * 2.6, y * 2.6, z * 2.6, 4) + .010 * no.ridge(x * 8, y * 8, z * 8, 3) + .018 * np.sin(z * 52 + 2 * no(x * 3, z)) * kn + .012 * np.sin(z * 60) * np.exp(-((z - .02) / .10) ** 2) * (y < -.4))[:, None]; N = vnorm(V, F_); put(data("fist", W(V), F_, hide()))
    ax = nrm(a - np.array([0, .3, -.4])); t = (V - [0, .3, -.4]) @ ax; bare = ss(.75, .30, t + .18 * no(x * 3, y * 3, z * 3)); cr = green or (lambda P: 0 * P[:, 0]); back = nrm(np.array([0, -1., .2]))
    coat(W, D, V, F_, N, n, lambda P: True, bare, cr, lambda P, Q: np.broadcast_to(-ax * .9 + [0, .1, 0], P.shape), .30 * long, .017, seed, s, 3.)


# ------------------------------------------------------------------ lying: a hill with a face. In the space of the glade: chin on the mud at y = 3.2
def lie(open_=0., glow=0., seed=3):
    HX, HY, HZ, RX, RY = 0., 11.2, 6.0, 7.0, 6.2
    def dome(X, Y): q = np.hypot((X - HX) / RX, (Y - HY) / RY) * (1 + .04 * no(X * .35, Y * .35)); return HZ * np.clip(1 - np.clip(q, 0, 1) ** 2.1, 0, 1) ** .72 * (1 + .10 * np.exp(-((X + 2.6) / 1.6) ** 2 - ((Y - 9.5) / 2.) ** 2)) + .22 * no.fbm(X * .7, Y * .7, 0, 3) * ss(1., .8, q)
    x, y = np.meshgrid(np.linspace(HX - RX, HX + RX, 190), np.linspace(HY - RY, HY + 1.5, 130)); put(grid("hump", np.stack([x, y, dome(x, y) - .04], -1), soil("#1c3a66", "#0c1638", .3, .8, 1.2)))
    r = np.random.default_rng(seed); n = 70000; X, Y = r.uniform(-RX, RX, n), HY - RY + (RY + .8) * r.uniform(0, 1, n) ** .85; Z = dome(X, Y); k = Z > .1; X, Y, Z = X[k], Y[k], Z[k]; e = .05; N = nrm(np.stack([(dome(X - e, Y) - dome(X + e, Y)) / (2 * e), (dome(X, Y - e) - dome(X, Y + e)) / (2 * e), np.ones_like(X)], -1)); down = nrm(np.stack([N[:, 0], N[:, 1], -.9 * (1 - N[:, 2])], -1) + 1e-6); tf = .5 + .5 * no(X * 1.3, Y * 1.3, Z * 1.3)
    blades(np.stack([X, Y, Z - .04], -1), (.24 + .42 * tf) * r.uniform(.7, 1.3, len(X)), vmat("#2f74a4", "#62b0d8", .55, .35), down, N, .036, 2, .62, 1, col=.3 + .75 * tf * r.uniform(.7, 1.2, len(X)))
    R = random.Random(seed); lf = [leaf_("#235f86", .6), leaf_("#1b4a72", .6)]; bs = [bush((1.2, 1.1, .85), 420, .3, s, lf[s % 2]) for s in range(3)]; bk = bark("#33447e", .4); tr = [tree(3.2, .11, (1.2, 1.1, .8), s + 5, 420, .26, lf[s % 2], bk) for s in range(2)]
    for x, y, k in ((-3.9, 8.6, .8), (-2.2, 10.2, .7), (3.4, 8.9, .85), (2.0, 10.6, .7), (4.7, 9.6, 1.), (-5.2, 9.4, 1.), (.4, 10.9, .6), (-1.0, 8.3, .5), (1.5, 8.2, .5), (-3.1, 6.9, .6), (3.0, 6.8, .6)): put(bs[R.randrange(3)], (x, y, dome(np.array(x), np.array(y)) + .15 * k), R.uniform(0, 360), k)
    for x, y, k, i in ((-2.3, 10.4, .52, 0), (2.7, 10.8, .46, 1), (3.5, 9.6, .5, 0), (-3.3, 9.7, .4, 1)): put(tr[i], (x, y, dome(np.array(x), np.array(y)) - .1), R.uniform(0, 360), k)
    # shoulders and arms along the ground, fists at both sides of the chin
    for sx in (-1, 1):
        q = lambda X, Y, Z: smin(ell((X, Y, Z), (sx * 3.1, 7.4, 1.6), (2.0, 2.0, 2.3)), smin(capsule((X, Y, Z), (sx * 3.5, 6.6, 1.5), (sx * 3.55, 4.9, .95), 1.15, .85), capsule((X, Y, Z), (sx * 3.55, 4.9, .95), (sx * 2.72, 4.15, .72), .85, .60), .3), .6); V, F_ = iso(q, (min(sx * .9, sx * 5.4), 1.8, -.4), (max(sx * .9, sx * 5.4), 9.6, 4.2), .12); N = vnorm(V, F_); V = V + N * (.07 * no.ridge(V[:, 0] * .9, V[:, 1] * .9, V[:, 2] * .9, 4))[:, None]; put(data("arm", V, F_, hide()))
        coat(lambda V: V, lambda N: N, V, F_, N, 26000, lambda P: P[:, 2] > -.1, np.zeros(len(V)), lambda P: ss(1.4, 2.3, P[:, 2] + .5 * no(P[:, 0], P[:, 1], 5.)), lambda P, Q: np.stack([-sx * .35 + 0 * P[:, 0], -.6 + 0 * P[:, 0], -.55 + 0 * P[:, 0]], -1), .42, .028, seed + 7 + sx, 1., 1.6)
        fist((sx * 2.18, 3.0, .60), .68, mat3(sx * 16, 104), (sx * .3, .5, -2.4), .98, 16000, seed + 20 + sx, long=.8)
    h = head((0, 5.05, 1.86), 1.62, pitch=5, open_=open_, glow=glow, seed=seed, long=1.3, hair="#255f8c", tip="#4f9cc6")
    for x, y, z, k in ((-.62, 5.3, 2.0, .44), (.66, 5.4, 1.98, .50), (.05, 5.7, 2.2, .42), (-1.02, 5.3, 1.45, .40), (1.06, 5.2, 1.42, .38), (-.98, 6.2, 2.0, .6), (.9, 6.4, 2.1, .6)): put(bs[R.randrange(3)], (x * 1.62, y, 1.86 + z), R.uniform(0, 360), k)
    return h


def lights(S):
    """the light of the glade"""
    S.area((.2, 15, 9.5), (0, 4, 1.4), (9, 4), "#9fc4ff", 9000, 150, gloss=False); S.area((3.4, .8, 6.2), (0, 4.5, 1.8), (2., 2.), "#bcd6ff", 620, 120, gloss=False); S.area((-3.0, -3.4, 1.6), (0, 4, 1.4), (2.5, 2.), "#6f78e6", 300, 140, gloss=False); S.ambient("#3450b8", .3)


# ------------------------------------------------------------------ standing: waist up, seen from below. 1 unit = about 1.6 m of the beast; middle of the chest at C
def up(C=(0., 2.6, 3.1), open_=0., glow=5., seed=3, tent=False):
    C = np.asarray(C, float); W = lambda V: V + C; I = lambda N: N; sm = smin
    def body(X, Y, Z):
        P = (X, Y, Z); d = ell(P, (0, .15, .15), (1.95, 1.25, 1.55)); d = sm(d, ell(P, (0, .10, -1.9), (1.62, 1.20, 1.75)), .55); d = sm(d, ell(P, (0, .75, .95), (1.9, 1.25, 1.35)), .5)
        for s in (-1, 1): d = sm(d, ell(P, (s * .80, -.92, .18), (.86, .48, .62)), .16); d = sm(d, ell(P, (s * 1.98, .20, .72), (.98, .95, .95)), .35); d = sm(d, ell(P, (s * .42, -1.02, -1.15), (.46, .28, .36)), .16); d = sm(d, ell(P, (s * .42, -.98, -1.85), (.46, .28, .36)), .16)
        return d
    V, F_ = iso(body, (-3.3, -1.8, -3.6), (3.3, 2.4, 2.6), .06); N = vnorm(V, F_); x, y, z = V.T; V = V + N * (.05 * no.ridge(x * 1.2, y * 1.2, z * 1.2, 4) + .018 * no.ridge(x * 4, y * 4, z * 4, 3))[:, None]; N = vnorm(V, F_); put(data("body", W(V), F_, hide()))
    bare = ss(1.12, .84, np.sqrt((np.maximum(np.abs(x) - .50, 0) / .86) ** 2 + ((z - .10 + .10 * np.abs(x)) / .56) ** 2)) * ss(-.3, -.75, y)
    green = lambda P: ss(.62, 1.25, P[:, 2] + .45 * no(P[:, 0] * 1.7, P[:, 1] * 1.7, 4.) + .5 * ss(.2, 1., P[:, 1])); coat(W, I, V, F_, N, 90000, lambda P: P[:, 1] < 1.6, bare, green, lambda P, Q: np.stack([P[:, 0] * .28, -.15 + 0 * P[:, 0], -1. + 0 * P[:, 0]], -1), .30, .017, seed, 1., 2.6, (.8, .7), "#2a6a98", "#58aad2")
    R = random.Random(seed); lf = [leaf_("#235f86", .6), leaf_("#1b4a72", .6)]; bs = [bush((1.2, 1.1, .85), 420, .3, s, lf[s % 2]) for s in range(3)]; bk = bark("#33447e", .4); tr = [tree(3.2, .11, (1.2, 1.1, .8), s + 5, 420, .26, lf[s % 2], bk) for s in range(2)]
    # arms: one hangs and holds the ground out of the frame, the other is bent; grass grows on the shoulders
    for s, el, wr, rot, fs in ((-1, (-3.05, -.05, -1.25), (-2.42, -1.75, -1.95), (14, 24), .74), (1, (3.1, .05, -1.15), (2.50, -1.70, -1.80), (-14, 24), .74)):
        a0 = (s * 2.15, .15, .55); q = lambda X, Y, Z: sm(capsule((X, Y, Z), a0, el, .82, .62), capsule((X, Y, Z), el, wr, .64, .60), .25); lo = np.minimum(np.minimum(a0, el), wr) - 1.; hi = np.maximum(np.maximum(a0, el), wr) + 1.; V, F_ = iso(q, lo, hi, .06); N = vnorm(V, F_); V = V + N * (.05 * no.ridge(V[:, 0] * 1.3, V[:, 1] * 1.3, V[:, 2] * 1.3, 4))[:, None]; put(data("arm", W(V), F_, hide()))
        coat(W, I, V, F_, N, 52000, lambda P: True, np.zeros(len(V)), lambda P: ss(.1, 1.0, P[:, 2] + .5 * no(P[:, 0] * 1.7, P[:, 1] * 1.7, 5.)), lambda P, Q: np.stack([s * .12 + 0 * P[:, 0], -.25 + 0 * P[:, 0], -1. + 0 * P[:, 0]], -1), .34, .018, seed + 9 + s, 1., 2.6, (.8, .7), "#2a6a98", "#58aad2"); fist(np.array(wr) + C + [-s * .08, -.42, -.26], fs, mat3(rot[0], -rot[1] * .5, 180) @ np.diag([float(s), 1., 1.]), (0., .45, -1.3), .82, 20000, seed + 30 + s, long=.9)
    h = head(C + [0, -1.02, 1.72], .98, pitch=24, open_=open_, glow=glow, seed=seed, long=1.15, hair="#2a6a98", tip="#58aad2")
    for x, y, z, k in ((-1.75, .2, 1.62, .42), (-2.45, .1, 1.30, .36), (-1.25, .7, 2.0, .46), (1.45, .5, 1.9, .5), (2.1, .2, 1.52, .42), (2.7, .1, 1.1, .32), (-.7, 1.1, 2.35, .5), (.8, 1.2, 2.4, .5), (-.35, -.70, 2.80, .20), (.38, -.66, 2.80, .24), (0., -.4, 2.88, .26), (-1.9, -.35, 1.55, .26), (1.8, -.40, 1.52, .28), (2.55, -.2, 1.05, .22), (-2.8, -.1, .95, .24)): put(bs[R.randrange(3)], C + [x, y, z], R.uniform(0, 360), k)
    for x, y, z, k, i, tl in ((-1.95, .55, 1.65, .36, 0, -14), (-2.65, .35, 1.22, .24, 1, -24), (-1.25, .9, 2.05, .30, 1, -5), (2.35, .4, 1.40, .30, 0, 16), (1.0, 1.2, 2.2, .32, 1, 4)): put(tr[i], C + [x, y, z], R.uniform(0, 360), k, tilt=(0, tl))
    # torn turf and roots hang from the shoulders
    g = []
    for i in range(60): x = R.uniform(-2.8, 2.8); a = C + np.array([x, -.55 - .25 * R.random(), .95 - .16 * abs(x) + R.uniform(-.25, .15)]); l = R.uniform(.2, .75); t = np.linspace(0, 1, 8); g.append((tubep(np.stack([a[0] + .05 * np.sin(t * 6 + i), a[1] - .10 * np.sin(t * 2.4), a[2] - l * t], -1), np.linspace(.016, .003, 8), 5).reshape(-1, 3), quads(8, 5, True)))
    put(data("roots", *join(g), bark("#4a5ea4", .5), True)); return h


def camp(S, at, k=.36, rot=-10, tilt=(0., 9.)):
    """the headquarters tent on its back; k = scale of the tent of the hill"""
    W_, L_, HT = 2.0, 2.0, 2.75; cv = cloth("#9fb4ea", .5, stripe="#6a82d0", stripe_w=.42); g = S.geo("tent"); m = 10; sag = lambda t: .10 * math.sin(t * math.pi)
    for sx in (-1, 1): [g.quad([(sx * W_ * (1 - a) - sx * sag(a), -L_, HT * a), (sx * W_ * (1 - b) - sx * sag(b), -L_, HT * b), (sx * W_ * (1 - b) - sx * sag(b), L_, HT * b), (sx * W_ * (1 - a) - sx * sag(a), L_, HT * a)], cv) for a, b in [(i / m, (i + 1) / m) for i in range(m)]]
    fl = cloth("#7f98dc", .6)
    for sx in (-1, 1): g.quad([(sx * W_ * .98, -L_, 0), (sx * .62, -L_ - .18, 0), (sx * .06, -L_ - .04, HT * .9), (sx * .02, -L_, HT * .98)], fl)
    g.box((0, .4, .02), (2.6, .05, 1.9), emit("#8fe4ff", 3.2)); g.cyl((0, -L_ - .02, 0), (0, -L_ - .02, HT + 1.35), .06, steel()); rd = cloth("#c01c40", .5); P = [(.04 + i * .13, -L_ + .12 * math.sin(i * 1.1), HT + 1.3 - .012 * i * i) for i in range(10)]; [g.quad([(a[0], a[1], a[2] - .6 + .03 * i), (b[0], b[1], b[2] - .6 + .03 * (i + 1)), b, a], rd) for i, (a, b) in enumerate(zip(P, P[1:]))]
    for sx in (-1, 1): [g.tube([(sx * W_ * .5, y, HT * .5), (sx * W_ * 1.7, y * 1.1, -.3)], .025, cloth("#aebfe8", 0)) for y in (-L_, 0)]
    o = g.done(0, at, rot, tilt=tilt); o.scale = (k,) * 3; p = np.asarray(at, float); S.point(p + [0, -1.2 * k, .9 * k], "#8fdcff", 260 * k * k, .3 * k); return o


def lights_up(S, C=(0., 2.6, 3.1)):
    """a bolt behind it: hard cold rims, dark front, a weak violet fill from below"""
    C = np.asarray(C, float); S.area(C + [-5.5, 5.5, 4.5], C + [0, 0, .8], (3, 3), "#a9ccff", 2600, 130, gloss=False); S.area(C + [5.8, 4.8, 3.6], C + [0, 0, .5], (3, 3), "#8fbcff", 1900, 130, gloss=False); S.area(C + [1.6, -4.2, 5.2], C + [0, -.6, 1.2], (1.6, 1.6), "#bcd6ff", 420, 110, gloss=False); S.area(C + [-2.5, -6.5, -3.2], C + [0, 0, 0], (3, 2), "#6f78e6", 240, 140, gloss=False); S.ambient("#3450b8", .22)
