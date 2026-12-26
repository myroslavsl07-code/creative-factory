"""addsfx.py NN JSON: {"scene": [[sound, at, level, dur|null, loop|null], ...]} -> first lines of the sfx of that scene in the pictures file"""
import re,sys,json
from pathlib import Path
p=Path(f"D:/creative-factory/creative-factory/projects/forty-millennia/stage2/pictures/s1e{sys.argv[1]}.yaml"); add={int(k):v for k,v in json.loads(sys.argv[2]).items()}
s=p.read_bytes().decode("utf-8"); nl="\r\n" if "\r\n" in s else "\n"; out=[]; n=0; done=set()
for l in s.replace("\r\n","\n").split("\n"):
    n+=bool(re.match(r"  - \w+:",l)); out.append(l)
    if re.fullmatch(r"    sfx:",l) and n in add and n not in done:
        ind=None
        for so,at,lv,du,lo in add[n]: out.append("      - "+json.dumps({k:v for k,v in dict(sound=so,at=at,level=lv,dur=du,loop=lo).items() if v is not None},ensure_ascii=False))
        done.add(n)
assert done==set(add),(done,set(add)); p.write_bytes(nl.join(out).encode("utf-8")); print("added",sorted(done))
