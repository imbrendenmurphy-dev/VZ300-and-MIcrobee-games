# vzemu - headless VZ300 emulator

Build: `gcc -O2 -o vzemu vzemu.c`

    vzemu file.vz [options]
      -f N              run N fields (default 200; 50 fields = 1 s)
      -s 10,50,100      screenshot at end of these fields -> <prefix>_NNNN.ppm (512x192)
      -p prefix         screenshot prefix (default "shot")
      -m                monochrome luminance render
      -w out.wav        write speaker audio (44.1 kHz 16-bit mono)
      -i script         input script: lines "FIELD KEY ..."; held from FIELD until the next line;
                        "FIELD" alone releases all. '#' comments.
                        Keys: A-Z 0-9 SPACE RETURN SHIFT CTRL COMMA PERIOD MINUS SEMI COLON
                        J1UP J1DOWN J1LEFT J1RIGHT J1FIRE J1ARM J2UP J2DOWN J2LEFT J2RIGHT J2FIRE
      -t N              trace the first N instructions
      -b ADDR           report the first time PC = ADDR (hex); can repeat
      -d START:LEN:file dump memory at exit (hex START and LEN); can repeat

The summary at exit shows: fields and T-states, snow (VRAM accesses during lines 94-285:
total, max per field, fields with snow), how many fields had an interrupt accepted, busy
T-states per field (min/avg/max out of 71136), speaker transitions, the first execution
in the ROM area 0000-3FFF (with the RST/IM1 0038 vector), final registers, and a HANG
line if the CPU ends halted with interrupts disabled.

Machine: PAL 3,546,894 Hz, 312 x 228 T per field. The IRQ is held during lines 0-55 and
accepted at most once per field. The latch at 6800 bit 7 reads 0 during field sync.
BennVenn SRAM is at 4000-67FF, banked by OUT (37h). There is no ROM (it reads FFh).
Each display row is captured from VRAM when the beam reaches it, so tearing shows in screenshots.

For this game, always pass the SD card folder: `-S build/sd`. The DOS calls at $5F00/$5F03/$5F09 are
answered from that folder. Port $37 bit 2 (the second 18K at $B800-$FFFF) is modelled. J1ARM and J2ARM are
the second buttons. The game's checks are in `../tests/run.py`.

`VZ_LOGPC=PC:ADDR:LEN` (all hex, environment variable) prints LEN bytes from ADDR each time PC is reached.
`VZ_P37=1` prints every write to port $37.

Debugging aids: `-W lo:hi` logs every write to that address range with the PC and IX. With
`VZ_WTRAIL=pc` set, a write made at that PC also prints the last 8192 executed PCs, each with
its IX value. That trail found `play_song` clobbering IX while the object loop was running.

Interrupts are level-triggered as on the real VZ: INT is held for the 56 lines of field sync,
and an ISR that re-enables interrupts too early is re-entered. `-E` selects the old one-shot
model. The keyboard rows use the real hardware bit order (bit 5 is the first key listed).
