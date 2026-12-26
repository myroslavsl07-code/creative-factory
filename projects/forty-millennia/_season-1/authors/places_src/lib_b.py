"""lib_b.py: nature and big shapes for the places of group B. `from lib_b import *` brings lib.py too.
Everything is built from numpy arrays (fast: 100 000 vertices in a blink). Metres, x right, y away from the camera, z up.
Noise | mesh grid ground tube blades | mud water bark fur skydome | frond palm crown tree bush leaves roots vines clouds rock"""
from lib import *
import lib, numpy as np
from lib import _place, _mulhex
TAU = math.tau


class Noise:
    """vectorised gradient noise: n = Noise(3); n(x, y, z), n.fbm(x, y, z, o=5), n.ridge(...) -> about -1..1"""
    def __init__(s, seed=0):
        r = np.random.default_rng(seed); q = r.permutation(256); s.p = np.concatenate([q, q]); a = r.normal(size=(256, 3)); s.g = a / np.linalg.norm(a, axis=1, keepdims=True)
    def __call__(s, x, y, z=0.):
        x, y, z = np.broadcast_arrays(*(np.asarray(v, float) for v in (x, y, z))); I = [np.floor(v).astype(int) for v in (x, y, z)]; f = [v - i for v, i in zip((x, y, z), I)]; xi, yi, zi = (i & 255 for i in I); u, v, w = (t * t * t * (t * (t * 6 - 15) + 10) for t in f); out = 0.
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1): g = s.g[s.p[s.p[s.p[(xi + i) & 255] + ((yi + j) & 255)] + ((zi + k) & 255)]]; out = out + (u if i else 1 - u) * (v if j else 1 - v) * (w if k else 1 - w) * (g[..., 0] * (f[0] - i) + g[..., 1] * (f[1] - j) + g[..., 2] * (f[2] - k))
        return out * 1.6
    def fbm(s, x, y, z=0., o=5, r=.5, l=2.03): return sum((r ** i) * s(np.asarray(x) * l ** i + i * 7.3, np.asarray(y) * l ** i - i * 3.1, np.asarray(z) * l ** i + i * 5.7) for i in range(o)) / sum(r ** i for i in range(o)) * 1.4
    def ridge(s, x, y, z=0., o=5, r=.5, l=2.03): return sum((r ** i) * (1 - 2 * np.abs(s(np.asarray(x) * l ** i + i * 7.3, np.asarray(y) * l ** i - i * 3.1, np.asarray(z) * l ** i + i * 5.7))) for i in range(o)) / sum(r ** i for i in range(o))


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# ------------------------------------------------------------------ meshes from arrays
def data(name, V, F, mat, smooth=True, uv=None, col=None, idx=None):
    """V (n,3), F (m,3|4) -> mesh datablock. uv: (m*k, 2) per corner; col: (n,) or (n,3) per vertex -> attribute "c"; mat: one or a list with idx (m,)"""
    V = np.asarray(V, np.float32).reshape(-1, 3); F = np.asarray(F, np.int32); m, k = F.shape; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(m * k); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(m); me.polygons.foreach_set("loop_start", np.arange(0, m * k, k, dtype=np.int32))
    for q in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(q)
    if idx is not None: me.polygons.foreach_set("material_index", np.asarray(idx, np.int32))
    if uv is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    if col is not None: c = np.asarray(col, np.float32); c = np.repeat(c[:, None], 3, 1) if c.ndim == 1 else c; me.color_attributes.new("c", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1), np.float32)], 1).ravel())
    me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.full(m, bool(smooth))); me.update(); return me


def put(me, at=(0, 0, 0), rot=0., s=1., tilt=(0., 0.)):
    """one more object with the same mesh (instances are nearly free)"""
    o = bpy.data.objects.new(me.name, me); o.location = at; o.rotation_euler = (rad(tilt[0]), rad(tilt[1]), rad(rot)); o.scale = (s, s, s) if not hasattr(s, "__len__") else s; bpy.context.scene.collection.objects.link(o); return o


def quads(m, n, close=False):
    """faces of a grid of m rows by n points"""
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n if close else n - 1), indexing="ij"); a = i * n + j; b = i * n + (j + 1) % n; return np.stack([a, b, b + n, a + n], -1).reshape(-1, 4)


def grid(name, P, mat, close=False, smooth=True, col=None):
    """surface through an array of points P (m, n, 3)"""
    P = np.asarray(P, np.float32); m, n = P.shape[:2]; return data(name, P.reshape(-1, 3), quads(m, n, close), mat, smooth, col=None if col is None else np.asarray(col).reshape(m * n, -1).squeeze())


def join(L):
    """[(V, F), ...] -> one (V, F)"""
    n = 0; Vs, Fs = [], []
    for V, F in L: Vs.append(np.asarray(V, float).reshape(-1, 3)); Fs.append(np.asarray(F) + n); n += len(Vs[-1])
    return np.concatenate(Vs), np.concatenate(Fs)


