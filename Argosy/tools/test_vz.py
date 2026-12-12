"""Exercise the packaged game through VZonPC and inspect the running Z80 state."""
import argparse
import math
import struct
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--emulator", type=Path, default=Path.home()/"Documents/VZonPC/vzemu.exe")
args = parser.parse_args()
emu = args.emulator.resolve()
qa = ROOT/"build/qa"
qa.mkdir(parents=True, exist_ok=True)
symbols = {k:int(v,16) for k,v in re.findall(r"^([\w.]+): EQU 0x([\dA-F]+)",
            (ROOT/"build/main.sym").read_text(), re.M|re.I)}

def until(label, limit=1200):
    return f"until ${symbols[label]:04x} {limit}"

def press(key, duration=12):
    return f"down {key}; frames {duration}; up {key}; frames 18"

def read_state(name, label, count=1):
    data=(qa/(name+".bin")).read_bytes()
    return int.from_bytes(data[symbols[label]:symbols[label]+count],"little")

def run(commands):
    result=subprocess.run([str(emu),"-e","; ".join(commands)],cwd=qa,
                          capture_output=True,text=True,check=True)
    log=result.stdout+result.stderr
    for line in log.splitlines():
        if line.startswith("until ") and ": reached" not in line:
            raise AssertionError(log[-900:])
    return log

def snap(name):
    return f"dump {name}.bin"

def check(condition, message):
    if not condition:
        raise AssertionError(message)

quick=["joyif split","sd ../../release","vz ../../release/ARGOSY.VZ",until("title_screen.loop"),"frames 40"]
run(quick+["screen title.png 2","wav title.wav","frames 150","wavend",press("SPACE"),
           until("docked_screen.keys"),"frames 8","screen station.png 2",snap("station"),
           press("2"),until("market_screen.loop"),press("M"),snap("bought"),
           press("N"),snap("sold"),press("SPACE"),until("docked_screen.keys"),
           press("4"),until("equip_screen.loop"),press("SPACE"),until("docked_screen.keys"),
           press("5"),until("shipyard_screen.loop"),press("SPACE"),until("docked_screen.keys"),
           press("I"),until("chart_screen.loop"),press("M"),press("S"),snap("target"),
           "screen chart.png 2",press("SPACE"),until("docked_screen.keys"),
           press("1"),until("flight_in.loop"),"frames 24","screen flight.png 2",snap("flight"),
           press("2"),snap("rear"),press("1"),"down J1UP; down J1FIRE; frames 30",snap("firing"),
           "up J1UP; up J1FIRE; frames 12","down J1ARM",until("fire_seeker",60),snap("missile"),"up J1ARM; frames 14",
           press("H"),until("hyper_jump",900),until("flight_in.loop",900),"frames 20",snap("arrival")])
check(read_state("station","credits",3)==1000, "starting credits")
check(read_state("bought","cargo")==1 and read_state("bought","credits",3)<1000, "market purchase")
check(read_state("sold","cargo")==0 and read_state("sold","credits",3)==1000, "market sale")
check(read_state("target","target_sys")==60, "selected neighbouring star")
check(read_state("flight","state")==0 and read_state("flight","speed")>0, "launched")
check(read_state("rear","view")==1, "rear camera")
check(read_state("firing","heat")>0 and read_state("firing","keys")&0x14==0x14, "joystick pitch and lasers")
check(read_state("missile","mkey")&8,"joystick arm button")
check(read_state("arrival","cur_sys")==60 and read_state("arrival","fuel")<70,"hyperspace arrival")
with wave.open(str(qa/"title.wav")) as recording:
    check(len(set(recording.readframes(recording.getnframes())))>8,"speaker output")
print("Quick-load, market, equipment, shipyard, chart, flight, cameras, joystick combat, audio and hyperspace passed.")

# Inject held notes into the ordinary tracker, then measure the actual
# speaker WAV on a docked screen. This catches aliased low counter periods.
commands=quick+[press("SPACE",32),until("docked_screen.keys"),"frames 40"]
for note in (27,3):
    for label,value in (("trk_on",1),("trk_cur",note),("trk_rep",180),("trk_age",0),("mus_off",0)):
        commands.append(f"poke ${symbols[label]:04x} {value}")
    commands+=["frames 4",f"wav tone{note}.wav","frames 50","wavend"]
commands += [press("1"),until("flight_in.loop"),"snowreset","down M","frames 200","up M","snow",
             until("field_wait.l"),f"untilmem ${symbols['up_main']:04x} 0",
             f"untilmem ${symbols['up_low']:04x} 0",snap("cockpit"),"dumpvram cockpit.vram",
             "screen cockpit.png 2"]
