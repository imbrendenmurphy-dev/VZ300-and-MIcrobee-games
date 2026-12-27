; =====================================================================
;  Those who live in most of the castle: bones, bats, lamps that fall, guards, choirboys.
;  A cast: 1.5K of code at CASTCODE and 4.5K of drawings at ART, loaded when she comes into a wing that has another (game.asm, cast_in).  First who thinks, who is drawn, and what each kind teaches and leaves behind.
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 3,5,2, 2,4,1, 1,8,2, 0,0,0, 0,0,0, 0,0,0, 10,4,12, 6,6,5
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.singer
            cp 7
            jp z,.guard
            cp 2
            jp z,.flit
            jp nc,.icicle
            ; ---- the crawler: along its floor, and back at the end of it
            ld a,(warm)             ; quicker when it is warm
            or a
            jr nz,.go
            bit 0,(ix+5)
            jp nz,th_touch
.go:        call ahead
            jr nc,.touch0
.turn:      ld a,(ix+7)
            xor 1
            ld (ix+7),a
.touch0:    jp th_touch
            ; ---- a guard: a suit of armour until somebody comes near; walks up behind its shield, draws back, thrusts, stands open, and steps back.
            ; (ix+9): 0 asleep, 1 on its way, then a picture each.  1.0's thrust again as soon as it could, for two lives, even at one who ducked
G_WIND      equ 2                   ; 0.64 s to see it coming; turned, 0.56
G_WARMER    equ 2
G_OUT       equ 18                  ; the lance is out, breast high: whoever ducks is under it
G_OPEN      equ 24                  ; and heavy: the shield is down
G_BACK      equ 58                  ; three steps back behind it
G_AGAIN     equ 86
.guard:     ld a,(ix+9)
            or a
            jr nz,.awake
            ld bc,54*256+16
            call hnear
            jp nc,.gshots
            ld (ix+9),1
            ld a,F_LAND
            jp sfx
.awake:     dec a
            jr nz,.thrust
            bit 0,(ix+5)
            jp nz,.gtouch
            ld hl,(bx)              ; which way are we?
            ld de,(hx)
            call apart
            ld c,a
            ld a,(sidebit)          ; (1: it is to the left of us)
            xor 1
            ld (ix+7),a
            ld a,c
            cp 27
            jr nc,.march
            ld hl,(by)
            ld de,(hy)
            call apart
            cp 18
            jp nc,.gtouch
            ld a,(warm)
            or a
            ld a,G_WIND
            jr z,.gs
            ld a,G_WIND+G_WARMER
.gs:        ld (ix+9),a
            ld a,F_CRACKLE
            call sfx
            jp .gtouch
.march:     cp 100
            call c,ahead
            jp .gtouch
.thrust:    inc (ix+9)
            ld a,(ix+9)
            cp G_OUT
            jp c,.gshots             ; drawing back: get away, duck, or get in first
            jr z,.lunge
            cp G_OPEN
            jr c,.out
            cp G_BACK
            jp c,.gshots
            cp G_AGAIN
            jr nc,.again
            rrca                    ; back, a step every other picture, still looking at us
            jp c,.gtouch
            call .round
            call ahead
            call .round
            jp .gtouch
.round:     ld a,(ix+7)
            xor 1
            ld (ix+7),a
            ret
.again:     ld (ix+9),1
            jp .gshots
.lunge:     ld a,F_PIKE
            call sfx
.out:       ld hl,(bx)
            push hl
            ld de,16
            ld a,(ix+7)
            or a
            jr z,.lr
            ld de,-16
.lr:        add hl,de
            ld (bx),hl
            ld bc,14*256+8
            call hnear
            pop hl
            ld (bx),hl
            jp nc,.gshots
            ld a,(hcurl)
            ld hl,hound
            or (hl)
            jp nz,.gshots
                        call hurt
            jp .gshots
.gtouch:    ld bc,10*256+9
            call hnear
            call c,hurt
