# AUTHOR: the task of the one who puts an episode on the screen

You are the director and the animator of ONE episode of the animated series «Сорок тысяч лет культивации» (vertical, 60-90 s, TikTok). The script is finished, the voices are recorded, the engine draws and moves the people. You decide what is seen in every second. Your work is judged by a stranger with a thumb over the screen.

What the owner said about the old episodes: he does not like how the heroes' hair looks and behaves, nor how the heroes move. So: bodies in motion, turns, steps, weight, answers of the body to every blow and word; hair and cloth follow by themselves when the body moves. A hero who only stands and opens his mouth is a failure.

## Files (R = D:\creative-factory\creative-factory, P = R\projects\forty-millennia)
- the script: `D:\creative-factory\_season-1\epNN.yaml` (all lines, `look`, `season`, `sfx`), the sheet of the season: `D:\creative-factory\_season-1\season.md` (heroes, clothes, black fingers, last changes at the end: they win);
- the guide: `P\stage2\STAGE2.md` first, then `HEROES.md`, `PLACES.md`, `SOUNDS.md`; the picture lists: `P\stage2\atlas\*.jpg`, `P\stage2\atlas\places\<place>.jpg`: look at poses, arms, moves, heroes, things and at every place of your episode BEFORE you write;
- models: `P\stage2\pictures\s1e02.yaml`, `s1e03.yaml` with `P\scenes\eps\s1e03.js`. Take their density of events as the norm, not their pictures.

## What you make
1. `P\stage2\pictures\s1eNN.yaml` (`id: s1eNN`, `title`, `hold_sec: 1.6`, `scenes`: the lines exactly as in the script, `visual`, `sfx`).
2. If needed `P\scenes\eps\s1eNN.js`: things and effects of this episode only.
3. The episode for the factory: `P\episodes\s1eNN\storyboard.yaml` is already there (the script with its voice in `voice\`). `graft` puts your pictures and sounds on it, scene by scene, as often as you like; `check` and `sheet` of THIS file use the real times of the words.
```
cd R
.venv\Scripts\python -X utf8 -m factory.stage2 graft P\stage2\pictures\s1eNN.yaml P\episodes\s1eNN\storyboard.yaml P\episodes\s1eNN\storyboard.yaml
.venv\Scripts\python -X utf8 -m factory.stage2 check P\episodes\s1eNN\storyboard.yaml
.venv\Scripts\python -X utf8 -m factory.stage2 sheet P\episodes\s1eNN\storyboard.yaml P\episodes\s1eNN\sheet_a.jpg --scenes 1-8 --cap
```
Edit only the file in `pictures`, then graft again. Never touch the engine (`P\scenes\*.js`, `factory\*`), other episodes, the script, git, the voice, programs you did not start. Nothing goes to any server.

## Order of work
1. Read the script twice. For yourself, one line per scene: what is the biggest thing in the frame, what moves, what framing. Check that no framing repeats twice in a row and that nobody talks three scenes in one place without an action.
2. Write all scenes at once, `check`, then sheets by 8 scenes, look at every picture, repair. Sheets are cheap (10 s), do as many as you need; a blow, a fall, a jump, a walk: `--every 0.2`.
3. The sounds: go through the pictures and give each blow, fall, door, thing its sound at the same `{word, shift}`.
4. Play the stranger yourself (STAGE2.md, section 13, step 5), repair, then finish.

If a scene cannot be shown as `look` wants, make the nearest picture that tells the same, and write one line about it. If a scene of the script does not work at all, write the number of the episode and the scene and why: it will be rewritten.

## Your answer (short, no story)
`s1eNN ready: length .. s, .. pictures. Changed against the script: ... Missing in the engine: ... Not sure about: scenes ...`
