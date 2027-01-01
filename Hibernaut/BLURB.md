# HIBERNAUT
### A frozen worldship to explore, thaw and survive, for the Dick Smith VZ300 and VZ200
*VIBED BY BPM 2026 · version 1.11*

![HIBERNAUT showcase](showcase/showcase.gif)

**Nine hundred years ago an ark went to sleep. Ten thousand people lie in the ice. Twelve, wake up.**

When something is wrong aboard the *Long Winter*, she wakes a warden. She has woken eleven. None came back. You are number twelve, the hearths are out, and there are already footprints in the frost.

They fit you.

Run, jump, climb and shoot through eight huge regions of a hollow ship. Find a region's hearth and shoot until it catches, and everything changes at once: glass trees break into leaf, a frozen sea becomes a sea, vines grow where there was no way up. And whatever you walked past in the ice is no longer in the ice.

It's the big, lonely, wander-anywhere kind of game the VZ never had, on a 3.5 MHz computer with four colours and a beeper.

| Cold | Thawed |
|---|---|
| ![The Orchard, cold](showcase/game_07_the_orchard_cold.png) | ![The Orchard, thawed](showcase/game_08_the_orchard_warm.png) |
| ![The Foundry's hearth, out](showcase/game_17_the_foundry_cold.png) | ![The Foundry's hearth, lit](showcase/game_18_the_foundry_warm.png) |
| ![The Shoal, in the ice](showcase/game_14_the_shoal_in_the_ice.png) | ![The Shoal, awake](showcase/guardian_03_the_shoal.png) |

## The ark
| | Cold | Thawed |
|---|---|---|
| **The Stacks** | Cliffs of cargo, icicles that fall when you shoot | Flooded floors, vines to climb |
| **The Orchard** | Trees of glass | A hungry jungle |
| **The Well** | A sea, frozen to the bottom | A real sea, with currents |
| **The Foundry** | Silent wheels, rings over a river of slag | It all turns again |
| **The Choir** | Pipes as tall as towers | They wake, and so does what lives there |
| **The Sleepers** | Ten thousand cradles | Nobody wakes. Not yet |
| **The Hull** | Outside. Stars, and very long jumps | Always cold |
| **The Heart** | The last hearth | One minute to get back to the bridge |

## Features
- **Every region painted twice,** cold and thawed, with its own ways through, creatures and tune for each
- **Ten powers,** taken from those who came before you and got exactly that far: curl, arc, lamp, picks, fins, line, kiln coat, second wind, breaker and damper
- **The line:** look up at a ring, throw the chain and go, from ring to ring over the slag
- **Your order, not ours.** Light the hearths in different orders. Later you can freeze a region again and use its old ways. A program has worked through every order, and you can never get stuck
- **Six guardians that fill the screen.** You see each one asleep first. Shoot where it's red. Or don't shoot: dodge everything it does, and see if it calms down. The ship remembers which you chose
- **Bounce** off the creatures' backs and leave them seeing stars
- **Water that moves:** waves, drifting ripples, currents, and rings round you as you swim
- **A map that draws itself,** the whole ark on one page, and travel between the cradles you've rested in
- **12 is alive:** breathes, looks back, stretches, dozes off, swims flat out, lands in a crouch, and warms both hands at a burning hearth
- **22 heat cells, 8 logs and three endings.** The last one has to be earned
- **Films with music** streamed off the card: the opening, a title with the ark flying by, the story and how to play
- **Sound from the speaker, the cassette socket or both,** with a test screen for each
- **Saves to the SD card** whenever you rest. **Joystick or keyboard**

