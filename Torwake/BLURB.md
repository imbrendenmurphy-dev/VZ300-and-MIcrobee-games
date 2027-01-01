# TORWAKE
### A painted adventure in four ages, for the Dick Smith VZ300 and VZ200
*VIBED BY BPM 2026 · version 1.22*

![TORWAKE showcase](showcase/showcase.gif)

**Everybody calls it a hill. Nobody ever asked the hill.**

You are Wren, apprentice to the land's last mapmaker. Last night the ground shook. This morning your master is gone, and there's a chest beside the door. He tore up a map, hid the pieces, and left you his spade.

Dig where the scraps show you. Talk to everybody. Climb the lookouts and see how far it goes. And when the way is shut, turn his hourglass: a whirl of sand, and you're standing on the same spot a hundred years on. The stream has dried up. The wood has become a village. And something that was asleep has opened its eyes.

It's the big top-down adventure the VZ never had: one land, hand-sized trees and all, painted from corner to corner with no tiles, on a 3.5 MHz computer with four colours and a beeper.

| The Green Age | The Crown Age |
|---|---|
| ![The river bank, green](showcase/game_05_the_river_bank_green.png) | ![The same place, in the Crown Age](showcase/game_06_the_river_bank_crown.png) |
| **The Grey Age** | **The Gone Age** |
| ![The same place, in the Grey Age](showcase/game_07_the_river_bank_grey.png) | ![The same place, in the Gone Age](showcase/game_08_the_river_bank_gone.png) |

## Features
- **One huge painted land,** 16 by 16 screens, scrolling every way, with no loading and no repeated tiles
- **Four ages of it.** Turn the hourglass anywhere in the land, even indoors, and you're in the same place in another century. It takes one second
- **What you do now changes later.** Plant an acorn, and climb the oak. Roll a stone on to a spring, and walk down the stream. Leave a door open, and see who moves in
- **Treasure maps that are paintings** of real places. Look at the trees and the rocks, find the spot, dig on the cross
- **Five deep places,** each with its own rules and somebody living in it
- **A bird to ride.** Call it with a whistle and fly to any lookout you've rested at: 64 flights in the round, one for every route in every age
- **Lookouts** that pull back until the whole land is a map, for you to wander over
- **One spade for everything:** hit, dig, open, talk, plant. Add a rope, a lamp, acorns and a whistle, if you find who has them
- **People to talk to,** sixteen houses, dark caves with paintings that only lamplight shows, and the twelve lost pages of his sketchbook
- **Wren is alive:** looks around, blinks, taps a foot, and throws the hourglass up and catches it while you think
- **A story told in film,** with music, straight off the SD card: the opening, a scene at each turning point, and **three endings**
- **Never lost for long:** your own notes say what to do next, whenever you open your book again
- **Sound from the speaker, the cassette socket or both,** with a test screen for each
- **Three saved games** on the SD card. **Joystick or keyboard**

