#!/bin/bash
# bash tests/where.sh [table 1-3] : how long each part of a picture's work takes, in a demonstration (tbusy's per cent are of 141,360 T)
T=${1:-1}; i=0
for p in "read_end patches" "patches draw_ball" "draw_ball words" "words colours" "update plan" "plan ask" "ask present" "present GENBLIT" "GENBLIT blit_ret" "blit_ret read_end" "patches present"; do set -- $p; i=$((i+1))
{ cat tests/head.txt; printf 'until PLAYER 6000\nframes 60\ntap Z 8\nframes 90\ntap %s 8\nframes 100\npoke demo 1\nframes 400\ntbusy %s %s\nframes 900\ntbusystats\n' $T $1 $2; } > build/t/w$i.txt
( ../../VZonPC/vzemu.exe build/t/w$i.txt 2>&1 | grep "work per" | sed "s/work per frame (start to end), as % of 2 fields:/$1-$2/" > build/t/w$i.out ) & [ $((i%5)) = 0 ] && wait; done; wait; cat build/t/w?.out build/t/w??.out | awk '{printf "%-22s",$1; for(i=2;i<=6;i++){split($i,a,":"); printf "%s %6d   ",a[1],a[2]*1413.6}; print ""}'
