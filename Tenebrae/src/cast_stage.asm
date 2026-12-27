; =====================================================================
;  Those who live in the Theatre: a pantomime horse, a puppet, the limelight, a tragedian, a devil under the boards.  (What a cast is: cast_dead.asm.  Their drawings: tools/stagefolk.py.)
;  Kinds, as in the other casts: 1 on a floor, 2 in the air, 3 under a ceiling, 7 and 8 on a floor
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 7,6,4, 5,5,3, 0,0,0, 0,0,0, 0,0,0, 0,0,0, 6,7,5, 7,5,5
SPLIT       equ 8                   ; so much life, and the horse comes apart
APART       equ 48                  ; how far its halves run
DIES        equ 64                  ; the tragedian: struck, he staggers; from LIES on he lies there; at UP he gets up again
LIES        equ 72
UP          equ 124
RISES       equ 12                  ; the devil: out of the trap, away again
SINKS       equ 41
SHUT        equ 47
DEVH        equ 18
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.devil
            cp 7
            jp z,.actor
            cp 2
            jp z,.puppet
            jp nc,.light
; ---------------------------------------------------------------- the horse: prances.  (ix+9) 0 whole, else how far each half is from the middle; then (ix+7) 0 they run apart, 1 together again
            ld a,(ix+9)
            or a
            jr nz,.halves
            ld bc,70*256+20         ; it turns to her now and then
            call hnear
            jr nc,.prance
            ld a,(ix+5)
            and 63
            call z,facing
.prance:    ld a,(ix+5)
            and 3
            jr z,.hh
            call ahead
            jr nc,.hh
            ld a,(ix+7)
            xor 1
            ld (ix+7),a
            jr .hh
.halves:    bit 0,(ix+7)
            jr nz,.back
            cp 6                    ; together again: they get their breath back first
            jr nz,.runs
            ld a,(ix+5)
            cp 26
            jr c,.hh
            ld a,6
.runs:
            add a,3
            ld (ix+9),a
            cp APART
            jr nc,.turn
            ld e,a
            ld d,0
            call .footing
            jr c,.turn
            ld a,(ix+9)
            neg
            ld e,a
            ld d,$FF
            call .footing
            jr nc,.hh
.turn:      ld (ix+7),1
            jr .hh
.back:      sub 3
            jr nc,.b1
            xor a
.b1:        cp 7
            jr nc,.b2
            ld (ix+7),0
            ld (ix+5),0
            ld a,6
.b2:        ld (ix+9),a
.hh:        ld a,(ix+9)             ; both halves hurt, and either can be cut
            or a
            jr nz,.d
            ld a,7
.d:         ld e,a
            ld d,0
            call .half
            ld a,(ix+0)
            dec a
            ret nz
            ld a,e
            neg
            ld e,a
            ld d,$FF
            call .half
            ld a,(ix+0)
            dec a
            or (ix+9)
            ret nz
            ld a,(ix+6)
            cp SPLIT+1
            ret nc
            ld (ix+9),7
            ld (ix+7),0
            ld a,F_GONE
            jp sfx
.half:      push de
            ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            ld (bx),hl
            ld a,(ix+9)             ; (running home they are out of breath, and hurt nobody)
            or a
            jr z,.hurts
            cp 6
            jr z,.breath
            bit 0,(ix+7)
            jr z,.hurts
.breath:
            call th_shots
            jr .halved
.hurts:     call th_touch
.halved:
            pop de
            ret
.footing:   ld l,(ix+1)             ; C = no room there, or nothing to stand on
            ld h,(ix+2)
            add hl,de
            ld e,(ix+3)
            ld d,(ix+4)
            call ground
            ccf
            ret c
            dec de
            dec de
            dec de
            call cellat
            jp stops
; ---------------------------------------------------------------- the puppet: jerked along towards her.  Cut the strings above its head, and that was all it had
.puppet:    ld hl,(by)
            push hl
            ld de,-15
            add hl,de
            ld (by),hl
            ld a,(ix+8)
            or a
            call z,cut
            pop hl
            ld (by),hl
            jr nc,.held
            ld a,(ix+8)
            or a
            jr nz,.held
            ld (ix+6),1
            jp th_cuts
.held:      bit 3,(ix+5)
            jp z,th_touch
            ld a,(hinv)             ; (it has just hit her: it hangs there for a while)
            or a
            jp nz,th_touch
            ld bc,80*256+78
            call hnear
            jp nc,th_touch
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 3
            jr c,.level
            ld a,(sidebit)
            ld (ix+7),a
            or a
            ld de,3
            jr z,.px
            ld de,-3
