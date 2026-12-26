"""ward_r: the ward without the empty glass over the bed (the round device СИЛА hangs there) and without the chair in the corner"""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
B = Path("/home/user/season/scenes/bg")
def coons(a, x0, y0, x1, y1, m=3):
    """fills a box from its four edges"""
    h, w = y1 - y0, x1 - x0; u = ((np.arange(w) + .5) / w)[None, :, None]; v = ((np.arange(h) + .5) / h)[:, None, None]
    L = a[y0:y1, x0 - m:x0].mean(1)[:, None]; R = a[y0:y1, x1:x1 + m].mean(1)[:, None]; T = a[y0 - m:y0, x0:x1].mean(0)[None]; D = a[y1:y1 + m, x0:x1].mean(0)[None]
    c = lambda y, x: a[y, x][None, None]
    P = (1 - u) * L + u * R + (1 - v) * T + v * D - ((1 - u) * (1 - v) * c(y0 - 1, x0 - 1) + u * (1 - v) * c(y0 - 1, x1) + (1 - u) * v * c(y1, x0 - 1) + u * v * c(y1, x1)); a[y0:y1, x0:x1] = P
def wall(k):
    im = Image.open(B / ("ward_2x.webp" if k == 2 else "ward.webp")).convert("RGBA"); al = np.asarray(im)[..., 3].copy(); a = np.asarray(im)[..., :3].astype(np.float32).copy(); r = lambda v: int(round(v * k))
    coons(a, r(47), r(88.5), r(147), r(149), r(1.5))
    # the seam of the wall under the glass goes up to the ceiling
    s = slice(r(123.2), r(124.4)); a[r(89):r(149), s] *= 0.8
    n = np.random.default_rng(5).normal(0, 1, (r(61), r(100))); n = np.asarray(Image.fromarray(((n * 20) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2 * k))).astype(np.float32) - 128
    a[r(88.5):r(88.5) + n.shape[0], r(47):r(47) + n.shape[1]] += n[..., None] * 0.3
    return Image.fromarray(np.dstack([a.clip(0, 255).astype(np.uint8), al]), "RGBA")
w2 = wall(2); w2.save(B / "ward_r_2x.webp", quality=92, method=6); wall(1).save(B / "ward_r.webp", quality=95, method=6)
e = np.asarray(Image.open(B / "ward_em.webp").convert("RGB")).astype(np.float32).copy(); yy, xx = np.mgrid[0:e.shape[0], 0:e.shape[1]]; m = np.clip(np.minimum.reduce([(xx - 20) / 12, (178 - xx) / 14, (yy - 68) / 8, (172 - yy) / 12]), 0, 1); e *= (1 - m)[..., None]
Image.fromarray(e.astype(np.uint8)).save(B / "ward_r_em.webp", quality=95, method=6)
for x in ("_fg", "_2x_fg"):
    if (B / f"ward{x}.webp").exists(): shutil.copyfile(B / f"ward{x}.webp", B / f"ward_r{x}.webp")
w2.convert("RGB").crop((20, 100, 400, 640)).resize((1140, 1620), 0).save("/tmp/w4.png"); Image.fromarray(e.astype(np.uint8)).resize((540, 960), 0).save("/tmp/w5.png")
