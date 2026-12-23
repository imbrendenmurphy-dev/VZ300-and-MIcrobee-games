> **Read this first (Dec 2026).** This is the design history of INTERNATIONAL FISTICUFFS!, which began as RED DUST RUMBLE.
> Sections 14 and 15 describe the game as it is now (v0.8). Sections 1-13 are earlier plans, kept for the reasons behind them:
> their memory map, roster, file names, art rules and test programs are out of date. For a current summary see [CLAUDE.md](CLAUDE.md).

# RED DUST RUMBLE — design document

A one-on-one fighting game for the Dick Smith VZ300 with the BennVenn SD Loader and 128K RAM expansion.

VIBED BY BPM 2026 · Design v0.1, 12 November 2026 · Status: **design only, no code yet**

---

## 1. Pitch

It's show week, and Sable's Travelling Boxing Tent has rolled into town. Anyone who can last three rounds with a troupe fighter wins a purse. Anyone who beats the whole troupe gets a shot at the Ringmaster and the deed to the tent.

RED DUST RUMBLE is a side-view, single-screen fighter in the Street Fighter II mould: best-of-three rounds, health bars, a round timer, and fights decided by spacing rather than button speed. Every attack has a visible wind-up and a recovery you can punish. Two buttons, one stick, six fighters, one boss.

The design rule for everything below: **a steady, readable fight beats a bigger roster or more animation.**

---

## 2. What is and isn't verified

Nothing in this document has been run on hardware yet. It is built from three kinds of information, and they are kept apart on purpose.

**Measured on your VZ300 in earlier projects** (treated as fact):

- Mapper is on port `$37`. Bit 0 = DOS area is SRAM; bit 1 = selects the 10K bank at `$4000-$67FF`; values 1 and 3 hold separate data. Bit 2 is modelled as swapping the 18K at `$B800-$FFFF`, but your tests of it disagree with each other (RASTEST said it switches, BIX said `$37=5` overwrote the home bank).
- VZDOS 2.31 runs from SRAM at `$4000`; file calls at `$5F00/$5F03/$5F09` work; the DOS needs `$FA00-$FFFF` left alone.
- The DOS call recipe that works: sector buffer at `$F800`, a 2.5K stack, interrupts on during the call, `DI` after it, nothing of ours below `$7AE9`.
- A `.VZ` loading low at `$8000` with no mapper writes during load is safe. One that loaded up to `$F9FF` and switched to bank 1 while unpacking reset the machine.
- IM2 frame interrupts work. Field = 70,630 T-states, 312 lines, 50 fields a second. Writing to video RAM during the picture costs no extra time and makes no snow.
- 32 SD sectors (16K) read in 20 fields.
- Joystick 1: directions on `$2C`, its two buttons on `$2E` and `$2D`. Joystick 2: buttons on `$2B` and `$27`, left/right on `$29`; **down is intermittent**.
- Exit to the SD shell works by writing `$37=0` and jumping to the ROM start. There is no reset button, so every test program must exit this way.
- Screen is 4:3, so mode 1 pixels are 1.5 times taller than wide.

**From the BennVenn manual** (not yet reconciled with the above):

- The manual puts the RAM-map switch on port 55 (`$37`) and the bank bits on port 58 (`$3A`). Your machine responds to the bank bits on `$37`. The game follows your machine, and BANKTEST (section 9) re-checks it.
- Port 74 (`$4A`) switches between the SNES pad interface and the original VZ joysticks, and the manual says the SNES interface is on by default. Your joystick already works in VZ-DECK without touching this port, so the game will not write to it unless PADTEST shows directions missing.
- The manual does not document DOS entry points, a file size limit, or loading from machine code.

Note: the vz200.org copy of the manual blocks automated access, so I read the same-titled "BennVenn SD Card Reader 2" manual on BennVenn's own site. If your copy differs, the tests in section 9 will show it.

**Estimates** (to be replaced by measurements): every T-state cost and byte count in sections 6 and 7.

---

## 3. The fight

### Screen (mode 1, 128x64, four colours)

| Rows | Use |
|---|---|
| 0-7 | HUD: P1 health bar (48 px) on the left, P2 on the right, two-digit timer in the middle, round-win pips under each bar |
| 8-55 | Arena. Fighters stand on row 55 |
| 56-63 | Floor strip |

- Health bars drain toward the centre. A bar turns from yellow to red below one quarter.
- Background is flat green with a low-detail backdrop confined to rows 8-30 (tent poles, bunting, crowd as a single dotted band). Nothing in the backdrop uses blue or red.
- **Player 1's fighter is always solid blue. Player 2's is always solid red.** Yellow is the shared highlight colour (gloves, hat, whip). Colour is identity, so two overlapping fighters, or a mirror match, stay readable.

