# V-MAX (version 1.1.5, called GLIDEWAY up to 0.2)

![V-MAX](showcase/showcase.gif)

Features, tech specs and pictures are in the [blurb](BLURB.md).

A three-lap hover race against five rivals for the VZ300 / VZ200 with the BennVenn SD loader + 128K.
The fifteen circuits are 1,400 to 4,000 pre-rendered pictures each, streamed from the SD card at up to 25 a second and leaned live.

| | Circuit | Lap at full speed, about | |
|---|---|---|---|
| 1 | Neon City | 33 s | loop, roll |
| 2 | Red Canyon | 38 s | roll |
| 3 | Sunset Coast | 28 s | loop |
| 4 | Polar Run | 36 s | two rolls |
| 5 | Moon Harbour | 30 s | loop |
| 6 | Orbit One | 18 s | loop, roll, in space |
| 7 | Lost Temple | 43 s | loop, roll |
| 8 | Inferno | 48 s | double loop, two rolls |
| 9 | Sky Ribbon | 37 s | wide and smooth |
| 10 | Deep Blue | 35 s | wide and smooth, under the sea |
| 11 | Solar Ring | 45 s | one huge ring round a sun |
| 12 | Nova Gate | 52 s | the longest, hard |
| 13 | Steel Works | 41 s | hard |
| 14 | Glass Dunes | 22 s | short and smooth |
| 15 | Data Core | 28 s | inside a machine |

Sky Ribbon, Deep Blue, Solar Ring and Glass Dunes are the smooth ones: few bends, but many more boost pads and short power bars to steer for, and a lap takes
much more power. `pad_gap` and `bars` in `tools/tracks.py` place them; `MORE` in `build.py` sets the extra power use.

`V-Max-1.1.5.zip` has everything for the card. Or copy `VMAX.VZ`, `VMAX0.DAT` to `VMAX9.DAT`, `VMAXA.DAT` to `VMAXF.DAT`, `VMAXP.DAT` (101 MB together; all 17 .DAT files are needed and must be from
the same build) and `VMAXREC.DAT` (8 KB, your records) from `release` into one folder on the card and run `VMAX.VZ`.
**When updating the game later, keep your own `VMAXREC.DAT`:** a new one is empty. Without one the game plays but saves nothing.
Versions up to 0.7 kept records in `VMAXSAVE.DAT`. The laps are different now, so 0.8 started new ones and never touches that file. 0.9 to 1.1.5 read the `VMAXREC.DAT` of 0.8.

| | Keys | Joystick 1 |
|---|---|---|
| Steer | M and , | left / right |
| Go | Q or SPACE | fire or up |
| Turbo | W | arm (the second button) |
| Brake | A | down |
| Start | RETURN or SPACE | fire |
| Sound on / off | S | |
| Give up / back | R | |
| Choose on the title page | M and , (or Q and A) | any way |
| Choose a pilot, a track, a letter | M and , | left / right |
| Choose the level (track page) | Q and A | up / down |

The select screen shows the records for each track, and RECORDS on the title page lists them all.

Arrow pads boost you past top speed. Scraping a barrier or running into someone costs speed and power. Bends push you
outwards; the tightest need a lift.

## Power

The gauge at the top right is your power. Flying uses it (boosting more), and so do scrapes and bumps. After the start line each lap there is a
striped recharge lane on one side, left or right depending on the track. Holding it from end to end gives back up to about three quarters of a tank.
LOW POWER is the warning; with NO POWER the craft limps on at about three quarters of its speed until it is charged.
At Novice a clean race on the shorter tracks can be finished without charging. At Pro and Elite, and on the long tracks, expect to top up.
`USE` in `build.py` sets the share of a tank a lap takes at each level; `CHARGE`, `SCRAPE` and `KNOCK` are in `src/extra.asm`.

## Turbo and slipstream

**Turbo** (hold W) adds about a ninth to your top speed and burns power: a full gauge lasts roughly 10 seconds of it. It stops when the gauge is empty.
**Slipstream:** stay close behind a rival, in line, for about half a second and its wake pulls you along until you move out or pass.
Both also work together. Time trials use power and turbo too, so old best laps can be beaten.

## Pilots

After the title page you choose who you are (M and ,). The choice is remembered on the card. If you take a rival's place, Jinx flies instead.

| | Team | |
|---|---|---|
| Jinx | Nomad | does it all: exactly the craft of 0.8 |
| Vega | Vulcan | faster, uses more power |
| Rook | Halo | slower, saves power, bumps cost half |
| Kite | Nomad | slower, bends push it out less |
| Juno | Halo | stronger and cheaper turbo |
| Moss | Vulcan | stronger slipstream |

The craft bank, brake with flaps, dip when hit with sparks on that side, and show flames for speed and turbo and arcs while charging.

