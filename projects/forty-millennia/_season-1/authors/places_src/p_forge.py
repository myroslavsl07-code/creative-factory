"""forge: the repair shop in the jungle. A giant tree, on its trunk the sign РЕМОНТ and an empty sheet of the wanted poster; anvil on a log and a furnace with blue fire on the right
forge_anvil = the anvil alone on a transparent picture: draw the smith, then this layer, and he stands behind the anvil"""
from lib_b import *
from PIL import Image, ImageDraw, ImageFont
import glob
ART = HERE + "/art/"; FONT = sorted(glob.glob(HERE + "/test/assets/fonts/*.*tf"))[0]

def art():
    r = random.Random(4); im = Image.new("RGB", (640, 176), (44, 58, 112)); d = ImageDraw.Draw(im)
    for k in range(3):
        d.rectangle((0, k * 59, 640, k * 59 + 55), fill=[(52, 68, 128), (44, 58, 112), (49, 64, 121)][k])
        for _ in range(26): x, y, l = r.randrange(640), k * 59 + r.randrange(6, 50), r.randrange(30, 150); d.line((x, y, x + l, y), fill=(36, 48, 98), width=3)
    f = ImageFont.truetype(FONT, 88); w = d.textlength("РЕМОНТ", font=f); d.text(((640 - w) / 2 + 5, 48), "РЕМОНТ", font=f, fill=(14, 20, 52)); d.text(((640 - w) / 2, 42), "РЕМОНТ", font=f, fill=(222, 238, 255)); im.save(ART + "forge_sign.png")
    im = Image.new("RGB", (300, 420), (178, 198, 236)); d = ImageDraw.Draw(im)
    for _ in range(60): x, y, q = r.randrange(300), r.randrange(420), r.randrange(8, 44); d.ellipse((x, y, x + q, y + q * .6), fill=tuple(int(v * r.uniform(.93, 1.03)) for v in (178, 198, 236)))
    d.rectangle((14, 14, 286, 406), outline=(110, 134, 190), width=5); im.save(ART + "forge_poster.png")

