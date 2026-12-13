# CLUB SOCCER
### 25 fps end-to-end football for the Dick Smith VZ300
*Vibed by BPM 2026*

![Club Soccer showcase](showcase/showcase.gif)

**Twenty-two players. One referee. Four colours. One bunyip in a football shirt.**

Win the ball, keep it at your feet, beat a man down the wing and bend one into the far corner. The crowd leaps, your scorer bolts for the corner flag, and the whole thing plays again in the action replay.

It's fast top-down football in the spirit of the 16-bit classics, on a 3.5 MHz Z80 with one fire button.

| | |
|---|---|
| ![Title](showcase/attract_01_title.png) | ![Team select](showcase/attract_03_team_select.png) |
| ![On the ball](showcase/game_03_on_the_ball.png) | ![In the box](showcase/game_04_in_the_box.png) |
| ![Goal](showcase/game_05_goal.png) | ![Celebration](showcase/game_06_celebration.png) |
| ![Corner](showcase/game_09_corner.png) | ![Full time](showcase/game_13_result.png) |

## Features
- **Full 11-a-side** on a pitch that scrolls smoothly both ways, with a crowd and advertising signs
- **One or two players,** on the keyboard or joysticks
- **Eight clubs** with their own kits and crests: Koalas, Bunyips, Wombats, Dingoes, Emus, Goannas, Mozzies and Wallabies
- **Close control:** a big arrow and a blip tell you the ball is yours, and FIRE will always play it
- **Aftertouch:** bend a shot or lift it after you've kicked it
- **Chips, headers, slide tackles, diving keepers,** wing play and crosses
- **Throw-ins, corners and goal kicks,** with half time and changing ends
- **Action replay** after each goal
- **A sliding radar** near goal, or always on, or off
- **Goal celebrations,** a jumping crowd, and a loser who sits on the grass shaking his head
- **Two-voice title tune** with claps and a referee's whistle
- **Options:** 4, 6 or 10 minute matches, three skill levels, sound on or off
- **A self-playing demo match** if you leave the title alone

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 (VTech Laser 310), Z80 at 3.55 MHz, PAL |
| Required | BennVenn SD loader with the 128K RAM expansion |
| Display | Standard MC6847, 128 × 64 pixels in 4 colours. No hardware mods |
| Pitch | 248 × 105 pixels, scrolling in both directions one pixel at a time |
| Speed | 25 frames a second. About 82% of frames are on time in test matches. When one runs late the game keeps its pace |
| On the pitch | 22 players, a referee and the ball, masked and drawn straight onto the pitch. No back buffer and no flicker |
| Screen copy | The whole 2 KB picture in the 26,900 T-states before the beam reaches it, with POP and PUSH. No tearing, and no snow in play |
| Scrolling | Four copies of the pitch, each shifted a pixel further. Every frame the game rewrites its own copy loop's 128 addresses to move the view |
| Score, messages and radar | Slid in by pointing rows of the screen copy at other memory, so they need no redrawing of the pitch |
| Player art | 22 drawings of 5 × 5 pixels, mirrored and coloured into 92 sprites for each match's kits |
| Action replay | The last 4 seconds, kept as 100 slots of 64 bytes |
| Sound | One-bit speaker. In play it uses only the time spent waiting for the picture. The title tune copies its animation between sound samples |
| Code | 100% Z80 assembly |
| Files | `SOCCER.VZ` 14.7 KB and `SOCDATA.DAT` 18.5 KB |
| Testing | Seeded matches and random play in VZonPC, and both joysticks as they read on a real VZ300. The game itself is still to be checked on real hardware |

## RAM used
About **70 KB** in all: 15 KB of the VZ300's own 16 KB, and 55 KB of the BennVenn's 128 KB. The 2 KB of video RAM is extra.

| Where | Bytes | What's there |
|---|---|---|
| `$7C00`–`$B7FF` main RAM | 15,360 | 14.2 KB of game code and data, 0.7 KB of variables and a 128-byte stack. Start-up code runs once and the variables then use its space |
| `$7B00`–`$7BBF` system area | 153 | Scratch variables and the replay's current frame |
| `$4000` bank 0 | 9,281 of 10,240 | The match: 7.2 KB of sprites, the score bar, the radar, tables, and what the sprites cover |
| `$4000` bank 1 | 10,171 of 10,240 | Title, menus and tune. During a match, 2 KB of it holds 32 replay slots |
| `$B800` bank 0 | 18,304 of 18,432 | Two pitch copies (12.7 KB), more game code (3 KB) and 34 replay slots (2.1 KB) |
| `$B800` bank 1 | 18,304 of 18,432 | The other two pitch copies, the same code again so it is always in reach, and 34 more replay slots |
| `$7000` video RAM | 2,048 | The picture |

## Play it
Copy both files in `release/` into one folder on the SD card and run **SOCCER.VZ**. **Q A O P** run, **SPACE** passes, shoots and tackles, **B** chips, **R** changes the radar, or use joystick 1. Player 2 has **I K J L**, **M** and **N**, or joystick 2. More in the [README](README.md).

*The pictures were captured in VZonPC, with a simulated player at the controls.*
