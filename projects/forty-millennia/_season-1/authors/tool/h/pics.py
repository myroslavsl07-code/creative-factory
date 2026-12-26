"""Finished episodes for the PC: pics.py N 2 3 12 -> ship/pictures_N.json (pictures and own code, from the shared folder out/); pics.py bg NAME.. -> ship/bg_extra.json"""
import base64, json, sys
from pathlib import Path
O = Path("/mnt/project-files/season-1/authors/out"); S = Path("/home/user/ship"); P = "projects/forty-millennia"; F = {}
if sys.argv[1] == "bg":
    for n in sys.argv[2:]:
        for f in sorted(Path("/home/user/season/scenes/bg").glob(n + "*.webp")): F[f"{P}/scenes/bg/{f.name}"] = base64.b64encode(f.read_bytes()).decode()
    o = S / "bg_extra.json"; o.write_text(json.dumps({"base64": True, "files": F}))
else:
    for e in sys.argv[2:]:
        i = f"s1e{int(e):02d}"; F[f"{P}/stage2/pictures/{i}.yaml"] = (O / i / f"{i}.yaml").read_text(encoding="utf-8")
        if (O / i / f"{i}.js").exists(): F[f"{P}/scenes/eps/{i}.js"] = (O / i / f"{i}.js").read_text(encoding="utf-8")
    o = S / f"pictures_{sys.argv[1]}.json"; o.write_text(json.dumps({"base64": False, "files": F}, ensure_ascii=False), encoding="utf-8")
print(o, o.stat().st_size, list(F))
