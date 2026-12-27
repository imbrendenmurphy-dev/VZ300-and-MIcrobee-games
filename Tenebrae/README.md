# TENEBRAE 1.8

For the VZ300 with BennVenn's SD card and 128K. 1.8 has been tested on a real VZ300. The idea and the plan are in [CONCEPT.md](CONCEPT.md); the blurb, with pictures and tech specs, is in [BLURB.md](BLURB.md).

**Run it:** `VZonPC.exe release\TENEBRAE.VZ --sd release`. For the real card, copy `release\TENEBRAE.VZ` and `release\TENEBRAE.DAT` to it. If the game says `TENEBRAE.DAT: COPY IT AGAIN`, the file lies on the card in more than 341 scraps (never on a freshly formatted one): delete it there and copy it again, or format the card first. **Your saved game is inside `TENEBRAE.DAT`:** copying a new one over it loses the game. Rebuilding keeps the one in `release\`, and 1.3 reads games saved by 0.3 to 1.2. (Two great candles have moved to the Keep, from the turned Theatre and the turned Glasshouse: candle ends lie there now. A game that had them out already keeps its count, which stops at fourteen.)

| | Keys | Joystick 1 |
|---|---|---|
| Run | `M` `,` | left, right |
| Jump | `SPACE` | button 2 |
| Strike | `S` | fire |
| Climb, go in / duck | `Q` / `A` | up / down |
| Change weapon | `W`, or `Q`+`S` | up + fire |
| Map | `E` anywhere, or `Q` at a coffin; then `Q` `A` `M` `,` other wings, `S` the other castle, `W` the whole castle at once | up at a coffin (the whole castle: `W` only) |
| Travel | `Q` at a coffin, once the Organist is beaten; then `M` `,` which coffin, `S` go, `Q` the map, `E` back | up at a coffin; left and right; fire goes; up again for the map |
| Tune on or off | `T` | |
| Moth (once found) | `SPACE` once more in mid-air; again, or `S`, to change back | button 2; again, or fire |
| Hound (once found) | `A`+`SPACE` on solid ground; again, or `Q`, to change back | down + button 2; again, or up |

**In it:** the whole castle: ten wings, both ways up, without loading screens. Six bells turn it. Fourteen great candles are to be put out: strike them; one is the Organist's, and those in the Clock Tower, the Ballroom, the Glasshouse, the Catacombs, the Cistern, the Kitchens, the Outer Wall and on the Theatre's stage belong to somebody too, and so do the two in the Keep and the last. Only those in the turned Cistern and the turned Catacombs stand alone. When nine are out, the way to the last one opens.

**In the Keep, where you begin:** six rooms. The pike is on a high shelf in the standing castle, the censer in the turned one. Ring the bell with three strikes to turn the castle. The way up to the Organist is the red door in the organ, left of the first bell (press `Q`). Beating him gives a second jump in mid-air.

- **Coffins** fill her life and save the game. There is one saved game, kept twice in case the power goes while it is written.
- **The Librarian** sits in the middle of the library, standing castle: `Q` in front of the desk. A whetstone (three times), a coat, a chart, powder for wings, and gossip, which is free.
- **The map** shows a wing at a time, both ways up, and counts to 200%. You can look at any wing you have been in. **`W` shows the whole castle on one screen:** move the frame with `Q` `A` `M` `,`, and `W` again goes closer. What you have not seen stays dark. Red dashes are coffins, and with the Librarian's chart everything you have not taken yet blinks.
- **Cracked walls** want something heavy. **Bars** let only smoke through. **Thorns**, low over the floor, let only the hound through.

**New in 1.8: films worth winning for**

- **The three endings are new from the first picture to the last:** about a minute each, in solid, lit, moving scenes, with music written to them, and each ends on a picture that keeps moving for as long as you look.
- **The opening is new around the guardians' cuts**, which are as they were: the moon and the bats, the flight over the sea to the castle, the bell from underneath, the fall down the great stair, the lid, her eye, her face in the storm, and the castle turning over.
- **How it began is new too,** picture by picture, with the same words. The castle under the title's name is the one from the films.
- Nothing in the game itself has changed. The saved game lives inside `TENEBRAE.DAT`, so copying the new file onto the card replaces it with an empty one.

![The opening in 1.8](concept/films-1.8.png)

**New in 1.7: from coffin to coffin**

- **Once the Organist is beaten, the coffins she has lain in open into one another.** At any coffin press `Q` (or push the stick up): the map shows the next one, blinking, with the name of its wing. Left and right go through them all, in both castles; `S` or fire takes her there.
- **She flies there as the moth**, the castle rushing past, just as when she has fallen. `S` or `SPACE` cuts it short. If the coffin is in the other castle, the picture turns over first.
- **Only coffins she has used count**, and before the Organist nothing has changed: falling somewhere dangerous still matters.
- The saved game lives inside `TENEBRAE.DAT`, so copying the new file onto the card replaces it with an empty one. (`py build.py` keeps the one in `release`; one from 1.6 only knows the coffin she wakes at.)

**New in 1.6: chains one can see and climb**

- **Whoever falls into the Catacombs can get out again.** There always was a way, up the chain one falls past, but it hung just out of reach: up alone did nothing, one had to jump and hold up, and nothing said so.
- **Hold up (`Q`) under any chain** and she leaps for its end and climbs, from a few dots to either side too. In mid-air she catches it just as easily.
- **The end of a chain is a red ring**, and a line of text tells you so where you fall in.

**New in 1.5: fair to a human being**

Every creature and guardian has been met by simulated people instead of a trained bot: they see everything 0.28 s late, misjudge distances, have lapses, and cannot change keys faster than hands do. One only mashes the button, one is wary but knows nothing, one has been told the trick (`tests/fair.py`, `tests/fairfight.py`). What was unfair has been changed:

- **The ghosts (choirboys)** no longer cling. While faint, one hovers a sword's length off; then it stands and sings for half a second; then it comes. Face it, keep still, and strike when it sings. A cut throws it back. The pike reaches it now; it used to settle a row too low.
- **The shield guards** rest longer behind the shield, and the turned ones take one life, not two.
- **Longer warnings or longer rests** for the cuckoo, the raven, the lake's light, the cleaver, the clock's hands, the mirror and the tragedian. The bat bites once and flies off, and the bees scatter after a sting. The horse's halves hurt only on the way out. The puppet keeps still while you flicker. The rose's head hangs open after a snap: cut it then.
- **Most creatures take two or three blows** when you first get there, where many fell at one.
- **Guardians: look before you strike.** Whoever is caught in the middle of a stroke loses two lives instead of one (not at the Organist, the first of them; never with the Librarian's coat). Whoever has just been hurt strikes a quarter as hard while flickering. Most of them can take more, too.
- **Every one of the 60 attacks can be dodged** from every place on the floor, by somebody who does nothing for the first 0.28 s (`tests/dodge.py`; the Drowned's were reckoned as if he had no water).
- **The Index** had a spot where one could stand and strike and hardly ever be touched. It is gone.

**New in 1.4: full pictures again, and six clear voices**

- **The films fill the screen**: 55 of its 56 rows instead of 43, and 25 pictures a second instead of 16.7. The carved frame is gone. The title has its castle back under the name.
- **The music has six voices** instead of an orchestra that the speaker could not do justice to: the tune, a second voice, the bass, two that hold the chord, one that runs through it; drums between, and the noises of the picture. Each is a train of short pulses. The notes of a chord are tuned in whole ratios and each begins at the moment that lets its pulses miss the others', so almost nothing has to be rounded: what is left over lies 16 to 25 dB under the music (the orchestra's hiss: 13).
- **The cassette socket gets its own six-voice stream**, made for high and low only.
- **The sound page counts the voices** (`O` at the title, the last test): one after another until there are six, a candle for each. 37 seconds; any key ends it.
- **The turned castle's tune** has its chords turned over too, not the tune alone.

**New in 1.3: played from beginning to end, and evened out**

- **The Cistern and the Catacombs have new tunes**, two each, one for each way up: a boat song and a dance of bones. All four are in `sound/`.
- **A program now plays the whole game** with keys alone, at middling and at poor skill, and writes down what it went through (`tests/whole.py`, `tests/hard.py`). It found the game hardest at the start and easiest at the end, so:
  - **Guardians stay guardians.** What she has learnt counts in full against them up to 2, and a quarter of what is beyond. (Lamps found with twelve lives make her arm stronger, without end; whoever was met late fell in eight seconds.) In the castle she is as strong as before.
  - **From seven candles on**, a guardian's blow takes two lives once it is half beaten, unless she wears the Librarian's coat.
  - **The last four levels** take about a third longer to earn.
  - **The Ossuary and the Escapement** fall sooner. They beat most players at the first try.
- **The pike can ring the bells.** Until now it went under them, unless she jumped.
- **The cassette socket** was wrong in 1.2: on a VZ300 only one of its two latch bits is connected, so the middle step came out as loud as the top one and roughened the films' music. It is now given high and low only.

**New in 1.2: an orchestra, a proper title, and where the sound goes**

- **The films had an orchestra** (1.2 and 1.3): 27 steps of loudness, at the price of a wide picture of 43 rows, 16.7 times a second. 1.4 took it out again.
- **The name TENEBRAE is drawn**, in gothic letters, with a sword for its T.
- **`O` at the title: where the sound goes.** `M` `,` choose the speaker inside, the cassette socket, or both; it takes effect at once, in the films and in the game. Each has its own page with four things to hear: `Q` `A` choose, `S` plays (one long tone, eight notes upwards, noises of the game, the player's voices counted), `E` goes back. The choice is kept in the saved game; without one, until you switch off.
- **For the cassette socket** use an amplifier, powered speakers or headphones with a volume control, and begin quietly. VZonPC itself does not play that socket: with CASSETTE OUT it is silent, which is right. `taperec mean FILE.wav` in vzemu records it.
- **The socket's levels**: on a VZ300 only one of its two latch bits is connected (HADAL's `SOUND-PLAYER.md` has the circuit), so it knows high and low and nothing between. Since 1.4 it has its own stream, see above.

**New in 1.1: a fairer guard, the way back, and a proper show**

- **The guards with shield and lance** give you time now. Before a thrust the lance is drawn back and shivers for two thirds of a second. Duck (`A`) and it goes over you. Afterwards the lance is on the floor and the shield is down for almost a second: strike. Then the guard takes a few steps back instead of thrusting again at once. A thrust takes one life, not two (two in the turned castle), and they fall sooner.
- **When she dies**, a moth leaves her and the view rushes back through the castle to the coffin she wakes at: about four seconds from anywhere. `S` or `SPACE` cuts it short.
- **Switched on, it is a film**: 43 seconds with music and effects streamed from the card, ending in the title, which is streamed too. Leave the title alone and the show goes round, three and a half minutes: how it began; the game itself, played; how to beat a lance; what the bell does; the turned castle; the twelve guardians, by name; three of the fights; her three shapes; a tour of eight wings. Any key is the title.
- **The three endings** have their own streamed music, and a last page that plays on.

**New in 1.0: a beginning and an end**

- **A new game** begins with how it all began (44 seconds). `SPACE` or `S` goes on, always.
- **The fifteenth candle** is Ilse's own. Once the other fourteen are out it stands where she woke, in the standing Keep. Strike it and choose. `E` means: not yet. Nothing is written down, so you can go on afterwards and choose differently.
- **Three endings**, one of them only for whoever has found all 56 things. Each closes with a page that counts your level, your things and your map.
- **The whole castle's map** (`W`) now shows the castle: first its walls and lit windows, then what you have found inside them. What you have not found is solid stone.
- **The Librarian** has more to say towards the end.
- **The test room** can show the films: GO TO, A FILM.

**The hound and the whole castle on one map, since 0.15**

- **The hound** is her third shape. It runs twice as fast as she does and leaps twice as far, though not as high. `S` bites, also while running; `W` does nothing. It is as low as the moth. In mid-air, jump makes it the moth, if you have that. Water makes her herself again, and before a guardian she cannot change into it. On a ledge, down and jump is still the way down through it.
- **Four places under thorns** hold a lamp or candle ends: in the Keep, the Clock Tower, the Outer Wall and the Catacombs.

**The Keep's other two guardians, since 0.14**

- **The Portrait** hangs in the first gallery, too high for you until you can jump twice. It is of you. Strike the candle on the ledge before it. Its hands come down where the floor is red. The brush paints low from the left (up on a ledge), then head-high from the right (down, and duck), then low again. When the frame swings, duck in a corner; then it drops in the middle. When the picture turns into the sea, jump the waves or stand on a ledge. Paint drips where the floor is red, and burns while it is wet.
- **The Index** sleeps on the floor of the turned library, behind its candle. Its drawers shoot out low (up on a ledge), then high (down, and duck), then low. Its finger reads along the floor from left to right, twice: stand between the red marks. Cards come down like leaves. The stamp falls left, right, and in the middle. Books rain upwards: stand where the floor is not red.

**The Throne, since 0.13** (through the veil, nine candles later; or by the test room):

- **Courtiers** turn every blow but the censer's. Bow to one (duck close to him): he must bow back, and then he can be cut.
- **Crowns** come down on your head, will not let you jump, and hurt if you wear one too long. Bow, and it falls off; then strike it.
- **Banners** have an eye. While it is open, whoever moves or strikes is hurt. Stand still.
- **Jesters** throw a ball to where you stand. Strike it back, and it finds him.
- **Chairs** run under you and carry you off to the end of the floor, where it hurts. Jump, or strike.
- **The Lord** sleeps on the floor of the turned hall, in front of the last candle. Strike his eye. Where he looks, it burns: first left, then right, then the middle. His sword comes low from the left (up on a ledge), then high from the right (down, and duck), and both again. When the bell swings, duck at the far end. When it goes dark, keep away from where the floor is red; the same goes for the flames of his crown. A blow does him half the harm it does the others, and once he is half beaten his count double: come with nine candles' worth of levels.

**The Outer Wall, since 0.12** (above the Theatre):

- **Cannonballs** roll to and fro and cannot be cut. Strike one and it goes off the other way, twice as fast, takes along whoever is in its way, and breaks at the end of its floor.
- **Ravens** call, and come down at your head in a long curve. Duck and they go over you.
- **Bats** sleep under the roof. Walk by and they sleep on; strike or jump below them and they wake. After a while they go home.
- **Archers** shoot at the sky, and the arrow comes down where you were. Keep walking, or stand under a ledge.
- **The north wind** sits on a pedestal and blows you back. Duck, and it goes over you.
- **The Gargoyle** sits on the wall before the moon, under the ledge with his candle. His water runs along the wall and back: jump it, or get up on a ledge. When he flies, he comes low first (up on a ledge), then head-high (down on the floor, and duck); he can be struck as he goes by. When he beats his wings, walk against the wind, or it takes you to the spikes. After lightning, jump what runs along the floor. When he goes up and does not come back, look where the floor is red: he comes down as stone.

**The Kitchens, since 0.11** (below the Ballroom):

- **Rats** take ten of your wax and run. Cut one down and you get it back. If you have none, they bite.
- **The cleaver** follows you overhead, shivers, and comes down. Its edge turns a blow, until it is stuck in the floor.
- **The meat hook** comes down for you and takes you up. At the roof it hurts: strike or jump before that, or use it as a lift. Stand beside it and you can cut it.
- **The scullion** carries a pile of plates. Struck, he drops them on whoever struck him: step back. After that he only runs.
- **The pepper pot** hurts nobody, but in its cloud you sneeze, and no blow of yours lands. Wait until it settles.
- **The Cook** sleeps behind his candle, between two fires in the eastern kitchen. Keep behind the cleaver as it goes along the floor; duck under the flame; jump the low plates and duck the high ones; look where the floor glows. When the hall fills with soup, swim up from the fire, and then keep down from the lid.
- Under water, `Q` now swims up past shelves too.

**The Cistern, since 0.10** (under water while the castle stands, dry when it is turned):

- **Crabs** have a hard shell. The first blow only turns one over and sends it sliding. Cut it while it is on its back; soon it is on its feet again.
- **A light in the water** comes nearer. There is a mouth behind it: get out of its way when it opens, or cut the light first.
- **What drips from the roof** falls when you walk under it, lies there as a puddle, and creeps after you. It can be cut only once it has stood up.
- **The diver** is slow. Cut him, and his air carries him over your head: turn round.
- **Eels** fill themselves up and let go. On land the spark runs along the floor: jump. In the water it is all round them: swim away.
- **The Drowned** has the great candle at the bottom of the eastern pool. Strike it to wake him. Jump the anchor and the sound of his bell; stand on a ledge when he strikes the water; run when he breathes in. When the hall fills up, swim, and mind the fish.

**The Catacombs, since 0.9** (below the Keep):

- **Bones** fall into a heap when you cut them down, and stand up again after a while. Strike the heap.
- **Skulls** rise to the height of your head, chatter, and come straight on. Duck, or cut them as they come. One that hits a wall is dazed.
- **Spiders** come down on whoever walks under them, hang there for a moment, and climb up again.
- **The sexton** throws earth in a high arc: go close, and it flies over you. Struck, he sinks into the ground and comes up behind you.
- **Hands** under the floor hold whoever steps on them, and soon they pinch. Jump, or strike.
- **The Ossuary** keeps the great candle on the high ledge in the lowest room, in front of the cage of ribs. Strike the candle to wake it. Its heart can be cut only while the ribs are open. When the walls come in, stay in the middle; when a serpent rises, the ground under its arch is safe.

**The test room, since 0.8.** Secret, for trying things out. On the title press `M` `,` `M` `,` `E`, one after the other.

- Choose a wing, which way up, and where in it: any coffin, the bell, or beside anything that can be taken. Or choose a guardian, and the fight begins at once.
- Also the level (1 to 9), the weapon, all powers or none, and whether blows hurt you.
- `Q` `A` choose a line, `M` `,` change it, `S` goes, `SPACE` is back to the title.
- **`R` brings you back here from anywhere**, a fight included. After a fight you are back by yourself, and it says who won.
- Nothing is saved while you are trying things: a coffin says TEST: NO SAVE, and your real game stays as it is.
- New wings' things and new guardians appear in it by themselves (`build.py`, `testroom()`).

**The Glasshouse, since 0.8** (east of the Ballroom, behind bars):

- **Roses** in pots snap at you. Shut, they are hard; cut the head while it is out.
- **Bees** go after whatever moves. Stand still and they lose interest. A blow scatters them for a moment.
- **Creepers** grow down from the roof to your height. Each cut makes them shorter.
- **Mandrakes** come up when you are near, take a breath, and scream. Be quick, or be away.
- **Toadstools** throw up whoever lands on them: hold the jump button and you go twice as high as you can jump. Struck, they cough.
- **The Gardener's Wife** looks in from outside, in the east room; the candle is at the top. Shears come high, then low: duck, then jump. When the watering can tips back, run past under it.

**The Theatre, since 0.7** (west of the Keep, behind a cracked wall):

- **Pantomime horses** prance about. Cut one, and it comes apart: the halves run off in both directions, and back.
- **Puppets** are jerked along towards you. Cut the strings above the head, and that is the end of them at one stroke.
- **The limelight** follows you, slower than you run. It turns red before it burns.
- **Tragedians** die beautifully as soon as they are cut, and get up again. Cut them while they lie there.
- **Devils** come up through a trapdoor when you are near. The lid rattles first.
- **The Prompter** keeps the great candle at the top left of the stage. He is asleep, and plays the moon. The candle in the turned stalls belongs to nobody. When the curtain closes, stay in the middle.

**The Ballroom, since 0.6** (east of the Keep):

- **Dancing couples** waltz on and see nobody. Cut one partner down, and the one who is left does see you: after a moment he comes running.
- **Masks** creep up while you look away. Look at one and it stays where it is.
- **Chandeliers** drip burning wax. They shake first, and the wax burns on the floor for a moment.
- **Footmen**, headless, throw glasses at whoever keeps a distance. Go close, or strike the glass out of the air.
- **Mirrors** give back every blow a moment later. Strike, then step away or duck.
- **The Last Waltz** keeps the great candle in the east room, above the sleeping gown. Strike the candle to wake her. One gown, two people: she can be hurt, he has a rapier. Strike when she looks at you. When she whirls, get up on a ledge.

**Fixed in 0.6** (a fault of 0.5): after the Escapement was beaten, the fight began again and its candle was never marked as taken; another treasure of the Clock Tower was marked instead.

**Music everywhere, since 0.5.** Every wing has a tune of its own, and another for the turned castle: the same one running backwards, or hung upside down, so that every step up is a step down. The Organist has a tune as well. An effect silences the tune while it sounds. `sound/` has a recording of each: standing first, then turned.

**The Clock Tower, since 0.4** (above the Ballroom, up the chain):

- **Tin soldiers** wind themselves up when they see you and run at you. When they have run down they are harmless and easily cut.
- **Clock hands** spin, take aim, and fly in a straight line.
- **Weights** fall on whoever walks under them and are wound up again. Nothing cuts them.
- **Loose wheels** roll until something stops them, and drop off every edge. A strike sends them away from you.
- **Cuckoos** shoot out of their houses at head height: duck.
- **The Escapement** keeps the tower's great candle, in front of the sleeping dial. Strike the candle to wake it, then strike its face.

**It is complete:** ten wings both ways up, twelve guardians, three shapes, fifteen candles, three endings.

**Where the new things are (spoiler):** the moth sleeps on a high shelf in the turned crypt and needs the second jump. The crack only the moth can pass is high in the east wall of the outer wall; a ring lies behind it. The censer breaks cracked walls. The smoke waits in the turned Kitchens. The hound sleeps behind bars beside the ring's room in the standing Keep: it takes the moth and the smoke to reach it. The last candle is in the turned Throne, below the Keep, through the veil at the foot of the turned clock shaft.

## Building

`py build.py` paints what has changed, assembles, and writes `release\`. After a change to one wing, `py tools\paint.py 7` paints only that one. `tools\fix.py src\main.asm` turns a `jr` that no longer reaches into a `jp`.

| | |
|---|---|
| `src/main.asm` | start, screen, keys, sound |
| `src/view.asm` | the scrolling view, the card, pieces of wall that move |
| `src/arms.asm` | weapons, levels, damage numbers, panel, flames |
| `src/game.asm` | her, creatures, things, bells |
| `src/moth.asm` | her other shape; what the map remembers |
| `src/cast_dead.asm`, `src/cast_clock.asm` | how those who live in a wing think and are drawn; loaded with the wing, 6K with their drawings (`tools/sprites.py`, `tools/clockfolk.py`) |
| `src/blip.asm`, `tools/tunes.py` | the music, HIBERNAUT 1.1's player; the tunes |
| `src/ov_fight.asm` | the fights, loaded when they start; `tools/organist.py` and `tools/escapement.py` make the films |
| `src/hound.asm` | her third shape |
| `src/ov_tale.asm`, `src/pages.asm` | the Librarian, the last candle |
| `src/ov_show.asm` | the player: pictures and sound streamed from the card, the title's round, the endings |
| `tools/show.py` | what the show is made of, in which order, and what the panel says |
| `tools/score.py`, `tools/speaker.py` | its music and effects; how six voices share a speaker that knows three places. The build stops if the result would sound shrill |
| `tools/logo.py` | the name |
| `src/ov_sound.asm`, `tools/soundpage.py` | where the sound goes, and four things to hear |
| `tools/opening.py`, `tools/demo.npz` | the opening, the title, the explaining films; the game, filmed by `tests/record.py` |
| `tools/voices.py` | the sound page's last test: six voices, one after another, and their candles |
| `tools/legend.py`, `tools/endings.py` | the opening and how it began; the three endings. `py tools/legend.py intro:3` or `py tools/endings.py burn:2` draws a sheet of one scene |
| `tools/ray.py`, `tools/keep3d.py`, `tools/nave3d.py`, `tools/ilse3d.py` | what they are drawn with: light on solid things; the castle, the nave, her head |
| `tools/reels.py`, `tools/outside.py` | the hearse, the last candle; the castle from outside, around the map |
| `src/ov_menu.asm`, `src/save.asm` | the map, the Librarian, saving; loaded when wanted |
| `src/tester.asm`, `src/ov_test.asm` | the test room |
| `tools/castle.py` | the plan: every wing's rooms, ledges, ways, things, coffins, bells, words |
| `tools/prove.py` | the proof that the game can be finished and nobody is ever trapped |
| `tools/pilot/Pilot.cs` | finds the keys that take her from one place to another, with the game's own jumps (for `tests/whole.py`) |
| `tools/paint.py` | the wings, both ways up, in four phases |
| `tools/sprites.py` | her, weapons, creatures |
| `tools/organist.py`, `tools/escapement.py`, `tools/lastwaltz.py`, `tools/prompter.py`, `tools/gardener.py`, `tools/ossuary.py`, `tools/drowned.py`, `tools/cook.py`, `tools/gargoyle.py`, `tools/lord.py`, `tools/portrait.py`, `tools/index.py` | the guardians' films |
| `tools/clockfolk.py`, `tools/ballfolk.py`, `tools/stagefolk.py`, `tools/glassfolk.py`, `tools/bonefolk.py`, `tools/lakefolk.py`, `tools/cookfolk.py`, `tools/wallfolk.py`, `tools/courtfolk.py` | the creatures of the Clock Tower, the Ballroom, the Theatre, the Glasshouse, the Catacombs, the Cistern, the Kitchens, the Outer Wall and the Throne |
| `tools/pages.py` | the map's pages, the Librarian close by |

What the shop sells and everything said are in `build.py`. If the order of what is saved changes (`sv0` to `sv1` in `src/game.asm`), `SAVEV` in `src/save.asm` must go up. A build keeps the saved game in `release\` if it can still be read.

## Tests

All use `..\VZonPC\vzemu.exe`; pictures go to `build\t`. None takes much longer than a minute, but for the proof.

| | |
|---|---|
| `tools/prove.py` | (run it after every change to `tools/castle.py`; about three minutes the first time) |
| `tests/gates.py [part]` | every way from wing to wing, cracked walls, bars, candles, the veil, everything that can be picked up, all bells |
| `tests/speed.py [seed]` | random play in 48 places, two or more in each wing: speed, card errors, snow |
| `tests/show.py [sound] [sheet]` | the streamed show: is the sound what was made, even, not shrill, on four kinds of card; a sheet of the whole round |
| `tests/record.py [piece ...]` | films the game for the show (run it again after changing how the game looks, then build) |
| `tests/guard.py`, `tests/rewind.py` | four ways to meet a guard; the way back to the coffin |
| `tests/wings.py`, `tests/tour.py` | pictures of every wing |
| `tests/arms.py` | joystick, weapon change, pickups, levels, second jump, the Organist's attacks |
| `tests/menus.py [part]` | saving, going on, a card that refuses; the map; the shop; the moth and the way to the ring |
| `tests/output.py [part ...]` | where the sound goes: the three pages, what comes out of the speaker and out of the tape socket, that it is remembered |
| `tests/profile.py [slow / sc]` | is the speaker moved every 184 T?  Where not? (Run it after a change to `src/ov_show.asm`) |
| `tests/story.py [part ...]` | the films, the title left alone, the fifteenth candle, the three endings, the last page |
| `tests/endings.py` | films the three endings as the screen shows them; `py tools/promo.py index end_out 60` makes a sheet |
| `tests/hound.py [part ...]` | the hound: where it lies, changing, running, biting, thorns, water, guardians, the bell, its speed in every wing; the whole castle's map |
| `tests/moth.py` | speed while flying; menus with a slow card and no joystick interface |
| `tests/fight.py [seed] [organist / escapement / lastwaltz / prompter / gardener / ossuary / drowned / cook / gargoyle / lord / portrait / index]` | the twelve guardians, five ways each; the Lord also with the levels she will have by then |
| `tests/flood.py`, `tests/pot.py`, `tests/gargoyle.py`, `tests/lord.py`, `tests/keepers.py` | the water in the Drowned's hall, and his breath; the Cook's, the Gargoyle's, the Lord's, the Portrait's and the Index's attacks, and how to escape them |
| `tests/tower.py`, `tests/ball.py`, `tests/stage.py`, `tests/glasshouse.py`, `tests/catacombs.py`, `tests/cistern.py`, `tests/kitchens.py`, `tests/wall.py`, `tests/court.py` | the Clock Tower's, the Ballroom's, the Theatre's, the Glasshouse's, the Catacombs', the Cistern's, the Kitchens', the Outer Wall's and the Throne's creatures, each where it lives |
| `tests/sound.py [names]` | records the tunes while she plays (`build/t/m/`), alone and among creatures, and compares them with what is written |
| `tests/testroom.py` | the test room: its keys, every place of every wing, every guardian won, lost and left, nothing saved |
| `tests/things.py` | can she run past something without picking it up? |
| `tests/whole.py [seeds] [minutes]` | the whole game, played with keys alone from NEW GAME to an ending, by players of middling skill (seeds 1 to 4) and poor ones (5 to 8). Takes long |
| `tests/fair.py [cast,..] [kinds] [players] [tag]`, `tests/fairsum.py [tag]` | every creature met alone by a masher, a wary newcomer and somebody who knows the trick, with each weapon; which are unfair |
| `tests/fairfight.py [who,..] [masher,careful,learnt]` | the same for the twelve guardians |
| `tests/dodge.py` | is there a way out of every guardian's every attack, from everywhere? |
| `tests/travel.py` | from coffin to coffin: closed before the Organist, only used ones, every coffin of both castles, saved and gone on with |
| `tests/chains.py` | can she catch every chain in the castle by holding up alone, and get from the Catacombs back to the Keep? |
| `tests/ghost.py` | seven ways to meet a choirboy |
| `tests/hard.py [seeds]` | reads what they went through: how hard each wing, creature and guardian was |
| `tests/weigh.py` | how clear the six voices are, out of the speaker and out of the tape socket, against their exact sum |
| `tests/walk.py`, `tests/turn.py` | start to bell by keys alone; turning over and back |
| `tests/look.py` | a sheet of pictures |
| `tests/late.py`, `tests/prof.py` | what makes a picture late |

`look/` is the first look test (0.0), kept as it was.

## Publishing

`BLURB.md`, `BLURB_SOCIAL.txt`, `YOUTUBE.txt`, `showcase/` (attract and gameplay pictures, the GIF) and `video/TENEBRAE-attract.mp4`, the attract sequence from switching on. On GitHub: `Tenebrae/` in VZ300-and-MIcrobee-games, without `video/`, `sound/`, `look/` and the bare `TENEBRAE.DAT` (it is in the zip).

| | |
|---|---|
| `FILM=build/promo/play.vid py tests/whole.py 3` | films a whole game, played with keys alone |
| `py tests/promo.py` | films what that player never does: the maps, coffin to coffin, the hound |
| `../VZonPC/vzemu.exe tests/promo/rec.txt` | films the attract sequence (it needs `VZDOS.VZ` from `../VZonPC/roms`, `TENEBRAE.VZ` and `TENEBRAE.DAT` in `build/promo/sd`) |
| `py tools/promo.py index NAME`, then `stills`, `gif`, `video 13650` | a sheet to pick moments from; the pictures, the GIF, the MP4. The moments are listed in `tools/promo.py`: look again after filming anew |
