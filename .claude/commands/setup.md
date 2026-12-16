---
description: First-time setup of the factory on this machine — Python envs, Chromium, the free local voice and speech models, then a $0 test render
argument-hint: "[ru | uk | all] (which local voice to install; default: ru)"
---

You set up the video factory on a fresh machine so that `/new_prod` and `/video` work at $0.
Talk to the user in their language (usually Russian). Keep it short. Repo rules: `CLAUDE.md`.
Arguments: `$ARGUMENTS`. Voice packs to install: `ru` (default), `uk`, or `all`.

## 0. Look first (no downloads yet)

Find out:
- **OS and shell:** Windows, Linux, macOS or WSL. Pick the interpreter path from `CLAUDE.md`.
- **Python:** `python --version`; the factory needs 3.11+. Is `uv` there (`uv --version`)?
- **GPU:** `nvidia-smi`. The ru voice (ESpeech) runs on an NVIDIA GPU. On CPU it works but is very slow.
- **Free disk space** where the models will go.
- **`.env`:** does it exist, and does it set `VC_MODELS_DIR`? Models go to `VC_MODELS_DIR`; if that is
  empty, they go to `./models`. Never edit `.env`. If it is missing, tell the user to copy `.env.example`
  to `.env`, and say what to put in it.
- **What is already there:** run `python -m factory doctor`, or after step 2 `.venv\Scripts\python -m factory doctor`.
  Its `local ($0)` block lists every part with `ok` or `--`.

## 1. Ask ONCE: one table, one yes

Show only the missing parts of the packs the user chose, in this table:

| part | from | size | needed for |
|---|---|---|---|
| `.venv` + `requirements.txt` | PyPI | ~0.5 GB | everything |
| Chromium for scenes → `models/playwright` | Playwright CDN | ~1 GB | drawing scenes |
| faster-whisper `small` → `models/whisper` | Hugging Face (Systran) | ~0.5 GB | checking the local voice |
| **uk:** Piper `uk_UA-ukrainian_tts-medium` → `models/piper` | Hugging Face (rhasspy/piper-voices) | 75 MB | uk draft voice |
| **ru:** `.venv-tts` (Python 3.12 + PyTorch CUDA, f5-tts, ruaccent, soundfile) | PyPI + download.pytorch.org | ~3.5 GB | ru draft voice |
| **ru:** ESpeech-TTS RL-V2 (`espeech_tts_rlv2.pt`, `vocab.txt`) → `models/espeech` | Hugging Face (ESpeech) | ~2.6 GB | ru draft voice |
| **ru:** Vocos `charactr/vocos-mel-24khz` → `models/vocos` | Hugging Face | 52 MB | ru draft voice |
| **ru:** Whisper `openai/whisper-large-v3-turbo` → `models/hf` | Hugging Face | ~1.6 GB | checking the ru voice |
| **ru:** RUAccent → `models/ruaccent` | Hugging Face (ruaccent) | ~0.5 GB | stress marks in ru |

Before you show the table, open the Hugging Face page of each model you will download. Confirm its
exact repo and file names, its licence (free/open only) and its size. Put the real link and size in the
table; if something differs from the table above, say so. Give the total size. Then ask one question:
«Ставлю это?» Wait for a clear yes. A yes covers exactly the parts in the table, nothing else.

Not offered by default: Ollama and local LLMs (no factory step uses them yet, see `docs/roadmap.md`),
HeyGen, any paid API.

## 2. Install

Show the user one line per part as you go, and log every step in `models/SETUP.md` (`VC_MODELS_DIR`):
what was installed, from where, which version, when. That file is the machine's install record.

1. **Factory env:** `python -m venv .venv`, then `pip install -r requirements.txt`.
2. **Chromium:** set `PLAYWRIGHT_BROWSERS_PATH` to `<repo>/models/playwright` (the factory looks
   there, `factory/scenes.py`), then run `.venv\Scripts\python -m playwright install chromium`. If
   `VC_MODELS_DIR` points elsewhere, either make `<repo>/models` a link to it, or install Chromium into
   `<repo>/models/playwright` anyway. Say which you did.
3. **faster-whisper small:** load it once with `download_root=<models>/whisper`, as
   `factory/local_voice.py` does.
4. **uk:** `.venv\Scripts\python -m piper.download_voices --download-dir <models>/piper uk_UA-ukrainian_tts-medium`.
5. **ru:**
   - Create `.venv-tts` with Python 3.12 (`uv venv --python 3.12 .venv-tts`).
   - Install `torch` and `torchaudio`. With an NVIDIA GPU, use the CUDA build from
     download.pytorch.org that matches the driver. Without one, use the CPU build and warn that it is slow.
   - Install `f5-tts`, `ruaccent`, `soundfile`, `transformers`.
   - Put `espeech_tts_rlv2.pt` and `vocab.txt` into `<models>/espeech/`.
   - Put Vocos (`config.yaml`, `pytorch_model.bin`) into `<models>/vocos/`.
   - Load Whisper large-v3-turbo once with `HF_HOME=<models>/hf`.
   - Load RUAccent once with `workdir=<models>/ruaccent`, as `factory/espeech_tts.py` does.

If a step fails, stop there. Tell the user what failed, show the error's last lines and suggest one fix.
Do not try other sources without asking.

## 3. Check

1. Run `factory doctor`: every part of the chosen packs is `ok`.
2. Run `ruff check .` and `pytest -q tests` (tests that need models are skipped without them).
3. Render the example for $0:
   `.venv\Scripts\python -m factory make examples/ai-dev-course/storyboards/ai-dev-course.yaml`,
   and check it ends with QA passed.
4. **ru:** voice one sentence with `factory/espeech_tts.py` through `.venv-tts`. Use a 10–15 s sample:
   the user's own recording, or skip with a note if they have none yet. Check that Whisper hears the text back.

## 4. Report

In 5–8 lines:
- what is installed and where;
- the total size;
- what is missing and why;
- what goes into `.env` (only for the paid final: `ELEVENLABS_API_KEY`), written by the user and never by you;
- what to record for the ru voice: 10–15 s of clean speech as `.wav`, with a `.txt` of its words next to it;
- the next step: `/new_prod`.

## Rules

- Download only after the yes, and only the listed free/open parts.
- Never touch `.env`. Never enter keys. Never run `--spend`.
- Never commit. `models/` and the venvs stay out of git.