### Fighters on screen

- Standard frame 24x32 pixels (6 bytes by 32 rows). On a 4:3 screen that shows as a 1:2 figure.
- Attack frames may extend to 32 wide. Crouch frames are 20 tall. Art is drawn chunky: limbs at least 2 pixels thick, no single-pixel detail.
- Poses are few and strong. Each attack is three pictures: wind-up, strike, and the wind-up again as recovery.

### Timing

- Game logic runs at a fixed **25 ticks a second** (one tick = two video fields). All move data is written in ticks.
- The joystick is read **every field** inside the frame interrupt and presses are latched, so a quick tap is never lost between ticks.
- If DRAWTEST shows the worst case fits in one field with room to spare, the tick can move to 50 a second and the tables are doubled. That is decided by measurement, not hope.

### Rules

- Best of three rounds. 60-count timer. On time-out, more health wins; equal health means the round counts for nobody and is fought again.
- 96 health each. Normal hits do 4-12, specials 12-16. A round takes roughly 8-12 clean hits, so one mistake never ends it.
- **Blocking:** hold away from the opponent. Standing block stops high and jumping attacks. Crouching block (down-away) stops low attacks. Jumping attacks must be blocked standing; sweeps must be blocked crouching.
- Blocked normal attacks do no damage. Blocked specials do 2 chip damage, and chip cannot finish a round.
- A landed hit freezes both fighters for 2 ticks (hit-stop). This sells the impact and is also where the hit sound plays, so sound never steals time from the fight.
- Knockdowns (sweeps and some specials) put the victim on the floor for 12 ticks, invulnerable until standing.
- No dizzies, no combos beyond a light into a special, no throws in the first playable. Throws are added in the full game as the answer to an opponent who only blocks.

---

## 4. Controls

One direction pad and two buttons per player.

| Input | Standing | Crouching (hold down) | Jumping |
|---|---|---|---|
| **A** (light) | Jab: fast, short | Low jab | Jump punch |
| **B** (heavy) | Big hit: slow, long | Sweep: hits low, knocks down | Jump kick |
| **A+B** | Signature move 1 | Signature move 2 (down + A+B) | — |

- Left/right walk. Up jumps straight; up-left and up-right jump that way. Jumps are fixed arcs: once you leave the ground you are committed.
- Away = block. Down-away = crouch block.
- **Signature moves are A+B pressed together**, with or without down. No quarter-circles. The two presses may land up to 3 ticks apart; PADTEST measures your real gap and sets that window.
- Fighters turn to face each other automatically when they cross.

**Keyboard fallback** (pending KEYTEST for ghosting): P1 `W A S D` + `F G`; P2 `I J K L` + `;` `:`.

**Local versus** depends on PADTEST:

1. Default: joystick 1 against keyboard. Always available.
2. Two joysticks: only offered if joystick 2 passes the hold-down test. Crouching, low blocks and both down-specials need a reliable down, and yours is currently intermittent.
3. Two players on one keyboard: only if KEYTEST shows no ghosting with six keys held.

---

## 5. Roster

### First playable pair

**"Flick" Finnegan — gun shearer. Fast, close-range.**
Quick walk, low short jump, short arms. Wins by getting inside and staying there.

**Dusty Marlowe — drover. Slow, long reach.**
Slow walk, high floaty jump, and a stockwhip that hits from a third of the screen away but leaves her open if it misses.

Frame data, in ticks (startup / active / recovery). Reach is in pixels from the front of the body.

| Flick | Timing | Damage | Reach | Notes |
|---|---|---|---|---|
| Standing A | 2 / 1 / 2 | 5 | 14 | Safe when blocked |
| Standing B | 4 / 2 / 5 | 10 | 18 | |
| Crouching A | 2 / 1 / 3 | 4 | 14 | |
| Crouching B | 4 / 2 / 7 | 9 | 20 | Low, knocks down |
| Jumping A / B | 2 / 3 | 6 / 10 | 12 / 16 | Block standing |
| **Blade Run** (A+B) | 4 / 6 / 8 | 14 | travels 40 | Dashing punch. Blocked = punishable |
| **Tin Roof** (down + A+B) | 2 / 5 / 12 | 16 | 12, upward | Rising uppercut, beats jump-ins. Miss = wide open |

Walk 2 px/tick forward, 1.5 back. Jump lasts 14 ticks.

