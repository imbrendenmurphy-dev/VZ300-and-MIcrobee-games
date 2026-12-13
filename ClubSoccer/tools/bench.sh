# tools/bench.sh [extra script line], run in build/: ten seeded 1P matches with random input, % of frames at 2 fields
B=$(grep ' blit$' soccer.vzsym|cut -d' ' -f1); E=$(grep ' draw_hud$' soccer.vzsym|cut -d' ' -f1)
for r in "\$34 \$12" "\$EF \$BE" "\$5A \$5A" "\$0F \$0F" "\$77 \$77" "\$11 \$22" "\$9A \$3C" "\$C3 \$01" "\$66 \$D2" "\$2B \$8E"; do
printf "sym soccer.vzsym\nsd .\nspok \$$B \$$E\nvz SOCCER.VZ\nframes 137\ntap SPACE 4\nframes 60\ntap SPACE 4\nframes 30\npoke rng $r\n$1\ntmark frame_no\nrand 12000 7 Q,A,O,P,SPACE\ntstats\n" > bn5.txt
"${VZEMU:-$HOME/Documents/VZonPC/vzemu.exe}" bn5.txt 2>&1 | grep fields | sed 's/.* 2:\([0-9.]*\)%.*/\1/'
done | tr '\n' ' '; echo; rm -f bn5.txt
