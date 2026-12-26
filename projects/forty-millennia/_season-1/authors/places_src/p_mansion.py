"""mansion: dining hall of a rich cold house at night. White walls, a table without end, tall windows with the moon on the left, a big white wall for the shadow of the father
order for the engine: mansion -> the shadow (field wall) -> mansion_mid (everything before the wall) -> mansion_dish (all plates and glasses: shift it up by 2-4 px and they jump) -> heroes -> mansion_fg
python p_mansion.py [prev|full|post] [dish]"""
from lib import *
DISH = "dish" in sys.argv; sys.argv = [q for q in sys.argv if q != "dish"]
S = Place("mansion", horizon=200, floor=322, seed=22); R = S.r
XL, XR, YB, H = -2.6, 5.4, 12., 7.3; TL, TR, TH = .62, 2.06, .76; Y0, Y1 = -4.6, 10.9; YW = [2.4, 6.0, 9.6]; WW, WH, WZ = 2.1, 5.3, .4
white = paint("#c8d6f8", wear=0, dirt=.06, rough=.7); trim = paint("#d3def8", wear=0, dirt=.12, rough=.42); navy = wood("#2c3470", plank=0, vary=.1, rough=.32); silver = steel("#c9d8f6", .2, .05); velvet = cloth("#3a3f9c", .35, dirt=.1)
S.shell((XL, XR), YB, H, wall=white, floor=paint("#141b48", wear=0, dirt=.3, rough=.13), ceil=plaster("#3a4684", cracks=0, peel=0, stains=.1, bump=.05), holes={"left": [(y, WZ, WW, WH) for y in YW]})
g = S.geo("checks"); lt = paint("#8292d6", wear=0, dirt=.3, rough=.13)
for i in range(-3, 6):
    for j in range(-7, 14):
        if (i + j) % 2 == 0: x, y = i * .9, j * .9; g.quad([(x + .004, y + .004, .002), (x + .896, y + .004, .002), (x + .896, y + .896, .002), (x + .004, y + .896, .002)], lt)
g.done(0)
# mouldings of the far wall: skirting, one giant frame, cornice
def strip(y, x0, x1, z, d, h, m=trim): S.box(((x0 + x1) / 2, y - d / 2, z), (x1 - x0, d, h), m, bevel=min(d, h) * .3)
strip(YB, XL, XR, 0, .07, .34); strip(YB, XL, XR, .34, .04, .05); strip(YB, XL, XR, 1.02, .06, .07); strip(YB, XL, XR, H - .3, .3, .3); strip(YB, XL, XR, H - .46, .16, .14); strip(YB, XL, XR, H - .62, .05, .05)
g = S.geo("panel"); a, b, c, e = XL + .35, XR - .35, 1.3, H - .95
for z in (c, e): g.box(((a + b) / 2, YB - .02, z), (b - a, .045, .07), trim)
for x in (a, b): g.box((x, YB - .0205, c), (.07, .044, e - c + .07), trim)
g.done(.012)
# left wall: the same lines between the windows, columns, tall windows with drapes
def side(y0, y1, z, d, h): S.box((XL + d / 2, (y0 + y1) / 2, z), (d, y1 - y0, h), trim, bevel=min(d, h) * .3)
side(1, YB, H - .3, .3, .3); side(1, YB, H - .46, .16, .14); ed = [1.] + [v for y in YW for v in (y - WW / 2 - .1, y + WW / 2 + .1)] + [YB]
for y0, y1 in zip(ed[::2], ed[1::2]): side(y0, y1, 0, .07, .34); side(y0, y1, 1.02, .06, .07)
fr = paint("#dbe6ff", wear=0, dirt=.1, rough=.4); panes = []
for y in YW:
    S.window((XL - .04, y, WZ), WW, WH, 90, fr, bars=(2, 4), glassy=False, sill=True, depth=.16)
    q = S.geo("night"); q.quad([(XL - .16, y - WW * .7, WZ - .2), (XL - .16, y + WW * .7, WZ - .2), (XL - .16, y + WW * .7, WZ + WH + .2), (XL - .16, y - WW * .7, WZ + WH + .2)], paint("#dbe6ff", wear=0, dirt=0, rough=.9)); q = q.done(0); q.visible_shadow = False; panes.append(q)
    for s in (-1, 1): S.curtain((XL + .1, y + s * (WW / 2 + .34), WZ + WH + .3), (XL + .1, y + s * (WW / 2 + .02), WZ + WH + .3), WZ + WH + .22, velvet, folds=3, amp=.04)
    S.cyl((XL + .12, y - WW / 2 - .45, WZ + WH + .34), (XL + .12, y + WW / 2 + .45, WZ + WH + .34), .03, silver)
