; =====================================================================
;  Those who keep the Outer Wall: a cannonball, a raven, bats, an archer, the north wind.  (What a cast is: cast_dead.asm.  Their drawings: tools/wallfolk.py.)
;  Kinds, as in the other casts: 1 on a floor, 2 in the air, 3 under a ceiling, 7 and 8 on a floor
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 5,2,5, 5,5,4, 5,6,3, 0,0,0, 0,0,0, 0,0,0, 7,5,6, 6,5,5
CAWS        equ 13                   ; the raven: until then it calls; then it comes down,
SKIMS       equ 25                  ; goes along the floor,
RISES       equ 31                  ; and is up again
PERCHED     equ 42
RESTED      equ 74
WEARY       equ 130                 ; the bats: then they go home
DRAWN       equ 12                  ; the archer: draws his bow; shoots at the sky;
AWAY        equ 24                  ; there it comes, and it goes no further until it has come down
SHOTAT      equ 25
READY       equ 56
CHEEKS      equ 14                  ; the wind: until then it breathes in, then it blows,
BLOWN       equ 56                  ; then it has to wait
AGAIN       equ 84
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.wind
            cp 7
            jp z,.archer
            cp 2
            jp z,.raven
            jp nc,.bats
; ---------------------------------------------------------------- a cannonball: rolls to and fro.  A blow does not cut it, but sends it off, twice as quick; at the end of its floor it breaks, and whoever is in its way goes with it
            ld a,(ix+9)
            or a
            jr nz,.sent
            call ahead
            call c,turns
            ld bc,8*256+8
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+8),6
            ld (ix+9),1
            call facing
            call turns
            ld a,F_GLANCE
            jp sfx
.sent:      call ahead
            call nc,ahead
            jr nc,.bowls
            ld a,F_BOOM
            call sfx
            jp ent_dies
.bowls:     ld iy,ents
            ld b,ENTS
.bo:        push bc
            ld a,(iy+0)
            dec a
            cp 3
            jr c,.b1                ; (1 to 3, 7 and 8 live)
            cp 6
            jr c,.bn
            cp 8
            jr nc,.bn
.b1:        ld a,iyl
            cp ixl
            jr z,.bn
            ld l,(iy+1)
            ld h,(iy+2)
            ld de,(bx)
            call apart
            cp 10
            jr nc,.bn
            ld l,(iy+3)
            ld h,(iy+4)
            ld de,(by)
            call apart
            cp 14
            jr nc,.bn
            push ix
            push iy
            push iy
            pop ix
            call ent_dies
            pop iy
            pop ix
.bn:        pop bc
            ld de,ESIZE
            add iy,de
            djnz .bo
            ret
; ---------------------------------------------------------------- a raven: calls, and comes down on her in a long curve
.raven:     ld a,(ix+9)
            or a
            jr nz,.on
            ld bc,90*256+56
            call hnear
            jp nc,.bob
            call facing
            ld hl,(hy)              ; too high up for it, or too near?
            ld de,(by)
            or a
            sbc hl,de
            jr c,.up
            ld a,l
            cp 20
            jr c,.up
            cp 38
            jr c,.dive
            ld de,2
            jr .ud
.up:        ld de,-2
.ud:        call try_y
            jp th_touch
.dive:      ld (ix+9),1
            ld a,F_OWL
            call sfx
            jp th_touch
.bob:       ld a,(ix+5)
            and 7
            jp nz,th_touch
            bit 3,(ix+5)
            ld de,1
            jr z,.b
            ld de,-1
.b:         call try_y
            jp th_touch
.on:        inc (ix+9)
            cp CAWS
            jp c,th_touch
            cp PERCHED
            jr c,.flies
            cp RESTED
            jr c,.bob
            ld (ix+9),0
            jp th_touch
.flies:     push af
            ld de,4
            ld a,(ix+7)
            or a
            jr z,.fx
            ld de,-4
