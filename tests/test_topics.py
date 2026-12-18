"""Story topics: offline. The listing is a hand-made fixture in Reddit's JSON shape; no network, no keys."""
from __future__ import annotations

import json

import pytest

from factory import project, topics


def _post(pid, score=1000, words=200, **over):
    data = {"id": pid, "subreddit": "tifu", "title": f"TIFU {pid}", "score": score, "num_comments": score // 10,
            "selftext": " ".join(["слово"] * words), "is_self": True, "over_18": False, "stickied": False,
            "permalink": f"/r/tifu/comments/{pid}/x/", "author": "someone", "created_utc": 1797379200, **over}
    return {"kind": "t3", "data": data}


LISTING = {"kind": "Listing", "data": {"children": [
    _post("good1", score=900), _post("best", score=5000), _post("nsfw", over_18=True), _post("pinned", stickied=True),
    _post("gone", selftext="[removed]"), _post("link", is_self=False), _post("weak", score=40),
    _post("short", words=20), _post("long", words=3000), _post("used", score=9000), _post("best", score=5000),
    {"kind": "t1", "data": {"id": "a-comment"}}]}}


def test_pick_keeps_only_posts_that_fit_one_video_best_first():
    cfg = topics.settings({}, source="reddit")
    got = topics.pick(topics.from_listing(LISTING), cfg, used={"used"})
    assert [t["id"] for t in got] == ["best", "good1"], "18+, pinned, removed, links, weak, short, long, used and doubles are out"
    assert got[0]["url"] == "https://www.reddit.com/r/tifu/comments/best/x/" and got[0]["words"] == 200
    assert [t["id"] for t in topics.pick(topics.from_listing([LISTING, LISTING]), cfg, top=1)] == ["used"]


def test_settings_come_from_the_project_and_the_command_line():
    proj = {"series": {"topics": {"source": "reddit", "subreddits": ["pettyrevenge"], "min_score": 50}}}
    cfg = topics.settings(proj, period="month", min_score=None)
    assert cfg["subreddits"] == ["pettyrevenge"] and cfg["min_score"] == 50 and cfg["period"] == "month"
    assert cfg["max_words"] == topics.DEFAULTS["max_words"]
    with pytest.raises(ValueError):
        topics.settings({}, period="fortnight")
    se = topics.settings({})
    assert (se["source"], se["period"], se["min_score"], se["sites"]) == ("stackexchange", "all", 100, ["workplace"])


def test_topics_command_writes_md_and_json_and_skips_used(tmp_path, monkeypatch, capsys):
    from factory.__main__ import main
    pdir = project.create("reddit-test", root=tmp_path)
    monkeypatch.setattr(project, "PROJECTS", tmp_path)
    listing = tmp_path / "listing.json"
    listing.write_text(json.dumps(LISTING), encoding="utf-8")
    (pdir / "topics_used.txt").write_text("used  # сделали серией 1\n", encoding="utf-8")
    assert main(["topics", "reddit-test", "--from-json", str(listing)]) == 0
    md = (pdir / "topics.md").read_text(encoding="utf-8")
    assert "## 1. TIFU best" in md and "TIFU used" not in md and "https://www.reddit.com/r/tifu/comments/best/x/" in md
    saved = json.loads((pdir / "topics.json").read_text(encoding="utf-8"))
    assert [t["id"] for t in saved["topics"]] == ["best", "good1"] and saved["topics"][0]["text"].startswith("слово")
    assert "topics: 2" in capsys.readouterr().out


def test_no_keys_is_a_clear_message_not_a_traceback(tmp_path, monkeypatch, capsys):
    from factory.__main__ import main
    project.create("reddit-nokeys", root=tmp_path)
    monkeypatch.setattr(project, "PROJECTS", tmp_path)
    monkeypatch.setattr(topics, "ROOT", tmp_path)                    # no .env here
    monkeypatch.setattr("factory.__main__.load_dotenv", lambda *a, **k: None)   # nor the real one, once it has keys
    monkeypatch.setenv("REDDIT_CLIENT_ID", "")                      # set-but-empty: a real .env cannot fill them in
    monkeypatch.setenv("REDDIT_CLIENT_SECRET", "")
    assert main(["topics", "reddit-nokeys", "--source", "reddit"]) == 1
    assert "REDDIT_CLIENT_ID" in capsys.readouterr().out


