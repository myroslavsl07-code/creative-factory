"""Scene sounds: where a cue lands, how loud it is under the voice, what lint refuses. No network, no earshot."""
import numpy as np

from factory import loudness, sfx, splice

SR = splice.SR


def _tone(sec: float, amp: float, hz: float = 440.0) -> np.ndarray:
    t = np.arange(int(sec * SR)) / SR
    return (amp * np.sin(2 * np.pi * hz * t)).astype(np.float32)


def test_a_cue_lands_at_its_scene_time_and_a_loop_fills_the_scene():
    variant = {"beats": [{"text": "a"}, {"text": "b", "sfx": ["door knock", {"sound": "wind", "at": 0.5, "loop": True, "level": 20}]}]}
    timeline = {"beats": [{"start": 0.0, "end": 2.0}, {"start": 2.0, "end": 5.0}]}
    knock, wind = sfx.cues(variant, timeline)
    assert (knock["t"], knock["dur"], knock["source"], knock["scene"]) == (2.0, None, "earshot", 2)
    assert (wind["t"], wind["dur"], wind["loop"], wind["level"]) == (2.5, 2.5, True, 20.0)


def test_a_sound_sits_the_asked_number_of_db_under_the_voice_and_the_voice_is_untouched():
    voice = _tone(3.0, 0.2)
    voice_db = loudness.active_db(voice, SR)
    loud_sound = _tone(1.0, 0.9, 200.0)                 # far louder than the voice before the mix
    cue = {"t": 1.0, "dur": None, "loop": False, "level": None}
    bed = sfx.bed([(cue, loud_sound)], voice_db, len(voice), under_db=12.0)
    assert abs((voice_db - loudness.active_db(bed, SR)) - 12.0) < 0.5
    assert not bed[:int(0.9 * SR)].any() and not bed[int(2.1 * SR):].any()     # only where the cue is
    mix = sfx.mixed(voice, bed)
    assert np.allclose(mix[:int(0.9 * SR)], voice[:int(0.9 * SR)])               # the voice keeps its level
    assert np.abs(mix).max() <= 0.97


def test_a_short_sound_loops_to_fill_its_length_and_fades_at_both_ends():
    cue = {"t": 0.0, "dur": 2.0, "loop": True, "level": 10.0}
    bed = sfx.bed([(cue, _tone(0.3, 0.5))], -20.0, int(2.5 * SR))
    assert bed[int(1.9 * SR):int(1.95 * SR)].any() and not bed[int(2.0 * SR) + 1:].any()
    assert abs(bed[0]) < 1e-4 and abs(bed[int(2.0 * SR) - 1]) < 1e-3


def test_lint_refuses_a_sound_without_words_a_russian_description_and_an_unknown_source():
    variant = {"beats": [{"text": "a", "sfx": [{"at": 1}, {"sound": "обвал"}, {"sound": "rockfall", "source": "youtube"},
                                             {"sound": "wind", "level": 90}, "footsteps on gravel"]}]}
    found = sfx.problems(variant)
    assert len(found) == 4 and "English" in found[1] and "youtube" in found[2]


def test_two_descriptions_never_share_a_file_and_a_source_is_part_of_the_name(tmp_path):
    assert sfx.slug("Rockfall, big boulders!") != sfx.slug("rockfall big boulders")
    f = sfx.folder(tmp_path) / f"{sfx.slug('openverse:rockfall')}.wav"
    f.parent.mkdir(parents=True)
    splice.write_wav(f, _tone(0.2, 0.3))
    assert sfx.cached(tmp_path, "rockfall", "openverse") == f and sfx.cached(tmp_path, "rockfall", "earshot") is None


def test_a_click_never_spikes_over_the_voice():
    voice_db = -20.0
    click = np.zeros(SR, np.float32)
    click[::4410] = 1.0                                  # ten sharp ticks: almost no energy, a full-scale peak
    click += _tone(1.0, 0.002)
    cue = {"t": 0.0, "dur": None, "loop": False, "level": 6.0}
    bed = sfx.bed([(cue, click)], voice_db, SR)
    assert 20 * np.log10(np.abs(bed).max()) <= voice_db + sfx.PEAK_OVER_VOICE_DB + 0.1


def test_the_ears_verdict_reads_the_first_z_of_a_match_and_names_a_wrong_sound():
    said = '{"summary": "x", "query": "a goat", "z": 3.4, "results": [{"z": 3.4}], "closest_vocab": [{"term": "a", "z": 9.0}]}'
    assert sfx._fit_z(said) == 3.4 and sfx.verdict(3.4) == "ok"
    assert sfx.verdict(2.2) == "weak" and sfx.verdict(0.6) == "NOT THIS SOUND" and sfx.verdict(None) == "not heard"
    assert sfx._fit_z("not json") is None