art(); ONLY = "anvil" in sys.argv; sys.argv = [q for q in sys.argv if q != "anvil"]; S = Place("forge", horizon=200, floor=322, seed=31); R = S.r; no = Noise(3)
AX, AY = 1.02, .12; TX, TY = -.55, 4.3                                       # anvil; middle of the tree
# ground: trodden earth, a few puddles, roots
def f(X, Y): return .05 * no.fbm(X * .9, Y * .9, 0, 4) * ss(.3, 2.2, np.hypot(X * .8, Y)) + .35 * ss(3.5, 9, Y) + .2 * ss(1.6, 4, np.abs(X)) * ss(-1, 2, Y)
def soak(X, Y, Z): return np.clip(.2 + .55 * np.exp(-(((X + .25 + .3 * no(Y * 1.3, 2.)) / .85) ** 2 + ((Y + 2.05) / .42) ** 2) ** 2) + .5 * np.exp(-(((X + .75) / .5) ** 2 + ((Y - 1.15) / .3) ** 2) ** 2), 0, 1)
ground(f, wetsand("#33406e", "#0a1030", 1.4, .85, .11), x=(-9, 9), y=(-5.2, 26), nx=240, ny=280, col=soak)
# the giant tree
bk = bark("#4a5c9c", .3, .55, moss="#2c7c98", deep=1.); H = np.linspace(-.1, 9, 46); rr = 1.02 + .9 * np.exp(-(H + .1) * 1.15) - .02 * H; ax = np.stack([TX + .10 * np.sin(H * .5), TY + .03 * H, H], -1)
def flute(a, u): h = u * 9.1; return 1 + (.05 + .24 * np.exp(-h * .8)) * np.cos(a * 7 + .5 * np.sin(h * .7)) + .05 * no.fbm(np.cos(a) * 1.8, np.sin(a) * 1.8, h * .55, 4) + .03 * np.cos(a * 15 + h * .6)
tube(ax, rr, bk, 96, flute); roots(S, (TX, TY, 0), 9, 1.9, 1.35, bk, 5, .34, a0=172, span=196)
for p, q, r0 in (((TX - .5, TY - .2, 4.6), (-3.6, 2.2, 5.6), .38), ((TX + .6, TY - .3, 4.9), (3.2, 1.2, 5.9), .42)): c = curve([p, (np.array(p) + q) / 2 + [0, 0, .5], q], 8); tube(c, np.linspace(r0, r0 * .5, len(c)), bk, 16, lambda a, u: 1 + .1 * np.sin(a * 4 + u * 9))
# leaves over the head, jungle behind
lf, ld, lt = leaf_("#24608a", .6), leaf_("#183f6c", .6), leaf_("#2f7c9c", .6); bs = [bush((1.4, 1.2, .9), 420, .34, s, (lf, ld)[s % 2]) for s in range(4)]
for i in range(16): x = -3.4 + i * .46; put(bs[i % 4], (x, R.uniform(.9, 3.2), 5.15 + R.uniform(-.25, .5) + .10 * abs(x)), R.uniform(0, 360), R.uniform(.7, 1.05))
tr = [tree(7., .2, (2.2, 2., 1.6), s, 700, .38, (ld, lf)[s % 2]) for s in range(3)]; pl = [plant(9, 1.5, .24, s, (lf, lt)[s % 2], .8, tilt=(-70, -25)) for s in range(3)]; fr = [fern(11, 1.1, s, (lt, lf)[s % 2], .3) for s in range(2)]
for x, y, k in ((-4.2, 8.5, 1), (-2.9, 11, 1.1), (2.4, 9.5, 1.), (3.9, 7.8, 1.), (1.6, 13, 1.2), (4.9, 11, 1.1), (-5.6, 12, 1.2), (-.4, 15, 1.2), (3.2, 15, 1.2)): put(tr[R.randrange(3)], (x, y, 0), R.uniform(0, 360), k)
for x, y, z in [(R.uniform(-5, 5), R.uniform(7.5, 10), R.uniform(.2, 1.6)) for _ in range(26)]: put(bs[R.randrange(4)], (x, y, z), R.uniform(0, 360), R.uniform(.7, 1.1))
for x, y, k in ((-2.35, 3.0, .95), (-2.9, 4.4, 1.1), (2.5, 4.6, 1.15), (3.0, 3.6, 1.), (1.55, 5.6, 1.1)): put(pl[R.randrange(3)], (x, y, .1), R.uniform(0, 360), k)
for x, y, k in ((-1.95, 1.9, .8), (-1.75, 2.5, .7), (1.95, 2.9, .7)): put(fr[R.randrange(2)], (x, y, .05), R.uniform(0, 360), k)
vines(S, [(x, y, 5.2) for x, y in ((-1.9, 2.6), (-1.62, 2.9), (1.2, 2.9), (1.5, 2.4), (.95, 3.4), (-2.2, 2.2), (1.85, 3.2))], (1.0, 2.6), bark("#2c3a70", .2), .012, 1.2, 4, lf, .2, .13)
# sign and poster on the trunk
SX, SY = -.62, 2.78; g = S.geo("sign"); wd = wood("#3d4c88", plank=0); g.box((0, .02, -.02), (1.72, .05, .5), wd); g.quad([(-.84, -.012, 0), (.84, -.012, 0), (.84, -.012, .462), (-.84, -.012, .462)], picture(ART + "forge_sign.png", .16, .6)); [g.ball((x, -.03, z), .022, steel(), 8) for x in (-.79, .79) for z in (.05, .41)]; g.done(.006, (SX, SY, 2.13), 0, tilt=(0, -2.2))
for x in (-.72, .72): S.cable((SX + x, SY + .03, 2.58), (SX + x * .8, SY + .15, 3.95), 0, .012)
PX, PZ, PW, PH = -.64, 2.72, .72, .96; g = S.geo("poster"); g.quad([(-PW / 2, 0, 0), (PW / 2, 0, 0), (PW / 2, 0, PH), (-PW / 2, 0, PH)], picture(ART + "forge_poster.png", .12, .8)); [g.ball((x * PW * .43, -.01, z), .02, paint("#a3173a"), 8) for x in (-1, 1) for z in (.05, PH - .05)]; g.done(0, (PX, SY - .02, PZ), 0, tilt=(0, 0))
a, b = S.px(PX - PW / 2, SY - .02, PZ + PH), S.px(PX + PW / 2, SY - .02, PZ); print("poster px", [round(q, 1) for q in (a[0], a[1], b[0] - a[0], b[1] - a[1])])
# the furnace: a stone tower, its mouth at the height of the chest is full of blue fire, a crooked chimney
FX_, FY, ROT = 1.42, 2.25, -14; cl = stone("#5a6cac", .2, 2.2, .6, bump=.6); dk = paint("#141c3c", wear=.3); st = steel("#8fa4cf", .36, .5); rot = rad(ROT); MZ, MW, MH = .98, .33, .36
n1 = Noise(11); A, U = np.meshgrid(np.linspace(0, TAU, 120, endpoint=False), np.linspace(0, 1, 60)); Z_ = U * 2.0; prof = np.interp(Z_, (0, .1, 1.0, 1.35, 1.6, 1.8, 1.93, 2.0), (.80, .76, .68, .64, .52, .36, .22, .15)); rows = np.floor(Z_ / .24); br_ = np.abs(((A * 2.6 + rows * .5) % 1) - .5); joint = np.maximum(ss(.44, .5, br_), ss(.42, .5, np.abs((Z_ / .24) % 1 - .5))); rad_ = prof * (1 + .05 * n1.fbm(np.cos(A) * 2, np.sin(A) * 2, U * 3, 4)) - .035 * joint
X_, Y_ = np.sin(A) * rad_, -np.cos(A) * rad_; P = np.stack([X_ * math.cos(rot) - Y_ * math.sin(rot) + FX_, X_ * math.sin(rot) + Y_ * math.cos(rot) + FY, Z_], -1); F_ = quads(60, 120, True); aa = (A + np.pi) % TAU - np.pi; c = (np.abs(aa * .68) / MW) ** 2.4 + (np.abs(Z_ - MZ) / MH) ** 2.4; put(data("furnace", P.reshape(-1, 3), F_[c.reshape(-1)[F_].min(1) > 1], cl, True))
def loc(x, y, z): return (FX_ + x * math.cos(rot) - y * math.sin(rot), FY + x * math.sin(rot) + y * math.cos(rot), z)
g = S.geo("mouth"); sl = stone("#7184c4", .2, 2.5, 0)
for t in np.linspace(-2.45, 2.45, 13): g.rock(loc(math.sin(t) * (MW + .05), -.69, MZ + math.cos(t) * (MH + .05)), .115, sl, R, .9, .16)
g.done(0); S.box(loc(0, -.74, MZ - MH - .13), (.98, .3, .1), sl, ROT, bevel=.02); g = S.geo("fire"); fi = [emit("#3f8cff", 4), emit("#6fd4ff", 7), emit("#dcf8ff", 13)]
for i in range(30):
    k = i % 3; x = R.uniform(-.25, .25) * (1 - .2 * k); h = R.uniform(.26, .58) * (1 - .22 * k); q = loc(x, -.28 - .1 * k + R.uniform(-.05, .05), MZ - MH + .02); w = R.uniform(.05, .09) * (1 - .15 * k); s_ = R.uniform(-.06, .06); m = math.cos(rot), math.sin(rot); vv = [g.bm.verts.new((q[0] + a * m[0], q[1] + a * m[1], q[2] + b)) for a, b in ((-w, 0), (w, 0), (w * .75, h * .45), (s_, h), (-w * .75, h * .45))]; g.bm.faces.new(vv); g._set(vv, fi[k])
g.done(0); S.box(loc(0, .1, MZ - MH - .04), (.9, 1.0, .03), dk, ROT, bevel=0); g = S.geo("coal"); [g.rock(loc(R.uniform(-.27, .27), R.uniform(-.68, -.3), MZ - MH + .03), .06, R.choice([dk, emit("#3f9cff", 3), emit("#58b8ff", 5)]), R) for _ in range(36)]; g.done(0)
g = S.geo("chim"); ru = rust("#4c5c92", amount=.5); g.cyl(loc(0, 0, 1.9), loc(.05, 0, 3.0), .16, ru, seg=16); g.cyl(loc(.05, 0, 2.95), loc(.4, 0, 3.6), .155, ru, seg=16); [g.cyl(loc(.02 + .02 * i, 0, z), loc(.02 + .02 * i, 0, z + .05), .19, st, seg=16) for i, z in enumerate((2.1, 2.62))]; g.done(.004)
S.point(loc(0, -.5, MZ), "#6fc4ff", 30, .12); S.point(loc(-.15, -1.25, MZ + .05), "#58b0ff", 22, .2); fu = S.px(*loc(0, -.7, MZ)); print("fire px", [round(v, 1) for v in fu])
# tools on a rail, a barrel under the counter, blades waiting for repair
S.barrel((-1.52, 1.55, 0), .24, .74, rust("#40508c", amount=.6)); S.box((-1.62, 1.55, .78), (1.1, .5, .05), wood("#4a5a98", plank=.16), 3); S.crate((-2.05, 1.62, 0), .5, 6)
g = S.geo("swords")
for x, a, l in ((-1.78, 8, .95), (-1.58, -4, 1.05), (-1.4, 13, .9)): q = Vector((x, 1.86, .1)); d = Vector((math.sin(rad(a)), .12, math.cos(rad(a)))); g.cyl(q, q + d * l, .024, st, .02, seg=4); g.box(q + d * l, (.17, .04, .035), dk, 0, (0, a)); g.cyl(q + d * l, q + d * (l + .2), .016, dk, seg=6)
g.done(0)
S.bucket((.52, 1.35, 0), .15, .3); S.crate((-.98, -2.5, 0), .5, 14, h=.36); fr2 = fern(10, .8, 7, ld, .28, 1.1); put(fr2, (.98, -2.55, -.05), 10); put(fr2, (-.62, -3.1, -.12), 60, .8)

def anvil():
    lg = bark("#4c5c98", .15, 1.6, deep=.7); iron = steel("#8296c8", .3, .5); g = S.geo("anvil")
    tube([(AX, AY, 0), (AX, AY, .12), (AX, AY, .3), (AX, AY, .5)], [.27, .245, .235, .24], lg, 20, lambda a, u: 1 + .05 * np.sin(a * 5) + .03 * np.sin(a * 11)); S.cyl((AX, AY, .48), (AX, AY, .505), .235, wood("#7488c4", plank=0)); g.box((AX, AY, .5), (.38, .24, .06), iron); g.box((AX, AY, .56), (.22, .15, .11), iron)
    g.box((AX + .02, AY, .67), (.42, .19, .13), iron); g.cyl((AX - .19, AY, .745), (AX - .46, AY, .775), .062, iron, .012, seg=14); g.box((AX + .27, AY, .735), (.12, .17, .065), iron); g.done(.014); return AX, AY, .8
before = [o for o in bpy.data.objects if o.type == "MESH"]; q = anvil(); print("anvil top px", [round(v, 1) for v in S.px(*q)[:2]])
# light: the fire from the right, the moon through the leaves from the left, haze
S.moon((-3.2, 4.2, 7.5), (0, 0, 0), "#cfe0ff", 2.6, 2.); S.area((-3.4, -2.2, 4.2), (-.6, 3.6, 2.4), (1.2, 1.2), "#bcd2ff", 260, 70, gloss=False); S.area((.9, .6, 1.5), (-.4, 4.0, 1.2), (.7, .7), "#6fb8ff", 34, 130, gloss=False); S.area((0, 12, 7), (0, 6, 1), (9, 3), "#5f8cff", 900, gloss=False)
S.area((-.4, -5.2, 3.0), (0, 1, .8), (2, 1.2), "#a9bcff", 60, 120, gloss=False); S.beam((-2.7, 3.2, 6.), (-.9, 1.2, 0), .5, 1.1, "#8fb8ff", .05); S.ambient("#4a62cc", .16); skydome(S, power=.35)
if ONLY:                                                                      # everything but the anvil hides from the camera, the light stays the same
    for o in before: o.visible_camera = False
    S.name = "forge_anvil"
S.finish(expo=1.75, contrast=1.45, haze="#4a6ed8", haze_from=8.5, haze_len=9, haze_k=0 if ONLY else .5, fg=None if ONLY else 4.0, floor_dark=0 if ONLY else .35, glow=.5, edge=.25, crease=.08, vig=0 if ONLY else .22)
if ONLY and "prev" not in sys.argv: os.remove(HERE + "/bg/forge_anvil_em.webp")
