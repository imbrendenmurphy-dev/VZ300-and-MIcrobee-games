; =====================================================================
;  Those who work in the Kitchens: a rat, a cleaver, a meat hook, the scullion, the pepper pot.  (What a cast is: cast_dead.asm.  Their drawings: tools/cookfolk.py.)
;  Kinds, as in the other casts: 1 on a floor, 2 in the air, 3 under a ceiling, 7 and 8 on a floor
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 4,4,5, 6,5,4, 5,5,4, 0,0,0, 0,0,0, 0,0,0, 7,6,6, 5,5,5
STEALS      equ 10                  ; the rat: so much wax at once
AIMED       equ 13                   ; the cleaver: until then it shivers over her head; then it comes down,
INTHERE     equ 40                  ; sticks in the floor,
OUTOFIT     equ 86                  ; and goes up again
ALOFT       equ 104
HANGS       equ 44
LONGEST     equ 40                  ; the hook's chain: two rows each
FALLEN      equ 9                   ; the scullion: his plates lie there,
BARE        equ 22                  ; and then he has none
SNEEZES     equ 10                  ; the pepper pot: until then it shakes
SETTLED     equ 46
FILLED      equ 90
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.pepper
            cp 7
            jp z,.scullion
            cp 2
            jp z,.cleaver
            jp nc,.hook
; ---------------------------------------------------------------- the rat: takes wax and runs.  Whoever has none is bitten.  Cut down, it gives back what it took: (ix+9)
            ld a,(ix+5)
            and 15
            jr nz,.runs
            ld bc,88*256+20
            call hnear
            jr nc,.runs
            call facing
            ld a,(ix+9)
            or a
            call nz,turns
.runs:      ld a,(ix+9)
            or a
            jr nz,.off
            bit 0,(ix+5)            ; (with its loot it is twice as quick)
            jr z,.near
.off:       call ahead
            jr nc,.near
            ld a,(ix+9)             ; (cornered, it stays there)
            or a
            call z,turns
.near:      ld a,(ix+9)
            or a
            jr nz,.loot
            ld bc,9*256+9
            call hnear
            jr nc,.loot
            ld a,(hinv)
            or a
            jr nz,.loot
            ld hl,(wax)
            ld a,h
            or l
            jr z,.bites
            ld de,STEALS
            or a
            sbc hl,de
            ld a,STEALS
            jr nc,.took
            add a,l
            ld hl,0
.took:      ld (wax),hl
            ld (ix+9),a
            call panel_make
            ld a,F_GLANCE
            call sfx
            call facing
            jp turns
.bites:     call hurt
.loot:      ld a,(ix+9)
            push af
            call th_shots
            pop af
            or a
            ret z
            ld e,a
            ld a,(ix+0)
            dec a
            ret z
            ld d,0
            ld hl,(wax)
            add hl,de
            ld de,999
            call atmost
            ld (wax),hl
            call panel_make
            ld a,F_WAX
            jp sfx
; ---------------------------------------------------------------- a cleaver: over her head, and down.  Its edge turns a blow, until it is stuck
.cleaver:   ld a,(ix+9)
            or a
            jr nz,.over
            ld bc,64*256+60
            call hnear
            ret nc
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 4
            jr nc,.follow
            ld hl,(hy)              ; straight above her, and high enough?
            ld de,(by)
            or a
            sbc hl,de
            jr c,.rise
            ld a,l
            cp 28
            jr c,.rise
            ld (ix+9),1
            ld a,F_CHAIN
            jp sfx
.follow:    ld a,(sidebit)
            or a
            ld de,3
            jr z,.fx
            ld de,-3
.fx:        call try_x
            ld hl,(hy)
            ld de,-34
            add hl,de
            ld de,(by)
            call apart
            cp 3
            jr c,.glances
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.fy
.rise:      ld de,-2
.fy:        call try_y
.glances:   ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+8),6
            ld a,F_GLANCE
            jp sfx
.over:      inc (ix+9)
            cp AIMED
            jr c,.glances
            jr nz,.o1
            ld a,F_SHOT
            call sfx
            ld a,AIMED
.o1:        cp INTHERE
            jr nc,.stuck
            ld b,6
            ld l,(ix+3)
            ld h,(ix+4)
.down:      inc hl
            ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call cellat
            ex de,hl
            cp 2
            jr z,.hits
            call stops
            jr c,.hits
            djnz .down
            ld (ix+3),l
            ld (ix+4),h
.blade:     ld bc,8*256+13
            call hnear
            call c,hurt
            jr .glances
