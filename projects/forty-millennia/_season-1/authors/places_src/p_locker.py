"""locker: empty changing room in the evening. Rows of lockers, a bench under the only lamp, wet tiles, a strip of evening sky over the lockers"""
from lib import *
S = Place("locker", horizon=200, floor=322, seed=21)
XL, XR, YB, H = -1.85, 1.85, 2.95, 2.85
wl = plaster("#5b6ca4", cracks=.35, peel=.15, stains=.45, bricks=False, under="#44548c"); tl = tiles("#8fa4d6", .15, dirt=.5, vary=.25, rough=.2, grout="#1c2750"); m = paint("#4163b4", vary=.3, wear=.3, dirt=.45); m2 = paint("#3a58a4", vary=.3, wear=.3, dirt=.5); st = steel("#b2c5ea", .25, .3); dk = paint("#141c3c")
S.shell((XL, XR), YB, H, wall=wl, back=wl, floor=tiles("#5a6ba4", .3, rough=.14, vary=.3, dirt=.55, gap=.006, grout="#131b3c"), ceil=concrete("#2b3560", cracks=.4), holes={"back": [(0, 2.24, 2.7, .4)]})
# strip of windows over the lockers
S.window((0, YB + .05, 2.24), 2.7, .4, bars=(5, 1), mat=paint("#2a3868"), glow="#6d78f0", power=.85, sill=False)
# lockers: back wall with one open, both side walls
S.lockers((0, YB - .24, .0), 8, .43, 1.98, .44, 0, m, open={5: 68}); S.lockers((XL + .24, .8, 0), 9, .43, 1.98, .44, 90, m2, open={2: 24}); S.lockers((XR - .24, .8, 0), 9, .43, 1.98, .44, -90, m2)
x5 = -1.72 + 5 * .43 + .215; S.box((x5, YB - .1, .5), (.34, .02, 1.3), dk); S.curtain((x5 - .11, YB - .3, 1.72), (x5 + .13, YB - .3, 1.72), .95, cloth("#b8264e", .5), folds=2, amp=.03); S.cyl((x5 - .18, YB - .3, 1.75), (x5 + .18, YB - .3, 1.75), .01, st)
g = S.geo("top"); R = S.r                                                       # things on the lockers
for x, w, h, c in ((-1.25, .42, .2, "#3a4a86"), (-.72, .3, .16, "#5a6cb0"), (1.3, .46, .22, "#33447e")): g.box((x, YB - .26, 1.99), (w, .3, h), paint(c), R.uniform(-9, 9))
g.done(.01); g = S.geo("ball"); g.ball((.95, YB - .28, 2.13), .13, cloth("#6f8ae0", .2), 20); g.done(0)
# the bench, one lamp over it
bw = wood("#7484c0", plank=.1, vary=.25, rough=.4); S.bench((.12, .42, 0), 1.95, 0, bw, .45, .4, legs=paint("#2a3a78"))
S.lamp((.12, .36, H), .5, "#cfeaff", 520, 100, .2, r=.23, glow=26, shade="#33447e")
S.curtain((-.62, .2, .475), (-.36, .2, .475), .3, cloth("#c3d2f4", .6), folds=2, amp=.012); S.box((-.49, .38, .452), (.28, .36, .025), cloth("#c3d2f4", .6), bevel=.01); S.box((-.49, .182, .23), (.262, .012, .045), cloth("#c42a54", 0), bevel=0)   # towel
S.pipe([(XL + .12, -3, 2.62), (XL + .12, YB - .1, 2.62)], .05); S.pipe([(XL + .3, -3, 2.7), (XL + .3, YB - .1, 2.7)], .032, rust()); S.pipe([(XL, 1.7, 2.45), (XR, 1.7, 2.45)], .04)
S.box((.12, .15, .002), (.34, .34, .006), st, bevel=0)                           # drain
S.box((.12, .15, .009), (.28, .28, .002), dk, bevel=0)
# near the camera
S.bench((-1.02, -2.62, 0), 1.3, 80, bw, .43, .36, legs=paint("#2a3a78")); g = S.geo("bag"); c = cloth("#4a62ba", .5); g.cyl((-.33, 0, .17), (.33, 0, .17), .17, c, seg=20)
for x in (-.19, .19): g.cyl((x - .025, 0, .17), (x + .025, 0, .17), .175, cloth("#1f2c62", 0), seg=20); g.tube([(x, -.13, .27), (x * .8, -.17, .4), (x * .3, -.17, .45)], .012, dk)
g.tube([(-.06, -.17, .45), (.06, -.17, .45)], .016, dk); g.done(.01, (.78, -2.35, 0), 12)
# light
S.area((0, YB - .05, 2.44), (0, .4, .2), (2.5, .35), "#7a80ff", 26, 150, gloss=False); S.area((0, 1.0, H - .1), (0, YB, 1.1), (2.6, .5), "#9dbcff", 17, 130, gloss=False); S.area((-.6, -5.2, 2.2), (.2, 1.5, .9), (1.6, 1), "#8c9cff", 24, 110, gloss=False); S.ambient("#4c62c8", .13)
S.finish(expo=1.85, contrast=1.45, haze_k=.08, fg=4.0, floor_dark=.62, glow=.5)
