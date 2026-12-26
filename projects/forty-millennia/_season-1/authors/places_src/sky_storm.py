"""sky_storm.webp: the sky of a night storm (270x480) for jungle_night, cave, glade: heavy clouds in rows, lit from below by a far flash"""
import numpy as np, cv2, post
from PIL import Image
W, H = 540, 960; r = np.random.default_rng(5); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def val(cx, cy, seed):                                                       # smooth random field, cells of cx x cy px
    q = np.random.default_rng(seed); g = q.random((int(H / cy) + 5, int(W / cx) + 5)).astype(np.float32); return lambda x, y: cv2.remap(g, (x / cx + 1).astype(np.float32), (y / cy + 1).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def puffs(cx, cy, seed, o=6):                                                # billows: round tops, sharp valleys
    f = [val(cx / 2 ** i, cy / 2 ** i, seed + i) for i in range(o)]; w1, w2 = val(cx * .8, cy * .8, seed + 50), val(cx * .8, cy * .8, seed + 60)
    def h(x, y): x, y = x + (w1(x, y) - .5) * cx * .45, y + (w2(x, y) - .5) * cy * .5; return sum(.5 ** i * (1 - np.abs(2 * f[i](x, y) - 1)) for i in range(o)) / sum(.5 ** i for i in range(o))
    return h
row = Y / 2; glow = np.exp(-(((X / 2 - 142) / 120) ** 2 + ((row - 150) / 62) ** 2)); base = np.interp(row, (0, 70, 130, 175, 205, 250, 480), (.014, .024, .055, .105, .13, .10, .05)).astype(np.float32); v = base * (1 + .75 * glow)
for k, (cx, cy, y0, y1, dens, dark, seed) in enumerate(((130, 62, 80, 205, .46, .66, 3), (210, 105, 15, 165, .50, .42, 21), (320, 170, -60, 105, .58, .22, 47))):   # far -> near (higher, bigger, darker)
    h = puffs(cx, cy, seed)(X, Y); band = post.ss(y0 - 40, y0 + 25, row) * post.ss(y1 + 10, y1 - 45, row); d = h * .75 + band * .55; a = post.ss(1 - dens + .12, 1 - dens + .30, d) * band ** .4
    s = cv2.GaussianBlur(d, (0, 0), 3.4); gx, gy = cv2.Sobel(s, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(s, cv2.CV_32F, 0, 1, ksize=3); lx, ly = (142 - X / 2) / 150, np.full_like(X, .9); lit = np.clip(-(gx * lx + gy * ly) * 13, 0, 1.5); rim = post.ss(.0, .5, a) * post.ss(1., .45, a)
    c = base * dark + (.055 + .13 * glow) * lit * (1, .85, .6)[k] + rim * (.03 + .10 * glow); v = v * (1 - a) + c * a
v = cv2.GaussianBlur(v, (0, 0), .8); rgb = np.dstack([v * .30, v * .52, v * 1.95]).astype(np.float32); im = post.grade(post.srgb(rgb), .34, 1.2, contrast=1.12); sm = post.sharpen(cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA), .5); px = post.quant(sm, post.palette(sm, np.ones((480, 270), bool), 34), .02); Image.fromarray(px).save("bg/sky_storm.webp", lossless=True, method=6)
if __name__ == "__main__": Image.fromarray(px).resize((540, 960), 0).save("look/sky_storm.png"); L = post.lab(px.astype(np.float32) / 255)[..., 0]; print([int(L[y:y + 30].mean()) for y in range(0, 480, 30)])
