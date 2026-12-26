"""square: main square on a winter night. A scoreboard as big as a house, a stage under it, searchlights, dark empty place for a crowd
order for the engine: sky -> square -> picture on the scoreboard (screen) -> live crowd (rows) -> square_mid (barriers, two loudspeaker towers) -> heroes -> square_fg
python p_square.py [prev|full|post]"""
from lib import *

def scoreboard(S, x, y, w, h, z, k=1., side=1.5, em=.35, rnd=None, base=0.):
    """the house with the scoreboard: x, y = middle of the facade, w, h, z = glass (metres), k = size of details, base = height of the ground. -> corners of the glass"""
    R = rnd or random.Random(7); wl = paint("#33427e", wear=.05, dirt=.4, rough=.7); wd = paint("#232f62", wear=.1, dirt=.35, rough=.6); st = steel("#8fa3d6", .3, .3); sn = concrete("#e6efff", stains=.1, bump=.3, rough=.75); fr = paint("#1a2350", wear=.1, dirt=.25, rough=.4); dk = paint("#10173a", wear=0, dirt=.2, rough=.3); lit = emit("#9fc8ff", .9)
    X0, X1, ZT = x - w / 2 - side * k, x + w / 2 + side * k, z + h + 1.25 * k; g = S.geo("house"); g.box((x, y + 2 * k, base), (X1 - X0, 4 * k, ZT - base), wl); g.box((x, y + 1.9 * k, ZT), (X1 - X0 + .5 * k, 4.3 * k, .28 * k), wd); g.box((x, y + 1.9 * k, ZT + .28 * k), (X1 - X0 + .3 * k, 4.1 * k, .2 * k), sn)
    for s in (-1, 1): g.box((x + s * (w / 2 + side * k * .96), y - .08 * k, base), (.36 * k, .3 * k, ZT - base), wd)
    nz = int((ZT - base - .8 * k) / (1.25 * k))
    for s in (-1, 1):
        for j in range(nz): cx, cz = x + s * (w / 2 + side * k * .5), base + .7 * k + j * 1.25 * k; g.box((cx, y - .02 * k, cz), (.52 * k, .06 * k, .8 * k), lit if R.random() < .3 else dk); g.box((cx, y - .08 * k, cz - .09 * k), (.68 * k, .2 * k, .09 * k), sn)
    g.box((x, y - .22 * k, z - .3 * k), (w + .6 * k, .36 * k, .3 * k), fr); g.box((x, y - .22 * k, z + h), (w + .6 * k, .36 * k, .3 * k), fr); [g.box((x + s * (w / 2 + .15 * k), y - .22 * k, z), (.3 * k, .36 * k, h), fr) for s in (-1, 1)]; g.box((x, y - .22 * k, z + h + .3 * k), (w + .5 * k, .34 * k, .09 * k), sn)
    g.box((x, y - .3 * k, z + h + .36 * k), (w * .5, .16 * k, .62 * k), fr); g.box((x, y - .4 * k, z + h + .42 * k), (w * .5 - .14 * k, .05 * k, .5 * k), dk)
    for i in range(int(w / (.42 * k)) + 1): q = x - w / 2 + i * w / int(w / (.42 * k)); [g.ball((q, y - .42 * k, zz), .055 * k, emit("#cfe6ff", 5), 8) for zz in (z - .15 * k, z + h + .15 * k)]
    for i in range(1, int(h / (.42 * k))): zz = z + i * h / int(h / (.42 * k)); [g.ball((x + s * (w / 2 + .15 * k), y - .42 * k, zz), .055 * k, emit("#cfe6ff", 5), 8) for s in (-1, 1)]
    for s in (-1, 1): g.cyl((x + s * w * .3, y - .3 * k, z - .3 * k), (x + s * w * .3, y + .1 * k, z - 1.1 * k), .06 * k, st)
    g.done(0); q = S.geo("glass"); q.quad([(x - w / 2, y - .3 * k, z), (x + w / 2, y - .3 * k, z), (x + w / 2, y - .3 * k, z + h), (x - w / 2, y - .3 * k, z + h)], screen("#0d3f66", em, lines=.09 * k, cells=.45 * k)); q.done(0)
    a, b = S.px(x - w / 2, y - .3 * k, z + h), S.px(x + w / 2, y - .3 * k, z); t = S.px(x - w * .25 + .07 * k, y - .43 * k, z + h + .92 * k), S.px(x + w * .25 - .07 * k, y - .43 * k, z + h + .42 * k); return [round(v, 1) for v in (a[0], a[1], b[0] - a[0], b[1] - a[1])], [round(v, 1) for v in (t[0][0], t[0][1], t[1][0] - t[0][0], t[1][1] - t[0][1])]

