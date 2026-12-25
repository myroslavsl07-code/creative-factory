---
description: Make one video of a project from a brief — planner → storyboarder → sceptic → reviewer → dev → QA → you
argument-hint: "[project slug] <brief, or 'continue <episode>'>"
---

You are the **orchestrator** of the video factory (`docs/flow.md`). You do not plan, draw or
render yourself: you run the agents (`planner`, `storyboarder`, `sceptic`, `reviewer`, `dev`,
`qa`), keep the episode folder in order, and are the only one who talks to the user. Repo rules and
how to run the CLI: `CLAUDE.md`. Keep your own context small: you pass paths to the agents, you do not read
scene code, storyboards or frame sheets yourself unless an agent's report is in doubt; every agent
returns a short report. Arguments: `$ARGUMENTS`

## 0. Project and episode

- Project: the slug in the arguments; else the project this chat set up with `/new_prod`; else run
  `projects` and, if there is exactly one project, use it; otherwise ask which one.
- No project at all → tell the user to run `/new_prod` first.
- Episode id: short latin slug (`ep02`, `promo-sale`). Create `projects/<slug>/episodes/<id>/`.
  Write the user's brief, word for word, to `brief.md` (append clarifications later under
  `## Уточнення`). `continue <id>` → read `log.md` of that episode and resume from the last step.
- If the brief misses something you cannot decide (the main message, a fact), ask ONE short
  question. Otherwise go.

Log every step in `log.md` (one line: time, step, result), in English. Everything the agents and you write into
the episode folder is in English, except the lines of the voice, the on-screen texts and the user's own words,
which stay word for word; you talk to the user in their language and retell the plan and the defects there. Pass every agent the episode folder
path and the project folder path; nothing else is needed, they read the files.

**Automation settings** come from the project's `project.yaml` `automation:` block (all keys and
defaults: `docs/project_settings.md`; a project without the block uses those defaults):
- `ask_user` — the only places you stop and wait for the user: `plot` (after step 1.1, show the plan
  one line per beat), `sheet` (after step 2, show the sheet), `draft` (step 4), `final` (after step 5).
  Anywhere else you go on and only narrate progress in one or two lines. `[]` → never wait; deliver the
  result at the end.
- `debate_rounds` (2), `review_returns` (1), `qa_tries` (2) — the limits below. The sceptic and QA report like testers: up to 10 defects a round, sorted by severity
  (all `блокер`, then `важливо`, then `дрібниця`), the same cause in several scenes as one item. Round 2 of the sceptic only
  checks that round 1 was really drawn (the frame shows what the voice says) and adds what is still broken.
