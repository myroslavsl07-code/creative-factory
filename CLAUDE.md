# video_conveyor — rules for Claude in this repo

A short-video factory: a storyboard YAML in, a 9:16 video (+ 1:1, 4:5) out. Python CLI `factory`
renders; Claude Code agents plan, argue, review and check. Talk to the user in their language
(usually Russian); video content is in the project's `language`.

## Running the CLI

Pick the interpreter that exists (check once):
- Windows: `.venv\Scripts\python -m factory ...`
- Linux/macOS: `.venv/bin/python -m factory ...`
- WSL on a Windows checkout (`.venv` was built for Windows): `./.venv/Scripts/python.exe -m factory ...`
  with **relative** paths (the Windows program cannot read `/mnt/...`).

Commands the agents use:

| command | what |
|---|---|
| `projects` | list projects and whether their style is approved |
| `lint EP/storyboard.yaml` | hook, numbers vs `facts`, forbidden phrases, digits on plates (`numbers_on_plates: words`); warns (`!`) on a plate in the caption band, a 9 on a plate, Latin in the voice; length from the project's measured tempo |
| `sheet EP/storyboard.yaml` | one still per scene → `EP/storyboard_sheet.png` (a scene may set `sheet_t`) |
| `still PROJECT TEMPLATE --params ... --t ...` | one frame of a scene in the project's style |
| `copy-scene PROJECT NAME` | copy a shared scene into the project to change it there |
| `bible-check EP/storyboard.yaml --episode N` | a series project (`bible.md`): voice verbatim, on-screen texts in params, speaker tags |
| `topics PROJECT [--source stackexchange --sites workplace]` | story topics: top text posts that fit one video → `PROJECT/topics.md` + `topics.json`. Stack Exchange needs no keys (CC BY-SA: name the author, link the post); `--source reddit` needs the user's own keys in `.env`. No LLM |
| `promo-check EP/promo.md EP/storyboard.yaml` | posting package (/promo): first line, hashtag count, cover, numbers vs `facts` |
| `voice-test PROJECT --text ... --takes @f.json` | short PAID ElevenLabs takes with different settings, measured by Whisper (pick settings) |
| `make EP/storyboard.yaml [--draft]` | render; prints the run folder; exit 1 if mechanical QA failed. `--draft` voices with the project's `voice.draft` (free local voice) without touching `project.yaml` |
| `frames RUN_DIR` | frames of the finished video per scene with its line → `RUN_DIR/v01/qa_frames.png` |

## Where things live

