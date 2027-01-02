# Rest must not move the speaker (0.18: put this right first)

The user heard a buzz behind all the films' sound in 0.16 and 0.17, plainest on the internal speaker, even where the test screen says SILENCE. Two causes:

1. **Rest was step 1 of the four, and step 1 is a short pulse in every look** (17,129 a second). The looks are never perfectly even, and in the same way in every picture, so that pulse train buzzes at the picture rate. Only steps 0 and 3 stand still. So **rest is step 0**, and bass, hook and third voice all push up from it (1 + 2, or 1 + 1 + 1). Same loudness, same even steps, and the bass and the third voice can no longer cancel out.
2. **The flags in a page's first byte were played**: four pulses a picture. The player now reads them and puts the next byte in their place.

`tests/silence.py` counts how often the output moves while the test screen says SILENCE: 2,040 times in 60 ms before (13 dB under the music), and it must be none.

# Three voices that always fit (0.17, use this one)

The user found the music of 0.16 (a tune and one hand, below) boring, "single voice", and asked for two or three voices, catchy and funky, with drips, bubbles and hi-hats. The player is the same: four steps, 0 to 3.

- (Until 0.17; now see above.) **Bass** pulls one down. **Hook** pushes two up (rounded, by way of one). **Third voice** pushes one up, and while it sounds the hook gives it one of its two. So the sum is never under 0 or over 3: `render` stops if it is.
- **Kick and snare** take the bass's place for 45 to 55 ms, **hats, drips and bubbles** the third voice's. What begins there waits until they are over (`line`).
- **Never the same pitch in the bass and the third voice**: one pulls where the other pushes, and both are gone. `tests/notes.py` found it.
- **Two plain pulses at once are sharp** (-9 dB): the harmony is brief, its pulses wide (40%), and hats are 12 to 24 ms of slow noise (5.2 kHz).

By ear: "awesome", but for the buzz (above).

# Two voices that never collide (0.16: too plain)

The player is the one of 0.13 below: two pulses a look, four steps, full screen. What changed is the music written for it. The user found that of 0.13 to 0.15 grating, "like someone mashing keys", and there were three faults to find:

1. **Notes out of range were folded into another octave.** That breaks a tune. Now everything is written between A2 and G5 and the build refuses a note outside.
2. **The speaker's steps were not even** (3 : 2 : 1), so any two notes at once ground against each other, only 12 dB under the music. Now `(-1,-1) (-1,0) (1,0) (1,1)`: even, and two voices add up exactly.
3. **Six voices fought for three places**, so notes were chopped. Now there is a tune, one accompanying hand (bass and chord notes in turn), and a drum or effect takes that hand's place while it sounds. Bass pulls down and tune pushes up from rest, so they never want the same step.

`tools/song.py` has all of it: one theme in A minor that all films share. It lists notes a semitone apart at the same time (there are none). The rule about power over 4 kHz stands, in `tools/sound.py`.

By ear: not judged yet.

# Six voices with a film that fills the screen (0.13 to 0.15; the player still stands, the six voices do not)

The orchestra below needed three pulses a look, and that left time for only 43 rows: a letterbox. The user would rather have the whole screen and a simpler, clear sound. So the picture comes first here, and the sound gets what is left.

1. **What is left.** The beam is out of the picture for about 27,360 T. Copying 56 rows takes 23,300 T before any sound. One pulse a look fits (0.9) but gives three steps, and six voices collide in them (what is wrong is as loud as the music). Three pulses do not fit. **Two do**, if only 50 rows are copied at once and the last six a field later (`rlow`), as soon as the beam is out again.
2. **A look is 207 T**, 1,024 of them in a picture of three fields (17,129 a second): a pulse of 69 T and one of 138 T. High or low each, that is four even steps, 0 to 3: **how many of the six voices are high just now**. A fourth at once is lost, so voices are thin pulses (12% wide or more, never 50% for long) and rarely meet; more than three are wanted 5 to 16% of the time.
3. **Two bits a look, four looks a byte**: 256 bytes of sound and the whole 1,792 of the picture are one 2K unit. The page is gone through four times, with other tables each time.
4. **Loudness is width**, as ever. Nothing is mixed and rounded, so nothing chatters. Only the heaviest six events sound at any time (`tools/six.py`).
5. **The two outputs have tables of their own.** Socket: the four even steps. Speaker: down-down, rest-rest, rest-up, up-up. Even steps on the speaker are shriller (-9 dB, too much), as step one is then a pulse in every look; resting there is quieter. The steps are a little uneven for it.
6. **Under 12% wide is shrill too**: thin notes are made 12% or left out.
7. **The rule**: A-weighted, over 4 kHz to 16 kHz at least 10 dB under the rest, or the build stops. Speaker -10.1 to -11.1, socket on a VZ300 -12.8 to -14.7. (On a VZ200, whose socket has no filter, about -6.)
8. **Keep looks even**: `tests/profile.py` and `tests/pulses.py`. Half of them are within 90 T, the worst 375 T out.

By ear: the player is fine, the music was not liked.

