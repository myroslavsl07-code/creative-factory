"""Timing by code: `{word: ...}` instead of hand-tuned seconds (factory/word_timing.py)."""
import copy

import pytest

from factory import sfx, splice, storyboard, voice, word_timing as wt


def _words(text, step=0.5, length=0.4, start=0.0):
    """Every word `length` long, one every `step` seconds."""
    return [{"text": w, "start": round(start + k * step, 3), "end": round(start + k * step + length, 3)}
            for k, w in enumerate(text.split())]


def _scene(text, params=None, **extra):
    return {"kind": "screen", "text": text, "visual": {"template": "title", "params": params or {}}, **extra}


LINE = "СССР взорвал первую бомбу — и глаза, Глаза ещё видят."
#        0     1       2      3    4  5  6      7     8    9   (one word every 0.5 s; the dash has a slot, but is not a word)


def _t(ref, text=LINE, dur=None):
    scene, events = wt.resolve_scene(_scene(text, {"xT": ref}), _words(text), dur)
    return scene["visual"]["params"]["xT"], events


def test_word_start_is_the_default_and_case_punctuation_yo_are_ignored():
    assert _t({"word": "взорвал"})[0] == 0.5
    assert _t({"word": "ВЗОРВАЛ!"})[0] == 0.5
    assert _t({"word": "еще"})[0] == 4.0              # «ещё» in the line, «еще» in the reference
    assert _t({"word": "ёлка"}, "Вот елка стоит.")[0] == 0.5
    assert _t({"word": "видят"})[0] == 4.5            # the full stop of «видят.» is not part of the word


def test_edge_shift_and_nth():
    assert _t({"word": "взорвал", "edge": "end"})[0] == 0.9
    assert _t({"word": "взорвал", "shift": -0.2})[0] == 0.3
    assert _t({"word": "взорвал", "edge": "end", "shift": 0.25})[0] == 1.15
    assert _t({"word": "глаза"})[0] == 3.0            # «глаза,»; the dash before it is not a word
    assert _t({"word": "глаза", "nth": 2})[0] == 3.5
    with pytest.raises(wt.WordError, match="2 time"):
        _t({"word": "глаза", "nth": 3})
    with pytest.raises(wt.WordError, match="edge"):
        _t({"word": "глаза", "edge": "middle"})
    with pytest.raises(wt.WordError, match="nth"):
        _t({"word": "глаза", "nth": 0})


def test_prefix_and_stem_match_only_when_the_exact_form_is_absent():
    assert _t({"word": "взорв"})[0] == 0.5                                   # the line's word begins with it
    assert _t({"word": "отрицали"}, "Москва сначала всё отрицала.")[0] == 1.5  # the same stem, another ending
    # the exact form wins over an earlier word that merely begins with it
    assert _t({"word": "взрыв"}, "Взрывов много, взрыв один.")[0] == 1.0
    assert wt.find(["Взрывов", "много,", "взрыв", "один."], "взрыв") == (2, 2)
    assert wt.find(["Взрывов", "много"], "взрыв") == (0, 0)
    with pytest.raises(wt.WordError, match="not in the scene's line"):
        _t({"word": "во"})                              # too short to be a prefix of «взорвал»


def test_a_phrase_matches_its_first_word_for_the_start_and_its_last_for_the_end():
    assert _t({"word": "первую бомбу"})[0] == 1.0
    t, events = _t({"word": "первую бомбу", "edge": "end"})
    assert t == 1.9 and events[0]["matched"] == "первую бомбу"


def test_times_are_clamped_to_the_scene():
    t, events = _t({"word": "СССР", "shift": -1.0}, dur=3.0)
    assert t == 0.0 and events[0]["clamped_from"] == -1.0
    assert _t({"word": "видят", "shift": 2.0}, dur=5.0)[0] == 5.0
    assert "clamped_from" not in _t({"word": "взорвал"}, dur=3.0)[1][0]


