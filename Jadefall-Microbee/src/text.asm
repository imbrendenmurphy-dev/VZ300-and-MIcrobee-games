; =====================================================================
;  text.asm - the font (PCG bank 15), pages of text, the status rows
;  Video RAM is written with the picture off, or just after wait_vb.
; =====================================================================
; str: HL = text (0 ends it) at screen address DE, in colour (pen) -> HL after the 0
str:        ld a,$80
            out (P_VID),a
            push de
            push hl
.c:         ld a,(hl)
            inc hl
            or a
            jr z,.a
            or $80
            ld (de),a
            inc de
            jr .c
.a:         ld (st_end),hl
            pop hl
            pop de
            push de
            push hl
            ld a,$90
            out (P_VID),a
.b:         ld a,(hl)
            inc hl
            or a
            jr z,.d
            ld a,BK_FONT
            ld (de),a
            inc de
            jr .b
.d:         pop hl
            pop de
            push de
            set 3,d
            ld a,$80
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            ld a,(pen)
            ld c,a
.e:         ld a,(hl)
            inc hl
            or a
            jr z,.f
            ld a,c
            ld (de),a
            inc de
            jr .e
.f:         xor a
            out (P_COL),a
            pop de
            ld hl,(st_end)
            ret
; putc: one character A at DE (kept), in (pen)
putc:       or $80
            ld c,a
            ld a,$80
            out (P_VID),a
            ld a,c
            ld (de),a
            ld a,$90
            out (P_VID),a
            ld a,BK_FONT
            ld (de),a
            ld a,$80
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            set 3,d
            ld a,(pen)
            ld (de),a
            res 3,d
            xor a
            out (P_COL),a
            ret

; blank_cells: BC cells from screen address DE: spaces in the font, white on black
blank_cells:
            ld h,d
            ld l,e
            ld a,$80
            out (P_VID),a
            ld a,$A0
            call .fill
            ld a,$90
            out (P_VID),a
            ld a,BK_FONT
            call .fill
            ld a,$80
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            set 3,h
            ld a,WHITE_INK
            call .fill
            xor a
            out (P_COL),a
            ret
.fill:      push hl
            push bc
            ld d,h
            ld e,l
            inc de
            ld (hl),a
            dec bc
            ldir
            pop bc
            pop hl
            ret
; box: DE = top left, B = rows, C = columns: a framed black box
box:        push bc
            push de
.r:         push bc
            push de
            ld b,0
            call blank_cells
            pop de
            ld hl,40
            add hl,de
            ex de,hl
            pop bc
            djnz .r
            pop de
            pop bc
            ld a,1
            call .line
            dec b
            dec b
.m:         push bc
            push de
            ld a,4
            call putc_bc
            ld a,c
            dec a
            add a,e
            ld e,a
            jr nc,.k
            inc d
.k:         ld a,4
            call putc_bc
            pop de
            ld hl,40
            add hl,de
            ex de,hl
            pop bc
            djnz .m
            ld a,6
; a corner A, dashes, the other corner; DE -> the next row
.line:      push bc
            push de
            push af
            call putc_bc
            ld b,c
            dec b
            dec b
.l:         inc de
            ld a,2
            call putc_bc
            djnz .l
            inc de
            pop af
            cp 1
            ld a,3
            jr z,.x
            ld a,5
.x:         call putc_bc
            pop de
            ld hl,40
            add hl,de
            ex de,hl
            pop bc
            ret
putc_bc:    push bc
            call putc
            pop bc
            ret

; page_begin: an empty page with a border, the picture off
page_begin: call display_off
            ld a,BROWN_INK
            ld (pen),a
            ld de,$F000
            ld bc,ROWS*256+40
            jp box
BROWN_INK   equ 3
SALMON_INK  equ 9

