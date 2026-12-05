# TIGER GATE

**A martial arts adventure for the Microbee Premium Plus. VIBED BY BPM 2026.**

Kurokage's raiders burned the dojo at Three Pines and dragged old Master Hoshi to the fortress beyond the Tiger Gate.
Ren, his last student, follows. Alone. Barehanded.

Run the mountain road, cross the rope bridge, the outer court, the lantern hall, the cliff path and the inner gate, and
face Kurokage on the Tiger Throne. Punch and kick high, middle or low; guard; bow. Each opponent fights his own way:
the Bridge Keepers, the Court Guards, the Lantern Monk who waits and counters, the Cliff Scout who strikes and runs,
the heavy Gate Oni, and Kurokage, who feints, and gets faster as he weakens. Catch a man as he winds up for a counter.

![showcase](showcase/showcase.gif)

## Origin

TIGER GATE began on the Dick Smith VZ300 (BennVenn SD loader, 128K), in 128 x 64 pixels and four colours, in the
spirit of Jordan Mechner's Karateka. This is its conversion to the Premium Plus. The rules are the VZ300 game's, taken
straight from its source: the six stages, their scripts, every opponent's AI, the damage, the counters, the scoring,
the instant retry of a lost duel. Everything you see and hear was made again for the Microbee: the stages, the
fighters, the seven story pictures, the title, the Hall of Masters, and the engine that moves them.

## What is in it

- **Three layers of scenery that scroll smoothly at 50 frames a second.** The middle layer (walls, railings, gates,
  trees) moves 2 pixels a field, the far one (sky, sun, mountains, pagodas) a quarter as fast, and the floor slides in
  true perspective, its lines converging on the horizon.
- **Fighters 80 pixels tall** with outlines, faces, sashes and armour, each opponent in his own colours: straw hat,
  horned helmet, monk's robe and beads, ninja hood and scarf, oni mask, Kurokage's crested helmet and cape.
- **Hit sparks, a black-on-white flash on counters and knockouts,** falling boulders with their shadows, petals, leaves
  and embers, a waterfall, flickering stone lanterns, glowing paper lanterns, torches.
- **The story in pictures:** the dojo burns, the fortress, the ashes at dawn, the mountain road, Kurokage, Master Hoshi
  caged, the ending at sunrise, a cast roll and the credits.
- **Three-voice music** (the VZ300 game's title and ending themes and jingles) and sound effects.
- **The Hall of Masters,** with its marching border, the stages you have reached and your settings, saved to the disk.
- **An attract mode:** title, story, controls, high scores and a demo bout.
- Made to read on an amber or green monitor as well as in colour: everything that matters is drawn in lit ink.

## Controls

| | High | Mid | Low |
|---|---|---|---|
| Punch | Q | A | Z |
| Kick | W | S | X |

M or LEFT back, comma or RIGHT forward (hold it to run between duels), N guard, B bow, SPACE fighting stance.
Joystick: fire punches, fire with forward kicks, fire with back guards, up and down aim.
On the title: D difficulty, M music, E effects, S starting stage, ESC back to CP/M.

## Technical specifications

| | |
|---|---|
| Machine | Microbee Premium Plus (1 MB RAM, 32K PCG RAM), CP/M disk |
| Disk | `TIGER.DS8`, DS80 800K: `TIGER.COM` (15K), `TIGER.DAT` (320K packed), `TIGER.HI` (saves) |
| Screen | 40 x 27 cells of 8 x 8: 320 x 216 pixels, 50 Hz PAL, 16 colours, one ink and one paper a cell |
| CRTC | 6545 at the 6.75 MHz dot clock, 54-character lines, 313 lines a field: 216 of picture, 97 of blanking |
| Frame rate | the picture and the scrolling 50 a second; the game's rules 25 ticks a second, as on the VZ300 |
| Scrolling | each middle-layer character is in the PCG four times, shifted 0, 2, 4 and 6 pixels, in four banks: a 2-pixel step is a change of attributes, and the characters move a whole cell every fourth field. The far layer has two phases; the floor 16, as character maps |
| Fighters | 21 poses (plus Ren's five running the other way), each in two positions 4 pixels apart, cut into cells with ink, mask and colour; drawn into characters of their own in RAM, sent to the PCG bank that is not on show, then switched over in one blanking |
| Video RAM | written only in the vertical blanking (about 20,900 T): the real machine garbles a 40-column picture otherwise. Every job (the scroll, fighters' shapes, the change-over, sky, bars, moving scenery) has a cost and goes in the blanking it fits |
| PCG | during play all 16 banks: far layer 0-3, middle layer 4-11, floor 12 and half of 13, letters the other half, fighters 14 and 15 (taking turns) |
| Sound | three pulse voices and noise on the speaker, played while waiting for the blanking (15.8 kHz) |
| Packing | LZ, in pieces of 8K, unpacked as each stage, picture or set of fighters is needed |
| Code | about 3,700 lines of Z80 assembly; the art, the packing and the disk are made by 2,300 lines of Python (Pillow, numpy) |

## RAM

| | |
|---|---|
| Block 2, 0100-2D08 | the game: rules, front end, text, tunes (12K), variables to 2F38 |
| Block 0, 8000-A79F | the scenery's characters, kinds and colours, the fighters' cells and shapes, lists, the status bars |
| Block 0, A7A0-B534 | the engine (3.4K) and its variables; the stack below CE00. CP/M above, untouched |
| Blocks 8-17 | the packed store: 9 pictures, 14 sets of fighters, 6 stages (313K) |
| Block 18 | the stage: its maps (14K) and the engine's straight-line code (9.5K, written at start-up) |
| Block 19 | the stage's characters (14K), or a picture |
| Blocks 20-25 | Ren and the stage's two kinds of opponent, two positions each (up to 22K a set) |
| | 20 of the 32 blocks in use: 640K of the 1 MB |

## Credits

VIBED BY BPM 2026. Converted with Claude Code. Tested in uBonPC and on a real Microbee Premium Plus.
