"""Files for the PC as plain JSON: {"files": {path from the factory root: text or base64}, "base64": true|false}. bg_N.json = pictures, atlas_N.json = sheets for the authors, code.json = engine, tools, guide, episodes."""
import base64, hashlib, json, sys
from pathlib import Path
S = Path("/home/user/season"); OUT = Path("/home/user/ship"); P = "projects/forty-millennia"; what = sys.argv[1:] or ["bg", "atlas", "code"]; PART = 3_900_000
own = set((S / "scenes/bg/_cloud_only.txt").read_text().split()); pc = {"bridge", "bridge_em", "bridge_fg", "cl_far", "scrap", "sky_dusk"}
idx = json.loads((OUT / "index.json").read_text()) if (OUT / "index.json").exists() else {"packs": {}}
def pack(name, files, b64):
    for f in OUT.glob(f"{name}_*.json"): f.unlink()
    parts, cur, size = [], {}, 0
    for src, dst in files:
        v = base64.b64encode(src.read_bytes()).decode() if b64 else src.read_text(encoding="utf-8")
        if b64 and size + len(v) > PART: parts.append(cur); cur, size = {}, 0
        cur[dst] = v; size += len(v)
    parts.append(cur); L = []
    for i, p in enumerate(parts):
        f = OUT / (f"{name}_{i + 1}.json" if b64 else f"{name}.json"); f.write_text(json.dumps({"base64": b64, "files": p}, ensure_ascii=False)); L.append({"file": f.name, "files": len(p), "bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
    idx["packs"][name] = L
if "bg" in what: pack("bg", [(f, f"{P}/scenes/bg/{f.name}") for f in sorted((S / "scenes/bg").glob("*.webp")) if f.stem not in own and f.stem not in pc and not f.stem.endswith("_c")], True)
if "atlas" in what: pack("atlas", [(f, f"{P}/stage2/atlas/{f.relative_to(S / 'atlas')}") for f in sorted((S / "atlas").rglob("*")) if f.is_file()], True)
if "code" in what:
    js = "_hand2 _arm2 _hair2 _rig2 _sim2 _moves _pl_a _pl_b _pl_c _fx7 _fx8 _fx9 _heroes _he_a _he_b _stage2".split(); L = [(S / f"scenes/{n}.js", f"{P}/scenes/{n}.js") for n in js] + [(S / "scenes/stage2.html", f"{P}/scenes/stage2.html"), (S / "scenes/stage2.images.json", f"{P}/scenes/stage2.images.json"), (S / "py/stage2.py", "factory/stage2.py")]
    G = S / "guide"; L += [(f, f"{P}/stage2/{f.relative_to(G)}") for f in sorted(G.rglob("*")) if f.is_file()] if G.exists() else []
    L += [(f, f"{P}/stage2/pictures/{f.name}") for f in sorted((S / "ep").glob("*")) if f.suffix in (".yaml", ".js")] + [(f, f"{P}/scenes/eps/{f.name}") for f in sorted((S / "scenes/eps").glob("*.js"))]; pack("code", L, False)
(OUT / "index.json").write_text(json.dumps(idx, indent=1))
(OUT / "index.html").write_text("""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Движок сезона 1</title><meta name="claude:search" content="Служебная страница: файлы движка сцен, картинки мест и инструкция сборщика для первого сезона. Рядом лежат части в формате JSON, список частей в index.json."><meta name="viewport" content="width=device-width"><style>body{font:16px/1.55 system-ui;max-width:640px;margin:48px auto;padding:0 16px;background:#0b1030;color:#e6eeff}</style></head><body><h1>Движок сезона 1</h1><p>Файлы для компа: картинки мест, герои, движок сцен, листы поз и инструкция сборщика. Они лежат рядом частями в формате JSON, список частей в index.json.</p></body></html>""", encoding="utf-8")
for k, v in idx["packs"].items(): print(k, [(q["file"], q["files"], q["bytes"]) for q in v])