## Rivalries

In a championship, whoever you bump and finish next to gets a grudge. That rival tells you so before the next round, has a flashing mark above the
craft and ! by the name, is a little faster and tries to block you. Finish ahead of your rival for 2 extra points.

## Levels

NOVICE, PRO and ELITE, chosen on the track page (for a championship, before round 1) and remembered on the card. Up to version 0.5 there was
one level, a little above Novice. `levels` in
`src/extra.asm` sets how much speed each level adds and how much a rival far in front eases off.
Simulated drivers: an ordinary good one wins at Novice and is first or second at Pro; Elite needs a clean line and most of the boost pads.

## Left alone

The attract film (54 s) comes first when the game starts, then the title page. After one play of the title tune (half a minute) something else comes on, in
turn: a race driving itself (each track in turn, NEON CITY first), how to race (49 s), the records, the pilots introducing themselves (40 s), and the attract film again.
Any key, or joystick 1's fire, goes to the title.

The three films are `VMAX0.DAT`: pictures and sound together from the card, 25 pictures and about 31,000 sound samples a second, with music, voices and
effects. They need the sound on and a card interface that works with the fastest of the game's three reading loops (it tries them at the start);
otherwise the self-driving race takes their place. On a card that answers slowly they wait for it, so they run slower.

## Championship

Pick it on the title page with M or , then RETURN. Three cups of five rounds, chosen with M and , on the first page:

- BRONZE: Sunset Coast, Neon City, Sky Ribbon, Moon Harbour, Orbit One
- SILVER: Red Canyon, Deep Blue, Polar Run, Glass Dunes, Data Core
- GOLD: Steel Works, Lost Temple, Solar Ring, Inferno, Nova Gate

`CUPS` in `tools/tracks.py` sets them. A round gives 10, 6, 4, 3, 2 and 1 points. The rivals
(Vega, Rook, Kite, Juno, Moss) are a little faster each round and each has tracks it does better on. A tie goes to you in the
table. The last round ends on the podium. The records have a page for each cup, with its tracks and the level you won it at: N, P or E for the level. At Pro and Elite the rivals gain less
from round to round. R during a race goes back to the start of that round, and R on the round's page gives the championship up.

## Time trial and records

TIME TRIAL is you alone on the track, for as many laps as you like. The clock starts as you cross the line at full speed. Your best
lap there comes back as a ghost, a see-through craft that starts each lap with you. After each lap you see its time and how far it
was ahead of (-) or behind (+) the ghost. R ends it, and a new ghost is saved. A ghost holds laps up to 78 seconds.

The best lap (in any kind of race) and the best three-lap race on each track are kept with three initials. A (or down) goes back a letter.

### Saving (`src/extra.asm`)

The program writes only 512-byte sectors inside `VMAXREC.DAT`, whose size never changes. It never writes to the directory, the FAT
or any other file. Every sector of that file starts with "VMAXSV", its number and a version. Before a write the sector is read and must
carry its own mark, or saving is switched off; afterwards it is read back and compared, with three tries. Sectors 0 and 1 are two copies
of the records, written in turn, so a power cut loses the last save at most. Sectors 2 to 15 are the ghosts; tracks 14 and 15 share the last one, so a ghost is kept there only for laps up to 38 seconds. All have checksums.

## How it fits

- Each picture carries 32 bytes of race data in its last row: where the road is at 10 distances ahead, what can be seen,
  the bend, how far the road is rolled over, any boost pad and the recharge lane. Rivals are placed from that, so they need no extra reads.
- The next picture is asked for before the current one is copied to the screen, so the card's delay costs nothing.
- `src/stream.asm` holds the card and picture code; `tools/render_game.py` draws the films.

- Each file also holds its track's sprites, lettering and colour set (10 KB, loaded when the track is chosen, about a
  quarter of a second). Some, such as Red Canyon, Polar Run and Inferno, use the buff/cyan/magenta/orange set, the others green/yellow/blue/red.
- The pilots' code and sprites are in `src/crew.asm`, loaded into the third bank ($4000 to $67FF): 2 KB of code and up to 6.5 KB of the chosen
  pilot's sprites. `tools/craft.py` draws every craft from small 3D models; `tools/hangar.py` draws the pilots' pages and rivals' cards (`VMAXP.DAT`).
- `tools/tracks.py` describes the circuits; `tools/render_game.py --map` or `--preview` shows one before the film is made (GW_TRACK=0 to 14).
- All the files are found on the card once, at the start (they may be in up to 341 pieces altogether). `py build.py --film 0 2` renders tracks 1 and 3 again.

## Sound

Versions 0.1 to 0.3 were silent: the speaker sits between bits 0 and 5 of the latch, and the program flipped both the same way.
They must always be opposite ($01 / $20).

