# HALCYON: the whole game (working design for 0.3 to 1.0, written 26 December 2026)

One rule carries the engine: **every place is one area of 256 x 224 dots with two paintings, and something swaps them.** Outside it is the tide. In each dungeon it is that dungeon's own thing.

## Places (25, a grid 5 x 5, 1200 units apart, a little out of line; `tools/world.py`)
| | col 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| row 4 (north) | THE DOOR | **GLOAM** | THE QUIET (night only) | **CINDER** | THE BELL |
| 3 | THE CHOIR | PEAR ISLAND | BROTHERS | SALT CELLAR | **PERPETUA** |
| 2 | **WHISTLE ROCK** | OLD TOM | THE BAZAAR | LAST POST | MARIGOLD (wreck) |
| 1 | THE TOOTH | CALLOW | GULL ROCK | **TAMBER** | THE SIEVE |
| 0 | BIG BLUE (whale) | LITTLE CALLOW | SCHOOL | ONE GOAT | WORLD'S END |

## Dungeons: three rooms each (first, second, guardian); the thing that swaps the paintings; what one leaves with
| | swaps by | tool, found in room 2 | guardian | opened by | song |
|---|---|---|---|---|---|
| 1 Drowned Stair (Tamber) | conch: tide | **hook**: SPACE at a post in line pulls you over | the Bailiff, a crab: ebb strands him | nothing | Homeward |
| 2 Pipes (Whistle) | striking a vane: wind | **sailcloth**: a vent carries you with the wind | Old Bellows, a bird: turn the wind, he hits the wall | hook | |
| 3 Lamp Works (Gloam) | shutters' lever: light and dark | **lantern**: wider circle, burns brambles | the Snuff, a moth: light blinds it, then it snuffs it | sailcloth | |
| 4 Hold (Perpetua) | rolls by itself on a count | **anchor**: walk in cells of kind 3; not thrown by the roll | the Bosun: slides with the roll into the wall | lantern | |
| 5 Kiln (Cinder) | water bell: cooled for a while | **Halcyon song**: creatures stand still | the Keeper: hard when cool, then he cracks | anchor | Halcyon |
| 6 Cellar (Callow, by the Long Ebb) | all of them | - | the Loose End, a rope | all five knots | the choice |

After a guardian: SPACE at the ring ties the knot: a film, flag M1..M5.
**Long Ebb**: all five tied, tide song on Callow: film; then six rooms of sea bed (3 x 2), walked from edge to edge.
**Endings**: two spots at the last ring: tie it, or let it go.

## Songs
RETURN: with one song only, the tide at once. With more: a choice, up tide, down home, left sun and moon (from the Choir), right stillness (from the Kiln).

## Lighthouse
Lamp lit: going in again pulls back until the whole world is a map; pan over it (`extra.asm`, mode 3).

## Land memory
$8E04 common data | $A800 PACK 4K: this area's own (`src/pack.asm`: header, words' addresses, rules, doors, drawings, for dungeons code) | $B800 TEXTS | $BA00 CELLS, two bits each: 0 free 1 solid 2 deep 3 deep but walkable with the anchor | $BE00 WHO: who is here (what, x, y, flag), zones, two figures, where one is put.

## Rules (what somebody says and does; `tools/story.py`)
A person, a spot, a chest has a list of rules; the first whose conditions all hold is carried out: words, then deeds. Flags are named there; conditions and deeds too.
