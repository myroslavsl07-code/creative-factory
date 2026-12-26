# Мой текстовый формат серии -> раскадровка завода epNN.yaml + текст для критика + свои проверки
import re, sys, pathlib, yaml
sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).parent
SRC, VIEW, OUT, READY = HERE / "src", HERE / "view", HERE / "out", pathlib.Path("D:/creative-factory/_season-1")
APPROVED = {int(x) for x in (HERE / "approved.txt").read_text().split()} if (HERE / "approved.txt").exists() else set()   # только эти серии уходят на сборку
SFX = {
 "HIT": "single deep dramatic hit, low boom", "GHOST": "ghost appears, hollow airy whoosh", "PAGE": "a page of memory turns, soft magic whoosh",
 "SWARM": "swarm of paper wings fluttering, tiny chimes", "SWARM_NEAR": "wings flutter very close, angry swarm", "HEART": "heartbeat, twice, very close",
 "TURN": "quick turn on wet ground, three steps", "GAUGE": "power counter runs and an error buzz", "STOOL": "wooden stool bonk, comic",
 "GUST": "angry gust with a deep thump", "EPIC": "epic war drum, gong and a low choir", "BLADE": "great sword raised, blade rings",
 "THUNDER": "close lightning strike, sharp thunder crack", "SHIMMER": "glowing hands magic shimmer, rising sparkles", "HOPE": "bright hopeful chord swell",
 "DROP": "dark whoosh and a heavy drop", "CHARGE": "energy charges in the wrist, rising hum", "FIST": "knuckles crack, electric snap of a fist",
 "ARCS": "electric arcs crackle around a fist", "DRAG": "shoes drag over wet stones, faster and faster", "PILLAR": "fist breaks a stone pillar, heavy blast, rubble",
 "RUBBLE": "rocks and rubble avalanche, falling stones", "DUST": "last small stones fall, dust settles", "SWELL": "deep calm low swell, held breath",
 "TENSION": "tension rises and breaks off", "SLAP": "heavy comic slap punch hit", "MUSICBOX": "soft music box melody, old memory",
 "COLD": "cold breath behind the ear, ice creaks", "SUCK": "light is sucked into the chest, one deep heartbeat", "GLASS": "huge hit turns into ringing glass and light",
 "TRAIN": "dragon train rushes closer, rails hum, the roar grows", "HORN": "train horn blast close, a dragon roar", "CHIME": "crystal chime glissando, magic writing in the air",
 "LAUGH": "boys laugh mockingly, far echo of memory", "BOOM": "distant heavy explosion, dull boom", "BLAST": "chain of heavy explosions rolling, debris falling",
 "HOLO": "hologram power up, rising electronic tone", "HUM": "hologram electronic hum, soft and steady", "BUZZ": "small electronic watch buzzing vibration",
 "METAL": "metal pieces falling and clattering on the ground", "SWORDFLY": "sword wings fluttering, soft whoosh", "CRACK": "glass and metal cracking, sharp crack",
 "STEPS": "footsteps on gravel, walking fast", "FINGER": "a finger turns to black stone, dull thud and a thin glass ring", "WHITEN": "black stone turns back to skin, reversed glass ring",
 "TICK": "clock ticking, tense, close", "KNOCK": "two slow knocks on an iron door, long echo", "CROWD": "arena crowd roars",
}
TOP = lambda n: (None if n == 1 else "В нём живёт мертвец. За помощь забирает по куску тела" if n <= 18 else "Он думает, что мертвец погиб" if n <= 21 else
                 "Мертвец переселился к его врагу" if n <= 27 else "Мертвец забыл его. И хочет его тело" if n <= 32 else "Сделка закрыта. Но кто за дверью?")
SPEAKERS = set("narrator li_yao master helian gang wei_te sun_biao clown ding zheng se director anchor father old_man headmistress guide child veteran thug double".split())
NAMES = dict(narrator="Рассказчик", li_yao="Ли Яо", master="Мертвец", helian="Хэлиан", gang="Парень", wei_te="Вэй Те", sun_biao="Сунь Бяо", clown="Клоун", ding="Дин Линдан", zheng="Чжэн",
             se="Профессор Се", director="Директор", anchor="Ведущий", father="Отец Хэлиана", old_man="Старый мастер", headmistress="Директриса", guide="Гид", child="Ребёнок", veteran="Старик", thug="Громила", double="Голос за железной дверью")
V = "аеёиоуыэюя"
syl = lambda s: sum(ch in V for ch in s.lower())
LAST = re.compile(r"следующ\w* сери|продолжение следует", re.I)
def dur(text, first=False):
    t = text.strip(); inner = len(re.findall(r"[.!?…,—:;]+", t[:-1].rstrip(".!?…"))) if len(t) > 1 else 0
    return max(0.9, 1.04 + 0.139 * syl(t) - 0.097 * inner)
