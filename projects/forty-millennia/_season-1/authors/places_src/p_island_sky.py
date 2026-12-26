"""island_sky: high over the sea at night. Below: an island like a crescent with a black lagoon, heaps of clouds. Above row 104 the sky of the engine, its moon sinks behind the sea.
A diorama: 1 unit is about 1.3 km. island_sky_fg = the near clouds from a render of their own (nothing crosses the top and bottom edge: the layer may be scrolled up in a loop of 480)"""
from lib_b import *
import shutil
SKY = (.62, 1.05, .0)
CX, CY_, RX, RY = -.12, 1.55, 1.36, 1.86                                     # the island: middle, half axes
no, n2 = Noise(4), Noise(9)

def land(X, Y):
    """height of the relief in units; the sea is 0"""
    x, y = (X - CX) / RX, (Y - CY_) / RY; w = .10 * no.fbm(x * 2.2, y * 2.2, 0, 5); r = np.hypot(x, y) + w; q = np.hypot(x - .30, y + .34) + w * .8; d = np.minimum(1 - r, (q - .70) * 1.0); e = ss(0, .30, d)                      # d > 0: land
    hills = .5 + .5 * n2.ridge(X * 2.1, Y * 1.6, 0, 5); peak = np.exp(-(((x + .62) / .22) ** 2 + ((y - .42) / .26) ** 2)); trees = no.fbm(X * 26, Y * 20, 0, 3)
    return np.where(d > 0, .012 + e * (.05 + .16 * hills) + .42 * peak * (.6 + .5 * hills) + trees * .022 * ss(.03, .08, d), np.maximum(d * .5, -.2)), d

def lights(S, k=1.):
    S.moon((3.4, 6.5, 6.), (0, 0, 0), "#dcebff", 6. * k, 2.).visible_glossy = False; S.area((-2.4, -5, 6), (0, 2, .5), (4, 3), "#8fa8ff", 90 * k, gloss=False); S.ambient("#4a64d8", .2)

