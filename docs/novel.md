# Ranobe / novel projects

A long book becomes a series of 1–3 minute episodes by code; the cast (characters, their outfits, places, things)
lives in one file per project; every generated character is a pixel sprite sheet made by code. No API, no money.

## The flow

```
novel import ─► novel split ─► cast scan ─► cast.yaml (agent + user) ─► cast sprites ─► user approves _preview.png
                                                                                   │
              novel episode N ─► novel/episodes/epNNNN.md (source + who/where/outfits) ─► /video as usual
```

1. `python -m factory novel import PROJECT [SOURCE]` — SOURCE: .txt/.md (chapters found by «Глава N» / «Chapter N» /
   «第N章» headings), .fb2, .epub, one saved .html, a folder of saved pages (a downloaded site, natural order), or a
   chapter URL with `{n}` plus `--from/--to` (one page per `--delay` s, raw pages cached in `novel/raw/`). Without SOURCE
   it takes `novel.source` of project.yaml. Import in pieces: chapters already there are replaced by number.
2. `python -m factory novel split PROJECT` — episodes of `novel.episode_sec` (default 60–180 s). Length is estimated
   as source words / (compression × tempo): `novel.compression` = source words per spoken word of the retelling
   (measure it on a made episode: forty-millennia ep01 = 11), tempo = the project's measured words/s. Cut priority:
   chapter end > scene break (`***`) > paragraph end outside a dialogue; a line ending on ?/!/… is a small bonus.
   An episode never crosses a season (`novel.seasons`). Made episodes (`episodes/epNN` exists) never move.
   `--mode chapter` = one chapter one episode (short chapters joined, long ones cut).
3. `python -m factory cast scan PROJECT [--chapters 1-50]` — capitalised names counted in the text →
   `novel/cast_candidates.md`. The agent reads the chapters where they appear and writes the real ones into
   `cast.yaml`: name as the video says it, source_names as the book writes them, aliases, role, first_chapter, a short
   `about`, a `look` and the first outfit. The user checks the list.
4. `python -m factory cast sprites PROJECT [--id X]` — a sheet per outfit of every `sprite: generated` character
   (`assets/cast/<id>/outfit<k>.png`), the contact sheet `assets/cast/_preview.png` (show it to the user) and
   `scenes/_cast.js`. A scene includes it with `<!--INCLUDE:_cast.js-->` and draws
   `castActor(g, id, anim, t, x, gy, {chapter, scale, dir})`; anim: idle, talk, walk, point, shout.
5. `python -m factory novel episode PROJECT N` — the episode's source text with who is in it, the outfit each one
   wears at that chapter and the places (with their scenes). This is the planner's brief material.
6. `python -m factory cast check EP/storyboard.yaml` — every speaker / actor is in the cast, every generated one has
   its sheet. Put `chapter: N` at the top of the storyboard so the right outfit is checked and drawn.

## Clothes change only with the story

An outfit is never pinned forever and never changed for variety. When the text of an episode changes what a
character wears (new robe, armour, a disguise, torn clothes), add an outfit to that character with `from_chapter`,
a `name`, an `about` in words and its `look`, then `cast sprites PROJECT --id <id>`. Earlier episodes keep the old
one (the outfit is chosen by chapter).

## Drawing better: the codixel skill

`.claude/skills/codixel` (MIT, github.com/mankidev/codixel) is the rulebook for pixel art by code: work from a
reference, limited ramps, selective outline, rigs, checking every step on a picture. Use it when a hero needs more
than the generator gives (a unique silhouette, a monster, a mount): draw from a reference the user gives or from the
generated sheet, keep the project's palette, save into `assets/cast/<id>/`, and mark the character `sprite: pack`
(PNG sheets baked by `factory sprites`) or `sprite: rig` (drawn by the project's own scene code).

## Places

`locations` in cast.yaml: one entry per place with `scene` (the project's template that draws it) and default
`params`. A place is drawn once and reused: the planner takes the scene of the place from the episode source file,
a place with no scene yet goes into `scenes_todo.md`.
