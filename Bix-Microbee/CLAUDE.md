# Bix the Bilby: Star Digger (Microbee Premium Plus)

Notes for Claude Code picking this project up. The README is for players; this
file is for working on the code.

## The owner and how they work

- BPM: a retro collector who plays, tests and directs. Not a coder: they know
  some BASIC and Z80, so explain changes in plain words, not in register talk.
- Tests on a real Microbee Premium Plus (1MB, 32K PCG) with an amber mono
  monitor. Disk images are loaded from SD: boot `release/BIX.DS8`, type `BIX`
  at `A>`, press M for mono.
- Credits read **VIBED BY BPM 2026**.
- The title reads "BIX the Bilby: Star Digger". Never call the Microbee
  version "The Lost Levels" (that was the VZ sequel's name; this is the only
  Microbee Bix), and keep the title screen modest (no "5 worlds 20 stages",
  no "for the Microbee").
- FPS is king; colour clash takes the shine off. Hates instant death. Likes
  slow, suspenseful in-game music: short blips per note.
- Commit and push only when asked. Save to GitHub means commit and push the
  whole repo (`vz300-and-microbee-games`, branch `main`; other projects get
  pushed there too, so fetch and merge first).
- After a change worth testing, rebuild and copy `build/BIX.DS8` to
  `release/BIX.DS8`.

## Build and test

Needs Python 3 with numpy and Pillow; gcc for the emulator (`tools/mbee.py`
compiles `tools/emu/*.c` into `libmbee.so` on first use: Linux, macOS or WSL;
native Windows would need the loader changed to build a .dll).

```
python3 tools/fixjr.py         # build everything into build/ (turns out-of-range JRs into JPs and rebuilds)
python3 tools/bench.py         # fixed course over stages 0, 5, 13, 17: frames a second (compare builds with this)
python3 tools/alltest.py DIR   # every stage, six places each, every boss beaten by script; screenshots to DIR
python3 tools/alltest.py DIR 0 4 7   # just some stages
python3 tools/prof2.py 0 230   # where a frame's T-states go, by routine (stage 0, 230 frames)
python3 tools/run.py DIR       # title screen and a few shots
```

`tools/tour.py` has `Bot(stage=n, mono=False)`: `b.go(keys, frames)`,
`b.shot(png)`, `b.warp(tx, ty)`, `b.v('name', size)`; `b.pp` is the emulator
(`peek`, `peekw`, `watch(pc)` + `events()` for timelines, `prof()` /
`prof_map()` for per-PC T-state profiles). A watch on an address below 8000h
can hit code in any lower-window block: use upper (engine) addresses or a
map-block jump-table entry (0, 3, 6, 9...) to tell frames apart.

Always check a screenshot after an engine change: several bugs this project
had (blank soil rows, garbage sprites) only showed in pictures.

On this Windows PC (folder `Documents\Bix Microbee`): Python is `py` (3.13, numpy
and Pillow installed); `py tools/fixjr.py` builds. The Python emulator tools
(`bench.py`, `alltest.py`, `tour.py`...) need `libmbee.so`, which does not build
here: test with the shared uBonPC emulator instead (`ubemu.exe`, see the global
CLAUDE.md), which is raster-exact and reproduces the real machine's glitches.
`ubemu` reads plain numbers as decimal: write addresses as `$9444`.
Useful checks with it:
- `py tools/ubbench.py [DISK SYMDIR]`: frames a second over the five demos (25 s;
  Dec 2026: 21.8), and whether each still ends as recorded. Use it, not bench.py.
- `watch F000 FFFF` logs every video write with the beam line (`line` counts
  from VSYNC: picture lines are 32..281, blanking 282..311 and 0..31).
- `py tools/ubtear.py LOG` (LOG = ubemu output with `watch $9422 $9423; watch
  F000 FFFF`): cell writes made behind the beam (= a visible glitch) and their
  fields. The level's own set-up (display off) shows up in the first ~30
  fields after SPACE; ignore those.
- Game-block addresses move with every build: look them up in
  `build/main.sym` (e.g. `startstg`: `pokeb 4 $<addr> n` before SPACE on the
  title starts at stage n; `frame` is the frame counter for frame rates).
