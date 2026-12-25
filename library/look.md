# Как выглядит картинка: общие правила для всех проектов

Этот файл читают те, кто рисует, раскадровывает или проверяет картинку: storyboarder, dev, sceptic, QA.
Правила перенесены из `CLAUDE.md` (17.12.2026), чтобы их не получал каждый агент в каждом запросе.
Правка пользователя о внешнем виде записывается сюда, тогда её не придётся повторять.

## Rules

- **A character is one whole body.** Every part grows from its joint and moves with it: head on the
  neck, arms from the shoulders, legs from the hips, hands at the ends of the arms. Exactly one head,
  two arms, two legs: a part may only be hidden behind something in the world, never added, doubled
  or left floating. A new pose (lying, sitting, pointing, phone over the face) is drawn as a pose of
  the rig, never by rotating the standing figure and adding a limb. A close-up hand (the thumb on the
  chat screen) is that character's own hand and enters from the frame edge on its arm's side. No
  geometry distortion: no stretched or sheared limbs, legs out of the side of the torso, a head off
  its neck, shapes poking through each other. Check every new or changed pose at full size with
  `still` and count the parts before using it. QA marks any break as `блокер`.
- **Faces read, arms stay simple.** Every face shows its eyes, brows and mouth: nothing covers them
  (hair, a name tag, a hand), eyes are dark shapes with a highlight, never framed white boxes (they
  read as glasses or screens). Arms never cross each other, never knot over the head or the face, and
  never twist: a pose is one clear silhouette (hands down, on the hips, one arm pointing, holding a
  phone). Standing legs are straight under the hips, not bowed out. QA marks a broken face or a
  knotted arm as `блокер`.
- **A face has real geometry: people, animals and creatures alike.** A face is built as a head seen from
  one side, not as parts glued on a blob. A human face in profile shows ONE eye, the nose at the front
  edge, the mouth under the nose, the ear behind the cheek, the brow over the eye; a front face is
  symmetric: two eyes at one height, the nose between them, the mouth centred under it. Never a mix (two
  eyes on a profile, a nose in the middle of a side view), no eye of another size or height than its
  pair, no feature sliding off the skull, no moustache or beard that swallows the mouth and the nose. An
  animal or a creature (a dragon, a goat, a dog, a monster) follows the anatomy of the real animals it is
  made from: a skull with a snout that narrows to the nose, nostrils at the tip of the snout, eyes set
  in sockets under brow ridges on the sides of the skull at one height, a lower jaw that hinges under the
  eyes behind the teeth and opens downward, teeth growing from both jaws along the jaw line, horns and
  ears from the top or back of the skull, a neck under the skull. A front view of a creature's head is
  foreshortened (the snout comes toward the viewer), not a flat mask with a hole for a mouth; a mouth is
  never wider than the head that carries it. Draw every new head from the side and from the front, look
  at both at full size with `still`, and compare with how the real animal looks. A face or a head with
  broken geometry is a `блокер`, like a broken body.
- **A reflection is a reflection, the world has no loose ends.** A figure reflected in an eye, a
  window, water or metal is small, dim, tinted by the surface, bent by its curve and partly hidden by
  what lies on it (the pupil, the highlight): never a clean sprite standing inside the eye. If it cannot
  be drawn so that it reads as a reflection, leave it out. The same trick is used once in a video, not
  repeated. Roads, paths, rivers, fences, walls and rails lead somewhere: they start and end at a frame
  edge, a door, a gate, a bend behind a hill, or they fade into distance with perspective (narrower and
  paler farther away); they never stop in the middle of the ground as a cut strip, and their width and
  direction stay believable along the way. QA marks a pasted reflection or a road that just ends as
  `важливо`.
- **Bodies have weight and touch what they use.** Nobody hangs in the air. A seated person sits ON the
  seat: the hips and the thighs lie on the cushion or the chair, the back meets the backrest when the
  person leans back, the knees bend over the front edge and the feet stand on the floor. A body that
  touches the sofa with the edge of the hips and holds itself on bent legs (a «wall sit») is a broken
  pose. A lying person lies on the bed or the floor along the whole body; a standing one stands on the
  floor, feet at the contact shadow, not above it and not sunk into it. A hand that holds, opens,
  knocks, presses or points reaches its thing: the palm is on the door handle, the cup is in the fingers
  or on the table. Things lie, stand or hang on something: nothing floats unless the story says it
  flies. The seat is drawn around the body (the cushion in front of the hips, the backrest behind the
  back), not as a strip behind a standing figure. Check every seated and lying pose at full size with
  `still`. QA marks a break as `важливо`.