def main():
    S = Place("island_sky", horizon=104, floor=322, seed=5); R = S.r; lights(S); skydome(S, power=.3, moon=(200, 86), low="#5f86e0", mpow=7, mr_=24)
    x, y = np.meshgrid(np.linspace(-2.1, 2.1, 520), np.linspace(-1.2, 4.4, 620)); z, d = land(x, y); keep = d > -.03
    t = T("island"); c = t.n("Attribute", 2, at=dict(attribute_name="c")); p = t.obj(); jun = t.shade("#2a6088", t.mr(t.noise(p, 30, 3, .7), .3, .7, .45, 1.35)); col = t.mix(t.mr(c, .10, .13), "#c4d8ff", jun); m = t.out(col, .8, normal=t.bump(t.noise(p, 40, 3, .7), .6, .02), Specular_IOR_Level=.2)
    put(grid("island", np.stack([x, y, np.maximum(z, -.02)], -1), m, col=np.clip(d + .1, 0, 1) * .9 + .02 * no(x * 9, y * 9)))
    # the sea: a mirror with small waves; light shallows near the shore, a thin line of surf
    yy = np.r_[np.linspace(-3.6, 5.2, 700), np.geomspace(5.3, 400, 60)]; xx = np.linspace(-1, 1, 420); X = xx[None] * np.maximum(3.1, (yy - CY) * .42)[:, None]; Y = np.repeat(yy[:, None], 420, 1); _, d = land(X, Y); f = .35 + .65 * ss(-.2, .5, n2.fbm(X * 3, Y * 3)); sh = np.exp(np.minimum(d, 0) / .10) * f; surf = np.exp(-((d + .035 + .018 * n2.fbm(X * 7, Y * 7)) / .012) ** 2) * ss(-.15, .35, no.fbm(X * 5, Y * 5, 3))
    t = T("sea"); c = t.n("Attribute", 0, at=dict(attribute_name="c")); a, b = t.sep(c, 0), t.sep(c, 1); q = t.vm("MULTIPLY", t.n("TexCoord", 3), (1., 1., 1.)); h = t.add(t.noise(q, 16, 4, .6), t.mul(t.noise(q, 60, 3, .6), .5)); col = t.mix(a, t.shade("#0e2566", t.mr(t.noise(q, 5, 4, .6), .3, .7, .7, 1.2)), "#35b4d4"); col = t.mix(b, col, "#e4f4ff"); w = dashes(t, S); em = t.add(t.add(t.mul(a, .42), t.mul(b, .5)), .17)
    m = t.out(col, .09, normal=t.bump(h, .4, .012), Specular_IOR_Level=.55, emit=col, power=em); t.nt.nodes.remove([n for n in t.nt.nodes if n.type == "OUTPUT_MATERIAL"][0]); pr = [n for n in t.nt.nodes if n.type == "BSDF_PRINCIPLED"][0].outputs[0]; t.n("OutputMaterial", None, Surface=t.n("MixShader", i0=t.mr(w, 0, 1, .2, 1), i1=t.n("AddShader", i0=t.n("BsdfDiffuse", Color=t.shade(col, .42)), i1=t.n("Emission", Color=col, Strength=em)), i2=pr))
    put(grid("sea", np.stack([X, Y, 0 * X], -1), m, col=np.stack([np.clip(sh, 0, 1), np.clip(surf, 0, 1), 0 * sh], -1)))
    # clouds under the camera, small ones far away
    fl = fluff("#c3d3fb", "#1c3494", .16, scale=5.); C = [cloud((1.3, .8, .6), 6, s, fl) for s in range(5)]
    for x, y, z, s, k, r in ((-1.35, -.55, .62, .72, 0, 10), (1.5, .1, .55, .62, 1, -20), (1.85, 2.5, .5, .8, 2, 30), (-2.5, 3.4, .5, 1.0, 3, 0), (.75, -1.35, .78, .42, 4, 60), (-.2, 3.9, .42, .5, 1, 12), (-.75, -1.9, .95, .3, 2, 80)): put(C[k], (x, y, z), r, (s * R.uniform(.9, 1.3), s, s * .9))
    for _ in range(46): y = 5 + 26 * R.random() ** 1.3; x = R.uniform(-1, 1) * (y - CY) * .3; s = R.uniform(.35, 1.0) * (1 + y * .035); put(C[R.randrange(5)], (x, y, .45 + .1 * R.random()), R.uniform(0, 360), (s * 1.5, s, s * .62))
    S.finish(expo=1.35, contrast=1.35, haze="#3d59b4", haze_from=8, haze_len=12, haze_k=.8, floor_dark=.3, glow=.5, vig=.3, edge=.12, spot=[(135, 430, 200, 90, -.35)])

def near():
    S = Place("island_near", horizon=104, floor=322, seed=8); lights(S); fl = fluff("#c3d3fb", "#1c3494", .16, scale=6.); C = [cloud((1., .7, .55), 6, s + 20, fl, sub=3) for s in range(3)]
    for u, v, y, s, k, r in ((-14, 92, -2.9, .58, 0, 0), (292, 226, -3.1, .54, 1, 40), (-12, 408, -3.2, .56, 2, 20), (272, 440, -2.9, .46, 0, 70)): put(C[k], (S.wx(u, y), y, S.wz(v, y)), r, (s * 1.25, s, s))
    S.finish(expo=1.35, contrast=1.35, haze_k=0, floor_dark=0, glow=.5, vig=0, edge=.12)
    if len(sys.argv) < 2 or sys.argv[1] == "post":
        for a, b in (("", "_fg"), ("_2x", "_2x_fg")): os.replace(f"{HERE}/bg/island_near{a}.webp", f"{HERE}/bg/island_sky{b}.webp")
        os.remove(HERE + "/bg/island_near_em.webp")

if __name__ == "__main__":
    if "near" not in sys.argv: main()
    if "far" not in sys.argv: near()