.gshots:    ld a,(ix+8)             ; each stroke cuts once
            or a
            ret nz
            call cut
            ret nc
            ; its shield: cut low, or from behind, or when it is down, or with something heavy
            ld a,(ix+9)
            cp G_OPEN
            jr c,.up
            cp G_BACK
            jp c,th_cuts
.up:        ld a,(arm)
            cp 2
            jp z,th_cuts
            ld a,(hcurl)
            or a
            jp nz,th_cuts
            ld a,(ix+7)
            ld hl,hface             ; (it looks at us if we look at it)
            cp (hl)
            jp z,th_cuts
            ld (ix+8),6
            ld a,F_GLANCE
            jp sfx
            ; ---- a singer: drifts to us through any wall, hardly there, and waits a sword's length away; then it is there, and sings, and can be cut; and then it comes.  A cut throws it back.
            ; (until 1.4 it came to rest inside us, and lower than the pike cuts)
S_THERE     equ 38                  ; (ix+5) & 63: from here on it is there,
S_COMES     equ 52                  ; and comes, after 0.56 s
S_NEAR      equ 34
.singer:    ld a,(ix+8)             ; struck: back, away from us
            or a
            jr nz,.flung
            ld a,(ix+5)
            and 63
            cp S_THERE
            jr c,.faint
            jr nz,.sung
            ld bc,60*256+40
            call hnear
            ld a,F_SING
            call c,sfx
            jr .there
.sung:      cp S_COMES
            jr c,.there
            ld bc,70*256+50
            call hnear
            jr nc,.there
            ld a,2
            ld hl,(hx)
            call .glide
.there:     jp th_touch
.flung:     ld de,(hx)
            ld hl,(bx)
            call apart
            ld de,3
            ld a,(sidebit)          ; (1: it is to the left of us)
            or a
            jr z,.fl1
            ld de,-3
.fl1:       ld hl,(bx)
            add hl,de
            ld (ix+1),l
            ld (ix+2),h
            ret
.faint:     ld bc,84*256+50
            call hnear
            ret nc
            ld hl,(bx)
            ld de,(hx)
            call apart
            ld hl,S_NEAR
            ld a,(sidebit)
            or a
            jr z,.fa1
            ld hl,-S_NEAR
.fa1:       ld de,(hx)
            add hl,de
            ld a,1
; A dots nearer to HL, and a row nearer to her middle every other picture
.glide:     ld (.ax+1),a
            ld de,(bx)
            call .step
            ld (ix+1),e
            ld (ix+2),d
            bit 0,(ix+5)
            ret z
            ld hl,(hy)
            ld de,-7
            add hl,de
            ld de,(by)
            ld a,1
            ld (.ax+1),a
            call .step
            ld hl,7
            add hl,de
            ld (ix+3),l
            ld (ix+4),h
            ret
.step:      or a                    ; DE goes to HL by so much
            sbc hl,de
            ret z
            ld a,h
.ax:        ld hl,1
            rla
            jr nc,.st
            ld a,l
            neg
            ld l,a
            ld h,$FF
.st:        add hl,de
            ex de,hl
            ret
            ; ---- the flit: hangs in the air, and drifts to where it is warm: us
.flit:      ld a,(ix+9)             ; it has bitten: up and away for a while.  (It used to stay in us)
            or a
            jr z,.hunts
            dec (ix+9)
            ld hl,(bx)
            ld de,(hx)
            call apart
            ld de,2
            ld a,(sidebit)
            or a
            jr z,.fz
            ld de,-2
.fz:        call try_x
            ld de,-1
            call try_y
            jp th_shots
.bite:      ld bc,10*256+9
            call hnear
            jr nc,.nobite
            ld a,(hinv)
            or a
            jr nz,.nobite
            ld (ix+9),26
            call hurt
.nobite:    jp th_shots
.hunts:     ld bc,60*256+44
            call hnear
            jr nc,.bob
            bit 0,(ix+5)
            jp nz,.bite
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 3
            jr c,.level
            ld de,2
            ld a,(sidebit)
            or a
            jr z,.fx
            ld de,-2
