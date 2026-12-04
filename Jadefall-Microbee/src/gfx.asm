; =====================================================================
;  gfx.asm - the display list: what is on the screen this frame, what has
;  changed since the last, and which sprites have to be drawn again.
;
;  Entry (16 bytes): 0 kind (0 nothing, 1 sprite, 2 rope)  1 image / ink
;   2 x   4 y (pixels, signed; ropes 9.7 and 8.8)   6 x step   8 y step   10 steps
;   11 draw it   12 13 first and last column of cells   14 15 first and last row
; =====================================================================
DL_N        equ 24
DE_SIZE     equ 16

; render: compose the frame and the lists for the blanking
render:     ld a,(frameno)          ; 1 - 127
            inc a
            and 127
            jr nz,.f
            inc a
.f:         ld (frameno),a
            ld hl,ACT
            ld (drp),hl
            ld hl,(dl_new)          ; the other list is the old one now
            ld de,(dl_prev)
            ld (dl_new),de
            ld (dl_prev),hl
            ld (dl_optr),hl
            ld (dl_ptr),de
            ld a,(dl_cnt)
            ld (dl_old),a
            xor a
            ld (dl_cnt),a
            ld (nrect),a
            ld (norect),a
            ld hl,(scene)
            call jphl               ; the scene fills it
            ld a,(dl_cnt)           ; things that are no longer there
            ld c,a
            ld a,(dl_old)
            sub c
            jr c,.spread
            jr z,.spread
            ld b,a
            ld hl,(dl_optr)
.g:         push hl
            call rect_old
            pop hl
            ld de,DE_SIZE
            add hl,de
            djnz .g
; ---- anything touching a changed place is drawn again too, until nothing new turns up
.spread:    ld a,(nrect)
            or a
            jp z,.still
            xor a
            ld (pl_more),a
            ld ix,(dl_new)
            ld a,(dl_cnt)
            or a
            jp z,build_lists
            ld b,a
.s:         push bc
            ld a,(ix+11)
            or a
            jr nz,.sn
            ld a,(ix+0)
            or a
            jr z,.sn
            ld a,(nrect)
            ld b,a
            ld hl,rects
.r:         ld a,(ix+13)            ; its right < their left?
            cp (hl)
            inc hl
            jr c,.r3
            ld a,(hl)               ; their right < its left?
            cp (ix+12)
            inc hl
            jr c,.r2
            ld a,(ix+15)
            cp (hl)
            inc hl
            jr c,.r1
            ld a,(hl)
            cp (ix+14)
            inc hl
            jr c,.r0
            ld (ix+11),1
            push ix
            pop hl
            call rect_add
            ld a,1
            ld (pl_more),a
            jr .sn
.r3:        inc hl
.r2:        inc hl
.r1:        inc hl
.r0:        djnz .r
.sn:        pop bc
            ld de,DE_SIZE
            add ix,de
            djnz .s
            ld a,(pl_more)
            or a
            jr nz,.spread
; ---- draw
            ld ix,(dl_new)
            ld a,(dl_cnt)
            ld b,a
.d:         ld a,(ix+11)
            or a
            jr z,.dn
            ld a,(ix+0)
            or a
            jr z,.dn
            push bc
            push ix
            call draw_entry
            call poll_snd
            pop ix
            pop bc
.dn:        ld de,DE_SIZE
            add ix,de
            djnz .d
            jp build_lists
.still:     ld a,(npatch)           ; nothing moved
            or a
            jp nz,build_lists
            ld (nu),a
            ld (nc4),a
            ret

jphl:       jp (hl)

; rect_old: the entry at HL was there and has gone or changed; rect_add: the box of
; the entry at HL joins the changed places.  Both keep BC, DE.
rect_old:   ld a,(hl)
            or a
            ret z
            push hl
            push de
            push bc
            ld de,12
            add hl,de
            ex de,hl
            ld a,(norect)
            ld l,a
            inc a
            ld (norect),a
            ld h,0
            add hl,hl
            add hl,hl
            ld bc,orects
            add hl,bc
            ex de,hl
            ldi
            ldi
            ldi
            ldi
            pop bc
            pop de
            pop hl