def test_nested_params_plates_sfx_and_sheet_t_are_resolved_numbers_stay():
    params = {"flashT": {"word": "взорвал"}, "eyeT": -9, "zoom": 1.15, "word": "СЛЫШНО",
              "trace": {"t": {"word": "первую"}, "dur": 2.0},
              "plates": [{"lines": ["БОМБА"], "x": 108, "y": 30, "t": {"word": "бомбу", "edge": "end"}},
                         {"lines": ["ДВА"], "t": 0.3}],
              "title": {"word": "ЦЕНА", "x": 10}}                 # a scene's own dict with `word`: not a reference
    sc = _scene(LINE, params, sheet_t={"word": "видят"},
                sfx=["wind", {"sound": "boom", "at": {"word": "взорвал", "shift": 0.1}, "level": 16}, {"sound": "hum", "at": 1.2}])
    before = copy.deepcopy(sc)
    out, events = wt.resolve_scene(sc, _words(LINE), 6.0)
    assert sc == before, "the storyboard scene itself is not changed"
    p = out["visual"]["params"]
    assert p["flashT"] == 0.5 and p["trace"] == {"t": 1.0, "dur": 2.0}
    assert p["plates"][0]["t"] == 1.9 and p["plates"][1]["t"] == 0.3
    assert (p["eyeT"], p["zoom"], p["word"], p["title"]) == (-9, 1.15, "СЛЫШНО", {"word": "ЦЕНА", "x": 10})
    assert out["sfx"] == ["wind", {"sound": "boom", "at": 0.6, "level": 16}, {"sound": "hum", "at": 1.2}]
    assert out["sheet_t"] == 4.5
    assert [e["path"] for e in events] == ["params.flashT", "params.trace.t", "params.plates[0].t", "sfx[1].at", "sheet_t"]
    assert all(e["source"] == "voice" for e in events)


def test_a_scene_without_references_is_returned_as_the_same_object():
    sc = _scene(LINE, {"flashT": 2.4, "plates": [{"lines": ["A"], "t": 0.6}]}, sfx=[{"sound": "boom", "at": 2.4}], sheet_t=3.0)
    out, events = wt.resolve_scene(sc, _words(LINE), 5.0)
    assert out is sc and events == []
    assert not wt.has_refs(sc)
    variant = {"beats": [sc], "hold_sec": 1.5, "endcard": False}
    tl = {"beats": [{"start": 0.0, "end": 5.0}], "words": _words(LINE)}
    assert wt.resolve_variant(variant, tl) == (variant, []) and wt.resolve_variant(variant, tl)[0] is variant


def test_unknown_word_names_the_path_and_a_misspelled_key_is_an_error():
    with pytest.raises(wt.WordError, match=r"params\.flashT: word «ракета» is not in the scene's line"):
        wt.resolve_scene(_scene(LINE, {"flashT": {"word": "ракета"}}), _words(LINE))
    errors = []
    out, _ = wt.resolve_scene(_scene(LINE, {"aT": {"word": "ракета"}, "bT": {"word": "бомбу", "shft": 1, "nth": 1}}), _words(LINE), errors=errors)
    assert len(errors) == 2 and "unknown key ['shft']" in errors[1]
    assert out["visual"]["params"] == {"aT": 0.0, "bT": 0.0}


def _variant(scenes, **kw):
    sb = {"id": "t", "title": "t", "goal": "g", "facts": [], "hold_sec": 1.5, "scenes": scenes, **kw}
    return storyboard.to_variant(sb), sb


def _timeline(beats, wps=2.0):
    """A preview-like timeline of the beats (voice.preview without the silent audio file)."""
    text, spans = voice._voice_spans(beats)
    starts, ends, duration = voice.estimated_timings(text, wps)
    said = voice.spoken_words(beats, text, spans, starts, ends)
    text, spans, starts, ends = voice.retime_to_captions(beats, text, spans, starts, ends)
    return {**voice._timeline(text, spans, starts, ends, duration), **({"spoken": said} if said else {})}