- **Light is never a dither grid over an area.** In a smooth (non-pixel) scene a lamp cone, a phone glow,
  a window beam, haze fade with alpha gradients (`glowDisc`, `glowPoly`, `haze` in a project's `_px.js`).
- **In a scene drawn on a pixel grid (sprites, pixel art), light is part of that grid** (the user, 18.12.2026):
  - *pixel-locked:* every light, gradient, glow and highlight is drawn in the SAME low resolution as the
    characters and walls (a light buffer at the sprite pixel size, scaled up nearest-neighbour), never a smooth
    high-resolution blur over the pixels;
  - *stepped, not blurred:* a cone or a pool of light is 3–5 flat colour steps, shaped from the lamp down
    (narrow at the lamp, wider below) and fading radially with distance from the lamp: the steps get narrower
    and fainter toward the edge and the bottom and the cone ends in nothing (a teardrop) — never a flat
    horizontal bottom or wide flat bands; overlapping cones are summed first and the SUM is stepped, so
    overlaps never make rectangular blocks; an ordered (Bayer) dither is allowed only as a seam ONE sprite pixel
    wide between two steps (or none), never as a checker field or a blotchy checkered edge;
  - *strength by context:* every source has its own strength, kept in ONE table at the top of the scene's light
    code (a ceiling lamp 1.0, a lit room seen through a half-open door ≈ 0.5 × how open it is, a small indicator
    0.15, the moon 0.4, a hand torch 0.7); everything a source lights — its cone, pool, cast, rim, dust — scales
    with it. A pool is never brighter than the light that throws it, grows with the opening, fades with distance
    and only tints what lies in it: a faint light from a door gap is a faint pool, never a bright patch covering
    the floor and the feet;
  - *light keeps its place in depth:* a source has a place in the scene and the light it throws stays there. A
    source behind the actors (a lit room behind a door, a window behind them) lights the floor and the walls
    behind them and is drawn BEFORE them: the actors' legs and bodies cover its pool and glow, and on them it
    shows only as a back rim / tint on the edges facing it. Only a source in front of the actors (a torch on the
    viewer's side, headlights toward the camera) may lie over them. Light pasted over the foreground figures is
    `важливо`;
  - *hue shift:* shadows are deep cold blue/violet, lamp light warm amber; a coloured source (a green
    indicator, a red lock light) throws its own small pixel highlight on what is next to it (the door jamb);
  - *characters belong to the light:* a 1-pixel rim light on the top edges of hair and shoulders facing the
    lamp — only there (never an outline around the whole head or body: that reads as a halo or a sticker), a
    dim warm tint of the sprite's own colour, none outside the light; a coloured reflex on the side facing a
    coloured source — a few dim pixels near it, fading with distance, never a continuous coloured line; light
    tints what it falls on (boots in a bright pool keep their colour and shape, never burn out to white); a limb
    or prop drawn over a sprite is lit by the same light and veil as the sprite; ambient occlusion — the lower legs darker,
    a soft stepped pixel shadow on the floor and on the wall behind;
  - *light from an opening:* an open door or a lit doorway throws a trapezoid pool on the floor in front of the
    threshold, in the colour of the light inside (not tinted by the floor), and the actors stand so their feet are
    in it, lit from below / the side;
  - *air:* faint dust motes (single semi-transparent pixels, slowly drifting, a pure function of t) visible
    only inside the light cones.
  The settings that worked, the function names and a working implementation: `library/pixel_light.md`.
  QA marks a smooth blur over a pixel scene or a flat, unlit character as `важливо`, a dither field as `блокер`;
  a halo outline, a coloured stripe, a burnt-out white patch, a flat-bottomed cone or a pool brighter than its
  source as `важливо`.
- **Objects obey continuity and physics; the camera is steady.** Nothing appears, vanishes or jumps
  between places by magic: if a hologram goes from the board to a hand, it visibly floats from the
  board into the hand; a vehicle arrives with its rider already on it. Every effect has its cause in the frame: soil is moved only by the blade that touches it, a heap grows only where a machine pushes, smoke rises only from what burns; one machine changes only the strip it passes, and three heaps need three machines. No camera shake, jitter or
  glitch jerks; cuts are clean, and smooth transitions into device visualisations are fine. The
  first 3–5 s stay calm and in one place; after them the shot changes often (rule «The shot changes often»). QA marks a magic jump as `важливо` and
  jitter as `важливо`.
- **Motion serves the story; people are human-sized.** Dynamics come from meaningful action (the
  hero explains, points, handles a hologram, walks to a machine) and cuts to device shots, never from
  running or jumping for its own sake. The hero is human-sized in the world: doors, windows,
  railings and tall buildings around him, never a giant over tiny houses. A presenter stands BESIDE
  a board or screen, always on the same side, never in front of its content; the pointer arm is at
  chest or shoulder height, and no plate lies on the hero. QA marks a break as `важливо`.
- **One place, one framing.** Every shot of the same place in a video uses the same camera and the same
  backdrop, pixel for pixel: the room, the board and the hero stand where they stood, and only what happens
  changes. A different angle or zoom of the same room on every return reads as a jump and is drawn for
  nothing. A second framing of a place is allowed only when the story needs to see something the first one
  cannot show (the screen on the desk, a face for one reaction), and it is then the only other one. A place
  shown twice in a row with a different crop is `важливо`.
- **No crops, no zooms.** A scene is shown whole, as its template draws it: a storyboard does not zoom,
  crop or push in on a drawn scene, not for a detail, not to make a shot «different» or «alive». When the line
  needs a detail close (one drop of glass, the ship in the bay), the close view is drawn as its own mode of
  the template, at full sharpness; if there is no such mode, the scene stays wide. An edge of the drawn
  world, a black or empty strip in the frame is a `блокер`. A zoom, crop or push-in is a `блокер` too, and so is
  a template that magnifies a crop of another scene (a «closeup» made as an integer zoom of the wide shot is a
  crop); `lint` stops a storyboard with a `zoom` above 1 or a `crop` param. The user said it many times (last on
  18.12.2026: «меня уже заебали кропы, очень много раз говорил не делать»). A close view of a character is a
  drawn bust of the rig at the project's own pixel size, standing in its own place, not a magnified wide shot.
- **Perspective holds in every shot.** One horizon line per place, at the same height in every shot of it.
  Everything on the ground shrinks and rises toward that horizon: a figure further away is smaller and its feet
  are higher, by the same rule for all figures of the shot, so a hero and a gang beside him are the same size
  when they stand at the same depth (never a giant hero at a tiny gang's knee). Feet stand on a ground that
  recedes (heaps, paths and rubble get smaller and denser toward the horizon), never on a flat strip across the
  frame. A broken perspective (a figure out of scale for its depth, feet floating over a ground plane, two
  horizons in one place) is `важливо`; most shots of a video with it is a `блокер`.
- **Figures stand ON something, physically.** On uneven ground (rubble, heaps, rocks, snow) each figure's
  feet rest on a real surface drawn under them: a slab top, a beam, a flat patch of the heap, where that
  surface is at that depth. The ground around the feet is drawn after the figure where it is nearer (a beam
  in front hides a boot, rubble laps over the shins), the figure casts a contact shadow onto that surface, and
  it takes the scene's light and haze for its depth (far figures fade into the haze like the heaps beside
  them). A crowd stands spread over the ground it walks on, not as a block of sprites hung over the texture.
  A figure that looks drawn separately and laid on top is a `блокер` (the user, 18.12.2026: «стоят хуй пойми
  на чём, просто как будто отдельно нарисованные»).
- **The frame is full.** A 9:16 shot uses its height: foreground, middle and distance each carry something
  (rubble or a prop close to the camera, the action in the middle, the skyline and moving things far away). A
  third of the frame or more of flat gradient, bare sky or the same texture with nothing happening reads as
  empty (the user, 18.12.2026: «какое-то всё пустое»). Every shot has life in at least two depths (smoke,
  falling junk, distant ships, people working far away). An empty shot is `важливо`.
- **A shot without the hero is a full element of the video, never a filler** (the user, 20.12.2026: «если мы показываем
  стабильный фон без главного персонажа... должен быть пролёт, движение, это не должно выглядеть как костыль»). When the
  background itself is the subject (a city, a street, a room, a hologram), the camera FLIES through it: a drawn move
  (`move: {from, to, dur}` of the template: the layers shift by depth, near ones faster than far ones, at the same pixel
  size) and the world lives in at least two depths (lights, smoke, flying things). This is a drawn parallax, not a zoom or a
  crop of pixels (rule «No crops, no zooms» stays). A still backdrop held with nothing moving is `важливо`.
- **A fly-over or a held shot is ONE continuous shot, even across several lines** (the user, 20.12.2026: «пролёт — один
  цельный кадр, без задержек и пауз»; on the hologram: «без фризов, без пауз, без склеек, без восстанавливаемых
  появлений»). Lines that stay in the same place and framing get the same `visual.shot: <name>`: the factory renders them
  on one clock (factory/shots.py): the camera `move` written on the FIRST scene runs over the whole shot at an even speed
  (no ease-out before a cut, no restart after it), ambient life (ropes, dust, flicker, crowds) never jumps, and what is
  already on screen (a hologram, the glowing hands, the digits in the air) does not appear a second time. Only things
  that change on a word (`{word: ...}`) happen inside the shot. A held shot of several lines drifts slowly (`move` of
  10–25 px), so it is never a frozen picture; a pose change (crouch → stand) is a cut to a new shot, not a pop inside one.
  A cut between two shots of one place changes the camera position or the framing, never the same picture again.
  The «shot changes often» rule below counts these shots, not the lines in them.
- **A series episode ends with «to be continued»** (the user, 21.12.2026: «в конце надо добавлять, что продолжение
  в следующей серии»). The LAST scene of every episode of a series (a ranobe: `novel:` in project.yaml) comes after
  the cliffhanger and its sound accent: the narrator says «Продолжение — в следующей серии.» and a plate shows
  «ПРОДОЛЖЕНИЕ СЛЕДУЕТ» (or «СЕРИЯ N+1 — СКОРО») over a moving shot of the place where the episode stopped, never a
  black card. Lint fails without it; only the last episode of a season or of the book is marked
  `last_episode: true` in its storyboard.
- **The shot changes often, and so does the place.** After the opening no shot holds longer than
  `max_shot_sec` (4.5 s, `library/rules.yaml`): then a new place, or something new happens in the same place
  (a new drawing on the board, a new object, a new action of the hero). A story moves through the hero's world, at least
  `min_places` (3) places in a video of 30 s or longer: the boss's office, then the corridor or the
  toilet where the hero thinks it over, home in the evening, a few seconds of the morning routine, the
  office again. Every scene names its `place` in the storyboard.
  The change is a clean cut or the hero walking there, never a jump of an object or a shaking camera.
  `lint` warns on a long shot and on too few places; QA marks a shot held too long as `важливо`.
- **Faces fit the tone and are never funny by accident** (the user, 18.12.2026: «ебало смешные»). A face carries
  the scene's mood: in horror / drama the faces are calm, tense or scared (straight or slightly open mouth,
  eyes with a white and a pupil, brows that show worry), never a grin, clown-red cheeks, a beak or duck-bill
  profile, a long pointed nose, sleepy slit eyes or a chalk-white mask. A face is checked zoomed (x4 or more) on
  every new pose and every pack face before it is used; a pack face that does not fit is redrawn (rule «A
  missing asset is drawn»). «Faces read» alone is not enough: the question is also «is it the right face for
  this moment, or does it look silly». A comic face in a serious scene is a `блокер`.
- **Every face is good-looking, side characters too** (the user, 18.12.2026: «Нужно, чтобы лица тоже были
  хорошие»). A face that reads but looks ugly is not done. Every character of a project is drawn with the
  hero's face recipe (eye shape and size, white and iris, brows, nose, mouth, ears), so they look made by one
  artist. A fat, old or comic character changes the head shape and proportions, not the quality of the drawing.
  A pleasant, likeable face fits its mood: eyes level and looking at what the character looks at, never
  sideways or crossed; a small mouth, even when talking; no gaping red slab, boxy jaw, bruise-like blush squares
  or stray pixels. Check every face of a new character against the hero's, both cropped side by side at x4 or
  more, including the talking mouth frames. An ugly or off-style face is a `блокер`.
- **A missing asset is drawn, never faked** (the user, 18.12.2026). When a pack or the existing scenes have no
  sprite, pose, view or object the beat needs (a front or back view, a turn of the head, a hand on a handle, a
  close view of a clue, a wooden facade), it is DRAWN for the project in the same style — the pack's pixel size,
  palette, outline and shading, layered like the pack (body, clothes, hair) so it matches the rest — and added to
  the project (`scenes/` or `sprites.yaml` as a new sheet). Making do with the wrong pose, a mirrored profile,
  a frame used for something it is not, or leaving the beat unshown is not allowed. A storyboarder who needs it
  writes it into `scenes_todo.md` as a layer to draw; the sceptic and QA name the missing asset in the defect. Worked example (front / back / profile-talk views of a one-view pixel pack, built layer by layer from
  the pack's own palette and legs): `library/reference/pixel_light/make_views.py`.
- **Characters face what they do** (the user, 18.12.2026). A walking figure faces the way it moves and its feet
  step in that direction at the speed it moves (never a moonwalk, never sliding with the walk cycle out of step);
  a figure that steps back turns or uses a drawn step-back pose, it never walks backwards facing the other way.
  Standing figures face whom they talk to or what they look at: two people talking turn to each other or to
  the camera (a front or three-quarter view), a person looking into a room shows the back or three-quarter
  back; a side profile staring at nothing is not used. If the pack has only side views, the other views are
  drawn (rule «A missing asset is drawn»). In a template the walk frame follows the DISTANCE walked (not the clock) and a change of facing goes through the front view, so feet are always in step and nothing
  snaps round. A figure walking backwards or sideways to its motion is a `блокер`
  (the body reads wrong); a figure turned away from what it does is `важливо`.
- **Sprite and character scenes: the eight checks before release** (the user, 18.12.2026; 9:16, pixel art,
  checked on every render by the sceptic on the sheet and by QA on the frames):
  1. *Entrances belong to objects.* A character never materialises out of a car, a wall or a wheel: first a
     shot of the stopped car / the object, then the character steps out and walks in smoothly (a door opens, the
     figure appears in its opening). Headlight and torch beams start at the geometry of their source (the lamp
     of the car, the head of the torch in the hand) and move with it.
  2. *Light never passes through a body.* A torch or a lamp beam does not cut through legs, groin or torso:
     it points forward along the walk or toward the surroundings, and a body in front of a beam blocks it.
  3. *Contact and depth.* Every character has a contact shadow under the feet and a clear place in depth (in
     front of / behind a facade, a counter, a door), never a PNG pasted on top of a facade.
  4. *Side characters stay the same; layers are right.* A side character (the clerk behind the counter) keeps
     the same model and clothes in every cut. Check the layer order: a figure behind a counter never covers its
     front edge; whoever is behind something is cut by it.
  5. *Figures never stick together.* When characters stop or step apart they do not overlap into one blob:
     their x positions (or timing) keep a gap, at least a hand's width between bodies unless they touch on
     purpose (a hug, a hand on a shoulder).
  6. *A static shot holds 4–5 s at most.* The same still view (the corridor) without a change of angle, a change
     of size (wide → the close view of a detail, rule «One place, one framing» allows one such view) or a clear
     action no longer than `max_shot_sec`.
  7. *Hands and limbs in an action read.* In shots where a hand works with something (opens a door, passes a
     key) the arm keeps its length and joints: no rubber stretching, no limb turning into a shapeless trail
     (that is «one whole body», a `блокер`).
  8. *The final clue is readable.* The key detail at the end (behind the door, in a hand, on the floor) is lit
     and shown in a close view for at least 1–1.5 s, so the viewer reads it at once, never a dark mush.
  Two more learned on the test (18.12.2026): a held object (a torch, a key) sits IN the fist and moves with it,
  never beside the hand; the captions never cover a character's body or legs (the feet line stays above the
  caption band; move the band with `captions.margin_v` in the project's theme if needed).
  A break of 7 is a `блокер`, the others `важливо`.
- **Text sits in the 9:16 safe zone and keeps the video's style** (`library/shorts_checklist.md`, part B): captions,
  plates and the hook inside 10–78% of the height and out of the right button column, never over a body, the key
  detail or its light; the characters' feet stand above the caption band. The hook plate is a banner of the
  video's palette (a dark pixel banner with a thin frame for a horror), never a bright template box, and leaves
  after 1.5–2 s.
- **Text stays inside what it belongs to.** Any text drawn in a scene (a chat message, a line on a
  phone or monitor, a sign, a plate, a board, a label, a speech bubble, a name tag) fits inside the
  screen or object that carries it, with a margin: it never runs over the edge, never gets cut by it
  and never hangs outside it. A text that does not fit is shortened, wrapped or set smaller, or its
  object is made bigger; and no text leaves the frame. This is not about the subtitles: captions are
  laid over the video by the factory and follow their own rules. QA marks a text over the edge of its
  object or of the frame as `важливо`.

## Before drawing or changing a scene

- Start from the project's `scenes/PARAMS.md`: which scenes exist, their params, checked poses, weak spots.
  Open a scene's HTML only when the reference does not answer. A new or changed param goes into `PARAMS.md`
  in the same change.
- Check every new or changed pose at full size with `still`; after a fix look only at the changed scenes
  (`sheet --scenes 3,7`, `frames RUN --scenes 3,7`).

- **Камера и люди (пользователь 22.12.2026):** если в кадре герой, разговор, вещь или событие, камера стоит намертво: никакого `move`, качания и тряски. Живость даёт то, что внутри кадра: дыхание, рот, туман, искры, корабли. Едет камера только в пролёте по месту без людей, ровно и в одну сторону, слева направо. Движение кладётся по экранным пикселям (`sp()` в `_vista.js`), а не прыжками по клетке сетки.
