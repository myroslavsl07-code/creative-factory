# Project settings (`projects/<slug>/project.yaml`)

This file lists every setting the factory needs to make episodes on its own. `/new_prod` uses the list
when it asks the user, and the agents use it when they decide what to do. If the user did not set
something, the **default** is used. The defaults come from the project `neon-facts-1940s` (ep03–ep08):
that is the current quality bar.

`factory new-project` creates `project.yaml` with every key and default already in it (`factory/project.py`).
Each setting says who reads it: **code** (the CLI checks or renders) or **agents**
(planner, storyboarder, sceptic, reviewer, dev, qa and the `/video` orchestrator).

## 1. Project

| key | what | default | who reads |
|---|---|---|---|
| `name` | the name | from the user's idea | all |
| `format` | one line: what one video is (style, length, where it happens) | пиксель-арт 9:16, ведущий у доски + анимированные сцены | agents |
| `goal` | what the viewer should do after the video | подписаться, чтобы смотреть следующие серии | agents |
| `audience` | for whom | 16–30 лет, зрители TikTok | agents |
| `platforms` | where we publish | `[tiktok]` | code (`promo-check`), agents |
| `language` | language of the videos | `ru` | code (Whisper, limits), agents |
| `cta` | the call at the end | «Подпишись — дальше следующая серия» | agents, `promo` |
| `genre` | genre of the stories: horror, comedy, workplace stories, any of your own. It decides the words, the pace of the voice, the palette, the places | empty (from the user's idea) | planner, storyboarder, sceptic |
| `tone` | how to tell it: «жутко и тихо», «весело и быстро», «сухо, с иронией» | empty (from the idea) | planner, storyboarder |
| `hook` | `false`: no hook plate, the story from the first second; `true`: a hook plate | `false` | agents |

## 2. Series

| key | what | default | who reads |
|---|---|---|---|
| `series.topic` | what the whole series is about | from the user's idea | planner |
| `series.file` | the file of plots and facts (in the project folder): episode ideas, «Факты к серии N» with sources, «НЕ использовать» | `series.md` | orchestrator, planner, reviewer |
| `series.fact_sources` | where facts come from | `[Wikipedia]` | orchestrator |
| `series.fact_check` | before the plan, check against the source and write down what is confirmed | `true` | orchestrator |
| `series.next_hook` | the episode ends with a question hook for the next one | `true` | planner |
| `series.story_parts_min` | one story takes at least this many episodes: every part but the last stops at its most tense moment and sends the viewer to the profile for the next part; `1`: a story in one episode | `2` | orchestrator, planner, sceptic, reviewer |
| `series.adaptation` | `narrated`: a narrator tells the story over the pictures; `drama`: a cartoon, the characters act in the frame and speak their own lines, the narrator only bridges (at most a third of the lines) | `narrated` | planner, sceptic |
| `series.episode_sec` | the length of one part, `[min, max]` seconds; with `story_parts_min` ≥ 2 it also sets how long a source story must be (`topics`: parts × seconds × 2.5 words/s × 1.5) | not set | planner, `topics` |
| `music.file`, `music.under_voice_db` | music under the whole video (a free track in `assets/music/`, its author and licence in `assets/music/music.json`, credited in `promo.md`); looped, faded in and out, `under_voice_db` under the voice (never closer than 12) | none, `18` | render (`sfx.music_bed`) |
| `series.names` | `invent`: if the source has no names, the heroes get ordinary names of the project's language (Артём, Маша); `keep`: only names from the source | `invent` | planner |
| `series.topics` | where `factory topics` takes stories from: `source` (`stackexchange` / `reddit`), `sites` or `subreddits`, `period` (`week`/`month`/`year`/`all`), `min_score`, `min_words`, `max_words` | `stackexchange`, `[workplace]`, `all`, `100`, `80`, `900` (for `reddit`: `week`, `500`; a horror genre: horror subreddits, `year`, `200`) | code (`topics`) |
| `series.episodes` | the list of episode topics in order (may be empty: the planner proposes topics) | `[]` | orchestrator, planner |

## 3. Length and text rules (`rules`)

The `rules` keys override `library/rules.yaml`, and code checks them (`lint`, QA).

| key | what | default |
|---|---|---|
| `rules.max_shot_sec` | a shot without a change (angle, shot size, place) is no longer than this (`lint` warns) | `4.5` |
| `rules.min_places` | a video of 30 s or more has at least this many different places (`place` of the scenes) | `3` |
| `rules.max_duration_sec` | the length ceiling (the draft is no longer than ~93% of it) | `110` |
| `rules.min_duration_sec` | the lower limit | `12` |
| `rules.hook_max_sec` | the second by which the first phrase ends | `4.0` |
| `rules.forbidden_phrases` | words that must not appear (plus the shared list) | `[]` |

The user's rule: the story is not cut to fit a length. If the story is whole, raise `max_duration_sec`.

## 4. Look

| key | what | default | who reads |
|---|---|---|---|
| `look.style` | `pixel` or `flat` | `pixel` | storyboarder, theme |
| `look.palette` | `invent` (make one up), a path to an image or a list of hex | `invent` | `/new_prod` |
| `style_refs` | reference images in `assets/` | `[]` | storyboarder |
| `look.host_share` | share of the time the presenter is in the frame (the rest is animated scenes) | `0.3` | planner |
| `look.locations` | the places; every return to a location keeps its framing and backdrop | `[]` (the planner invents them) | planner, storyboarder |
| `look.numbers_on_plates` | `words`: numbers on plates as words (the pixel font confuses 9 and «З») | `words` | storyboarder, reviewer |
| `look.plate_numbers_allowed` | a pattern (regular expression) for a counter that keeps its digits on a plate, e.g. `ДЕНЬ \d{1,3}` | – | `lint`, `check` |
| `hero.kind` | `pixel_character` or `none` | `pixel_character` | storyboarder |
| `hero.description` | how the hero looks and where it stands | from the user's idea | storyboarder, qa |
| `hero.name` | the main hero's name, said in every episode (`lint` warns if it was not said). Empty: the planner names the hero of each story and writes the name into `series.md` | empty | planner, storyboarder, code (`lint`) |
| `hero.side` | which side of the board or screen the presenter stands on, always the same | `left` | storyboarder, qa |

Captions in the colour of the speaker: `captions.speakers` in `theme.yaml`, `{name: "#rrggbb"}` or `{name: {text, highlight}}` (`highlight` = the word
being said, by default the hero's own colour); the names are the `speaker`s of the storyboard, everybody else keeps `captions.text`. The common
`captions.highlight` must not look like the colour of a hero: a caption of one word is all highlight.

By default the camera stands still, without zooms: `style.camera: false` in `theme.yaml`. The shared rules on
how people and objects look are in `library/look.md`: storyboarder, dev, sceptic and QA read it.

## 5. Voice

| key | what | default |
|---|---|---|
| `voice.draft.engine` | the free local draft voice: `espeech` (ru, a clone from a sample), `qwen` (voices that act, see below; needs an NVIDIA card with 8 GB) or `piper` (uk) | `espeech` for ru, `piper` for uk |
| `voice.draft.home` | `qwen`: the folder of the engine: `venv`, `VoiceDesign`, `Base` | `VC_QWEN_DIR`, else `models/qwen-tts` |
| `voice.draft.takes`, `rounds` | `qwen`: takes of a line in a round, rounds until a take is good | `4`, `3` |
| `voice.draft.pauses` | `qwen`: the longest pause after a mark, s: `{"…": 0.5, ".": 0.34, ",": 0.17}` | see `factory/voice_ear.py` |
| `voice.draft.ref` | the voice sample for espeech: 10–15 s of clean speech, a `.wav` in `assets/`, with a `.txt` of its words next to it | `assets/voice_ref.wav` |
| `voice.speakers` | character voices for `speaker` / `says` in the storyboard: `{name: {ref, speed, pitch, voice_id}}`; for a draft: `ref` is the character's own sample in `assets/`, `pitch` is semitones (−4…+4), `speed` is a tempo multiplier; for the paid final: `voice_id` of an ElevenLabs voice, only from those approved in `library/voices.yaml` | none: the narrator reads everything |
| `voice.draft.speaker` | the Piper voice: `lada`, `mykyta`, `tetiana` | `mykyta` |
| `voice.engine` | the voice of the final: `elevenlabs` or `none` (final = draft) | `none` |
| `voice.voice_id` | the ElevenLabs voice (pick with `voice-test`) | empty |
| `voice.model_id` | the ElevenLabs model | `eleven_v4` |
| `voice.language_code` | the language for ElevenLabs | same as `language` |
| `voice.settings` | `stability`, `similarity_boost`, `speed` | `0.6`, `0.8`, `1.0` |
| `voice.role` | how it reads | спокойно и уверенно, от лица ведущего |
| `budget_usd` | the spending ceiling for one final, in dollars; `0`: nothing paid | `0` |

The user writes the ElevenLabs key into `.env` themselves. Agents do not touch `.env`.

### Voices that act (`voice.draft.engine: qwen`)

Qwen3-TTS (Alibaba, Apache-2.0) on the local graphics card, $0. A hero is a short sample of a voice that nobody has:
`assets/voices/<name>.wav` (5–12 s) with `<name>.yaml`:

```yaml
text: "Говорят, в этих горах ржавого железа спит сила."     # exactly what the sample says
describe: "Deep mature male storyteller, slightly husky, calm power."   # who he is, in English
```

- Everybody who speaks is named in `voice.speakers` (`leung: {}`, or `leung: {voice: other_file}`); the narrator is
  `voice.draft.narrator` (default `narrator`). `lint` names every hero without a voice.
- How a line is played: `voice_direct` of the scene, in English: «terrified, voice cracks, almost squealing on «рухнет»».
  Without it the line is lively and neutral.
- Every line is said 4 times a round (up to 3 rounds). Whisper hears each take, the voice print and the melody are measured, the
  best one stays in `.cache/draft_voice/qwen`. An episode of 2 minutes takes about 5 minutes of the card.
- The sample ends with a statement: a question at its end can make the model stop at once.
- A new hero from his `.yaml` alone (it may also have `pitch: [lo, hi]`, Hz): `python -m factory new-voice FILES --project projects/<slug>` makes 3
  samples of each, measures words, stresses, noise, pitch and likeness to the other heroes, and puts the best one with its `.npz` into `assets/voices/`.
- Stresses are checked: another voice says the line with the right and the wrong stresses, the take has to be nearer to the right one. The two best
  takes are checked, the next ones only when both are wrong. «LISTEN: maybe a wrong stress» in `voice_log.txt` = no take passed. A word the dictionary
  gets wrong: `voice_stress: "зам+ок закр+ыт"` on the scene (the whole line, `+` before the vowel). Off: `voice.draft.stress_check: false`.
- One process has the card for all episodes (`factory/gpu_queue.py`), keeps the models for `VC_GPU_IDLE_MIN` minutes (10) and then leaves.
- Models on a fast disk: `python -m factory.fastcopy FOLDER`, then `voice.fast_models_dir` in `config.yaml`.
- Close games before voicing: with a full card the model swaps into RAM and is ten times slower.

## 6. Automation

| key | what | default |
|---|---|---|
| `automation.ask_user` | where `/video` stops and waits for the user: `plot` (the plot), `sheet` (the frame sheet), `draft` (the draft), `final` (the final). `[]`: never ask | `[draft]` |
| `automation.debate_rounds` | sceptic rounds; every round runs the planner, the storyboarder and the sceptic again; comparison of 17.12.2026: the second round finds real things, the third almost none | `2` |
| `automation.review_returns` | reviewer returns | `1` |
| `automation.qa_tries` | dev ↔ QA tries; a repeat check looks only at the fixed scenes (`frames RUN --scenes`) | `2` |
| `automation.on_limit` | what to do when the rounds end without agreement: `ask` (ask the user) or `decide` (the orchestrator decides itself and writes why in `log.md`) | `decide` |
| `automation.paid_final` | after an accepted draft, makes the ElevenLabs final itself (needs `voice.engine: elevenlabs`, `voice_id`, `budget_usd > 0` and a key in `.env`) | `false` |
| `automation.max_paid_chars` | stop if the final's text is longer (protects the credits) | `2000` |
| `automation.promo` | right after the final, makes the posting package (`/promo`) | `true` |

Before any `--spend` the character count is always written into `log.md` and into the message to the user.

## 7. Publishing

| key | what | default |
|---|---|---|
| `promo.series_tag` | one hashtag of the series, never changes after the first post | from the name |
| `promo.topic_tags` | 1–2 niche hashtags | from the topic |
| `promo.cover_pattern` | the cover text, `{title}` is the episode title | `<Название> · {title}` |
| `publish.manual` (true → the user publishes this project by hand, `publish` refuses), `publish.youtube.visibility` | what `/publish` sets the video to: `public`, `unlisted`, `private` | `public` |
| `publish.youtube.schedule_time` | the time a scheduled video goes public when the request names only the day («опубликуй завтра») | `18:00` |
| `publish.tiktok.visibility` | `public` (Everyone), `friends`, `private` (Only you) | `public` |
| `publish.tiktok.ai_label` | TikTok's «AI-generated content» switch | `false` |
| `publish.youtube.made_for_kids` | the «made for kids» answer of YouTube | `false` |
| `publish.youtube.altered_content` | «altered or synthetic content»: `true` only for realistic footage that could be taken for real; stylised animation is `false` | `false` |
| `publish.schedule` | how often, for example «одна серия в 2 дня» (not used by code yet) | empty |

`/publish` uploads by code: Playwright drives the user's Chrome and sends the full final, no size limit
(YouTube Shorts and TikTok; Instagram later). **Every project posts to its own accounts**: the login lives in a
Chrome profile of the project and platform, `.cache/publish_profile/<project slug>/<platform>` (gitignored),
signed in once by the user with `factory publish <project or EP> --platform <platform> --login`; it does not
depend on the chat. It publishes only
when the user's own message asks for it (`/publish ep10`, or «и опубликуй» in the `/video` request): a setting
never publishes by itself. `factory publish EP` checks QA, promo-check and limits and writes `EP/publish_youtube.json`;
`--upload` then uploads (`--at "YYYY-MM-DD HH:MM"`: scheduled, public at that local time) and records the link in `EP/published.json` (by hand: `--done URL`), so an episode is
never posted twice.

### Story topics (`factory topics PROJECT`)

The command reads the source's top text posts through its official free API and keeps those
that fit one video: no 18+, pinned, closed or deleted posts, with a score of at least `min_score`
and a length of `min_words`–`max_words`. The result is `topics.md` (for a person to read) and `topics.json` (for the planner) in the project folder.
Picking a topic is counting, no models.

- `stackexchange` (default): no keys needed, 300 requests a day. Sites: `workplace`, `interpersonal`,
  `parenting`, `law`, `travel` and others. The texts are under CC BY-SA: the author and a link to the post go into the video description.
- `reddit`: through the project's own Reddit login in Chrome (`factory topics <slug> --login` once, profile
  `.cache/publish_profile/<slug>/reddit`, the skill `/stories`): the same top pages the user would open, one per
  subreddit at a person's pace, read as JSON by code, not by an agent. Anonymous scripts are still not used.
  If the owner writes `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` (an app of type «script» at reddit.com/prefs/apps)
  into `.env`, the official API is used instead. A horror `genre` gets horror subreddits and filters when `series.topics`
  names none (`GENRES` in `factory/topics.py`); nosleep and shortscarystories topics are marked: their authors' permission
  is needed before a retelling is published.
  A Reddit listing saved from the browser is read with `--from-json file`.
- A post is someone else's text. The video retells the story in its own words, the link to the post stays in `brief.md`.
- A topic that was made or rejected is written into `topics_used.txt` (the post id at the start of the line): it will
  not appear in the list again.
