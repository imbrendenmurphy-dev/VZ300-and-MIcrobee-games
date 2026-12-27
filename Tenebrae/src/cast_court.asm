; =====================================================================
;  The Lord's court, in the Throne: a courtier, the crown, a banner, the jester, a chair.  (What a cast is: cast_dead.asm.  Their drawings: tools/courtfolk.py.)
;  Kinds, as in the other casts: 1 on a floor, 2 in the air, 3 under a ceiling, 7 and 8 on a floor
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 7,5,6, 7,3,10, 6,6,4, 0,0,0, 0,0,0, 0,0,0, 9,5,8, 6,5,7
BOWS        equ 60                  ; the courtier: so long he stays down
HEAVY       equ 46                  ; the crown: so long it can be borne; then it hurts,
THROWN      equ 48                  ; and flies off,
ALOFT       equ 60                  ; and hangs there
SEEKS       equ 100
STIRS       equ 44                  ; the banner: its eye is shut until then, stirs,
OPENS       equ 56                  ; is open,
SHUTS       equ 88                  ; and shuts
LANDED      equ 40                  ; the jester: then he has the ball again
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.chair
            cp 7
            jp z,.jester
            cp 2
            jp z,.crown
            jp nc,.banner
; ---------------------------------------------------------------- a courtier: whoever bows to him is bowed to.  While he is down he hurts nobody and can be cut; upright he turns every blow but the censer's
            ld a,(ix+9)
            or a
            jr z,.stands
            dec (ix+9)
            jp th_shots
.stands:    ld bc,40*256+20
            call hnear
            jr nc,.strolls
            call facing
            ld a,(hcurl)
            or a
            jr z,.strolls
            ld (ix+9),BOWS
            ld a,F_CURL
            jp sfx
.strolls:   ld a,(ix+5)
            and 3
            jr nz,.c1
            call ahead
            call c,turns
.c1:        ld bc,9*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld a,(arm)
            cp 2
            jp z,th_cuts
            ld (ix+8),6             ; his coat takes half of it.  (Until 1.4 all of it: whoever did not know about bowing never got past him)
            ld a,F_GLANCE
            call sfx
            call strength
            srl a
            ld c,a
            call pop_num
            ld a,(ix+6)
            sub c
            ld (ix+6),a
            jp z,ent_dies
            jp c,ent_dies
            ret
; ---------------------------------------------------------------- the crown: wants a head.  Whoever has it on cannot jump, and cannot bear it long.  Bow, and it falls off
.crown:     ld a,(ix+9)
            or a
            jp nz,.on
            ld bc,80*256+60
            call hnear
            jp nc,.bob
            ld hl,(hx)
            ld de,(bx)
            call apart
            ld b,a
            cp 3
            jr c,.cx
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.cx1
            ld de,-2
.cx1:       push bc
            call try_x
            pop bc
.cx:        ld hl,(hy)              ; over her, and then down on her
            ld de,-28
            ld a,b
            cp 8
            jr nc,.cy
            ld de,-16
.cy:        add hl,de
            ld e,(ix+3)
            ld d,(ix+4)
            push bc
            call apart
            pop bc
            ld c,a
            cp 3
            jr c,.level
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.cy1
            ld de,-2
.cy1:       push bc
            call try_y
            pop bc
.level:     ld a,b
            cp 5
            jp nc,th_shots
            ld a,c
            cp 4
            jp nc,th_shots
            ld hl,(hy)              ; (it was over her, not on the way there)
            ld de,-24
            add hl,de
            ld e,(ix+3)
            ld d,(ix+4)
            or a
            sbc hl,de
            jp nc,th_shots
            ld a,(hmode)
            ld hl,hcurl
            or (hl)
            jp nz,th_shots
            ld (ix+9),1
            ld a,F_CHAIN
            jp sfx
.on:        cp THROWN
            jr nc,.off
            inc (ix+9)
            ld hl,(hx)
            ld (ix+1),l
            ld (ix+2),h
            ld hl,(hy)
            ld de,-15
            add hl,de
            ld (ix+3),l
            ld (ix+4),h
            xor a
            ld (jbuf),a
            ld hl,hvy+1             ; it holds her down
            bit 7,(hl)
            jr z,.held
            ld (hl),a
            dec hl
            ld (hl),a
.held:      ld a,(hcurl)
            or a
            jr nz,.drops
            ld a,(ix+9)
            cp HEAVY
            ret nz
            call hurt
