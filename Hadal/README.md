# HADAL

A side-scrolling shoot-'em-up for the VZ200/VZ300 with the BennVenn 128K SD card expansion. Its scenery is a film off the card, 25 pictures a second, with everything you fight drawn live on top.
This is version 0.24. What it is, pictures, tech specs and how it works: [BLURB.md](BLURB.md).
Six miles down, each with its own country, enemies, sounds and somebody at the end of it; each two and a half to three minutes long, about sixteen minutes from the surface to the bottom. (`slice-0.1/` is the first one-mile version.)

## To play

Unpack `release/HADAL-sd.zip` on to the card (`HADAL.VZ` and `HADAL.DAT` in one folder) and run `HADAL.VZ`.
In VZonPC: `..\VZonPC\VZonPC.exe release\HADAL.VZ --sd release`

| | keys | joystick 1 |
|---|---|---|
| steer | Q, A, M, comma | stick |
| fire (hold) | SPACE or RETURN | fire |
| sonar | S | second button |
| at the title: where the sound goes | T | |
| in a game: pause; sounds of the sea on or off | P; T | |

- Four hits lose a sub; there are three, and another at every 100,000. A lost sub costs one step of the gun, but past the first mile never the last two.
- **The last sub lost** (0.12): CARRY ON? and ten seconds. Fire: three new subs and the second gun, from the beginning of the mile, or from the first form of the one at its end if you had got that far. S, or nothing: game over. As often as you like. The score begins anew each time, and the log gets the best stretch on three subs.
- **The one at the end falls** (0.12): a film with recorded sound; its light goes home, and another harbour is lit. S goes on.
- **There is more down there than can be seen.** Listen for a chime or a whale, and look for a glint. (All of it: at the end of this file.)
- **Red** (orange in the magenta places) never belongs to the scenery, except fire, which hurts. What is red all over is to be shot or avoided; the sub and the pods wear a little of it (cap and keel, lids) so that they stand out too.
- **Pods**: W a better gun (three steps), H two pieces of hull, S a sonar charge, D a helper that follows and fires too, B a bubble that takes two blows, R rapid fire. D and R go with a lost sub. One you have no room for is worth 1000.
- **They shoot**: at you, straight ahead, three ways, or up and down; some come after you. None can be hit before it is in the picture.
- **A hit on a boss** lights the whole of it up and knocks it back; if it does not light up, that was not the place.
- **Sonar**: clears their shots and small enemies and hurts big ones. **In the dark** it is free, and lights the walls for two seconds.
- **UP / DOWN** signs: a ledge of rock comes in from the right and parts the two ways. Be above it or below it; there is no cut, the ledge simply slides away.
- At the title, Q and A choose the game: **CALM**, or **DEEP** (0.9): shots 3/8 quicker, the ones at the end half as tough again, every other pod missing (but never one for the gun), and twice the bonus. Both share the log.
- **A mile is done** (0.9): its last picture, open water, is held for 4.6 seconds with what it came to: enemies hit of those that came, hull, lanterns, bonus (20 for each hit, 500 for each piece of hull, and 500). `src/more.asm`.
- **Where the sound goes** (0.11): T at the title. **INTERNAL SPEAKER**, **CASSETTE OUT** (the cassette socket, into an amplifier, headphones or powered speakers; the machine itself is silent) or **SPEAKER + CASSETTE**. Each has a test screen, heard through that output: a low, a middle and a high tone, one that climbs, the gun, silence, music, and VOICES: the player's parts (bass, hook, harmony and drips, drums, then all), a meter for each. Q and A (or any direction) go to the next one, fire keeps it; it is kept on the card.
- **SILENCE** on those screens should be silent.
- At the title, M and comma choose a mile, up to the deepest reached. The log keeps that and the five best scores on the card.

## The miles