| | |
|---|---|
| ![Away over the Green Age](showcase/game_14_away_over_the_green_age.png) | ![Round the lookout](showcase/game_16_round_the_lookout.png) |
| ![A scrap of the old map](showcase/game_02_a_scrap_of_the_old_map.png) | ![Over the water, hand over hand](showcase/game_20_over_the_water.png) |
| ![A lamp in the dark](showcase/game_25_a_lamp_in_the_dark.png) | ![Climb an oak you planted](showcase/game_22_climb_an_oak.png) |

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 or VZ200 (VTech Laser 310, 210), Z80A at about 3.55 MHz, PAL |
| Required | BennVenn SD loader with 128K SRAM. A joystick is optional |
| Display | Standard MC6847, 128 × 64 bitmap, 4 colours, both colour sets. No hardware mods |
| Speed | 25 pictures a second. Walking and fighting, 95 to 98% of them are on time in test runs |
| The land | 2,048 × 1,024 dots, painted four times over: 1,024 screens. Houses, caves and the five deep places come on top |
| Streaming | In pieces of 64 × 32 dots, one sector each, read as you walk: about 5 a second |
| Turning the glass | 49 TV fields from the key to playing again: one second |
| Drawn live | Wren, the spade and its trail, creatures, people, ropes, lamplight, sand |
| Films | 19 with sound for the story and the title, over 5 minutes, and 64 bird flights of 6 seconds each: 17,882 pictures with the sound test's, 25 a second, at about 90 KB a second |
| Both palettes at once | A film picture can change colour set on its way down the screen, so a sunset in one can hang over a land in the other |
| Film sound | About 31,000 speaker levels a second, made by the same loop that streams the picture: tune, second voice, chord, bass and drums. The cassette socket gets its own simpler mix |
| Sound in play | Short plucked blips and drums, with a tune for each kind of place |
| SD card | The game reads the card itself with multi-block reads, FAT16 or FAT32 |
| Saving | Three books, each written in two copies by turns, in case the power goes while it writes. The card's directory and FAT are never written |
| Code | 100% Z80 assembly, about 13,300 lines, plus about 4,300 long lines of Python and 700 of C# that paint, film and score the game |
| Files | `TORWAKE.VZ` (501 bytes, the starter) and `TORWAKE.DAT` (75 MB, everything else). The download is 25 MB |
| Testing | A test player finishes the whole story with keys alone. Others (on version 1.20) weren't told the answers and had only the game's own hints. An average one took 53 minutes of play for the first half and 81 for the second |

## How it works
**The land is 4 MB of painting, and the VZ can hold a few screens of it.** So the game is always reading the bit you haven't reached yet.

### Walking
1. In the second bank of the loader's RAM are two **canvases** of 256 × 128 dots: the land around you, twice, the second copy two dots further along. One byte holds four dots, so with both the view can move in steps of two dots without shifting anything
2. The canvases are **rings.** As you walk right, a new piece of land comes off the card into the place of the one you've left behind. Nothing already there is ever moved
3. Pieces are **asked for early.** While the card gets one ready, the game gets on with everything else, and fetches it later in the same picture
4. Each picture, the part you can see is copied to a buffer, and Wren and everybody else are drawn on top. The whole thing goes to the screen while the TV beam is out of the way, so there's no snow

### The painting
Nobody placed tiles, because there are none. A program paints the land, every tree and rock from its own roll of the dice, and then paints it again as it would be a century later, and again. Before it's allowed on to the card, another program walks it: everything you need must be in reach when you need it, and nothing you shouldn't reach yet may be.

### Turning the hourglass
All four ages have the same shape on the card, so the other age is the same place at another address. While sand swirls in over the old picture, the new pieces are read, three to a picture. Then a ring of sand sweeps outwards, with the new age inside it. Where each grain falls, and how wide the ring is on each line, was worked out in advance.

What you changed is painted too. A dry stream is a handful of pieces at the end of the file, and a short table says when to read those instead. So a changed world costs almost no memory.

### The bird
The land isn't only flat. A renderer made for the game, on a PC, knows the height of every dot, and flies a real camera over the same painting you walk on, with the lookouts standing on it and the bird in front. Each of the 64 flights is stored as a film. Its last picture is the game's own view of where you land, dot for dot, so the film ends and you simply walk away.

### The films
Each picture is 3,584 bytes, dots and sound mixed together in the order they're needed. One loop, timed to the single clock tick, takes bytes off the card, puts dots on the screen, flips the colour set and moves the speaker 31,000 times a second. There's no time to decide anything, so which output you hear is settled by changing single instructions in the loop before it starts.

### The sound
The VZ has no sound chip, only a speaker that the Z80 pushes in and out by hand. In the films every voice is a row of pulses, its loudness set by their width, written for the few positions the speaker has instead of being rounded down to them. That's why it sings instead of hissing. In play there's only a sliver of time left after each picture, and one note of up to 14 thousandths of a second is plucked in it.

