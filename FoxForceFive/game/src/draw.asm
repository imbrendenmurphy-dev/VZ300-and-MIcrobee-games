; Everything drawn into BUF over the film, and lettering.

; ---------------------------------------------------------------- the enemies that came with the picture
draw_objs:  xor a
            ld (tgx),a
            ld (blasts),a
            ld hl,OBJS
.next:      ld a,(hl)
            or a
            ret z
            ld de,ohdr
            ld bc,6
            ldir
            push hl                 ; [its drawing]
            call tick2
            ld a,(ohdr)
            ld l,a
            ld h,HIGH(objst)
            ld a,(hl)
            or a
            jr nz,.dying
            ; ---- alive.  The nearest one near the middle is what the demo pilot goes for
            ld a,(ohdr+1)
            cp 118
            jr nc,.notgt
            cp 9
            jr c,.notgt
            ld (tgx),a
            ld a,(ohdr+2)
            ld (tgy),a
.notgt:     ld b,0                  ; how to draw it
            ld a,(hitnow)
            or a
            jr z,.draw
            ld a,(sightx)           ; in the sight?
            ld c,a
            ld a,(ohdr+1)
            sub c
            jr nc,.p1
            neg
.p1:        ld c,a
            ld a,(ohdr+3)
            add a,3
            cp c
            jr c,.draw
            ld a,(sighty)
            ld c,a
            ld a,(ohdr+2)
            sub c
            jr nc,.p2
            neg
.p2:        ld c,a
            ld a,(ohdr+4)
            add a,2
            cp c
            jr c,.draw
            inc h                   ; objhp
            dec (hl)
            ld b,1                  ; it flashes
            ld a,2
            call sfx
            ld a,(hl)
            or a
            jr nz,.draw
            dec h
            ld (hl),1
            push hl
            call scored
            pop hl
            jr .boom
.dying:     cp 16
            jr z,.gone
            inc (hl)
.boom:      ld a,(hl)
            ld b,2                  ; it breaks up under the blast
            cp 7
            jr c,.draw
            ld b,255
.draw:      ld a,b
            ld (ofx),a
            pop hl
            cp 255
            jr z,.skip
            push hl
            or a
            jr nz,.fx
            call run
            jr .done
.fx:        call run_fx
.done:      pop hl
.skip:      ld a,(ohdr+5)
            ld e,a
            ld d,0
            add hl,de
            push hl
            ld a,(ohdr)             ; the blast itself
            ld l,a
            ld h,HIGH(objst)
            ld a,(hl)
            or a
            call nz,blast
            pop hl
            jp .next
.gone:      pop hl
            ld a,(ohdr+5)
            ld e,a
            ld d,0
            add hl,de
            jp .next

; A sprite from the card at HL: rows, address, the rows (see tools/canyon.py).  Red dots are clear: keytab has 11 for
; every dot that is not red, so the new byte is (screen | keytab[c]) & c
run:        ld a,(hl)
            ex af,af'
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ex de,hl                ; HL = the picture, DE = the drawing
            ld b,HIGH(keytab)
.row:       ld a,(de)
            inc de
            add a,l
            ld l,a
            jr nc,.nc
            inc h
.nc:        ld a,(de)
            inc de
            or a
            jp m,.solid
            ld ixl,a
.c:         ld a,(de)
            ld c,a
            ld a,(bc)
            or (hl)
            and c
            ld (hl),a
            inc de
            inc hl
            dec ixl
            jr nz,.c
            ex af,af'
            dec a
            ret z
            ex af,af'
            jr .row
.solid:     ld ixl,a
            ld a,(de)
            ld c,a
            ld a,(bc)
            or (hl)
            and c
            ld (hl),a
            inc de
            inc hl
            ld a,ixl
            and 127
            ld c,a
            ld b,0
            ex de,hl
            ldir
            ex de,hl
            ld b,HIGH(keytab)
            ld a,(de)
            ld c,a
            ld a,(bc)
            or (hl)
            and c
            ld (hl),a
            inc de
            inc hl
            ex af,af'
            dec a
            ret z
            ex af,af'
            jp .row

