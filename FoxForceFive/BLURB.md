# FOX FORCE FIVE
### An on-rails space shooter for the Dick Smith VZ300
*VIBED BY BPM 2026 · version 1.0*

![FOX FORCE FIVE showcase](showcase/showcase.gif)

**Five foxes. One stolen sun. 3.5 MHz.**

Vesper has the last sun still lit, and the Corvid Throne wants it. Vixen, Fennec, Corsac, Silver and Kit are all that's in the way. You're Kit. You're the new one.

Launch through the tube into a dogfight over the planet. Chase a flock that flies as one. Skim the gun decks of a dreadnought two miles long, follow a river of lava between the herons' legs, and hunt the Talon into the eye of a storm. Then take the moon that isn't a moon: over the towers, down the Spillway and all the way to the core.

It's the arcade cabinet the VZ never got: solid 3D worlds rolling past 25 times a second, streamed from the SD card, with your gunsight, your enemies and your mistakes drawn live on top.

| | |
|---|---|
| ![The lead Rook](showcase/game_04_lead_rook.png) | ![The gun decks](showcase/game_08_dreadnought.png) |
| ![A heron on Cinder](showcase/game_11_heron.png) | ![The eye of the storm](showcase/game_14_eye_of_the_storm.png) |
| ![The Rookery](showcase/game_15_the_wardens.png) | ![The Spillway](showcase/game_17_catch_the_shield.png) |

## The seven stages
| | | At the end |
|---|---|---|
| **1 Scramble** | The launch tube, a dogfight and the bombers | The lead Rook |
| **2 Murmuration** | Asteroids, then a flock that flies as one | The white leader |
| **3 Long Shadow** | Along the dreadnought, and a choice: high or low | The bridge's seven windows |
| **4 Cinder** | A lava river, a lake of fire and the climb out | The great heron |
| **5 Ghost Light** | No radar, just clouds and something black and fast | The Talon, in the eye |
| **6 The Rookery** | A full battle around a moon, then its towers | Five shield towers |
| **7 The Spillway** | The canyon, closing in | The core |

## Features
- **Seven stages** with their own worlds, enemies and bosses, in both of the VZ's colour sets
- **You really steer:** in the ground and canyon stages the ship slides across nine flight paths, round pylons, towers and closing jaws
- **Nearly 1,000 targets** in one run, flying in formations that pay a bonus for the whole flock
- **Four wingmates to call,** once a stage each, and one you won't have for the whole game
- **A story told in film:** an opening, scenes between the stages and an ending, with music and speech from the VZ's speaker
- **Radio chatter** from your friends, and from somebody who isn't one
- **Shield cells** to shoot free and catch, guns that overheat, and a ship lost if you stop paying attention
- **Fox Tales,** the high-score table, saved to the SD card with the furthest stage you've reached
- **Start from any stage** you've reached
- **Attract sequence:** the film, a demonstration flight (a different stage each time) and Fox Tales
- **Joystick or keyboard,** and pause at any time

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 (VTech Laser 310), Z80A at 3.55 MHz, PAL. Also tested as a VZ200 in the emulator |
| Required | BennVenn SD loader with 128K SRAM. A joystick is optional |
| Display | Standard MC6847, 128 × 64 bitmap, 4 colours, both colour sets. No hardware mods |
| Speed | 25 pictures a second. In test flights of all seven stages, 96 to 98% of the pictures were on time |
| Flight | 117,528 pictures of 2 KB, streamed at about 50 KB a second |
| Steering | Every moment of stages 3, 4, 6 and 7 with something to dodge was filmed from nine places side by side. Sliding across means reading the next picture from the place beside it |
| Enemies | They aren't in the film. Each picture brings its enemies along as ready-cut sprites, hidden where the scenery hides them, and the Z80 draws the ones you haven't shot |
| Drawn live | Enemies, gunsight, bolts, enemy fire, explosions, arrows, radio messages and the panel |
| Film | 4,464 pictures, 3 minutes, 25 a second, at about 90 KB a second while the same loop plays the sound |
| Film sound | Three speaker levels at about 31 kHz. The music and effects are written for three levels, so nothing is rounded and nothing fizzes |
| SD card | The game reads the card itself with multi-block reads. FAT16 or FAT32, clusters of 4 KB or more |
| Saving | Scores and the furthest stage, written inside the game's own data file. The card's directory and FAT are never written |
| Loading | 1.5 to 9 seconds at the start, depending on how the card is formatted. No loading screens after that |
| Code | 100% Z80 assembly, about 6,300 lines, plus about 3,600 lines of Python that model, film and score the game |
| Files | `FOX5.VZ` (504 bytes, the starter) and `FOXFORCE.DAT` (257 MB, everything else). The download is 63 MB |
| Testing | The demo pilot flies all seven stages, plus random play, broken-up cards, failed saves and missing joystick interfaces, all in VZonPC |

## RAM used
46 KB, including video RAM.

| Where | What | Bytes |
|---|---|---|
| `$4000`–`$67FF`, bank 1 | This stretch's flight sheet, results lists, and the part that always stays: card loader, scores, pages | 10,240 |
| `$7000`–`$77FF` | Video RAM | 2,048 |
| `$7800`–`$7FFF` | Enemies' state, variables, signs and stack | 2,048 |
| `$8000`–`$B7FF` | The flying engine, its generated code and the next picture; or the film player | 14,336 |
| `$B800`–`$FFFF` | Drawings and lettering, and where the file lies on the card; film buffers during film | 18,432 |

VZDOS isn't needed once the game has started. VZDOS's own bank at `$4000` is left alone.

## Play it
Unpack [release/FOXFORCE-sd.zip](release/FOXFORCE-sd.zip), copy **FOX5.VZ** and **FOXFORCE.DAT** into one folder on the SD card and run FOX5.VZ. Joystick 1, or **Q / A** and **M / ,**, to steer. Hold fire (**SPACE** or **RETURN**) to shoot. **W** or the joystick's second button calls a friend, and **P** pauses.

**Updating?** Scores and unlocked stages live inside FOXFORCE.DAT, so a new copy starts them afresh.

**Real hardware:** played on a real VZ300, score saving included. The last changes (shield drops, the ship counter and the call-for-help prompt) were tested in the emulator.

**Photosensitivity:** the game and the film have bright flashes, and the colours of the whole screen flip when you're hit.

*The pictures were captured in VZonPC. The computer was flying, with its shield topped up so it would get through. The game drew everything you see.*

## All the pictures
**Attract sequence**

![](showcase/attract_sheet.png)

**Gameplay**

![](showcase/game_sheet.png)
