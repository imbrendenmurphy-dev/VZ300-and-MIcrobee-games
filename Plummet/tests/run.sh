#!/bin/bash
# all the tests, a few at a time: bash tests/run.sh    from the project folder; logs in build/t
T=build/t; mkdir -p $T; E=../VZonPC/vzemu.exe
H="sdsave off
sdstrict on
sym build/main.sym
sdspi 13
crash"
L="vz release/PLUMMET.VZ
until film_table 3000
frames 60"
K=J1FIRE,J1LEFT,J1RIGHT,J1RIGHT,J1DOWN,J1DOWN,J1UP,Q,A,M,COMMA,1,2,3,4,5,6,C,S,R,X
M="snowreset
tmark nfields
tbusy play.good present"
Z="tstats
tbusystats
peek errors 1
snow
stack \$7E00 \$7FF0
sdhits"
# a soak in every section, begun there, with random keys
for i in $(seq 0 17); do printf '%s\n' "$H" "sdspc 64" "sd release" "sdlat 6000 500" "joyif split" "$L" "poke scbuf+8 5" "poke pick $((i/3))" "poke skip $((i%3))" "tap J1FIRE 6" "until choose.l 600" "frames 20" "tap J1FIRE 6" "until play.good 600" "$M" "rand 2500 $i $K" "$Z" > $T/soak$i.txt; done
printf '%s\n' "$H" "sdfrag 25" "sd release" "sdlat 12000 900" "fieldt 71364" "$L" "$M" "until play 4000" "frames 2500" "$Z" > $T/slow.txt
printf '%s\n' "$H" "machine vz200" "sd release" "sdlat 6000 500" "fieldt 70650" "$L" "$M" "until play 4000" "frames 2500" "$Z" > $T/vz200.txt
printf '%s\n' "$H" "sdfat 16" "sdspc 32" "sdtype sc" "sdfrag 9" "sd release" "sdlat 6000 500" "$L" "$M" "until play 4000" "frames 2500" "$Z" > $T/fat16.txt
for j in bus noise zeros off; do printf '%s\n' "$H" "joyif $j" "sd release" "sdlat 6000 500" "$L" "frames 30" "down SPACE" "until play.good 300" "up SPACE" "frames 10" "peek demo 1" "peekw px" "peekw py" "down COMMA" "down A" "frames 24" "up COMMA" "up A" "print comma + A: px grows, py does not" "peekw px" "peekw py" > $T/joy_$j.txt; done
printf '%s\n' "$H" "sd release" "sdlat 6000 500" "joyif split" "$L" "down J1FIRE" "until play.good 300" "up J1FIRE" "frames 20" "print C: 5 screen, 4 slope" "peek upnow 1" "tap C 6" "frames 10" "peek upnow 1" "print slope mode: right alone moves x only" "peekw px" "peekw py" "down J1RIGHT" "frames 20" "up J1RIGHT" "peekw px" "peekw py" "tap S 6" "frames 6" "print S: quiet 1" "peek quietly 1" "print R starts again: clock near 3000" "peekw clock" "tap R 6" "until play.good 300" "peekw clock" > $T/keys.txt
# saving: on a copy of the card.  A time, its initials, the table; play on; switch off and start again from that card; and a card that refuses
rm -rf $T/card $T/card2; mkdir -p $T/card $T/card2; cp release/PLUMMET.VZ release/PLUMMET.DAT $T/card; cp release/PLUMMET.VZ release/PLUMMET.DAT $T/card2
N='until play.good 300
up J1FIRE
frames 50
pokehome
until initials.l 900
frames 30
tap J1UP 4
frames 10
tap J1UP 4
frames 10
tap J1FIRE 6
frames 10
tap J1DOWN 4
frames 10
tap J1FIRE 6
frames 10'
N=${N/pokehome/poke over 5}
B="sdstrict on
sym build/main.sym
sdspi 13
crash
sdlat 6000 500
joyif split
sdwbusy 900000"
printf '%s\n' "$B" "sd $T/card" "vz $T/card/PLUMMET.VZ" "until film_table 3000" "frames 60" "poke skip 2" "down J1FIRE" "$N" "screen $T/save1.png 1" "sdwrites" "tap J1FIRE 6" "until pipe 200" "frames 260" "until play.good 200" "print course 2 (1), reached (1)" "peek course 1" "peek scbuf+8 1" "screen $T/save2.png 1" "print written: only the DAT's unit 35" "sdwrites" "peek scbuf 34" "print play on" "snowreset" "tmark nfields" "frames 300" "tstats" "peek errors 1" "sdhits" "snow" > $T/save.txt
printf '%s\n' "$B" "sd $T/card" "vz $T/card/PLUMMET.VZ" "until film_table 3000" "frames 60" "frames 20" "screen $T/save3.png 1" "print after switching off: the same table, and a choice of courses" "peek scbuf 34" "tap J1FIRE 6" "until choose.l 600" "frames 20" "tap J1RIGHT 4" "frames 40" "peek pick 1" "screen $T/save4.png 1" > $T/again.txt
printf '%s\n' "$B" "sd $T/card2" "vz $T/card2/PLUMMET.VZ" "until film_table 3000" "frames 60" "poke skip 2" "down J1FIRE" "$N" "sdwfail 1" "tap J1FIRE 6" "until pipe 400" "print the card refused it: the game goes on" "until play.good 400" "frames 200" "peek errors 1" "sdhits" > $T/refused.txt
A="$(seq -f soak%g 0 17 | tr '\n' ' ') slow vz200 fat16 joy_bus joy_noise joy_zeros joy_off keys save refused"
echo $A | tr ' ' '\n' | xargs -P 6 -I{} sh -c "$E $T/{}.txt > $T/{}.log 2>&1; echo \$? > $T/{}.rc"
$E $T/again.txt > $T/again.log 2>&1; echo $? > $T/again.rc; rm -rf $T/card $T/card2      # (after "save": the same card)
for t in $A again; do echo "== $t (exit $(cat $T/$t.rc))"; grep -vE "^loaded|^DOS|^SD card|^until|^   *[0-9]+ @|histogram" $T/$t.log | cut -c1-170 | head -24; done