; The same in fire's colours: (ofx) 1 all yellow, 2 yellow and red specks
run_fx:     ld a,(hl)
            ex af,af'
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ex de,hl
            ld b,HIGH(keytab)
.row:       ld a,(de)
            inc de
            add a,l
            ld l,a
            jr nc,.nc
            inc h
.nc:        ld a,(ofx)
            dec a
            ld a,$55
            jr z,.y
            bit 5,l                 ; one row and the next
            ld a,$DD
            jr z,.y
            ld a,$67
.y:         ld (.p1+1),a
            ld (.p2+1),a
            ld a,(de)
            inc de
            cp 128
            jr c,.n
            and 127
            add a,2
.n:         ld ixl,a
.c:         ld a,(de)
            ld c,a
            ld a,(bc)
            cpl
            ld c,a
            ld a,(hl)
.p1:        xor 0
            and c
.p2:        xor 0
            ld (hl),a
            inc de
            inc hl
            dec ixl
            jr nz,.c
            ex af,af'
            dec a
            ret z
            ex af,af'
            jr .row

gen_key:    ld hl,keytab
.b:         ld c,l
            ld b,4
            xor a
.d:         rlc c                   ; two bits of the byte
            rlc c
            ld d,a
            ld a,c
            and 3
            cp 3
            ld a,d
            rla
            rla
            and $FC
            jr z,.red
            or 3
.red:       djnz .d
            ld (hl),a
            inc l
            jr nz,.b
            ret

; ---------------------------------------------------------------- our own drawings
; IX = one: db cells, rows, 1 if it has all four shifts (else two); dw size of a shift; then rows of mask, data
; at C = left, B = top, both signed.  Clipped to the picture.
sprite:     ld e,(ix+3)
            ld d,(ix+4)
            push ix
            pop hl
            ld a,c
            and 3
            bit 0,(ix+2)
            jr nz,.four
            rrca
.four:      push bc
            ld bc,5
            add hl,bc
            pop bc
            and 3
            jr z,.at
.sh:        add hl,de
            dec a
            jr nz,.sh
.at:        ld a,(ix+0)
            ld (.w+1),a
            add a,a
            ld e,a                  ; a row's bytes
            ld a,(ix+1)
            ld (.rows+1),a
            ; ---- top and bottom
            ld a,b
            or a
            jp p,.top
            neg
            ld b,a
            ld a,(.rows+1)
            sub b
            ret c
            ret z
            ld (.rows+1),a
            ld d,0
.sk:        add hl,de
            djnz .sk
.top:       ld a,ROWS
            sub b
            ret c
            ret z
            ld d,a
            ld a,(.rows+1)
            cp d
            jr c,.fits
            ld a,d
            ld (.rows+1),a
.fits:      ; ---- left and right
            xor a
            ld (.skip+1),a
            sra c
            sra c
            jp p,.left
            ld a,c
            neg
            ld d,a                  ; cells cut off
            ld a,(.w+1)
            sub d
            ret c
            ret z
            ld (.w+1),a
            ld a,d
            add a,a
            ld (.skip+1),a
            ld e,a
            ld d,0
            add hl,de
            ld c,0
.left:      ld a,32
            sub c
            ret c
            ret z
            ld d,a
            ld a,(.w+1)
            sub d
            jr c,.in
            jr z,.in
            ld e,a
            add a,a
            ld (.skip+1),a
            ld a,d
            ld (.w+1),a
.in:        ex de,hl                ; DE = the drawing
            ld a,(.w+1)
            neg
            add a,32
            ld (.stride+1),a
            ld l,b
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,l
            or c
            ld l,a
            ld a,h
            add a,HIGH(BUF)
            ld h,a
            ex de,hl                ; HL = the drawing, DE = the picture
.rows:      ld c,0
.w:         ld b,0
.cell:      ld a,(de)
            and (hl)
            inc hl
            or (hl)
            inc hl
            ld (de),a
            inc de
            djnz .cell
.skip:      ld a,0
            add a,l
            ld l,a
            jr nc,.n1
            inc h
.n1:
.stride:    ld a,0
            add a,e
            ld e,a
            jr nc,.n2
            inc d
.n2:        dec c
            jr nz,.w
            ret

