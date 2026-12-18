"""Topics for story videos: the top text posts of a source, filtered to what fits one short video.

    python -m factory topics PROJECT [--source stackexchange --sites workplace] [--top 10]
    python -m factory topics PROJECT --source reddit --subs tifu,AmItheAsshole --period week

Two free, official sources:
- `stackexchange` — the open Stack Exchange API, no keys (300 requests a day per address). Posts are
  CC BY-SA: a retelling names the author and links the post.
- `reddit` — Reddit's API with the user's own app keys (`REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` in .env;
  a "script" app from https://www.reddit.com/prefs/apps). Without keys: the project's own Reddit login in
  Chrome (`topics PROJECT --login` once, profile `.cache/publish_profile/<slug>/reddit`, like publishing):
  the same top pages the user would open, one per subreddit, read as JSON by code. No LLM reads Reddit.
  A horror project (`genre`) gets horror subreddits; on some of them (`ASK_AUTHOR`) the author's permission
  is needed before a retelling is published.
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
# a project whose `genre` has one of the words gets these subreddits and filters when series.topics names none
GENRES = {("хоррор", "ужас", "horror", "крипи", "мистик"): {
    "subreddits": ["LetsNotMeet", "Thetruthishere", "Glitch_in_the_Matrix", "creepyencounters"],   # true-story subs; nosleep only by hand
    "period": "year", "min_score": 200}}     # first-hand accounts are rarer: a month of top often has no long one
# a story of several parts needs enough source: words per part of the spoken retelling (pace × seconds) × this
SOURCE_PER_SPOKEN = 1.5
MULTI_MAX_WORDS = 8000
# authors keep the rights there and the subreddit's rules ask for their permission before a narration
ASK_AUTHOR = {"nosleep", "shortscarystories", "creepypasta"}
BY_SOURCE = {"stackexchange": {"period": "all", "min_score": 100}, "reddit": {"period": "week", "min_score": 500}}
PERIODS = ("hour", "day", "week", "month", "year", "all")
DAYS = {"hour": 1 / 24, "day": 1, "week": 7, "month": 30, "year": 365}
GONE = {"", "[removed]", "[deleted]"}
USER_AGENT = "video-conveyor-topics/0.1 (local script)"


def settings(project: dict, **overrides) -> dict:
    """`series.topics` of project.yaml over the defaults, CLI options over both (None = not given)."""
    series = project.get("series") or {}
    own = series.get("topics") or series.get("reddit") or {}
    cfg = {**DEFAULTS, **own}
    cfg.update({k: v for k, v in overrides.items() if v is not None})
    if cfg["source"] not in BY_SOURCE:
        raise ValueError(f"source must be one of {', '.join(BY_SOURCE)}")
    genre = str(project.get("genre") or "").lower()
    by_genre = next((v for words, v in GENRES.items() if any(w in genre for w in words)), {})
    if cfg["source"] == "reddit" and by_genre and not own.get("subreddits"):
        for k, v in by_genre.items():               # what neither series.topics nor the command line set
            if own.get(k) is None and overrides.get(k) is None:
                cfg[k] = v
    parts = int(series.get("story_parts_min") or 1)
    if parts >= 2 and series.get("episode_sec"):    # a story for several episodes of a set length: enough source
        lo, hi = series["episode_sec"]
        need = round(parts * (lo + hi) / 2 * 2.5 * SOURCE_PER_SPOKEN, -1)
        if own.get("min_words") is None and overrides.get("min_words") is None:
            cfg["min_words"] = int(need)
        if own.get("max_words") is None and overrides.get("max_words") is None:
            cfg["max_words"] = MULTI_MAX_WORDS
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


REDDIT_PROFILE = "reddit"


def browser_profile(slug: str) -> Path:
    from .yt_upload import profile_dir
    return profile_dir(slug, REDDIT_PROFILE)


def login(slug: str) -> Path:
    """A plain Chrome window on Reddit's login page with the project's profile: the user signs in and closes it."""
    from .yt_upload import open_login
    prof = browser_profile(slug)
    open_login(prof, "https://www.reddit.com/login")
    return prof


def fetch_reddit_browser(slug: str, subreddits: list[str], period: str, limit: int = 50) -> list[dict]:
    """The subreddits' top through the project's own Reddit login (Chrome profile): one page per subreddit."""
    import time
    from playwright.sync_api import sync_playwright
    from .yt_upload import _context
    prof = browser_profile(slug)
    if not prof.exists():
        raise RuntimeError(f"нет входа в Reddit у проекта {slug}: python -m factory topics {slug} --login, войди и закрой окно "
                           f"(или ключи REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET в .env, их вписывает владелец)")
    posts = []
    with sync_playwright() as p:
        ctx = _context(p, prof)
        try:
            me = ctx.request.get("https://www.reddit.com/api/me.json")
            if not (me.ok and (me.json().get("data") or {}).get("name")):
                raise RuntimeError(f"вход в Reddit у проекта {slug} не сохранился: topics {slug} --login ещё раз")
            for n, sub in enumerate(subreddits):
                if n:
                    time.sleep(2)                      # a person's pace, not a crawl
                r = ctx.request.get(f"https://www.reddit.com/r/{sub}/top.json",
                                    params={"t": period, "limit": min(limit, 100), "raw_json": 1})
                if r.ok:
                    posts += from_listing(r.json())
                else:
                    print(f"  r/{sub}: HTTP {r.status}, пропущен")
        finally:
            ctx.close()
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


STATUSES = ("seen", "picked", "rejected")


def story_log(pdir: Path) -> dict:
    """`stories.json` of the project: every story the search showed, {id: {title, url, author, status, note, ...}}."""
    f = pdir / "stories.json"
    return json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {}


def log_seen(pdir: Path, found: list[dict]) -> None:
    log = story_log(pdir)
    today = dt.date.today().isoformat()
    for t in found:
        entry = log.setdefault(t["id"], {"status": "seen", "first_seen": today})
        entry.update({k: t.get(k) for k in ("title", "subreddit", "url", "author", "score", "words")}, last_seen=today)
    write_json(pdir / "stories.json", log)


def mark(pdir: Path, story_id: str, status: str, note: str = "") -> dict:
    """A judged story: `picked` (made into a series) or `rejected` (with why); it never shows up again."""
    if status not in STATUSES:
        raise ValueError(f"status must be one of {', '.join(STATUSES)}")
    log = story_log(pdir)
    if story_id not in log:
        raise ValueError(f"{story_id}: такой истории нет в stories.json (сначала topics)")
    log[story_id].update(status=status, note=note, judged=dt.date.today().isoformat())
    write_json(pdir / "stories.json", log)
    if status == "picked":
        with (pdir / "topics_used.txt").open("a", encoding="utf-8") as f:
            f.write(f"{story_id} {log[story_id].get('title', '')}\n")
    return log[story_id]


def used_ids(pdir: Path) -> set[str]:
    """Posts the project already made or refused: ids in `topics_used.txt` (one per line) and the picked or
    rejected stories of `stories.json`."""
    f = pdir / "topics_used.txt"
    ids = {line.split()[0] for line in f.read_text(encoding="utf-8-sig").splitlines() if line.strip()} if f.exists() else set()
    return ids | {k for k, v in story_log(pdir).items() if v.get("status") in ("picked", "rejected")}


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
        ask = (not se and str(t["subreddit"]).lower() in {a.lower() for a in ASK_AUTHOR})
        lines += [f"## {n}. {t['title']}", *(["⚠ нужно разрешение автора на пересказ (правило сабреддита)"] if ask else []),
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
    elif os.environ.get("REDDIT_CLIENT_ID", "").strip():
        posts = fetch_reddit(cfg["subreddits"], cfg["period"], limit)
    else:                                           # no keys: the project's own login in Chrome
        posts = fetch_reddit_browser(pdir.name, cfg["subreddits"], cfg["period"], limit)
    topics = pick(posts, cfg, used_ids(pdir), top)
    log_seen(pdir, topics)
    write_json(pdir / "topics.json", {"date": dt.date.today().isoformat(), "settings": cfg, "topics": topics})
    out = pdir / "topics.md"
    out.write_text(to_markdown(topics, cfg, pace), encoding="utf-8")
    return out, topics
