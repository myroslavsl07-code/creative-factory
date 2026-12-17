from factory import storyboard, voice
from factory.translit import norm_letters, norm_words
from factory.espeech_tts import score


def _beats():
    return [{"role": "scene1", "text": "ITER: из 50 мегаватт получить 500.", "voice_text": "ИТЭР: из пятидесяти мегаватт получить пятьсот."},
            {"role": "scene2", "text": "А рекорд — WEST: 22 минуты."}]


def test_voice_text_reaches_engine_captions_keep_text():
    sb = {"scenes": [{"kind": "screen", "text": "WEST: 22 минуты.", "voice_text": "Вест: двадцать две минуты.",
                      "visual": {"template": "x"}}]}
    b = storyboard.to_variant(sb)["beats"][0]
    assert b["text"] == "WEST: 22 минуты." and voice.spoken_of(b) == "Вест: двадцать две минуты."
    text, _ = voice._voice_spans([b])
    assert text == "Вест: двадцать две минуты."


def test_lint_checks_digits_in_voice_text():
    sb = {"facts": ["22"], "scenes": [{"kind": "screen", "text": "WEST: 22 минуты.", "voice_text": "Вест: 23 минуты."}]}
    v = storyboard.to_variant(sb)
    assert any("23" in i for i in storyboard.lint(v, sb)["issues"])


def test_word_count_mismatch_maps_inside_scene(tmp_path):
    beats = _beats()
    tl = voice.preview(beats, tmp_path, 2.0)
    words = tl["words"]
    assert [w["text"] for w in words][:3] == ["ITER:", "из", "50"]
    assert len(words) == len(" ".join(b["text"] for b in beats).split())
    b0, b1 = tl["beats"]
    n0 = len(beats[0]["text"].split())
    for w in words[:n0]:
        assert b0["start"] - 1e-6 <= w["start"] <= w["end"] <= b0["end"] + 1e-6
    for a, b in zip(words, words[1:]):
        assert a["start"] <= b["start"] + 1e-6
    assert words[n0]["start"] >= words[n0 - 1]["end"] - 1e-6        # no drift into the next scene


def test_intelligibility_latin_vs_cyrillic():
    assert norm_letters("ITER") == norm_letters("итер")
    assert norm_words("WEST: 22") == norm_words("Вест 22")
    assert score("ITER из 50", "Итер из 50.") == 1.0


def test_digits_heard_match_spelled_numbers():
    from factory.translit import number_words
    assert number_words(1957) == "тысяча девятьсот пятьдесят семь"
    assert score("двадцать два рубля", "22 рубля") == 1.0
    assert score("пятьсот мегаватт", "500 мегаватт") == 1.0


def test_strict_word_score():
    assert score("Токамак — тороидальная камера", "Токомаг троидальная камера") < 0.7
    assert score("ИТЭР", "и тэрф") == 0.0
    assert score("ITER", "итер") == 1.0
    assert score("токамак", "токомаг") == 0.0


def test_numeral_gender_folds():
    from factory.translit import norm_words, word_score
    assert norm_words("двадцать две") == norm_words("22")
    assert norm_words("одна одно обе") == ["один", "один", "оба"]
    assert word_score("двадцать две тысячи", "22000") == 1.0


def test_draft_take_cache_keeps_the_chosen_take(tmp_path, monkeypatch):
    """A line voiced once with the free voice is not voiced again: same line and settings = same key."""
    import numpy as np
    from factory import espeech_tts as tts
    monkeypatch.setattr(tts, "TAKE_CACHE", tmp_path)
    ref = tmp_path / "ref.wav"
    ref.write_bytes(b"sample")
    key = tts.take_key("Бомбой можно копать.", 1.0, 7, 3, 32, str(ref))
    assert key == tts.take_key("Бомбой можно копать.", 1.0, 7, 3, 32, str(ref))
    assert key != tts.take_key("Бомбой можно копать!", 1.0, 7, 3, 32, str(ref))      # another line
    assert key != tts.take_key("Бомбой можно копать.", 0.9, 7, 3, 32, str(ref))      # another tempo
    assert key != tts.take_key("Бомбой можно копать.", 1.0, 7, 3, 64, str(ref))      # other diffusion steps
    assert tts.take_load(key) is None
    wav = np.linspace(-0.5, 0.5, 2400, dtype="float32")
    stamped = {"text": " Бомбой можно копать.", "chunks": [{"text": " Бомбой", "timestamp": (0.0, 0.4)},
                                                          {"text": " можно", "timestamp": (0.4, 0.7)},
                                                          {"text": " копать.", "timestamp": (0.7, None)}]}
    tts.take_save(key, 0.97, wav, 24000, stamped)
    sc, got, sr, st = tts.take_load(key)
    assert (sc, sr) == (0.97, 24000) and np.array_equal(got, wav)
    assert [c["timestamp"] for c in st["chunks"]] == [[0.0, 0.4], [0.4, 0.7], [0.7, None]]
    words = tts.word_times(st, "Бомбой можно копать.", 0.0, 0.1)       # the kept stamps still time the words
    assert [w["text"] for w in words] == ["Бомбой", "можно", "копать."]
    ref.write_bytes(b"another sample, longer")                          # a new voice sample: the old take is not used
    assert tts.take_key("Бомбой можно копать.", 1.0, 7, 3, 32, str(ref)) != key
