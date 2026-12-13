; =====================================================================
;  hud.asm - the status line (rows 0-4): score, lives, treasures, time
; =====================================================================
HUD_SCORE   equ 1
HUD_HEARTS  equ 8
HUD_LIVES   equ 12
HUD_TREAS   equ 18
HUD_TIME    equ 26

draw_hud:
            ld a,C_GREEN
            ld c,0
            ld b,6
            call fill_rows
            call hud_score
            call hud_lives
            call hud_treas
            jp hud_time

hud_colours:
            ld a,C_YELLOW
            ld (txt_fg),a
            xor a
            ld (txt_bg),a
            ret

hud_score:
            call hud_colours
            ld hl,score
            ld de,numbuf
            ld b,3
            call bcd_str
            ld hl,numbuf
            ld b,HUD_SCORE
            ld c,0
            jp draw_text

; the hearts you have, and a dot for each one lost
hud_hearts:
            ld a,C_RED
            ld (txt_fg),a
            xor a
            ld (txt_bg),a
            ld hl,numbuf
            ld a,(hearts)
            ld c,a
            ld a,(hearts_max)
            ld b,a
.h:         ld (hl),'&'
            ld a,c
            or a
            jr z,.lost
            dec c
            jr .n
.lost:      ld (hl),'$'
.n:         inc hl
            djnz .h
            ld (hl),0
            ld hl,numbuf
            ld b,HUD_HEARTS
            ld c,0
            jp draw_text

hud_lives:
            call hud_hearts
            ld a,C_YELLOW
            ld (txt_fg),a
            xor a
            ld (txt_bg),a
            ld hl,numbuf
            ld a,(lives)
            dec a                   ; the ones in reserve
            ld b,5
.l:         ld (hl),' '
            or a
            jr z,.s
            jp m,.s
            ld (hl),'#'
            dec a
.s:         inc hl
            djnz .l
            ld (hl),0
            ld hl,numbuf
            ld b,HUD_LIVES
            ld c,0
            jp draw_text

hud_treas:
            ld a,C_YELLOW
            ld (txt_fg),a
            xor a
            ld (txt_bg),a
            ld a,(treas_n)
            call bin_bcd
            ld hl,numbuf
            ld (hl),'%'
            inc hl
            call bcd2
            ld (hl),'/'
            inc hl
            ld a,N_TREASURE
            call bin_bcd
            call bcd2
            ld (hl),0
            ld hl,numbuf
            ld b,HUD_TREAS
            ld c,0
            jp draw_text

hud_time:
            call hud_colours
            ld a,(time_m)
            cp 2
            jr nc,.c
            ld a,(time_f)
            cp 25
            jr c,.c
            ld a,C_RED              ; the last two minutes flash red
            ld (txt_fg),a
.c:         ld hl,numbuf
            ld a,(time_m)
            call bin_bcd
            call bcd2
            ld (hl),':'
            inc hl
            ld a,(time_s)
            call bin_bcd
            call bcd2
            ld (hl),0
            ld hl,numbuf
            ld b,HUD_TIME
            ld c,0
            jp draw_text

; bcd_str: HL = BCD bytes (B of them), DE = out -> digits, 0 ended
bcd_str:
.l:         ld a,(hl)
            rrca
            rrca
            rrca
            rrca
            and 15
            add a,'0'
            ld (de),a
            inc de
            ld a,(hl)
            and 15
            add a,'0'
            ld (de),a
            inc de
            inc hl
            djnz .l
            xor a
            ld (de),a
            ret

; bin_bcd: A (0-99) -> A as BCD
bin_bcd:
            ld b,0
.l:         cp 10
            jr c,.d
            sub 10
            inc b
            jr .l
.d:         ld c,a
            ld a,b
            rlca
            rlca
            rlca
            rlca
            or c
            ret

; bcd2: A = BCD -> two digits at (HL)
bcd2:
            ld b,a
            rrca
            rrca
            rrca
            rrca
            and 15
            add a,'0'
            ld (hl),a
            inc hl
            ld a,b
            and 15
            add a,'0'
            ld (hl),a
            inc hl
            ret

numbuf:     ds 12

; add_score: A = hundreds (BCD).  Extra man every 20000.
add_score:
            ld hl,score+1
            add a,(hl)
            daa
            ld (hl),a
            dec hl
            ld a,(hl)
            adc a,0
            daa
            ld (hl),a
            ; extra life?
            ld a,(next_life)
            ld b,a
            ld a,(score)
            cp b
            jr c,.nl
            ld a,(next_life)
            add a,2
            daa
            ld (next_life),a
            ld a,(lives)
            cp 6
            jr nc,.nl
            inc a
            ld (lives),a
            ld hl,sfx_life
            ld a,10
            call play_sfx
.nl:        ld a,1
            ld (hud_dirty),a
            ret

; sub_score: A = hundreds (BCD), not below zero
sub_score:
            ld b,a
            ld hl,score+1
            ld a,(hl)
            sub b
            daa
            ld (hl),a
            dec hl
            ld a,(hl)
            sbc a,0
            daa
            ld (hl),a
            jr nc,.ok
            xor a
            ld (score),a
            ld (score+1),a
            ld (score+2),a
.ok:        ld a,1
            ld (hud_dirty),a
            ret

; tick_time: a second every 50 frames
tick_time:
            ld hl,time_f
            inc (hl)
            ld a,(hl)
            cp 25
            jr z,.half
            cp 50
            ret c
            ld (hl),0
            ld a,(time_s)
            or a
            jr nz,.s
            ld a,(time_m)
            or a
            jr z,.out
            dec a
            ld (time_m),a
            ld a,60
.s:         dec a
            ld (time_s),a
            jr nz,.nh
            ld a,(time_m)           ; 3 minutes left, and 1: hurry!
            cp 3
            jr z,.hu
            cp 1
            jr nz,.nh
.hu:        ld hl,mus_hurry
            xor a
            call play_tune
.nh:        ld a,(time_m)
            or a
            jr nz,.d
            ld a,(time_s)
            or a
            jr nz,.d
.out:       ld a,1
            ld (game_over),a
            ld (time_up),a
.d:         jp hud_time
.half:      ld a,(time_m)
            cp 2
            ret nc
            jp hud_time
time_up:    db 0