### What is in TORWAKE.DAT
| What | KB |
|---|---|
| Start-up program, engine, game and the parts that take turns, people, saved games, words, and what is solid | 210 |
| Films without sound, for the lookouts and for playing with the music off | 4,360 |
| The land in four ages, indoors, and the five deep places | 5,960 |
| The map from the lookouts, tunes and the film player | 258 |
| The films with sound | 29,017 |
| The bird's flights | 33,696 |

There are no files inside, only sector numbers the build gave to the code. At the start the game follows the card's FAT once to learn where every piece lies, and never looks up a file again.

## RAM used
62 KB, including video RAM. The engine and the game fill their space to the last byte.

| Where | What | Bytes |
|---|---|---|
| `$4000`–`$5FFF` | The engine: streaming, drawing, card, sound | 8,192 |
| `$6000`–`$67FF` | The picture being made | 2,048 |
| `$7000`–`$77FF` | Video RAM | 2,048 |
| `$7800`–`$7FFF` | Variables, the card reader's generated code and the stack | 2,048 |
| `$8000`–`$8FFF` | Generated code that copies the view | 4,096 |
| `$9000`–`$CFFF` | The game and its drawings | 16,384 |
| `$D000`–`$E7FF` | What takes turns: the title, the open land, each deep place, journeys | 6,144 |
| `$E800`–`$EFFF` | What is solid. Or the pause menu, or the sand | 2,048 |
| `$F000`–`$F7FF` | Everybody who lives near here | 2,048 |
| `$F800`–`$FFFF` | Where the file's pieces lie on the card | 2,048 |
| `$C000`–`$FFFF`, second bank | The two canvases. Or the film player | 16,384 |

VZDOS isn't needed once the game has started.

## Play it
Unpack [release/TORWAKE-sd.zip](release/TORWAKE-sd.zip), copy the **TORWAKE** folder to the SD card (TORWAKE.VZ and TORWAKE.DAT must stay side by side) and run TORWAKE.VZ.

| | Keys | Joystick 1 |
|---|---|---|
| Walk | **Q A M ,** | stick |
| Spade: hit, dig, open, talk, sleep | **SPACE** | fire |
| Turn the hourglass | **RETURN** | second button, tap |
| Pause: map and notes, satchel, exit | **W** | second button, hold |
| Music on, off | **T** | |

Walk up into a door to go in. Fire ends a film. There's a one-page [guide](GUIDE.TXT) in the zip that gives nothing away.

**Updating?** Your saved games live inside TORWAKE.DAT. To keep them, drag the old TORWAKE.DAT on to KEEPBOOK.BAT on a Windows PC, with the new files beside it, before you copy the new ones to the card.

**Real hardware:** version 1.22 runs on a real VZ300, bird rides, hourglass and cassette sound included. It runs as a VZ200 in the emulator too, but no real VZ200 has tried it yet.

**Photosensitivity:** the films change colours quickly, and in play the colours of the whole screen can flip for a moment when you're hit or turn the glass.

*An original game with its own land, story and creatures. The pictures were captured in the VZonPC emulator, with the test player at the keys and its hearts topped up. The game drew everything you see.*

## All the pictures
**Attract sequence**

![](showcase/attract_sheet.png)

**Gameplay** (later places are in here: a spoiler, if you like)

![](showcase/game_sheet.png)

**Inside** (certainly a spoiler)

![](showcase/inside_sheet.png)

**Panels for sharing,** 1080 × 1350

| | | |
|---|---|---|
| ![](showcase/panel_1_attract.png) | ![](showcase/panel_2_story.png) | ![](showcase/panel_3_ages.png) |
| ![](showcase/panel_4_land.png) | ![](showcase/panel_5_bird.png) | ![](showcase/panel_6_time.png) |
| ![](showcase/panel_7_hill.png) | ![](showcase/panel_8_inside.png) | |