.px:        call try_x
.level:     ld hl,(hy)
            ld de,-10
            add hl,de
            ld de,(by)
            call apart
            cp 2
            jp c,th_touch
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.py
            ld de,-2
.py:        call try_y
            jp th_touch
; ---------------------------------------------------------------- the limelight: follows her, slower than she runs.  (ix+6) how far down the boards are, four rows each, 128 more once that is known; (ix+7) where its light is; (ix+9) how hot
.light:     bit 7,(ix+6)
            jr nz,.lit
            ld b,4
.down:      push bc
            inc (ix+6)
            call spot
            call ground
            pop bc
            jr c,.known
            ld a,(ix+6)
            cp 60
            ret nc
            djnz .down
            ret
.known:     set 7,(ix+6)
            ret
.lit:       call spot
            ld (bx),hl
            ld (by),de
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 70
            jr nc,.cools
            cp 3
            ld c,a
            jr c,.there
            ld a,(sidebit)
            add a,a
            neg
            inc a                   ; 1, or -1
            add a,(ix+7)
            ld b,a
            bit 7,a
            jr z,.lp
            neg
.lp:        cp 52
            jr nc,.there
            ld (ix+7),b
.there:     ld a,c
            cp 11
            jr nc,.cools
            ld hl,(hy)
            ld de,(by)
            call apart
            cp 9
            jr nc,.cools
            inc (ix+9)
            ld a,(ix+9)
            cp 12
            ld a,F_CRACKLE
            jp z,sfx
            ld a,(ix+9)
            cp 24
            ret c
            ld (ix+9),0
            ld a,F_FLAME
            call sfx
            jp hurt
.cools:     ld a,(ix+9)
            or a
            ret z
            dec (ix+9)
            ret
; ---------------------------------------------------------------- the tragedian.  A cut only makes him die; he has to be cut while he is dead
.actor:     ld a,(ix+9)
            cp DIES
            jp nc,.dying
            or a
            jr nz,.stab
            ld a,(ix+5)
            and 15
            call z,facing
            ld bc,84*256+20
            call hnear
            jr nc,.struck
            ld bc,25*256+14
            call hnear
            jr c,.draws
            bit 0,(ix+5)
            call z,ahead
            jr .struck
.draws:     call facing
            ld (ix+9),1
            ld a,F_SHOT
            call sfx
            jr .struck
.stab:      inc (ix+9)
            cp 29
            jr c,.s1
            ld (ix+9),0
.s1:        sub 13
            cp 6
            jr nc,.struck
            or a
            ld a,F_PIKE
            call z,sfx
            ld hl,(bx)
            push hl
            ld de,14
            ld a,(ix+7)
            or a
            jr z,.sr
            ld de,-14
.sr:        add hl,de
            ld (bx),hl
            ld bc,14*256+8
            call hnear
            call c,hurt
            pop hl
            ld (bx),hl
.struck:    ld bc,9*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+8),6
            ld (ix+9),DIES
            ld a,F_SING
            jp sfx
.dying:     inc (ix+9)
            cp LIES
            ret c
            ld a,F_LAND
            call z,sfx
            ld a,(ix+9)
            cp UP
            jp c,.corpse
            ld (ix+9),0
            ld a,F_CUCKOO
            jp sfx
.corpse:    ld hl,(by)              ; (he lies low)
            inc hl
            inc hl
            ld (by),hl
            jp th_shots
; ---------------------------------------------------------------- the devil: the trap rattles, and there he is
.devil:     ld a,(ix+9)
            or a
            jr nz,.trap
            ld bc,24*256+22
            call hnear
            ret nc
            ld (ix+9),1
            ld a,F_CRACKLE
            jp sfx
.trap:      inc (ix+9)
            cp RISES
            ret c
            jr nz,.t1
            ld a,F_FLAME
            call sfx
.t1:        ld a,(ix+9)
            cp 78
            jr c,.t2
            ld (ix+9),0
            ret
.t2:        call devh
            cp 9
            ret c
            ld bc,13*256+11
            call hnear
            call c,hurt
            jp th_shots
; ----------------------------------------------------------------
; How much of the devil is to be seen?  -> A rows
devh:       ld a,(ix+9)
            cp SHUT
            jr nc,.no
            cp SINKS
            jr c,.up
            ld l,a
            ld a,SHUT
            sub l
            jr .x3
.up:        sub RISES
            jr c,.no
.x3:        ld l,a
            add a,a
            add a,l
            cp DEVH
            ret c
            ld a,DEVH
            ret
