# CLAUDE.md: INTERNATIONAL FISTICUFFS!

Street Fighter II-style one-on-one fighter for a real Dick Smith VZ300 with the BennVenn SD loader and 128K SRAM.
All Z80 assembly; the art is drawn by Python. Handed over from a Claude chat to Claude Code on 22 Dec 2026, at v0.8.
It was called RED DUST RUMBLE (files `RUMBLE.VZ`, `RDRUMBL*.DAT`) until v0.8.

## The person

- BPM is a retro collector, not a programmer. Explain results in plain words. He tests by playing and sends photos.
- Credits always read **VIBED BY BPM 2026**. Never "code by Claude" or similar in the game or its docs.
- He likes his games forgiving: lots of hits per life, unlimited retries.
- He wants progress saved both on his PC and in GitHub (`imbrendenmurphy-dev/VZ300-and-MIcrobee-games`, branch `main`, folder `InternationalFisticuffs/`).
- He judges the art hard, and it matters most to him right now. His own words are in `BRIEF.md`. Read it before art or gameplay work.

## Commands

```
py build.py              Windows (python3 on Linux/Mac). Needs Pillow. -> build/FISTICUF.VZ, build/sd/FISTCUF0-9.DAT
py build.py --check      build and compare with release/ byte for byte (passes at handover)
py build.py --release    build, copy into release/, make the SD card zip in build/ (bump VERSION in build.py)
python3 tests/run.py     automated checks in emu/vzemu.c (needs gcc or an existing emu/vzemu; --quick skips the speed run)
python3 tools/arenas.py out.png [0-8 ...]      preview arenas in real pixels, fighters standing in
python3 tools/fighters.py outdir               fighter pose sheets and block sizes
```

`build/` and `src/gen/` are generated and not in git. Never edit `src/gen/*`.
Before you start, run `--check` and the tests, so any later difference is yours.

Screenshots: `emu/vzemu build/FISTICUF.VZ -S build/sd -f 800 -i tests/scripts/tour.txt -s 290,700 -p build/n`, then
`python3 tools/shot.py build/n_0700.ppm out.png` (makes it 4:3). Look at the picture after any art or drawing change.

`../VZonPC/` in this repo is BPM's own Windows emulator, newer than this game and modelled on his real machine
(310-line fields, `joyif split` joystick wiring, real DOS option). **This game has not been run in VZonPC yet.** Its headless
runner is `vzemu.exe` with a different script format from `emu/vzemu.c`; see "headless" in its README.

## What is proven, and what isn't

- Emulator only (`emu/vzemu.c`): everything in v0.8. It has no ROM and fakes the DOS file calls, so it proves logic, not hardware.
- BPM said of v0.7 "it plays pretty good". He didn't say whether that was the real VZ300 or an emulator. **Ask before relying on it.**
- The riskiest assumption is port `$37` bit 2 (the second 18K bank at `$B800-$FFFF`), which holds fighter B, the draw tables and
  6K of code. RASTEST on his machine showed it switching; BIX saw no separate bank, but was testing `$4000`, which bit 2 doesn't affect.
- Never measured on hardware: slow ticks, and joystick 2 (its up/down was faulty; he planned to fix it). The title menu's CONTROL TEST
  and the `T` key in a fight show both. A photo of each is the most useful thing to ask for.

## Memory (full map at the top of `src/main.asm`)

| `$37` | `$4000-$67FF` | `$B800-$FFFF` | used for |
|---|---|---|---|
| 1 | SD DOS | normal | SD reads only |
| 3 | fighter A | normal: arena, shifted arena, animation list, clean view | backdrop work (`h0_on`) |
| 7 | fighter A | second bank: fighter B, draw tables, `fight.asm` + `front.asm` | everything else (`h0_off`) |

Always visible: `$7B00-$7FFF` stack and interrupt table, `$8000-$ADFF` code, `$AE00` variables, `$B000-$B7FF` shadow screen.

Room left at v0.8 (the build asserts all of these):
- always-visible code: 960 bytes (ends `$AA40`, limit `$AE00`)
- variables: 59 bytes (end `$AFC5`, limit `$B000`)
- banked code: 1,380 bytes (ends `$FA9C` of `$FFFF`)
- fighters: 10,240 bytes each; Sigrun is the largest at 9,826
- animation: 111 changed bytes per arena across both copies; the big top uses 110

## Rules that prevent crashes