| | | ways | at the end |
|---|---|---|---|
| 1 | The Drowned Quarter | the underground; the nave / the aqueduct; the trench, swallowed, and out the other end; the tall weed | the lantern |
| 2 | The Iron Grave | the decks / the rolling hold; the mines; no light; the screws; the dry dock | the hermit |
| 3 | The Chimneys | the fall; the gallery / the fire; the ash plain; basalt; the tall one | the worm |
| 4 | The Glass Forest | the mirror / the geode; the lamps; the growing; glass moons | the prism |
| 5 | The Works | no light; the hammers / the furnace; the line; steam; the saws | the engine |
| 6 | Hadal | the veil / the throat; the drifters; the garden; the coils; the wall of eyes | the one below |

## How it works

- **A picture is 2K**: 56 rows of film, then 256 bytes that belong to it (`META` in `src/game.asm`, `meta` in `build.py`): what is solid, who appears, who fires, where the one at the end can be hurt, sounds, tunes, and that picture's own drawings of the enemies. No enemy drawing is kept in memory.
- **The film is the program.** The whole game is one strip; a picture's events may say "go on at picture n" (7), so loops, forks, the dark and the next mile need no code of their own. `tools/script.py` ties the strip together.
- **No cuts** (`tools/reel.py`): the scenery moves one dot a picture. The next scene scrolls in from the right behind a narrows while the last one leaves, and at a fork both ways are in the picture, above and below the ledge; the two films part while they are still the same picture. `FLOW` is the order of the scenes; `py tests/seams.py` finds joins that cut a thing in two.
- **Every flight is two screens high** (mile one 0.14, all six 0.15): the camera follows the sub up and down over 112 rows, two at a time, and rests at 0, 16, 32, 48 or 56. Each picture is two units on the card, upper and lower half, each followed by what belongs to the picture; so from any place of rest the screen is still four sectors in a row, and only while the camera moves is it five. `tools/tall1.py` to `tall6.py` paint the scenes with `tools/tallkit.py` (`spots` sets what is in the way evenly apart, usually more than 100 dots: crossing the whole height takes 47); `tools/tall.py` joins them: at a fork the two ways are above and below a ledge, and when the films have parted it slides away, so each has the whole height. `src/tall.asm` is the camera and the reader (at `$E100`, in a game only). Everything that moves is kept in rows of the place; drawing takes the camera off. The ones at the end are one screen high. `py tests/tall.py 3`: is every dot of mile 3 right wherever the camera is? `py tests/room.py`: is every way open, and for a slow hand too?
- **The order on the card** (0.15): films between, all flights (`T0`, `TN` pictures of them), the ones at the end, the whales' road; but the flights' pictures lie last of all, in pairs from `TALLU`, because their place would not go into 16 bits. `ask` and `ask_2` know. 162 MB. The start-up program has room for a file in 341 pieces; more than that and it asks for the file to be copied again.
- **There is no tune in the game** (0.10): the sea is heard, and what is in it. Whales, sonar and its echo, hulls that creak, chains, bubbles, vents, ice, engines, a heart (`tools/score.py`, one small function each); `S` says what lives in which scene and how often. It comes with the film: each picture carries what sounds in its first 20 ms and in its second (a pitch and one of eight waves each). One thing sounds at a time, never more than about half a second of nothing.
- **The creatures have voices** (0.19 mile one, 0.20 all six): each kind a soft sound of its own (`VOICE` in `tools/score.py`), timed by the film, heard only while one of its kind is alive and nothing else sounds (`src/voice.asm`, at `$F000` in a game only). The sea is thinner for it (`OPEN`), up to about a second of nothing, and only the first of a group is announced with the old blip. `py tests/voices.py 2 3300` follows a whole mile.
- **Whole at the edges** (0.21): creatures cut off by the right edge of the screen were drawn eight rows too high from some row on, so that they split. `py tests/edges.py 6 1100` draws every creature again and compares each byte.
- **Shot out** (0.22): when mile one's animal is seen from outside, the sub is not drawn for six pictures, then flies out of the opening by itself and is ours again after eighteen. What is still left of the opening is put back as the film has it (`outside` in `src/hidden.asm`, `me_out` in `src/voice.asm`; where and when: `outinc` in `tools/tall1.py`). `py tests/out.py` checks it four ways.
- **Memory in a game** is nearly full: `$F200` to `$F2FF` comes with a second unit off the card (`gamepart`; the end of `src/voice.asm`), `$ED20` to `$EDFF` is used only by `me_out`.
- **The effects** are in `tools/score.py` too (`FX`: steps of 20 ms, a wave and a frequency). Every one is played a little higher or lower at random, there are four kinds of wreck, and hits, shots, enemies that arrive and the count at the end of a mile are always heard. `RANK` says what may cut off what; the gun's crack is over after two pictures, then what it hit may be heard.
- **Two pictures ahead** (0.9): the next picture is made while the last one waits for its two fields (`queue`, `flip` in `src/main.asm`; two buffers at `$D100`), so a crowded one may run over if those before it did not. `pollfs` puts up the one that is ready, wherever the program is; it must begin within about 6 lines of the sync or the last rows are written while the beam is in the picture (snow), so every speaker tick also looks at the sync (`tickcode`, `looking`), and `tickpoll` must see now and then that the sync is over. The keys are read after the card, not before, to win back most of the delay. On time: mile 4 92.6 -> 97.8%, mile 6 89 -> 95.8%, whole game 98.3%.
- **A picture that is late cannot stretch a note**: the second half of a note begins at the next field sync wherever the program happens to be (`pollfs` in `src/card.asm`), and at the one after that there is silence until the new picture comes.
- **The speaker is set every 512 T, about 6,900 times a second, whatever else is going on** (`tickcode`, 43 T, in `src/card.asm`): built into the card reader, the copy to the screen and the sprite rows, and called all through the game's logic. There are eight waves in all, made at their first use and kept (`wave` in `src/main.asm`). **The gun** is loud and goes over the sea (`fx_shot`): a crack of noise and a dive to a thump, deeper and longer as the gun gets better.
- **Who comes** is worked out when the game is built (`make` in `tools/script.py`): formations (`FORMS` in `tools/stages.py`) are tried at every height until one fits the rock. Each mile has four quick and four slow kinds (`QUICK`, `SLOW` in `tools/foes.py`); from scene to scene one of the two changes.
- **A boss that is hit** is filmed too: each form a second time, alight and knocked back two dots (`tools/hurt.py`), in the same poses; for two pictures after a hit the pictures are asked for from there.
- **Until somebody plays** (0.8): five minutes and forty seconds, in the order of `SHOWS` in `tools/cine.py`: the intro (over the sea, past the lighthouse, down six miles, what is there, the name), the title, stories (the harbour, the hum, the boat, the chart of the miles), how to play, what the pods are, the six at the end of each mile, the log, and three pieces of the game itself. The intro, how to play, the hum and the six are in `tools/intro.py` (`py tools/intro.py howto 20` draws one as a sheet). The pieces are films of the bot playing: `py tests/record.py fly MILE` for each mile, then `py tests/record.py cut`, then build. Without `tools/demo.npz` the title stands in for them.
- **These films have recorded sound off the card** (also the opening, the ending and the entering of a name): a funk tune for three voices (bass, hook, harmony) with hi-hats, drips and bubbles (0.17: `tools/song.py` is the instruments and the whole score, fitted to the cuts; `tools/sound.py` makes the bytes for the card), 17,129 looks a second. They fill the screen and have 16.7 pictures a second. `src/reel.asm` plays them: the sound is the clock, three pictures ahead of the film. 0.10 to 0.12.1 had an orchestra instead, and its price was a letterbox; the user preferred the whole screen (0.13). That version is kept in `build/keep_0.12.1/`. See SOUND-PLAYER.md. **How to tell on a real machine** whether the card is quick enough: go to VOICES on a sound test screen (T). Meters that move: the sound is streamed. If it says THIS CARD IS TOO SLOW FOR MORE, the card needs the slowest read loop, and the films are shown with the game's kind of sounds.
- **The three outputs** (`setout` in `src/more.asm`): everything heard comes out of two tables of latch bytes, `WTAB` in a game and `RTAB` with a film. Each output has its own on the card (`R_BOOK`: three units for films, three for the game), so playing costs nothing more. **On the VZ300 only bit 2 reaches the cassette socket**, so it is high or low with nothing between (0.11 took `$0A` for the middle, which is low, and lost half of every wave; mended in 0.11.1). Only 0 and 6 are written, as in VZ-DECK, so a VZ200 hears the same. With a film, two pulses of 69 and 138 T give four steps, from none to three voices at once (`SPEAKER` and `SOCKET` in `tools/sound.py`). In a game down is rest, and up is twice as far. See SOUND-PLAYER.md.
- **The coast** (0.16): `tools/coast.py` paints moon, clouds (behind the moon), lighthouse with its turning beam, harbour town, mirroring sea, lit rock walls and shafts of light, in brightness, and makes dots of it last. The opening, harbour, hum, boat, ending and lantern films use it. `py tools/coast.py` shows them all in `build/coast.png`.
- **The films inside a flight** (0.12): `tools/story.py` paints them, `tools/song.py` is their music: strips GONE1 to GONE6, CONT, OVER, ALL. `src/again.asm` is the carrying on, `src/hidden.asm` what is hidden. The latter and the sonar's ring lie at `$CC00`, where a film has its sound, so `gamepart` fetches them off the card again whenever a game goes on. There are 16 bytes left in the engine and 228 in the game's part, 105 at `$CC00`. A card on the slowest read loop has no film when a boss falls, but the old way.
- **The test screens** are films (`tools/outs.py`, sound `test` in `tools/song.py`), strips SPK, TAP and DUO. In the game there is one at a time. On a card that needs the slowest read loop the screen says so instead (`WIDE` in `tools/outs.py`, set by `tools/wide.py`).
- **Time**: two fields a picture is the aim, and there is little to spare: card and screen take 84,000 of the 141,000 T. On crowded pictures the bubbles stay away and explosions flicker. The sub, its screw and the helper (`tools/ours.py`) are the only drawings kept in memory; what changes is in `src/vars.asm`, low memory.
- **Films in step**: each form of a boss is a loop of 400 pictures in the same poses, so one can take over from another at any picture. The dark and its lit double work the same way.
- **The next picture is asked for before this one is shown** (`show`), so a slow card costs nothing.
- **The log** is two sectors of HADAL.DAT itself, written in turn (`src/save.asm`); nothing else on the card is ever written. Copying a new HADAL.DAT over it starts a new log.
- A card so broken up that the file lies in more than 341 pieces (they would average under 341K) says HADAL.DAT: COPY IT AGAIN.