| Dusty | Timing | Damage | Reach | Notes |
|---|---|---|---|---|
| Standing A | 3 / 1 / 3 | 6 | 20 | |
| Standing B | 6 / 2 / 7 | 12 | 30 | |
| Crouching A | 3 / 1 / 4 | 5 | 20 | |
| Crouching B | 6 / 2 / 9 | 10 | 32 | Low, knocks down |
| Jumping A / B | 3 / 5 | 7 / 11 | 16 / 22 | Block standing |
| **Whip Crack** (A+B) | 7 / 2 / 9 | 14 | 34 to 56 only | Hits at the tip. Misses anyone closer than 34 |
| **Ankle Snare** (down + A+B) | 8 / 2 / 11 | 12 | 30 to 50 | Low whip, knocks down |

Walk 1 px/tick. Jump lasts 18 ticks.

Hit-stun is 5 ticks (light) or 8 (heavy); block-stun 3 or 5; pushback 4 or 8 pixels. So a blocked Blade Run leaves Flick recovering for 8 ticks against 5 of block-stun: a 3-tick gap, enough for a jab but not a heavy. Those gaps are the game.

**How the match-up plays:** Dusty owns the range from 30 to 56 pixels. Flick has to walk and block through it or jump over it, and Dusty's standing B and a well-timed Ankle Snare are there to stop him. Once Flick is inside 20 pixels the whip is useless and his jabs come out a tick faster than anything she has.

### Full roster

| Fighter | Trade | Style |
|---|---|---|
| Flick Finnegan | Shearer | Rushdown |
| Dusty Marlowe | Drover | Long-range poking |
| Bruno "The Kiln" Bianchi | Bricklayer | Slow heavyweight. One armoured charge that absorbs a single hit |
| Skink | Tent acrobat | Aerial. Fast high jump, dive kick, weak on the ground |
| Opal Annie | Opal miner | Trapper. Rolls a slow "fizzer" along the floor that must be jumped or blocked low |
| Professor Volt | Sideshow electric man | Counter-fighter. A stance that punishes whoever hits it |
| **Mr Sable** (boss) | Ringmaster | Cane for reach, coat-tail sweep, and one move borrowed from each troupe fighter |

### Single-player: The Circuit

- Pick a fighter. Fight the other five troupe members across five show towns, then a mirror match against your own "understudy", then Mr Sable in the main tent at night. Seven fights.
- Arenas: Showground Tent, Shearing Shed, Stockyard, Opal Field, Pub Verandah, Main Tent (night). One backdrop screen each.
- Between fights 3 and 4: the High Striker bonus stage (time a button press to ring the bell) for a small health bonus in the next fight.
- **Forgiving by design.** Three difficulty settings, Easy first in the menu. Unlimited continues, and you re-fight only the opponent who beat you. After each continue the CPU reacts one tick slower, down to a floor.
- One ending screen per fighter. Beating Sable without a continue unlocks him in versus.

### The CPU opponent

- A table-driven opponent, not a mind-reader. Each tick it looks at distance (close / mid / far) and what you are doing (idle, winding up, recovering, airborne, down), then picks from a weighted list.
- It only "sees" what you did some ticks ago: 8 on Easy, 5 on Normal, 3 on Hard.
- Each fighter's CPU has habits you can learn. CPU Flick throws Blade Run from mid-range too often; block it and hit back. CPU Dusty cracks the whip whenever you stand at range; jump it or walk in behind a block.
- It punishes obvious whiffs (a missed Tin Roof) on Normal and Hard, and only sometimes on Easy.

---

## 6. Memory plan

The match engine and all match state sit in RAM that is never banked. Art lives in the banked area. The SD card is touched only between screens.

| Address | Contents | Banked? |
|---|---|---|
| `$7000-$77FF` | Video RAM (mode 1) | No |
| `$7800-$7AE8` | System area. Left untouched so the DOS keeps working | No |
| `$8000-$B7FF` | Engine: code, move tables, CPU tables, match state, IM2 table and handler, stack (14K) | No |
| `$B800-$BFFF` | Clean copy of the current arena backdrop (2K) | No (bit 2 never set) |
| `$C000-$C7FF` | Shadow screen the fighters are composed into (2K) | No |
| `$C800-$F7FF` | HUD font, portraits, sound data, spare (12K) | No |
| `$F800-$FFFF` | Reserved: DOS sector buffer and DOS workspace | No |
| `$4000-$67FF` with `$37=1` | VZDOS, kept intact | Bank 0 |
| `$4000-$67FF` with `$37=3` | **Fighter frames.** P1's fighter `$4000-$53FF`, P2's `$5400-$67FF` (5K each) | Bank 1 |

- During a round the mapper stays at `$37=3` and is never touched. Both fighters' frames are visible at once, so drawing never switches banks.
- To load from SD: stop the round logic, set `$37=1`, call the DOS using the known-good recipe, `DI`, copy the loaded data from main RAM into bank 1 with `$37=3`. Loads happen at the title, after character select (behind the "VS" screen), and between fights.
- The 18K behind bit 2 is **not used**. Your tests of it conflict, and the game doesn't need it. BANKTEST includes an optional probe in case a later version wants it for more arenas.

