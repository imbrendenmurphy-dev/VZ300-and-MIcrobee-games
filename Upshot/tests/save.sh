#!/bin/bash
# bash tests/save.sh : a score and the sound's output kept over switching off, on a copy of the release; and a card that will not write
D=build/sdcopy; mkdir -p $D; cp release/UPSHOT.VZ release/UPSHOT.DAT $D/; E=../../VZonPC/vzemu.exe
H="$(grep -v '^sd release\|^sdsave\|^vz ' tests/head.txt)"
S="until PLAYER 6000
frames 60"
G="tap Z 8
frames 90
tap 1 8
frames 100
down SPACE
frames 60
up SPACE
frames 60
poke digits 2
poke digits+1 4
poke balls 1
poke saver 0
poke px+1 9
poke py 0
poke py+1 1
poke vy 0
poke vy+1 240
frames 300
tap J1FIRE 8
frames 30
tap J1FIRE 8
frames 30
tap J1FIRE 8
frames 200
peek BOOK 9
peek errors 1"
printf "%s\n" "$H" "sd $D" "sdsave on" "vz $D/UPSHOT.VZ" "$S" "tap T 8" "frames 120" "tap J1RIGHT 8" "frames 60" "tap J1FIRE 8" "frames 120" "$G" > build/t/save1.txt
printf '%s\n' "$H" "sd $D" "sdsave off" "vz $D/UPSHOT.VZ" "$S" "peek outp 1" "peek BOOK 9" > build/t/save2.txt
printf '%s\n' "$H" "sd release" "sdsave off" "sdwfail 1" "vz release/UPSHOT.VZ" "$S" "$G" "frames 400" "peek state 1" "screen build/v/wfail.png 1" > build/t/save3.txt
$E build/t/save3.txt > build/t/save3.log 2>&1 & $E build/t/save1.txt > build/t/save1.log 2>&1; $E build/t/save2.txt > build/t/save2.log 2>&1; wait
for k in 1 2 3; do echo "save$k: $(grep -E '^(BOOK|outp|errors|state|.*CRASH|.*wrote|.*ignored)|unknown' build/t/save$k.log | tr '\n' '|')"; done
echo "after: bytes changed on the card: $(cmp -l release/UPSHOT.DAT $D/UPSHOT.DAT | wc -l)"
