; TORWAKE: the Dream.  The glass turns waking into sleep and back: other doors, and left is right.  At the end we wait for ourselves
            include "../build/const.inc"
            include "../build/main.equ"
            org OVL
            jp first
            jp last
            jp ddraw
            jp d_use
            jp strike
            jp d_solid
            jp glass
            jp d_look
            jp d_sight
            include "../build/dream_head.inc"

first:      ld a,(dphase)
            ld (mirror),a
            jp d_first
glass:      ld a,(dphase)
            xor 1
            ld (dphase),a
            ld a,(css)
            xor $10
            ld (css),a
            ld a,7
            jp sfx
ddraw:      call d_draw
            ld a,(bon)
            or a
            ret z
            ld a,(hdir)             ; it does what we do; awake, the other way round
            ld c,a
            ld a,(dphase)
            or a
            jr nz,.same
            ld a,c
            xor 1
            ld c,a
.same:      ld a,(hwalk)
            rrca
            rrca
            and 1
            ld l,a
            ld a,c
            add a,a
            or l
            add a,a
            ld e,a
            ld d,0
            ld hl,A_SELF
            add hl,de
            jp b_draw
strike:     ld a,(bon)
            or a
            ret z
            call b_struck
            ret nc
            ld a,(dphase)           ; not our own face: only our own back
            or a
            jr nz,.back
            ld a,(hdir)
            xor 1
            jp hurt
.back:      call b_hurt
            ld hl,(dh_bx)           ; and it wakes us
            ld (bossx),hl
            ld a,(dphase)
            or a
            jp nz,glass
            ret
last:       call b_on
            jr nc,.off
            ld a,(was)
            or a
            jr z,.new
            ld hl,(hx)              ; how far have we come since the last picture?
            ld de,(lx)
            or a
            sbc hl,de
            ex de,hl
            ld hl,(bossx)
            call .move
            ld bc,(dh_bx0)
            ld a,c
            add a,10
            ld c,a
            jr nc,.k
            inc b
.k:         ld d,h
            ld e,l
            or a
            sbc hl,bc
            jr c,.stayx
            ld bc,(dh_bx1)
            ld h,b
            ld l,c
            ld bc,-10
            add hl,bc
            or a
            sbc hl,de
            jr c,.stayx
            ld (bossx),de
.stayx:     ld hl,(hy)
            ld de,(ly)
            or a
            sbc hl,de
            ex de,hl
            ld hl,(bossy)
            call .move
            ld a,l
            cp 20
            jr c,.stayy
            cp 78
            jr nc,.stayy
            ld (bossy),hl
.stayy:     call .new
            ld a,(dphase)
            or a
            ret nz
            ld bc,10*256+7
            jp b_touch
.new:       ld hl,(hx)
            ld (lx),hl
            ld hl,(hy)
            ld (ly),hl
            ld a,1
            ld (was),a
            ret
.off:       xor a
            ld (was),a
            ret
.move:      ld a,(dphase)
            or a
            jr nz,.with
            sbc hl,de
            ret
.with:      add hl,de
            ret
lx:         dw 0
ly:         dw 0
was:        db 0
            include "../build/dream.inc"
            include "dung_in.asm"
phase:      dw phase
ovend:
