"""canteen: the school canteen after a fight. Tables and chairs thrown about, ONE table in the middle stands untouched under a lamp; the counter with a lit glass at the right, night windows at the left
canteen = the room (with the shadow of the table), canteen_mid = only the table with the food: whoever sits behind it is drawn between the two (the cloth hides the legs). The dome is drawn by the engine
python p_canteen.py [prev]"""
from lib import *
import numpy as np, cv2
from PIL import Image
MODE = sys.argv[1] if len(sys.argv) > 1 else "full"
YB, H, XW = 4.7, 3.2, 2.75; TY, TW, TD, TH = .62, 1.42, .74, .77                                      # back wall, height, side walls; the table: front edge, width, depth, height

@material
def checker(a="#5d74b8", b="#2c3c7c", size=.42):
    t = T("checker", a); p = t.obj(); u = t.n("TexCoord", 3); c = t.n("TexChecker", Vector=u, Color1=a, Color2=b, Scale=1 / size); f = t.n("TexBrick", 1, at=dict(offset=0., offset_frequency=2, squash=1.), Vector=u, Scale=1., Mortar_Size=.006, Mortar_Smooth=.1, Brick_Width=size, Row_Height=size)
    k = t.mul(t.mr(t.noise(p, 1.1, 5, .6), .3, .7, .62, 1.08), t.mr(t.noise(p, 9, 5, .7), .3, .7, .85, 1.05)); return t.out(t.shade(c, t.mul(k, t.mr(f, 0, 1, 1, .35))), t.mr(t.noise(p, 4, 4), .35, .7, .12, .4), normal=t.bump(t.mr(f, 0, 1, 1, 0), .4, .005))