**Fighter data.** About 24 frames each: 2 idle, 2 walk, crouch, jump, 2 blocks, 2 per standing attack, 1-2 per crouching attack, 2 jump attacks, hit, 2 knockdown, 2 per special, win pose.

- Frames are stored once, facing right, as plain 2-bit pixels with colour 0 as "see-through". No stored masks and no stored mirror copies.
- A 256-byte table turns each byte into its mask; another mirrors it for facing left. That halves the art twice over: roughly 5K a fighter instead of 20K.
- The blue/red recolour is done once when the fighter is copied into bank 1, so it costs nothing during the fight.
- The art tool refuses to build a fighter over 5,120 bytes.

**Files on the SD card (full game):** `RUMBLE.VZ` (engine, loads at `$8000`, stays under `$B800`) and `RUMBLE.DAT` (fighters, arenas, portraits, with a small index at the front). At the measured read speed a 5K fighter is about 7 fields, and a whole VS-screen load is well under a second.

---

## 7. Drawing and sound

**Drawing, per tick:**

1. For each fighter, copy the clean backdrop over its old box in the shadow screen.
2. Draw both fighters into the shadow screen. The fighter who is attacking is drawn last, so the strike is always on top.
3. Wait for the frame interrupt, then copy only the changed boxes to video RAM while the beam is in the border.

Nothing is ever erased on the visible screen, so there is no flicker, and the copy is short enough to finish before the picture starts.

Estimated worst case (both fighters in 32-wide frames): about 11,000 T to restore, 35,000 T to draw, 8,000 T to copy, 8,000 T for logic and CPU: around 62,000 T against a 141,000 T tick. That is under half the budget, and it is an estimate until DRAWTEST says otherwise.

**Sound** (one-bit speaker, effects only during a round):

- Hit: short noise thud, lower and longer for heavy hits. Plays inside the 2-tick hit-stop.
- Block: one bright click.
- Knockout: a falling sweep during the slow-down as the loser drops.
- Round start and end: a two-strike ring bell, played while "ROUND 1" or "K.O." is on screen and the fight is paused.
- No whiff sounds. Silence on a miss makes the hits land harder.
- Title tune: gritty, separate notes, not screechy. In-fight music is left out of the first playable so the timing tests are clean; a slow, sparse "dink… dink-dink" pulse between ticks can be added afterwards.

---

## 8. First playable build

**Scope:** Flick and Dusty, the Showground Tent, one complete best-of-three match against the CPU. Either fighter selectable. A single `RUMBLE.VZ` with both fighters built in (copied into bank 1 at start-up), so the first playable does not depend on the SD loader at all.

**In:** title screen with fighter pick and difficulty; round intro; health bars, timer, win pips; walking, jumping, crouching, both blocks; all six normals and both signature moves for each fighter; hit-stop, knockdown, K.O., time-out; CPU opponent with three difficulties; win/lose screen; rematch or quit to the SD shell; joystick 1 or keyboard, detected automatically.

**Out for now:** versus mode, throws, other fighters and arenas, The Circuit, music, `RUMBLE.DAT`.

**Steps, each one a file you can run:**

| Build | What it proves |
|---|---|
| Test programs (section 9) | The hardware assumptions |
| 0.1 | One fighter (coloured blocks, not art) walks, jumps, crouches on the real arena layout with the HUD drawn |
| 0.2 | Two block fighters, attacks with wind-up and recovery, hits, blocks, health bars. Second fighter on the keyboard |
| 0.3 | Real art for Flick and Dusty, signature moves, hit-stop, sound |
| 0.4 | CPU opponent, rounds, timer, K.O., win screen |
| 0.5 | **First playable.** Tuning pass on your machine: frame data, CPU reaction times, damage |

Fighting with coloured blocks in 0.2 is deliberate. If the spacing game is fun with rectangles, the art can only improve it. If it isn't, no art will save it and nothing has been wasted.

---

## 9. Testing on the real VZ300 before expanding

Four small programs, run in this order, before any game code depends on them. Each shows one results screen laid out to be photographed, and each exits to the SD shell on a key press.

### PADTEST — what the controls really do

- Live raw values of ports `$2C $2E $2D $2B $27 $29 $2A $25` and the keyboard rows, beside the decoded stick and buttons for each player.
- **Hold test:** hold each direction for 10 seconds; it counts every field where the direction dropped out. This settles whether joystick 2 can be used for versus.
- **Diagonals:** down-away and up-toward must both read, or crouch-blocking and angled jumps don't work.
- **A+B gap:** press both buttons together 20 times; it reports the gap in fields each time. The special-move window is set from your worst honest attempt plus one.
- **KEYTEST page:** hold the six-key combinations two keyboard players would use and report any phantom keys.
- Does not write to port 74 unless you choose that option from its menu.

