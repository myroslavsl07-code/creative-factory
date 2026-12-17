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
- **Light is a smooth gradient, never a dither grid** — also in pixel style. A lamp cone, a phone
  glow, a window beam, haze and the green wave fade with alpha gradients (`glowDisc`, `glowPoly`,
  `haze` in a project's `_px.js`); ordered dither / checker dots are only for 1-bit "printer" art.
- **Objects obey continuity and physics; the camera is steady.** Nothing appears, vanishes or jumps
  between places by magic: if a hologram goes from the board to a hand, it visibly floats from the
  board into the hand; a vehicle arrives with its rider already on it. No camera shake, jitter or
  glitch jerks; cuts are clean, and smooth transitions into device visualisations are fine. The
  first 3–5 s stay calm and in one place; after them the shot changes often (rule «The shot changes often»). QA marks a magic jump as `важливо` and
  jitter as `важливо`.
- **Motion serves the story; people are human-sized.** Dynamics come from meaningful action (the
  hero explains, points, handles a hologram, walks to a machine) and cuts to device shots, never from
  running or jumping for its own sake. The hero is human-sized in the world: doors, windows,
  railings and tall buildings around him, never a giant over tiny houses. A presenter stands BESIDE
  a board or screen, always on the same side, never in front of its content; the pointer arm is at
  chest or shoulder height, and no plate lies on the hero. QA marks a break as `важливо`.
- **The shot changes often, and so does the place.** After the opening no shot holds longer than
  `max_shot_sec` (4.5 s, `library/rules.yaml`): a new framing (wide, medium, close-up, over the shoulder,
  a detail, a screen), a new angle or a new place. A story moves through the hero's world, at least
  `min_places` (3) places in a video of 30 s or longer: the boss's office, then the corridor or the
  toilet where the hero thinks it over, home in the evening, a few seconds of the morning routine, the
  office again. Every scene names its `place` in the storyboard; a return to a place is another angle.
  The change is a clean cut or the hero walking there, never a jump of an object or a shaking camera.
  `lint` warns on a long shot and on too few places; QA marks a shot held too long as `важливо`.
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
