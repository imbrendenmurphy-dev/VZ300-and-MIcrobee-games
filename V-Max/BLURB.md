# V-MAX
### 25 fps hover racing for the Dick Smith VZ300
*Vibed by BPM 2026 · version 0.7*

![V-MAX showcase](showcase/showcase.gif)

**3.5 MHz. Four colours. 540 km/h.**

Hover through a neon city, between canyon walls, along a coast at sunset, under the polar lights and across a suspension bridge with the moon swinging overhead. Five rivals, three laps, and a horizon that tips as you lean into every bend.

Each circuit is a film: 2,040 pre-rendered pictures streamed from the SD card at 25 a second and leaned live as you steer. The Z80 does the racing in the time that's left.

| | |
|---|---|
| ![Neon City](showcase/04_neon_city_racing.png) | ![Red Canyon](showcase/06_red_canyon.png) |
| ![Sunset Coast](showcase/08_sunset_coast.png) | ![Polar Run](showcase/10_polar_run.png) |
| ![Moon Harbour](showcase/12_moon_harbour_bridge.png) | ![The podium](showcase/18_podium.png) |

## Features
- **Five circuits:** Neon City, Red Canyon, Sunset Coast, Polar Run and Moon Harbour
- **Five rivals** who race for position, with boost pads, tunnels and bends that push you wide
- **Three levels:** Novice, Pro and Elite
- **A five-round championship** with points, standings and a podium
- **Time trials** against a ghost of your own best lap
- **Saves to the SD card:** records with initials, ghosts, your level and the championships you've won
- **Title and standings music,** and engine, passing and tunnel sounds in the race
- **A self-playing demo** if you leave the title alone
- **Keyboard or joystick**

## Tech specs
| | |
|---|---|
| Machine | Dick Smith VZ300 (VTech Laser 310), Z80 at 3.55 MHz, PAL |
| Required | BennVenn SD loader with the 128K RAM expansion |
| Display | Standard MC6847, 128 × 64 pixels in 4 colours, in both colour sets. No hardware mods |
| Speed | 25 pictures a second. About 97 to 99% of race pictures arrive on time, and all of them in time trials |
| Streaming | 2 KB a picture, about 50 KB a second, read from the card over SPI by the Z80 with multi-block reads |
| Film | 2,040 pictures a lap, 4 MB a track, 20 MB in all |
| Live lean | The picture is stored as 16 upright strips, each copied to the screen from a different row, so any angle costs the same |
| Rivals | Scaled sprites, placed from road data hidden in the last row of each picture. No extra reads |
| Sound | One-bit speaker. Two voices and drums at about 28,000 samples a second on the title. In the race, 52 T-state ticks inside the card-reading and copying code play it, at the same cost with sound on or off |
| Code | 100% Z80 assembly, about 13 KB: 7 KB for the race, 4 KB for the title, standings and podium, and 2 KB for records, saving and ghosts |
| Saving | Writes only 512-byte sectors inside `VMAXSAVE.DAT`. Each is checked before and read back after, and the records are kept twice |
| Tracks | Modelled and rendered by a Python program in this folder |
| Testing | Simulated drivers, random play and 14 save-failure cases in VZonPC. Versions up to 0.5 are confirmed on a real VZ300, saving included |

## Play it
Copy everything in `release/` into one folder on the SD card and run **VMAX.VZ**. **M** and **,** steer, **Q** goes and **A** brakes, or use joystick 1. More in the [README](README.md).

**Updating?** Keep your own `VMAXSAVE.DAT`, which holds your records and ghosts.

*The pictures were captured in VZonPC, with a simulated driver at the controls.*