.fx:        call try_x
.level:     ld hl,(hy)
            ld de,-7
            add hl,de
            ld de,(by)
            call apart
            cp 2
            jr c,.bob
            ld a,(sidebit)
            or a
            ld de,1
            jr z,.fy
            ld de,-1
.fy:        call try_y
            jp .bite
.bob:       ld a,(ix+5)
            and 7
            jp nz,.bite
            bit 3,(ix+5)
            ld de,1
            jr z,.by
            ld de,-1
.by:        call try_y
            jp .bite
            ; ---- the icicle: hangs there until somebody walks under it, trembles, and comes down
.icicle:    ld a,(ix+9)
            or a
            jr nz,.loose
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 14
            jp nc,th_shots
            ld hl,(by)              ; are we below?
            ld de,(hy)
            or a
            sbc hl,de
            jp nc,th_shots
            ld (ix+9),1
            ld a,F_CRACKLE
            jp sfx
.loose:     inc (ix+9)
            cp 9
            jp c,th_shots
            sub 9
            cp 5
            jr c,.v
            ld a,5
.v:         inc a
            ld b,a
            ld l,(ix+3)
            ld h,(ix+4)
.dr:        inc hl
            ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call cellat
            ex de,hl
            cp 2
            jr z,.smash
            call stops
            jr c,.smash
            djnz .dr
            ld (ix+3),l
            ld (ix+4),h
            ld bc,8*256+11
            call hnear
            ret nc
            call hurt
.smash:     ld (ix+3),l
            ld (ix+4),h
            ld a,F_GONE
            call sfx
            ld (ix+0),4
            ld (ix+5),0
            ld (ix+9),0
            ret
; (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jp z,.crawl
            dec a
            jp z,.flit
            dec a
            jp z,.ice
            cp 5
            jr z,.singer
            jr .guard
.singer:    ld a,(ix+5)
            and 63
            cp 38
            ld hl,A_SINGER
            jp c,draw
            inc hl
            inc hl
            jp draw
.guard:     ld a,(ix+9)             ; its lance: not seen while it walks
            cp 2
            jr c,.gw
            push bc
            push de
            cp G_BACK
            jr nc,.gup
            ld de,-11
            cp G_OUT-6
            ld hl,-6
            jr c,.gl
            cp G_OUT
            jr nc,.gt
            rrca                    ; it trembles before it comes
            ld hl,-10
            jr c,.gl
            ld hl,-8
            jr .gl
.gt:        cp G_OPEN
            ld hl,16
            jr c,.gl
            ld hl,8                 ; heavy: its point on the floor
            ld de,-3
.gl:        ld (.gy+1),de
            ld a,(ix+7)
            or a
            push af
            jr z,.gr
            push de
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
            pop de
.gr:        add hl,bc
            ld b,h
            ld c,l
            ld l,(ix+3)
            ld h,(ix+4)
.gy:        ld de,-7
            add hl,de
            ex de,hl
            pop af
            ld hl,A_LANCE
            jr z,.gg
            inc hl
            inc hl
.gg:        push ix
            call draw
            pop ix
            pop de
            pop bc
            ld a,2
            jr .gf
.gup:       pop de
            pop bc
.gw:        ld a,(ix+5)
            and 4
            rrca
.gf:        ld l,a
            ld a,(ix+7)
            add a,a
            add a,a
            or l
            ld hl,A_GUARD
            jp dr_idx
.crawl:     ld a,(ix+5)
            rrca
            rrca
            and 1
            ld l,a
            ld a,(ix+7)
            add a,a
            or l
            add a,a
            ld hl,A_CRAWL
            jp dr_idx
.flit:      ld a,(ix+5)
            rrca
            rrca
            and 2
            ld hl,A_FLIT
            jp dr_idx
.ice:       ld a,(ix+9)             ; it trembles first
            dec a
            cp 8
            jr nc,.icd
            and 2
            jr z,.icd
            inc bc
            inc bc
.icd:       ld hl,A_ICICLE
            jp draw
