# VZ-DECK 2.0

A start-up screen, file browser, music player and toolbox for the Dick Smith **VZ300 / VZ200** with the **BennVenn SD loader
+ 128K**. VIBED BY BPM 2027.

![VZ-DECK 2.0](showcase/showcase.gif)

**[What's new in 2.0](BLURB.md)** · **[Download VZ-DECK-2.0.zip](VZ-DECK-2.0.zip)** · [VZDOS 2.40](VZDOS-2.40.md) ·
[VZ-DECK 1.0](1.0/README.md)

It runs on a real VZ300, and as a VZ300 and a VZ200 in the [VZonPC](../VZonPC) emulator. Not yet tried on a real VZ200.

## Putting it on a card

1. Format the card as FAT32 (not exFAT). A fresh card is best.
2. Unzip `VZ-DECK-2.0.zip` to the root of the card, or copy everything in `release/`. Keep the folders as they are.
3. Add your games and music, in folders with any names you like.

```
VZDOS.VZ      must be in the root
SHELL.VZ      must be in the root
README.TXT    the guide that comes on the card
SYS/          DECK.CFG, the music players, and VZ-ED the text editor
MUSIC/        five small demo tunes, one folder for each kind
```

## Upgrading from 1.0, or a 2.0 test build

Copy everything off the card first. **If you have ever used `SAVE` with VZDOS 2.32, format the card too**, as 2.32 could
damage it, and then copy your games back. To upgrade without formatting:

1. Keep a copy of your `DECK.CFG`, if you have one from a 2.0 test build.
2. Unzip over the card and replace the files it asks about.
3. Delete the old `PLAY???.VZ`, `VZED.OVL`, `VZED.VZ`, `DECK.CFG` and `DEMO.*` from the **root**. They live in `SYS` and `MUSIC` now.
4. Move `VZED.CFG` to `SYS`, if you have one, and put your own `DECK.CFG` in `SYS` over the new one to keep your favourites.

Cards with their files still in the root work too. If a file is in both places, the one in `SYS` is used. `PLAYTXT.VZ`
and `VZED.OVL` must come from the same version. To go back to 1.0, put its `VZDOS.VZ` and `SHELL.VZ` back, and its `PLAY` files in the root.

| File | |
|---|---|
| `VZDOS.VZ` | VZDOS 2.40, Ben Grimmett's (BennVenn) DOS with its card bugs fixed: see [VZDOS-2.40.md](VZDOS-2.40.md) |
| `SHELL.VZ` | VZ-DECK 2.0 |
| `SYS/DECK.CFG` | settings, favourites and recents. Without it everything works, but nothing is remembered |
| `SYS/PLAYMID.VZ`, `PLAYMOD.VZ` | the MIDI and MOD player, which used to be inside VZ-DECK |
| `SYS/PLAYPSG/PT3/S3M/VGM/XM.VZ` | the other players, which work as in 1.0 |
| `SYS/PLAYTXT.VZ`, `VZED.OVL` | [VZ-ED 1.1](../VZ-Ed), the text editor. It adds its settings, `VZED.CFG`, when you first change one |

At power-on, hold **B** for plain BASIC or **SPACE** for the DOS command line.

## Keys

![Help](screenshots/09-help.png)

| Key | |
|---|---|
| `.` SPACE | up, down |
| `M` `,` | left, right: change tab |
| RETURN | open, run or play |
| A Z | page up, page down |
| U | up to the parent folder |
| F | find: type part of a name. SPACE = next, `;` = rub out, RETURN = done |
| V | add to favourites, or drop from them (files and folders) |
| S | sort by name, newest or biggest |
| L | icon tabs or full list |
| T O | colours, sound output |
| J R | joystick test, RAM test and memory map |
| E | VZ-ED, with a new text file. RETURN on a `.TXT` file opens that file |
| P | play music: goes to the folder `MUSIC` |
| B C H | BASIC, DOS command line, help |

Left and right used to turn pages in 1.0. They now change tabs, and A and Z turn pages.

## Utilities

![Utilities](screenshots/06-utils.png)

The UTILS tab lists VZ-ED, the music folder, the joystick and RAM tests, BASIC, the DOS command line and help. Each also has
a letter, which works from any tab. The music players start from a song, so PLAY MUSIC takes you to `MUSIC` to pick one.
CTRL+Q in VZ-ED comes back to where you were. A new text file is saved in the folder that was open in FILES.

## The screen

Light green is the usual colour scheme. T changes it.

![Colours](showcase/sheet-5-colours.png)

The icons are 128x64 graphics, and the text below is normal text. An interrupt changes mode part-way down the picture.
VZ-DECK measures the TV field at power-on and places the change to suit: 262, 308, 310 and 312 lines all work in the
emulator. If the icons' bottom edge is wrong on your VZ, use SETUP, SPLIT LINE. If the screen is unusable, press L.

The orange bands (path, file type, chosen row, info line) are drawn while VZ-DECK waits for a key, the way VZ-ED draws
its styles, so they drop out for a moment when something moves. SETUP, COLOUR BANDS turns them off. The full list has none.

## Joystick and NES / SNES pad test (J)

![Joystick test](screenshots/20-joystick-test.png)

The pads light up: green = not tried, purple = tried, orange = pressed now. Under them are the last half second or so of
presses, the raw port values and a count of noisy moments.

The SD loader has its own SNES pad socket, which answers the VZ's joystick ports. BASIC's `JOY` turns it on (writes 1 to
port 74) and `NOJOY` turns it off (writes 0), for people with the VZ's own joystick interface. It should be on at
power-on. If both are connected and it is on, both may answer at once.

For a pad that misbehaves:

1. Unplug any VZ joystick interface. Press J (`JOY`), then R, and try every direction and button.
2. **All 6 controls work, no noise**: the pad and wiring are fine, and a clash with the VZ interface is likely.
3. **Stuck on**, with nothing pressed: a wire in the wrong place or shorted, or the pad itself. A NES pad sends 8 buttons
   where a SNES pad sends 16 bits, so the loader may also see buttons that a NES pad does not have.
4. **Opposites at once**, or the wrong control lights up: look at clock and latch, which may be swapped.
5. **Noisy**: a loose wire, or a poor 5 V or ground.
6. **Nothing at all**: look at the data wire and power. Press N and then J, and try again.

Steps 3 to 6 are good places to start, not proof. Trying a second pad is the quickest way to rule the pad out.
SETUP, SD PAD SOCKET sets it on or off at every power-on.

## RAM test and memory map (R)

![RAM test](screenshots/22-ram-test.png) ![A fault](screenshots/23-ram-fault.png)

The top is the whole 64K address space, 0000 to FFFF, one thin bar for each 256 bytes. The strip below it is the memory
that hides behind the first: the second DOS bank and the second upper bank. Striped = not RAM, green = not tested yet,
purple = good, orange = being tested. A page that stays orange is bad.

Under it is every area with its address and size: 74K of RAM on a VZ300, 84K on a VZ200. That is all a program is known to
be able to reach of the loader's 128K (press M), plus the VZ's own. The BASIC ROM's version is shown, with OK if it adds up like the V2.1 ROM it was
tested with. The loader's ROM only gets a sum, to compare with another loader's.

Nothing is lost: each piece is put aside, tested and put back, even where the DOS and VZ-DECK are. One pass takes about 15
seconds, then it goes round again with other values, so leave it running to catch a fault that comes and goes. Numbers:
`BAD C234 BANK 1 BITS 00100000` means address C234 in the second upper bank, bit 5 (bit 7 is on the left). It also finds
dead address lines, and banks that are not really separate. A VZ with bad memory where the DOS or VZ-DECK itself
lives may not get as far as this screen.

**M: the loader's 128K.** The test carries on while you look. The four strips are the loader's four 32K blocks: two for the
DOS window at 4000, two for the upper window at B800 (9000 on a VZ200). Striped = no known way to reach it, so it is not
tested. That is not a fault.

| | DOS RAM 0, 1 | Upper RAM 0, 1 | Reached | Hidden |
|---|---|---|---|---|
| VZ300 | 10K each | 18K each | 56K | 72K |
| VZ200 | 10K each | 28K each | 76K | 52K |

These figures come from MAME's model of the loader, which VZonPC follows. On a real VZ300, [`BANKPROB`](bankprobe/README.md) tried every spare bit
of ports 55 and 58 and found no way to the rest.

## Music

The seven players, their views and the sound outputs work as in 1.0: see [Music in the 1.0 guide](1.0/README.md#music). They are in
`SYS` now, and MIDI and MOD have players of their own. A song can be anywhere on the card.

## Limits

- 250 entries a folder, 16 favourites, 8 recents, 12 plug-ins (the music players and VZ-ED).
- VZ-DECK only saves with VZDOS 2.40, and only inside `DECK.CFG`. It checks that the file is its own first.
- `DECK.CFG` must stay exactly 2048 bytes.
- The MOD player can miss a very quick tap of RETURN, so hold it for a moment.

## Building

`py build.py` in `src/` makes `SHELL.VZ` in `src/out/`, and `PLAYMID.VZ`, `PLAYMOD.VZ` and `DECK.CFG` in `src/out/SYS/`. `bplug.py` builds the other
players. The scripts in `tests/` are the ones used here; their paths need changing to run elsewhere.

## Credits

- VZDOS and the SD loader are by **Ben Grimmett (BennVenn)**. VZDOS 2.40 is his VZDOS 2.32 with its card bugs fixed, and is
  shared with his kind permission.
- Everything else: VIBED BY BPM 2026-27.
