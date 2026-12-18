"""publish: a finished episode made ready for upload, and a record of where it went.

The upload is done by code (`yt_upload`: Playwright in the user's Chrome, the full final, no size limit);
everything is checked here first and written to `EP/publish_<platform>.json`:

- the final video: the last `runs/<run>/v01/final_9x16.mp4` named in `log.md` (else `EP/*final*9x16.mp4`);
- the episode passed QA (the last `ВЕРДИКТ:` of `qa.md` is `ПРОЙШЛО`);
- `promo.md` passes promo-check and has the platform's section;
- the platform's limits (title ≤ 100, no `<` `>`, Shorts ≤ 180 s and vertical);
- `EP/published.json` already has the platform → refused, so an episode is never posted twice.

`record()` writes the link into `published.json` and a line into `log.md` after the upload.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
import re
import time
from pathlib import Path

from . import project, promo_check

PLATFORMS = {"youtube": "shorts", "tiktok": "tiktok"}   # platform -> its section in promo.md
SHORTS_MAX_SEC = 180
SCHEDULE_MIN_AHEAD_MIN = 15                   # Studio refuses a schedule too close to now
YT_TITLE_MAX, YT_DESC_MAX = 100, 5000
TT_CAPTION_MAX = 4000                         # TikTok web
TT_SCHEDULE_MAX_DAYS = 10                     # TikTok schedules at most 10 days ahead
TT_VISIBILITY = {"public", "friends", "private"}


def project_of(arg: str | Path) -> Path:
    """The project folder of an episode folder, a project folder or a project slug."""
    p = Path(arg)
    if p.is_dir() and (p / "project.yaml").exists():
        return p.resolve()
    if p.is_dir() and p.resolve().parent.name == "episodes":
        return p.resolve().parents[1]
    return project.find(str(arg))


def final_video(ep: Path) -> Path | None:
    """The episode's final: the last run named in log.md that holds a final, else a copy in EP."""
    log = ep / "log.md"
    pdir = ep.parents[1]
    if log.exists():
        runs = re.findall(r"runs/([0-9_\-]+_[\w\-]+)", log.read_text(encoding="utf-8-sig"))
        for name in reversed(runs):
            f = pdir / "runs" / name / "v01" / "final_9x16.mp4"
            if f.exists():
                return f
    copies = sorted(ep.glob("*final*9x16.mp4"), key=lambda p: p.stat().st_mtime)
    return copies[-1] if copies else None


def qa_passed(ep: Path) -> bool:
    qa = ep / "qa.md"
    if not qa.exists():
        return False
    verdicts = re.findall(r"ВЕРДИКТ:\s*([^\n|]+)", qa.read_text(encoding="utf-8-sig"))
    return bool(verdicts) and verdicts[-1].strip().upper() == "ПРОЙШЛО"


def published(ep: Path) -> dict:
    f = ep / "published.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def _clean(s: str) -> str:
    """YouTube refuses a title or description with angle brackets."""
    return s.replace("<", "‹").replace(">", "›").strip()


def _youtube(fields: dict, credits: list[str]) -> tuple[dict, list[str]]:
    issues = []
    title = _clean(re.sub(r"\s*#\S+", "", fields.get("title", "")))
    if not title:
        issues.append("shorts: пустой title")
    if len(title) > YT_TITLE_MAX:
        issues.append(f"shorts: title {len(title)} > {YT_TITLE_MAX} символов")
    parts = [fields.get("description", ""), fields.get("hashtags", ""), fields.get("credit", "")]
    if credits:
        parts.append("Звуки:\n" + "\n".join(credits))
    desc = _clean("\n\n".join(p for p in parts if p.strip()))
    if len(desc) > YT_DESC_MAX:
        issues.append(f"shorts: description {len(desc)} > {YT_DESC_MAX} символов")
    return {"title": title, "description": desc}, issues


def _tiktok(fields: dict, credits: list[str]) -> tuple[dict, list[str]]:
    issues = []
    parts = [fields.get("caption", ""), fields.get("hashtags", ""), fields.get("credit", "")]
    if credits:
        parts.append("Звуки: " + "; ".join(credits))
    caption = "\n\n".join(p.strip() for p in parts if p.strip())
    if len(caption) > TT_CAPTION_MAX:
        issues.append(f"tiktok: caption {len(caption)} > {TT_CAPTION_MAX} символов")
    return {"caption": caption, "pinned_comment": fields.get("pinned_comment", "")}, issues


def pack(ep: str | Path, platform: str = "youtube", again: bool = False, visibility: str | None = None,
         at: str | None = None) -> dict:
    """Check everything and write EP/publish_<platform>.json. -> {ok, issues, out, pack}"""
    from . import qa, sfx
    ep = Path(ep).resolve()
    issues: list[str] = []
    if platform not in PLATFORMS:
        return {"ok": False, "issues": [f"платформа {platform}: пока есть только {', '.join(PLATFORMS)}"], "out": None, "pack": {}}
    pdir = ep.parents[1]
    proj = project.load(pdir) if (pdir / "project.yaml").exists() else {}
    if (proj.get("publish") or {}).get("manual"):
        return {"ok": False, "issues": [f"проект {pdir.name}: publish.manual — публикует сам пользователь, фабрика не публикует"],
                "out": None, "pack": {}}
    done = published(ep).get(platform)
    if done and not again:
        issues.append(f"уже опубликовано на {platform}: {done.get('url')} ({done.get('at')}); повтор только с --again")
    if not qa_passed(ep):
        issues.append("qa.md: последний вердикт не ПРОЙШЛО (или qa.md нет)")
    video = final_video(ep)
    if not video:
        issues.append("нет финального видео (runs/<run>/v01/final_9x16.mp4 в log.md или EP/*final*9x16.mp4)")
    promo, sb = ep / "promo.md", ep / "storyboard.yaml"
    fields = {}
    if not promo.exists():
        issues.append("нет promo.md: сначала /promo")
    else:
        res = promo_check.check(promo, sb)
        issues += [f"promo-check: {i}" for i in res["issues"]]
        fields = promo_check.parse(promo.read_text(encoding="utf-8-sig")).get(PLATFORMS[platform], {})
        if not fields:
            issues.append(f"promo.md: нет раздела «## {PLATFORMS[platform]}» (/promo с этой платформой)")
    build = _youtube if platform == "youtube" else _tiktok
    meta, more = build(fields, sfx.credits(pdir)) if fields else ({}, [])
    issues += more
    info = {}
    if video:
        info = qa.probe(video)
        if info["height"] <= info["width"]:
            issues.append(f"видео не вертикальное: {info['width']}×{info['height']}")
        if platform == "youtube" and info["duration"] > SHORTS_MAX_SEC:
            issues.append(f"видео {info['duration']:.0f} с > {SHORTS_MAX_SEC} с: YouTube не считает его Shorts")
    publish_at = None
    if at:
        try:
            when = datetime.strptime(at.strip(), "%Y-%m-%d %H:%M")
            if when < datetime.now() + timedelta(minutes=SCHEDULE_MIN_AHEAD_MIN):
                issues.append(f"--at {at}: время публикации должно быть хотя бы на {SCHEDULE_MIN_AHEAD_MIN} мин вперёд")
            if platform == "tiktok" and when > datetime.now() + timedelta(days=TT_SCHEDULE_MAX_DAYS):
                issues.append(f"--at {at}: TikTok планирует не дальше чем на {TT_SCHEDULE_MAX_DAYS} дней")
            publish_at = when.strftime("%Y-%m-%d %H:%M")
        except ValueError:
            issues.append(f"--at {at!r}: нужен формат «ГГГГ-ММ-ДД ЧЧ:ММ» (местное время)")
    cfg = ((proj.get("publish") or {}).get(platform) or {})
    vis = visibility or cfg.get("visibility", "public")
    if platform == "tiktok" and vis not in TT_VISIBILITY:
        issues.append(f"tiktok: видимость {vis!r} не бывает; есть {', '.join(sorted(TT_VISIBILITY))}")
    if issues:
        return {"ok": False, "issues": issues, "out": None, "pack": {}}
    cfg = ((proj.get("publish") or {}).get(platform) or {})
    data = {
        "platform": platform,
        "episode": ep.name,
        "project": pdir.name,
        "video": str(video),
        "video_mb": round(video.stat().st_size / 2**20, 2),
        "duration_sec": info["duration"],
        **meta,
        "made_for_kids": bool(cfg.get("made_for_kids", False)),
        "altered_content": bool(cfg.get("altered_content", False)),     # YouTube «altered or synthetic»
        "ai_label": bool(cfg.get("ai_label", False)),                   # TikTok «AI-generated content»
        "visibility": "scheduled" if publish_at else vis,
        "publish_at": publish_at or "",
    }
    out = ep / f"publish_{platform}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "issues": [], "out": out, "pack": data}


def record(ep: str | Path, platform: str, url: str, visibility: str = "public", publish_at: str = "") -> Path:
    ep = Path(ep).resolve()
    data = published(ep)
    at = time.strftime("%Y-%m-%d %H:%M")
    data[platform] = {"url": url, "at": at, "visibility": visibility, **({"publish_at": publish_at} if publish_at else {})}
    out = ep / "published.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(ep / "log.md", "a", encoding="utf-8") as f:
        when = f", goes public {publish_at}" if publish_at else ""
        f.write(f"- {at} published on {platform} ({visibility}{when}): {url}\n")
    return out