### LAGTEST — input response

- **Click test:** the speaker clicks and the border colour flips inside the frame interrupt the moment a button reads pressed. This is the fastest the machine can possibly respond, so you learn what "instant" feels like on your screen and stick.
- **Tick test:** the same, but responding on the 25-a-second game tick with a block fighter punching. If this feels worse than the click test, the tick is too slow and the 50-a-second option becomes the priority.
- **Mark test:** a bar sweeps across the screen; press as it crosses the mark, 20 times. It reports your average error and spread in fields, once with latched interrupt reading and once with reading only on the tick. The latched version should show a tighter spread; if it doesn't, the latch isn't working.
- Run it on the screen you will actually play on. A modern TV can add more delay than the whole VZ.

### DRAWTEST — redraw speed

- Two worst-case block fighters driven by a script, using the real draw routines, shadow screen and border copy.
- Scenes: far apart; fully overlapped; both in 32-wide frames; both jumping; one mirrored; both mirrored.
- For each scene it reports T-states per tick (counted from the interrupt, using the measured 70,630 T field) and the worst tick seen in 30 seconds.
- **Tear check:** the fighters are vertical stripes sliding sideways. Any stair-step or shear in the stripes means the border copy is overrunning into the picture.
- **Pass:** worst case no more than 113,000 T (20% spare on a two-field tick), and no tearing. Under 56,000 T means 50 ticks a second is on the table.
- **If it fails,** in this order: shrink the standard frame to 20x28; copy only the rows that changed; drop the left-facing table in favour of stored mirror frames for the six most common poses.

### BANKTEST — the memory plan

- Fills bank 1 (`$37=3`) with a pattern while the frame interrupt runs, then checksums it every second for a minute.
- Switches `$37` between 3 and 1 a thousand times, with a DOS directory call on every tenth switch, and re-checks both the pattern and that the DOS still answers.
- Confirms the interrupt keeps counting through all of it.
- Optional page: probes bit 2 from code below `$B800` and reports whether `$B800-$FFFF` really holds a second copy. Informational only.

### What happens with the results

- All four pass: build 0.1 goes ahead as designed.
- Anything fails: the design changes before the code does, and this document is updated with the measured numbers.
- Before every later expansion (versus, `RUMBLE.DAT`, each new fighter), DRAWTEST is re-run with that fighter's largest frames, and a LOADTEST times the real file from your card.

Every build is also run in the project's test emulator first, but the emulator only catches logic bugs. Control feel and redraw timing are signed off on your machine.

---

## 10. After the first playable

1. Local versus (joystick against keyboard first).
2. Throws, then a balance pass.
3. `RUMBLE.DAT` and SD loading; second and third arenas.
4. Bruno and Skink, then The Circuit with four fighters.
5. Opal Annie, Professor Volt, Mr Sable, endings, bonus stage, title tune and optional in-fight pulse.

---

## 11. Changes made while building v0.5

- **Setting:** the first arena is now Main Street of an outback town at sunset: saloon verandah with onlookers, mesas, a horse at the hitching rail and a windmill, with red dust underfoot. The other arenas in the roster keep their themes.
- **HUD:** a dark band across the top with names above the bars, health anchored at the centre, lost health in red, and a big timer.
- **Colour rule:** blue and red belong to the fighters (player 1 blue, player 2 red), so the play area uses them only as thin lines and dots. Big areas are green, yellow or a dither of the two.
- **Memory:** the fighters' frames take more room than estimated (9.4K for Flick, 12.5K for Dusty, including the shifted copies). Flick fills bank 1 and Dusty uses bank 0, overwriting the DOS copy there, with about 2K spilling into main RAM. So v0.5 never calls the DOS, and quitting restarts through the SD loader. Section 6's plan to keep the DOS for loading `RUMBLE.DAT` between matches needs a rethink before SD loading is added, for example by restarting into the loader between matches or using smaller frames.
- **Drawing:** each tick restores and copies only the columns used, and the copy runs in the frame interrupt. In the emulator, under half a percent of ticks during fighting run slow (a tick lasting three fields instead of two). The worst cases are both fighters doing their biggest moves at once.
- **Two players:** both joysticks are supported, as the brief asked once joystick 2 is fixed. Joystick 2's directions are read from ports $29 and $23 together.
- **Jumps:** lowered to peaks of 17 and 18 pixels, with Tin Roof rising 13, so the fighters stay below the HUD.