# Recorded sound with a film: 27 steps of loudness (0.10 to 0.12.1; needs a letterbox)

0.8 and 0.9 streamed three levels, and however they were written they sounded like a beeper ("still quite bad"). This is the first that carries an orchestra.

1. **A look at the speaker lasts 184 T and is three pulses**, 18, about 45 and about 120 T long, each -1, 0 or +1. Together 27 steps of loudness; the 15 used most are enough (1 dB worse), so **a byte is two looks**. Six pages of tables turn a byte into latch bytes: three for its first look, three for its second. They come off the card.
2. **A look costs 99 T** (`src/look.asm`). A film of 43 rows, three fields a picture (16.7 a second), is what fits: 1,376 bytes of picture, 64 of notes, 576 of sound in a 2K unit.
3. **Write the sound for the moments at which it is played.** The program cannot make every look exactly on time; they were up to 300 T out, always the same way within a picture. `tests/profile.py` measures it, and where the third pulse begins; `tools/sound.py` samples the music at those moments. What was meant over what is added: 3 dB before, 11 dB after.
4. **Keep it in step by speed, not by jumps**: the further behind the sound is when a picture is shown, the more turns of the waiting loop are short ones next time (`rpll`). Before that it slipped 5 to 13 looks at every picture.
5. **Which step when**: a beam search (`tools/speaker.cs`) takes the way whose error is heard least, through a filter like the ear (90 Hz to 11 kHz, +5 dB at 3.5 kHz). The error lies 16 dB under the music below 2 kHz, 19 to 23 above.
6. **It must be loud and lie in the middle** (85 to 5,600 Hz, compressed, `master` in `tools/orch.py`): the error is the same however soft the music is.
7. **The rule stays**: A-weighted, what is over 4 kHz (to 16 kHz) at least 10 dB under the rest, or the build stops. It is 12.
8. **Bytes off the card**: ask for one long before it is fetched (`OUT (C),D` before the look's third pulse, `INI` after it), so slower cards manage too.
9. What stands still on the screen (the log) is left out of the copy to the screen, not drawn again: `LD (nn),HL` becomes `LD HL,(nn)`.

By ear: not judged yet.

## Speaker, cassette socket, or both (0.11.1)

**What the cassette socket is**, from the circuit diagrams in the VZ300 Technical Reference Manual (http://messui.polygonal-moogle.com/comp/vz200/vz300_trm.pdf, PDF pages 42 and 48):

- **VZ300:** latch bit 1 comes out of the chip at U14 pin 17, which is not connected. **Bit 2 alone** (pin 18) goes through 10K to the socket, with 470 ohms and 0.12 uF to ground. So there are **two levels**, about 0.2 V apart, and what is over 2.95 kHz gets weaker. `$0A` is low, `$0C` is high: neither is a middle.
- **VZ200:** both bits are used. 0 and 2 are the lowest, 4 lies about in the middle, 6 is the highest; no capacitors.
- **So write 0 and 6 only**, like VZ-DECK and CSAVE. Never use a middle level for the socket. The emulator (`listen cassette`) does as the diagrams say.

**Three-level sound on two levels.** Down, rest, up for the speaker are `$28 $08 $09`.

- One pulse a look (the game): down and rest are both 0, up is 6. The upward pulse is then twice as far, so the note is as loud as from the speaker.
- Three pulses a look (the films): let the pulses last about 1 : 3 : 6 (18, 52, 114 T). High or low each, they give eight steps with no great hole in the middle; down, rest or up each, 15 nearly even ones for the speaker. With 1 : 2 : 7, as in 0.10, the eight steps have a hole where quiet sound is.
- The looks on the card are the same for every output; only the tables from look to latch differ. For "both", the two halves of the byte are chosen each by itself.

# HADAL's sound player, for reuse (0.7: brief notes)

**Why it changed again (0.7).** 0.6 had long held notes for two voices. They were the first thing to sound odd when a picture was late. The user pointed to Bix: brief notes, much silence, bubbles, drips and hats.
Bix's rule (`music_tick` in its `src/fx.asm`): only the first frames of a note sound, whatever its length, and its last frame is always a gap.

What to take over:

1. **Nothing is held.** A note is a list of 20 ms steps (semitones from the note, loudness): drip `(-4,2) (0,1) (0,1) (0,2) (0,3)`, bubble rising `(-3,3) (1,2) (4,3)`, low bloop falling into its pitch, one 20 ms burst of noise as a hat. 60 to 160 ms in all; 3 to 5.4 strikes a second, sounding 24 to 43% of the time. **Brief notes, not long waits**: the user does not want seconds between notes. Where nothing has sounded for 0.22 s a soft drip goes on through the chord (`REACH`); the longest silence in any tune is 0.48 s.
2. **One thing at a time, woven**: tune, its echo 3 and 6 steps later in the gaps, bass a hair before the tune where both fall together, ornaments and hats only where it is free (`play` in `tools/score.py`).
3. **The note changes at the field sync, not with the picture**: each picture carries two halves; the second starts at the next sync (in the routine that looks for the sync, `pollfs`), and one sync later comes silence. A late picture is then a slightly longer rest.
4. **Seven waves for everything** (square and noise for effects, hat, four loudnesses), kept once made. No making of waves during play, no phase to put right.
5. **Three levels**: up $09, rest $08, down $28 (plus the colour bit). A tone is up for a while, rest, down for as long, rest. Loudness = how wide (1/3, 1/6, 1/11, 1/22 of the period), but never narrower than one tick. Every wave begins at rest and silence is a wave that stands still at its start: no clicks.
6. **Small frequent effects are soft drips too** and only sound where the tune is silent. The gun does not: it should satisfy, so it is loud and drowns the tune for 80 to 120 ms of each 320.

Still as before: a tick every **512 T** (43 T: `EXX / ADD HL,DE / LD C,H / LD A,(BC) / LD ($6800),A / EXX`), built into card reader, screen copy, sprite rows and logic; **A tick changes A: inside a card read loop that clocks with `OUT (n),A`, load A with `$FF` again after each tick**, or a real card takes the sound for a reset. `tests/ticks.py` lists gaps, `tests/fields.py` checks every 20 ms against the score.
By ear: not judged yet.

## Three levels with a film (0.8 and 0.9; not liked)

Where no game runs, the sound can come off the card with the picture. `src/reel.asm`, `tools/sound.py`.

1. **768 looks at the speaker a picture (19,270 a second), one every 184 T**, three levels (2 bits), 256 bytes: byte i holds look i, i + 256 and i + 512, so the byte's address is the place in the sound and one table for each third turns it into the latch byte. With 1,792 bytes of picture that is one 2K unit, 25 a second.
2. **A look costs 47 T**: `EXX / LD C,(HL) / LD A,(BC) / LD (DE),A / INC L / CALL Z,next / EXX`. It is built into the read loop (every fifth byte, every fourth for a slower card) and into the copy to the screen (whose looks are worked out beforehand).
3. **No long rest anywhere**: one letter of the panel drawn without a look inside (500 T) was plainly heard and measured. Everything done while a film runs needs looks inside it.
4. **The sound leads by six pictures**, in a ring of 16 pages, and is the clock: a picture is shown when its page is reached, and left out if it is late. Turns of the waiting loop 6 T longer or shorter keep it in step with the screen, whose fields are not quite the same length on every machine.
5. **Making it: never round a smooth mix.** 0.8 did, with the best search there is, and the user heard "a shrill hi pitched chatter": 71% of the sound's power lay above 4 kHz, and the test, which ended at 4 kHz, said all was well. 0.8.1: two pulse voices, A 0 or +1 and B 0 or -1, add up exactly to what the speaker plays. Loudness is the pulse's width, silence is no pulse (so no clicks), a period is a whole number of looks or a half or a third (edges do not flutter), no melody above about 600 Hz, no pulse narrower than 7% of its period. The weightiest thing takes the voice. Over 4 kHz: now 3%, 18 dB less from 5 to 10 kHz. `edge` in `tools/sound.py` measures to 16 kHz and stops the build.
6. **Only `$FF` to the card while data come**: `OUT (C),D / INI` with D = `$FF`.

By ear: not judged yet.

## What 0.5 and 0.6 did (two voices at once, held notes)


What was wrong with the old player: the speaker was set only about 1,800 times a second, and left alone while the game's logic ran, so a note was a rough buzz; and one square voice took turns with another.

What this one does:

1. **Tick, 43 T**: `EXX / ADD HL,DE / LD C,H / LD A,(BC) / LD ($6800),A / EXX`. HL' phase, DE' step, B' the page with the wave as ready latch bytes (colour bits included). Due every **512 T**.
2. **Two voices at once**: bit 0 and bit 5 are a voice each (up/up = $09, rest = $08, down = $28, plus the colour bit), so three levels. The wave page holds p periods of the melody to q of the bass, p:q a near simple ratio of the interval (`ratio` in `tools/score.py`, within 18 cents).
3. **Loudness** is pulse width: 1/2, 1/4, 1/8.
4. **Waves** are 64 bytes each on file, made into 256 latch bytes by a 1K table (`wave` in `src/main.asm`, 8,192 T with its own ticks). Eight are kept; without that, broken chords cost too much time.
5. **Ticks everywhere**: in the card reader (17 bytes at 27 T each, then a tick), in the screen copy (every 18 words), in sprite rows, in the logic between calls. `tests/ticks.py` lists the gaps. It uses `watch 0x6800 0x6FFF regs` in vzemu, which now also prints who called.
6. **Phase put right at each field sync**: place at the last sync + frequency x two fields.
7. **Pitch and wave come per picture** with the film (two bytes), so the player has no note logic.

Measured in the emulator against a perfect speaker playing the same score (`tests/heard.py`): spectra agree 0.92 to 0.96. By ear: "much improved", but the held notes sounded odd whenever a picture was late.

Did not work: several voices taking turns on one speaker bit; ticks every ~1,950 T; changing loudness on every arpeggio note.
