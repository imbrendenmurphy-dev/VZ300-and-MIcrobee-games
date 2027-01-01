# REDBACK : HX-1
### A gun for hire, a prototype and eleven flights, for the Dick Smith VZ300 and VZ200
*VIBED BY BPM 2026–27 · version 1.0 · tested on a real VZ300*

![REDBACK showcase](showcase/showcase.gif)

**The war ended. Vulcan Arms kept building.**

An army that needs no soldiers, and takes no orders. Today it took the coast, and the real army would not go in. So they hired someone who would: **Redback**. Flag, none. Price, high. Half now, half when it is done.

You fly the **HX-1**, the only one of its kind, over a desert coast, a jungle, a drowned city and the foundry where the machines are made. Smash the radars, stop the convoy, lift people off the rooftops, and watch your shadow: it's the only thing that tells you how high you are.

It's a big isometric helicopter game on a 3.5 MHz computer with four colours, and the ground under you is streamed off an SD card, a whole screen of it for every picture.

| | |
|---|---|
| ![Low over the sea, with spray under the rotor](showcase/game_02_over_the_water.png) | ![Two trucks go up in the convoy](showcase/game_10_the_convoy.png) |
| ![Rooftops of the drowned city](showcase/game_18_rooftops.png) | ![The Strait](showcase/game_16_the_strait.png) |
| ![Under the girders of the Trench](showcase/game_23_the_overhang.png) | ![The Iron General](showcase/game_27_the_iron_general.png) |

## Eleven flights
| | | |
|---|---|---|
| 1 | **Red Coast** | Three radars watch the coast. Smash them and you get paid |
| 2 | **Black Wells** | Five riggers are hiding in the oil field. The company pays by the head |
| 3 | **The Canyon** | A flying stage: guns all the way to the top, and keep off the walls |
| 4 | **The Convoy** | Six trucks of warheads on the jungle roads |
| 5 | **The Temple** | Three drone bunkers, and a survey team still out there |
| 6 | **The Strait** | A flying stage: cross it low, below the cliffs |
| 7 | **Rooftops** | Six people live on the roofs of a drowned city |
| 8 | **Dead Air** | Five masts carry their orders. Drop them |
| 9 | **The Trench** | A flying stage: a ditch full of guns runs round the foundry |
| 10 | **The Foundry** | Break five cores, and save two engineers |
| 11 | **Iron General** | One machine commands them all |

## Features
- **Two open worlds and three flying stages,** each one big painting you can fly anywhere in
- **Height that matters.** Your shadow climbs walls and lies on roofs. Cliffs, towers and girders hit back
- **Gun and rockets,** with sparks, smoke, flying debris and burning wrecks
- **Hover to lift people,** land to refuel, rearm and mend
- **The HX-1 goes down properly:** the tail breaks off, it spins tighter and tighter, and it burns, or makes a splash
- **Spray under the rotor** when you fly low over water
- **Tanks, guns, boats, trucks and drones,** and a commander who calls for help
- **A map** with three views: the whole world, the targets one by one, and a look at the ground itself
- **Two ways to steer:** turn the nose, or push the way you want to go
- **Easy, Normal and Hard.** On Hard they aim ahead of you
- **Films with streamed music:** the opening, how it began, a job done, and the scenes between the worlds. Every flight has its own briefing
- **Sound from the speaker, the cassette socket or both,** with real music to choose by, and a helicopter that sounds like one
- **Remembers your furthest flight and your settings** on the SD card
- **Joystick or keyboard**

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 or VZ200 (VTech Laser 310, 210), Z80A at about 3.55 MHz, PAL |
| Required | BennVenn SD loader with 128K SRAM. A joystick is optional |
| Display | Standard MC6847, 128 × 64 bitmap, 4 colours, both colour sets. No hardware mods |
| Speed in flight | Up to 25 pictures a second. 21 on average, measured over 88 whole flights in the emulator |
| The ground | Five paintings: 2,048 × 1,024 dots, 1,408 × 1,024, and three of 224 × 2,048. Cut up for streaming they take 247 MB |
| One picture | 2 KB of ground read off the card, then everything that moves is drawn on it |
| The HX-1 | 32 headings in 7 attitudes, and 16 more pictures without its tail |
| Films with music | 98 seconds in five films, full screen, 25 pictures a second |
| Film sound | 31,000 steps a second, played by the same loop that streams the picture. Each film is on the card twice: once mixed for the speaker, once for the cassette socket |
| Snow | None in the emulator's count: the game leaves video RAM alone while the picture is being drawn |
| SD card | The game reads the card itself with multi-block reads |
| Memory | 64 KB of RAM, including video RAM |
| Code | 100% Z80 assembly, about 7,800 lines, plus about 2,000 long lines of Python that paint, film and score the game |
| Files | `REDBACK.VZ` (501 bytes, the starter) and `REDBACK.DAT` (268 MB, everything else). The download is 71 MB |
| Testing | Robot pilots of six skills, from a clumsy novice to an expert, flew hundreds of flights. Another robot did nothing but try to break it |

## How it works
**The world never goes into memory. Only the piece you can see does.**

### The ribbon trick
An SD card is fast when you read one long run and slow when you hop about. A screen cut out of a big painting is nothing but hops: a little from every row.

So the painting isn't stored as a painting. It's cut into **ribbons 128 dots wide, exactly one screen, and there is a ribbon for every single dot across.** Ribbon 500 and ribbon 501 are nearly the same picture, one dot apart. Each ribbon runs from the top of the world to the bottom, so any view is one place in one ribbon:

- **across** chooses the ribbon
- **down** chooses how far along it
- the whole view is then **four sectors in a row: one read, always the same time**, wherever you are

