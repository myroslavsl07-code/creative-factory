"""office: study of the headmaster. Dark wood, big armchair behind the desk, empty frame over it, open window to the yard on the left, door on the right
order for the engine: office -> the one who sits in the armchair -> office_mid (desk, floor before it) -> heroes -> office_fg"""
from lib import *
from PIL import Image, ImageDraw, ImageFilter
ART = HERE + "/art/"

def art_yard():
    """the school yard by day, seen from the first floor"""
    W, H = 420, 540; r = random.Random(4); im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line([(0, y), (W, y)], fill=(int(126 + 96 * k), int(172 + 60 * k), int(246 + 6 * k)))
    c = Image.new("L", (W, H)); q = ImageDraw.Draw(c); [q.ellipse((x - s * 1.7, y - s * .6, x + s * 1.7, y + s * .6), fill=230) for x, y, s in ((90, 120, 40), (140, 104, 34), (60, 134, 30), (330, 70, 36), (372, 84, 30))]; im.paste((232, 242, 255), (0, 0), c.filter(ImageFilter.GaussianBlur(9)))
    d.rectangle((0, 236, 250, 452), fill=(128, 154, 212)); d.rectangle((0, 226, 258, 242), fill=(92, 118, 184)); d.rectangle((250, 290, W, 452), fill=(150, 176, 226)); d.rectangle((250, 282, W, 292), fill=(108, 134, 198))
    for j in range(3): [d.rectangle((16 + i * 40, 258 + j * 62, 16 + i * 40 + 22, 258 + j * 62 + 38), fill=(70, 96, 166)) for i in range(6)]
    for j in range(2): [d.rectangle((268 + i * 40, 308 + j * 66, 268 + i * 40 + 22, 308 + j * 66 + 38), fill=(88, 114, 182)) for i in range(4)]
    d.rectangle((0, 452, W, H), fill=(166, 186, 228)); d.polygon([(0, 500), (W, 474), (W, 486), (0, 516)], fill=(202, 218, 246)); d.rectangle((318, 150, 323, 452), fill=(70, 88, 146)); d.polygon([(323, 156), (376, 164), (368, 186), (323, 188)], fill=(196, 44, 84))
    for x, s in ((404, 44),): d.rectangle((x - 5, 420 - s, x + 5, 456), fill=(48, 62, 118)); [d.ellipse((x + r.uniform(-s, s) * .7 - s * .5, 398 - s + r.uniform(-s, s) * .6 - s * .45, x + r.uniform(-s, s) * .3 + s * .5, 398 - s + r.uniform(-s, s) * .3 + s * .5), fill=(62 + k * 6, 96 + k * 9, 160 + k * 8)) for k in range(6)]
    im.filter(ImageFilter.GaussianBlur(1.2)).save(ART + "office_yard.png"); return ART + "office_yard.png"

S = Place("office", horizon=200, floor=322, seed=8)
XL, XR, YB, H = -2.3, 2.35, 3.1, 3.0; WX, WZ, WW, WH = -1.02, .84, 1.22, 1.62; PX, PZ, PW, PH = .66, 1.62, .86, 1.08
wd = wood("#474a86", plank=0, vary=.1, rough=.38); wd2 = wood("#5c62a4", plank=0, vary=.1, rough=.32); pan = wood("#3a3e76", plank=.32, along="v", vary=.18, rough=.42); wl = plaster("#55629c", cracks=0, peel=0, stains=.3, bump=.12); st = steel("#b9cbee", .25, .2)
S.shell((XL, XR), YB, H, wall=wl, floor=wood("#4a5284", plank=.12, along="v", vary=.35, rough=.55), ceil=wood("#2c3264", plank=.5, vary=.2, rough=.8), holes={"back": [(WX, WZ, WW, WH)]})
# panels to the height of the window sill, columns, beams
def panels(x0, x1, z1, n):
    g = S.geo("pan"); g.box(((x0 + x1) / 2, YB - .015, 0), (x1 - x0, .03, z1), pan)
    for i in range(n): w = (x1 - x0) / n; g.box((x0 + w * (i + .5), YB - .035, .2), (w - .12, .03, z1 - .36), wd); g.box((x0 + w * (i + .5), YB - .05, .27), (w - .26, .03, z1 - .5), pan)
    g.box(((x0 + x1) / 2, YB - .045, z1 - .03), (x1 - x0, .09, .05), wd2); g.box(((x0 + x1) / 2, YB - .04, 0), (x1 - x0, .08, .13), wd2); g.done(.008)