; A blast where enemy (ohdr) is, A = 1-15 of its life
blast:      dec a
            cp 12
            ret nc
            ld c,a
            ld hl,blasts            ; a whole flock going up at once: from the third on, every other picture
            inc (hl)
            ld a,(hl)
            cp 3
            jr c,.all
            ld a,(blink)
            add a,(hl)
            rra
            ret c
.all:       ld a,c
            srl a
            srl a
            ld c,a                  ; 0-2: which drawing...
            ld a,(ohdr+3)           ; ... at which size
            ld b,0
            cp 6
            jr c,.s
            ld b,3
            cp 12
            jr c,.s
            ld b,6
.s:         ld a,(ohdr+1)
            ld (bx),a
            ld a,(ohdr+2)
            ld (by),a
            ld a,b
            add a,c
            ; ---- drawing A of A_BURST, its middle at (bx), (by)
burst:      ld hl,A_BURST
centred:    add a,a
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
at_middle:  push hl
            pop ix
            ld a,(ix+0)             ; its width is 4 x cells - 4
            add a,a
            sub 2
            ld b,a
            ld a,(bx)
            sub b
            ld c,a
            jp pe,.off              ; (past 127: only at the right edge)
            ld a,(ix+1)
            srl a
            ld b,a
            ld a,(by)
            sub b
            ld b,a
            jp sprite
.off:       ret

; ---------------------------------------------------------------- our bolts, their fire, the sight
draw_shots: call balls_go
            ld a,(over)
            or a
            ret nz
            ld a,(shot)
            or a
            jr z,.sight
            cp 3
            jr nc,.sight
            ld c,4                  ; the left gun
            call bolt
            ld c,122
            call bolt
.sight:     ld a,(sightx)
            ld (bx),a
            ld a,(sighty)
            ld (by),a
            ld hl,A_SIGHT
            ld a,(shot)
            or a
            jr z,.s
            ld hl,A_LOCK
.s:         jp at_middle

; A bolt from the bottom at x = C towards the sight: the first half of the way when (shot) is 1, the rest when it is 2
bolt:       ld a,(sighty)
            ld b,a
            ld a,ROWS-1
            sub b                   ; rows to climb
            ld (.n+1),a
            ld l,a
            ld h,HIGH(recip)
            ld a,LOW(recip)
            add a,l
            ld l,a
            jr nc,.r
            inc h
.r:         ld a,(hl)               ; 256 / rows
            push af
            ld a,(sightx)
            srl a
            ld l,a
            ld a,c
            srl a
            ld b,a
            ld a,l
            sub b
            ld l,a                  ; half the way across, signed
            pop af
            push bc
            call smul
            add hl,hl               ; how far across for each row, 8.8
            ex de,hl
            pop bc
            ld b,c
            ld c,0                  ; BC = x, 8.8
.n:         ld a,0
            srl a
            jr nz,.some
            inc a
.some:      ld (.cnt+1),a
            ld hl,BUF+(ROWS-1)*32
            ld a,(shot)
            dec a
            jr z,.cnt
            ld a,(.cnt+1)           ; the second half: start further up
            push hl
            ld h,b
            ld l,c
.up:        add hl,de
            dec a
            jr nz,.up
            ld b,h
            ld c,l
            pop hl
            ld a,(.cnt+1)
            push de
            ld de,-32
.up2:       add hl,de
            dec a
            jr nz,.up2
            pop de
.cnt:       ld a,0
.row:       push af
            push hl
            ld a,b
            rrca
            rrca
            and 31
            or l
            ld l,a
            ld a,b
            and 3
            push de
            ld de,dots
            add a,e
            ld e,a
            ld a,(shot)             ; near the guns: twice as wide
            dec a
            ld a,(de)
            jr nz,.thin
            ld a,e
            add a,4
            ld e,a
            ld a,(de)
            call .set
            ld a,e
            add a,4
            ld e,a
            ld a,(de)
            inc hl
.thin:      call .set
            pop de
            pop hl
            ld a,c                  ; x += step
            add a,e
            ld c,a
            ld a,b
            adc a,d
            ld b,a
            ld a,l                  ; a row up
            sub 32
            ld l,a
            jr nc,.nb
            dec h
