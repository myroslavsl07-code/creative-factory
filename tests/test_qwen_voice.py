"""Voices that act (factory/qwen_voice.py, qwen_say.py, voice_ear.py): everything around the model, no model needed."""
import json

import numpy as np
import pytest

from factory import espeech_voice, qwen_voice
from factory import voice_ear as ear

SR = 24000


def tone(hz, sec, sr=SR):
    t = np.arange(int(sr * sec)) / sr
    f = np.interp(t, [0, sec], [hz, hz * 1.5])
    p = 2 * np.pi * np.cumsum(f) / sr
    return (0.3 * (np.sin(p) + 0.5 * np.sin(2 * p) + 0.25 * np.sin(3 * p))).astype("float32")


def quiet(sec):
    return np.zeros(int(SR * sec), dtype="float32")


def test_numbers_are_the_same_words_however_whisper_writes_them():
    for text, heard in (("Тринадцать двадцать семь!", "13:27"), ("Тринадцать двадцать семь!", "1327"), ("Три тысячи, не меньше!", "3000, не меньше."),
                        ("Сезон один, эпизод один.", "Сезон 1, эпизод 1")):
        assert ear.text_score(text, heard)[0] > 0.98, (text, heard)
    assert ear.text_score("Держите гада!", "Держите кота!")[0] < 0.9


def test_word_times_sit_on_the_sound():
    x = np.concatenate([quiet(0.3), tone(140, 0.5), quiet(0.4), tone(180, 0.6), quiet(0.3)])
    ws = ear.words("Беги, малыш!", [["Беги,", 0.0, 0.9], ["малыш!", 0.9, 2.1]], x, SR)
    assert ws[0] == pytest.approx((0.3, 0.8), abs=0.06) and ws[1] == pytest.approx((1.2, 1.8), abs=0.06)


def test_the_end_of_a_drawn_out_word_stays_with_it():
    x = np.concatenate([quiet(0.3), tone(140, 0.6), quiet(0.55), tone(180, 0.4), quiet(0.3)])      # «Это-о… мне?», Whisper: «мне» from 0.68
    ws = ear.words("Это… мне?", [["Это", 0.0, 0.68], ["мне", 0.68, 1.9]], x, SR)
    assert ws[0][1] == pytest.approx(0.9, abs=0.06) and ws[1][0] == pytest.approx(1.45, abs=0.06)


def test_tight_cuts_only_the_silence_over_the_punctuation():
    x = np.concatenate([quiet(0.5), tone(140, 0.5), quiet(1.2), tone(180, 0.6), quiet(0.8)])
    ws = ear.words("Беги, малыш!", [["Беги,", 0.4, 1.0], ["малыш!", 2.0, 2.9]], x, SR)
    y, w2 = ear.tight(x, SR, "Беги, малыш!", ws)
    assert len(y) / SR == pytest.approx(0.03 + 0.5 + ear.PAUSE[","] + 0.6 + 0.10, abs=0.08)
    assert w2[1][0] - w2[0][1] == pytest.approx(ear.PAUSE[","], abs=0.06)
    assert w2[1][1] <= len(y) / SR


def test_melody_and_tempo():
    x = tone(150, 1.0)
    m = ear.melody(x, SR)
    assert 150 < m["pitch"] < 225 and 5 < m["range"] < 8
    y, w = ear.faster(x, SR, [(0.0, 1.0)], 1.25)
    assert len(y) / SR == pytest.approx(0.8, abs=0.04) and w[0][1] == pytest.approx(0.8)
    assert ear.melody(y, SR)["pitch"] == pytest.approx(m["pitch"], rel=0.05)


def test_a_flat_take_loses_and_a_wrong_word_loses_more():
    t = {"text": 1.0, "like": 0.7, "range": 14.0, "voiced": 0.5, "letters": 24, "body": 2.0, "gap": 0.2, "bare": 0.0}
    assert ear.value(t) > ear.value({**t, "range": 6.0}) > ear.value({**t, "text": 0.93})