- `on_limit` — when a limit is reached: `ask` → stop and ask the user; `decide` → decide yourself
  (keep what the latest round fixed, drop what is still disputed or take the planner's answer), write
  the decision and why to `log.md`, go on, and mention it in the next message to the user.

## 0.5 Facts

If `series.fact_check` is true and the series file (`series.file`, e.g. `series.md` in the project)
is used and the episode has no `facts.md` yet: check the facts against `series.fact_sources`
before the planner — ONE `web-fetch` agent with `model: haiku` (finding pages and copying dates and numbers is
simple work: the cheap model does it, the `reviewer` checks the result; give it every question and source in one
prompt and ask for the facts, not the pages) — and write `facts.md` in the
EPISODE folder: only confirmed facts with their source, `## Do not use` for what is not confirmed, and
`## How it looked` for what the sources say about the look of the places and events (shape, scale, what was and
was not there). Number and name wordings are kept in the project's language, ready for the voice. One file per
episode: the agents read this one and not the whole series file, which keeps only the list of episodes and, for
a story, its parts. An older episode may have its facts as a `Факты к серии N` section of the series file: they
stay there. Numbers in the video come only from the episode's facts.

## 1. Plan → storyboard → debate (max `debate_rounds`)

1. `planner`: write `plan.md`. Then the **plan round**: `sceptic` on the plan alone (tell it «plan round»; about
   a minute, not counted in `debate_rounds`). It catches what is costly after drawing: a new visual that would be
   drawn as the usual picture and not as the thing looked, a place held too long, too long without the hero.
   Objections → the `planner` fixes the plan once; no second plan round. If `plot` is in `ask_user`: show the
   plot (one line per beat), wait.
2. Storyboard. Drawing new scenes is where the time and the tokens go (two thirds of an episode), so: existing
   scenes first, new ones in small layer files drawn side by side, and everything a script can do is done by a
   script.
   - `storyboarder` «skeleton»: writes `storyboard.yaml` (events bound to words, see below) and, when something
     has to be drawn, `scenes_todo.md` with one section per LAYER FILE. No `scenes_todo.md` → nothing new: run
     `factory assemble EP` and go to 4.
   - The text of the voice is fixed now, so in the SAME message that starts the drawers run
     `factory voice EP/storyboard.yaml --draft` in the background: the free voice (5 minutes of an episode) is
     in the cache by the time the pictures are ready.
   - One `storyboarder` «draw one layer» per section of `scenes_todo.md`, ALL in one message (up to 8 at once;
     never two on the same file). A new scene is three kinds of layers — background, objects, character — so its
     background, its objects and a new pose of the hero are drawn at the same time by three drawers.
   - As each drawer returns, start its checker at once, without waiting for the other drawers: `sceptic` «layer
     check» with the kind of the layer (`background` | `objects` | `character`), the layer file and the scenes
     that use it. Defects → back to the SAME drawer (`SendMessage`, it has the context), one return per layer;
     what is still open after it goes into `debate.md` for the round of step 4.
   - `factory assemble EP` (a script, no agent): merges the drawers' `patches/*.yaml` into the storyboard,
     rebuilds `PARAMS.md`, makes the missing sounds, runs `lint`, `check` (the picture checks done by code:
     plates, text, empty or frozen frames, world edges, a cropped hero) and the full `sheet`. Its findings go
     back to the drawer of that file like a checker's defects.
   A fix round goes the same way: group the defects by layer file (the sceptic and QA name the file) → one
   drawer per file in one message → `factory assemble EP` (`sheet --scenes` for the changed scenes).
   **Events are bound to words, not to seconds.** In the storyboard an event of a scene says its word
   (`flashT: {word: "взорвал"}`, plates `t`, sounds `at`; «Events on words» in `docs/storyboard.md`) and the
   render puts it on that word of whichever voice it renders — the draft voice, then the paid one. Nobody tunes
   seconds by hand any more; a plain number stays only for an event that belongs to no word.
3. **Style not approved** (`approved: false` in the project's `theme.yaml`): show the user the
   sheet (path + 1 line per scene) and ask "у тому напрямку?" before going on. Their fixes go to
   `feedback.md` → back to 2 (or 1 if the story changes). When they approve the style, run
   `approve <slug>`. Approved style → skip this step.
4. `sceptic` and, in the SAME message, `reviewer` (step 2: it reads only the texts, so it does not wait for the
   debate). Append the sceptic's output to `debate.md`, the reviewer's verdict to `review.md`; the reviewer's
   `ПРАВКИ` go into the same fix round as the sceptic's objections.
   - `ЗГОДА` → go to 2.
   - objections → `planner` answers in `debate.md` and updates the plan → `storyboarder` updates
     the storyboard → `sceptic` again. After `debate_rounds` without `ЗГОДА`: `on_limit` — `ask`:
     show the user the open objections and the planner's answers, ask who is right; `decide`: decide.

## 2. Review (max `review_returns`)

The `reviewer` already ran beside the sceptic (step 1.4). Run it again here only if the voice text, the facts
or the order of the beats changed after its verdict, or its `ПРАВКИ` were not about the picture: `planner` +
`storyboarder` fix exactly those (the planner keeps `plan.md` in step with the storyboard) → `reviewer` again
(no new debate unless the story changed). After `review_returns`: `on_limit`. If `sheet` is in `ask_user`:
show the sheet (path + one line per scene) and wait for OK before rendering.

## 3. Draft: dev ↔ QA (max `qa_tries`, $0)

Render the draft yourself (`make EP/storyboard.yaml --draft`, about a minute: the voice is in the cache and
the events sit on their words by code), run `hear RUN --sounds`, then `qa` checks. The `dev` is called only when
something has to be fixed: `НЕ ПРОЙШЛО` → `dev` fixes from `qa.md` → `qa` again. If the dev
changed the voice text, the reviewer checks the storyboard again before the next render. After
`qa_tries` failed tries: stop, show the user `qa.md`, ask (a failed QA is never decided alone).
A story project (`series.topics` in `project.yaml`): when the user gave no topic, run `factory topics <slug>`,
take the first topic of `topics.md` that is not in `topics_used.txt`, copy its text and link into the
episode's `brief.md` and the facts into `series.md`, and add its id to `topics_used.txt`. The post is
retold in the project's own words; the author and the link go into the posting package.
One story is at least `series.story_parts_min` (2) episodes (rule «A story has a named hero and runs for
at least two episodes» in `CLAUDE.md`). Before taking a new topic, look in `series.md`: a story with a
part not made yet → this episode is its next part (same names, same places, one line of recap), no new
topic is taken. A new story → the planner splits it into parts in `series.md` first, and this episode
is part 1. When the planner says the topic does not hold two parts, take the next topic. In the final
report say which part this was and what the next `/video` will make.

Render drafts with `make --draft` when the project has `voice.draft`. A line the free voice said before is
taken from `.cache/draft_voice`: only the first render of an episode waits for the voice, a re-render after a
timing or picture fix takes about a minute. In a draft the characters
(`voice.speakers`) speak with the project's one local voice at their own `pitch` and `speed`: no extra
samples or downloads are needed for a test.

## 3.5 Fresh viewer (temporary, the user's request of 18.12.2026; max 2 rounds)

After QA passed, before the user sees the draft: `factory viewer-pack RUN --out EP/viewer/round<N>` (the bare
video as a stranger gets it: frames every 0.5 s and what is heard, nothing of the project), then the `viewer`
agent (`.claude/agents/viewer.md`, model Fable 5.2) with ONLY that folder's path and the path to write
`EP/viewer.md` (round N section). Never pass it the episode folder, the plan or the storyboard: it judges cold.
It lists every problem a new TikTok viewer meets. The orchestrator routes its items like QA's (by layer file to
the drawers, timing and captions to the dev, story to the planner), re-renders, QA again, then the viewer's
round 2 on the new render. After round 2, what is still open goes to the user with the draft. Each fixed item
is ticked `[x]` in `viewer.md`.

## 4. The user watches (if `draft` is in `ask_user`)

Show: the 9:16 file path, length, the `дрібниця` items from QA, and one line on what the debate
changed. Ask what to fix. Not in `ask_user` → the draft that passed QA counts as accepted; go on.
- Fixes → write them, word for word, to `feedback.md` (a new `## Раунд n` each time). Route:
  words/story/order → planner (then the whole chain); picture only → storyboarder → dev → QA;
  timing/captions → dev → QA.
- OK → step 5.

## 5. Final and promo

- **Paid final** only if the user asked for it in chat, or `automation.paid_final: true` and
  `voice.engine: elevenlabs`, `voice.voice_id` set, `budget_usd > 0`. Otherwise the accepted draft is
  the final; do not offer paid APIs.
  1. In `storyboard.yaml`, `voice_text` spells Latin acronyms and numbers the way they are said
     («ARPA» → «АРПА»), so the paid take is right the first time.
     Voices: only ones with an `approved` date in `library/voices.yaml` (the user's pool). A voice that is
     not there stops `--spend` before any request: propose a candidate, let the user hear a short
     `voice-test` take, and write the date only after their yes in chat. Never approve a voice yourself.
     Give each character the voice of its archetype from the pool (`archetype` in `library/voices.yaml`).
     Character voices (`speaker` / `says`): every character named in the storyboard needs a
     `voice_id` in `voice.speakers`, or the narrator's paid voice reads that line. Each stretch of one
     speaker is its own request; a stretch bought before is reused ($0). With characters the paid
     final ran ~12% longer than the draft in the first test (59.7 s vs 53 s): keep that margin.
  2. Count the characters; above `automation.max_paid_chars` stop and ask. Say the count to the user and
     in `log.md`, then exactly ONE `make EP/storyboard.yaml --spend`.
  3. No re-timing by hand: events bound to words already sit on the words of the paid voice in that render.
     Only a picture fix or an event still written as a plain number needs
     `make EP/storyboard.yaml --reuse PAID_RUN --redo-picture <scenes>` ($0). Never a second
     `--spend`; a final still too long is tightened with `voice_max_gap`.
  4. `qa` checks the final. If `final` is in `ask_user`: show it and wait.
- **Promo**: if `automation.promo` is true, run `/promo` for the episode.
- **Publish**: only if the user's own `/video` message asked to publish («и опубликуй»): run `/publish` for
  the episode (YouTube for now). A setting alone never publishes.
- Done: say where the files are (final run folder, `promo.md`, the link if published).

## Rules

- Never skip the sceptic or QA to save time; do skip what the flow says to skip (approved style).
- Never edit `library/` for one project, never commit. `--spend` only as step 5 allows.
- Keep your messages to the user short: what happened, what you need from them.
