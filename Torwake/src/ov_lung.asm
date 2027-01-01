; TORWAKE: the Lung.  It breathes: in, a rest, out, a rest.  Its breath carries us over what has no floor.  The Cough comes down only while the air is still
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
            include "../build/lung_head.inc"
;  the breath: 0-87 in, 88-127 still, 128-215 out, 216-255 still
first:      call d_first
            ld hl,breath
            inc (hl)
            ld a,(hl)
            and 127
            jr nz,.nb
            ld a,10
            call sfx
.nb:        ld a,(hl)
            and 127
            cp 88
            ld a,0
            jr nc,.set
            inc a
            bit 7,(hl)
            jr z,.set
            ld a,255
.set:       ld (wind),a
            call overpit
            jr c,.over
            ld hl,(hx)              ; somewhere safe
            ld (safex),hl
            ld hl,(hy)
            ld (safey),hl
            ld a,(blink)            ; on the floor it only tugs
            and 1
            ret nz
            jr .push
.over:      ld a,(wind)
            or a
            jr z,.fall
            call .push
.push:      ld a,(wind)
            or a
            ret z
            ld bc,(hx)
            inc bc
            inc a
            jr nz,.p
            dec bc
            dec bc
.p:         ld de,(hy)
            push bc
            call blocked
            pop bc
            ret c
            ld (hx),bc
            ret
.fall:      ld hl,(safex)
            ld (hx),hl
            ld hl,(safey)
            ld (hy),hl              ; (just hurt: put back, but not hurt again, or a key held down takes every heart at once)
            ld a,(hdir)
            xor 1
            call hurt
            xor a                   ; (not thrown as well)
            ld (hknock),a
            ret
; C = there is no floor under us
overpit:    ld hl,PITS
            ld b,NPITS
.l:         push bc
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            push hl
            ld hl,(hx)
            or a
            sbc hl,de
            jr c,.no
            ld hl,(hx)
            or a
            sbc hl,bc
            jr nc,.no
            pop hl
            ld a,(hy)
            cp (hl)
            jr c,.n
            inc hl
            cp (hl)
            dec hl
            jr nc,.n
            pop bc
            scf
            ret
.no:        pop hl
.n:         inc hl
            inc hl
            pop bc
            djnz .l
            or a
            ret
ddraw:      call d_draw
            ld a,(bon)
            or a
            jr z,.w
            ld hl,A_COUGH
            ld a,(bst)
            or a
            jr nz,.d
            ld a,(blink)
            and 2
            jr z,.d0
            ld hl,A_COUGH+2
            jr .d0
.d:         ld hl,A_COUGH+4
.d0:        call b_draw
.w:         ld a,(wind)             ; the breath to be seen
            or a
            ret z
            ld b,3
.s:         push bc
            ld a,b
            add a,a
            add a,a
            add a,a
            add a,b
            add a,a
            add a,a
            add a,a                 ; b x 72
            ld c,a
            ld a,(blink)
            add a,a
            add a,a
            ld d,a
            ld a,(wind)
            inc a
            ld a,d
            jr nz,.in
            neg
.in:        add a,c
            and 127
            ld l,a
            ld h,0
            ld de,(camx)
            add hl,de
            ld a,b
            add a,a
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld b,h
            ld c,l
            ld hl,(camy)
            add hl,de
            ex de,hl
            ld hl,A_STREAK
            call draw
            pop bc
            djnz .s
            ret
strike:     ld a,(bon)
            or a
            ret z
            call b_struck
            ret nc
            ld a,(bst)
            or a
            jp z,b_no
            jp b_hurt
; bst: 0 it flies, on the wind   1 the air is still, and it sinks
last:       call b_on
            ret nc
            ld a,(wind)             ; (sunk, it does no harm: that is when we are to come near)
            or a
            jr z,.still
            ld a,(breath)           ; (nor as it lifts off again: time to step back)
            and 127
            cp 24
            jr c,.lift
            ld bc,14*256+9
            call b_touch
.lift:      xor a
            ld (bst),a
            ld a,(blink)
            and 1
            ret nz
            call b_aim
            call b_step
            ld a,(blink)            ; and it spits
            and 31
            cp 1
            jr z,.spit
            ret
.spit:      ld a,(shott)
            or a
            ret nz
            ld hl,(bossx)
            ld (shotx),hl
            ld hl,(bossy)
            ld de,-6
            add hl,de
            ld (shoty),hl
            ld hl,(hx)
            ld de,(bossx)
            or a
            sbc hl,de
            ld a,2
            jr c,.w
            inc a
.w:         ld (shotway),a
            ld a,30
            ld (shott),a
            ld a,10
            jp sfx
.still:     ld a,1
            ld (bst),a
            ret
breath:     db 0
wind:       db 0
safex:      dw 0
safey:      dw 0
            include "../build/lung.inc"
            include "dung_in.asm"
phase:      dw phase
ovend:
