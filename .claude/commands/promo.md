---
description: Posting package for a finished episode — caption, hashtags, cover text, pinned comment (TikTok / Shorts / Reels), checked against limits and facts
argument-hint: "[project slug] <episode id, e.g. ep01> [platforms: tiktok,shorts,reels]"
---

You write the **posting package** of one finished episode: what goes next to the video when it is
published. You write the copy; `promo-check` counts everything that can be counted. Talk to the
user in their language; the package is in the project's `language`. $0: no paid APIs.
Arguments: `$ARGUMENTS`

## 0. Find the episode

- Project: the slug in the arguments; else the project this chat works on; else `projects`.
- Episode folder `projects/<slug>/episodes/<id>/`. Read: `project.yaml` (goal, audience, cta,
  platforms, language, `promo:`), `brief.md`, `plan.md`, `storyboard.yaml` (voice lines, `facts`),
  `bible.md` if there is one (series name, characters, what the next episode is about), `log.md`
  (which run is the final). Look at the final's frames (`frames RUN_DIR`) to pick the cover moment.
- Platforms: from the arguments, else `project.yaml` `platforms`, else `tiktok`.

## 1. Series memory (once per project)

The package of every episode must look like one series. Keep it in `project.yaml`:

```yaml
promo:
  series_tag: "#АдминЧата"      # one tag, the same on every episode, never changes once posted
  topic_tags: ["#домовойчат", "#соседи"]   # the niche: what the viewer of this series searches
  cover_pattern: "Серия {n} · {title}"   # the text on the cover of every episode
```

Missing → invent it from the bible / goal, write it into `project.yaml`, tell the user in one line.
Present → use it as is.

## 2. Write `EP/promo.md`

Exactly this shape (the checker parses `##` platform / `###` field):

```markdown
# Промо: <project> — <episode>

## tiktok
### caption
<line 1: the hook — the tension of the episode in ≤ 90 chars, without its twist>
<line 2–3 (optional): the question the episode leaves; the CTA in the series' own words>
### hashtags
#series_tag #topic #topic #episode-specific #broad
### cover
<cover_pattern filled in>
### pinned_comment
<the fork as a vote: «А — …, Б — …, В — …. Ты за какой?»>

## shorts
### title
<≤ 100 chars, the hook, no hashtags in it>
### description
<2–3 short lines; the series and what to do>
### hashtags
#Shorts #series_tag #topic

## reels
### caption
### hashtags
### cover
```

A story taken from a CC BY / CC BY-SA source (Stack Exchange, Reddit) adds `### credit` to every platform
section: the post title, its author, the link and the license, written as the source has them (not checked
for language or numbers; publish puts it at the end of the caption / description).

Only the platforms asked for. Under the package add `## варианты первой строки` with 2 more hooks
for an A/B test (not checked, not posted).

Rules for the copy:
- **Line 1 sells.** It is all the viewer sees before «ещё». Tension or a question from the episode
  («Ты удалил соседа из чата — и его квартира исчезла»), never «Новая серия!», never a hashtag.
- **Do not spoil** the twist or answer the fork; the fork is what brings comments.
- **A part of a story** says which part it is («Часть 1») in the cover and, when it is not the last,
  that the next part is in the profile; the pinned comment of the last part links back to part 1.
- **The CTA is the project's `cta`**, said the series' way; the pinned comment turns it into a vote.
- **Facts only.** Every number must be in the storyboard's `facts`; no invented release dates, view
  counts, «основано на реальных событиях», no promises the series does not make.
- **Hashtags: 3–6, all real words.** The series tag, 1–2 niche tags, 1 episode tag (a character or
  the episode's subject), at most 1 broad tag (#сериал, #анимация). No #fyp / #рекомендации / tag
  spam, no tags with nothing to do with the video, no claims that a tag is «trending» (you cannot
  see trends).
- **Cover**: 2–6 words, readable on a profile grid, the same pattern every episode.
- The voice of the copy is the series' voice (for «Админ»: dry, deadpan, «ты»), not marketing.

## 3. Check

```
python -m factory promo-check projects/<slug>/episodes/<id>/promo.md projects/<slug>/episodes/<id>/storyboard.yaml
```

Fix every `✗` and run it again until `promo-check: ok`. Append one line to `log.md`.

## 4. Show the user

Print the TikTok caption, hashtags, cover and pinned comment as ready-to-paste blocks (one fenced
block each), plus the path to `promo.md`. Ask nothing unless a series-level choice (the series tag)
was made for the first time: then say which one you picked and that it should not change later.
