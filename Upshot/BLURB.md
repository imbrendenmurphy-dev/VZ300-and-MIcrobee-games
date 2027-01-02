# UPSHOT
### Three pinball tables in 3D, seen from right behind the ball, for the Dick Smith VZ300 and VZ200
*VIBED BY BPM 2026–27 · version 1.0.1*

![UPSHOT showcase](showcase/showcase.gif)

**Pull the plunger. Hang on.**

The spring squeezes, the lamps climb, the ratchet clicks higher and higher. Let go, and you're not looking down at a pinball table any more. You're on it, chasing the ball up past the bumpers, round the loop and back down to the flippers, with the camera swinging to follow.

There's a mine to blast open. There's a red planet with half the gravity. There's a mountain in a blizzard, with a wind that won't leave your ball alone. All of it in true perspective, 25 pictures a second, on a 3.5 MHz computer with four colours and a beeper.

| The Mine | Red Planet | Blizzard |
|---|---|---|
| ![The Mine](showcase/attract_24_the_computer_plays.png) | ![Red Planet](showcase/game_12_mars_plunger.png) | ![Blizzard](showcase/game_22_bliz_plunger.png) |

## The tables
- **The Mine.** Knock out the three targets and the shaft opens. Get the ball down it and the dynamite goes up: 30 seconds with everything worth three times as much. Ride the cart before the dust settles and the jackpot is yours
- **Red Planet.** The ball floats, and two gravity wells drag it about. Hit the flying saucer three times off your flippers and the launch pad opens. Two craters are joined by a wormhole, and every third trip there's no gravity at all
- **Blizzard.** Break four blocks of ice, then hit the tower three times to bring the mountain down. Watch the arrows for the wind, mind the whirlwind, and take the loop to warm everything up

## Features
- **A real 3D view that follows the ball,** close enough to see its stripe turn, tilting and swinging with the table, and pulling back to show you the lot before each shot
- **A plunger you can feel:** squeeze the spring, listen to the ratchet, let go when you dare
- **Bump the table.** A tap nudges the ball, holding on gives it a shove. Overdo it and it's a TILT
- **Films when the ball is caught:** down the shaft to the dynamite, through the wormhole, up the whirlwind
- **Jackpots** that finish a table with a bang, then start it again with everything worth more
- **Everything you hear, you can see:** rings off a bumper, splinters off a target, dots streaming into a gravity well
- **Different sounds for every table,** down to the plunger's clicks
- **Music in the show and the jackpots,** up to three voices at once, straight off the SD card
- **Kickbacks, a ball saver, extra flippers** and a post that saves one ball down the middle
- **An attract show:** title, a tour of each table, how to play, the best scores, and a game played by the computer
- **The five best scores of each table,** with your initials, kept on the SD card
- **Sound from the speaker, the cassette socket or both**
- **Joystick or keyboard**

| | |
|---|---|
| ![Past the wheel and the bumpers](showcase/game_04_mine_wheel_and_bumpers.png) | ![Dynamite](showcase/game_09_mine_dynamite.png) |
| ![A gravity well has the ball](showcase/game_13_mars_wells.png) | ![Zero gravity](showcase/game_18_mars_zero_gravity.png) |
| ![The loop](showcase/game_24_bliz_loop.png) | ![The whirlwind](showcase/game_25_bliz_whirlwind.png) |

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 or VZ200 (VTech Laser 310, 210), Z80A at about 3.55 MHz, PAL |
| Required | BennVenn SD loader with 128K SRAM. A joystick is optional |
| Display | Standard MC6847, 128 × 64, 4 colours: 128 × 56 of table, and the score below. Both colour sets are used. No hardware mods |
| Speed | 25 pictures a second. In play, 92 to 95% of them are on time in the emulator. The rest stay a fiftieth of a second too long |
| The ball | Moved 100 times a second |
| The tables | 128,030 ready-made pictures, 2 KB each: 43,046 for the Mine, 42,553 for Red Planet and 42,278 for Blizzard, and 51 of the plunger for each. Ray traced on a PC |
| Streaming | One picture at a time, from anywhere in the file, 25 times a second: about 50 KB a second |
| Drawn live | The ball with its stripe and shadow, targets, ice, lamps, sparks, rings, wind, score and messages |
| Films with sound | The show, the jackpots, the name page and the sound pages: 2,912 pictures, nearly three minutes, 16.6 a second |
| Film sound | Up to three voices. The speaker is set 34,000 times a second, by the same loop that streams the pictures |
| Sound in play | Effects, 4,618 steps a second, made while the picture is read and drawn |
| SD card | The game reads the card itself, FAT16 or FAT32. Starting takes about 3 seconds, or 11 if the card has 4 KB clusters |
| Saving | The scores are written in two copies by turns, inside the game's own file. The card's directory and FAT are never written |
| Code | 100% Z80 assembly, about 8,800 lines, plus about 1,900 long lines of Python and 90 of C# that build the tables, films and sound |
| Files | `UPSHOT.VZ` (498 bytes, the starter) and `UPSHOT.DAT` (268 MB, everything else). The download is 43 MB |
| Testing | Test players of four skills played hundreds of whole games with the real keys, to find balls that stick and to set the difficulty |

## How it works
**The VZ can't draw a 3D pinball table. So it never does.** Every view you could ever see is already on the SD card, and the game only has to ask for the right one.

### The pictures
1. On a PC, each table is built as a landscape: walls, rails, bumpers, flippers. A small ray tracer stands at **every place the camera may go**, an eighth of a unit apart both ways (the ball is a little over one unit across), and draws what it sees in the VZ's four colours
2. Where the flippers can be seen, it draws that place again for **every way they can be:** up or down, left and right
3. Higher up the table, where the flippers are out of sight, it draws each place **three times over,** with the wheel, the belt, the wells and the snowflakes a little further on. That's why the scenery moves and costs the Z80 nothing
4. The camera's tilt, swing and closeness depend only on where it stands, so they don't need a single extra picture

### A picture, 25 times a second
1. The game moves the ball, and works out from that where the camera should be
2. That place has a number, and the number is a position in the file. The card is asked for those four sectors
3. While the card gets them ready and sends them, the sound keeps ticking
4. Each picture carries its own notes in its last few bytes: where its lamps, targets and ice are, **already in perspective.** The game puts in the ones that are there
5. The ball is drawn on top, the right size for how far off it is, hidden where a rail is in front of it
6. The finished picture goes to the screen while the TV beam is out of the way, so there's no snow

### The ball
Testing every wall 100 times a second would be far too slow. Instead each table has a **distance map:** for every quarter of a unit, how far it is to the nearest wall. One look says whether anything is near. If it is, the looks around it say which way the wall faces, and so which way to bounce. The flippers have little maps of their own. On Red Planet, gravity is simply a smaller number.

### The plunger
It looks like a live gauge, and it's a film you work by hand. 22 pictures show the spring being pulled, one more rattles at full, and three short runs show it let go: weak, middling or strong. Pulling the stick only chooses which picture comes next.

### The films and the music
In the show, one loop does everything: bytes off the card, dots on the screen, and the speaker, which it sets 34,000 times a second. A speaker has very few positions, so the music isn't recorded and rounded down to them, which hisses. It's written as pulses that fit them exactly, and the voices simply add up. The sound runs a little ahead of the picture, so a slow answer from the card is never heard.

### The effects
In a game the sound has to share the Z80 with the ball. Every 768 clock ticks, whatever else is going on, the program stops to move the speaker one step. The time until the next step is kept in a corner of the processor that nothing else was using: the interrupt register.

### What is in UPSHOT.DAT
| What | MB |
|---|---|
| Start-up program, loading screen, game, rules, distance maps, effects, scores | 0.1 |
| The show, the jackpots, the name page and the sound pages, with sound | 6.0 |
| The Mine | 88.2 |
| Red Planet | 87.1 |
| Blizzard | 86.6 |
| The plunger, for all three tables | 0.3 |

There are no files inside, only positions. At the start the game follows the card's FAT once to learn where every piece of the file lies, and never looks up a file again.

## RAM used
About 60 KB, including video RAM.

| Where | What | Bytes |
|---|---|---|
| `$4000`–`$63FF` | The game | 9,216 |
| `$6400`–`$67FF` | Table for quick multiplying | 1,024 |
| `$7000`–`$77FF` | Video RAM | 2,048 |
| `$7800`–`$7FFF` | Variables and the stack | 2,048 |
| `$8000`–`$97FF` | Generated code that reads the card and copies the picture, and the scores | 6,144 |
| `$9800`–`$9FFF` | The picture being made | 2,048 |
| `$A000`–`$BFFF` | The table being played: its lists, rules and sounds. Or the show | 8,192 |
| `$C000`–`$CBFF` | The film player | 3,072 |
| `$CC00`–`$E7FF` | Sparks and rings, and the sound waves. Or the sound of a film | 7,168 |
| `$E800`–`$EFFF` | Where the file's pieces lie on the card | 2,048 |
| `$F000`–`$FFFF` | The ball, in all its sizes and turns | 4,096 |
| `$B800`–`$EFFF`, second bank | The distance map | 14,336 |

VZDOS isn't needed once the game has started.

## Play it
Unpack [release/UPSHOT-sd.zip](release/UPSHOT-sd.zip), copy the **UPSHOT** folder to the SD card (UPSHOT.VZ and UPSHOT.DAT must stay side by side) and run UPSHOT.VZ.

| | Joystick 1 | Keys |
|---|---|---|
| Choose a table | left, right | **,** and **.** |
| Plunger: pull, let go | down | **SPACE** |
| Left flippers | fire | **Z** |
| Right flippers | second button | **M** |
| Bump the table: tap. Shove: hold | left, right, up | **,** **.** and **L** |
| Go to a table at any time (a new game) | | **1 2 3** |
| Where the sound comes out | | **T** in the show |

There's a one-page [guide](GUIDE.TXT) in the zip, and every rule and score is in the [README](README.md).

**Updating?** Your best scores live inside UPSHOT.DAT, so copying a new one over it starts them again.

**Real hardware:** version 1.0.1 has been played on a real VZ300, and it runs beautifully. It runs as a VZ200 in the emulator too, a little slower, but no real VZ200 has tried it yet.

**Photosensitivity:** the show and the jackpots flash and change colours quickly, and in play the colours of the whole screen can flip.

*An original game with its own tables, tunes and lettering. The pictures were captured in the VZonPC emulator with a test player at the keys. The game drew everything you see.*

## All the pictures
**Attract sequence**

![](showcase/attract_sheet.png)

**Gameplay**

![](showcase/game_sheet.png)

**Panels for sharing,** 1080 × 1350

| | | |
|---|---|---|
| ![](showcase/panel_1_attract.png) | ![](showcase/panel_2_tables.png) | ![](showcase/panel_3_mine.png) |
| ![](showcase/panel_4_red_planet.png) | ![](showcase/panel_5_blizzard.png) | ![](showcase/panel_6_caught.png) |
| ![](showcase/panel_7_jackpot.png) | | |
