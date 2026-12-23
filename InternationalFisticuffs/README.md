# INTERNATIONAL FISTICUFFS!

A one-on-one fighting game for the Dick Smith VZ300, in the style of Street Fighter II. Eight fighters from eight countries, each with a home arena, and a boss waiting at the end of the tour.

VIBED BY BPM 2026

(Formerly Red Dust Rumble.)

![Showcase](showcase/showcase.gif)

The blurb, with full tech specs and all the pictures, is in [BLURB.md](BLURB.md). The words for the YouTube video are in [YOUTUBE.txt](YOUTUBE.txt).

![Title](screenshots/title.png) ![Select](screenshots/select.png)
![World map](screenshots/worldmap.png) ![Fight](screenshots/fight.png)

Everything on one sheet (film, title, select, map, versus card, fight, result):

![Showcase](screenshots/showcase.png)

All nine arenas, real pixels, with fighters standing in:

![Arenas](screenshots/arenas.png)

## Status: v1.4

The game has been played on a real VZ300. **The snow and pause fixes from v1.3, and the change in v1.4, have only been tested in an emulator so far.**

New in v1.4:

- **The first demonstration fight varies** each time you switch on. It is always in a green, yellow, blue and red arena; later ones can be anywhere.

New in v1.3:

- **A controls screen,** shown after the title when the game is left alone, and under CONTROLS on the menu (which leads on to the control test).
- **Prompts that name the right button.** The two attacks are now called PUNCH and KICK everywhere. "B: MENU" meant the second button, not the B key.
- **The pause words** are in front of the fighters.
- **No more snow** on the controls, result, map and ending screens.
- **Clearer captions in the film.** The H was a solid block; all the big captions are now drawn by hand.

New in v1.2:

- **Works properly without a joystick interface.** The empty joystick ports were read as buttons held down, which skipped the title film and spoiled the keyboard controls.
- **Gentler computer opponents.** On Easy and Normal they rest after attacking, attack less often, react later and hit less hard. On Easy your own hits count for a quarter more. Hard is a little gentler too.
- **Clearer title lettering:** the A has its hole and the exclamation mark has its dot.

New in v1.1:

- **No more flickering borders** during the title film.
- **Clearer, louder speech.** The announcer and the country themes now use 27 loudness levels instead of 3, with far less hiss. The title screen speaks the game's name after the film.

New in v1.0:

- **A title film.** A 21-second opening with sound, streamed off the SD card. Any fire button skips it. Left alone, the game goes round: film, title, controls, demonstration fight.
- **An announcer** (rounds, fight, finish, K.O., perfect, the fighters' names) and **a short theme for each country**.
- **Big portraits** of all nine fighters, normal and battered: on the new select screen, on the versus card, and after a fight with a line from the winner.
- **Throws**, with a way out of them; **combo counts**, **counter hits** and **first hit** bonuses.
- **Scores** and a best score (kept until the power goes off). Losing a fight gives back the points it earned, and you can try again for ever.
- **An aeroplane** crosses the world map between fights, and there is **a proper ending** for every fighter.
- **Only two files.** `FISTICUF.VZ` and `FISTDATA.DAT`. The old `FISTCUF0.DAT` to `FISTCUF9.DAT` can be deleted from the card.
- Dusty, Nikos and Sigrun are a little quicker; Amun is a little slower.

What changed in earlier versions is in [DESIGN.md](DESIGN.md).

## Hardware and files

VZ300 with a BennVenn SD loader and 128K SRAM, plus joysticks (two buttons each) or the keyboard.

Copy both files from `release/FISTICUFFS-sd.zip` to the same folder on the SD card, then load `FISTICUF.VZ` from the SD menu.

- `FISTICUF.VZ` (a half-kilobyte starter)
- `FISTDATA.DAT` (the game, 2.8 MB)

If the card is old and full, Windows may scatter `FISTDATA.DAT` in pieces. The game still plays, but without the film, the announcer and the themes. Copying the file to a freshly formatted card brings them back.

## Controls

| | Player 1 | Player 2 |
|---|---|---|
| Move / jump / crouch | Joystick 1 or `W A S D` | Joystick 2 or `I J K L` |
| Punch (light) | Joystick 1 FIRE, or `F` | Joystick 2 FIRE, or `;` |
| Kick (heavy) | Joystick 1 ARM, or `G` | Joystick 2 ARM, or `:` |

In the world tour every joystick and key set controls player 1.

- **Block:** hold away from your opponent. Hold down-away to block low. Jump attacks must be blocked standing; sweeps and slides crouching.
- **Throw:** stand close, push towards or away and press kick. Towards throws forwards; away throws over the shoulder.
- **Break a throw:** press kick as you are taken hold of.
- **Signature move 1:** press punch and kick together (up to 3 ticks apart).
- **Signature move 2:** hold down and press punch+kick.
- **Taunt:** hold up and press punch+kick. It leaves you open for most of a second.
- **Finisher:** win the deciding round with a knock-out on a standing opponent and they go dizzy while FINISH! shows. The announcer stops as soon as you move. You have about three seconds to push the stick through your fighter's two directions, then press punch+kick. Hit them with anything else, or wait, and they simply fall.
- A light attack that connects can be cancelled straight into a signature move.
- `RETURN` pauses (`RETURN` resumes, `Q` quits to the menu). `T` toggles the speed readout.
- On the select screen, kick or `Q` goes back.

| Fighter | From | Punch+kick | Down + punch+kick | Finisher (then punch+kick) |
|---|---|---|---|---|
| Flick | Australia | Blade Run (dash punch) | Tin Roof (rising uppercut) | down, forward: Outback Express |
| Dusty | USA | Whip Crack (hits at the tip) | Ankle Snare (low, knocks down) | back, forward: Last Roundup |
| Nikos | Greece | Discus (thrown) | Bull Rush (charge) | forward, back: Olympic Throw |
| Hana | Japan | Crane Kick (flying kick) | Swallow Slide (low) | down, back: Sakura Storm |
| Amun | Egypt | Sun Disc (thrown, slow) | Cobra Staff (long thrust) | down, down: Pharaoh's Curse |
| Sigrun | Iceland | Glacier Charge (can't be stopped while winding up) | Geyser (rising uppercut) | forward, forward: Ragnarok |
| Lupe | Mexico | Plancha (flying press, block it standing) | Tope Roll (low) | back, back: Gran Final |
| Ravi | India | Chakram (thrown, fast) | Monsoon Rise (rising kick) | forward, down: Monsoon's End |
| Sable | the Big Top | Top Hat (thrown) | Cane Flash (long thrust) | back, down: Curtain Call |

"Forward" and "back" are relative to the way your fighter faces. Each fighter can have one thrown thing in the air at a time.

## Checking it on the real VZ300

What to look and listen for, most useful first:

0. **With the joystick interface unplugged,** does the film play, and do the keys work?

1. **Are the borders steady during the film?** They flickered black in v1.0.
2. **Can you understand the announcer?** The speech was hissy in v1.0; v1.1 plays it in a new way.
3. **`NO FISTDATA.DAT`** means the file isn't in the same folder. **`WRONG FISTDATA.DAT`** means the two files are from different versions, or VZDOS found the wrong place: copy both again.
4. **A red screen saying "CANNOT START"** with a number: a photo of the number is all I need.
5. **The control test** (CONTROLS on the title menu, then punch) and the **`T` speed readout** in a fight. In the emulator about 5 ticks in 100 run slow.

## How it works

- **Display:** mode 1 (128x64, 4 colours). Each tick is composed in a shadow screen and copied to video RAM at the top of field sync, so the picture never tears. Each arena uses one of the VZ's two palettes.
- **SD card:** VZDOS only finds the first sector of `FISTDATA.DAT`. After that the game reads the card itself, which is several times faster and works past the 8 GB point where VZDOS goes wrong.
- **Film and voices:** streamed, a sector at a time, while the speaker is driven at a steady rate from the same loop.
- **Memory:** fighter A sits in the second 10K SRAM bank and fighter B in the second 18K high-memory bank, both visible at once while fighting. The arena sits in normal high memory and is switched in only while the backdrop is restored. The menus and the fight take turns in one code area.

The full memory map is at the top of `src/main.asm`.

## Building

Needs Python 3 with Pillow and numpy (`pip install pillow numpy`). The announcer's clips are made with one of Windows' own voices.

```
py build.py              # the first time also makes the film and voices (about a minute and a half)
py build.py --code       # only the program changed (5 seconds)
py build.py --release    # build, update release/ and make the SD card zip
py tests/run.py          # 57 automated checks in ../VZonPC/vzemu.exe (about 40 seconds)
py tests/run.py --balance --half    # the computer against itself, every pair of fighters
```

See [DESIGN.md](DESIGN.md) for the design history, [BRIEF.md](BRIEF.md) for the original requests, and [CLAUDE.md](CLAUDE.md) for the developer notes.