.fx:        call try_x
            pop af
            cp RISES
            ld de,-2
            jr nc,.fy
            cp SKIMS
            jp nc,th_touch
            ld hl,(hy)              ; (head-high: it goes over whoever ducks)
            ld de,-15
            add hl,de
            ld de,(by)
            or a
            sbc hl,de
            jp c,th_touch
            ld a,l
            cp 3
            ld de,3
            jr nc,.fy
            ld de,1
.fy:        call try_y
            jp th_touch
; ---------------------------------------------------------------- bats: whoever walks on by below them does not wake them; a stroke or a jump does
.bats:      ld a,(ix+9)
            or a
            jr nz,.awake
            ld bc,46*256+80
            call hnear
            jp nc,th_shots
            ld a,(atkt)
            ld hl,hmode
            or (hl)
            jp z,th_shots
            ld (ix+9),1
            ld a,F_CRACKLE
            call sfx
            jp th_shots
.awake:     cp WEARY
            jr nc,.homeward
            inc (ix+9)
            bit 0,(ix+5)
            jr nz,.bz
            ld hl,(hx)              ; to and fro about her
            ld de,(bx)
            call apart
            ld a,(sidebit)
            or a
            ld de,3
            jr z,.bx
            ld de,-3
.bx:        call try_x
            jp th_touch
.bz:        ld a,(ix+5)             ; and up and down
            and 16
            ld de,-20
            jr nz,.bh
            ld de,-5
.bh:        ld hl,(hy)
            add hl,de
            ld de,(by)
            call apart
            cp 2
            jp c,th_touch
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.by
            ld de,-2
.by:        call try_y
            jp th_touch
.homeward:  ld l,(ix+3)
            ld h,(ix+4)
            push hl
            ld de,-2
            call try_y
            pop hl
            ld a,l                  ; (as high as it goes?)
            cp (ix+3)
            jp nz,th_touch
            ld (ix+9),0
            jp th_touch
; ---------------------------------------------------------------- an archer: shoots at the sky, and it comes down where she is.  There is one arrow in the air, and one only
.archer:    ld a,(ix+9)
            or a
            jr nz,.aims
            ld bc,100*256+60
            call hnear
            jp nc,th_touch
            call facing
            ld (ix+9),1
            jp th_touch
.aims:      cp SHOTAT
            jr z,.falls
            inc (ix+9)
            cp DRAWN
            jr z,.shoots
            cp AWAY
            jr z,.above
            cp READY
            jp c,th_touch
            ld (ix+9),0
            jp th_touch
.shoots:    ld a,F_SHOT
            call sfx
            jp th_touch
.above:     ld hl,(hx)              ; as high over her as there is room
            ld (ax_),hl
            ld de,(hy)
            ld b,12
.hi:        push hl
            ld hl,-4
            add hl,de
            ex de,hl
            pop hl
            call cellat
            call stops
            jr c,.roof
            djnz .hi
.roof:      ld hl,4
            add hl,de
            ld (ay_),hl
            ld a,ixl
            ld (whose),a
            jp th_touch
.falls:     ld a,(whose)
            cp ixl
            jr nz,.gone
            ld hl,(ay_)
            ld de,4
            add hl,de
            ld (ay_),hl
            ex de,hl
            ld hl,(ax_)
            call cellat
            cp 2
            jr z,.lands
            call stops
            jr c,.lands
            ld hl,(bx)              ; does it hit her?
            push hl
            ld hl,(by)
            push hl
            ld hl,(ax_)
            ld (bx),hl
            ld hl,(ay_)
            ld (by),hl
            ld bc,5*256+8
            call hnear
            jr nc,.not
            call hurt
            ld a,255
            ld (whose),a
.not:       pop hl
            ld (by),hl
            pop hl
            ld (bx),hl
            jp th_touch
.lands:     ld a,F_LAND
            call sfx
            ld a,255
            ld (whose),a
.gone:      ld (ix+9),SHOTAT+1
            jp th_touch
; ---------------------------------------------------------------- the north wind: blows her back where she came from.  It does not hurt, and it goes over whoever ducks
.wind:      ld a,(ix+9)
            or a
            jr nz,.breath
            ld bc,72*256+24
            call hnear
            jp nc,th_shots
            call facing
            ld (ix+9),1
            jp th_shots