def ground(f, mat, x=(-6, 6), y=(-5.2, 30), nx=220, ny=260, col=None):
    """relief z = f(X, Y); rows are dense near the camera. col = g(X, Y, Z) -> 0..1 written to the attribute "c" """
    t = np.linspace(0, 1, ny); d0, d1 = y[0] - CY, y[1] - CY; Y = CY + d0 * (d1 / d0) ** t; k = (Y - CY) / (y[1] - CY); X = np.linspace(-1, 1, nx); half = max(abs(x[0]), abs(x[1])); w = np.maximum(.42 * (Y - CY) + 1.2, .8); w = np.minimum(w, half); X = X[None] * w[:, None]; Y = np.repeat(Y[:, None], nx, 1); Z = f(X, Y)
    return put(grid("ground", np.stack([X, Y, Z], -1), mat, col=None if col is None else col(X, Y, Z)))


def frames(P):
    """tangent, normal, binormal along a polyline (n,3), without twist"""
    P = np.asarray(P, float); T = nrm(np.gradient(P, axis=0)); N = np.zeros_like(P); a = np.array([0, 0, 1.]) if abs(T[0, 2]) < .9 else np.array([1., 0, 0]); N[0] = nrm(np.cross(T[0], a))
    for i in range(1, len(P)): v = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = v / max(np.linalg.norm(v), 1e-9)
    return T, N, np.cross(T, N)


