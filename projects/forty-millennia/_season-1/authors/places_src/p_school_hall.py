"""school_hall: the corridor of the school at night. Tall windows on the left, blue lockers on the right, bars of moonlight on the floor
The windows are holes: the engine's sky is seen through them, so a flash drawn on the sky (or on the polygons `windows`) shows by itself.
python p_school_hall.py [prev|full|post]"""
from lib import *
XL, XR, YE, H = -1.42, 1.62, 12.6, 3.05; LF = 1.2                                                   # walls, end wall, ceiling; LF = front of the lockers
WY = [1.05 + 1.72 * i for i in range(7)]; WW, WZ, WH = 1.44, .8, 2.0                              # windows: middles, width, sill, height
S = Place("school_hall", horizon=200, floor=322, seed=4); R = S.r
wl = plaster("#51639f", under="#2a3870", cracks=.12, peel=0, stains=.3, bricks=False); pan = paint("#2c3f86", wear=.1, dirt=.35); mold = paint("#5a70b4", wear=.1); fr = paint("#8ea6dc", wear=.12, dirt=.25); dk = paint("#141c3c"); red = paint("#a02448", wear=.15)
S.floor(tiles("#4a5c98", .56, rough=.1, vary=.3, dirt=.35, gap=.006, grout="#0c1230"), (XL - .3, XR + .3), (-7, YE + .3)); S.box(((XL + XR) / 2, (YE - 7) / 2, H), (XR - XL + .6, YE + 7.4, .12), concrete("#2f3a6c", stains=.3), bevel=0)
# left wall: windows, sill, panel under them
S.wall((XL - .015, -7), (XL - .015, YE + .1), H, wl, t=.03, holes=[(y + 7, WZ, WW, WH) for y in WY])                                                                # thin: we look along the wall, a thick one would hide the sky
for y in WY: S.window((XL - .02, y, WZ), WW, WH, 90, fr, bars=(2, 3), glassy=False, sill=False, depth=.05); S.box((XL + .04, y, WZ - .05), (.12, WW + .1, .05), fr)
S.box((XL + .012, (YE - 7) / 2, 0), (.03, YE + 7, .78), pan, bevel=0); S.box((XL + .02, (YE - 7) / 2, .78), (.05, YE + 7, .035), red); S.box((XL + .02, (YE - 7) / 2, 0), (.05, YE + 7, .1), dk)
# right wall: lockers in three rows with a class door between them
S.wall((XR + .1, -7), (XR + .1, YE + .1), H, wl, t=.2); S.box((XR - .02, (YE - 7) / 2, 2.52), (.06, YE + 7, .06), mold)
lk = paint("#4a7ae0", vary=.25, wear=.2, dirt=.25, rough=.32)
S.lockers((LF + .21, -1.2, 0), 14, .4, 2.0, .42, -90, lk); S.lockers((LF + .21, 6.9, 0), 13, .4, 2.0, .42, -90, lk, open={3: 40})
for y0, y1 in ((-4, 1.6), (4.3, 9.5)): S.box((LF + .21, (y0 + y1) / 2, 2.0), (.44, y1 - y0, .04), mold)
# class door between the rows: sliding, with a milky pane, a plate sticks out over it
y = 5.6; S.door((XR + .02, y, 0), 1.0, 2.1, -90, mat=paint("#4a62ac", wear=.1), frame=mold, kind="flat"); S.box((XR - .03, y, 1.2), (.03, .56, .66), emit("#7fb0f0", .55), bevel=0)
for y in (3.4, 9.2): S.box((XR - .28, y, 2.24), (.5, .035, .2), paint("#dbe8ff", wear=0)); S.box((XR - .28, y, 2.44), (.02, .02, .3), dk)
# end wall: double door with two lit panes, a clock without numbers over it
S.wall((XL - .2, YE + .1), (XR + .2, YE + .1), H, wl, t=.2); cx = (XL + XR) / 2; S.box((cx, YE - .03, 0), (1.7, .1, 2.24), mold)
for d in (-1, 1): S.box((cx + d * .4, YE - .09, .02), (.76, .06, 2.12), pan); S.box((cx + d * .4, YE - .125, 1.15), (.34, .02, .7), emit("#9fd0ff", .55), bevel=0)
# fire extinguisher under the windows: the only red spot
g = S.geo("ext"); x, y = XL + .15, 2.45; rd = emit("#a81c42", .26); g.lathe((x, y, .3), [(.07, 0), (.075, .02), (.075, .38), (.05, .44), (.022, .46)], rd, 16); g.cyl((x - .02, y - .076, .36), (x - .02, y - .076, .64), .012, emit("#ff8aa6", .4), seg=6); g.box((x, y, .75), (.05, .03, .05), steel()); g.box((x, y, .8), (.03, .15, .015), dk); g.tube(smooth([(x, y - .02, .78), (x + .1, y - .05, .72), (x + .1, y - .06, .5), (x + .08, y - .05, .36)]), .011, dk); g.box((XL + .04, y, .42), (.08, .12, .05), dk); g.done(0)
# ceiling lamps: two of three work, the light is weak
for i, y in enumerate((-1.6, 1.5, 4.6, 7.7, 10.8)):
    on = i == 4; S.box((cx, y, H - .07), (.34, 1.25, .07), mold, bevel=.01); S.box((cx, y, H - .085), (.24, 1.15, .02), emit("#b9e2ff", 1.2) if on else paint("#22305e"), bevel=0)
    if on: S.area((cx, y, H - .1), (cx, y, 0), (.24, 1.1), "#a9d0ff", 9, 130, gloss=False)
# the town far outside: dark towers so the windows are not empty
tw = concrete("#1d2a66", stains=.2)
for i in range(26): x = -30 + i * 1.12; hh = R.choice((4.2, 5.4, 7, 8.6, 10.4)) * R.uniform(.85, 1.1); S.box((x, 62 + R.uniform(-4, 4), -30), (R.uniform(.8, 1.3), 2, 30 + hh), tw, bevel=0)
g = S.geo("lit"); [g.box((R.uniform(-29, -4), 57.2, R.uniform(-2, 6)), (.1, .05, .22), emit("#9fdcff", 3)) for _ in range(46)]; g.done(0)
# light: the moon through the windows, a blue sky, a weak light on the heroes' side
S.moon((-3.0, .5, 1.6), (0, 0, 0), "#bcd8ff", 9, .7)
for y in WY[:4]: S.area((XL - .35, y, WZ + WH / 2), (1.2, y - .1, .6), (WW, WH), "#5f8cff", 16, 150, gloss=False); S.shaft((XL - .02, y, WZ + WH / 2), (0, WW / 2, 0), (0, 0, WH / 2), (3.0, -.5, -1.6), 2.7, "#8fbcff", .075, (2, 3), .1)
S.area((-.6, -5.0, 2.2), (.7, 2.5, 1.5), (1.6, 1), "#8fa8ff", 60, 120, gloss=False); S.area((0, -2.2, 1.2), (.1, 2.2, H), (1.6, 1.2), "#6f8cff", 14, 130, gloss=False); S.ambient("#4c62c8", .12)
S.finish(expo=1.75, contrast=1.25, haze="#2a46b4", haze_from=8, haze_len=9, haze_k=.3, floor_dark=.5, em_k=.5)
print("windows, px (left-top, right-top, right-bottom, left-bottom):", [[round(q, 1) for d, z in ((-1, 1), (1, 1), (1, 0), (-1, 0)) for q in S.px(XL, y + d * WW / 2, WZ + WH * z)] for y in WY[:5]])
