# REDBACK : HX-1
An isometric helicopter game for the VZ200 / VZ300 with the BennVenn 128K SD card expansion. Version 1.0, tested on a real VZ300. What it is, how it works and all the pictures: [BLURB.md](BLURB.md).

Put `REDBACK.VZ` and `REDBACK.DAT` in one folder on the SD card (or unpack `release/REDBACK-sd.zip` there) and load REDBACK.

SPACE, RETURN or fire: gun.  S or the second button: rocket.  P: pause (map, steering, sound, rotor, how to play, leave the flight).  V: the map.  T: rotor sound on / off (on to begin with; kept on the card if set in the options or the pause).  F: pictures a second.
**Steering**, chosen with O on the map or in the pause: ROTATE: M / , or stick left / right turn the nose clockwise or not, Q / A or up / down fly forward and back.  DIRECT: push the way you want to go, eight ways, and it turns and flies there.  In the three flying stages it always flies on: left and right steer, back is slower.
To take off press forward. To land, hover over the H and let go; that also refuels and repairs. Hover with the shadow on somebody to lift them. Drums are fuel, red crates are rockets (12 at most; the pad has more). Walls cost armour and throw you back.
**The map** (V in flight, or MAP in the pause; on the map of the flights V, or in the options): the war stands still meanwhile.  Fire goes through its three views, V or the second button leaves.
WHOLE MAP: you, your pad (H), what there is to do (red), people (yellow).  TARGETS: the same darkened; left / right step through each target or person, then fuel, rockets and the pad, with its name.  LOOK: the ground itself at full size, from the chosen thing on; the stick flies the view anywhere, faster the longer you hold it.  Flying stages lie on their side, north to the right.

On the map of the flights: stick chooses a flight already reached, fire flies it. Fire skips a film. O or the second button: the options: level, steering, sound (speaker, tape socket, both: it plays some of the theme through the one chosen, any key stops it), rotor, how to play, map of the flight, watch the intro. They are kept on the card. I on that map: the intro again.
With BOTH, the films play on the speaker only; everything else plays on both.

| Level | |
|---|---|
| EASY | a hit costs half, the enemy loads half as long again, fuel lasts twice as long |
| NORMAL | |
| HARD | the enemy loads twice as fast, its shots are half as fast again and aimed ahead of you; the pad mends one machine's worth of armour a flight |

## Building and testing
`py build.py` (`nozip` is quicker). Painters: `tools/world.py`, `tools/world2.py`. Missions and words: `tools/game.py`. Briefings and short films: `tools/films.py`. The films with music (opening, story, "job done", the scenes after flights 5 and 8) and the loading picture: `tools/scan.py`, their music: `tools/theme.py`, their player: `src/reel.asm` + `tools/kernel.py` (Fox Force Five's). Drawings: `tools/craft.py`. Campaign, films, heights, saving: `src/flow.asm`; flying: `src/main.asm`.
`py tests/flysum.py 0 4 10` lets the autopilot fly those flights (0 to 10). `tests/reel.txt`, `tests/story.txt`, `tests/next.txt`, `tests/slow.txt`, `tests/loading.txt`: the films, a flight and its jingle, `tests/cut5.txt`, `tests/cut8.txt`: the scenes between the worlds, a slow card loader, the loading picture. `tests/film.txt` + `tests/film.py`: the film. The other tests in `tests/` are for the old mock-up builds.

`py tests/pages.py options joystick saved pause direct`: the pages and both ways of steering. `tests/play/`: bots of six skills and a beta tester, see `PLAYTEST.md`. `src/pages.asm` is the options, pause and help, read from the card when wanted.

`src/crash.asm` (always there, $F800-$FFFF) is how the HX-1 goes down: a hit, the tail breaks off, it spins ever tighter and falls burning (about 3.7 s), then the impact: blasts and a burning wreck on land, a splash on water (about 3 s; fire, pressed anew, cuts that short).  Its 16 pictures without a tail are in the last 1K of the helicopter's bank ($FC00; DAT unit 38, drawn by `tools/craft.py` TUMBLE), the tail, the blade and the splash are in `tools/fx.py` CRASH.  `py tests/play/crash.py sand sea stage top town last skip`: film strips in `build/t/`.

Water: `iswet` in `src/crash.asm` looks at the 16 x 4 dots under us (low ground, much of it all dark; not the desert's runway, not the trench).  Over water the rotor beats up spray (`wet`, every other picture, not when the last picture came late) and a crash makes a splash.  Drones (`drone`, pictures `dronemodel` in `tools/craft.py`) fly 8 rows up, over a shadow.

`src/extra.asm` (always there, $E800-$EFFF) is the map and the particles; their patterns, the marks and the small maps come from `tools/fx.py` (`build/fx.png`).  `py tests/play/mapfx.py flight menu fx`: both.  `py tests/play/speed.py 0 2 10` (`FX=0`: without particles): pictures a second and snow.  A picture that is ready up to 8,000 T after field sync still goes out (`present` in `src/main.asm`); the panel then waits for the next.

Sound of the films: each is on the card twice, made for the speaker (three levels) and for the tape socket (`tape` in `tools/theme.py`: low and high only, rest stays low, both voices' narrowed pulses queue on the one wire).  The other output stands still.  The file is at its limit (256 MB), so there is no third for BOTH.  The build stops if either is shrill, or if it buzzes with the pictures, 25 times a second (`locked`).  `py tests/sound.py 0|1|2 speaker|cassette` records the sound setting's music and the intro from that output.

Pictures and film for publishing: `py tests/promo.py 0 1 ... 10` (also `scenes`, `cut4`, `cut7`) and `vzemu tests/promo_rec.txt` record into `build/promo`, then `py tools/promo.py stills | panels | gif | video 45 9880`.  The video's encoder is Fox Force Five's `tools/video.cs`.  The build and the tests want VZonPC in the folder beside this one.
