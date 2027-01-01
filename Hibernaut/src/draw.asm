; Sprites and lettering: from FOX FORCE FIVE / THE CHAMBER (draw.asm).
ROWS        equ VROWS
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
            push bc
            ld a,(.w+1)             ; where to jump into the row of cells: 6 bytes each
            ld c,a
            add a,a
            add a,c
            add a,a
            ld c,a
            ld b,0
            ld hl,.end
            or a
            sbc hl,bc
            ld (.go+1),hl
            pop bc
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
            ld h,a                  ; HL = the picture; the drawing is read with POP (interrupts are always off)
            ld (sprsp),sp
            ex de,hl
            ld sp,hl
            ex de,hl
.rows:      ld e,0
.go:        jp 0
.w:         ld a,0                  ; (never run: only holds how many cells)
.cells:     ds 0
            ; 26 times: POP BC (C = mask, B = data) / LD A,(HL) / AND C / OR B / LD (HL),A / INC HL
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
            db $C1,$7E,$A1,$B0,$77,$23,$C1,$7E,$A1,$B0,$77,$23
.end:       dec e
            jr z,.done
.stride:    ld a,0
            add a,l
            ld l,a
            jr nc,.skip
            inc h
.skip:      ld a,0                  ; what is cut off at the sides
            or a
            jr z,.whole
            ex de,hl
            ld b,l                  ; (E = rows left)
            ld l,a
            ld h,0
            add hl,sp
            ld sp,hl
            ex de,hl
            ld e,b
.whole:     ld a,e                  ; a big one takes long: look for the sync
            and 7
            jp nz,.go
            ld (sprat),sp
            ld sp,(sprsp)
            ld a,20
            call tickpoll
            ld sp,(sprat)
            jp .go
.done:      ld sp,(sprsp)
            ret
sprsp:      dw 0
sprat:      dw 0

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
            ld a,(css)              ; in the Grey Age the letters are buff: cyan would drown
            or a
            ld bc,font
            jr z,.f
            ld bc,font2
.f:         add hl,bc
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
; ---------------------------------------------------------------- a drawing back to front (drawm in game.asm): HL = its rows of mask, data; IX = where to, 5 bytes on; A = cells, 4 or 6; A' = rows.  (3,700 T for 4 x 14)
mirror:     add a,a
            ld e,a
            add a,a
            ld (.n4+1),a
            cp 24
            ld a,0
            jr z,.six
            ld a,18
.six:       ld (.row+1),a
            push ix
            pop bc
            ld d,b
            ld a,c
            add a,e
            add a,4
            ld e,a                  ; DE = a row's last byte
            ld b,HIGH(A_MIR)
            ld (sprsp),sp
            ld sp,hl
.row:       jr .cells
.cells:     ; 6 times: POP HL (L = mask, H = data) / LD C,H / LD A,(BC) / LD (DE),A / DEC E / LD C,L / LD A,(BC) / LD (DE),A / DEC E
            db $E1,$4C,$0A,$12,$1D,$4D,$0A,$12,$1D,$E1,$4C,$0A,$12,$1D,$4D,$0A,$12,$1D
            db $E1,$4C,$0A,$12,$1D,$4D,$0A,$12,$1D,$E1,$4C,$0A,$12,$1D,$4D,$0A,$12,$1D
            db $E1,$4C,$0A,$12,$1D,$4D,$0A,$12,$1D,$E1,$4C,$0A,$12,$1D,$4D,$0A,$12,$1D
            ld a,e
.n4:        add a,0
            ld e,a
            ex af,af'
            dec a
            jr z,.done
            ex af,af'
            jr .row
.done:      ld sp,(sprsp)
            ld a,28
            jp tickpoll
