# TIGER GATE (Microbee Premium Plus)

A martial arts adventure in the spirit of Karateka, converted from the VZ300 game. VIBED BY BPM 2026.

Kurokage's raiders burned the dojo at Three Pines and dragged old Master Hoshi to the fortress beyond the Tiger Gate.
Ren, his last student, follows. Alone. Barehanded.

![title](screenshots/title.png) ![the rope bridge](screenshots/bridge.png)

## Run it

Boot `release/TIGER.DS8` (a DS80 800K disk) and type `TIGER` at `A>`. The title comes up after a few seconds; loading
everything takes about 20 seconds, with a bar under the title. Keep the disk writable: the Hall of Masters, the stages
reached and the settings are saved to `TIGER.HI`. ESC on the title goes back to CP/M.

| | High | Mid | Low |
|---|---|---|---|
| Punch | Q | A | Z |
| Kick | W | S | X |

M or LEFT back, comma or RIGHT forward (hold to run between duels), N guard, B bow, SPACE stance.
Joystick: fire punches, fire with forward kicks, fire with back guards, up and down aim high and low.
Title: D difficulty, M music, E effects, S starting stage.

The six stages, opponents, AI and scoring are the VZ300 game's.

## What is new on the Microbee

- **40 x 27 cells of 8 x 8** (320 x 216), 50 Hz PAL, 16 colours. Everything was redrawn at the higher resolution.
- **Three layers scroll smoothly:** the middle layer 2 pixels a field (four pre-shifted copies of each character in
  separate PCG banks: moving it is a change of attribute), the far layer at a quarter of that speed, the floor in true
  perspective (16 phases).
- **Fighters are 80 pixels tall,** drawn from the original poses with outlines, faces and costumes; each opponent has
  its own colours. They move in 4-pixel steps and are put together as characters of their own in RAM, sent to a hidden
  PCG bank and switched over in one blanking.
- **Video RAM is only written in the vertical blanking** (97 lines, about 20,900 T): the real machine garbles the
  40-column picture otherwise.
- **Hit sparks, a black-on-white flash on counters and knockouts,** drifting petals, leaves and embers, an animated
  waterfall, lantern flames, paper lanterns and torches.
- **Three-voice music** (the VZ300 tunes) and effects on the speaker.
- Reads well on an amber or green monitor: everything that matters is drawn in lit ink.

## Build and test

Python 3 with Pillow and numpy: `py tools/build.py` paints everything, packs it, assembles the program and writes
`release/TIGER.DS8` (about 30 seconds). `py tools/build.py --code` reassembles the program only.

Tests use `ubemu.exe` from uBonPC (`..\Microbee\uBonPC`): `tests/ub.py` runs scripts. Poking `autop` to 1 makes the
demo player play the game; a whole game, title to credits, plays through with no crash.

| | |
|---|---|
| `src/engine.asm` | the picture: scenery, scrolling, fighters' cells, the blanking budget, the synth |
| `src/logic.asm` | the rules, taken from the VZ300 source (`build/port.py`) |
| `src/stage.asm`, `front.asm` | a stage, what is drawn; the title, story, results, Hall of Masters, ending |
| `tools/fighters.py`, `stages.py`, `scenes.py` | the art; `packs.py` turns it into characters, maps and packed files |

## Not tested

- A real Premium Plus: the picture's position, how the sound comes over, the joystick, saving `TIGER.HI`.
- Nobody has played it through by hand yet.