def at_of(s):
    s = s.strip()
    if not s: return None
    if re.fullmatch(r"-?\d+(\.\d+)?", s): return float(s)
    m = re.fullmatch(r"(.+?)(>)?([+-]\d+(?:\.\d+)?)?", s); w = {"word": m[1]}
    if m[2]: w["edge"] = "end"
    if m[3]: w["shift"] = float(m[3])
    return w
def parse(path):
    meta, scenes, place, cur = {}, [], None, None
    for ln, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("//"): continue
        if line.startswith("# "): place = line[2:].strip(); cur = None; continue
        m = re.match(r"([a-z_]+)(?:\s+([+-]?\d+(?:\.\d+)?|whisper|quiet|loud))?\s+\|\s+(.+)$", line)
        if m and m[1] in SPEAKERS:
            cur = {"place": place, "speaker": m[1], "level": m[2], "text": m[3].strip(), "sfx": []}; scenes.append(cur); continue
        if cur is None:
            m = re.match(r"([a-z]+):\s*(.*)$", line)
            if not m: raise SystemExit(f"{path.name}:{ln}: не понял строку: {line}")
            meta[m[1]] = m[2]; continue
        if line == "T": cur["talk"] = True; continue
        if line == "*cover": meta["cover"] = len(scenes); continue
        k, _, rest = line.partition(" "); rest = rest.strip()
        if k == "d": cur["direct"] = rest
        elif k == "l": cur["look"] = (cur.get("look", "") + " " + rest).strip()
        elif k == "p": cur["pause"] = float(rest)
        elif k == "C": cur["cuts"] = int(rest)
        elif k == "shot": cur["shot"] = rest
        elif k == "v": cur["voice_text"] = rest
        elif k == "w": who, _, t = rest.partition(":"); cur.setdefault("says", []).append({"speaker": who.strip(), "text": t.strip()})
        elif k == "s":
            f = [x.strip() for x in rest.split("|")] + ["", "", ""]
            x = {"sound": SFX.get(f[0], f[0])}
            a = at_of(f[1])
            if a is not None: x["at"] = a
            if f[2]: x["level"] = float(f[2])
            for fl in f[3].split():
                if fl == "stop": x["music_stop"] = True
                elif fl == "loop": x["loop"] = True
                elif fl.startswith("dur="): x["dur"] = float(fl[4:])
            cur["sfx"].append(x)
        else: raise SystemExit(f"{path.name}:{ln}: не понял строку: {line}")
    return meta, scenes
norm = lambda w: re.sub(r"[^\wё-]", "", w.lower())
def check(n, meta, sc):
    err, warn, t = [], [], 0.0; run, prev = 0, None
    for i, s in enumerate(sc, 1):
        tx = s["text"]; words = [w for w in tx.split() if any(c.isalnum() for c in w)]
        d = dur(tx) + (s.get("pause") or 0) + 0.32; s["t0"], s["t1"] = t, t + d; t += d
        if not s.get("direct"): err.append(f"{i}: нет voice_direct")
        if not s.get("look"): err.append(f"{i}: нет look")
        if len(words) > 10: warn.append(f"{i}: {len(words)} слов: {tx}")
        if d / (1 + s.get("cuts", 0)) > 4.6: warn.append(f"{i}: план {d:.1f} с без смены")
        if re.search(r"[A-Za-z]", tx): err.append(f"{i}: латиница в реплике")
        if re.search(r"\d", tx): err.append(f"{i}: цифры в реплике, пиши словами")
        if re.search(r"золот|жёлт|желт", (tx + " " + s.get("look", "")).lower()): err.append(f"{i}: золотой или жёлтый")
        ws = {norm(w) for w in tx.split()}
        for x in s["sfx"]:
            a = x.get("at")
            if isinstance(a, dict) and norm(a["word"]) not in ws: err.append(f"{i}: звук привязан к слову «{a['word']}», его нет в реплике «{tx}»")
        for w in s.get("says", []):
            if w["text"] not in tx: err.append(f"{i}: says «{w['text']}» нет в реплике")
        if s.get("talk"):
            run = run + 1 if prev == s["place"] else 1; prev = s["place"]
            if run > 2: err.append(f"{i}: третий разговорный план подряд в {s['place']}")
        else: run, prev = 0, None
    if sc[0]["t1"] > 3.9: warn.append(f"хук {sc[0]['t1']:.1f} с")
    if n < 35 and not LAST.search(sc[-1]["text"]): err.append("последняя сцена не закрывает серию")
    if len({s["place"] for s in sc}) < 3: warn.append(f"мест только {len({s['place'] for s in sc})}")
    if not any("Ли Яо" in s["text"] or "Яо" in s["text"] for s in sc): warn.append("имя Ли Яо не звучит")
    if not any(x.get("music_stop") for s in sc for x in s["sfx"]): err.append("нет music_stop перед концовкой")
    if not meta.get("cover"): err.append("нет обложки (*cover)")
    if t + 1.2 > 76 or t < 40: warn.append(f"длина {t + 1.2:.0f} с")
    return err, warn, t + 1.2
