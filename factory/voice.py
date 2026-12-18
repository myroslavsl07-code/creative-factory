"""Voice-over with word timings.

Paid: ElevenLabs `/with-timestamps` returns the audio AND per-character timings in one call, so
captions and beat cuts come straight from the synthesis — no speech recognition pass needed.
Preview: a silent track of the estimated length with estimated timings, so the whole pipeline
(cuts, captions, QA) can be checked for $0 before spending anything.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
from pathlib import Path

import httpx
from dotenv import load_dotenv

from .common import ROOT, run_ffmpeg

EL_URL = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps"


def _beat_spans(beats: list[dict]) -> tuple[str, list[tuple[int, int]]]:
    """Join beat texts with spaces; return the text and each beat's [start, end) char span."""
    spans, parts, pos = [], [], 0
    for b in beats:
        t = b["text"].strip()
        spans.append((pos, pos + len(t)))
        parts.append(t)
        pos += len(t) + 1
    return " ".join(parts), spans


def _words(text: str, starts: list[float], ends: list[float]) -> list[dict]:
    words, i = [], 0
    while i < len(text):
        if text[i].isspace():
            i += 1
            continue
        j = i
        while j < len(text) and not text[j].isspace():
            j += 1
        words.append({"text": text[i:j], "start": starts[i], "end": ends[j - 1], "char": i})
        i = j
    return words


def spoken_of(b: dict) -> str:
    """What the voice engine is given for a beat: `voice_text` (TTS spelling) if set, else `text`."""
    return (b.get("voice_text") or b["text"]).strip()


def _voice_spans(beats: list[dict]) -> tuple[str, list[tuple[int, int]]]:
    """Like _beat_spans, but over the spoken spelling (voice_text where present)."""
    return _beat_spans([{"text": spoken_of(b)} for b in beats])


def spoken_words(beats: list[dict], vtext: str, vspans, starts: list[float], ends: list[float]) -> dict:
    """Real word times of the lines whose `voice_text` differs from the caption text, {"<beat index>": [{text,
    start, end}]}: the timeline's `words` are caption words (re-timed by length), and an event tied to a spoken
    word (factory/word_timing.py) needs the word as it was said. Call it before `retime_to_captions`."""
    import re
    return {str(k): [{"text": m.group(), "start": round(starts[s + m.start()], 3), "end": round(ends[s + m.end() - 1], 3)}
                     for m in re.finditer(r"\S+", vtext[s:e])]
            for k, ((s, e), b) in enumerate(zip(vspans, beats)) if spoken_of(b) != b["text"].strip()}


def retime_to_captions(beats: list[dict], vtext: str, vspans, starts: list[float], ends: list[float]):
    """Per-character times of the SPOKEN text -> per-character times of the CAPTION text.
    A beat whose voice_text is absent or equal to text is copied as is. Otherwise the time span of
    its spoken words is spread over the caption words by their length (so «22» -> «двадцать две»
    still gives sane word times, inside the beat). Returns (text, spans, starts, ends)."""
    import re
    if all(spoken_of(b) == b["text"].strip() for b in beats):
        return vtext, vspans, starts, ends
    text, spans = _beat_spans(beats)
    cs, ce = [0.0] * len(text), [0.0] * len(text)
    for k, ((vs, ve), (s, e), b) in enumerate(zip(vspans, spans, beats)):
        if spoken_of(b) == b["text"].strip():
            cs[s:e], ce[s:e] = starts[vs:ve], ends[vs:ve]
        else:
            vw = [(starts[vs + m.start()], ends[vs + m.end() - 1]) for m in re.finditer(r"\S+", vtext[vs:ve])]
            cw = list(re.finditer(r"\S+", text[s:e]))
            a, z = min(x[0] for x in vw), max(x[1] for x in vw)
            wts = [len(m.group()) + 1.0 for m in cw]
            tot, acc = sum(wts), 0.0
            for m, wgt in zip(cw, wts):
                w0, w1 = a + (z - a) * acc / tot, a + (z - a) * (acc + wgt - 1.0) / tot
                acc += wgt
                n = m.end() - m.start()
                for j in range(n):
                    cs[s + m.start() + j] = w0 + (w1 - w0) * j / n
                    ce[s + m.start() + j] = w0 + (w1 - w0) * (j + 1) / n
        if k < len(beats) - 1 and e < len(text):          # the space between beats keeps the pause
            cs[e], ce[e] = starts[ve], ends[ve]
    for i, ch in enumerate(text):                          # spaces inside a beat take their neighbours
        if ch == " " and ce[i] == 0.0 and 0 < i < len(text) - 1:
            cs[i], ce[i] = ce[i - 1], cs[i + 1] if cs[i + 1] else ce[i - 1]
    return text, spans, cs, ce


