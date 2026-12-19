# Next steps (after v0.2, 2026-12-18)

v0.2 is the full 14-scene adventure: 59 clips (64 max), 3371 pictures, 12.2 MB. All routes pass in vzemu
(`py tools/walk.py all`).

Gotchas:
- After changing `src/player.asm`, run the whole `tools/build.py`: the kernel in the .DAT is built against the
  player's addresses (ktail, slow, nextk). Reassembling only the player breaks it unless every address stays put.
- `build.machine()` rewrites `build/all.asm` with placeholder values: don't assemble from it afterwards.
- `sheets.py` and `film.make()` filter on scene file names (`knight`, `wyrm`), not on clip names.
- Item flags SWORD/SHIELD/RUBY/KEY/BLESS live in film/common.py; don't name a pose the same (the sword pose is SWORD_UP).

Ideas:
1. Art polish: the princess's cell close-up holds one drawing for 66 frames (needs more mouth and eye animation).
   The eye close-up's closed frames are plain.
2. Fragmentation: the extent table holds 149 pieces; a card with a gap every 8 clusters is too broken for 12 MB.
   It could move to the DOS bank after the DOS is done.
3. Run it on a real VZ300 with the BennVenn card.

## v0.3: staging in depth (planned 2026-12-18)

The user wants the film to play like a cartoon from any viewpoint, not a side-scroller. New tools:
`mockup/rig3d.py` (the hero as a 3D puppet using the same pose angles, a perspective camera, floors and
walls in depth) and `tools/sets3d.py` (rooms built in 3D). Scene 3 (crusher hall) is the first one restaged.

Shot plan (a mix in every scene: wide establishing, behind/over-the-shoulder, low and high angles,
head-on, close-ups, inserts; the move hint stays a green glimmer on the thing to go for):
1. Journey: aerial over the moonlit road as narration runs (fix: narration overran the clip); the wolf seen
   head-on out of the trees; low angle from the road as it leaps over the camera; EVADE from above.
2. Gate: low angle up the castle wall to the portcullis; skeleton's bone hand insert; skeleton rising seen
   past the hero's shoulder; portcullis falling from below (looking up at the spikes); DASH head-on under it.
3. Crusher hall: done (follow shot in, low angle on the block, behind as it drops, the dive from the passage).
4. Armoury: the axe-armour turns toward camera (3/4); duck seen from floor level as the axe passes over;
   sword on the rack, push in; the slash from a high angle.
5. Goblin: goblin close-up (done); the chase seen from behind down a passage; trapdoor top-down (done).
6. Mimic: the chest head-on, push in as it opens; strike over the hero's shoulder; key rising, close.
7. Knight: the ghost materialising, low angle; duel from a 3/4 high angle; the shield given, close.
   (fix: its lines overran the clips)
8. Fountain: overhead on the basin; the hero's reflection in the water as he drinks; potion insert.
9. Princess: close-ups and over-the-shoulder (done); the barrier falling from her side.
10. Bridge: high wide over the chasm; behind him running at the gap; low from below as he leaps over the
    camera; the landing crumbling, close on his heels.
11. Gargoyles: eyes (done); one dropping from the ceiling toward the camera; block/dodge from above.
12-13. Wyrm: creeping seen from among the coins (floor level); the eye (done); the snout over his shoulder;
    the lunge head-on into the lens; the Sunstone raised, low angle.
14. Dawn: the light flooding out over the hoard from above; the castle at sunrise, the pair from behind.
    (fix: the narration overran the clip)

## v0.3 done (2026-12-18)
Every scene is now staged in 3D (tools/sets3d.py rooms + tools/film/stage.py helpers): bridge over the abyss,
gargoyle vault, the wyrm's lair (3D coils/neck, billboard head), the dawn.  Narration re-timed (voice rate 1)
so no line runs past its clip.  62 clips, 14.5 MB, walk.py all passes (frag20, frag8, vz200, deaths).
Play-through: WYRMHOLD_v03_playthrough.mp4; angles montage: WYRMHOLD_v03_angles.png.
The wyrm's head is modelled in 3D (sets3d.head3d: z-buffered parts, hinged jaw, throat glow).
Ideas next: more light on the lair floor; a VZ check on real hardware.