.drops:     ld (ix+9),THROWN
            ld a,(hface)
            xor 1
            ld (ix+7),a
            ld a,F_GLANCE
            jp sfx
.off:       cp SEEKS
            jr nc,.again
            inc (ix+9)
            cp ALOFT
            jr nc,.bob
            ld de,2
            ld a,(ix+7)
            or a
            jr z,.o1
            ld de,-2
.o1:        call try_x
            ld de,1                 ; (low enough to be cut, but not under her ledge)
            bit 0,(ix+9)
            call nz,try_y
            jp th_shots
.again:     ld (ix+9),0
            ret
.bob:       ld a,(ix+5)
            and 7
            jp nz,th_shots
            bit 3,(ix+5)
            ld de,1
            jr z,.b
            ld de,-1
.b:         call try_y
            jp th_shots
; ---------------------------------------------------------------- one of his banners: while its eye is open, let nobody move
.banner:    ld bc,60*256+110
            call hnear
            jr c,.seen
            ld (ix+9),0
            jp th_shots
.seen:      inc (ix+9)
            ld a,(ix+9)
            cp STIRS
            jp c,th_shots
            jr nz,.b1
            ld a,F_CRACKLE
            call sfx
            jp th_shots
.b1:        cp OPENS
            jp c,th_shots
            cp SHUTS
            jr nc,.shut
            ld a,(hvx)
            ld hl,hmode
            or (hl)
            ld hl,atkt
            or (hl)
            jp z,th_shots
            ld a,(hinv)
            or a
            jp nz,th_shots
            ld a,F_SING
            call sfx
            call hurt
.shut:      ld (ix+9),0
            jp th_shots
; ---------------------------------------------------------------- the jester: throws in an arc to where she stands.  Strike it back, and it is his end.  There is one ball in the air, and one only
.jester:    ld a,(ix+9)
            or a
            jr nz,.thrown
            ld bc,100*256+30
            call hnear
            jp nc,th_touch
            call facing
            ld a,(ix+5)
            and 15
            jp nz,th_touch
            ld (ix+9),1
            ld a,ixl
            ld (whose),a
            xor a
            ld (back_),a
            ld hl,(bx)
            ld (jx_),hl
            ld hl,(by)
            ld de,-4
            add hl,de
            ld (jy_),hl
            ld hl,(hx)              ; so far, so fast: it is up for about sixteen
            ld de,(bx)
            call apart
            add a,8
            rrca
            rrca
            rrca
            rrca
            and 15
            ld l,a
            ld a,(sidebit)
            or a
            ld a,l
            jr z,.j1
            neg
.j1:        ld (jvx),a
            ld a,-4
            ld (jvy),a
            ld a,F_JUMP
            call sfx
            jp th_touch
.thrown:    inc (ix+9)
            cp LANDED
            jr c,.flies
            ld (ix+9),0
            jp th_touch
.flies:     ld a,(whose)
            cp ixl
            jp nz,th_touch
            ld a,(back_)
            or a
            jp nz,.comes
            ld a,(jvx)
            call sext_
            ld hl,(jx_)
            add hl,de
            ld (jx_),hl
            push hl
            ld a,(jvy)
            call sext_
            ld hl,(jy_)
            add hl,de
            ld (jy_),hl
            ex de,hl
            pop hl
            call cellat
            cp 2
            jr nz,.j2
            ld a,(jvy)              ; (a ledge only from above)
            rla
            ccf
            jr .j3
.j2:        call stops
.j3:        jr nc,.j4
            ld a,255
            ld (whose),a
            ld a,F_LAND
            call sfx
            jp th_touch
.j4:        bit 0,(ix+9)
            jr nz,.j5
            ld hl,jvy
            inc (hl)
.j5:        ld hl,(bx)
            push hl
            ld hl,(by)
            push hl
            ld hl,(jx_)
            ld (bx),hl
            ld hl,(jy_)
            ld (by),hl
            call cut
            jr nc,.hits
            ld a,1                  ; back to him
            ld (back_),a
            ld (ix+9),2
            ld a,F_GLANCE
            call sfx
            jr .done
.hits:      ld bc,7*256+9
            call hnear
            jr nc,.done
            call hurt
            ld a,255
            ld (whose),a
.done:      pop hl
            ld (by),hl
            pop hl
            ld (bx),hl
            jp th_touch
.comes:     ld hl,(bx)              ; struck, it finds him, from wherever it was
            ld de,(jx_)
            call apart
            cp 10
            jr c,.level_
            ld a,(sidebit)
            or a
            ld de,5
            jr z,.k1
            ld de,-5
