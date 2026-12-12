# SKINK and the Sun Mosaic (VZ200 / VZ300)

A conversion of the Sharp MZ-700 game
[*Skink and the Sun Mosaic*](https://github.com/imbrendenmurphy-dev/mz700-games/tree/main/REPTON) to the Dick Smith VZ200 / VZ300, for the
**BennVenn 128K SD expansion**. The same world: fourteen linked caverns
that remember everything you do, falling rocks, eggs and gloom beasts,
spirits and cages, mould, keys and safes, switches, transporters,
secret walls and three hidden crowns. Gather every gem and every mosaic
piece and crush every beast, and the Sun Gate opens.

ViBED by BPM.

The blurb, specifications, RAM use, stills and an animated GIF are in
[showcase/](showcase/BLURB.md).

![SKINK](showcase/showcase.gif)

![Title](showcase/attract_01_title.png) ![Ember Forge](showcase/game_05_ember_forge.png)
![Crystal Vault](showcase/game_06_crystal_vault.png) ![The Warrens](showcase/game_07_the_warrens.png)

## Loading

Copy `release/SKINK.VZ` to the SD card and start it from VZ-DECK. It loads at $7B00 and starts by itself.
BREAK on the title pages goes back to VZ-DECK (the game takes over the
DOS RAM, so it reboots, and the loader brings VZDOS back).

Without the BennVenn RAM at $4000 the game says so and stops. It runs on
a VZ200 as well as a VZ300.

## Controls

| Key | Action |
|---|---|
| Q / A / O / P, the cursor keys (CTRL + M , . SPACE), or either joystick | move, dig, push a rock or egg |
| SPACE | world status and a hint; SPACE again for the cavern table |
| R | restart this cavern (asks Y/N) |
| RETURN | pause |
| BREAK (CTRL + -) | give up (asks Y/N) |
| T (title pages) | the time trials |

Both joysticks are read, and both buttons on each.

A death only resets the cavern you are in.

**Time trials:** any cavern on its own, from its entrance and as at the
start of the game, against the clock. Gates worked by other caverns'
switches start open and the ways out are shut. It ends when the cavern's
gems, mosaic pieces and beasts are all gone. Dying or R starts the
cavern and the clock again. Each cavern has a par time, set by the
solver (`tools/trial.py`, which also proves all 14 can be cleared this
way). Best times last until the machine is switched off, like the
records.

## How it is put together

- **Screen:** MC6847 128 x 64 four-colour mode. Tiles are 8 x 5 pixels;
  the view is 16 x 11 tiles below a 9-pixel status bar. Text is a 3 x 5
  font in 4-pixel cells with the gap on the left, so no text touches the
  left border; the cavern table uses the text screen.
- **Scrolling:** the view moves a pixel at a time both ways (a pixel
  row vertically, a pixel column horizontally), though the screen packs
  4 pixels into a byte. The trick is four canvases, each holding the
  cavern's full width and 12 rows of tiles as a ring, each drawn shifted
  by a different 0-3 pixels. The blit copies a 32-byte x 55-row window
  out of whichever canvas matches the camera's position within a byte,
  so a scroll step only changes where the blit reads from. Rows entering
  the ring are drawn as the camera reaches them; the canvases not on
  show catch up a few rows a frame, and only tiles whose look changed
  are redrawn (a shadow table per canvas).
- **Gliding:** Skink, rocks, eggs, beasts and spirits all glide from one
  tile to the next over the three frames of a tick (8 pixels across in
  3-2-3 steps, 5 rows down in 2-1-2), and the camera glides with Skink.
  The physics records each move it makes; the renderer draws the cells
  as the physics left them, with each mover blanked from its new cell
  and drawn part-way along its path, clipped to the view.
- **Crumbling earth:** while a frame is drawn, a dug cell holds one of four crumbling
  looks for three frames each (codes 60-63, put in and taken out round
  the drawing, so the physics never sees them).
- **Shake:** a rock that has dropped 3 tiles or more, or crushed a beast,
  jolts the view if it is in it: the blit is pointed a pixel row up or
  down for a few frames. Nothing is redrawn.
- **No snow:** any CPU access to video RAM while the picture is drawn
  snows on a VZ, so everything is drawn into a back buffer at $4000 and
  copied by a generated, unrolled stack blit (26,112 T) at the start of
  each vertical blank. On the front-end pages only the rows that changed
  are copied, and the title's scroller moves no pixels: each field it
  adds one byte to a pre-shifted strip and points the blit at it (under
  2% of the field). The title music plays for about 76% of the time.
- **Timing:** 25 frames a second; the game ticks every 3 frames
  (8.3 ticks/s), as on the MZ-700. The physics is the MZ-700 code
  unchanged, so the world plays exactly the same.
- **Title logo:** 128 x 23 pixel art in all four colours (`LOGO_ART` in
  `tools/vzart.py`). The S is Skink himself; on the title he flicks his
  tongue and a shine sweeps across the letters every few seconds.
- **Sound:** the 1-bit speaker is driven from the wait loops (a 16-bit
  phase oscillator, 81 T a sample), with the MZ-700 music and effects.
  In play there is only time for sound between drawing, so an effect's
  step lasts until the wait loops have had a fair chance to sound it.

Memory: the BennVenn's DOS RAM ($4000-$67FF) and upper RAM
($B800-$FFFF on a VZ300, $9000-$FFFF on a VZ200) each have two banks,
switched by port $37, and the game uses all four:

| Main / first banks | |
|---|---|
| $4000-$47FF | back buffer (front end); status bar at $4000-$411F in play |
| $4200-$47FF | in play: the four canvases' shadows (the look drawn in each tile) |
| $4800-$49FF, $5C00-$5EFF | on the title page: the scroller's strips |
| $4A00-$5710 | generated blit code |
| $5C00-$5EFF | cavern snapshot (restart point) |
| $5F00-$5FBF | this tick's moves (cell, direction) |
| $6080-$61BF | game state, look map, counts, dirty rows |
| $61C0-$67FF | stack |
| $7000-$77FF | video RAM |
| $7800-$7AFF | variables, records |
| $7B00-$D5C1 | program |
| $D600-$FFFF | the world (14 caverns, unpacked) |

| Second banks | |
|---|---|
| DOS RAM $4000-$4F0B | the world as built (packed), for unpacking it again, and the title scroller's text |
| DOS RAM $5000-$6139 | every tile look pre-shifted 1, 2 and 3 pixels |
| upper $B800-$F4EF | the four scroll canvases (65 bytes x 60 rows each) |
| upper $F500-$FAFF | shift tables |

On a VZ200 the upper bank also covers $9000-$B7FF, so the code that runs
with the second bank mapped sits below $9000, and the tile looks it
reads are copied to the same address in that bank at start-up.

## Building

```powershell
py build.py
```

Needs Python 3 with Pillow (for the art previews). `tools/` holds the
MZ-700 world, solver and solution (copied unchanged), `tools/vzart.py`
the VZ tiles, font, logo and mosaic, and `sjasmplus.exe`. Output:
`release/SKINK.VZ`, plus `build/skink.sym`, `build/skink.vzsym` (symbols
for vzemu's `sym`) and the listing.

`py build.py --fulltest` also builds `build/SKFULL.VZ`, which plays the
whole verified solution (5,609 ticks) at full speed and then shows the
ending and records. In `build\`:

```powershell
..\..\VZonPC\vzemu.exe -e "vz SKFULL.VZ; spok `$4A00 `$5C00; crash; untilmem `$7834 1 200000; screen full.png 2"
```

`$7834` is `won` (see `skink.vzsym`); `spok` tells the crash check the
blit moves SP through video RAM on purpose. `vzemu` is in this
repository's [VZonPC](../VZonPC) folder.

`py tools/showcase.py ..\VZonPC\vzemu.exe` (after a `--fulltest` build)
makes the pictures and the GIF in `showcase/`.

## Tested

In VZonPC's `vzemu`, as a VZ200 and as a VZ300 unless it says otherwise:

- the full solution wins at tick 5,609, exactly as in the MZ-700 model
  (VZ300), and each of the 14 time trials clears at exactly its par;
- 30,000 fields of random input with the crash check on: no crash, no snow;
- every pixel of thousands of play frames checked against the cavern's
  state: none wrong;
- 99.1% of demo frames on time, nearly all the rest one field late (VZ300);
- nothing in $9000-$B7FF depends on which upper bank is mapped;
- launch from VZ-DECK under the real VZDOS and exit back to it, and the
  message when there is no BennVenn RAM.

It has also been played on a real VZ300, with joystick 1. Still to be
confirmed on real hardware: joystick 2's up and down (the stick used for
testing has a fault there), and the VZ200.
