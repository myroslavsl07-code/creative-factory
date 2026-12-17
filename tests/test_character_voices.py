"""Character voices: who says which piece of a scene. No models here: only the plan of what is voiced by whom."""
from __future__ import annotations

import pytest

from factory import storyboard
from factory.espeech_tts import beat_pieces, plan_units


def test_a_scene_is_one_piece_of_its_speaker_by_default():
    assert beat_pieces({"text": "Ты уволен."}) == [{"text": "Ты уволен.", "speaker": None, "level": None, "lead": 0.0}]
    assert beat_pieces({"text": "Ты уволен.", "speaker": "boss"})[0]["speaker"] == "boss"


def test_says_cuts_a_phrase_out_for_another_character():
    b = {"text": "Я переспросил: серьёзно? — Да. Причина: я ем слишком много курицы.",
         "says": [{"speaker": "boss", "text": "Да."}]}
    got = beat_pieces(b)
    assert [(p["text"], p["speaker"]) for p in got] == [
        ("Я переспросил: серьёзно? —", None), ("Да.", "boss"), ("Причина: я ем слишком много курицы.", None)]
    assert got[0]["lead"] == 0.0 and got[1]["lead"] == got[2]["lead"] == 0.25
    # every word of the scene is voiced exactly once, in order
    assert " ".join(p["text"] for p in got).split() == b["text"].split()


def test_a_lone_dash_between_speakers_is_not_voiced_and_a_phrase_may_end_the_scene():
    b = {"text": "Он сказал: — Ты уволен!", "says": [{"speaker": "boss", "text": "Ты уволен!"}]}
    assert [(p["text"], p["speaker"]) for p in beat_pieces(b)] == [("Он сказал: —", None), ("Ты уволен!", "boss")]
    two = {"text": "— Серьёзно? — Да.", "speaker": "hero", "says": [{"speaker": "boss", "text": "Да."}]}
    assert [(p["text"], p["speaker"]) for p in beat_pieces(two)] == [("— Серьёзно? —", "hero"), ("Да.", "boss")]


def test_pause_before_still_splits_and_groups_join_only_the_same_speaker():
    job = {"beats": [{"text": "Раз. И вдруг два.", "pause_before": "И вдруг", "group": "g"},
                     {"text": "Три.", "group": "g"},
                     {"text": "Четыре.", "group": "g", "speaker": "boss"}]}
    units = plan_units(job)
    assert [(u["text"], u["speaker"], u["lead"]) for u in units] == [
        ("Раз.", None, 0.0), ("И вдруг два.", None, 0.8), ("Три.", None, 0.0), ("Четыре.", "boss", 0.0)]
    job = {"beats": [{"text": "Раз.", "group": "g"}, {"text": "Два.", "group": "g"}]}
    assert [u["text"] for u in plan_units(job)] == ["Раз. Два."]


def test_lint_knows_the_projects_characters():
    sb = {"id": "x", "facts": [], "_speakers": ["boss"], "scenes": [
        {"kind": "host", "text": "Начальник сказал: ты уволен. Я не поверил, но спорить не стал.",
         "says": [{"speaker": "boss", "text": "ты уволен."}]},
        {"kind": "host", "text": "Потом он ушёл, а я остался сидеть за столом до самого вечера.", "speaker": "manager",
         "says": [{"speaker": "boss", "text": "этого он не говорил"}]}]}
    variant = storyboard.to_variant(sb)
    assert variant["beats"][0]["says"][0]["speaker"] == "boss" and variant["beats"][1]["speaker"] == "manager"
    issues = "\n".join(storyboard.lint(variant, sb)["issues"])
    assert "«manager»" in issues and "этого он не говорил" in issues and "«boss»" not in issues


