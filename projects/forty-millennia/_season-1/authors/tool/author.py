"""s2 new 8      -> ep/s1e08.yaml: the lines, the sounds and the `look` of the script; the pictures are yours
s2 same 8     -> are the lines still those of the script?
s2 give 8     -> check, same, film sheets, and everything goes to the shared folder out/s1e08/"""
import json, re, shutil, subprocess, sys
from pathlib import Path
import yaml
S = Path("/home/user/season"); OUT = Path("/mnt/project-files/season-1/authors/out"); KEEP = ("speaker", "pause_after", "pause_before", "cuts", "kind", "place")
cmd, n = sys.argv[1], int(re.sub(r"\D", "", sys.argv[2].replace("s1e", ""))); ID = f"s1e{n:02d}"; EP = S / f"ep/{ID}.yaml"; SRC = S / f"script/scripts/ep{n:02d}.yaml"; script = yaml.safe_load(SRC.read_text(encoding="utf-8"))
def one(v): return json.dumps(v, ensure_ascii=False)
def flow(v): return yaml.safe_dump(v, allow_unicode=True, default_flow_style=True, width=10 ** 6, sort_keys=False).strip().removesuffix("...").strip()
def tool(*a, quiet=False):
    r = subprocess.run([sys.executable, "-m", "factory.stage2", *map(str, a)], capture_output=True, text=True, encoding="utf-8")
    if not quiet or r.returncode: print((r.stdout + r.stderr).strip())
    return r
def new():
    if EP.exists(): sys.exit(f"{EP} is already there")
    L = [f"# {ID} «{script['title']}». season of the script: " + flow(script.get("season") or {}), f"id: {ID}", f"title: {one(script['title'])}", "hold_sec: 1.6", "scenes:"]
    for i, b in enumerate(script["scenes"], 1):
        look = re.sub(r"\s+", " ", str(b.get("look") or "")).strip()
        L += [f"  # {i}. LOOK: {look}", f"  - text: {one(b.get('text') or '')}"]
        L += [f"    {k}: {flow(b[k])}" for k in KEEP if b.get(k) not in (None, "")]
        L += ["    visual:", "      template: stage2", f"      shot: s{i}", "      params:", f"        place: {b.get('place') or 'room'}", "        cam: wide", "        cast: []"]
        if b.get("sfx"): L += ["    sfx:"] + [f"      - {flow(q)}" for q in b["sfx"]]
    EP.write_text("\n".join(L) + "\n", encoding="utf-8"); print(EP, len(script["scenes"]), "scenes; `place` is the script's word: the names of the engine are in PLACES.md")
def same():
    a = [(b.get("text") or "", b.get("speaker") or "narrator") for b in script["scenes"]]; b = [(q.get("text") or "", q.get("speaker") or "narrator") for q in yaml.safe_load(EP.read_text(encoding="utf-8"))["scenes"]]
    bad = [i + 1 for i in range(max(len(a), len(b))) if i >= len(a) or i >= len(b) or a[i] != b[i]]
    print("the lines are those of the script" if not bad else f"NOT the script in scenes {bad}"); return not bad
def give():
    if not same(): sys.exit(1)
    r = tool("check", EP)
    if r.returncode: sys.exit(1)
    d = OUT / ID; d.mkdir(parents=True, exist_ok=True); k = len(script["scenes"]); step = 6; film = []
    for j, a in enumerate(range(1, k + 1, step), 1):
        f = S / f"out/{ID}_film_{j}.jpg"; f.parent.mkdir(exist_ok=True); tool("sheet", EP, f, "--scenes", f"{a}-{min(k, a + step - 1)}", "--every", "0.5", "--cap", "--cw", "200", "--cols", "8", quiet=True); film.append(f)
    for f in [*film, EP, S / f"scenes/eps/{ID}.js", S / f"ep/{ID}.critic.md", S / f"ep/{ID}.notes.md"]:
        if f.exists(): shutil.copyfile(f, d / f.name.replace(f"{ID}_film", "film"))
        elif f.suffix == ".md": print("missing:", f.name)
    print("given:", d, sorted(q.name for q in d.iterdir()))
{"new": new, "same": same, "give": give}[cmd]()
