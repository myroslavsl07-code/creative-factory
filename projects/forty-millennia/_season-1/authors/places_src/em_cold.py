"""em_cold.py: the engine adds <name>_em over the place (strength up to 0.68); over things that are already almost white the sum is flat white and small parts melt together.
Here the glow is cut so that place + glow never passes (226, 245, 255): the icicles of the chandelier stay separate and icy.
Run after every full render of the restaurant: python em_cold.py restaurant        (name:x,y,w,h cuts only inside this box, px)"""
import os, sys
import numpy as np
from PIL import Image
BG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bg"); TOP = np.array([226, 245, 255], np.float32)
for q in sys.argv[1:]:
    n, _, box = q.partition(":"); a = np.asarray(Image.open(f"{BG}/{n}.webp").convert("RGBA")).astype(np.float32); e = np.asarray(Image.open(f"{BG}/{n}_em.webp").convert("RGB")).astype(np.float32)
    out = np.where(a[..., 3:] > 0, np.minimum(e, np.clip((TOP - a[..., :3]) / .68, 0, 255)), e)
    if box: x, y, w, h = map(int, box.split(",")); k = np.zeros(e.shape[:2], bool); k[y:y + h, x:x + w] = True; out = np.where(k[..., None], out, e)
    Image.fromarray(out.astype(np.uint8)).save(f"{BG}/{n}_em.webp", lossless=True, method=6); print(n, "changed pixels", int((np.abs(out - e).max(-1) > 1).sum()))