def _timeline(text: str, spans, starts, ends, duration: float) -> dict:
    # speech_end: when the beat's last word is actually finished (QA grades the hook by this);
    # start/end: where the picture cuts.
    beats = [{"start": round(starts[s], 3), "end": round(ends[e - 1], 3), "speech_end": round(ends[e - 1], 3)}
             for s, e in spans]
    # Cuts sit in the pause between beats, not on the last syllable.
    for k in range(len(beats) - 1):
        mid = (beats[k]["end"] + beats[k + 1]["start"]) / 2
        beats[k]["end"] = beats[k + 1]["start"] = round(mid, 3)
    beats[0]["start"] = 0.0
    beats[-1]["end"] = round(duration, 3)
    return {"duration": round(duration, 3), "beats": beats, "words": _words(text, starts, ends)}


def estimated_timings(text: str, wps: float) -> tuple[list[float], list[float], float]:
    """Spread time over characters: words take time by length, spaces are short pauses."""
    n_words = len(text.split())
    duration = n_words / wps
    weights = [0.35 if c.isspace() else 1.0 for c in text]
    unit = duration / sum(weights)
    starts, ends, t = [], [], 0.0
    for w in weights:
        starts.append(t)
        t += w * unit
        ends.append(t)
    return starts, ends, duration


def preview(beats: list[dict], out_dir: Path, wps: float) -> dict:
    text, spans = _voice_spans(beats)
    starts, ends, duration = estimated_timings(text, wps)
    said = spoken_words(beats, text, spans, starts, ends)
    text, spans, starts, ends = retime_to_captions(beats, text, spans, starts, ends)
    audio = Path(out_dir) / "voice.wav"
    run_ffmpeg(["-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{duration:.3f}", str(audio)])
    return {"audio": audio.name, "mode": "preview", "chars": len(text), **({"spoken": said} if said else {}),
            **_timeline(text, spans, starts, ends, duration)}


def el_request(text: str, cfg: dict, vcfg: dict | None = None, previous_text: str | None = None,
               next_text: str | None = None) -> dict:
    """One ElevenLabs /with-timestamps call. `vcfg` is the project's `voice:` block: voice_id,
    model_id, settings (stability, similarity_boost, style, use_speaker_boost, speed),
    language_code (ignored by multilingual_v2, so not sent to it), seed. `previous_text` / `next_text`:
    request stitching — the neighbouring lines, so a re-voiced line joins the rest smoothly."""
    load_dotenv(ROOT / ".env", override=True)
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    vcfg = vcfg or {}
    voice_id = vcfg.get("voice_id") or cfg["voice"]["voice_id"]   # a project may pick its own voice
    if not key or not voice_id:
        raise RuntimeError("ElevenLabs: set ELEVENLABS_API_KEY in .env and voice.voice_id in project.yaml or config.yaml")
    model = vcfg.get("model_id") or cfg["voice"]["model_id"]
    body = {"text": text, "model_id": model}
    if vcfg.get("settings"):
        body["voice_settings"] = vcfg["settings"]
    if vcfg.get("language_code") and "multilingual_v2" not in model:
        body["language_code"] = vcfg["language_code"]
    if vcfg.get("seed") is not None:
        body["seed"] = int(vcfg["seed"])
    if previous_text:
        body["previous_text"] = previous_text
    if next_text:
        body["next_text"] = next_text
    with httpx.Client(timeout=180) as client:
        resp = client.post(EL_URL.format(voice_id=voice_id), params={"output_format": "mp3_44100_128"},
                           headers={"xi-api-key": key}, json=body)
    if resp.status_code >= 400:
        raise RuntimeError(f"ElevenLabs HTTP {resp.status_code}: {resp.text[:300]}")
    return resp.json()


VOICE_CACHE = ROOT / ".cache" / "voice"


def voice_pool() -> dict:
    """library/voices.yaml: the ElevenLabs voices the user has approved (and the candidates)."""
    from .common import library
    return (library("voices") or {}).get("elevenlabs") or {}


def require_approved(voice_ids) -> None:
    """A video is voiced only with voices the user approved. Called before any paid request."""
    pool = voice_pool()
    bad = sorted({v for v in voice_ids if v and not (pool.get(v) or {}).get("approved")})
    if bad:
        names = ", ".join(f"{v} ({(pool.get(v) or {}).get('name', 'нет в пуле')})" for v in bad)
        raise RuntimeError(f"голос не утверждён пользователем: {names}. Платная озвучка идёт только голосами с датой "
                           "`approved` в library/voices.yaml; новый голос сначала слушают (factory voice-test)")


