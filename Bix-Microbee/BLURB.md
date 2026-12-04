# BIX THE BILBY: STAR DIGGER
### for the Microbee Premium Plus
***"Don't just run past it. Dig under it."***
**VIBED BY BPM 2026**

The stars have fallen out of the night sky and buried themselves in the earth, and one small bilby is going to dig them all back out. **Bix the Bilby** started life on the VZ300. Now he comes to the **Microbee Premium Plus** in a full-screen, sixteen-colour platform game that scrolls smoothly in every direction, on a machine whose video chip can only move the picture a whole character at a time.

Run, skid and jump through the gum trees, or **dig in and go underground**: tunnel anywhere there's earth, collect the stars buried there, and **burst back out** under a bull ant's feet. Cross five worlds, from the red dirt of Gumleaf Gully to the lava of the Molten Peaks, past swooping magpies, drop bears, cane toads, stalactites, wind-up robots and thunderclouds. Each world ends with a boss: King Cane the giant cane toad, the Geode Golem, Rust-o-Tron, the Thunderhawk and the Magma Dragon.

![Bix the Bilby on the Microbee](screenshots/bix-microbee.gif)

| | |
|---|---|
| ![Digging for stars](screenshots/03-star-digging.png) | ![King Cane](screenshots/06-king-cane.png) |
| ![Crystal Caverns](screenshots/08-crystal-tunnels.png) | ![Rust-o-Tron](screenshots/14-rust-o-tron.png) |
| ![Skyward Isles](screenshots/15-skyward-isles.png) | ![Magma Dragon](screenshots/22-magma-dragon.png) |

## Features
- **20 stages in five worlds:** three levels and a boss in each
- **Dig anywhere there's earth:** tunnel in eight directions, and the tunnels stay dug
- **Full-screen smooth scrolling** in every direction, with a fixed status line
- **Night scenery:** hills, clouds and a cratered moon in soft dots, each world in its own colours
- **Clean colour:** buried stars sit straight in the dirt, and the camera settles so Bix's feet don't clash with what he's standing on
- **Forgiving play:** three hearts a life, checkpoints, and water that only puts you back on the bank for a heart
- **Music:** the VZ title tune in three voices with drums, and a tune of its own for every stage
- **Attract sequence:** title and tune, a self-playing demo from each world in turn, and the Best Star Diggers
- **High scores** with initials
- **Joystick support**
- **Monochrome mode** for amber and green screens

## Tech specs
- **Machine:** Microbee Premium Plus, Z80 at 3.375 MHz, **1 MB RAM** and 32K of PCG RAM
- **Display:** 6545 CRTC, 40 × 25 characters of 8 × 10 = **320 × 250 pixels** in 16 colours, filling a 312-line PAL picture
- **Scrolling:** 2 pixels at a time across and 3 or 4 lines down. Every piece of scenery on show is kept in the PCG at all twelve in-between positions, so a fine step changes one attribute byte in each of the 960 playfield cells. Whole-character steps use the 6545's start address.
- **Frame rate:** up to 25 frames/s. In uBonPC, the five busy attract demos average 18 to 21.
- **Sprites:** 111 drawings, each facing both ways and pre-shifted four ways, masked over the scenery. The glyphs are double-buffered in two PCG banks.
- **Sound:** 1-bit speaker. The title tune mixes three voices at 19.6 kHz, with drums. In play, the tune is short single notes under the sound effects.
- **No interrupts:** the game finds the vertical blanking by polling, and the code is timed to the 62 blank lines of each PAL field
- **Game logic:** Bix's moves, the enemies and the levels come from the VZ300 original, in levels made four tiles taller
- **Format:** DS80 CP/M disk (`BIX.DS8`). Type `BIX` at the `A>` prompt.

## Memory
- **Total in use: 678K.** That's **640K of main RAM** (twenty 32K blocks) plus all 38K of video RAM.
- **Video RAM:** 32K PCG (twelve scrolling banks, the status line, the font and two sprite banks), plus 2K each of screen, attribute and colour RAM

| Main RAM | Blocks | Set aside | What's in it |
|---|---|---|---|
| Engine | 1 | 32K | 4.4K of code, always in view, plus the screen lists, sprite buffers and stack |
| Game | 1 | 32K | 17K: game logic, title, tunes and demos, plus the tile map and enemies in play |
| Scroller | 1 | 32K | 29K of code and tables |
| Level in play | 1 | 32K | the level as character cells, up to 18K |
| Picture cache | 3 | 96K | the level's scenery at every scroll position, up to 75K |
| Stages | 8 | 256K | **210K**: all 20 levels, packed |
| Sprites | 5 | 160K | **149K**: Bix, the enemies and the bosses |

- **Loading:** 409K is read from disk, once. After that there's no disk access: every level is already in memory.

## Controls
- **Run:** O / P, or ← →
- **Jump:** SPACE or M (hold for higher)
- **Dig in:** A or ↓, standing on earth
- **Tunnel:** O P Q A, or the arrows
- **Burst out:** hold SPACE underground
- **Music on/off:** S
- **Give up:** ESC
- **Joystick:** works too (fire jumps, down digs)
- **Title screen:** M mono · C colour · SPACE start
