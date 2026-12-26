"""Cloud only: pictures that exist on the PC alone get a stand-in here (never shipped: bg/_cloud_only.txt lists them)."""
import json, shutil
from pathlib import Path
from PIL import Image, ImageDraw
S = Path("/home/user/season/scenes"); bg = S / "bg"; man = json.loads((S / "stage2.images.json").read_text()); lst = bg / "_cloud_only.txt"
own = set(lst.read_text().split()) if lst.exists() else set()
want = set(man.get("always", [])) | {n for L in man["place"].values() for n in L if isinstance(n, str)} | {n for k, v in man.items() if isinstance(v, list) and k != "always" for n in v if isinstance(n, str)}
for n in sorted(want):
    f = bg / f"{n}.webp"
    if f.exists() and n not in own: continue
    twin = bg / f"{n}_c.webp"
    if twin.exists(): shutil.copy(twin, f); own.add(n); continue
    if f.exists(): continue
    k = 2 if "_2x" in n else 1; im = Image.new("RGBA", (270 * k, 480 * k), (0, 0, 0, 0) if any(x in n for x in ("_fg", "_mid", "_em", "cl_")) else (22, 32, 84, 255)); d = ImageDraw.Draw(im)
    if not any(x in n for x in ("_fg", "_mid", "_em", "cl_")):
        d.rectangle((0, 322 * k, 270 * k, 480 * k), fill=(14, 20, 58, 255)); d.text((20 * k, 60 * k), n + " (PC)", fill=(200, 220, 255, 255))
    im.save(f, lossless=True); own.add(n)
lst.write_text("\n".join(sorted(own))); print("stand-ins:", len(own))
