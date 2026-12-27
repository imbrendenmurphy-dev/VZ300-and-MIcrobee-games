; =====================================================================
;  Those who live in the Glasshouse: a rose in a pot, bees, a creeper, a mandrake, a toadstool.  (What a cast is: cast_dead.asm.  Their drawings: tools/glassfolk.py.)
;  Kinds, as in the other casts: 1 on a floor, 2 in the air, 3 under a ceiling, 7 and 8 on a floor
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 5,5,3, 6,4,3, 7,5,5, 0,0,0, 0,0,0, 0,0,0, 6,6,6, 0,0,0
SNAPS       equ 14                   ; the rose: until then it draws back
TIRED       equ 35                  ; its head is home again
RESTS       equ 70
BORED       equ 10                  ; so long she has to stand still, and the bees forget her
LONG        equ 34                  ; the creeper: two rows each
SCREAMS     equ 17                  ; the mandrake: until then it takes a breath
HOARSE      equ 38
GONE        equ 46
SLEEPS      equ 100
COUGHS      equ 64                  ; the toadstool: struck; before that it is only flat
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.stool
            cp 7
            jp z,.drake
            cp 2
            jp z,.bees
            jp nc,.vine
; ---------------------------------------------------------------- the rose: shut it is hard.  It snaps, and then it can be cut
            ld a,(ix+9)
            or a
            jr nz,.snaps
            call facing
            ld bc,48*256+20
            call hnear
            jr nc,.shut
            ld (ix+9),1
            ld a,F_CRACKLE
            call sfx
.shut:      ld a,(ix+8)
            or a
            ret nz
            call head
            call cut
            ret nc
            ld (ix+8),6
            ld a,F_GLANCE
            jp sfx
.snaps:     inc (ix+9)
            cp SNAPS
            jr c,.shut
            jr nz,.s1
            ld a,F_PIKE
            call sfx
.s1:        ld a,(ix+9)
            cp RESTS
            jr c,.s2
            ld (ix+9),0
.s2:        cp TIRED
            jr c,.s3
            call head               ; back home, and out of breath: now it can be cut and does not bite
            jp th_shots
.s3:        call head
            ld bc,9*256+9
            call hnear
            call c,hurt
            jp th_shots
; ---------------------------------------------------------------- bees: after whatever moves.  A blow scatters them.  (ix+9) how long they are scattered yet, (ix+7) how long she has been still
.bees:      ld a,(ix+9)
            or a
            jr z,.together
            dec (ix+9)
            ret
.together:  ld hl,(hvx-1)           ; (hvx), and is she in the air?
            ld a,(hmode)
            or h
            jr z,.still
            ld (ix+7),0
            ld bc,100*256+60
            call hnear
            jr nc,.sting
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 3
            jr c,.level
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.bx
            ld de,-2
.bx:        call try_x
.level:     ld hl,(hy)
            ld de,-7
            add hl,de
            ld de,(by)
            call apart
            cp 2
            jr c,.sting
            ld a,(sidebit)
            or a
            ld de,1
            jr z,.by
            ld de,-1
.by:        call try_y
.sting:     ld bc,9*256+9
            call hnear
            jr nc,.cutb
            ld a,(hinv)
            or a
            jr nz,.cutb
            ld (ix+9),34            ; they have stung: they fly apart, as after a blow
            jp hurt
.cutb:      ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+9),34
            jp th_cuts
.still:     ld a,(ix+7)
            cp BORED
            jr nc,.away
            inc (ix+7)
            jr .sting
.away:      bit 0,(ix+5)            ; they wander off, up and to and fro
            jr nz,.cutb
            ld a,(ix+5)
            and 32
            ld de,1
            jr z,.ax
            ld de,-1
.ax:        call try_x
            ld bc,60*256+26
            call hnear
            ld de,-1
            call c,try_y
            jr .cutb
; ---------------------------------------------------------------- the creeper grows down while she is under it.  A cut makes it shorter
.vine:      ld a,(ix+9)
            add a,a
            ld l,a
            ld h,0
            ld de,(by)
            add hl,de
            ld de,12
            add hl,de
            ld (by),hl              ; its mouth
            ld bc,60*256+127
            call hnear
            jr nc,.shrinks
            ld hl,(hy)              ; no further down than she is
            ld de,-7
            add hl,de
            ld de,(by)
            or a
            sbc hl,de
            jr c,.shrinks
            ld a,h
            or a
            jr nz,.longer
            ld a,l
            cp 3
            jr c,.bite
.longer:    bit 0,(ix+5)
            jr z,.bite
            ld a,(ix+9)
            cp LONG
            jr nc,.bite
            ld hl,(by)
            ld de,7
            add hl,de
            ex de,hl
            ld hl,(bx)
            call cellat
            call stops
            jr c,.bite
            inc (ix+9)
            jr .bite
