; =====================================================================
;  MODEMIX                                            VIBED BY BPM 2026
;  Text, semigraphics and 128x64 graphics split every way on one screen.
;  Engine and tune: OCTOCHROME (see octo/README.md). Standard VZ300.
;
;  Flipping the MODE (latch bit 3) during a line makes the 6847 show the
;  same row again on the next line. So a side-by-side strip is one video
;  RAM row repeated; 3 lines with no flip let it step to the next row.
;  Flipping only the colour set (bit 4) has no such effect.
; =====================================================================
LATCH       equ $6800
FSREAD      equ $6FFF
KEYROW      equ $68EF
VRAM        equ $7000
IM2TAB      equ $B500
IM2VEC      equ $B6B6
STACK       equ $B500
X_DEFAULT   equ 14                      ; fine phase, keys , and . change it

            org $8000
start:
            di
            ld sp,STACK
            ld hl,vars_start
            ld de,vars_start+1
            ld bc,vars_end-vars_start-1
            ld (hl),0
            ldir
            ld hl,screen_img
            ld de,VRAM
            ld bc,2048
            ldir
            ld hl,IM2TAB
            ld de,IM2TAB+1
            ld bc,256
            ld (hl),HIGH(IM2VEC)
            ldir
            ld a,$C3
            ld (IM2VEC),a
            ld hl,irq
            ld (IM2VEC+1),hl
            ld a,HIGH(IM2TAB)
            ld i,a
            im 2
            call m_start
            ld hl,1
            ld (m_ph3),hl
            ld a,X_DEFAULT
            ld (phase),a
            call set_phase
            ld a,1                      ; the window units are built with the end write in slot 1
            ld (sl_gwin+1),a
            ld (sl_mwin+1),a
            ld hl,$8080                 ; the copy units take 4 bytes more than the 3 rows
            ld (shadow+96),hl
            ld (shadow+98),hl
            call work
            ei
            halt

irq:                                    ; 10 (JP) + 111 T, the same as OCTOCHROME: the fine sync counts on it
            ld sp,ktab                  ; 10
            ld ix,(m_ph1)               ; 20
            ld iy,(m_ph2)               ; 20
            exx                         ; 4
            ld hl,(m_ph3)               ; 16
            ld e,$1D                    ; 7
            exx                         ; 4
            ld hl,LATCH                 ; 10
            ld bc,$0101                 ; 10
            ret                         ; 10

kend:
            ld a,$11                    ; the rest is orange text
            ld (hl),a
            ld (m_ph1),ix
            ld (m_ph2),iy
            exx
            ld (m_ph3),hl
            exx
            ld sp,STACK
            call work
            ei
            halt

; ---------------------------------------------------------------------
work:
            ld hl,frame
            inc (hl)
            call m_tick
            ld c,0                      ; text split: 0-16
            ld b,2
            call wave
            ld hl,u_text_ra
            ld de,sl_text
            call set_split
            ld c,64                     ; graphics | semigraphics
            ld b,1
            call wave
            ld hl,u_mix1_ra
            ld de,sl_mix1
            call set_split
            ld c,192                    ; semigraphics | graphics, the other way
            ld b,1
            call wave
            ld hl,u_mix2_ra
            ld de,sl_mix2
            call set_split
; the windows: start 0-7, end = start + 7
            ld c,0
            ld b,3
            call wave
            srl a
            cp 8
            jr c,.w1
            ld a,7
.w1:        ld hl,u_gwin_ra
            ld de,sl_gwin
            call set_window
            ld c,128
            ld b,2
            call wave
            srl a
            cp 8
            jr c,.w2
            ld a,7
.w2:        ld hl,u_mwin_ra
            ld de,sl_mwin
            call set_window
; the strips' rows, built in the shadow (the copy units show them next field)
            ld a,(sl_mix1)              ; row 1: graphics up to byte 11 + slot, then semigraphics
            add a,11
            ld c,a
            ld de,shadow
            call g_run
            ld a,(sl_mix1)
            ld c,a
            ld a,21
            sub c
            ld c,a
            call s_run
            ld a,(sl_mix2)              ; row 2: the other way round
            add a,11
            ld c,a
            call s_run
            ld a,(sl_mix2)
            ld c,a
            ld a,21
            sub c
            ld c,a
            call g_run
            ld a,(sl_mwin)              ; row 3: graphics, semigraphics window, graphics
            add a,12
            ld c,a
            call g_run
            ld a,(sl_mwin+1)            ; window bytes = end - start + 1
            ld hl,sl_mwin
            sub (hl)
            inc a
            ld c,a
            call s_run
            ld a,(sl_mwin+1)
            ld c,a
            ld a,19
            sub c
            ld c,a
            call g_run
            jp keys