.nb:        pop af
            dec a
            jr nz,.row
            jp tick2
.set:       push bc                 ; the dots A at HL: yellow = 01
            ld c,a
            or (hl)
            ld b,a
            ld a,c
            and $AA
            cpl
            and b
            ld (hl),a
            pop bc
            ret
dots:       db $F0,$3C,$0F,$03, $FF,$3F,$0F,$03, $00,$C0,$F0,$FC
            assert HIGH(dots) == HIGH(dots+11)

; Their fire: a ball grows as it comes at us.  Shoot it, or slide away
balls_go:   ld iy,balls
            ld b,4
.l:         push bc
            ld a,(iy+0)
            or a
            jr z,.none
            ld e,a
            ld d,0
            ld hl,BALLT-1           ; how far along, 0-64
            add hl,de
            ld c,(hl)
            ld a,64                 ; x
            ld b,(iy+1)
            call .way
            ld (iy+4),a
            ld (bx),a
            ld a,44
            ld b,(iy+2)
            call .way
            ld (iy+5),a
            ld (by),a
            ; ---- shot?
            ld a,(hitnow)
            or a
            jr z,.fly
            ld a,(sightx)
            sub (iy+4)
            add a,8
            cp 17
            jr nc,.fly
            ld a,(sighty)
            sub (iy+5)
            add a,6
            cp 13
            jr nc,.fly
            ld (iy+0),0
            ld a,3
            call sfx
            ld a,4
            call burst
            jr .none
.fly:       ld a,(iy+0)
            srl a
            srl a
            ld hl,A_BALL
            call centred
            inc (iy+0)
            ld a,(iy+0)
            cp 25
            jr c,.none
            ld (iy+0),0
            ld a,(lat)              ; is the ship still where it was aimed?
            sub (iy+3)
            add a,20
            cp 41
            ld b,3
            call c,damage
.none:      ld de,6
            add iy,de
            pop bc
            dec b
            jp nz,.l
            ret
; A = B + (A - B) x C / 64
.way:       sub b
            ld l,a
            push bc
            ld a,c
            call smul
            pop bc
            add hl,hl
            add hl,hl
            ld a,h
            add a,b
            ret

; HL = A (0-255) x L (signed)
smul:       ld h,a
            ld a,l
            or a
            jp p,umul
            neg
            ld l,a
            call umul
            xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
            ret
; HL = H x L
umul:       ld e,l
            ld l,0
            ld d,l
            ld b,8
.b:         add hl,hl
            jr nc,.n
            add hl,de
.n:         djnz .b
            ret

; ---------------------------------------------------------------- words and arrows over the picture
overlay:    ld a,(warn)
            or a
            jr z,.now
            ld b,a
            ld a,(blink)
            and 4
            jr z,.now
            ld a,64+34
            ld hl,A_RIGHT
            dec b
            jr z,.arrow
            ld a,64-34
            ld hl,A_LEFT
.arrow:     ld (bx),a
            ld a,40
            ld (by),a
            call at_middle
.now:       ld a,(demo)
            or a
            ret z
            ld a,(blink)
            and 16
            ret z
            ld hl,s_press
            ld de,BUF+3*32+9
; Letters at HL ($FF ends) to DE, on the screen or in BUF
print:      ld a,(hl)
            inc hl
            cp $FF
            ret z
            push hl
            call glyph
            pop hl
            jr print
glyph:      ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            push de
            ld b,5
.g:         ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,.g1
            inc d
.g1:        djnz .g
            pop de
            inc de
            ret

cls:        ld hl,VRAM              ; half in one blanking, half in the next: no snow
            ld b,2
.h:         push bc
            push hl
            call waitfs
            pop hl
            ld d,h
            ld e,l
            inc de
            ld (hl),$AA
            ld bc,1024
            ldir
            pop bc
            djnz .h
            ret

e_file:     ld hl,s_efile
            jr fatal
e_card:     ld hl,s_ecard
            jr fatal
e_old:      ld hl,s_eold
            jr fatal
e_frag:     ld hl,s_efrag
fatal:      ld de,VRAM+32*50+2
            call print
.h:         jr .h