.shrinks:   ld a,(ix+5)
            and 3
            jr nz,.bite
            ld a,(ix+9)
            or a
            jr z,.bite
            dec (ix+9)
.bite:      ld bc,9*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld a,(ix+9)
            sub 9
            jr nc,.sh
            xor a
.sh:        ld (ix+9),a
            jp th_cuts
; ---------------------------------------------------------------- the mandrake: up it comes, breathes in, and screams.  Be quick, or be away
.drake:     ld a,(ix+9)
            or a
            jr nz,.up
            ld bc,24*256+14
            call hnear
            ret nc
            ld (ix+9),1
            ld a,F_JUMP
            jp sfx
.up:        inc (ix+9)
            cp GONE
            jr nc,.sleeps
            cp HOARSE
            jp nc,th_shots
            sub SCREAMS
            jp c,th_shots
            ld c,a
            and 7
            ld a,F_SING
            call z,sfx
            ld a,c
            cp 4
            jp c,th_shots
            ld bc,46*256+24
            call hnear
            call c,hurt
            jp th_shots
.sleeps:    cp SLEEPS
            ret c
            ld (ix+9),0
            ret
; ---------------------------------------------------------------- the toadstool throws up whoever lands on it.  Struck, it coughs
.stool:     ld a,(ix+9)
            or a
            jr nz,.busy
            ld a,(hvy+1)            ; falling?
            rla
            jr c,.struck
            ld a,(hmode)
            dec a
            jr nz,.struck
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 13
            jr nc,.struck
            ld hl,(hy)
            ld de,(by)
            ld bc,1                 ; (its top is eleven rows up)
            add hl,bc
            call apart
            cp 7
            jr nc,.struck
            ld hl,$F8C0
            ld (hvy),hl
            ld a,1
            ld (twice),a
            ld (ix+9),1
            ld a,F_JUMP
            jp sfx
.struck:    ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+8),6
            ld (ix+9),COUGHS
            ld a,F_LAND
            jp sfx
.busy:      inc (ix+9)
            cp 8
            ret c
            jr z,.rest
            sub COUGHS
            ret c
            cp 9
            ret c
            ld a,F_SPLASH
            call z,sfx
            ld a,(ix+9)
            cp COUGHS+24
            jr nc,.rest
            ld bc,22*256+16
            call hnear
            ret nc
            jp hurt
.rest:      ld (ix+9),0
            ret
; ----------------------------------------------------------------
; Which way is she?
facing:     ld hl,(bx)
            ld de,(hx)
            call apart
            ld a,(sidebit)
            xor 1
            ld (ix+7),a
            ret
; The rose's head becomes (bx), (by)
head:       call reach
            ld hl,(bx)
            add hl,bc
            ld (bx),hl
            ld hl,-10
            or a
            jr z,.h
            ld hl,-5
.h:         ld de,(by)
            add hl,de
            ld (by),hl
            ret
; How far out is it?  -> BC dots to the right; A = 0 if it is at home
reach:      ld a,(ix+9)
            ld c,0
            cp SNAPS
            jr nc,.out
            srl a                   ; it draws back
            neg
            ld c,a
            xor a
            jr .side
.out:       cp TIRED
            ld a,0
            jr nc,.side
            ld a,(ix+9)
            sub SNAPS-1
            cp 5
            jr nc,.held
            ld c,a                  ; x 6
            add a,a
            add a,c
            add a,a
            jr .r
.held:      sub 11
            jr nc,.home
            xor a
.home:      ld c,a                  ; 30, then x 3 back
            add a,a
            add a,c
            neg
            add a,30
.r:         ld c,a
            or 1
.side:      push af
            ld a,(ix+7)
            or a
            ld a,c
            jr z,.right
            neg
.right:     ld c,a
            rla
            sbc a,a
            ld b,a
            pop af
            ret
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.rose
            dec a
            jp z,.bees
            dec a
            jp z,.vine
            cp 5
            jp z,.stool
; ---- the mandrake
            ld a,(ix+9)
            or a
            jr z,.tuft
            cp GONE
            jr c,.whole
.tuft:      ld hl,A_TUFT
            jp draw
.whole:     cp 5
            ld l,0
            jr c,.d
            cp HOARSE
            jr nc,.d
            ld l,2
            cp SCREAMS
            jr c,.d
            ld l,4
.d:         ld a,l
            push bc
            push de
            ld hl,A_DRAKE
            push ix
            call dr_idx
            pop ix
            pop de
            pop bc
            ld a,(ix+9)
            sub SCREAMS
            ret c
            cp HOARSE-SCREAMS
            ret nc
