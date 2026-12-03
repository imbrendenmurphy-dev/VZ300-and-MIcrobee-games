; =====================================================================
;  TWINMODE                                           VIBED BY BPM 2026
;  A MODE(1) picture on the left and MODE(0) lettering on the right of
;  the same scanlines. Engine and tune: OCTOCHROME. Standard VZ300.
;
;  Changing the mode during a line makes the 6847 show the same video RAM
;  row on the next line, at line 0 of its character. So both windows are
;  ONE row, rewritten by the CPU: 8 bytes in each gap between scanlines,
;  all 32 every 4 lines (w_band in build.py). SPACE swaps the modes.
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
            ld bc,512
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
            call m_tick
            call swap
            ld hl,frame
            inc (hl)
            ld a,(hl)
            and 3
            jp nz,keys
; every 4th field the lettering moves up one band (4 lines)
            ld hl,(txt_row)
            inc hl
            ld de,N_TXT
            or a
            sbc hl,de
            jr z,.wrap
            add hl,de
.wrap:      ld (txt_row),hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,lettering+1           ; byte 16 is the fixed edge
            add hl,de
            ld de,bands+36+11           ; the right half of the first picture band
            ld a,N_PIC
.b:         REPT 15
            ldi
            ENDR
            inc hl
            ex de,hl
            ld bc,21
            add hl,bc
            ex de,hl
            dec a
            jp nz,.b
            jp keys

; SPACE held: left = MODE(0), right = MODE(1). Each picture band's left latch value
; sits in the band before it; the right value is always the left one with bit 3 flipped.
swap:
            ld a,(KEYROW)
            cpl
            and $10
            ld hl,swapped
            cp (hl)
            ret z
            ld (hl),a
            ld hl,bands+26
            ld de,36
            ld b,N_PIC
.l:         ld a,(hl)
            xor 8
            ld (hl),a
            add hl,de
            djnz .l
            ret

m_tick:
            ld ix,m_chan1
            call m_ch
            ld ix,m_chan2
            call m_ch
            ld ix,m_chan3
            call m_ch
; the bands make one sample every 912 T, not 456: double steps
            ld hl,(m_chan1+CH_STEP)
            add hl,hl
            ld (w_s1+1),hl
            ld hl,(m_chan2+CH_STEP)
            add hl,hl
            ld (w_s2+1),hl
            ld hl,(m_chan3+CH_STEP)
            add hl,hl
            ld a,(m_chan3+CH_FLAGS)
            rra
            jr nc,.tone
            ld hl,$6D4B                 ; no room for the noise generator: a rough step instead
.tone:      ld (w_s3+1),hl
            ld a,(m_chan1+CH_DUTY)
            ld (w_d1+1),a
            ld a,(m_chan2+CH_DUTY)
            ld (w_d2+1),a
            ld a,(m_chan3+CH_DUTY)
            ld (w_d3+1),a
            jp m_patch
m_mute:     ret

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
txt_row:    ds 2
swapped:    ds 1
vars_end:
            EMIT
