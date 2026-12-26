"""gym_after: the hall after the kick, the machine has no steel plate any more"""
import json, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
B = Path("/home/user/season/scenes/bg")
def fix(src, k):
    im = Image.open(B / f"{src}.webp").convert("RGB"); a = np.asarray(im).astype(np.float32).copy(); r = lambda v: int(round(v * k / 2))
    X = lambda cx: r(360 + cx / 4); Y = lambda cy: r(240 + cy / 4)                # points of the picture h/g1.png (crop from 360, 240, four times larger)
    y0, y1 = Y(430), Y(1140); n = y1 - y0; u = ((np.arange(n) + 0.5) / n)[:, None, None]
    # the wall behind: the piece to the left of the machine goes on
    for a0, a1, dk in ((X(100), X(146), 1.0), (X(214), X(302), 0.92)):
        w = a1 - a0; s0 = X(8); src_ = a[y0:y1, s0:s0 + X(100) - X(8)]; a[y0:y1, a0:a1] = src_[:, [i % src_.shape[1] for i in range(w)]] * dk
    # posts and the column: from the piece above to the piece below
    for a0, a1 in ((X(146), X(216)), (X(300), X(530))):
        top = a[Y(392):Y(424), a0:a1].mean(0)[None]; bot = a[Y(1165):Y(1200), a0:a1].mean(0)[None]; a[y0:y1, a0:a1] = top * (1 - u) + bot * u
    im2 = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im2); q = k / 2
    for cx, cy in () if src.endswith('_em') else ((180, 492), (456, 484), (180, 1057), (456, 1080)):              # what is left of the bolts
        x, y = 360 + cx / 4, 240 + cy / 4; d.ellipse([(x - 3.4) * q, (y - 3.4) * q, (x + 3.4) * q, (y + 3.4) * q], fill="#0b0d26"); d.ellipse([(x - 1.6) * q, (y - 2.0) * q, (x + 0.6) * q, (y + 0.2) * q], fill="#8fa3d8")
    return im2
A2 = fix("gym_2x", 2); A2.save(B / "gym_after_2x.webp", quality=92, method=6); fix("gym", 1).save(B / "gym_after.webp", quality=95, method=6); fix("gym_em", 1).save(B / "gym_after_em.webp", quality=95, method=6)
for x in ("_fg", "_2x_fg"): shutil.copyfile(B / f"gym{x}.webp", B / f"gym_after{x}.webp")
A2.crop((360, 240, 540, 600)).resize((720, 1440)).save("/tmp/g2.png"); Image.open(B / "gym_after_em.webp").convert("RGB").crop((180, 120, 270, 300)).resize((720, 1440)).save("/tmp/g3.png")
im = Image.new("RGB", (1440, 1440)); im.paste(Image.open("/tmp/g2.png"), (0, 0)); im.paste(Image.open("/tmp/g3.png"), (720, 0)); im.resize((900, 900)).save("/tmp/g4.png")
