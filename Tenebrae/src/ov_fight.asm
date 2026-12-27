; =====================================================================
;  The Organist.  A film whose clips can follow each other in any order; each picture brings along where it hurts and where it can be hurt.  (HIBERNAUT's ov_fight.asm.)
;  Loaded over the solid ground, of which only a small hall is left: 32 x 14 cells, and the rows above it.   -> C = we lost
; =====================================================================
            include "../build/main.inc"
HALL        equ COLL
BOXES       equ BUF+1792            ; how many  weak x0 y0 x1 y1  harm x0 y0 x1 y1 ...  at 40 a sound, at 41 it shakes, at 42 the water's row (0 none), at 43 where we are drawn to (0 nowhere)
            org HALL+$380
fight:      ld a,HP
            ld (hp),a
            ld hl,hx+0              ; where we came from
            ld de,back
            ld bc,4
            ldir
            ; ---- the hall
            ld hl,HALL
            ld de,HALL+1
            ld bc,13*64-1
            ld (hl),0
            ldir
            ld hl,HALL+13*64
            ld de,HALL+13*64+1
            ld bc,63
            ld (hl),$11
            ldir
            ld hl,HALL+56*64
            ld de,HALL+56*64+1
            ld bc,8*64-1
            ld (hl),0
            ldir
            ld hl,HALL
            ld b,13
            ld de,64
.side:      ld (hl),$10
            push hl
            ld a,l
            or 15
            ld l,a
            ld (hl),$01
            ld c,48
.beyond:    inc hl                  ; (a shot that leaves the picture)
            ld (hl),$11
            dec c
            jr nz,.beyond
            pop hl
            add hl,de
            djnz .side
            ld hl,LEDGES
.ledge:     ld a,(hl)               ; x0, y, x1 in cells
            cp 255
            jr z,.hall
            ld c,a
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            sub c
            ld b,a
            push hl
            ld l,0                  ; row D
            srl d
            rr l
            srl d
            rr l
            ld a,d
            add a,HIGH(HALL)
            ld h,a
            ld a,c
            srl a
            push af
            add a,l
            ld l,a
            pop af
            jr c,.right
.cell:      ld a,(hl)
            and $0F
            or $20
            ld (hl),a
            dec b
            jr z,.ln
.right:     ld a,(hl)
            and $F0
            or $02
            ld (hl),a
            inc hl
            djnz .cell
.ln:        pop hl
            jr .ledge
.hall:      ld hl,20
            ld (hx),hl
            ld hl,52
            ld (hy),hl
            ld h,0
            ld l,h
            ld (camx),hl
            ld (camy),hl
            ld (hvy),hl
            xor a
            ld (hvx),a
            ld (hmode),a
            ld (hface),a
            ld (hcurl),a
            ld (hknock),a
            ld (hwet),a
            ld (struck),a
            ld (atkt),a
            ld a,14
            ld (level_),a
            xor a
            ld (pop1),a
            ld (pop2),a
            ld (phase2),a
            ld (shake),a
            ld hl,nearl             ; (nobody else is here)
            ld (nearp),hl
            call panel
            xor a
; ---------------------------------------------------------------- clip A
clip:       ld (now),a
            ld c,a
            add a,a
            add a,c
            ld e,a
            ld d,0
            ld hl,CLIPS
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (cu),de
            ld a,(hl)
            ld (cn),a
picture:    ld hl,(cu)
            xor a
            call unit_ask           ; asked for now, fetched when we have moved
            ld a,8
            call tickpoll
            call controls
            ld hl,blink
            inc (hl)
            ld hl,hinv
            call count
            call hero
            ld a,16
            call tickpoll
            call fire
            ld a,(goto)             ; another weapon?  Once this picture is seen
            ld (swap),a
            xor a
            ld (goto),a
            ld a,12
            call tickpoll
            call unit_get
            jr nc,.good
.again:     xor a
            ld hl,(cu)
            call read_unit
            jr c,.again
.good:      ld a,(BUF+1832)
            or a
            call nz,sfx
            call flood
            call drawn_to
            call harm
            call weak
            ld hl,BUF               ; it shakes: a row further down, every other time
            ld a,(BUF+1833)
            or a
            jr z,.still
            ld a,(blink)
            and 1
            jr z,.still
            push hl
            ld hl,BUF+55*32
            ld de,BUF+56*32
            ld bc,32
            ldir
            pop hl
            ld l,32
.still:     push hl
            call draw_hero
            call pop_draw
            pop hl
            ld (bufat),hl
            call present
            ld hl,BUF
            ld (bufat),hl
            ld a,(goto)             ; it has got us
            cp 2
            jp z,lost
            xor a
            ld (goto),a
            ld a,(swap)
            or a
            jr z,.same
.card:      call load_arm
            jr c,.card
            call panel
.same:      ld a,(next)
            or a
            jr z,.on
            ld b,a
            xor a
            ld (next),a
            ld a,b
            jp clip
.on:        ld hl,(cu)
            inc hl
            ld (cu),hl
            ld hl,cn
            dec (hl)
            jp nz,picture
; ---------------------------------------------------------------- the clip is over: what now?
            ld a,(now)
            or a
            jr z,.awake
            dec a
            jr z,attack             ; it waited
            dec a
            jr z,.wait              ; it was hurt
            dec a
            jp z,won
.after:     ld a,(phase2)           ; half beaten it does not always wait
            or a
            jr z,.wait
            call rnd
            and 3
            ld b,a                  ; (the Lord never)
            ld a,GRIM
            or b
            jr nz,attack
.wait:      ld a,1
            jp clip
.awake:     ld hl,m_fight
            call message
            jr .wait
attack:     call rnd                ; one of them, but not the last one again
.sub:       cp NATK
            jr c,.k
            sub NATK
            jr .sub
.k:         add a,4
            ld hl,last
            cp (hl)
            jr nz,.other
            inc a
            sub 4
            jr .sub
.other:     ld (hl),a
            jp clip
; ---------------------------------------------------------------- the hall fills with water, or it runs out again: (level_) the first row of cells that is under it
flood:      ld a,(BUF+1834)
            rrca
            rrca
            and 15
            jr nz,.f
            ld a,14
.f:         ld c,a
.more:      ld a,(level_)
            cp c
            ret z
            jr c,.out
            dec a                   ; one more row of it
            ld (level_),a
            ld b,$04
            call .row
            jr .more
.out:       ld b,$00
            call .row
            inc a
            ld (level_),a
            jr .more
.row:       push af                 ; row A: what is not rock or ledge becomes B
            push bc
            ld l,0
            srl a
            rr l
            srl a
            rr l
            add a,HIGH(HALL)
            ld h,a
            ld c,16
.cell:      ld a,(hl)
            and $B0                 ; (4 becomes 0; 1 and 2 stay)
            jr nz,.lo
            ld a,b
            rlca
            rlca
            rlca
            rlca
.lo:        ld d,a
            ld a,(hl)
            and $0B
            jr nz,.put
            ld a,b
.put:       or d
            ld (hl),a
            inc hl
            dec c
            jr nz,.cell
            pop bc
            pop af
            ret
; ---------------------------------------------------------------- it breathes in: two dots nearer with each picture
drawn_to:   ld a,(BUF+1835)
            or a
            ret z
            ld l,a
            ld h,0
            ld de,(hx)
            or a
            sbc hl,de
            ld de,2
            jr nc,.go
            ld de,-2
.go:        ld a,h
            or a
            ld a,l
            jr z,.p
            neg
.p:         cp 3
            ret c
            jp hstep
; ---------------------------------------------------------------- are we in one of its boxes?
harm:       ld a,(BOXES)
            or a
            ret z
            ld b,a
            ld hl,BOXES+5
            ld a,(hcurl)            ; our own: D top, E bottom, C middle
            or a
            ld d,12
            jr z,.t
            ld d,6
.t:         ld a,(hy+1)
            or a
            ret nz
            ld a,(hy)
            dec a
            ld e,a
            sub d
            jr nc,.t0
            xor a
.t0:        ld d,a
            ld a,(hx)
            ld c,a
.l:         push bc
            push hl
            ld a,c                  ; x0 <= C + 3
            add a,3
            cp (hl)
            jr c,.n
            inc hl
            ld a,e                  ; y0 <= bottom
            cp (hl)
            jr c,.n
            inc hl
            ld a,(hl)               ; x1 >= C - 3
            add a,3
            cp c
            jr c,.n
            inc hl
            ld a,(hl)
            cp d
            jr c,.n
            pop hl
            pop bc
            ld a,(hl)               ; thrown away from its middle
            inc hl
            inc hl
            add a,(hl)
            rra
            ld l,a
            ld h,0
            ld (bx),hl
            ld a,(candles)          ; with half of the candles out they are in earnest, and in their second half (the Lord: always) a blow counts double; unless she wears the coat
            cp 7
            sbc a,a
            inc a
            or GRIM
            ld l,a
            ld a,(phase2)
            and l
            ld l,a
            ld a,(candles)          ; and whoever is caught in the middle of a stroke pays double, from the second guardian on: look before you strike
            or a
            jr z,.single
            ld a,(atkt)
            or a
            jr z,.single
            ld l,1
.single:    ld a,l
            inc a
            ld (hurtn),a
            jp hurt
.n:         pop hl
            ld bc,4
            add hl,bc
            pop bc
            djnz .l
            ret
; ---------------------------------------------------------------- do we cut it where it hurts?  Each stroke once
weak:       ld a,(BOXES+3)
            or a
            ret z
            ld a,(now)
            cp 1
            jr z,.may
            cp 4
            ret c
.may:       ld a,(cutl)
            or a
            ret nz
            call blade              ; -> HL, DE its middle, B, C how near
            ret nc
            ld a,e                  ; (above the picture is as good as at the top)
            bit 7,d
            jr z,.t
            xor a
.t:         ld e,a
            ld a,(BOXES+2)          ; y0 - C <= E <= y1 + C.  (The blade's nearness allows for a creature's own size: too much here)
            sub c
            jr c,.y1
            cp e
            ret nc
.y1:        ld a,(BOXES+4)
            add a,c
            cp e
            ret c
            ld a,l
            bit 7,h
            jr z,.l
            xor a
.l:         ld e,a
            ld a,b
            sub 6
            ld b,a
            ld a,(BOXES+1)
            sub b
            jr c,.x1
            cp e
            ret nc
.x1:        ld a,(BOXES+3)
            add a,b
            cp e
            ret c
hitit:      ld a,1
            ld (struck),a
            ld (cutl),a
            ld a,F_HIT
            call sfx
            ld hl,BOXES+1           ; the number rises from between its eyes
            ld a,(hl)
            inc hl
            ld e,(hl)
            inc hl
            add a,(hl)
            rra
            ld l,a
            ld h,0
            ld (bx),hl
            ld a,e
            add a,14
            ld l,a
            ld (by),hl
            ; how hard: what she has learnt counts in full up to 2, and a quarter of the rest.  (With all of it, up to 20 (level, whetstones, lamps beyond the twelfth life) on top of a blade's 4 to 9, whoever she met late fell in eight seconds: tests/hard.py)
            ld hl,level
            ld a,(whet)
            add a,(hl)
            cp 3
            jr c,.few
            add a,6                 ; 2 + (a - 2) / 4
            srl a
            srl a
.few:       ld hl,AR_HARD
            add a,(hl)
            ld c,a
            ld a,TOUGH              ; the Lord, the Prompter and the Index feel three quarters
            or a
            jr z,.whole
            ld a,c
            srl a
            srl a
            neg
            add a,c
            ld c,a
.whole:     ld a,(hinv)             ; whoever has just been hurt strikes a quarter as hard while she flickers: it does not pay to stand there and take it.  (Until 1.4 somebody who only struck, and never moved, beat all twelve)
            ld hl,have              ; (the coat makes her flicker for longer, but not this)
            bit 0,(hl)
            jr z,.nocoat
            sub 18
            jr c,.steady
.nocoat:    or a
            jr z,.steady
            srl c
            srl c
            jr nz,.steady
            inc c
.steady:    call pop_num
            ld hl,hp
            ld a,(hl)
            or a
            ret z
            sub c
            jr c,.dead
            jr z,.dead
            ld (hl),a
            cp HP/2
            jr nc,panel
            ld a,(phase2)
            or a
            jr nz,panel
            inc a
            ld (phase2),a
            ld a,2
            ld (next),a
            jr panel
.dead:      ld (hl),0
            ld a,3
            ld (next),a
; ---------------------------------------------------------------- our life, then how it is with him
panel:      call panel_make
            ld hl,panwant+17
            ld b,15
.sp:        ld (hl),10
            inc hl
            djnz .sp
            ld a,(struck)
            or a
            jr nz,.bar
            ld hl,NAME
            ld de,panwant+18
            ld bc,14
            ldir
            ret
.bar:       ld a,(hp)               ; eleven parts
            ld c,0
.part:      or a
            jr z,.parts
            inc c
            sub HPPART
            jr nc,.part
.parts:
            ld hl,panwant+20
            ld b,11
.h:         ld a,c
            or a
            ld a,G_COLD
            jr z,.p
            dec c
            ld a,G_HOT
.p:         ld (hl),a
            inc hl
            djnz .h
            ret
; ---------------------------------------------------------------- the end of it
won:        call leave
            or a
            ret
lost:       xor a
            ld (goto),a
            call leave
            scf
            ret
leave:      ld hl,back
            ld de,hx+0
            ld bc,4
            ldir
            xor a
            ld (hvx),a
            ld (hmode),a
            ld (atkt),a
            ld (hcurl),a
            ld (shake),a
            ld h,a
            ld l,a
            ld (hvy),hl
            jp cam_home
hp:         db 0
back:       dw 0,0
level_:     db 14
struck:     db 0
swap:       db 0
phase2:     db 0
now:        db 0
next:       db 0
last:       db 0
cu:         dw 0
cn:         db 0
            include "../build/fight.inc"
