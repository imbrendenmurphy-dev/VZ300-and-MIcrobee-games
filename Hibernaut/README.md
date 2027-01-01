# HIBERNAUT

A streamed Metroidvania for the VZ200/VZ300 with the BennVenn 128K SD card expansion: eight regions, each painted twice, cold and warm. What it is, pictures, tech specs and how it works: [BLURB.md](BLURB.md). The idea behind it is in [CONCEPT.md](CONCEPT.md), which was written before the game and tells the whole story.

## To play

Copy the `HIBERNAU` folder out of `release/HIBERNAUT-sd.zip` to the card (both files, side by side), and run `HIBERNAU.VZ`.

In VZonPC, first choose *File → Mount SD card folder...* and the `release` folder, or run:

    ..\VZonPC\VZonPC.exe release\HIBERNAU.VZ --sd release

Without that the card is VZonPC's own `SD` folder, and the game says CARD READ ERROR.

| | Keys | Joystick 1 |
|---|---|---|
| Run | M and , | left, right |
| Aim up, climb, swim up, stand up, choose | Q | up |
| Aim down, curl up (once you can) | A | down |
| Jump, swim | SPACE | second button |
| Fire; curled up: drop a spark | S | fire |
| Map of the region; there, S (fire) travels, Q (up) shows the whole ark, A (down) what you carry, M and , the other regions | W | |
| Tune on or off | T | |
| At the title: where the sound goes | T | down |

**Ladders and vines** end level with the floor they lead to: climb out at the top and walk off. A climbs down again; A with jump drops through.

**The line:** the nearest ring in reach is marked by four corners. Hold Q and the view goes up to it; M and , choose another; S throws the chain, and you go along it. Hanging from a ring, the next one in the way you press is marked already.

**Travelling:** W for the map, then S. M and , go through the cradles where you have rested (the one you woke in counts from the start), S takes you there, W does not. Until the first hearth burns that is only the cradles of the region you are in; after it, all of them. Not in the last race.

**What you carry** (W, then A): M and , go through your things; each has a page with its words and keys, and in the frame on the right 12 shows how it is used, the keys that are held lit up. The last page is how it stands.

**Left alone,** 12 breathes, looks back, stretches, after some eighteen seconds sits down, and dozes off with the visor dark; by a burning hearth 12 crouches and warms the hands instead. Any key ends it.

Creatures cannot hurt you in the cradle where you last rested. Resting at a cradle fills you up and saves the game on the card. There is one saved game, and it is kept twice, in case the power goes while it is written.

Switched on, it shows films with real sound off the card: the intro, then the title, and after the title in turn the story, how to play, and the intro again. Fire goes on from any of them; with a saved game there is then a menu (CONTINUE, NEW GAME). `video/HIBERNAUT-attract.mp4` has the whole round. A card too slow for the films gets the old moving title, drawn by the engine.

## How it goes (spoilers)

- Shoot a hearth until it catches, and its whole region thaws: ice becomes water, vines grow, and whatever was frozen in there wakes up.
- Ten powers: curl, arc (stand still and hold fire), lamp, picks (jump at ice and hold on), fins, line (hold Q to look at a ring, fire to go there), coat, second wind (a second jump), breaker (keep running) and damper (shoot a warm hearth, and the region freezes again).
- Six guardians. The first time you come to a cold region, the view goes to the one that sleeps there. Each can be shot, or calmed: dodge seven of its attacks without firing at it. An attack that hits you does not count.
- 22 heat cells (every third makes room for more heat), 8 logs, and three endings. The third needs at least three of the five old ones alive.
- After the last hearth there are 60 seconds to get back to the bridge.

## Tuning

How it feels is a handful of numbers at the top of `src/game.asm`: `RUNV` (running), `JUMPV`, `GRAV`, `FALLV` (jumping), `DASHV`, `RACE` (the last race, in seconds). `LIFE` and `LIGHTS` (shots to light a hearth) are in `build.py`; the guardians' strength is `hp` in `tools/guards.py`.
If a number about moving changes, change it in `tests/Pilot.cs` and `tools/prove.py` as well: they do the same sums.

