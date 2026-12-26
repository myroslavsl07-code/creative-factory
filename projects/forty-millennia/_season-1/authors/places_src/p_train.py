"""train: tram-train carriage by day, rows of seats look at the camera, straps and rails go to the far door
order for the engine: train -> crowd of the third row -> train_mid2 -> crowd of the second row -> train_mid -> heroes -> train_fg
train_night: the same carriage at night, side view, empty, one big fogged window
python p_train.py [prev|full|post] [name]"""
from lib import *
from PIL import Image, ImageDraw, ImageFilter
ART = HERE + "/art/"

def art_town(n=4, seed=3):
    """bright hazy town outside, cut into n windows"""
    r = random.Random(seed); W, H = 420 * n, 300; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line([(0, y), (W, y)], fill=(int(176 + 50 * k), int(206 + 34 * k), int(250 + 4 * k)))
    for lay, (c, lo, hi, w0, w1) in enumerate((((168, 196, 244), 110, 210, 60, 130), ((132, 164, 226), 70, 160, 50, 120), ((92, 122, 194), 30, 95, 60, 150))):
        x = -20
        while x < W:
            w = r.randrange(w0, w1); h = r.randrange(lo, hi); d.rectangle((x, H - h, x + w, H), fill=c)
            if r.random() < .3: d.rectangle((x + w * .4, H - h - 26, x + w * .5, H - h), fill=c)
            for _ in range(5 if lay else 0): a, b = x + r.randrange(6, max(7, w - 12)), H - h + r.randrange(8, max(9, h - 8)); d.rectangle((a, b, a + 7, b + 10), fill=tuple(min(255, v + 34) for v in c))
            x += w + r.randrange(-6, 26)
    im = im.filter(ImageFilter.GaussianBlur(1.6)); out = []
    for i in range(n): f = ART + "train_town%d_%d.png" % (seed, i); im.crop((i * 420, 0, i * 420 + 420, H)).save(f); out.append(f)
    return out

def seat(g, x, y, m, dk, st, cov=None, w=.47, z=.44, back=.56, rot=0):
    """one seat, its front looks at the camera; base in (x, y)"""
    g.box((x, y - .03, z - .11), (w - .02, .46, .11), m); g.box((x, y + .22, z - .04), (w - .02, .09, back), m, 0, (-9, 0))
    g.box((x, y + .30, z + back - .14), (w * .72, .1, .19), m, 0, (-9, 0))
    if cov: g.box((x, y + .262, z + back - .1), (w * .74, .04, .17), cov, 0, (-9, 0))
    g.box((x, y + .285, z - .06), (w, .035, back - .02), dk, 0, (-9, 0))