## v0.4: move signs, attract sequence, lettering (2026-12-18)
- Move signs (tools/letters.py `cue`, painted by `Clip.paint_signs` in film/common.py): every clip with a move window
  shows a sign for each move it takes, at the edge it points to (left/right/top; down and fire at the bottom).
  It grows in `CUE_LEAD` pictures (12, ~0.5 s) before the window opens, with a soft chime; while the window is open
  it throbs and a bar under it runs down to the window's end.  Per clip: `Clip(..., signs=False | 'LF', lead=N)`.
  Signs are baked into the pictures (the kernel can't overlay), so the item variants TREASURE_S, KNIGHT_S, PLEA_K,
  GARG_S now have their own pictures instead of sharing (each shows only the moves it accepts).
- Lettering: letters.display (chiselled gilt capitals, 11 rows), letters.book (storybook face, capitals and small
  letters), letters.logo (the WYRMHOLD logotype; the O is the Sunstone).  No scaled 5x7 text is left on screen.
- Attract (film/s15_attract.py, built after the rest because its extracts borrow the game's pictures and sound):
  TITLE -> A_TALE -> A_DEMO1 -> A_HOWTO -> A_DEMO2 -> A_ITEMS -> A_DEMO3 -> A_CREDITS -> TITLE, about 75 s.
  Fire on any of them starts a game.
- The clip table is now 128 records (file sectors 1-4; PRE moved to $4800).  69 clips, 20.8 MB.
- walk.py: the table-loaded wait reads the title's sector from the .DAT; new route `attract`.  ALL PASS.

## Real VZ300 from VZ-DECK: garbage screen, then BASIC (fixed 2026-12-18)
The piece table (EXT, $D000) sits in the BennVenn's banked RAM above $B800. It was built before `OUT ($37),3` and used
after it, so if the loader left the other upper bank selected the table vanished: wrong sectors streamed (text mode,
a repeating pattern, then a crash). VZANITY kept its table at $7800, below the banks. Now the switch comes first
(label `dosdone`), so the table is built and used in the same bank. Checked in vzemu by forcing `out $37 7` at
dosdone (the old build failed the same way at card_type), and booting through the real VZDOS + VZ-DECK on cards
with 16K/32K clusters and an MBR partition (VZonPC: new `sdspc N` and `sdpart N` commands). walk.py all passes.
Rule: anything above $B800 must be written after the last bank switch.

## v0.5: real-VZ fixes, pacing (2026-12-19)

- **No joystick interface** (or the BennVenn's own switched off with NOJOY): the ports read as every direction held, so the
  game skipped the title and made every move by itself.  `start` now tests `$2C AND $29 AND $23` as Argosy does and, if all four
  directions show, turns `controls.k6` into RET.  Test with `joy 0 00` in vzemu.  `.` (the VZ's cursor-up) is also UP.
- **FAT16**: find_extents now walks FAT16 chains too (it used to trust the file was in one piece).  VZonPC has `sdfat 16`.
- **Loading page diagnostic** (1.5 s): `FAT32  SPC 0040  PIECES 0001` - card format, sectors a cluster, pieces of the file.
- **Speech**: sfx.say says "wyrm" as "werm" (the voices spelt it out).
- **Story clock** (film/common.py): scenes are written in story time; `S` = 1.5 pictures a story unit (env WYRM_STRETCH).
  Loops use `T(n)`, cue times / win / wend are story times, `P(t)` gives pictures, `beat()` / `jolt()` replace `i % n`.
  Attract pages are held `PAGE` = 1.5 times longer again.  Clips over 254 pictures are split by `film.split()` into
  NAME, NAME~2 ... (the window whole in the last part); walk.py presses moves in the window's part.
  The film is 32.7 MB.  build/build_log.txt must be the latest build's output (walk.py reads the clip numbers from it).
- **Big cards (from the silly season demo, Xmas26_VZ300)**: VZDOS 2.32 keeps only 24 bits of a sector number, so a file more
  than 8 GB into the card loads wrong from its 2nd sector on, and the DOS reports its start wrongly.  WYRMHOLD.VZ is now a
  one-sector stub (src/stub.asm, at $7B00) that opens WYRMHLD1.DAT, finds its full sector number by matching the first sector
  the DOS read, loads the player from the DAT's sectors 1-6 and leaves the file's start at FILE0 ($7F00).  DAT layout: magic,
  player (PSECS = 6), 128 clip records, kernel, clips.  Test with VZonPC's `sdspc 64` + `sdgap 262200` (files in sub-folders
  past 8 GB) and a VZ-DECK boot: the old build gives the bars and '@' screens seen on the real VZ, this one plays.
