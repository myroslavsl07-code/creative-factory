"""promo-check: the posting package of an episode (`EP/promo.md`, written by /promo) vs hard limits.

The copy is written by Claude; everything that can be counted is checked here, so a caption that is
cut off under «ещё», a 6th hashtag, a number that is not in the storyboard's `facts`, or a missing
series hashtag never reaches the user. promo.md format:

    ## tiktok | shorts | reels        one section per platform
    ### caption / title / description / hashtags / cover / pinned_comment / credit (author + link of a source)
    <text>
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from . import project, script
from .common import library

# Platform limits. Counted from what the viewer sees: the first line before «ещё/more» is what sells.
LIMITS = {
    "tiktok": {"fields": ["caption", "hashtags", "cover", "pinned_comment"],
               "caption": 2200, "first_line": 90, "tags": (3, 6)},
    "shorts": {"fields": ["title", "description", "hashtags"],
               "title": 100, "description": 5000, "first_line": 100, "tags": (2, 5)},
    "reels": {"fields": ["caption", "hashtags", "cover"],
              "caption": 2200, "first_line": 125, "tags": (3, 5)},
}
COVER_MAX_CHARS, COVER_MAX_WORDS, PIN_MAX = 32, 6, 150
CREDIT_MAX = 300
TAG_RX = re.compile(r"^#[0-9A-Za-zА-Яа-яЁёІіЇїЄєҐґ_]+$")


def parse(text: str) -> dict:
    out, plat, field = {}, None, None
    for line in text.splitlines():
        m2, m3 = re.match(r"^##\s+(.+?)\s*$", line), re.match(r"^###\s+(\w+)\s*$", line)
        if m2 and not m3:                 # any «## ...» ends the previous section; only platform names are kept
            name = m2.group(1).strip().lower()
            plat, field = (name, None) if re.fullmatch(r"\w+", name) and name in LIMITS else (None, None)
            if plat:
                out.setdefault(plat, {})
        elif m3 and plat:
            field = m3.group(1).lower()
            out[plat][field] = ""
        elif plat and field:
            out[plat][field] += line + "\n"
    return {p: {f: v.strip() for f, v in fs.items()} for p, fs in out.items()}


def _cyr_share(s: str) -> float:
    letters = [c for c in s if c.isalpha()]
    return sum("а" <= c.lower() <= "я" or c.lower() in "ёіїєґ" for c in letters) / max(1, len(letters))


def check(promo_path: str | Path, storyboard_path: str | Path) -> dict:
    promo_path, sb_path = Path(promo_path), Path(storyboard_path)
    data = parse(promo_path.read_text(encoding="utf-8-sig"))
    sb = yaml.safe_load(sb_path.read_text(encoding="utf-8-sig"))
    pdir = sb_path.resolve().parents[2]                       # projects/<slug>/episodes/<id>/storyboard.yaml
    proj = project.load(pdir) if (pdir / "project.yaml").exists() else {}
    lang = proj.get("language", "uk")
    series_tag = ((proj.get("promo") or {}).get("series_tag") or "").strip()
    platforms = [p.lower() for p in (proj.get("platforms") or ["tiktok"])]
    known = script._numbers_in_brief({"facts": sb.get("facts", [])})
    forbidden = (library("rules").get("forbidden_phrases") or []) + ((proj.get("rules") or {}).get("forbidden_phrases") or [])
    issues = []
    for p in platforms:
        if p not in data:
            issues.append(f"нет раздела «## {p}» (платформа из project.yaml)")
    for plat, fields in data.items():
        lim = LIMITS.get(plat)
        if not lim:
            issues.append(f"{plat}: неизвестная платформа (есть: {', '.join(LIMITS)})")
            continue
        for f in lim["fields"]:
            if not fields.get(f):
                issues.append(f"{plat}: пустое поле «{f}»")
        main = fields.get("caption") if "caption" in lim["fields"] else fields.get("title", "")
        if main:
            first = main.splitlines()[0]
            if len(first) > lim["first_line"]:
                issues.append(f"{plat}: первая строка {len(first)} симв. > {lim['first_line']} — обрежется под «ещё»")
            if "#" in first:
                issues.append(f"{plat}: хештеги в первой строке — первая строка для крючка, теги отдельно")
        for f in ("caption", "title", "description"):
            if fields.get(f) and f in lim and len(fields[f]) > lim[f]:
                issues.append(f"{plat}: {f} {len(fields[f])} симв. > {lim[f]}")
        tags = fields.get("hashtags", "").split()
        lo, hi = lim["tags"]
        if tags and not lo <= len(tags) <= hi:
            issues.append(f"{plat}: хештегов {len(tags)}, нужно {lo}–{hi}")
        bad = [t for t in tags if not TAG_RX.match(t)]
        if bad:
            issues.append(f"{plat}: кривые хештеги {bad} (только буквы/цифры/_ после #)")
        if len({t.lower() for t in tags}) != len(tags):
            issues.append(f"{plat}: хештеги повторяются")
        if series_tag and series_tag.lower() not in {t.lower() for t in tags}:
            issues.append(f"{plat}: нет хештега сериала {series_tag} (project.yaml promo.series_tag)")
        cover = fields.get("cover", "")
        if cover and (len(cover) > COVER_MAX_CHARS or len(cover.split()) > COVER_MAX_WORDS or "#" in cover):
            issues.append(f"{plat}: обложка «{cover}» — до {COVER_MAX_WORDS} слов / {COVER_MAX_CHARS} симв., без #")
        pin = fields.get("pinned_comment", "")
        if pin and len(pin) > PIN_MAX:
            issues.append(f"{plat}: закреплённый комментарий {len(pin)} симв. > {PIN_MAX}")
        # `credit`: the source's author, title and link (a CC BY / BY-SA post): kept as written, in any language,
        # with the numbers of its link; only its length counts
        if len(fields.get("credit", "")) > CREDIT_MAX:
            issues.append(f"{plat}: credit {len(fields['credit'])} симв. > {CREDIT_MAX}")
        text = "\n".join(v for k, v in fields.items() if k not in ("hashtags", "credit"))
        for num in re.findall(r"\d+(?:[.,]\d+)?", text):
            if num not in known:
                issues.append(f"{plat}: число {num} нет в facts раскадровки — выдумка")
        low = text.lower()
        for ph in forbidden:
            if ph.lower() in low:
                issues.append(f"{plat}: запрещённая формулировка «{ph}»")
        if lang in ("ru", "uk") and text and _cyr_share(text) < 0.8:
            issues.append(f"{plat}: текст не на языке проекта ({lang})")
    return {"ok": not issues, "issues": issues, "platforms": list(data)}
