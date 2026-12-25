# Shorts checklist: script logic, on-screen text, sound and pace

The three checklists every short video (Shorts / Reels / TikTok, 9:16) passes. The user set them on 18.12.2026
after ep01 of lights-on «Не выключай свет», whose defects are the examples below. `library/look.md` is how the
picture looks; this file is what the story says, where the text sits and how it sounds. Severities: `блокер`
stops the render or the release, `важливо` is fixed in this round, `дрібниця` may wait.

Who reads it: planner, storyboarder, sceptic and reviewer (part A before the voice, parts B and C for what they
plan), QA (all of it, on the finished video), dev (what QA reports).

## A. Script logic: checked on the text BEFORE the voice and the drawing

The planner writes the plan by these rules; the sceptic's plan round and the reviewer check them on `plan.md`
and on `storyboard.yaml` before `voice --draft` runs. A broken point is a `блокер`: re-voicing and redrawing
cost far more than fixing a line.

1. **Motivation does not contradict itself.** What each character wants stays the same from the first frame to
   the last, or it changes on screen for a reason (a conflict, a fear, a new fact) that the viewer sees.
   ep01: «Мне нужна комната. Одной.» → «Нам комнату.» → «Сегодня здесь только я.» with nothing in between
   is a `блокер`. Check: for each character, write their goal in one line per scene; any change needs the beat
   that causes it.
2. **A line belongs to the place where it is said.** Every line physically fits the frame it is in.
   «Просто высади меня и уезжай» is said at the car, outside, not at the motel desk. Check: for each line,
   name its place and its frame (`place` of the scene) and ask «can one say this here, now?».
3. **Every line has one owner and is heard as theirs.** Each line is attributed to exactly one character
   (`speaker` / `says`, the narrator only where the plan says so). Different characters sound apart: a voice
   of their own, or on the draft voice at least 2 semitones of pitch (or 0.1 of speed) apart (lint warns);
   between two speakers there is a pause (QA `voice_gaps`: ≥ 0.25 s), and the frame shows who speaks (their
   close-up, their mouth moves, they face the listener). A line the viewer cannot place is `важливо`.
4. **A strong cliffhanger.** A part ends on a concrete frightening or intriguing detail that makes the next
   part necessary: a fresh footprint, a chain that is open now, a shadow under the door, the light that changed,
   a sound from the room that was empty. Not a vague break, not an object without context. The detail is lit,
   close and held 1–1.5 s (look.md, eight checks, point 8), and the line before it or over it says what is wrong
   with it. A vague ending is `важливо`; no ending at all in a part that is not the last is a `блокер`.

## B. On-screen text and the 9:16 safe zone: the storyboard and the final QA

1. **The hook plate and every plate keep the video's style.** The opening plate is a banner of the video's own
   palette and look (a dark pixel banner with a thin frame for a horror: `captions.hook_box` dark,
   `captions.hook_text` light, `captions.hook_frame` a palette colour for the frame), never a bright template
   rectangle that breaks the mood (lint warns on a bright hook box). The plate leaves after 1.5–2 s: the render
   does it (`hook_plate_sec: [1.5, 2.0]` in `library/rules.yaml`). A plate out of style is `важливо`.
2. **Captions say exactly what the voice says.** Captions are read against the FINAL soundtrack. Two causes, two
   checks by code:
   - `text` (what the captions show) and `voice_text` (what the voice reads) say other words: lint error
     («Мы»/«Вы», «только я»/«ночую я»). `voice_text` only spells numbers and acronyms as they are said;
   - the voice said other words than its text: QA `captions_match_voice` compares every line with what Whisper
     heard in the take (the draft line by line, the paid final as a whole) and fails on any word that differs.
     Fix: another take (re-voice that line) or reword the line so it is said clearly; if Whisper misheard a
     word that is said right, QA listens and writes it in `qa.md`.
   A caption word that is not heard, or a heard word that is not in the caption, is a `блокер`.
3. **Everything readable stays in the safe zone.** Captions, plates, titles and the hook sit inside
   `safe_zone` of `library/rules.yaml` (10–78% of the height, 5–86% of the width): above it the status bar and
   the platform's tabs, below it the description, the music line and the bottom bar of Reels/Shorts/TikTok, on
   the right the like / comment / share column. They never cover a character, the key detail or its light.
   - Captions outside the safe zone: lint error (`captions.margin_v` of the theme sets their height).
   - A plate outside it: lint warning, `check` `plate_unsafe` (`важливо`).
   - The caption side margins keep text out of the button column.
   - Composition follows: characters stand so their feet are ABOVE the caption band, the floor or a dark
     foreground fills the band.
   A caption over a body or under the platform's interface is a `блокер`.

## C. Sound and pace: the storyboard, the mix and the final QA

1. **No dead silence.** A static or tense scene (a corridor, a wait at the door) is never silent.
   - Fill it with the place's own sounds: steps, a creaking door, a lock, a key card, the buzz of the lamp that
     is in the frame (`sfx` of the scene).
   - Add the project's ambient music bed (`music.file` in `project.yaml`, 18 dB under the voice): a dark tonal
     drone, the «гул», that runs under the whole video.
   - Broadband noise (wind, air, «room tone», hiss, rustle) is still never used: under a voice it sounds like
     static, not like a place.
   - QA `dead_air` fails any stretch over 1 s (`dead_air_sec`) with no voice, sound or music, except after a
     deliberate stop before the end.
2. **An accent before the final frame.** Right before the cliffhanger the sound cuts dead or hits: a scene
   sound on the reveal word with `music_stop: true` (the music stops on that sound, a 30 ms fade), a bang, a
   creak, a line cut off. The silence after it is wanted and is not dead air. No accent before the final
   reveal is `важливо`.
   After the accent and the cliffhanger the series episode closes with «Продолжение — в следующей серии.»
   (voice + plate «ПРОДОЛЖЕНИЕ СЛЕДУЕТ», look.md; lint checks it for series projects).
3. **A dense rhythm.** Every few seconds something happens: the plot moves, the shot changes or a sound
   accent lands.
   - No beat holds one shot longer than 4.5 s (`max_shot_sec`, lint), and the first 3–5 s are calm but already
     moving.
   - Pauses between lines are cut: QA `voice_gaps` fails a pause over 1.2 s (`max_line_gap_sec`) unless the
     scene asks for it with `pause_after`. A final run still too long is tightened with `voice_max_gap`.
   - Transitions are cuts, not slow fades.
   A sag (several seconds with nothing new) is `важливо`.

## What is checked by code

| point | where | severity |
|---|---|---|
| A3 two speakers sound the same | `lint` warning (`min_speaker_pitch_gap`) | важливо |
| B1 bright hook box | `lint` warning | важливо |
| B1 plate time 1.5–2 s | render (`hook_plate_sec`) | — |
| B2 `text` ≠ `voice_text` | `lint` error | блокер |
| B2 voice ≠ captions | QA `captions_match_voice` (strict for the draft voice and the paid one; the piper preview is only listed) | блокер |
| B3 captions outside the safe zone | `lint` error | блокер |
| B3 plate outside the safe zone | `lint` warning, `check` `plate_unsafe` | важливо |
| C1 silence over 1 s | QA `dead_air` | важливо |
| C3 pause over 1.2 s, speakers back to back | QA `voice_gaps` | важливо |
| C3 shot over 4.5 s | `lint` warning | важливо |

Points A1, A2, A4 and C2 need eyes: the sceptic, the reviewer and QA check them by the text, the sheet and the
frames.
