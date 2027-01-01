#!/bin/bash
# bash tests/run.sh : all the tests, five at a time; logs in build/t.  (How it plays: tests/games.py)
T=build/t; mkdir -p $T; rm -f $T/*.rc; E=../../VZonPC/vzemu.exe
H="sdstrict on
sym build/main.sym
sdspi 13
crash
sdsave off"
L="vz release/UPSHOT.VZ
until PLAYER 9000
frames 60
tap Z 8
frames 90
"
M="snowreset
tmark nfields"
Z="tstats
peek errors 1
snow
stack \$7E00 \$7FF0
sdhits"
F="sd release
sdlat 6000 500"
K=Z,Z,M,M,SPACE,COMMA,.,J1FIRE,J1ARM,J1DOWN,J1LEFT
B="frames 20"
printf '%s\n' "$H" "joyif split" "$F" "$L" "poke demo 1" "$M" "frames 4000" "$Z" > $T/demo.txt
printf '%s\n' "$H" "sd release" "sdlat 12000 900" "sdspc 64" "sdfrag 25" "fieldt 71364" "$L" "poke demo 1" "$M" "frames 4000" "$Z" > $T/slow.txt
printf '%s\n' "$H" "machine vz200" "$F" "fieldt 70650" "$L" "$B" "tap 3 8" "frames 60" "poke demo 1" "$M" "frames 4000" "$Z" > $T/vz200.txt
printf '%s\n' "$H" "sdfat 16" "sdspc 64" "sdtype sc" "sdfrag 30" "$F" "$L" "poke demo 1" "$M" "frames 3000" "$Z" > $T/fat16.txt
for s in 1 2 3; do printf '%s\n' "$H" "joyif split" "$F" "$L" "$M" "tap $s 8" "frames 60" "rand 5000 $s $([ $s = 3 ] && echo 1,2,3,)$K" "$Z" > $T/rand$s.txt; done
for a in 1 2 3; do y=9; printf '%s\n' "$H" "joyif split" "$F" "$L" "$B" "tap $a 8" "frames 60" "poke fresh 0" "poke filmn 0" "poke state 1" "poke zoom 0" "poke px 0" "poke px+1 7" "poke py 0" "poke py+1 $y" "poke vx 0" "poke vx+1 0" "poke vy 0" "poke vy+1 0" "poke nocatch 250" "down Z" "down M" "frames 60" "peekw py" "$M" "frames 600" "peekw py" "peekw px" "$Z" > $T/cradle$a.txt; done
for j in split cross off noise zeros; do printf '%s\n' "$H" "joyif $j" "$F" "$L" "$B" "peek demo 1" "down Z" "frames 12" "peek held 1" "peek flipl 1" "peek flipr 1" "down M" "frames 12" "peek held 1" "peek flipl 1" "peek flipr 1" "up Z" "up M" "frames 20" "down SPACE" "frames 12" "peek held 1" "up SPACE" "frames 8" "down J1FIRE" "frames 12" "peek held 1" "up J1FIRE" "frames 12" "down J1ARM" "frames 12" "peek held 1" "down J1FIRE" "frames 12" "peek held 1" "up J1FIRE" "up J1ARM" "frames 12" "down J1DOWN" "frames 12" "peek held 1" "up J1DOWN" > $T/keys_$j.txt; done
A="slow vz200 fat16 demo rand1 rand2 rand3 cradle1 cradle2 cradle3 keys_split keys_cross keys_off keys_noise keys_zeros"
echo $A | tr ' ' '\n' | xargs -P 5 -I{} sh -c "$E $T/{}.txt > $T/{}.log 2>&1; echo \$? > $T/{}.rc"
for t in slow vz200 fat16 demo rand1 rand2 rand3 cradle1 cradle2 cradle3 ; do echo "$t (exit $(cat $T/$t.rc)) $(grep -E '^fields per|^errors|^snow:|^p[xy]|ignored|CRASH|stack' $T/$t.log | cut -c1-90 | sed 's/fields per frame: //; s/video accesses.*//; s/commands ignored.*read/ignored/' | tr '\n' '|')"; done
for t in split cross off noise zeros; do echo "keys_$t (exit $(cat $T/keys_$t.rc)): $(grep -E '^(demo|held|flip)' $T/keys_$t.log | sed 's/ [0-9A-F]*:/=/' | tr '\n' ' ')"; done
