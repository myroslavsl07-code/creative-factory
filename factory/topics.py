"""Topics for story videos: the top text posts of a source, filtered to what fits one short video.

    python -m factory topics PROJECT [--source stackexchange --sites workplace] [--top 10]
    python -m factory topics PROJECT --source reddit --subs tifu,AmItheAsshole --period week

Two free, official sources:
- `stackexchange` — the open Stack Exchange API, no keys (300 requests a day per address). Posts are
  CC BY-SA: a retelling names the author and links the post.
- `reddit` — Reddit's API with the user's own app keys (`REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` in .env;
  a "script" app from https://www.reddit.com/prefs/apps). Reddit refuses anonymous scripts (403 / 429,
  checked 16.12.2026) and the factory does not work around that.
`--from-json FILE` reads a saved Reddit listing instead of the network (tests; a listing the user saved).

Everything here is counting: no LLM picks the topic. The result is `topics.md` (for a person) and
`topics.json` (for the planner) in the project folder. A post is somebody's text: the planner RETELLS it
in its own words and keeps the link, it never copies the post into the voice-over.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
from pathlib import Path

from .common import ROOT, write_json

DEFAULTS = {"source": "stackexchange", "sites": ["workplace"],
            "subreddits": ["tifu", "AmItheAsshole", "MaliciousCompliance", "pettyrevenge"],
            "period": None, "min_score": None, "min_words": 80, "max_words": 900}
BY_SOURCE = {"stackexchange": {"period": "all", "min_score": 100}, "reddit": {"period": "week", "min_score": 500}}
PERIODS = ("hour", "day", "week", "month", "year", "all")
DAYS = {"hour": 1 / 24, "day": 1, "week": 7, "month": 30, "year": 365}
GONE = {"", "[removed]", "[deleted]"}
USER_AGENT = "video-conveyor-topics/0.1 (local script)"


def settings(project: dict, **overrides) -> dict:
    """`series.topics` of project.yaml over the defaults, CLI options over both (None = not given)."""
    series = project.get("series") or {}
    cfg = {**DEFAULTS, **(series.get("topics") or series.get("reddit") or {})}
    cfg.update({k: v for k, v in overrides.items() if v is not None})
    if cfg["source"] not in BY_SOURCE:
        raise ValueError(f"source must be one of {', '.join(BY_SOURCE)}")
    for k, v in BY_SOURCE[cfg["source"]].items():
        if cfg.get(k) is None:
            cfg[k] = v
    if cfg["period"] not in PERIODS:
        raise ValueError(f"period must be one of {', '.join(PERIODS)}")
    return cfg


def _token(client) -> str:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    cid, secret = os.environ.get("REDDIT_CLIENT_ID", "").strip(), os.environ.get("REDDIT_CLIENT_SECRET", "").strip()
    if not cid or not secret:
        raise RuntimeError("нет ключей Reddit: создай приложение типа «script» на https://www.reddit.com/prefs/apps и впиши "
                           "REDDIT_CLIENT_ID и REDDIT_CLIENT_SECRET в .env (бесплатно; ключи вписывает владелец, не агент). "
                           "Без ключей работает --source stackexchange")
    r = client.post("https://www.reddit.com/api/v1/access_token", auth=(cid, secret), data={"grant_type": "client_credentials"})
    r.raise_for_status()
    return r.json()["access_token"]


def fetch_reddit(subreddits: list[str], period: str, limit: int = 50) -> list[dict]:
    """Raw posts (the `data` of each listing child) of the subreddits' top for the period."""
    import httpx
    agent = os.environ.get("REDDIT_USER_AGENT", "").strip() or USER_AGENT
    posts: list[dict] = []
    with httpx.Client(headers={"User-Agent": agent}, timeout=30) as client:
        client.headers["Authorization"] = f"bearer {_token(client)}"
        for sub in subreddits:
            r = client.get(f"https://oauth.reddit.com/r/{sub}/top", params={"t": period, "limit": min(limit, 100), "raw_json": 1})
            r.raise_for_status()
            posts += from_listing(r.json())
    return posts


def from_listing(data) -> list[dict]:
    """Posts out of Reddit listing JSON: one listing, or a list of listings (several subreddits saved together)."""
    if isinstance(data, list):
        return [p for d in data for p in from_listing(d)]
    return [c["data"] for c in ((data or {}).get("data") or {}).get("children", []) if c.get("kind") == "t3"]


