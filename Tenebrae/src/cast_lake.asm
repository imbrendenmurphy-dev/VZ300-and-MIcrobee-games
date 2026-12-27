; =====================================================================
;  Those who live in the Cistern: a crab, a light in the water, what drips, a diver, an eel.  (What a cast is: cast_dead.asm.  Their drawings: tools/lakefolk.py.)
;  Kinds, as in the other casts: 1 on a floor, 2 in the water (or, turned, where it was), 3 under a ceiling, 7 and 8 on a floor
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 6,5,5, 6,5,4, 6,4,4, 0,0,0, 0,0,0, 0,0,0, 9,6,7, 6,5,4
SLIDES      equ 9                   ; the crab: so long it slides on its back,
FEET        equ 78                  ; and then it is on its feet again
BITES       equ 13                   ; the light: until then it opens its mouth
MISSED      equ 26
DARK        equ 56
FALLS       equ 1                   ; what drips: (ix+9) 0 it hangs, falls, lies, stands
LIES        equ 2
STANDS      equ 3
LEAPS       equ 25                  ; the diver
SPARKS      equ 16                  ; the eel: until then it fills itself up
SPENT       equ 32
FULL        equ 66
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.eel
            cp 7
            jp z,.diver
            cp 2
            jp z,.light
            jp nc,.drip
; ---------------------------------------------------------------- the crab: its shell is hard.  The first blow turns it over
            ld a,(ix+9)
            or a
            jr nz,.over
            ld a,(ix+5)
            and 31
            jr nz,.sideways
            ld bc,64*256+20
            call hnear
            call c,facing
.sideways:  bit 0,(ix+5)
            jr nz,.pinch
            call ahead
            jr nc,.pinch
            call turns
.pinch:     ld bc,11*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+8),7
            ld (ix+9),1
            ld a,(hface)
            ld (ix+7),a
            ld a,F_GLANCE
            jp sfx
.over:      inc (ix+9)
            cp SLIDES
            jr nc,.lies
            call ahead
            call ahead
            jp th_shots
.lies:      cp FEET
            jp c,th_shots
            ld (ix+9),0
            ret
; ---------------------------------------------------------------- a light in the water, coming nearer.  What carries it is seen when it is too late
.light:     ld a,(ix+9)
            or a
            jr nz,.jaws
            ld bc,27*256+17
            call hnear
            jr nc,.drifts
            call facing
            ld (ix+9),1
            ld a,F_CHAIN
            jp sfx
.drifts:    bit 0,(ix+5)
            jp nz,th_shots
            ld bc,76*256+50
            call hnear
            jr c,.after
            ld a,(ix+5)             ; nobody: it bobs
            and 6
            jp nz,th_shots
            bit 4,(ix+5)
            ld de,1
            jr z,.bob
            ld de,-1
.bob:       call swim_y
            jp th_shots
.after:     ld hl,(hx)
            ld de,(bx)
            call apart
            ld a,(sidebit)
            or a
            ld de,1
            jr z,.ax
            ld de,-1
.ax:        call swim_x
            call .level
            jp th_shots
.level:     ld hl,(hy)
            ld de,-7
            add hl,de
            ld de,(by)
            call apart
            cp 2
            ret c
            ld a,(sidebit)
            or a
            ld de,1
            jp z,swim_y
            ld de,-1
            jp swim_y
.jaws:      inc (ix+9)
            cp BITES
            jr c,.level_
            jr nz,.j1
            ld a,F_PIKE
            call sfx
            ld a,BITES
.j1:        cp MISSED
            jr nc,.sated
            ld de,3
            bit 0,(ix+7)
            jr z,.jx
            ld de,-3
.jx:        call swim_x
            ld bc,11*256+10
            call hnear
            call c,hurt
            jp th_shots
.level_:    call .level
            jp th_shots
.sated:     cp DARK
            jp c,th_shots
            ld (ix+9),0
            ret
; ---------------------------------------------------------------- what drips from the roof lies there, creeps up to her, and stands.  Only then can it be cut.  (ix+5) how long
.drip:      ld a,(ix+9)
            or a
            jr nz,.fell
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 22
            ret nc
            ld hl,(hy)
            ld de,(by)
            or a
            sbc hl,de
            ret c
            ld (ix+9),FALLS
            ret