def _voice(tmp_path, *names):
    d = tmp_path / "assets" / "voices"
    d.mkdir(parents=True)
    for n in names:
        (d / f"{n}.wav").write_bytes(b"RIFF")
        (d / f"{n}.yaml").write_text('text: "Проба."\ndescribe: "A calm man."\n', encoding="utf-8")
    return {"engine": "qwen", "home": str(tmp_path / "none"), "speakers": {"li_yao": {}, "boss": {"voice": "li_yao"}}, "_project_dir": str(tmp_path)}


BEATS = [{"text": "Эта свалка взрывается."}, {"text": "Держи!", "speaker": "li_yao", "voice_direct": "Shouts.", "voice_level": 2}, {"text": "Моё!", "speaker": "gang"}]


def test_a_hero_without_a_voice_is_named(tmp_path):
    v = _voice(tmp_path, "narrator", "li_yao")
    assert set(qwen_voice.voices(v)) == {"narrator", "li_yao", "boss"}
    assert [m for m in qwen_voice.missing(BEATS, v)] == [m for m in qwen_voice.missing(BEATS, v) if "gang" in m] != []
    assert qwen_voice.missing(BEATS[:2], v) == []


def test_the_job_carries_the_direction(tmp_path):
    v = _voice(tmp_path, "narrator", "li_yao")
    job = json.loads(qwen_voice.job_of(BEATS[:2], tmp_path, v).read_text(encoding="utf-8"))
    assert job["beats"][1]["direct"] == "Shouts." and job["beats"][1]["speaker"] == "li_yao" and job["beats"][1]["level"] == 2
    assert job["voices"]["li_yao"]["text"] == "Проба." and job["voices"]["li_yao"]["describe"] == "A calm man."


def test_no_engine_is_said_in_words(tmp_path):
    with pytest.raises(RuntimeError, match="VoiceDesign"):
        qwen_voice.synthesize(BEATS[:1], tmp_path, _voice(tmp_path, "narrator"))


def test_timeline_of_both_engines_is_the_same_shape():
    beats = [{"text": "Эта свалка."}]
    res = {"duration": 1.0, "words": [{"text": "Эта", "start": 0.0, "end": 0.4}, {"text": "свалка.", "start": 0.5, "end": 1.0}],
           "beats": [{"start": 0.0, "end": 1.0, "match": 1.0}], "spans": []}
    a, b = espeech_voice.timeline_of(beats, res, "espeech"), espeech_voice.timeline_of(beats, res, "qwen")
    assert b["mode"] == "qwen" and {k: v for k, v in a.items() if k != "mode"} == {k: v for k, v in b.items() if k != "mode"}


def test_the_fast_copy_is_read_only_when_it_is_finished(tmp_path, monkeypatch):
    from factory import espeech_tts, fastcopy
    slow, fast = tmp_path / "slow", tmp_path / "fast"
    (slow / "hf" / "hub").mkdir(parents=True)
    (slow / "hf" / "hub" / "model.bin").write_bytes(b"12345")
    monkeypatch.setattr(espeech_tts, "MODELS", slow)
    monkeypatch.setattr(espeech_tts, "FAST", fast)
    assert espeech_tts.model_dir("hf") == slow / "hf"
    (fast / "hf").mkdir(parents=True)                                  # a copy that was broken off
    assert espeech_tts.model_dir("hf") == slow / "hf"
    assert fastcopy.copy(slow, fast, spare=0) == ["hf"] and espeech_tts.model_dir("hf") == fast / "hf"
    assert (slow / "hf" / "hub" / "model.bin").read_bytes() == b"12345"
    with pytest.raises(SystemExit, match="GB free"):
        fastcopy.copy(slow, tmp_path / "other", spare=1e18)


def test_the_stress_written_in_the_storyboard_reaches_the_voice(tmp_path):
    v = _voice(tmp_path, "narrator", "li_yao")
    job = json.loads(qwen_voice.job_of([{"text": "Замок.", "voice_stress": "зам+ок"}, BEATS[1]], tmp_path, v).read_text(encoding="utf-8"))
    assert job["beats"][0]["stress"] == "зам+ок" and "stress" not in job["beats"][1] and job["stress_check"] is True
    assert "stress_check" in qwen_voice.job_of([BEATS[0]], tmp_path, {**v, "stress_check": False}).read_text(encoding="utf-8")