# table: white cloth to the knees, dark runner, blue flames in candle stands
cl = cloth("#d9e4ff", .12, dirt=.05); S.box(((TL + TR) / 2, (Y0 + Y1) / 2, TH - .05), (TR - TL, Y1 - Y0, .05), cl, bevel=.02); S.curtain((TL - .004, Y0, TH - .01), (TL - .004, Y1, TH - .01), .44, cl, folds=52, amp=.007); S.curtain((TL, Y1 + .004, TH - .01), (TR, Y1 + .004, TH - .01), .44, cl, folds=6, amp=.01)
xm = (TL + TR) / 2; S.box((xm, (Y0 + Y1) / 2, TH + .001), (.38, Y1 - Y0, .006), velvet, bevel=0)
for y in range(-4, 11, 2): [S.box((x, y + .4, 0), (.09, .09, TH - .06), navy, bevel=.01) for x in (TL + .16, TR - .16)]
def stand(y, k=1.):
    g = S.geo("stand"); p = Vector((xm, y, TH + .006)); g.lathe(p, [(0, 0), (.1 * k, 0), (.09 * k, .02), (.03 * k, .035), (.018 * k, .08), (.03 * k, .12), (.015 * k, .16), (.015 * k, .3), (.03 * k, .31)], silver, 14)
    for a, zz in ((0, .4), (-1, .33), (1, .33)):
        q = p + Vector((a * .17 * k, 0, zz)); 
        if a: g.tube([p + Vector((0, 0, .22)), p + Vector((a * .09 * k, 0, .19)), p + Vector((a * .17 * k, 0, .24)), q], .009 * k, silver, 6)
        g.cyl(q, q + Vector((0, 0, .02)), .035 * k, silver, seg=10); g.cyl(q + Vector((0, 0, .02)), q + Vector((0, 0, .17)), .014, paint("#eef4ff", wear=0, dirt=0), seg=8); g.lathe(q + Vector((0, 0, .175)), [(.002, 0), (.013, .02), (.011, .04), (.001, .085)], emit("#5fb8ff", 11), 8)
    g.done(.002); S.point(p + Vector((0, -.02, .72)), "#8fc8ff", 9, .06)
for y in (-.2, 2.3, 4.8, 7.3, 9.8): stand(y)
# chairs with tall backs, the chair of the father at the far end
def chair(x, y, rot, k=1., m=velvet, w=.48, navy=navy):
    g = S.geo("chair"); hh = 1.5 * k
    for u in (-1, 1): g.cyl((u * w * .44, -.2, 0), (u * w * .44, -.2, .44), .022, navy, .03); g.box((u * w * .46, .23, 0), (.05, .055, hh), navy, 0, (-4, 0)); g.ball((u * w * .46, .23 + hh * .07 + .01, hh + .03), .04, navy, 10)
    g.box((0, 0, .4), (w, .48, .05), navy); g.box((0, -.01, .45), (w - .05, .44, .07), m); g.box((0, .235, .62), (w * .84, .05, hh - .7), m, 0, (-4, 0)); g.box((0, .24, .56), (w * .9, .03, hh - .52), navy, 0, (-4, 0)); 
    if k > 1:                                                                 # the chair of the father: tall posts, a pointed crown between them, thick arms
        for u in (-1, 1): g.cyl((u * w * .54, .24, 0), (u * w * .54, .24, hh + .3), .05, navy, .035, seg=10); g.ball((u * w * .54, .24, hh + .36), .075, navy, 12); g.box((u * w * .5, -.02, .72), (.12, .5, .1), navy); g.box((u * w * .5, -.22, .4), (.07, .07, .34), navy)
        q = [(u * w * .5, .215, hh - .06 + z) for u, z in ((-1, .16), (-.7, .1), (-.4, .2), (-.16, .38), (0, .62), (.16, .38), (.4, .2), (.7, .1), (1, .16))]
        for a, b in zip(q, q[1:]): g.quad([(a[0], a[1], hh - .2), (b[0], b[1], hh - .2), b, a], navy)
        g.ball((0, .23, hh + .62), .07, navy, 12); g.ball((0, .19, hh + .12), .1, silver, 12)
    return g.done(.012, (x, y, 0), rot)
