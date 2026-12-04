# JADEFALL for the Microbee Premium Plus - status

Picked up from `Documents\Codex\Jadefall-Microbee`, which is untouched. Its source had a missing file and couldn't be
built. The physics, objects, ropes, music, sounds and maps are the VZ300 game's. The renderer, art and front end are new.

## Tested, in uBonPC, on the released disk
- **The whole game**, title to credits, by a bot: 3 Sun Stones, 12 treasures, the camp save, quit and CONTINUE, a death
  on purpose, the mine carts, the lever, the grapnel, the dial, the boulder, the ending. `tests/playthrough.ube` replays it.
- Every exit of every room (124 ways in): no crash, no loop of deaths.
- 30,000 fields of random keys: no crash. Video RAM never touched while a picture was being drawn.
- Frame rate, Kit standing: 46 a second on average over the 27 rooms, the slowest 27 (Crocodile Crossing).
- Back to CP/M and running it again. The monochrome picture.

## Not tested
- A real Premium Plus: the picture's position, saving to its disk, the joystick, how the sound comes over.
- Nobody has played it through by hand.

## Changed from the VZ300 game
- Crocodile Crossing: both crocodiles are in the river (one was buried in the bank, and could bite through it).
- Camps, signs, snakes and scorpions stand on the ground. Four signs were buried and couldn't be read.
- The Great Stair: the middle ledge is one cell wider, because the jump from it was next to impossible.
- A second of grace after reading a journal page.
