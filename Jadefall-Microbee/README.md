# JADEFALL - The Expedition of Kit

A jungle adventure for the **Microbee Premium Plus** (1 MB RAM, 32K PCG). VIBED BY BPM 2026.

1931. Professor Halloran vanished in the Green Gate jungle, looking for the Jade Sun. Kit Calloway follows his old map
through the canopy, behind Thunder Falls, down into the Whispering Caverns and the drowned Temple of the Jade Sun.
Find the three Sun Stones and wake the Sun Dial. 27 rooms in four regions; first made for the VZ300, redrawn and
re-engined here for the Microbee.

![title](screenshots/title.png) ![the landing](screenshots/landing.png)

## Run it

Boot `release/JADEFALL.DS8` (a DS80 800K disk), and at `A>` type `JADEFALL`. Loading takes about 20 seconds: the
title picture comes up first, with a bar under it. Keep the disk writable: camps and the sound setting are saved to
`JFSAVE.DAT`. BACK TO CP/M (or ESC on the title) leaves.

| | Keys | Joystick |
|---|---|---|
| Run | O P, Z X or the arrows | left, right |
| Jump (hold for higher) | SPACE or M | fire |
| Climb, read signs, work levers | Q A or the arrows | up, down |
| Pause | RETURN (then W map, M sound, X quit) | |

Jump at a rope to catch it, pump left and right, and jump to let go: you keep the speed. With the grapnel, jump at
the iron rings. Camp fires save. Left alone, the title shows the story, Kit playing by himself, and the cast.

It reads well on an amber or green monitor: nothing is told by colour alone.

## How it works

- **Picture:** 40 x 30 cells of 8 x 8 (320 x 240), 50 Hz, 16 colours with one ink and one paper a cell.
- **Sprites** are placed to the pixel. Each cell a sprite covers gets a PCG character of its own, put together in
  ordinary RAM from ready-shifted pictures (383K of them, made while the disk loads). Only what changed is drawn again.
- **Video RAM is only touched in the vertical blanking**, or with the picture switched off, because the real Premium
  Plus garbles a 40-column picture otherwise. The 40-column dot clock is selected (`IN A,(09h)` with A = 1).
- **Speed:** the rules run at 50 Hz. Most rooms are also drawn at 50 frames a second, and the slowest, with a long
  swinging rope, at about 27 (the VZ300 version ran at 25).
- **Sound:** three pulse voices and noise on the speaker, played in the time each frame has left.

More in [docs/TECHNICAL.md](docs/TECHNICAL.md); what has been tested is in [docs/STATUS.md](docs/STATUS.md).

## Build and test

Python 3 with Pillow and numpy: `py tools/build.py` paints the rooms, makes the sprites, assembles the program and
writes the disk. `py tools/build.py --code` reassembles the program only. The tests use `ubemu.exe` from
uBonPC, looked for in `..\Microbee\uBonPC` beside this folder. The bot needs a version with `snap`, `restore` and `-i`.

| | |
|---|---|
| `py tests/allrooms.py lit` | a picture of every room, and its frame rate |
| `py tests/respawn.py` | through every exit of every room: no crash, no loop of deaths |
| `py tests/playthrough.py fresh` | a bot plays the whole game, title to credits |
| `ubemu.exe tests/playthrough.ube` | the same inputs again, without the thinking |
