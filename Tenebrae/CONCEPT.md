# TENEBRAE
### A castle that turns over, for the VZ300 / VZ200 + BennVenn SD with 128K
*Working title. A Metroidvania in the style of Symphony of the Night, with its own castle, cast and story.*

**Verdict: feasible.** The riskiest parts already run in the emulator, in a playable game: **version 0.3** (see [README.md](README.md)). The one thing that falls well short of the original is continuous music. **Version 0.2 runs on a real VZ300**; 0.3 has only run in the emulator so far.

![Real screens](concept/real.png)

*Real screens from the look test, running in vzemu. Top: gallery, chapel, outer wall. Middle: ringing the bell, the castle rolling over, falling to the old ceiling. Bottom: the turned castle.*

![Version 0.1](concept/real01.png)

*Version 0.1. Top: sabre, pike, censer. Middle: the guard, the singer, the Organist's pipes. Bottom: the Organist, after the fight, the turned castle.*

![Version 0.2](concept/real02.png)

*New in 0.2. Top: the moth, twice; the ring behind the crack. Middle: the Librarian, the shop, a saved game. Bottom: the map of either castle; a coffin in the turned one.*

![Version 1.2](concept/real17.png)

*1.2. The drawn name, the carved frame, the wide films with their orchestra, and the page for the sound.*

![Version 1.1](concept/real16.png)

*1.1. The streamed show: the opening, the title, how it began, the game itself, the bell explained, guardians and wings.*

![Version 1.0](concept/real15.png)

*1.0. Top: before the title; how it began, twice. Middle: the whole map, from the walls to the rooms. Bottom: the fifteenth candle, and two of the three endings.*

![Version 0.15](concept/real14.png)

*0.15, the hound and the whole map. Top: asleep behind bars; running in the library; a leap in the turned Keep. Middle: thorns, and the hound going under them. Bottom: the whole castle on one map, standing and turned, and a single wing.*

![Version 0.14](concept/real13.png)

*0.14, the Keep's other guardians. The Portrait: in the gallery, reaching, painted over, swinging, and as the sea. The Index: asleep in the turned library, its drawers, its finger, and books that rain upwards.*

![Version 0.13](concept/real12.png)

*0.13, the Throne: the Lord asleep, his gaze, his sword, his bell, the dark, and the flames of his crown; a courtier bows, a crown sits, and a jester throws.*

![Version 0.12](concept/real11.png)

*0.12, the Outer Wall: the Gargoyle asleep, on the wing, with lightning and with rain; a raven, the north wind, a cannonball, bats, and an archer's arrow coming down.*

![Version 0.11](concept/real10.png)

*0.11, the Kitchens: the Cook asleep, at work, and with the hall for a pot; and his staff.*

![Version 0.10](concept/real09.png)

*0.10, the Cistern: the Drowned under his pool, awake, and with the hall full of water; and his neighbours.*

![Version 0.9](concept/real08.png)

*0.9, the Catacombs: the Ossuary, its candle, and those who lie there and do not.*

![Version 0.8](concept/real07.png)

*0.8, the Glasshouse: the Gardener's Wife, her candle, what grows there, and the test room.*

![Version 0.7](concept/real06.png)

*0.7, the Theatre: the Prompter, his candle, and the cast.*

![Version 0.6](concept/real05.png)

*0.6, the Ballroom: the Last Waltz, and those who dance on.*

![Version 0.4](concept/real04.png)

*0.4, the Clock Tower: the guardian's candle, the Escapement, and those who live there.*

![Version 0.3](concept/real03.png)

*New in 0.3: the whole castle. Blue: standing; magenta: turned. Among them the Outer Wall, Throne, Clock Tower, Theatre, Ballroom, Glasshouse, Cistern and Kitchens.*

![The plan](concept/plan03.png)

*The plan, drawn by the program that also decides what is solid. Above: standing. Below: turned. Red: great candles; magenta: powers and weapons; cyan: coffins; orange: bells.*

## The idea

You are **Ilse Varr**, the castle's bell-ringer, a hundred years dead. Somebody has rung your bell. *Tenebrae* is an old church service in which fifteen candles are put out one by one, until a great noise in the dark. In this castle, each candle keeps one member of the dead lord's court alive. Put out all fifteen.

**Ring the great bell and the castle turns over.** The picture rolls, and you fall onto what was the ceiling. Symphony of the Night has its inverted castle as a second half. Here turning is something you *do*, at any bell you have found, and the way on often lies through the other side:

- a door high in a wall is at your feet once the castle is turned;
- a pit becomes a tower, and a chandelier a stepping stone;
- each way up has its own creatures, treasures, colours and guardians.

This is also what sets it apart from HIBERNAUT: there the thaw changes *what is in* a place, here the bell changes *which way is down*.

## What you do

| | |
|---|---|
| **Fight** | a blade with reach and weight. Weapons differ in arc, reach and speed: rope, sabre, pike, censer |
| **Grow** | levels, strength, guard and luck; coats, rings and rods; things dropped by enemies |
| **Explore** | ten wings, each both ways up, and a map that counts to 200% |
| **Rest** | coffins fill your life and save |
| **Buy** | from the Librarian, an owl who sells weapons, clues and gossip for candle wax |
| **Change** | three other shapes: **moth** (flies), **smoke** (passes bars), **hound** (runs) |