rect_add:   ld a,(hl)
            or a
            ret z
            push de
            push bc
            ld de,12
            add hl,de
            ex de,hl
            ld a,(nrect)
            ld l,a
            inc a
            ld (nrect),a
            ld h,0
            add hl,hl
            add hl,hl
            ld bc,rects
            add hl,bc
            ex de,hl
            ldi
            ldi
            ldi
            ldi
            pop bc
            pop de
            ret

draw_entry: ld l,(ix+2)
            ld h,(ix+3)
            ld e,(ix+4)
            ld d,(ix+5)
            ld a,(ix+0)
            dec a
            jr nz,.line
            ld (i_sx),hl
            ld (i_sy),de
            ld a,(ix+1)
            call img_addr
            ld de,i_bank
            ldi
            ldi
            ldi
            ldi
            ldi
            inc hl
            inc hl
            ld a,(hl)               ; $80: it leaves the background in (a drop, a firefly)
            ld (di_o1+1),a
            ld (di_o2+1),a
            jp drawimg
.line:      ld (l_x),hl
            ld (l_y),de
            ld l,(ix+6)
            ld h,(ix+7)
            ld (l_xi),hl
            ld l,(ix+8)
            ld h,(ix+9)
            ld (l_yi),hl
            ld a,(ix+10)
            ld (l_n),a
            ld a,(ix+1)
            ld (l_c),a
            jp drawline

; img_addr: A = image -> HL = its 8 bytes: block port, address, columns, column size, x offset, h
img_addr:   ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ld bc,IMG
            add hl,bc
            ret

; ---------------------------------------------------------------------
; add_img: A = image, HL = x, DE = y (pixels, signed) onto the list
add_img:    push ix
            ld ix,(dl_ptr)
            ld (ix+1),a
            push de
            ex de,hl
            call img_addr
            ld bc,3
            add hl,bc
            ld c,(hl)               ; columns
            inc hl
            inc hl
            ld a,(hl)               ; x offset, signed
            inc hl
            ld b,(hl)               ; height
            ld l,a
            rla
            sbc a,a
            ld h,a
            add hl,de
            ld (ix+2),l
            ld (ix+3),h
            pop de
            ld (ix+4),e
            ld (ix+5),d
            ld (ix+10),255
            ld a,(dl_cnt)           ; just the same as last time?
            push hl
            ld hl,dl_old
            cp (hl)
            pop hl
            jr nc,.new
            push iy
            ld iy,(dl_optr)
            ld a,(iy+2)
            cp l
            jr nz,.diff
            ld a,(iy+4)
            cp e
            jr nz,.diff
            ld a,(iy+1)
            cp (ix+1)
            jr nz,.diff
            ld a,(iy+3)
            cp h
            jr nz,.diff
            ld a,(iy+5)
            cp d
            jr nz,.diff
            ld a,(iy+10)
            inc a
            jr nz,.diff
            pop iy
            jp dl_same
.diff:      pop iy
            push hl
            ld hl,(dl_optr)
            call rect_old
            pop hl
.new:       ld (ix+0),0
            ; columns: x >> 3 ... + n - 1
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l                    ; L = first, signed
            ld a,l
            add a,c
            dec a                   ; last
            jp m,.off
            cp 40
            jr c,.x1
            ld a,39
.x1:        ld (ix+13),a
            ld a,l
            or a
            jp p,.x0
            xor a
.x0:        ld (ix+12),a
            cp 40
            jr nc,.off
            ld l,b                  ; rows
            dec l
            ld h,0
            add hl,de
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            ld a,l
            or a
            jp m,.off
            cp 28
            jr c,.y1
            ld a,27
.y1:        ld (ix+15),a
            sra d
            rr e
            sra d
            rr e
            sra d
            rr e
            ld a,e
            or a
            jp p,.y0
            xor a
.y0:        ld (ix+14),a
            cp 28
            jr nc,.off
            ld (ix+0),1
.off:
dl_changed: ld (ix+11),1            ; it has changed
            push ix
            pop hl
            call rect_add
