# THE SPILLWAY: the first minute of the canyon, playable

`release/SPILL.VZ` + `release/SPILLWAY.DAT` (27.7 MB), or `release/SPILL-sd.zip` with both. Put them in one folder on the card and run `SPILL.VZ`.

**Controls:** joystick 1, or Q / A up and down, M / , left and right; fire is SPACE, RETURN or the joystick button (hold it to keep firing).
The ship follows the gunsight across the canyon. Yellow arrows say which way to go round a pylon. Red balls can be shot, or dodged by sliding away.
Left alone it plays itself; fire starts a flight.

## How it works

- **The film** (`tools/canyon.py`) is 1,500 moments, each seen from 9 places side by side across the canyon: 13,500 pictures of 2 KB. The game reads one a turn, 25 a second, from the place where the ship is.
- **The enemies are not in the film.** Each is drawn alone, hidden where the canyon hides it, and rides in the same 2 KB as its picture. The game draws the ones still alive. Format: top of `tools/canyon.py`.
- **`src/main.asm`** start-up, the frame loop, the copy to the screen, the panel. **`card.asm`** V-MAX's card reader. **`draw.asm`** sprites, bolts, their fire, blasts. **`play.asm`** rules, demo pilot, sound.
- **A frame:** picture in, enemies, shots, rules, ask the card for the next picture, wait for the field sync, copy 52 rows, a little of the panel.

## Building and testing

`py build.py` (films the canyon again only if `tools/canyon.py` or the drawing tools changed: about a minute). `py tools/canyon.py sheet 100 200 ...` draws those moments.
Tests are vzemu scripts in `tests/`; run them from this folder: `..\..\VZonPC\vzemu.exe tests\demo.txt`. All of them at once: `bash tests/run.sh`. `tests/soak1..3.txt` fly with a random joystick; `tests/film.txt` + `tools/video.py` make the gameplay video.