Other powers: a second jump, a censer heavy enough for cracked walls, a lamp for the dark wings, hooks for hanging chains, and the Clapper, which rings any bell from afar.

The first six are rooms of one wing, the **Keep**, except that the Outer Wall and the Clock have grown into wings of their own. With the Catacombs below, that makes ten.

| Place | Standing | Turned | Guardian |
|---|---|---|---|
| Long Gallery* | windows, moonlight, portraits | you walk among the window tops | the Portrait |
| Chapel* | the rose window, the first bell | its glass is a floor of light | **the Organist** |
| Library* | shelves, the Librarian | books rain upwards | the Index |
| Clock* | a climb through the wheels | a long fall through them | the Escapement |
| Crypt* | skulls, stone saints | the dead hang from the roof | the Ossuary |
| Outer Wall* | towers and the moon | the sky is below you | the Gargoyle |
| Kitchens* | fires, hooks | grease and smoke | the Cook |
| Ballroom* | dancers who do not see you | they dance on the ceiling | the Last Waltz |
| Glasshouse* | roses that bite | roots | the Gardener's Wife |
| Cistern* | black water | a lake overhead, dripping | the Drowned |
| Theatre* | a play about you | the trapdoors open | the Prompter |
| Throne* | locked | open only when turned | the Lord, and one more |

*\* painted and walkable now, both ways up. All twelve guardians are there, the Organist, the Escapement, the Last Waltz, the Prompter, the Gardener's Wife, the Ossuary, the Drowned, the Cook, the Gargoyle, the Lord, the Portrait and the Index: the other two great candles, in the turned Cistern and the turned Catacombs, stand unguarded, and will stay so.* The fifteenth is Ilse's, and stands where she woke once the others are out.

What opens what: the **second jump** (the Organist) reaches the **moth**, the **censer** breaks cracked walls, **smoke** passes bars, moth and smoke together reach the **hound**, who alone slips under thorns, and **nine candles** thin the veil before the Throne.

## What is still only drawn

*The Organist, the map and the shop have since been built.*

![Mock-ups](concept/mocks.png)

*Mock-ups at the VZ's real 128 x 64 dots and four colours: a guardian, equipment, the map, the shop.*

## Can this machine do it?

### Measured in versions 0.2 and 0.3

It is built on HIBERNAUT's engine and has ten wings, both ways up.

| Question | Result |
|---|---|
| Can she be bigger and better animated than the hibernaut? | **Yes.** 20 x 17 dots, 12 poses each way. They live in 10K of RAM that belonged to the DOS |
| Can the castle turn over? | **Yes, in about 1.3 seconds.** The other castle is a second painting on the card; it takes no extra RAM |
| Is it quick enough? | **About 92% of pictures come on time** (25 a second) under rough random play, 82 to 98% depending on the place; 78 to 95% while flying. The look test managed 85% |
| Can the backgrounds move? | **Yes.** Clouds, stars, cogs, the pendulum, banners, portraits' eyes, books, the organ's pipes and all candles. See below |
| Can a boss fill the screen? | **Yes.** The Organist is 608 pictures of film, with 98 to 100% on time |
| Can she change shape? | **Yes, at once.** The moth is small enough to lie with the other drawings. The hound's pictures lie in 2K that were free below the screen's own memory. Between bars she is a puff of smoke |
| Can the whole castle be one place, without loading screens? | **Yes.** It is 4096 x 1152 dots each way up, about 650 screens. Going from one wing to another costs 0.06 seconds |
| Can it be finished? | **Proved**, by a program that tries every order of powers, candles and bells: all 56 things are in reach, and there is a way back from everywhere |
| Can it save? | **Yes**, on the card, in under a third of a second |
| Does it break? | In 60 random runs: no card errors, no snow, no crash, with a slowed-down card and the strict card rules on |

### Moving backgrounds instead of parallax

The walls are painted four times over, each a little different. When the card has nothing more urgent to do, the game swaps one visible piece of wall for its next version. Flames are quicker, and drawn from memory. It costs card space (about 900 moving pieces for each way up) and almost no RAM. **Things move most when you stand still or walk slowly**; at a full run the card is busy with new walls, so they move less often.

### Memory

| | Used now | Room | Full game |
|---|---|---|---|
| Engine | 6.2K | 6.5K | weapons, levels, flames, the moth and the sound are in |
| A wing's own creatures: how they think | 1.1K | 1.5K | off the card with the wing |
| A wing's own creatures: drawings | 4.5K | 4.5K | the same; five kinds fill it |
| Tune | 0.5K | 0.5K | off the card with the wing; 32 of them |
| Game | 9.1K | 10K | roomier since 0.4: how the creatures think has moved out |
| Map, saving | 2.3K | 4K | off the card when needed |
| Librarian, films, last candle | 3.1K | 4K | the same |
| Objects, the wing she is in | 5.5K | 5.5K | the wing's own 2K comes off the card as she enters it |
| Weapon | 1.6K | 1.75K | only the one in her hand; the others come off the card |
| Fight | 1.1K | 2.6K | off the card when a fight starts |
| Her poses | 9.7K | 10K | the hound has 2K of its own |

