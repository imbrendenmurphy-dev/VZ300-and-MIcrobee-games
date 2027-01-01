; TORWAKE: the Hand.  Fingers come down on us; some plates want a finger on them.  At the end there is nothing but fingers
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
            include "../build/hand_head.inc"
;  ft: pictures until it is up again; it lands at LANDED, and may be struck until it leaves the ground at 6
LANDED      equ 40
first:      call d_first
            ld hl,close
            inc (hl)
            ld a,(hl)
            and 63
            jr nz,.nc
            ld a,(dphase)
            xor 1
            ld (dphase),a
.nc:        ld hl,ft
            ld a,(hl)
            or a
            jr nz,.on
            ld a,(bon)
            or a
            jr nz,.aim
            xor a                   ; only where a plate wants it
            ld (heavy),a
            ld hl,.look
            call d_each
            ld a,(heavy)
            or a
            ret z
            ld a,(close)
            and 31
            ret nz
.aim:       ld hl,(hx)
            ld (fx),hl
            ld hl,(hy)
            ld (fy),hl
            ld a,(bhp)              ; the fewer are left, the quicker
            ld b,a
            ld a,(bon)
            or a
            ld a,LANDED+30
            jr z,.t
            ld a,LANDED+16
            add a,b
            add a,b
.t:         ld (ft),a
            ld a,(bon)
            ld hl,fhit
            or a
            jr z,.told
            ld a,(hl)
            or a
            ld a,(nag)
            jr nz,.told
            inc a
            ld (nag),a
            cp 5
            jr nz,.told
            ld (hl),0
            ld hl,(dh_signs)
            inc hl
            inc hl
            jp found_say
.told:      ld (hl),0
            ret
.look:      ld a,(ix+0)
            cp 8
            jr nz,.no
            ld a,(ix+4)
            call f_test
            jr nz,.no
            ld a,1
            ld (heavy),a
.no:        or a
            ret
.on:        dec (hl)
            ld a,(hl)
            cp LANDED
            ret nz
            ld a,5
            ld (shake),a
            ld a,8
            call sfx
            ld hl,(fx)
            ld de,(fy)
            ld bc,11*256+8
            call hnear
            jr nc,.miss
            ld a,(hdir)
            xor 1
            call hurt
.miss:      ld hl,.press
            jp d_each
.press:     ld a,(ix+0)
            cp 8
            jr nz,.no
            ld a,(ix+4)
            call f_test
            jr nz,.no
            call thingat
            push de
            ld de,(fx)
            call apart
            pop de
            cp 17
            jr nc,.no
            ld hl,(fy)
            call apart
            cp 12
            jr nc,.no
            ld a,(ix+4)
            call f_set
            ld a,5
            call sfx
            jr .no
ddraw:      call d_draw
            ld a,(ft)
            or a
            ret z
            ld bc,(fx)
            ld de,(fy)
            cp LANDED+1
            jp c,.down
            sub LANDED
            cp 5
            ld hl,A_SHADOW
            jp nc,draw
            add a,a                 ; coming down
            add a,a
            add a,a
            ld h,0
            ld l,a
            ex de,hl
            or a
            sbc hl,de
            ex de,hl
            jr .f
.down:      cp 6
            jr nc,.lies
            ld l,a                  ; and up
            ld a,6
            sub l
            add a,a
            add a,a
            add a,a
            ld l,a
            ld h,0
            ex de,hl
            or a
            sbc hl,de
            ex de,hl
.f:         ld hl,A_FINGER
            jp draw
; it is on the ground: struck, it is another colour, and shakes; if not, its nail flashes: now!
.lies:      ld hl,bfl
            ld a,(hl)
            or a
            jr z,.nail
            dec (hl)
            rra
            inc bc
            jr c,.x
            dec bc
            dec bc
.x:         ld hl,A_HURT
            jp draw
.nail:      push bc
            push de
            call .f
            pop de
            pop bc
            ld a,(bon)
            or a
            ret z
            ld a,(fhit)
            or a
            ret nz
            ld a,(ft)
            and 4
            ret z
            dec de
            dec de
            dec de
            ld hl,A_NAIL
            jp draw
strike:     ld a,(ft)
            cp LANDED+1
            ret nc
            cp 6
            ret c
            ld hl,(fx)
            ld de,(fy)
            ld bc,20*256+14
            call bnear
            jr c,.hit
            ld hl,(fy)              ; or higher up: all of it that is seen
            ld de,-22
            add hl,de
            ex de,hl
            ld hl,(fx)
            ld bc,20*256+18
            call bnear
            ret nc
.hit:       ld hl,fhit
            ld a,(hl)
            or a
            ret nz
            ld (hl),1
            ld hl,(bx)              ; (b_hurt has its spark there)
            ld (bossx),hl
            ld hl,(by)
            ld (bossy),hl
            ld a,(bon)
            or a
            jr z,.tough
            ld a,16                 ; that one winces, and pulls back
            ld (ft),a
            ld a,3
            ld (shake),a
            call b_hurt
            ld a,10
            ld (bfl),a
            ret
.tough:     ld hl,(bossx)
            ld de,(bossy)
            call struck
            ld a,3
            jp sfx
last:       jp b_on
close:      db 0
ft:         db 0
fx:         dw 0
fy:         dw 0
fhit:       db 0
nag:        db 0                    ; so many came down on us and were not struck
heavy:      db 0
            include "../build/hand.inc"
            include "dung_in.asm"
phase:      dw phase
ovend:
