; Everything drawn into BUF over the film, and lettering.

; ---------------------------------------------------------------- the enemies that came with the picture
draw_objs:  xor a
            ld (tgx),a
            ld (blasts),a
            ld hl,OBJS
.next:      ld a,(hl)
            or a
            jr nz,.one
            ld (smart),a
            ret
.one:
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
            jp nz,.dying
            ; ---- alive.  The nearest one near the middle is what the demo pilot goes for
            ld a,(ohdr+1)
            cp 118
            jr nc,.notgt
            cp 9
            jr c,.notgt
            ld (tgx),a
            ld a,(ohdr+2)
            ld (tgy),a
.notgt:     ld a,(ohdr)
            ld b,a
            ld a,(silv)             ; Silver's shot
            cp b
            jr nz,.nsil
            xor a
            ld (silv),a
            ld e,25
            jr .hit
.nsil:      ld e,8
            ld a,(smart)            ; Vixen's sweep
            or a
            jr nz,.hit
            ld b,0                  ; how to draw it
            ld a,(hitnow)
            or a
            jp z,.draw
            ld a,(lockt)            ; Fennec's marks: near enough will do
            or a
            ld de,$0203
            jr z,.tol
            ld de,$090E
.tol:       ld a,(sightx)           ; in the sight?
            ld c,a
            ld a,(ohdr+1)
            sub c
            jr nc,.p1
            neg
.p1:        ld c,a
            ld a,(ohdr+3)
            add a,e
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
            add a,d
            cp c
            jr c,.draw
            ld e,1
.hit:       inc h                   ; objhp
            ld a,(hl)
            sub e
            jr nc,.hp
            xor a
.hp:        ld (hl),a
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
.skip:      ld a,(ohdr+5)           ; (counted in pairs)
            ld e,a
            ld d,0
            add hl,de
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
            ld a,(ohdr+5)           ; (counted in pairs)
            ld e,a
            ld d,0
            add hl,de
            add hl,de
            jp .next

; A sprite from the card at HL: rows, address, the rows (see tools/canyon.py).  Red dots are clear: keytab has 11 for
; every dot that is not red, so the new byte is (screen | keytab[c]) & c
; Where S_FLAGS has 16 green dots are clear instead (set_key), so an enemy can have red: keytab has 11 for every green dot,
; and the new byte is (screen & keytab[c]) | c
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
.k1:        or (hl)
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
.k2:        or (hl)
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
.k3:        or (hl)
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
            ld a,(CFX)
            jr z,.y
            bit 5,l                 ; one row and the next
            ld a,(CFX+1)
            jr z,.y
            ld a,(CFX+2)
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
.k4:        cpl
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

; A = 0: red is clear   16: green is
set_key:    ld hl,keymode
            cp (hl)
            ret z
            ld (hl),a
            or a
            ld hl,$A1B6             ; OR (HL) / AND C
            ld de,$032F             ; CPL
            jr z,.p
            ld hl,$B1A6             ; AND (HL) / OR C
            ld de,$0000             ; NOP
.p:         ld (run.k1),hl
            ld (run.k2),hl
            ld (run.k3),hl
            ld a,e
            ld (run_fx.k4),a
            ld e,0                  ; D the clear colour, E what to turn over
            ld a,d
            or a
            jr nz,.g
            dec e
.g:         ld hl,keytab
.b:         ld c,l
            ld b,4
            xor a
.d:         rlc c                   ; two bits of the byte
            rlc c
            add a,a
            add a,a
            push af
            ld a,c
            and 3
            cp d
            jr z,.red
            pop af
            or 3
            push af
.red:       pop af
            djnz .d
            xor e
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
draw_shots: call cell_go            ; (res.asm: and then balls_go)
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
            sub 10
            ld c,a
            and 3
            ld e,a                  ; which of the 8 routines
            ld a,(shot)
            or a
            jr z,.s
            set 2,e
.s:         ld d,0
            ld hl,sights
            add hl,de
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            ld a,(sighty)
            sub 5
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,c
            srl a
            srl a
            or l
            ld l,a
            ld a,h
            add a,HIGH(BUF)
            ld h,a
            ret                     ; there

; The sight is in every picture, and there is little time in one: so it is drawn by code made from A_SIGHT and A_LOCK, a routine
; for each of the four shifts.  It lies where the pages' lists are made later (SCRIPT): then nobody flies.
gen_sight:  ld de,SCRIPT
            ld ix,sights
            ld hl,A_SIGHT+5
            call .four
            ld hl,A_LOCK+5
.four:      ld b,4
.sh:        push bc
            ld (ix+0),e
            ld (ix+1),d
            inc ix
            inc ix
            ld b,SROWS
.row:       push bc
            ld bc,SCELLS*256        ; B cells, C steps to the right that are due
.cell:      ld a,(hl)
            inc hl
            inc a
            jr z,.none
            dec a
            push af
            inc c
            jr .st
.step:      ld a,$2C                ; INC L
            ld (de),a
            inc de
.st:        dec c
            jr nz,.step
            pop af
            or a
            jr z,.solid
            push af
            ld a,$7E                ; LD A,(HL) / AND mask / OR dots / LD (HL),A
            ld (de),a
            inc de
            ld a,$E6
            ld (de),a
            inc de
            pop af
            ld (de),a
            inc de
            ld a,$F6
            ld (de),a
            inc de
            ld a,(hl)
            ld (de),a
            inc de
            ld a,$77
            ld (de),a
            inc de
            jr .none