def test_paid_voice_asks_each_character_with_its_own_voice(tmp_path, monkeypatch):
    import base64

    import numpy as np

    from factory import splice, voice
    beats = [{"text": "Я спросил: серьёзно? — Да. Вот и всё.", "says": [{"speaker": "boss", "text": "Да."}]},
             {"text": "Что он оставил?", "speaker": "manager"}, {"text": "KFC — зло.", "voice_text": "кей-эф-си — зло."}]
    text, segs = voice.cast_segments(beats)
    assert [(text[a:z], who) for a, z, who, _ in segs] == [
        ("Я спросил: серьёзно? —", None), ("Да.", "boss"), ("Вот и всё.", None), ("Что он оставил?", "manager"),
        ("кей-эф-си — зло.", None)]
    calls = []

    def fake(seg, cfg, vc, previous_text=None, next_text=None):
        calls.append((seg, vc["voice_id"], previous_text, next_text))
        n = len(seg)
        return {"audio_base64": base64.b64encode(b"x").decode(),
                "alignment": {"characters": list(seg), "character_start_times_seconds": [i * 0.1 for i in range(n)],
                              "character_end_times_seconds": [(i + 1) * 0.1 for i in range(n)]}}
    monkeypatch.setattr(voice, "el_request", fake)
    monkeypatch.setattr(voice, "VOICE_CACHE", tmp_path / "cache")
    monkeypatch.setattr(voice, "voice_pool", lambda: {"NARRATOR": {"approved": "2026-12-16"}, "BOSS": {"approved": "2026-12-16"}})
    monkeypatch.setattr(splice, "decode", lambda p: np.zeros(splice.SR, dtype=np.float32))   # every clip is 1 s
    cfg = {"voice": {"voice_id": "", "model_id": "m"}}
    vcfg = {"voice_id": "NARRATOR", "speakers": {"boss": {"voice_id": "BOSS"}, "manager": {"pitch": 4}}}
    tl = voice.elevenlabs(beats, tmp_path, cfg, vcfg)
    assert [c[1] for c in calls] == ["NARRATOR", "BOSS", "NARRATOR", "NARRATOR", "NARRATOR"], "no voice_id = the narrator reads it"
    assert calls[1][2].endswith("серьёзно? —") and calls[1][3].startswith("Вот и всё.")
    assert tl["cast"] == 5 and tl["duration"] == 5 + 4 * 0.15 and (tmp_path / "voice.wav").exists()
    words = {w["text"]: w for w in tl["words"]}
    assert words["Да."]["start"] == 1.15 and words["Вот"]["start"] == 2.3            # each clip starts after the one before
    assert [b["start"] for b in tl["beats"]] == sorted(b["start"] for b in tl["beats"]) and "KFC" in words
    assert tl["chars"] == sum(len(c[0]) for c in calls) and "cached" not in tl
    again = voice.elevenlabs(beats, tmp_path, cfg, vcfg)
    assert again["cached"] is True and len(calls) == 5, "the same stretches are not bought twice"
    plain = [{"text": "Один голос."}]
    monkeypatch.setattr(voice, "elevenlabs_cast", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no cast here")))
    voice.elevenlabs(plain, tmp_path, cfg, vcfg)


def _tone(sec, amp, sr=44100):
    import numpy as np
    return (amp * np.sin(2 * np.pi * 220 * np.arange(int(sec * sr)) / sr)).astype(np.float32)


def test_lines_are_leveled_and_a_whisper_stays_quieter():
    import numpy as np

    from factory import loudness
    sr = 44100
    loud, quiet = _tone(1, 0.5, sr), _tone(1, 0.02, sr)
    assert abs(loudness.active_db(loud, sr) - loudness.active_db(quiet, sr)) > 25
    a, b = loudness.leveled(loud, sr), loudness.leveled(quiet, sr)
    assert abs(loudness.active_db(a, sr) - loudness.TARGET_DB) < 0.2 and abs(loudness.active_db(b, sr) - loudness.TARGET_DB) < 0.2
    hush = loudness.leveled(loud, sr, offset_db=loudness.offset_of("whisper"))
    assert abs(loudness.active_db(hush, sr) - (loudness.TARGET_DB - 8)) < 0.2
    padded = np.concatenate([np.zeros(sr, dtype=np.float32), a, np.zeros(sr, dtype=np.float32)])
    assert abs(loudness.active_db(padded, sr) - loudness.TARGET_DB) < 0.3, "pauses do not count"
    assert loudness.active_db(np.zeros(sr, dtype=np.float32), sr) is None
    with pytest.raises(ValueError):
        loudness.offset_of("scream")
    # one bought clip with a loud and a quiet scene: leveled span by span
    take = np.concatenate([loud, quiet])
    even = loudness.level_spans(take, sr, [{"start": 0, "end": 1}, {"start": 1, "end": 2}])
    assert abs(loudness.active_db(even[:sr - 4410], sr) - loudness.active_db(even[sr + 4410:], sr)) < 0.3


def test_qa_fails_a_line_that_is_too_quiet_but_not_a_whisper():
    import numpy as np

    from factory import loudness
    sr = 44100
    ok, low = loudness.leveled(_tone(1, 0.3, sr), sr), loudness.leveled(_tone(1, 0.3, sr), sr, offset_db=-8)
    x = np.concatenate([ok, low, ok])
    spans = [{"start": 0, "end": 1}, {"start": 1, "end": 2, "speaker": "boss"}, {"start": 2, "end": 3}]
    bad = loudness.check(x, sr, spans, -24, -16, 3)
    assert not bad["ok"] and "line 2 (boss) is -8.0 dB" in bad["detail"]
    spans[1]["level"] = "whisper"
    assert loudness.check(x, sr, spans, -24, -16, 3)["ok"], "a whisper is meant to be 8 dB quieter"
    assert not loudness.check(x * 0.3, sr, spans, -24, -16, 3)["ok"], "the whole voice too quiet"


def test_paid_voice_only_with_voices_the_user_approved(tmp_path, monkeypatch):
    from factory import voice
    monkeypatch.setattr(voice, "voice_pool", lambda: {"OK": {"name": "Good", "approved": "2026-12-16"}, "NEW": {"name": "Candidate", "approved": False}})
    monkeypatch.setattr(voice, "el_request", lambda *a, **k: pytest.fail("a request was sent"))
    monkeypatch.setattr(voice, "VOICE_CACHE", tmp_path / "cache")
    cfg = {"voice": {"voice_id": "", "model_id": "m"}}
    with pytest.raises(RuntimeError, match="NEW \\(Candidate\\)"):
        voice.elevenlabs([{"text": "Привет."}], tmp_path, cfg, {"voice_id": "NEW"})
    with pytest.raises(RuntimeError, match="нет в пуле"):
        voice.elevenlabs([{"text": "Привет.", "speaker": "boss"}], tmp_path, cfg, {"voice_id": "OK", "speakers": {"boss": {"voice_id": "XXX"}}})
    voice.require_approved(["OK", "", None])


def test_voice_level_goes_to_the_pieces_and_lint_knows_the_levels():
    from factory.espeech_tts import beat_pieces
    got = beat_pieces({"text": "Он шепнул: тихо! И ушёл.", "says": [{"speaker": "boss", "text": "тихо!", "level": "whisper"}]})
    assert [(p["text"], p["level"]) for p in got] == [("Он шепнул:", None), ("тихо!", "whisper"), ("И ушёл.", None)]
    assert [p["level"] for p in beat_pieces({"text": "Всё тихо.", "level": "quiet"})] == ["quiet"]


def test_a_take_is_cleaned_of_rumble_and_pause_hiss_but_the_speech_stays():
    import numpy as np
    from factory import loudness
    sr = 44100
    t = np.arange(sr) / sr
    word = (0.3 * np.sin(2 * np.pi * 220 * t[:sr // 2])).astype(np.float32)
    rng = np.random.default_rng(1)

    def hiss(n):
        return (rng.standard_normal(n) * 0.0015).astype(np.float32)          # about -56 dBFS

    x = np.concatenate([word + hiss(len(word)), hiss(sr // 2), word + hiss(len(word))])
    x += (0.003 * np.sin(2 * np.pi * 30 * np.arange(len(x)) / sr)).astype(np.float32)   # a 30 Hz rumble
    assert loudness.noise_check(x, sr, 55)["ok"] is False
    y = loudness.cleaned(x, sr)
    assert len(y) == len(x)
    assert loudness.noise_check(y, sr, 55)["ok"] is True
    assert abs(loudness.active_db(y, sr) - loudness.active_db(x, sr)) < 0.3, "the speech keeps its level"
    mid = slice(len(word) + sr // 8, len(word) + 3 * sr // 8)
    assert 20 * np.log10(np.sqrt((y[mid] ** 2).mean())) < -75
    quiet = np.zeros(sr, dtype=np.float32)
    assert np.array_equal(loudness.cleaned(quiet, sr), quiet)