def build(name, table=True):
    S = Place(name, horizon=200, floor=322, seed=6); R = S.r
    TOP = paint("#9db8f4", wear=.12, dirt=.25, rough=.3, metal=0); LEG = paint("#c4d6fa", wear=.05, dirt=.2, rough=.3); WH = paint("#dfe9ff", wear=0, dirt=.12, rough=.22, metal=0); DK = paint("#17204a"); RED = paint("#b52a50", wear=.05, dirt=.1, metal=0); ST = steel("#9fb4e2", .28, .3); SEAT = paint("#5f86e0", wear=.1, dirt=.3, rough=.35)
    # ---- shell
    up = plaster("#5f73b2", under="#2a3870", cracks=.15, peel=0, stains=.35, bricks=False); low = tiles("#6f8cd0", .16, rough=.12, vary=.2, dirt=.35, gap=.006, grout="#131b44")
    WX = ((-2.0, .92), (-.92, .92)); WZ, WHH = 1.12, 1.55
    S.floor(checker(), (-XW - .3, XW + .3), (-7, YB + .3)); S.box((0, (YB - 7) / 2, H), (2 * XW + .6, YB + 7.4, .1), concrete("#34427c", stains=.3), bevel=0)
    S.wall((-XW - .1, YB + .05), (XW + .1, YB + .05), H, up, t=.1, holes=[(x + XW + .1, WZ, w, WHH) for x, w in WX]); S.box((-.9, YB - .012, 0), (3.7, .03, 1.02), low, bevel=0); S.box((-.9, YB - .02, 1.02), (3.7, .05, .05), RED)
    for x, w in WX: S.window((x, YB + .02, WZ), w, WHH, 0, paint("#8ea6dc", wear=.1), bars=(2, 3), glassy=False, depth=.1)
    for sx in (-1, 1): S.wall((sx * (XW + .06), -7), (sx * (XW + .06), YB + .1), H, up, t=.12); S.box((sx * (XW - .015), (YB - 7) / 2, 0), (.03, YB + 7, 1.02), low, bevel=0); S.box((sx * (XW - .02), (YB - 7) / 2, 1.02), (.05, YB + 7, .05), RED)
    # ---- the counter: steel, a glass case with light, pots, a dark board over it
    CX, CW, CYY = 1.72, 1.9, 3.55; S.box((CX, CYY + .32, 0), (CW, .7, .88), paint("#46589a", wear=.2, dirt=.4)); S.box((CX, CYY + .3, .88), (CW + .06, .8, .05), ST); g = S.geo("rail"); [g.cyl((CX - CW / 2, CYY - .22 - i * .07, .84), (CX + CW / 2, CYY - .22 - i * .07, .84), .016, ST, seg=8) for i in range(3)]; [g.box((CX - CW / 2 + .1 + i * (CW - .2) / 3, CYY - .18, .78), (.03, .3, .04), ST) for i in range(4)]; g.done(0)
    g = S.geo("case"); [g.box((CX + d * (CW / 2 - .02), CYY + .35, .93), (.035, .5, .56), ST) for d in (-1, 1)]; g.box((CX, CYY + .35, 1.49), (CW, .54, .035), ST); g.box((CX, CYY + .4, 1.2), (CW - .06, .36, .015), glass("#8fc4ff", .5)); g.box((CX, CYY + .12, 1.462), (CW - .1, .03, .025), emit("#c4ecff", 5)); g.done(.004)
    g = S.geo("food")
    for z in (.93, 1.215):
        x = CX - CW / 2 + .18
        while x < CX + CW / 2 - .1: g.lathe((x, CYY + .3, z), [(.05, 0), (.1, .012), (.105, .02), (0, .014)], WH, 16); g.ball((x, CYY + .3, z + .03), R.uniform(.045, .07), R.choice((paint("#a9c4f4", wear=0), paint("#5f8fe0", wear=0), paint("#c8ddff", wear=0))), 10, .7); x += .23
    g.done(0); S.area((CX, CYY + .1, 1.44), (CX, CYY + .3, .93), (CW - .2, .06), "#c4ecff", 16, 150, gloss=False); S.area((CX, CYY - .1, 1.2), (CX - .4, 0, .4), (CW, .4), "#9fdcff", 14, 150, gloss=False)
    g = S.geo("pots"); [(g.lathe((x, CYY + .42, 1.525), [(r, 0), (r, h), (r * 1.05, h), (r * 1.05, h + .015), (r * .2, h + .05), (0, h + .06)], ST, 20), g.ball((x, CYY + .42, 1.525 + h + .075), .02, DK, 8)) for x, r, h in ((1.12, .17, .24), (1.58, .14, .3), (2.05, .19, .2))]; g.done(0)
    S.box((CX, YB - .06, 2.2), (CW + .1, .05, .62), paint("#2a3a7a")); S.box((CX, YB - .09, 2.25), (CW, .02, .52), screen("#0b2c50", .35, .03), bevel=0)                                     # empty board
    # ---- thrown furniture. A canteen table: laminate top, steel legs
    def tbl(at, rot=0., tilt=(0., 0.), size=(1.35, .66, .74)):
        w, d, h = size; g = S.geo("tbl"); g.box((0, 0, h - .04), (w, d, .04), TOP); g.box((0, 0, h - .046), (w + .012, d + .012, .03), LEG)
        for x in (-1, 1): [g.cyl((x * (w / 2 - .12), y * (d / 2 - .07), h - .05), (x * (w / 2 - .06), y * (d / 2 - .05), 0), .027, LEG, seg=8) for y in (-1, 1)]; g.cyl((x * (w / 2 - .08), -d / 2 + .06, .16), (x * (w / 2 - .08), d / 2 - .06, .16), .014, LEG, seg=8)
        return g.done(.005, at, rot, tilt=tilt)
    def chr_(at, rot=0., tilt=(0., 0.)):
        g = S.geo("chr"); g.box((0, 0, .43), (.4, .4, .03), SEAT); g.box((0, .19, .62), (.38, .025, .26), SEAT)
        for x in (-1, 1): g.cyl((x * .17, -.17, .43), (x * .2, -.2, 0), .018, LEG, seg=6); g.cyl((x * .17, .18, .86), (x * .19, .21, 0), .018, LEG, seg=6)
        return g.done(.006, at, rot, tilt=tilt)
    sm = (1.12, .62, .74); tbl((-1.42, 1.75, .745), 9, (180, 0), sm); chr_((-1.5, 1.72, .93), 28, (172, 9)); tbl((-1.75, 3.2, .345), 62, (-90, 0)); chr_((-1.2, .95, .2), 200, (0, -90)); chr_((-.75, 3.3, .21), 165, (-90, 0))        # left heap
    tbl((1.12, 1.62, .33), -58, (-90, 0), sm); tbl((1.75, 2.75, .745), -14, (180, 0), sm); chr_((1.78, 2.7, .93), -30, (176, -8)); chr_((1.3, .98, .21), -62, (-90, 0)); chr_((.72, 3.4, 0), 24)                                    # right heap
    g = S.geo("dishes")
    for _ in range(34):
        x, y = R.uniform(-2.0, 2.0), R.uniform(-.1, 3.4)
        if abs(x) < .8 and y < 1.7: continue
        if R.random() < .55: g.lathe((x, y, .004), [(.05, 0), (.1, .014), (.11, .022), (.0, .012)], WH, 16)
        elif R.random() < .5: g.box((x, y, .004), (.34, .24, .018), R.choice((RED, SEAT, SEAT)), R.uniform(0, 180))
        else: [g.box((x + R.uniform(-.12, .12), y + R.uniform(-.1, .1), .004), (R.uniform(.03, .07), R.uniform(.02, .05), .01), WH, R.uniform(0, 180)) for _ in range(5)]
    g.done(.002)
    # ---- the only table that stands: white cloth down to the floor, steam goes up from the bowl
    w, d, h = TW, TD, TH; m = cloth("#c8d8ff", .5, dirt=.12); cy = TY + d / 2; L = []; g = S.geo("cloth"); n = 72; P = []                                                       # ring of the cloth: rounded rectangle with folds that grow to the floor
    for i in range(n):
        a = i / n * math.tau; c, q = math.cos(a), math.sin(a); k = 1 / max(abs(c) / (w / 2), abs(q) / (d / 2)); P.append((c * k, q * k, c, q, i))
    r0 = [g.bm.verts.new((x, y, h)) for x, y, *_ in P]; rr = [r0]
    for z, gr in ((h - .012, .012), (h * .6, .03), (h * .3, .05), (.012, .075)): rr.append([g.bm.verts.new((x + c * gr * (1 + .55 * math.sin(i * 1.05)), y + q * gr * (1 + .55 * math.sin(i * 1.05)), z)) for x, y, c, q, i in P])
    for A, B in zip(rr, rr[1:]): [g.bm.faces.new((A[k], B[k], B[(k + 1) % n], A[(k + 1) % n])) for k in range(n)]
    g.bm.faces.new(r0); g._set([v for r in rr for v in r], m, True); L.append(g.done(0, (0, cy, 0)))
    g = S.geo("band"); g.box((0, TY - .02, h - .1), (w + .03, .012, .045), RED); L.append(g.done(.003))
    g = S.geo("meal"); y = cy; z = h + .004
    g.lathe((-.02, y - .06, z), [(.09, 0), (.1, .012), (.17, .085), (.185, .1), (.175, .1), (.15, .075), (0, .07)], WH, 28); g.cyl((-.02, y - .06, z + .07), (-.02, y - .06, z + .078), .152, paint("#5fa8e8", wear=0, dirt=0, rough=.08), seg=28); g.tube([(.06, y - .1, z + .085), (.14, y - .16, z + .13), (.22, y - .2, z + .16)], .011, ST, 6)
    g.lathe((-.42, y, z), [(.08, 0), (.19, .02), (.2, .03), (0, .02)], WH, 26); [g.ball((-.42 + a, y + b, z + .06 + e), .062, paint("#e6eeff", wear=0, dirt=.1), 12, .8) for a, b, e in ((-.07, -.03, 0), (.07, -.03, 0), (0, .06, 0), (0, 0, .075))]
    [g.lathe((.5, y + .05, z + i * .016), [(.07, 0), (.12, .012), (.125, .018), (0, .01)], WH, 22) for i in range(6)]; g.lathe((.31, y + .12, z), [(.036, 0), (.045, .13), (.04, .13), (.03, .02)], glass("#a9d4ff", .4), 14); g.lathe((.5, y - .2, z), [(.03, 0), (.045, .015), (.05, .07), (.044, .07), (0, .03)], WH, 14); L.append(g.done(0))
    if not table:
        for o in L: o.visible_camera = False
    # ---- light: one lamp works, over the table; the moon from the windows
    b = S.lamp((0, TY + .35, H), .62, "#d2ecff", 190, 74, .5, .24, "#2c3c78", glow=9); S.lamp((-1.7, 3.0, H), .5, power=.01, k=0, glow=.05); S.lamp((1.7, 2.9, H), .7, power=.01, k=0, glow=.05)
    for x, w_ in WX: S.area((x, YB - .02, WZ + WHH / 2), (x * .8, 0, .2), (w_, WHH), "#7fa9ff", 30, 130, gloss=False); S.shaft((x, YB - .05, WZ + WHH / 2), (w_ / 2, 0, 0), (0, 0, WHH / 2), (.12, -1, -.62), 3.1, "#8fb8ff", .06, (2, 3), .12)
    S.area((-.4, -5.0, 2.4), (0, 2.4, .8), (2.2, 1.2), "#8fa4ff", 100, 120, gloss=False); S.spot((-2.3, -.6, 2.7), (-1.4, 1.9, .3), "#a9c6ff", 95, 46, .7, .2); S.spot((2.3, -.6, 2.7), (1.45, 1.9, .3), "#a9c6ff", 80, 46, .7, .2); S.ambient("#4c62c8", .14)
    return S

