# HIBERNAUT
### A frozen worldship to explore, thaw and survive, for the VZ300 / VZ200 + BennVenn SD with 128K
*Working title.*

![Mock screens](concept/screens.png)

*Mock-ups at the VZ's real 128 x 64 dots and four colours, drawn by `py concept/mock.py`. Top: the same place cold, then warm; what was in the ice, awake. Bottom: the Arc, a predecessor, the Curl.*

## The idea in one paragraph

The ark *Long Winter*, a hollow world of stone and iron, put itself to sleep and froze solid with ten thousand people aboard. You are a **hibernaut**, woken to relight it. Every region
exists twice: **cold**, in ice, and **warm**, overgrown and alive. Light a region's **hearth** and all of it changes: frozen falls you climbed become water, bridges of ice are gone, seeds have become
trees, and **whatever you walked past in the ice is no longer in the ice**. On the way you find other hibernauts frozen where they fell. They wear your suit. They have your face. You are number twelve.

## Three ideas that hold each other up

| Idea | What it does for the player | Why this machine can do it |
|---|---|---|
| **Cold and warm** | One map to learn, two ways through it. You decide when to let the monsters out | Each state is a complete painting on the card, in its own set of four VZ colours, swapped in about a quarter of a second |
| **The eleven before you** | Every new power is taken from someone who got exactly that far. Where they died shows what stopped them | The world is painted, not tiled: each of these places can be one of a kind |
| **Big things, seen early** | You study a guardian through the ice long before you must fight it | Awake, it fills the screen: 25 streamed pictures a second, as in V-MAX and FOX FORCE FIVE, with you drawn live on top |

## The ark

