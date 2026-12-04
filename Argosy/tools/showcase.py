"""showcase/: attract and gameplay pictures and showcase.gif, from the running game in VZonPC's vzemu.

Flight scenes put ships, planets and the station where the camera will see them; everything on the
screen is then the game's own drawing. In the fights its demo autopilot flies."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EMU = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home()/"Documents/VZonPC/vzemu.exe"
OUT = ROOT/"showcase"
OUT.mkdir(exist_ok=True)
S = {n: int(a, 16) for n, a in re.findall(r"^([\w.]+): EQU 0x([\dA-F]+)", (ROOT/"build/main.sym").read_text(), re.M)}
tune = re.search(r"TRK_WALTZ:\n((?:        db .*\n)+)", (ROOT/"data/gen_tunes.inc").read_text())[1]
tune_end = S["TRK_WALTZ"] + len(re.findall(r"\d+", tune)) - 3
OBJ = S["objects"]


def poke(where, *values):
    a = where if isinstance(where, int) else S[where]
    return [f"poke ${a+i:04x} {v & 255}" for i, v in enumerate(values)]


def words(where, *values):
    return poke(where, *[b for v in values for b in (v & 255, v >> 8 & 255)])


def until(label, limit=1500):
    return f"until ${S[label]:04x} {limit}"


def tap(key, after=25):
    return [f"tap {key} 10", f"frames {after}"]


def ship(slot, kind, x, y, z, hp=4, speed=0, cooldown=200):
    a = OBJ + 32*slot
    return (poke(a, kind, 0) + words(a+2, x, y, z, -16384, 0, 0, 0, 16384, 0, 0, 0, -16384)
            + poke(a+26, speed, hp, 0, cooldown, 0, 0))


def station(z):                                 # the slot towards us
    return words(OBJ+2, 0, 0, z, -16384, 0, 0, 0, 16384, 0, 0, 0, -16384)


CLEAR = poke(OBJ+32, *[0]*224) + poke("spawn_t", 255)
NEXT = until("flight_in.loop", 60)              # between frames: nothing half drawn
STILLS, CLIPS = [], []
script = []


def still(name):
    STILLS.append(name)
    script.append(f"screen {name}.png 2")


def clip(name, frames, every=3):
    CLIPS.append((name, frames))
    script.append(f"shots {name}_ {frames} {every}")


def do(*steps):
    for s in steps:
        script.extend([s] if isinstance(s, str) else s)


release = (ROOT/"release").as_posix()
do(f"sd {release}", f"vz {release}/ARGOSY.VZ", until("title_screen.loop"), "frames 40", "snap title")
clock = 0


def at(field):                                  # fields since the title came up
    global clock
    do(f"frames {field - clock}")
    clock = field


at(460)
still("attract_01_title")
clip("g_title", 45)
clock += 135
for name, field in (("02_dart", 1230), ("03_mantis", 1560), ("04_raptor", 1860), ("05_hauler", 2290)):
    at(field)
    still("attract_" + name)
clip("g_hauler", 30)
clock += 90
for name, field in (("06_warden", 2640), ("07_asteroid", 2960), ("08_station", 3460)):
    at(field)
    still("attract_" + name)
clip("g_hub", 30)
clock += 90
for name, field in (("09_handbook_1", 3860), ("10_handbook_2", 4110)):
    at(field)
    still("attract_" + name)
do(words("trk_ord", tune_end), f"untilmem ${S['autoplay']:04x} 1 6000", until("flight_in.loop"), "frames 1890")
still("attract_11_demo_flight")

do("restore title", tap("SPACE", 5), until("docked_screen.keys"), "frames 30")
still("game_01_station")
clip("g_dock", 1)
do(tap("C"))
still("game_02_contracts")
clip("g_jobs", 1)
do(tap("M"), tap("SPACE"), tap("2"), tap("X", 8), tap("X", 8), tap("M", 15))
still("game_03_market")
clip("g_market", 1)
do(tap("SPACE"), tap("4"), tap("X", 8), tap("X", 15))
still("game_04_equipment")
do(tap("SPACE"), tap("5"), tap("X", 8), tap("X", 8), tap("X", 15))
still("game_05_shipyard")
do(tap("SPACE"), tap("I", 50))
still("game_06_galaxy_chart")
do(tap("O", 50))
still("game_07_nearby_systems")
clip("g_chart", 1)
do(tap("P", 50))
still("game_08_system_data")
do(tap("SPACE", 40), "snap dock", "tap 1 12")
clip("g_launch", 60)
do("restore dock", "tap 1 12", "frames 75")
still("game_09_launch_tunnel")
do(until("flight_in.loop"), "frames 160", NEXT, "snap flight")

do(CLEAR, ship(1, 3, -95, -25, 240), ship(2, 4, 80, 40, 260), ship(3, 2, 30, 90, 420), poke("speed", 0), "frames 22")
still("game_10_pirates")
do("restore flight", CLEAR, ship(1, 5, 0, -5, 300, 200), poke("speed", 0), "down A", "frames 13")
still("game_11_lasers")
do("up A", "restore flight", CLEAR, poke("view", 4), ship(1, 3, -120, 60, 420, 200), poke("speed", 20), "down M", "frames 24")
still("game_12_chase_view")
do("up M", "restore flight", CLEAR, poke("view", 4), poke("speed", 24), ship(1, 3, 250, 60, 900, 200), "down M", "frames 6")
clip("g_chase", 24)
do("up M", "down X")
clip("g_chase2", 22)
do("up X", "restore flight", CLEAR, words("planet", 1500, -1200, 8000), ship(1, 5, -190, 40, 400, 200), poke("speed", 0), "frames 24")
still("game_13_planet")

do("restore flight", CLEAR, ship(1, 3, 120, 60, 900, 4, 9, 60), ship(2, 2, -260, -60, 1500, 2, 10, 60),
   ship(3, 4, 500, 90, 2300, 5, 9, 90), words("demo_t", 900), poke("autoplay", 1))
clip("g_fight", 110)

do("restore flight", "tap H 10", until("warp"), "frames 2")
clip("g_warp", 80)
do("restore flight", "tap H 10", until("warp"), "frames 85")
still("game_14_hyperspace")

do("restore flight", CLEAR, station(380), poke("speed", 0), "frames 20")
still("game_15_docking")
do("restore flight", CLEAR, station(620), poke("speed", 22), "frames 10")
clip("g_docking", 95)

do("restore dock", poke("fleet", 254), poke("jobs", 6), "tap 1 12", until("flight_in.loop"), "frames 20",
   poke("state", 1), until("docked_screen"), "frames 60")
still("game_16_victory")
clip("g_end", 1)

# what the GIF shows, in order: clip, how long a frame stays (ms)
GIF = [("g_title", 60), ("g_hauler", 60), ("g_hub", 60), ("g_dock", 1600), ("g_jobs", 1900), ("g_chart", 1600),
       ("g_launch", 60), ("g_chase", 60), ("g_chase2", 60), ("g_fight", 60), ("g_warp", 60), ("g_docking", 60),
       ("g_end", 2600)]

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp/"s.txt").write_text("\n".join(script))
    run = subprocess.run([str(EMU), "s.txt"], cwd=tmp, capture_output=True, text=True, timeout=900)
    for line in (run.stdout + run.stderr).splitlines():
        if "NOT" in line or "rror" in line:
            print(line)
    for name in STILLS:
        Image.open(tmp/f"{name}.png").convert("RGB").quantize(16, dither=0).save(OUT/f"{name}.png", optimize=True)
    palette = {}
    frames, times = [], []
    for name, ms in GIF:
        count = dict(CLIPS)[name]
        files = sorted(tmp.glob(f"{name}_*.png"), key=lambda p: int(re.search(r"(\d+)\.png", p.name)[1]))
        assert len(files) == count, (name, len(files))
        for f in files:
            im = Image.open(f).convert("RGB")
            for _, c in im.getcolors(256):
                palette.setdefault(c, len(palette))
            if frames and im.tobytes() == frames[-1].tobytes():
                times[-1] += ms                 # the same picture: just longer
            else:
                frames.append(im)
                times.append(ms)
    assert len(palette) <= 32, len(palette)
    pal = Image.new("P", (1, 1))
    flat = [v for c in palette for v in c]
    pal.putpalette(flat + flat[:3]*(256 - len(palette)))
    small = [im.quantize(palette=pal, dither=0).resize((512, 384), 0) for im in frames]
    small[0].save(OUT/"showcase.gif", save_all=True, append_images=small[1:], duration=times, loop=0, optimize=False, disposal=1)
    print(len(small), "frames", sum(times)/1000, "s", (OUT/"showcase.gif").stat().st_size//1024, "KB")
