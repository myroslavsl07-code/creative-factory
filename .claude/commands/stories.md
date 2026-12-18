---
description: Find the next story for a project on Reddit through the project's own Reddit login — popular posts read by code, every story logged so none repeats, one picked that holds a whole series (3+ episodes)
---

Find the next story for one project. Arguments: `$ARGUMENTS` (project slug; optional subreddits, period).
Talk to the user in Russian. Spend few tokens: code reads Reddit, one cheap agent reads the few long texts.

## Account

Each project has its own Reddit login, like the publishing logins: a Chrome profile
`.cache/publish_profile/<slug>/reddit`. First time, or when the command says the login is gone:
`.venv/Scripts/python -m factory topics <slug> --login` opens a plain Chrome window on reddit.com/login; the
user signs in THEMSELF and closes it. Never type a password or a code.

## Settings (project.yaml)

- `series.topics.subreddits` — the subreddits the project takes stories from (a horror `genre` without them:
  LetsNotMeet, Thetruthishere, Glitch_in_the_Matrix, creepyencounters — first-hand accounts; nosleep and
  shortscarystories only when set by hand, their authors keep the rights); `period`, `min_score`.
- `series.story_parts_min` (e.g. 3) and `series.episode_sec` (e.g. [70, 90]) — the code then keeps only
  stories long enough for the whole series (3 × 80 s → at least ~900 words).
- `series.adaptation: drama` — the story becomes a cartoon: characters act and speak (planner, sceptic).

## Steps

1. `.venv/Scripts/python -m factory topics <slug> --source reddit [--subs a,b] [--period month] [--top 10]`
   One page per subreddit, at a person's pace. Every story that passes the filter goes into
   `PROJECT/stories.json` (status `seen`); `picked` and `rejected` ones never show up again.
2. Read `PROJECT/topics.md` (titles, scores, lengths, an excerpt). Drop the «⚠ нужно разрешение автора»
   ones (nosleep, shortscarystories: the authors keep the rights; taken only when the user says they have
   the author's permission) and the ones that plainly do not fit `genre` / `tone`.
3. Judge the 3–5 best by their full text: ONE `general-purpose` agent with `model: sonnet`, given the path of
   `topics.json`, the ids, `story_parts_min`, `episode_sec`, `adaptation`, and this rubric; it returns a short
   table, not the stories:
   - parts: how many episodes of `episode_sec` the story really holds without invented events; for each
     part, one line «what happens → the cliffhanger»;
   - drama: the characters (who acts, who speaks — at least two), what they do in the frame, the lines
     that can be said aloud, the places; a story that is only one person's thoughts in one room is weak;
   - the scare / the payoff of the end; a weak or missing ending is a reason to reject;
   - verdict `подходит` / `нет` + one line why.
4. Record every verdict: `topics <slug> --mark <id> rejected --note "<why>"` for the ones dropped in 2–3,
   and for the chosen one `topics <slug> --mark <id> picked --note "<series name>"`.
5. Write the chosen story into the project's `series.md`: `## История: <name>` with the link, author,
   subreddit, the full source text under `### Источник` (retold, never read out, in the videos), and the
   split into parts from the agent's table. The planner refines it before part 1.
6. Tell the user in 3–5 lines: the story (title in Russian, subreddit, score), how many parts and the
   cliffhangers, the runner-up. Inside `/video` with no stops: go straight on to part 1.

## Rules

- A post is someone's text: the video retells and dramatizes it in the project's own words; the author and
  the link go into `brief.md` and the posting package (`### credit` in `promo.md`).
- Reddit keys in `.env` (if the owner adds them) are used instead of the browser; never touch `.env`.
- No LLM browses Reddit: if the command fails, report its message; do not open Reddit in a browser tool.