log=run(commands)
check("snow: 0 video accesses during the picture" in log,"snow during sustained roll")
memory=(qa/"cockpit.bin").read_bytes()
vram=(qa/"cockpit.vram").read_bytes()
front=(memory[symbols["draw_bank"]]^8)<<8
check(memory[front:front+43*32]==vram[:43*32],"complete view transfer")
check(memory[0x4560:0x4800]==vram[43*32:64*32],"complete cockpit transfer")
for note,target in ((27,440),(3,110)):
    with wave.open(str(qa/f"tone{note}.wav")) as w:
        pcm=struct.unpack("<%dh"%w.getnframes(),w.readframes(w.getnframes()))[::8]
        rate=w.getframerate()/8
    mean=sum(pcm)/len(pcm)
    samples=[(x-mean)*(1-math.cos(2*math.pi*i/len(pcm))) for i,x in enumerate(pcm)]
    def power(hz):
        coefficient=2*math.cos(2*math.pi*hz/rate)
        q1=q2=0
        for value in samples:
            q1,q2=value+coefficient*q1-q2,q1
        return q1*q1+q2*q2-coefficient*q1*q2
    peak=max(range(75,560),key=power)
    check(abs(peak-target)<=2,f"tracker note {note}: {peak} Hz, expected {target} Hz")
print("Speaker pitch, 200 snow-free rolling fields and full cockpit transfer passed.")

# Cover every generated surface class without flying a separate route to each.
# The ordinary input test above covers travel. Only this visual fixture sets cur_sys.
core=(ROOT/"build/core.bin").read_bytes()
look=symbols["SYS_LOOK"]-0x7d00
moons=symbols["SYS_MOON"]-0x7d00
materials={2:{3,1},3:{3,0},4:{0},5:{0,1},6:{1,3},7:{1}}
with tempfile.TemporaryDirectory(dir=qa) as tmp:
    prefix=Path(tmp).name+"/field"
    commands=quick+[press("SPACE"),until("docked_screen.keys"),"snap dock"]
    for material in materials:
        system=next(i for i in range(0,256,4) if core[look+i]&7==material and core[moons+i])
        if material==5: system=96
        commands+=["restore dock",f"poke ${symbols['cur_sys']:04x} {system}",press("P"),
                  "frames 50",f"screen surface{material}.png 2",snap(f"surface{material}"),
                  f"dumpvram surface{material}.vram"]
        if material==5:
            commands += [f"shots {prefix} 120 1","wav split.wav","frames 100","wavend",
                         press("O"),"frames 35",snap("local"),"screen local.png 2",
                         press("I"),"frames 35",snap("galaxy")]
    run(commands)
    images=list(Path(tmp).glob("field*.png"))
    check(len(images)==120 and len({image.read_bytes() for image in images})==1,
          "mixed-mode boundary remained pixel-identical for 120 consecutive PAL fields")
check(read_state("local","display_kind")==7 and read_state("galaxy","display_kind")==6,
      "switched directly between mixed-mode charts")
with wave.open(str(qa/"split.wav")) as recording:
    check(len(set(recording.readframes(recording.getnframes())))>8,"audio on mixed-mode page")
