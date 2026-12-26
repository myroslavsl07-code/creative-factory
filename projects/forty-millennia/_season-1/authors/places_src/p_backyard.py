"""backyard: the dead end behind the school at night. Brick on three sides, dumpsters at the left, a lamp over the poster ОТБОР at the right, sky over the wall"""
from lib import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob
ART = HERE + "/art/"; os.makedirs(ART, exist_ok=True); FONT = sorted(glob.glob(HERE + "/test/assets/fonts/*.*tf"))[0]; TEXT = "ОТБОР"

def art_poster():
    """a fist breaks out of rays, the word under it; edges torn, old folds"""
    W, H = 660, 900; im = Image.new("RGB", (W, H), (28, 44, 120)); d = ImageDraw.Draw(im); c = (330, 330)
    for i in range(18): a = i / 18 * math.tau; b = a + math.tau / 36; d.polygon([c, (c[0] + math.cos(a) * 900, c[1] + math.sin(a) * 900), (c[0] + math.cos(b) * 900, c[1] + math.sin(b) * 900)], fill=(62, 104, 206))
    d.ellipse((95, 95, 565, 565), fill=(20, 30, 92)); d.ellipse((115, 115, 545, 545), outline=(150, 220, 250), width=12); W1, SHD, INK = (226, 242, 255), (134, 172, 232), (12, 18, 60)
    d.polygon([(262, 420), (408, 420), (430, 600), (240, 600)], fill=INK); d.polygon([(272, 420), (398, 420), (418, 600), (252, 600)], fill=SHD)                                                           # wrist
    d.rounded_rectangle((202, 180, 468, 436), 46, fill=INK); d.rounded_rectangle((214, 192, 456, 424), 38, fill=W1)
    for i in range(4): x = 214 + i * 61; d.rounded_rectangle((x - 2, 166, x + 60, 300), 26, fill=INK); d.rounded_rectangle((x + 6, 176, x + 53, 290), 20, fill=W1 if i < 3 else SHD)
    d.rounded_rectangle((196, 296, 392, 376), 34, fill=INK); d.rounded_rectangle((206, 306, 382, 366), 28, fill=W1); d.rectangle((214, 392, 456, 424), fill=SHD)
    d.rectangle((0, 600, W, 846), fill=(10, 16, 56)); d.rectangle((0, 600, W, 616), fill=(120, 220, 250)); d.rectangle((0, 830, W, 846), fill=(120, 220, 250)); k = 200
    while d.textlength(TEXT, ImageFont.truetype(FONT, k)) > 600: k -= 2
    f = ImageFont.truetype(FONT, k); im2 = Image.new("RGB", (W, 260), (10, 16, 56)); q = ImageDraw.Draw(im2); q.text((W // 2 + 4, 104), TEXT, font=f, fill=(236, 247, 255), anchor="mm"); im2 = im2.crop((0, 104 - k // 2 - 6, W, 104 + k // 2 + 6)).resize((W, 170), 1); im.paste(im2, (0, 638))
    r = random.Random(4); im = im.convert("RGBA"); m = Image.new("L", (W, H), 255); q = ImageDraw.Draw(m)
    q.polygon([(W, 0), (W - 120, 0), (W - 70, 40), (W - 84, 66), (W, 104)], fill=0); q.polygon([(0, H), (0, H - 60), (60, H - 40), (92, H)], fill=0)
    d = ImageDraw.Draw(im); [d.line([(0, y), (W, y + r.randrange(-6, 7))], fill=(16, 24, 74, 255), width=4) for y in (300, 610)]; d.line([(330, 0), (324, H)], fill=(20, 30, 84, 255), width=3)
    bg = Image.new("RGBA", (W, H), (30, 40, 86, 255)); bg.paste(im, (0, 0), m); bg.convert("RGB").save(ART + "backyard_poster.png")
art_poster()

S = Place("backyard", horizon=200, floor=322, seed=8); R = S.r
BR = brick("#4a5a98", w=.26, h=.09, gap=.008, stains=.6); BR2 = brick("#3f5090", w=.26, h=.09, gap=.008, stains=.65); CO = concrete("#5a6a9c", cracks=.5); DK = paint("#1c2850", wear=.4); BIN = paint("#33589e", wear=.75, dirt=.6, rough=.4, metal=.25); BIN2 = paint("#454a96", wear=.7, dirt=.6, rough=.4, metal=.25)
S.floor(wet("#3c4a76", puddles=.52, scale=.62), (-6, 6), (-7, 6))
# the wall at the end with wire on top
S.box((.4, 5.5, 0), (6.4, .3, 3.2), BR2, bevel=.01); S.box((.4, 5.46, 3.2), (6.4, .44, .12), CO, bevel=.02)
g = S.geo("wire"); w0 = steel("#8b9dc8", .35, .5); g.tube([(-1.4 + i * .045, 5.45 + math.cos(i * .62) * .17, 3.54 + math.sin(i * .62) * .17) for i in range(92)], .014, w0, 5); [g.cyl((x, 5.45, 3.3), (x, 5.38, 3.86), .024, DK, seg=6) for x in (-1.0, .3, 1.6)]; g.done(0)
# the school: a high block at the left, windows with bars, one is lit
SX, SY = -2.62, 4.15; S.box((SX, SY + 1.3, 0), (3.1, 2.6, 7.4), BR, bevel=.01); S.box((SX, SY - .03, .0), (3.14, .1, .5), CO, bevel=.01); S.box((SX, SY - .04, 2.62), (3.16, .12, .14), CO, bevel=.01)
def window(x, z, lit=None):
    g = S.geo("win"); w, h = .74, 1.0; g.box((0, 0, 0), (w, .03, h), emit(lit, 1.7) if lit else steel("#1c2852", .15, .5)); f = paint("#2a386c")
    for s in (-1, 1): g.box((s * w / 2, -.04, -.03), (.07, .1, h + .06), f)
    for q in (-.04, h - .03): g.box((0, -.042, q), (w + .06, .1, .07), f)
    g.box((0, -.075, -.1), (w + .22, .2, .07), CO); [g.cyl((-w / 2 + w * i / 5, -.09, 0), (-w / 2 + w * i / 5, -.09, h), .016, DK, seg=6) for i in range(1, 5)]; g.box((0, -.09, h * .5), (w, .03, .035), DK); g.done(.004, (x, SY - .02, z))
window(-1.72, 3.2, "#a9ccff"); window(-1.72, 5.1); window(-2.8, 3.2)
S.pipe([(-1.2, SY - .1, 0), (-1.2, SY - .1, 7)], .05, paint("#3a4c84", wear=.5))
# fire escape hanging over the dumpsters
g = S.geo("escape"); m = paint("#2a3a70", wear=.4); z0 = 2.86
g.box((-2.35, SY - .5, z0), (2.0, .9, .06), m); [g.box((-3.3 + i * .16, SY - .5, z0 + .055), (.03, .9, .02), DK) for i in range(13)]
for y in (SY - .94, ): [g.cyl((x, y, z0), (x, y, z0 + .95), .024, m, seg=6) for x in (-3.3, -2.8, -2.3, -1.85, -1.37)]; [g.cyl((-3.3, y, z0 + q), (-1.37, y, z0 + q), .024, m, seg=6) for q in (.48, .95)]
for x in (-2.02, -1.6): g.cyl((x, SY - .97, 1.5), (x, SY - .97, z0 + .9), .026, m, seg=6)
[g.cyl((-2.02, SY - .97, 1.6 + i * .26), (-1.6, SY - .97, 1.6 + i * .26), .019, m, seg=6) for i in range(7)]; g.done(.003)

# dumpsters, bags
def dumpster(at, rot, m, lid=(-8, -8)):
    g = S.geo("bin"); w, d, h = 1.42, .84, 1.08
    v = [g.bm.verts.new(p) for p in ((-w / 2 + .05, -d / 2 + .13, .14), (w / 2 - .05, -d / 2 + .13, .14), (w / 2 - .05, d / 2 - .04, .14), (-w / 2 + .05, d / 2 - .04, .14), (-w / 2, -d / 2, h - .12), (w / 2, -d / 2, h - .12), (w / 2, d / 2, h), (-w / 2, d / 2, h))]
    for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)): g.bm.faces.new([v[i] for i in q])
    g._set(v, m); [g.box((x, -d / 2 + .055, .2), (.07, .1, h - .38), m, 0, (-9, 0)) for x in (-.62, -.31, 0, .31, .62)]; g.box((0, -d / 2 - .01, h - .17), (w + .06, .07, .08), m)
    for x in (-1, 1): g.cyl((x * (w / 2 + .01), 0, h - .3), (x * (w / 2 + .13), 0, h - .3), .035, DK, seg=10); [g.cyl((x * .52 - .03, y, .08), (x * .52 + .03, y, .08), .08, DK, seg=14) for y in (-.2, .28)]
    g.done(.012, at, rot)
    for i, a in enumerate(lid):
        L = S.geo("lid"); x = (-.355, .355)[i]; L.box((x, -d / 2 - .03, 0), (.69, d + .06, .045), m); [L.box((x + q, -d / 2 - .03, .04), (.06, d, .025), m) for q in (-.2, .2)]; L.box((x, -d - .03, -.02), (.2, .05, .05), DK); L.done(.012, _pl(at, rot, (0, d / 2, h + .02)), rot, tilt=(-a, 0))