- `py tools/ubclobber.py LOG`: sprite cells whose bank the fill overwrote in
  the same update (shows scenery where Bix should be). Run it with ubtear.
- `py tools/demosearch.py`: how each attract demo ends (x, y, health, stars...),
  poked in from `tools/demo.py` without a rebuild; `g_dtest` plays them.
  `tools/demosearch_run.py STAGE...` beam-searches recordings.

**After any engine, level or logic change run `py tools/ubstress.py DISK SYMDIR`
and `py tools/ubzig.py DISK SYMDIR`**
(SYMDIR = a folder with that build's main.sym and map.sym; `SEED=n` for other
random play): all 20 stages, ten deaths and respawns in each, random play, and
after each bit the WHOLE screen (codes, banks, PCG shapes, colours, status line)
compared with the level's cell map (`tools/ubcheck.py`). It must say 0 wrong and
0 hangs. ubtear and ubclobber only look at when things are written: they passed
while checkpoints respawned into garbage. Cells under sprites are not compared:
look at pictures for those. `ubzig.py` (2.5 min; `SEED=n`) plays as a person
does, running one way, turning, back, hopping and digging: random keys hardly
ever turn back and forth, and three faults only showed that way (Dec 2026, from
the owner's picture). It also prints the most cells one slot had on show (plain
earth: up to 600) and the fewest free slots. 1-1 and 1-2 with heavy digging can
run out of slots: there "wrong {'shape': n}" with "no slot" above 0 is the
stand-ins (below), expected; every other stage must be 0 wrong. In bash heredocs `\r` can lose a backslash and BIX
then never starts: check that the game is really running.

The showcase pictures and GIF are from uBonPC (`screen F 1 colour picture native`,
a picture every 4 fields, doubled down); BLURB.md has the specs and the memory map.

## Layout

- `src/engine.asm` (upper 32K, 8000h): start-up, stage load, the frame
  (`e_frame`, `e_present`), sprites (`sprite`, `spr_draw`, `getbuf`, `blast`),
  `e_upload`, `qdb_load`, input, `vpoll`.
- `src/map.asm` (block 5, lower window, entered by the jump table at 0): the
  quad engine: scroll steps, `col_draw` / `row_draw` / `m_cell`, slots,
  recolour pass (`m_mixed`), `m_present` / `m_show`, status line, `m_snap`.
- `src/front.asm` (block 4): the title (picture from `tools/title.py`, tune
  from `tools/tmusic.py` on a 3-voice player ported from the VZ title), the
  high scores (BEST STAR DIGGERS, initials typed after a game) and the attract
  demos (`tools/demo.py`: 1-1, 2-1, 3-1, 4-1, 5-1 in turn, `demo_i`). Title and
  tune -> demo -> scores -> next demo -> title ... SPACE at the title or the
  scores starts a game, in a demo it goes to the title. The recordings depend
  on the game's logic and the level data: after changing either, run
  `py tools/demosearch.py` (each should end with 3 health) and search again
  (`tools/demosearch_run.py STAGE`, about 15 minutes) if one has gone wrong.
- `src/game.asm` + `src/logic.asm` (block 4): game flow, camera, HUD, Bix and
  the enemies (`logic.asm` is generated from the VZ source by `tools/port.py`).
- `src/hw.inc`: memory map and constants. `src/vars.inc`: upper variables.
  `gen.inc`, `stgtab.inc`, `engsym.inc`, `tunes.inc`, `sprtab.inc`,
  `loadfiles.inc`, `proglen.inc` are generated by `tools/build.py`.
- `tools/data.py`: the 20 stages from the VZ level files in `tools/vz/`
  (`level1`, `levels2`, `levels3` = Lost Levels); `tall()` turns a 12-tile VZ
  level into 16 tiles. `tools/night.py`: night tiles, sky painting, quads,
  stage blobs. `tools/font.py`: the bold font and HUD glyphs.
- RAM blocks: 4 game, 5 map code and tables, 7 the cell map, 6/21/22 the quad
  picture cache, 8-15 stages, 16-20 sprites. Only blocks 4..22 may be written
  while CP/M is alive (loader).

