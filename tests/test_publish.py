import json

from factory import publish

PROMO = """## tiktok
### caption
Атом, который не взорвался.
Что дальше?
### hashtags
#Сериал #атом #физика
### cover
Серия 10
### pinned_comment
А или Б?

## shorts
### title
Атом, который <не> взорвался
### description
Серия 10.
Подпишись — дальше следующая серия.
### hashtags
#Shorts #Сериал #атом
"""


def _episode(tmp_path, qa="ВЕРДИКТ: НЕ ПРОЙШЛО\n...\nВЕРДИКТ: ПРОЙШЛО\n", promo=PROMO):
    pdir = tmp_path / "proj"
    ep = pdir / "episodes" / "ep10"
    ep.mkdir(parents=True)
    (pdir / "project.yaml").write_text('language: ru\nplatforms: [shorts, tiktok]\npromo: {series_tag: "#Сериал"}\n', encoding="utf-8")
    (ep / "storyboard.yaml").write_text("id: ep10\nfacts: ['10']\nscenes: []\n", encoding="utf-8")
    (ep / "qa.md").write_text(qa, encoding="utf-8")
    (ep / "promo.md").write_text(promo, encoding="utf-8")
    run = pdir / "runs" / "2026-12-17_134851_ep10" / "v01"
    run.mkdir(parents=True)
    (run / "final_9x16.mp4").write_bytes(b"x")
    (ep / "log.md").write_text("- old `runs/2026-12-17_000000_ep10/v01/final_9x16.mp4`\n"
                               "- 13:52 final `runs/2026-12-17_134851_ep10/v01/final_9x16.mp4`\n", encoding="utf-8")
    return ep


def test_final_video_is_the_last_run_in_the_log_that_exists(tmp_path):
    ep = _episode(tmp_path)
    assert publish.final_video(ep).parent.parent.name == "2026-12-17_134851_ep10"


def test_qa_reads_the_last_verdict(tmp_path):
    assert publish.qa_passed(_episode(tmp_path))
    ep2 = _episode(tmp_path / "b", qa="ВЕРДИКТ: ПРОЙШЛО\nВЕРДИКТ: НЕ ПРОЙШЛО\n")
    assert not publish.qa_passed(ep2)


def test_youtube_title_loses_hashtags_and_angle_brackets_and_credits_go_to_the_description():
    from factory.promo_check import parse
    meta, issues = publish._youtube(parse(PROMO)["shorts"], ["Boom by X CC BY https://x"])
    assert issues == []
    assert meta["title"] == "Атом, который ‹не› взорвался"
    assert meta["description"].endswith("Звуки:\nBoom by X CC BY https://x")
    assert "#Сериал" in meta["description"]


def test_a_published_episode_is_refused_and_record_writes_the_link(tmp_path, monkeypatch):
    ep = _episode(tmp_path)
    publish.record(ep, "youtube", "https://youtube.com/shorts/abc")
    assert json.loads((ep / "published.json").read_text(encoding="utf-8"))["youtube"]["url"].endswith("abc")
    assert "published on youtube" in (ep / "log.md").read_text(encoding="utf-8")
    monkeypatch.setattr("factory.qa.probe", lambda p: {"width": 1080, "height": 1920, "duration": 60.0})
    res = publish.pack(ep, "youtube")
    assert not res["ok"] and any("уже опубликовано" in i for i in res["issues"])


def test_a_ready_episode_writes_the_pack(tmp_path, monkeypatch):
    ep = _episode(tmp_path)
    monkeypatch.setattr("factory.qa.probe", lambda p: {"width": 1080, "height": 1920, "duration": 60.0})
    res = publish.pack(ep, "youtube")
    assert res["ok"], res["issues"]
    data = json.loads((ep / "publish_youtube.json").read_text(encoding="utf-8"))
    assert data["visibility"] == "public" and data["made_for_kids"] is False
    assert data["video"].endswith("final_9x16.mp4")        # 1 byte: under the limit, no copy


def test_the_sign_in_page_is_not_the_studio():
    from factory.yt_upload import in_studio
    assert in_studio("https://studio.youtube.com/channel/UC123")
    assert not in_studio("https://accounts.google.com/v3/signin?continue=https%3A%2F%2Fstudio.youtube.com%2F")


def test_a_scheduled_pack_needs_a_future_time_in_the_right_format(tmp_path, monkeypatch):
    from datetime import datetime, timedelta
    ep = _episode(tmp_path)
    monkeypatch.setattr("factory.qa.probe", lambda p: {"width": 1080, "height": 1920, "duration": 60.0})
    later = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d 18:00")
    res = publish.pack(ep, "youtube", at=later)
    assert res["ok"] and res["pack"]["visibility"] == "scheduled" and res["pack"]["publish_at"] == later
    assert not publish.pack(ep, "youtube", at="завтра")["ok"]
    past = (datetime.now() - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")
    assert any("вперёд" in i for i in publish.pack(ep, "youtube", at=past)["issues"])
    publish.record(ep, "youtube", "https://youtu.be/x", "scheduled", later)
    assert json.loads((ep / "published.json").read_text(encoding="utf-8"))["youtube"]["publish_at"] == later


def test_a_tiktok_pack_joins_caption_and_hashtags_and_has_no_unlisted(tmp_path, monkeypatch):
    ep = _episode(tmp_path)
    monkeypatch.setattr("factory.qa.probe", lambda p: {"width": 1080, "height": 1920, "duration": 200.0})
    res = publish.pack(ep, "tiktok")                       # 200 s is fine on TikTok, not a Short
    assert res["ok"], res["issues"]
    assert res["pack"]["caption"] == "Атом, который не взорвался.\nЧто дальше?\n\n#Сериал #атом #физика"
    assert res["pack"]["pinned_comment"] == "А или Б?"
    assert not publish.pack(ep, "tiktok", visibility="unlisted")["ok"]
    from factory.tt_upload import in_studio
    assert in_studio("https://www.tiktok.com/tiktokstudio/upload")
    assert not in_studio("https://www.tiktok.com/login?redirect_url=https%3A%2F%2Fwww.tiktok.com%2Ftiktokstudio%2Fupload")


def test_every_project_has_its_own_profile_per_platform(tmp_path):
    from factory import tt_upload, yt_upload
    import pytest
    assert yt_upload.profile("admin") != yt_upload.profile("neon-facts")
    assert yt_upload.profile("admin").parts[-2:] == ("admin", "youtube")
    assert tt_upload.profile("admin").parts[-2:] == ("admin", "tiktok")
    with pytest.raises(ValueError):
        yt_upload.profile("../other")
    ep = _episode(tmp_path)
    assert publish.project_of(ep).name == "proj"
    assert publish.project_of(ep.parents[1]).name == "proj"