dl_next:    pop ix
            ld hl,(dl_ptr)
            ld de,DE_SIZE
            add hl,de
            ld a,(dl_cnt)
            inc a
            cp DL_N
            ret nc                  ; (full: the last one goes)
            ld (dl_cnt),a
            ld (dl_ptr),hl
            ld hl,(dl_optr)
            add hl,de
            ld (dl_optr),hl
            ret
dl_same:    push ix                 ; kind and box as they were, not to be drawn
            pop de
            ld hl,(dl_optr)
            ld a,(hl)
            ld (de),a
            ld (ix+11),0
            ld bc,12
            add hl,bc
            ex de,hl
            add hl,bc
            ex de,hl
            ldi
            ldi
            ldi
            ldi
            jr dl_next

; ---------------------------------------------------------------------
; xpx: HL = x in room units (8.8, 192-255 = negative) -> HL = pixels (x 2.5)
xpx:        ld a,h
            cp 192
            jr nc,.neg
            srl h
            rr l
            srl h
            rr l
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            add hl,hl
            ld l,h
            ld h,0
            rl h
            ret
.neg:       sra h
            rr l
            sra h
            rr l
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            add hl,hl
            ld l,h
            ld h,$FF
            ret
; ypx: HL = y (8.8, 192-255 = negative) -> HL = pixels (x 4)
ypx:        ld a,h
            cp 192
            ld a,0
            jr c,.p
            dec a
.p:         add hl,hl
            rla
            add hl,hl
            rla
            ld l,h
            ld h,a
            ret

; ob_spr: the object IX as creature frame A
ob_spr:     ld e,a
            ld d,0
            ld hl,cr_r
            bit 0,(ix+OB_DIR)
            jr z,.r
            ld hl,cr_l
.r:         add hl,de
            ld a,(hl)
            push af
            ld l,(ix+OB_YF)
            ld h,(ix+OB_Y)
            call ypx
            push hl
            ld l,(ix+OB_XF)
            ld h,(ix+OB_X)
            call xpx
            pop de
            pop af
            jp add_img

; ---------------------------------------------------------------------
; scene_game: the room's objects, Kit, then the ropes over them
scene_game: ld c,0
            call .objs
            call add_kit
            ld c,1
.objs:      ld ix,OBJS
            ld b,NOBJ
.o:         push bc
            ld a,(ix+OB_TYPE)
            or a
            jr z,.n
            ld l,a
            call is_ropey
            cp c
            jr nz,.n
            ld a,l
            ld hl,draw_tab
            call ob_dispatch
.n:         ld de,OB_SIZE
            add ix,de
            pop bc
            djnz .o
            ret

add_kit:    ld a,(p_invuln)         ; blinking while he has grace
            or a
            jr z,.vis
            ld a,(frame_ct)
            and 4
            ret nz
.vis:       ld hl,(p_y)
            call ypx
            ld de,-48
            add hl,de
            push hl
            ld hl,(p_x)
            call xpx
            ld de,-16
            add hl,de
            pop de
            ld a,(p_frame)
            add a,a
            ld c,a
            ld a,(p_face)
            add a,c
            jp add_img

; d_rope: IX = a rope, a vine or a grapnel line.  Half a unit of length a step.
d_rope:     ld a,(ix+OB_L)
            or a
            ret z
            call rope_steps         ; DE = dx, BC = dy a unit of length
            push bc
            ld h,d                  ; x step = dx * 5/8 (9.7)
            ld l,e
            add hl,hl
            add hl,hl
            add hl,de
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            ld (ln_xi),hl
            pop hl
            add hl,hl
            ld (ln_yi),hl
            ld l,(ix+OB_X)          ; x = X * 320 + 160
            ld h,0
            ld d,l
            ld e,160
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            ld (ln_x),hl
            ld a,(ix+OB_Y)
            add a,a
            add a,a
            ld h,a
            ld l,0
            ld (ln_y),hl
            ld a,(ix+OB_L)
            add a,a
            ld (ln_n),a
            ld c,LIME_INK
            ld a,(ix+OB_TYPE)
            cp O_VINE
            jr z,.c
            ld c,YELLOW_INK
            cp O_ROPE
            jr z,.c
            ld c,WHITE_INK
