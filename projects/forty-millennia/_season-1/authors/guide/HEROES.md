# HEROES: ids of season 1 (pictures: stage2/atlas/heroes.jpg)

Height is relative to Li Yao (1.0). The size `s: 0.27` is for everybody, the build does the rest. `python -m factory.stage2 names` prints all ids.

## Li Yao
| id | when |
| --- | --- |
| `liyao` | street jacket, red goggles on the forehead, sword on his back: 1, 3-5, 7, 10-11, 12-18 |
| `liyao_shirt` | school shirt (2, under the skeleton) |
| `liyao_skel` | a skeleton in a school shirt, bones and skull; `flesh: [[t, 0..3, s]]` grows flesh (2). `liyao_skel1`: the same bones, but his own living head |
| `liyao_home` | home undershirt, barefoot (6); `liyao_bare`: the street jacket and bare feet |
| `liyao_suit` | steel training suit (7-9); episode 9 falls in it |
| `liyao_tied` | right arm strapped to the belt (7, 28-30) |
| `liyao_apron` | smith's apron (13) |
| `liyao_hosp` | hospital pyjamas (19) |
| `liyao_vet` | street jacket with the round steel badge of a war invalid; the cane is `hold: cane, holdHand: L` (20-27, 33-35) |
| `liyao_burnt` | jacket burnt through, a piece of chain on the leg (31-32) |
| `liyao_match` | the badge and matches between the eyelids: he must not fall asleep |
| `liyao_child`, `liyao_child_g` | seven years old (5, 10); `_g` with the old master's goggles |
| `liyao_s` | red and white school uniform (only 1) |
| `liyao_p` | Li Yao while the dead man drives the whole body: eyes glow, an old man's smirk (4, 17, 18, 31). Or any `liyao*` with `lead: all` |

## The dead man and the enemy
| id | when |
| --- | --- |
| `master` | Ou Yezi, the dead man. In the present always `ghost: true`, over the shoulder of his host. Without `ghost` only in memories (his own time) |
| `helian` | Helian Li, the king of the school, white and red uniform |
| `helian_octo` | an octopus on his head (2) |
| `helian_medal` | with the medal (20-21) |
| `helian_silk` | silk pyjamas (24, 27, 28) |
| `helian_hosp` | hospital pyjamas (33) |
| `helian_bones` | only bones under the suit (30) |
| `helian_rot1` .. `helian_rot4` | the right arm grows black step by step up to the shoulder (22-30) |
The dead man inside Helian: `helian_*` with `lead: all`, voice `master` (`talk: 1` on Helian), the real Helian small inside him: `{id: helian, as: small, inside: "hel", dir: front, pose: block, emo: shout}`.

