; =====================================================================
;  Those who live in the Clock Tower: a tin soldier, the hands of a clock, a weight on its chain, a loose wheel, a cuckoo.  (What a cast is: cast_dead.asm.  Their drawings: tools/clockfolk.py.)
;  Kinds, as in the other cast: 1 on a floor, 2 in the air, 3 under a ceiling, 7 on a floor, 8 beside one
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 5,5,3, 4,5,2, 0,0,0, 0,0,0, 0,0,0, 0,0,0, 7,6,4, 5,8,3
REACH       equ 32                  ; how far the cuckoo comes out
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.cuckoo
            cp 7
            jp z,.cog
            cp 2
            jp z,.hands
            jp nc,.weight
; ---------------------------------------------------------------- the soldier: to and fro, until he sees her; is wound up, runs, and has run down: then he is harmless, and easily cut
            ld a,(ix+9)
            or a
            jr nz,.wound
            ld a,(warm)
            or a
            jr nz,.walk
            bit 0,(ix+5)
            jr nz,.see
.walk:      call ahead
            jr nc,.see
            ld a,(ix+7)
            xor 1
            ld (ix+7),a
.see:       ld bc,58*256+12
            call hnear
            jp nc,th_touch
            call facing
            ld (ix+9),1
            ld a,F_WIND
            call sfx
            jp th_touch
.wound:     inc (ix+9)
            ld a,(ix+9)
            cp 19
            jp c,th_touch
            cp 50
            jr nc,.down
            call ahead              ; four dots a picture: as fast as she is
            call nc,ahead
            jp nc,th_touch
            ld (ix+9),49
            jp th_touch
.down:      jr nz,.d1
            ld a,F_LAND
            call sfx
.d1:        ld a,(ix+9)
            cp 110
            jr c,.lies
            ld (ix+9),0
.lies:      ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld a,(ix+6)
            sub 4
            jr z,.one
            jr nc,.l
.one:       ld a,1
.l:         ld (ix+6),a
            jp th_cuts
; ---------------------------------------------------------------- the hands: they turn; take aim; and fly, straight on
.hands:     ld a,(ix+9)
            or a
            jr nz,.aimed
            ld bc,62*256+44
            call hnear
            jr nc,.bob
            ld a,(ix+5)             ; (they have to turn for a while first)
            cp 34
            jr c,.bob
            ld hl,(hx)
            ld de,(bx)
            call apart
            ld c,a
            ld a,(sidebit)
            add a,a
            ld b,a                  ; bit 0 across, bit 1 to the left, bit 2 up or down, bit 3 up
            ld hl,(hy)
            ld de,-8
            add hl,de
            ld de,(by)
            push bc
            call apart
            pop bc
            ld e,a
            ld a,(sidebit)
            add a,a
            add a,a
            add a,a
            or b
            ld b,a
            ld a,c                  ; far enough to the side?
            add a,a
            cp e
            jr c,.nox
            set 0,b
.nox:       ld a,c
            srl a
            srl a
            cp e
            jr nc,.noy
            set 2,b
.noy:       ld (ix+7),b
            ld (ix+9),1
            ld a,F_GLANCE
            call sfx
            jp th_touch
.bob:       ld a,(ix+5)
            and 7
            jp nz,th_touch
            bit 3,(ix+5)
            ld de,1
            jr z,.by
            ld de,-1
.by:        call try_y
            jp th_touch
.aimed:     inc (ix+9)
            ld a,(ix+9)
            cp 15
            jp c,th_touch
            cp 31
            jr nc,.tired
            bit 0,(ix+7)
            jr z,.nx
            ld de,4
            bit 1,(ix+7)
            jr z,.r
            ld de,-4
.r:         call try_x
            jr c,.tired
.nx:        bit 2,(ix+7)
            jp z,th_touch
            ld de,3
            bit 3,(ix+7)
            jr z,.dn
            ld de,-3
.dn:        call try_y
            jp nc,th_touch
.tired:     ld (ix+9),0
            ld (ix+5),0
            jp th_touch
; ---------------------------------------------------------------- the weight: comes down on whoever walks under it, lies there, is wound up again.  (ix+6) how far it is down
.weight:    ld a,(ix+9)
            or a
            jr nz,.w1
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 12
            jp nc,.clank
            ld hl,(by)              ; are we below?
            ld de,(hy)
            or a
            sbc hl,de
            jp nc,.clank
            ld (ix+9),1
            ld a,F_CRACKLE
            jp sfx