for material,expected in materials.items():
    memory=(qa/f"surface{material}.bin").read_bytes()
    vram=(qa/f"surface{material}.vram").read_bytes()
    front=(memory[symbols["draw_bank"]]^8)<<8
    check(vram[:36*32]==memory[front:front+36*32],"VDG bitmap matches native front page")
    # The lit planet crosses this rectangle below the sun and moon.
    colours={vram[y*32+x//4]>>(6-2*(x%4))&3
             for y in range(18,36) for x in range(48,100)}-{2}
    check(colours==expected,f"surface class {material} renders its assigned solid or dithered inks")
# The mode change on the line where the text begins must come after the VDG's row step (T 15-30 of the line, on
# a real VZ300) and before the picture (T 53 at the earliest), while the chart is being redrawn too.
for key in "IOP":
    moves=sum([[f"tap {k} 6","frames 10"] for k in "NSXM"*6],[]) if key!="P" else []
    log=run(quick+[press("SPACE"),until("docked_screen.keys"),press(key),"frames 40","linelog 226",*moves,"frames 400"])
    times=[int(re.search(r"(\d+)=2?0[01]?|(\d+)=2[01]",l.split("latch:")[1].split(" ",2)[2])[0].split("=")[0])
           for l in log.splitlines() if l.startswith("line 226")]
    check(len(times)>=400 and 32<=min(times) and max(times)<=48,f"split on {key}: T {min(times)} to {max(times)}")
print("Split: mode changes clear of the row step on all three screens.")
print("Six planet materials, mixed charts, mixed-mode audio and 120 identical consecutive system-data fields passed.")

# Contracts: a delivery, a hunt, and the Black Fleet to its end. Only the fixture moves the ship
# and puts the marked one in the sights, one hit from its end.
def poke(label,*values,at=0):
    return "; ".join(f"poke ${symbols[label]+at+i:04x} {v&255}" for i,v in enumerate(values))
dock=[poke("state",1),until("docked_screen"),"frames 60"]
between=until("flight_in.loop",60)           # (frames: nothing is half drawn)
ship=[between,poke("objects",*[0]*224,at=32),poke("spawn_t",255),
      poke("objects",4,4,0,0,0,0,420&255,420>>8,0,192,0,0,0,0,0,0,0,64,0,0,0,0,0,0,0,192,0,1,0,200,at=32)]
shoot=ship+[poke("speed",0),"frames 4","down A","frames 40","up A","frames 4"]
fly=[until("flight_in.loop",1500),"frames 30"]
run(quick+[press("SPACE"),until("docked_screen.keys"),"frames 20","snap dock",
           press("C"),press("M"),"screen contract.png 2",snap("taken"),press("SPACE"),
           press("1"),*fly,press("H"),until("warp"),*fly,"screen deliver.png 2",*dock,
           "screen paid.png 2",snap("paid"),press("SPACE"),until("docked_screen.keys"),
           "restore dock",poke("contract",3,0,0,0,220,5),poke("cur_sys",0),press("1"),*fly,
           "screen mark.png 2",*shoot,snap("hunted"),
           "restore dock",poke("kills",25),poke("jobs",5),press("1"),*fly,*dock,press("C"),
           press("X",6),press("X",6),press("X",6),press("M"),snap("fleet1"),press("SPACE")]+
          sum([[press("1")]*(stage==1)+[*fly,poke("max_fuel",255),poke("fuel",255),press("H"),until("warp"),*fly,
                *shoot,snap(f"stage{stage}"),between,poke("objects",*[0]*224,at=32)] for stage in (1,2,3)],[])+
          [*dock,"screen victory.png 2",snap("victory")])
pay=read_state("taken","contract",6)>>32
check(read_state("paid","contract")==0 and read_state("paid","jobs")==1 and
      read_state("paid","credits",3)==1000+pay,"delivery paid")
check(read_state("hunted","contract")==0 and read_state("hunted","credits",3)==1000+1500+600,"hunt paid")
check(read_state("hunted","seekers")==1,"message buffer within bounds")
check(read_state("fleet1","contract")==4 and read_state("fleet1","fleet")==1,"fleet offered to a veteran")
for stage in (1,2):
    check(read_state(f"stage{stage}","contract",3)>>16==stage+1,f"fleet stage {stage}")
check(read_state("stage3","fleet")==254 and read_state("victory","fleet")==255,"the ending")
print("Contracts: delivery, hunt, the Black Fleet and the ending passed.")

# As a VZ200, whose upper banks begin at $9000 (port $3A, as VZDOS sets it there): a trip out and back.
run(["machine vz200"]+quick[:3]+["out $3A 0"]+quick[3:]+[
    press("SPACE"),until("docked_screen.keys"),press("C"),press("M"),press("SPACE"),press("1"),*fly,
    "screen vz200.png 2",press("O"),"frames 40",press("SPACE"),press("H"),until("warp"),*fly,*shoot,*dock,
    snap("vz200"),press("SPACE"),until("docked_screen.keys")])
check(read_state("vz200","jobs")==1 and read_state("vz200","kills")==1,"a delivery as a VZ200")
print("VZ200: launch, chart, hyperspace, combat and a paid delivery passed.")

# Firmware boot and file writes use a disposable card, preserving the user's SD directory.
with tempfile.TemporaryDirectory(dir=qa) as tmp:
    card=Path(tmp)
    for file in (ROOT/"release").iterdir():
        if file.suffix in (".VZ",".DAT"): shutil.copy2(file,card)
    for name in ("VZDOS.VZ","SHELL.VZ"):
        shutil.copy2(emu.parent/"SD"/name,card)
    boot=[f"sd {card.name}","rom auto","frames 150",press("J1DOWN",6),press("RETURN",6),
          until("title_screen.loop"),"frames 15"]
    run(boot+[press("SPACE"),until("docked_screen.keys"),press("2"),until("market_screen.loop"),
              press("M"),press("SPACE"),until("docked_screen.keys"),
              press("C"),press("M"),press("SPACE"),until("docked_screen.keys"),press("S"),
              "frames 140",snap("saved")])
    check(read_state("saved","tape_ok")==1,"firmware write and read-back")
    saved=(card/"ARGPILOT.DAT").read_bytes()
    check(saved[:10]==b"ARGOSY01HS" and saved[16]==1,"on-card cargo record")
    run(boot+[press("L"),"frames 180",until("docked_screen.keys"),snap("restored")])
    check(read_state("restored","cargo")==1 and read_state("restored","credits",3)==read_state("saved","credits",3),
          "save survived a cold emulator restart")
    check(read_state("saved","contract")==1 and
          read_state("restored","contract",8)==read_state("saved","contract",8),"contract saved")
    (card/"ARGPILOT.DAT").write_bytes(saved[:39]+bytes(512-39))     # as before contracts
    run(boot+[press("L"),"frames 180",until("docked_screen.keys"),snap("oldpilot")])
    check(read_state("oldpilot","cargo")==1 and read_state("oldpilot","contract",8)==0,
          "pilot saved by an earlier version")
    damaged=bytearray(saved)
    damaged[16]^=1
    (card/"ARGPILOT.DAT").write_bytes(damaged)
    run(boot+[press("L"),"frames 170",until("title_screen.loop"),snap("badpilot")])
    check(read_state("badpilot","tape_ok")==0,"rejected corrupt pilot")
print("VZ-DECK cold boot, VZDOS save (with contracts, and without), restart, restore and corrupt-pilot rejection passed.")