.solid:     ld a,$36                ; LD (HL),dots
            ld (de),a
            inc de
            ld a,(hl)
            ld (de),a
            inc de
.none:      inc hl
            inc c
            djnz .cell
            ld a,32-SCELLS          ; on to the next row: LD A,n / ADD A,L / LD L,A / JR NC,+1 / INC H
            add a,c
            push hl
            ld hl,.down
            push af
            ld a,(hl)
            ld (de),a
            inc hl
            inc de
            pop af
            ld (de),a
            inc de
            ld bc,5
            ldir
            pop hl
            pop bc
            djnz .row
            ld a,$C9
            ld (de),a
            inc de
            pop bc
            djnz .sh
            ret
.down:      db $3E,$85,$6F,$30,$01,$24
SCELLS      equ 6                   ; (build.py: ringed)
SROWS       equ 11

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
            cpl
            and (hl)
            ld b,a
            ld a,(CFX)
            and c
            or b
            ld (hl),a
            pop bc
            ret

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
            ld a,(blink)            ; always there, and it runs the way we should go
            and 12
            dec b
            jr z,.right
            neg
            add a,36
            ld hl,A_LEFT
            jr .arrow
.right:     add a,92
            ld hl,A_RIGHT
.arrow:     ld (bx),a
            ld a,42
            ld (by),a
            call at_middle
.now:       ld a,(S_BOSS)           ; how much its shield has left
            or a
            call nz,boss_bar
            ld a,(notet)
            or a
            jr z,.nonote
            ld hl,(note)
            ld de,BUF+5*32+7
            call print
.nonote:    ld a,(over)             ; a ship is gone: nobody shall miss that
            cp 14
            jr nc,lostbox
            ld a,(newt)
            or a
            jr nz,newbox
            ld a,(demo)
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
            ld bc,FONT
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

; SHIP LOST, and how many are left; then the same for the new one
newbox:     dec a
            ld (newt),a
            ld hl,s_new
            ld c,0
            jr sign
lostbox:    ld hl,s_lost
            ld c,1
sign:       ld a,(signs)            ; drawn once (that takes a while), then copied
            dec a
            cp c
            jr nz,.new
            ld hl,SIGNS
            ld de,BUF+14*32+5
            ld b,24
.cp:        push bc
            ld bc,22
            ldir
            ld a,e
            add a,10
            ld e,a
            jr nc,.cn
            inc d
.cn:        pop bc
            ld a,b
            and 7
            call z,tick2
            djnz .cp
            jr .edges
.new:       ld a,c
            inc a
            ld (signs),a
            push bc
            push hl
            ld hl,BUF+14*32+5
            ld bc,$1616
            call box
            pop hl
            ld de,BUF+18*32+7
.l:         ld a,(hl)
            inc hl
            cp $FF
            jr z,.under
            push hl
            push de
            call glyph2
            pop de
            inc de
            inc de
            pop hl
            jr .l
.under:     pop bc
            ld a,(g_lives)
            sub c
            ld hl,s_none
            ld de,BUF+30*32+10
            jr z,.say
            dec a
            ld hl,s_last
            ld de,BUF+30*32+11
            jr z,.say
            inc a
            call glyph
            ld hl,s_left
.say:       call print
            ld hl,BUF+14*32+5
            ld de,SIGNS
            ld b,24
.kp:        push bc
            ld bc,22
            ldir
            ld c,10
            add hl,bc
            pop bc
            djnz .kp
.edges:     ld hl,BUF+14*32+5       ; red and yellow by turns
            call .edge
            ld hl,BUF+15*32+5
            call .edge
            ld hl,BUF+36*32+5
            call .edge
            ld hl,BUF+37*32+5
.edge:      ld a,(blink)
            and 4
            ld a,(CFX)
            jr z,.y
            ld a,$FF
.y:         ld b,22
.e:         ld (hl),a
            inc hl
            djnz .e
            ret

; letter A twice as big, at DE in BUF
glyph2:     push de
            ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,FONT
            add hl,bc
            pop de
            ld b,5
.r:         push bc
            ld c,(hl)
            inc hl
            push hl
            call .half
            ld (de),a
            ld b,a
            ld hl,32
            add hl,de
            ld (hl),b
            inc hl
            inc de
            call .half
            ld (de),a
            ld (hl),a
            ld de,31
            add hl,de
            ex de,hl
            pop hl
            pop bc
            djnz .r
            ret
; the next two dots of C, each twice
.half:      push hl
            call .dot
            ld h,a
            call .dot
            rrca
            rrca
            rrca
            rrca
            or h
            pop hl
            ret
.dot:       rlc c
            rlc c
            ld a,c
            and 3
            ld l,a
            add a,a
            add a,a
            or l
            rlca
            rlca
            rlca
            rlca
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

; 20 cells along the top: what the boss can still take
boss_bar:   ld l,a
            ld h,HIGH(objst)
            ld a,(hl)
            or a
            ret nz
            inc h
            ld a,(S_BSH)
            ld b,a
            ld a,(hl)
            inc b
            jr .s
.sh:        srl a
.s:         djnz .sh
            inc a
            ld c,a                  ; cells left
            ld hl,BUF+1*32+6
            call .row
            ld hl,BUF+2*32+6
.row:       ld b,20
            ld e,c
.c:         ld a,(CFX)
            dec e
            jp p,.on
            ld a,$FF
.on:        ld (hl),a
            inc hl
            djnz .c
            ret