def test_with_a_voice_the_time_comes_from_the_real_words_of_that_scene():
    v, _ = _variant([_scene("Сначала было тихо.", {"aT": {"word": "тихо"}}),
                     _scene("Потом СССР взорвал бомбу.", {"flashT": {"word": "взорвал"}, "plates": [{"lines": ["A"], "t": {"word": "бомбу", "edge": "end"}}]},
                            sfx=[{"sound": "boom", "at": {"word": "взорвал"}}])])
    tl = _timeline(v["beats"])
    out, events = wt.resolve_variant(v, tl)
    by = {w["text"]: w for w in tl["words"]}
    start = tl["beats"][1]["start"]
    assert out["beats"][1]["visual"]["params"]["flashT"] == pytest.approx(by["взорвал"]["start"] - start, abs=1e-3)
    assert out["beats"][1]["visual"]["params"]["plates"][0]["t"] == pytest.approx(by["бомбу."]["end"] - start, abs=1e-3)
    assert out["beats"][1]["sfx"][0]["at"] == out["beats"][1]["visual"]["params"]["flashT"]
    assert v["beats"][1]["visual"]["params"]["flashT"] == {"word": "взорвал"}, "the plan keeps the reference"
    ev = [e for e in events if e["path"] == "params.flashT"][0]
    assert ev["scene"] == 2 and ev["source"] == "voice" and ev["at"] == pytest.approx(by["взорвал"]["start"], abs=1e-3)
    # the same storyboard on a slower voice: the event moves with the word, nothing is edited
    slow = _timeline(v["beats"], wps=1.0)
    again, _ = wt.resolve_variant(v, slow)
    assert again["beats"][1]["visual"]["params"]["flashT"] == pytest.approx(2 * out["beats"][1]["visual"]["params"]["flashT"], abs=0.01)
    # the sound mix reads the same resolved seconds
    cue = sfx.cues(v, tl)[0]
    assert cue["t"] == pytest.approx(by["взорвал"]["start"], abs=1e-3) and cue["scene"] == 2
    # the last scene is held for hold_sec: an event may sit in the hold
    late, _ = wt.resolve_variant({**v, "beats": [v["beats"][0], {**v["beats"][1], "sfx": [{"sound": "boom", "at": {"word": "бомбу", "edge": "end", "shift": 1.0}}]}]}, tl)
    assert late["beats"][1]["sfx"][0]["at"] == pytest.approx(by["бомбу."]["end"] - start + 1.0, abs=1e-3)


def test_the_word_is_the_spoken_one_when_the_scene_has_a_voice_text():
    scenes = [_scene("Хук.", {}),
              _scene("29 августа 1949-го СССР взорвал бомбу", {"flashT": {"word": "взорвал"}, "numT": {"word": "сорок"}},
                     voice_text="Двадцать девятого августа сорок девятого СССР взорвал бомбу")]
    v, _ = _variant(scenes)
    tl = _timeline(v["beats"])
    assert list(tl["spoken"]) == ["1"] and tl["spoken"]["1"][3]["text"] == "сорок"
    start = tl["beats"][1]["start"]
    out, events = wt.resolve_variant(v, tl)
    p = out["beats"][1]["visual"]["params"]
    assert p["numT"] == pytest.approx(tl["spoken"]["1"][3]["start"] - start, abs=1e-3)
    assert p["flashT"] == pytest.approx(tl["spoken"]["1"][6]["start"] - start, abs=1e-3)
    assert {e["source"] for e in events} == {"voice"}
    # an old run keeps no spoken word times: the words are spread over the real span of the line
    old = {k: x for k, x in tl.items() if k != "spoken"}
    out2, events2 = wt.resolve_variant(v, old)
    assert {e["source"] for e in events2} == {"voice~"}
    assert out2["beats"][1]["visual"]["params"]["flashT"] == pytest.approx(p["flashT"], abs=0.4)
    # the caption spelling is not what is said
    bad, _ = _variant([scenes[0], {**scenes[1], "visual": {"template": "title", "params": {"t": {"word": "1949-го"}}}}])
    with pytest.raises(wt.WordError, match="scene 2: params.t: word «1949-го» is not in the scene's line"):
        wt.resolve_variant(bad, tl)


def test_a_revoiced_scene_keeps_the_spoken_words_of_the_others_in_step():
    beats = [{"text": "Раз два.", "voice_text": "Раз, два."}, {"text": "3 четыре.", "voice_text": "Три четыре."},
             {"text": "5 шесть.", "voice_text": "Пять шесть."}]
    tl = _timeline(beats)
    tl["audio"] = "voice.wav"
    new_words = [{"text": "3", "start": 0.1, "end": 0.5, "char": 0}, {"text": "четыре.", "start": 0.6, "end": 1.4, "char": 2}]
    new_spoken = [{"text": "Три", "start": 0.1, "end": 0.5}, {"text": "четыре.", "start": 0.6, "end": 1.4}]
    out = splice.splice_timeline(tl, 1, new_words, 0.1, 6, 30, len("3 четыре."), len("3 четыре."), "voice.wav", new_spoken)
    assert out["spoken"]["0"] == tl["spoken"]["0"]
    assert out["spoken"]["1"][0]["start"] == out["words"][2]["start"]
    assert out["spoken"]["2"][0]["start"] == pytest.approx(tl["spoken"]["2"][0]["start"] + 0.2, abs=1e-3)
    assert "1" not in splice.splice_timeline(tl, 1, new_words, 0.1, 6, 30, 9, 9, "voice.wav")["spoken"]