- **Title and standings:** a two-voice pulse player with drums (`src/fe.asm`), one speaker bit a voice, about 28,000 samples a second.
  The tunes are in `tools/music.py`. These pages and their music are 4 KB in every track file, loaded over the rivals' sprites.
- **In a race:** one note is chosen for each picture (`src/sound.asm`) and played by 52 T ticks built into the card-reading and
  picture-copying code (`src/stream.asm`). The cost is the same whatever plays, or with sound off.
- The engine follows your speed. Mixed in with it: a higher note from anyone within 9 pictures, dropping once you have passed them,
  and an octave up in tunnels. Effects: gantries, scrapes, bumps, boosts, countdown, laps, finish.

## The films

`src/film.asm` is the player, loaded with its kernel (15 KB of generated, cycle-counted code from `tools/kernel.py`) over the game's copying code, which is made again
afterwards. `tools/film.py` edits the films (`py tools/film.py attract` makes a contact sheet and the sound in `build/`), `tools/shots.py` has the camera
shots, `tools/native.py` plays the game's own tunes and the effects for the films, `tools/letters.py` draws all the large lettering. The voices are the two that come with Windows.
Picture kernel, sound search (`tools/Quant.cs`) and effects (`tools/sfx.py`) come from VZANITY and Wyrmhold.

## Tested

Versions up to 0.7 are confirmed on a real VZ300, saving included. 1.1 has been tested in VZonPC only. 1.1.2 changes only `VMAX0.DAT`: 1.1 rounded a smooth mix to the speaker's three levels, heard as a shrill whistle. Now `tools/native.py` writes music and effects as two pulse voices that need no rounding; only speech is rounded, with a thin bass line under it. `tools/fizz.py` measures it to 16 kHz and the build stops if it is shrill. 1.1.3 works with no joystick interface fitted: its ports then read as anything at all, which skipped the films and jammed the menu. `joytest` (`src/draw.asm`) trusts the joystick only once every line has been at rest 256 times running; anything new that reads a port must look at `joyok` first. Tested with `joyif bus/noise/zeros`. The levels are as wanted: leave them.

1.1.4: the first demo after power-on is on NEON CITY; the title and records pages are always green, yellow, blue and red (after a track in the other colours, NEON CITY stands behind the title); the demo's driver sets its steering directly (`demo_drive` in `src/extra.asm`), so the view no longer rocks from side to side (`py tools/test/demosteer.py` measures it: 14 turns a second before, 2 now). Tested in VZonPC.

1.1.5: no more flash of garbled text when the records go back to the title. The page tune's player leaves its own values in the spare registers, which the card-reading ticks then sent to the latch: `snd_reset` must come before any read that follows a page with music. `py tools/test/latch.py` checks every latch write on every page.

`py tools/test/saves.py` plays, saves and checks in 17 runs: SDHC and older cards, slow ones, split files, a VZ200, refused writes, no save file,
another file with that name, a short one, a save cut off half way, a damaged ghost, and a different card put in while playing. It lists every
sector written and compares the other files. The real VZDOS and VZ-DECK were tried too.

Pictures that took a third field, simulated races: 1.1 1 to 5% in single races and up to 7% in championships (all fifteen tracks); at Pro on eight tracks 1.0 3.8 to 7.5%, 0.9 2.4 to 6.8% with the same drivers. The large messages cost the most, so they stay up only 15 pictures (`saytime`). `py tools/test/bot.py trial` drives time trials and compares the ghost with the lap it replays.

`py tools/test/films.py` plays every film to its end on twelve set-ups (split files, slow cards, a VZ200, no joystick interface), ends one with a key and races
afterwards, and leaves the title page alone for a whole round. `py tools/test/sounds.py` records the effects, `py tools/test/soak.py` runs the random keys, `py tools/package.py` makes the zip.

`py tools/test/bot.py champ` runs whole championships; `rpace`, `prizes` and `lineup` in `src/extra.asm` set them up.
`py tools/test/bot.py 2 4` (from this folder) races simulated drivers on tracks 2 and 4. `PACE` in `build.py` sets how
fast the rivals are on each track.

## Building

`py build.py` makes everything in `release/`. It needs Windows, Python 3 with numpy and Pillow, and this repository's `VZonPC` folder next to this one
(for the assembler in `VZonPC/tools`). The first build renders the fifteen circuits and the films, which takes a good while; they are kept in `build/`.

The tests run `vzemu.exe` as `../../VZonPC/vzemu.exe`, so to use them put `VZonPC` two folders up or change the path at the top of each.

`tools/video.cs` turns `vzemu` recordings (`video` and `wav`) into an MP4 with Windows' own encoder.