- `projects/<slug>/` — one project = one kind of video, one style (gitignored). `project.yaml`
  (goal, audience, voice, budget), `theme.yaml` (palette, roles, `approved`), `scenes/` (the
  project's own scenes, override `library/scenes/`), `assets/`, `runs/`.
- `projects/<slug>/episodes/<id>/` — one video: `brief.md`, `plan.md`, `storyboard.yaml`,
  `storyboard_sheet.png`, `debate.md`, `review.md`, `qa.md`, `log.md`. Every step writes its file,
  so a stopped video continues from where it stopped.
- `examples/ai-dev-course/` — a finished reference project. `library/` — shared scenes and themes:
  never edit it for one project (copy-scene instead).
- Formats: `docs/storyboard.md`. The flow: `docs/flow.md`.
- Speed: scenes are drawn by several browsers at once (`video.cpu_share` of the CPU threads in
  `config.yaml`, 0.8 by default; `VC_RENDER_WORKERS=N` to set the number). `make` prints where the time
  went (voice, scenes, encode, checks) and writes it to `results.json` → `timings`: look there before
  optimising anything. The local ru voice uses 32 diffusion steps (`voice.draft.nfe`; 64 is twice slower
  and was not heard back better) and one Whisper pass per take.

## Hard rules

- **Local first, $0 by default.** The only paid call allowed is ElevenLabs voice-over (`make --spend`,
  user's Starter plan, 30k credits/month, allowed 13.12.2026). Use it only for the final render of an
  episode whose timing already passed with the free local voice. Say the character count before
  each `--spend` run. No other paid APIs (no HeyGen, no claude-api writer). Downloads only of free
  models/assets, and only after the user said yes (say what, from where, how big). Models go to
  `VC_MODELS_DIR` (`.env`).
- **Numbers in the voice or on screen come only from `facts`** of the storyboard.
- Commit only when the user asks. Never touch `.env`.
- Scenes are drawn in code: `window.renderAt(t)` is a pure function of `t` (no timers, no CSS
  transitions). Objects belong to the world (light, contact shadow, haze), not pasted on top. Few zooms.
- **A character is one whole body.** Every part grows from its joint and moves with it: head on the
  neck, arms from the shoulders, legs from the hips, hands at the ends of the arms. Exactly one head,
  two arms, two legs: a part may only be hidden behind something in the world, never added, doubled
  or left floating. A new pose (lying, sitting, pointing, phone over the face) is drawn as a pose of
  the rig, never by rotating the standing figure and adding a limb. A close-up hand (the thumb on the
  chat screen) is that character's own hand and enters from the frame edge on its arm's side. No
  geometry distortion: no stretched or sheared limbs, legs out of the side of the torso, a head off
  its neck, shapes poking through each other. Check every new or changed pose at full size with
  `still` and count the parts before using it. QA marks any break as `блокер`.
- **Faces read, arms stay simple.** Every face shows its eyes, brows and mouth: nothing covers them
  (hair, a name tag, a hand), eyes are dark shapes with a highlight, never framed white boxes (they
  read as glasses or screens). Arms never cross each other, never knot over the head or the face, and
  never twist: a pose is one clear silhouette (hands down, on the hips, one arm pointing, holding a
  phone). Standing legs are straight under the hips, not bowed out. QA marks a broken face or a
  knotted arm as `блокер`.
- **Light is a smooth gradient, never a dither grid** — also in pixel style. A lamp cone, a phone
  glow, a window beam, haze and the green wave fade with alpha gradients (`glowDisc`, `glowPoly`,
  `haze` in a project's `_px.js`); ordered dither / checker dots are only for 1-bit "printer" art.
- **Objects obey continuity and physics; the camera is steady.** Nothing appears, vanishes or jumps
  between places by magic: if a hologram goes from the board to a hand, it visibly floats from the
  board into the hand; a vehicle arrives with its rider already on it. No camera shake, jitter or
  glitch jerks; cuts are clean, and smooth transitions into device visualisations are fine. Keep
  the opening calm and in one place, with few cuts. QA marks a magic jump as `важливо` and
  jitter as `важливо`.
- **Motion serves the story; people are human-sized.** Dynamics come from meaningful action (the
  hero explains, points, handles a hologram, walks to a machine) and cuts to device shots, never from
  running or jumping for its own sake. The hero is human-sized in the world: doors, windows,
  railings and tall buildings around him, never a giant over tiny houses. A presenter stands BESIDE
  a board or screen, always on the same side, never in front of its content; the pointer arm is at
  chest or shoulder height, and no plate lies on the hero. QA marks a break as `важливо`.
- **Text stays inside what it belongs to.** Any text drawn in a scene (a chat message, a line on a
  phone or monitor, a sign, a plate, a board, a label, a speech bubble, a name tag) fits inside the
  screen or object that carries it, with a margin: it never runs over the edge, never gets cut by it
  and never hangs outside it. A text that does not fit is shortened, wrapped or set smaller, or its
  object is made bigger; and no text leaves the frame. This is not about the subtitles: captions are
  laid over the video by the factory and follow their own rules. QA marks a text over the edge of its
  object or of the frame as `важливо`.
- **A rework keeps earlier fixes.** When scenes are reworked, every fix from earlier `qa.md` /
  `feedback.md` rounds still has to hold (a cut that was added, a walk cycle, a removed backing).
  QA re-checks the earlier fixed items; a lost fix is `важливо`.
- **The voice is even; only approved voices are bought.** Every line of a video is leveled to the same
  loudness, whoever says it (`factory/loudness.py`); a line the story needs quieter or louder is marked
  in the storyboard (`voice_level: whisper | quiet | loud`, `level` in `says`), never left to chance.
  QA's `voice_loudness` fails a voice outside the allowed level and a line more than 3 dB off the
  others. Paid voice-over uses only the voices with an `approved` date in `library/voices.yaml`: the
  date is written by the user, or by an agent after the user's yes in chat. An agent proposes a
  candidate and plays a short take, it never approves a voice itself. The pool has one voice per
  character archetype: a character gets the voice of its archetype. Voices sound as they are: no
  reverb, filters or other effects, only the leveling.
- **Length margin for the paid voice.** The ElevenLabs final can run ~6% longer than the local
  draft: keep the draft at most ~93% of `max_duration_sec`. A final that is still too long is
  tightened for $0 first (`voice_max_gap` in the storyboard reuses the paid take), never re-voiced.
