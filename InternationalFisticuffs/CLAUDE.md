# CLAUDE.md: INTERNATIONAL FISTICUFFS!

Street Fighter II-style one-on-one fighter for a real Dick Smith VZ300 with the BennVenn SD loader and 128K SRAM.
All Z80 assembly; the art, film and voices are made by Python. Now at v1.4 (23 Dec 2026).
It was called RED DUST RUMBLE (files `RUMBLE.VZ`, `RDRUMBL*.DAT`) until v0.8.

## The person

- BPM is a retro collector, not a programmer. Explain results in plain words. He tests by playing and sends photos.
- Credits always read **VIBED BY BPM 2026**. Never "code by Claude" or similar in the game or its docs.
- He likes his games forgiving: lots of hits per life, unlimited retries.
- He wants progress saved both on his PC and in GitHub (`imbrendenmurphy-dev/VZ300-and-MIcrobee-games`, branch `main`, folder `InternationalFisticuffs/`).
- He judges the art hard, and it matters most to him right now. His own words are in `BRIEF.md`. Read it before art or gameplay work.

## Commands

```
py build.py              everything -> build/sd/FISTICUF.VZ, FISTDATA.DAT (makes film and voices if missing)
py build.py --code       only src/*.asm changed (5 s)
py build.py --media      remake voices and film (about a minute) after changing tools/voice.py, speaker.py, film*.py
py build.py --release    build, copy into release/, make release/FISTICUFFS-sd.zip (bump VERSION in build.py)
py tests/run.py [name]   all checks, or those whose name contains [name], in ../VZonPC/vzemu.exe, four at a time
py tests/run.py --levels [0|1|2]   how often a button-masher wins rounds (v1.2: Easy 100%, Normal 84%, Hard 17%; v1.1: 73, 12, 11)
py tests/run.py --balance --half|--half2     CPU against CPU, a table (each half under a minute)
py tools/arenas.py out.png [0-8 ...]         preview arenas; tools/fighters.py outdir: pose sheets
py tools/film.py --sheet out.png             contact sheet of the title film
py tools/showcase.py     showcase/: attract_*, game_* and the GIF (40 s; moments are picked by number, so check them after game changes)
py tools/attract_video.py  video/FISTICUFFS-attract.mp4 from power-on, raw 4:3 with borders (40 s; the MP4 stays off GitHub). Chapter times go in YOUTUBE.txt
py tools/sheet.py out.png COLUMNS a.png b.png ...   join screenshots
```

`build/` and `src/gen/` are generated and not in git. Never edit `src/gen/*`.
Look at a screenshot after any art or drawing change. Test scripts and pictures land in `build/test/`.
A new script must skip the film first (`FILM` in `tests/run.py`).

## What is proven, and what isn't

- v0.8 ran on BPM's real VZ300 and he thought it was brilliant, so the second high bank (`$37` bit 2) works there.
- v1.0 ran on his real VZ300 too ("just about brilliant"): the loader, film and voices work there. He reported two faults, both
  fixed in v1.1 but not yet confirmed by him: borders flickering black during the film, and hissy, quiet speech.
  On 23 Dec he played on hardware again ("brilliant, I love it") and reported: film skipped with no joystick interface, too hard even
  on Easy, title lettering. All fixed in v1.2, unconfirmed. He did not mention the borders or the speech.
  He then played v1.2 ("It's great!") and reported the film's H as a blob, no description of the keys, and prompts saying "B" for the kick
  button. Fixed in v1.3, unconfirmed. The buttons are PUNCH (FIRE, F, ;) and KICK (ARM, G, :) in everything the player reads; the code still says A and B.
  The emulated cards cover his own (30 GB, 16K clusters, files 28 GB in), SDSC, FAT16, slow and fragmented ones.
- Never measured on hardware: slow ticks, and joystick 2 (its up/down was faulty; he planned to fix it). CONTROL TEST shows it.
- Speech: Windows' recogniser got 0 of 25 v1.0 clips and about 16 of 25 v1.1 clips through a model of the speaker.
  His ears decide.
- VZDOS quirk found in the emulator: it cannot open a file whose first cluster number ends in $0000 or $0001. Copying it again cures it.

