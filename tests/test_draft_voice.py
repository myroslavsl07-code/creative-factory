import json

import pytest
import yaml

from factory import storyboard

PROJECT = {"name": "t", "language": "ru",
           "voice": {"engine": "elevenlabs", "voice_id": "abc", "model_id": "eleven_v4",
                     "draft": {"engine": "espeech", "ref": "assets/ref.wav"}}}
SB = {"id": "ep", "scenes": [{"kind": "screen", "text": "Привет.", "visual": {"template": "title"}}]}


def _project(tmp_path, proj=PROJECT):
    (tmp_path / "project.yaml").write_text(yaml.safe_dump(proj, allow_unicode=True), encoding="utf-8")
    ep = tmp_path / "episodes" / "ep"
    ep.mkdir(parents=True)
    path = ep / "storyboard.yaml"
    path.write_text(yaml.safe_dump(SB, allow_unicode=True), encoding="utf-8")
    return path


def _voice(run_dir):
    return json.loads((run_dir / "plan.json").read_text(encoding="utf-8"))["variants"][0]["voice"]


def test_draft_uses_voice_draft_and_leaves_project_yaml(tmp_path):
    path = _project(tmp_path)
    before = (tmp_path / "project.yaml").read_bytes()
    v = _voice(storyboard.plan(path, draft=True))
    assert v["engine"] == "espeech" and v["ref"] == "assets/ref.wav" and "draft" not in v
    assert (tmp_path / "project.yaml").read_bytes() == before
    assert _voice(storyboard.plan(path))["engine"] == "elevenlabs"


def test_draft_without_voice_draft_is_an_error(tmp_path):
    proj = {**PROJECT, "voice": {"engine": "elevenlabs", "voice_id": "abc"}}
    with pytest.raises(ValueError, match="voice.draft"):
        storyboard.plan(_project(tmp_path, proj), draft=True)
