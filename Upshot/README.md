# UPSHOT: three pinball tables

For the VZ200 / VZ300 with the BennVenn SD loader and 128K. Unpack `UPSHOT-sd.zip` onto the card and run `UPSHOT.VZ` from its folder. A loading picture stays up while it finds its file on the card: about 3 seconds, or 11 if the card was formatted with 4K clusters.
This is version 1.0.1, played on a real VZ300 (2 January 2027). It puts right the line below the picture while a jackpot's film runs, which 1.0 left half written. Take both files together: UPSHOT.VZ and UPSHOT.DAT of different versions do not go together. As a VZ200 it has only run in the emulator.
What it is, pictures, tech specs and how it works: [BLURB.md](BLURB.md). [GUIDE.TXT](GUIDE.TXT), in the zip too, is the one-page version for whoever plays.

| | Joystick 1 | Keys |
|---|---|---|
| Choose a table, before the first ball | left, right | , and . |
| Go to a table at any time (starts a new game) | | 1, 2, 3 |
| Left flippers | fire | Z |
| Right flippers | arm | M |
| Plunger (skips a film) | pull down, let go | SPACE |
| Bump the table: tap. Shove it: hold | left, right, up | , and . and L |
| Sound output, from the title show | | T, then left, right; fire keeps it |
| Name for a high score | up, down, fire | , and . then Z |

## The tables

| | To win the jackpot (50,000) | Also there |
|---|---|---|
| **The Mine** | Hit the 3 targets: the shaft opens. Get the ball in: 30 seconds of blasting, all points x 3. Ride the cart on the left in that time (too late? the shaft stays open for another go) | three bumpers, slingshots; a post between the flippers that saves one ball going down the middle |
| **Red Planet** | Hit the flying saucer 3 times, each within 5 seconds of a flipper (a ball that only bumps into it does not count): the launch pad at the top opens. Get the ball in | half gravity; two wells that pull, on and off (a ball fresh from a flipper flies true); two craters joined to each other, and every third trip 10 seconds of zero gravity with points x 3; a second flipper high on the left |
| **Blizzard** | Break the 4 blocks of ice, then hit the tower 3 times | wind (the arrows show which way); a whirlwind that throws the ball up; a loop for 20 seconds of points x 3; a second flipper on the right |

- Points on the way:

| | |
|---|---|
| The Mine | a target 1,000; all three 5,000; into the shaft 10,000 |
| Red Planet | a saucer hit 4,000; the third 10,000 more; a crater 1,000 |
| Blizzard | a block of ice 1,000; all four 10,000; the tower 5,500 |

- Points x 3 covers the jackpot too: in the Mine, where it can only be won while blasting, it is always 150,000.
- After a jackpot the table starts again with everything worth more (x 2, x 3 ...).
- A caught ball takes you along: down the shaft to the dynamite, through the wormhole between the craters, up the whirlwind; the third crater and the breaking ice have films of their own. 1 to 2.4 seconds each; the plunger skips them.
- Things move on the upper part of every table (wheel, belt, gold, wells, landing lights, snowflakes, bumper caps). Further down, around the flippers, they stand still.
- The plunger stands beside the table: hold the stick down (or SPACE), the spring is squeezed, the lamps climb and the clicks rise; at full it clanks and flashes. Let go.
- Bumping: a tap is a light push, at once; held on for a sixth of a second it becomes a shove, about three times as strong. Up knocks the ball back up the table. The table forgives slowly (a tap in about 4 seconds, a shove in 9). EASY ON THE TABLE! means the next one may be too much: four quick taps, or two shoves, and it is a TILT. Then the flippers, kickbacks and ball saver are dead until that ball is gone.
- A ball that gets wedged somewhere is pushed after 2 seconds; if that does not free it, it goes back to the plunger after 5, and nothing is lost.
- Three balls. A new ball that is lost in its first 10 seconds comes back. Each outer lane has one kickback a ball.
- While you choose a table it shows itself: the camera goes down to a ball and follows it past what there is to do. Pulling the plunger ends that.
- Everything heard is also seen where it happens: rings round a bumper, splinters from a target, a line of dots from the ball to a well that pulls it, specks blown along by the wind or rising when nothing has weight.
- Left alone for 20 seconds, it goes back to the show: title, the tables, how to play, the highest scores, then a game played by the computer, a different table each time.
- The five best scores of each table and the sound output are kept in `UPSHOT.DAT` (two copies, written in turn). Copying a new `UPSHOT.DAT` over it starts them again.

