# Club Soccer (VZ300)

![Club Soccer](showcase/showcase.gif)

A soccer game in the Kick Off / Sensible Soccer style, played on a sideways pitch, for the VZ300 with the BennVenn
128K SD expansion. By BPM, 2026. [BLURB.md](BLURB.md) has the features, tech specs and RAM map. More pictures are in
[`showcase/`](showcase/): `attract_*` is the title, menus and demo, `game_*` is play.

**To play:** copy SOCCER.VZ and SOCDATA.DAT (always both, from the same version) into one folder on the SD card and
run SOCCER.VZ from VZ-DECK. The controls are under [Running](#running).

The game has:
- A title screen and team select, loaded from the SD card.
- A sideways pitch, 248 × 105 pixels with the crowd and signs along its far side (goals left and right), that scrolls both ways a pixel at a time under the 128 × 64 screen. A radar slides up near goal.
- 22 players, a referee and a ball, at 25 fps with no snow.
- The match logic of an unreleased Microbee version.

## Building

`py build.py` (needs Python 3; Pillow only for the preview pictures). It writes two files:
- `build/SOCCER.VZ`: the game, machine code at `$7C00`.
- `build/SOCDATA.DAT`: the SD file the game loads at start-up, holding the packed pitch and the front end.

The build runs:
- `tools/gen.py`: the pitch, sprite templates, tables, font and teams.
- `tools/front_gen.py`: the title and team-select pictures, the title's tune and the team data.
- `tools/sjasmplus.exe` on `src/main.asm`, then `src/front.asm`, then `src/main.asm` again. The second pass of main fills in the SD segment lengths; nothing moves.

## Running

`VZonPC.exe build\SOCCER.VZ` loads SOCDATA.DAT from beside it. `py tools/showcase.py` makes the pictures and the GIF. Headless, from `build`:

```
vzemu.exe -e "sd .; spok $BLIT $DRAW_HUD; vz SOCCER.VZ; crash; frames 300; screen s.png 2"
```

`spok` tells the crash check that the screen copy, `restore` and `draw_spr` point SP at pictures on purpose (it keeps one range only).
They lie between `blit` and `draw_hud`; for the two addresses see `build/soccer.vzsym`, because the addresses move when the code changes.

**Title:** FIRE goes to the team select. Left alone for about 25 seconds, it plays a demo match
between two random teams. The demo ends on FIRE or at 10 minutes.

**Team select:** O and P choose your team, Q and A the computer's, and FIRE kicks off. There are
eight teams. The two sides always wear different shirts: the rival moves on if they clash.
A second player joins (or leaves again) with M or joystick 2's fire, and picks the right-hand team
with J and L. The labels change from YOU / CPU to P1 / P2.

**Options:** RETURN on the team select. Q and A pick a line, O and P change it, FIRE goes back.
- Match: 4, 6 (the default) or 10 minutes for the 90.
- Skill: the computer's players run an eighth slower (easy) or faster (hard) than normal. One player only.
- Sound: on or off.
They are kept until the VZ is switched off.

**Match:** Q A O P (or joystick 1) control your player nearest the ball, marked by an arrow over his head that flashes yellow and red. The ball is yellow with a blue shadow, trails dots when it is kicked hard, and flashes red while it lies loose or is on a line. **When he has the ball the arrow grows and stops flashing**, with a short blip as he wins it: FIRE will then always play the ball. He keeps it at his feet, so it turns and stops with him. Your team-mates play by themselves; your man only moves when you move him.
SPACE passes or shoots when you have the ball (or a pass is on its way to you, for a first-time kick); without it, SPACE slide-tackles. B (or the joystick's arm button) chips a lofted long ball the way you face, and aftertouch works on it too. You attack the left goal in the
first half and the right one in the second.
**Radar**: every player as a dot in his shirt colour, and the ball blinking. It slides up when the ball is near a goal, in the corner away from it. R changes that to always on (it swaps corners as play crosses half way), then to off, then back. It goes for goal celebrations and replays.
**Two players:** player 1 has Q A O P and SPACE (or joystick 1) and the left goal first; player 2 has
I K J L, M and N to chip (or joystick 2) and the right goal. Player 1's man has a yellow arrow over his head, player 2's a red one (both flash blue).
(On a real VZ two joysticks are best: the keyboard can't always tell three or more keys apart.)
Aftertouch, as in Kick Off: for a moment after your kick, left or right bends the ball and pulling
back (down) lifts it. Restarts are taken by the computer.

**Action replay:** after each goal, the last 4 seconds of play (up to the ball hitting the net
and a second of celebration) run again with REPLAY in the message bezel. FIRE skips it.

**Full time:** the score and shots, the winner jumping for joy and the loser sitting on the grass shaking his head (a draw: both stand, hands on hips).
FIRE (or 12 seconds) goes back to the title.

**The crowd** along both touchlines jumps for a goal (the score bezel stays up meanwhile so it can be seen).

**Sound:** a knock for each kick, the referee's whistle for restarts, three blasts at half time and
full time, and the crowd roaring for a goal.

## The match (ported from the Microbee)

| File | Contents |
|---|---|
| `src/title.asm` | The title screen and its tune (part of the front end, `src/front.asm`). |
| `src/ball.asm` | How the ball looks: its trail, and its colour. |
| `src/control.asm` | A player's man on the ball: who has it, FIRE presses kept for his next touch, the ball at his feet. |
| `src/game.asm` | Control and passing. Shooting and dribbling. Lofted balls and headers. Slide tackles and falls. Keeper dives, catches and punts. Throw-ins, corners, goal kicks and kick-offs. |
| `src/team.asm` | Marking, forward runs, tackling, keeper reach. |
| `src/people.asm` | Each person's target and movement, the AI thinking every 4th frame (keepers every frame). |
| `src/celeb.asm` | Goal celebrations: the scorer runs to the corner flag, team-mates jump about, the losers hang their heads, the referee points. |
| `src/flow.asm` | The clock (200 fields a minute), half time, full time. |
| `src/replay.asm` | The action replay. |

**Units:**
- The game works in square "iso" pixels, one VZ pixel being 2 wide and 3 tall.
- Positions and velocities are in 1/16 iso pixel, as on the Microbee.
- Distances on the pitch are scaled by 0.84 (the Microbee pitch is 380 × 556; ours is 318 × 465).
- Speeds and heights are kept.

**The goal:** 40 iso pixels wide, the Microbee's scaled. With the narrower 34 the keepers saved everything.

In AI-vs-AI test matches, the result is a few goals a game, about 20 shots, and a GOAL KICK, THROW IN or CORNER every minute or so.

## How it works

- **Memory:**
  - Code `$7C00`-`$B6DE`. The start-up code (unpacking, the generated `PATCH`, HUD, SD loading) is last and runs once; the per-match variables are laid over it.
  - Scratch variables at `$7B00`, the replay's frame record at `$7B80`, the stack `$B780`-`$B7FF` (28 bytes used).
- **Loading** (`src/sd.asm`):
  - At start-up the game opens SOCDATA.DAT through the BennVenn DOS calls (`$5F00` open, `$5F03`/`$5F09` read), as Argosy does.
  - Each 512-byte sector is "SB", its number, a checksum and 496 bytes. It bounces through `$7200` into its bank.
  - The packed pitch goes to upper bank 1 at `$B800` (unpacked before the pitch copies overwrite it). The front end goes to the second 10K bank (`$4800`).
  - The twin code (the radar, the sprite tables) goes to `$EADC` (`TWIN`) in both upper banks, past the pitch copies, so it is mapped whichever bank is.
  - A text screen says LOADING, or CHECK SOCDATA.DAT ON SD if the file is missing or damaged.
- **Front end** (`src/front.asm`, mapper 3):
  - It draws into `$4000` in its own bank and uses the game's blit, `wait_frame` and `read_input`. The blit's fixed top rows read `$4000` too.
  - The title (`src/title.asm`, art in `tools/front_art.py`): CLUB SOCCER over a night match. A player dribbles across, the ball bounces and the crowd hops on the beat, and PRESS FIRE blinks.
  - Its tune (`TUNE` in `tools/front_gen.py`) plays once, about 11 seconds: melody, an oom-pah accompaniment, claps and the referee's whistle. The player makes a two-voice sample every 180 T-states and copies 2 bytes of the moving picture between samples, so the animation never interrupts the sound.
  - Each team has a crest (`front_art.py`): a shield in its shirt colour, edged in its shorts colour, with its code and its animal (koala, bunyip, wombat, dingo, emu, goanna, mozzie, wallaby).
  - The full-time players are 20 x 24 drawings (`POSES` in `front_art.py`), stored as roles (skin, shirt, shorts, outline) and coloured in each team's kit: the winner jumps between two poses, the loser sits shaking his head, and a draw has both standing with hands on hips.
  - The backgrounds are run-length packed (`rle` in `front_gen.py`) and unpacked into `$4000` as they are drawn.
  - The team select redraws only what changes.
  - On kick-off it writes the match kits into `kit_cols` and the team codes for the HUD. Keepers and the referee wear the colour neither team does. The game then rebuilds the sprites.
- **Sound** (`src/sound.asm`):
  - `wait_frame` toggles the speaker while it waits for field sync, which it does anyway, so sound costs no game time.
  - `snd_tick` sets the period each frame, plus a random spread from the R register that turns a tone into noise.
  - Sounds come in bursts in each frame's spare time (15-20% of it), which suits a whistle's trill and a crowd.
- **Two players:** each player's control (input, side, controlled man, slide, facing) is a 14-byte
  block. The second player's (`p2blk`) is swapped in by `pswap` only while his man moves, plays the
  ball or heads it, and for his aftertouch, so the one-player code runs unchanged. It costs about 1%
  of a frame.
- **Wing play** (`src/wing.asm`, in the twin area; both sides, and a player's team-mates):
  - The two wide midfielders keep to the touchlines and run on ahead when their team has the ball. Out of shooting range, a man in the middle looks for one of them on one touch in four.
  - Out wide, a man runs down the line. Level with the box he either cuts inside to shoot (every other game minute) or goes on and crosses, sooner if he is closed down. The forwards and the far winger run into the box for it.
  - In AI-vs-AI matches the ball is out wide about a quarter of the time (it was never before). Some of the AI's shots and headers miss, which keeps the goals at about 3 in 75 minutes.
- **The crowd** (`crowd` in `main.asm`): after `set_view` the screen rows showing the crowd (pitch rows 0-8 and 98-103) are pointed one row lower, the two halves of the screen in turn every 4 frames, so the crowd bobs. It costs nothing in memory and a few thousand T-states a frame while it runs.
- **Changing ends** (`swap_ends` in `src/flow.asm`): side 0 of the players always attacks the top goal of the logic's pitch (the left one on screen), so at half time the two sides swap kits (and keepers' kits), the sprites are rebuilt, and your control moves to the other side. `swapd` credits goals and stats to the right team.
- **Action replay** (`src/replay.asm`):
  - Each frame `draw_spr` and `plot_world` (the sprites, the ball and its shadow) note what they drew, 3 bytes each, in `$7B80`. With the camera that is a 64-byte slot.
  - 100 slots (4 seconds) live in spare BennVenn RAM: 32 in DOS bank 1 (`$4000`) and 34 at the top of each upper bank (`$F780`).
  - While the ball is in the middle third, nothing near goal can happen within the replay's 4 seconds, so the count starts again and nothing is kept.
  - After a goal it records 25 more frames, then plays the slots back by redrawing them over the pitch.
- **Pitch on its side:** the match logic still runs on the Microbee's vertical pitch, in square "iso" units (x across, y from goal to goal). Only drawing turns it: VZ x = (iso y - 20) / 2 and VZ y = iso x / 4 + 14 (`vzx`, `vzy`). A true scale would be a third; a quarter lays the pitch flatter, as seen from a stand, so the far touchline and the signs are on screen from midfield. Heights stay at a third (`DIVT` at `$4900`). The stick is turned to match (`turn`): screen right is world down. The camera, culling and arrow follow. In play the camera aims a quarter of the ball's speed ahead of it (up to 24 pixels) and keeps that point within the middle 32 pixels. Up and down, it holds a ball in the centre low in the view (row 47 of 64), with the signs at the top.
- **Radar** (`rad_tick`, `rad_rows`, `radar`, `radar_init` in the twin code):
  - In the screen copy's bottom 15 rows each half has a second `ld sp`, so the first or the last 8 bytes of a row can come from the radar (`$4600`, 8 bytes a row) instead of the pitch. That costs 300 T-states a frame and no copying. `rad_rows` sets those addresses; while the radar slides, its top rows sit on the screen's bottom rows.
  - Each frame three players' dots (and the ball's) move: the old pixel goes back from the empty radar (`$4700`), the new one is drawn from tables (`$4800`). A dot is 16 × 24 iso pixels.
  - It costs about 1% of frames at full speed.
- **Pitch:**
  - Generated by `tools/gen.py` (248 × 105: 10 rows of crowd and 7 of signs (`ADS`) along the far side, 6 of crowd along the near one, nets 6 pixels deep).
  - Unpacked at start-up.
  - Then copied four times into the BennVenn's two upper banks (`$B800`), each copy shifted one pixel more, for one-pixel sideways scrolling.
- **No back buffer:**
  - The people and the ball are drawn straight onto the pitch copy being shown. Each saves the 2 × 5 bytes it covers. Sprites are read, and the saved bytes put back, with POP.
  - After the screen copy, everything they covered is put back, last first.
- **Screen copy:**
  - 2K by POP/PUSH, 16 bytes at a time, finished in the 26,900 T-states between field sync and the first picture line.
  - All 64 rows come from the pitch window. Code generated at start-up (`PATCH`, `$4300`) rewrites the copy's 128 source addresses each frame (about 3,500 T-states).
- **Bezels** (`bezel` in `main.asm`):
  - The HUD (`$4000`, 7 rows) is two bezels: the teams, score and clock on the left half, the message on the right.
  - Each slides down a row a frame by pointing the copy's top rows at the HUD's last rows instead of the pitch, so it costs a few hundred T-states.
  - The score drops only when play stops: while a message is up (kick-off, throw-in, corner, goal kick, goal, half time) and during goal celebrations. It stays 40 frames after, then slides away, so open play is never covered. The message drops while there is one.
- **Sprites:**
  - 5 × 5 templates (22: standing and running to the screen and to the right, slide, kick, dive, hold, throw, header, fall, celebrations, referee) in `tools/gen.py`. The ones facing left are mirrored as they are built.
  - A man faces the way he last ran (`face_dir`, `face_map`): right, left, or to the screen when he runs straight up or down it.
  - Built for each match into masked, pre-shifted copies (`$4A00`). Each of the 5 kits has only the frames it is drawn in (`TEAM_F`, `KEEP_F`, `REF_F`), 92 in all; there is room for 3 more. `spr_addr` in the twin area finds them, and a frame a kit lacks falls back to a near one.
  - The front end can't be reloaded from SD to make more room: VZDOS lives in DOS bank 0, which the sprites overwrite. vzemu's built-in DOS traps would hide that.
- **Timing:**
  - Field sync (`$6800` bit 7) is polled between pieces of work.
  - A frame normally takes two fields; if one runs late, `dt` (the fields it took) keeps the game speed right.
  - The screen copy always starts at the top of a sync that `wait_frame` saw begin.
  - People far from the ball (96 pixels or more) think every 8th frame instead of every 4th. The two chaser searches run on different frames. Those near the ball are unchanged.
  - People well off the screen are dropped before any projection.
  - Over ten seeded matches with random input (`cd build; bash ../tools/bench.sh`): 2 fields on about 82% of frames (an earlier top-down build: 85.5%). No snow after loading (the sector bounce through video RAM snows on the loading screen).
