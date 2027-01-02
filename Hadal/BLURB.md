# HADAL
### Six miles down. A side-scrolling shoot-'em-up for the Dick Smith VZ300 and VZ200
*VIBED BY BPM 2026–2027 · version 0.24*

![HADAL showcase](showcase/showcase.gif)

**The sea is six miles deep. Nobody has seen the floor.**

Every harbour had its lights. Then came a night without. They did not burn down, they went down, and something keeps them. One lamp is left. So they built it a boat.

You are in the boat.

HADAL is a shoot-'em-up where the scenery is a film. All six miles of it, every drowned arch, rolling hull and turning cog, are streamed off the SD card 25 pictures a second and scroll past in one piece, from the surface to the bottom, with no cuts and no loading. Everything you fight is drawn live on top. It runs on a 3.5 MHz computer with four colours and a beeper.

| The Drowned Quarter | The Iron Grave |
|---|---|
| ![The last train](showcase/game_02_the_last_train.png) | ![The dry dock](showcase/game_13_the_dry_dock.png) |
| **The Chimneys** | **The Glass Forest** |
| ![The fire](showcase/game_17_the_fire.png) | ![Their light burns](showcase/game_21_their_light_burns.png) |
| **The Works** | **Hadal** |
| ![The saws](showcase/game_27_the_saws.png) | ![The wall of eyes](showcase/game_32_the_walls_look_back.png) |

## Features
- **Six miles, each a country of its own,** two and a half to three and a half minutes long, and about 18 minutes from the surface to the bottom
- **Two screens high.** Every flight has an upstairs and a downstairs, and the view follows you
- **Ways that part.** A ledge of rock slides in and splits the sea: the nave or the aqueduct, the gallery or the fire. Each mile has a fork, and nothing jumps when you take it
- **Six bosses that change shape.** They fill half the screen, and they light up when you find the right spot
- **25 kinds of enemy,** and most of them shoot
- **Get swallowed.** Fly through it. Leave by the other end
- **Flying in the dark,** where only your sonar shows the walls
- **Scenery that moves,** and doesn't care about you: trains, bells, screws, mines on chains, cranes, lava, steam, hammers, saws, and jellyfish as tall as your screen
- **Six lost lanterns** to find, one a mile. Listen for a ship's bell. And there is more down there than can be seen
- **Six things to pick up:** a better gun, hull, sonar, a helper that follows you, a bubble, rapid fire
- **Calm or Deep:** two ways to play
- **The sea instead of a tune.** In play you hear whales, chains, bubbles, ice, engines and a heart, and every kind of creature has its own voice
- **An attract sequence nearly six minutes long,** with a funk tune for three voices, hi-hats, drips and bubbles, straight off the card
- **Kind to you:** out of subs? Carry on from the same mile, as often as you like. Start from any mile you've reached
- **Sound from the speaker, the cassette socket or both,** with a test screen for each
- **The log** keeps your scores, your deepest mile and your lanterns on the card. **Joystick or keyboard**

| | |
|---|---|
| ![The lantern](showcase/game_07_the_lantern.png) | ![The hermit](showcase/game_14_the_hermit.png) |
| ![The worm](showcase/game_19_the_worm.png) | ![The prism](showcase/game_22_the_prism.png) |
| ![The engine](showcase/game_28_the_engine.png) | ![The one below](showcase/game_33_the_one_below.png) |

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 or VZ200 (VTech Laser 310, 210), Z80A at about 3.55 MHz, PAL |
| Required | BennVenn SD loader with 128K SRAM. A joystick is optional |
| Display | Standard MC6847, 128 × 64 bitmap, 4 colours, both colour sets. The play area is 128 × 56, the panel takes the rest. No hardware mods |
| Speed | Made for 25 pictures a second. In test flights with a pilot shooting all the way, 91 to 96% of them were on time |
| The film | 42,156 pictures, without counting the bosses' second looks. 22,224 of them are the flights, and those are 128 × 112, two screens high |
| Streaming | 2 KB a picture, about 50 KB a second, and a little more while the view moves up or down |
| Scrolling | One dot a picture, over the whole screen |
| Drawn live | Your sub and its helper, all enemies, shots, sparks, pick-ups, bubbles, explosions, sonar |
| Enemy drawings | None are kept in memory. Each picture brings the ones it needs |
| Bosses | Six, with 14 shapes between them, each filmed twice: as it is, and lit up by a hit |
| Films with sound | 16.7 full-screen pictures a second, and 17,129 speaker levels a second from the same loop |
| Film music | Three voices that always fit the speaker's levels, with kick, snare, hi-hats, drips and bubbles |
| Sound in play | The speaker is set about 6,900 times a second, whatever else is going on: the sea, creatures, and a gun you can feel |
| SD card | The game reads the card itself with multi-block reads, FAT16 or FAT32 |
| Saving | Two sectors of the game's own file, written by turns in case the power goes. Nothing else on the card is ever written |
| RAM used | 46 KB, including video RAM |
| Code | 100% Z80 assembly, about 8,600 lines, plus about 4,100 long lines of Python that paint, film and score the game |
| Files | `HADAL.VZ` (493 bytes, the starter) and `HADAL.DAT` (162 MB, everything else). The download is 29 MB |

## How it works
**The VZ can't draw this.** Moving a full screen of detailed scenery takes nearly all the time it has. So it doesn't draw it. It plays it, and plays a game on top.

