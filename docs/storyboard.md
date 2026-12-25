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
    place: кабинет начальника  # where the scene happens; a return to the same place keeps the same framing and backdrop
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
- **How a line is played** (draft voice `qwen` only): `voice_direct` on the scene, one English sentence: the mood, the tempo, the word that
  is stressed, a laugh or a sigh: `voice_direct: "Stunned and guilty, a long awkward pause after «Ой», a comic mumble."`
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
- **warning `!`**: a plate enters the caption band (`caption_band` in `library/rules.yaml`, 66–74% of the height; a theme that moves its captions with `captions.margin_v` moves the band with them, for `lint` and `check`);
- **warning `!`**: the digit 9 on a plate in a pixel theme (reads as «З»);
- **warning `!`**: Latin in what the voice reads (`voice_text`, or `text` without it), for `language: ru | uk`;
- **warning `!`**: the length estimate is above 93% of `max_duration_sec` (the paid voice is longer than the draft);
- **error**: the captions (`caption_band`) are outside the 9:16 safe zone (`safe_zone` in `library/rules.yaml`,
  10–78% of the height): under the platform's description and buttons;
- **warning `!`**: a plate outside the safe zone (`check` reports it as `plate_unsafe` from the live page);
- **error**: `text` and `voice_text` of a scene say other words (the captions show `text`, the voice says
  `voice_text`; it may only spell numbers and acronyms; with digits or Latin in `text` it is a warning);
- **warning `!`**: a bright hook plate (`captions.hook_box` lighter than mid-grey): the plate keeps the video's
  palette; a dark banner gets a thin frame with `captions.hook_frame` (and `hook_frame_px`, 4 by default). The
  plate is on screen 1.5–2 s (`hook_plate_sec`);
- **warning `!`**: two characters of this video sound the same on the draft voice (pitch less than 2 semitones
  apart and the same speed in `voice.speakers`).

`lint` counts the length from the project's tempo: the median `speech_pace` of the last five runs in `runs/*/results.json`.
While there are no runs, `words_per_sec` from the rules is used. Warnings do not fail `lint`, but the storyboarder
fixes them or explains them in the report.


## Event times by the spoken word (`{word: ...}`)

Anywhere a scene takes a time in seconds from the scene start — any depth of `visual.params` (`flashT`,
`trace: {t: ...}`, `screen: {t: ...}`), a plate's `t`, a sound's `at`, `sheet_t` — the storyboard may name the
spoken word the event belongs to instead of a number. The render turns it into seconds from the voice of
that render, so the same storyboard is right for the draft voice and for the paid one, with no re-tuning:

```yaml
- kind: screen
  text: "29 августа 1949-го СССР взорвал первую бомбу"
  voice_text: "Двадцать девятого августа сорок девятого СССР взорвал первую бомбу"
  sheet_t: {word: "бомбу", edge: end}
  sfx:
    - {sound: "distant heavy explosion", at: {word: "взорвал"}}
  visual:
    template: trinity_desert
    params:
      flashT: {word: "взорвал"}                   # the start of that word in this scene's line
      strikeT: {word: "отрицала", shift: -0.2}    # seconds earlier (-) or later (+)
      wipeT: {word: "слышно", edge: end}          # start (default) | end of the word
      eyeT: {word: "глаза", nth: 2}               # the 2nd occurrence in the line
      plates: [{lines: ["СЕМИПАЛАТИНСК"], x: 60, y: 120, t: {word: "августа"}}]
```

| key | what |
|---|---|
| `word` | a word of **what the voice says in this scene**: `voice_text` when the scene has one, else `text`. So a number is named as it is spoken («сорок», not «1949-го»). Several words («первую бомбу») are a phrase: its first word gives the start, its last one the end |
| `shift` | seconds added to the time: `-0.2` = a little before the word |
| `edge` | `start` (default) or `end` of the word |
| `nth` | which occurrence in the line, from 1 |

- **Matching**: case, punctuation and ё/е do not matter. The exact form wins; only when it is not in the line, a word
  that begins with the given one matches («взорв» → «взорвал»), then a word with the same stem and another ending
  («отрицали» → «отрицала»). `nth` counts the matches of the level that matched.