.w1:        cp 15
            jr z,.rests
            jr nc,.rises
            cp 14
            jr z,.w2
            inc (ix+9)
.w2:        sub 8
            jp c,.clank             ; it trembles
            jp z,.clank
            ld b,a
            ld l,(ix+3)
            ld h,(ix+4)
.f:         ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call ground
            ex de,hl
            jr c,.lands
            inc hl
            inc (ix+6)
            djnz .f
            ld (ix+3),l
            ld (ix+4),h
            ld bc,10*256+11
            call hnear
            ret nc
            jp hurt
.lands:     ld (ix+3),l
            ld (ix+4),h
            ld (ix+9),15
            ld (ix+5),0
            ld a,F_BOOM
            jp sfx
.rests:     ld a,(ix+5)
            cp 26
            jp c,.clank
            ld (ix+9),16
.rises:     ld l,(ix+3)
            ld h,(ix+4)
            dec hl
            ld (ix+3),l
            ld (ix+4),h
            dec (ix+6)
            jr nz,.clank
            ld (ix+9),0
.clank:     ld a,(ix+8)             ; nothing cuts it
            or a
            ret nz
            call cut
            ret nc
            ld (ix+8),6
            ld a,F_GLANCE
            jp sfx
; ---------------------------------------------------------------- the wheel: rolls until something stops it, and over every edge.  (ix+9) how fast it falls
.cog:       ld a,(ix+9)
            or a
            jr nz,.falls
            ld de,8
            ld bc,2
            ld a,(ix+7)
            or a
            jr z,.cr
            ld de,-8
            ld bc,-2
.cr:        ld l,(ix+1)
            ld h,(ix+2)
            push hl
            add hl,de
            ld e,(ix+3)
            ld d,(ix+4)
            dec de
            dec de
            dec de
            call cellat
            call stops
            pop hl
            jr nc,.rolls
            ld a,(ix+7)
            xor 1
            ld (ix+7),a
            jr .touch
.rolls:     add hl,bc
            ld (ix+1),l
            ld (ix+2),h
            ld e,(ix+3)
            ld d,(ix+4)
            call ground
            jr c,.touch
            ld (ix+9),1
            jr .touch
.falls:     ld b,a
            cp 5
            jr nc,.v
            inc (ix+9)
.v:         ld e,(ix+3)
            ld d,(ix+4)
            ld l,(ix+1)
            ld h,(ix+2)
.fl:        call ground
            jr c,.floor
            inc de
            djnz .fl
            jr .set
.floor:     ld (ix+9),0
            ld a,F_LAND
            call sfx
.set:       ld (ix+3),e
            ld (ix+4),d
            ld a,e                  ; out of the tower altogether?
            and $E0
            or d
            rlca
            rlca
            rlca
            ld hl,z_y0
            sub (hl)
            cp 12
            jr c,.touch
            ld (ix+0),0
            ret
.touch:     ld bc,10*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            call facing             ; struck, it rolls away from her
            ld a,(ix+7)
            xor 1
            ld (ix+7),a
            jp th_cuts
; ---------------------------------------------------------------- the cuckoo.  Out of its house it goes over the head of somebody who ducks
.cuckoo:    ld a,(ix+9)
            or a
            jr nz,.k1
            ld bc,46*256+18
            call hnear
            ret nc
            call facing
            ld (ix+9),1
            ld a,F_CUCKOO
            jp sfx
.k1:        inc (ix+9)
            ld a,(ix+9)
            cp 112                  ; (1.4 s longer than it had until 1.5)
            jr c,.k2
            ld (ix+9),0
            ret
.k2:        call reach
            or a
            ret z
            ld e,a
            ld d,0
            ld hl,(bx)
            ld a,(ix+7)
            or a
            jr z,.kr
            sbc hl,de
            jr .ks
.kr:        add hl,de
.ks:        ld (bx),hl
            ld a,(ix+9)             ; (on its way home it pecks nobody)
            cp 27
            jp nc,th_shots
            ld bc,8*256+6
            call hnear
            call c,hurt
            jp th_shots