.fell:      dec a
            jr nz,.lying
            ld b,5
            ld l,(ix+3)
            ld h,(ix+4)
.dr:        inc hl
            ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call cellat
            ex de,hl
            cp 2
            jr z,.splash
            call stops
            jr c,.splash
            djnz .dr
            ld (ix+3),l
            ld (ix+4),h
            jr .hits
.splash:    ld (ix+3),l
            ld (ix+4),h
            call .hits
            jr .flat
.hits:      ld bc,8*256+14
            call hnear
            ret nc
            jp hurt
.flat:      ld (ix+9),LIES
            ld (ix+5),0
            ld a,F_SPLASH
            jp sfx
.lying:     dec a
            jr nz,.stands
            ld a,(ix+5)
            and 7
            call z,facing
            bit 0,(ix+5)
            call z,ahead
            ld a,(ix+5)
            cp 18
            ret c
            cp 70
            jr nc,.up
            ld bc,18*256+30
            call hnear
            ret nc
.up:        ld (ix+9),STANDS
            ld (ix+5),0
            ld a,F_LAND
            jp sfx
.stands:    ld a,(ix+5)
            cp 8
            ret c
            cp 48
            jr nc,.flat
            and 3
            call z,ahead
            jp th_touch
; ---------------------------------------------------------------- the diver: slow, until he is cut.  Then his air carries him over her head
.diver:     ld a,(ix+9)
            or a
            jr nz,.leaps
            ld a,(ix+5)
            and 15
            call z,.sees
            ld a,(ix+5)
            and 3
            jr nz,.heavy
            call ahead
            jr nc,.heavy
            call turns
.heavy:     ld bc,10*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            call facing
            ld (ix+9),1
            ld a,F_FLAME
            call sfx
            jp th_cuts
.sees:      ld bc,90*256+30
            call hnear
            ret nc
            jp facing
.leaps:     inc (ix+9)
            cp LEAPS
            jr c,.flying
            ld (ix+9),0
            ld a,F_LAND
            jp sfx
.flying:    call ahead
            call high
            ld hl,(by)
            or a
            sbc hl,de
            ld (by),hl
            jr .heavy_
.heavy_:    ld a,(ix+9)             ; going up he is only air; coming down he is lead
            cp LEAPS/2
            jp c,th_shots
            jp th_touch
; ---------------------------------------------------------------- an eel: fills itself up, and lets go.  On land it runs along the floor: jump.  In water it is everywhere near
.eel:       ld a,(ix+9)
            or a
            jr nz,.fills
            ld bc,56*256+24
            call hnear
            jr nc,.slips
            ld (ix+9),1
            ld a,F_CRACKLE
            call sfx
.slips:     jp th_touch
.fills:     inc (ix+9)
            cp SPARKS
            jr c,.slips
            jr nz,.runs
            ld a,F_BOOM
            call sfx
            ld a,SPARKS
.runs:      cp SPENT
            jr nc,.rests
            ld a,(hwet)
            or a
            jr z,.land
            ld bc,36*256+30
            call hnear
            call c,hurt
            jr .slips
.land:      ld a,(hmode)
            or a
            jr nz,.slips
            ld hl,(hy)
            ld e,(ix+3)
            ld d,(ix+4)
            call apart
            cp 8
            jr nc,.slips
            call far
            ld b,a
            ld hl,(hx)
            ld de,(bx)
            call apart
            sub b
            jr nc,.pos
            neg
.pos:       cp 7
            call c,hurt
            jr .slips
.rests:     cp FULL
            jr c,.slips
            ld (ix+9),0
            jr .slips
; ----------------------------------------------------------------
; Which way is she?
facing:     ld hl,(bx)
            ld de,(hx)
            call apart
            ld a,(sidebit)
            xor 1
            ld (ix+7),a
            ret
turns:      ld a,(ix+7)
            xor 1
            ld (ix+7),a
            ret