def test_estimate_mode_puts_the_event_at_the_words_place_in_the_line():
    sc = _scene("один два три четыре пять шесть", {"aT": {"word": "один"}, "bT": {"word": "четыре"}, "cT": {"word": "шесть", "edge": "end"}})
    out, events = wt.resolve_estimated(sc, 2.0)            # 6 words at 2 words/s = 3 s
    p = out["visual"]["params"]
    assert p["aT"] == 0.0 and p["cT"] == pytest.approx(3.0 - 3.0 / 31, abs=0.01)
    assert 1.2 < p["bT"] < 1.8
    assert all(e["source"] == "estimate" for e in events)
    fast, _ = wt.resolve_estimated(sc, 3.0)
    assert fast["visual"]["params"]["bT"] == pytest.approx(p["bT"] * 2 / 3, abs=0.01)
    slow, _ = wt.resolve_estimated({**sc, "voice_speed": 0.5}, 2.0)
    assert slow["visual"]["params"]["bT"] == pytest.approx(p["bT"] * 2, abs=0.01)
    plain = _scene("один два", {"aT": 0.4})
    assert wt.resolve_estimated(plain, 2.0) == (plain, [])


def _lint(scenes):
    """Lint of a tiny storyboard; the «too short a video» issue is not what these tests are about."""
    v, sb = _variant(scenes)
    res = storyboard.lint(v, sb)
    res["issues"] = [i for i in res["issues"] if "тривалості" not in i]
    return {**res, "ok": not res["issues"]}


def test_lint_fails_on_a_word_that_is_not_in_the_line_and_hints_at_hand_tuned_times():
    hook = _scene("Взрыв можно спрятать?", {})
    ok = _lint([hook, _scene("СССР взорвал первую бомбу.", {"flashT": {"word": "взорвал"}}, sfx=[{"sound": "boom", "at": {"word": "бомбу"}}],
                             sheet_t={"word": "бомбу", "edge": "end"})])
    assert ok["ok"] and not ok["warnings"]
    res = _lint([hook, _scene("СССР взорвал первую бомбу.", {"flashT": {"word": "ракету"}, "plates": [{"lines": ["A"], "t": {"word": "луна"}}]},
                              sfx=[{"sound": "boom", "at": {"word": "гром"}}], sheet_t={"word": "марс"})])
    assert not res["ok"]
    issues = [i for i in res["issues"] if "is not in the scene's line" in i]
    assert len(issues) == 4 and all(i.startswith("scene2: ") for i in issues)
    assert any("params.flashT: word «ракету»" in i for i in issues) and any("sfx[0].at: word «гром»" in i for i in issues)
    assert any("sheet_t: word «марс»" in i for i in issues)
    # hand-tuned numbers: a hint, not an error; -9 / 0 («never», «from the start») are not hinted
    res = _lint([hook, _scene("СССР взорвал первую бомбу.", {"flashT": 2.4, "eyeT": -9, "planeT": 0.0, "zoom": 1.15, "darkT": 9,
                                                            "trace": {"t": 0.4}, "plates": [{"lines": ["A"], "y": 30, "t": 0.6}]},
                              sfx=[{"sound": "boom", "at": 2.4}, "wind"])])
    assert res["ok"]
    hint = [w for w in res["warnings"] if "set by hand" in w]
    assert len(hint) == 1 and "in 1 scene(s) (scene2: " in hint[0]
    assert "darkT" not in hint[0], "a time past the end of the scene is a «never» mark"
    assert "flashT: 2.4" in hint[0] and "plates[0].t: 0.6" in hint[0] and "sfx[0].at: 2.4" in hint[0]
    assert "eyeT" not in hint[0] and "planeT" not in hint[0] and "trace" not in hint[0] and "zoom" not in hint[0]
