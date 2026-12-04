; =====================================================================
;  display.asm - composes menus, captions, charts and the title.  It
;  lives in upper bank 0 (mapper 3) and works in place on the page the
;  game has just finished: there is no second back buffer.
; =====================================================================
paint_screen:
        ld a,($687f)          ; colon toggles music
        cpl
        and 4
        ld b,a
        ld a,(f5_prev)
        xor b
        and b
        jr z,.music
        ld a,(mus_off)
        xor 1
        ld (mus_off),a
        ld a,(display_kind)             ; the title says which
        dec a
        jr nz,.music
        inc a
        ld (text_dirty),a
.music: ld a,b
        ld (f5_prev),a
        ld a,(display_kind)
        or a
        jp z,text_screen
        cp 5
        jr nc,.split
.page:  ld a,(page_ready)     ; a first page drawn over a menu
        or a
        ret z
        xor a
        ld (page_ready),a
        inc a
        ld (text_dirty),a
        ld a,(draw_bank)
        xor 8
        jp submit_page

.split: xor a
        ld (page_ready),a
        ld a,(split_active)
        or a
        jr z,.compose
        ld a,(split_dirty)
        or a
        ret z
.compose:
        call wait_page
        call wait_split
        ld a,(draw_bank)
        xor 8
        ld (cpage),a
        call split_facts
        ld a,(cpage)
        ld h,a
        ld l,0
        ld a,(split_active)
        or a
        jr z,.first
        ld (sp_src),hl        ; already split: in blocks, two a field
        ld a,6
        ld (sp_left),a
        ret
.first: ld a,h
        ld (up_src),a
        ld a,1
        ld (up_split),a       ; split from the next field on
        ld a,8
        ld (up_latch),a
        ld a,43
        ld (up_main),a
        ret

; captions on page (cpage): the message line, the title, the line below
; a gallery picture.  Blank lines cost next to nothing.
captions:
        ld a,(display_kind)
        dec a
        jr z,.title
        dec a
        jr z,.message
        ld hl,MENU_CELLS
        ld a,(cpage)
        ld d,a
        ld e,32                         ; (a row down: the very top can be cut off)
        call tiny_line
        ld a,(text_dirty)     ; the lower rows have one buffer of their
        or a                  ; own: only when the text has changed
        ret z
        xor a
        ld (text_dirty),a
        call low_clear
        ld hl,MENU_CELLS+40*20          ; a name, and two lines of notes
        ld de,FRAME_A+45*32
        call tiny_line
        ld hl,MENU_CELLS+40*22
        ld de,FRAME_A+52*32
        call tiny_line
        ld hl,MENU_CELLS+40*23
        ld de,FRAME_A+58*32
        call tiny_line
        jp .low
.message:                     ; in flight: the message is kept as pixels
        ld a,(text_dirty)
        or a
        jr z,.kept
        xor a
        ld (text_dirty),a
        ld hl,MENU_CELLS
        ld b,32
.any:   or (hl)
        inc hl
        djnz .any
        ld (msg_on),a
        or a
        ld hl,MENU_CELLS
        ld de,MSGBUF
        call nz,tiny_line
.kept:  ld a,(msg_on)
        or a
        ret z
        ld a,(cpage)
        ld d,a
        ld e,32
        ld hl,MSGBUF                    ; over the stars
        ld b,5*32
.over:  ld a,(hl)
        cp $aa
        jr z,$+3
        ld (de),a
        inc hl
        inc de
        djnz .over
        ret
.title: ld hl,logo_need       ; the logo stays on both pages
        ld a,(hl)
        or a
        jr z,.keys
        dec (hl)
        ld a,(cpage)
        ld d,a
        ld e,0
        ld hl,title_logo
        ld bc,32*16
        ldir
.keys:  ld a,(text_dirty)
        or a
        ret z
        xor a
        ld (text_dirty),a
        call low_clear
        ld hl,title_action
        ld de,FRAME_A+45*32
        call tiny_native
        ld hl,title_keys
        ld a,(joy_on)
        or a
        jr nz,.joy
        ld hl,title_keys_off
.joy:   ld de,FRAME_A+52*32
        call tiny_native
        ld hl,title_mus
        ld a,(mus_off)
        or a
        jr z,.mus
        ld hl,title_mus_off
.mus:   ld de,FRAME_A+58*32
        call tiny_native
.low:   ld a,1
        ld (up_low),a
        ret
low_clear:
        call wait_low
        ld hl,LOWBUF
        ld de,LOWBUF+1
        ld bc,21*32-1
        ld (hl),$aa
        ldir
        ret

; the labels, and seven rows of text under the picture
split_facts:
        ld a,(display_kind)
        cp 7
        call z,local_labels
        ld a,(cpage)
        add a,high (36*32)
        ld d,a
        ld e,low (36*32)
        ld hl,MENU_CELLS+MAP_ROW*40
        ld b,7
        call map_rows
        xor a
        ld (split_dirty),a
        ret