## Where the sound comes out

At the title press T, or push the stick down. There are three test screens: **SPEAKER**, **CASSETTE** (the cassette socket, for an amplifier or a recorder) and **BOTH**. M and , or the stick change from one to the next, and you hear the one that is lit: its name, low notes, high notes, six voices joining one by one, drums, effects, silence. Fire keeps it. It is written on the card and is still there next time, and it holds for everything: films, tunes, effects and jingles.
On a card too slow for the films, T at the old title goes round the three, and its bottom line names the one that is on.

The socket gives only about 0.2 V, so use a microphone or line input and turn it up. Copying a new version onto the card sets it back to SPEAKER.

## How it was tested

In the emulator (`../VZonPC`). Version 1.11 has been played on a real VZ300. `py build.py` builds; then:

| | |
|---|---|
| `py tools/prove.py` | works out every order in which the hearths can be lit, and that nobody can get stuck in any of them |
| `py tools/traps.py` | every floor in every region, with every set of powers one can have there: is there a way out? |
| `py tests/line.py` | across the slag by the rings alone; and every ladder: off at the top to both sides, down, and up again |
| `py tests/travel.py` | who may travel where; every cradle cold and warm (we stand there unhurt); what we carry; the first look at each guardian (`build/travel_*.png`) |
| `py tests/quest.py` | plays the whole quest with the keys, one hearth to the next, six machines at once. `WAY=short` the shortest way; `ENEMIES=1` with the creatures in; `PART=6 END=0`, `1` or `2` the endings |
| `py tests/fights.py` | each guardian, shot and calmed. `HOW=idle`: somebody who just stands there |
| `py tests/saving.py` | saves, switches off, goes on; a card that refuses to be written; a slow one |
| `py tests/bytes.py` | compares the view with the paintings, dot for dot |
| `py tests/sound.py` | records every tune in its own place (`build/t/m/`): are its notes played, on the beat, and how long are they? |
| `py tests/jingles.py` | the same for the jingles, the title, the opening and the fights |
| `py tests/buttons.py` | one button at a time, joystick and keys: jump only jumps, fire only fires |
| `py tests/glow.py` | what a hit on each guardian looks like (`build/glow.png`): the glow lies on the body and nowhere else, starts at once, at most 3 a second, and costs no speed |
| `py tests/stomp.py` | down on the back of every kind of creature: we bounce unhurt, it is dazed and comes round (`build/stomp.png`); from the side it still hurts |
| `py tests/water.py` | the water moves in every place that has any, and nothing but the water does (`build/water.png`); and how fast it goes |
| `py tests/outputs.py` | for each output: which latch bits move, does each socket play its own track, is the other one silent; the test screens, by keys and by stick, and whether the choice is still there after switching off |
| `py tests/films.py` | the films as they reach the glass: every picture, every row's colours; a file in pieces; a VZ200 |
| `py tests/tune.py` | does every note of the films' tune come through, at the speaker and at the cassette socket? |
| `py tests/ways.py` | from switching on to playing: every button, no joystick interface, the menu, a slow card (run `saving.py` once before, it makes the saved game) |
| `py tests/soak.py` | hammers on the keys at random, in every region |
| `sh tests/variants.sh NAME` | the quest on `slow` (slow, fragmented card), `vz200`, `fat16`, `sc`, `joy` (joystick), and with no joystick interface: `off`, `bus`, `noise`, `zeros` |
| `py tests/players.py all 3 360` | three players each at beginner, average and good, who know only what they have seen on the screen, for six hours of play at most; then `bosses 20` (every guardian, twenty tries) and `report`. Takes hours; logs in `build/players/`. `V=2` shows every decision |
| `py tests/pits.py` | the slag pools that one cannot get out of: says nothing if there are none |
| `py tests/climb.py good 10` | falls into each pool that was a trap before 1.8, and climbs out, in the real game |

On a busy computer the tests' own time limit (100 s) can end them early: `LIMIT=900` before the command.

The quest bot skips the fights, which `fights.py` plays instead, and knows every way by heart, so it says nothing about how hard the game is or how long it takes. `players.py` is for that: slow hands, missed shots and no map in the head. How slow and how many are guesses (`LEVELS`), so its figures compare places and guardians with one another better than they foretell a person's hours.