- **A word that is not in the scene's line is a `lint` error** (`scene2: params.flashT: word «…» is not in the scene's
  line «…»`); so is a misspelled key (`shft`). A dict that holds `word` next to other keys (`{word: "ЦЕНА", x: 10}`)
  or a plain `word: "СЛЫШНО"` param is the scene's own data and is left alone.
- **Before a voice exists** (`lint`, `sheet`) the time is an estimate: the word's place in the line × the scene's
  length at the project's measured tempo, so the sheet shows about the right moment.
- **With a voice** (`make --draft`, `make --spend`, `--reuse`) the time is the real start or end of the word in that run.
  A line with a `voice_text` keeps the real times of its spoken words in `timeline.json` → `spoken`; a run rendered
  before this (or a paid take from the cache) has only caption word times, there the spoken words are spread over
  the real span of the line by their length (marked `voice~`, within about 0.3 s).
- The result is clamped to the scene: 0 … its length (the last scene includes `hold_sec`).
- `make` prints one line per event and writes them to `results.json` → `events`
  (`{scene, path, word, matched, t, at, source}`: `t` from the scene start, `at` in the video), so QA sees what
  second every event got. `plan.json` keeps the references as written.
- Plain numbers work as before. `lint` gives one hint `!` listing the event times still set by hand: params whose
  name ends with `T`, a plate's `t`, a sound's `at`, when the number is above 0 and inside the scene (`-9` or `9` as
  «never» and `0` are not listed).
- A new scene template needs nothing for this: it still reads plain seconds from `PARAMS`. `factory still` takes
  params without a line, so there a time is a number.

One function does all of it: `factory/word_timing.py` → `resolve_scene` (scene + the words of its line with their
times → the scene with plain numbers); the render, the sound mix, the sheet and `lint` call it.

## Scene sounds (`sfx`)

A scene may carry sounds that play under the voice:

```yaml
- kind: screen
  text: Дракон ударил по скале — и сверху сошёл обвал.
  sfx:
    - {sound: "rockfall, big boulders tumbling down a cliff", at: 1.3}
    - {sound: "a campfire crackling", loop: true, level: 20}
  visual: {...}
