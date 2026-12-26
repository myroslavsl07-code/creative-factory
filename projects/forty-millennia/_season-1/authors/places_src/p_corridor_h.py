"""corridor_h: the corridor in the head of Helian. Same geometry as p_corridor.py (doors, plates, lamps, the end door stand on the same pixels), but white marble and cold clean light.
The plates are EMPTY: the engine writes the word on them (field signs, the seventh one hangs over the end door)
python p_corridor_h.py [prev|full|post]"""
from lib import *
XW, YE, H = 1.25, 5.0, 2.75; DOORS = ((-.42, .92), (1.35, .92), (2.95, .92)); IW, IH, DH = 1.3, 2.28, 2.08      # copied from p_corridor.py
S = Place("corridor_h", horizon=200, floor=322, seed=22); R = S.r
wh = concrete("#dbe6fc", stains=.12, bump=0, cracks=.45, rough=.2); fl = concrete("#c4d2f4", stains=.15, bump=0, cracks=.6, rough=.1); tr = paint("#e6edfd", wear=0, dirt=.1, rough=.3); pn = paint("#b9c7ee", wear=0, dirt=.12, rough=.3); dm = paint("#c9d5f5", wear=0, dirt=.1, rough=.28); sv = steel("#c9d8f6", .2, .05); navy = paint("#141b50", wear=0, dirt=.15, rough=.3); navy2 = paint("#202b6e", wear=0, dirt=.12, rough=.3); ink = paint("#0a0f34", wear=0, dirt=.1, rough=.5)
S.floor(fl, (-XW - .2, XW + .2), (-7, YE + .3)); S.box((0, (YE - 7) / 2, H), (2 * XW + .4, YE + 7.4, .1), paint("#ccd8f6", wear=0, dirt=.06, rough=.7), bevel=0)
S.box((0, (YE - 7) / 2, .001), (1.36, YE + 7, .012), cloth("#121a4c", .1, dirt=.2), bevel=0); [S.box((s * .62, (YE - 7) / 2, .008), (.03, YE + 7, .008), cloth("#8ea2e4", 0, dirt=.1), bevel=0) for s in (-1, 1)]          # dark runner: captions stay readable
def plate(at, w, h, rods=True):
    """empty dark plate in a silver frame, looks at the camera; returns its glass in px"""
    x, y, z = at; g = S.geo("sign"); g.box((x, y + .02, z - h / 2), (w, .024, h), sv); g.box((x, y + .004, z - h / 2 + .012), (w - .024, .012, h - .024), ink)
    if rods: [g.cyl((x + d * w * .38, y + .02, z + h / 2), (x + d * w * .38, y + .02, H), .007, sv, seg=6) for d in (-1, 1)]
    g.done(.003); a, b = S.px(x - w / 2 + .012, y, z + h / 2 - .012), S.px(x + w / 2 - .012, y, z - h / 2 + .012); return [round(v, 1) for v in (a[0], a[1], b[0] - a[0], b[1] - a[1])]
