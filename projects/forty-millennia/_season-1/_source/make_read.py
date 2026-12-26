# читаемый текст всех сценариев одним файлом: что видно, кто что говорит
import re, pathlib, sys
import build as B
PL={"rails":"рельсы","bridge":"под мостом","bridge_hit":"под мостом, вмятина-ладонь","dump":"свалка","school":"двор старой школы","godfall":"поле мечей","palm":"ладонь","room":"комната Ли Яо","street":"улица","restaurant":"ресторан","gym":"спортзал","ring":"подпольный ринг","corridor":"коридор в голове","corridor_h":"коридор в голове Хэлиана","heart_room":"комната «Сердце»","mountain":"гора, экскурсия","machine":"машина, сорок тысяч лет назад","backyard":"тупик за школой","warehouse":"склад","school_hall":"коридор школы","canteen":"столовая","stairs":"лестница школы","airship":"корабль университетов","island_sky":"небо над островом","lagoon":"берег лагуны","forge":"лавка в джунглях","hill":"холм со штабом","jungle_night":"джунгли ночью","tent":"палатка на спине зверя","cave":"пещера","glade":"поляна","ward":"больница","train":"вагон","office":"кабинет директора","gate":"ворота школы","locker":"раздевалка","mansion":"дом Хэлиана","mansion_gate":"ворота особняка","shuttle":"шаттл","sky_city":"небо над городом","worst_yard":"худшая школа","heavy_hall":"тяжёлый зал","silver_lab":"лаборатория","roof":"крыша","exam":"экзаменационный зал","square":"площадь","boiler":"котельная"}
RD=lambda s: B.CLEAN(s).replace("Деталь, готовая ладонь (кадр 23).","Деталь, ладонь.").replace("что в сценах 1–2","что в самом начале")
out=["# Сценарии первого сезона, 35 серий","","Под каждой репликой написано, что в этот момент видно. Время считано по темпу голоса первой серии.",""]
tot=0
for f in sorted(B.SRC.glob("ep*.txt")):
    n=int(f.stem[2:]); meta,sc=B.parse(f); err,warn,total=B.check(n,meta,sc); tot+=total
    NM={**B.NAMES,**dict(tuple(y.strip() for y in x.split("=")) for x in meta.get("names","").split(";") if "=" in x)}
    out+=[f"## {n}. {meta['title']}","",f"*{int(total//60)}:{int(total%60):02d}. Подпись к ролику: «{meta['caption']}»*",""]
    prev=None
    for s in sc:
        if s["place"]!=prev:
            if s["place"] not in PL: raise SystemExit("нет имени места "+s["place"])
            out+=[f"**[{PL[s['place']]}]**",""]; prev=s["place"]
        look=RD(s["look"])
        out+=[re.sub(r"^([^:]+): ",r"**\1:** ",B.HEAR(s,NM)),f"  \n{look}",""]
txt="\n".join(out).replace("\n  \n","  \n")
p=pathlib.Path("season-1-scripts.md"); p.write_text(txt,encoding="utf-8")
print(len(txt),"знаков, всего минут",round(tot/60,1))