.waves:     dec de                  ; A: how far along; to both sides
.six:       sub 6
            jr nc,.six
            add a,6
            ld l,a
            add a,a
            add a,l
            add a,a
            add a,12
            ld l,a
            ld h,0
            push hl
            push bc
            push de
            add hl,bc
            ld b,h
            ld c,l
            ld hl,A_WAVE
            push ix
            call draw
            pop ix
            pop de
            pop hl
            pop bc
            or a
            sbc hl,bc
            ld b,h
            ld c,l
            ld hl,A_WAVE+2
            jp draw
; ---- the rose: its neck, its head, its pot
.rose:      push bc
            push de
            push bc
            push de
            call reach
            ld (out),a
            pop de
            pop hl
            or a
            jr z,.nonek
            push hl
            push de
            push bc
            sra c                   ; a quarter of the way, half, three quarters
            push bc
            sra c
            call .bead
            pop bc
            push bc
            call .bead
            pop hl
            ld a,l
            sra l
            add a,l
            ld c,a
            push bc
            call .bead
            pop bc
            pop bc
            pop de
            pop hl
.nonek:     add hl,bc
            ld b,h
            ld c,l
            ld hl,-11
            ld a,(out)
            or a
            jr z,.hy
            ld hl,-6
.hy:        add hl,de
            ex de,hl
            ld a,(ix+7)
            add a,a
            ld l,a
            ld a,(ix+9)             ; (open while it can be cut)
            cp TIRED
            ld a,l
            jr nc,.open
            ld a,(out)
            or a
            ld a,l
            jr z,.shut
.open:      add a,4
.shut:      ld hl,A_ROSE
            push ix
            call dr_idx
            pop ix
            pop de
            pop bc
            ld hl,A_POT
            jp draw
.bead:      ld hl,6                 ; (over what .bead's caller has pushed: the place)
            add hl,sp
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,c
            rla
            sbc a,a
            ld b,a
            add hl,bc
            ld b,h
            ld c,l
            ld hl,-9
            add hl,de
            ex de,hl
            ld hl,A_NECK
            push ix
            call draw
            pop ix
            ret
; ---- bees
.bees:      ld a,(ix+9)
            or a
            jr nz,.apart
            ld a,(ix+5)
            and 2
            ld hl,A_BEES
            jp dr_idx
.apart:     cp 18                   ; far apart, then nearer again
            jr c,.near
            ld a,34
            sub (ix+9)
.near:      ld l,a
            ld h,0
            bit 0,(ix+5)
            jr z,.ap
            ld a,l
            neg
            ld l,a
            ld h,$FF
.ap:        ld a,l
            or a
            jr nz,.ap2
            ld h,a
.ap2:       add hl,bc
            ld b,h
            ld c,l
            ld a,(ix+5)
            and 2
            ld hl,A_BEES
            jp dr_idx
; ---- the creeper: from its mouth upwards, a piece for each eight rows
.vine:      push bc
            push de
            ld a,(ix+9)
            or a
            jr z,.root
            ld l,a
            ld h,0
            add hl,hl
            add hl,de               ; where the stem ends
            ex de,hl
            add a,3
            srl a
            srl a
            ld l,a                  ; how many
.stem:      push hl
            push bc
            push de
            ld a,l
            add a,(ix+5)
            and 8
            jr z,.st
            ld a,2
.st:        ld hl,A_STEM
            push ix
            call dr_idx
            pop ix
            pop hl
            ld bc,-8
            add hl,bc
            ex de,hl
            pop bc
            pop hl
            dec l
            jr nz,.stem
.root:      pop de
            pop bc
            push bc
            push de
            ld hl,A_ROOT
            push ix
            call draw
            pop ix
            pop de
            pop bc
            ld l,(ix+9)
            ld h,0
            add hl,hl
            add hl,de
            ld de,10
            add hl,de
            ex de,hl
            ld a,(ix+9)             ; it snaps while it hangs down
            cp 3
            jr c,.m0
            ld a,(ix+5)
            rrca
            and 2
            jr .m1
.m0:        xor a
.m1:        ld hl,A_MOUTH
            jp dr_idx
; ---- the toadstool
.stool:     ld a,(ix+9)
            or a
            ld hl,A_STOOL
            jp z,draw
            cp COUGHS
            jr nc,.coughs
            ld hl,A_FLAT
            jp draw
.coughs:    sub COUGHS+9
            push af
            push bc
            push de
            bit 1,(ix+5)
            ld hl,A_FLAT
            jr z,.co
            ld hl,A_STOOL
.co:        push ix
            call draw
            pop ix
            pop de
            pop bc
            pop af
            ret c
            jp .waves
out:        db 0
            assert $ <= CASTCODE+CASTLEN
