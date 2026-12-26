# Линтер самого завода на моих сценариях, в моей копии проекта (в репу ничего не пишется)
import sys, pathlib, shutil, yaml
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
REPO = pathlib.Path("D:/creative-factory/creative-factory"); HERE = pathlib.Path(__file__).parent; H = HERE / "linthome"
sys.path.insert(0, str(REPO))
pj = yaml.safe_load((REPO / "projects/forty-millennia/project.yaml").read_text(encoding="utf-8"))
for v in pathlib.Path("D:/creative-factory/_season-1/voices").glob("*.yaml"): pj["voice"]["speakers"].setdefault(v.stem, {})
pj["voice"]["speakers"].setdefault("double", dict(pj["voice"]["speakers"]["li_yao"]))   # голос за дверью = голос Ли Яо
(H / "project.yaml").write_text(yaml.dump(pj, allow_unicode=True, sort_keys=False), encoding="utf-8")
for v in (H / "assets/voices").glob("*.yaml"): (v.with_suffix(".wav")).touch()
from factory import storyboard
want = {int(a) for a in sys.argv[1:]}
for f in sorted((HERE / "out").glob("ep*.yaml")):
    n = int(f.stem[2:])
    if want and n not in want: continue
    d = H / "episodes" / f.stem; d.mkdir(parents=True, exist_ok=True); shutil.copy(f, d / "storyboard.yaml")
    sb = storyboard.load(d / "storyboard.yaml"); v = storyboard.to_variant(sb); r = storyboard.lint(v, sb)
    print(f.stem, "ok" if r["ok"] else "ОШИБКИ", f"оценка завода {r['est_duration_sec']} с")
    for x in r["issues"]: print("   !!", x)
    for x in r["warnings"]: print("   ?", x[:230])