`tools/mile1.py` (and `film.py`) to `mile6.py` paint the miles, `more1.py` to `more6.py` their later scenes, `cine.py` the title, opening and ending, `scene.py` is what they paint with, `foes.py` the enemies, `score.py` the tunes, `stages.py` who comes when, the pods, sounds and what bosses take.
`py tools/look.py 3 out.png f 30 420 32` draws part of a film as it is played; `SOLID=1` shows what is solid and where a boss is weak.
Tuning: `HPS`, `BIGHP`, `FORMS`, `POOL`, `REST` (quiet between waves), `MOST` (at once), `PODS`, `FIRES`, `bossev` in `tools/stages.py`; `SHIELD`, `FIRERATE`, `BSPEED` in `build.py`.

## Building and testing

`py build.py` (needs numpy and Pillow). Only miles whose painting has changed are filmed again. It **stops if any way through any mile is closed**.

| | |
|---|---|
| `py tests/bot.py g3 good 3 low` | plays mile 3, the lower way, with the keys; mile 0 is the whole game; `hold` only fires, `rand` any keys; further words are vzemu lines. Pictures in `build/g3.png` |
| `py tests/silence.py` | is silence silent? the sound test screens, speaker and cassette |
| `py tests/variant.py` | twelve kinds of machine and card: start, steer, sonar, pause, die, start again |
| `py tests/bytes.py` | is the scenery shown, dot for dot, the film? |
| `py tests/log.py` | the ending, the name, and saving: right sectors only, kept over power off, a card that refuses |
| `py tests/again.py [20]` | carrying on, giving up, the films inside a flight, what is hidden; 20: with a slow card |
| `py tests/hidden.py` | can everything hidden be reached; is a lantern kept over power off? |
| `py tests/room.py` | is every flight open, both ways, and is there time to get round things? |
| `py tests/heard.py` | how near is the whole sound to what was written? 1.00 = the same; effects lower it |
| `py tests/fields.py` | does every 20 ms have the pitch that was written? |
| `py tests/gun.py` | is every shot heard, at each strength of the gun? |
| `py tests/ticks.py 0,3`, `py tests/count.py` | where is the speaker left alone too long; does the count of time agree with the sync? |
| `py tests/account.py` | which routine is given too many ticks or too few (what blurs the music): run it after changing anything that is timed |
| `py tests/prof.py 6 700` | where the time of a picture goes, at picture 700 of mile 6 |
| `py tests/attract.py` | the whole round of the title as sheets; pictures left out, snow, card errors |
| `py tests/profile.py` | after changing anything timed in `src/reel.asm`: how evenly is the speaker looked at while a film plays? |
| `py tests/pulses.py 20` | which places of the film player are early or late |
| `py tests/panel.py` | the line of text under the films: all there, at the title, on the test screens and at CARRY ON?, with quick and slow cards |
| `py tests/sound.py 2,50,110` | the films' sound at those seconds: how much of what is heard is what was made, how shrill (to 16 kHz), what was left out; `LISTEN=cassette` for the socket |
| `py tests/outputs.py [14]` | the three sound outputs: what the speaker and what the cassette socket plays, on the test screens, at the title and in a game |
| `py tests/cards.py` | pictures a second with cards of several speeds |
| `py tests/tunes.py` | records the title and 20 seconds of each mile |
| `py tests/code.py` | only the program changed: put it into HADAL.DAT in seconds (build properly before releasing) |

