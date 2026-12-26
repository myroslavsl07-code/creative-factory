"""sfx_of.py NN...: sounds without a file; scenes with place, time and sounds"""
import yaml,json,sys
from pathlib import Path
P=Path("D:/creative-factory/creative-factory/projects/forty-millennia"); have={json.loads(f.read_text(encoding="utf-8")).get("sound") for f in (P/"assets/sfx").glob("*.json")}
for n in sys.argv[1:]:
    E=P/f"episodes/s1e{n}"; y=yaml.safe_load((E/"storyboard.yaml").read_text(encoding="utf-8")); T=json.loads((E/"voice/timeline.json").read_text(encoding="utf-8"))["beats"]
    print("==",n,"cover",y["season"].get("cover_scene"),"missing",sorted({e["sound"] for s in y["scenes"] for e in s.get("sfx") or []}-have))
    for i,(s,b) in enumerate(zip(y["scenes"],T),1):
        p=(s.get("visual") or {}).get("params",{}); print(i,round(b["start"],2),round(b["end"],2),p.get("place"),"|",s.get("text"),"|",[(e["sound"][:30],e.get("at",0),e.get("level"),e.get("dur"),e.get("loop")) for e in s.get("sfx") or []])
