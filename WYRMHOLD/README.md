# WYRMHOLD (version 0.5, tech demo)

![WYRMHOLD](showcase/WYRMHOLD-showcase.gif)

Features, tech specs and pictures are in the [blurb](BLURB.md).

An animated adventure for the VZ300 / VZ200 with the BennVenn SD loader + 128K. Every picture is streamed
from the SD card at 25 a second with 31 kHz sound, using VZANITY's streaming kernel. The player cuts between
clips as you play, like a laserdisc game. It is an original story, cast, art and score.

## Running it

Copy `release/WYRMHOLD.VZ` and `release/WYRMHLD1.DAT` (32.7 MB) into one folder on the card and run
`WYRMHOLD.VZ` from VZ-DECK or VZDOS (or unzip `WYRMHOLD-0.5.zip` onto the card). Any size of card works:
WYRMHOLD.VZ is a one-sector loader that finds the data file itself, even more than 8 GB into the card. The player
follows the file's FAT32 or FAT16 chain, up to 600 pieces; the loading page's bottom line shows the card's format,
sectors a cluster and how many pieces the file is in. In VZonPC, mount `release` as the SD card:

```
..\..\VZonPC\VZonPC.exe release\WYRMHOLD.VZ --sd release
```

| | Keys | Joystick 1 |
|---|---|---|
| Up | Q or . | up |
| Down | A | down |
| Left | M | left |
| Right | , | right |
| Fire / start | SPACE or RETURN | fire |

With no joystick interface fitted, its ports read as every direction held; the player checks for that at start
and then reads only the keys.

## The adventure

The great wyrm has stolen the Sunstone, and the princess who followed it into the mountains has not returned.
When something on the screen glimmers green, that is the moment to move.

1. **The journey:** a wolf charges on the moonlit road. Leap aside (**left**) or stand your ground (**right**).
2. **The castle gate:** a skeleton rises: strike (**fire**). The portcullis falls: dash (**up**).
3. **The crusher hall:** the block drops: run on (**right**).
4. **The haunted armoury:** a suit of armour swings its axe: duck (**down**). An enchanted sword glows on the
   rack: take it (**up**) and cut the armour down, or leave it.
5. **The goblin:** a ruby for a coin? Bargain (**up**), grab it and give chase (**right**, then **up** at the
   trapdoor), or walk on.
6. **The treasure chamber:** the chest is a mimic. Leap back (**left**), or with the sword strike it (**fire**)
   and take the golden key.
7. **The spectral knight:** only an enchanted blade can wound it. Sidestep (**left**), or with the sword strike
   (**fire**) and win its shield.
8. **The poisoned fountain:** drink (**down**) or walk on. The water is poisoned: grab the potion (**up**), or
   the ruby, if you have it, purifies you. Either cure gives you back all your lives.
9. **The princess:** she is held behind an enchanted barrier, and tells you why the wyrm wanted the Sunstone.
   When the barrier falters, step through (**up**), or open it with the golden key (**fire**). Her blessing
   gives you back all your lives.
10. **The bridge:** she is across before it crumbles. Leap (**right**), and leap again from the crumbling
    landing (**right**).
11. **The guardians:** a gargoyle springs. Leap aside (**left**), or with the shield block it (**down**).
12. **The sleeping wyrm:** creep in; when its eye twitches, freeze (**down**). Take the Sunstone; when the jaws
    fill with fire, dive behind the chest (**left** or **down**).
13. **The wyrm awakens:** it lunges. Raise the Sunstone (**fire**).
14. **The dawn.**

A wrong move, or none, is a death. You have three lives, and a death replays from the last checkpoint (the
start of scenes 1, 5, 6, 7, 8, 9, 10, 11, 12 and 13). Losing the last life goes back to the title.

## How it works

- `src/player.asm` is VZANITY's player with the menu taken out and a branching player put in. After every
  packet (2 TV fields, one picture) the kernel's tail reads the keys and joystick. A move made while the clip's
  window is open stops the card and seeks to that move's clip at once. A clip whose window runs out goes to its
  "missed" clip.
- A clip record (16 bytes, up to 64 in sectors 1-2 of the file): first sector, window start and end, flags
  (checkpoint, refill lives), the item it gives, an item test and the clip to play instead if you hold it, the
  clip after each of the 5 moves (or "ignored"), and the clip after the end (or "death").
- Items are 5 bits (sword, shield, ruby, key, blessing), cleared on leaving the title. A clip such as the mimic
  has a second record (`TREASURE_S`) that shares the same pictures but adds the sword's move.
- Each clip starts with 3 sectors holding the top 44 rows of its first picture, loaded before the kernel
  starts. A cut holds the picture for about three fields.
- `tools/kernel.py` and `tools/Quant.cs` are VZANITY's, unchanged.
- The film is one file per scene in `tools/film/` (`s01_journey.py` … `s14_dawn.py`, with `common.py`).
  Painters: `tools/sets.py` (rooms), `tools/cast.py` (the cast), `tools/shots.py` (close-ups and other camera
  angles), `tools/paint.py` and `../mockup`. Sound: `tools/sfx.py` (score, ambiences, effects, narration by
  Windows' own voices).

## Building and testing

```
py tools\build.py               (several minutes; --quick quantises the sound faster)
py tools\sheets.py knight dawn  contact sheets of a scene file's clips in build\sheets
py tools\walk.py all            plays every route in vzemu and checks where each move leads
```

## Tested

Only in VZonPC (vzemu). `tools/walk.py all` plays 14 routes: every scene's every outcome and every death,
every item and its variant clip (sword, shield, ruby, key), the lives refill, checkpoints, game over, and the
whole game with all items and with none. It also covers TV field lengths of 70,500 and 71,364 T, a slow card
(`sdlat 6000 500`, `sdspi 13`), an SDSC card, a card with a gap every 20 clusters, and a VZ200. Results: no
snow, no late sectors. Not yet run on a real VZ.
