"""showcase/: attract and gameplay pictures and showcase.gif, from the running game in VZonPC's vzemu.

    py tools/showcase.py [path/to/vzemu.exe]        (after build.py; needs Pillow)
    py tools/showcase.py --scout                    lists what happens in many matches, to choose from

The matches are played by a simple player: he runs towards goal, wanders a little and shoots.  The
keys and the game's random numbers come from a seed, so a match is the same every time (until the
game's code changes: then run --scout and choose again).  After the goal kick the clock is moved on
twice, to reach half time and full time sooner; nothing else is set up."""
import random
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT/"build"
OUT = ROOT/"showcase"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
EMU = Path(args[0]) if args else Path.home()/"Documents/VZonPC/vzemu.exe"
SYM = {l.split()[1]: l.split()[0] for l in (BUILD/"soccer.vzsym").read_text().splitlines() if len(l.split()) == 2}
START = ["quiet", "sym soccer.vzsym", "sd .", f"spok ${SYM['blit']} ${SYM['draw_hud']}", "vz SOCCER.VZ"]


def emu(lines):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(lines) + "\n")
    out = subprocess.run([str(EMU), f.name], cwd=BUILD, capture_output=True, text=True).stdout
    Path(f.name).unlink()
    if "??" in out or "CRASH" in out.upper():
        sys.exit(out[-600:])
    return out


def kickoff(seed, mine, theirs):
    """The title, the team select (P and A step the two teams on), and the first whistle."""
    s = START + ["frames 260", "tap SPACE 4", "frames 90"]
    for key, n in (("P", mine), ("A", theirs)):
        for _ in range(n):
            s += [f"tap {key} 4", "frames 12"]
    return s + ["tap SPACE 4", "frames 50", f"poke rng {seed*37 & 255} {seed*91 & 255}"]


def steps(seed, half=1):
    """The player's match, a step at a time: (the keys held, fields)."""
    r = random.Random(seed)
    while True:
        keys = [r.choice("OOOOOP" if half == 1 else "PPPPPO")]
        if r.random() < .55:
            keys.append(r.choice("QA"))
        yield keys, r.randrange(8, 36), r.random() < .45


def play(seed, n, record=None):
    """Script for n steps; record = (first step, last step, clip) takes every second field."""
    s, g = [], steps(seed)
    for i in range(n):
        keys, t, fire = next(g)
        shot = bool(record) and record[0] <= i < record[1]

        def run(fields):
            if shot:
                s.append(f"shots {record[2]}_{i:03d}{len(s):02d}_ {fields//2} 2")
            else:
                s.append(f"frames {fields//2*2}")
        s += [f"down {k}" for k in keys]
        run(t)
        if fire:
            s.append("down SPACE")
            run(6)
            s.append("up SPACE")
        s += [f"up {k}" for k in keys]
        yield i, s
        s = []


def scout():
    def one(seed):
        s = kickoff(seed, seed % 8, seed//8 % 8)
        for _, part in play(seed, 420):
            s += part + ["peek msgno 1", "peek score 2"]
        o = emu(s)
        m = [int(x, 16) for x in re.findall(r"msgno \w+: (\w+)", o)]
        g = re.findall(r"score \w+: (\w+) (\w+)", o)
        names = " THROW CORNER KICK GOAL HALF FULL REPLAY".split(" ")
        return seed, [(i, x, g[i][0] + "-" + g[i][1]) for i, x in enumerate(m) if x and (i == 0 or m[i-1] != x)]
    for seed, ev in ThreadPoolExecutor(6).map(one, range(1, 33)):
        print(seed, " ".join(f"{i}:{x}({g})" for i, x, g in ev if x >= 5))


MATCH, GOAL_STEP = 241, 51              # Bunyips v Dingoes: our man scores on this step


def make():
    tmp = Path(tempfile.mkdtemp()).as_posix()
    OUT.mkdir(exist_ok=True)

    def still(name):
        return f"screen {tmp}/{name}.png 2"

    def clip(name, frames, every=2):
        return f"shots {tmp}/c_{name}_ {frames} {every}"

    # the title, the menus and the demo match
    attract = START + ["frames 400", still("attract_01_title"), "frames 230", still("attract_02_title_dribble"),
                       "untilmem demo 1 3000", "frames 420", still("attract_06_demo_match_1"),
                       "frames 1500", still("attract_07_demo_match_2"), "frames 2400", still("attract_08_demo_match_3")]
    menus = START + ["frames 100", clip("a", 150), "tap SPACE 4", "frames 90", clip("b0", 15)]
    for k, key in enumerate("PPPAAAP"):
        menus += [f"down {key}", clip(f"b{k+1}a", 2), f"up {key}", clip(f"b{k+1}b", 11)]
        if k == 4:
            menus.append(still("attract_03_team_select"))
    menus += ["tap M 4", "frames 30", still("attract_04_two_players"), "tap M 4", "frames 20", "tap RETURN 4", "frames 40",
              still("attract_05_options")]

    # the match: every second field, as the game draws every second field
    match = kickoff(MATCH, MATCH % 8, MATCH//8 % 8)
    for i, part in play(MATCH, GOAL_STEP + 1, (44, GOAL_STEP + 1, f"{tmp}/c_d")):
        match += part
        if i == 46:
            match.append(still("game_02_throw_in"))
        if i == 48:
            match.append(still("game_03_on_the_ball"))
        if i == 50:
            match.append(still("game_04_in_the_box"))
    match += [clip("e0", 12), still("game_05_goal"), clip("e1", 60), still("game_06_celebration"),
              "untilmem msgno 8 400", clip("f0", 45), still("game_07_action_replay"), clip("f1", 60),
              "untilmem msgno 0 900", "frames 270", still("game_08_open_play"),
              "untilmem msgno 3 9000", "frames 24", still("game_09_corner"),
              "untilmem msgno 4 9000", "frames 30", still("game_10_goal_kick"),
              "poke gmin 43", "untilmem msgno 6 20000", "frames 40", still("game_11_half_time"),
              "untilmem msgno 0 2000", "frames 400", "poke gmin 88", "untilmem msgno 7 20000", "frames 40", still("game_12_full_time"), "frames 420", clip("g", 75),
              still("game_13_result")]
    kick = kickoff(MATCH, MATCH % 8, MATCH//8 % 8) + [still("game_01_kick_off"), clip("c", 45)]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(emu, (attract, menus, match, kick)))
    for f in OUT.glob("*.png"):
        f.unlink()
    for f in sorted(Path(tmp).glob("[ag]*_*.png")):
        shutil.copy(f, OUT/f.name)
    files = sorted(Path(tmp).glob("c_*.png"))
    frames = [Image.open(f).convert("RGB").resize((512, 384), 0) for f in files]
    colours = sorted({c for f in frames[::10] + frames for _, c in f.getcolors()})
    pal = Image.new("P", (1, 1))
    pal.putpalette([v for c in colours for v in c] + [0]*(768 - 3*len(colours)))
    frames = [f.quantize(palette=pal, dither=0) for f in frames]
    frames[0].save(OUT/"showcase.gif", save_all=True, append_images=frames[1:], duration=40, loop=0, optimize=False)
    print(len(frames), "frames,", len(colours), "colours,", (OUT/"showcase.gif").stat().st_size//1024, "KB")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    scout() if "--scout" in sys.argv else make()
