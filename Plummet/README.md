# PLUMMET

A marble, a very long way down, and not enough time. Six courses for the VZ300 / VZ200 with the BennVenn SD loader + 128K. The blurb, with pictures and tech specs, is in [BLURB.md](BLURB.md).

Unpack `release/PLUMMET-sd.zip` onto the card and run `PLUMMET.VZ`. In VZonPC: `..\VZonPC\VZonPC.exe release\PLUMMET.VZ --sd release`

**Get through a course's three sections before the clock runs out.** Each ends in a pipe: roll into its dark mouth. Falling off costs a few seconds and puts you back at the last safe floor. Red things are trouble. Finish a course and the next one opens; from then on you can start at any course you've reached. You have 2 minutes for the first course, a little more for most of the others; HURRY UP! comes at 20 seconds and again at 10. Left alone it shows the title, a film about the floors (KNOW YOUR FLOORS) and a demonstration of each course in turn.

| | Course | What's in it |
|---|---|---|
| 1 | The Steps | ramps, pistons, sinking floors, beetles |
| 2 | The Mill | belts, flails, lifts, gates, goo that grips |
| 3 | The Swell | half-pipes, bowls, a floor that rolls in waves, water, a jump |
| 4 | Glasshouse | the VZ's other four colours: ice, panes that come and go, domes |
| 5 | Upside Down | slopes pull you up, domes hold you, bowls throw you, bounce pads |
| 6 | The Long Drop | night, and huge falls that only goo or water will catch |

| Keys | |
|---|---|
| Joystick 1, or Q A M , | push the marble; choose a course |
| Fire, SPACE or RETURN | brake; start |
| C | which way is up. SCREEN: up is up the screen, so the course runs on the diagonals. SLOPE: the stick is turned an eighth, so right alone rolls down to the right |
| R | start again from the top |
| S | sound on / off |

**Each course's five best times, and how far you've got, are saved on the card**, inside `PLUMMET.DAT`. Copying a new version over it starts them again.

## How it works

- `tools/levels.py` holds the 18 sections and the bowl at the bottom (18); `tools/course.py` draws them (`SECTION` in the environment picks one; 99 is the title). `bash tools/render.sh 6 7` renders the pictures of the sections named, or of all. `py tools/look.py OUT.png` makes a quick sheet of a section.
- `build.py` makes the tables and the program. Each section has its own 18K of tables. `py build.py draft` builds before the pictures are rendered, with plain blue in their place. `CLOCKS` and `NAMES` are the courses' times and names.
- **Curved floors** are a cell's height plus one curve along x and one along y, 48 steps each, so the program only looks them up.
- **The title is a film with real sound:** `tools/chimes.py` is the music, `tools/titlefilm.py` films the same events (K = 0-7 side by side, then `join`). `film.asm` and `tools/kernel.py` are FOX FORCE FIVE's player. With the sound off (S) a silent title takes its place.
- **The film about the floors** is `tools/guide.py`: real runs (`py tools/bot.py N 9 0 0 0 save=build/pathN.npy`) seen from nearer, with captions and its own sound (`events`, then K = 0-7, then `join`; `sheet` and `wav` to check). It comes before every other demonstration, and is in the file twice, the second time silent for when the sound is off. Its big letters are drawn there too (`FAT`), and each name moves as its floor does (`manner`).
- **The camera** closes in and draws back along the way: `VIEWS` at the end of `tools/levels.py` says, for places on the course, how close, how far ahead it looks and how much further round it stands. It becomes `LOOK` and `ZOOM` in `course.py`; every picture carries how big the marble is in it (`camera` in `build.py`), and the marble's bigger pictures are in the section's tables (`bigball`). The rides begin and end at the same closeness. After a change: render that section and the rides at both its ends.
- **How it turns and how close it stays** (`course.py`): `SWING` widens the turns (45 degrees is square on to the stick). On narrow floor (`NARROW`: under about 3 cells, a wall counts as floor) it does not turn at all, as the stick's directions are fixed to the course: found on the real machine. `keep` then moves it over, or backs it off, so that every place the marble can be is on the screen. Close on platforms and curves (up to 1.8, like the guide film), far for ramps and leaps: the user's wish.
- **The marble** (`draw_marble`): if three or four places say nothing is in front of it, it is drawn in one go; the close-up size is stamped four dots at a time from 16 ready copies at `STAMP` ($FC00, made by `stamps` when a section begins). Otherwise a column at a time. `ground_shadow` in `build.py` works out its shadow on the floor for every picture (13 bytes at `BGROUND`).
- **Beetles** (`beetles` in `main.asm`): they shove when they touch (three radii), at most every 16 pictures, and that can be over an edge. Flails bat harder and reach further.
- **The ride through a pipe** is `tools/ride.py` (R = 0-17, from section R to R+1; K = 0-7, then `join`; `sheet OUT.png` to look). It brings the next section's tables along in its pictures. **Film it again after any change to a section's end or beginning.**
- `src/main.asm` is the game, `front.asm` the title, rides and best times, `over.asm` the course choice, the end of a course and the initials. `card.asm`, `load.asm`, `pcard.asm`, `boot.asm` and `stub.asm` are The Chamber's card code; saving is FOX FORCE FIVE's.
- The machinery changes the map as it moves. Every floor that drops by `RIM` or more at its edge has a bright line there, blocks included. Bubbles in the goo, rings on the water and the drips from their edges are part of the pictures; the ones round the marble are the program's (`drops`). Beetles and flails are part of the pictures; the program only knows where they are.
- `py tools/bot.py SECTION|all [SPEED DELAY SLIP SEED]` plays the real program inside vzemu; add `record` for the demonstrations (`src/demoN.bin`). **Record them again after any change to the movement, the sections or their tables,** then run `build.py` again.
- `bash tests/run.sh` runs all the tests, about a minute and a half. `tests/demo0-5.txt` play each course's demonstration through its rides, `end0-5.txt` finish a course and ride on, `film.txt` looks at the title, `guide.txt` and `guidekeys.txt` at the film about the floors, `hurry.txt` at the warning, `hide.txt` at the marble behind a block (its top must show over the edge in all six pictures).

## For publishing
`BLURB.md` (with tech specs), `BLURB_SOCIAL.txt`, `YOUTUBE.txt` and `showcase/` (attract and gameplay pictures, contact sheets, GIF). `tools/promo.py` makes the pictures and the film of the attract sequence from recordings (`tests/promo/`; `build/promo/sd` must hold VZDOS.VZ and the two game files). The moments it picks are fields of those recordings: look at the results after changing the game. On GitHub: `Plummet/` in VZ300-and-MIcrobee-games.