### The strip
1. The whole game is **one strip of film.** A program on a PC paints every mile, a dot further along in each picture, and writes the pictures on the card one after the other
2. Each picture is exactly **2 KB:** 1,792 bytes to look at, and 256 that say what the picture *means*. What is solid. Who appears, and who fires. Where a boss can be hurt. What the sea sounds like in those 40 thousandths of a second. And the drawings of the enemies, in the pose they'll need
3. So **the film is the program.** A picture can also say "go on at picture 20,000", and that's all that loops, forks, darkness and the next mile are made of
4. The next picture is asked for **before this one is shown,** and pictures are made two ahead, so a slow moment on the card or a crowded fight usually passes without a hitch

### Two screens high
Every flight picture is twice as tall as the screen, and lies on the card as an upper and a lower half. When the view stands still, what you see is four sectors in a row. While it moves it's five. That's why you can have twice the sea for hardly any more time.

### Where the way parts
At a fork both ways are in the picture, one above the ledge and one below. The card holds two films that begin with the same pictures. Once you're above or below the rock, the game quietly goes on with the one you chose, and the other way slides out of sight. There is no cut, because the two are still the same picture when it happens.

### Everything that bites
The sub, the enemies and the shots are drawn on top in a second buffer, and the finished picture goes to the screen while the TV beam is out of the way. Before a mile is allowed on to the card, a program tries every formation at every height until it fits the rock, and another checks that both ways through are open.

### Swallowed
In mile one something big opens its mouth. For the next half minute the walls are soft. Then you see it from the outside again, and your sub isn't drawn at all until it comes flying out, because for a moment the film's opening is put back over you, dot for dot.

### The sound
The VZ has no sound chip, only a speaker that the Z80 pushes in and out by hand. Two things happen here:

- **In the films,** 1,024 times in each picture, the player sets the speaker. Two pulses of different length give four even steps, and the music is written so that bass, tune and harmony always add up to one of them. Nothing is rounded, so nothing hisses
- **In play,** a tiny piece of code that moves the speaker is built into everything: the card reader, the copy to the screen, every row of every sprite. So the sea goes on sounding while the game does all its work. The card tells it what to play

### What is in HADAL.DAT
| What | KB |
|---|---|
| The flights, two screens high | 88,896 |
| The bosses, both ways they can look, and what goes with them | 26,064 |
| Films without sound, for cards too slow for the rest | 25,000 |
| Films with sound: the attract sequence, the ending, the test screens, a light going home | 18,270 |
| Start-up program, engine, game, sound tables and the log | 58 |

There are no files inside, only sector numbers that the build gave to the code. At the start the game follows the card's FAT once to learn where every piece lies, and never looks up a file again.

## RAM used
46 KB, including video RAM, and nearly full.

| Where | What | Bytes |
|---|---|---|
| `$4000`–`$5FFF` | The engine: card, speaker, showing a picture, sprites | 8,192 |
| `$6000`–`$67FF` | The picture from the card, and what came with it | 2,048 |
| `$7000`–`$77FF` | Video RAM | 2,048 |
| `$7800`–`$7FFF` | Variables and the stack | 2,048 |
| `$8000`–`$8FFF` | Generated code that copies a picture to the screen | 4,096 |
| `$9000`–`$CFFF` | The game, the sub and its helper | 16,384 |
| `$D000`–`$E0FF` | Two pictures being made, one ahead of the other. With a film, the speaker's tables | 4,352 |
| `$E100`–`$E7FF` | The tall picture, and waves of sound made ready | 1,792 |
| `$E800`–`$EFFF` | Generated code that reads the card, and a boss's ray | 2,048 |
| `$F000`–`$F7FF` | The creatures' voices, the lanterns, sprite tables, more waves | 2,048 |
| `$F800`–`$FFFF` | Where the file's pieces lie on the card | 2,048 |

VZDOS isn't needed once the game has started.

## Play it
Unpack `HADAL-sd.zip`, copy the **HADAL** folder to the SD card (HADAL.VZ and HADAL.DAT must stay side by side) and run HADAL.VZ. It's in [release](release/).

| | Keys | Joystick 1 |
|---|---|---|
| Steer | **Q A M ,** | stick |
| Fire (hold) | **SPACE** or **RETURN** | fire |
| Sonar | **S** | second button |
| Pause | **P** | |
| Sounds of the sea on, off | **T** | |
| At the title: Calm or Deep | **Q A** | stick |
| At the title: which mile | **M ,** | stick |
| At the title: where the sound goes | **T** | |

Red hurts. Hit them where it glows.

**Real hardware:** version 0.24 runs beautifully on a real VZ300. It runs as a VZ200 in the emulator too, but no real VZ200 has tried it yet.

**Photosensitivity:** quick changes between the colour sets, a fast rush of light in the opening film, and flashes when a boss is hit or falls.

*An original game with its own world, story and creatures. The pictures were captured in the VZonPC emulator, with a test pilot at the keys, and nobody has touched them up. The VZ drew everything you see.*

## All the pictures
**Attract sequence**

![](showcase/attract_sheet.png)

**Gameplay** (the later ones are a spoiler, if you like)

![](showcase/game_sheet.png)

**Panels for sharing,** 1080 × 1350

| | | |
|---|---|---|
| ![](showcase/panel_1_attract.png) | ![](showcase/panel_2_story.png) | ![](showcase/panel_3_drowned.png) |
| ![](showcase/panel_4_iron.png) | ![](showcase/panel_5_fire_and_glass.png) | ![](showcase/panel_6_works.png) |
| ![](showcase/panel_7_below.png) | ![](showcase/panel_8_bosses.png) | |
