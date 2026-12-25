---
description: Ranobe pipeline for a project — import the book (file, saved site or chapter URLs), split it into 1–3 min episodes, build the cast (characters, outfits, places) and its pixel sprites, then hand episode N to /video
---

Arguments: `$ARGUMENTS` (project slug, optionally a source and/or what to do: import, split, cast, sprites, episode N).
Talk to the user in Russian. Full reference: `docs/novel.md`. Every step is code, $0; agents only read and write cast.yaml.

1. **Import** (if `novel/book.json` is missing or the user gives a source):
   `.venv/Scripts/python -m factory novel import <slug> [SOURCE] [--from N --to M]`. With no SOURCE, `novel.source` of
   project.yaml is used. A site that blocks the script: ask the user to save the chapter pages into a folder and import
   the folder. Report: chapters, words, range.
2. **Split**: `novel split <slug>` (1–3 min by default). Show the first 10 rows of the table it wrote into series.md
   and the totals. If episodes come out too long or short against reality, recalibrate `novel.compression` from a made
   episode (source words of its chapters / spoken words of its storyboard) and split again.
3. **Cast**: `cast scan <slug> --chapters A-B` for the chapters about to be made. One `general-purpose` agent on
   sonnet reads `novel/cast_candidates.md` and the chapters, and updates `cast.yaml` (see factory/cast.py for the
   format): real characters only, source_names exactly as the book writes them, a short `about`, a `look` built from
   what the text says (hair, build, clothes, colours from theme.yaml `scene` keys), the outfit with `from_chapter`.
   Places go to `locations` (with the scene that draws them if one exists), named things to `props`. Never invent looks
   the text contradicts; when the text says nothing, keep it simple and say so to the user.
4. **Sprites**: `cast sprites <slug>`, open `assets/cast/_preview.png`, look at it yourself (faces readable, nothing
   covering the eyes, the palette of the project), then show it to the user and wait for «да» or fixes. Fixes go into
   the character's `look`, then `cast sprites <slug> --id <id>`. For a hero the generator cannot do, follow the codixel
   skill (`.claude/skills/codixel`) and docs/novel.md.
5. **Outfits during the series**: whenever an episode's text changes a character's clothes, add an outfit with
   `from_chapter` and redraw that character; never change clothes otherwise.
6. **Episode**: `novel episode <slug> N` → `novel/episodes/epNNNN.md`; start `/video` with it as the brief source,
   `chapter: <first chapter>` at the top of the storyboard; `cast check EP/storyboard.yaml` before the render.
