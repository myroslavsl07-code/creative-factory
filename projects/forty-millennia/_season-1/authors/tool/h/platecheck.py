"""digits on plates, season line, hold_sec, bare on/off: python3 platecheck.py FILE"""
import re, sys, yaml
d = yaml.safe_load(open(sys.argv[1], encoding="utf-8")); out = []
def walk(v, i, k=""):
    if isinstance(v, dict):
        for a, b in v.items():
            if isinstance(a, bool): out.append(f"scene {i}: bare on/off in {k}")
            if a == "plates":
                for p in b or []:
                    for s in p.get("lines") or []:
                        if re.search(r"\d", str(s)) and not re.fullmatch(r"ДЕНЬ \d{1,3}", str(s)): out.append(f"scene {i}: digits on a plate «{s}»")
            if a == "season" and isinstance(b, dict):
                for s in b.get("lines") or []:
                    if s != s.upper(): out.append(f"scene {i}: season line «{s}»")
            walk(b, i, a)
    elif isinstance(v, list):
        for q in v: walk(q, i, k)
for i, s in enumerate(d["scenes"], 1): walk(s, i)
last = " ".join(str(s.get("text") or "") for s in d["scenes"][-2:]).lower()
print("plates:", out or "ok", "| hold_sec", d.get("hold_sec"), "| last words:", last[-90:], "| плашка:", any("ПРОДОЛЖЕНИЕ" in str(s) for s in d["scenes"][-2:]))
