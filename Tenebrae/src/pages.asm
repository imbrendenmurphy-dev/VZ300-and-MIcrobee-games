; What ov_menu.asm and ov_tale.asm both need: a page off the card, numbers, how much of the castle she has seen, the way back to the game
leave:      ld a,$FF                ; (nothing counts as pressed until it has been let go)
            ld (held),a
            xor a
            ld (pressed),a
            ld (jbuf),a
            jp panel_make
; Page HL into BUF
page:       push hl
            xor a
            ld de,BUF
            ld b,1
            call r_load
            pop hl
            jr c,page
            ret
; Of 144 bytes at HL that count at IX, how many of a hundred -> A.  HL, IX go on
percent:    ld de,0
            ld b,144
.b:         ld a,(ix+0)
            inc ix
            and (hl)
            inc hl
            jr z,.next
.bit:       add a,a
            jr nc,.nb
            inc de
.nb:        or a
            jr nz,.bit
.next:      djnz .b
            push hl
            ld h,d                  ; x 50, and by half as many squares (x 100 is too much for 16 bits)
            ld l,e
            add hl,hl
            add hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            add hl,hl
            ld de,NSQ
            ld a,-1
.div:       inc a
            or a
            sbc hl,de
            jr nc,.div
            pop hl
            ret
; The number A at DE, three figures
number:     ld l,a
            ld h,0
number16:   ld a,G_SP               ; (no noughts in front)
            ld (.nought+1),a
            ld bc,-100
            call .d
            ld bc,-10
            call .d
            ld a,l
            jp glyph
.d:         ld a,-1
.s:         inc a
            add hl,bc
            jr c,.s
            or a
            sbc hl,bc
            or a
            jr nz,.fig
.nought:    ld a,G_SP
            jr .put
.fig:       push af
            xor a
            ld (.nought+1),a
            pop af
.put:       push hl
            call glyph
            pop hl
            ret
; The Ath of the texts at HL -> HL.  Keeps BC
nth:        push bc
            ld b,a
            or a
            jr z,.k
.l:         ld a,(hl)
            inc hl
            inc a
            jr nz,.l
            djnz .l
.k:         pop bc
            ret
            include "../build/squares.inc"
