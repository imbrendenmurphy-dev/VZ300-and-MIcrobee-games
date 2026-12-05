# Bix the Bilby: Star Digger (Microbee Premium Plus)

**Five worlds, twenty stages, five bosses.** *VIBED BY BPM 2026*

A native Microbee version of the VZ300 game [Bix the Bilby](../Bix). It is not the VZ program with new video routines. The levels, the enemies and Bix's physics come from the VZ source, and a new display engine and new art sit under them.

Bix is a bilby, and bilbies come out at night. So the game is played at night: the sky is black, and the far scenery of the VZ game (hills, ridges, the moon) is painted into the sky in soft dithered dots, with twinkling stars.

![Bix](screenshots/bix-microbee.gif)

| | |
|---|---|
| ![Title](screenshots/01-title.png) | ![Gumleaf gully](screenshots/02-gumleaf-gully.png) |
| ![Star digging](screenshots/03-star-digging.png) | ![Billabong bend](screenshots/04-billabong-bend.png) |
| ![Termite towers](screenshots/05-termite-towers.png) | ![King cane](screenshots/06-king-cane.png) |
| ![Crystal caverns](screenshots/07-crystal-caverns.png) | ![Crystal tunnels](screenshots/08-crystal-tunnels.png) |
| ![Glow mines](screenshots/09-glow-mines.png) | ![Geode golem](screenshots/10-geode-golem.png) |
| ![Clockwork works](screenshots/11-clockwork-works.png) | ![Conveyor chaos](screenshots/12-conveyor-chaos.png) |
| ![The furnace](screenshots/13-the-furnace.png) | ![Rust o tron](screenshots/14-rust-o-tron.png) |
| ![Skyward isles](screenshots/15-skyward-isles.png) | ![Cloud nine](screenshots/16-cloud-nine.png) |
| ![Storm front](screenshots/17-storm-front.png) | ![Thunderhawk](screenshots/18-thunderhawk.png) |
| ![Molten peaks](screenshots/19-molten-peaks.png) | ![Rockfall](screenshots/20-rockfall.png) |
| ![The caldera](screenshots/21-the-caldera.png) | ![Magma dragon](screenshots/22-magma-dragon.png) |
| ![Amber monitor](screenshots/23-amber-monitor.png) | |

The short version, with the tech specs and the memory map, is in [BLURB.md](BLURB.md).

## To run it

`release/BIX.DS8` is a double-sided 80-track disk image. Boot it and type **BIX** at the `A>` prompt. On the title, press **M** for a monochrome monitor or **C** for colour, then SPACE.

Left alone, the title plays its tune, then Bix plays by himself, a level from each of the five worlds in turn, with the Best Star Diggers in between. SPACE goes back to the title. Beat a score on the table and you type your initials (BACKSPACE to fix a letter, RETURN when done). The table lasts until the Microbee is switched off.

| | Keys | Joystick |
|---|---|---|
| Run | O / P or ← → | left / right |
| Jump (hold for higher) | SPACE or M | fire |
| Dig in (standing on earth) | A or ↓ | down |
| Tunnel underground | O P Q A or arrows | any direction |
| Burst out | hold SPACE underground | fire |
| Music on / off | S | |
| Give up | ESC | |

Needs a Premium Plus: 1 MB RAM, 32K PCG RAM.

## What is in it

In each world: three levels, then the boss.

| World | Stages | Boss |
|---|---|---|
| 1 | Gumleaf Gully, Billabong Bend, Termite Towers | King Cane: stomp him six times, jump his shockwave |
| 2 | Crystal Caverns, The Glow Mines, The Sunless Sea | The Geode Golem: only a burst from under the ground hurts him |
| 3 | Clockwork Works, Conveyor Chaos, The Furnace | Rust-o-Tron: drops hot bolts, then lands to cool off; stomp it then |
| 4 | Skyward Isles, Cloud Nine, Storm Front | Thunderhawk: dives at Bix and lands dazed |
| 5 | Molten Peaks, Ashfall Ridge, The Caldera | The Magma Dragon: hops like King Cane, then takes to the air; eight hits |