1. Code or data used while `$37=3` (between `h0_on` and `h0_off`) must be below `$B800`. That includes strings: `show_msg` copies its text first for this reason.
2. Code in `fight.asm` and `front.asm` lives in the second bank, so it may not switch banks itself. Call a routine in low memory.
3. Anything the interrupt touches (sound data, input, screen copy) must be in low memory.
4. DOS calls (`load.asm`): `$37=1`, sector buffer `$F800`, 2.5K stack below it, interrupts ON during the call, `DI` straight after,
   `in_dos` set, nothing of ours in `$FA00-$FFFF` of the normal bank or below `$7AE9`. This recipe was found the hard way on the real
   machine (Graves 'n' Gargoyles, Dracula's Castle II). Don't change it.
5. The interrupt must wait for field sync to end before `EI`, or it re-enters.
6. The screen is composed in the shadow screen and copied at the top of field sync. Don't draw straight to `$7000` in a fight.
7. No reset button on a VZ: always leave a way back to the SD menu (`quit_to_sd`).

## Input

- Pad bits: 0 up, 1 down, 2 left, 3 right, 4 A, 5 B. Active low on the ports.
- Joystick 1: directions `$2C`, A `$2E` bit 4, B `$2D` bit 4. Joystick 2: directions `$29` AND `$23`, A `$2B` bit 4, B `$27` bit 4.
  His interface doesn't show plain up/down on `$2E`/`$2B`. Don't "simplify" this to the standard ports.
- Keyboard rows: bit 0 is the LAST key of the row (`$68EF` = M SPACE , - . N as bits 5-0).

## Code map

| File | What's in it |
|---|---|
| `src/main.asm` | memory map, equates, include order. `TOURSTART` = 7 or 8 jumps to Sable or the ending for testing; set it back to 0 |
| `src/boot.asm` | start-up and the three hardware checks (red error screen) |
| `src/load.asm` | SD loading, checksum and relocation of fighter blocks, error screen |
| `src/sys.asm` | interrupt, input, frame timing, sound player, arena row copying, background animation step |
| `src/gfx.asm` | sprite drawing, text, HUD |
| `src/render.asm` | one tick's picture: restore, shadows, fighters, whip/staff effects, projectiles, messages |
| `src/fight.asm` | fighter records (`F_*`), states (`ST_*`), moves (`M_*`, `MF_*`), hits, blocks, projectiles, taunts, finishers |
| `src/cpu.asm` | CPU opponent: sees you 8/5/3 ticks late, reaction dice, then each fighter's weighted habits |
| `src/match.asm` | match and round flow, pause, results, demo, control test |
| `src/front.asm` | title, select grid, world map, versus card, ending |
| `tools/fighters.py` | **the roster**: bodies, costumes, poses, move data, CPU habits, finishers |
| `tools/arenas.py` | **the nine arenas**, one function each, with two animation phases |
| `tools/pack.py` | builds the .DAT files, select picture, world map, `gen/roster.asm` |
| `tools/mktables.py` | unrolled sprite blitter, lookup tables, effect shapes |
| `tools/z80asm.py` | the assembler. No macros; a global label inside a routine ends the scope of its `.local` labels |

Leftovers, only partly used: `tools/art.py` (skeleton renderer and font are used; its old Flick/Dusty output isn't),
`tools/stage.py` and `tools/worldtour.py` (drawing helpers are used; their old arenas aren't), `floor_names` in `gfx.asm`.

Logic runs at 25 ticks a second (two fields); all move timings are in ticks. Positions are in quarter pixels.

## Art rules

- 128x64, four colours, pixels 1.5 times taller than wide. Palette 0: green, yellow, blue, red. Palette 1: buff, cyan, magenta, orange.
- Player 1 is colour 2, player 2 is recoloured to colour 3 by table. Sprite colour 3 is the outline and is drawn as screen colour 0.
- Arenas are 192 wide. Rows 0-9 are the HUD; rows 10-16 never scroll; the floor starts at row 47; feet are on row 58.
- Dithers repeat every 2 pixels across, because the camera moves in 2-pixel steps.
- No heavy ruled line where wall meets floor. BPM specifically disliked it.
- Only frames in `SHIFTED` (and travelling specials) have a 2-pixel-shifted copy; the others snap to a 4-pixel grid to save memory.

## Open items, most useful first

1. BPM's verdict on the v0.8 arenas hasn't come back. The weakest are Palace of Winds (`jaipur`) and the big top's canvas, which goes jagged at the edges.
2. Four arenas (`oia`, `kyoto`, `mercado`, `jaipur`) use palette 1. He has said palette 1 can be hard to read over composite video and is
   "okay for occasional levels, not for everything". Consider repainting one or two in palette 0.
3. Run the game in VZonPC with `joyif split`, then get real VZ300 results (see "What is proven").
4. Fighters have never been balanced against each other. Dusty's whip was too strong once and was weakened in v0.6.
5. Select-screen portraits have no outline. Poses can hop 2 pixels when a fighter stops or is pushed back while blocking.
6. The title credit line is blue on the speckled street and could read more clearly.
7. No in-fight music. His taste: gritty, separate notes, not screechy.
8. Not done: a proper release package (blurb, separate screenshots, showcase GIF), which he has asked for on other games.

## Git

`main` is shared by about 80 projects that change often: stay inside this folder, `git pull --rebase` before pushing, and never force-push.
History and reasons for past decisions are in `DESIGN.md` (sections 14 and 15 are current; 1-13 are history).
