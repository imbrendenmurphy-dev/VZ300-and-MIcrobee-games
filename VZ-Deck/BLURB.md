# VZ-DECK 2.0

**A start-up screen, file browser, music player and toolbox for the Dick Smith VZ300 and VZ200.**
For the BennVenn SD loader + 128K. VIBED BY BPM 2027, with VZDOS by Ben Grimmett (BennVenn).

![VZ-DECK 2.0](showcase/showcase.gif)

Switch on your VZ and VZ-DECK comes up instead of BASIC. Pick a game and press RETURN. Version 2.0 puts real graphics on
top of the text, remembers your favourites, tests your RAM and your joysticks, and brings a full text editor along. The DOS
underneath has been repaired too.

![What's new](showcase/sheet-1-whats-new.png)

## A new look

- **Split screen.** Five picture tabs in the VZ's graphics mode sit above a normal text list: FILES, FAVES, RECENT, UTILS
  and SETUP. The VZ has no such mode. VZ-DECK switches the video chip part-way down every picture.
- **It fits your TV.** It measures the picture at power-on and places the join to suit. You can also move it in SETUP.
- **Colour bands.** Orange for the path, the file types and the chosen row, drawn by chasing the TV beam.
- **Light green is the new default.** Dark green, dark red and light red are a press of T away.
- **A start screen** in the spirit of the Commodore 65, showing the DOS, card, joystick, players and TV lines it found.
- **Or none of it:** L gives a plain full-screen list.

## A better browser

- **Favourites** (16 files or folders) and the last 8 things you opened, kept on the card after you switch off.
- **Find** a file by typing part of its name, and **sort** by name, newest or biggest.
- **Long file names** on the info line.
- **Settings are saved:** colours, sound output, sort order, layout, and whether to start in the last folder.
- **A tidy card.** Only `VZDOS.VZ` and `SHELL.VZ` stay in the root. Everything else lives in `SYS`.

## Utilities

![Test screens](showcase/sheet-3-tests.png)

- **Joystick, NES and SNES pad test.** Lights up every direction and button, draws the last half second, and points out stuck
  controls, opposites at once and noisy wiring. It can switch the loader's own pad socket on or off (`JOY` / `NOJOY`).
- **RAM test and memory map.** Tests every byte a program can reach, 74K on a VZ300 and 84K on a VZ200, while it all keeps
  running, and puts back what was there. It names a bad bit by address, bank and bit number.
- **The loader's 128K.** Press M to see which parts of it the VZ can reach.
- **BASIC, the DOS command line, music and help**, each one key from anywhere.

## VZ-ED 1.1 comes with it

- Press **E** for a new text file, or RETURN on any `.TXT` file to open it. CTRL+Q brings you back to where you were.
- Drop-down menus, word wrap, find and replace, undo, cut and paste, PDF export, printing, a hex viewer and files up to 64K.
- Its files live in `SYS` with everything else.

![VZ-ED and music](showcase/sheet-4-vz-ed-and-music.png)

## VZDOS 2.40: safer cards

Ben Grimmett's VZDOS 2.32 is the heart of all this, and 2.40 fixes the card bugs we found in it:

- **`SAVE` could damage a card.** On a partitioned card, which most are, it could write over the root folder and still say
  `SAVED!`. Some file sizes made it write all over the card. Both are fixed, and a full card or folder now says so.
- **Big cards work.** Files past the first 8 GB can now be read.
- **More files load:** long ones on partitioned cards, and read-only ones, which used to be `NOT FOUND`.
- **Your games don't change.** Every entry point they use is where it was.

If you have used `SAVE` with 2.32, copy your files off, format the card and start fresh. The full list is in
[VZDOS-2.40.md](VZDOS-2.40.md).

## Still here

MIDI, MOD, PT3, PSG, S3M, XM and VGM music through the VZ's own speaker, as three voices and drums, with bars, scope, piano
roll and tracker views.

## Specs

| | |
|---|---|
| Needs | VZ300 or VZ200, BennVenn SD loader + 128K, FAT32 card |
| Processor | Z80 at 3.5 MHz, all in assembly |
| Screen | standard 6847: 128x64 in four colours over 32x12 text, switched mid-picture. No hardware mods |
| Folders | up to 250 entries each |
| Download | one zip, unpacked straight onto the card |
| Tested | on a real VZ300, and as a VZ300 and VZ200 in VZonPC. Not yet on a real VZ200 |

**Download:** [`VZ-DECK-2.0.zip`](VZ-DECK-2.0.zip). `README.TXT` inside says what goes where and which old files to delete.

More pictures: [the browser](showcase/sheet-2-browser.png), [colours](showcase/sheet-5-colours.png), and single screens in
[`screenshots/`](screenshots/).
