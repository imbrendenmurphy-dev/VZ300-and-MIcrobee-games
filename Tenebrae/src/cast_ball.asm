; =====================================================================
;  Those who live in the Ballroom: a couple that dances on, a mask, a chandelier, a footman, a mirror.  (What a cast is: cast_dead.asm.  Their drawings: tools/ballfolk.py.)
;  Kinds, as in the other casts: 1 on a floor, 2 in the air, 3 under a ceiling, 7 and 8 on a floor
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 6,5,3, 4,5,2, 4,3,6, 0,0,0, 0,0,0, 0,0,0, 6,5,4, 7,8,5
BAR         equ 24                  ; pictures: a bar of their waltz (sprites and tune agree)
ALONE       equ 8                   ; so much life, and she is gone, and he is left
MOURNS      equ 26
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.mirror
            cp 7
            jp z,.foot
            cp 2
            jp z,.mask
            jp nc,.lustre
; ---------------------------------------------------------------- the couple: one step along, two on the spot.  They see nobody.  Cut one of them down, and the other does
            ld a,(ix+9)
            or a
            jr nz,.widow
            ld a,(ix+5)
            cp BAR
            jr c,.in
            xor a
            ld (ix+5),a
.in:        ld c,a
            ld a,(warm)             ; turned over they go further
            or a
            ld a,10
            jr z,.w
            ld a,17
.w:         cp c
            jr c,.sway
            call ahead
            jr nc,.sway
            ld a,(ix+7)
            xor 1
            ld (ix+7),a
.sway:      call th_touch
            ld a,(ix+0)
            dec a
            ret nz
            ld a,(ix+6)
            cp ALONE+1
            ret nc
            ld (ix+9),1
            ld (ix+5),0
            ld a,F_SING
            jp sfx
.widow:     cp MOURNS
            jr nc,.comes
            inc (ix+9)              ; he does not understand yet
            jp th_shots
.comes:     ld a,(ix+5)
            and 15
            call z,facing
            call ahead
            bit 0,(ix+5)
            call nz,ahead
            jp th_touch
; ---------------------------------------------------------------- the mask: comes nearer while she looks away
.mask:      ld bc,104*256+60
            call hnear
            jr nc,.seen
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 3
            ld b,a
            ld a,(sidebit)
            ld hl,hface
            xor (hl)
            jr nz,.seen
            ld (ix+9),1
            ld a,b
            cp 3
            jr c,.level
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.mx
            ld de,-2
.mx:        call try_x
.level:     ld hl,(hy)
            ld de,-6
            add hl,de
            ld de,(by)
            call apart
            cp 2
            jp c,th_touch
            ld a,(sidebit)
            or a
            ld de,1
            jr z,.my
            ld de,-1
.my:        call try_y
            jp th_touch
.seen:      ld (ix+9),0
            jp th_touch
; ---------------------------------------------------------------- the chandelier: burning wax.  (ix+9) 1 to 39 nothing, to 51 it gathers, 52 it falls, then it burns on the floor.  (ix+7) how far down, four dots each
FALLS       equ 52
.lustre:    call th_shots
            ld a,(ix+0)
            cp 3
            ret nz
            ld a,(ix+9)
            cp FALLS
            jr z,.drop
            inc (ix+9)
            cp FALLS+9
            jr nc,.again
            cp FALLS
            jr nc,.burns
            cp FALLS-1
            ret nz
            ld (ix+7),0
            ld a,F_SPLASH
            jp sfx
.again:     ld (ix+9),0
            ret
.drop:      inc (ix+7)
            call where
            push de
            push hl
            call cellat
            cp 2
            jr z,.lands
            call stops
            jr c,.lands
            pop hl
            pop de
            ld a,(ix+7)             ; a long way: it goes out
            cp 44
            jr nc,.again
            ld hl,-3
            add hl,de
            ld (by),hl
            ld bc,6*256+8
            jr .burn
.lands:     pop hl
            pop de
            inc (ix+9)
            ld a,F_LAND
            jp sfx
.burns:     call where
            ld hl,-3
            add hl,de
            ld (by),hl
            ld bc,9*256+7
.burn:      call hnear
            ret nc
            jp hurt
; ---------------------------------------------------------------- the footman: serves whoever is not too near him.  (ix+9) 1 to 9 he lifts his arm, then the glass flies
.foot:      call th_touch
            ld a,(ix+0)
            cp 7
            ret nz
            ld a,(ix+9)
            or a
            jr nz,.serves
            ld a,(ix+5)
            cp 22
            ret c
            ld bc,66*256+34
            call hnear
            ret nc
            call facing
            ld (ix+9),1
            ld a,F_GLANCE
            jp sfx
.serves:    inc (ix+9)
            cp 11
            ret c
            call glass
            jr nc,.empty
            ld (bx),hl
            ld (by),de
            push hl
            push de
            call cellat
            call stops
            pop de
            pop hl
            jr c,.breaks
            call cut                ; it can be struck out of the air
            jr c,.breaks
            ld bc,7*256+8
            call hnear
            ret nc
            call hurt
