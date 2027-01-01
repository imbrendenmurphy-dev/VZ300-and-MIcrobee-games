# VZ300 & Microbee Originals

Original games and demos for the Dick Smith **VZ300**, the **Microbee Premium / Premium Plus** and the **Sharp MZ-700**.

Vibed by BPM, 2026.

Each folder has:

| Folder | What's in it |
|---|---|
| `README.md` | What the game is, what hardware it needs, how to load it, controls |
| `release/` | The latest build, ready to copy to an SD card or boot as a disk |
| `src/` | Source code and build scripts |
| `screenshots/` | Pictures from the emulator |

## Hardware

- **VZ300 games** need a BennVenn SD loader with 128K RAM expansion. Copy the `.VZ` file (and any `.DAT` file next to it) to the SD card and run it from the loader.
- **Microbee games** run on a Premium / Premium Plus with PCG RAM. Boot the `.DS8` disk image, then type the program name at the prompt.
- **Sharp MZ-700 programs** load as `.MZT` files (for example from USB through a UniCMT).

ROM images for the machines and emulators are not included.

## VZ-DECK 2.0

[`VZ-Deck/`](VZ-Deck/) is the home screen for a VZ300 or VZ200 with a BennVenn SD loader: a split-screen file browser with favourites, a music player, joystick and RAM tests, the [VZ-ED](VZ-Ed/) text editor and a repaired VZDOS. Unzip [`VZ-DECK-2.0.zip`](VZ-Deck/VZ-DECK-2.0.zip) to the root of the card. See [what's new](VZ-Deck/BLURB.md).

## VZonPC

[`VZonPC/`](VZonPC/) is a VZ200 / VZ300 emulator for Windows that runs all the VZ games here. It emulates the BennVenn 128K SD loader and boots the real VZDOS and VZ-DECK from a PC folder. Saves go back to that folder. In fullscreen it has a live visualiser. It also comes with `vzemu.exe`, a headless test runner. See [`VZonPC/BLURB.md`](VZonPC/BLURB.md) for the specs and screenshots.

## Third-party code

The test emulator in some `src/tools/` and `tools/` folders (Forgotten Depths, Megademo, Ghost Hunter 2, Asteroids II (VZ300 and Microbee), Circus 2, Killer Tomatoes, Penguin 2, Tennis II, Microbee Australian Open Tennis, Star Blaster II, Panik 2, Kamikaze Invaders 2, Duel II, Hamburger Sam II, Robogeddon, Zephyr Zone, Kaboomerang, Starhive, REDBACK, FrillSeeker, Robot Riot 2086, Southern Cross, Stormbell, Spindrift, Ghost Hunter '26) uses a Z80 CPU core that looks like superzazu/z80 (MIT licence, https://github.com/superzazu/z80). It's used only for testing and isn't part of the games.
