# V-MAX (version 0.7, called GLIDEWAY up to 0.2)

![V-MAX](showcase/showcase.gif)

Features, tech specs and pictures are in the [blurb](BLURB.md).

A three-lap hover race against five rivals for the VZ300 / VZ200 with the BennVenn SD loader + 128K.
Each of the five circuits (Neon City, Red Canyon, Sunset Coast, Polar Run, Moon Harbour) is 2,040 pre-rendered pictures streamed from the SD card at up to 25 a second and leaned live.

## Running it

Copy `release/VMAX.VZ`, `release/VMAX1.DAT` to `VMAX5.DAT` (4 MB each; all five are needed and must be from the same build) and
`VMAXSAVE.DAT` (4 KB, your records) into one folder on the card and run `VMAX.VZ`.
**When updating the game later, keep your own `VMAXSAVE.DAT`:** a new one is empty. Without one the game plays but saves nothing.

| | Keys | Joystick 1 |
|---|---|---|
| Steer | M and , | left / right |
| Go | Q or SPACE | fire or up |
| Brake | A | down |
| Start | RETURN or SPACE | fire |
| Sound on / off | S | |
| Give up / back | R | |
| Choose on the title page | M and , (or Q and A) | any way |
| Choose a track, a letter | M and , | left / right |
| Choose the level (track page) | Q and A | up / down |

The select screen shows the records for each track, and RECORDS on the title page lists them all.

Red arrow pads boost you past top speed. Scraping a barrier or running into someone costs speed. Bends push you
outwards; the tightest need a lift.

## Levels

NOVICE, PRO and ELITE, chosen on the track page (for a championship, before round 1) and remembered on the card. Up to version 0.5 there was
one level, a little above Novice. Best race times of the leading rival are about 82, 81 and 80 seconds in Neon City; `levels` in
`src/glide.asm` sets how much speed each level adds and how much a rival far in front eases off.
Simulated drivers: an ordinary good one wins at Novice and is first or second at Pro; Elite needs a clean line and most of the boost pads.

## Left alone

After one play of the title tune (half a minute) the game shows a race driving itself, on each track in turn, and next time the records.
Any key goes back to the title.

## Championship

Pick it on the title page with M or , then RETURN. Five rounds, one on each track, for 10, 6, 4, 3, 2 and 1 points. The rivals
(Vega, Rook, Kite, Juno, Moss) are a little faster each round and each has tracks it does better on. A tie goes to you in the
table. The last round ends on the podium. A championship won is shown with its level on the records page. At Pro and Elite the rivals gain less
from round to round. R during a race goes back to the start of that round, and R on the round's page gives the championship up.

## Time trial and records

TIME TRIAL is you alone on the track, for as many laps as you like. The clock starts as you cross the line at full speed. Your best
lap there comes back as a ghost, a see-through craft that starts each lap with you. After each lap you see its time and how far it
was ahead of (-) or behind (+) the ghost. R ends it, and a new ghost is saved. A ghost holds laps up to 39 seconds.

The best lap (in any kind of race) and the best three-lap race on each track are kept with three initials. A (or down) goes back a letter.

### Saving (`src/extra.asm`)

The program writes only 512-byte sectors inside `VMAXSAVE.DAT`, whose size never changes. It never writes to the directory, the FAT
or any other file. Every sector of that file starts with "VMAXSV", its number and a version. Before a write the sector is read and must
carry its own mark, or saving is switched off; afterwards it is read back and compared, with three tries. Sectors 0 and 1 are two copies
of the records, written in turn, so a power cut loses the last save at most. Sectors 2 to 6 are the ghosts. All have checksums.

## How it fits

- Each picture carries 32 bytes of race data in its last row: where the road is at 10 distances ahead, what can be seen,
  the bend and any boost pad. Rivals are placed from that, so they need no extra reads.
- The next picture is asked for before the current one is copied to the screen, so the card's delay costs nothing.
- `src/stream.asm` holds the card and picture code; `tools/render_game.py` draws the films.

- Each file also holds its track's sprites, lettering and colour set (10 KB, loaded when the track is chosen, about a
  quarter of a second). Neon City and Sunset Coast use the green/yellow/blue/red set, the others buff/cyan/magenta/orange.
- All five files are found on the card once, at the start (each may be in up to 51 pieces). `py build.py --film 0 2` renders tracks 1 and 3 again.

## Sound

Versions 0.1 to 0.3 were silent: the speaker sits between bits 0 and 5 of the latch, and the program flipped both the same way.
They must always be opposite ($01 / $20).

- **Title and standings:** a two-voice pulse player with drums (`src/fe.asm`), one speaker bit a voice, about 28,000 samples a second.
  The tunes are in `tools/music.py`. These pages and their music are 4 KB in every track file, loaded over the rivals' sprites.
- **In a race:** one note is chosen for each picture (`src/sound.asm`) and played by 52 T ticks built into the card-reading and
  picture-copying code (`src/stream.asm`). The cost is the same whatever plays, or with sound off.
- The engine follows your speed. Mixed in with it: a higher note from anyone within 9 pictures, dropping once you have passed them,
  and an octave up in tunnels. Effects: gantries, scrapes, bumps, boosts, countdown, laps, finish.

## Tested

Versions 0.1 to 0.5 run on a real VZ300, saving included. The levels of 0.6 have been played and are as wanted: leave them. Version 0.7 (Moon Harbour,
five rounds, a new records page) has been tested in VZonPC only. A save file from 0.5 or 0.6 works as it is: the fifth track's records go in
unused bytes of sectors 0 and 1 and its ghost in sector 6, which was spare.

`py tools/test/saves.py` plays, saves and checks in 14 situations: SDHC and older cards, slow ones, split files, a VZ200, refused writes, no save file,
another file with that name, a short one, a save cut off half way, a damaged ghost, and a different card put in while playing. It lists every
sector written and compares the other files. The real VZDOS and VZ-DECK were tried too.

Pictures that took a third field: races 0.7% at Novice, 0.9% at Pro and 1.1% at Elite (closer packs), time trials none. `py tools/test/bot.py trial` drives time trials and compares the ghost with the lap it replays.

`py tools/test/sounds.py` records the effects, `py tools/test/soak.py` runs the random keys, `py tools/package.py` makes the zip.

`py tools/test/bot.py champ` runs whole championships; `rpace`, `prizes` and `lineup` in `src/glide.asm` set them up.
`py tools/test/bot.py 2 4` (from this folder) races simulated drivers on tracks 2 and 4. `pace` in `src/glide.asm` sets how
fast the rivals are on each track.

## Building

`py build.py` makes everything in `release/`. It needs Python 3 with numpy and Pillow, and this repository's `VZonPC` folder next to this one
(for the assembler in `VZonPC/tools`). The first build renders the five films, which takes a few minutes; they are kept in `build/`.

The tests run `vzemu.exe` as `../../VZonPC/vzemu.exe`, so to use them put `VZonPC` two folders up or change the path at the top of each.

`tools/video.cs` turns `vzemu` recordings (`video` and `wav`) into an MP4 with Windows' own encoder.