if __name__ == "__main__":
    S = Place("square", horizon=200, floor=322, seed=31); R = S.r; sn = concrete("#dfe9ff", stains=.15, bump=.5, rough=.75); dk = paint("#141b42", wear=.1, dirt=.3, rough=.45); md = paint("#2c3a78", wear=.15, dirt=.3, rough=.45); st = steel("#a9bbe4", .28, .2); red = cloth("#c4244e", .3, dirt=.1)
    S.floor(tiles("#46548f", .62, w=.94, grout="#0d1230", gap=.012, rough=.27, vary=.35, dirt=.6, shift=.5), (-16, 16), (-7, 50))
    scr = scoreboard(S, 0, 18., 7.3, 4.9, 3.75, 1., 1.35); print("screen:", scr[0], "title:", scr[1])
    # houses round the square: dark, some windows are lit
    g = S.geo("houses"); wl = [paint(c, wear=0, dirt=.4, rough=.8) for c in ("#27336a", "#2f3c78", "#352f70", "#222d60")]; win = paint("#0f1638", wear=0, dirt=.1, rough=.25); lit = [emit("#8fbcff", .8), emit("#b9a9ff", .6), emit("#cfe4ff", 1.)]
    for x, y, w, h in ((-6.35, 12.4, 3.6, 6.3), (6.5, 11.6, 3.6, 7.3), (-8.1, 20, 4.6, 8.0), (8.3, 20.5, 4.6, 9.0), (-8.6, 30, 5, 13.5), (9.6, 32, 5, 15.5)):
        g.box((x, y + 2, 0), (w, 4, h), R.choice(wl)); g.box((x, y + 1.95, h), (w + .3, 4.3, .2), dk); g.box((x, y + 1.9, h + .2), (w + .2, 4.2, .16), sn)
        for i in range(int(w / .95)):
            for j in range(int((h - .8) / 1.3)): q = x - w / 2 + .6 + i * .95; z = 1.0 + j * 1.3; g.box((q, y - .02, z), (.46, .05, .74), R.choice(lit) if R.random() < .26 else win); g.box((q, y - .07, z - .08), (.6, .16, .08), sn)
    g.done(0)
    # stage under the scoreboard: a man on it is seen over the heads of the crowd. Steps, lonely microphone, two banners of the school, loudspeaker towers
    g = S.geo("stage"); SY, SZ, SW = 12.4, 1.72, 7.0; pl = paint("#5468ae", wear=.15, dirt=.25, rough=.45); g.box((0, SY + 1.6, 0), (SW - .2, 3.2, SZ - .12), dk); g.box((0, SY + 1.6, SZ - .12), (SW, 3.4, .12), pl); [g.box((-3.12 + i * .78, SY - .02, .12), (.7, .06, SZ - .36), md) for i in range(9)]; [g.box((0, SY - .18 - i * .28, 0), (1.5, .3, SZ * .82 - i * .28), pl) for i in range(5)]
    [g.box((s * 2.2, SY - .06, SZ), (2.5, .22, .07), sn) for s in (-1, 1)]; g.cyl((.55, SY + .5, SZ), (.55, SY + .5, SZ + 1.32), .025, st); g.cyl((.55, SY + .5, SZ), (.55, SY + .5, SZ + .04), .2, st); g.ball((.55, SY + .46, SZ + 1.42), .11, paint("#a9b9ee", wear=0, dirt=.1, rough=.95), 14); g.done(.004)
    g = S.geo("footlights"); [g.box((-3.3 + i * .6, SY + .1, SZ), (.2, .1, .09), emit("#cfe6ff", 7)) for i in range(12) if abs(-3.3 + i * .6) > .7]; g.done(0)
    for s in (-1, 1): S.curtain((s * 4.1 - .42, SY + .3, 5.3), (s * 4.1 + .42, SY + .3, 5.3), 3.2, red, folds=2, amp=.05); S.cyl((s * 4.1 - .52, SY + .3, 5.33), (s * 4.1 + .52, SY + .3, 5.33), .035, st); S.cyl((s * 4.62, SY + .32, 0), (s * 4.62, SY + .32, 5.6), .055, st)
    for s in (-1, 1):
        g = S.geo("tower"); x = s * 2.72; y = 6.4
        for a in (-.25, .25): [g.cyl((x + a, y + b, 0), (x + a, y + b, 4.5), .028, st) for b in (-.2, .2)]; [g.cyl((x + a, y - .2, z), (x - a, y - .2, z + .5), .014, st, seg=6) for z in (.1, .6, 1.1, 1.6)]
        for k in range(3): z = 2.2 + k * .74; g.box((x, y, z), (.72, .55, .7), dk); g.cyl((x, y - .28, z + .27), (x, y - .3, z + .27), .22, md, seg=20); g.cyl((x, y - .3, z + .27), (x, y - .31, z + .27), .08, st, seg=14); g.cyl((x, y - .28, z + .57), (x, y - .3, z + .57), .07, st, seg=14)
        g.box((x, y, 4.42), (.78, .6, .1), sn); g.done(.008)
    # steel barriers: near layer _mid, the crowd stands behind them
    g = S.geo("barrier"); y = 1.55
    for i in range(-2, 3):
        x = i * 1.02; g.tube([(x - .47, y, .02), (x - .47, y, .95), (x - .44, y, 1.0), (x + .44, y, 1.0), (x + .47, y, .95), (x + .47, y, .02)], .021, st, 8); g.cyl((x - .47, y, .22), (x + .47, y, .22), .016, st); [g.cyl((x - .47 + k * .134, y, .22), (x - .47 + k * .134, y, 1.0), .0095, st, seg=6) for k in range(1, 7)]; [g.box((x + d, y, 0), (.05, .42, .025), st) for d in (-.38, .38)]; g.box((x, y - .004, 1.012), (.84, .045, .03), sn)
    g.done(0)
    g = S.geo("snow"); [g.ball((R.uniform(-5, 5), R.uniform(2.6, 8), -.03), R.uniform(.12, .5), sn, 12, .14) for _ in range(44)]; [g.ball((s * R.uniform(1.25, 2.4), R.uniform(-.6, 1.7), -.03), R.uniform(.1, .32), sn, 12, .2) for s in (-1, 1) for _ in range(9)]; [g.ball((s * R.uniform(1.75, 3.2), R.uniform(.2, 5.5), -.12), R.uniform(.4, .8), sn, 16, .42) for s in (-1, 1) for _ in range(8)]; g.done(0)
    # searchlights over the roofs
    for x, a, k in ((-5.4, -.6, .5), (5.4, .5, .5), (-5.6, 1.5, .28), (5.6, -1.6, .28)): S.beam((x, 22., 5.), (x + a * 5, 22.5, 22.), .2, 1.5, "#a9ccff", k)
    # light: the scoreboard itself, the stage, a cold moon
    S.area((0, 17., 6.2), (0, 4.5, 0), (7, 4.6), "#7fc0ff", 1500, 150, gloss=True); S.area((0, SY - 1.6, 6.4), (0, SY + 1.4, SZ), (5, .8), "#dbeaff", 700, 110, gloss=False); S.moon((-2.4, -1.8, 3.4), (0, 0, 0), "#aebfff", .8, 1.5); S.area((-.4, -5.0, 3.0), (0, 1.5, .7), (2, 1.2), "#8f9cff", 18, 120, gloss=False); S.ambient("#4a5cd0", .3)
    print("rows for a crowd (feet row, scale):", [(round(S.px(0, y, 0)[1], 1), round(5.46 / (y + 5.46), 3)) for y in (2.3, 3.4, 4.8, 6.4, 8.4)], "stage: feet row", round(S.px(0, SY + .6, SZ)[1], 1), "scale", round(5.46 / (SY + .6 + 5.46), 3))
    S.finish(expo=1.25, contrast=1.45, haze="#3f62d0", haze_from=12, haze_len=26, haze_k=.4, fg=None, layers={"_mid": 8.1}, floor_dark=.5, glow=.5, em_k=.5, spot=[(135, 410, 420, 150, -.95)])