def _level_take(tl: dict, out_dir: Path, beats: list[dict], vcfg: dict) -> dict:
    """A voice bought as one clip, made even: every scene at the same level (its own `voice_level`
    offset kept), written as voice_level.wav. Costs nothing and buys nothing."""
    from . import loudness, splice
    spans = [{"start": b["start"], "end": b["end"], "level": src.get("voice_level")} for b, src in zip(tl["beats"], beats)]
    x = loudness.level_spans(loudness.cleaned(splice.decode(Path(out_dir) / tl["audio"]), splice.SR), splice.SR, spans,
                             vcfg.get("level_db") or loudness.TARGET_DB)
    splice.write_wav(Path(out_dir) / "voice_level.wav", x)
    return {**tl, "audio": "voice_level.wav",
            "voice_spans": [{"start": b["start"], "end": b.get("speech_end", b["end"]), "speaker": src.get("speaker"),
                             "level": src.get("voice_level")} for b, src in zip(tl["beats"], beats)]}


def voice_key(text: str, cfg: dict, vcfg: dict | None = None) -> str:
    """What decides the paid audio: text, voice, model, settings, language, seed. Same key = same take."""
    vcfg = vcfg or {}
    k = {"text": text, "voice_id": vcfg.get("voice_id") or cfg["voice"]["voice_id"],
         "model_id": vcfg.get("model_id") or cfg["voice"]["model_id"], "settings": vcfg.get("settings") or {},
         "language_code": vcfg.get("language_code"), "seed": vcfg.get("seed")}
    return hashlib.sha256(json.dumps(k, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:24]


def tighten_gaps(tl: dict, out_dir: Path, max_gap: float) -> dict:
    """Free shortening of a bought take: every pause between two words longer than `max_gap` is cut down
    to `max_gap` (the middle of the pause is removed, 15 ms fades), the audio is rewritten as voice_tight.wav
    and every time in the timeline moves with it. No new voice is bought."""
    import numpy as np
    from . import splice
    words = tl["words"]
    cuts = []                                           # (from, to) in old seconds, to be removed
    for a, b in zip(words, words[1:]):
        gap = b["start"] - a["end"]
        if gap > max_gap + 0.02:
            keep = max_gap / 2
            cuts.append((a["end"] + keep, b["start"] - keep))
    if not cuts:
        return tl
    x = splice.decode(Path(out_dir) / tl["audio"])
    sr, f = splice.SR, int(0.015 * splice.SR)
    parts, pos = [], 0
    for c0, c1 in cuts:
        i0, i1 = int(c0 * sr), int(c1 * sr)
        seg = x[pos:i0].copy()
        if len(seg) > f:
            seg[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
        parts.append(seg)
        pos = i1
    tail = x[pos:].copy()
    if len(tail) > f:
        tail[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)
    parts.append(tail)
    y = np.concatenate(parts)
    def mv(t: float) -> float:                         # old time -> new time
        gone = 0.0
        for c0, c1 in cuts:
            if t >= c1:
                gone += c1 - c0
            elif t > c0:
                gone += t - c0
        return round(t - gone, 3)
    splice.write_wav(Path(out_dir) / "voice_tight.wav", y)
    out = {**tl, "audio": "voice_tight.wav", "duration": round(len(y) / sr, 3), "tightened_from": tl["duration"]}
    out["words"] = [{**w, "start": mv(w["start"]), "end": mv(w["end"])} for w in words]
    out["beats"] = [{k: (mv(v) if k in ("start", "end", "speech_end") else v) for k, v in b.items()} for b in tl["beats"]]
    out["beats"][-1]["end"] = out["duration"]
    if tl.get("voice_spans"):
        out["voice_spans"] = [{**s, "start": mv(s["start"]), "end": mv(s["end"])} for s in tl["voice_spans"]]
    if tl.get("spoken"):
        out["spoken"] = {k: [{**w, "start": mv(w["start"]), "end": mv(w["end"])} for w in ws] for k, ws in tl["spoken"].items()}
    return out


def elevenlabs(beats: list[dict], out_dir: Path, cfg: dict, vcfg: dict | str | None = None) -> dict:
    """Paid voice. A take already bought for the same text and voice settings is reused from
    .cache/voice/<key>/ ($0): a picture-only re-render never pays twice."""
    if isinstance(vcfg, str):
        vcfg = {"voice_id": vcfg}
    if any(b.get("speaker") or b.get("says") for b in beats) and (vcfg or {}).get("speakers"):
        return elevenlabs_cast(beats, out_dir, cfg, vcfg)
    text, spans = _voice_spans(beats)
    vcfg = vcfg or {}
    require_approved([vcfg.get("voice_id") or cfg["voice"]["voice_id"]])
    cdir = VOICE_CACHE / voice_key(text, cfg, vcfg)
    audio = Path(out_dir) / "voice.mp3"
    if (cdir / "timeline.json").exists() and (cdir / "voice.mp3").exists():
        shutil.copyfile(cdir / "voice.mp3", audio)
        tl = json.loads((cdir / "timeline.json").read_text(encoding="utf-8"))
        tl = _level_take({**tl, "audio": audio.name}, out_dir, beats, vcfg)
        if vcfg.get("max_gap"):
            tl = tighten_gaps(tl, out_dir, float(vcfg["max_gap"]))
        return {**tl, "cached": True}
    data = el_request(text, cfg, vcfg)
    audio.write_bytes(base64.b64decode(data["audio_base64"]))
    al = data["alignment"]
    if "".join(al["characters"]) != text:
        raise RuntimeError("ElevenLabs alignment does not match the sent text; timings would be wrong")
    starts, ends = al["character_start_times_seconds"], al["character_end_times_seconds"]
    dur = ends[-1]
    said = spoken_words(beats, text, spans, starts, ends)
    ctext, cspans, starts, ends = retime_to_captions(beats, text, spans, starts, ends)
    tl = {"audio": audio.name, "mode": "elevenlabs", "chars": len(text), **({"spoken": said} if said else {}),
          **_timeline(ctext, cspans, starts, ends, dur)}
    cdir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(audio, cdir / "voice.mp3")
    (cdir / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False), encoding="utf-8")
    tl = _level_take(tl, out_dir, beats, vcfg)
    if vcfg.get("max_gap"):
        tl = tighten_gaps(tl, out_dir, float(vcfg["max_gap"]))
    return tl


def cast_segments(beats: list[dict]) -> tuple[str, list[tuple]]:
    """The spoken text of a video and who says which stretch of it: [(start, end, speaker, level)] over
    the text; speaker None = the narrator, level None = a normal line. Neighbouring pieces of one
    speaker at one level are one stretch (one request)."""
    from .espeech_tts import beat_pieces
    text, spans = _voice_spans(beats)
    segs: list[tuple] = []
    for (s0, _), b in zip(spans, beats):
        pos = s0
        for p in beat_pieces({"text": spoken_of(b), "speaker": b.get("speaker"), "says": b.get("says"),
                              "level": b.get("voice_level")}):
            k = text.index(p["text"], pos)
            pos = k + len(p["text"])
            if segs and segs[-1][2:] == (p["speaker"], p["level"]):
                segs[-1] = (segs[-1][0], pos, p["speaker"], p["level"])
            else:
                segs.append((k, pos, p["speaker"], p["level"]))
    return text, segs


def elevenlabs_cast(beats: list[dict], out_dir: Path, cfg: dict, vcfg: dict, turn_gap: float = 0.15) -> dict:
    """Paid voice with characters: every stretch of one speaker is its own request with that speaker's
    `voice_id` (voice.speakers.<name>.voice_id, plus its own `settings` if given; a speaker without a
    voice_id is read by the narrator). The neighbouring text goes along as context, the clips are joined
    with a short pause. A stretch bought before for the same text, context and voice is reused ($0)."""
    import numpy as np
    from . import loudness, splice
    text, spans = _voice_spans(beats)
    _, segs = cast_segments(beats)
    starts, ends, known = [0.0] * len(text), [0.0] * len(text), [False] * len(text)
    parts, t, all_cached, paid, vspans = [], 0.0, True, 0, []

    def voice_of(who) -> dict:
        spk = (vcfg.get("speakers") or {}).get(who) or {}
        return {**vcfg, **{k: spk[k] for k in ("voice_id", "settings", "model_id", "seed") if spk.get(k) is not None}}
    require_approved([voice_of(who).get("voice_id") or cfg["voice"]["voice_id"] for _, _, who, _ in segs])   # before any request
    for n, (a, z, who, level) in enumerate(segs):
        vc = voice_of(who)
        seg, prev, nxt = text[a:z], text[max(0, a - 300):a].strip(), text[z:z + 300].strip()
        cdir = VOICE_CACHE / ("seg_" + voice_key(seg + "\x00" + prev + "\x00" + nxt, cfg, vc))
        clip = Path(out_dir) / f"voice_{n + 1:02d}.mp3"
        if (cdir / "align.json").exists() and (cdir / "voice.mp3").exists():
            shutil.copyfile(cdir / "voice.mp3", clip)
            al = json.loads((cdir / "align.json").read_text(encoding="utf-8"))
        else:
            data = el_request(seg, cfg, vc, previous_text=prev or None, next_text=nxt or None)
            clip.write_bytes(base64.b64decode(data["audio_base64"]))
            al = data["alignment"]
            if "".join(al["characters"]) != seg:
                raise RuntimeError("ElevenLabs alignment does not match the sent text; timings would be wrong")
            cdir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(clip, cdir / "voice.mp3")
            (cdir / "align.json").write_text(json.dumps(al, ensure_ascii=False), encoding="utf-8")
            all_cached, paid = False, paid + len(seg)
        # every stretch at the same level, whoever says it; a whisper is quieter by its own offset
        x = loudness.leveled(loudness.cleaned(splice.decode(clip), splice.SR), splice.SR, vcfg.get("level_db") or loudness.TARGET_DB,
                             loudness.offset_of(level))
        vspans.append({"start": round(t, 3), "end": round(t + len(x) / splice.SR, 3), "speaker": who, "level": level})
        for j in range(z - a):
            starts[a + j] = t + al["character_start_times_seconds"][j]
            ends[a + j] = t + al["character_end_times_seconds"][j]
            known[a + j] = True
        parts.append(x)
        t += len(x) / splice.SR
        if n < len(segs) - 1:
            parts.append(np.zeros(int(turn_gap * splice.SR), dtype=np.float32))
            t += turn_gap
    last = 0.0
    for i in range(len(text)):                 # a space or a dash between two speakers: no time of its own
        if known[i]:
            last = ends[i]
        else:
            starts[i] = ends[i] = last
    splice.write_wav(Path(out_dir) / "voice.wav", np.concatenate(parts))
    said = spoken_words(beats, text, spans, starts, ends)
    ctext, cspans, starts, ends = retime_to_captions(beats, text, spans, starts, ends)
    tl = {"audio": "voice.wav", "mode": "elevenlabs", "chars": paid if paid else len(text), "cast": len(segs),
          "voice_spans": vspans, **({"spoken": said} if said else {}),
          **_timeline(ctext, cspans, starts, ends, round(t, 3))}
    if vcfg.get("max_gap"):
        tl = tighten_gaps(tl, out_dir, float(vcfg["max_gap"]))
    return {**tl, "cached": True} if all_cached else tl


def elevenlabs_line(beat: dict, prev_text: str, next_text: str, out_dir: Path, cfg: dict,
                    vcfg: dict | None = None, name: str = "redo") -> dict:
    """ONE line voiced on its own with request stitching (neighbour lines as context). Returns
    {audio, duration, chars, words (caption words, times from the clip start), cached}. A take bought
    before for the same line, neighbours and settings is reused from the cache ($0)."""
    text = spoken_of(beat)
    require_approved([(vcfg or {}).get("voice_id") or cfg["voice"]["voice_id"]])
    key = voice_key(text + "\x00" + (prev_text or "") + "\x00" + (next_text or ""), cfg, vcfg)
    cdir = VOICE_CACHE / ("line_" + key)
    audio = Path(out_dir) / f"{name}.mp3"
    if (cdir / "line.json").exists() and (cdir / "voice.mp3").exists():
        shutil.copyfile(cdir / "voice.mp3", audio)
        return {**json.loads((cdir / "line.json").read_text(encoding="utf-8")), "audio": audio.name, "cached": True}
    data = el_request(text, cfg, vcfg, previous_text=prev_text, next_text=next_text)
    audio.write_bytes(base64.b64decode(data["audio_base64"]))
    al = data["alignment"]
    if "".join(al["characters"]) != text:
        raise RuntimeError("ElevenLabs alignment does not match the sent text; timings would be wrong")
    starts, ends = al["character_start_times_seconds"], al["character_end_times_seconds"]
    said = spoken_words([beat], text, [(0, len(text))], starts, ends).get("0")
    ctext, _, cs, ce = retime_to_captions([beat], text, [(0, len(text))], starts, ends)
    line = {"duration": round(ends[-1], 3), "chars": len(text), "words": _words(ctext, cs, ce),
            **({"spoken": said} if said else {})}
    cdir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(audio, cdir / "voice.mp3")
    (cdir / "line.json").write_text(json.dumps(line, ensure_ascii=False), encoding="utf-8")
    return {**line, "audio": audio.name, "cached": False}
