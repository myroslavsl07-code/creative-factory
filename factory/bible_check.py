"""Сверка раскадровки с библией сериала: что проверяется без глаз.

Библия проекта (`projects/<slug>/bible.md`) пишет серию таблицей
`| № | Локация | В кадре | Кто | Голос | На экране |`. Сверка по каждой строке:
- число сцен совпадает;
- голос сцены (`text`) дословно равен колонке «Голос» (пробелы и вид кавычек не считаются);
- каждая надпись «…» из колонки «На экране» есть в params этой сцены (иначе её никто не проверит);
- если говорит не рассказчик, в params есть плашка с именем говорящего.
Колонку «В кадре» сверяет глаз по листу раскадровки: она печатается рядом для этого.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import project
from .common import load_yaml

# a tag or a chat author in params counts: Russian name, the chat name, or the param key used for it
NAMES = {"ТЫ": ["ты", "you", "me", "mine", "self", "own"], "ЗИНА": ["зина", "zina", "зинаида"],
         "ВИКА": ["вика", "vika"], "ЭДИК": ["эдик", "edik", "эдуард"], "ГЕННАДИЙ": ["геннадий", "gena", "gennady"],
         "ПЁТР ИЛЬИЧ": ["петр", "petr"], "СОСЕДИ": ["соседи", "neighbours", "neighbors"]}


def _norm(s: str) -> str:
    s = s.replace("ё", "е").replace("Ё", "Е").replace("«", '"').replace("»", '"').replace("—", "-").replace("–", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def _strings(obj) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [s for k, v in obj.items() for s in [str(k), *_strings(v)]]
    if isinstance(obj, list):
        return [s for v in obj for s in _strings(v)]
    return [str(obj)] if obj is not None else []


def bible_table(bible: Path, episode: int) -> list[dict]:
    text = bible.read_text(encoding="utf-8")
    m = re.search(rf"^## Серия {episode}\..*?$(.*?)(?=^## )", text + "\n## ", re.S | re.M)
    if not m:
        raise ValueError(f"{bible}: no section «## Серия {episode}.»")
    rows = []
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and cells[0].isdigit():
            rows.append(dict(zip(("n", "where", "frame", "who", "voice", "screen"), cells)))
    return rows


def check(storyboard: Path | str, episode: int) -> dict:
    storyboard = Path(storyboard)
    pdir = project.for_path(storyboard)
    rows = bible_table(pdir / "bible.md", episode)
    scenes = load_yaml(storyboard)["scenes"]
    from . import cast
    names = {**NAMES, **cast.bible_names(pdir)}   # the project's cast.yaml, when it has one
    issues, notes = [], []
    if len(rows) != len(scenes):
        issues.append(f"сцен в раскадровке {len(scenes)}, в библии {len(rows)}")
    for i, (row, sc) in enumerate(zip(rows, scenes), 1):
        params = " | ".join(_norm(s) for s in _strings((sc.get("visual") or {}).get("params", {})))
        voice = row["voice"]
        if "Версия 1" not in voice and _norm(sc.get("text", "")) != _norm(voice):
            issues.append(f"сц.{i} голос: «{sc.get('text', '').strip()}» ≠ библия «{voice}»")
        for label in re.findall(r"«([^»]+)»", row["screen"]):
            if _norm(label) not in params:
                issues.append(f"сц.{i} на экране: «{label}» нет в params")
        who = row["who"].split(",")[0].strip().upper()
        if who not in ("РАССКАЗЧИК", "") and who in names:
            tokens = set(re.findall(r"\w+", params))
            if not tokens & set(names[who]):
                issues.append(f"сц.{i} говорит {row['who']}: в params нет плашки с именем")
        notes.append(f"сц.{i} [{row['where']}] {row['frame']}")
    return {"ok": not issues, "issues": issues, "frames": notes, "scenes": len(scenes), "bible_scenes": len(rows)}
