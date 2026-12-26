"""bridge_hit: the bridge after the blow. The dent on the pier is a human palm with fingers, taller than a man (rows 78..254)
There is no 3D file of the bridge, so the old pictures are the base: test/scenes/bg/bridge.webp (whole pier) + bridge_hit.webp (stones, puddles); only the face of the pier is made anew:
a relief of the palm is lit in Blender and its light is laid over the old stone. Same size 270x480, same palette of 60 colours.
python p_bridge_hit.py [prev]     prev = look/bridge_hit_prev.png only"""
from lib import *
import numpy as np, cv2, post as pp
from PIL import Image
OLD = HERE + "/test/scenes/bg/"; PREV = len(sys.argv) > 1 and sys.argv[1] == "prev"
U0, U1, V0, V1, Q = 188., 292., 30., 268., 4                                                       # face of the pier in px of the picture; Q = points of the relief per px
DM = .2; IK = .82                                                                                          # depth of the dent, m

# ---- the hand in px: right palm, thumb at the left
FING = [((221.0, 170), (216.6, 101), 7.0, 6.0), ((235.4, 164), (234.4, 84.5), 7.2, 6.2), ((249.4, 167), (251.2, 93), 7.0, 5.9), ((261.6, 178), (265.6, 122), 6.0, 5.0)]
THUMB = [((224, 231), (209.5, 209), 10, 8.4), ((209.5, 209), (201.2, 178), 8.4, 6.6)]
PALM = [((222.5, 172), (231, 238), 7.8, 9.5), ((235.8, 168), (240, 244), 8.2, 10), ((249.6, 171), (248, 242), 8.2, 10), ((261, 181), (254, 234), 7.4, 10), ((222, 216), (234, 238), 10.5, 11.5), ((228, 185), (256, 190), 9, 9), ((230, 215), (254, 215), 10, 10)]
def cap(u, v, c):
    (x0, y0), (x1, y1), r0, r1 = c; dx, dy = x1 - x0, y1 - y0; t = np.clip(((u - x0) * dx + (v - y0) * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(u - x0 - t * dx, v - y0 - t * dy) - (r0 + (r1 - r0) * t), t
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def fbm(h, w, base, o, seed):
    r = np.random.default_rng(seed); s = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for i in range(o): n = base * 2 ** i; s += a * cv2.resize(r.random((max(2, int(n * h / w)) + 2, n + 2), np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .55
    return s / t - .5
def hand(u, v):
    """signed distance (px, < 0 inside) and the part of the depth 0..1"""
    pal = None
    for c in PALM: d = cap(u, v, c)[0]; pal = d if pal is None else smin(pal, d, 5.)
    th = np.minimum(*[cap(u, v, c)[0] for c in THUMB]); fi = [cap(u, v, c) for c in FING]; s = smin(pal, th, 4.)
    for d, _ in fi: s = smin(s, d, 1.6)
    pad = .72 + 0 * u                                                                              # pads of the hand press deeper, the hollow of the palm less
    for (x, y, rx, ry, k) in ((228, 222, 13, 20, .34), (255, 226, 11, 20, .3), (241, 176, 26, 9, .2), (241, 205, 11, 14, -.3), *[(c[1][0], c[1][1] + 5, 7, 11, .3) for c in FING], (210, 176, 7, 11, .3), *[(c[1][0] * .5 + c[0][0] * .5, c[1][1] * .55 + c[0][1] * .45, 8, 3.2, -.14) for c in FING]): pad = pad + k * np.exp(-(((u - x) / rx) ** 2 + ((v - y) / ry) ** 2))
    return s, pad
nu, nv = int((U1 - U0) * Q) + 1, int((V1 - V0) * Q) + 1; uu, vv = np.meshgrid(np.linspace(U0, U1, nu), np.linspace(V0, V1, nv)); uu, vv = uu.astype(np.float32), vv.astype(np.float32)
n1, n2, n3 = fbm(nv, nu, 9, 5, 3), fbm(nv, nu, 26, 4, 8), fbm(nv, nu, 6, 2, 5); sd, pad = hand(uu + n1 * 3.2, vv + n2 * 3.0)
inside = pp.ss(.8, -3.0, sd); depth = DM * inside * pad + inside * n3 * .05
seed = np.random.default_rng(12); NP = 190; P = np.stack([seed.uniform(U0, U1, NP), seed.uniform(V0, V1, NP)], 1); lab_ = np.zeros((nv, nu), np.int32); best = np.full((nv, nu), 1e9, np.float32)          # broken plates round the hand
for i, (a, b) in enumerate(P): d = (uu + n1 * 9 - a) ** 2 + (vv + n2 * 9 - b) ** 2; m = d < best; best[m] = d[m]; lab_[m] = i
tl = seed.uniform(-1, 1, (NP, 3)); near = pp.ss(15., .5, sd) * (1 - inside); depth += near * (tl[lab_, 0] * .022 - .012 + ((uu - P[lab_, 0]) * tl[lab_, 1] + (vv - P[lab_, 1]) * tl[lab_, 2]) * .0026)
depth += inside * (tl[lab_, 0] * .024 + ((uu - P[lab_, 0]) * tl[lab_, 1] + (vv - P[lab_, 1]) * tl[lab_, 2]) * .0036)
def dep(u, v): return float(depth[int(np.clip((v - V0) * Q, 0, nv - 1)), int(np.clip((u - U0) * Q, 0, nu - 1))])

def between(u, v): return any(a[0][0] < u < b[0][0] and v > max(a[1][1], b[1][1]) + 4 and v < 176 for a, b in zip(FING, FING[1:]))
# ---- cracks: from the edge of the hand outwards, along its edge, and the three lines of the palm
def cracks():
    r = random.Random(7); L = []
    def line(u, v, a, ln, w, k=9, wob=.5):
        p = [(u, v)]
        for j in range(k): a += r.uniform(-wob, wob); u += math.cos(a) * ln / k; v += math.sin(a) * ln / k; p.append((u, v))
        L.append((p, [w * (1 - (j / k) ** 1.4) + .12 for j in range(k + 1)])); return p, a
    for u, v, a, ln, w in ((234, 77, -97, 36, 1.5), (216, 94, -122, 26, 1.0), (251, 86, -68, 38, 1.4), (266, 116, -38, 24, 1.), (196, 190, 168, 7, .9), (212, 226, 138, 24, 1.2), (222, 244, 116, 34, 1.4), (238, 255, 92, 24, 1.5), (252, 253, 62, 30, 1.2), (265, 230, 22, 24, 1.1)):
        p, e = line(u, v, rad(a), ln, w); j = r.randrange(3, 6); line(*p[j], rad(a) + r.choice((-.8, .8)), ln * .42, w * .55, 5)
    for pts, w in ((((221, 189), (232, 191), (244, 188), (254, 181), (262, 176)), .8), (((221, 192), (232, 202), (238, 218), (239, 238)), .9)):
        q = [(p.x + r.uniform(-.5, .5), p.y + r.uniform(-.5, .5)) for p in smooth([(*p, 0) for p in pts], 5)]; m = len(q); L.append((q, [w * (.35 + .65 * math.sin((i + .6) / m * math.pi)) for i in range(m)]))
    cn, _ = cv2.findContours((sd < -2.4).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cn, key=len)[::5, 0, :].astype(np.float32) / Q + (U0, V0); ok = [p[0] < 271 and p[0] > 198 and not between(*p) for p in c]; i = 0; m = len(c)
    while i < m:                                                                                  # the edge itself glows in long pieces
        j = i; e = i + r.randrange(26, 60)
        while j < min(e, m) and ok[j]: j += 1
        n = j - i
        if n > 5: L.append(([tuple(q) for q in c[i:j]], [1.05 * (.3 + .7 * math.sin((k + .5) / n * math.pi)) for k in range(n)]))
        i = j + r.randrange(2, 4)
    return L
CR = cracks()

def build(kind):
    S = Place("bridge_palm_" + kind, 200, 322, seed=3); W_ = lambda u, v, y=0.: (S.wx(u, 0), y, S.wz(v, 0)); me = bpy.data.meshes.new("relief"); co = np.stack([(uu - 135) / PPM, depth, S.h - (vv - 200) / PPM], -1).reshape(-1, 3)
    a = np.arange(nu * nv).reshape(nv, nu); f = np.stack([a[1:, :-1], a[1:, 1:], a[:-1, 1:], a[:-1, :-1]], -1).reshape(-1, 4); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(f), 4, np.int32)); me.update(calc_edges=True); me.validate()
    if kind == "ao": t = T("white"); t.n("OutputMaterial", None, Surface=t.n("BsdfDiffuse", Color="#ffffff")); m = t.m
    else: m = concrete("#7f97cc", stains=.35, bump=.1)
    me.materials.append(m); o = bpy.data.objects.new("relief", me); S.sc.collection.objects.link(o)
    b = S.geo("side"); xl = S.wx(U0, 0); [b._set([b.bm.verts.new(p) for p in ()], m) for _ in ()]; ys = depth[:, 0]
    for i in range(0, nv - Q, Q): z0, z1 = S.h - (vv[i, 0] - 200) / PPM, S.h - (vv[i + Q, 0] - 200) / PPM; q = [b.bm.verts.new(p) for p in ((xl, 1.1, z1), (xl, float(ys[i + Q]), z1), (xl, float(ys[i]), z0), (xl, 1.1, z0))]; b.bm.faces.new(q); b._set(q, m)
    b.done(0)
    if kind == "ao": S.ambient("#ffffff", 1.)
    else:
        g = S.geo("cracks"); em = emit("#4fe6ff", 9)
        for p, w in CR:
            for (a0, a1), (w0, w1) in zip(zip(p, p[1:]), zip(w, w[1:])):
                d = Vector((a1[0] - a0[0], a1[1] - a0[1])); d = d.normalized() if d.length else Vector((1, 0)); n_ = Vector((-d.y, d.x)); q = [(a0, -w0), (a0, w0), (a1, w1), (a1, -w1)]; g.quad([W_(c[0] + n_.x * k * .5, c[1] + n_.y * k * .5, dep(*c) - .007) for c, k in q], em)
        g.done(0); S.ambient("#2f48b8", .0)
        S.area((-2.7, -3.1, 3.9), (S.wx(238, 0), .1, 1.4), (.35, .35), "#8fcaff", 250, 100, gloss=False); S.area((.5, -3, 1.0), (1.1, .1, 1.5), (1.6, 2), "#2466d8", 15, 100, gloss=False)
    R_ = S.sc.render; R_.use_border = True; R_.border_min_x, R_.border_max_x, R_.border_min_y, R_.border_max_y = 184 / 270, 1., 1 - 272 / 480, 1 - 26 / 480; p = S.render(14 if PREV else 40, out=os.path.join(RAW, S.name + ".exr")); return pp.load(p)

ao, lit_ = build("ao"), build("lit"); a2 = lambda x: cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA)
AO = np.clip(a2(ao[0][..., :3].mean(-1) / np.maximum(ao[0][..., 3], 1e-3)), 0, 1); cov = a2(lit_[0][..., 3]); LT = a2(lit_[0][..., :3]); E = a2(np.minimum(lit_[2], 6.))
rd = lambda n: Image.open(OLD + n + ".webp"); old, hit = np.asarray(rd("bridge").convert("RGBA")).astype(np.float32) / 255, np.asarray(rd("bridge_hit").convert("RGBA")).astype(np.float32) / 255
V, U = np.mgrid[0:480, 0:270].astype(np.float32); V += .5; U += .5
# whole pier from the old picture, stones at its foot and everything else from the old hit
foot = pp.ss(254, 262, V); pier = (U > 194) & (V > 26) & (V < 262) & (old[..., 3] > .5); w = np.where(pier, 1 - foot, 0.)[..., None]; base = pp.lin(hit[..., :3]) * (1 - w) + pp.lin(old[..., :3]) * w; al = np.where(pier, old[..., 3], hit[..., 3])
inn = pp.ss(1.5, -1., cv2.resize(sd, (int(U1 - U0), int(V1 - V0)), interpolation=cv2.INTER_AREA)); IN = np.zeros((480, 270), np.float32); IN[int(V0):int(V1), int(U0):270] = inn[:, :270 - int(U0)]
# the thumb knocks the corner of the pier off: behind it the haze of the far shore (the columns to the left, mirrored)
bite = (IN > .5) & (U < 199.6) & (V > 60); edge = 197; mir = np.clip(2 * edge - 2 - np.arange(270), 0, 269); far = hit[:, mir]
k = (cov * pp.ss(268, 256, V) * (U > edge))[..., None]; I = IN[..., None]; lum = LT.mean(-1); flat = np.median(lum[90:240, 222:268][IN[90:240, 222:268] < .02]); rel = np.clip(lum / flat, 0, 2.2)[..., None]
x = base * (1 - k + k * (.35 + .65 * rel) * (.25 + .75 * AO[..., None] ** 1.6)) * (1 - I) + I * k * LT * IK * (.3 + .7 * AO[..., None]) + base * (1 - k) * I + np.minimum(E, 3.) * k * (1 - I) * .55
hot = np.minimum(E, 4.) * k; bl = lambda q, s: cv2.GaussianBlur(q, (0, 0), s); x = x + (bl(hot, 1.6) * .5 + bl(hot, 5) * .45 + bl(hot, 13) * .3) * .34
g = np.zeros_like(x); s = pp.srgb(np.clip(x, 0, 1.4) / (1 + .12 * np.clip(x, 0, 1.4))); s = np.clip(s, 0, 1); gr = pp.grade(s, .45, 1.); ch = np.clip(np.abs(x - base).sum(-1) * 60, 0, 1)[..., None]; s = pp.srgb(base) * (1 - ch) + pp.sharpen(gr, .5) * ch
for q in (s, base): q[bite] = far[bite][:, :3] if q is s else pp.lin(far[bite][:, :3])
al = np.where(bite, far[..., 3], al); pal = np.unique((hit[..., :3][hit[..., 3] > .5] * 255 + .5).astype(np.uint8), axis=0).astype(np.float32) / 255; px = pp.quant(s.astype(np.float32), pp.lab(pal[None])[0], .016); same = (ch[..., 0] < .02) & ~pier; px[same] = (hit[..., :3][same] * 255 + .5).astype(np.uint8); out = np.dstack([px, (al > .5) * 255]).astype(np.uint8)
if PREV: Image.fromarray(out).resize((540, 960), 0).save(os.path.join(pp.LOOK, "bridge_hit_prev.png")); print("look/bridge_hit_prev.png")
else:
    Image.fromarray(out).save(pp.BG + "/bridge_hit.webp", lossless=True, method=6)
    e0, e1 = (np.asarray(rd(n).convert("RGB")).astype(np.float32) for n in ("bridge_em", "bridge_hit_em")); right = pp.ss(188, 196, U)[..., None] * pp.ss(300, 270, V)[..., None]; e = np.minimum(E, 6.) * k; em = bl(e, .7) * .8 + bl(e, 3.5) * .7 + bl(e, 11) * .5; em = pp.grade(pp.tone(em * .55), .25, 1.1, "#000000") * pp.ss(0, .06, em.max(-1))[..., None]
    Image.fromarray(np.clip(e1 * (1 - right) + e0 * right + em * 255, 0, 255).astype(np.uint8)).save(pp.BG + "/bridge_hit_em.webp", lossless=True, method=6); rd("bridge_hit_fg").save(pp.BG + "/bridge_hit_fg.webp", lossless=True, method=6); print("bridge_hit: 3 files, colours", len(np.unique(px.reshape(-1, 3), axis=0)))
print("palm px: x 199..272, y 78..254; a man of 1.75 m is 165 px, the palm 176 px")