def test_stackexchange_questions_become_topics_with_author_link_and_licence(tmp_path, monkeypatch, capsys):
    from factory.__main__ import main
    items = [{"question_id": 83144, "title": "Fired by an Intoxicated Boss", "score": 270, "answer_count": 11, "link": "https://workplace.stackexchange.com/questions/83144/x",
              "owner": {"display_name": "Hans Moleman"}, "creation_date": 1484000000, "body": "<p>" + "word " * 200 + "&amp; more</p>"},
             {"question_id": 2, "title": "Closed one", "score": 900, "answer_count": 3, "link": "l", "closed_date": 1, "body": "<p>" + "word " * 200 + "</p>"},
             {"question_id": 3, "title": "Weak one", "score": 5, "answer_count": 1, "link": "l", "body": "<p>" + "word " * 200 + "</p>"}]
    posts = topics.from_stackexchange("workplace", items)
    assert [p["id"] for p in posts] == ["workplace-83144", "workplace-3"] and posts[0]["selftext"].endswith("& more")
    pdir = project.create("se-test", root=tmp_path)
    monkeypatch.setattr(project, "PROJECTS", tmp_path)
    seen = {}
    monkeypatch.setattr(topics, "fetch_stackexchange", lambda sites, period, limit: seen.update(sites=sites, period=period) or posts)
    assert main(["topics", "se-test", "--sites", "workplace"]) == 0
    assert seen == {"sites": ["workplace"], "period": "all"}
    saved = json.loads((pdir / "topics.json").read_text(encoding="utf-8"))["topics"]
    assert [t["id"] for t in saved] == ["workplace-83144"] and saved[0]["license"] == "CC BY-SA" and saved[0]["author"] == "Hans Moleman"
    md = (pdir / "topics.md").read_text(encoding="utf-8")
    assert "https://workplace.stackexchange.com/questions/83144/x" in md and "CC BY-SA" in md and "автор Hans Moleman" in md
    assert "topics: 1" in capsys.readouterr().out


def test_a_horror_project_gets_horror_subreddits_and_the_permission_mark():
    cfg = topics.settings({"genre": "хоррор"}, source="reddit")
    assert "LetsNotMeet" in cfg["subreddits"] and cfg["period"] == "year"
    assert topics.settings({"genre": "хоррор"}, source="reddit", period="week")["period"] == "week"      # the command line wins
    assert topics.settings({"genre": "хоррор", "series": {"topics": {"subreddits": ["x"]}}}, source="reddit")["subreddits"] == ["x"]
    assert topics.settings({"genre": "хоррор"})["source"] == "stackexchange"                            # only for Reddit
    t = {"id": "a", "subreddit": "nosleep", "title": "T", "score": 900, "comments": 9, "words": 400, "date": "2026-12-01",
         "author": "u", "url": "https://www.reddit.com/r/nosleep/a", "text": "x"}
    assert "разрешение автора" in topics.to_markdown([t], topics.settings({"genre": "хоррор"}, source="reddit"))
    assert "разрешение автора" not in topics.to_markdown([{**t, "subreddit": "LetsNotMeet"}], topics.settings({}, source="reddit"))


def test_a_story_for_three_parts_needs_a_long_source():
    cfg = topics.settings({"genre": "хоррор", "series": {"story_parts_min": 3, "episode_sec": [70, 90]}}, source="reddit")
    assert cfg["min_words"] == 900 and cfg["max_words"] == topics.MULTI_MAX_WORDS
    assert topics.settings({"series": {"story_parts_min": 3}}, source="reddit", min_words=300)["min_words"] == 300


def test_seen_stories_are_logged_and_judged_ones_never_come_back(tmp_path):
    t = {"id": "abc", "subreddit": "LetsNotMeet", "title": "The man at the bus stop", "url": "u", "author": "a", "score": 900, "words": 1200}
    topics.log_seen(tmp_path, [t])
    assert topics.story_log(tmp_path)["abc"]["status"] == "seen" and "abc" not in topics.used_ids(tmp_path)
    topics.mark(tmp_path, "abc", "rejected", "one scare, holds one part")
    assert "abc" in topics.used_ids(tmp_path) and topics.story_log(tmp_path)["abc"]["note"].startswith("one scare")
    topics.log_seen(tmp_path, [t])                                   # seen again: the verdict stays
    assert topics.story_log(tmp_path)["abc"]["status"] == "rejected"
    topics.log_seen(tmp_path, [{**t, "id": "xyz"}])
    topics.mark(tmp_path, "xyz", "picked")
    assert "xyz" in (tmp_path / "topics_used.txt").read_text(encoding="utf-8")