signs = {}
for sx, rot in ((-1, 90), (1, -90)):
    S.wall((sx * (XW + .06), -7), (sx * (XW + .06), YE + .1), H, wh, holes=[(y + 7, 0, w, DH) for y, w in DOORS]); ys = [-7] + [q for y, w in DOORS for q in (y - w / 2 - .09, y + w / 2 + .09)] + [YE]
    for a, b in zip(ys[::2], ys[1::2]):
        S.box((sx * (XW - .02), (a + b) / 2, 0), (.06, b - a, .18), tr, bevel=.01); S.box((sx * (XW - .015), (a + b) / 2, .92), (.05, b - a, .05), tr, bevel=.01); n = max(1, round((b - a) / 1.0)); w = (b - a) / n
        for i in range(n): c = a + w * (i + .5); S.box((sx * (XW - .006), c, .28), (.03, w - .18, .54), pn, bevel=.01); S.box((sx * (XW - .006), c, 1.1), (.03, w - .18, 1.2), pn, bevel=.01)
    S.box((sx * (XW - .05), (YE - 7) / 2, H - .1), (.1, YE + 7, .1), tr, bevel=.02)
    for i, (y, w) in enumerate(DOORS):
        g = S.geo("case")
        for d in (-1, 1): g.box((sx * (XW - .02), y + d * (w / 2 + .046), 0), (.11, .104, DH + .001), tr)
        g.box((sx * (XW - .025), y, DH), (.13, w + .24, .1), tr); g.box((sx * (XW - .035), y, DH + .1), (.17, w + .3, .03), tr); g.done(.008); signs[i, sx] = plate((sx * (XW - .27), y - .02, 2.36), .5, .25)
        S.door((sx * (XW + .03), y, 0), w, DH - .01, rot, mat=dm, frame=tr); S.box((sx * (XW + .1), y, 0), (.04, w + .3, DH + .1), tr, bevel=0); [S.box((sx * (XW + .045), y + d * (w / 2 - .012), 0), (.13, .024, DH), tr, bevel=0) for d in (-1, 1)]
# the end: one dark door between two columns, bigger than the others
S.wall((-XW - .1, YE + .06), (XW + .1, YE + .06), H, wh); g = S.geo("end")
for d in (-1, 1): g.cyl((d * (IW / 2 + .15), YE - .13, .12), (d * (IW / 2 + .15), YE - .13, IH), .085, tr, .07, seg=16); g.box((d * (IW / 2 + .15), YE - .13, 0), (.24, .24, .12), tr); g.box((d * (IW / 2 + .15), YE - .13, IH - .08), (.23, .23, .09), tr)
g.box((0, YE - .12, IH), (IW + .6, .24, .1), tr); g.box((0, YE - .12, IH + .1), (IW + .68, .3, .04), tr)
for d in (-1, 1):
    g.box((d * IW / 4, YE - .03, 0), (IW / 2 - .012, .06, IH), navy)
    for z, h in ((.14, .58), (.86, 1.28)): g.box((d * IW / 4, YE - .07, z), (IW / 2 - .14, .03, h), navy2); g.box((d * IW / 4, YE - .09, z + .07), (IW / 2 - .28, .02, h - .14), navy)
    g.cyl((d * .06, YE - .12, .9), (d * .06, YE - .12, 1.32), .018, sv); [g.cyl((d * .06, YE - .06, z), (d * .06, YE - .12, z), .014, sv) for z in (.93, 1.29)]
g.done(.01); last = plate((0, YE - .3, IH + .29), .92, .28, rods=False)
print("signs:", [signs[k] for k in ((0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1))] + [last]); a, b = S.px(-IW / 2, YE, IH), S.px(IW / 2, YE, 0); print("door:", [round(v, 1) for v in (a[0], a[1], b[0] - a[0], b[1] - a[1])])
# milky panels in the ceiling on the places of the old lamps
for y in (-2.6, 1.05, 2.75, 4.15): S.box((0, y, H - .03), (.86, .62, .03), emit("#d6ecff", 2.4), bevel=0); g = S.geo("rim"); [g.box((x, y, H - .045), (.04, .7, .045), tr) for x in (-.45, .45)]; [g.box((0, y + d, H - .045), (.86, .04, .045), tr) for d in (-.33, .33)]; g.done(.005); S.area((0, y, H - .08), (0, y, 0), (.8, .56), "#cfe4ff", 40 if y > 0 else 6, 150, gloss=False)
S.area((-.4, -5.2, 2.3), (0, 1.5, .9), (1.6, 1), "#a9bcff", 95, 120, gloss=False); S.ambient("#6a80d8", .14)
S.finish(expo=1.5, contrast=1.4, haze="#a9c4ff", haze_from=7, haze_len=5, haze_k=.2, fg=None, floor_dark=.4, glow=.45, em_k=.25, spot=[(135, 392, 800, 112, -.35), (135, 480, 800, 150, -.5)])