| | |
|---|---|
| ![The line](showcase/game_16_the_line.png) | ![The Orchard awake](showcase/game_10_the_orchard_awake.png) |
| ![Old Mother](showcase/guardian_01_old_mother.png) | ![The Smelt](showcase/guardian_04_the_smelt.png) |
| ![Outside, and a world very near](showcase/game_26_a_world_very_near.png) | ![What 12 carries](showcase/game_31_what_12_carries.png) |

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 or VZ200 (VTech Laser 310, 210), Z80A at about 3.55 MHz, PAL |
| Required | BennVenn SD loader with 128K SRAM. A joystick is optional |
| Display | Standard MC6847, 128 × 64 bitmap, 4 colours, both colour sets. No hardware mods |
| Speed | Made for 25 pictures a second. In play about 9 in 10 are on time; most of the rest take one TV field longer |
| The ark | 8 regions of 1,024 × 384 dots, each painted cold and thawed: 768 screens, scrolling in every direction. No loading screens, only a blink at the doors between regions |
| Streaming | The land comes off the card in pieces of 64 × 32 dots, 1 KB each, as you move. Guardians come at 2 KB a picture, about 50 KB a second, films at about 90 KB a second |
| Creatures | 279 of them, drawn live, as are 12, the shots, the chain and the water |
| Guardians | 3,486 full-screen pictures, each with its own hit boxes |
| Films | 3½ minutes at 25 pictures a second, with a colour set for every row, so both of the VZ's palettes can be on screen at once |
| Film sound | 31,000 speaker levels a second, played by the same loop that streams the picture: three voices and drums. A separate track for the cassette socket, which has only two levels |
| Music in play | 22 tunes of plucked notes and drums, a cold one and a thawed one for most regions |
| SD card | The game reads the card itself with multi-block reads, FAT16 or FAT32 |
| Saving | Two copies inside the game's own data file, in case the power goes while it writes. The card's directory and FAT are never written |
| Code | 100% Z80 assembly, about 11,700 lines, plus about 3,300 long lines of Python and some C# that paint, film and score the game |
| Files | `HIBERNAU.VZ` (502 bytes, the starter) and `HIBERNAU.DAT` (38 MB, everything else). The download is 6 MB |
| Testing | A test player finishes the quest and beats all six guardians with keys alone. Others (on version 1.8), who knew only what they'd seen on the screen, needed about 2 hours if good, 2½ if average and 4 to 6 as beginners; one beginner in five didn't make it in six |

## How it works
**The ark never fits in memory, and never tries to.** 768 screens are about 3 MB of pictures, and the VZ holds a few of them at a time. The trick is to be reading the next bit before you get there.

### Running through the ark
1. In the second bank of the loader's RAM are two **canvases** of 256 × 128 dots: the land around you, twice, the second copy two dots further along. One byte holds four dots, so with both the view can move in steps of two dots without shifting anything
2. The canvases are **rings.** When you run right, a new piece of land comes off the card into the place of the one you've left behind. Nothing already there is ever moved
3. The reading **leans ahead** the way you're going, one piece a picture at most. That sets the speed limits: 12 falls just slower than the card can paint the ground
4. Each picture, the part you can see is copied to a buffer, and water, creatures, shots and 12 are drawn on top. The whole thing then goes to the screen while the TV beam is out of the way

### The thaw
Each region is on the card twice, in the same shape with different pictures: cold in buff, cyan, magenta and orange, warm in green, yellow, blue and red, the VZ's two colour sets. Lighting a hearth changes one bit in your saved game. From then on every piece is read from the other painting, with its own solid ground, water, vines and creatures. Broken walls are a short list of pieces that have a second version.

### The guardians
No sprite that size would draw in time on a Z80, so they aren't sprites. A guardian is **film that plays back what you do to it.** Each of its moves is a clip, and the game picks the next. Every 2 KB picture brings along where it can hurt you and where you can hurt it, and which bytes should glow when you hit it. 12, the shots and the bursts are drawn over it live.

### The films
Each picture is 3,584 bytes, dots and sound mixed together in the order they're needed. One loop, timed to the single clock tick, takes bytes off the card, puts dots on the screen, flips the colour set and moves the speaker 31,000 times a second. There's no time to decide anything, so the card holds **two soundtracks** and the loop comes in **three versions**, alike but for one instruction: speaker, cassette or both.

