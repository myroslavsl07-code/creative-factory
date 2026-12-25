# video_conveyor — rules for Claude in this repo

A short-video factory: a storyboard YAML in, a 9:16 video out (1:1 and 4:5 only when `video.exports` in `config.yaml` asks for them). Python CLI `factory`
renders; Claude Code agents plan, argue, review and check. Talk to the user in their language
(usually Russian); video content is in the project's `language`. Everything else is in English, because it
costs fewer tokens and the user does not read it: instructions, docs, and the agents' working files in an
episode folder (`plan.md`, `facts.md`, `debate.md`, `review.md`, `qa.md`, `log.md`, `scenes_todo.md`). Inside
them the lines of the voice, the on-screen texts, names and the user's own words stay word for word in their
language.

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
| `sheet EP/storyboard.yaml [--scenes 3,7]` | one still per scene → `EP/storyboard_sheet.png`, 12 scenes a page (`_2.png`, ...); a scene may set `sheet_t`; `--scenes` after a fix → `storyboard_sheet_fix.png`, the full sheet stays |
| `still PROJECT TEMPLATE --params ... --t ...` | one frame of a scene in the project's style |
| `copy-scene PROJECT NAME` | copy a shared scene into the project to change it there |
| `bible-check EP/storyboard.yaml --episode N` | a series project (`bible.md`): voice verbatim, on-screen texts in params, speaker tags |
| `topics PROJECT [--source stackexchange --sites workplace]` | story topics: top text posts that fit one video → `PROJECT/topics.md` + `topics.json`. Stack Exchange needs no keys (CC BY-SA: name the author, link the post); `--source reddit` reads through the project's own Reddit login in Chrome (`--login` once; /stories), or the user's keys in `.env`; a horror `genre` gets horror subreddits; every story shown is logged in `PROJECT/stories.json`, `--mark ID picked\|rejected` records the verdict so it never repeats. No LLM |
| `sprites PROJECT` | bake the project's PNG packs (`PROJECT/sprites.yaml`: layered character sheets, tiles, props) into `scenes/_sprites.js`; a scene includes it and draws with `sprite()` / `actor()` |
| `promo-check EP/promo.md EP/storyboard.yaml` | posting package (/promo): first line, hashtag count, cover, numbers vs `facts` |
| `sfx PROJECT "rockfall, big boulders" [--source openverse --search \| --pick N] [--dur 8]` | a scene sound into `PROJECT/assets/sfx`: made by earshot on this machine (default, nothing to credit), or found on Openverse (`--search` lists, `--pick` downloads) |
| `sfx-credits PROJECT` | attribution lines of the project's Openverse sounds that need one (CC BY): they go into the posting package |
| `hear FILE [--what "a rockfall"] [--start S --end S] [--timeline]`, `hear RUN --sounds` | the agents' ears (earshot's listening models): what a sound or a part of it sounds like and how well it fits a description; `--timeline`: a whole soundtrack second by second; `--sounds`: every sound of the storyboard heard inside the finished video, exit 1 when one is not what it names |
| `voice-test PROJECT --text ... --takes @f.json` | short PAID ElevenLabs takes with different settings, measured by Whisper (pick settings) |
| `voice EP/storyboard.yaml --draft` | voice every line with the free draft voice, no picture: fills the take cache so the later `make --draft` voices nothing; no run folder. Started right after the skeleton, while the scenes are drawn |
| `assemble EP` | the «assemble» step by code: merge the drawers' `EP/patches/<file>.yaml` into `storyboard.yaml`, rebuild `scenes/PARAMS.md` (an index) and `PARAMS_full.md` (every template's header) from the templates, make missing earshot sounds, then `lint`, `check`, the full `sheet`; exit 1 on a lint error, a `check` blocker or a patch that did not merge |
| `check EP/storyboard.yaml [--scenes 3,7] [--t mid\|all] [--strict]` | picture checks by code on every scene's live page → `EP/check.md`: black / empty / frozen / jumping frames, the end of the drawn world in a zoom, plates (frame, caption band, overlap, text width, digits, Latin), `window.sceneBoxes(t)` of a template (hero whole, feet on the floor, text inside its object); exit 1 on a `blocker` |
| `make EP/storyboard.yaml [--draft]` | render; prints the run folder; exit 1 if mechanical QA failed. `--draft` voices with the project's `voice.draft` (free local voice) without touching `project.yaml` |
| `batch EP.yaml EP.yaml …` | several episodes with the free voice in one go: one process voices them all on the graphics card (the models load once, Whisper checks a line while the next one is voiced) and the processor draws every episode whose voice is ready. Same picture and sound as `make --draft`. Use it for more than one episode |
| `publish EP [--platform youtube\|tiktok] [--upload] [--at 'YYYY-MM-DD HH:MM'] [--login] [--done URL]` | /publish: QA passed, promo-check, limits, not published yet → `EP/publish_youtube.json`; `--upload` uploads the full final through YouTube Studio / TikTok Studio in the user's Chrome (Playwright, a Chrome profile per project and platform `.cache/publish_profile/<slug>/<platform>`: every project has its own accounts; `--login` signs in once), public at once or scheduled with `--at` and records the link in `EP/published.json` |
| `novel import PROJECT [SOURCE] [--from N --to M]` · `novel split PROJECT [--min 60 --max 180 --mode auto\|chapter]` · `novel episode PROJECT N` · `novel status PROJECT` | ranobe: a book from .txt/.fb2/.epub/saved site/chapter URLs → `PROJECT/novel/`, split into 1–3 min episodes (made episodes never move), episode N's source with who/where/outfits → `novel/episodes/epNNNN.md`. See docs/novel.md, /novel |
| `voices build RULS_DIR [--n 16]` | free REAL voices for the local voice (no pitch filters): a spread of clean readers (men/women, low→high) from Russian LibriSpeech (LibriVox, Public Domain USA) → `library/voices_local/ru/<id>.wav+.txt`, `library/voices_local.yaml`. A character's draft voice = `voice.speakers.<who>.ref`. See factory/voicelib.py |
| storyboard `visual.shot: NAME` | consecutive scenes with the same shot are ONE continuous shot: one clock, the first scene's `move` spans the shot at an even speed, nothing re-enters (factory/shots.py, library/look.md) |
| `cast scan PROJECT [--chapters 1-50]` · `cast who PROJECT --chapter N` · `cast check EP/storyboard.yaml` · `cast sprites PROJECT [--id X]` | the project's `cast.yaml` (characters with outfits by chapter, locations with their scenes, props): name candidates by counting, who is in a text, storyboard speakers/actors vs the cast, generated pixel sprite sheets → `assets/cast/`, `_preview.png` for the user, `scenes/_cast.js` (`castActor()`) |
| `frames RUN_DIR [--scenes 3,7]` | frames of the finished video per scene with its line → `RUN_DIR/v01/qa_frames.png`, 6 scenes a page (`_2.png`, ...) |
| `viewer-pack RUN [--out DIR]` | the finished video as a fresh viewer gets it: frames every 0.5 s with times + `heard.txt`, nothing of the project → for the `viewer` agent (Fable 5.2, step 3.5 of `/video`, temporary, max 2 rounds) |