; lines: HL = (colour, column, text, 0) ..., 0 ends; DE = the first row's address; every other row
lines:      ld a,(hl)
            or a
            ret z
            ld (pen),a
            inc hl
            ld a,(hl)
            inc hl
            push de
            add a,e
            ld e,a
            jr nc,.k
            inc d
.k:         call str
            pop de
            push hl
            ld hl,80
            add hl,de
            ex de,hl
            pop hl
            jr lines

; ---------------------------------------------------------------------
; the status rows.  They are built in HUDBUF and go up in a blanking.
; row 1: the room, the Sun Stones, the treasures.  row 2: a message, else the kit
hud_draw:   ld hl,HUDBUF
            ld de,HUDBUF+1
            ld bc,79
            ld (hl),$A0
            ldir
            ld hl,HUDBUF+80
            ld de,HUDBUF+81
            ld bc,79
            ld (hl),WHITE_INK
            ldir
            ld hl,rm_name
            ld de,HUDBUF+1
            ld c,YELLOW_INK
            call .put
            ld a,(stones)           ; three Sun Stones, filled in as they're found
            ld b,a
            ld c,3
            ld hl,HUDBUF+29
.s:         ld a,b
            or a
            ld (hl),$80+8
            ld a,8
            jr z,.e
            dec b
            ld (hl),$80+7
            ld a,LIME_INK
.e:         push hl
            ld de,80
            add hl,de
            ld (hl),a
            pop hl
            inc hl
            inc hl
            dec c
            jr nz,.s
            ld hl,HUDBUF+36
            ld (hl),$80+9
            ld a,(treasures)
            call two_dig
            ld a,l
            ld l,h
            ld h,a
            ld a,h
            or $80
            ld (HUDBUF+37),a
            ld a,l
            or $80
            ld (HUDBUF+38),a
            ld hl,HUDBUF+80+36
            ld (hl),YELLOW_INK
            ld a,(hud_timer)
            or a
            jr nz,.msg
            ld hl,HUDBUF+41         ; what Kit carries
            ld a,(have_lantern)
            or a
            jr z,.nl
            ld (hl),$80+10
            ld a,YELLOW_INK
            ld (HUDBUF+80+41),a
            inc hl
            inc hl
.nl:        ld a,(have_grapnel)
            or a
            jr z,.up
            ld (hl),$80+11
            ld de,80
            add hl,de
            ld (hl),CYAN_INK
            jr .up
.msg:       ld hl,hud_text
            ld de,HUDBUF+41
            ld c,CYAN_INK
            call .put
.up:        ld a,1
            ld (hud_dirty),a
            ret
.put:       ld a,(hl)
            or a
            ret z
            or $80
            ld (de),a
            inc hl
            push hl
            ld hl,80
            add hl,de
            ld (hl),c
            pop hl
            inc de
            jr .put
; hud_show: now, with the picture off
hud_show:   ld de,$F000+28*40
            ld bc,80
            call blank_cells
            xor a
            ld (hud_dirty),a
            jp hud_up
hud_msg:    ld de,hud_text
            ld b,38
.c:         ld a,(hl)
            ld (de),a
            or a
            jr z,.e
            inc hl
            inc de
            djnz .c
            xor a
            ld (de),a
.e:         ld a,160
            ld (hud_timer),a
            jp hud_draw
hud_tick:   ld a,(hud_timer)
            or a
            ret z
            dec a
            ld (hud_timer),a
            ret nz
            jp hud_draw

; ---- the loading bar: row 28 under the title picture
bar_step:   call wait_vb             ; (it changes every register)
            ld a,(bar_n)
            inc a
            ld (bar_n),a
            ld e,a
            ld d,0
            ld hl,$F000+28*40+3
            add hl,de
            ex de,hl
            ld a,LIME_INK
            ld (pen),a
            ld a,14
            jp putc
bar_img:    ld a,(bar_i)            ; every few images
            inc a
            ld (bar_i),a
            and 7
            ret nz
            jr bar_step