.c:         ld a,c
; add_line: ink A, ln_x ln_y ln_xi ln_yi ln_n onto the list
add_line:   push ix
            ld ix,(dl_ptr)
            ld (ix+0),2
            ld (ix+1),a
            ld hl,(ln_x)
            ld (ix+2),l
            ld (ix+3),h
            ld a,h                  ; columns: x >> 10
            rrca
            rrca
            and 63
            ld (ix+12),a
            ld (ix+13),a
            ld hl,(ln_y)
            ld (ix+4),l
            ld (ix+5),h
            ld a,h
            rrca
            rrca
            rrca
            and 31
            ld (ix+14),a
            ld de,(ln_xi)
            ld (ix+6),e
            ld (ix+7),d
            ld a,(ln_n)
            ld (ix+10),a
            call muls               ; HL = DE * A
            ld de,(ln_x)
            add hl,de
            ld a,h
            rrca
            rrca
            and 63
            cp 40
            jr c,.x
            ld a,39
            bit 7,(ix+7)
            jr z,.x
            xor a
.x:         cp (ix+12)
            jr c,.lf
            ld (ix+13),a
            jr .y
.lf:        ld (ix+12),a
.y:         ld de,(ln_yi)
            ld (ix+8),e
            ld (ix+9),d
            ld a,(ln_n)
            call muls
            ld de,(ln_y)
            add hl,de
            ld a,h
            rrca
            rrca
            rrca
            and 31
            cp 28
            jr c,.y1
            ld a,27
.y1:        ld (ix+15),a
            ld a,(dl_cnt)
            ld hl,dl_old
            cp (hl)
            jp nc,dl_changed
            push ix
            pop de
            ld hl,(dl_optr)
            ld b,11
.q:         ld a,(de)
            cp (hl)
            jr nz,.diff
            inc hl
            inc de
            djnz .q
            jp dl_same
.diff:      ld hl,(dl_optr)
            call rect_old
            jp dl_changed

; muls: HL = DE (signed) * A, low 16 bits
muls:       ld hl,0
.l:         srl a
            jr nc,.s
            add hl,de
.s:         ret z
            ex de,hl
            add hl,hl
            ex de,hl
            jr .l

; d_thread: a spider's thread, L units down from X0 + 3.5, Y0
d_thread:   ld a,(ix+OB_L)
            or a
            ret z
            add a,a
            ld (ln_n),a
            ld hl,0
            ld (ln_xi),hl
            ld h,2
            ld (ln_yi),hl
            ld a,(ix+OB_X)
            add a,3
            ld l,a
            ld h,0
            ld d,l
            ld e,160
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            ld (ln_x),hl
            ld a,(ix+OB_Y0)
            add a,a
            add a,a
            ld h,a
            ld l,0
            ld (ln_y),hl
            ld a,GREY_INK
            jp add_line

BLUE_INK    equ 4
GREY_INK    equ 7
LIME_INK    equ 10
YELLOW_INK  equ 11
CYAN_INK    equ 14
WHITE_INK   equ 15

; ---------------------------------------------------------------------
; bd_cell: HL = map cell (row * 32 + column) whose boards have gone: plain there
bd_cell:    ld a,l
            and 31
            ld c,a                  ; C = map column
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            add a,a                 ; row of cells
            ld l,a
            ld h,0
            add hl,hl
            ld de,rowtab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)               ; DE = that row in RSLOT
            ld a,c                  ; the cells whose middle is in the map column:
            add a,a                 ; first = (col * 10 + 3) / 8
            ld b,a
            add a,a
            add a,a
            add a,b                 ; col * 10, over 255 from column 26 on
            ld l,a
            ld h,0
            ld a,c
            cp 26
            jr c,.lo
            inc h
.lo:        push hl
            ld bc,3
            add hl,bc
            call .div8
            ld c,a
            pop hl
            push bc
            ld bc,13
            add hl,bc
            call .div8              ; one past the last
            pop bc
            sub c
            ret z
            ld b,a
            ld l,c
            ld h,0
            add hl,de
.n:         push bc
            push hl
            call .one
            ld de,40
            add hl,de
            call .one
            pop hl
            inc hl
            pop bc
            djnz .n
            ret
.div8:      srl h
            rr l
            srl l
            srl l
            ld a,l
            ret
