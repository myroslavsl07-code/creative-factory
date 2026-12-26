"""beast_hand: the fist of the hill beast comes down from above: 270 x 480, transparent, the arm goes out through the top edge. Move it down for the blow"""
from beast import *
S = Place("beast_hand", horizon=200, floor=322, seed=7); at = (0., -.6, S.wz(262, -.6)); fist(at, .80, mat3(-7, 10, 176), (.10, .9, -4.6), 1.10, 110000, 11, step=.026, long=.85, green=lambda P: ss(-1.9, -3.0, P[:, 2] + .5 * no(P[:, 0] * 1.7, P[:, 1] * 1.7, 5.)))
R = random.Random(3); g = []
for i in range(26): a = np.array(at) + [R.uniform(-.75, .75), -.35 - .5 * R.random(), R.uniform(.75, 1.7)]; l = R.uniform(.15, .5); t = np.linspace(0, 1, 8); g.append((tubep(np.stack([a[0] + .04 * np.sin(t * 6 + i), a[1] - .06 * np.sin(t * 2.4), a[2] - l * t], -1), np.linspace(.011, .002, 8), 5).reshape(-1, 3), quads(8, 5, True)))
put(data("roots", *join(g), bark("#4a5ea4", .5), True)); print("fist", [round(float(v), 1) for v in S.px(*at)], "knuckles", [round(float(v), 1) for v in S.px(at[0], at[1] - .3, at[2] - .72)])
S.area((-3.6, 3.2, 3.6), at, (2, 2), "#a9ccff", 900, 130, gloss=False); S.area((3.8, 2.6, 2.4), at, (2, 2), "#8fbcff", 640, 130, gloss=False); S.area((1.4, -4.6, 3.4), at, (1.2, 1.2), "#bcd6ff", 95, 110, gloss=False); S.area((-1.5, -4.2, -.6), at, (2, 1.5), "#6f78e6", 60, 140, gloss=False); S.ambient("#3450b8", .22)
S.finish(expo=2.15, contrast=1.45, cold=.45, sat=1.1, haze_k=0, fg=None, glow=.4, edge=.12, crease=0, vig=.0)