One seamless world, **32 screens wide and 36 high** (4096 x 2048 dots, about 1,170 screens, four times TORWAKE's land). No flip-screens and no loading between rooms. Between regions are bulkheads two screens long, where the colours change behind a closed door.

| Region | Cold | Warm | In the ice |
|---|---|---|---|
| **The Berth** | your broken cradle; learn to run, jump, shoot | the one warm room at the start: home | nothing. An empty hollow, shaped like you |
| **The Stacks** | cliffs of cargo, icicles that fall when you shoot | flooded floor, vines to climb | **Old Mother**, a sea beast in the wrong place |
| **The Orchard** | glass trees, seeds in the frost | a jungle, hanging and hungry | **the Gardener**, a machine that prunes everything |
| **The Foundry** | silent presses, still belts | belts, hammers, molten metal | **the Smelt**, a furnace on legs |
| **The Well** | a frozen sea: walk on it, tunnel in it | a real sea, with currents | **the Shoal**: a thousand fish, one shape |
| **The Choir** | a mile of dead aerials | they sing; platforms move on the notes | **the Cantor**. It sings the notes you must dodge |
| **The Hull** | outside, on the skin of the ark: stars, very long jumps | always cold | **Eleven**, who is awake |
| **The Sleepers** | ten thousand cradles in rows | do you dare? | who has been opening them |
| **The Heart** | the last hearth | the end | |

## What you do

- **Run, jump, shoot in eight directions**, scrolling smoothly every way. You are a fifth of the view high, so there is always something to see ahead.
- **Heat** is your life. Warm things drop it. In the deep cold it leaks away, until you have the coat for it.
- **Curl up in a cradle** to save.
- **The map** draws itself, a cell for each screen, and shows which regions are cold or warm.

| Power | From | Opens | In a fight | Works in |
|---|---|---|---|---|
| **Curl** | Two | pipes and low gaps; you roll | drop sparks as you roll | both |
| **The Arc** | Three | sweep a rope of lightning round you while standing: wakes dead machines | reaches through walls of small fry | both |
| **Lamp** | Four | the dark decks | drives off what lives there | both |
| **Picks** | Five | climb any ice | hang and shoot | **cold only** |
| **Fins** | Six | swim against currents | fast under water | **warm only** |
| **Line** | Seven | swing from rings | pull shields away | both |
| **Kiln coat** | Eight | deep cold, and great heat | | both |
| **Second wind** | Nine | a jump in mid-air | | both |
| **Breaker** | Ten | charge through cracked walls; they **stay** broken | a ram | both |
| **Damper** | Eleven | **freeze a region again** | freeze an enemy and stand on it | both |

The **Damper** turns the game round at about the two-thirds mark. Until then each thaw is one-way, so every hearth is a decision; from then on you choose the state of each region, and all of the old map holds new routes.
No thaw may ever trap you. As in TORWAKE, a program will prove, each time the world is painted, that the quest can always be finished from every order of hearths.

Secrets beyond the story: heat cells, Arc boosts, the eleven's log discs, and rooms that can be reached in only one state.

## The story, in the order you find it out *(spoilers)*

1. Someone lit a hearth before you woke. There are footprints in the frost.
2. The suits in the ice are yours. The ark grows a new warden each time one is lost.
3. The guardians are not monsters but **cargo**: animals for a new world, grown huge in a thousand years of half-sleep. Old Mother can be fought, or led home to the Well. Several can.
4. Eleven is alive, and is trying to keep the ark frozen.
5. The ark is not lost. **It arrived nine hundred years ago.** Someone already lives down there.

Three endings: wake everybody, let them sleep on, or the one you earn by leading the guardians home. The last run through the ark is a race against the thaw, with every region changing round you.

## How it should look

- **Cold: buff, cyan, magenta, orange.** The rule: **anything orange is warm.** You, enemies, hearths, things to take. Nothing in the scenery may use it.
- **Warm: green, yellow, blue, red.** Blue is the dark. **Red is danger or a target**, and nothing else.
- Colour sets belong to the whole picture, hence the bulkheads: no view may ever hold a cold and a warm region together.

## How it works

The engine is TORWAKE's, in side view, with the guardians from FOX FORCE FIVE and V-MAX.

| Part | From | New work |
|---|---|---|
| Land in pieces of 64 x 32 dots, on two ring canvases | TORWAKE | prefetch must **lean ahead** the way you move |
| Cold / warm | TORWAKE's ages | chosen **per region**, kept in the save |
| Broken walls, opened doors | | a short list of pieces with a second version, looked up as they are fetched |
| What is solid | TORWAKE: one bit for 4 x 4 dots | four bits: solid, slopes, ice, water, ladder, harm |
| Guardians | V-MAX / FOX FORCE FIVE: 2K a picture | a fixed arena; each picture carries its own hit boxes; the film branches on what you do |
| Region code, creatures, music | TORWAKE's 6K overlays | one per region |
| Saves, films, title | TORWAKE, FOX FORCE FIVE | |

**Can it keep up?** This was the first question, because a hero falls faster than Wren walks. A picture is 2 fields, about 141,000 T, for 25 a second.

| Cost of a picture | T (about) | |
|---|---|---|
| Copy the view, show it | 32,000 + 24,000 | 40% |
| One piece of land, 1K off the card | 35,000 | 25% |
| **Left for the game, sprites, sound** | **50,000** | **35%** |

TORWAKE run in vzemu for this: a typical picture is ready after 59% of its time, 81 to 84% in the busiest 5%. A simulation of the ring at one piece a picture at most gives the hero's speed limits:

| Movement (dots, rows a picture) | Late pieces per 100 pictures, TORWAKE's prefetch | leaning ahead |
|---|---|---|
| Run: 4, 0 | 0.1 | 0 |
| Dash: 8, 0 | 2.5 | 0.1 |
| Fall: 0, 6 | 15 | 0.3 |
| Run and fall: 4, 6 | 28 | 1.8 |
| Fall: 4, 8 | 50 | 20: **too fast** |

So: **run 4, dash 8, fall 6 at most**. That is a screen width in 1.3 seconds and two and a half screen heights a second: brisk. A late piece means one picture shown a field or so late, not a hole in the world.
The guardians cost much the same: 2K off the card (about 47%) replaces both the view copy and the piece.

**Size, estimated:** 8 MB for the world in both states, half a megabyte for what is solid, 30 to 50 MB for guardians and films. V-MAX is 101 MB and FOX FORCE FIVE 257, so there is room.

## Controls (to be settled in the first slice)

| | keys | joystick 1 |
|---|---|---|
| run | M, comma | left, right |
| aim up; aim down, curl | Q, A | up, down |
| jump | SPACE | second button |
| fire; hold still for the Arc | S | fire |
| map | W | |

## What could go wrong

- **Feel.** Movement in steps of two dots at 25 pictures a second must still feel tight. Only playing it will tell.
- **Reading the picture.** Painted ground is beautiful, but a platform must look like one: every floor gets a clean light edge, and a program checks it.
- **Empty size.** 1,170 screens want filling. The painting is by program, but every region needs places designed by hand. If it feels thin, the world shrinks; it does not get padded.
- **Real hardware.** V-MAX and FOX FORCE FIVE stream well on the real VZ300. TORWAKE's land has only run in the emulator, and the numbers above come from there too.

## Order of work

1. **0.1, the slice:** a corner of the Stacks, 8 x 6 screens, cold and warm. Run, jump, shoot, curl; one hearth, one wall that stays broken, two creatures, a deep shaft to fall down, Old Mother in the ice.
   *It is there to answer: does it feel good on the real VZ300, and does the thaw make you gasp?*
2. **0.2, the guardian:** Old Mother awake, full screen, fought or led away.
3. **0.3:** the whole ark painted in both states, walkable, with the proof that it can be finished. Map and saves.
4. **0.4 on:** a region at a time: its creatures, its power, its guardian, its tune.
5. **1.0:** title, opening, endings.
