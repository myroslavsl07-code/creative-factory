# Storyboard format

A storyboard is a video written scene by scene: what is heard and what is in the frame. It is the only
input of the render and the main artifact of the storyboarder agent. Example: [ai-dev-course.yaml](../examples/ai-dev-course/storyboards/ai-dev-course.yaml).

```yaml
id: ai-dev-course            # Latin letters, becomes the name of the run folder
title: Розробка з нейромережами — курс
goal: перехід у профіль TikTok → посилання на повний курс
hero: default                # key of the presenter from config.yaml → heygen.avatars
hold_sec: 1.5                # how long to hold the last scene after the voice
hook_title: true             # yellow plate with the text of the first scene over the video
facts: []                    # allowed numbers; any other number in the text or on screen is an error
scenes:
  - kind: host               # the presenter in the frame
    text: Досі пишеш весь код руками?
  - kind: screen             # an animated screen
    text: Описуєш задачу словами — нейромережа пише код.
    visual:
      template: code_ai
      params: {...}
  - kind: product            # a product photo with a slow zoom, or a clip
    text: ...
```

`text` is what the voice says; it also goes into the captions. The first scene is the hook: it must end
before the 3rd second. `voice_text` (optional) is how the voice should *say* this line (`22` → «двадцать две», `ITER` → «ИТЭР»): the voice reads it, while the captions, the screen check and the numbers vs `facts` stay on `text`; digits in `voice_text` must be in `facts` too. The local voice runs at ≈ 2 words/s, so a 15 s video is ≈ 27 words.

### Place and shot change (`place`, `cuts`, `hero_name`)

```yaml
hero_name: Артём               # the name of this story's main hero (if the project has no hero.name)
scenes:
  - kind: screen
    place: кабинет начальника  # where the scene happens; a return to the same place is another angle
    cuts: 1                    # how many shot changes inside the scene (the scene switches the shot itself)
    text: ...
```

`lint` warns: a shot longer than `max_shot_sec` (4.5 s; the scene length is divided by `cuts + 1`), a video of 30 s or more
with fewer than `min_places` (3) different places or with scenes without `place`, the hero's name never said. The rules
«The shot changes often, and so does the place» are in `library/look.md` and «A story has a named hero» in `CLAUDE.md`.

### Character voices (`speaker`, `says`)

By default one voice, the narrator, reads the whole video. To give a line to a character:

```yaml
  - kind: screen
    text: "Я переспросил: серьёзно? — Да. Причина: я ем слишком много курицы."
    says:
      - {speaker: boss, text: "Да."}        # the boss says this phrase of the scene, the narrator says the rest
  - kind: screen
    speaker: manager                        # the manager says the whole scene
    text: "Какие указания оставил прежний начальник?"
```

- Names come from `voice.speakers` in `project.yaml`: each has its own sample (`ref`), tempo (`speed`) and pitch
  (`pitch`, in semitones). Without `ref` the character speaks with the project's voice, changed in pitch and tempo.
- A phrase in `says` is a verbatim piece of what the voice reads (`voice_text`, or `text` without it). `lint` fails on
  an unknown name and on a phrase that is not in the text.
- Between lines of different people there is a short pause. A very short line (up to 16 letters) is read slower: otherwise the model swallows it.
- **Loudness is even.** Every line is leveled to one level (−20 dBFS of speech, without pauses), whoever says it
  and in whatever voice. If the story needs the hero quieter or louder, it is written explicitly: `voice_level` on the scene
  or `level` in a `says` phrase — `whisper` (−8 dB), `quiet` (−4), `loud` (+2) or a number in dB:
  `says: [{speaker: boss, text: "Только никому.", level: whisper}]`. QA's `voice_loudness` check expects exactly this difference;
  a line more than 3 dB off the others without a mark fails the check.
- Draft (`espeech`): a character speaks with the project's voice with its `pitch` and `speed` (or its own sample `ref`).
- Paid final (ElevenLabs): a character has its own `voice_id`; every segment of one speaker is a separate request
  with the neighbouring text as context, an already bought segment comes from the cache ($0). A character without `voice_id` is read by the narrator.