### The card (1.4 is 51.8 MB)

| | |
|---|---|
| Ten wings, both ways up, about 1,300 screens | **10 MB, done** |
| Twelve guardians as streamed film | **19 MB, done**, 1.6 MB each on average |
| Opening, title, attract show, endings | **21 MB, done**: six minutes of film, full screen, 25 pictures a second |
| **Together** | **51.8 MB**. Size is not the limit: the way the game counts units reaches 128 MB, and with 24-bit units more (FOX FORCE FIVE is 257). What is limited is the number of *pieces* the file lies in: 341. A freshly formatted card has one |

### Against Symphony of the Night

| | |
|---|---|
| Big castle, map, secrets, save rooms | **yes** |
| Inverted castle | **yes, and at will** |
| Screen-filling bosses | **yes**, as in HIBERNAUT: streamed film with her drawn live on top |
| Levels, equipment, drops, shop | **yes**: small numbers and menus |
| Shape changes | **yes**: the moth flies, the hound runs, smoke passes bars |
| Different weapons | **yes**: the blade is a drawing of its own. Clothes show in the menu, not on her |
| A crowd of enemies | **three or four at once**; more slows it |
| A familiar | **perhaps**, a small one, in quiet rooms |
| Layers scrolling at different speeds | **no**: the view is one painting, but things in it move |
| Many colours | **no**: four at a time, one set for each way up |
| Continuous music with real sound | **in the films**: six voices, streamed, beside a full picture (an orchestra was tried in 1.2 and 1.3: it cost a quarter of the picture and a third of its speed, and the speaker could not do it justice). **Not while you play**: there short blips and drums, as in HIBERNAUT 1.1 |

## How it should look

- **Standing:** blue night, green stone, yellow light, red blood. **Turned:** magenta, cyan, buff, orange.
- **Solid red (or orange) means alive or dangerous**: her hair and cloak, eyes, shields, bats. In the scenery only flames, and broken up with dots in glass and banners.
- Every floor has a light edge, and nothing else gets such an unbroken line.
- Furniture stays dim behind the action. The library was too busy at first and has been darkened.

## What could go wrong

- **Feel.** A blade is less forgiving than a gun: its reach and timing need your hands, not a test program.
- **Two castles, one map.** Every room must be worth walking both ways up, and nobody may get trapped. A program now tries every order of bells and powers after each change; it found two traps while the castle was being drawn, and both are gone.
- **The turned colours** are loud. If they tire the eye, that castle can be painted on buff instead.
- **Real hardware.** 0.2 runs on the real VZ300, her poses' borrowed bank included. The VZ200 has not been tried at all.
- **Size.** This is roughly half as large again as HIBERNAUT. That is why there are ten good wings and not twelve thin ones.

## Order of work

1. ~~Look test~~: done.
2. ~~**0.1:** speed, three weapons, levels and drops, two more creatures, the Organist, moving backgrounds~~: done.
3. ~~**0.2:** the first shape change, the map, coffins that save, the Librarian~~: done, and it runs on the real VZ300.
4. ~~**0.3:** the whole castle painted both ways and walkable, with the proof that it can be finished~~: done.
5. **0.4 on:** wing by wing: creatures, guardian, tune. ~~The Clock Tower~~: done (0.4). ~~The Ballroom~~: done (0.6). ~~The Theatre~~: done (0.7). ~~The Glasshouse~~, and a test room: done (0.8). ~~The Catacombs~~: done (0.9). ~~The Cistern~~: done (0.10). ~~The Kitchens~~: done (0.11). ~~The Outer Wall~~: done (0.12). ~~The Throne~~: done (0.13). ~~The Portrait and the Index~~: done (0.14). ~~The hound, the whole castle's map~~: done (0.15). ~~Tunes for all ten wings, both ways up~~: done (0.5).
6. ~~**1.0:** opening, endings, attract sequence~~: done.
7. ~~**1.1:** fairer guards, the rewind to the coffin, everything before the game streamed with sound~~: done.
8. ~~**1.2:** an orchestra for the films, the name drawn, a gothic frame, sound to the speaker, the cassette socket or both~~: done.
9. ~~**1.3:** new tunes for the Cistern and the Catacombs, the whole game played by a program and its difficulty evened out, the cassette socket's own table~~: done.
10. ~~**1.4:** full-screen films at 25 pictures a second, six clear voices instead of the orchestra~~: done.
11. ~~**1.5:** every creature and guardian measured against simulated human players, and made fair without rewarding button mashing~~: done.
12. ~~**1.6:** chains that can be seen, and climbed with up alone~~: done.
13. ~~**1.7:** travel between used coffins, once the Organist is beaten~~: done.
14. ~~**1.8:** the endings, the opening and how it began drawn anew, with solid things and light~~: done.