; Which way is she?
facing:     ld hl,(bx)
            ld de,(hx)
            call apart
            ld a,(sidebit)
            xor 1
            ld (ix+7),a
            ret
; Is there something to stand on at HL, DE?  C = yes.  Keeps HL, DE, BC
ground:     call cellat
            cp 2
            scf
            ret z
            jp stops
; How far out is it at (ix+9)?  -> A
reach:      ld a,(ix+9)
            sub 14
            jr c,.in
            cp 5
            jr nc,.k
            add a,a                 ; 0 8 16 24 32
            add a,a
            add a,a
            ret
.k:         cp 18
            ld l,a
            ld a,REACH
            ret c
            ld a,l                  ; back, two dots a picture
            sub 17
            add a,a
            ld l,a
            ld a,REACH
            sub l
            ret nc
.in:        xor a
            ret
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.tin
            dec a
            jr z,.hands
            dec a
            jr z,.weight
            cp 5
            jp z,.cuckoo
            ld a,(ix+1)             ; the wheel turns as it rolls
            rrca
            and 2
            ld hl,A_COG
            jp dr_idx
.tin:       ld a,(ix+9)
            cp 50
            ld hl,A_DOWN
            jp nc,draw
            cp 19
            jr nc,.runs
            or a
            jr z,.runs
            and 2                   ; he shakes while he is wound up
            jr z,.runs
            inc bc
            inc bc
.runs:      ld a,(ix+5)
            rrca
            rrca
            and 1
            ld l,a
            ld a,(ix+7)
            add a,a
            or l
            add a,a
            ld hl,A_TIN
            jp dr_idx
.hands:     ld a,(ix+9)
            or a
            jr nz,.aim
            ld a,(ix+5)
            and 6
            jr .h
.aim:       ld a,(ix+7)             ; upright, /, level, \
            bit 0,a
            ld l,0
            jr z,.hl
            bit 2,a
            ld l,4
            jr z,.hl
            ld l,a
            rrca
            rrca
            xor l
            and 2                   ; (left and up, or right and down: \)
            ld l,2
            jr nz,.hl
            ld l,6
.hl:        ld a,l
.h:         ld hl,A_HANDS
            jp dr_idx
.weight:    ld a,(ix+9)
            dec a
            cp 8
            jr nc,.wd
            and 2
            jr z,.wd
            inc bc
            inc bc
.wd:        push bc
            push de
            ld a,(ix+6)
            ld hl,A_WEIGHT
            push af
            call draw
            pop af
            pop hl
            pop bc
            ld de,-14               ; its chain, up to where it hangs from
            add hl,de
            rrca
            rrca
            rrca
            and 31
            ret z
.link:      push af
            push bc
            push hl
            ex de,hl
            ld hl,A_LINK
            call draw
            pop hl
            pop bc
            ld de,-8
            add hl,de
            pop af
            dec a
            jr nz,.link
            ret
.cuckoo:    push bc
            push de
            ld a,(ix+9)
            or a
            ld hl,A_HOUSE
            jr z,.shut
            inc hl
            inc hl
.shut:      push ix
            call draw
            pop ix
            pop hl
            ld de,-4
            add hl,de
            ex de,hl
            pop bc
            call reach
            or a
            ret z
            ld l,a                  ; the bird, then the spring behind it, eight dots at a time
            ld h,0
            ld a,(ix+7)
            or a
            jr z,.br
            ld a,l
            neg
            ld l,a
            dec h
.br:        push hl
            push bc
            push de
            add hl,bc
            ld b,h
            ld c,l
            ld hl,A_BIRD
            ld a,(ix+7)
            or a
            jr z,.bl
            inc hl
            inc hl
.bl:        push ix
            call draw
            pop ix
            pop de
            dec de
            dec de
            pop bc
            pop hl
            call reach
.s:         sub 8
            ret c
            ret z
            push af
            ld hl,8
            bit 0,(ix+7)
            jr z,.sr
            ld hl,-8
.sr:        add hl,bc
            ld b,h
            ld c,l
            push bc
            push de
            push ix
            ld hl,A_SPRING
            call draw
            pop ix
            pop de
            pop bc
            pop af
            jr .s
            assert $ <= CASTCODE+CASTLEN
