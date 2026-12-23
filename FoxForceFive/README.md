# FOX FORCE FIVE (version 1.0)

![FOX FORCE FIVE](showcase/showcase.gif)

An on-rails space shooter in seven stages for the VZ300 / VZ200 with the BennVenn SD loader + 128K. VIBED BY BPM 2026.

Features, tech specs and all the pictures are in the [blurb](BLURB.md). The words for the YouTube video are in [YOUTUBE.txt](YOUTUBE.txt).

## Running it

Unpack [release/FOXFORCE-sd.zip](release/FOXFORCE-sd.zip) and copy `FOX5.VZ` and `FOXFORCE.DAT` into one folder on the card, then run `FOX5.VZ`. (`FOXFORCE.DAT` is 257 MB, too big for GitHub on its own, so it is only in the zip. Both files must be from the same version.)
In the VZonPC emulator, put both in a folder and open `FOX5.VZ` from there.

| | Keys | Joystick 1 |
|---|---|---|
| Steer | Q / A up and down, M / , left and right | any way |
| Fire (hold it) | SPACE or RETURN | fire |
| Call a friend | W | second button |
| Pause | P | |
| Skip a film | SPACE or RETURN | fire |

- **The number in the ring** is the ships you have left. Each stage cleared adds one, up to five.
- **WING:** a yellow icon is a friend who can still come, a red one has been or is gone. Vixen hits everything in sight, Fennec makes near misses count, Corsac takes the hits and mends your shield, Silver hits the toughest thing in sight very hard. Once a stage each, in that order.
- **Shield cells:** some of the big ships drop one. Put the sight on it before it goes.
- **Yellow or white arrows** say which way to go round what is coming.
- **Scores, and the furthest stage you have reached,** are saved inside `FOXFORCE.DAT`. A new copy of the file starts them afresh.

## Tested

Played on a real VZ300, score saving included. The last changes (shield drops in stages 1 and 5, the ship counter and the PRESS W FOR HELP prompt) have been tested in the emulator only, as has the VZ200.

## Source

How the game works, building and testing: [fox5/README.md](fox5/README.md).

| | |
|---|---|
| `fox5/` | the game: `src/` in Z80 assembly, `tools/` the stages and the film, `tests/` |
| `tools/`, `src/`, `build.py` | the 3D renderer, ships, lettering, tune and sound the game is made with, and the first teaser |
| `game/` | the first test, one minute of the canyon. The game's build uses parts of it |

The build scripts expect this folder beside `VZonPC/`, as in this repository, and need Python with numpy and Pillow. First `py build.py` here (it makes the teaser and the small programs the game's build needs), then `py build.py` in `fox5/`, which writes `fox5/release/`. The spoken lines come from Windows' own voices.
The tests use commands (`sdstrict`, `sdhits`, `joyif noise` and others) of a newer `vzemu.exe` than the one in this repository at the moment.
