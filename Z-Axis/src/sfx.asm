; =====================================================================
;  sfx.asm - effects and tunes (all original)
;  effects: period, change a frame, frames (+$80 = noise); 0,0,0 ends
;  tunes: period (0 = rest), frames; frames 0 = the end
;  A period counts the wait loop's turns: about 29800 / period Hz.
; =====================================================================
sfx_laser:  db 11,3,5, 0,0,0
sfx_shell:  db 40,6,3, 0,0,0
sfx_boom:   db 50,12,$80+8, 0,0,0
sfx_bigboom: db 30,6,$80+16, 120,4,$80+16, 0,0,0
sfx_fuel:   db 70,$F8,6, 30,$FD,6, 0,0,0
sfx_low:    db 22,0,2, 0,0,0
sfx_alarm:  db 28,0,4, 42,0,4, 28,0,4, 42,0,4, 28,0,4, 42,0,4, 0,0,0
sfx_launch: db 90,$FC,12, 0,0,0
sfx_ping:   db 14,2,3, 0,0,0
sfx_life:   db 57,0,3, 45,0,3, 38,0,3, 28,0,8, 0,0,0

; notes (29800 / Hz)
N_E4        equ 90
N_F4        equ 85
N_G4        equ 76
N_A4        equ 68
N_B4        equ 60
N_C5        equ 57
N_D5        equ 51
N_E5        equ 45
N_F5        equ 43
N_G5        equ 38
N_A5        equ 34
N_B5        equ 30
N_C6        equ 28

tune_title:
            db N_A4,4, N_E5,4, N_A5,4, N_E5,4, N_G5,4, N_F5,4, N_E5,4, N_D5,4
            db N_C5,4, N_E5,4, N_A5,6, 0,2, N_G5,4, N_E5,4, N_D5,8
            db N_F4,4, N_C5,4, N_F5,4, N_C5,4, N_E5,4, N_D5,4, N_C5,4, N_B4,4
            db N_A4,4, N_C5,4, N_E5,4, N_A5,4, N_G5,8, N_E5,8
            db N_D5,4, N_F5,4, N_A5,4, N_F5,4, N_C6,6, 0,2, N_B5,4, N_A5,4
            db N_G5,4, N_E5,4, N_C5,4, N_E5,4, N_D5,8, N_B4,8
            db N_A4,4, N_C5,4, N_E5,4, N_G5,4, N_A5,4, N_G5,4, N_E5,4, N_C5,4
            db N_A4,12, 0,4
            db 0,0
tune_over:
            db N_A5,6, N_E5,6, N_C5,6, N_A4,6, N_G4,6, N_E4,16, 0,0
