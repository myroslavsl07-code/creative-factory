"""Re-doing one scene of a finished run: the free parts (audio splice, timeline shift, reuse checks)."""
import numpy as np
import pytest

from factory import pipeline, splice

SR, FPS = splice.SR, 30


def _tone(sec, amp=0.3):
    t = np.arange(int(sec * SR)) / SR
    return (amp * np.sin(2 * np.pi * 220 * t)).astype(np.float32)


def _track():
    """1 s quiet, 2 s speech (scene 1), 0.3 s pause, 2 s speech (scene 2), 0.3 s pause, 1 s speech (scene 3)."""
    q = lambda s: np.full(int(s * SR), 0.001, np.float32)
    return np.concatenate([_tone(1), q(0.3), _tone(2), q(0.3), _tone(1)]), (1.3, 3.3)


def test_splice_audio_keeps_gaps_and_shifts_whole_frames():
    old, (s, e) = _track()
    new = np.concatenate([np.zeros(int(0.2 * SR), np.float32), _tone(3.1), np.zeros(int(0.5 * SR), np.float32)])
    out, shift = splice.splice_audio(old, s, e, new, 0.2, 3.3, FPS)
    assert (len(out) - len(old)) % (SR // FPS) == 0 and shift == (len(out) - len(old)) // (SR // FPS)
    assert -1e-6 <= shift * 1 / FPS - 1.1 < 1 / FPS + 1e-6               # 1.1 s longer speech, padded < 1 frame
    assert np.array_equal(out[:int((s - 0.02) * SR)], old[:int((s - 0.02) * SR)])   # before: untouched
    assert np.array_equal(out[-int(1.0 * SR):], old[-int(1.0 * SR):])                # after: untouched
    assert np.abs(np.diff(out)).max() < 0.1                          # no click anywhere (sine step is ~0.04)


def _tl():
    words = [{"text": f"w{k}", "start": 0.5 + k, "end": 0.9 + k, "char": 3 * k} for k in range(6)]
    beats = [{"start": 0.0, "end": 2.04, "speech_end": 1.9}, {"start": 2.04, "end": 4.04, "speech_end": 3.9},
             {"start": 4.04, "end": 6.0, "speech_end": 6.0}]
    return {"audio": "voice.mp3", "duration": 6.0, "beats": beats, "words": words, "chars": 18}


def test_splice_timeline_shifts_later_scenes_by_whole_frames():
    new_words = [{"text": "a", "start": 0.2, "end": 0.6, "char": 0}, {"text": "b", "start": 0.7, "end": 3.0, "char": 2}]
    tl = splice.splice_timeline(_tl(), 1, new_words, 0.2, 9, FPS, 6, 4, "voice.wav")   # +0.3 s
    assert tl["duration"] == 6.3 and tl["audio"] == "voice.wav"
    assert [w["text"] for w in tl["words"]] == ["w0", "w1", "a", "b", "w4", "w5"]
    assert tl["words"][2]["start"] == 2.5 and tl["words"][3]["end"] == 5.3   # new voice starts where the old began
    assert tl["words"][4]["start"] == pytest.approx(4.8) and tl["words"][4]["char"] == 12 - 2
    b = tl["beats"]
    assert b[0] == _tl()["beats"][0]
    assert b[1]["start"] == 2.04 and b[1]["end"] == pytest.approx(4.34) and b[1]["speech_end"] == 5.3
    assert b[2]["start"] == pytest.approx(4.34) and b[2]["end"] == pytest.approx(6.3)
    # every untouched scene keeps its frame count
    old_n = [round(x["end"] * FPS) - round(x["start"] * FPS) for x in _tl()["beats"]]
    new_n = [round(x["end"] * FPS) - round(x["start"] * FPS) for x in b]
    assert new_n[0] == old_n[0] and new_n[2] == old_n[2] and new_n[1] == old_n[1] + 9


def test_frames_match_assemble_rounding():
    n = pipeline._frames(_tl(), FPS, 1.0)
    assert n == [61, 60, 59 + 30]


def test_reuse_problems_and_parse_redo():
    scene = lambda t, p=1: {"kind": "screen", "text": t, "visual": {"template": "x", "params": {"p": p}}}
    old = [scene("a"), scene("b"), scene("c")]
    assert splice.reuse_problems(old, [scene("a"), scene("B"), scene("c")], [1]) == []
    assert "scene 3" in splice.reuse_problems(old, [scene("a"), scene("b"), scene("c", 2)], [1])[0]
    assert "scenes" in splice.reuse_problems(old, old[:2], [1])[0]
    sc = [{"id": "x"}, {}, {"id": "9z"}]
    assert splice.parse_redo("9z, 2", sc) == [1, 2]
    with pytest.raises(ValueError):
        splice.parse_redo("7", sc)


def test_redo_picture_reuses_voice_and_timeline_without_spending(tmp_path, monkeypatch):
    """--redo-picture: the old audio + timeline are copied as they are, no ElevenLabs call, only the redone scene is drawn."""
    import json
    from factory import render, qa, voice
    old = tmp_path / "old"
    (old / "v01" / "_work").mkdir(parents=True)
    beats = [{"kind": "screen", "text": t, "visual": {"template": "x", "params": {"p": 1}}} for t in ("a", "b")]
    tl = {"audio": "voice.wav", "mode": "elevenlabs", "duration": 2.0, "words": [],
          "beats": [{"start": 0.0, "end": 1.0, "speech_end": 1.0}, {"start": 1.0, "end": 2.0, "speech_end": 2.0}]}
    (old / "plan.json").write_text(json.dumps({"variants": [{"id": "v01", "beats": beats}]}))
    (old / "results.json").write_text(json.dumps({"v01": {"shots": [{"kind": "screen", "frames": [0, 30]}, {"kind": "screen", "frames": [30, 60]}]}}))
    (old / "v01" / "timeline.json").write_text(json.dumps(tl))
    (old / "v01" / "voice.wav").write_bytes(b"AUDIO")
    for i in (0, 1):
        (old / "v01" / "_work" / f"seg_{i:02d}.mp4").write_bytes(b"seg")
    new = [beats[0], {**beats[1], "visual": {"template": "x", "params": {"p": 2}}}]
    vdir, run = tmp_path / "new" / "v01", tmp_path / "new"
    vdir.mkdir(parents=True)
    called = {}
    monkeypatch.setattr(voice, "elevenlabs_line", lambda *a, **k: pytest.fail("paid call"))
    monkeypatch.setattr(render, "assemble", lambda v, tl, p, vd, cfg, r, av, seg, reuse: called.update(reuse=reuse) or {"shots": []})
    monkeypatch.setattr(qa, "check", lambda *a: {"ok": False})
    cfg = {"video": {"fps": 30}, "prices": {"elevenlabs_per_1k_chars": 0.3}}
    res = pipeline._render_redo({"id": "v01", "beats": new}, {}, vdir, run, cfg, {}, "local", old, [1], 250, True)
    assert list(called["reuse"]) == [0]                      # scene 1 reused, scene 2 drawn again
    assert (vdir / "voice.wav").read_bytes() == b"AUDIO"
    assert json.loads((vdir / "timeline.json").read_text())["beats"] == tl["beats"]
    new[1]["text"] = "changed"
    with pytest.raises(RuntimeError, match="voice"):
        pipeline._render_redo({"id": "v01", "beats": new}, {}, vdir, run, cfg, {}, "local", old, [1], 250, True)
