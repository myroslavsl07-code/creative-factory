# QA 2026-12-18_223753_ep01
ВЕРДИКТ: НЕ ПРОЙШЛО
Note: no bible.md in the project, so bible-check does not apply (it errors on the missing file). hear_sounds 15/15 ok.

Earlier items (try 1):
1. (arm wedge, scenes 13, 36, 46) — не виправлено. The raised arm now has a bend, but the forearm is still a flat sheared blade. In 13 (31.8 s) the forearm runs out of the frame. In 46 (110.2 s) the fist is a separate square floating above the blade, with no wrist. In 36 (87.8 s) the blade is still there. The arm in scenes 19, 23, 38, 42, 45 is fine.
2. (voice_gaps) — виправлено, the check passes.
3. (sfx_level) — виправлено, the check passes.
4. (voice_intelligible 67%) — не виправлено, draft voice (numbers, «Ли Яо»); to be re-checked on the paid voice.
5. (captions_match_voice) — частково. Scene 22 now has text = voice_text. The remaining words are number words and «Ли Яо» (draft-voice mispronunciation), plus «молнией ударило» heard as «молния ударила» (the draft voice reads it wrong). Re-check on the paid voice.
6. (lenses, scene 13) — не виправлено. The lenses are thinner, but the rims are still pink-violet and read as a blush grid over the eyes; no ship glint.
7. (scene 16) — частково. The face is no longer cut off and Li Yao is moved in, but he is still ~3x the size of the gang beside his knee. The gang is small.
8. (hook plate) — виправлено. Plate 1 is gone by ~2 s.
9. (scenes 28, 47) — не виправлено. Li Yao is a tiny figure in 28 (66–71 s). The final 47 (111–117 s) has a small hero in a busy shot and no concrete closing detail.
10. (scenes 4, 6) — не виправлено, дрібниця.
Fixed earlier and still holding: Leung's face, the black hole in scene 24 is gone, the wave in 22 is visible, the rider in 25 is visible, check.md with 0 findings.

New list:
1. [блокер] сцени 13, 36, 46 (31.8 s, 87.8 s, 110.2 s) — Li Yao's raised arm: the forearm is a flat sheared blade, and in 46 the fist floats apart from the arm with no wrist. «One whole body» is broken. → in `_chars.js`, draw the forearm as a limb of uniform width, as in scenes 19 and 38, with the hand fixed to the wrist. In 13, keep the forearm and hand inside the frame, with a hand at the goggles.
2. [блокер] mechanical `voice_intelligible` — the worst scene was heard back 67%. Causes: number words and «Ли Яо» in the draft voice. → re-check on the paid take. If it still fails, adjust `voice_text` only, not `text`.
3. [блокер] mechanical `captions_match_voice` — «тысяч»/«нол», «седмой»/«сем», «молнией ударило»/«молния ударила», «десяти тысяч»/«десят нол», «ли яо»/«лия», «десяти»/«десят» (+1). `text` = `voice_text` in all of them, so they are draft-voice errors. → paid voice. Not a storyboard fault, but the check fails until it is re-run.
4. [важливо] сцена 13, 30.6–33.1 s — the lenses over Li Yao's eyes are pink-violet rings, and the face reads as a blush grid. → dark thin frames with a clear lens and a small ship glint, no pink.
5. [важливо] сцена 16, 39.3–41.0 s — Li Yao is a giant next to a tiny gang at his knee, and the scale is wrong for the scene. → a wider shot, Li Yao at 2/3 of the frame height at most, and the gang larger.
6. [важливо] сцени 28, 47 — the hero is a tiny figure in 28 (66.5–71 s). The final 47 (111–117 s) is small, with no concrete closing detail. → scale up the hero in 28; close 47 on Li Yao and the western dust or a ship silhouette, held 1–1.5 s with a sound hit or a dead stop.
7. [дрібниця] сцена 2, 2.1–3.4 s — the second plate «СЕЗОН ОДИН ЭПИЗОД ОДИН» is repeated in the caption under it. → drop one of the two.
8. [дрібниця] сцени 4, 6 (5.6–13.8 s) — over 8 s of dense junk background with few changes of place. → optional: one more cutaway of a ship over the horizon.

