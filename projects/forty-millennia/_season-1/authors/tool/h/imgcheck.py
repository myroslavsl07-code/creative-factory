"""Pictures that the own code of an episode takes by itself: the factory loads only what the params name. imgcheck.py N ... -> names in the code, and the scenes whose params do not bring them"""
import json, re, sys
from pathlib import Path
import yaml
sys.path.insert(0, "/home/user/fac")
from factory import scenes as sc
S = Path("/home/user/season"); man = sc.manifest("stage2", [S / "scenes"])
for n in sys.argv[1:]:
    i = f"s1e{int(n):02d}"; js = S / f"scenes/eps/{i}.js"; y = S / f"ep/{i}.yaml"
    if not js.exists() or not y.exists(): print(i, "no code" if not js.exists() else "no yaml"); continue
    code = js.read_text(encoding="utf-8"); used = {a or b for a, b in re.findall(r"""["'`]([a-z][a-z0-9_]+)["'`]|\bIM\.([a-z][a-z0-9_]+)""", code)}
    used = sorted(u for u in used if u in man["img"] or u.removesuffix("_2x") in man["img"])
    dyn = len(re.findall(r"\bIM\[", code)); print(i, "names in the code:", used, "| IM[...] places:", dyn)
    for k, b in enumerate(yaml.safe_load(y.read_text(encoding="utf-8"))["scenes"], 1):
        have = set(sc.pictures(man, b["visual"]["params"], 3)); mine = {d for d in re.findall(r"k: (\w+)|'k': '(\w+)'", str(b["visual"]["params"])) for d in d if d}
        for u in used:
            # which of his own props / fx take this picture
            own = [m for m in mine if re.search(r"(PROPS|FX)\.%s = [^\n]*\b%s\b" % (m, u), code) or re.search(r"""add(Big|Item)\(["']%s["'][^\n]*\b%s\b""" % (m, u), code)]
            if own and u not in have: print("   scene", k, own, "takes", u, "which its params do not name")