def day():
    S = Place("train", horizon=200, floor=322, seed=5); XL, XR, YB, H = -1.6, 1.6, 7.3, 2.36; WY = [-3.7, -1.8, 2.0, 3.9, 5.8]; WZ, WW, WH = .88, 1.68, 1.16
    side = paint("#7f94c6", wear=.12, dirt=.35, rough=.35); low = paint("#33488a", wear=.3, dirt=.4); fr = paint("#22305e", wear=.2); st = steel("#b4c6e8", .22, .2); dk = paint("#1c284f")
    S.shell((XL, XR), YB, H, wall=side, floor=concrete("#38446c", stains=.35, rough=.4), ceil=paint("#6f84ba", wear=.05, dirt=.25), holes={k: [(y, WZ, WW, WH) for y in WY] for k in ("left", "right")})
    for x, rot in ((XL, 90), (XR, -90)):
        s = 1 if x < 0 else -1; S.box((x + s * .012, 0, 0), (.03, 15, .9), low, bevel=0); S.box((x + s * .03, 0, .9), (.07, 15, .035), st)
        S.box((x + s * .02, 0, 2.1), (.05, 15, .03), st); pics = art_town(5, 3 if x < 0 else 9)
        for i, y in enumerate(WY):
            S.window((x - s * .05, y, WZ), WW, WH, rot, mat=fr, bars=(1, 1), glassy=False, sill=False, depth=.12)
            S.picture((x - s * .13, y, WZ - .06), WW + .3, WH + .12, pics[i], rot, power=1.25 if x < 0 else .95).visible_shadow = False
    # rounded corners of the ceiling and the long lamp
    for x in (XL, XR): s = 1 if x < 0 else -1; S.box((x + s * .1, 0, H - .2), (.04, 15, .34), side, tilt=(0, s * 48), bevel=0)
    S.box((0, 0, H - .045), (.44, 15, .05), paint("#8fa4d6"), bevel=.01)
    for y in (-2.4, -.3, 1.8, 3.9, 6.0): S.box((0, y, H - .055), (.26, 1.5, .02), emit("#b9d4ff", .75), bevel=0)
    # seats in rows
    m = cloth("#3350a6", .25, dirt=.35); cov = cloth("#9fb4e2", .3, dirt=.3)
    for k in range(7):
        y = .5 + k * .95; g = S.geo("row")
        for sx in (-1, 1):
            for i in (0, 1): seat(g, sx * (.79 + i * .5), y, m, dk, st, cov)
            g.box((sx * 1.04, y - .02, 0), (.12, .3, .34), dk); g.box((sx * .535, y - .02, .5), (.035, .42, .16), dk); g.cyl((sx * .56, y + .27, 1.0), (sx * .62, y + .34, 1.02), .02, st); g.tube([(sx * .55, y + .31, .86), (sx * .5, y + .33, .95), (sx * .5, y + .35, 1.05), (sx * .56, y + .36, 1.12)], .014, st)
        g.done(.018, seg=2)
    # rails with straps, poles
    rail = S.geo("rails"); strap = S.geo("straps"); bl = cloth("#1a2446", 0); hd = paint("#c4d4f4", wear=.1)
    for sx in (-1, 1):
        x = sx * .56; rail.cyl((x, -4.6, 2.03), (x, YB, 2.03), .019, st, seg=10)
        for y in [-4 + i * 1.9 for i in range(7)]: rail.cyl((x, y, 2.03), (x, y, H), .014, st, seg=8)
        y = -3.7
        while y < YB - .3:
            strap.box((x, y, 1.87), (.03, .012, .17), bl); a = [(math.sin(t) * .062, math.cos(t) * .062) for t in [i / 14 * math.tau for i in range(15)]]; strap.tube([(x + p, y, 1.815 + q) for p, q in a], .011, hd, 6); y += .47
    rail.done(0); strap.done(0)
    for sx in (-1, 1): S.cyl((sx * .56, 2.18, 0), (sx * .56, 2.18, H), .017, st)
    # end wall: door with a window, dark empty screen, red emergency handle
    S.box((0, YB - .03, 0), (1.0, .05, 2.02), fr); S.box((0, YB - .07, .02), (.84, .05, 1.94), paint("#5068ac")); S.box((0, YB - .1, .95), (.5, .02, .78), emit("#cfe4ff", 2.4), bevel=0); S.box((0, YB - .08, 2.06), (.9, .06, .18), fr); S.box((0, YB - .115, 2.08), (.8, .01, .14), screen("#0f4a66", .5), bevel=0)
    rd = paint("#e0285a", wear=0, dirt=0)
    for x, s in ((XL, 1), (XR, -1)): S.box((x + s * .1, 2.95, 1.36), (.2, .06, .3), paint("#c8d6f4", wear=.1)); S.box((x + s * .11, 2.9, 1.53), (.15, .05, .06), rd); S.box((x + s * .11, 2.9, 1.41), (.05, .05, .13), rd)
    # near the camera: a suitcase
    g = S.geo("case"); c = paint("#4460b4", wear=.3); g.box((0, 0, .05), (.52, .24, .5), c); [g.box((x, -.125, .06), (.03, .02, .48), dk) for x in (-.16, .16)]; g.box((0, -.125, .3), (.12, .03, .05), st); g.tube([(-.07, 0, .55), (-.06, 0, .62), (.06, 0, .62), (.07, 0, .55)], .014, dk); g.done(.03, (.93, -2.45, 0), -18, 2)
    S.area((-.3, -4.6, 1.6), (.93, -2.45, .3), (.5, .5), "#a9c0ff", 5, 90, gloss=False)
    # light: day from the left
    S.moon((-3.4, 2.4, 3.1), (0, 0, 0), "#e4f0ff", 9, 1.2)
    S.area((XL + .1, -.5, 1.45), (1.2, .6, .5), (2.4, 1.0), "#d3e3ff", 60, 140, gloss=False); S.area((XR - .1, -.6, 1.5), (-1.2, .7, .6), (2.0, .9), "#8fa6ff", 16, 140, gloss=False)
    for y in WY[2:]: S.area((XL + .08, y, WZ + WH / 2), (XL + 2, y - .2, .3), (WW * .9, WH * .9), "#cfe0ff", 34, 150, gloss=False); S.area((XR - .08, y, WZ + WH / 2), (XR - 2, y - .2, .3), (WW * .9, WH * .9), "#a9c0ff", 14, 150, gloss=False)
    for y in WY[2:]: S.shaft((XL, y, WZ + WH / 2), (0, WW / 2, 0), (0, 0, WH / 2), (1.4, -.99, -1.28), 2.5, "#bcd6ff", .16, (2, 1))
    S.area((-.4, -5.2, 2.0), (.1, 1, .8), (1.6, 1), "#a9bcff", 26, 120, gloss=False); S.ambient("#6a80d0", .2)
    S.finish(expo=1.15, contrast=1.45, em_k=.6, haze="#9fbcf4", haze_from=7, haze_len=8, haze_k=.35, fg=4.0, layers={"_mid": 6.36, "_mid2": 7.31}, floor_dark=.5, glow=.4)

