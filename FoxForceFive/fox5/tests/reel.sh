# 12 seconds of each stage, flown by the demo pilot, for tools/video.py.   bash tests/reel.sh
mkdir -p build/t; n=0
for w in 1500 1500 2300 1700 2000 1300 700; do n=$((n+1)); ( { echo "sdsave off
sdstrict on
sdstrict on
sd release
sym build/main.sym
sdlat 6000 500
sdspi 13
joyif split
sdspc 64
vz release/FOX5.VZ
until go_film 3000
poke scbuf+8 7
seconds 2
tap J1FIRE 6
until m_new.key 900
frames 9"; for k in $(seq 2 $n); do echo "tap J1RIGHT 5
frames 9"; done; echo "tap J1FIRE 5
seconds 12
poke pilot 1
frames $w
video build/t/reel$n.vid
wav build/t/reel$n.wav
frames 600
wavend
videoend
peek g_stage 1
peek errors 1"; } > build/t/reel$n.txt; ../../VZonPC/vzemu.exe build/t/reel$n.txt > build/t/reel$n.log 2>&1 ) & done; wait
grep "g_stage\|errors\|not\|NOT" build/t/reel?.log