- The screen is the full 40 × 25 cells of 8 × 10 pixels (320 × 250, PAL). The top line is the status line; the playfield is 40 × 24 cells.
- Every level is 16 tiles high (the VZ levels are 12): two more rows above, and two more of earth with star pockets to tunnel down to.
- Bix's full move set from the VZ game: run, skid, variable jump, slopes, springs, one-way logs, burrowing in eight directions and the burst.
- Each stage has its own tune (the VZ game's tunes, as slow blips). A boss's hits left show as stars in the status line.
- The text is a bold font of its own, two pixels to a stroke.
- The title: the BIX logo in gold with a star for the i's dot, Bix in the VZ title's poses (he blinks and twitches an ear in time with the tune), the moon and twinkling stars, and the VZ title tune on a three-voice player.
- Not yet: particles, the level clock, time attack, a proper ending sequence. The floating logs and lifts move a whole cell at a time.

## How it differs from the VZ version

| | VZ300 | Microbee |
|---|---|---|
| Picture | 128 × 64, four colours | 320 × 250, 16 colours, an ink and a paper colour a cell |
| View | 16 × 7 tiles, scrolls both ways | 20 × 12 tiles, scrolls both ways |
| Scroll step | 1 VZ pixel | 2 pixels across (the same distance); 3 or 4 lines down |
| Backgrounds | hills in a second colour | the same shapes as dithered dots in the night sky |
| Frame rate | 25 | up to 25 (see below) |

## How the engine works

The 6545 can only move the picture a whole cell. Everything finer is done with the PCG.

- **Quads.** Each screen cell shows a 2 × 2 block of the world's cell glyphs (a "quad") at one of twelve offsets: four across (0, 2, 4, 6 pixels) by three down (0, 3, 7 lines). The offset is the PCG bank: all twelve pictures of a quad are kept at the same screen code in banks 0 to 11, so a fine scroll step is one attribute byte a cell, written to all 960 cells by a run of `PUSH` instructions in the vertical blanking.
- **Slots.** 127 screen codes are shared by the quads on show, with reference counts and a free ring. A quad coming on takes a slot and its twelve pictures go to the PCG in the next blanking. The pictures are built once per stage, when it loads, into a cache in RAM blocks 6, 21 and 22, and go to the PCG straight from there (no copy in the main 64K). A sprite's cell takes its background's picture from the same cache.
- **Coarse scroll is free.** The start address moves the picture a whole cell; the screen RAM is a ring of 2048 cells, so only the column or row coming on is written. The status line moves with the start address and is rewritten (codes, banks, colours: about 2 000 T) at each step.
- **The night painting is budgeted.** The scenery dots are cell-sized patterns at three densities. The stage builder thins the painting until no screen anywhere in the level needs more than 110 different quads, where there are dots left to thin. That leaves slots spare for tunnels, which make new quads. If a lot of digging still uses up all 127, the cells that missed out are remembered and filled in as slots come free.
- **Colour.** A quad that joins two inks takes, at each offset, the ink of the side showing more of itself; such cells are kept in per-column bitmaps and recoloured when the offset changes. A buried star is drawn in yellow ink on paper of the earth's colour, so there is no black round it for the yellow to bleed into. The camera comes to rest on whole cells down, so whoever stands on something has cells of his own. On a mono monitor the stars keep a dark pocket.
- **Sprites** are composed as in FrillSeeker: a private glyph for each cell a sprite touches, in two PCG pools that take turns. A cell costs up to about 1,600 T-states to build (claim a glyph, note it for the screen and for next frame's erase, copy the background's 10 bytes from the picture cache, mask and draw up to 10 lines), plus the restore next frame and the PCG write in the blanking. The cells are kept by ring address, so no screen-index sums are needed, and each glyph buffer is 16 bytes on a 16-byte boundary.
- **No interrupts.** The vertical blanking is found by polling the 6545's status, inside the long loops too, so a blanking is never missed.

A frame takes two fields (25 a second) when its work fits, and three when it doesn't. Measured in uBonPC, the five attract demos, which are busy runs with a lot of jumping and digging, average 21 to 23 frames a second. The slow frames are where a row of 40 cells comes on during a vertical pan (with the two-ink cells recoloured as the picture moves down), or many new quads come on at once.

How the time is kept down:

- The frame's work runs while the last frame is on show; new slots' pictures go to the PCG in the middle blanking as soon as it is seen (as many as it has room for), and the second blanking only switches the picture (start address, the PUSH fill, the cells that changed, the status line).
- The blanking is only 62 lines, and writing to video RAM outside it costs a whole line a time. If the middle blanking is missed, the sprites' glyphs go to their hidden bank while the picture is being drawn. The changes are kept in two lists, one for each half of the screen, and the top half is always done first, so what is left over lands below the beam. A frame that is ready a few lines into the blanking still goes on show if its top half will fit in the lines left.
- The recolour pass writes a cell only if its ink really changes between the old offset and the new one.
- A cell with the same quad as the one before it skips the quad table.

## Real machine

Earlier builds have been played on a real Premium Plus, and what went wrong there (torn pictures, a garbled screen after a checkpoint, a crash) has been tracked down and fixed in uBonPC, which showed the same faults. This build has been tested in uBonPC and is still to be confirmed on the real machine.

## To build it

Python 3 with numpy and Pillow.

```
python3 tools/fixjr.py        # builds everything into build/ (and fixes long JRs)
```

To test it, get [uBonPC](https://github.com/imbrendenmurphy-dev/uBonPC) and set `UBEMU` to its `ubemu.exe`:

```
python3 tools/ubstress.py build/BIX.DS8 build   # all 20 stages: ten deaths in each, random play, the whole screen checked all along
python3 tools/demosearch.py                     # how each attract demo ends
```

`tools/tour.py`, `alltest.py`, `bench.py` and `prof2.py` use an older model of the machine in `tools/emu`, which needs a C compiler.

- `src/engine.asm`: start-up, stage loading, the frame, the sprite compositor, input
- `src/map.asm`: the quad engine: scroll steps, slots, recolouring, uploads, the status line
- `src/logic.asm`: Bix, the enemies and the items, lifted from the VZ source by `tools/port.py`
- `src/front.asm`: the title, its music, the high scores and the attract demos
- `src/game.asm`: the game's flow, the camera, and what joins the two
- `tools/night.py`: the night tiles, the sky painting and the quad builder; `tools/data.py`: the twenty stages, from the VZ game's level files in `tools/vz/`; `tools/critters.py`: the enemies redrawn for the Microbee; `tools/title.py`: the title picture
- RAM blocks: 4 game, 5 map code and tables, 7 the cell map, 6, 21 and 22 the quad picture cache, 8 to 15 the stages, 16 to 20 the sprites
- `tools/emu`: the Premium Plus model used for testing (its Z80 core looks like superzazu/z80, MIT licence; it is not part of the game)
