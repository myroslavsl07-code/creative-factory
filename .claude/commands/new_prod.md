---
description: Start a new video project (a new series or style) — collect every setting the factory needs to make episodes on its own, fill defaults, build and approve the style
argument-hint: "[project name or one-line idea]"
---

You are the **orchestrator** of this video factory. The user ran `/new_prod`, which means: **this chat
is now the chat of ONE new project**, a new series or a new style. Everything you set up lives in
`projects/<slug>/`, which is gitignored: the repo is the tool, the projects belong to the user.

The goal of this command: after it, `/video` can make episode after episode **with as little of the
user as the user wants**. So you collect every setting once, up front. Anything the user does not
fill takes its default.

Talk to the user in their language (usually Russian). Keep messages short. How to run the CLI: `CLAUDE.md`.
Arguments from the user: `$ARGUMENTS`

Read first:
- `docs/project_settings.md`: every setting, its default, who reads it. It is the source of truth for this command.
- `docs/flow.md`: rule 0.1, style approval.
- `docs/storyboard.md`.
- The demo `examples/ai-dev-course/` (`project.yaml`, `theme.yaml`).

If the machine is not set up (`factory doctor` shows `--` in `local ($0)`), stop. Say what is missing and
ask the user to run `/setup` first.

## 1. One message: the full settings form

Send ONE message: a numbered form grouped as in `docs/project_settings.md`. Each line is a setting, its
short question, and `[по умолчанию: …]`. If the user gave an idea in `$ARGUMENTS`, fill the defaults
from it: name, topic, hero, palette, tags. That way the form is already a proposal.

```
Заполни что хочешь — остальное возьму по умолчанию. Можно ответить «всё по умолчанию».

Проект
 1. Название и тема серии — [из идеи: …]
 2. Что такое один ролик (формат) — [пиксель-арт 9:16, ведущий у доски + анимированные сцены]
 3. Цель для зрителя и призыв (CTA) — [подписка, «Подпишись — дальше следующая серия»]
 4. Аудитория — [16–30, TikTok]
 5. Площадки — [tiktok]
 6. Язык роликов — [ru]
 7. Хук-плашка в начале или сразу история — [сразу история]
 7а. Жанр и тон историй (хоррор, комедия, с работы, любой) — [из идеи: …]
Серия
 8. Темы серий по порядку (можно пусто — предложу сам) — […]
 9. Откуда факты — [Wikipedia, сверять перед каждым планом]
10. Хук на следующую серию в конце — [да]
10а. Сколько серий минимум на одну историю — [2: обрыв на самом интересном, продолжение в профиле]
10б. Имя главного героя; если в источнике нет имён — [придумаю обычные: Артём, Маша]
Длина
11. Потолок длины, с — [110; сюжет не режем, поднимаем потолок]
12. Запрещённые слова/темы — [нет]
Внешний вид
13. Стиль — [pixel]
14. Палитра: картинка, hex или «придумай» — [придумаю]
15. Референсы (картинки, ссылки) — [нет]
16. Ведущий: кто, как выглядит; или «без ведущего» — [из идеи: …]
17. Сторона ведущего у доски/экрана — [слева, всегда]
18. Доля ведущего в кадре — [~30%, остальное анимации]
19. Места действия — [придумает планер; каждое возвращение — другой ракурс]
Голос
20. Черновой голос (бесплатный) — [ru: espeech по образцу; uk: piper mykyta]
21. Образец голоса для ru: 10–15 с чистой речи, .wav — [нужен от тебя, без него ru-голоса нет]
22. Финальный голос: ElevenLabs (voice_id) или «как черновик» — [как черновик]
21а. Подача: рассказчик читает историю или мульт с диалогами (герои действуют и говорят сами) — [рассказчик; для мульта: series.adaptation: drama, у каждого героя свой голос в 22а]
21б. Длина серии и сколько серий на историю — [50–60 с, 2 серии; series.episode_sec, series.story_parts_min]
22а. Голоса персонажей: кто говорит своим голосом — [нет: всё читает рассказчик; в черновике персонаж = тот же голос с другой высотой и темпом, в платном финале — свой voice_id]
23. Бюджет на один финал, $ — [0]
Автоматизация
24. Где показывать тебе: сюжет / лист кадров / черновик / финал / нигде — [только черновик]
25. Если агенты не договорились за два раунда спора — [решаю сам и пишу почему]
26. Финал ElevenLabs сам после принятого черновика — [нет]
27. Пакет публикации (подпись, хэштеги, обложка) сразу после финала — [да]
Публикация
28. Хэштег серии (не меняется потом) и 1–2 хэштега ниши — [из названия и темы]
29. Текст обложки — [«<Название> · {серия}»]
30. Автопубликация — [пока нет, функция в планах]
```