## 12. v0.6: the Main Street stage and scrolling

- **The arena:** rebuilt from the approved mock-up rules in `mockups/README.md`. The far side of the street is a row of false fronts: livery stable, saloon, store, bank, hotel and jail. A sunset sky sits above them, and the sun sets onto a mesa in the gap between two shacks. Behind the fighters' heads, bodies and arms there is only green and thin yellow line work.
- **Scrolling:** the stage is 192 pixels, one and a half screens. The camera follows the midpoint of the fight, ignores drift of up to 12 pixels, and moves 2 pixels a tick. It locks while a message is on screen. The screen edges are the walls, so the fighters can never be further apart than the screen.
- **Shadows:** a green ellipse under each fighter, narrower in the air, drawn as byte spans.
- **Whip balance:** Whip Crack is now 9/2/14 ticks and 11 damage (was 7/2/9 and 14). Ankle Snare is 9/2/15 and 10 damage (was 8/2/11 and 12). The CPU throws the whip about half as often.
- **Memory:** the variables moved to $FA00, the SD DOS work area, which is free because the game never calls the DOS. That left about 1.4K spare in the program.

---

## 13. The world tour (replaces the travelling-show circuit)

The single-player game is a Street Fighter-style world tour: eight fighters, eight home stages, then a final bout. Main Street, Arizona, is one stop. Mock-ups of every stage are in `mockups/worldtour/` as real 128x64 pictures in the VZ's own palettes.

### Two palettes

The VZ300's Mode 1 has a second colour set, CSS1: buff (white), cyan, magenta and orange. Your machine has already passed a timed CSS-switch test. Switching palette per stage gives:
- **Sunset and night stages** in CSS0: green, yellow, blue, red.
- **Daylight stages** in CSS1.

The readability rules are written by palette position, so they hold in both:

| Position | CSS0 | CSS1 | Use |
|---|---|---|---|
| 0 | green | white | Plain ground behind the fighters' bodies (rows 28-45) |
| 1 | yellow | cyan | Line work, the glow or sky at hat height, the street |
| 2 | blue | magenta | Player 1. Only above head height or at the edges |
| 3 | red | orange | Player 2. The same |

In CSS1, player 1 is magenta and player 2 orange, with cyan detail. The HUD text uses white in CSS1, for contrast on the magenta band.

### The tour

| Stop | Stage | Palette | Home fighter | Style |
|---|---|---|---|---|
| USA | Main Street, at sunset | CSS0 | Dusty Marlowe, rodeo rider | Long reach (whip) |
| Australia | Never Never Station: woolshed at sunrise, Uluru, ghost gum, sheep yards | CSS0 | Flick Finnegan, shearer | Rushdown |
| Greece | Oia Cliffs: white chapels and bell tower over the Aegean at sunset | CSS1 | Nikos Kalogeros, sponge diver | Heavy grappler, anchor swing |
| Japan | Snow Temple, Kyoto: temple hall, torii gate, pagoda, lanterns, falling snow | CSS1 | Hana Saeki, temple bell keeper | Staff, mid-range |
| Egypt | Nile by Night: temple columns, pyramids, palms, a felucca, the moon | CSS0 | Amun Sadek, felucca boatman | Oar, keep-away |
| Iceland | Harbour Lights, Reykjavik: coloured houses, lighthouse, fish racks, aurora | CSS0 | Sigrun Halla, trawler captain | Power, armoured charge |
| Mexico | Mercado, Oaxaca: papel picado, church front, market stalls, a pinata | CSS1 | Lupe "La Chispa" Ortega, luchadora | Aerial |
| India | Palace of Winds, Jaipur: pink honeycomb palace, kites, a domed pavilion | CSS1 | Ravi Menon, kabaddi champion | Agile, slides and grabs |
| Final | (to design) | - | Maxwell Sable, the tour's promoter | Boss |

### Tour order

- Pick a fighter, then fight the other seven, each on their home stage.
- Then a mirror match, then Sable.
- Continues stay unlimited, and you re-fight only the opponent who beat you.

### What building it needs (next steps)

1. **Per-stage settings.** Palette, HUD text colour and shadow colour. These are small changes; the engine already redraws the stage from data.
2. **Loading stages and fighters per match.** Each stage is 2.6K, plus its 2-pixel copy built at load time. Each fighter is 9-12.5K with shifted frames. Only two fighters and one stage are needed at a time, but v0.6 overwrites the SD DOS to fit two fighters. So the tour needs one of two things:
   - **(a) The 18K high bank:** port $37 bit 2 swaps $B800-$FFFF. Earlier tests were inconclusive, so a test program comes first.
   - **(b) Keeping the DOS intact:** fighter frames go in bank 1 and main RAM, shifted copies are dropped where needed, and `RUMBLE.DAT` is loaded between matches.
