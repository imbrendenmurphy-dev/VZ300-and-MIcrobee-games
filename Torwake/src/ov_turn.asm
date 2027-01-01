; TORWAKE: the glass turns.  Over what is solid (COLL), which is fetched anew afterwards, as with ov_menu.asm.  Sand winds in to us over the old picture, which stays on show
; while the pieces of the other age come off the card; then a ring of sand runs outwards, and inside it is the new one.  Nothing waits for a tune any more
            include "../build/const.inc"
            include "../build/main.equ"
            org COLL
            ld a,(muson)
            or a
            jr z,.fx
            ld a,TN_TURN            ; (blips, in the time that is left over)
            call tune_on
            jr .on
.fx:        ld a,7
            call sfx
.on:        call panel_make
            call camera
            ld hl,(hx)              ; our middle in the view
            ld de,(camx)
            or a
            sbc hl,de
            ld a,l
            ld (ctrx),a
            ld a,(camy)
            ld b,a
            ld a,(hy)
            sub b
            sub 7
            ld (ctry),a
; ---------------------------------------------------------------- in
            ld hl,SAND
            ld b,TURNA
.in:        push bc
            push hl
            ld b,3
.pc:        push bc
            call piece
            pop bc
            djnz .pc
            pop hl
            ld b,TURNN
.dot:       ld a,(ctry)
            add a,(hl)
            inc hl
            ld e,(hl)
            inc hl
            cp VROWS
            jr nc,.nd
            ld c,a
            ld a,(ctrx)
            add a,e
            jp m,.nd
            call dot
.nd:        djnz .dot
            push hl
            call us
            pop hl
            pop bc
            djnz .in
.rest:      call piece
            jr c,.rest
; ---------------------------------------------------------------- and out
            call age_css
            ld a,(sheet)            ; into a dark cave: no more than the light shows
            cp 11
            jr c,.ring
            ld a,(roomn)
            sub NHOUSES+1
            cp 4
            jp c,tune_off
.ring:      ld hl,RINGS
            ld b,TURNB
.out:       push bc
            push hl
            ld de,VROWS
            add hl,de
            ld (viewcopy_tab+1),hl
            ld a,VROWS
            ld (viewcopy_p+1),a
            call viewcopy_lit
            ld a,DARKR
            ld (viewcopy_p+1),a
            pop hl
            push hl
            call sand
            call us
            pop hl
            ld de,VROWS
            add hl,de
            pop bc
            djnz .out
            jp tune_off
; one piece of the new view.  C = there was one
piece:      ld de,0
            ld bc,(VROWS-1)*256+127
            call seek
            ret nc
            call piece_ask
            call piece_get
            scf
            ret
; we, the glass over us, and the picture is shown
us:         call draw_hero
            ld a,(ctry)
            sub 15
            jr c,.show
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(ctrx)
            rrca
            rrca
            and 31
            cp 31
            jr z,.show
            ld e,a
            ld d,HIGH(BUF)
            add hl,de
            ex de,hl
            ld a,G_GLASS
            call glyph
            ld a,G_GLASS+1
            call glyph
.show:      jp present
; a grain at A, C: in the two colours of sand, by turns
dot:        push hl
            push bc
            ld b,a
            and 3
            ld e,a
            ld l,c
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,b
            rrca
            rrca
            and 31
            or l
            ld l,a
            ld a,h
            or HIGH(BUF)
            ld h,a
            ld d,$0F                ; its place in the byte: two dots wide
            ld a,(css)
            or a
            ld a,$50
            jr z,.g
            xor a
.g:         ld b,a                  ; yellow or buff
            ld a,(grain)
            cpl
            ld (grain),a
            or a
            jr z,.k
            ld b,$F0                ; red or orange
.k:         ld c,$A0                ; and dark under it, or it is lost in the grass
            ld a,e
            or a
            jr z,.at
.s:         srl b
            srl b
            srl c
            srl c
            scf
            rr d
            scf
            rr d
            dec a
            jr nz,.s
.at:        ld a,(hl)
            and d
            or b
            ld (hl),a
            push bc
            ld bc,32
            add hl,bc
            pop bc
            ld a,h
            cp HIGH(BUF+VROWS*32)
            jr nc,.x
            ld a,(hl)
            and d
            or c
            ld (hl),a
.x:         pop bc
            pop hl
            ret
grain:      db 0
; The ring: on every row what lies between the half widths at HL and those of the next size
sand:       push hl
            pop ix
            exx
            ld hl,$4000             ; (the engine itself is as good as chance)
            exx
            ld a,(ctrx)
            rrca
            rrca
            and 31
            ld (mid),a
            ld a,(ctry)
            ld c,a
            ld hl,BUF
            ld b,VROWS
.row:       ld a,c
            or a
            jp p,.p
            neg
.p:         push bc
            push hl
            ld (.i+2),a
            add a,VROWS
            ld (.o+2),a
.i:         ld c,(ix+0)
.o:         ld b,(ix+0)
            ld a,b
            inc a
            jr z,.next
            inc c                   ; (none inside: 0 wide)
            sub c                   ; so many on each side
            jr z,.next
            ld b,a
            ld e,a
            ld a,(mid)              ; to the right from the middle + what is inside
            add a,c
            ld d,c
            push hl
            push de
            call .some
            pop de
            pop hl
            ld b,e
            ld a,(mid)
            sub d
            sub e
            inc a
            call .some
.next:      pop hl
            ld de,32
            add hl,de
            pop bc
            dec c
            djnz .row
            ret
; B cells from cell A (perhaps outside) on in the row at HL
.some:      ld e,a
.l:         ld a,e
            cp 32
            jr nc,.off
            push hl
            or l
            ld l,a
            exx
            inc hl
            ld a,(hl)
            exx
            ld c,a
            ld a,(css)
            or a
            ld a,c
            jr nz,.b
            or $55
            jr .have
.b:         and $AA
            ld c,a
            rrca
            or c
.have:      and $33
            ld c,a
            ld a,(hl)
            and $CC
            or c
            ld (hl),a
            pop hl
.off:       inc e
            djnz .l
            ret
ctrx:       db 0
ctry:       db 0
mid:        db 0
            include "../build/turn.inc"
