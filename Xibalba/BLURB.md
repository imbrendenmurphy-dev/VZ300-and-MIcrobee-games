# XIBALBA
### Lost Gold of the Underworld, a jungle treasure hunt for the Dick Smith VZ300 and VZ200
*Vibed by BPM 2026*

![XIBALBA showcase](showcase/showcase.gif)

**One explorer. 32 treasures. 256 screens of jungle that would rather he left.**

Rio Kane has 25 minutes to strip a lost trail of its gold. Swing over the swamp. Hop across the crocodiles while their mouths are shut. Duck down a ladder and cut through the tunnel: each screen underground carries you three along the trail, unless there's a brick wall in the way.

The trail runs both ways and joins up at the far end. Go right for the lake, the ruins and the sunset. Go left for the snowy highlands and a smoking volcano. Either way you end up walking into the night.

It's a run-jump-and-swing game in the early-'80s console style, with one kindness: fall in the water and it costs you a heart, not your life. You come flying back out to dry land, a little wiser.

| | |
|---|---|
| ![The lake](showcase/game_02_lake.png) | ![Crocodiles at sunset](showcase/game_08_crocodiles_at_sunset.png) |
| ![Night](showcase/game_09_night.png) | ![The volcano](showcase/game_10_volcano.png) |
| ![Thrown back](showcase/game_04_thrown_back.png) | ![Up the ladder](showcase/game_06_ladder.png) |
| ![The pause map](showcase/game_14_map.png) | ![The ending](showcase/game_15_ending.png) |

## Features
- **A 256-screen loop** with a tunnel under all of it, and red signposts at the ladders that lead somewhere
- **Seven kinds of scenery:** jungle, lake, ruins, sunset, night, volcano and highlands, with hills, pyramids and clouds that slide past at their own speeds
- **32 treasures** to find, from money bags to jaguar idols, worth 2,000 to 8,000 points each
- **Vines, crocodiles, cobras, fires, rolling logs, poison frogs, scorpions, bats,** and swamps that open and close
- **Three hearts,** with mangoes, bananas and papayas to mend them
- **Pits throw you back** to firm ground for the price of a heart. Keep holding the key and you still won't run straight back in
- **A lively hero:** he teeters on edges, checks his watch, taps his foot, and hops when he finds gold
- **A pause map** showing where you've been, the treasure you left behind, and the ladders and walls you've met
- **Easy and hard games,** each with its own top five
- **High scores with initials, saved to the SD card**
- **An ending** at the temple, if you find the lot
- **Attract sequence:** title, three different demos, instructions and the high scores
- **Keyboard or joystick**

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 (VTech Laser 310) or VZ200, Z80 at 3.55 / 3.58 MHz, PAL |
| Required | BennVenn SD loader with the 128K RAM expansion. VZDOS 2.32 to save scores |
| Display | Standard MC6847, 128 × 64 pixels in 4 colours. No hardware mods |
| Speed | 50 frames a second, every field of the PAL picture. Over 99% of frames were on time in the tests. Changing screens takes 4 or 5 |
| Drawing | Two pictures in RAM, the clean scene and the one with sprites. Only the parts that changed are copied to video RAM, between field sync and the top of the picture, so there's no tearing and no snow |
| Sprites | 92 drawings, masked, each stored at four pixel positions so they move one pixel at a time |
| World | 256 screens packed into 2.7 KB. The map was generated on a PC, which also checked that the ladders and tunnels lead where they should |
| Scenery | Each scene is a short drawing list. The far shapes are 1 bit a pixel, coloured and dithered as they're drawn, and shifted for each screen to make the parallax |
| Sound | One-bit speaker. Effects, noise and tunes play in the time spent waiting for the picture |
| Saving | Writes over one 512-byte sector of a file that's already on the card, after checking it's the right one, then reads it back. The card's directory and FAT are never written |
| Code | 100% Z80 assembly, about 7,400 lines, with 3,200 lines of Python for the art, sound, world and build |
| Files | `XIBALBA.VZ` 27.2 KB, `XIBDATA.DAT` 10 KB, `XIBSCORE.DAT` 512 bytes |
| Controls | Keyboard, or either joystick |
| Testing | All 256 screens, all 75 fixed pits from both sides, and over an hour of random play on both machines in VZonPC. Score saving is confirmed on real hardware, through a power-off |

## RAM used
About **50 KB** in all, plus the VZ's 2 KB of video RAM.

| Where | Bytes | What's there |
|---|---|---|
| `$4000`–`$67FF`, DOS RAM bank 1 | 10,213 | Scenery art, the world map, title picture, ending and demos, loaded from `XIBDATA.DAT` |
| `$7800`–`$7FFF` | 2,048 | Variables, the current screen's layout and the stack |
| `$8000`–`$ECE7` | 27,880 | Code, sprites, sound and the high-score tables |
| `$EE00`–`$EFFF` | 512 | Tables that turn scenery bits into colour masks |
| `$F000`–`$FFFF` | 4,096 | The clean picture and the working picture |
| `$E000`–`$E7FF` and `$F000`–`$FFFF`, the other upper bank | 6,144 | A copy of the DOS's work area, so it can still run when you save, and room to swap the variables |

## Play it
Copy **XIBALBA.VZ**, **XIBDATA.DAT** and **XIBSCORE.DAT** from `release/` into one folder on the SD card and start XIBALBA.VZ. On the title screen, left or right picks easy or hard, and fire starts. **O / P** run, **Q / A** climb, **SPACE** jumps and lets go of a vine, **RETURN** shows the map. The [README](README.md) has the rest.

**Updating?** Keep the `XIBSCORE.DAT` already on your card: it holds your scores.

*The pictures were captured from the running game in VZonPC. Scenes were set up by jumping to a screen, with the score and treasure count filled in to suit.*
