"""The template that draws a whole shot itself (factory/stage2.py) inside the factory: nobody shifts its phrases, lint does not read its names."""
from factory import shots, stage2, storyboard


def _beat(text, params, shot="a", **kw):
    return {"role": "scene1", "kind": "screen", "text": text, "visual": {"template": "stage2", "shot": shot, "params": params}, **kw}


def test_the_phrases_of_a_shot_keep_their_own_seconds():
    beats = [_beat("Раз.", {"t": 0.0, "_mouth": "12"}, speaker="li_yao"), _beat("Два.", {"t": 0.5, "move": {"from": 0}, "_mouth": "34"})]
    linked = shots.link({"beats": beats}, [2.0, 3.0])["beats"]
    assert linked == beats                                                     # not shifted, no even move, no «was already there»
    out = stage2.expand(linked, [2.0, 3.0])
    p = out[1]["visual"]["params"]
    assert p["_shotT"] == 2.0 and p["_shot"] == {"i": 1, "n": 2, "dur": 5.0}
    assert [(z["T"], z["mouth"], z["spk"]) for z in p["_parts"]] == [(0.0, "12", "li_yao"), (2.0, "34", None)]
    assert p["_parts"][1]["params"] == {"t": 0.5, "move": {"from": 0}}


def test_another_template_is_linked_as_before():
    b = [{"kind": "screen", "visual": {"template": "kino", "shot": "a", "params": {"t": 0.5}}} for _ in range(2)]
    out = shots.link({"beats": b}, [2.0, 3.0])["beats"]
    assert out[1]["visual"]["params"]["t"] == 2.5 and out[1]["visual"]["params"]["_shotT"] == 2.0


def test_lint_does_not_take_names_of_poses_for_numbers_on_the_screen():
    def issues(template):
        v = {"id": "v01", "hook_title": False, "beats": [_beat("Раз.", {"cast": [{"pose": "elbow5N"}]})]}
        v["beats"][0]["visual"]["template"] = template
        return [x for x in storyboard.lint(v, {"scenes": [{"text": "Раз."}]})["issues"] if "екрані" in x]
    assert issues("kino") and not issues("stage2")


def test_the_same_sounds_written_otherwise_are_not_another_word():
    from factory.qa import sound_alike
    assert all(sound_alike(a, b) for a, b in [("м м", "ммм"), ("тс", "с с"), ("выжал", "выжил"), ("ета", "ето"), ("чжен", "чен"), ("худшая", "худшее")])
    assert not any(sound_alike(a, b) for a, b in [("мы", "вы"), ("рука", "нога"), ("десять", ""), ("да", "ну"), ("сдал", "сдам")])


def test_the_length_of_the_first_line_is_taken_from_the_voice(tmp_path):
    import json
    d = tmp_path / "episodes" / "s1e09" / "voice"
    d.mkdir(parents=True)
    (d / "timeline.json").write_text(json.dumps({"voice_spans": [{"text": "Раз."}], "beats": [{"speech_end": 5.0}]}), encoding="utf-8")
    v = {"id": "v01", "hook_title": False, "beats": [_beat("Раз.", {})], "project_dir": str(tmp_path), "episode": "s1e09"}
    assert any(x.startswith("хук 5.0") for x in storyboard.lint(v, {"scenes": [{"text": "Раз."}]})["issues"])
    assert storyboard._voiced_hook({**v, "beats": [_beat("Два.", {})]}) is None


def test_sounds_that_add_up_are_turned_down_and_the_quiet_ones_stay():
    import numpy as np
    from factory import loudness, sfx, splice
    sr = splice.SR
    x = np.random.default_rng(1).normal(0, 0.01, sr * 6).astype(np.float32)
    x[sr * 2:sr * 3] *= 6
    voice_db = loudness.active_db(x[:sr], sr) + 10                  # the quiet part is 10 dB under the voice, the loud one is over it
    y = sfx.held(x, voice_db, 6.0)
    worst = max(loudness.active_db(y[a:a + sr], sr) for a in range(0, len(y) - sr // 2, sr // 2))
    assert worst <= voice_db - 6.0
    assert np.array_equal(y[:sr], x[:sr]) and np.array_equal(y[-sr:], x[-sr:])


def test_captions_of_a_stage2_episode_keep_sentences_and_scenes_apart():
    from factory import render
    said, t, words, beats = ["Где моё мясо?!", "Сгорело. Первый раз всегда так.", "А что? Пять кусков — и весь ты мой."], 0.0, [], []
    for line in said:
        start = t
        for w in line.split():
            words.append({"text": w, "start": t, "end": t + 0.25})
            t += 0.3
        beats.append({"start": start, "end": t})
    lines = [" ".join(w["text"] for w in c) for c in render.scene_lines({"words": words, "beats": beats})]
    assert " ".join(lines) == " ".join(said)
    assert "Сгорело." in lines and "Где моё мясо?!" in lines
    assert not any(line.startswith("—") for line in lines)
    words[3]["end"], words[4]["start"] = words[3]["start"] + 0.1, words[3]["start"] + 0.15      # «Сгорело.» would only flash
    lines = [" ".join(w["text"] for w in c) for c in render.scene_lines({"words": words, "beats": beats})]
    assert "Сгорело." not in lines and " ".join(lines) == " ".join(said)