YC = [3.05 + 1.25 * i for i in range(7)]
for y in YC: chair(TL - .18, y + R.uniform(-.02, .02), 90 + R.uniform(-3, 3))
for y in YC: chair(TR + .18, y, -90)
f = chair(xm, 11.42, 0, 1.75, cloth("#12174a", .3), .86, paint("#0c1136", wear=0, rough=.3)); f.visible_shadow = False
# plates, glasses, silver covers: a layer of their own
before = [o for o in bpy.data.objects if o.type == "MESH"]
china = paint("#f4f8ff", wear=0, dirt=0, rough=.2); gl = paint("#dcebff", wear=0, dirt=0, rough=.12); lid = paint("#b9ccf4", wear=0, dirt=0, rough=.1)
def dishes():
    g = S.geo("dishes"); z = TH + .004
    def plate(x, y, r=.17): g.lathe((x, y, z), [(0, 0), (r * .55, 0), (r * .62, .006), (r, .024), (r, .029), (r * .6, .012), (0, .01)], china, 20)
    def cup(x, y, k=1.): g.lathe((x, y, z), [(0, 0), (.036 * k, 0), (.034 * k, .006), (.006, .014), (.006, .09 * k), (.026 * k, .11 * k), (.038 * k, .15 * k), (.034 * k, .21 * k), (.03 * k, .21 * k), (.03 * k, .15 * k), (0, .11 * k)], gl, 12)
    def cover(x, y, r=.2): g.lathe((x, y, z), [(r * 1.18, 0), (r * 1.18, .012), (r, .016), (r * .97, .06), (r * .8, .115), (r * .45, .15), (.012, .16), (.014, .18), (.026, .195), (.014, .215), (0, .216)], lid, 20)
    for i, y in enumerate([-.95, .35, 1.65] + YC):
        for s, x in ((1, TL + .21), (-1, TR - .21)):
            plate(x, y); cup(x + s * .2, y + .22, 1.3); cup(x + s * .1, y + .34, 1.0); [g.box((x + s * .0, y + d, z), (.2, .016, .006), silver) for d in (-.185, .18)]
    for y in (1.05, 3.55, 6.05, 8.55): cover(xm - .02, y, .21)
    g.done(0)
dishes(); new = [o for o in bpy.data.objects if o.type == "MESH" and o not in before]
for p in ((TL, -1.46), (TL, 0), (TL, Y1), (XL, YB), (xm, 11.5)): print(p, [round(q, 1) for q in S.px(p[0], p[1], TH)[:2]], [round(q, 1) for q in S.px(p[0], p[1], 0)[:2]])
a = S.px(XL, YB - .3, H - .46); b = S.px(XR, YB - .1, 1.1); print("wall px", [round(q, 1) for q in (a[0], a[1], 270 - a[0], b[1] - a[1])])
# the glass of the windows is lit by its own lamp and does not glow by itself, so the flicker of the candles does not touch it
only = bpy.data.collections.new("panes"); [only.objects.link(q) for q in panes]; w = S.area((XL + 5, 7, 3.2), (XL, 7, 3.2), (9, 6), "#9dbcff", 1150, gloss=False); w.light_linking.receiver_collection = only; w.light_linking.blocker_collection = only
# light: the moon through the windows, flames on the table, a soft glow from the far end of the table up the white wall
S.moon((-3.3, -.7, 3.3), (0, 0, 0), "#cfe0ff", 3.6, .6)
S.area((xm, 10.95, .5), (xm, YB, 3.4), (2.2, .3), "#a9d0ff", 62, 160, gloss=False); S.area((-.6, 8.4, 3.0), (1.0, YB, 3.0), (2.4, 1.2), "#a9b8ff", 40, 150, gloss=False)
S.area((-2.2, -2.6, 4.4), (.8, 2.4, .6), (1.6, 1.6), "#aebfff", 70, 110, gloss=False); S.area((1.2, 3.5, 6.6), (1.2, 4.5, 0), (3, 6), "#8f9cf0", 45, gloss=False); S.ambient("#3a4cb4", .1)
if DISH:
    for o in before: o.is_holdout = True
    S.name = "mansion_dish"; S.finish(expo=1.9, contrast=1.35, haze_k=0, fg=None, vig=0, glow=.3, edge=.3)
    if "prev" not in sys.argv: [os.remove(HERE + f"/bg/mansion_dish{t}.webp") for t in ("_em",) if os.path.exists(HERE + f"/bg/mansion_dish{t}.webp")]
else:
    for o in new: o.hide_render = True
    S.finish(expo=1.6, contrast=1.4, haze="#7f9cf0", haze_from=9, haze_len=12, haze_k=.2, fg=4.0, layers={"_mid": YB + 5.46 - .42}, floor_dark=.5, glow=.5)
