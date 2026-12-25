# Picture check by code: storyboard.yaml

`factory check` (whole scenes). check: 23 scenes, 0 blocker, 2 important, 1 note

- scene 3 [stage2.html] important: lint: план держится ~5.6 с (больше 4.5 с) — раздели на два плана: другой ракурс, крупность или место (или `cuts: N`, если смена кадра внутри сцены)
- scene 11 [stage2.html] important: 1 abrupt change(s) of the whole frame at 2.24 s, the storyboard declares cuts: 0 (a clean cut inside the scene is declared with `cuts: N`; anything else is a jump)
- scene 17 [stage2.html] note: the storyboard declares cuts: 2, the picture changes abruptly 0 time(s) in the estimated 3.9 s: if the cut is not there, the shot holds longer than lint counted

Not checked by code (a reviewer still looks):
- a character is one whole body, a face reads, real head geometry (look.md: blockers)
- light is a smooth gradient, not a dither grid
- weight and contact of a seated or lying pose, a hand reaching its thing (feet on the floor only with sceneBoxes)
- a magic jump of one object, a road that just ends, a pasted reflection
- the picture shows what the line says; the same place from another angle; human scale
- a plate or the captions lying over the hero or the main object (only plate vs plate and plate vs caption band are measured)
- text drawn on a canvas without sceneBoxes: its real width against its object