.hits:      ld (ix+3),l
            ld (ix+4),h
            ld (ix+9),INTHERE
            ld a,F_LAND
            call sfx
            jr .blade
.stuck:     cp OUTOFIT
            jp c,th_shots
            cp ALOFT
            jr nc,.again
            ld de,-2
            call try_y
            jp th_shots
.again:     ld (ix+9),0
            ret
; ---------------------------------------------------------------- a meat hook: takes her up with it.  At the roof it hurts; before that she may strike or jump.  (ix+9) its chain, (ix+7) 0 waits, 1 comes down, 2 has her, 3 goes up without her
.hook:      ld l,(ix+9)
            ld h,0
            add hl,hl
            ld de,(by)
            add hl,de
            ld (by),hl
            ld a,(ix+7)
            or a
            jr nz,.busy
            ld bc,22*256+70
            call hnear
            ret nc
            ld hl,(hy)
            ld de,(by)
            or a
            sbc hl,de
            ret c
            ld a,(hmode)
            cp 2
            ret nc
            ld (ix+7),1
            ld (ix+5),0
            ld a,F_CHAIN
            jp sfx
.busy:      dec a
            jr nz,.has
            ld bc,10*256+11
            call hnear
            jr nc,.lower
            ld a,(hmode)
            cp 2
            jr nc,.lower
            ld (ix+7),2
            ld (ix+5),0
            ld a,F_PIKE
            jp sfx
.lower:     ld a,(ix+9)
            cp LONGEST
            jr nc,.empty
            ld hl,(hy)              ; low enough for her: it goes no further
            ld de,-9
            add hl,de
            ld de,(by)
            or a
            sbc hl,de
            jr c,.empty
            ld hl,(by)
            ld de,8
            add hl,de
            ex de,hl
            ld hl,(bx)
            call cellat
            call stops
            jr c,.empty
            inc (ix+9)
            inc (ix+9)
            jp th_shots
.empty:     ld a,(ix+5)             ; it hangs there for a while
            cp HANGS
            jp c,th_shots
            ld (ix+7),3
            jp th_shots
.has:       dec a
            jr nz,.climbs
            ld a,(atkt)
            or a
            jr nz,.lets
            ld a,(jbuf)
            or a
            jr z,.hoists
            xor a
            ld (jbuf),a
            ld hl,$FA80
            ld (hvy),hl
            ld a,F_JUMP
            call sfx
.lets:      ld (ix+7),3
            jp th_shots
.hoists:    ld hl,(bx)
            ld (hx),hl
            ld a,(ix+9)
            cp 2
            jr c,.roof
            dec (ix+9)
            ld hl,(by)
            ld de,12
            add hl,de
            ld (hy),hl
            ld hl,0
            ld (hvy),hl
            ld a,1
            ld (hmode),a
            ret
.roof:      ld (ix+7),3
            jp hurt
.climbs:    ld a,(ix+9)
            or a
            jr z,.home
            dec (ix+9)
            jp th_shots
.home:      ld a,(ix+5)             ; (a moment's peace)
            cp 60
            jp c,th_shots
            ld (ix+7),0
            jp th_shots
; ---------------------------------------------------------------- the scullion: struck, he drops his plates on whoever struck him; and then he only runs
.scullion:  ld a,(ix+9)
            or a
            jr nz,.falls
            ld a,(ix+5)
            and 31
            jr nz,.totter
            ld bc,80*256+20
            call hnear
            call c,facing
.totter:    ld a,(ix+5)
            and 3
            jr nz,.t1
            call ahead
            call c,turns
.t1:        ld bc,9*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+8),7
            ld (ix+9),1
            call facing
            ld a,F_CRACKLE
            jp sfx
.falls:     cp BARE
            jr nc,.flees
            inc (ix+9)
            cp FALLEN
            ret c
            jr nz,.lie
            ld a,F_BOOM
            call sfx
.lie:       call plates
            ld de,(bx)
            push de
            add hl,de
            ld (bx),hl
            ld bc,10*256+9
            call hnear
            call c,hurt
            pop hl
            ld (bx),hl
            ret
.flees:     ld a,(ix+5)
            and 7
            jr nz,.f1
            call facing
            call turns
.f1:        call ahead
            jp th_shots
; ---------------------------------------------------------------- the pepper pot: whoever stands in its cloud sneezes, and strikes nobody.  It does not hurt; what else is there does
.pepper:    ld a,(ix+9)
            or a
            jr nz,.shakes
            ld bc,30*256+20
            call hnear
            jp nc,th_shots
            ld (ix+9),1
            ld a,F_CRACKLE
            call sfx
            jp th_shots
