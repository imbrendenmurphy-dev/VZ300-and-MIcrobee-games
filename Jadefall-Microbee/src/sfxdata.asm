; =====================================================================
;  sfxdata.asm - instruments and sound effects
;  instrument: start duty, decay a tick, minimum duty, flags (bit0 noise)
; =====================================================================
instruments:
            db 44,1,14,0        ; 0 lead
            db 64,2,20,0        ; 1 bass
            db 30,1,10,0        ; 2 soft pad
            db 96,18,0,1        ; 3 snare (noise)
            db 56,7,0,0         ; 4 staccato
            db 60,1,34,0        ; 5 organ
            db 72,5,4,0         ; 6 bell
            db 110,14,0,0       ; 7 kick
            db 70,14,0,1        ; 8 hat (noise)
            db 40,0,40,0        ; 9 flat beep
            db 80,3,22,0        ; 10 brass
            db 24,0,24,0        ; 11 thin drone
            db 90,6,0,1         ; 12 noise burst
            db 120,2,30,1       ; 13 rumble (noise, long)
            db 36,4,0,0         ; 14 pluck
            db 20,1,6,0         ; 15 whisper

; effects: (instrument) (slide) (length) note ... $FF
sfx_jump:   db $8E, $90, 90,0, $64, 40, $FF
sfx_land:   db $8C, $61, 8, $FF
sfx_splash: db $8D, $90, $00,$FF, $67, 30, $FF
sfx_die:    db $8A, $90, $C0,$FF, $70, 36, $FF
sfx_step:   db $88, $60, 50, $FF
sfx_grab:   db $8E, $61, 44, 51, $FF
sfx_pickup: db $86, $62, 49, 53, 56, $63, 61, $FF
sfx_drip:   db $8E, $90, 0,4, $60, 70, $FF

sfx_hiss:   db $8C, $90, 0,0, $65, 80, $FF
sfx_snap:   db $8C, $61, 30, 26, $FF
sfx_bat:    db $8E, $90, 60,0, $63, 70, 74, 70, $FF
sfx_throw:  db $8E, $90, $A0,$FF, $64, 55, $FF
sfx_chirp:  db $8E, $90, $C8,0, $61, 72, 76, 72, 79, $FF
sfx_clunk:  db $87, $61, 20, 15, $FF
sfx_rumble: db $8D, $70, 10, $FF
sfx_crack:  db $8C, $60, 60, 50, 64, $FF

sfx_creak:  db $8F, $90, $F0,$FF, $64, 30, $FF
sfx_amb0:   db $8E, $90, $B0,0, $61, 76, 79, 76, 81, $62, 0, $61, 78, 81, $FF
sfx_amb1:   db $8F, $90, $F8,$FF, $70, 22, $FF
sfx_amb2:   db $8D, $90, $FC,$FF, $6C, 8, $FF
amb_tab:    dw sfx_amb0, sfx_amb1, sfx_amb2, sfx_amb1