**Speed:** meant to be 25 pictures a second. With the creatures in, about 9 in 10 are; most of the rest take three fields instead of two (17 a second), mainly in long falls.

**The file must not be in too many pieces:** more than 341, and the game says COPY IT AGAIN. A freshly copied file is fine.

## The sound

- **While you play** there are only blips: a plucked note, a drum or a hat, 14 ms at most, on a beat counted in TV fields. Each is played by a loop that does nothing else (`src/blip.asm`, from TORWAKE 1.7), in the time left over at the end of a picture, so it is clean. A late picture only makes one blip shorter or a moment late. A picture that has a blip leaves its reading ahead to the next one, which doubles the time there is (`prefetch` in `src/view.asm`). There are 22 tunes, one for each region cold and one warm, and the title, opening, race, guardians and endings: `tools/tunes.py`.
- **Jingles** (something found, a cradle, a thaw, a guardian beaten or calmed, a fall) have two real voices, one on each of the speaker's two lines, over a still picture: `src/play.asm`, from TORWAKE 1.5, and `tools/music.py`.
- **Effects** still come from speaker ticks between the card reads (`tickcode` in `src/card.asm`). While one sounds, the tune gives way.
- **Where it goes** (`src/outs.asm`): the speaker lies between latch bits 0 and 5. The cassette socket of a **VZ300 is bit 2 alone**; bit 1 leads nowhere (its technical manual's schematic). On a VZ200 bits 1 and 2 are added, and bit 1 alone does nothing. So the two are always moved together, as VZ-DECK does it. That leaves the socket two levels where the speaker has three, and the two voices of a tune or jingle are laid one over the other there.
- **Do not go back** to version 1.0's music: two voices taking turns a picture each, made by those same scattered ticks. It is the buzz that was also in the first versions of HADAL and TORWAKE.

## A hit on a guardian

Two pictures white-hot, two red-hot, a jolt, and a burst where the shot struck (`glow` and `bang` in `src/ov_fight.asm`). Which bytes glow is stored with every picture of a guardian (`runs` in `tools/guards.py`). Only a hit that counts does this.

## Jumping on creatures

- Come down on a crawler, a flit or one that spits, and you bounce off unhurt; it is dazed for two seconds (stars), and trembles before it comes round. Until then touching it does no harm. It is not killed: that is still for shots.
- Hold jump to go on bouncing; let go and you fall past it. A flit throws you up only once while it is dazed. From the side, or from below, they hurt as ever; icicles and spit always do.
- `stomp` in `src/game.asm`, with `BOUNCE`, `FLITB`, `DAZED` at the top. **Leave the heights:** off the ground creatures you never get higher than a jump from their own floor. Three flits in a row, wherever one likes, were tried on `tools/prove.py`'s model: no power comes early and nobody is ever stuck; the only news is a way back to the Stacks.

## Water, and the map of the ark

- `src/water.asm` draws over the view before anybody is drawn: a wave along every surface, light and drifting ripples below, foam in the currents, rings round the hibernaut and a bubble. `waters` in `build.py` works out beforehand where water is.
- **Mind the time:** the tune needs what is left of each picture. So the ripples rest while the view scrolls, and come back one after another. `tests/sound.py well1` is the test for it.
- `src/chart.asm` is the whole ark: only what has been seen, green where it is cold, yellow where it is warm. The picture is made by `chart` in `build.py`.
- `src/ov_map.asm` is the map of a region, travelling, and what we carry. Rooms that have not been seen are green dots, seen ones solid yellow (`plan` in `build.py`). A game saved before 1.7 does not say where one rested, so there every cradle in a place already seen counts (`old_book`).
- `tools/demos.py` draws the pages of what we carry (`py tools/demos.py`: all of them in `build/demos.png` and, moving, `build/demos.gif`): the game's own drawings of 12 at twice their size in a frame, a small scene for each thing. Until 1.9 they were clips of the real game.
- `idle` in `src/game.asm` is 12 left alone, by `hidle` (six counts a second). `draw_hero` picks the other poses: swimming (M or , under water, not while firing), thrown back for ten pictures when hurt (then the flicker), in the knees after a fall from higher than a jump (`hsquat`). They change nothing about how 12 moves. Drawings: `HERO` and `IDLE` in `tools/sprites.py`.
- **12 is drawn to the right only** (from 1.11; not the vine and the curl). `drawm` turns a drawing round with a table of 256 bytes (`A_MIR`) and keeps four copies (`A_BUF`), as doing it for every picture cost up to 30% of the pictures in the thawed Well. So a pose must be 12 or 20 dots wide. `mirror` in `src/draw.asm` does the work; no `EXX` there: those registers are the tune's and the latch's.
- **Room left:** engine 11 bytes, game 70, drawings 53 (`hintbuf` and `nearl` lie behind them).

## The films

128 x 64, 25 pictures a second, 31,000 speaker levels a second, a colour set for each row: FOX FORCE FIVE's kernel (`tools/kernel.py`) and WAR IS ARRIVE's player (`src/player.asm`), called from `src/films.asm`. They lie at the end of the file, 24 MB of it.

- `tools/cinema.py` is the list of scenes, words and lengths; `tools/filmscore.py` plays to the same list (half a bar is 24 pictures) and stops the build if the sound would be scratchy.
- **Three voices in the films, written for the cassette socket** (from 1.9, `band` in `tools/filmscore.py`): the socket knows only on and off, so what sounds together there swallows one another. In 1.8 the chord ran at 17 notes a second, and notes of the tune fell by up to 30 dB at the socket. Now the tune lies a fourth lower and never goes above E5 (659 Hz); the chord is a few plucked notes, never the tune's own; the bass strikes three times a half bar; at the socket the tune goes first, and the drums are thinner. No effects over the music, and it waits while somebody speaks. The three test screens still play six voices, as they are there to show what the outputs can do. `py tests/tune.py` says how far any note dips there.
- **The ark** (`ArkS` in `tools/Film.cs`): a wedge with three gardens under glass, towers and fins, always in the hot colours; the world behind it always in the cool ones, with a dark rim between them. The title is five shots cut on the tune; `TitleMask` says where the ark is, so that it goes by in front of the name.
- Where all the voices do not fit into the speaker's three levels, `tools/Weave.cs` looks for the levels nearby that are heard least; only there, as it loses its way now and then over what fitted (until 1.8 it was let loose on everything).
- **Two soundtracks** in the same bytes, one for the speaker and one for the cassette socket. The socket has only two levels, so its pulses are narrower, and it is the rougher of the two.
- **Three kernels** on the card, alike but for one instruction before each latch write: `AND C` lets the speaker's bits through, `OR D` the socket's, `NOP` both (`kload` in `src/player.asm`; the idea is TORWAKE's).
- `tools/Film.cs` paints the scenes in three dimensions (`sh build/mk.sh` compiles it); `tools/lettering.py` is the name and the large letters; `tools/footage.py` films the test bot in the real game. `build/film.exe` must be newer than `tools/Film.cs`, or the build stops. If the game's looks change, run it again.
- `tests/promo.py` films the game for publishing, and `tools/promo.py` makes the pictures, panels, GIF and the YouTube film out of it.
- `tools/attract_video.py` makes the MP4; `tools/clips_video.py intro` or `new` the two short ones.

## Where things are

`tools/world.py` is the plan of all regions, `tools/ark.py` paints them, `tools/guards.py` draws the guardians, `tools/story.py` holds every word, `tools/tunes.py` and `tools/music.py` the tunes and jingles.
`src/game.asm` and `src/powers.asm` are the game, `src/view.asm` the streaming, `src/ov_fight.asm` the fights, `src/ov_menu.asm` the title and endings, `src/ov_map.asm` the map, `src/rings.asm` and `src/chain.asm` the line, `src/save.asm` the saving, `src/outs.asm` where the sound goes.
After changing the source, `py tools/fix.py src/main.asm src/ov_fight.asm src/ov_menu.asm src/ov_map.asm` turns any `jr` that no longer reaches into a `jp`.