# QA 2026-12-19_001301_ep01 (rework, no crops)
ВЕРДИКТ: НЕ ПРОЙШЛО
hear_sounds 15/15 ok. check.md 0 findings. No bible.md (bible-check n/a).

Earlier items:
1. (arm, scenes 13, 36, 46) — виправлено. 13 (31.8 s): the hand reaches the glasses, the forearm has an even width, inside the frame. 46 (110.2 s): bent arm with a fist at the shoulder, no floating fist.
2. (lenses, scene 13) — виправлено. Thin clear glasses, no pink rings.
3. (crops) — виправлено. All 47 scenes are full frames (graveyard/sky), no zoom crops. The hero is drawn at a size that fits the perspective.
4. (pasted figures) — частково. Li Yao, Leung and the gang stand on the plank platform with a contact shadow and rubble in front of them. Still weak: see 1 and 2.
5. (voice_intelligible, captions_match_voice) — draft-voice notes (numbers, «Ли Яо», «молнией ударило»); text = voice_text. Re-check on the paid voice.
6. (scenes 28, 47 small hero) — не виправлено, see 2 and 7.

New list:
1. [блокер] mechanical `voice_intelligible` (worst scene 67%) and `captions_match_voice` («тысяч»/«нол», «седмой»/«сем», «молнией ударило»/«молния ударила») — draft voice only. → re-run both on the ElevenLabs final; if they still fail, change `voice_text` only.
2. [важливо] сцени 28, 29 (66.5–72 s) — Li Yao is a ~60 px figure on the board in a wide sky of falling junk; scale and frame are empty around him, the line is about him sliding. → hero at 1/3 of the frame height on the board, ship wall behind him (as in 25–27).
3. [важливо] сцени 1, 3, 12, 38, 42 — empty frame: a third to a half of the picture is flat water or empty sky (scene 12, 26.8–30 s: sky and three tiny ships only; scene 1: hero tiny at the left edge, 0–2 s). User's «всё пустое» still holds in these. → fill with the foreground heap and the ship hull, put the actor in the middle third; scene 12 add the ship wall or the platform.
4. [важливо] сцена 1–2, 1.6–3.4 s — hook plate «СОРОК ТЫСЯЧ ЛЕТ КУЛЬТИВАЦИИ» is still on screen at 2.1–2.7 s (must be gone by 2 s) and stacks with the second plate «СЕЗОН ОДИН ЭПИЗОД ОДИН», which repeats the caption «Сезон один, эпизод один» under it. → plate 1 `t_end` ≤ 1.9 s; drop one of the second plate and its caption.
5. [важливо] сцени 4, 33, 40 — the gate sign «ЗАВОД ДВАДЦАТЬ ТРИ»: in 4 the second line is overstruck by the crossbar; in 33 and 40 the hero's head covers it. → sign text clear and inside the board; move the hero out from under the sign or the sign higher.
6. [важливо] сцени 16, 18 (39.3–45.3 s) — scale between Li Yao and the gang: in 18 the gang is knee-high to him; in 16 they are tiny at the horizon of the platform. → place the gang on the same platform, nearer, at 0.7 of Li Yao's height with their contact shadows.
7. [важливо] сцена 47, 111–117 s — the end: the hero stands mid-step in the open, nothing is lit or held, no accent. → close on one concrete detail (the western dust with lights / Wolf's ship silhouette), held 1–1.5 s, `music_stop` or a hit on «Волк».
8. [важливо] сцена 25, 58.8–61.1 s — the caption «десяти тысяч тонн» lies over the hero's legs and the board. → raise the hero or move the caption off the body.
9. [дрібниця] сцени 11, 20, 44 — Li Yao and the gang are small figures in wide shots (24–26 s, 47–49 s, 105–106 s). → one step nearer.

# QA 2026-12-19_003104_ep01 (story rewrite, 34 scenes, ~92 s)
ВЕРДИКТ: НЕ ПРОЙШЛО
hear_sounds 14/14 ok. check.md 0 findings. No bible.md (bible-check n/a). Mechanical: only captions_match_voice (draft voice: «Ли Яо», number words) — to be re-checked on the ElevenLabs final.

Earlier fixes: arm (13/36/46) holds — the arm in scene 8 (18.4 s) is bent with a hand at the glasses, whole; scene 20-21 arms are even. Thin glasses, no pink: holds. No crops: all scenes full frame, holds. Hook plate gone by 1.6 s: holds. The plate «СЕЗОН ОДИН…» is gone (scene 2 has the caption only): holds. Figures stand on the plank platform with rubble in front: holds. Gate sign no longer shown (old item 5 gone). Viewer round 1: one place for the dialogue is fixed (scenes 24-33 are on one platform), the win (21-24, box + «Опять ты первый») and the chase (15-18) are now in the story, the Wolf is named.

1. [важливо] сцени 13-18 (31–44 s), 11-12 — Li Yao and Leung's gang are ~15% of the frame height on a platform whose width is bigger than them, and the third gang member is a flat translucent ghost (14, 36.3 s: a grey blank face at Leung's shoulder). The gang is «a dozen» but reads as one extra blob; 15 s of the same view. → draw the gang as 3 distinct figures with own contact shadows (or take the 24-26 bust scale); `storyboard.yaml` scenes 11-18, gang sprite in `scenes/`.
2. [важливо] сцена 33, 87–89.9 s (and 32, 84.9 s) — Li Yao has no goggles and a flat dark hair block, the pose changes to a stiff turn «на месте»; he reads as another character (the goggles are on him in 31 and 34). → keep the red goggles and the spiky hair in 32–33; the walk in 33 should leave the frame or be dropped.
3. [важливо] сцена 33, 89.0 s / 34 — the end: the last frames (34, 89.8–92.4 s) show Li Yao standing frontal on the same platform; «люди Дикого Волка» are not shown (the Wolf is only a row of black silhouettes on the left in 27–33) and the part ends with no concrete detail and no hit. → close on one detail: a black ship / the silhouettes of the Wolf's people on the western horizon, lit, held 1–1.5 s, `music_stop` or a hit on «Волка»; `storyboard.yaml` scene 34 + `sfx`.
4. [важливо] сцени 7, 5 (11.6–13.1 s, 16.4–17.7 s) — scene 7 is ~70% empty gradient sky with a caption in the middle (the user's «всё пустое»); scene 5 has a speck-size hero in a canyon. → scene 7: add the ship hull / the heap in the foreground; scene 5: hero larger on the ramp.
5. [важливо] сцени 24–30 (60–82 s) — 22 s of the same two-bust framing and backdrop with only slight pose changes; the raised open palm of Leung (25-26) reads as a wave while he talks of money. → insert one cut-away in the middle (the chip close, a ship, the lake) and vary the pose; `storyboard.yaml` 25–30.
6. [важливо] сцена 25, 63.5–66.6 s, 29, 78–79.4 s — captions in 2 lines lie on the platform and on the sitting hero's legs (25); in scene 1 and 4 the captions sit over the water, fine. → move the caption lines to the free band below the platform; `storyboard.yaml` caption position.
7. [дрібниця] сцени 9, 10 (21.5–25.8 s) — Li Yao is a ~60 px figure; fine as a wide shot but the line «Только бы успеть первым!» is said by a speck. → one step nearer.
8. [дрібниця] сцена 27–28 (70–77 s) — the chip in the hand is a 6 px blue square; the handover is readable only by the caption. → enlarge the chip when it is passed.

# QA 2026-12-19_004526_ep01 (after viewer round 2 fixes, 34 scenes, ~93 s)
ВЕРДИКТ: НЕ ПРОЙШЛО
hear_sounds 15/15 ok. check.md 0 findings. No bible.md (bible-check n/a). Mechanical: only captions_match_voice fails (draft voice: «тысяч»/«нол», «яо»/«я», «молнией ударило»/«молния ударила», «ли яо»/«лия»; text = voice_text).

Viewer round 2 блокери:
- chase (15–18, 35.5–44 s) — частково. It is now shown (scene 15 «Держите его», 16 run, 17 the blast, 18 the sword), but the figures are ~10% of the frame height, three figures merge in one clump in 16 (39.0 s). Readable as an event, not as who-is-who.
- grab / the win (22–24) — частково. The win is in the story (24 «Опять ты первый, щенок!»), but no hand takes anything in 22 (53–55 s): junk falls past the hero; in 24 the box and the chip are simply there.
- landing first (23, 56–59 s) — виправлено. The hero runs on the platform among the landing clouds.
- gang solid, not ghost / not stacked — частково. No ghost and no stacking, but the three gang figures are knee-high to Leung (scenes 11–14, 31): doll scale.
- ship scale (20–22) — виправлено. A hull with portholes fills the frame behind the hero.
- goggles in every pose — виправлено. Red goggles on him in 11–34 (including 32–33). The thin clear glasses in 8 are the scene's point.
- processor logic (27–32) — виправлено. Li Yao holds out the chip, Leung takes it («Держи… квиты»), Li Yao says «Эх, мой процессор» alone in 32.
- ending (34) — частково. The Wolf's men are shown (a row of black spiky silhouettes on the west horizon, lit blue) and a hit with `music_stop` sits on «Волка», but the silhouettes are ~5% of the frame height and the hero stands frontal and still for 2.7 s.
Earlier fixes (arm, glasses, no crops, hook plate gone by 1.6 s, one platform for dialogue, plank platform with contact shadows): hold.
User's «всё пустое»: mostly fixed; scene 7 still empty.

1. [блокер] mechanical `captions_match_voice` — «тысяч»/«нол», «яо»/«я», «молнией ударило»/«молния ударила», «ли яо»/«лия». Draft voice; text = voice_text. → re-run on the ElevenLabs final; if it still fails, change `voice_text` only.
2. [важливо] сцени 11–14, 31 (26–35 s, 82–84 s) — Leung's gang are three tiny figures at his knee (~0.3 of his height): «банда» reads as dolls, and the lines «Молодец, парень!» come from beside them. → draw the gang at 0.8–0.9 of Li Yao's height, on the same platform, with contact shadows; `storyboard.yaml` scenes 11–14, 31, gang sprite.
3. [важливо] сцени 15–17 (35.5–41.3 s) — the chase is shown, but the figures are ~10% of the frame height and in 16 (39.0 s) all three are one clump; 6 s of the same wide view. → nearer view or separate the figures (hero running ahead, gang behind with gaps); `storyboard.yaml` 15–16.
4. [важливо] сцена 22→24 (53–60 s) — there is no grab: junk falls past the hero, and in 24 he already stands with a box and a chip. → one beat: his hand catches the chip or the box in 22/23 (lit), then 24.
5. [важливо] сцена 34, 90–92.7 s — the Wolf's men are a thin row of specks at the left edge; the hero is frontal and still. → bigger silhouettes with lights in the middle of the horizon, the hero turns to them, held 1–1.5 s on the hit.
6. [важливо] сцена 7, 16.3–17.6 s — ~70% flat gradient sky with a caption in the middle (the user's «всё пустое»). → the ship hull or the heap in the foreground, as in scene 8.
7. [важливо] сцени 24–30 (60–82 s) — 22 s of one two-shot with only pose changes (limit 4.5 s per view). → one cut-away in the middle (the chip, a ship, the western dust); `storyboard.yaml` 26–29.
8. [важливо] сцени 20–22 (47.6–55.1 s) — 7.5 s in the same stiff crouch, arms out; in 22 the caption «Лечу туда,» lies on the falling junk by his legs. → vary the pose (lean, hand reaching down), move the caption off the body.
9. [дрібниця] сцена 19, 44.6–46.9 s — the hero is a ~40 px speck on the sword. → one step nearer.
10. [дрібниця] сцена 33, 89.3 s — the walk is a mid-step pose on the spot, facing the camera. → a turn to the west, or drop the step.