; B rows of 32 cells at HL (40 a row) to VDG codes at DE
map_rows:
        push bc
        ld b,32
.c:     set 3,h
        ld c,(hl)                       ; the attribute
        res 3,h
        ld a,(hl)
        bit 3,c
        jr nz,.put                      ; a coloured block
        push hl
        ld h,high mz_chars
        ld l,a
        ld a,(hl)
        pop hl
        or a
        jr nz,$+4
        ld a,32
        bit 0,c
        jr z,.put
        or $40
.put:   ld (de),a
        inc de
        inc hl
        djnz .c
        ld bc,8
        add hl,bc
        pop bc
        djnz map_rows
        ret

; Compact 4x6 captions. A whole character fits one byte on each scanline.
tiny_line:
        push hl                 ; nothing on it?
        ld b,32
        xor a
.look:  or (hl)
        inc hl
        djnz .look
        pop hl
        or a
        ret z
        push de
        ld de,linebuf
        ld b,1
        call map_rows
        pop de
        ld hl,linebuf
tiny_native:
        ld b,32
.ch:    ld a,(hl)
        or a
        jr z,.pad
        inc hl
.pad:
        push hl
        push de
        and 63
        add a,a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld a,h
        add a,high tiny_font
        ld h,a
        rept 5
        ld a,(hl)
        ld (de),a
        inc hl
        ld a,e
        add a,32
        ld e,a
        jr nc,$+3
        inc d
        endr
        pop de
        pop hl
        inc de
        djnz .ch
        ret

local_labels:
        ld hl,label_occupied
        ld de,label_occupied+1
        ld bc,32*8-1
        ld (hl),0
        ldir
        ld a,(target_sys)
        call map_label
        ld a,(cur_sys)
        call map_label
        ld a,(label_count)
        or a
        ret z
        ld b,a
        ld hl,map_labels
.loop:  ld a,(hl)
        inc hl
        push hl
        push bc
        call map_label
        pop bc
        pop hl
        djnz .loop
        ret
map_label:
        ld l,a
        ld h,high LCX
        ld a,(hl)
        cp 80
        ret nc
        ; x in text cells, beside the dot. Keep the four-letter call sign
        ; clear of the right edge and reserve a six-pixel-high band.
        ld c,a
        srl a
        srl a
        ld b,a
        srl a
        add a,b
        inc a
        cp 28
        jr c,$+4
        ld a,28
        ld e,a
        inc h
        ld a,(hl)
        ld b,0
.band:  cp 6
        jr c,.banded
        sub 6
        inc b
        jr .band
.banded:ld a,b
        ld c,l
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a
        add a,e
        ld l,a
        ld h,high label_occupied
        push hl
        ld d,4
.test:  ld a,(hl)
        or a
        jr nz,.blocked
        inc hl
        dec d
        jr nz,.test
        pop hl
        ld d,4
.mark:  ld (hl),1
        inc hl
        dec d
        jr nz,.mark
        ld a,(cpage)
        ld h,a
        ld l,0
        ld d,l
        add hl,de
        ld de,6*32
        inc b
        jr .pos
.step:  add hl,de
.pos:   djnz .step
        ex de,hl
        ld l,c
        ld h,0
        add hl,hl
        ld b,h
        ld c,l
        add hl,hl
        add hl,hl
        add hl,bc
        ld bc,SYS_NAME
        add hl,bc
        ld b,4
.char:  ld a,(hl)
        or a
        ret z
        inc hl
        push hl
        push de
        and 31
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        push bc
        ld bc,tiny_font
        add hl,bc
        ld bc,32
        rept 5
        ld a,(hl)
        ld (de),a
        inc hl
        ex de,hl
        add hl,bc
        ex de,hl
        endr
        pop bc
        pop de
        pop hl
        inc de
        djnz .char
        ret
.blocked:pop hl
        ret

title_action:   db "  SPACE  START   L  LOAD PILOT",0
title_keys:     db "    J  JOYSTICK IS ON",0
title_keys_off: db "    J  JOYSTICK IS OFF",0

; a menu: sixteen rows of text and coloured blocks
text_screen:
        ld a,(text_dirty)
        or a
        ret z
        call wait_page
        xor a
        ld (text_dirty),a
        ld a,(draw_bank)        ; into the idle page
        xor 8
        ld (up_src),a
        ld d,a
        ld e,0
        ld hl,MENU_CELLS
        ld b,16
        call map_rows
        xor a
        ld (up_split),a
        ld (up_latch),a
        ld a,16
        ld (up_main),a
        ret

linebuf: ds 42
        align 256
label_occupied: ds 256
        include "../data/video.inc"

