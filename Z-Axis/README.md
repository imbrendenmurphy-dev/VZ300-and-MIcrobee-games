# Z-AXIS

An original slanted-deck dreadnought shooter for the Dick Smith **VZ300 + BennVenn SD 128K**.
Mode 1 (128x64, 4 colours), 25 frames a second, smooth diagonal scroll, no snow.
You fly along the back of a huge space dreadnought: hull plating, conduits, vents, hatches, a spine trench
and running lights. The hull is 160 pixels across, wider than the screen: the view pans left and right with your ship.

**Put all six files on the SD card:** `ZAXIS.VZ` and `ZAXISZ1.DAT` to `ZAXISZ5.DAT`. Each zone loads from
the card when you reach it: its rows into the BennVenn's spare 10K bank, its tables into main RAM, and its own
set of enemy sprites into a 2K sprite bank, so every zone can bring different hands to the fight.

Fly the Kestrel over the Rampart, through open space, into the Citadel to bring down the Warden,
back along the Drive to the great nozzles at the stern, over the Gantry, and down into the Reactor to
put out the dreadnought's Heart.
Watch your shadow and the altimeter at the right edge: height is everything. Fly through a door or under a beam
and the wall hides the Kestrel until it climbs clear behind it; the shadow on the deck shows where you are.

## Controls

| | |
|---|---|
| Q / A (stick up / down) | climb / dive |
| O / P or Z / X (stick left / right) | left / right |
| SPACE or M (fire) | fire |
| RETURN | pause |
| I (on the title) | pull back to climb: down climbs and up dives, as in a plane (press again to switch back) |
| S | sound on / off |

Either joystick works (directions read as on a real VZ300 interface).

## The game

- **The flight school** opens Zone 1: a quiet stretch of deck where each thing comes on its own, with a tip
  on screen the first time round: dive and shoot a line of fuel cells, climb over a low wall (watch the shadow
  and the altimeter), dive through a wide door, then one gun to shoot and dodge.
- **A gentle start**: five ships, and the game builds up through the first three zones. In Zone 1 enemy fire
  comes at most one shell in 42 frames and the shells home in slowly, fuel lasts more than twice as long, and
  you get a longer safe time after losing a ship. Zone 2 is less gentle, Zone 3 less again, and from Zone 4
  (and every time round after the first) the game is at full strength.
- **Zone 1, The Rampart**: walls with gaps at different heights, gun turrets, energy cells (shoot them for fuel),
  radar dishes, rocket silos, electric barriers, then **open space** with waves of fighters and satellites.
- **Zone 2, The Citadel**: brick walls, tighter gaps, floating mines, and **the Warden**, which holds the scroll
  until you hit its core at the right height.
- **Zone 3, The Drive**: dark engine plating with hot conduits, rows of radiator fins (over them, or down the
  channel), stacked barriers, mines, heat exchangers, the four drive nozzles, and a last wave off the stern.
- **Zone 4, The Gantry**: the red command hull, then open-lattice catwalks hung over space (no deck under you
  between them), gate posts, a zig-zag catwalk with fighters, and the bridge tower: one window to fly through.
- **Zone 5, The Reactor**: the dreadnought's heart section: containment rings (portal frames with pulse barriers
  under their beams), coolant towers, a vent field, the thick shielding wall with two slots, radiator fins,
  and **the Heart**: a reactor core that spins a cage of four plates around itself. Its glow can only be hit
  when no plate is in front of it; it drifts across and up and down, fires, launches hunters, and spins faster
  when hurt.
- **Fittings everywhere**: antenna masts with blinking beacons, portal frames to fly under or over, conduits on
  trestles, exhaust stacks, stepped turret domes, cargo pods, deck cranes with overhead booms, a conning tower,
  shutter bulkheads, hangar doors, landing lights, painted chevrons and zone numbers.
- **The newer hands**: crawlers patrolling across the hull, hunter drones that turn and dive at you, plasma vents
  whose plumes rise and fall, sentries circling their posts, twin cannons firing bursts, pulse barriers that
  switch on and off, sweeper barriers riding up and down, and a mine-layer that flies ahead sowing mines.
- After Zone 5 ("DREADNOUGHT DOWN!", 5000 more) the game goes round again, at full strength all the way, harder
  still, and in the other colour set.
- Fuel drains as you fly (more slowly in open space). Checkpoints along each zone. An extra ship every 10,000.
- Top five "aces" with initials; attract mode with title, aces and an autopilot demo.

## Building

```
py tools/build.py
```

gives `build/ZAXIS.VZ` ($8000-$D30E) and the zone files `build/ZAXISZ1.DAT` to `ZAXISZ5.DAT`.
A new zone is a new `levelN()` in `tools/world.py` (with an `extraN()` for its fittings), its name in `lv_names`
(`src/main.asm`), and one more file. The fittings (`mast`, `arch`, `pipe_span`, `stack`, `dome`, `container`,
`crane`, `conning`, `bulkhead`, `hangar`, `lights`, `chevrons`, `grille`, `numeral`) are plain functions there.
Deck markings (pads, stripes, decals) go through `World.flat`: they are painted over the hull plating and under
everything that stands on it.
A zone file carries the sprites of the object types it uses (`TYPE_SPR`); `gfx.py` marks those `zone=True`.
`tools/world.py` draws the levels (add `--preview` for PNGs at three pans),
`tools/gfx.py` makes the sprites, font, title and the unrolled screen copy.

## How it works

- Each level is a pre-sheared picture, 512 pixels wide: a world point (along, lateral, height) sits at row `a + h`,
  column `lx - 2h`, and each screen row is shown two pixels further right than the row below, which stands walls up.
  The camera pan just moves where every row starts reading, in 2-pixel steps.
- Rows are stored against earlier rows (copy one 1-48 rows back, as is or shifted 2 or 4 pixels), then patched:
  literal bytes, fills, or byte ranges copied from a *second* predictor, chosen per row by a small dynamic
  program in `world.py`. Plain rows run together. About 4-6 bytes a row. The hull repeats every 48 rows, so it
  costs almost nothing. Each zone is its own file on the SD card, read through the DOS in three parts: header,
  tables and any rows that overflow the bank to $E000; the zone's sprites to $B000; the rows to DOS RAM bank 1
  ($4000-$67FF). A `$FE` token at a row's start sends the decoder on to the overflow.
- The 64 rows around the screen (128 bytes each) live in the BennVenn's second upper bank, as is and 2 pixels
  left. The screen copy is an unrolled stack copy (pop/push) that finishes inside the 118 lines before the
  picture: no snow. The HUD goes up in the middle field's sync.
- Sprites are drawn straight into the ring; what they covered is saved first ($B800, same bank) and put back
  newest first after the screen copy.

VZ300 only: everything drawn while the second bank is in must sit below $B800, which a VZ200's $9000 bank
boundary doesn't allow.

ViBED by BPM 2026.
