"""factory/voicelib.py on a tiny made-up corpus laid out like Russian LibriSpeech."""
import json

import numpy as np

from factory import voicelib


def _voice(f0, sec=8.0, sr=16000, noise=0.0005):
    t = np.arange(int(sec * sr)) / sr
    env = (np.sin(2 * np.pi * 2.5 * t) > -0.3).astype(float)           # syllables and short pauses
    x = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in range(1, 6)) * 0.15 * env
    return (x + np.random.default_rng(int(f0)).normal(0, noise, len(t))).astype("float32")


def test_build_keeps_a_spread_of_clean_men_and_women(tmp_path):
    src = tmp_path / "ruls"
    (src / "train").mkdir(parents=True)
    (src / "BOOKS.TXT").write_text(";x\n2145\t| Поэмы | Poemi | https://librivox.org/poemi/\n", encoding="utf-8")
    rows = [";x"]
    lines = []
    for rid, g, f0 in (("11", "M", 110), ("12", "M", 140), ("13", "F", 210), ("14", "F", 260), ("15", "M", 125)):
        rows.append(f"2145 | - | ALL | {rid} | Reader {rid} | {g} | train")
        d = src / "train" / "audio" / rid / "2145"
        d.mkdir(parents=True)
        noise = 0.05 if rid == "15" else 0.0005                     # a noisy recording is left out
        for k in range(3):
            voicelib.write_wav(d / f"u{k}.wav", _voice(f0, noise=noise), 16000)
            lines.append(json.dumps({"audio_filepath": f"audio/{rid}/2145/u{k}.wav", "duration": 8.0,
                                     "text_no_preprocessing": "раз два три четыре пять шесть семь восемь девять десять одиннадцать",
                                     "text": "x", "score": -0.1}, ensure_ascii=False))
    (src / "CHAPTERS_READERS.TXT").write_text("\n".join(rows), encoding="utf-8")
    (src / "train" / "manifest.json").write_text("\n".join(lines), encoding="utf-8")
    out = voicelib.build(src, n=4, min_minutes=0.1, min_snr=20, out=tmp_path / "v", index_file=tmp_path / "v.yaml")
    ids = {v["id"].split("_")[1] for v in out}
    assert ids == {"11", "12", "13", "14"}
    assert {v["gender"] for v in out} == {"male", "female"}
    m = {v["id"].split("_")[1]: v["pitch_hz"] for v in out}
    assert abs(m["11"] - 110) < 8 and abs(m["14"] - 260) < 15
    assert (tmp_path / "v" / f"{out[0]['id']}.txt").read_text(encoding="utf-8").startswith("раз два")


def test_best_stretch_finds_clean_speech_between_pauses():
    sr = 24000
    t = np.arange(int(60 * sr)) / sr
    env = (np.sin(2 * np.pi * 0.25 * t) > -0.6).astype(float)
    x = (sum(np.sin(2 * np.pi * 120 * k * t) / k for k in range(1, 6)) * 0.15 * env
         + np.random.default_rng(1).normal(0, 0.0005, len(t))).astype("float32")
    seg, m = voicelib.best_stretch(x, sr, skip=5)
    assert 8.0 <= len(seg) / sr <= 12.0 and abs(m["f0"] - 120) < 6 and m["snr"] > 30


def test_long_pauses_inside_a_sample_are_cut_and_speech_is_kept():
    sr = 24000
    t = np.arange(sr * 10) / sr
    x = (np.sin(2 * np.pi * 150 * t) * 0.2 * ((t % 2) < 1)).astype("float32")      # 1 s of voice, 1 s of pause
    y = voicelib.tightened(x, sr)
    assert 5.4 < len(y) / sr < 6.2                               # 5 s of voice kept, the pauses ~0.16 s
    assert (np.abs(y) > 0.1).sum() >= (np.abs(x) > 0.1).sum() * 0.98


def test_a_peaky_line_reaches_the_level_of_the_others_without_clipping():
    from factory import loudness
    sr = 24000
    t = np.arange(sr * 2) / sr
    x = (0.02 * np.sin(2 * np.pi * 150 * t)).astype("float32")
    x[::6000] = 0.2                                                  # a few sharp peaks, 20 dB over the voice
    y = loudness.leveled(x, sr, -20.0)
    assert abs(loudness.active_db(y, sr) + 20.0) < 1.5 and np.abs(y).max() <= 0.971
