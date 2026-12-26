# PLUMMET
### A marble, a very long way down, for the Dick Smith VZ300
*VIBED BY BPM 2026 · version 1.0*

![PLUMMET showcase](showcase/showcase.gif)

**One marble. Six courses. Mind the beetles.**

You're a marble. Gravity is on your side, which is the whole problem. Roll down ramps and round bowls, ride the belts, wade through goo, cross panes of glass that aren't always there, and get into the pipe before the clock runs out. Then the camera dives in after you, races you through the dark and spits you out at the top of something worse.

The solid world turns, swings and swoops around you 25 times a second, close enough to watch the marble roll and its shadow slide along underneath, then drawing right back when there's a big drop to line up. On a machine with a 3.5 MHz processor and four colours.

| | |
|---|---|
| ![A beetle on The Steps](showcase/game_03_beetle.png) | ![Goo in The Mill](showcase/game_07_the_mill_goo.png) |
| ![The bowl in The Swell](showcase/game_11_the_bowl.png) | ![Glass in the Glasshouse](showcase/game_14_glass.png) |
| ![Bouncers in Upside Down](showcase/game_17_bouncers.png) | ![The last bowl of The Long Drop](showcase/game_22_the_last_bowl.png) |

## The six courses
| | | What's waiting |
|---|---|---|
| **1 The Steps** | Two minutes and a gentle start | Ramps, pistons, sinking floors, beetles |
| **2 The Mill** | Everything moves | Belts, flails, lifts, gates and goo |
| **3 The Swell** | Nothing is flat | Half-pipes, bowls, water, a floor that rolls in waves, a jump |
| **4 Glasshouse** | The VZ's other four colours | Ice, domes, and panes that come and go |
| **5 Upside Down** | Gravity has other ideas | Slopes pull you up, domes hold you, bowls throw you |
| **6 The Long Drop** | Night, and a lot of it | Huge falls that only goo or water will catch |

## Features
- **Six courses in 18 sections,** each with its own floors, tricks and trouble
- **A camera with a nose for drama:** it closes in where the work is delicate, swings round as you go, and draws back for the ramps and leaps
- **Ride every pipe:** straight from the course into the tube and out into the next one, without a cut
- **A marble that rolls,** casts a shadow, passes behind blocks, and goes *chink* when it lands
- **Real curves:** half-pipes to swing through, bowls to circle, domes to slide off
- **Twelve kinds of floor and machine,** and KNOW YOUR FLOORS, a film that shows you each one
- **Beetles.** They shove
- **HURRY UP!** at 20 seconds, and again at 10
- **Falling off** costs a few seconds, not the game: you're back at the last safe floor
- **Five best times for every course,** saved to the SD card with how far you've got. Start at any course you've reached
- **Attract sequence:** the title, the film about the floors, and a demonstration of all six courses in turn
- **Joystick or keyboard,** and two ways to steer: up is up the screen, or turned an eighth to follow the slope

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 (VTech Laser 310), Z80A at 3.55 MHz, PAL. Also tested as a VZ200 in the emulator |
| Required | BennVenn SD loader with 128K SRAM. A joystick is optional |
| Display | Standard MC6847, 128 × 64 bitmap, 4 colours, both colour sets. No hardware mods |
| Speed | 25 pictures a second. In the demonstrations of all six courses, at least 99.7% of the pictures were on time (96% or better with the flashing PRESS FIRE on top) |
| The world | 82,574 ray-traced pictures of 2 KB, from 6,074 places along the camera's rail. Where machinery is in view, each place was filmed 16 times over, once for every moment of its cycle |
| How it plays | It isn't a film. The marble's position picks the picture: roll forward and the camera goes forward, roll back and it goes back. Each one is found on the card and read as it's needed, about 50 KB a second |
| Drawn live | The marble (rolling, and hidden behind whatever stands in front of it), its shadow, splashes and bubbles, the panel and the messages |
| The camera | Zooms from 0.84 to 1.8 times and swings up to about 76 degrees in one section. Every picture carries its own lens: how large the marble is, where it goes, and how its shadow falls on that floor |
| Close up | The big marble is stamped down four dots at a time from 16 ready-shifted copies |
| Movement | 100 steps a second. Slopes, belts, grip, bounce, walls, moving floors, and curves looked up from tables |
| The pipes | 18 rides, 7,272 pictures. Each starts and ends on exactly the picture the game is showing, and brings the next section's tables along with it |
| Films | The title (23 seconds) and KNOW YOUR FLOORS (50 seconds), 25 pictures a second, with the sound played by the same loop |
| Film sound | Three speaker levels at about 31 kHz. The music and effects are written for three levels, so nothing is rounded: the chinks stay clean |
| SD card | The game reads the card itself with multi-block reads. FAT16 or FAT32 |
| Saving | Best times and progress, written inside the game's own data file. The card's directory and FAT are never written |
| Loading | About 4 seconds to the title in the emulator. No loading screens after that: the pipes hide it |
| Code | 100% Z80 assembly, about 6,400 lines, plus about 1,800 lines of Python that build, ray trace, film and play the game |
| Files | `PLUMMET.VZ` (501 bytes, the starter) and `PLUMMET.DAT` (195.5 MB, everything else). The download is 17.7 MB |
| Testing | A robot player rolls every section on the real program, plus random play, broken-up cards, FAT16, slow cards, failed saves and missing joystick interfaces, all in VZonPC |

## RAM used
46 KB, including video RAM.

| Where | What | Bytes |
|---|---|---|
| `$4000`–`$67FF`, bank 1 | The game | 10,240 |
| `$7000`–`$77FF` | Video RAM | 2,048 |
| `$7800`–`$7FFF` | Variables and stack | 2,048 |
| `$8000`–`$97FF` | Generated code: the unrolled card reader and screen copier | 6,144 |
| `$9800`–`$9FFF` | The next picture | 2,048 |
| `$A000`–`$E7FF` | This section's floors, curves, beetles and close-up marble | 18,432 |
| `$E800`–`$FFFF` | Where the file lies on the card, the second piece of the program, and the ready-shifted marble | 6,144 |

VZDOS isn't needed once the game has started. VZDOS's own bank at `$4000` is left alone.

## Play it
Unpack [release/PLUMMET-sd.zip](release/PLUMMET-sd.zip), copy **PLUMMET.VZ** and **PLUMMET.DAT** into one folder on the SD card and run PLUMMET.VZ.

| | |
|---|---|
| Joystick 1, or **Q A M ,** | Push the marble |
| Fire, **SPACE** or **RETURN** | Brake, and start |
| **C** | Change which way is up: SCREEN or SLOPE |
| **R** | Start again from the top |
| **S** | Sound on or off |

Roll into the dark mouth of the pipe at the end of each section. Red things are trouble.

**Updating?** Best times and progress live inside PLUMMET.DAT, so a new copy starts them afresh.

**Real hardware:** played on a real VZ300. The last changes (the closer camera, the marble's shadow and meaner obstacles) were tested in the emulator.

*The pictures were captured in VZonPC. The computer was playing, and the game drew everything you see. The time on the best-times picture was set up for the camera.*

## All the pictures
**Attract sequence**

![](showcase/attract_sheet.png)

**Gameplay**

![](showcase/game_sheet.png)
