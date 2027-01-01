#!/bin/bash
# odd machines and random play, side by side: bash tests/run.sh    logs in build/t/run_*.log
T=build/t; mkdir -p $T; rm -f $T/run_*; EX=../VZonPC/vzemu.exe
H="sdsave off
sdstrict on
sym build/main.sym
sdspi 13
crash \$7800"
L="vz release/TORWAKE.VZ
until OV_TITLE 3000
poke muson 0
frames 60
tap SPACE 8
frames 60
tap SPACE 8
frames 60
tap SPACE 8
frames 60
tap SPACE 8
frames 30
poke muson 1"
G="poke quest 6
poke got 15
poke opened+20 1
poke opened+21 1
poke opened+22 1
poke planted 255
poke seen 15
poke lvl 3
snowreset
tmark nfields
tbusy play.frame present"
Z="tstats
tbusystats
peek errors 1
peek misses 1
snow
stack \$7EE2 \$7FF0
sdhits"
K=J1FIRE,J1LEFT,J1RIGHT,J1UP,J1DOWN,J1LEFT,J1RIGHT,J1UP,J1DOWN,W,RETURN
at() { printf 'poke hx %d\npoke hx+1 %d\npoke hy %d\npoke hy+1 %d\n' $(($1&255)) $(($1>>8)) $(($2&255)) $(($2>>8)); }
n=0; for p in "210 694" "330 384" "1560 412" "762 560" "934 188" "1240 866"; do n=$((n+1)); printf '%s\n' "$H" "sdspc 64" "sd release" "sdlat 6000 500" "joyif split" "$L" "$G" "$(at $p)" "down Q" "frames 24" "up Q" "rand 7000 $n $K" "$Z" > $T/run_soak$n.txt; done
# the later ages (the glass once, or three times), and inside the giant
for p in "11 1 1592 660" "12 3 1500 760" "13 3 300 720" "14 1 760 760"; do set -- $p; { printf '%s\n' "$H" "sdspc 64" "sd release" "sdlat 6000 500" "joyif split" "$L" "${G/quest 6/quest 7}" "poke ages 3" "poke lifemax 8" "poke hlife 8" "$(at $3 $4)" "frames 40"; for k in $(seq $2); do printf 'tap RETURN 8\nframes 60\n'; done; printf '%s\n' "peek age" "rand 6000 $1 $K" "$Z"; } > $T/run_later$1.txt; done
# the dark caves of the later ages, by their doors
for p in "31 1 134 186" "32 3 800 766" "33 3 934 198"; do set -- $p; { printf '%s\n' "$H" "sdspc 64" "sd release" "sdlat 6000 500" "joyif split" "$L" "${G/quest 6/quest 7}" "poke ages 3" "poke lifemax 8" "poke hlife 8" "frames 40"; for k in $(seq $2); do printf 'tap RETURN 8\nframes 60\n'; done; printf '%s\n' "$(at $3 $4)" "frames 60" "down Q" "frames 60" "up Q" "peek inside" "peek dark" "rand 5000 $1 $K" "$Z"; } > $T/run_dark$1.txt; done
for d in 1 2 3 4 5; do printf '%s\n' "$H" "sdspc 64" "sd release" "sdlat 6000 500" "joyif split" "$L" "${G/quest 6/quest 7}" "poke lifemax 8" "poke hlife 8" "poke goto $d" "frames 60" "rand 4000 $((d+20)) $K" "peek dung" "$Z" > $T/run_dung$d.txt; done
printf '%s\n' "$H" "sdspc 64" "sdfrag 8" "sd release" "sdlat 12000 900" "fieldt 71364" "$L" "$G" "rand 5000 9 $K" "$Z" > $T/run_slow.txt
printf '%s\n' "$H" "machine vz200" "sd release" "sdlat 6000 500" "fieldt 70650" "$L" "$G" "rand 5000 10 $K" "$Z" > $T/run_vz200.txt
printf '%s\n' "$H" "sdfat 16" "sdspc 32" "sdtype sc" "sdfrag 16" "sd release" "sdlat 6000 500" "$L" "$G" "rand 4000 11 $K" "$Z" > $T/run_fat16.txt
printf '%s\n' "$H" "sdspc 64" "sd release" "sdlat 6000 500" "vz release/TORWAKE.VZ" "until OV_TITLE 3000" "poke fret 1" "frames 20" "snowreset" "tmark nfields" "shots $T/run_tour 12 70" "$Z" > $T/run_tour.txt
for j in bus noise zeros off; do printf '%s\n' "$H" "joyif $j" "sd release" "sdlat 6000 500" "$L" "print keys must walk: hx, hy change" "peek hx 1" "peek hy 1" "down COMMA" "frames 20" "up COMMA" "down A" "frames 20" "up A" "peek hx 1" "peek hy 1" "frames 100" "peek hx 1" > $T/run_joy_$j.txt; done
ls $T/run_*.txt | xargs -P 6 -I{} sh -c 'f={}; '$EX' $f > ${f%.txt}.log 2>&1; echo "exit $?" >> ${f%.txt}.log'
for f in $T/run_*.log; do echo "== $(basename $f .log)"; grep -vE "^loaded|^DOS|^SD card|^until|histogram|^   *[0-9]+ @|3\+ fields" $f | cut -c1-170; done