; How far have the sparks run?
far:        ld a,(ix+9)
            sub SPARKS-2
            add a,a
            add a,a
            ret
; How high is the diver?  -> DE
high:       ld a,(ix+9)
            ld e,a
            ld d,0
            ld hl,ARC
            add hl,de
            ld e,(hl)
            ret
ARC:        db 0,3,6,8,10,12,13,15,16,17,17,18,18,18,17,17,16,15,13,12,10,8,6,3,1,0,0
; Through the water, DE dots or rows; not out of it (turned, there is none: then through the air)
swim_x:     ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            push hl
            ld e,(ix+3)
            ld d,(ix+4)
            dec de
            dec de
            dec de
            dec de
            call swims
            pop hl
            ret c
            ld (ix+1),l
            ld (ix+2),h
            ret
swim_y:     ld l,(ix+3)
            ld h,(ix+4)
            add hl,de
            push hl
            bit 7,d
            ld de,-1
            jr z,.dn
            ld de,-14
.dn:        add hl,de
            ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call swims
            pop hl
            ret c
            ld (ix+3),l
            ld (ix+4),h
            ret
swims:      call cellat
            ld l,a
            ld a,(warm)
            or a
            ld a,l
            jp nz,stops
            cp 4
            ret z
            cp 2
            ret z
            scf
            ret
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.crab
            dec a
            jr z,.light
            dec a
            jp z,.drip
            cp 5
            jp z,.eel
; ---- the diver
            ld a,(ix+9)
            or a
            jr nz,.flies
            ld a,(ix+5)
            rrca
            rrca
            and 2
            ld hl,A_DIVER
            jp dr_idx
.flies:     push bc
            push de
            call high
            ex de,hl
            pop de
            push de
            ex de,hl
            or a
            sbc hl,de
            ex de,hl
            ld hl,A_DIVER+2
            push ix
            push bc
            push de
            call draw
            pop de
            pop bc
            pop ix
            pop hl
            pop bc
            ld a,(ix+9)             ; his air, under him
            cp LEAPS/2
            ret nc
            ld hl,6
            add hl,de
            ex de,hl
            ld hl,A_PUFF
            jp draw
; ---- the crab
.crab:      ld a,(ix+9)
            or a
            jr nz,.over
            ld a,(ix+5)
            rrca
            and 2
            ld hl,A_CRAB
            jp dr_idx
.over:      bit 1,(ix+5)
            jr z,.ov
            cp SLIDES
            jr c,.ov
            inc bc                  ; it struggles
.ov:        ld hl,A_OVER
            jp draw
; ---- the light, and what is behind it
.light:     ld a,(ix+9)
            or a
            jr z,.only
            cp DARK-4
            jr nc,.only
            ld a,(ix+7)
            add a,a
            and 2
            ld hl,A_ANGLER
            jp dr_idx
.only:      dec de
            dec de
            dec de
            dec de
            ld hl,A_LURE
            jp draw
; ---- what drips
.drip:      ld a,(ix+9)
            cp LIES
            ld hl,A_DRIP
            jp c,draw
            jr z,.pool
            ld a,(ix+5)
            cp 8
            ld hl,A_RISE
            jp c,draw
            cp 44
            jp nc,draw
            ld hl,A_STANDS
            jp draw
.pool:      ld hl,A_POOL
            jp draw
; ---- the eel
.eel:       push bc
            push de
            ld a,(ix+9)
            or a
            jr z,.dim
            cp SPENT
            jr nc,.dim
            cp SPARKS
            jr nc,.lit
            and 2
            jr .e1
.lit:       ld a,2
            jr .e1
.dim:       xor a
.e1:        ld hl,A_EEL
            push ix
            call dr_idx
            pop ix
            pop de
            pop bc
            ld a,(ix+9)
            cp SPARKS
            ret c
            cp SPENT
            ret nc
            call far
            ld l,a
            ld h,0
            push hl
            push bc
            push de
            add hl,bc
            ld b,h
            ld c,l
            ld hl,A_SPARK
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
            ld hl,A_SPARK+2
            jp draw
            assert $ <= CASTCODE+CASTLEN
