; TORWAKE: the Heart.  At every beat what was open shuts, and what was shut opens.  The Clot leaps on the beat, and lies flat after it
            include "../build/const.inc"
            include "../build/main.equ"
            org OVL
            jp first
            jp last
            jp ddraw
            jp d_use
            jp strike
            jp d_solid
            jp d_glass
            jp d_look
            jp d_sight
            include "../build/heart_head.inc"
;  a beat is 44 pictures
first:      call d_first
            ld hl,beat
            inc (hl)
            ld a,(hl)
            cp 36                   ; lub, and dub
            jr z,.lub
            cp 44
            ret c
            ld (hl),0
            ld a,(dphase)
            xor 1
            ld (dphase),a
            ld a,2
            ld (shake),a
.lub:       ld a,(bon)
            or a
            ld a,8
            jp sfx
ddraw:      call d_draw
            ld a,(bon)
            or a
            ret z
            ld hl,A_CLOT
            ld a,(bst)
            or a
            jr z,.d
            ld hl,A_CLOT+2
            cp 2
            jr z,.d
            ld hl,A_SHADOW          ; in the air
            ld bc,(bossx)
            ld de,(bossy)
            call draw
            ld hl,(bossy)
            push hl
            ld de,-14
            add hl,de
            ld (bossy),hl
            ld hl,A_CLOT
            call b_draw
            pop hl
            ld (bossy),hl
            ret
.d:         jp b_draw
strike:     ld a,(bon)
            or a
            ret z
            call b_struck
            ret nc
            ld a,(bst)
            cp 2
            jp nz,b_no
            jp b_hurt
; bst: 0 it waits for the beat   1 it is in the air   2 flat
last:       call b_on
            ret nc
            ld a,(bst)
            or a
            jr z,.wait
            dec a
            jr z,.air
            ld a,(beat)
            cp 32
            ret c
            xor a
            ld (bst),a
            ret
.wait:      ld bc,15*256+11
            call b_touch
            ld a,(beat)
            or a
            ret nz
            call b_aim
            ld a,1
            ld (bst),a
            ret
.air:       call b_step
            call b_step
            ld a,(beat)
            cp 13
            ret c
            ld a,2
            ld (bst),a
            ld a,6
            ld (shake),a
            ld a,11
            call sfx
            ld bc,18*256+12
            jp b_touch
beat:       db 1
            include "../build/heart.inc"
            include "dung_in.asm"
phase:      dw phase
ovend:
