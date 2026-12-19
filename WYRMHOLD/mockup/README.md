# WYRMHOLD: visual mockup (VZ300 / VZ200, BennVenn SD + 128K)

The first visual mockup for WYRMHOLD, an original animated quick-time adventure. The hero, the
wyrm, the princess and the castle are all our own designs.

## What's here

| | |
|---|---|
| `out/vz_sheet.png` | the six key frames as the VZ shows them (`vzemu` screenshots) |
| `out/leap.gif` | 56-frame animation test, 25 fps: run, crouch, leap the broken bridge, land, stagger, recover |
| `out/leap/NNN.bin` | the same frames as 2 KB VZ hires screens, ready to stream |
| `vz/WYRMMOCK.VZ` | slideshow of the key frames (16K, no SD needed), 4 s each, copied in field blanking: 0 snow |
| `scenes.py` | the painted backgrounds and compositions |
| `hero.py` | the hero as a posed cel puppet (joint angles, flat colour, ink line) |
| `core.py` | the 128x64 canvas: dither inks, ramps, shapes, VZ byte packing |

Rebuild: `py render.py` (stills), `py anim.py` (leap), `py build_vz.py` (the .VZ), then
`vzemu.exe vz\shots.txt` from `vz\` for screenshots.

## House style (the rules the frames follow)

- **Backgrounds are painted, characters are cels.** Backgrounds use tonal ramps in clean
  quarter steps (staggered dots, checker, inverse dots). Characters are flat colour with a blue ink
  line and no dither, so they read against busy painting, as in cel animation.
- **The palette's roles:** blue is darkness and ink, red is warm shadow and stone, yellow is light,
  green is the living world (grass, the wyrm's hide, the hero's tunic). There is no black, so night
  is blue and fire glows yellow through red.
- **Tall pixels.** A VZ hires pixel is 2 wide by 3 tall on screen, so every circle and limb is
  drawn with a 2/3 vertical squash and nothing is scaled down from a big picture.
- **Rim light instead of outline in the dark.** On dark grounds the ink line turns to red or yellow
  on the side facing the light (the abyss, the hoard, the fire).
- **Dithers that suit tall pixels.** Bayer's in-between levels turn into horizontal stripes, so only
  four levels are used.

## Streaming budget

A frame is 2,048 bytes. At 25 frames a second that's 50 KB/s, well inside what VZANITY already
streams (it also sends sound and per-line latch bytes). The 56-frame leap is 112 KB.