## Where things live

- `projects/<slug>/` — one project = one kind of video, one style (gitignored). `project.yaml`
  (goal, audience, voice, budget), `theme.yaml` (palette, roles, `approved`), `scenes/` (the
  project's own scenes, override `library/scenes/`), `assets/`, `runs/`.
- `projects/<slug>/episodes/<id>/` — one video: `brief.md`, `facts.md` (the checked facts of this episode
  and how its places looked), `plan.md`, `storyboard.yaml`,
  `storyboard_sheet.png`, `debate.md`, `review.md`, `qa.md`, `log.md`. Every step writes its file,
  so a stopped video continues from where it stopped.
- `examples/ai-dev-course/` — a finished reference project. `library/` — shared scenes and themes:
  never edit it for one project (copy-scene instead).
- Formats: `docs/storyboard.md`. The flow: `docs/flow.md`.
- **Events sit on words, by code.** A scene's event says its word (`flashT: {word: "взорвал"}`, plates `t`, sounds
  `at`; `factory/word_timing.py`) and every render puts it on that word of its own voice, draft or paid. Nobody
  tunes seconds by hand; `results.json` → `events` says what second each event got.
- **A scene is a shell plus layer files** (`<name>.html` with the contract at its top, `<name>_bg.js`,
  `<name>_obj.js`, the hero rig `_hero.js`; the debug param `only` draws one layer alone): background, objects and
  character are drawn by different drawers at the same time, each layer is checked right after it is drawn, and a
  drawer reads only its own file. `scenes/PARAMS.md` is the short index everyone reads; one template's full header
  is its section of `PARAMS_full.md`.