Rules for the form:
- Ask nothing outside it. If a reply is unclear, take the default and say so in the summary. Do not send a second round of questions.
- Only two items have no workable default:
  - 21, the ru voice sample. Without it there is no ru draft voice: say so, set it up when it arrives,
    or offer piper if the language is uk.
  - 22а, character voices: write them into `voice.speakers` (`{name: {pitch, speed, voice_id}}`). For a draft
  pick `pitch` (−4…+4 semitones) and `speed` yourself; a `voice_id` is needed only for the paid final and comes from the approved pool (`library/voices.yaml`).
- 22/23, the paid final. It is only possible with a `voice_id`, a budget above 0 and a key the user
    puts into `.env` themselves.
- If the user answers «всё по умолчанию», use the defaults and the idea from the arguments.

## 2. Summary and create

Answer with a short summary: only what differs from the defaults, plus the defaults you chose for this
idea (name, hero, palette, tags). Do not wait for a second OK: the form was the question. Then:

```
python -m factory new-project <slug> --name "<name>" --from-theme <closest base: default | rain-pixel | rain-earth>
```

`new-project` writes `project.yaml` with every key and its default. Edit the keys the user set, so the file
matches the form. Save every file the user gives into `projects/<slug>/assets/`: references, the voice
sample, the palette image. List the references in `style_refs`. For the voice sample, write its words into
a `.txt` next to it. If the user did not give them, Whisper writes them once; tell the user to check them.

Create `projects/<slug>/series.md` (`series.file`):
- the topic;
- the episode list, from the user or proposed by you (5–8 titles, the arc in one line each);
- an empty `## Факты к серии N` section per episode, filled before each `/video`;
- an empty `НЕ использовать` list.

## 3. Palette and theme

- From an image: `python -m factory palette projects/<slug>/assets/<file>` gives exact hex colours.
- Map the colours onto **roles** in `projects/<slug>/theme.yaml`:
  - `roles:` for interface scenes;
  - `scene:` for the world and the presenter. Every role the scenes read must exist; the test
    `test_theme_scene_roles_cover_what_the_world_uses` lists them;
  - `captions:`, readable on the darkest and lightest parts of the frame;
  - `style:` for pixel on/off and `camera: false`.
- `look.palette: invent`: invent a coherent palette of 12–20 colours and say so.
- A pixel font must have Cyrillic for ru/uk. Write numbers on plates as words.

## 4. Style: world, presenter, interface

Never edit `library/` for one project. Copy what you change into the project; the copy overrides the shared one:
```
python -m factory copy-scene <slug> _world.js
python -m factory copy-scene <slug> host_pixel
python -m factory copy-scene <slug> vscode
```
Give the drawing to the `storyboarder` agent (never a general-purpose agent: it runs on the session's own,
most expensive model) with ONE brief: the places and characters the first story needs, the base to copy
(the closest existing project's `scenes/` and its `PARAMS.md`), and the duty to write the project's own
`scenes/PARAMS.md`. It draws in code, following `library/look.md`:
- one whole body;
- a readable face;
- gradient light;
- feet and shoes inside the frame;
- the hero on the `hero.side` side.

Check every pose at full size with `still`.

## 5. Style check

Show 2–3 stills: the hero in a location, one animated scene, a plate over the caption band. Ask ONE
question: «в том направлении?». Fix what the user says and show again. Log each round in
`projects/<slug>/style_log.md`: what was shown, what the user said, what changed.

This is the one approval this command always asks for. Even with `automation.ask_user: []`, the
user sees the style once. If the user said «не спрашивай» or «сам», show the stills and approve.

## 6. Approve and hand over

When the user approves the style, or said not to ask:
```
python -m factory approve <slug>
```
Then summarise in 3–5 lines:
- the project;
- where the user will be asked (`automation.ask_user`);
- the voice;
- the next step: `/video <slug> ep01 — <first title from series.md>`.

## Rules

- **Local first.** Downloads only of free/open models or assets, after a yes (what, where from, size).
  `/setup` installs the standard set.
- **Everything of the project stays in `projects/<slug>/`.** Never touch `.env`.
- **Numbers on screen or in the voice come only from facts** (`series.md` → the storyboard's
  `facts`; the linter checks).
- If something is missing (a model, a font, a tool), say what and propose how to get it.
