; =====================================================================
;  The fights.  A guardian is a film whose clips can follow each other in any order; each picture brings along where it hurts and where it can be hurt.
;  Loaded over the solid ground, of which only a small hall is left: 32 x 14 cells, and the rows above it.
; =====================================================================
            include "../build/main.inc"
HALL        equ COLL
BOXES       equ BUF+1792            ; how many  weak x0 y0 x1 y1  harm x0 y0 x1 y1 ...  at 40 a sound, at 41 it shakes, from 42 its body
GLOWT       equ 9                   ; a hit: so many pictures from one glow to the next at least (never more than 3 a second)
CALMAT      equ 7                   ; so many attacks lived through without a shot at it
            org HALL+$380
fight:      ld a,(rg_boss)
            ld (who),a
            add a,a
            ld e,a
            ld d,0
            push de
            ld hl,GUARDS
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(hl)               ; hp, attacks, what is said after (two), its name, its clips
            ld (hp),a
            srl a
            ld (half),a
            inc hl
            ld a,(hl)
            ld (natk),a
            inc hl
            ld de,said
            ld bc,4
            ldir
            ld (name),hl
            ld de,18
            add hl,de
            ld (clips),hl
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
            pop de
            ld hl,LEDGES
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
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
            ld (hdash),a
            ld (hrun),a
            ld (hknock),a
            ld (hflow),a
            ld (hwet),a
            ld (hmant),a
            ld (zone),a
            ld (sparkt),a
            ld (struck),a
            ld (lived),a
            ld (phase2),a
            ld (shake),a
            ld (glowt),a
            ld (burst),a
            ld hl,shots
            ld b,4*SSIZE
.z:         ld (hl),a
            inc hl
            djnz .z
            ld hl,nearl             ; (nobody else is here)
            ld (nearp),hl
            ld a,(broken)           ; no walls to wake, no rings to catch
            ld (wasbr),a
            ld a,$FF
            ld (broken),a
            ld hl,$FFFF
            ld (none),hl
            ld hl,(rg_rings)
            ld (wasr),hl
            ld hl,none
            ld (rg_rings),hl
            call panel
            xor a
; ---------------------------------------------------------------- clip A
clip:       ld (now),a
            ld hl,(hlife)
            ld h,a
            ld a,l
            ld (lifeat),a
            ld a,h
            ld c,a
            add a,a
            add a,c
            ld e,a
            ld d,0
            ld hl,(clips)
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
            call clock
            call hero
            ld a,16
            call tickpoll
            call fire
            xor a
            ld (sparkt),a
            call shoot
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
            call harm
            ld hl,glowt
            call count
            ld hl,burst
            call count
            call weak
            call glow
            ld hl,BUF               ; it shakes: a row further down, every other time
            ld a,(glowt)            ; (a hit jolts it, too)
            cp GLOWT-3
            jr nc,.jolt
            ld a,(BUF+1833)
            or a
            jr z,.still
.jolt:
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
            call lines_of
            call draw_shots
            call bang
            call draw_hero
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
            ld a,(next)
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
            ld hl,(said)
            ld b,J_WON
            jp z,won
            dec a
            jr nz,.lived
            ld hl,(said+2)
            ld a,(who)
            call bitof
            ld e,a
            ld a,(spared)
            or e
            ld (spared),a
            ld b,J_CALM
            jp won
.lived:     ld a,(struck)           ; an attack we lived through, without a shot at it
            or a
            jr nz,.after
            ld a,(hlife)            ; (only if it did not touch us)
            ld hl,lifeat
            cp (hl)
            jr nz,.after
            ld hl,lived
            inc (hl)
            ld a,F_CRADLE
            call sfx
            call panel
            ld a,(lived)
            cp CALMAT
            ld a,4
            jp nc,clip
.after:     ld a,(phase2)           ; half beaten it does not always wait
            or a
            jr z,.wait
            call rnd
            and 3
            jr nz,attack
.wait:      ld a,1
            jp clip
.awake:     ld a,(beaten)           ; the first one: how this is done
            ld hl,met
            or (hl)
            jr nz,.wait
            inc (hl)
            ld hl,m_fight
            call message
            jr .wait
attack:     call rnd                ; one of them, but not the last one again
.m:         ld hl,natk
.sub:       cp (hl)
            jr c,.k
            sub (hl)
            jr .sub
.k:         add a,5
            ld hl,last
            cp (hl)
            jr nz,.other
            inc a
            sub 5
            jr .m
.other:     ld (hl),a
            jp clip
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
            jp hurt
.n:         pop hl
            ld bc,4
            add hl,bc
            pop bc
            djnz .l
            ret
; ---------------------------------------------------------------- do we hit it where it hurts?
weak:       ld a,(BOXES+3)
            or a
            ret z
            ld a,(now)
            cp 1
            jr z,.may
            cp 5
            ret c
.may:       ld ix,shots
            ld b,4
.s:         ld a,(ix+0)
            cp 4
            jr c,.n
            ld a,(ix+2)
            or (ix+4)
            jr nz,.n
            ld hl,BOXES+1
            ld a,(ix+1)
            add a,2
            cp (hl)
            jr c,.n
            inc hl
            ld a,(ix+3)
            inc a
            cp (hl)
            jr c,.n
            inc hl
            ld a,(hl)
            add a,2
            cp (ix+1)
            jr c,.n
            inc hl
            ld a,(hl)
            inc a
            cp (ix+3)
            jr c,.n
            ld (ix+0),0             ; (the burst is there instead)
            ld e,(ix+1)
            ld d,(ix+3)
            push bc
            call hitit
            pop bc