def tubep(P, R, seg=12, wob=None):
    """points of a tube: P (n,3) line, R radius (n,) or (n, seg); wob(angle, i/n) -> multiplier"""
    P = np.asarray([list(p) for p in P], float); n = len(P); T, N, B = frames(P); a = np.arange(seg) / seg * TAU; R = np.broadcast_to(np.asarray(R, float).reshape(n, -1) if np.ndim(R) else np.full((n, 1), float(R)), (n, seg)).copy()
    if wob is not None: A, U = np.meshgrid(a, np.linspace(0, 1, n)); R *= wob(A, U)
    return P[:, None] + (N[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * R[..., None]


def tube(P, R, mat, seg=12, wob=None, smooth=True): return put(grid("tube", tubep(P, R, seg, wob), mat, True, smooth))


def curve(pts, k=8): return np.array([list(p) for p in lib.smooth(pts, k)])


def blades(P, H, mat, D=None, N=(0, 0, 1.), w=.012, seg=3, bend=.5, seed=0, col=None, flat=0.):
    """grass or fur as one mesh: P (n,3) roots, H (n,) lengths, N growth direction (n,3)|(3,), D bend direction (n,3)|None random. bend 0..1. col (n,) brightness"""
    r = np.random.default_rng(seed); P = np.asarray(P, float); n = len(P); H = np.broadcast_to(np.asarray(H, float), (n,)); N = nrm(np.broadcast_to(np.asarray(N, float), (n, 3)))
    if D is None: a = r.uniform(0, TAU, n); D = np.stack([np.cos(a), np.sin(a), np.zeros(n)], -1)
    D = np.broadcast_to(np.asarray(D, float), (n, 3)); t = np.linspace(0, 1, seg + 1)[None, :, None]; b = (np.broadcast_to(np.asarray(bend, float), (n,)))[:, None, None]
    C = P[:, None] + (N[:, None] * (t - b * .45 * t ** 2) + D[:, None] * b * t ** 1.8) * H[:, None, None]; S_ = nrm(np.cross(D, N) + r.normal(0, .35, (n, 3))); W = np.broadcast_to(np.asarray(w, float), (n,))[:, None, None] * (1 - t * .92)
    V = np.stack([C - S_[:, None] * W, C + S_[:, None] * W], 2).reshape(-1, 3); i = np.arange(n)[:, None] * (seg + 1) * 2 + np.arange(seg)[None] * 2; F = np.stack([i, i + 1, i + 3, i + 2], -1).reshape(-1, 4); c = None if col is None else np.repeat(np.asarray(col, float), (seg + 1) * 2)
    if c is not None: c = c * np.tile(np.repeat(np.linspace(.55, 1.12, seg + 1), 2), n)
    return put(data("blades", V, F, mat, True, col=c))


# ------------------------------------------------------------------ materials
def attr(t, k0=0., k1=1.): return t.mr(t.n("Attribute", 2, at=dict(attribute_name="c")), 0., 1., k0, k1)


@material
def vmat(color="#2a4f86", tip=None, rough=.6, trans=.25, noise=0., scale=3., spec=.4, sheen=0., glow=0.):
    """colour times the vertex value "c"; tip: colour where c is 1"""
    t = T("vmat", color); c = t.n("Attribute", 2, at=dict(attribute_name="c")); q = t.mix(t.mr(c, .15, 1.), _mulhex(color, .35), tip or color)
    if noise: q = t.shade(q, t.mr(t.noise(t.obj(), scale, 5, .6), .3, .7, 1 - noise, 1 + noise * .5))
    a = t.n("BsdfPrincipled", i0=q, Roughness=rough, Specular_IOR_Level=spec, Sheen_Weight=sheen, Emission_Color=q, Emission_Strength=glow); t.n("OutputMaterial", None, Surface=t.n("MixShader", i0=trans, i1=a, i2=t.n("BsdfTranslucent", Color=q)) if trans else a); return t.m


@material
def soil(color="#33426c", dark="#0c1330", wet=.5, rough=.75, scale=1., bump=.5, stones=0.):
    """mud, sand, earth. vertex value "c": 0 = dry, 1 = soaked (dark and shiny)"""
    t = T("soil", color); p = t.obj(); c = t.n("Attribute", 2, at=dict(attribute_name="c")); n = t.noise(p, 2.2 * scale, 6, .62); w = t.mr(t.add(c, t.mul(t.add(n, -.5), .7)), .35, .75, 0, 1, True)
    k = t.mul(t.mr(t.noise(p, 1.1 * scale, 4), .3, .7, .65, 1.15), t.mr(t.noise(p, 14 * scale, 6, .7), .25, .75, .7, 1.2)); h = t.add(t.noise(p, 9 * scale, 6, .7), t.mul(t.noise(p, 34 * scale, 4, .7), .35))
    return t.out(t.mix(w, t.shade(color, k), t.shade(dark, k)), t.fmix(w, rough, rough * (1 - wet)), normal=t.n("Bump", Strength=t.mr(w, 0, 1, bump, bump * .45), Distance=.02 / scale, Height=h), Specular_IOR_Level=.6)


@material
def wetsand(color="#46589a", dark="#070d26", scale=1., rough=.8, film=.035):
    """flat sand with a film of water: vertex value "c" above .5 is a mirror, its shore is soft"""
    t = T("wetsand", color); p = t.obj(); q = t.vm("MULTIPLY", p, (1., 2.2, 1.)); c = t.n("Attribute", 2, at=dict(attribute_name="c")); w = t.mr(t.add(c, t.mul(t.add(t.noise(q, 3.1 * scale, 5, .55), -.5), .3)), .44, .56, 0, 1, True); damp = t.mr(c, .1, .5, 0, 1)
    k = t.mul(t.mr(t.noise(q, 1.2 * scale, 4), .3, .7, .7, 1.15), t.mr(t.noise(p, 24 * scale, 5, .7), .25, .75, .8, 1.15)); h = t.add(t.noise(q, 7 * scale, 4, .6), t.mul(t.noise(p, 40 * scale, 4, .7), .3)); base = t.mix(t.mul(damp, .55), t.shade(color, k), t.shade(dark, k))
    return t.out(t.mix(w, base, dark), t.fmix(w, t.fmix(damp, rough, .42), film), normal=t.n("Bump", Strength=t.mr(w, 0, 1, .4, .004), Distance=.02 / scale, Height=h), Specular_IOR_Level=.65)


@material
def water(color="#050a1c", rough=.02, ripple=.02, scale=2., stretch=(1., 1., 1.), spec=.6, coat=0.):
    """flat dark water: a mirror with faint waves"""
    t = T("water", color); p = t.vm("MULTIPLY", t.n("TexCoord", 3), stretch); h = t.add(t.noise(p, scale, 3, .5), t.mul(t.noise(p, scale * 4.3, 3, .5), .3)); return t.out(color, rough, normal=t.bump(h, 1., ripple), Specular_IOR_Level=spec, Coat_Weight=coat, Coat_Roughness=.02)


@material
def bark(color="#33416c", wet=.35, scale=1., moss=None, deep=.9):
    """old bark: furrows along z, moss on top faces"""
    t = T("bark", color); p = t.obj(); q = t.vm("MULTIPLY", p, (1., 1., .16)); f = t.noise(q, 5.5 * scale, 7, .66, 1.2); g = t.noise(p, 2.1 * scale, 5, .6); k = t.mul(t.mr(f, .32, .66, .28, 1.2), t.mr(g, .3, .7, .7, 1.15)); c = t.shade(color, k)
    if moss: up = t.sep(t.n("NewGeometry", 1), 2); m = t.mr(t.add(t.mul(up, .55), t.mul(g, .9)), .55, .78, 0, 1, True); c = t.mix(m, c, t.shade(moss, t.mr(t.noise(p, 19, 4, .7), .3, .7, .55, 1.25)))
    return t.out(c, t.mr(f, .3, .7, .92, .92 - wet), normal=t.bump(f, deep, .05 / scale), Specular_IOR_Level=.45)


@material
def stone(color="#46568a", wet=.4, scale=1., cracks=.5, moss=None, bump=.8):
    """wet rock in big facets"""
    t = T("stone", color); p = t.obj(); a = t.noise(p, 1.3 * scale, 7, .66, .5); b = t.noise(p, 7 * scale, 6, .7); k = t.mul(t.mr(a, .3, .7, .55, 1.2), t.mr(b, .28, .72, .72, 1.18)); h = t.add(a, t.mul(b, .35))
    if cracks: c = t.crack(p, .9 * scale, .03, cracks); k = t.mul(k, t.mr(c, 0, 1, 1, .3)); h = t.add(h, t.mul(c, -.5))
    col = t.shade(color, k)
    if moss: up = t.sep(t.n("NewGeometry", 1), 2); m = t.mr(t.add(t.mul(up, .6), t.mul(a, .8)), .62, .8, 0, 1, True); col = t.mix(m, col, t.shade(moss, t.mr(b, .3, .7, .6, 1.2)))
    return t.out(col, t.mr(b, .3, .7, .85 - wet * .35, .85 - wet), normal=t.bump(h, bump, .06 / scale), Specular_IOR_Level=.5)


@material
def fluff(color="#9fb6ea", dark="#2a3f96", glow=.16, bump=.6, scale=2.):
    """body of a cloud: soft light, its shadow side glows deep blue"""
    t = T("fluff"); p = t.obj(); n = t.noise(p, scale, 7, .62); q = t.shade(color, t.mr(n, .25, .75, .8, 1.1)); h = t.bump(n, bump, .12)
    a = t.n("MixShader", i0=.35, i1=t.n("BsdfDiffuse", Color=q, Normal=h), i2=t.n("BsdfTranslucent", Color=q, Normal=h)); t.n("OutputMaterial", None, Surface=t.n("AddShader", i0=a, i1=t.n("Emission", Color=dark, Strength=glow))); return t.m


@material
def mirror(color="#060c26", k=.55, rough=.012, ripple=.0, scale=3., tint="#dfeaff"):
    """water of a puddle that always reflects strongly: a flat sheet, its shore is where the ground rises above it"""
    t = T("mirror", None); h = t.bump(t.noise(t.obj(), scale, 3, .5), 1., ripple) if ripple else None; t.n("OutputMaterial", None, Surface=t.n("MixShader", i0=k, i1=t.n("BsdfDiffuse", Color=color), i2=t.n("BsdfAnisotropic", Color=tint, Roughness=rough, Normal=h))); return t.m


def dashes(t, S, du=13., dv=2.2, a=.44, b=.56, z=0.):
    """0..1 mask of horizontal dashes of equal size on the SCREEN (du x dv px) on flat water at height z: breaks a moon path like in pixel art"""
    P = t.n("NewGeometry", 0); d = t.add(t.sep(P, 1), -CY); u = t.mul(t.mt("DIVIDE", t.sep(P, 0), d), F / du); v = t.mt("DIVIDE", F * (S.h - z) / dv, d); return t.mr(t.noise(t.xyz(u, v, 0.), 1., 2, .5), a, b, 0, 1, True)


def skydome(S, png=None, power=1., moon=None, top="#0b1238", mid="#22388c", low="#6f9be8", mr_=29, mpow=5.):
    """what puddles, water and wet things reflect: a gradient sky and a moon at its px (u, v). The camera itself does not see it"""
    w = S.sc.world; w.use_nodes = True; nt = w.node_tree; old = [n for n in nt.nodes if n.type == "BACKGROUND"][0]; k, c = old.inputs[1].default_value, tuple(old.inputs[0].default_value); nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    g = N("ShaderNodeNewGeometry"); sp = N("ShaderNodeSeparateXYZ"); L(g.outputs["Incoming"], sp.inputs[0]); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = -1.; L(sp.outputs[2], mu.inputs[0])
    r = N("ShaderNodeValToRGB"); L(mu.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0.; e[0].color = hx(low); e[1].position = .62; e[1].color = hx(top); q = e.new(.2); q.color = hx(mid)
    a, b = N("ShaderNodeBackground"), N("ShaderNodeBackground"); a.inputs[0].default_value = c; a.inputs[1].default_value = k; L(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = power; lp = N("ShaderNodeLightPath"); m = N("ShaderNodeMixShader"); L(lp.outputs["Is Glossy Ray"], m.inputs[0]); L(a.outputs[0], m.inputs[1]); L(b.outputs[0], m.inputs[2]); L(m.outputs[0], N("ShaderNodeOutputWorld").inputs[0])
    if moon:
        D = 300.; x, z, R_ = (moon[0] - S.w / 2) * D / F, S.h - (moon[1] - S.hor) * D / F, mr_ * D / F; g = Geo("moon"); g.ball((x, CY + D, z), R_, emit("#e6f0ff", mpow), 32); o = g.done(0); o.visible_camera = o.visible_diffuse = o.visible_shadow = False; return o


# ------------------------------------------------------------------ plants
def frond_vf(L=2.2, n=22, leaf=.55, w=.035, droop=.9, lift=.5, seed=0, fold=.5, ragged=.12):
    """palm frond growing along +x from the origin: rachis + two rows of leaflets"""
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 13); x = L * (t - .12 * droop * t ** 3); z = L * (lift * t - droop * .62 * t ** 2.2); P = np.stack([x, 0 * x, z], -1); q = tubep(P, np.linspace(.028, .006, 13) * L / 2.2, 5); V = [(q.reshape(-1, 3), quads(13, 5, True))]
    s = np.linspace(.1, .99, n); C = np.stack([np.interp(s, t, P[:, k]) for k in range(3)], -1); Tn = nrm(np.stack([np.interp(s, t, np.gradient(P[:, k])) for k in range(3)], -1)); ln = leaf * (np.sin(np.pi * np.clip(s * .88 + .1, 0, 1)) ** .7) * (L / 2.2)
    for sd in (-1, 1):
        l = ln * r.uniform(1 - ragged * 2, 1 + ragged, n); d = nrm(Tn * r.uniform(.55, .85, (n, 1)) + np.array([0, sd, 0]) * 1. + np.array([0, 0, -1]) * (fold + r.uniform(-.15, .2, (n, 1)))); e = C + d * l[:, None] * .55; f = C + d * l[:, None] + np.array([0, 0, -1]) * l[:, None] * .22; wv = Tn * w * L / 2.2
        q = np.stack([C - wv * .7, C + wv * .7, e + wv, e - wv, f + wv * .12, f - wv * .12], 1).reshape(-1, 3); i = np.arange(n) * 6; V.append((q, np.concatenate([np.stack([i, i + 1, i + 2, i + 3], -1), np.stack([i + 3, i + 2, i + 4, i + 5], -1)])))
    return join(V)


def turn(V, rz=0., ry=0., rx=0., at=(0, 0, 0), s=1.):
    return np.asarray(V) * s @ np.array(Euler((rad(rx), rad(ry), rad(rz))).to_matrix()).T + np.asarray(at, float)


def palm(h=6., lean=(.8, 0.), n=11, L=2.4, seed=0, mat=None, wood_=None, r=.13, dead=2, leaf=.6, w=.035):
    """-> mesh of a whole palm, base at the origin; lean = how far the crown stands from the base (x, y)"""
    R = np.random.default_rng(seed); t = np.linspace(0, 1, 26); P = np.stack([lean[0] * t ** 1.7, lean[1] * t ** 1.7, h * t], -1); a = 1 + .09 * (np.arange(26) % 2); T_ = tubep(P, (r * (1.25 - .55 * t) + .1 * r * np.exp(-t * 9) * 6) * a, 9); A = [(T_.reshape(-1, 3), quads(26, 9, True))]; top = P[-1]; B = []
    for i in range(n): V, F_ = frond_vf(L * R.uniform(.8, 1.1), 20, leaf, w, R.uniform(.75, 1.25), R.uniform(.25, .75), int(R.integers(1e6))); B.append((turn(V, i / n * 360 + R.uniform(-14, 14), R.uniform(-26, 16), 0, top), F_))
    for i in range(dead): V, F_ = frond_vf(L * .7, 14, leaf * .8, w, 1.5, -.5, int(R.integers(1e6)), 1.); B.append((turn(V, R.uniform(0, 360), 40, 0, top - [0, 0, .1]), F_))
    va, fa = join(A); vb, fb = join(B); return data("palm", np.concatenate([va, vb]), np.concatenate([fa, fb + len(va)]), [wood_ or bark("#46558c", .3), mat or leaf_("#1f5277")], True, idx=np.r_[np.zeros(len(fa)), np.ones(len(fb))])


def leaf_(color="#1f4a6a", vary=.5, rough=.42): return leaf(color, vary, rough)


def leaves_vf(C, size=.22, seed=0, up=.6, long=1.7, N=None):
    """rhombic folded leaves at points C (n,3); N = outward directions"""
    r = np.random.default_rng(seed); n = len(C); d = nrm((r.normal(size=(n, 3)) if N is None else np.asarray(N) * 1.1 + r.normal(0, .55, (n, 3))) + np.array([0, 0, -.25])); s = nrm(np.cross(d, r.normal(size=(n, 3)) * .6 + np.array([0, 0, 1.]))); u = np.cross(s, d); L = (size * r.uniform(.6, 1.25, n))[:, None]; W = L / long * .5
    q = np.stack([C, C + d * L * .45 + s * W - u * W * .35, C + d * L - u * L * .12, C + d * L * .45 - s * W - u * W * .35], 1).reshape(-1, 3); i = np.arange(n) * 4; return q, np.stack([i, i + 1, i + 2, i + 3], -1)


def crown_pts(n, r=(1., 1., .7), seed=0, lumps=9, shell=.75):
    """points on a lumpy crown -> (P, N outward)"""
    R = np.random.default_rng(seed); c = nrm(R.normal(size=(lumps, 3)) * [1, 1, .7] + [0, 0, .25]) * R.uniform(.35, .72, (lumps, 1)); k = R.integers(0, lumps, n); d = nrm(R.normal(size=(n, 3)) + [0, 0, .35]); q = c[k] + d * (R.uniform(shell, 1., n) * R.uniform(.38, .5, lumps)[k])[:, None]; return q * np.asarray(r, float), nrm(d * .7 + nrm(c[k]) * .5)


def bush(r=(1., .8, .7), n=420, size=.22, seed=0, mat=None, lumps=7, long=1.7):
    """a round heap of leaves -> mesh, its middle at the origin"""
    P, N = crown_pts(n, r, seed, lumps); V, F_ = leaves_vf(P, size, seed + 1, N=N, long=long); return data("bush", V, F_, mat or leaf_(), False)


def tree(h=7., r=.22, crown=(2.2, 2., 1.3), seed=0, n=900, size=.32, mat=None, wood_=None, lean=.4, limbs=4, flare=1.8, dead=False, at=.0):
    """broad jungle tree -> mesh with a bare trunk and a lumpy crown"""
    R = np.random.default_rng(seed); t = np.linspace(0, 1, 18); a = R.uniform(0, TAU); b = np.array([math.cos(a), math.sin(a)]) * lean; P = np.stack([b[0] * t ** 1.6 + .06 * h * .2 * np.sin(t * 5 + a), b[1] * t ** 1.6 + .03 * np.sin(t * 7), h * t], -1); A = [(tubep(P, r * (1.1 - .55 * t) * (1 + (flare - 1) * np.exp(-t * h * 1.8)), 10, lambda q, u: 1 + .1 * np.sin(q * 3 + u * 5) + .3 * np.exp(-u * h * 1.6) * np.cos(q * 5 + a)).reshape(-1, 3), quads(18, 10, True))]; B = []; top = P[-1]
    for i in range(limbs):
        a2 = a + i / limbs * TAU + R.uniform(-.5, .5); t0 = R.uniform(.62, .86); p = P[int(t0 * 17)]; q = top + np.array([math.cos(a2) * crown[0] * .62, math.sin(a2) * crown[1] * .62, R.uniform(-.25, .35) * crown[2]]); A.append((tubep(curve([p, p * .5 + q * .5 + [0, 0, -.1 * h * .3], q], 5), np.linspace(r * .5, r * .16, 11), 6).reshape(-1, 3), quads(11, 6, True)))
        if not dead: C, N = crown_pts(n // (limbs + 1), np.asarray(crown) * .62, seed + 11 * i, 5); B.append(leaves_vf(C + q, size, seed + i, N=N))
    if not dead: C, N = crown_pts(n // (limbs + 1), np.asarray(crown) * .7, seed + 99, 6); B.append(leaves_vf(C + top + [0, 0, .25 * crown[2]], size, seed + 98, N=N))
    va, fa = join(A); w_ = wood_ or bark("#3d4c80", .3)
    if dead: return data("tree", va, fa, [w_], True)
    vb, fb = join(B); return data("tree", np.concatenate([va, vb]), np.concatenate([fa, fb + len(va)]), [w_, mat or leaf_()], True, idx=np.r_[np.zeros(len(fa)), np.ones(len(fb))])


def bigleaf_vf(L=1.2, w=.3, droop=.6, seed=0, n=14, cuts=0, fold=.35):
    """one large banana or monstera leaf along +x; cuts = slits in its edge"""
    t = np.linspace(0, 1, n); x = L * (t - .1 * t ** 3); z = L * (.55 * t - droop * t ** 2); b = np.sin(np.pi * np.clip(t, 0, 1) ** .8) ** .75 * w + .008; k = np.ones(n)
    if cuts: k = 1 - .55 * (np.sin(t * cuts * np.pi) ** 2 > .72)
    Vs = [np.stack([x, 0 * x + s * b * (k if abs(s) == 1 else 1), z - fold * abs(s) * b], -1) for s in (-1, -.5, 0, .5, 1)]; return np.stack(Vs, 1).reshape(-1, 3), quads(n, 5)


def plant(n=9, L=1.1, w=.2, seed=0, mat=None, droop=.8, cuts=0, tilt=(-65, -15), stem=0.):
    """a tuft of big leaves from one root -> mesh"""
    R = np.random.default_rng(seed); A = []
    for i in range(n): V, F_ = bigleaf_vf(L * R.uniform(.7, 1.1), w * R.uniform(.8, 1.15), droop * R.uniform(.7, 1.2), i, cuts=cuts); A.append((turn(V, i / n * 360 + R.uniform(-22, 22), R.uniform(*tilt), 0, (0, 0, stem)), F_))
    return data("plant", *join(A), mat or leaf_("#235a80"), True)


def fern(n=11, L=.9, seed=0, mat=None, leaf=.26, droop=1.):
    R = np.random.default_rng(seed); A = []
    for i in range(n): V, F_ = frond_vf(L * R.uniform(.7, 1.1), 15, leaf * 2.2 / max(L, .3) * L, .05, R.uniform(.8, 1.2) * droop, R.uniform(.7, 1.1), i + seed, .1); A.append((turn(V, i / n * 360 + R.uniform(-20, 20), R.uniform(-30, 0)), F_))
    return data("fern", *join(A), mat or leaf_("#235a80"), True)


def vines(S, tops, L=(1., 2.5), mat=None, r=.012, leafy=.0, seed=0, lmat=None, sway=.15, size=.12):
    """creepers hanging from points; leafy = leaves per 10 cm"""
    R = np.random.default_rng(seed); A, C = [], []
    for p in tops: l = R.uniform(*L); t = np.linspace(0, 1, 9); a, b = R.uniform(-sway, sway, 2); P = np.asarray(p, float) + np.stack([a * t ** 2 + .04 * np.sin(t * 7 + a * 9), b * t ** 2, -l * t], -1); A.append((tubep(P, r, 5).reshape(-1, 3), quads(9, 5, True))); m = int(leafy * l * 10); C.append(P[R.integers(0, 9, m)] + R.normal(0, .035, (m, 3)) - [0, 0, 1] * R.uniform(0, l / 9, (m, 1)))
    put(data("vines", *join(A), mat or bark("#243058", .2), True)); C = np.concatenate(C)
    if len(C): put(data("vleaf", *leaves_vf(C, size, seed), lmat or leaf_("#1f5277"), False))


def roots(S, at, n=7, r=1.3, h=1.6, mat=None, seed=0, w=.28, a0=0., span=360.):
    """buttress roots of a giant tree: high thin fins running out from the trunk"""
    R = np.random.default_rng(seed); L = []
    for i in range(n):
        a = rad(a0 + span * (i + .5) / n + R.uniform(-9, 9)); l = r * R.uniform(.8, 1.25); m = 16; t = np.linspace(0, 1, m); b = a + np.cumsum(R.normal(0, .035, m)); x, y = np.cos(b) * l * (.15 + t), np.sin(b) * l * (.15 + t); H = h * R.uniform(.75, 1.2) * (1 - t) ** 1.9 + .1 * (1 - t) + .02; W = w * (.55 - .4 * t); nx, ny = -np.sin(b), np.cos(b); rows = []
        for q, k in ((-1., -.15), (-1., .0), (-.72, .45), (-.3, .9), (0., 1.), (.3, .9), (.72, .45), (1., .0), (1., -.15)): z = np.where(k < 0, -.1, H * k); rows.append(np.stack([x + nx * W * q * (1.25 - .75 * max(k, 0)), y + ny * W * q * (1.25 - .75 * max(k, 0)), z], -1))
        L.append((np.stack(rows, 1).reshape(-1, 3), quads(m, 9)))
    V, F_ = join(L); return put(data("roots", V, F_, mat or bark(), True), at)


def rockm(r=1., seed=0, mat=None, sub=4, rough=.35, flat=(1., 1., .7), facet=0., f=1.1):
    """a boulder -> mesh"""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.); V = np.array([v.co[:] for v in b.verts]); F_ = np.array([[v.index for v in q.verts] for q in b.faces]); b.free(); n = Noise(seed); d = 1 + rough * n.fbm(V[:, 0] * f, V[:, 1] * f, V[:, 2] * f, 5, .5) + rough * .5 * n.ridge(V[:, 0] * f * 1.7, V[:, 1] * f * 1.7, V[:, 2] * f * 1.7, 3); V = V * d[:, None] * r * np.asarray(flat); return data("rock", V, F_, mat or stone(), not facet)


def cloud(size=(2., 1.2, .8), n=6, seed=0, mat=None, sub=2, rough=.35, fine=1.):
    """a heap cloud: lobes, puffs on the lobes, small puffs on the puffs; flat belly -> mesh, middle of the belly at the origin"""
    R = np.random.default_rng(seed); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.); U = np.array([v.co[:] for v in b.verts]); F_ = np.array([[v.index for v in q.verts] for q in b.faces]); b.free(); no = Noise(seed); C = []; sx, sy, sz = size; m = min(sx, sy)
    def dome(k): d = nrm(R.normal(size=(k, 3))); d[:, 2] = np.abs(d[:, 2]) * .9 + .05; return nrm(d)
    for i in range(n):
        u = (i + .5) / n * 2 - 1; h = (1 - u * u) ** .6; r = m * R.uniform(.26, .4) * (.55 + .45 * h); c = np.array([u * sx * .5 * R.uniform(.8, 1.05), R.uniform(-.25, .25) * sy, r * .35 + sz * .5 * h * R.uniform(.3, 1.)]); C.append((c, r * .96))
        for d in dome(int(20 * fine)):
            r1 = r * R.uniform(.26, .46); c1 = c + d * (r * .86); C.append((c1, r1))
            for e in dome(int(6 * fine)): C.append((c1 + nrm(e + d * .8) * r1 * .84, r1 * R.uniform(.28, .5)))
    c, r = np.array([q[0] for q in C]), np.array([q[1] for q in C]); V = c[:, None] + U[None] * r[:, None, None]; k = 2.6 / m; V = V + U[None] * (r[:, None] * rough * no.fbm(V[..., 0] * k, V[..., 1] * k, V[..., 2] * k, 4))[..., None]; z = V[..., 2]; V[..., 2] = np.where(z < 0, z * .12, z); i = np.arange(len(C))[:, None, None] * len(U)
    return data("cloud", V.reshape(-1, 3), (F_[None] + i).reshape(-1, 3), mat or fluff(), True)


def hidecam(o, cam=True, gloss=False, diff=False, shadow=False): o.visible_camera = not cam; o.visible_glossy = not gloss; o.visible_diffuse = not diff; o.visible_shadow = not shadow; return o


# ------------------------------------------------------------------ solid shapes from formulas (needs scikit-image)
def smin(a, b, k=.3): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k=.3): return -smin(-a, -b, k)


def iso(f, lo, hi, step=.05, flip=False):
    """surface f(X, Y, Z) = 0 -> (V, F); f < 0 inside the body. flip: the body is where f > 0 (caves)"""
    from skimage.measure import marching_cubes
    ax = [np.arange(a, b + step, step) for a, b in zip(lo, hi)]; X, Y, Z = np.meshgrid(*ax, indexing="ij", sparse=True); D = np.asarray(f(X, Y, Z), np.float32); D = np.ascontiguousarray(np.broadcast_to(D, tuple(len(a) for a in ax))).copy(); V, F_, _, _ = marching_cubes(D, 0., spacing=(step,) * 3, gradient_direction="ascent" if not flip else "descent"); V = V + np.asarray(lo)
    if not flip:                                                              # normals look out of the body
        i = np.linspace(0, len(V) - 1, 400).astype(int); n = vnorm(V, F_)[i]; g = np.asarray(f(*(V[i] + n * .02).T)) - np.asarray(f(*(V[i] - n * .02).T))
        if g.mean() < 0: F_ = F_[:, ::-1].copy()
    return V, F_


def vnorm(V, F_):
    """smooth normals of a triangle mesh"""
    a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; n = np.cross(b - a, c - a); N = np.zeros_like(V)
    for i in range(3):
        for k in range(3): N[:, k] += np.bincount(F_[:, i], n[:, k], len(V))
    return nrm(N)


def capsule(P, a, b, ra, rb=None):
    """distance to a round cone from a to b; P = (X, Y, Z)"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L2 = float(d @ d); h = np.clip(sum((P[i] - a[i]) * d[i] for i in range(3)) / L2, 0, 1); rb = ra if rb is None else rb; return np.sqrt(sum((P[i] - a[i] - h * d[i]) ** 2 for i in range(3))) - (ra + (rb - ra) * h)


def ell(P, c, r):
    """about the distance to an ellipsoid"""
    k0 = np.sqrt(sum(((P[i] - c[i]) / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum(((P[i] - c[i]) / r[i] ** 2) ** 2 for i in range(3))); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def fgclean(S, zmin=.05, zmax=99.):
    """take the floor out of <name>_fg: only things that stand on it stay (a glow drawn over the place would show its edge)"""
    import post, cv2
    from PIL import Image
    _, Z, _, _ = post.load(os.path.join(RAW, S.name + ".exr")); H_, W_ = Z.shape; k = H_ // 480; vv = (np.mgrid[0:H_, 0:W_][0] + .5) / k; z_ = S.h - (vv - S.hor) * np.minimum(Z, 1e4) / F; up = ((z_ > zmin) & (z_ < zmax)).astype(np.float32)
    for t, q in (("_fg", cv2.resize(up, (S.w, 480), interpolation=cv2.INTER_AREA) > .5), ("_2x_fg", cv2.resize(up, (S.w * 2, 960), interpolation=cv2.INTER_AREA))):
        n = os.path.join(HERE, "bg", S.name + t + ".webp"); a = np.array(Image.open(n).convert("RGBA")); a[..., 3] = (a[..., 3] * q).astype(np.uint8); a[a[..., 3] == 0] = 0; Image.fromarray(a).save(n, method=6, **(dict(lossless=True) if t == "_fg" else dict(quality=86)))