panels(XL, WX - WW / 2 - .1, 2.72, 1); panels(WX - WW / 2 - .1, WX + WW / 2 + .1, .8, 2); panels(WX + WW / 2 + .1, 1.28, 2.72, 3)
S.box((0, YB - .07, 2.72), (4.8, .14, .1), wd2, bevel=.02); S.box((0, YB - .05, 2.84), (4.8, .1, .16), wd, bevel=.02)
bm = wood("#343a70", plank=0, vary=.1, rough=.85)
for y in (1.9, .3, -1.2): S.box((0, y, H - .18), (4.8, .24, .18), bm, bevel=.004)
# window: left sash shut, right one open into the room
fr = paint("#8ea2d8", wear=.1, rough=.35); S.picture((WX, YB + 1.1, WZ - .55), 2.3, 2.95, art_yard(), power=1.9).visible_shadow = False
g = S.geo("frame"); f = .06
for x in (-WW / 2 + f / 2, WW / 2 - f / 2): g.box((WX + x, YB + .02, WZ), (f, .16, WH), fr)
for z in (WZ, WZ + WH - f): g.box((WX, YB + .021, z), (WW - f, .158, f), fr)
def sash(cx, y, rot, w=WW / 2 - .05):
    q = S.geo("sash"); h = WH - .12; [q.box((x, 0, 0), (.045, .04, h), fr) for x in (.022, w - .022)]; [q.box((w / 2, 0, z), (w - .08, .038, .045), fr) for z in (0, h * .62, h - .045)]; q.quad([(.04, .005, .04), (w - .04, .005, .04), (w - .04, .005, h - .04), (.04, .005, h - .04)], glass("#a9ccff", .9, .15)); q.done(.004, (cx, y, WZ + .06), rot)
sash(WX - WW / 2 + .05, YB + .02, 0); sash(WX + WW / 2 - .05, YB - .06, -98)
g.box((WX, YB - .1, WZ - .05), (WW + .24, .26, .05), wd2); g.done(.008)
cu = cloth("#6a78e0", .5); [S.curtain((a, YB - .17, 2.66), (b, YB - .17, 2.66), 2.5, cu, folds=4, amp=.045) for a, b in ((WX - WW / 2 - .3, WX - WW / 2 + .06), (WX + WW / 2 - .02, WX + WW / 2 + .34))]; S.cyl((WX - 1.0, YB - .16, 2.67), (WX + .95, YB - .16, 2.67), .018, st)
# empty frame with its own little lamp
g = S.geo("portrait"); fw = steel("#c2d2f2", .3, .3)
for x in (-1, 1): g.box((PX + x * (PW / 2 + .045), YB - .1, PZ - .09), (.09, .07, PH + .18), fw)
for z in (PZ - .09, PZ + PH): g.box((PX, YB - .1, z), (PW - .002, .068, .09), fw)
for x in (-1, 1): [g.ball((PX + x * (PW / 2 + .045), YB - .13, z), .058, fw, 10) for z in (PZ - .045, PZ + PH + .045)]
g.done(.02, seg=2); S.box((PX, YB - .07, PZ), (PW, .02, PH), cloth("#2a3670", .15, dirt=.5), bevel=0); S.cyl((PX, YB - .1, PZ + PH + .1), (PX, YB - .3, PZ + PH + .2), .012, st); S.neon((PX - .24, YB - .3, PZ + PH + .2), (PX + .24, YB - .3, PZ + PH + .2), "#d2ecff", 7, .02); S.spot((PX, YB - .34, PZ + PH + .2), (PX, YB - .05, PZ + .4), "#cfe6ff", 34, 110, .8)
a, b = S.px(PX - PW / 2, YB - .08, PZ + PH), S.px(PX + PW / 2, YB - .08, PZ); print("portrait px", [round(q, 1) for q in (a[0], a[1], b[0] - a[0], b[1] - a[1])])
a, b = S.px(WX - WW / 2 + .06, YB + .02, WZ + WH - .06), S.px(WX + WW / 2 - .06, YB + .02, WZ + .06); print("window px", [round(q, 1) for q in (a[0], a[1], b[0] - a[0], b[1] - a[1])])
# door on the right
S.door((1.82, YB - .07, 0), .86, 2.12, mat=wd2, frame=wood("#6a72b8", plank=0, vary=.1)); S.box((1.82, YB - .15, 1.12), (.56, .02, .8), emit("#7fa6e6", .55), bevel=0); S.box((1.82, YB - .165, 1.12), (.03, .02, .8), wd2); S.box((1.82, YB - .1, 2.24), (1.1, .16, .1), wd2, bevel=.02)
# armchair
def armchair(at, rot=0, m=None):
    m = m or paint("#4257b8", wear=0, dirt=.25, rough=.3); w2 = wd2; g = S.geo("armchair"); g.box((0, 0, .1), (.78, .7, .2), m); g.box((0, -.06, .3), (.58, .62, .17), m)
    for x in (-1, 1): g.box((x * .37, -.02, .28), (.14, .68, .34), m); g.cyl((x * .37, -.37, .63), (x * .37, .3, .63), .088, m, seg=16); g.box((x * .4, .26, .62), (.1, .2, .72), m); g.cyl((x * .32, -.28, 0), (x * .32, -.28, .1), .03, w2, .04); g.cyl((x * .32, .28, 0), (x * .32, .28, .1), .03, w2, .04)
    g.box((0, .3, .42), (.74, .15, 1.0), m, 0, (-6, 0)); g.done(.045, at, rot, 3); q = S.geo("trim"); q.box((0, .4, 1.4), (.72, .1, .07), w2, 0, (-6, 0)); [q.ball((x * .37, .4, 1.45), .06, w2, 12) for x in (-1, 1)]; q.ball((0, .4, 1.5), .075, w2, 14)
    for j in range(4): [q.ball(((i - (1.5 if j % 2 else 1)) * .19, .215 - j * .0195 * -1, .66 + j * .19), .019, paint("#22307a", wear=0), 8) for i in range(4 if j % 2 else 3)]
    q.done(.012, at, rot)