def art_fog(seed=4, W=900, H=470):
    """fogged glass at night: calm milky middle, clear streaks where the drops ran, blurred lights of the town low"""
    r = random.Random(seed); im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line([(0, y), (W, y)], fill=(int(80 + 18 * k), int(112 + 26 * k), int(182 + 26 * k)))
    b = Image.new("RGB", (W, H)); q = ImageDraw.Draw(b)
    for _ in range(26): x, y, s = r.randrange(W), int(H * r.uniform(.62, .95)), r.randrange(10, 30); q.ellipse((x - s, y - s, x + s, y + s), fill=r.choice([(70, 120, 170), (90, 90, 190), (60, 130, 150), (110, 140, 190)]))
    b = b.filter(ImageFilter.GaussianBlur(11)); im = Image.blend(im, Image.composite(Image.new("RGB", (W, H), (190, 220, 255)), im, b.convert("L").point(lambda v: min(255, int(v * 1.1)))), .55)
    m = Image.new("L", (W, H)); q = ImageDraw.Draw(m)                                           # cleaner glass along the frame, streaks
    for i in range(110): q.rounded_rectangle((i, i, W - i, H - i), 60, outline=int(165 * (1 - i / 110) ** 1.7), width=2)
    for x in [r.randrange(20, W - 20) for _ in range(13)]:
        if W * .3 < x < W * .7 and r.random() < .7: continue
        y0 = r.randrange(0, int(H * .45)); y1 = r.randrange(int(H * .55), H + 40); xx = x
        for y in range(y0, y1, 5): k = (y - y0) / (y1 - y0); xx += r.uniform(-1.3, 1.3); q.line([(xx, y), (xx, y + 6)], fill=int(50 + 90 * k), width=2 + int(6 * k))
    for _ in range(150): x, y, s = r.randrange(W), int(H - abs(r.gauss(0, 34))), r.uniform(1.5, 4); q.ellipse((x - s, y - s, x + s, y + s), fill=r.randrange(70, 170))
    m = m.filter(ImageFilter.GaussianBlur(1.1)); im = Image.composite(Image.new("RGB", (W, H), (22, 34, 88)), im, m); im.save(ART + "train_fog.png"); return ART + "train_fog.png"