.no:        xor a
            ret
; Where does the limelight fall?  -> HL, DE
spot:       ld a,(ix+6)
            and 127
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld e,(ix+3)
            ld d,(ix+4)
            add hl,de
            ex de,hl
            ld a,(ix+7)
            ld c,a
            rla
            sbc a,a
            ld b,a
            ld l,(ix+1)
            ld h,(ix+2)
            add hl,bc
            ret
; Is there something to stand on at HL, DE?  C = yes.  Keeps HL, DE, BC
ground:     call cellat
            cp 2
            scf
            ret z
            jp stops
; Which way is she?
facing:     ld hl,(bx)
            ld de,(hx)
            call apart
            ld a,(sidebit)
            xor 1
            ld (ix+7),a
            ret
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.horse
            dec a
            jp z,.puppet
            dec a
            jp z,.light
            cp 5
            jp z,.devil
            ld a,(ix+9)             ; the tragedian
            cp LIES
            ld hl,A_LIES
            jp nc,draw
            cp DIES
            jr c,.lives
            and 2
            ld hl,A_FALLS
            jp z,draw
            inc bc
            inc bc
            jp draw
.lives:     push bc
            push de
            ld a,(ix+7)
            add a,a
            ld hl,A_ACTOR
            push ix
            call dr_idx
            pop ix
            pop de
            pop hl
            ld a,(ix+9)
            or a
            ret z
            ld c,14                 ; his sword: held back, then out
            sub 14
            cp 6
            jr c,.far
            ld c,6
.far:       ld b,0
            ld a,(ix+7)
            or a
            jr z,.fr
            sbc hl,bc
            jr .fs
.fr:        add hl,bc
.fs:        ld b,h
            ld c,l
            ld hl,-6
            add hl,de
            ex de,hl
            ld a,(ix+7)
            add a,a
            ld hl,A_FOIL
            jp dr_idx
.horse:     ld a,(ix+9)
            or a
            jr nz,.parts
            ld a,(ix+7)             ; whole: its head goes first
            or a
            ld a,7
            jr z,.hd
            ld a,-7
.hd:        push af
            push bc
            push de
            ld l,(ix+7)             ; the back half
            sla l
            neg
            call .piece
            pop de
            pop bc
            ld l,(ix+7)
            sla l
            pop af
            jr .piece2
.parts:     push bc                 ; in two: the head runs to the right, the rest to the left
            push de
            push af
            ld l,2
            neg
            call .piece
            pop af
            pop de
            pop bc
            ld l,0
.piece2:    ld h,0                  ; drawing L of the front half, A dots along
            jr .p
.piece:     ld h,4
.p:         push hl
            ld l,a
            rla
            sbc a,a
            ld h,a
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            ld a,l
            add a,h
            push af
            ld a,(ix+5)             ; each half has its own step
            add a,h
            and 4
            jr z,.pn
            dec de
.pn:        pop af
            ld hl,A_HORSE
            push ix
            call dr_idx
            pop ix
            ret
.puppet:    push bc
            push de
            ld a,(ix+5)
            rrca
            rrca
            and 2
            ld hl,A_PUPPET
            push ix
            call dr_idx
            pop ix
            pop hl
            pop bc
            ld de,-17
            add hl,de
            ld a,3
.string:    push af
            push bc
            push hl
            ex de,hl
            ld hl,A_STRING
            call draw
            pop hl
            pop bc
            ld de,-9
            add hl,de
            pop af
            dec a
            jr nz,.string
            ret
.light:     push ix
            ld hl,A_LAMP
            call draw
            pop ix
            bit 7,(ix+6)
            ret z
            call spot
            ld b,h
            ld c,l
            ld a,(ix+9)
            cp 12
            ld hl,A_SPOT
            jp c,draw
            inc hl
            inc hl
            jp draw
.devil:     push bc
            push de
            call devh
            or a
            jr z,.lid
            ld hl,(A_DEVIL)         ; only so many of its rows: the rest is under the boards
            inc hl
            ld (hl),a
            push hl
            push ix
            ld hl,A_DEVIL
            call draw
            pop ix
            pop hl
            ld (hl),DEVH
.lid:       pop de
            pop bc
            ld a,(ix+9)
            ld hl,A_LID
            or a
            jp z,draw
            cp SHUT
            jp nc,draw
            cp RISES
            jr nc,.open
            and 2                   ; it rattles
            jp z,draw
            dec de
            jp draw
.open:      inc hl
            inc hl
            jp draw
            assert $ <= CASTCODE+CASTLEN