Each ribbon is on the card twice, starting eight rows apart, so that four sectors are always enough. That's how a 2,048 × 1,024 painting, half a megabyte of dots, becomes 126 MB. It wastes the card to save the Z80, and an SD card has plenty to waste.

It also means smooth scrolling costs nothing. The Z80 never shifts the ground sideways: somebody already did, for every position, before you started.

### One picture, start to finish
1. Work out where everybody is now, and where the camera looks
2. Read 64 rows of ground, 2 KB, from the card into a buffer
3. Draw on it: wrecks, tanks, people, the shadow, shots, sparks, the HX-1
4. Wait for field sync, then copy 56 rows to video RAM before the beam starts to draw. The panel takes the last 8
5. If a picture is late, the last one simply stays up for another field

The copying and card reading routines are written by the game itself when it starts, unrolled so that no time is spent counting. The HX-1 has its own drawing code for each width it comes in.

### How a flat painting has height
Next to every painting is a second, hidden one that says how high each place is. The game keeps a squeezed version of it in 4 KB: one tile for every 32 × 32 dots, out of 256 different tiles. It looks up the height under you for the shadow, and the height in front of you for the crash.

### Films and flight take turns
A film needs the whole machine. Its player loads over the game's drawings, and then one loop, timed to the cycle, does two jobs at once: it takes the picture off the card and moves the speaker about 31,000 times a second. When the film ends, the game's drawings come back off the card, and you're in the air a moment later.

The VZ's speaker has only three positions. Mixing music smoothly and rounding it to three makes a hiss as loud as the tune. So the music is written as **two pulse voices that add up exactly to the three levels,** with the loudness set by the width of the pulses. The cassette socket has only two levels and gets a mix of its own, which is silent when the music is.

### What the little starter does
`REDBACK.VZ` is 501 bytes, so that it fits in one sector of the card. It asks VZDOS for `REDBACK.DAT`, reads the start-up program from the front of it, checks it and runs it. That finds every piece of the file on the card once, and from then on a place in the world turns straight into a sector number. VZDOS isn't needed again.

### What is in REDBACK.DAT
| What | MB |
|---|---|
| The five worlds, cut into ribbons | 247 |
| The films with music, in two sound mixes | 18 |
| The briefings, the ending and the flight maps | 3 |
| Everything else: all the code, drawings, missions, heights and your progress | 0.1 |

## RAM used
| Where | What | Bytes |
|---|---|---|
| `$4000`–`$65FF` | The game | 9,728 |
| `$6600`–`$67FF` | The HX-1, being moved to its exact dot | 512 |
| `$7000`–`$77FF` | Video RAM | 2,048 |
| `$7800`–`$7FFF` | Shots, sparks, explosions, everybody in the flight, variables and the stack | 2,048 |
| `$8000`–`$97FF` | Code the game writes for itself: the picture copier and the card reader. The options and pause pages borrow this space | 6,144 |
| `$9800`–`$9FFF` | The picture being made | 2,048 |
| `$A000`–`$AFFF` | Tables | 4,096 |
| `$B000`–`$B7FF` | This flight: who stands where, and what is said | 2,048 |
| `$B800`–`$FFFF` | Drawings, the map, the sparks, where the file lies on the card, and the crash | 18,432 |
| `$B800`–`$FFFF`, second bank | The HX-1 from every side, the heights of this world, and the HX-1 without its tail | 18,432 |

A film's player takes over most of the upper half while it runs.

## Play it
Unpack [release/REDBACK-sd.zip](release/REDBACK-sd.zip), copy **REDBACK.VZ** and **REDBACK.DAT** into one folder on the SD card and run REDBACK.VZ. If it says COPY IT AGAIN, the card is too scattered: a freshly formatted one will do.

| | Keys | Joystick 1 |
|---|---|---|
| Turn | **M** **,** | left, right |
| Forward, back | **Q** **A** | up, down |
| Gun | **SPACE** or **RETURN** | fire |
| Rocket | **S** | button 2 |
| Map | **V** | in the pause |
| Pause | **P** | |
| Rotor sound | **T** | |
| On the map of the flights: setup, intro | **O**, **I** | button 2: setup |

**Take off** by pushing forward. **Land** by hovering over the **H** and letting go: that mends, refuels and rearms. **Lift people** by hovering with your shadow on them. Drums are fuel, red crates are rockets, and the arrow on the panel shows the way.

**Updating?** Your progress lives inside REDBACK.DAT, so a new copy starts afresh.

**Real hardware:** version 1.0 has been tested on a real VZ300. It runs as a VZ200 in the emulator too, but no real VZ200 has tried it yet.

**With sound on BOTH,** the films play on the speaker only.

**Photosensitivity:** explosions flash, and the opening film cuts to a bright magenta scene and back.

*An original game, with its own worlds, cast, story and music. The pictures were captured in the VZonPC emulator, with a robot pilot flying. The game drew everything you see.*

## All the pictures
**Attract sequence**

![](showcase/attract_sheet.png)

**Gameplay** (late places are in here: a spoiler, if you like)

![](showcase/game_sheet.png)

**Films**

![](showcase/film_sheet.png)

**Maps and menus**

![](showcase/menu_sheet.png)

**Upright panels, for posting:** [attract](showcase/panel_1_attract.png) · [films](showcase/panel_2_films.png) · [Red Coast](showcase/panel_3_red_coast.png) · [jungle](showcase/panel_4_jungle.png) · [drowned city](showcase/panel_5_drowned_city.png) · [foundry](showcase/panel_6_foundry.png)

**Video:** [the whole attract sequence, the story, the first briefing and the take-off](video/REDBACK-HX1.mp4)