## New heroes
| id | who | own things |
| --- | --- | --- |
| `wei_te` | 1.35, a mountain of muscles, polite. Uniform bursts | writes in his tiny notebook: `pose: note` + `hold: note_wei`. Needs 100+ points of width |
| `sun_biao` | 0.92, storekeeper, no right arm (sleeve in a knot), round badge | only the left arm acts: `holdHand: L` |
| `clown` | Peng Hai in the clown's mask, huge red shoes | episodes 4, 25 |
| `peng_hai` | the same without the mask, soldier's jacket | 25, 26 |
| `anchor`, `anchor_mask` | the Host, television smile; `_mask`: half-mask of the ring (3, 4) | holds a furry microphone by himself: poses `mic` `mic_say` `mic_up` `mic_out` (to another's mouth); `hold: null` takes it away |
| `old_man` | the old master of the junkyard, only in memories, red goggles | 5, 10 |
| `aunt_mei` | the neighbour, dotted dress, apron | 6 |
| `umbrella` | a passer-by with an umbrella | poses `umbrella` `umbrella_say`; `hold: umbrella_shut` |
| `waiter` | the dearest restaurant | poses `waiter` `tray` `waiter_out`, `hold: tray_waiter` |
| `guide` | blue uniform, a flag with a cartoon dead man | poses `flag` `flag_say`, holds the flag by herself |
| `child` | seven years, hugs a plush hammer bigger than he is | poses `hug` `hug_point` `hug_up` (any other pose = no hammer) |
| `ding_lingdang` | 0.96, red jacket, bandaged fists, spiky hair, always in motion, laughs | bells on the right ankle that never ring |
| `zheng_dongming` | 1.02, violet robe, sleepy, insurance form in the sleeve | pose `sleeves` (hands in the sleeves) |
| `xie_tingxian` | professor, white mane, round glasses with a screen in them | rushes with open arms: pose `wide` / `welcome` |
| `director`, `director_bald`, `director_red` | round, black wig awry; bald; red wig (29) | flying wig: prop `{k: wig, c: red, way: [...]}` |
| `headmistress`, `headmistress_nomug` | tired, a pencil in the bun, big mug | poses `mug` `mug1` `sip` |
| `examiner` | dry lady, glasses on a chain | 29 |
| `veteran` | black uniform, iron left leg, crutch, the same badge | pose `badge` (taps on it) |
| `conductor`, `conductor_arms` | the night train; `_arms`: two steel arms stick out of her bag (35) | pose `punch` + `hold: punch` (ticket punch) |
| `engineer` | overalls burnt through, hair on end, one hole smokes | 34 |
| `armor`, `armor_noarms` | 1.25, an empty suit of armour, the left arm bigger; dark inside the helmet | `armsOff: [t right, t left]` the arms drop to the floor (null: stays; a time below zero = it happened before the picture), `armsGone: [t, t]` somebody took them away, `fall: t` the whole suit goes to pieces (34, 35). An arm as a thing: `hold: steel_arm` / `steel_arm_big`, on the floor prop `{k: steel_arm, x, y, big: 1, r: 90}` |
| `father`, `father_shadow` | Helian's father: only from behind (`dir: back`) or as `father_shadow` = his shadow on the wall behind the furniture; the ring with the red stone glows, `crack: t` = the stone breaks at t (`crack: 99` = still whole, no field = already cracked). In `mansion`: `x: 172, gy: 470, s: 0.56, pose: father_up`, calm `gy: 430, s: 0.5, pose: father`; the shadow grows: `way: [[0, 176, 240, 0.08], [1.6, 172, 470, 0.56]]`. On `square`: `x: 190, gy: 470, s: 0.55, dir: back` | poses `father` `father_up` `father_slam` (22, 26, 29); a raised fist from behind only with `dir: away` |
| `disciple`, `vet_b` | faces for the rows: a pupil of the guild (grey robe), one more veteran | crowds `guild`, `vets` |
| `gang_a` `gang_b` `gang_c` | salvagers: hooded thin, big with a moustache, thin with a headband | crowd at the ring, hunters on the island, hooligans of the worst school |
| `pupil_a` `pupil_b` | pupils of the old school | |
| `leung`, `wolf` | from episode 1 | |

A hero takes his own pose and thing when you name none (the Host with the microphone, the passer-by under the umbrella, the guide with the flag, the waiter with the towel, the child with the hammer). `hold: null` takes the thing away. When such a hero turns round quickly the thing jumps into the other hand: cut to another picture instead of the turn. `dir: front` hides what the hands do: for a picture with a thing take 1 or -1.

## Who speaks and whose mouth moves
`li_yao` any `liyao*`; `master` = `master`; `helian` any `helian*`; `wei_te`, `sun_biao`, `ding` = ding_lingdang, `zheng` = zheng_dongming, `se` = xie_tingxian, `anchor`, `clown`, `old_man`, `guide`, `child`, `headmistress`, `director`, `veteran`. `double` (the one behind the iron door) has no body until episode 35: nobody's mouth moves. Another case: write `talk: 1` / `talk: 0` yourself.