.n:         ld de,SSIZE
            add ix,de
            djnz .s
            ld a,(arct)             ; the arc, if we stand near enough
            cp ARCT
            ret c
            ld a,(blink)
            and 7
            ret nz
            ld hl,BOXES+1
            ld a,(hl)
            inc hl
            inc hl
            add a,(hl)
            rra
            ld e,a
            ld d,0
            ld (bx),de
            ld a,(BOXES+4)
            ld e,a
            ld (by),de
            ld bc,34*256+28
            call hnear
            ret nc
            ld a,(bx)
            ld e,a
            ld a,(by)
            ld d,a
hitit:      ld (burstx),de          ; E, D = where
            ld a,1
            ld (struck),a
            ld a,5
            ld (burst),a
            ld a,(glowt)
            or a
            jr nz,.lit
            ld a,GLOWT
            ld (glowt),a
.lit:
            ld a,F_HIT
            call sfx
            ld hl,hp
            ld a,(hl)
            or a
            ret z
            dec (hl)
            jr z,.dead
            ld a,(half)
            cp (hl)
            jp nz,panel
            ld a,(phase2)
            or a
            jp nz,panel
            inc a
            ld (phase2),a
            ld a,2
            ld (next),a
            jp panel
.dead:      ld a,3
            ld (next),a
; ---------------------------------------------------------------- our heat, then how it is with the other one
panel:      call panel_make
            ld hl,panwant+13
            ld b,19
.sp:        ld (hl),G_SP
            inc hl
            djnz .sp
            ld a,(struck)
            or a
            jr nz,.bar
            ld a,(lived)
            or a
            jr nz,.calm
            ld hl,(name)
            ld de,panwant+14
            ld bc,18
            ldir
            ret
.calm:      ld hl,t_calm
            ld de,panwant+18
            ld bc,13
            ldir
            ld (panwant+23),a
            ret
.bar:       ld a,(hp)
            add a,2
            srl a
            srl a
            ld c,a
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
; ---------------------------------------------------------------- and a burst where it was
bang:       ld a,(burst)
            or a
            ret z
            ld hl,A_BOOM+2
            cp 4
            jr nc,.b
            dec hl
            dec hl
.b:         ld de,(burstx)
            ld b,0
            ld c,e
            ld a,d
            add a,5
            ld e,a
            ld d,b
            jp draw
; ---------------------------------------------------------------- it was hit: two pictures white-hot, two red-hot
glow:       ld a,(glowt)
            sub GLOWT-3
            ret c
            cp 2
            ld bc,$0055             ; its light becomes yellow, its dark red
            jr nc,.go
            ld b,$AA                ; and the other way round
.go:        ld hl,BUF
            ld de,BUF+1834          ; (tools/guards.py, runs)
.run:       ld a,(de)
            inc e
            add a,l
            ld l,a
            jr nc,.k
            inc h                   ; (once in 8 rows)
            ld a,22
            call tickpoll
.k:         ld a,(de)
            inc a
            ret z
            inc de
            add a,LOW(.row-1)
            ld (.j+1),a
.j:         jp .row
            assert HIGH(.row-1) == HIGH(.row+160)
.row:
            db $7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23     ; 32 times: LD A,(HL) / OR C / XOR B / LD (HL),A / INC HL
            db $7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23
            db $7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23
            db $7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23
            db $7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23
            db $7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23
            db $7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23
            db $7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23,$7E,$B1,$A8,$77,$23
            jp .run
; ---------------------------------------------------------------- the end of it
won:        push hl                 ; HL = what is said, B = the jingle
            push bc
            ld a,(who)
            call bitof
            ld hl,beaten
            or (hl)
            ld (hl),a
            pop bc
            ld a,b
            ld c,F_FOUND
            call jingle
            pop hl
            call message
            call leave
            or a
            ret
lost:       xor a
            ld (goto),a
            call leave
            scf
            ret
leave:      ld a,(wasbr)
            ld (broken),a
            ld hl,(wasr)
            ld (rg_rings),hl
            ld hl,back
            ld de,hx+0
            ld bc,4
            ldir
            xor a
            ld (hvx),a
            ld (hmode),a
            ld (hdash),a
            ld (arct),a
            ld (hcurl),a
            ld h,a
            ld l,a
            ld (hvy),hl
            ld hl,shots
            ld b,4*SSIZE
.z:         ld (hl),a
            inc hl
            djnz .z
            ret
t_calm:     db 19,17,28,29,10,0,10,31,22,10,CALMAT,10,10      ; CALM 0 OF 7
who:        db 0
hp:         db 0
half:       db 0
natk:       db 0
said:       dw 0,0
name:       dw 0
clips:      dw 0
back:       dw 0,0
struck:     db 0
lived:      db 0
glowt:      db 0
burst:      db 0
burstx:     dw 0
lifeat:     db 0
phase2:     db 0
wasbr:      db 0
wasr:       dw 0
none:       dw 0
now:        db 0
next:       db 0
last:       db 0
cu:         dw 0
cn:         db 0
            include "../build/fight.inc"
phase:      dw phase