armchair((.62, 1.92, 0), -3)
# desk: goes to office_mid
DX, DY = .72, .98; g = S.geo("desk"); w, dp, h = 1.62, .78, .77
g.box((0, 0, h - .06), (w, dp, .06), wd2); g.box((0, 0, h - .1), (w - .08, dp - .08, .04), wd)
for x in (-1, 1):
    g.box((x * (w / 2 - .25), 0, .06), (.42, dp - .12, h - .16), wd); g.box((x * (w / 2 - .25), 0, 0), (.45, dp - .08, .07), wd2)
    for z in (.13, .4): g.box((x * (w / 2 - .25), -dp / 2 + .055, z), (.33, .02, .22), wd2); g.box((x * (w / 2 - .25), -dp / 2 + .043, z + .035), (.25, .02, .15), wd)
g.box((0, -dp / 2 + .16, .16), (w - .9, .03, h - .27), pan); g.done(.012, (DX, DY, 0), 0)
S.box((DX - .1, DY - .03, h), (.72, .46, .006), cloth("#26347a", .1), bevel=0); pp = paint("#dbe6fb", wear=0, dirt=.05)
g = S.geo("paper"); [g.box((DX - .62 + S.r.uniform(-.01, .01), DY - .02, h + i * .012), (.22, .3, .011), pp, S.r.uniform(-7, 7)) for i in range(9)]; g.box((DX - .12, DY - .12, h + .007), (.22, .3, .003), pp, 12); g.done(0)
S.cyl((DX + .56, DY + .02, h), (DX + .56, DY + .02, h + .03), .09, st); S.cyl((DX + .56, DY + .02, h), (DX + .56, DY + .02, h + .34), .014, st); g = S.geo("shade"); g.cyl((DX + .38, DY - .02, h + .34), (DX + .74, DY - .02, h + .34), .065, emit("#8fd0ff", 1.5), seg=14); g.done(0); S.point((DX + .56, DY - .08, h + .24), "#bfe6ff", 7, .06)
g = S.geo("ink"); g.box((DX + .16, DY + .16, h), (.26, .12, .035), wd2); g.cyl((DX + .1, DY + .16, h + .03), (DX + .1, DY + .16, h + .1), .032, st); g.cyl((DX + .21, DY + .16, h + .03), (DX + .29, DY + .19, h + .27), .008, pp); g.done(.004)
# flag of the school in the corner, cups on the shelf over the panel, carpet
S.cyl((-1.97, 2.56, 0), (-1.9, 2.56, 2.5), .018, st); S.curtain((-2.08, 2.52, 2.36), (-1.78, 2.52, 2.36), 1.25, cloth("#c0284f", .5, stripe="#d3dcf4", stripe_w=.12), folds=2, amp=.05); S.cyl((-1.97, 2.56, 0), (-1.97, 2.56, .06), .16, st)
S.box((.35, .55, .001), (2.9, 2.3, .012), cloth("#a02348", .1, dirt=.45), bevel=0); S.box((.35, .55, .0135), (2.66, 2.06, .004), cloth("#2c3a80", .1, dirt=.4), bevel=0); S.box((.35, .55, .018), (2.5, 1.9, .003), cloth("#3c4c9c", .1, dirt=.4), bevel=0)
# near the camera: back of the visitor's chair
S.chair((-.92, -2.3, 0), 196, wd, .46, .46, .5)
# light: day from the window, lamp of the desk, weak fill
S.moon((WX - .9, YB + 2.6, 3.6), (WX + .35, 1.1, 0), "#e6f1ff", 13, 1.)
S.area((WX, YB - .1, WZ + WH / 2), (.5, .2, .5), (WW, WH * .9), "#c4dcff", 105, 150, gloss=False); S.shaft((WX, YB, WZ + WH / 2), (WW / 2, 0, 0), (0, 0, WH / 2), (.62, -.98, -.95), 3.4, "#b8d4ff", .22, (2, 1))
S.area((-1.5, -4.6, 2.5), (.5, 1.6, .9), (1.6, 1.1), "#b4c4ff", 105, 110, gloss=False); S.area((1.5, .2, 2.5), (1.1, 2.8, .9), (.7, .7), "#a9a4ff", 34, 130, gloss=False); S.ambient("#6a80d0", .22)
S.finish(expo=1.45, contrast=1.5, em_k=.4, haze_k=.1, fg=4.0, layers={"_mid": 6.86}, floor_dark=.4, glow=.42)
