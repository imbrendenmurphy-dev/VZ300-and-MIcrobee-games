; =====================================================================
;  text.asm - the 3 x 5 font on the 128 x 64 bitmap (32 characters a
;  row, a character a byte), clearing, and the text screen
;
;  Strings are ASCII, 0-terminated.  Codes 1-3 are the status icons (gem,
;  mosaic piece, beast); codes 10h-13h inside a string change the ink to
;  colour 0-3.
; =====================================================================

; set_ink: A = ink colour, B = paper colour (0-3)
set_ink:
        push hl
        call fill_of
        ld h,a                      ; ink fill
        ld a,b
        call fill_of
        ld (pc_paper+1),a           ; paper fill
        xor h
        ld (pc_mask+1),a            ; paper ^ ink
        pop hl
        ret

; A = the fill byte of colour A (0-3)
fill_of:
        and 3
        ld l,a
        add a,a
        add a,a
        add a,l                     ; *5
        ld l,a
        add a,a
        add a,a
        add a,a
        add a,a
        add a,l                     ; *17: *85 = *55h
        ret

; ink A on blue
ink:
        push bc
        ld b,BLUE
        call set_ink
        pop bc
        ret

; putc: character A at screen address DE (top row).  Keeps BC, DE, HL.
putc:
        push bc
        push de
        push hl
        ld l,a
        ld h,0
        ld b,h
        ld c,l
        add hl,hl
        add hl,hl
        add hl,bc                   ; *5
        ld bc,FONT
        add hl,bc
        ld b,5
putc_r: ld a,(hl)
pc_mask:
        and 0                       ; (paper ^ ink)
pc_paper:
        xor 0                       ; (paper)
        ld (de),a
        inc hl
        ld a,e
        add a,32
        ld e,a
        jr nc,$+3
        inc d
        djnz putc_r
        pop hl
        pop de
        pop bc
        ret

; print: HL = string, DE = screen address.  Returns DE after the text and
; HL after the 0.
print:
        call mark_de5
.l:     call poll                   ; (long lines in play)
        ld a,(hl)
        inc hl
        or a
        ret z
        cp 10h
        jr c,.ch
        cp 14h
        jr nc,.ch
        sub 10h
        call ink
        jr .l
.ch:    call putc
        inc de
        jr .l

; DE = SCREEN + C * 32 + B  (B = column, C = pixel row).  Keeps BC, HL.
vaddr:
        push hl
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,b
        add a,l
        ld l,a
        ld de,SCREEN
        add hl,de
        ex de,hl
        pop hl
        ret

; print at (B = column, C = pixel row) in ink A
print_at:
        call ink
        call vaddr
        jr print

; print centred on pixel row C, ink A
print_centre:
        call ink
; the same in the colours set already
print_centre_keep:
        push hl
        ld b,0
.n:     ld a,(hl)
        inc hl
        or a
        jr z,.e
        cp 10h
        jr c,.c
        cp 14h
        jr c,.n
.c:     inc b
        jr .n
.e:     ld a,32
        sub b
        srl a
        ld b,a
        pop hl
        call vaddr
        jr print

; fill pixel rows: B = first row, C = count, A = fill byte
clear_rows:
        push af
        push bc
        ld c,b
        ld b,0
        call vaddr                  ; DE = first row
        pop bc
        pop af
        ld h,d
        ld l,e
.r:     ld b,32
.c:     ld (hl),a
        inc hl
        djnz .c
        dec c
        jr nz,.r
        ret

; cls: the whole bitmap to fill byte A, graphics mode
cls:
        ld hl,SCREEN
        ld de,SCREEN+1
        ld bc,2047
        ld (hl),a
        ldir
        call poll
        ld a,MODE_GFX
        ld (mode),a
        jp plain_screen

; the flat screen layout, every row blitted every field
plain_screen:
        xor a
        ld (pblit),a
        jp blit_flat

; a heading: HL = text on a red bar (pixel rows 0-6), yellow ink
heading:
        push hl
        ld b,0
        ld c,7
        ld a,F_RED
        call clear_rows
        pop hl
        ld a,YELLOW
        ld b,RED
        call set_ink
        push hl
        ld b,0
.n:     ld a,(hl)
        inc hl
        or a
        jr z,.e
        inc b
        jr .n
.e:     ld a,32
        sub b
        srl a
        ld b,a
        ld c,1
        pop hl
        call vaddr
        jp print

; print lines: HL = list of (row, ink, text...0), ends with 0FFh; every
; line is centred
print_lines:
.l:     ld a,(hl)
        cp 0FFh
        ret z
        ld c,a
        inc hl
        ld a,(hl)
        inc hl
        call print_centre
        jr .l

; ---------------------------------------------------------------------
; numbers
; ---------------------------------------------------------------------
; A (0-99) as two digits at DE
print_dec2:
        ld b,'0'
.t:     cp 10
        jr c,.u
        sub 10
        inc b
        jr .t
.u:     push af
        ld a,b
        call putc
        inc de
        pop af
        add a,'0'
        call putc
        inc de
        ret

; A (0-255) as three digits at DE
print_dec3:
        ld l,a
        ld h,0
; HL (0-999) as three digits at DE
print_dec3w:
        ld b,'0'
.h:     push de
        ld de,100
        or a
        sbc hl,de
        pop de
        jr c,.h1
        inc b
        jr .h
.h1:    push de
        ld de,100
        add hl,de
        pop de
        ld a,b
        call putc
        inc de
        ld a,l
        jr print_dec2

; print play time h:mm:ss at DE
print_time:
        ld a,(ptime)
        add a,'0'
        call putc
        inc de
        ld a,':'
        call putc
        inc de
        ld a,(ptime+1)
        call print_dec2
        ld a,':'
        call putc
        inc de
        ld a,(ptime+2)
        jp print_dec2

; ---------------------------------------------------------------------
; the 32 x 16 text screen (the cavern table)
; ---------------------------------------------------------------------
; text_cls: text mode, every cell a space
text_cls:
        ld hl,SCREEN
        ld de,SCREEN+1
        ld bc,511
        ld (hl),20h
        ldir
        ld a,MODE_TEXT
        ld (mode),a
        jp plain_screen

; tprint: HL = string, DE = text cell address, C = 40h for inverse.
; Returns DE after the text.
tprint:
.l:     ld a,(hl)
        inc hl
        or a
        ret z
        call tputc
        jr .l

; tputc: ASCII A at DE (inverse if C = 40h)
tputc:
        and 3Fh
        or c
        ld (de),a
        inc de
        ret

; A (0-99) as two digits on the text screen
tdec2:
        ld b,'0'
.t:     cp 10
        jr c,.u
        sub 10
        inc b
        jr .t
.u:     push af
        ld a,b
        call tputc
        pop af
        add a,'0'
        jr tputc
