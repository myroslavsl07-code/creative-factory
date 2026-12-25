"""`factory voice EP/storyboard.yaml --draft`: the lines are voiced as `make --draft` would voice them, so its
take cache is the one `make --draft` reads. The model itself is not loaded here."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from factory import espeech_voice, prewarm, storyboard
from factory.__main__ import main

PROJECT = {"name": "t", "language": "ru", "rules": {"max_duration_sec": 20},
           "voice": {"engine": "elevenlabs", "voice_id": "abc", "model_id": "eleven_v4",
                     "speakers": {"boss": {"pitch": -2, "speed": 0.95}},
                     "draft": {"engine": "espeech", "ref": "assets/ref.wav", "nfe": 32}}}
SB = {"id": "ep", "voice_max_gap": 0.12, "hold_sec": 0.6, "facts": ["1949"], "scenes": [
    {"kind": "screen", "text": "В 1949-м взорвали бомбу.", "voice_text": "В сорок девятом взорвали бомбу.", "visual": {"template": "title"}},
    {"kind": "screen", "text": "Я спросил: серьёзно? — Да.", "says": [{"speaker": "boss", "text": "Да."}], "voice_speed": 0.9,
     "pause_after": 0.3, "visual": {"template": "title"}}]}


def _project(tmp_path, proj=PROJECT):
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "project.yaml").write_text(yaml.safe_dump(proj, allow_unicode=True), encoding="utf-8")
    ep = tmp_path / "episodes" / "ep"
    ep.mkdir(parents=True)
    (ep / "storyboard.yaml").write_text(yaml.safe_dump(SB, allow_unicode=True), encoding="utf-8")
    return ep / "storyboard.yaml"


def test_voice_builds_the_same_beats_and_voice_as_make_draft(tmp_path):
    path = _project(tmp_path)
    mine = prewarm.variant_for(path)
    planned = json.loads((storyboard.plan(path, draft=True) / "plan.json").read_text(encoding="utf-8"))["variants"][0]
    assert mine["voice"] == planned["voice"] and mine["voice"]["engine"] == "espeech"
    assert json.loads(json.dumps(mine["beats"], ensure_ascii=False)) == planned["beats"]
    assert len(list((tmp_path / "runs").iterdir())) == 1                 # the one `plan` made: `voice` makes no run folder


def test_voice_sends_these_beats_to_the_draft_voice_and_reports(tmp_path, monkeypatch, capsys):
    path = _project(tmp_path)
    seen = {}

    def fake(beats, out_dir, voice):
        seen.update(beats=beats, voice=voice)
        (Path(out_dir) / "voice_log.txt").write_text("unit 1: 2.00s match 1.00\ntime: load 6.1 s, synthesis 3.0 s, Whisper 1.0 s; "
                                                     "3 takes for 3 lines, 2 lines from the cache\n", encoding="utf-8")
        return {"duration": 19.0, "matches": [1.0, 0.55], "beats": []}
    monkeypatch.setattr(espeech_voice, "synthesize", fake)
    assert main(["voice", str(path), "--draft"]) == 0
    out = capsys.readouterr().out
    assert "3 lines" in out and "1 voiced now (3 takes), 2 lines from the cache" in out
    assert "the draft runs 19.6 s (limit 20 s)" in out and "longer than 93% of the limit" in out
    assert "scene 2: the voice is heard only 55% like its text" in out
    assert seen["voice"]["ref"] == "assets/ref.wav" and seen["beats"][0]["voice_text"] == "В сорок девятом взорвали бомбу."
    assert not (tmp_path / "runs").exists()


def test_voice_needs_draft_and_a_project_with_an_espeech_draft(tmp_path, capsys):
    path = _project(tmp_path, {**PROJECT, "voice": {"engine": "elevenlabs", "voice_id": "abc"}})
    with pytest.raises(SystemExit):
        main(["voice", str(path)])                                       # never a paid voice
    assert main(["voice", str(path), "--draft"]) == 1
    assert "voice.draft" in capsys.readouterr().out
    with pytest.raises(ValueError, match="nothing to pre-warm"):
        prewarm.run(_project(tmp_path / "b", {**PROJECT, "voice": {"draft": {"engine": "piper"}}}))


def test_many_episodes_are_voiced_in_one_line_to_the_card(tmp_path, monkeypatch, capsys):
    from factory import qwen_voice
    path = _project(tmp_path, {**PROJECT, "voice": {**PROJECT["voice"], "speakers": {"boss": {"voice": "narrator", "lowpass": 1500}}, "draft": {"engine": "qwen"}}})
    two = path.parent.parent / "ep2" / "storyboard.yaml"
    two.parent.mkdir()
    two.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(ValueError, match="нет голоса «boss»"):
        list(prewarm.run_many([path, two]))
    d = tmp_path / "assets" / "voices"
    d.mkdir(parents=True)
    (d / "narrator.wav").write_bytes(b"x")
    (d / "narrator.yaml").write_text("text: a", encoding="utf-8")
    asked = []

    def spoken(jobs, voice):
        asked.append(len(jobs))
        for j in jobs:
            job = json.loads(j.read_text(encoding="utf-8"))
            assert job["voices"]["boss"]["lowpass"] == 1500 and "lowpass" not in job["voices"]["narrator"]
            words, beats, t = [], [], 0.0
            for b in job["beats"]:
                a = t
                for w in b["text"].split():
                    words.append({"text": w, "start": t, "end": t + 0.4})
                    t += 0.5
                beats.append({"start": a, "end": t, "match": 1.0})
            span = {"speaker": None, "text": "А б", "heard": "А п", "beat": 0, "match": 0.9, "tries": 8, "doubt": ["б"]}
            (j.parent / "voice_words.json").write_text(json.dumps({"duration": t, "beats": beats, "words": words, "spans": [span]}), encoding="utf-8")
            yield j, {"ok": j.parent.parent.name == "ep", "log": "no luck"}
    monkeypatch.setattr(qwen_voice, "spoken", spoken)
    assert main(["voice", str(path), str(two), "--draft"]) == 1
    out = capsys.readouterr().out
    assert asked == [2] and "1 said again, 1 misheard, 1 with a doubtful stress" in out and "ep2: FAILED: no luck" in out
    assert (path.parent / "voice" / "timeline.json").exists() and not (tmp_path / "runs").exists()