## Memory (full map at the top of `src/main.asm`)

| `$37` | `$4000-$67FF` | `$B800-$FFFF` | used for |
|---|---|---|---|
| 3 | fighter A | normal: portraits, voice buffers, arena, shifted arena, clean view | backdrop work, voices, film |
| 7 | fighter A | second bank: fighter B, draw tables, code overlay `$E800` | everything else |

Room left at v1.4 (the build prints it and asserts it): always-visible code 704 bytes, variables 46, front overlay 2,082, fight overlay 1,077.
Fighters: 10,240 bytes each at most.

## Rules that prevent crashes

1. Code or data used while `$37=3` must be below `$B800`. That includes strings: `show_msg` copies its text first for this reason.
2. Overlay code (`front.asm`, `fight.asm`, `cpu.asm`) lives in the second bank, so it may not switch banks itself, and one overlay can't call the other.
3. Anything the interrupt touches must be in low memory.
4. VZDOS is called only by `stub.asm`. The game reads the card itself (`card.asm`) with interrupts off. `quit_to_sd` restarts the machine.
5. The interrupt must wait for field sync to end before `EI`, or it re-enters.
6. The screen is composed in the shadow screen and copied at the top of field sync. Don't draw straight to `$7000` in a fight.
7. No reset button on a VZ: always leave a way back to the SD menu.
8. The film overwrites the arena area: `stage_cur` must be `$FF` afterwards.
9. `flash_t` must be set to an EVEN number, or the wrong palette stays.
10. `voice` freezes the game while it plays. If the player needs to act, pass C=1 (stick) or C=$10 (fire) so they can cut it short.
11. The voice and film loops are cycle-counted and generated (`tools/voiceplay.py`, `tools/filmplay.py`). Don't edit their output.
12. Every byte written to `$6800` must have bit 3 set in graphics mode, or the 6847 goes to text and the top and bottom borders
    turn black. The film's sound bytes ARE latch bytes, so its player must never read past them, however late the card is.
13. Test streaming with card delays (`sdlat 6000 500`, `sdspi 13`): an ideal emulated card hides these faults.
    Keep a NOP between `OUT (SPI),A` and `IN A,(SPI)`.
14. Set `copy_full` only when the picture has changed. The interrupt copies it in two halves, because 64 rows in one field cause snow. Check with vzemu's `snow`.

## Input

- Pad bits: 0 up, 1 down, 2 left, 3 right, 4 A, 5 B. Active low on the ports.
- Joystick 1: directions `$2C`, A `$2E` bit 4, B `$2D` bit 4. Joystick 2: directions `$29` AND `$23`, A `$2B` bit 4, B `$27` bit 4.
  His interface doesn't show plain up/down on `$2E`/`$2B`. Don't "simplify" this to the standard ports.
- With no interface fitted the ports read as rubbish, often as buttons held. A stick counts only after `JOYREST` fields at rest
  (`joy_trust`); the film and voice players are told which sticks are there. Any new code that reads a port must do the same. Test: `run.py nojoy`.
- Keyboard rows: bit 0 is the LAST key of the row (`$68EF` = M SPACE , - . N as bits 5-0).

## Code map