## How the engine works (short)

- Screen: 40x25 of 8x10 cells (320x250, PAL, 312 lines). Row 0 status line,
  24 playfield rows. No interrupts: the vertical blanking is polled
  (`vpoll`; `mpoll` in map loops also uploads slots when the middle blanking
  is seen). Video RAM can only be written in blanking: the 6545 holds the CPU
  to the end of the line otherwise (the emulator models this; it is what
  makes overruns so costly).
- Quads: each screen cell shows a 2x2 block of world cell glyphs at one of 12
  offsets (4 across x 3 down: 0/3/7 lines) = PCG bank 0-11. 127 slots
  (codes 80h+slot) with refcounts and a free ring (each slot in it at most
  once: bit 0 of M_SLFL). A fine scroll step = PUSH-fill of 960 attribute
  bytes; a coarse step = start address + one new column/row.
- Slot pictures live in the record cache (blocks 6/21/22, 136-byte records);
  `qdb_load` only notes where (SLRA/SLRB at EE00h/EF00h); `e_upload` sends
  them to the PCG straight from there; sprites read backgrounds from there too.
- Cells whose ink differs between offsets are in per-column bitmaps
  (M_COLMIX across, M_VMIX down); `m_mixed` recolours only cells whose ink
  really changes.
- Sprites: a private glyph per touched cell, two PCG pools (banks 14/15)
  taking turns, buffers 16 bytes at C000h, CELLMAP indexed by ring offset
  (D000h, 2K).
- A frame is 2 fields: logic, `e_frame` (scroll, queue, recolour, sprites,
  restores, `M_PRESENT`: uploads/blast in the middle blanking if in time),
  `e_present` (`M_SHOW`: start address, status line, fill, colour flips,
  cell flips in the second blanking).

- The show's budget (Nov 2026 fix for the real-machine glitches): the
  blanking is only 62 lines (13,400 T) and a running frame needed ~72, a row
  step ~80; the overflow landed at the top of the picture, where every write
  also costs a whole line (the CPU is held), so 10 lines over became 30-100
  lines of torn picture. Now: (1) if the middle blanking is missed, the
  sprites' glyphs (`blast`) and new slots' pictures go to the PCG straight
  away during the picture (hidden pool / unused slots, so invisible; slow but
  it is time the CPU spent waiting anyway); (2) `m_show` never starts a frame
  that will not fit; (3) the screen is shown in two halves, top first, so what
  spills over is below the beam.
- The two lists (Dec 2026 speed-up, 19.75 -> 21.86 fps over the demos): flips
  go straight into FLIPL (A000, screen rows 0-12) or FLIPB (B400, rows 13-24)
  as they are made (`list_sel`, `row_sel`; `lsel` says which is in use; nflip
  counts both), each in the order playfield, sprites, restores. Show order:
  HUD, fill rows 1-12, all colour flips (CFLIPL), FLIPL, fill rows 13-24,
  FLIPB. A frame that is ready just after the second blanking began (`fresh`)
  still uses it if `fits` says so (FITMAX lines: lateness + HUD + half the
  fill + flips); without that test about 1% of frames tore.
- A change that finds no room in its list sets `flost` and `e_frame` draws the
  whole picture again (counted in `nmend`; 0 in all tests). Cells that get no
  slot (more than 127 quads on show: 1-1, 1-2 after a lot of digging) borrow
  the slot of the cell to the left, above or right (earth by earth, not a
  hole) and go on a list (`starve`, 110 places) to be tried again two a frame
  (`m_retry`); if the list overflowed, the whole picture is drawn again once 24
  slots are free (`stv_over`).
- Slot counts are 16 bits (M_SLREF + high bytes at M_SLREFH): plain earth fills
  300-600 cells, and with 8 bits a count of 256 read as 0, the slot went to
  another quad and the earth showed tree trunk (the owner's zig-zag glitch, in
  the first release too).
- `m_scroll` steps up/down first, then across: a cell changed twice in a frame
  must go into the same half's list both times (else the older flip, in FLIPB,
  is shown after the newer, in FLIPL). A new column's cell that already shows
  its quad still gets its two-ink bits (`mc_bits`), else it kept a wrong colour.
