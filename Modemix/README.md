# MODEMIX
### v0.1 · text, semigraphics and 128×64 graphics split every way · VIBED BY BPM 2026

A short demo answering "can MODE(0) and MODE(1) be split horizontally and vertically too?" Yes, with one
catch. Standard VZ300, no expansion. `release/MODEMIX.VZ`, 7.3K, runs at $8000. Engine and tune are OCTOCHROME's.
Keys `,` and `.` set the fine phase, as there (no number is shown).

| Part of the screen | Split |
|---|---|
| Top | MODE(0) text, green left and orange right of a moving split. The semigraphics row doesn't change: its colours don't depend on the colour set |
| "MODE 1 WINDOW" | MODE(1), a moving window of colour set 1 in the middle of colour set 0 |
| Strip 1 | MODE(1) left, semigraphics right, on the same scanlines |
| Strip 2 | semigraphics left, MODE(1) right |
| Strip 3 | a semigraphics window in the middle of MODE(1) |
| Bottom | MODE(0) text |

## The catch
- **Modes stacked** (one above the other): free. Full pictures and text.
- **Colour set changed along a line**, in either mode: free.
- **Mode changed along a line**: the 6847 shows the same video RAM row again on the next line. So:
  - a side-by-side strip is one row (32 bytes) repeated, giving vertical bars, not a picture;
  - the semigraphics side shows only the top half of its blocks, and text there would show only its blank top line;
  - to reach the next row it needs 3 lines with no mode change. Those are the thin dashed seams under the
    strips: semigraphics bytes seen as MODE(1) pixels.

## Build and checks
`py src/modemix/build.py` (from this folder; uses `src/octo/` and `src/tools/`, output in `src/modemix/out`). In vzemu, over 6,300 fields: every top split within 1 T of
its place, no video RAM access during the picture, no crash. **Not yet tried on a real VZ300.**
The row-repeat rule is how VZonPC models it, from photos of the megademo on a real VZ300; mode changes in the
*visible* part of a line are the least proven thing here.
