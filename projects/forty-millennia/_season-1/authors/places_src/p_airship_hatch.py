"""airship_hatch: cargo hold of the ship of the universities. The big hatch is open, the sky behind it is empty (the engine draws it); red-handled lever on the right"""
from lib_b import *
S = Place("airship_hatch", horizon=200, floor=322, seed=12); R = S.r
XW, YE, H, KN = 1.72, 3.5, 3.72, 2.35                                                     # half width, depth of the edge, height, where the wall starts to bend
sec = [(-XW, 0), (-XW, KN)] + [(-XW + (1 - math.cos(a)) * 1.05, KN + math.sin(a) * (H - KN)) for a in [i / 6 * math.pi / 2 for i in range(1, 7)]]; sec = sec + [(-x, z) for x, z in sec[::-1]]
skin = paint("#3c5290", wear=.35, dirt=.55, vary=.22); rib = paint("#52699f", wear=.6, dirt=.5); dk = paint("#1b2750", wear=.4); st = steel("#93a7cf", .34, .5)

def arch(y, w, d, m, k=0., name="rib"):
    """a rib of the hull along the section"""
    g = S.geo(name)
    for (x0, z0), (x1, z1) in zip(sec, sec[1:]):
        a, b = Vector((x0, y, z0)), Vector((x1, y, z1)); L = (b - a).length; an = math.degrees(math.atan2(b.x - a.x, b.z - a.z)); n = Vector((-(b.z - a.z), 0, b.x - a.x)).normalized(); c = (a + b) / 2 - n * (d / 2 + k); g.box(c, (d, w, L + .03), m, 0, (0, an), mid=True)
    return g.done(.01)

# skin of the hull: plates between the ribs, floor
g = S.geo("skin"); ys = [-7, -4.4, -2.6, -.9, .55, 1.75, 2.75, YE]
for ya, yb in zip(ys, ys[1:]):
    for (x0, z0), (x1, z1) in zip(sec, sec[1:]): g.quad([(x0, yb, z0), (x0, ya, z0), (x1, ya, z1), (x1, yb, z1)], skin)
g.done(0)
for y in ys[3:-1]: arch(y, .15, .17, rib)
arch(YE - .02, .3, .3, dk); arch(YE - .2, .07, .36, st, name="lip")
S.floor(tiles("#465886", .62, w=.93, rough=.24, vary=.3, dirt=.55, gap=.012, grout="#0a1024", shift=.5), (-XW - .1, XW + .1), (-7, YE))
# stripes along the edge, ramp
wh, bl = paint("#c6d8ff", wear=.6, rough=.4), paint("#1a2752", wear=.4, rough=.4); g = S.geo("stripes")
for i in range(-1, 12): x = -XW + i * .3; q = [(x, YE - .86), (x + .15, YE - .86), (x + .45, YE - .1), (x + .3, YE - .1)]; g.quad([(max(-XW, min(XW, a)), b, .004) for a, b in q], wh)
g.done(0); S.box((0, YE - .48, -.001), (2 * XW, .8, .003), bl, bevel=0)
S.box((0, YE + 1.15, -.1), (2.5, 2.3, .1), tiles("#3a4c80", .4, rough=.3, vary=.3, gap=.012), bevel=.01)
for x in (-1, 1): S.box((x * 1.2, YE + 1.15, 0), (.1, 2.3, .1), rib); S.neon((x * 1.2, YE + .1, .115), (x * 1.2, YE + 2.25, .115), "#8fe8ff", 7, .018, holder=False)
S.neon((-1.2, YE + 2.28, .02), (1.2, YE + 2.28, .02), "#8fe8ff", 5, .016, holder=False)
# hydraulic legs that hold the ramp
for x in (-1, 1): S.cyl((x * 1.5, YE - .05, 2.25), (x * 1.36, YE + .95, 1.05), .075, dk); S.cyl((x * 1.36, YE + .95, 1.05), (x * 1.2, YE + 2.05, .06), .042, st); S.cyl((x * 1.52, YE - .12, 2.16), (x * 1.52, YE - .12, 2.36), .1, rib)
# wire for the jump, straps with hooks
S.cyl((-.98, -3, 2.98), (-.98, YE - .1, 2.98), .012, st); g = S.geo("straps"); cl = cloth("#5b78c8", .2)
for y in (.95, 1.7, 2.6): g.box((-.98, y, 2.5), (.07, .014, .46), cl, 12); g.tube([(-.98 + math.sin(a) * .1, y, 2.41 - math.cos(a) * .1) for a in [i / 3 * TAU for i in range(4)]], .02, st)
g.done(.002)
# left: crates under a strap, folding seats, pipes
S.crate((-1.3, 2.5, 0), .76, 5, wood("#2f3d78", plank=.15, vary=.6)); S.crate((-1.38, 2.5, .76), .54, -9, wood("#2a3670", plank=.13, vary=.6)); S.box((-1.3, 2.095, .02), (.09, .02, .74), cl, 5)
S.pipe([(XW - .1, -2, 2.2), (XW - .1, 3.2, 2.2)], .05, paint("#5a74b4", wear=.5)); S.pipe([(XW - .08, -2, 2.02), (XW - .08, 2.4, 2.02), (XW - .08, 2.4, .1)], .032, rust("#51629a", amount=.35)); S.pipe([(-XW + .09, -2, 2.12), (-XW + .09, 3.2, 2.12)], .04, paint("#5a74b4", wear=.5))
# the lever: floor box, toothed plate, long handle with a red grip
LX, LY = 1.12, .62; g = S.geo("lever"); red = paint("#a3173a", wear=.2, rough=.35, dirt=.2); g.box((LX, LY, 0), (.36, .46, .1), dk); g.box((LX, LY, .1), (.26, .34, .3), rib); [g.cyl((LX + x * .1, LY - .175, .16 + z * .16), (LX + x * .1, LY - .19, .16 + z * .16), .02, st, seg=8) for x in (-1, 1) for z in (0, 1)]
for d in (-.075, .075):
    n = 14; P = [(LX + math.cos(a) * .3, .4 + math.sin(a) * .3) for a in [math.pi * i / n for i in range(n + 1)]]
    for (x0, z0), (x1, z1) in zip(P, P[1:]): g.quad([(LX, LY + d, .4), (x0, LY + d, z0), (x1, LY + d, z1), (LX, LY + d, .4)], st) if 0 else g.box(((x0 + x1) / 2, LY + d, (z0 + z1) / 2), (.075, .02, .1), st, 0, (0, -math.degrees(math.atan2(z1 - z0, x1 - x0)) + 90), mid=True)
    g.box((LX, LY + d, .38), (.6, .02, .07), st)