def night():
    S = Place("train_night", horizon=200, floor=322, seed=6); YB, H = 1.15, 2.42; X0, X1, Z0, Z1 = -1.12, 1.12, .9, 2.02; W = X1 - X0
    side = paint("#6f84ba", wear=.12, dirt=.4, rough=.35); low = paint("#2c4082", wear=.35, dirt=.45); fr = paint("#46599a", wear=.2, rough=.3); st = steel("#b4c6e8", .22, .2); dk = paint("#18224a"); m = cloth("#3452b0", .25, dirt=.4); cov = cloth("#8fa6da", .3, dirt=.3)
    S.shell((-3.2, 3.2), YB, H, wall=side, floor=concrete("#323d66", stains=.35, rough=.3), ceil=paint("#5a6da4", wear=.05, dirt=.25), holes={"back": [((X0 + X1) / 2, Z0, W, Z1 - Z0)]})
    S.box((0, YB - .015, 0), (6.4, .03, .8), low, bevel=0); S.box((0, YB - .03, .8), (6.4, .07, .035), st)
    # the big window
    S.picture((0, YB + .05, Z0), W, Z1 - Z0, art_fog(), power=.62, rough=.3)
    g = S.geo("frame"); f = .075
    for x in (X0 - f / 2 + .02, X1 + f / 2 - .02): g.box((x, YB - .02, Z0 - f + .02), (f, .12, Z1 - Z0 + 2 * f - .04), fr)
    for z in (Z0 - f + .02, Z1 - .02): g.box((0, YB - .021, z), (W - .02, .118, f), fr)
    g.done(.02, seg=2); S.box((0, YB - .1, Z0 - .1), (W + .1, .16, .035), st)
    a, b = S.px(X0 + .03, YB + .05, Z1 - .03), S.px(X1 - .03, YB + .05, Z0 + .03); print("window px", [round(q, 1) for q in (a[0], a[1], b[0] - a[0], b[1] - a[1])])
    # seats look at each other: backs at the edges of the frame
    for sx in (-1, 1):
        g = S.geo("seat"); xb = sx * 1.3
        for y in (.32, .82):
            g.box((sx * 1.0, y, .33), (.56, .47, .12), m); g.box((xb, y, .4), (.12, .47, .78), m, 0, (0, sx * 7)); g.box((sx * 1.345, y, 1.1), (.13, .36, .2), m, 0, (0, sx * 7)); g.box((sx * 1.275, y, 1.12), (.04, .34, .17), cov, 0, (0, sx * 7))
        g.box((sx * 1.4, .57, .3), (.05, .98, .98), dk, 0, (0, sx * 7)); g.box((sx * 1.03, .57, .02), (.34, .7, .3), dk); g.box((sx * 1.02, .055, .52), (.5, .045, .05), st); g.box((sx * 1.18, .055, .3), (.05, .04, .24), st); g.done(.03, seg=2)
    # little table with one can under the window
    S.box((0, .93, .72), (.46, .36, .035), paint("#7f96cc", wear=.2), bevel=.012); S.cyl((0, 1.0, .0), (0, 1.0, .72), .025, st); g = S.geo("can"); g.cyl((.12, .9, .755), (.12, .9, .87), .042, steel("#a9bce0", .25)); g.cyl((.12, .9, .772), (.12, .9, .853), .043, paint("#2f8fd0", wear=0)); g.done(.003)
    # curtains, rack with a bag, dim lamps
    for sx in (-1, 1): S.curtain((sx * 1.36, YB - .13, 2.12), (sx * 1.06, YB - .13, 2.12), 1.2, cloth("#2c3c8c", .4), folds=3, amp=.028)
    S.cyl((-1.7, YB - .13, 2.13), (1.7, YB - .13, 2.13), .013, st); g = S.geo("rack")
    for y in (.68, .84, 1.0): g.cyl((-1.7, y, 2.2), (1.7, y, 2.2), .012, st, seg=8)
    for x in (-1.5, -.5, .5, 1.5): g.box((x, .88, 2.185), (.03, .5, .03), st)
    g.done(0); S.box((.72, .82, 2.215), (.5, .3, .16), cloth("#26356f", .8), 4, bevel=.05)
    for x in (-1.15, 1.15): S.box((x, -.6, H - .05), (1.5, .2, .05), paint("#7f94c8"), bevel=.01); S.box((x, -.6, H - .06), (1.3, .13, .02), emit("#a9ccff", .9 if x < 0 else .12), bevel=0)
    rail = S.geo("rails"); strap = S.geo("straps"); hd = paint("#b4c6ea", wear=.1)
    rail.cyl((-3, -.15, 2.05), (3, -.15, 2.05), .017, st, seg=10)
    for x in (-1.5, 1.5): rail.cyl((x, -.15, 2.05), (x, -.15, H), .013, st, seg=8)
    for i in range(7):
        x = -1.2 + i * .4; strap.box((x, -.15, 1.9), (.012, .03, .16), dk, 0, (4, 0)); strap.tube([(x + math.sin(t) * .058, -.15, 1.845 + math.cos(t) * .058) for t in [k / 14 * math.tau for k in range(15)]], .01, hd, 6)
    rail.done(0); strap.done(0)
    S.box((-1.32, YB - .06, 1.42), (.16, .06, .26), paint("#c8d6f4", wear=.1)); S.box((-1.32, YB - .1, 1.58), (.12, .04, .05), paint("#e0285a", wear=0, dirt=0)); S.box((-1.32, YB - .1, 1.47), (.04, .04, .11), paint("#e0285a", wear=0, dirt=0))
    # near the camera
    g = S.geo("bag"); c = cloth("#2c3c7a", .7); g.box((0, 0, 0), (.55, .3, .3), c); g.tube([(-.17, -.1, .28), (-.12, -.12, .42), (.12, -.12, .42), (.17, -.1, .28)], .016, dk); g.box((0, -.155, .08), (.3, .02, .14), cloth("#22306a", .4)); g.done(.06, (-.82, -2.4, 0), 14, 3)
    # light: glow of the fogged glass, one weak lamp, passing lights
    S.area((0, YB - .02, (Z0 + Z1) / 2), (0, -1.6, .3), (W * .92, .95), "#9fc0ff", 15, 160, gloss=False); S.area((0, YB - .06, 1.5), (-1.2, .3, .7), (1.6, .7), "#a9c6ff", 9, 100, gloss=False); S.area((0, YB - .06, 1.5), (1.2, .3, .7), (1.6, .7), "#a9c6ff", 9, 100, gloss=False); S.area((-1.15, -.6, H - .09), (-.9, -.1, 0), (1.2, .12), "#b9d6ff", 26, 150, gloss=False)
    S.patch((.1, YB - .2, 1.7), (-.25, -2.75, 0), 1.5, .9, (1, 1), "#b4ccff", 5, spread=5)
    S.area((.6, -5.0, 1.7), (0, .8, .7), (1.4, .9), "#8c9cff", 24, 90, gloss=False); S.ambient("#4c62c8", .16)
    S.finish(expo=1.45, contrast=1.45, haze_k=0, fg=4.0, floor_dark=.45, glow=.4)

if __name__ == "__main__":
    for n, f in (("train", day), ("train_night", night)):
        if len(sys.argv) < 3 or sys.argv[2] == n: f()