KW = dict(expo=1.35, contrast=1.3, haze="#2a46b4", haze_from=7, haze_len=8, haze_k=.2, fg=None, floor_dark=.45, glow=.5, em_k=.45)
if __name__ == "__main__":
    import post as pp
    if MODE == "prev": S = build("canteen"); S.render(prev=True); pp.process("canteen", prev=True, **KW)
    else:
        S = build("canteen", False); S.finish(20, **KW); S = build("canteen_table"); S.finish(20, **KW)
        a, b = (pp.load(os.path.join(RAW, n + ".exr"))[1] for n in ("canteen", "canteen_table")); m = (b < a * .985).astype(np.uint8)
        for tag, big in (("", 0), ("_2x", 1)):
            im = np.asarray(Image.open(f"{HERE}/bg/canteen_table{tag}.webp").convert("RGB")); al = (m if big else (cv2.resize(m.astype(np.float32), (270, 480), interpolation=cv2.INTER_AREA) >= .5).astype(np.uint8)) * 255
            if big: al = cv2.GaussianBlur(al, (0, 0), .5)
            Image.fromarray(np.dstack([im * (al[..., None] > 0), al]).astype(np.uint8)).save(f"{HERE}/bg/canteen{tag}_mid.webp", **(dict(quality=86) if big else dict(lossless=True)), method=6)
        for t in ("", "_em", "_2x"): os.remove(f"{HERE}/bg/canteen_table{t}.webp")
        v, u = np.nonzero(cv2.resize(m, (270, 480), interpolation=cv2.INTER_NEAREST)); print("table px [x, y, w, h]:", [int(u.min()), int(v.min()), int(u.max() - u.min() + 1), int(v.max() - v.min() + 1)])