- Self-modified code to mind: `mc_ph`/`mc_ia`/`mc_ih` in `m_cell` (set by
  `ink_base`), the line jump in `spr_draw`, `getbuf.port` (set in `sprite`).
  `blast` and `e_upload` read through SP. `e_input` skips keys whose action is
  already held and reads X Z M and S ESC on alternate frames.
- `spawn_scan` in `logic.asm` is edited by hand (it relies on the records being
  sorted by x, `night.py`): running `tools/port.py` would undo that.
- Speed ideas tried and dropped: recolour bits per step boundary (no faster),
  running the next frame's logic in spare time (no good clock for it),
  splitting row and column steps. Left: three or four bands instead of two
  halves (perhaps +0.25 fps).

- Colour clash (Dec 2026, owner's asks). Cells have an ink and a PAPER colour
  (high nibble): a buried star is yellow on the earth's colour. Its quads have
  flag 80h; at the phases where the star's cells show (`star_inks`) the ink is
  yellow and `rec_build` leaves earth and tunnel out of the picture. Mono keeps
  the dark pocket. A sprite over such a cell keeps its paper (`m_restores`).
- Enemies (Dec 2026): `tools/critters.py` has the ones redrawn at 16 x 20 (bull
  ant, magpie, bats, world 4's bird; they face right) and `lit`, for worlds 3
  and 4, whose VZ bodies are blue (blue was cut out as dark, and only scraps of
  them showed). Black at a sprite's edge is lost against the night: keep dark
  patches inside. The red walker in world 1 is a bull ant, not a dingo.
  `build.sprite_frames()` gives every frame for a contact sheet.
- `fit_painting` never thins the moon.
- The camera comes to rest on whole cells down (`cam_ytarget`: a multiple of 4
  VZ pixels = 10 lines), so whoever stands on something has cells of his own.
  Still shared: while the camera moves down or up, on slopes, in mid-air.

## Where it stands (Nov 2026)

- 20 stages + 5 bosses play through by script. Speed in
  uBonPC: up to 25 fps, the attract demos average 21-23 (`alltest.py`'s older
  model says 22.9-24.2).
- Slowest frames: vertical pans (a row of 40 cells + recolouring the
  two-ink cells as the offset moves down), and many new quads at once.
- Sprite cell: up to about 1,600 T to build, plus restore and PCG write.
- Tested on the real machine (Nov 2026): graphics glitched (the overflow
  above, also in uBonPC) and the music stopped after a life was lost (the
  respawn skipped the tune; now `respawn_tune`, and the music key's choice is
  kept in `mus_user`).
- Dec 2026, from the owner's picture of a garbled screen and halts: (1) the
  garbage was `m_snap` losing camx in `ink_base` (HL), so every respawn past
  the first screens was drawn at the wrong column and the next frame's list
  overflowed (in the first release too); (2) the halts were a crash of the
  November build: FLIPB lay on the end of FLIPL; (3) also fixed: the notch in
  the moon (quads listed before the painting was thinned), a stray character
  in the status line on diagonal scrolls, 5-1's log and lift rubbing out
  fixed tiles, buried stars leaving sky. The speed-up and the zig-zag fixes
  (16-bit slot counts and the rest) tested good on the real machine, Dec 2026:
  no glitches seen.

## Next, as discussed

1. Real-machine test results first (picture stability on PAL 312 lines,
   smoothness, sprites over scenery, sound, keys).
2. Option 1, which the owner leans towards: genuinely taller levels (e.g. 24
   tiles). The engine caps level height at 16 tiles (32 cell rows): the cell
   map, M_COLMIX/M_VMIX (4 bytes a column), `mx_masks` and `rowoff` all
   assume 32 rows. Then give each level an upper route (logs, ledges, star
   trails) and deeper caverns below, in each world's style, so the camera
   has reason to scroll. Keep the 116-quads-a-screen budget.
3. Still missing: logs and lifts move a whole cell at a time
   (`m_platcells` is a stub), particles, level clock, ending sequence.
   (Title picture, title tune, high scores and the demo were added Nov 2026.)