3. **Six new fighters.** They use the same pose renderer as Flick and Dusty, with two signature moves each.

## 14. v0.7: the roster, loading from SD, finishers

This section replaces the memory plan in section 6.

- **Why the memory changed.** Two fighters filled both 10K SRAM banks in v0.6, which meant overwriting the SD software and never loading again. Nine fighters can't all be in memory, so v0.7 keeps the SD software in bank 0 and loads per match.
- **Where things live.** Fighter A: SRAM bank 1. Fighter B: the second 18K high bank (port $37 bit 2), together with the draw tables and 6K of game code. The arena and its clean copies: normal high memory, switched in only for backdrop work. Code that must always be reachable (interrupt, loader, drawing) sits in $8000-$AFFF, which is never banked. Stack and interrupt table are in $7B00-$7FFF, as in Graves 'n' Gargoyles.
- **Calling the DOS.** Exactly as the working games do: mapping 1, sector buffer $F800, a 2.5K stack below it, interrupts allowed during the call and off straight after, nothing touched from $FA00 up. Fighter B is loaded last and copied in a sector at a time through the shadow screen, with no stack use while its bank is in.
- **What is not proven on hardware:** running code and keeping data in the second high bank across SD calls. RASTEST showed the bank switching on the real machine, but no earlier game relied on it. The game checks the banks at start-up, checksums every fighter and re-copies its banked code after every load, and says plainly on screen if any of that fails.
- **Fighter limit:** 10,240 bytes each (the size of an SRAM bank). The largest, Sable, is about 9.8K.
- **Finishers.** The blow that would win the match (a knock-out on a grounded opponent, with the attacker already one round up) leaves the loser dizzy for 80 ticks. The winner's stick is tracked through two directions (first held, first released, second held), which arms A+B for 30 ticks. The CPU performs its finisher three times in four.
- **Thrown things.** One per fighter, resolved through the same hit and block code as a strike.
- **Relief.** The arena tool adds a one-pixel dark edge below long ledges and to the right of long posts (light from the upper left), and a shadow line under roofs. Groups of ruled lines are left alone so fences and seating don't turn to stripes.
- **Speed.** Emulator: 3 to 4 slow ticks per 100 over long CPU-against-CPU runs. The new fighters are taller than Flick, and the background animation redraws the scrolling rows about twice a second.

## 15. v0.8: International Fisticuffs!

- **Renamed** from Red Dust Rumble at the player's request.
- **Outlines.** In play, v0.7's fighters let the backdrop show through the gaps between their limbs, and the ruled line at the back of the floor seemed to pass in front of them. Each frame now gets a one-pixel outline (sprite colour 3) wherever a see-through pixel touches the figure, which also turns the limb gaps into drawn lines. The blitter now looks up both the colour and the mask by the source byte, so colour 3 can be drawn as screen colour 0; that made each opaque byte 8 T-states cheaper (68 instead of 76).
- **Memory.** Outlined frames are bigger, so only frames that travel (walk, jump, air attacks, hit recoil, dashing specials) keep a 2-pixel-shifted copy. Largest fighter: about 9.8K of the 10K slot.
- **Arenas.** The old rule (plain wall behind the fighters) is retired. `tools/arenas.py` paints full-colour scenes with 2-pixel-period dithers (so nothing shimmers when the camera moves in 2-pixel steps), lit and shaded faces, and perspective floors. The still sky rows 10-16 hold only flat colour and whole small objects, which gives a cheap parallax layer. The relief pass from v0.7 is gone; shading is painted in.
- **Speed.** Emulator: about 2.8 slow ticks per 100 over a long CPU-against-CPU run (3.2 in v0.7).

## 16. v1.0: the definitive one