- **Voice pool.** Paid voice-over uses only voices with an `approved` date in `library/voices.yaml`; the date is set by
  the user, or by an agent after the user's «да» in chat. A voice outside the pool stops `make --spend` before the first request.

## Screen templates (`library/scenes/`)

| template | what it shows | params |
|---|---|---|
| `code_ai` | editor: an AI prompt is typed, code appears line by line, a success badge | `prompt`, `lines[]`, `badge`, `file` |
| `versus` | two columns «було / стало» with bars | `title`, `left`/`right`: `label`, `value`, `items[]`, `bar` (0..1) |
| `cta_profile` | a profile with a pulsing link button and a «tap» on it | `name`, `handle`, `initials`, `bio`, `button`, `link` |
| `title` | kinetic title, words fly in one by one; `*word*` is in the accent colour | `lines[]` |

A new template is an HTML file with a `window.renderAt(t)` function that draws the whole frame for time `t`
(seconds) without timers or CSS transitions. Then every frame is the same on any run, and the motion
does not jerk. Shared helpers: `library/scenes/_base.js`.

## Plates and what `lint` checks

So that code can check a plate, a scene takes it in params in one of two ways:

- `plates: [{lines: ["ТЕКСТ"], x: 108, y: 30, lh: 16, t: 0.3}]` — `y` is the top edge in units of the scene grid
  (frame height / the theme's `style.pixel_scale`), the plate height is `lh · lines + 8`;
- `plate: "ТЕКСТ"` and `plate_top: 170` — the top of the plate in frame pixels (1920 high).

`lint` on these fields:

- **error**: digits on a plate when `project.yaml` has `look.numbers_on_plates: words`;
- **warning `!`**: a plate enters the caption band (`caption_band` in `library/rules.yaml`, 66–74% of the height);
- **warning `!`**: the digit 9 on a plate in a pixel theme (reads as «З»);
- **warning `!`**: Latin in what the voice reads (`voice_text`, or `text` without it), for `language: ru | uk`;
- **warning `!`**: the length estimate is above 93% of `max_duration_sec` (the paid voice is longer than the draft).

`lint` counts the length from the project's tempo: the median `speech_pace` of the last five runs in `runs/*/results.json`.
While there are no runs, `words_per_sec` from the rules is used. Warnings do not fail `lint`, but the storyboarder
fixes them or explains them in the report.


## Scene sounds (`sfx`)

A scene may carry sounds that play under the voice:

```yaml
- kind: screen
  text: Дракон ударил по скале — и сверху сошёл обвал.
  sfx:
    - {sound: "rockfall, big boulders tumbling down a cliff", at: 1.3}
    - {sound: "wind in a mountain gorge", loop: true, level: 20}
  visual: {...}
```

| key | what |
|---|---|
| `sound` | what it sounds like, in English (the catalogues are English). A bare string is a sound at the start of the scene |
| `at` | seconds from the start of the scene (0) |
| `dur` | seconds to play; default: the whole sound. With `loop: true`: to the end of the scene |
| `loop` | repeat the sound to fill `dur` (a bed: wind, fire, rain) |
| `level` | dB under the voice: 12 by default (`sfx_under_voice_db`), 18–24 for a bed, never less than 6 |
| `source` | `earshot` (default: rendered on this machine, nothing to credit) or `openverse` (a downloaded CC0 / CC BY file) |

`factory sfx PROJECT "..."` makes or fetches a sound into `PROJECT/assets/sfx/` (a `.wav` and a `.json` with where
it came from); `make` renders a missing earshot sound itself and stops on a missing Openverse one. When earshot's
catalogue has no such sound it says so and builds it from recorded parts; if that fails too, describe the sound by
its parts or take it from Openverse. `sfx` prints how the new file is heard (`ok` / `weak` / `NOT THIS SOUND`); `factory hear RUN --sounds` hears
every sound inside the finished video and `hear FILE --timeline` lists a track second by second. The mix is written to
`RUN/v01/mix.wav` (voice + sounds) and `sfx.wav` (sounds only); the voice checks still run on the voice alone, and
`sfx_level` fails a sound that comes closer than 6 dB to the voice.