.breath:    inc (ix+9)
            cp CHEEKS
            jp c,th_shots
            jr nz,.w1
            ld a,F_WIND
            call sfx
            ld a,CHEEKS
.w1:        cp BLOWN
            jr c,.blows
            cp AGAIN
            jp c,th_shots
            ld (ix+9),0
            jp th_shots
.blows:     and 15
            ld a,F_WIND
            call z,sfx
            ld a,(hcurl)
            or a
            jp nz,th_shots
            ld bc,68*256+18
            call hnear
            jp nc,th_shots
            ld a,(hmode)
            cp 2
            jp nc,th_shots
            ld hl,(hx)              ; in front of it?
            ld de,(bx)
            call apart
            ld a,(sidebit)
            cp (ix+7)
            jp nz,th_shots
            or a
            ld de,3
            jr z,.w2
            ld de,-3
.w2:        call hstep
            jp th_shots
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
whose:      db 255                  ; the arrow: whose, and where
ax_:        dw 0
ay_:        dw 0
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.iron
            dec a
            jr z,.raven
            dec a
            jp z,.bats
            cp 5
            jp z,.wind
; ---- the archer, and his arrow
            ld a,(ix+7)
            add a,a
            ld hl,A_ARCHER
            call kept
            ld a,(ix+9)
            cp SHOTAT
            jr z,.down
            cp DRAWN
            ret c
            cp DRAWN+5
            ret nc
            sub DRAWN-3             ; on its way up
            add a,a
            add a,a
            add a,a
            cpl
            ld l,a
            ld h,255
            add hl,de
            ex de,hl
            ld hl,6
            bit 0,(ix+7)
            jr z,.a1
            ld hl,-6
.a1:        add hl,bc
            ld b,h
            ld c,l
            ld hl,A_ARROW
            jp draw
.down:      ld a,(whose)
            cp ixl
            ret nz
            ld bc,(ax_)
            ld de,(ay_)
            ld hl,A_ARROW
            jp draw
; ---- the cannonball
.iron:      ld a,(ix+5)
            bit 0,(ix+9)
            jr nz,.i1
            rrca
.i1:        and 2
            ld hl,A_IRON
            jp dr_idx
; ---- the raven: its wings beat, except when it comes down
.raven:     ld a,(ix+9)
            cp CAWS
            jr c,.r1
            cp SKIMS
            ld a,2
            jr c,.r2
.r1:        ld a,(ix+5)
            rrca
            and 2
.r2:        bit 0,(ix+7)
            jr z,.r3
            add a,4
.r3:        ld hl,A_RAVEN
            jp dr_idx
; ---- the bats
.bats:      ld a,(ix+9)
            or a
            ld hl,A_ROOST
            jp z,draw
            ld a,(ix+5)
            and 2
            ld hl,A_BATS
            jp dr_idx
; ---- the wind
.wind:      ld a,(ix+9)
            cp CHEEKS
            jr c,.still
            cp BLOWN
            jr nc,.w0
            ld a,(ix+7)
            add a,a
            ld hl,A_BLOWS
            call kept
            ld a,(ix+5)             ; it goes over the floor, and away
            and 7
            add a,a
            add a,a
            add a,a
            add a,14
            ld l,a
            ld h,0
            bit 0,(ix+7)
            jr z,.g1
            cpl
            ld l,a
            ld h,255
.g1:        add hl,bc
            ld b,h
            ld c,l
            ld hl,-6
            add hl,de
            ex de,hl
            ld hl,A_GUST
            jp draw
.still:     and 2                   ; (it trembles, breathing in)
            jr z,.w0
            inc bc
.w0:        ld hl,A_WINDHEAD
            jp draw
; Draws, and keeps BC, DE, IX.  A = which of them
kept:       push ix
            push bc
            push de
            call dr_idx
            pop de
            pop bc
            pop ix
            ret
            assert $ <= CASTCODE+CASTLEN
