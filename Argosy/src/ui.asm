; =====================================================================
;  ui.asm - the menus' look, laid out for the VZ's 32 x 16 text screen
;
;  Cells are kept in MENU_CELLS (40 a row, the first 32 shown) with an
;  attribute each in MENU_STYLES: bit 0 = inverse, bit 3 (RAW) = the cell
;  is a VDG code as it stands, for coloured blocks.  Menus use rows 0-15;
;  charts have seven rows under the picture, 18-24.
; =====================================================================
RAW             equ 8
UI_INV          equ (WHITE<<4)+BLUE     ; inverse: key caps, the selection
UI_LABEL        equ CYAN<<4
MAP_ROW         equ 18                  ; the first text row of a chart

; block colours
SG_GREEN        equ 00h
SG_YELLOW       equ 10h
SG_BLUE         equ 20h
SG_RED          equ 30h
SG_BUFF         equ 40h
SG_CYAN         equ 50h
SG_MAGENTA      equ 60h
SG_ORANGE       equ 70h

; ---------------------------------------------------------------------
; ui_frame: clear the screen, a bar in colour A with the title HL, and
; the keys DE (0: none) along the bottom.  ui_mapframe: the same round a
; chart's seven rows
; ---------------------------------------------------------------------
ui_mapframe:
        ld bc,24*256+MAP_ROW
        call ui_frame.at
        jp chart_geometry
ui_frame:
        ld bc,15*256+0
.at:    ld (ui_c),a
        push bc
        push de
        push hl
        ld a,WHITE<<4
        call cls
        pop hl
        pop de
        pop bc
        push bc
        push de
        push hl
        ld d,15                         ; the bar: solid blocks
        call ui_blocks
        pop hl
        call centre_col                 ; the title in it, a space each side
        dec b
        push hl
        call vaddr
        pop hl
        ld c,UI_INV
        xor a
        call putc
        inc de
        call print
        xor a
        call putc
        pop hl                          ; the keys
        pop bc
        ld a,h
        or l
        ret z
        ld a,b
        ld (ui_f),a
        push hl
        ld c,1
        ld a,UI_INV
        call clear_rows
        pop hl
        ld a,(ui_f)
        ld c,a
        ld a,UI_INV
        jp print_centre

; row C: a thin line in the screen's colour
ui_stripe:
        ld d,12
; row C: 32 blocks of pattern D in colour (ui_c)
ui_blocks:
        push bc
        ld a,c
        push de
        call row_addr
        pop de
        ld a,(ui_c)
        or d
        or 80h
        ld b,32
.l:     ld (hl),a
        set 3,h
        ld (hl),RAW
        res 3,h
        inc hl
        djnz .l
        pop bc
        ret

; ---------------------------------------------------------------------
; ui_bar: at DE, eight cells showing value B of capacity C (both under
; 128) in colour A, on black.  DE -> after it.
; ---------------------------------------------------------------------
ui_bar: or 80h
        ld (ui_b),a
        push de
        ld a,b
        ld e,c
        call scale16                    ; L = 0..16
        pop de
        ld h,8
        ld c,RAW
.c:     ld a,l
        sub 2
        jr c,.part
        ld l,a
        ld a,(ui_b)
        or 12                           ; (the top half: rows stay apart)
        jr .put
.part:  ld a,l
        ld l,0
        or a
        ld a,80h
        jr z,.put
        ld a,(ui_b)
        or 8                            ; half a cell
.put:   call putc
        inc de
        dec h
        jr nz,.c
        ret

; ---------------------------------------------------------------------
; ui_items: from HL until FFh: db column, row, "KEY", 0, "LABEL", 0.
; The key is in inverse.
; ---------------------------------------------------------------------
ui_items:
.l:     ld a,(hl)
        cp 0FFh
        ret z
        ld b,a
        inc hl
        ld c,(hl)
        inc hl
        call vaddr
        ld c,UI_INV
        call print
        inc de
        ld c,UI_LABEL
        call print
        jr .l

; ui_label: print the label HL at (B, C), then go on in white
ui_label:
        ld a,UI_LABEL
        call print_at
        ld c,WHITE<<4
        ret

; HL = "prefix" + the name of system A, in ui_buf
ui_title2:
        push af
        ld de,ui_buf
.c:     ld a,(hl)
        ld (de),a
        inc hl
        inc de
        or a
        jr nz,.c
        dec de
        pop af
        push de
        call sys_name
        pop de
.n:     ld a,(hl)
        ld (de),a
        inc hl
        inc de
        or a
        jr nz,.n
        ld hl,ui_buf
        ret