.one:       push hl                 ; the room's blank tile, black paper
            ex de,hl
            ld hl,npatch
            ld a,(hl)
            cp 30
            jr nc,.full
            inc (hl)
            ld l,a
            ld h,0
            add hl,hl
            ld bc,patches
            add hl,bc
            ld (hl),e
            inc hl
            ld (hl),d
.full:      ld hl,RCODE-RSLOT
            add hl,de
            ld (hl),$80
            ld hl,RATTR-RSLOT
            add hl,de
            ld (hl),0
            ld hl,RCOL-RSLOT
            add hl,de
            ld (hl),WHITE_INK
            ld hl,RMODE-RSLOT
            add hl,de
            ld (hl),0
            pop hl
            ret

; ---------------------------------------------------------------------
; video_init: the 6545, the palette, all PCG blank
video_init: ld a,$CF                ; PIO B: bit 6 the speaker, an output
            out (3),a
            ld a,$BF
            out (3),a
            ld a,$07
            out (3),a
            ld a,$CF                ; PIO A: the joystick
            out (1),a
            ld a,$FF
            out (1),a
            ld a,$07
            out (1),a
            xor a
            out (P_SPK),a
            out (P_ROM),a
            out (P_COL),a
            ld a,1                  ; the 40-column dot clock (A8 high)
            in a,($09)
            ld hl,crtc_40
set_crtc:   ld bc,$1000
.r:         ld a,c
            out (P_CA),a
            ld a,(hl)
            out (P_CD),a
            inc hl
            inc c
            djnz .r
            ret
; 40 x 30 cells of 8 x 8: 240 lines of 313, 73 of blanking
crtc_40:    db $35,$28,$2C,$34,$26,$01,0,$21,$48,$07,$20,$07,$00,$00,$00,$00
crtc_80:    db $6B,$50,$59,$37,$1B,$05,$18,$1A,$48,$0A,$2A,$0A,$20,$00,$00,$00

; ---------------------------------------------------------------------
; load_room: A = room: its tiles, maps and data from the packed store
load_room:  ld (lr_room),a
            ld l,a
            ld h,0
            ld de,room_bank
            add hl,de
            ld a,(hl)
            ld (lr_port),a
            ld a,(lr_room)
            ld l,a
            ld h,0
            add hl,hl
            ld de,room_addr
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(lr_port)
            ld de,ROOMBITS
            call unlz
            ld a,(lr_port)
            ld de,RCODE
            call unlz
            ld a,(lr_port)
            ld de,META
            jp unlz

; show_room: the room in the tables to video RAM (the picture is off)
show_room:  ld hl,ROOMBITS          ; the tiles
            ld bc,(META)
            ld a,$80
            out (P_VID),a
            ld de,$F800
.t:         push bc
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ld a,e
            add a,8
            ld e,a
            jr nc,.n
            inc d
            jr nz,.n
            ld d,$F8
            ld a,(tile_bk)
            inc a
            ld (tile_bk),a
            out (P_VID),a
.n:         pop bc
            dec bc
            ld a,b
            or c
            jr nz,.t
            ld a,$80
            ld (tile_bk),a
show_maps:  ld a,$80
            out (P_VID),a
            ld hl,RCODE
            ld de,$F000
            ld bc,1120
            ldir
            ld a,$90
            out (P_VID),a
            ld hl,RATTR
            ld de,$F000
            ld bc,1120
            ldir
            ld a,$80
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            ld hl,RCOL
            ld de,$F800
            ld bc,1120
            ldir
            xor a
            out (P_COL),a
            ret

; darken: the room by the light of nothing at all: the rock's outlines only
darken:     ld hl,RCOL
            ld de,RMODE
            ld bc,1120
.l:         ld a,(hl)
            and $70
            jr nz,.n                ; (water and sky keep their glow)
            ld a,(de)
            or a
            jp m,.rock
            ld a,(hl)
            and 15
            cp BLUE_INK
            jr z,.hide
            cp 8
            jr z,.hide
            cp 5
            jr z,.hide
            jr .rock
.hide:      ld (hl),0
            jr .n
.rock:      ld (hl),BLUE_INK
.n:         inc hl
            inc de
            dec bc
            ld a,b
            or c
            jr nz,.l
            ret
