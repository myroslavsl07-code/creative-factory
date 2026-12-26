"""machine: the mountain forty thousand years ago. Night, downpour, a giant round machine on the top, thousands kneel on the steps before it
machine = the place without people, machine_mid = only the kneeling people (own layer, see `mid`). No frozen rain in the picture: the engine draws it
python p_machine.py [prev|full|post]   prev = one draft with people"""
from lib import *
import numpy as np, cv2
from PIL import Image
ART = HERE + "/art/"; os.makedirs(ART, exist_ok=True); MODE = sys.argv[1] if len(sys.argv) > 1 else "full"
MU, MV = 150, 84                                                                                   # middle of the machine in px

def fbm(h, w, seed, base=3, oct_=6, ax=1.):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for o in range(oct_): n = base * 2 ** o; out += a * cv2.resize(r.random((max(2, int(n * h / w * ax) + 2), n + 2), np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .52
    return out / t

def art_sky():
    """storm: a whirl of clouds round the machine, ridges at the sides"""
    H, W = 780, 810; v, u = np.mgrid[0:H, 0:W].astype(np.float32); cu, cv_ = MU * 3, MV * 3; dx, dy = u - cu, (v - cv_) * 1.35; r = np.hypot(dx, dy); a = np.arctan2(dy, dx)
    n1 = fbm(900, 1400, 5, 4, 6); X = ((a / (2 * np.pi) + .5 + .55 * np.log1p(r / 60)) % 1.) * 1399; Y = np.clip(np.log1p(r / 40) * 260, 0, 899); X2 = np.minimum(X, 1399 - X) * 1.9 % 1399
    sw = cv2.remap(n1, X2.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR); fl = fbm(H, W, 9, 5, 6, .6); k = np.clip(1 - r / 620, 0, 1); c = np.clip((sw * (.35 + .65 * k) + fl * (.65 - .65 * k * .8) - .34) * 2.6, 0, 1)
    lo, hi = np.array([7, 10, 34], np.float32), np.array([78, 112, 200], np.float32); gl = np.exp(-(r / 210) ** 1.4)[..., None]; im = lo + (hi - lo) * (c ** 1.3)[..., None] * (.3 + .9 * gl) + np.array([60, 130, 210], np.float32) * gl * .55
    for sd, y0, amp, col in ((3, 470, 190, (22, 32, 84)), (8, 540, 150, (12, 18, 54))):
        rg = fbm(8, W, sd, 5, 6)[4]; side = np.abs(np.arange(W) - W / 2) / (W / 2); line = y0 + 60 - amp * 1.5 * side ** 1.2 - (rg - .5) * 150; m = np.clip((v - line[None]) / 3, 0, 1)[..., None]; im = im * (1 - m) + np.array(col, np.float32) * m
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(ART + "machine_sky.png")

STEPS, Y0, RUN, RISE = 20, 10., 2.6, .4
def ax(y): return .035 * (y - Y0) if y > Y0 else 0.                                                 # the axis of the stairs bends to the machine
def gz(y): return RISE * (math.floor((y - Y0) / RUN) + 1) if y > Y0 else 0.

def build(name, people):
    S = Place(name, horizon=200, floor=322, seed=31); R = S.r
    ST = blocks("#5a6aa0", w=1.6, h=.4, stains=.6); IR = paint("#4a5c94", wear=.5, dirt=.6, rough=.38, metal=.6); IR2 = paint("#33437c", wear=.45, dirt=.6, rough=.42, metal=.5); DK = paint("#121936", wear=.2); CY1 = emit("#6fe8ff", 7); CY2_ = emit("#bdf4ff", 14); WT = wet("#46558a", puddles=.62, kind="tiles", tile=1.1, scale=.4)
    S.picture((S.wx(135, 300), 300, S.wz(260, 300)), S.wx(270, 300) - S.wx(0, 300), S.wz(0, 300) - S.wz(260, 300), ART + "machine_sky.png", power=.8)
    # wet square and the giant steps
    S.floor(WT, (-14, 14), (-7, Y0 + .1), -.1); g = S.geo("dais"); dm = blocks("#33406e", w=1.5, h=1.02, gap=.014, stains=.7, rough=.95)            # dry slabs under the heroes: no mirror behind the captions
    [g.box((-4.5 + i * 1.5 + (.75 if j else 0), -.72 + j * 1.06, -.12), (1.485, 1.045, .12), dm, R.uniform(-.3, .3), (R.uniform(-.3, .3), R.uniform(-.3, .3))) for i in range(7) for j in range(2)]; g.done(.02); g = S.geo("steps"); wt = wet("#7286c4", puddles=.5, scale=.35, dark=.6)
    for i in range(STEPS): y = Y0 + i * RUN; w = 44; g.box((ax(y + 1.3), y + RUN / 2 + 26 * 0, RISE * i), (w, RUN + .02, RISE), wt)
    top = RISE * STEPS; ye = Y0 + STEPS * RUN; g.box((ax(ye), ye + 14, 0), (60, 28, top), ST); g.done(.05)
    for i in range(0, STEPS): y = Y0 + i * RUN; S.box((ax(y), y - .012, RISE * (i + 1) - .06), (44, .02, .05), paint("#7f94cc", wear=.3, rough=.3), bevel=0)
    # ---- the machine
    D = 82.; k = F / (D - CY); C = Vector((S.wx(MU, D), D, S.wz(MV, D))); RR = 88 / k                # radius 88 px
    def ring(rad_, tube, tilt, spin, mat, seg, teeth=0, glyph=0, gm=None, wide=1.):
        g = S.geo("ring"); n = seg
        P = lambda a, r_, d: (math.cos(a) * r_, d, math.sin(a) * r_)
        prof = [(-tube, -tube * wide), (tube, -tube * wide), (tube, tube * wide), (-tube, tube * wide)]; rg = [[g.bm.verts.new(P(i / n * math.tau, rad_ + q[0], q[1])) for q in prof] for i in range(n)]
        for i in range(n):
            A, B = rg[i], rg[(i + 1) % n]; [g.bm.faces.new((A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j])) for j in range(4)]
        g._set([v for q in rg for v in q], mat)
        for i in range(teeth):
            a = i / teeth * math.tau; M = Matrix.Translation(P(a, rad_ + tube * 1.25, 0)) @ Euler((0, -a, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((tube * 1.3, tube * wide * 2.5, rad_ * math.tau / teeth * .56, 1)); g._set(bmesh.ops.create_cube(g.bm, size=1, matrix=M)["verts"], mat)
        for i in range(glyph):
            a = (i + .5) / glyph * math.tau; M = Matrix.Translation(P(a, rad_, -tube * wide - .06)) @ Euler((0, -a, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((tube * .7, .1, rad_ * math.tau / glyph * (.62 if i % 3 else .34), 1)); g._set(bmesh.ops.create_cube(g.bm, size=1, matrix=M)["verts"], gm)
        ob = g.done(.05, C); ob.rotation_euler = Euler((rad(tilt), 0, rad(spin)), "XYZ"); return ob
    ring(RR * .93, RR * .062, 0, 0, IR, 72, 24, 36, CY1, .9); ring(RR * .74, RR * .032, 8, 34, IR, 64, 0, 30, CY1, 1.3); ring(RR * .56, RR * .036, -24, -40, IR2, 56, 16, 0, CY1, 1.); ring(RR * .37, RR * .026, 40, 12, IR, 48, 0, 18, CY2_, 1.2)
    g = S.geo("core"); g.ball(C, RR * .17, CY2_, 24); g.done(0); g = S.geo("cage"); [g.tube([C + Euler((rad(q), 0, rad(p))).to_matrix() @ Vector((math.cos(a) * RR * .23, 0, math.sin(a) * RR * .23)) for a in [i / 24 * math.tau for i in range(25)]], RR * .011, IR2, 5) for q, p in ((0, 0), (90, 0), (30, 60), (-30, -60))]; g.done(0)
    g = S.geo("spokes")
    for i in range(8): a = rad(22.5 + i * 45); g.tube([C + Vector((math.cos(a) * RR * q, .8, math.sin(a) * RR * q)) for q in (.6, .9)], RR * .022, IR2, 6)
    # two claws hold it, cables, ribs of the base
    for sx in (-1, 1):
        pts = [(sx * 1.32, -.95), (sx * 1.24, -.5), (sx * 1.08, -.12), (sx * .98, .16)]; Q = smooth([C + Vector((q[0] * RR, 1.2, q[1] * RR)) for q in pts], 6); m = len(Q); g.tube(Q, [RR * (.13 - .085 * i / m) for i in range(m)], IR2, 8)
        for j in range(3): b = C + Vector((sx * RR * (1.7 + j * .5), -2, -RR * 1.0)); g.tube(hang(C + Vector((sx * RR * (.8 - j * .1), 1, RR * (.5 + j * .14))), b, RR * .16, 10), RR * .012, DK, 5)
    g.done(.05); S.box((C.x, D - 1, top - .1), (RR * 2.5, 9, 1.0), ST, bevel=.05); S.box((C.x, D - 1, top + .8), (RR * 1.9, 7, 1.1), ST, bevel=.05)
    # stone pillars with burning signs along the steps
    for y, off in ((20.5, 6.1), (31, 8.6), (46.6, 11.6)):
        for sx in (-1, 1):
            z = gz(y); x = ax(y) + sx * off; h = 7.2 + (sx > 0) * .8; S.column((x, y, z - .3), 1.15, h, blocks("#4d5d96", w=1.2, h=.6, stains=.6)); S.box((x, y - .62, z + 1.0), (.2, .06, h * .3), CY1, bevel=0); S.box((x, y - .62, z + 1.4 + h * .3), (.5, .06, .16), CY1, bevel=0); S.box((x, y - .62, z + 1.75 + h * .3), (.2, .06, h * .2), CY1, bevel=0)
    # broken slabs near the camera
    g = S.geo("slabs"); [g.box((x, y, -.03), (a, b, .16), blocks("#3a4878", w=1.6, h=.4, stains=.6), q, (R.uniform(-4, 4), R.uniform(-4, 4))) for x, y, a, b, q in ((-1.15, -2.3, .9, .6, 14), (1.05, -2.55, .8, .7, -20), (.75, -2.0, .4, .3, 30))]; g.done(.02); S.rubble((-.55, -2.5, 0), .4, 14, .09, concrete("#3a4878", vary=.4), heap=.1)
    # ---- people on their knees, backs to us
    if people:
        CLO = [cloth("#26325f", .3), cloth("#1f2a55", .3), cloth("#303c70", .3)]; HR_ = paint("#0c1128", wear=0, dirt=0); SK = paint("#5a6aa4", wear=0, dirt=.2); meshes = []
        for v in range(6):
            g = S.geo("man"); c = CLO[v % 3]; bow = v >= 4
            if not bow: g.lathe((0, 0, 0), [(.31, 0), (.3, .1), (.2, .27), (.155, .42), (.2, .62), (.185, .7), (.07, .76), (.055, .8)], c, 12); g.ball((0, .05 + .02 * v, .9), .118, HR_, 10, 1.1); (g.ball((0, .02, 1.05), .055, HR_, 8) if v % 2 else None); [g.tube([(sx * .19, 0, .66), (sx * .24, .1, .46), (sx * .12, .24, .4)], .06, c, 6) for sx in (-1, 1)]
            else: g.lathe((0, -.06, 0), [(.3, 0), (.29, .1), (.2, .26), (.15, .36)], c, 12); g.tube([(0, -.06, .3), (0, .06, .5), (0, .2, .64), (0, .26, .7)], [.15, .19, .18, .06], c, 10); g.ball((0, .33, .8), .115, HR_, 10); [g.tube([(sx * .18, .16, .58), (sx * .22, .3, .36), (sx * .1, .4, .2)], .055, c, 6) for sx in (-1, 1)]
            o = g.done(0); meshes.append(o.data); bpy.data.objects.remove(o)
        n = 0
        for i in range(-1, STEPS):
            y = Y0 + (i + .5) * RUN; z = RISE * (i + 1); half = 135 / F * (y - CY) * 1.12 + 1; gap = 1.12; q = int(half * 2 / gap) + 2
            for j in range(-q // 2, q // 2 + 1):
                x = (j + (.5 if i % 2 else 0)) * gap
                if abs(x) < .75 + .012 * y or R.random() < .04: continue
                if any(abs(y - py) < 1.2 and abs(abs(x) - off) < .95 for py, off in ((20.5, 6.1), (31, 8.6), (46.6, 11.6))): continue
                o = bpy.data.objects.new("man", R.choice(meshes)); o.location = (ax(y) + x + R.uniform(-.09, .09), y + R.uniform(-.2, .2), z); s = R.uniform(.92, 1.1); o.scale = (s, s, s); o.rotation_euler = (0, 0, rad(R.uniform(-9, 9))); S.sc.collection.objects.link(o); n += 1
        print("people:", n)
    # ---- light: the core burns, everything else is dark
    S.moon((C.x, D, C.z + 8), (ax(20), 14, 1.), "#b4eeff", 6, 2.5); S.area((C.x, D - 8, C.z), (0, 20, 0), (16, 16), "#8fe6ff", 26000, 150, gloss=False); S.point((C.x, D - 7, C.z), "#c9f6ff", 9000, 2.); S.area((-1.5, -5.4, 4), (0, 6, 1), (4, 2), "#7f94ff", 120, 130, gloss=False); S.ambient("#2f48b8", .3)
    S.beam((C.x, D - 6, C.z), (0, 6, -1), 3, 13, "#7fdcff", .006)
    return S, C, RR

KW = dict(expo=1.25, contrast=1.3, haze="#3a63c8", haze_from=16, haze_len=60, haze_k=.42, fg=4.0, floor_dark=.5, glow=.55, em_k=.5)
if __name__ == "__main__":
    import post as pp
    art_sky()
    if MODE == "prev": S, C, RR = build("machine", True); print("core px", S.px(*C)); S.render(prev=True); pp.process("machine", prev=True, **KW)
    else:
        S, C, RR = build("machine", False); S.finish(20, **KW); print("core px", [round(v, 1) for v in S.px(*C)])
        S, C, RR = build("machine_crowd", True); S.finish(20, **{**KW, "fg": None})                 # second render, with people; only their pixels go to _mid
        a, b = (pp.load(os.path.join(RAW, n + ".exr"))[1] for n in ("machine", "machine_crowd")); m = (b < a * .985).astype(np.uint8)
        for tag, big in (("", 0), ("_2x", 1)):
            im = np.asarray(Image.open(f"{HERE}/bg/machine_crowd{tag}.webp").convert("RGB")); al = (m if big else (cv2.resize(m.astype(np.float32), (270, 480), interpolation=cv2.INTER_AREA) >= .5).astype(np.uint8)) * 255
            if big: al = cv2.GaussianBlur(al, (0, 0), .5)
            Image.fromarray(np.dstack([im * (al[..., None] > 0), al]).astype(np.uint8)).save(f"{HERE}/bg/machine{tag}_mid.webp", **(dict(quality=86) if big else dict(lossless=True)), method=6)
        for t in ("", "_em", "_2x"): os.remove(f"{HERE}/bg/machine_crowd{t}.webp")
        print("people cover", round(float(m.mean()) * 100, 1), "% of the picture")
