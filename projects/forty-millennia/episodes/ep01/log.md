21:27 setup: episode folder, brief.md
21:28 facts: chapter 1 re-read (web-fetch haiku) -> facts.md
21:31 plan: planner 34 beats ~150 s; sceptic plan round 1 блокер 6 важливо 3 дрібниця
21:32 plan fixed after plan round (all 10 accepted); plot shown to user, waiting
21:34 plot approved by user; storyboard skeleton started
21:39 draft voice: TypeError: 'in <string>' requires string as left operand, not float
21:43 sky_bg.js: drawn, layer check (5 важливо) -> one return, fixed; open: smoke bank slab-ish, rain lower sky bare (sky_obj covers)
21:47 draft voice: 44 lines, draft 112.4 s; scene 36 heard 67% -> fix in storyboard round
21:49 sky_obj.js: drawn, layer check (2 блокер saucers/dither, 5 важливо) -> one return fixed; open: bellies still disc-like from below -> debate
22:05 assemble 1: FAILED - patches _chars.yaml/fx_obj.yaml not merged (wrong template key); check 7 important (closeup whole-frame jumps every 0.84 s); sfx scene 7, 26 NOT THIS SOUND, 14 weak; _chars fixes landed after the sheet
22:08 assemble 2: ok (patches merged by hand, closeup breathing step removed, 3 sfx replaced); open important: scene 34 frozen
22:10 sceptic round 1: 1 блокер, 8 важливо, 1 дрібниця
22:10 reviewer: ПРАВКИ (speaker scene 11, narrator 42%, 3 missing facts, facts header)
22:17 round 1 applied: 46 scenes, draft 117.0 s, assemble ok, check 0/0; open: scene 38 voice 67%
22:18 sceptic round 2: 1 блокер (goggles again), 8 важливо (7 repeats); reviewer re-check ОК. Going to round 3 (max 5). Note: drawers reported fixes the sheet does not show -> require checking the real sheet tile
22:21 round 3 applied by 4 agents; assemble ok: 47 scenes ~100 s, check 0/0
22:22 sceptic round 3: no ЗГОДА; orchestrator review: new блокер tile 17 Leung shout face; round 4
22:24 round 4 applied; assemble ok 47 scenes ~100 s check 0/0; sceptic round 4
22:24 sceptic round 4: ЗГОДА; 5 важливо open; sheet shown to user
22:25 user: «Добей мелочи» -> fix round on open items
22:28 polish round (user «Добей мелочи»): tiles 12,13,16,28,44,45,47 fixed; assemble ok 47 scenes ~100 s check 0/0; sheet shown
22:29 user: «Рендери черновик» -> make --draft
22:34 draft v01 run 2026-12-18_222912: 117.7 s; hear 15/15 ok; QA try 1 НЕ ПРОЙШЛО (5 блокер). Fix: _chars arm+goggles -> chars drawer; gaps/sfx/caption/plates/16/final -> dev. Item 4 (draft ASR) noted, not fixed
22:39 dev fixes + pause_after 0.7 (qa gap check ignores pause when beat end includes it); run 223753: only draft-ASR checks fail
22:40 QA try 2 НЕ ПРОЙШЛО (raised forearm still a blade; draft ASR). qa_tries reached -> asked user
23:13 user feedback round 2: empty, arm, perspective, crops. lint now blocks zoom/crop; look.md rules added
23:16 rework test stills: depth_s16 (wide, perspective, full) good direction; bust_goggles weak (slab arms, block torso). Asked user: close views at all?
23:19 user round 3: gang stands on nothing, pasted -> grounding rule; redo test still
23:21 test depth_s16_v2: figures on a plated deck road, occlusion, shadows, native px; gang reads ~4 not 12. Shown to user
23:25 user: «Да, так и делай» -> re-storyboard ep01: no crops (wide/medium native only), perspective, full frames, grounded figures (depth_s16_v2 approach)
23:33 user: «я иду спать, ты доделай видос, фейбл его глянет … после апрува фейбла рендерить с елевен лабс, и после этого ещё раз дай фейблу. не забудь добавить эмбиент и музыку на фон, спокойную»
23:36 music bed: earshot calm synth pad 40 s (heard ok, z+4.5) -> assets/music/calm_pad.wav, project.yaml music.file, under_voice_db 18
23:39 rework drawn (graveyard_depth.js, _chars, fx); assemble ok 47 scenes ~116 s check 0/0; no zoom. Sceptic rework round
23:40 sceptic rework r1: ПРАВКИ (2 блокер, 8 важливо); routing to 4 drawers
00:05 rework r1 fixes in (lake, gate, canyon, ridge spots; blasts; west dust+men; talk variants); assemble ok; chain: horizon applied by hand. Draft render + sceptic r2 in parallel
00:06 sceptic rework r2: 2 блокер (16 gang, 23 chase), 7 важливо; fixes after the draft render finishes
00:07 draft run 000530 (only draft-ASR fails); rework r2 fixes routed: fresh storyboarder (depth+storyboard), _chars, sky; old skeleton agent stopped (looping)
00:13 rework r2 applied; assemble ok 47 sc ~115 s. Debate rework limit reached (2 rounds) -> decide: go to draft; remaining: tile 33 hero over the gate sign, 32 mini at bank edge, sword arrival in 23 (QA/viewer will check in motion)
00:15 draft run 001301: hear 15/15; QA + viewer round 1 in parallel
00:19 QA: НЕ ПРОЙШЛО (draft ASR + 7 важливо). Viewer round 1: 21 блокер / 46 важливо — story not readable (no goal, no name early, race/win/chase/box/processor not shown, no hook, no ending), dialogue teleports across spots (my r2 instruction to spread beats was wrong: one conversation = one place), scale reads pasted. -> planner revises story text, then storyboard rebuild
00:23 story round v1 by planner: 34 scenes ~98 s; fixed numeric voice_pause_before -> pause_after; title split, season plate dropped; ending «Продолжение…» removed (next_hook false); lint ok. Voice prefill + reviewer + storyboarder visuals
00:26 story v1 visuals redone (34 sc ~96 s), reviewer text edits applied, assemble ok -> draft render
00:32 qa.py voice_gaps: pause of the beat containing the line (split pause bug). Draft run 003104: only draft-ASR fails
00:36 QA: 0 блокер 6 важливо. Viewer round 2 (last): 12 блокер — chase/grab/landing still not shown, gang specks 26–44 s with flip-flopping camera, ship scale, off-model goggles, processor line confusing, flat ending. Fable did NOT approve -> no paid final (user's condition). One fix round by our agents, then deliver draft + open list
00:45 fix round after viewer r2 applied (sky, _chars, depth); assemble ok 34 sc ~93 s -> draft
00:49 QA run 004526: only draft-ASR блокер + 7 важливо. Viewer rounds used up (2/2) without approval -> paid ElevenLabs final NOT run (user's condition was viewer approval); delivered draft, asked the user
14:40 22.12 v2 (user: «переделай полностью»): storyboard rebuilt, 37 scenes, visual.shot, moving camera in graveyard/sky, own voices, ending «Продолжение — в следующей серии»; run 2026-12-22_143424, 1:41; QA: only the name in scene 21 (Whisper: «Ли и я»)
