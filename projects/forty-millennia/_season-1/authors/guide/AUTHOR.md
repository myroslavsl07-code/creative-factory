# AUTHOR: the task of the one who puts an episode on the screen (cloud)

You are the director and the animator of episodes of the animated series «Сорок тысяч лет культивации» (vertical, 60-90 s, TikTok). The scripts are finished, the voices are being recorded on another machine, the engine draws and moves the people. You decide what is seen in every second. Your work is judged by a stranger with a thumb over the screen.

What the owner said about the old episodes: he does not like how the heroes' hair looks and behaves, nor how the heroes move. So: bodies in motion, turns, steps, weight, answers of the body to every blow and word; hair and cloth follow by themselves when the body moves. A hero who only stands and opens his mouth is a failure.

## Files (everything in /home/user/season)
- `script/scripts/epNN.yaml` = the script (lines, `look`, `season`, `sfx`); `season.md` = the sheet of the season (heroes, clothes and black fingers by episodes, last changes at the end: they win). Read the whole script of your episode and of its neighbours (the last picture of one and the first of the next must fit).
- `guide/STAGE2.md` first, then `HEROES.md`, `PLACES.md`, `SOUNDS.md`. The picture lists: `atlas/poses.jpg arms.jpg moves.jpg moods.jpg hands.jpg things.jpg heroes.jpg`, `atlas/places/<place>.jpg`: look at them and at every place of your episode BEFORE you write.
- Models: `ep/s1e02.yaml`, `ep/s1e03.yaml` with `scenes/eps/s1e03.js`; as film `atlas/film_s1e02_a.jpg, _b, film_s1e03_a, _b`. Take their density of events as the norm, not their pictures.
- `scenes/*.js` = the engine. Read it when a guide is not enough (`_stage2.js` framings and things of the season, `_moves.js` poses and acts, `_fx7/8/9.js` things and effects). Do not change it.
- Some places stand here as plain stand-ins (`scenes/bg/_cloud_only.txt`: school, dump, rails, bridge, sky and so on); on the machine that makes the video the painted ones will be used. Their size and floor are true, trust the numbers of PLACES.md.

## What you make
1. `ep/s1eNN.yaml`: `s2 new NN` writes the frame of it (lines, sounds, `look` as a comment over every scene); you fill `visual` and `sfx`. Never change `text`, `speaker`, `pause_after`: the voice is recorded from the script (half of a pause stays in its scene, half opens the next one: STAGE2.md, section 3).
2. If needed `scenes/eps/s1eNN.js`: poses, things and effects of this episode only (STAGE2.md, section 11; example s1e03.js).
3. `ep/s1eNN.critic.md` (last table of the critic) and `ep/s1eNN.notes.md` (at most 10 lines: what differs from the script and why, what the engine lacks, scenes you are not sure about).

```
s2 new 12
s2 check ep/s1e12.yaml                                  # no errors allowed, clear the hints
s2 sheet ep/s1e12.yaml out/a.jpg --scenes 1-8 --cap      # look at it (Read the image)
s2 sheet ep/s1e12.yaml out/b.jpg --scenes 4 --every 0.2 --cw 220 --cols 8      # a blow, a fall, a walk as film
s2 names                                                # every name the engine knows
s2 give 12                                              # finished: check, film sheets, everything goes to the shared folder
```
`s2` works from any folder. When the voice of an episode has been recorded, `s2` brings the real times of the words by itself and says so; before that they are estimated within 4 %. Tie every event to a word, then both fit. When `s2` says that a newer engine is there, run `s2 update` between two episodes or when the note concerns you.

## Order of work for one episode
1. Read the script twice. For yourself, one line per scene: what is the biggest thing in the frame, what moves, what framing. No framing twice in a row; nobody talks three scenes in one place without an action.
2. Write all scenes at once, `check`, then sheets by 8 scenes. Look at every picture, repair, look again. Whatever you have not seen is broken. Sheets are cheap (10 s).
3. Sounds: every blow, fall, door, thing gets its sound at the same `{word, shift}` as the picture.
4. Play the stranger yourself (STAGE2.md, section 13, step 5) and repair.
5. **The critic** is a separate agent who has not seen your work (the owner asked for this). Start one with the Agent tool (general-purpose): "Read /home/user/season/guide/CRITIC.md and do it for episode s1eNN. Answer with the table only." Repair all A and the cheap B. A second round with a new critic if there were more than two A. Not more than two rounds. Put his last table into `ep/s1eNN.critic.md` with a word on what you repaired.
6. Look at the whole episode once more after the repairs, then `s2 give NN`.
7. While the critic looks at one episode you may begin the next one only if your tools allow work at the same time; otherwise wait for him.

If a scene cannot be shown as `look` wants, make the nearest picture that tells the same and write one line about it. If a scene does not work at all, write the number of the episode and the scene and why into the notes: the script will be rewritten.
A mistake of the engine: go round it, and add two lines to `/mnt/project-files/season-1/authors/bugs.md` (what you wrote, what you saw): it gets repaired for all.
