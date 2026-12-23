# FOX FORCE FIVE: the whole game

`release/FOX5.VZ` + `release/FOXFORCE.DAT` (257 MB), or `release/FOXFORCE-sd.zip` with both. Put them in one folder on the card and run `FOX5.VZ`.

**Controls:** joystick 1, or Q / A up and down, M / , left and right. Fire is SPACE, RETURN or the joystick button (hold it). **W** or the joystick's second button calls a friend (the WING icons: yellow can still come, red has been; when the shield is low they flash and the screen says PRESS W FOR HELP). **P** pauses.
Fire skips a cutscene or a results page (press it afresh: still holding it from the fight does nothing). Left alone it shows the film, a demo flight and the score table in turn. Once stage 2 is reached, a new game can start from any stage reached.

**Rules:** the number in the ring is the ships left. Three ships, one more for each stage cleared (five at most). A lost ship goes on from the last checkpoint. The shield mends slowly. The big ships (Rooks, and the Talons in the canyon) throw out a **shield cell** when they blow up: put the sight on it within five seconds for half a shield and 500. Stage 1 has three (its other Rooks carry none: `bare` in `s1.py`); in stage 5 a Rook brings one each time round the eye. A whole flock pays 1000. The end of a stage pays 100 for each percent hit, and 5000 if no ship was lost.
**Friends**, once a stage each, in this order: Vixen hits everything in sight, Fennec makes near misses count for 10 s, Corsac takes the hits for 9 s and mends the shield (gone after stage 4), Silver hits the toughest thing in sight very hard.

| stage | set | flight paths | boss |
|---|---|---|---|
| 1 Scramble | tube, dogfight, bombers | 1 | the lead Rook |
| 2 Murmuration | ring, the flock | 1 | the white leader |
| 3 Long Shadow | tail, gun decks, then high or low | 9 | seven windows |
| 4 Cinder | lava river, lake of fire, the climb | 9 | the great heron's three lights |
| 5 Ghost Light | the cloud, the Talon, three Talons | 1 | the Talon in the eye |
| 6 The Rookery | the battle, two wardens, the towers | 1, 9 | five towers: miss two and it repeats |
| 7 The Spillway | the canyon, with jaws at the end | 9 | the core |

## How it fits together

`FOXFORCE.DAT` holds everything; its layout is at the top of `build.py`. `src/stub.asm` (FOX5.VZ, one sector) loads `boot.asm`, which maps the file and loads the part that stays:
`res.asm` (card loader, what the game remembers, scores) and `front.asm` (menu, tally, score table; it is part of `main.asm`). They swap two programs at $8000: `player.asm`, the film with sound, and `main.asm`, the flying engine (`card`, `draw`, `play`: from the canyon test in `../game`).