## Sound

- The show, the jackpots, the name page and the sound page have music off the card: up to three voices at once, tunes written for this game.
- In a game there is no music but effects, one at a time: what the ball hits comes first, then the machine, then great events, then the place itself (each table has its own); a short one holds up a long one, which then goes on.
- Output: the internal speaker, the cassette socket, or both. The cassette socket sounds better: connect it to an amplifier.

## Rough

- With the ball in play, one picture in 12 to 21 stays a fiftieth of a second too long (the earlier figure of one in fifty was counted wrongly: that version had one in 14 to 22). A ball held on a flipper is mostly in time.
- In a picture that leaves little time some of the dots of an effect are left out.
- The sound of a game is one note at a time, quickly changed.

## Building

`UPSHOT.DAT` is 268 MB, so it is in the zip and not beside it. The build and the tests use the tools in `VZonPC`, two folders up from here (`../../VZonPC`).

`py build.py zip` (about 8 minutes when the tables have changed; `py build.py code` a few seconds when only the program has). `tools/table.py` is the tables, cameras, films and scenery; `src/mine.asm`, `mars.asm`, `bliz.asm` are each table's rules; `py tools/look.py` draws samples. `tools/loading.py` is the loading picture (in the start-up program itself, squeezed), `tools/show.py` the films, `tools/music.py` their tunes, `tools/lettering.py` the large letters, `src/fx.asm` and `tools/fxdots.py` what is seen of what is heard, `tools/moments.py` the films when the ball is caught, `tools/gauge.py` the plunger beside the table, `tools/loading.py` the loading screen, `tools/ways.py` the ball's way in the films, `tools/effects.py` the effects of the games; `src/reel.asm` plays the films, `src/front.asm` is the show, scores and sound page, `src/sound.asm` the effects.
Tests: `bash tests/run.sh`, `py tests/games.py` (the computer plays each table), `py tests/loops.py` (can a ball get stuck?), `py tests/flight.py` (does a ball go as far as its speed says?), `py tests/fast.py` (can a fast one get out?), `bash tests/shots.sh`, `bash tests/save.sh` (scores kept over switching off), `py tests/stages.py` and `py tests/spare.py` (where the time goes), `py tests/moments.py` (pictures of the films and the moving scenery), `py tests/bump.py` (what does bumping do, when does it tilt?), `py tests/botrun.py 10 1` (ten games of every skill at every table, with and without bumping: 15 minutes), `py tests/true.py` (how long each picture really stays), `py tests/snow.py` (is the video RAM left alone while it is shown?), `py tests/ticks.py` (is the speaker served in time?), `py tests/edge.py` (is a recording shrill?), `py tests/bots.py` (players of four skills play whole games with the real keys: `learn 0 1 2` once, `all SEED GAMES`, then `report`), `py tests/rules.py 0` (1, 2: each rule of a table by itself), `py tests/jackpot.py` (the line below a jackpot's film).
For publishing: `py tests/promo.py` records the show and test players, `py tools/promo.py stills`, `panels`, `gif` and `video` make the pictures and the film out of that.

A new table is a class in `table.py`, a rules file with the eight parts named in `src/main.asm` (`T_NEW` to `T_GOAL`), and 18 more units before `FILMU` in `build.py`. The file may hold about 131,000 pictures; three tables and the films use all but about 60 of them: a new table needs fewer phases (`PHASES`, `ALIVE` in `table.py`).
