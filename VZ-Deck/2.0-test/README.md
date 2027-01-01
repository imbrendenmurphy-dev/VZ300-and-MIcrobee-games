# VZ-DECK 2.0 (test build)

Tested in the VZonPC emulator as a VZ300 and a VZ200. **Not yet tried on a real machine.**
For everyday use, stay with [VZ-DECK 1.0](../README.md) for now.

![Files](screenshots/02-files.png)

## Putting it on a card

1. Use a spare card, freshly formatted FAT32.
2. Unpack `VZ-DECK-2.0-test-sd.zip`, or use the same files in `release/`. Copy them all to the main folder, `VZDOS.VZ` and `SHELL.VZ` first. Then add your games and music.

To go back to 1.0, put the old `VZDOS.VZ` and `SHELL.VZ` back.

| File | |
|---|---|
| `VZDOS.VZ` | VZDOS 2.40, Ben Grimmett's (BennVenn) DOS with its card bugs fixed: see [VZDOS-2.40.md](VZDOS-2.40.md) |
| `SHELL.VZ` | VZ-DECK 2.0 |
| `DECK.CFG` | settings, favourites and recents. Without it everything works, but nothing is remembered |
| `PLAYMID.VZ`, `PLAYMOD.VZ` | the MIDI and MOD player, which used to be inside VZ-DECK |
| `PLAYPSG/PT3/S3M/VGM/XM.VZ` | the other players, the same as in 1.0 |

## Keys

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
| B C H | BASIC, DOS command line, help |

Left and right used to turn pages in 1.0. They now change tabs, and A and Z turn pages.

## The screen

The icons are 128x64 graphics, and the text below is normal text. An interrupt changes mode part-way down the picture.
VZ-DECK measures the TV field at power-on and places the change to suit: 262, 308, 310 and 312 lines all work in the
emulator. If the icons' bottom edge is wrong on your VZ, use SETUP, SPLIT LINE. If the screen is unusable, press L.

The orange bands (path, file type, chosen row, info line) are drawn while VZ-DECK waits for a key, the way VZ-ED draws
its styles, so they drop out for a moment when something moves. SETUP, COLOUR BANDS turns them off. The full list has none.

## Joystick and NES / SNES pad test (J)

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

![RAM test](screenshots/10-ram-test.png)

The top is the whole 64K address space, 0000 to FFFF, one thin bar for each 256 bytes. The strip below it is the memory
that hides behind the first: the second DOS bank and the second upper bank. Striped = not RAM, green = not tested yet,
purple = good, orange = being tested. A page that stays orange is bad.

Under it is every area with its address and size: 74K of RAM on a VZ300, 84K on a VZ200. That is all a program can reach
of the loader's 128K, plus the VZ's own. The BASIC ROM's version is shown, with OK if it adds up like the V2.1 ROM it was
tested with. The loader's ROM only gets a sum, to compare with another loader's.

Nothing is lost: each piece is put aside, tested and put back, even where the DOS and VZ-DECK are. One pass takes about 15
seconds, then it goes round again with other values, so leave it running to catch a fault that comes and goes. Numbers:
`BAD C234 BANK 1 BITS 00100000` means address C234 in the second upper bank, bit 5 (bit 7 is on the left). It also finds
dead address lines, and banks that are not really separate. A VZ with bad memory where the DOS or VZ-DECK itself
lives may not get as far as this screen.

## Limits

- 250 entries a folder, 16 favourites, 8 recents, 12 players.
- VZ-DECK only saves with VZDOS 2.40, and only inside `DECK.CFG`. It checks that the file is its own first.
- `DECK.CFG` must stay exactly 2048 bytes.
- The MOD player can miss a very quick tap of RETURN, so hold it for a moment.

## Building

`py build.py` in `src/` makes `SHELL.VZ`, `PLAYMID.VZ`, `PLAYMOD.VZ` and `DECK.CFG` in `src/out/`. `bplug.py` builds the other
players. The scripts in `tests/` are the ones used here; their paths need changing to run elsewhere.