```

| key | what |
|---|---|
| `sound` | what it sounds like, in English (the catalogues are English). A bare string is a sound at the start of the scene |
| `at` | seconds from the start of the scene (0) |
| `dur` | seconds to play; default: the whole sound. With `loop: true`: to the end of the scene |
| `loop` | repeat the sound to fill `dur` (a bed with a clear source: fire, rain, an engine; never wind or another noise bed) |
| `level` | dB under the voice: 12 by default (`sfx_under_voice_db`), 18–24 for a bed, never less than 6 |
| `source` | `earshot` (default: rendered on this machine, nothing to credit) or `openverse` (a downloaded CC0 / CC BY file) |
| `music_stop` | `true`: the project's music stops dead on this sound (a 30 ms fade): the accent before the final reveal (`library/shorts_checklist.md`, C2). The silence after it is not dead air |

`factory sfx PROJECT "..."` makes or fetches a sound into `PROJECT/assets/sfx/` (a `.wav` and a `.json` with where
it came from); `make` renders a missing earshot sound itself and stops on a missing Openverse one. When earshot's
catalogue has no such sound it says so and builds it from recorded parts; if that fails too, describe the sound by
its parts or take it from Openverse. `sfx` prints how the new file is heard (`ok` / `weak` / `NOT THIS SOUND`); `factory hear RUN --sounds` hears
every sound inside the finished video and `hear FILE --timeline` lists a track second by second. The mix is written to
`RUN/v01/mix.wav` (voice + sounds) and `sfx.wav` (sounds only); the voice checks still run on the voice alone, and
`sfx_level` fails a sound that comes closer than 6 dB to the voice. QA `dead_air` fails a stretch of the finished
soundtrack over 1 s with nothing in it (no voice, sound or music; after a `music_stop` and after the last word it is
allowed), and `voice_gaps` a pause over 1.2 s between lines (unless the scene's `pause_after` asks for it) or two
speakers less than 0.25 s apart.

## Code instead of an agent: `voice --draft`, `assemble`, `check`

| command | what |
|---|---|
| `voice EP/storyboard.yaml --draft` | voice every line with the project's free draft voice, no picture: fills the take cache (`.cache/draft_voice`), so the later `make --draft` voices nothing (its voice step is ~1 s). Makes no run folder. Prints the draft length against the limit and the lines the voice says unclearly |
| `assemble EP` | merge `EP/patches/*.yaml` into the storyboard, rebuild `scenes/PARAMS.md`, make the missing earshot sounds, then `lint`, `check` and the full `sheet`; exit 1 on a lint error, a blocker of `check` or a patch that could not be merged |
| `check EP/storyboard.yaml [--scenes 3,7] [--t mid\|all] [--strict]` | picture checks on every scene's live page → one line per finding and `EP/check.md` (`check_fix.md` with `--scenes`); exit 1 on a `blocker` (`--strict`: on an `important` too) |

### A drawer's patch (`EP/patches/<template>.yaml`)

Whoever draws a template does not edit `storyboard.yaml`: it leaves the changes of its scenes in one small file.

```yaml
template: wb29
scenes:
  4: {params: {mode: fly, planeX: 100, planeV: 7}, sheet_t: 2.4}   # scene numbers as on the sheet (or a scene's `id`)
  5: {params: {mode: scoop, dustT: 0.7, oldKey: null}, cuts: 1}    # null removes a key
notes: "planeX 100 keeps the whole plane in the frame"
```

- `params` is merged into the scene's `visual.params` key by key (a nested mapping is merged too, a list is replaced);
  every other key (`sheet_t`, `sfx`, `cuts`, `place`, ...) is set on the scene itself.
- A scene that uses another template is not touched (the patch fails and stays in `patches/`) unless its change says
  `template: wb29`.
- Comments, key order and quoting of the storyboard stay: only the changed values are rewritten
  (`factory/yaml_patch.py`; the result is parsed again and compared before the file is written).
- Applied patches move to `EP/patches/applied/`.
- `scenes/PARAMS.md`: what is written by hand stays above the marker line `<!-- factory assemble: ... -->`; below it
  `assemble` writes one section per `scenes/*.html` with the template's leading comment block, so a param is documented
  once, in the template header.

### What `check` looks at

`blocker` fails the check; `important` and `note` are fixed or explained (the reviewers' блокер / важливо / дрібниця).
Thresholds: the `T` dict at the top of `factory/check.py`.

| finding | severity | how it is found |
|---|---|---|
| the scene does not render | blocker | the page throws, or has no `window.renderAt` |
| a black / blank frame for the whole scene | blocker | mean luminance, spread |
| a near-black frame with nothing standing out; a near-empty frame | important | mean luminance under 40 and under 0.4% of pixels brighter than the median + 40, in 80% of the scene |
| a frozen shot | important | a scene longer than 2 s where under 0.2% of the pixels ever change |
| a glitch, a shaking picture | important | a jump that comes back to the old picture within 0.24 s (one big, or three smaller ones) |
| an abrupt change of the whole frame | important | more of them than the scene's `cuts`; a flash (the frame gets much brighter) is not counted |
| `cuts: N` declared, fewer found | note | the scene length is an estimate before the voice, so the cut may lie after it |
| the end of the drawn world | important | only when the params set `zoom`: a straight vertical edge over the full height with nothing drawn on one side, or a flat strip at the top / bottom ended by a straight line |
| a plate out of the frame, in the caption band, over another plate; its text wider than it | important | the real box of the plate on the page (below) |
| digits on a screen text (`numbers_on_plates: words`) | blocker | the texts the scene drew; plates in params: from `lint` |
| Latin on a screen text in a Cyrillic video | important | the texts the scene drew |
| `lint` errors / warnings of a scene | blocker / important | taken from `lint` as they are (a plate in the caption band by its params, Latin in the voice, a shot over `max_shot_sec`) |
| the hero cut by the frame, feet off the floor, the hero under the captions, a text outside its object | important | only with `sceneBoxes` |

Scene lengths are the sheet's estimate (no voice yet); `--t mid` takes one still per scene (no motion checks).
Code does not see whether a body is whole, a face reads, the light is a gradient, a pose has weight, or the picture
shows what the line says: `check.md` ends with that list, and the sceptic and QA still look.

### What a scene tells the check: plates and `window.sceneBoxes(t)`

A plate is measured on the page when it is a DOM element with the class `plt` (or the attribute `data-plate`), or
when it is drawn on a canvas by a helper that returns its box `{x, y, w, h}` in grid units (`paperPlate`, `holoPlate`:
`PLATE_FUNCS` in `factory/check.py`; a new kit names its helper there).

A new template should also say what it drew. The hook is optional, pure like `renderAt`, and costs a few lines:

```js
window.sceneBoxes = (t) => ({
  grid: [216, 384],                 // the units of the boxes; leave out for frame pixels (1080×1920)
  hero: [x, y, w, h],               // the whole figure, hair and shoes included (or heroes: [[x, y, w, h], ...])
  heroCrop: true,                   // only when the shot crops the hero on purpose (a close-up)
  heroFeetY: 300, floorY: 300,      // the soles and the floor line under them: they may differ by 2 units
  plates: [{ s: "ТЕКСТ", box: [x, y, w, h] }],                           // plates drawn without a known helper
  text: [{ s: "ВЕНА", box: [x, y, w, h], inside: [x, y, w, h] }],        // a text and the board / screen / sign it sits on
});
```

Return the boxes as they are at time `t` (after the scene's own zoom and pan). `check` then reports a hero cut by a
frame edge, feet above or under the floor line, a hero more than half inside the caption band, a text that leaves its
object or the frame. Existing templates work without the hook; they are only checked by their frames and plates.