.k1:        ld hl,(jx_)
            add hl,de
            ld (jx_),hl
.level_:    ld hl,(by)
            ld de,(jy_)
            call apart
            cp 3
            jr c,.k3
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.k2
            ld de,-2
.k2:        ld hl,(jy_)
            add hl,de
            ld (jy_),hl
.k3:        ld hl,(bx)
            ld de,(jx_)
            call apart
            cp 10
            jp nc,th_touch
            ld hl,(by)
            ld de,(jy_)
            call apart
            cp 14
            jp nc,th_touch
            ld a,255
            ld (whose),a
            jp ent_dies
; ---------------------------------------------------------------- a chair: stands there; then it runs under whoever comes by, and off with her, and at the end of the floor it stops.  Jump, or strike it
.chair:     ld a,(ix+9)             ; 0 stands, 1 runs, 2 has her, 3 rests
            or a
            jr nz,.runs
            ld bc,46*256+12
            call hnear
            jp nc,th_shots
            call facing
            ld (ix+9),1
            ld (ix+5),0
            ld a,F_CRACKLE
            call sfx
            jp th_shots
.runs:      dec a
            jr nz,.has
            call ahead
            call nc,ahead
            jr c,.rests
            ld bc,8*256+12
            call hnear
            jr nc,.r1
            ld a,(hmode)
            or a
            jr nz,.r1
            ld (ix+9),2
            ld a,F_LAND
            jp sfx
.r1:        ld a,(ix+5)
            cp 40
            jp c,th_shots
.rests:     ld (ix+9),3
            ld (ix+5),0
            jp th_shots
.has:       dec a
            jr nz,.resting
            ld a,(jbuf)
            ld hl,atkt
            or (hl)
            ld hl,hmode
            or (hl)
            jr nz,.rests
            call ahead
            call nc,ahead
            jr c,.tips
            ld l,(ix+1)             ; she goes where it goes, if there is room for her
            ld h,(ix+2)
            ld de,(hx)
            or a
            sbc hl,de
            ex de,hl
            call hstep
            ret nc
.tips:      ld (ix+9),3
            ld (ix+5),0
            jp hurt
.resting:   ld a,(ix+5)
            cp 60
            jp c,th_shots
            ld (ix+9),0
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
; A, signed -> DE
sext_:      ld e,a
            rla
            sbc a,a
            ld d,a
            ret
whose:      db 255                  ; the ball: whose, on its way back or not, where, how fast
back_:      db 0
jx_:        dw 0
jy_:        dw 0
jvx:        db 0
jvy:        db 0
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.courtier
            dec a
            jr z,.crown
            dec a
            jr z,.banner
            cp 5
            jr z,.chair
; ---- the jester, and his ball
            ld a,(ix+5)
            rrca
            rrca
            rrca
            and 2
            ld hl,A_JESTER
            call kept
            ld a,(ix+9)
            or a
            jr nz,.air
            ld hl,-14               ; from hand to hand
            add hl,de
            ex de,hl
            ld a,(ix+5)
            and 8
            add a,-4
            call offset
            jr .ball
.air:       ld a,(whose)
            cp ixl
            ret nz
            ld bc,(jx_)
            ld de,(jy_)
.ball:      ld hl,A_JBALL
            jp draw
; ---- a courtier
.courtier:  ld a,(ix+9)
            or a
            ld a,4
            jr nz,.c1
            ld a,(ix+5)
            rrca
            rrca
            and 2
.c1:        bit 0,(ix+7)
            jr z,.c2
            add a,6
.c2:        ld hl,A_COURTIER
            jp dr_idx
; ---- the crown, the banner
.crown:     ld hl,A_CROWN
            jp draw
.banner:    ld a,(ix+9)
            cp STIRS
            ld l,0
            jr c,.b1
            cp OPENS
            jr nc,.b2
            and 2                   ; it stirs
            jr .b1a
.b2:        ld a,2
            jr .b1a
.b1:        ld a,l
.b1a:       ld hl,A_BANNER
            jp dr_idx
; ---- a chair
.chair:     ld a,(ix+9)
            dec a
            cp 2
            ld a,0
            jr nc,.h1
            ld a,(ix+5)
            and 2
.h1:        bit 0,(ix+7)
            jr z,.h2
            add a,4
.h2:        ld hl,A_CHAIR
            jp dr_idx
; BC goes A on
offset:     push de
            call sext_
            ld h,b
            ld l,c
            add hl,de
            ld b,h
            ld c,l
            pop de
            ret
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