; wave: A = 8 + 8 sin(frame * B + C), 0-15
wave:
            ld a,(frame)
            ld l,a
            ld a,c
.m:         add a,l
            djnz .m
            ld l,a
            ld h,HIGH(sintab)
            ld a,(hl)
            sra a
            sra a
            sra a
            sra a
            add a,8
            ret

; g_run / s_run: C bytes of moving bars to DE (they move opposite ways)
g_run:
            ld a,(frame)
            rrca
            rrca
            and 7
            ld hl,gbars
            jr run
s_run:
            ld a,(frame)
            rrca
            rrca
            rrca
            cpl
            and 31
            ld hl,sbars
run:
            add a,l
            ld l,a
            jr nc,.n
            inc h
.n:         ld b,0
            ldir
            ret

m_tick:
            ld ix,m_chan1
            call m_ch
            ld ix,m_chan2
            call m_ch
            ld ix,m_chan3
            call m_ch
            jp m_patch
m_mute:     ret

; set_split: HL = region A, DE = slot variable, A = new slot
RB_OFF      equ u_plain_rb-u_plain_ra
set_split:
            ld c,a
            ld a,(de)
            ld b,a
            ld a,c
            ld (de),a
            push bc
            ld c,b
            ld b,0
            push hl
            add hl,bc
            ld (hl),0
            ld bc,RB_OFF
            add hl,bc
            ld (hl),0
            pop hl
            pop bc
            ld b,0
            add hl,bc
            ld (hl),$71
            ld bc,RB_OFF
            add hl,bc
            ld (hl),$71
            ret

; set_window: HL = region A, DE = its two slot variables, A = start slot (end = start + 7)
RBW_OFF     equ u_gwin_rb-u_gwin_ra
WIN_W       equ 7
set_window:
            ld (win_new),a
            push de
            push hl
            ld a,(de)                   ; both old writes back to NOP
            ld c,a
            inc de
            ld a,(de)
            ld b,a
            ld e,c
            ld c,0
            call .put
            pop hl
            push hl
            ld e,b
            call .put
            pop hl
            pop de
            ld a,(win_new)
            ld (de),a
            ld c,a
            inc de
            add a,WIN_W
            ld (de),a
            ld b,a
            push hl
            ld e,c
            ld c,$71                    ; LD (HL),C
            call .put
            pop hl
            ld e,b
            ld c,$70                    ; LD (HL),B
.put:       ld d,0                      ; C into slot E of both lines
            add hl,de
            ld (hl),c
            ld de,RBW_OFF
            add hl,de
            ld (hl),c
            ret

keys:                                   ; , and . = fine phase
            ld a,(KEYROW)
            cpl
            and $0C
            ld hl,key_prev
            ld b,(hl)
            ld (hl),a
            ld c,a
            ld a,b
            cpl
            and c
            ret z
            ld b,a
            ld a,(phase)
            bit 3,b
            jr z,.n1
            dec a
.n1:        bit 2,b
            jr z,.n2
            inc a
.n2:        and 15
            ld (phase),a
set_phase:
            ld a,(phase)
            add a,a
            ld e,a
            ld d,0
            ld hl,pre_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (fs_prep),hl
            ld a,(phase)
            cpl
            and 15
            add a,a
            ld e,a
            ld hl,post_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (fs_postp),hl
            ret

pre_tab:    dw fs_pre_0,fs_pre_1,fs_pre_2,fs_pre_3,fs_pre_4,fs_pre_5,fs_pre_6,fs_pre_7
            dw fs_pre_8,fs_pre_9,fs_pre_10,fs_pre_11,fs_pre_12,fs_pre_13,fs_pre_14,fs_pre_15
post_tab:   dw fs_post_0,fs_post_1,fs_post_2,fs_post_3,fs_post_4,fs_post_5,fs_post_6,fs_post_7
            dw fs_post_8,fs_post_9,fs_post_10,fs_post_11,fs_post_12,fs_post_13,fs_post_14,fs_post_15

            include "../octo/msys.asm"
            include "gen/kernel.inc"
            include "gen/data.inc"
            include "gen/song.inc"

            NOEMIT
vars_start:
m_chan1:    ds CH_SIZE
m_chan2:    ds CH_SIZE
m_chan3:    ds CH_SIZE
m_ph1:      ds 2
m_ph2:      ds 2
m_ph3:      ds 2
frame:      ds 1
phase:      ds 1
fs_prep:    ds 2
fs_postp:   ds 2
key_prev:   ds 1
win_new:    ds 1
sl_text:    ds 1
sl_mix1:    ds 1
sl_mix2:    ds 1
sl_gwin:    ds 2
sl_mwin:    ds 2
shadow:     ds 100
vars_end:
            EMIT
