"""A library of REAL free voices for the local voice (ESpeech clones the voice of a short sample).

User, 20.12.2026: «надо побольше библиотеку голосов ... чтобы они были не без фильтров, а просто именно голоса».
So a character gets a voice of its own, not the narrator's voice with its pitch moved.

Source: Russian LibriSpeech (OpenSLR SLR96, NVIDIA 2020): LibriVox audiobooks, Public Domain in the USA,
about 98 h by many volunteer readers, with the reader's gender in CHAPTERS_READERS.TXT.

    python -m factory voices build D:/creative-factory/voices_src [--n 16]

For every reader: the best-aligned clean sentences of 7–12 s are measured (noise floor, level, pitch, pace);
the cleanest one becomes the reader's sample. Then a spread of readers is kept: men and women, low to high
voices, so that a cast can be voiced by different people. Written to library/voices_local/ru/:
<id>.wav (24 kHz mono, trimmed, one level) + <id>.txt (what is said: ESpeech needs it) and
library/voices_local.yaml (who, what kind of voice, where from). Only numpy (WAV via the stdlib).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "library" / "voices_local" / "ru"
INDEX = ROOT / "library" / "voices_local.yaml"
SR = 24000


def read_wav(path: Path):
    """(mono float32 in -1..1, sample rate) of a 16-bit PCM WAV."""
    import wave
    import numpy as np
    with wave.open(str(path), "rb") as w:
        sr, ch, raw = w.getframerate(), w.getnchannels(), w.readframes(w.getnframes())
    x = np.frombuffer(raw, "<i2").astype("float32") / 32768.0
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr


def write_wav(path: Path, x, sr: int) -> None:
    import wave
    import numpy as np
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def readers(src: Path) -> dict[str, dict]:
    """READER_ID -> {name, gender} from CHAPTERS_READERS.TXT (a `|` table, `;` comments)."""
    out = {}
    for line in (src / "CHAPTERS_READERS.TXT").read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip() or line.startswith(";"):
            continue
        cols = [c.strip() for c in line.split("|")]
        if len(cols) >= 6 and cols[3].isdigit():
            out[cols[3]] = {"name": cols[4], "gender": {"m": "male", "f": "female"}.get(cols[5][:1].lower(), cols[5])}
    return out


def books(src: Path) -> dict[str, dict]:
    out = {}
    for line in (src / "BOOKS.TXT").read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip() or line.startswith(";"):
            continue
        cols = [c.strip() for c in re.split(r"\s*\|\s*", line)]
        if cols and cols[0].isdigit():
            out[cols[0]] = {"title": cols[1] if len(cols) > 1 else "", "url": cols[-1] if cols[-1].startswith("http") else ""}
    return out


def utterances(src: Path):
    """Every line of every manifest: (reader, book, wav path, duration, text, alignment score)."""
    for man in sorted(src.glob("*/manifest.json")):
        for line in man.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            parts = d["audio_filepath"].split("/")          # audio/<reader>/<book>/<file>.wav
            yield parts[1], parts[2], man.parent / d["audio_filepath"], d["duration"], \
                d.get("text_no_preprocessing") or d["text"], d.get("score", 0.0)


def measure(wav, sr: int) -> dict:
    """Noise floor and speech level (dB of 30 ms frames), clean = their distance; pitch (Hz, median of the
    voiced frames by autocorrelation); clipping share."""
    import numpy as np
    x = wav.astype("float64")
    n = int(0.03 * sr)
    frames = x[: len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-9)
    floor, level = np.percentile(db, 10), np.percentile(db, 90)
    f0s = []
    lo, hi = int(sr / 400), int(sr / 70)
    for f, d in zip(frames, db):
        if d < level - 12:
            continue
        f = f - f.mean()
        ac = np.correlate(f, f, "full")[n - 1:]
        if ac[0] <= 0:
            continue
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / ac[0] > 0.45:
            f0s.append(sr / k)
    return {"snr": round(float(level - floor), 1), "level": round(float(level), 1),
            "f0": round(float(np.median(f0s)), 1) if len(f0s) > 8 else 0.0,
            "clip": round(float((np.abs(x) > 0.985).mean()), 5)}


def trimmed(wav, sr: int):
    """Silence cut to 0.15 s at both ends, resampled to 24 kHz, at one level (-20 dBFS RMS of the speech)."""
    import numpy as np
    loud = np.flatnonzero(np.abs(wav) > 0.02 * np.abs(wav).max())
    pad = int(0.15 * sr)
    if len(loud):
        wav = wav[max(0, loud[0] - pad): loud[-1] + pad]
    if sr != SR:
        t_old = np.arange(len(wav)) / sr
        wav = np.interp(np.arange(int(len(wav) * SR / sr)) / SR, t_old, wav)
    wav = tightened(wav, SR)
    rms = np.sqrt((wav ** 2).mean()) + 1e-9
    wav = wav * (10 ** (-20 / 20) / rms)
    return np.clip(wav, -0.99, 0.99).astype("float32")


def tightened(wav, sr: int, keep: float = 0.16, longer: float = 0.24):
    """Pauses inside the sample cut to `keep` s: ESpeech copies the pace of its sample, and an audiobook reader
    (poems above all) pauses long; with the pauses left in, every cloned line came out 1.6–1.9 times slower
    than the narrator (ep02, 21.12.2026). The words themselves are not touched: the voice stays the same."""
    import numpy as np
    n = int(0.01 * sr)
    fr = wav[: len(wav) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    quiet = db < max(np.percentile(db, 10) + 10, db.max() - 38)
    out, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j] == quiet[i]:
            j += 1
        seg = wav[i * n: j * n]
        if quiet[i] and (j - i) * n > longer * sr:
            half = int(keep * sr / 2)
            seg = np.concatenate([seg[:half], seg[-half:]])
        out.append(seg)
        i = j
    out.append(wav[len(quiet) * n:])
    return np.concatenate(out).astype("float32")


def retighten(index_file: Path = INDEX) -> None:
    """Pauses of every library sample cut (in place) and its pace measured again (words of its .txt / seconds)."""
    import yaml
    voices = (yaml.safe_load(index_file.read_text(encoding="utf-8")) or {}).get("ru") or []
    for v in voices:
        path = ROOT / v["file"]
        wav, sr = read_wav(path)
        new = tightened(wav, sr)
        write_wav(path, new, sr)
        txt = path.with_suffix(".txt")
        if txt.exists():
            v["pace_wps"] = round(len(txt.read_text(encoding="utf-8").split()) / (len(new) / sr), 2)
        print(f"  {v['id']:16s} {len(wav) / sr:5.1f} s -> {len(new) / sr:5.1f} s  pace {v.get('pace_wps')}")
    text = index_file.read_text(encoding="utf-8")
    head = "".join(line + "\n" for line in text.splitlines() if line.startswith("#"))
    index_file.write_text(head + yaml.safe_dump({"ru": voices}, allow_unicode=True, sort_keys=False), encoding="utf-8")


def pick(cands: list[dict], n: int) -> list[dict]:
    """A spread of voices: half men, half women (as many as there are), each side from low to high pitch."""
    out = []
    for gender in ("male", "female"):
        side = sorted((c for c in cands if c["gender"] == gender and c["f0"]), key=lambda c: c["f0"])
        want = min(len(side), n // 2 + (n % 2 if gender == "male" else 0))
        if not want:
            continue
        # cut the pitch range into `want` bands and take the cleanest voice of each band
        for b in range(want):
            band = side[b * len(side) // want: (b + 1) * len(side) // want] or side[-1:]
            out.append(max(band, key=lambda c: c["snr"]))
    return out


def build(src: Path, n: int = 16, min_sec: float = 7.0, max_sec: float = 12.0, min_snr: float = 32.0,
          min_minutes: float = 10.0, out: Path = OUT, index_file: Path = INDEX) -> list[dict]:
    import yaml
    who, bk = readers(src), books(src)
    by_reader: dict[str, list] = {}
    total: dict[str, float] = {}
    for r, b, path, dur, text, sc in utterances(src):
        total[r] = total.get(r, 0.0) + dur
        if min_sec <= dur <= max_sec and not re.search(r"\d", text) and len(text.split()) >= 10:
            by_reader.setdefault(r, []).append((sc, b, path, dur, text))
    cands = []
    for r, items in by_reader.items():
        if total.get(r, 0) < min_minutes * 60 or r not in who:
            continue
        best = None
        for _sc, b, path, dur, text in sorted(items, key=lambda i: -i[0])[:8]:     # the best-aligned lines
            wav, sr = read_wav(path)
            m = measure(wav, sr)
            if m["clip"] > 0.0005:
                continue
            if best is None or m["snr"] > best["snr"]:
                best = {**m, "reader": r, "book": b, "path": path, "dur": dur, "text": text,
                        "pace": round(len(text.split()) / dur, 2)}
        if best and best["snr"] >= min_snr:
            cands.append({**best, **who[r], "minutes": round(total[r] / 60)})
    chosen = pick(cands, n)
    out.mkdir(parents=True, exist_ok=True)
    index = []
    for c in chosen:
        vid = f"{'m' if c['gender'] == 'male' else 'f'}{int(c['f0'])}_{c['reader']}"
        wav, sr = read_wav(c["path"])
        write_wav(out / f"{vid}.wav", trimmed(wav, sr), SR)
        (out / f"{vid}.txt").write_text(c["text"].strip() + "\n", encoding="utf-8")
        b = bk.get(c["book"], {})
        index.append({"id": vid, "file": f"library/voices_local/ru/{vid}.wav", "gender": c["gender"],
                      "pitch_hz": c["f0"], "pace_wps": c["pace"], "clean_db": c["snr"],
                      "reader": c["name"], "librivox_reader_id": int(c["reader"]), "book": b.get("title", ""),
                      "book_url": b.get("url", ""), "minutes_in_corpus": c["minutes"]})
    head = ("# Free local voices (ESpeech clones a voice from its sample): real readers, no filters.\n"
            "# Source: Russian LibriSpeech, OpenSLR SLR96 (NVIDIA 2020) = LibriVox recordings, Public Domain in the USA.\n"
            "# Made by `python -m factory voices build <RuLS folder>` (factory/voicelib.py). `archetype` and `approved`\n"
            "# are set after the user listens (library/voices_local/ru/_samples/).\n")
    index_file.write_text(head + yaml.safe_dump({"ru": index}, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"readers measured: {len(cands)} clean of {len(by_reader)}; kept {len(index)} -> {out}")
    for v in index:
        print(f"  {v['id']:14s} {v['gender']:6s} {v['pitch_hz']:6.1f} Hz  {v['pace_wps']:.2f} w/s  clean {v['clean_db']} dB  {v['reader']}")
    return index


SAMPLE = ("Ночь опустилась на свалку. Где-то вдалеке гудел завод, а старик всё сидел у костра и молчал. "
          "Ну что, малыш, — сказал он наконец, — посмотрим, на что ты способен!")


def audition(text: str = SAMPLE, index_file: Path = INDEX) -> Path:
    """Every library voice says the same lines (ESpeech in .venv-tts on the GPU, Whisper checks each take):
    _samples/<id>.wav to listen to one by one, _samples/all.wav one after another (in the order of
    voices_local.yaml), _samples/scores.txt what Whisper heard. Nothing is pitched or filtered."""
    import subprocess
    import os
    import numpy as np
    import yaml
    from .espeech_voice import VENV_PY
    voices = (yaml.safe_load(index_file.read_text(encoding="utf-8")) or {}).get("ru") or []
    sdir = OUT / "_samples"
    sdir.mkdir(parents=True, exist_ok=True)
    job = {"ref": str((ROOT / voices[0]["file"]).resolve()), "speed": 1.0, "gap": 1.2, "takes": 2, "nfe": 32,
           "cache": False,
           "speakers": {v["id"]: {"ref": str((ROOT / v["file"]).resolve())} for v in voices},
           "beats": [{"text": text, "speaker": v["id"], "speed": 1.0, "pause_after": 0.0} for v in voices],
           "out_wav": str((sdir / "all.wav").resolve()), "out_json": str((sdir / "all.json").resolve())}
    (sdir / "job.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
    proc = subprocess.run([str(VENV_PY), str(ROOT / "factory" / "espeech_tts.py"), "--job", str((sdir / "job.json").resolve())],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    (sdir / "log.txt").write_text(proc.stdout + "\n" + proc.stderr, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"audition failed: {proc.stderr.strip()[-600:]}")
    res = json.loads((sdir / "all.json").read_text(encoding="utf-8"))
    wav, sr = read_wav(sdir / "all.wav")
    lines = []
    for v, bt in zip(voices, res["beats"]):          # a beat may be voiced in several pieces (spans)
        a, b = int(bt["start"] * sr), int(bt["end"] * sr)
        write_wav(sdir / f"{v['id']}.wav", np.asarray(wav[a:b]), sr)
        heard = " ".join(sp.get("heard", "") for sp in res["spans"] if bt["start"] - 0.01 <= sp["start"] < bt["end"])
        lines.append(f"{v['id']:14s} {v['gender']:6s} {v['pitch_hz']:6.1f} Hz  match {bt.get('match', 0):.2f}  "
                     f"{len(text.split()) / max(0.1, bt['end'] - bt['start']):.2f} w/s  heard: {heard}")
    (sdir / "scores.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    words = len(text.split())
    for v, bt in zip(voices, res["beats"]):          # the catalogue keeps how well each voice is cloned, and its pace
        v["audition_match"] = round(float(bt.get("match", 0)), 2)
        v["cloned_wps"] = round(words / max(0.1, bt["end"] - bt["start"]), 2)
    text = index_file.read_text(encoding="utf-8")
    head = "".join(line + "\n" for line in text.splitlines() if line.startswith("#"))
    index_file.write_text(head + yaml.safe_dump({"ru": voices}, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print("\n".join(lines))
    return sdir


# --- more readers straight from LibriVox (all its recordings are Public Domain) -------------------------------

API = "https://librivox.org/api/feed/audiobooks"


def _get_json(url: str, cache: Path) -> dict:
    import time
    import urllib.request
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    err = None
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "video-conveyor/voices"}), timeout=180) as r:
                d = json.loads(r.read().decode("utf-8"))
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
            return d
        except Exception as e:                             # noqa: BLE001 - a flaky mirror: try again
            err = e
            time.sleep(2 + 3 * k)
    print(f"  LibriVox API failed: {url} ({err})")
    return {}


def russian_sections(work: Path) -> dict[str, list[dict]]:
    """reader_id -> sections they read alone in Russian books: [{name, url, sec, book}]."""
    ids, off = [], 0
    while True:
        d = _get_json(f"{API}?format=json&fields={{id,language}}&limit=200&offset={off}", work / "api" / f"all_{off}.json")
        books = d.get("books") or []
        if not books:
            break
        ids += [b["id"] for b in books if str(b.get("language", "")).lower().startswith("russian")]
        off += 200
    out: dict[str, list[dict]] = {}
    for bid in ids:
        d = _get_json(f"{API}?id={bid}&format=json&extended=1", work / "api" / f"book_{bid}.json")
        for b in d.get("books") or []:
            for s in b.get("sections") or []:
                rd = s.get("readers") or []
                if len(rd) != 1 or not s.get("listen_url"):
                    continue
                sec = int(s.get("playtime") or 0)
                out.setdefault(str(rd[0]["reader_id"]), []).append(
                    {"name": rd[0].get("display_name", ""), "url": s["listen_url"], "sec": sec, "book": b.get("title", ""),
                     "book_url": b.get("url_librivox", "")})
    print(f"LibriVox: {len(ids)} Russian books, {len(out)} readers who read a section alone")
    return out


def _decode(path: Path, sr: int = SR):
    import subprocess
    import numpy as np
    import imageio_ffmpeg
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<i2").astype("float32") / 32768.0


def best_stretch(x, sr: int = SR, lo: float = 8.0, hi: float = 12.0, skip: float = 40.0):
    """The cleanest 8–12 s of speech that starts and ends in a pause, after the LibriVox opening words."""
    import numpy as np
    n = int(0.03 * sr)
    fr = x[: len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    floor = np.percentile(db, 10)
    quiet = db < floor + 8
    pauses = [i for i in range(1, len(quiet)) if quiet[i] and not quiet[i - 1] and i * n / sr > skip]
    best, best_snr = None, -1.0
    for a in pauses[:400]:
        for b in pauses:
            dur = (b - a) * n / sr
            if dur < lo:
                continue
            if dur > hi:
                break
            seg = x[a * n: b * n]
            m = measure(seg, sr)
            if m["clip"] <= 0.0005 and m["f0"] and m["snr"] > best_snr:
                best, best_snr = (seg, m), m["snr"]
            break
    return best


def from_librivox(work: Path, max_readers: int = 30, min_snr: float = 30.0, index_file: Path = INDEX, out: Path = OUT) -> list[dict]:
    """Add up to `max_readers` new readers (one chapter each, 3–25 min) to the library: gender from pitch."""
    import urllib.request
    import yaml
    have = (yaml.safe_load(index_file.read_text(encoding="utf-8")) or {}).get("ru") or [] if index_file.exists() else []
    known = {str(v.get("librivox_reader_id")) for v in have}
    secs = russian_sections(work)
    added = []
    for rid, items in sorted(secs.items(), key=lambda kv: -len(kv[1])):
        if rid in known or len(added) >= max_readers:
            continue
        ok = [s for s in items if 180 <= s["sec"] <= 1500] or items
        s = sorted(ok, key=lambda s: s["sec"])[0]
        mp3 = work / "mp3" / f"{rid}.mp3"
        if not mp3.exists():
            mp3.parent.mkdir(parents=True, exist_ok=True)
            try:
                req = urllib.request.Request(s["url"].replace("http://", "https://"), headers={"User-Agent": "video-conveyor/voices"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    mp3.write_bytes(r.read())
            except Exception as e:                         # noqa: BLE001
                print(f"  {rid}: download failed ({e})")
                continue
        try:
            got = best_stretch(_decode(mp3))
        except Exception as e:                             # noqa: BLE001
            print(f"  {rid}: decode failed ({e})")
            continue
        if not got or got[1]["snr"] < min_snr:
            print(f"  {rid} {s['name']}: no clean stretch ({got[1]['snr'] if got else '-'} dB)")
            continue
        seg, m = got
        gender = "male" if m["f0"] < 165 else "female"
        vid = f"{'m' if gender == 'male' else 'f'}{int(m['f0'])}_lv{rid}"
        out.mkdir(parents=True, exist_ok=True)
        write_wav(out / f"{vid}.wav", trimmed(seg, SR), SR)          # its .txt is written by Whisper at first use
        v = {"id": vid, "file": f"library/voices_local/ru/{vid}.wav", "gender": gender, "gender_from": "pitch",
             "pitch_hz": m["f0"], "clean_db": m["snr"], "reader": s["name"], "librivox_reader_id": int(rid),
             "book": s["book"], "book_url": s["book_url"], "source": "LibriVox chapter " + s["url"]}
        added.append(v)
        known.add(rid)
        print(f"  + {vid:16s} {gender:6s} {m['f0']:6.1f} Hz clean {m['snr']} dB  {s['name']} — {s['book']}")
    if added:
        text = index_file.read_text(encoding="utf-8") if index_file.exists() else ""
        head = "".join(line + "\n" for line in text.splitlines() if line.startswith("#"))
        index_file.write_text(head + yaml.safe_dump({"ru": have + added}, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"added {len(added)} LibriVox readers -> {index_file}")
    return added


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="factory voices")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="pick a spread of clean real voices from Russian LibriSpeech")
    b.add_argument("src")
    b.add_argument("--n", type=int, default=16)
    b.add_argument("--min-minutes", type=float, default=10.0, help="a reader with less speech in the corpus is skipped")
    b.add_argument("--min-snr", type=float, default=32.0, help="speech level over the noise floor, dB")
    lv = sub.add_parser("librivox", help="add more real readers straight from LibriVox (Russian books, one chapter each)")
    lv.add_argument("--work", default="D:/creative-factory/voices_src/librivox")
    lv.add_argument("--max", type=int, default=30)
    lv.add_argument("--min-snr", type=float, default=30.0)
    sub.add_parser("retighten", help="cut the long pauses inside every library sample (ESpeech copies its pace)")
    sub.add_parser("audition", help="every library voice says the same lines: _samples/ to listen and choose")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        build(Path(a.src), a.n, min_snr=a.min_snr, min_minutes=a.min_minutes)
    if a.cmd == "librivox":
        from_librivox(Path(a.work), a.max, a.min_snr)
    if a.cmd == "retighten":
        retighten()
    if a.cmd == "audition":
        print(f"samples: {audition()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