- **Stages** are `tools/s1.py` ... `s7.py`, on `tools/stagelib.py` (attack patterns, obstacles, the picture format). A stage is a row of segments; a segment can branch, repeat until its job is done, and start a new ship part way (`cuts`).
- **Film** is `tools/cuts.py`: shots, cutting list, tune, radio chirps. `tools/native5.py` plays it in three levels; the build stops if it would sound scratchy.
- **No page stands still.** Results (`C_TALLY`) and Fox Tales (`C_TALES`) are film with music, 9.6 s each. Their live numbers go in *windows* (`WIN` in `build.py`): cells the film's copying leaves alone. `front.asm` makes a list beforehand (at `SCRIPT`) of what to write there in which picture, and the player's `irq` writes five pairs of cells a field. The count's ticks and bangs are in the film's sound, so change both together. Stage select and name entry are drawn over the flying film.
- **The sight** (`SIGHT5`, `ringed` in `build.py`) is one dot thick with a one-dot rim in the background's darkest colour, and open in the middle: about 100 dots. `gen_sight` turns it into code at the start.
- **A lost ship:** strobe, shaking, falling wail, a radio call and the SHIP LOST / NEW SHIP sign (`sign` in `draw.asm`). SHIELD LOW! comes before it.
- **Scores** are one sector of FOXFORCE.DAT. It is written only if that sector already holds a score table. A new FOXFORCE.DAT starts with an empty table.
- **Never leave a read open, and never talk over the card.** A real card in the middle of a multi-block read ignores every command but CMD12, and does not hear even that if it is sent straight after another command. So `quiet` reads one whole block first, then stops. (The first repair missed that: name entry and the stage menu still crashed on the VZ300. `sdstrict on` now behaves like the real card.) As a net below that, `r_prog` in `res.asm` checks a sum before it runs anything it has loaded, and asks again if it is wrong. The pages over flying film ask for the next picture ahead of time, so they `call quiet` before anything else uses the card. Forgetting that hung the first release after name entry and reset it on "fly from stage 1"; the emulator let it pass until it got `sdstrict on`, which every test now uses. `sdhits` must say 0.
- **No joystick interface:** its ports read as whatever is on the data bus. `joytest` (`res.asm`) counts the joystick only once all its lines have been seen at rest 256 times running, and asks again before each program until then. Test with `joyif off`, `bus`, `noise` and `zeros`.
- **The turn arrow** (`turn` in `build.py`, `overlay` in `draw.asm`) is solid, 21 x 13 dots, with a dark rim, shown all the time there is something to dodge, and runs 12 dots the way to go. It vanishes when the way ahead is clear.
- **One flight, no jumps.** A stage is one way through one world: each segment starts in the pose, and in sight of the scenery, that the one before ends with (`meet`, `into`, `calm` in `stagelib.py`). A segment that ends when its job is done, or is flown again, is back in its first pose every 64 pictures, and the engine leaves it only then (`update` in `play.asm`). The dreadnought's two roads start behind hangar doors; the bridge and the towers come round again by pulling up into the stars. `py tools/joins.py` measures every join: all must be 0 except the two hidden in a white flash (tube to dogfight, canyon to core).
- **Shield cells** (`cell_new`, `cell_go` in `res.asm`, `A_CELL` in `build.py`): bit 6 of an enemy's group byte. They are in the resident part because the engine is full.
- **One panel.** `hud` in `../tools/hud.py` draws the panel for the game and for the film, with the same number in the ring (`NUMS`) and the same four WING icons. The film once had a mocked-up radar there, which the game never had.
- **Rocks** (`ROCK`, `rim=True` in `s2.py`) are shaded, with a line of cyan all round.
- **One colour for targets.** In each stage the colour that stands out most is kept for what can be shot: red in stage 1, cyan in 2, 4 and 5, green in 3, 6 and 7 (`LIV0`, `LIV1`, `LIVR` in `stagelib.py`). Hulls are flat in it; yellow or buff is only trim and eyes. Scenery, stars, dust, friends and the film-only flock of stage 2 must not use it. The flock's leader is white on purpose (the radio says so). `py tools/contrast.py [s2 ...]` measures every enemy against what is round it.
- **Red enemies** (`red=True` for a segment, now stage 1's three in space): red normally means see-through in a sprite; there green does instead (`set_key` in `draw.asm`, `LIVR` in `stagelib.py`). For scenery that is green and yellow.
- The file must be in fewer than 660 pieces, on clusters of 4K or more. Loading takes 1.5 s (32K clusters) to 9 s (4K).

## Building and testing

`py build.py` (20 s; filming all the stages again takes three minutes more; needs numpy, Pillow and `../build/quant.exe` from `../build.py`). `py tools/stagelib.py s3 decks 40 80` draws those moments, `py tools/cuts.py` the film's.
Tests, from this folder: `bash tests/fly.sh` flies all seven stages at once with the demo pilot (`bash tests/fly.sh 1` unhurt; `bash tests/fly.sh 0 "machine vz200;sdfrag 125"`), and `..\..\VZonPC\vzemu.exe tests\NAME.txt` runs one script: `attract, wing, ending, save*, film, tally, lost, over, soak1-3`, `savegame` (die, name, save, play again), `menu` (start from the stage menu), `cell`, `cell2` (shield cells), `spiral` (one cell each time round the eye), `help` (low shield, the WING icons, the number in the ring).
In the emulator's window: `VZonPC.exe release\FOX5.VZ --sd release`.