| File | What's in it |
|---|---|
| `src/main.asm` | memory map, equates, include order. `TOURSTART` = 7 or 8 jumps to Sable or the ending for testing; set it back to 0 |
| `src/stub.asm` | `FISTICUF.VZ`: one sector; finds `FISTDATA.DAT` through VZDOS and loads the first part |
| `src/boot.asm` | start-up and hardware checks (red error screen) |
| `src/card.asm` | reading the SD card directly: card types, FAT walk (`EXTS`, up to 120 pieces), sector runs |
| `src/load.asm` | overlays, fighters, arenas, screens; the title film player |
| `src/voice.asm`, `tools/voiceplay.py` | announcer and theme player: finds the clip; the 27-level player itself, at `$C800` (the film overwrites it) |
| `src/sys.asm`, `snd.asm`, `data.asm` | interrupt, input, frame timing, sound effects, arena copying |
| `src/gfx.asm`, `render.asm`, `shared.asm` | sprites, text, HUD; one tick's picture; portraits and helpers |
| `src/fight.asm` | fighter records (`F_*`), states (`ST_*`), moves, hits, throws, combos, finishers |
| `src/cpu.asm` | CPU opponent: sees you 10/6/4 ticks late, reaction dice, then each fighter's weighted habits |
| `src/match.asm` | match and round flow, announcer calls, pause, demo |
| `src/front.asm` | title, select, world map, versus card, result, ending |
| `tools/fighters.py` | **the roster**: bodies, costumes, poses, move data, CPU habits, finishers |
| `tools/arenas.py` | **the nine arenas**, one function each, with two animation phases |
| `tools/portraits.py` | **the big faces**, normal and battered |
| `tools/screens.py` | full-screen pictures, and every fighter's nickname, quotes and ending words |
| `tools/film.py`, `filmplay.py` | the title film: its scenes and music, and its encoder |
| `tools/voice.py`, `speaker.py` | announcer clips and country themes; the speaker encoder |
| `tools/pack.py`, `datafile.py` | build the parts and `FISTDATA.DAT` with its directory `gen/dir.asm` |
| `tools/mktables.py` | unrolled sprite blitter, lookup tables, effect shapes |
| `tools/z80asm.py` | the assembler. No macros; a global label inside a routine ends the scope of its `.local` labels (use `routine.local`) |

`archive/` (only on BPM's PC, not in GitHub) holds v0.8 (source and release), its emulator and test scripts, and one-shot edit scripts that must not be run again.

Leftovers, only partly used: `tools/art.py` (skeleton renderer and font are used; its old Flick/Dusty output isn't),
`tools/stage.py` and `tools/worldtour.py` (drawing helpers are used; their old arenas aren't), `floor_names` in `gfx.asm`.

Logic runs at 25 ticks a second (two fields); all move timings are in ticks. Positions are in quarter pixels.

## Art rules

- Big lettering is drawn by hand (`BIG` in `screens.py`, `CAPS` in `film.py`). A shrunk font fills in the holes, and he notices.
- 128x64, four colours, pixels 1.5 times taller than wide. Palette 0: green, yellow, blue, red. Palette 1: buff, cyan, magenta, orange.
- Player 1 is colour 2, player 2 is recoloured to colour 3 by table. Sprite colour 3 is the outline and is drawn as screen colour 0.
- Arenas are 192 wide. Rows 0-9 are the HUD; rows 10-16 never scroll; the floor starts at row 47; feet are on row 58.
- Dithers repeat every 2 pixels across, because the camera moves in 2-pixel steps.
- No heavy ruled line where wall meets floor. BPM specifically disliked it.
- Only frames in `SHIFTED` (and travelling specials) have a 2-pixel-shifted copy; the others snap to a 4-pixel grid to save memory.

## Open items, most useful first

1. BPM's verdict on v1.3: controls screen, film captions. From v1.2: film and keys with no joystick interface, difficulty (`ai_*` tables in `cpu.asm`, `ease_dmg` in `fight.asm`), title letters. Also borders and speech.
2. No in-fight music. His taste: gritty, separate notes, not screechy.
   The seed is the R register at start-up (v1.4). The first demonstration fight after power-on always has two different fighters in a palette 0 arena (he asked for this, for YouTube); later ones may use either palette, which he is happy with.
3. Best score is lost at power-off (nothing is ever written to the card). No bonus stage.
4. Balance, CPU against CPU: Dusty wins least (about a quarter of rounds) and Sable most (about 80%, on purpose).
5. Four arenas (`oia`, `kyoto`, `mercado`, `jaipur`) use palette 1. He has said it is "okay for occasional levels, not for everything".
   The weakest arenas are Palace of Winds (`jaipur`) and the big top's canvas.
6. Poses can hop 2 pixels when a fighter stops or is pushed back while blocking.
7. The public package is `BLURB.md`, `BLURB_SOCIAL.txt`, `YOUTUBE.txt` and `showcase/`. Update the figures in them with each release.

## Git

`main` is shared by about 80 projects that change often: stay inside this folder, `git pull --rebase` before pushing, and never force-push.
History and reasons for past decisions are in `DESIGN.md` (section 16 is current; the rest is history).
