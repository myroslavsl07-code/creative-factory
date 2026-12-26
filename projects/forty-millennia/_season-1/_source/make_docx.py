# сценарии для чтения: четыре файла Word (по частям сезона), каждый станет вкладкой документа
import re, pathlib
from docx import Document
import build as B, make_read as M
PARTS=[(1,8),(9,18),(19,26),(27,35)]
OUT=pathlib.Path("readdoc"); OUT.mkdir(exist_ok=True)
def plural(n,a,b,c): return a if n%10==1 and n%100!=11 else b if 2<=n%10<=4 and not 12<=n%100<=14 else c
def length(t):
    m,s=int(t//60),int(t%60)
    return f"{m} {plural(m,'минута','минуты','минут')}"+(f" {s} {plural(s,'секунда','секунды','секунд')}" if s else "")
tot=0
for a,b in PARTS:
    d=Document(); d.add_heading(f"Сценарии серий {a}–{b}",1)
    d.add_paragraph("Жирным написано, кто что говорит, обычным под ним, что в этот момент видно. Если прочитать только жирное, получится вся серия на слух. Время посчитано по темпу голоса первой серии, в готовом видео оно сдвинется на пару секунд.")
    for n in range(a,b+1):
        meta,sc=B.parse(B.SRC/f"ep{n:02d}.txt"); err,warn,total=B.check(n,meta,sc); assert not err,(n,err); tot+=total
        NM={**B.NAMES,**dict(tuple(y.strip() for y in x.split("=")) for x in meta.get("names","").split(";") if "=" in x)}
        d.add_heading(f"{n}. {meta['title']}",2)
        d.add_paragraph().add_run(f"{length(total)}. Подпись к ролику: «{meta['caption']}»").italic=True
        prev=None
        for s in sc:
            if s["place"]!=prev:
                prev=s["place"]; nm=M.PL[prev]; d.add_paragraph().add_run("Место: "+nm).italic=True
            d.add_paragraph().add_run(B.HEAR(s,NM)).bold=True
            d.add_paragraph(M.RD(s["look"]))
    p=OUT/f"scripts-{a:02d}-{b:02d}.docx"; d.save(p); print(p,p.stat().st_size//1024,"КБ",len(d.paragraphs),"абзацев")
print("всего минут",round(tot/60,1))