def plain(body: str) -> str:
    """HTML of a post as plain text."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body or ""))).strip()


def from_stackexchange(site: str, items: list[dict]) -> list[dict]:
    """Stack Exchange questions in the shape `pick` reads (the Reddit one). Closed questions are dropped."""
    return [{"id": f"{site}-{q['question_id']}", "subreddit": site, "title": html.unescape(q.get("title", "")),
             "score": q.get("score", 0), "num_comments": q.get("answer_count", 0), "selftext": plain(q.get("body", "")),
             "is_self": True, "link": q.get("link"), "author": html.unescape((q.get("owner") or {}).get("display_name") or ""),
             "created_utc": q.get("creation_date", 0), "license": "CC BY-SA"}
            for q in items if not q.get("closed_date")]


def fetch_stackexchange(sites: list[str], period: str, limit: int = 100) -> list[dict]:
    """The sites' questions with the most votes (for the period), with their bodies. No keys."""
    import httpx
    posts: list[dict] = []
    params = {"order": "desc", "sort": "votes", "filter": "withbody", "pagesize": 100}
    if period != "all":
        params["fromdate"] = int((dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=DAYS[period])).timestamp())
    with httpx.Client(timeout=30) as client:
        for site in sites:
            for page in range(1, (max(limit, 1) + 99) // 100 + 1):
                r = client.get("https://api.stackexchange.com/2.3/questions", params={**params, "site": site, "page": page})
                r.raise_for_status()
                data = r.json()
                posts += from_stackexchange(site, data.get("items", []))
                if not data.get("has_more"):
                    break
    return posts


def count_words(text: str) -> int:
    return len(re.findall(r"\w+", text or ""))


def pick(posts: list[dict], cfg: dict, used: set[str] = frozenset(), top: int = 10) -> list[dict]:
    """Posts that can become one video, best first. Dropped: not a text post, 18+, pinned, removed,
    below `min_score`, shorter than `min_words` or longer than `max_words`, already used by the project.
    Order: score, then comments (how much people argue is the second signal of a good story)."""
    out, seen = [], set()
    for p in posts:
        text = (p.get("selftext") or "").strip()
        words = count_words(text)
        if (not p.get("is_self") or p.get("over_18") or p.get("stickied") or text in GONE
                or p.get("score", 0) < cfg["min_score"] or not cfg["min_words"] <= words <= cfg["max_words"]
                or p.get("id") in used or p.get("id") in seen):
            continue
        seen.add(p.get("id"))
        out.append({"id": p.get("id"), "subreddit": p.get("subreddit"), "title": (p.get("title") or "").strip(),
                    "score": p.get("score", 0), "comments": p.get("num_comments", 0), "words": words,
                    "url": p.get("link") or "https://www.reddit.com" + p.get("permalink", ""), "author": p.get("author"),
                    "date": dt.datetime.fromtimestamp(p.get("created_utc", 0), dt.timezone.utc).date().isoformat(),
                    **({"license": p["license"]} if p.get("license") else {}), "text": text})
    out.sort(key=lambda t: (t["score"], t["comments"]), reverse=True)
    return out[:top]


def used_ids(pdir: Path) -> set[str]:
    """Posts the project already made (or refused): ids listed in `topics_used.txt`, one per line."""
    f = pdir / "topics_used.txt"
    return {line.split()[0] for line in f.read_text(encoding="utf-8-sig").splitlines() if line.strip()} if f.exists() else set()


def to_markdown(topics: list[dict], cfg: dict, pace: float | None = None) -> str:
    pace = pace or 2.5
    se = cfg["source"] == "stackexchange"
    where = f"Сайты Stack Exchange: {', '.join(cfg['sites'])}" if se else f"Сабреддиты: {', '.join(cfg['subreddits'])}"
    lines = [f"# Темы — {dt.date.today().isoformat()}", "",
             f"{where}. Период: {cfg['period']}. Фильтр: оценка ≥ {cfg['min_score']}, "
             f"{cfg['min_words']}–{cfg['max_words']} слов{'' if se else ', без 18+ и удалённых'}.", "",
             "Пост — чужой текст: в ролике история пересказывается своими словами, ссылка остаётся в `brief.md`"
             + (", автор и ссылка идут в описание ролика (CC BY-SA). " if se else ". ")
             + "Сделанную или отклонённую тему впиши в `topics_used.txt` (id поста), она больше не попадёт в список.", ""]
    for n, t in enumerate(topics, 1):
        excerpt = t["text"][:280]
        lines += [f"## {n}. {t['title']}",
                  f"{'' if se else 'r/'}{t['subreddit']} · ▲ {t['score']} · 💬 {t['comments']} · {t['words']} слов "
                  f"(целиком ≈ {t['words'] / pace:.0f} с голоса) · {t['date']} · автор {t['author']} · id `{t['id']}`",
                  t["url"], "", f"> {excerpt}{'…' if len(t['text']) > 280 else ''}", ""]
    if not topics:
        lines.append("Ничего не прошло фильтр: расширь период, снизь `min_score` или добавь источники (`series.topics`).")
    return "\n".join(lines) + "\n"


def run(pdir: Path, project: dict, pace: float | None = None, top: int = 10, limit: int = 100,
        from_json: Path | None = None, **overrides) -> tuple[Path, list[dict]]:
    if from_json and not overrides.get("source"):          # a saved listing is a Reddit one
        overrides["source"] = "reddit"
    cfg = settings(project, **overrides)
    if from_json:
        posts = from_listing(json.loads(Path(from_json).read_text(encoding="utf-8-sig")))
    elif cfg["source"] == "stackexchange":
        posts = fetch_stackexchange(cfg["sites"], cfg["period"], limit)
    else:
        posts = fetch_reddit(cfg["subreddits"], cfg["period"], limit)
    topics = pick(posts, cfg, used_ids(pdir), top)
    write_json(pdir / "topics.json", {"date": dt.date.today().isoformat(), "settings": cfg, "topics": topics})
    out = pdir / "topics.md"
    out.write_text(to_markdown(topics, cfg, pace), encoding="utf-8")
    return out, topics
