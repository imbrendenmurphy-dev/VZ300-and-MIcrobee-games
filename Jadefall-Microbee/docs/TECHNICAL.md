# JADEFALL on the Microbee - technical notes

## Memory

| | |
|---|---|
| `0100-7FFF`, block 2 | the game (`src/main.asm` and the files it includes), variables, the room's cells and objects |
| `8000-C39F`, block 0 | the engine's tables: the room's tiles and maps, sprite cells, upload routines (see the top of `engine.asm`) |
| `C3A0-CD51`, block 0 | the engine (`src/engine.asm`); the stack comes down from `CE00` |
| `CE00` up | CP/M, untouched |
| blocks 8-11 | the 28 packed pictures and rooms |
| block 12 | the packed sprites; blocks 13-24 the same shifted eight ways |

The engine lives in the upper 32K so that it can map a sprite block at `0000`. Interrupts are off except in CP/M calls.
SP is used to read sprite data and lists.

## A frame

1. `game_loop` runs one `game_tick` (physics, objects: the VZ300 code) for every field since the last frame.
2. `render` (`gfx.asm`) builds the display list, compares it with the last one, and marks what changed and
   anything touching it. Those are drawn into cells ("slots"): `drawimg` for sprites, `drawline` for ropes.
3. `build_lists` notes which slots to upload and which cells changed; cells nothing covers any more go back to the room.
4. `flush` plays the voices until the vertical blanking, then uploads. About 96 items fit; more takes two blankings.

A cell under a sprite shows the sprite's ink on the room's plain paper. On solid ground (mode KEEP) the room's pixels
and colours stay, and the sprite is cut into them. A sprite's ink is chosen per cell from a table by how far down
the sprite the cell starts, so Kit's hat, face, shirt and boots keep their colours wherever he stands.

**`wait_vb`, `flush`, `display_off` and `aud_tick` change every register.**

## Pictures

`tools/painter.py` and `terrain.py` paint each room from its 32 x 14 map (`data/world`), `kitart.py` poses Kit from a
skeleton, `critters.py` draws the rest, `title.py` the title. The paper is always one of the eight dark colours.
A room can have 608 different tiles (the most used is about 580). Water, falls and mud are 24 shared characters
redrawn 8 at a time. `tools/lz.py` packs everything; `unlz` unpacks a room in about 5 fields.