- **A scene already shown is reused.** Inside one video, when the next beat happens in a place the viewer has already seen, it is the SAME scene, same view and backdrop, with the new thing added to it (the bulldozer drives into the shot of the glass that is already on screen; it does not get a second, redrawn view of the same ground). A second view or mode of one place is not drawn.
- **Existing scenes first.** A new scene is drawn only when no existing one shows the thing truthfully: drawing
  is two thirds of the time and cost of an episode.
- Unchanged drawn scenes come from `.cache/scenes` (key = the page's code, params, length; 25 GB, oldest go first; `VC_NO_SCENE_CACHE=1` turns it off), so an edit redraws only what changed. A canvas page that sets `window.CANVAS_ONLY = true` hands its frames over itself (faster than screenshots). `style.smooth_motion: true` skips the final snap to the pixel grid. `VC_VOICE_CACHE` = another folder for voice takes (benchmarks).
- Speed: scenes are drawn by several browsers at once (`video.cpu_share` of the CPU threads in
  `config.yaml`, 0.5 by default: more browsers only wait for memory; `VC_RENDER_WORKERS=N` to set the number). `make` prints where the time
  went (voice, scenes, encode, checks) and writes it to `results.json` → `timings`: look there before
  optimising anything. The free voice keeps every chosen take in `.cache/draft_voice` (key: the line, tempo,
  seed, steps, voice sample): only a new or changed line is voiced, a re-render of the same text loads no voice
  model at all. New scenes of an episode are drawn by several storyboarders at once, one per template file
  (`/video`, step 1.2). The local ru voice uses 32 diffusion steps (`voice.draft.nfe`; 64 is twice slower
  and was not heard back better) and one Whisper pass per take.
- **Voices that act** (`voice.draft.engine: qwen`, `factory/qwen_voice.py`): every hero has a voice invented for him
  (`assets/voices/<name>.wav` + `.yaml`) and every line is played by `voice_direct` of its scene, in English: the mood, the tempo, the
  stressed word. The model runs on the graphics card in its own environment (`voice.draft.home`), about 5 minutes for a new episode; takes
  are kept in `.cache/draft_voice/qwen`. `voice_log.txt` of the run gives the melody of every line in semitones: a line under 8 is flat, give it
  a livelier direction; «LISTEN: maybe a wrong stress» there names a word to listen to. A voice for a new hero: `factory new-voice`. Setup and rules of a sample: `docs/project_settings.md`, section 5.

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
- **How things look is in `library/look.md`**: bodies (one whole body, a pose of the rig), faces and arms, real face
  and head geometry for people, animals and creatures, reflections and roads that lead somewhere,
  weight and contact (a seated person sits on the seat, hands touch what they use), light (smooth gradients; pixel-locked stepped light with rim light, shadows and strength by context in pixel scenes — tuned settings and code in `library/pixel_light.md`), continuity and a steady camera, human scale, frequent shot and place changes, text
  inside its object, faces fit the tone (never funny by accident: no grins,
  beaks, slit eyes in horror), a missing asset (pose, view, object) is drawn in the pack's style, never faked; characters face
  what they do (no walking backwards); the eight pre-release checks of sprite scenes (entrances from objects, no beam through a
  body, contact shadows and layer order, the same side characters, no stuck figures, a static shot ≤ 4.5 s, hands
  that keep their length, a readable final clue). Whoever draws, storyboards or checks a picture (storyboarder, dev, sceptic, QA)
  reads it before the work; planner, reviewer and promo do not need it. A break of «one whole body»,
  «faces read», «every face is good-looking», «light is never a dither grid» or «no crops, no zooms» is a `блокер`; the rest, perspective and a full frame included, is `важливо`.
- **Every short passes `library/shorts_checklist.md`.** A: the script logic is checked on the text BEFORE the
  voice and the drawing (motivation never contradicts itself, a line fits the place where it is said, every line
  has one owner heard apart, a concrete cliffhanger). B: the hook plate in the video's style, gone after 1.5–2 s;
  captions say word for word what the final voice says; captions and plates inside the 9:16 safe zone, never over
  a body. C: no dead silence, an accent before the final frame, a dense rhythm with no long pauses. Planner,
  storyboarder, sceptic, reviewer and QA read it; what code can check, `lint`, `check` and QA check.
- **A story has a named hero and runs for at least two episodes.** In a project of stories the main
  character has a name in every episode, however short («Артём», not «один парень»): `hero.name` of the
  project, or the name the planner gives this story. A source without names gets ordinary names of the
  project's language (ru/uk: Артём, Маша, Игорь Петрович), the same ones in every part; side
  characters of a short story may stay «начальник», «соседка». One story takes at least
  `series.story_parts_min` (2) episodes: every part but the last stops at its most tense moment with a
  line that sends the viewer to the profile for the next part, the next part opens with one line of
  what happened, the last part gives the ending. A source too thin for two parts is not stretched with
  invented events: the planner says so and the orchestrator takes another topic. `lint` warns when the
  hero's name is not said.
- **Any genre.** The factory makes horror, funny, workplace, family, any stories: `genre` and `tone` of
  the project decide the words, the pace of the voice, the palette, the places and the music of the
  cuts. No rule, agent or scene assumes an office.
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
- **Scene sounds stay under the voice.** A scene may name its sounds (`sfx` in the storyboard, described in English): steps, a door, an engine, a rockfall. No noise beds: wind, air, «room tone», hiss or rustle under the voice sound like static, not like a place, so they are not used at all. But no dead silence either: a static or tense scene gets the distinct sounds of its place (steps, a door, a lock, a key card, the lamp's buzz) and the project's tonal ambient music bed fills the rest; before the final reveal the sound cuts dead or hits (`music_stop: true` on that scene sound). QA `dead_air`, `voice_gaps` (`library/shorts_checklist.md`, part C). They are made by earshot on this machine (`.venv-sfx`, $0, nothing
  to credit) or taken from Openverse (CC0 / public domain / CC BY only; a CC BY sound is credited in the posting
  package, `sfx-credits`). A sound belongs to what is seen in the frame at that second; it sits 12 dB under the
  voice by default and never closer than 6 dB (QA `sfx_level`); no music under the voice unless the project asks
  for it (`music.file` in `project.yaml`: looped under the whole video, `under_voice_db` 18 by default, never closer than 12; its credit goes into the posting package). Nobody has heard a sound until earshot's ears did: `sfx` prints how the new file is heard (`ok`, `weak`,
  `NOT THIS SOUND`), and `hear RUN --sounds` checks every sound inside the finished video; one that is not what the
  scene names is replaced. `make` never downloads: an Openverse sound is fetched with `sfx` first.
- **Length margin for the paid voice.** The ElevenLabs final can run ~6% longer than the local
  draft: keep the draft at most ~93% of `max_duration_sec`. A final that is still too long is
  tightened for $0 first (`voice_max_gap` in the storyboard reuses the paid take), never re-voiced.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, use the graph before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. For a precise structural lookup, run a terse `file:line` command — `graphify def NAME`, `graphify callers NAME` / `graphify callees NAME` (add `--depth 3` for callers of callers), `graphify chain FROM TO`, `graphify importers FILE`, `graphify tests NAME`, or `graphify outline FILE`; `callers` already cross-checks with rg, so do not grep again to confirm. Use `graphify query "<question>"` for a broad question about how a feature spans files. Read raw files only for the lines these commands point to. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- The graph covers code only and is not in git (`.graphifyignore` lists what it skips: `projects/`, runs, models). No graphify on this machine → work as usual; `/setup` installs it.

## Ranobe projects (novel/ + cast.yaml)

- A project with `novel/` takes each episode's material from `novel episode PROJECT N`, never from the web page again.
- `cast.yaml` is the only place for names, looks and outfits; series.md keeps the story log. Clothes change only
  when the text changes them (a new outfit with `from_chapter`). Generated sprites are approved by the user on
  `assets/cast/_preview.png` before the first episode that uses them.
- Pixel art beyond the generator: `.claude/skills/codixel` (from a reference, step by step, checked on a picture).

## Паки и вторая версия мира «Сорока тысяч лет» (22.12.2026)

- `python -m factory.packs` качает бесплатные паки из `library/packs.yaml` в `D:/creative-factory/packs` (вне git, часть авторов запрещает раздачу).
- `python -m factory.packactors PROJECT` печёт актёров из `PROJECT/packs.yaml` в `scenes/_pack.js`: движения из пака, а головы, одежда и цвета
  рисуются в коде под книгу (`dressed`, `stamp`, `LEUNG_HEAD`, `MASTER_HEAD`). `_pack.js` руками не править.
- Сцены серии 1: `stage.html` (места в `_vista.js`). Серия 2, небо и воспоминания: старые шаблоны + `_vista_in.js`, где `figure()` и `castActor()` отданы актёрам пака.