- **Two files instead of eleven.** VZDOS is slow, and beyond 8 GB into a card it loads only the first sector of a file correctly. `FISTICUF.VZ` is now one sector. It lets VZDOS find `FISTDATA.DAT`, then reads the card itself. The DOS keeps only 24 bits of the sector number, so the starter tries each top byte until the card's sector matches the one the DOS read.
- **Overlays.** Menus and fight logic share `$E800-$FFFF` in the second high bank. That paid for everything below.
- **Film.** 528 pictures over 21 seconds, with sound, from one long card read. The film needs the file in one piece; if it isn't, the title simply appears.
- **Announcer.** One of Windows' voices, reduced to the speaker's three levels at 31.4 kHz. The first version was loud and unintelligible; less compression, no echo and less pitch drop helped. The game stands still while a clip plays, so clips are short, and FINISH stops as soon as either stick moves.
- **Throws.** B with the stick towards or away, close up. The victim passes over the thrower, so `separate` ignores anyone in `ST_TOSS`. A thrown fighter can press B in the first ticks to break it.
- **Combos.** Quick hits stun for two ticks longer than in v0.8 (up to four in a row), or a second jab could never land in time. From the fourth hit on, damage is halved.
- **Score.** Only what the player does counts. A lost fight returns its points.
- **Balance.** Measured with CPU against CPU over every pairing. Dusty, Nikos and Sigrun were losing most, so they walk or strike a little faster; Amun's two signature moves recover a little slower. Sigrun gained the most, Dusty hardly moved. The samples are small (about 20 rounds a fighter in each half).
- **Bugs the new tests found:** the K.O. flash left the wrong palette until the next round; a throw over the shoulder ended at once; combos could not happen; a badly scattered file refused to start; finisher moves made during the announcer's shout were ignored.
- **Speed.** Emulator: 4.8 late ticks per 100 (worst stretch of the demonstration fight).

## 17. v1.1: after the first real-machine test of v1.0

- **Black borders at 25 Hz during the film.** The film's sound bytes go straight to the latch, which also holds the graphics bit. Each picture had 1,280 of them and needed 1,279 or 1,280. A real card pauses between sectors, the player keeps the sound going meanwhile, and so it used a few too many: it ran on into picture data, some of which has the graphics bit clear. For the last line of every other field the 6847 was in text mode, and the borders take their colour from that line. BPM's photos show it: a dash per character cell along the bottom line. An ideal emulated card never pauses, so no test caught it. Now 34 bytes are spare, the player counts what is left, and holds the last level if it runs out.
- **Speech.** Three levels at 31 kHz left the rounding noise about as loud as the voice. A sample now lasts 160 T and holds three pulses of 13, 35 and 112 T, each -1, 0 or +1: 27 levels. The encoder works out exactly what each pattern does to the error, because the pulses do not sit in the middle of a sample. Hiss (7.5-11 kHz) fell by 12-15 dB.
- **Loudness.** Notes below 400 Hz are cut (the speaker cannot play them and they used up the range), and a limiter replaces clipping. About 3 dB more between 500 Hz and 5 kHz. Pushing harder gains little and costs clarity.
- **The film** still has three levels: it shares its time with the picture. So the title screen speaks the name, not the film.

## 18. v1.2: no joystick interface, difficulty, lettering

- **No joystick interface.** On the real VZ300 the film was skipped. Undriven ports read as buttons held, which also left player 1 holding directions and fire in fights. A stick now counts only once it has been at rest for 16 fields running.
- **Difficulty.** The CPU's rest after an attack was cleared every time it attacked, at every level, so it never paused. Now it rests 12/3/0 ticks, holds back attacks (150/40/0 in 256), reacts later and less often, and does 1/2, 3/4 or full damage; on Easy the player does 5/4. The demo is still fought at Hard. Rounds won by random button-mashing: Easy 73% to 100%, Normal 12% to 84%, Hard 11% to 17%.
- **Lettering.** INTERNATIONAL is drawn by hand, because Impact shrunk to 7 rows lost its holes. The exclamation mark has three rows between stroke and dot.

## 19. v1.3: captions, button names, controls screen

- **Film captions.** Impact shrunk to 6 columns filled in: H was a solid block, R looked like B. `CAPS` in `film.py` is a hand-drawn alphabet with two-pixel strokes, stretched by repeating rows and columns.
- **Button names.** The screens said FIRE and B, but no key is marked that way: B is the G key, and pressing B did nothing. Everything the player reads now says PUNCH and KICK.
- **Controls screen.** Picture 6 in `SCREENS`. The attract loop is film, title (12 s, was 20), controls (10 s), demonstration fight. CONTROLS on the menu shows the same picture and leads on to the control test.
- The SD error screen also accepts RETURN and SPACE.
- **Snow.** Copying all 64 rows takes longer than the gap before the picture starts, so the last rows fell inside it and showed as snow. `wait_key` also copied the screen on every tick, which made it constant on the controls, result and ending screens. `copy_out` now does 32 rows a field, and `wait_key` copies once. The emulator's `snow` command counts it; `run.py keys` checks it.
- **Pause.** Messages are painted into the backdrop, so fighters cover them. While paused the banner is copied back over the fighters each tick; the other messages still go behind.

## 20. v1.4: the first demonstration fight

- The random numbers always started from `$A5C3`, so the first demonstration after power-on was always Sigrun v Lupe in the Mercado, in palette 1. The seed's low byte now comes from R at start-up. The first demonstration (`demo_n` = 0) is drawn again until it has two different fighters and a palette 0 arena. `run.py first` tries all 128 seeds: all 28 possible fights turn up.
