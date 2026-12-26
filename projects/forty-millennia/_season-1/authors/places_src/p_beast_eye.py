"""beast_eye_shut, beast_eye_half, beast_eye_open: the eye on the forehead, close (270 x 480, 540 x 960). Same camera, so they cross into each other: shut -> half -> open, or open under a growing almond clip.
The open eye has NO pupil: beast_pupil is a separate transparent picture of the same frame (draw it at 0, 0; squeeze it round `pupil` to narrow the slit, move it 2-6 px to look aside)
python p_beast_eye.py [prev] shut|half|open|pupil"""
from beast import *
import post
from PIL import Image
M = next((q for q in ("shut", "half", "open", "pupil") if q in sys.argv), "shut"); sys.argv = [q for q in sys.argv if q != M]
S = Place("beast_eye_" + M, horizon=200, floor=322, seed=7); k = 1.92; at = np.array([0, -1.5 + 1.0 * k, S.h - .70 * k + .36]); pit = 16.
if M == "pupil":                                                              # drawn, not rendered: a red slit with a dark edge and a soft glow
    c = at + (np.array([0, -.592 - .36, .705]) * k) @ mat3(0, pit).T; u0, v0 = (float(q) for q in S.px(*c)); r = .36 * k * F / (c[1] - CY)
    for tag, K in (("", 1), ("_2x", 2)):
        yy, xx = np.mgrid[0:480 * K, 0:270 * K]; xx = (xx + .5) / K - u0; yy = (yy + .5) / K - v0; t = np.clip(np.abs(yy) / (.405 * r), 0, 1); w = .135 * r * (1 - t ** 2.2) ** .8 * (1 + .03 * np.sin(yy * .7)); d = np.abs(xx) - w; a = ss(.9, -.4, d * K) * (t < 1); g = np.exp(-np.clip(d, 0, 99) / (.035 * r)) * ss(1.15, .7, np.abs(yy) / (.405 * r)) * .8; q = np.clip(-d / np.maximum(w, 1e-3), 0, 1)
        rgb = np.stack([.42 + .50 * q ** .7, .02 + .10 * q ** 2, .10 + .12 * q ** 2], -1); rgb = rgb * a[..., None] + np.array([.20, .02, .16]) * (1 - a[..., None]); al = np.maximum(a, g * (1 - a)); al = al if K == 2 else np.round(al * 6) / 6; Image.fromarray((np.dstack([rgb, al]) * 255).clip(0, 255).astype(np.uint8)).save(HERE + "/bg/beast_pupil" + tag + ".webp", **(dict(lossless=True) if K == 1 else dict(quality=90)))
    print("pupil middle", round(u0, 1), round(v0, 1), "iris radius", round(.6 * r, 1)); sys.exit()
h = head(at, k, pitch=pit, open_={"shut": 0., "half": .45, "open": 1.}[M], seed=3, long=1.25, step=.0125, box=((-1.12, -1.45, -.62), (1.12, .35, 1.42)), hair="#255f8c", tip="#4f9cc6", pupil=False, power=.06, tusks=False); R = random.Random(2)
bs = [bush((1.2, 1.1, .85), 420, .3, s, leaf_(("#235f86", "#1b4a72")[s % 2], .6)) for s in range(2)]
for x, y, z, q in ((-.62, -.30, 1.16, .30), (.60, -.32, 1.18, .34), (-.05, -.15, 1.36, .32), (.98, -.35, .70, .30), (-1.0, -.35, .72, .32)): put(bs[R.randrange(2)], at + np.array([x, y, z]) * k, R.uniform(0, 360), q)
S.area(at + [-3.4, 1.6, 4.2], at + [0, -.8 * k, .7 * k], (2, 2), "#a9ccff", 520, 130, gloss=False); S.area(at + [2.4, -4.0, 3.0], at + [0, -.8 * k, .7 * k], (.8, .8), "#c9deff", 210, 110); S.area(at + [-2.4, -4.0, -.6], at + [0, -.8 * k, .6 * k], (2, 1.5), "#6f78e6", 60, 140, gloss=False); S.ambient("#3450b8", .22)
S.finish(expo=1.75, contrast=1.42, cold=.45, sat=1.1, haze_k=0, fg=None, glow=.5, edge=.15, crease=0, vig=.35, spot=[(135, 345, 260, 60, -.5), (135, 430, 260, 90, -.4)])