.breaks:    ld a,F_GLANCE
            call sfx
.empty:     ld (ix+9),0
            ld (ix+5),0
            ret
; ---------------------------------------------------------------- the mirror gives back every blow, a little later.  Step away, or duck
.mirror:    ld a,(ix+9)
            or a
            jr nz,.m1
            ld a,(atkt)
            or a
            jp z,th_shots
            ld bc,38*256+18
            call hnear
            jp nc,th_shots
            call facing
            ld (ix+9),1
            jp th_shots
.m1:        inc (ix+9)
            cp 11
            jp c,th_shots
            jr nz,.m2
            ld a,F_PIKE
            call sfx
.m2:        ld a,(ix+9)
            cp 18
            jr c,.out
            cp 27
            jp c,th_shots
            ld (ix+9),0
            jp th_shots
.out:       ld hl,(bx)
            push hl
            ld de,(by)
            push de
            ld hl,-5
            add hl,de
            ld (by),hl
            call side
            ld (bx),hl
            ld bc,14*256+8
            call hnear
            pop hl
            ld (by),hl
            pop hl
            ld (bx),hl
            call c,hurt
            jp th_shots
; HL = sixteen dots before (bx)
side:       ld hl,(bx)
            ld de,16
            ld a,(ix+7)
            or a
            jr z,.r
            ld de,-16
.r:         add hl,de
            ret
; Which way is she?
facing:     ld hl,(bx)
            ld de,(hx)
            call apart
            ld a,(sidebit)
            xor 1
            ld (ix+7),a
            ret
; Where is the wax?  -> HL, DE
where:      ld l,(ix+7)
            ld h,0
            add hl,hl
            add hl,hl
            ld e,(ix+3)
            ld d,(ix+4)
            add hl,de
            ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            ret
; Where is the glass?  -> HL, DE, C; NC = nowhere
glass:      ld a,(ix+9)
            sub 11
            cp ARCN
            ret nc
            ld c,a
            ld b,0
            ld hl,ARC
            add hl,bc
            ld e,(hl)
            ld d,$FF
            ld l,(ix+3)
            ld h,(ix+4)
            add hl,de
            ex de,hl
            ld a,c
            add a,a
            add a,a
            add a,10
            ld c,a
            ld l,(ix+1)
            ld h,(ix+2)
            ld a,(ix+7)
            or a
            jr z,.r
            sbc hl,bc
            scf
            ret
.r:         add hl,bc
            scf
            ret
ARC:        db -17,-20,-22,-23,-23,-22,-20,-17,-13,-8,-3
ARCN        equ $-ARC
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.couple
            dec a
            jr z,.mask
            dec a
            jr z,.lustre
            cp 5
            jp z,.mirror
            ld a,(ix+7)             ; the footman
            add a,a
            ld hl,A_FOOT
            push ix
            call dr_idx
            pop ix
            ld a,(ix+9)
            cp 11
            ret c
            call glass
            ret nc
            ld b,h
            ld c,l
            ld hl,A_GLASS
            jp draw
.mask:      ld a,(ix+9)
            add a,a
            ld hl,A_MASK
            jp dr_idx
.couple:    ld a,(ix+9)
            or a
            jr z,.both
            cp MOURNS
            ld hl,A_MOURN
            jp c,draw
            bit 2,(ix+5)            ; he runs
            jr z,.up
            dec de
.up:        ld a,(ix+7)
            add a,a
            ld hl,A_WIDOW
            jp dr_idx
.both:      ld a,(ix+5)
            ld hl,A_COUPLE
            cp 6
            jp c,draw
            cp 12
            ld a,2
            jr c,.b
            ld a,(ix+5)
            cp 18
            ld a,4
            jr c,.b
            ld a,2
.b:         jp dr_idx
.lustre:    ld a,(ix+9)             ; it shakes before it drips
            cp FALLS
            jr nc,.wax
            cp FALLS-12
            ld hl,A_LUSTRE
            jp c,draw
            and 2
            jp z,draw
            inc bc
            inc bc
            jp draw
.wax:       push af
            push ix
            ld hl,A_LUSTRE
            call draw
            pop ix
            call where
            dec de
            ld b,h
            ld c,l
            pop af
            ld hl,A_DROP
            jp z,draw
            ld hl,A_SPLAT
            jp draw
.mirror:    push bc
            push de
            push ix
            ld hl,A_MIRROR
            call draw
            pop ix
            pop hl
            pop bc
            ld a,(ix+9)
            or a
            ret z
            ld de,-6                ; somebody is in it
            add hl,de
            push hl
            push bc
            ex de,hl
            inc bc
            inc bc
            push ix
            ld hl,A_WHOM
            call draw
            pop ix
            pop bc
            pop de
            ld a,(ix+9)
            sub 11
            cp 7
            ret nc
            ld hl,-3
            add hl,de
            ex de,hl
            ld (bx),bc
            call side
            ld b,h
            ld c,l
            ld a,(ix+7)
            add a,a
            ld hl,A_MBLADE
            jp dr_idx
            assert $ <= CASTCODE+CASTLEN