def _pl(at, rot, p): c, q = math.cos(rad(rot)), math.sin(rad(rot)); return (at[0] + p[0] * c - p[1] * q, at[1] + p[0] * q + p[1] * c, at[2] + p[2])
dumpster((-1.62, 1.75, 0), 9, BIN, (8, 62)); dumpster((-1.95, 3.25, 0), -4, BIN2, (8, 8))
BG = paint("#1a2146", wear=0, dirt=.25, rough=.28, metal=0)
def bag(at, s):
    g = S.geo("bag"); n = 14; P = [(.01, 0), (.19, .01), (.25, .1), (.24, .2), (.16, .3), (.045, .38), (.05, .41), (.09, .47)]; rg = [[g.bm.verts.new((math.cos(k / n * math.tau) * r * s * (1 + R.uniform(-.13, .13)), math.sin(k / n * math.tau) * r * s * (1 + R.uniform(-.13, .13)), z * s)) for k in range(n)] for r, z in P]
    for A, B in zip(rg, rg[1:]): [g.bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k])) for k in range(n)]
    g._set([v for q in rg for v in q], BG, True); g.done(0, at, R.uniform(0, 360))
for a, s in (((-.72, 1.75, 0), 1.0), ((-.56, 2.25, 0), .85), ((-1.95, 1.7, 1.0), 1.1), ((-1.02, 3.0, 0), 1.05), ((-1.35, 1.62, .95), .8)): bag(a, s)

