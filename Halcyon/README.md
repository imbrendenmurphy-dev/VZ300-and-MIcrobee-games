# HALCYON: THE LONG EBB

Version 1.0: the whole game.

![HALCYON showcase](showcase/showcase.gif)

What it is in short, with pictures and tech specs: [BLURB.md](BLURB.md).

For the VZ300 / VZ200 with BennVenn's SD loader and 128K. What it is and why: [CONCEPT.md](CONCEPT.md). 25 places, five drowned dungeons, the Long Ebb, two endings, and everything that runs before you press a key.

**Tested on a real VZ300 up to 0.9.19.** What 1.0 adds (the conch in Merrin's hands, and the rings of its song) has been tested in the VZonPC emulator, as a VZ300 and as a VZ200.

Unpack `release/HALCYON-sd.zip` onto the card (`HALCYON.VZ` and `HALCYON.DAT` in one folder, 170 MB) and run `HALCYON.VZ`. In VZonPC: `..\VZonPC\VZonPC.exe release\HALCYON.VZ --sd release`

| | keys | joystick 1 |
|---|---|---|
| walk; steer the boat | Q A M , | the stick |
| talk, open, go aboard, swing the sword, use what you carry; at sea hold it to sail in | SPACE | fire |
| on land: the conch. At sea: cast the line. Fishing: go home | RETURN | second button |
| the map (once you have it), and the book of fish | C | at sea: hold the stick back |
| tune on, off | T | |
| title: go on, start anew, sound test, DEV menu | SPACE, N, S, D | fire: go on |

SPACE or fire also moves on from the title's films. Films in the game itself end early only with RETURN or the second button.

## Where the sound goes

Press **S** at the title for the SOUND TEST. **1** is the speaker inside, **2** the cassette socket, **3** both. Each has a screen of its own that names what is playing: low notes, high notes, four voices, drums, the sea and a whale, and then a tune and five effects made by the game itself. SPACE goes back to the title. The choice holds for films, music and effects alike, and is kept on the card. The cassette socket is for an amplifier or headphones; it uses latch bits 1 and 2, as VZ-DECK does.

What the socket is (circuit diagrams; not yet heard on a real machine from this game): on a VZ300 bit 2 alone, through a 2.95 kHz filter; on a VZ200 both bits, and bit 1 alone is not heard. So the music and jingles in play put both voices on both bits (0.9.12; before, the drum and the bass were lost there). Films make their middle level with the two bits taking turns, 15,000 times a second: that averages to about the middle, with a faint very high whine on a VZ200. `listen cassette` in VZonPC plays it as the diagrams say.

## Switched on

THE ROPE, the title, THE MOORINGS, the title, HOW TO SAIL, the title, and again. All of it is film with sound, the title too. A key in a story goes to the title.

## The DEV menu

For testing, and hidden from players. Hold **CTRL** and press **D** while the title or one of its films runs. (D alone is a key like any other there.) A and Q choose a line, M and comma turn the page, SPACE goes there, RETURN goes back to the title.

| Pages | |
|---|---|
| CHAPTERS | a new game, the cave, lighting the lamp, the pen, waking Old Tom, the moorings, the Long Ebb, after the end |
| BOSSES | the room of each of the six guardians |
| DUNGEONS | the islands with their ways in, and every room |
| THE LONG EBB, ISLANDS | its six rooms; all 25 places |
| AT SEA | by day, by night, the dark voyage with the whale, fishing, the world from the lamp |
| FILMS | the 13 of the story |
| OPTIONS | NOTHING HURTS, ISLANDS BY NIGHT, ISLANDS AT LOW WATER, and the sound test |

- **You have what one has by then**: the tools, songs and hearts of that point of the story (`LEVELS` in `tools/dev.py`). For a boss that includes the tool of its dungeon.
- **To come back:** C for the chart, then D. At sea D alone does it. After a film you are back by yourself.
- **Your own game on the card is not touched.** Nothing is saved from the menu until you leave it with RETURN; A NEW GAME from here is not saved either.
- New lines: `pages` in `tools/dev.py`. The menu itself is `src/dev.asm`.

## The game (spoilers)

**The first voyage:** talk to Nan for the conch. Blow it: the sea goes out, and the way south to the reef lies dry, with the sword. The boat needs high water. On Gull Rock the cave opens at low water; inside, high water floats a log over the pit to the lamp's glass, but also shuts the way out. Sail home and light the lamp.

**The map:** once the lamp is lit, talk to Nan: she has Grandad's map. C opens it, on land or at sea. North is up. The little sail is you, with two dots ahead of it the way you are heading; the little bird is where Tuppence is leading. The direction keys move the frame from island to island. SPACE, and Tuppence leads to the one in the frame, found or not. Where you have been there is blue sea; paper and clouds lie over the rest. Without the map, C has only the book of fish. A small star at an island's shoulder: nothing is left to find there, in its dungeon neither. With the frame on it, the panel says so too (ALL FOUND HERE).

**Tuppence,** the kingfisher, sits on her post by the jetty: talk to her. At sea she flies ahead, to where the story goes on or where you set your course.

**Landing:** steer straight for an island and you land, close in; pass to one side and you sail on by. Leaving, you begin far enough out to turn round. Each landing is a short film of that island, by day or by night (RETURN, or the second button, cuts it short, as it does every film in the game itself; SPACE does not, since one sails with it held down).

**The lamp:** lighting it makes it night, if it was not already. climb it again once it is lit, and you see the whole world. Move over it, and press SPACE on a place to set your course: the kingfisher leads there. Ashore on Callow by night its two beams sweep the island. At sea by night its light shows from anywhere, over the horizon where Callow is: two flashes and a rest. The first time you see it out there, the music stops for a while.

**The letter:** Brann, by the jetty, gives you a rod. The Last Post has a letter for you but no pen. The pen is with the brothers. Nob wants a soupfish, which only comes at night. Take the pen back for the letter, then play the conch by night on Old Tom.

**The five moorings,** in this order; each gives what opens the next:

| Island | Dungeon | You find | It does |
|---|---|---|---|
| Tamber | the Drowned Stair | the hook | pulls you over to a post: face it, SPACE (the panel says SPACE: HOOK when one is in reach) |
| Whistle | the Pipes | the sailcloth | flies you, from where the ground breathes |
| Gloam | the Lamp Works | the lantern | burns brambles: hit them, stand back |
| Perpetua | the Hold | the anchor | lets you walk on the bottom |
| Cinder | the Kiln | the Halcyon song | all is still for a while |

**The guardians** cannot be hurt until something in their room changes. Then they lie down with stars going round them, the panel says HIT HIM NOW, and one blow counts. Three blows (the three hearts beside the name). The ticking quickens when a guardian is about to get up. Hit one too early and it clanks, and the panel gives a hint. Beaten by one, you are told outright what to do; the wounds you gave it stay, it lies longer and comes slower.

| Guardian | What brings it down |
|---|---|
| the Bailiff, the Loose End | the tide, in and out again, with the conch (RETURN, then up) |
| Old Bellows | a vane: stand at it, SPACE |
| the Snuffer | a lever, for the light |
| the Bosun | nothing you do: keep away until the ship rolls |
| the Keeper of the Kiln | a bell: it cools and sets |

Then stand at the ring and press SPACE to tie the knot; the Homeward song (RETURN, then down) takes you out from anywhere. To leave before that, walk back out; since 0.9.19 no room shuts you in.

**Songs:** RETURN, then a direction. Up, or RETURN again: the tide. Down: home, boat and all (after the first knot). Left: day and night change places (blow along with the seals at the Choir, by night). Right: stillness (from the Kiln). Every note sends a ring out over the picture; after the last they run on to its edge, and within them the sea has already turned.

**Then** the sea goes out altogether, and you walk. What you do with the last ring is up to you.

**On land:** standing still, the shield is up, against what comes from the front. Crabs must be turned over first. Three presses are three blows. Keep SPACE held after a blow until the blade glints, then let go: a blow all round. No hearts left: you wake where the island begins.

**The sailing view:** in the corner is the compass: your boat is in the middle, sailing up, and the N goes round it to where north is. Along the bottom, from the left: WIND and its arrow (up: from behind, the fastest; down: against you, about half speed), the speed, the gusts you have caught (up to three), your pearls, and where Tuppence is leading.

**The wind:** with the arrow up it is behind you, and the curls lie straight ahead. With the arrow down it is against you: straight on is slow, so sail slantwise, now left of it, now right; the curls lead you from one side to the other. Let go of the sail to come round quickly. The wind shifts every 35 to 45 seconds.

**At sea:** curls are gusts: sail under one, and catch the next before it wears off, up to three. Hold the sail in (SPACE) until a swell reaches the boat, let go just as it lifts you, and you leap; have it in again when you land. Up to half a second early will do; keeping SPACE down does nothing. A barrel holds three pearls: sail over it. The Bazaar and Last Post sell for pearls.

**Fishing:** keep the lure moving until a fish comes. Wait through the nibbles; strike with SPACE when it says so. Then hold SPACE to reel, and let go while it pulls, or the line snaps.

**Saving** is by itself, whenever you come to a place and when you go to bed. Copying a new `HALCYON.DAT` onto the card begins anew.

## How it works

- **Three programs of 8K take turns at $4000**: `src/sea.asm`, `src/land.asm`, `src/extra.asm` (fishing, chart, the world from the lamp). `src/common.asm` is the first part of all. What outlives a change is at $7A00 (`src/state.inc`). At $A800 lies a pack of 4K that belongs to the place: the title (`title.asm`), a dungeon (`dungeon.asm`), the dark (`dark.asm`), and so on.
- **An island on land** is whole in memory. Each tide, by day and by night, is a painting of 32K. The rings of the conch (`src/waves.asm`, in every place's pack) are drawn while it sounds, in the short gap where the next note is plucked. **On a VZ200 the second upper bank begins at $9000**: code in a pack must never select it, but call `ldir7` in `land.asm`. `tools/story.py` holds the rules of who says and does what; `tools/areas.py`, `isles_a.py`, `isles_b.py`, `dungeon.py`, `ebb.py` the places. `tools/prove.py` finds the way through every dungeon with what one has by then.
- **Films** (`tools/scenes.py`, `scenes2.py` the pictures, `score.py`, `score2.py` the sound, `src/film.asm` the player): 25 full pictures a second, 90K a second straight off the card. Two lead voices add up exactly to the three levels the speaker has; two quieter ones, squeezebox or second fiddle, are laid over them, and drums. What does not fit in three levels is left out, and the build stops if that would be heard, or if the power above 4 kHz is less than 10 dB under the rest.
- **Sound out:** `s_out` holds the bits of the latch that may move: $21, $06 or $27. In play they are masks in the players. In a film the bytes go from the card to the latch untouched, so every film is on the card three times.
- **A card on which the file lies in more than 341 pieces** is refused with COPY IT AGAIN. With 32K clusters that means fewer than 16 clusters to a piece on average: a card that has been used a lot may need a fresh copy.
- **Symbols that differ only in case** are one to vzemu's `peek`: do not name two things so.

## Building and testing

`py build.py` (needs numpy and Pillow), one to one and a half minutes. It stops if a film's sound is shrill, a place cannot be reached or a text is too long.

- `tests/promo/rec.txt`, `py tests/promo.py`, `py tools/promo.py stills | gif | video FIELD`: the recordings, pictures, GIF and film for publishing.
- `sh tests/all.sh`: everything below that plays the game, four emulators at a time and `journey.py` beside them (`NOJ=1` leaves it out); `build/t/done.txt` says how it went (0 is good).
- `py tests/story.py`: can everything in the game ever happen (every flag, chest, person, spot and door)?  `py tests/hook.py [bazaar]`: up the Tooth by its posts, the chest, and down again; the Bazaar's three things bought.
- `py tools/keepsave.py OLD\HALCYON.DAT NEW\HALCYON.DAT`: takes the saved game along into a new version.
- `LOG=1 py tests/journey.py`: the whole game in one go, a new game to both endings on one save, keys only and nothing poked; the power is cut at every new place and the save compared. About a quarter of an hour. `FROM=5` starts from what the last run kept before step 5, to look into a fault.
- `py tests/voyage.py`, `letters.py`, `whole.py`: play the first voyage, the letter, and the second half up to both ends, with the keys. The first two on 15 kinds of machine and card.
- `py tests/waves.py`: every song in eight places, on a VZ300 and a VZ200, with the tune on and off: is the picture afterwards just as it should be, and no snow?
- `py tests/isles.py`: calls everywhere, at both tides, talks to everybody, opens everything.
- `py tests/title.py`, `kept.py`: the title, the sound test, what comes out of the speaker and of the cassette socket for each setting, and whether the choice is kept.
- `py tests/films.py [CARD]`: every film on four machines and cards: is every picture the painted one, is the card ever late, is the recorded sound clean?
- `py tests/skill.py [guardians, 1-6] [seeds]`: each guardian fought by four simulated players: skilled, middling, beginner, and one who never learns the trick. How long, how often beaten, what they were told. `py tests/clumsy.py [middling | beginner]`: the whole game by such a player.
- `py tests/foes.py [places] [seeds]`: the same four players hunt the crabs and gulls: hearts and seconds for each.
- `py tests/holds.py`: the hook from many places of every room with posts: does it always put one down on ground? `py tools/prove.py`: can every room be done, and left again from anywhere?
- `py tests/devmenu.py`, `devboss.py`, `devsave.py`: every line of the DEV menu; each guardian beaten with what the menu gives; the game on the card left alone.
- `py tests/sound.py`: the same for the sound of the game. `py tests/thorns.py`: can brambles be hit without somebody beginning to talk? `py tests/soak.py [1/2]`: random keys, on the first islands and at sea; with 1/2 or 2/2 in every place there is.

## Tuning

Guardians: `DAZE` in `src/dungeon.asm` (how long they lie), `CUES` and `MEET` in `tools/dungeon.py` (what is said). Fish: `FISH` and `WHO` in `tools/fish.py`. In `build.py`: `DAYLEN`, `NIGHTLEN`, `TURNFREE`, `TURNTRIM` (turning), `GUSTD`, `CHAINT` (gusts), `SLANT`, `SIGHT` (how the curls lie against the wind), `LEAP`, `GRAV`, `EARLY` (how many pictures too soon one may let go), `LANDFALL`, `LANDCONE`, `TOUCH` (how near, how straight at it one lands), and the two `ef(...)` lines (speed with the wind behind, across, against). When the music comes and goes: `director` in `src/sea.asm`.