### The sound
The VZ has no sound chip, only a speaker that the Z80 pushes in and out by hand. In the films every voice is a row of pulses, its loudness set by their width, written so that the sum nearly always fits the speaker's three positions exactly. That's why it sings instead of hissing. In play there's only a sliver of time left after each picture, and a note of up to 14 thousandths of a second is plucked in it.

### Who 12 is
12 is stored facing right only. Turning left is done in memory with a table, and the last four turned drawings are kept. That made room for the swimming, the crouch and the warm hands. There are 11 bytes left in the engine.

### What is in HIBERNAU.DAT
| What | KB |
|---|---|
| Start-up program, engine, game, and the parts that take turns: fights, title, maps | 36 |
| The saved game, maps, places, words and drawings | 228 |
| What is solid | 206 |
| 22 tunes and their player | 12 |
| Guardians, film without sound for slow cards, and the item pages | 9,840 |
| The ark, cold and thawed | 3,154 |
| The films with sound | 24,008 |

There are no files inside, only sector numbers the build gave to the code. At the start the game follows the card's FAT once to learn where every piece lies, and never looks up a file again.

## RAM used
62 KB, including video RAM.

| Where | What | Bytes |
|---|---|---|
| `$4000`–`$5FFF` | The engine: streaming, drawing, card, sound | 8,192 |
| `$6000`–`$67FF` | The picture being made | 2,048 |
| `$7000`–`$77FF` | Video RAM | 2,048 |
| `$7800`–`$7FFF` | The tune and its player, variables, the card reader's generated code and the stack | 2,048 |
| `$8000`–`$8FFF` | Generated code that copies the view | 4,096 |
| `$9000`–`$B7FF` | The game | 10,240 |
| `$B800`–`$DFFF` | This region's drawings, and 12 | 10,240 |
| `$E000`–`$F7FF` | What is solid, and everybody who lives here. Or a fight, the title or the map, which load over it | 6,144 |
| `$F800`–`$FFFF` | Where the file's pieces lie on the card | 2,048 |
| `$C000`–`$FFFF`, second bank | The two canvases | 16,384 |

VZDOS isn't needed once the game has started.

## Play it
Unpack [release/HIBERNAUT-sd.zip](release/HIBERNAUT-sd.zip), copy the **HIBERNAU** folder (both files, side by side) to the SD card and run HIBERNAU.VZ.

| | Keys | Joystick 1 |
|---|---|---|
| Run | **M** and **,** | left, right |
| Aim up, climb, stand up | **Q** | up |
| Aim down, curl up | **A** | down |
| Jump, swim | **SPACE** | second button |
| Fire | **S** | fire |
| Map; then **S** travel, **Q** the whole ark, **A** what you carry | **W** | |
| Tune on, off; at the title, where the sound goes | **T** | down, at the title |

**Updating?** The saved game lives inside HIBERNAU.DAT, so a new copy starts afresh.

**Real hardware:** version 1.11 has been played on a real VZ300. It runs as a VZ200 in the emulator too, but no real VZ200 has tried it yet.

**Photosensitivity:** the films have quick cuts between colour sets and some flashes, guardians glow when hit, and the whole picture can flip colour for a moment in play.

*An original game with its own ship, story and creatures. The pictures were captured in the VZonPC emulator, with the test player at the keys. The game drew everything you see.*

## All the pictures
**Attract sequence**

![](showcase/attract_sheet.png)

**Gameplay** (late places are in here: a spoiler, if you like)

![](showcase/game_sheet.png)

**The guardians**

![](showcase/guardian_sheet.png)

**Panels for sharing,** 1080 × 1350

| | | |
|---|---|---|
| ![](showcase/panel_1_attract.png) | ![](showcase/panel_2_story.png) | ![](showcase/panel_3_frozen.png) |
| ![](showcase/panel_4_thaw.png) | ![](showcase/panel_5_awake.png) | ![](showcase/panel_6_powers.png) |
| ![](showcase/panel_7_guardians.png) | | |