.shakes:    inc (ix+9)
            cp SNEEZES
            jp c,th_shots
            jr nz,.s1
            ld a,F_WIND
            call sfx
            ld a,SNEEZES
.s1:        cp SETTLED
            jr nc,.settled
            ld bc,20*256+16
            call hnear
            jp nc,th_shots
            xor a
            ld (atkt),a
            ld a,(ix+5)
            and 15
            ret nz
            ld a,(hmode)
            cp 2
            ret nc
            ld a,1
            ld (hmode),a
            ld hl,$FE00
            ld (hvy),hl
            ld a,3
            ld (hknock),a
            ld hl,(hx)
            ld de,(bx)
            call apart
            ld a,(sidebit)
            or a
            ld a,4
            jr z,.w
            ld a,-4
.w:         ld (hvx),a
            ld a,F_LAND
            jp sfx
.settled:   cp FILLED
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
; Where do his plates lie?  -> HL dots from him
plates:     ld hl,16
            ld a,(ix+7)
            or a
            ret z
            ld hl,-16
            ret
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.rat
            dec a
            jp z,.cleaver
            dec a
            jp z,.hook
            cp 5
            jp z,.pepper
; ---- the scullion, and his plates
            ld a,(ix+9)
            cp BARE
            ld a,(ix+5)
            jr nc,.quick
            rrca
            rrca
.quick:     and 2
            call .him
            ld a,(ix+9)
            cp BARE
            ret nc
            cp FALLEN
            jr nc,.shards
            or a
            jr z,.pile
            push af                 ; they go over, toward her
            ld l,a
            ld h,0
            add hl,hl
            ld a,(ix+7)
            or a
            jr z,.p1
            ex de,hl
            push hl
            ld hl,0
            or a
            sbc hl,de
            pop de
.p1:        add hl,bc
            ld b,h
            ld c,l
            pop af
.pile:      ld l,a                  ; (the further, the lower)
            ld h,0
            add hl,hl
            push de
            ld de,-17
            add hl,de
            pop de
            add hl,de
            ex de,hl
            ld hl,A_PLATES
            jp draw
.shards:    push de
            call plates
            pop de
            add hl,bc
            ld b,h
            ld c,l
            ld hl,A_SHARDS
            jp draw
.him:       ld hl,A_SCULLION
            jp kept
; ---- the rat, and what it has
.rat:       ld a,(ix+5)
            rrca
            and 2
            bit 0,(ix+7)
            jr z,.r1
            add a,4
.r1:        ld hl,A_RAT
            call kept
            ld a,(ix+9)
            or a
            ret z
            ld hl,-6
            add hl,de
            ex de,hl
            ld hl,A_WAX
            jp draw
; ---- the cleaver
.cleaver:   ld a,(ix+9)
            or a
            ld l,0
            jr z,.hovers
            cp INTHERE
            jr nc,.cl
            cp AIMED
            jr nc,.cl
            bit 0,a                 ; it shivers
            jr z,.cl
            inc bc
            jr .cl
.hovers:    ld a,(ix+5)
            rrca
            rrca
            and 2
            ld l,a
.cl:        ld a,l
            ld hl,A_CLEAVER
            jp dr_idx
; ---- the hook, below its chain
.hook:      ld l,(ix+9)
            ld h,0
            add hl,hl
            add hl,de
            ex de,hl
            ld hl,A_MEATHOOK
            call kept.whole
            ld hl,-4
            add hl,de
            ex de,hl
            ld a,(ix+9)
            srl a
            srl a
            ret z
.rung:      ld hl,-8                ; up to the roof
            add hl,de
            ex de,hl
            push af
            ld hl,A_RUNG
            call kept.whole
            pop af
            dec a
            jr nz,.rung
            ret
; ---- the pepper pot
.pepper:    ld a,(ix+9)
            cp SNEEZES
            jr nc,.p2
            and 2
            jr .p3
.p2:        cp SETTLED
            ld a,2
            jr c,.p3
            xor a
.p3:        ld hl,A_PEPPER
            call kept
            ld a,(ix+9)
            cp SNEEZES
            ret c
            cp SETTLED
            ret nc
            bit 1,a                 ; it hangs in the air, and never still
            jr z,.c1
            inc bc
            dec de
.c1:        dec de
            ld hl,A_CLOUD
            jp draw
; Draws, and keeps BC, DE, IX.  A = which of them
kept:       push ix
            push bc
            push de
            call dr_idx
            jr .back
.whole:     push ix
            push bc
            push de
            call draw
.back:      pop de
            pop bc
            pop ix
            ret
            assert $ <= CASTCODE+CASTLEN