def story(n, meta, sc):
    out = {"id": f"ep{n:02d}", "title": meta["title"], "goal": "", "hook_title": False, "hold_sec": 1.2, "hero_name": "Ли Яо"}
    if n == 35: out["last_episode"] = True
    out["facts"] = [x.strip() for x in meta.get("facts", "").split(",") if x.strip()]
    out["season"] = {"day": meta.get("day", ""), "top_line": meta.get("top") or TOP(n) or "", "corner": meta.get("icon", ""), "cover_scene": meta["cover"], "new_art": [x.strip() for x in meta.get("new", "").split(";") if x.strip()],
                     "caption": meta.get("caption", ""), "est_sec": round(sc[-1]["t1"] + 1.2)}
    if meta.get("note"): out["season"]["note"] = meta["note"]
    rows = []
    for s in sc:
        r = {"kind": "screen", "place": s["place"]}
        if s["speaker"] != "narrator": r["speaker"] = s["speaker"]
        r["text"] = s["text"]
        if s.get("voice_text"): r["voice_text"] = s["voice_text"]
        if s.get("says"): r["says"] = s["says"]
        r["voice_direct"] = s["direct"]
        if s.get("level"): r["voice_level"] = float(s["level"]) if re.fullmatch(r"[+-]?\d+(\.\d+)?", s["level"]) else s["level"]
        if s.get("pause"): r["pause_after"] = s["pause"]
        if s.get("cuts"): r["cuts"] = s["cuts"]
        if s.get("talk"): r["talk"] = True
        r["look"] = s["look"]
        if s["sfx"]: r["sfx"] = s["sfx"]
        r["visual"] = {"template": "kino", **({"shot": s["shot"]} if s.get("shot") else {}), "params": {}}
        rows.append(r)
    out["scenes"] = rows
    return out
CLEAN = lambda s: re.sub(r'\s{2,}', ' ', re.sub(r'\([^()]*(?:[Гг]отов)[^()]*\)', '', s).replace(', главный кадр', '').replace('главный кадр, ', '')).strip()
def HEAR(s, NM=NAMES):
    parts, rest = [], s["text"]
    for w in s.get("says", []):
        a, b = rest.split(w["text"], 1)
        if a.strip(): parts.append((s["speaker"], a.strip()))
        parts.append((w["speaker"], w["text"])); rest = b
    if rest.strip(): parts.append((s["speaker"], rest.strip()))
    return " ".join("%s: «%s»" % (NM[k], v.replace("«", "„").replace("»", "“")) for k, v in parts)
def view(n, meta, sc):
    NM = {**NAMES, **dict(tuple(y.strip() for y in x.split("=")) for x in meta.get("names", "").split(";") if "=" in x)}
    L = [f"СЕРИЯ {n}. «{meta['title']}»", "Внизу кадра субтитры каждой реплики, у мертвеца они голубые, у голоса за железной дверью серые, у остальных белые."]
    if meta.get('top') or TOP(n): L.append(f"Мелкая строка сверху весь ролик: «{meta.get('top') or TOP(n)}». Значок в углу: {meta.get('icon', '')}.")
    for i, s in enumerate(sc, 1):
        L.append(f"\n[{s['t0']:.1f}–{s['t1']:.1f} с] сцена {i}, место: {s['place']}\n  ВИДНО: {CLEAN(s['look'])}\n  СЛЫШНО: {HEAR(s, NM)}" + (f" (потом {s['pause']:g} с без слов)" if (s.get("pause") or 0) >= 0.5 else ""))
        snd = [x["sound"] for x in s["sfx"]]
        if snd: L.append("  ЗВУКИ: " + "; ".join(snd))
    return "\n".join(L) + "\n"
if __name__ == "__main__":
    want = {int(a) for a in sys.argv[1:] if a.isdigit()}
    bad = 0
    for f in sorted(SRC.glob("ep*.txt")):
        n = int(f.stem[2:])
        if want and n not in want: continue
        meta, sc = parse(f); err, warn, total = check(n, meta, sc)
        talk = sum(1 for s in sc if s.get("talk"))
        print(f"ep{n:02d} «{meta['title']}»: {len(sc)} сцен, {total:.0f} с, разговорных {talk}, мест {len({s['place'] for s in sc})}" + ("" if not err else "  ОШИБКИ"))
        for e in err: print("   !!", e)
        for w in warn: print("   ?", w)
        bad += len(err)
        (VIEW / f"ep{n:02d}.txt").write_text(view(n, meta, sc), encoding="utf-8")
        if not err:
            OUT.mkdir(exist_ok=True)
            dirs = [OUT] + ([READY] if n in APPROVED else [])
            head = f"# Серия {n} «{meta['title']}». Сценарий из треда «Написать сценарии первого сезона». Картинку (visual.params) заполняет сборка, что в кадре: look.\n"
            for d in dirs: (d / f"ep{n:02d}.yaml").write_text(head + yaml.dump(story(n, meta, sc), allow_unicode=True, sort_keys=False, width=150), encoding="utf-8")
    print("ошибок:", bad)