# the annex with the poster and the lamp
AX, AY = 2.36, 3.05; S.box((AX, AY + 1.6, 0), (2.76, 3.2, 2.86), BR, bevel=.01); S.box((AX, AY + 1.55, 2.86), (2.96, 3.5, .12), CO, bevel=.02); S.box((AX, AY - .02, 0), (2.8, .08, .34), CO, bevel=.01)
PX, PZ, PW, PH = 1.56, 1.0, 1.06, 1.45; S.box((PX, AY - .03, PZ - .04), (PW + .1, .05, PH + .08), wood("#2c3868", plank=.18, vary=.3), bevel=.004); S.picture((PX, AY - .066, PZ), PW, PH, ART + "backyard_poster.png", power=.32, rough=.6, tilt=(0, 1.6))
[S.box((PX + a * (PW / 2 - .02), AY - .075, PZ + b), (.12, .008, .06), paint("#a9bde4", wear=0), 0, (0, 40 * a), bevel=0) for a, b in ((-1, PH - .05), (1, .02))]
LP = (1.56, AY - .62, 2.78); g = S.geo("arm"); g.tube(smooth([(PX, AY, 2.62), (PX, AY - .22, 2.98), (PX, AY - .5, 3.05), LP], 6), .024, DK, 8); g.lathe(LP, [(.26, -.11), (.25, -.08), (.13, .03), (.05, .07), (.03, .1)], DK, 20); g.ball((LP[0], LP[1], LP[2] - .06), .066, emit("#e2f4ff", 20), 12); g.done(0)
S.spot((LP[0], LP[1], LP[2] - .12), (1.45, 2.1, 0), "#cfe8ff", 820, 128, .5, .06); S.spot((1.35, .9, 3.0), (PX, AY, 1.7), "#cfe6ff", 80, 34, .7, .1); S.beam((LP[0], LP[1], LP[2] - .08), (1.5, 2.2, 0), .22, 1.3, "#a9d4ff", .3)
S.pipe([(2.42, AY - .08, 0), (2.42, AY - .08, 1.5), (2.42, AY - .3, 1.62)], .06, rust()); S.box((2.3, 2.6, 0), (.5, .4, .5), wood("#465488", plank=.12), 14); S.crate((1.0, 2.75, 0), .4, -12, h=.34)
# litter, near things
S.cans((.15, 1.3, 0), 6, .35); S.bottle((.62, 2.5, 0), .26); S.grass((-.6, .9), (5.0, 5.3), 240, .4, bunch=12); S.rubble((.35, 4.6, 0), .55, 26, .09, concrete("#48588c", vary=.4)); g = S.geo("paper"); [g.box((x, y, .004), (.2, .28, .004), paint("#9fb4e0", wear=0), a, (R.uniform(-4, 4), R.uniform(-4, 4))) for x, y, a in ((-.2, 2.1, 20), (.7, .9, -34), (-.55, .55, 70))]; g.done(0)
bag((-.56, -2.45, 0), .78); bag((-.78, -2.2, 0), .7); S.cans((.5, -2.35, 0), 4, .16); S.barrel((1.02, -2.75, -.55), .3, .86)
# light: lamp is the main one; moon from behind, weak fill
S.moon((2.6, 9, 7), (0, 0, 0), "#bcd2ff", 2.6, 1.); S.area((-1.5, -4.2, 3.8), (-.9, 2.8, 1.3), (2, 1.4), "#9db2ff", 190, 120, gloss=False); S.area((-.2, 2.6, 5.4), (-.4, 5.3, 1.6), (2, .8), "#7f98ff", 95, 120, gloss=False); S.area((-1.72, 3.75, 3.9), (-1.5, 1.6, .9), (.7, .9), "#b9d8ff", 60, 120, gloss=False); S.area((.6, -.4, 3.4), (-1.6, 1.7, .9), (.6, .6), "#cfe2ff", 46, 70, gloss=False); S.ambient("#3a55c0", .3)
print("poster px", [round(v, 1) for v in (*S.px(PX - PW / 2, AY - .066, PZ + PH), *S.px(PX + PW / 2, AY - .066, PZ))], "lamp px", S.px(*LP))
S.finish(expo=1.7, contrast=1.4, haze="#3a5cc8", haze_from=8, haze_len=8, haze_k=.24, fg=4.0, floor_dark=.55, glow=.5, em_k=.6)
