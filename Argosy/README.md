# Argosy for the Dick Smith VZ300 and VZ200

![Argosy](showcase/showcase.gif)

3D space trading and combat in Z80 assembly, by BPM, 2026. [BLURB.md](BLURB.md) has the features, tech specs and RAM map. More pictures are in [`showcase/`](showcase/): `attract_*` is the attract sequence, `game_*` is play.

A PAL VZ300 and VZ200 port of the original MZ-700 game, targeting the BennVenn 128K SD loader and the standard MC6847 display. The Z80 flight simulation, ship and station models, hidden-line rendering, combat, trading and 256-system galaxy come from Argosy.

Version 0.9.4, a beta. Players: read the [Pilot's Guide](docs/ARGOSY-GUIDE.pdf). Trying it on a real VZ300? Here is [what to check](docs/HARDWARE-TEST.md).

## Play

Copy the three game files from the SD archive into one folder on the card. In VZ-DECK, select **ARGOSY.VZ** and press Return. Press **Space** at the title to start docked at Dracaqua with 100 credits and a Kestrel. **L** at the title resumes your saved pilot.

| File | Purpose |
| --- | --- |
| ARGOSY.VZ | Machine-code launcher |
| ARGDATA.DAT | Banked program, ship geometry, galaxy, music and display data |
| ARGPILOT.DAT | One preallocated pilot save slot. Keep your existing copy when updating the game. |

In VZonPC, choose **VZ300**, **BennVenn**, and **standard graphics**. For full save support, mount a card folder containing your existing VZDOS.VZ and SHELL.VZ, then start Argosy through VZ-DECK. For a quick game, drop ARGOSY.VZ onto VZonPC with ARGDATA.DAT beside it. The emulator's quick-load DOS implements file reads. Pilot writes use the VZDOS 2.32 sector writer and verify the record by reading it back.

## Controls

| Context | Keys |
| --- | --- |
| Docked | **1** or **Space** launch, **2/3** market, **4** equipment, **5** shipyard, **C** contracts, **F** refuel, **S/L** save/load |
| Flight | **N/M** roll, **S/X** dive/climb, **Space/Shift** faster/slower, **A** lasers, **F** seeker, **E** ECM, **C** docking computer when fitted |
| Navigation | **I** galaxy chart, **O** nearby systems, **P** system data. On a chart, **N/M** move left/right, **S/X** move up/down. Choose a system in fuel range, return to flight and press **H** for hyperspace. Hold **J** for the in-system jump drive when clear of mass lock. |
| Views | **1–4** front, rear, left and right, **5** chase view from behind and above. Lasers fire forward, from the front and chase views. |
| Trading and outfitting | **S/X** choose an item, **M** buy, **N** sell at the market, **Space/Return** or joystick fire to leave |
| Cockpit instruments | The central scanner shows nearby contacts, each on a stalk: the foot is its place around you, the double dot at the other end how far above or below you it is. The round dial beside it points to the station: a yellow pip ahead, red behind. When the station is dead ahead it becomes a picture of it: solid yellow with its slot if you are facing the docking side, a red outline if not. Bars turn red when they run low. Left gauges are SP speed, SH shields, EN energy and LS laser heat. Right gauges are FU fuel, CT cabin temperature, MS seekers and HY hyperspace countdown. |
| Help and sound | **V** help (two pages), **:** toggles music. **Ctrl** pauses flight. While paused **Q/S** mute/enable sound, **Ctrl/Space** resume. |
| Joystick | Either stick steers, fire operates lasers and menus, arm requests a seeker. **J** on the title toggles the joystick. VZonPC's joystick arrow-key setting works too. |

**Contracts** (`src/missions.asm`): every station offers a courier run, a load of freight and a pirate to hunt. You hold one at a time, and jumps run down its deadline. From 20 kills and five contracts on, the Black Fleet is offered too: three captains in three systems, then the ending. Contracts are saved after the old pilot record, so pilots saved by earlier versions still load.

To dock manually, line up with the station's front slot and fly through its centre. The docking computer can fly the approach once fitted. Left idle, the title, the ship gallery and the pilot's handbook take turns while the whole waltz plays, about 5 minutes 40 seconds. Then the demo flight runs with the game's own sounds and no music, and it starts again.

## Display and sound

The cockpit uses the standard 128×64 four-colour bitmap. Ships are projected straight to VDG pixels, so their edges use all 128 columns. Planets, moons and the sun are drawn in pixels too, with a softened day and night edge; the sights keep the original 80×36 logical view. Engines, canopies, noses and the station's slot have colours of their own (`PARTS` in `tools/models.py`). Dust stretches into streaks with speed. Hyperspace, close explosions and hits that get through the shields switch to the VDG's other palette (`pal_flash`). Planets and moons use green, yellow and red on their illuminated crescents. Volcanic worlds are red with yellow flecks, gas giants have red and green bands, ocean worlds are green with yellow highlights, and deserts are yellow with red stippling. Jungle worlds are solid green and ice worlds are solid yellow. Blue provides the space background.

The game draws into one of two pages in the low window. The field interrupt copies the finished page straight to the VDG in the top border: the 43 rows of the view (messages are drawn over its top five) in one field, so there is no tearing and no snow. The cockpit below has its own buffer, where only the gauges and scanner dots that change are redrawn, and it is copied only when something did change.

The station menus are laid out for the 32×16 text screen (`src/ui.asm`). Coloured 2×2 block characters make the title bars, rules, gauges and the picture of the world you are docked at (`tools/art.py`), and inverse text marks keys and the selected row.

System data and both star charts use a PAL raster split. The top 108 scanlines show 36 bitmap rows. The lower 84 scanlines show seven native 32-column text rows. The Z80 times the mode switch from field sync each field. The speaker keeps playing through the timed interval. Chart movement updates the cursor and destination, while an idle chart holds its image. The flight cockpit uses a full-height bitmap and the station menus use the text display.

While the game is drawing in 3D, the speaker plays for part of each field: during the copy, and in a short burst in the other fields. In an idle menu it plays through most of the field.

The music is all of Strauss's Blue Danube waltzes as a single voice, 406 bars (about five and a half minutes), in `data/waltz.txt`. `tools/waltz.py` packs it into shared patterns of a byte a note. Effects use Argosy's original event and pitch programs on a 16-bit software oscillator, and a shift register makes real white noise for explosions and the throttle: the ship is silent unless you change speed. The oscillator's phase follows the PAL field clock to keep sustained notes in tune during rendering.

Hyperspace and the station's tunnel (`src/warp.asm`, `tools/warp.py`) use the text mode's colour blocks, 32×16 cells in eight colours, texture-mapped afresh 25 times a second in hyperspace and about 17 near a station's mouth.

Lasers, yours and theirs, reach 1,800 units (`LASERZ`), about where a ship stops being a speck. Seekers reach farther.

## Build and test

From the project directory on Windows, run:

```powershell
py build.py
py tools/test_vz.py --emulator path\to\vzemu.exe
py tools/bench.py
py tools/showcase.py path\to\vzemu.exe
```

Python 3 and the bundled Windows [sjasmplus](https://github.com/z00m128/sjasmplus) build the release. `vzemu.exe` is in the public VZ300 and Microbee repository, in the [VZonPC](../VZonPC) folder beside this one. `showcase.py` makes the pictures and the GIF, and needs Pillow. On another host, pass a native sjasmplus executable using `--assembler`. The build emits the three SD files in `release` and packages them with the guide as `Argosy-VZ300-0.9.4.zip`. `VERSION` in `build.py` sets the number there and on the title. After changing it, or `docs/guide.html`, run `py tools/guide.py` to print the guide's PDF, then build again. The archive always contains an empty pilot slot. Rebuilding preserves an existing pilot in the loose release folder.

The emulator tests cover launch, market transactions, equipment and shipyard entry, view switching, joystick steering and weapons, chart selection, hyperspace, contracts through to the ending, speaker output, both chart displays and six planet materials. A visual fixture checks 120 successive fields of the system-data screen. A separate disposable card boots VZ-DECK and the real VZDOS image, saves a pilot with cargo and a contract, restores it after a cold restart, and rejects a damaged record. Screenshots and WAV captures go in `build/qa`.

It runs on a real VZ300 (0.9.4: joysticks and charts are right). There 0.9.3 showed that the join between picture and text on the charts jumped: the VDG steps to its next row at a moment in the blanking that the mode change was sometimes ahead of. `sync_end` in `src/platform.asm` has the story, and a test keeps the switch between T-states 32 and 48 of its line. Speaker balance is still open, and so is a real VZ200. The firmware write path was tested with the supplied VZDOS 2.32 image.

## Source layout

- `src/main.asm` contains the memory map and game entry point. The banked window at $4000–$67FF holds workspace. Game code runs from $7D00 in fixed RAM and upper bank 1. The display module and system names occupy upper bank 0 below the DOS workspace. On a VZ200 the upper banks begin at $9000, not $B800, so the loader puts the code from $9000 to $B7FF into both. Code there that modifies itself must be written and run with the same bank mapped, and no variables may live there.
- `src/boot.asm` loads numbered, checksummed SD sectors into destinations compiled into the launcher.
- `src/platform.asm`, `src/display.asm`, `src/joy.asm` and `src/storage.asm` implement the VZ timing, controls, display and pilot storage.
- `src/xform.asm` turns a model's vertices into pixels: the rotation matrix is multiplied once by each distinct coordinate (`tools/models.py` re-encodes the MZ-700 models in `data/models_mz.inc`), and the projection uses reciprocal and quarter-square tables. `src/line.asm` clips and draws lines. `src/hidden.asm` culls faces and draws the planets.
- `src/solid.asm` fills a ship's faces with one of four shades, lit from over your left shoulder, and clips them to the view. `render` draws the farthest first. `tools/models.py` works out the face polygons, with the docking slot, engine ring and cockpit as panels. Dark seams between faces show on ships about 16 rows high or more. A ship too small for hidden lines, or partly behind you, is a wireframe.
- Messages and lists of names are in upper bank 0: `nth_str` fetches one by number, and `message` knows by its address.
- The tunes, the 64 title orientations, the handbook, the gallery's notes and the system names are in upper bank 0 with the display code.
- `data` contains the port's assembly data and Argosy's generated game assets. `tools/video.py` builds the VDG lookup tables, logo and cockpit font.

## Speed

Frames a second, capped by the game at 16.7, measured in VZonPC (`tools/bench.py`; the title and demo separately). The second column is the first conversion.

| Scene | Before | Now |
| --- | --- | --- |
| Title, solid ships | 3.7 | 12 to 16 |
| Demo flight (music in the first conversion only) | 3.3 | 12 |
| Open space | 8.3 | 16.7 |
| Three pirates | 4.5 | 8.3 |
| Three ships over a close planet | 3.8 | 6.9 |
| Station close ahead | 5.1 | 10.2 |
| Three pirates, rolling and diving | – | 7.1 |