**The pictures and the film for publishing:** `py tests/promo.py` films the title's round, all six miles both ways and the lanterns (`build/promo`); `py tools/promo.py stills`, `panels`, `gif` and `video` make `showcase/` and `video/HADAL-youtube.mp4` out of that.

Every test runs with `sdstrict on` (a card as strict as a real one).
If the card fails at the start, the screen says THE CARD STOPPED ANSWERING and two numbers: where (1 the first test, 2 loading the game, 3 the wrong version) and with which read loop (0 fastest, 1, 2 safest).

**On a real VZ300**: 0.7.1 stopped at the start (2026-12-25): a speaker tick in the read loop left a sound in A, which was then sent to the card, and `$08` over and over is heard as a reset. Mended in 0.7.2 (`gen_read` in `src/card.asm`). **0.9 plays beautifully on the real machine** (the user, 2026-12-26), but its music was not liked, in the game, at the name or at the title. 0.10 to 0.12 answered that with an orchestra. On the real machine, with headphones on the cassette socket: "a little hissy, but it's not too bad" (2026-12-27). **0.13 (whole-screen films, six voices) has only run in the emulator.**

## What is hidden (spoilers)

`HIDE` in `tools/stages.py`. A hidden thing glints now and then. A shot that meets it, or the sonar anywhere near, brings it out: 1000 points, and what it is.

- **Six lost lanterns**, one a mile, glowing as long as it is there (two and a half seconds) and announced by a ship's bell, three times (0.23; `py tests/lamps.py` tries all six): mile 1 the aqueduct (low), 2 the hold (low), 3 the gallery (high), 4 the mirror (high), 5 the furnace (low), 6 the throat (low). 5000 points each, kept on the card, counted at the end of each mile. With all six there is another film after the ending, and from then on every flight begins with the helper.
- **The whale road**: a whale calls, early in the screws (mile 2) and early in the line (mile 5). Answer with the sonar while the glint is on the screen. Sixteen seconds without an enemy, five pods, and it comes out where the next scene begins.
- One or two hidden pods in every mile.