an = rad(24); tx, tz = LX - math.sin(an) * 1.0, .4 + math.cos(an) * 1.0; g.cyl((LX, LY, .4), (tx, LY, tz), .032, st, seg=10); g.cyl((LX, LY - .1, .4), (LX, LY + .1, .4), .06, dk, seg=14); qx, qz = LX - math.sin(an) * .8, .4 + math.cos(an) * .8; g.cyl((qx, LY, qz), (tx, LY, tz), .054, red, seg=12); g.ball((tx, LY, tz), .085, red, 16); g.done(.004); print("lever grip px", [round(q, 1) for q in S.px((qx + tx) / 2, LY, (qz + tz) / 2)[:2]])
S.box((LX + .36, LY + .25, .0), (.26, .3, 1.02), dk, -14); S.box((LX + .36, LY + .08, .98), (.24, .2, .03), rib, -14, tilt=(24, 0)); g = S.geo("leds"); [g.box((LX + .27 + i * .055, LY + .07 + i * -.012, 1.045 + j * .0), (.026, .02, .012), emit(("#8ff0ff", "#8ff0ff", "#a58cff")[i % 3], 6)) for i in range(3) for j in (0,)]; g.done(0)
# near the camera: a crate corner and a coil of rope
S.crate((-.92, -2.4, 0), .55, 12, wood("#3f4e86", plank=.13), h=.46); g = S.geo("coil"); rp = cloth("#7f94cc", .8)
for k in range(5): r = .2 - .012 * k; g.tube([(.63 + math.cos(a) * r + .01 * k, -2.35 + math.sin(a) * r, .03 + k * .042 + .008 * math.sin(a * 3 + k)) for a in [i / 26 * TAU for i in range(27)]], .023, rp, 8)
g.done(0); S.hose([(.82, -2.4, .02), (1.0, -2.1, .02), (1.02, -1.6, .02), (1.3, -1.3, .02)], .022, rp)
# light: moon and sky through the hatch, two weak tubes inside, a weak fill
S.moon((2.6, 9.0, 7.4), (0, 0, 0), "#dcebff", 5.5, 1.2); S.area((0, YE + .3, 1.9), (0, -1.5, .2), (3., 3.2), "#8fb4ff", 120, 165, gloss=False)
S.shaft((0, YE, 1.85), (XW - .1, 0, 0), (0, 0, 1.8), (-.21, -1, -.52), 4.6, "#9fc4ff", .05, soft=.25)
for x in (-1, 1): S.neon((x * 1.3, .75, 3.02), (x * 1.3, 1.55, 3.02), "#8fe8ff", 5, .02, holder=False)
S.area((-.8, -5.4, 2.6), (.3, 1.0, .7), (2, 1.2), "#a9bcff", 34, 120, gloss=False); S.area((.6, -.9, 2.5), (1.3, .8, .7), (.5, .5), "#dcefff", 16, 60, gloss=False); S.ambient("#5a72d0", .1); skydome(S, power=.8, moon=(200, 96), mpow=8)
S.finish(expo=1.75, contrast=1.45, haze="#2f4fb8", haze_from=6.2, haze_len=8, haze_k=.16, fg=4.0, floor_dark=.45, glow=.5)
