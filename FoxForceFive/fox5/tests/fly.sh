#!/bin/bash
# bash tests/fly.sh [god] [options for vzemu, ; between]    every stage at once, flown by the demo pilot from the menu to the results; build/t/fly_*.log
mkdir -p build/t; G=$1; O=$(tr ';' '\n' <<< "$2"); sym() { awk -v n=$1 '$2==n{print "$" $1}' build/main.sym; }
for n in 1 2 3 4 5 6 7; do
( { echo "sdsave off
sdstrict on
$O
sdstrict on
sd release
sym build/main.sym
sdlat 6000 500
sdspi 13
joyif split
crash
vz release/FOX5.VZ
until go_film 3000
poke scbuf+8 7
seconds 2
tap J1FIRE 6
until m_new.key 500
frames 10"
 for ((i=1;i<n;i++)); do echo "tap J1RIGHT 5
frames 8"; done
 echo "tap J1FIRE 5"
 [ $n = 1 ] && echo "seconds 1
tap J1FIRE 5
until go_eng 900"
 echo "until fly 900
poke pilot 1
poke godmode ${G:-0}
frames 20
snowreset
tmark nfields
tbusy fly.good present"
 for k in $(seq 1 32); do echo "until tally 260
screen build/t/s${n}_$(printf %02d $k).png
peek curseg 1
peek need 1
peek g_lives 1
peekw g_kills
peekw g_total
peek shield 1"; done
 echo "seconds 1
screen build/t/s${n}_99.png
peek errors 1
peekw g_kills
peekw g_total
tstats
tbusystats
snow"; } > build/t/fly_$n.txt; ../../VZonPC/vzemu.exe build/t/fly_$n.txt > build/t/fly_$n.log 2>&1 ) & done; wait
for n in 1 2 3 4 5 6 7; do echo "== $n: segments $(grep '^curseg' build/t/fly_$n.log | awk '{print $NF}' | uniq -c | awk '{printf "%s x%s  ",$2,$1}')   lives $(grep '^g_lives' build/t/fly_$n.log | awk '{print $NF}' | uniq -c | awk '{printf "%s x%s  ",$2,$1}')"; echo "$(grep -A7 'until tally: reached' build/t/fly_$n.log | grep '^g_\|^until' | head -5 | tr '\n' ' ')"; grep -v "^loaded\|^DOS\|^SD card\|histogram\|^curseg\|^need\|^g_lives\|NOT reached" build/t/fly_$n.log | tail -9 | cut -c1-300; done
