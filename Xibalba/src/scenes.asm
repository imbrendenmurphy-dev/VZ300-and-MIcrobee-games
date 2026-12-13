; =====================================================================
;  scenes.asm - the scenery round the loop: 16 stretches of 16 screens.
;  tools/scenes.py has the art and a drawing list for each scene.
; =====================================================================

; scene_get: this room's scene -> sc_flags, sc_hi, sc_tr0, sc_tr1, sc_list
scene_get:
            ld a,(room_no)
            rrca
            rrca
            rrca
            rrca
            and 15
            ld e,a
            ld d,0
            ld hl,scene_map
            add hl,de
            ld a,(hl)
            add a,a
            ld e,a
            ld hl,scene_ptrs
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld de,sc_flags
            ld bc,6
            ldir
            ld (sc_list),hl
            ret

; draw_canopy: the leaves (rows 6-13, or 6-10 hanging high) and the sky
draw_canopy:
            ld hl,bg_canopy
            ld bc,8*32
            ld a,(sc_flags)
            rrca
            jr nc,.low
            ld hl,bg_canopy+3*32
            ld bc,5*32
.low:       push bc
            ld de,BG+6*32
            ldir
            pop bc
            ld a,(sc_hi)            ; the highlights: yellow, none or red
            or a
            jr z,.sky
            ld d,a
            ld hl,BG+6*32
            ld b,c                  ; (256 = 0)
.hi:        ld a,(hl)
            and $55
            ld e,a                  ; the low bits
            ld a,(hl)
            dec d
            jr z,.non
            sla e                   ; yellow 01 -> red 11, blue 10 as it is
            or e
            ld d,2
            jr .put
.non:       and $AA                 ; yellow 01 -> green 00
            ld d,1
.put:       ld (hl),a
            inc hl
            djnz .hi
.sky:       ld a,(sc_flags)
            rrca
            ld c,14
            ld b,24
            jr nc,.f
            ld c,11
            ld b,27
.f:         ld a,C_BLUE
            jp fill_rows

; draw_scene: what's on the horizon
draw_scene:
            ld hl,(sc_list)
.next:      ld a,(hl)
            inc hl
            or a
            ret z
            dec a
            jr z,.band
            dec a
            jr z,.shape
            ; dots: count, then (offset from row 14, byte)
            ld b,(hl)
            inc hl
            ld d,HIGH(BG+14*32)
.dot:       ld a,(hl)
            inc hl
            add a,LOW(BG+14*32)
            ld e,a
            ld a,d
            adc a,0
            push de
            ld d,a
            ld a,(hl)
            inc hl
            ld (de),a
            pop de
            djnz .dot
            jr .next
            ; a band of sky: row, rows, byte for even rows, odd rows
.band:      ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld e,(hl)
            inc hl
            push hl
.br:        push bc
            ld a,c
            rrca
            ld a,d
            jr nc,.ev
            ld a,e
.ev:        push de
            ld b,1
            call fill_rows
            pop de
            pop bc
            inc c
            djnz .br
            pop hl
            jr .next
            ; a shape: number, column, row, colour, dither, step
.shape:     ld a,(hl)
            inc hl
            push hl
            add a,a
            ld e,a
            ld d,0
            ld hl,shape_ptrs
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,(de)
            inc de
            ld (sh_w),a             ; bytes across
            add a,a
            ld (sh_n),a             ; cells across
            ld a,(de)
            inc de
            ld (sh_h),a
            ld (sh_src),de
            pop hl
            ld a,(hl)
            inc hl
            ld (sh_col),a
            ld a,(hl)
            inc hl
            ld (sh_row),a
            ld a,(hl)
            inc hl
            ld (sh_c),a
            ld a,(hl)
            inc hl
            ld (sh_d),a
            or a                    ; yellow haze would hide a vine
            jr z,.nv
            ld a,(r_vine)
            or a
            jr z,.nv
            ld a,(sh_c)
            cp C_YELLOW
            jr nz,.nv
            ld a,C_RED
            ld (sh_c),a
.nv:
            ld b,(hl)               ; step: col - step * room
            inc hl
            push hl
            ld a,(room_no)
            ld c,a
            ld a,(sh_col)
            inc b
            jr .st
.sl:        sub c
.st:        djnz .sl
            ld (sh_col),a
            xor a
            ld (sh_i),a
.cell:      ld a,(sh_i)
            ld b,a
            ld a,(sh_col)
            add a,b
            and 63
            cp 32
            call c,shape_cell
            ld hl,sh_i
            inc (hl)
            ld a,(sh_n)
            cp (hl)
            jr nz,.cell
            pop hl
            jp .next

; shape_cell: column A, the shape's cell sh_i (4 pixels wide), all its rows.
; XMASK holds two pages made at the start: a byte of 8 pixels -> the mask
; of its left 4, and of its right 4.
shape_cell:
            ld b,a
            ld a,(sh_row)
            ld c,a
            call bg_addr            ; HL = picture
            ld a,(sh_row)
            rrca
            ld a,(sh_d)             ; dither: $CC on even rows, $33 on odd
            or a
            ld bc,$00FF             ; B = flips C every row
            jr z,.sol
            ld bc,$FFCC
            ld a,(sh_row)
            rrca
            jr nc,.sol
            ld c,$33
.sol:       ld a,b
            ld (.flip+1),a
            ld a,(sh_c)
            ld (.c1+1),a
            ld (.c2+1),a
            ld de,32
            exx
            ld hl,(sh_src)
            ld a,(sh_i)
            ld d,HIGH(XMASK)
            srl a
            jr nc,.hf
            inc d
.hf:        ld c,a
            ld b,0
            add hl,bc               ; HL = shape
            ld a,(sh_w)
            ld c,a
            ld a,(sh_h)
            ld ixl,a
.row:       ld e,(hl)
            add hl,bc
            ld a,(de)
            exx
            and c
            jr z,.skip
            cpl
            ld b,a
            ld a,(hl)
.c1:        xor 0
            and b
.c2:        xor 0
            ld (hl),a
.skip:      add hl,de
            ld a,c
.flip:      xor 0
            ld c,a
            exx
            dec ixl
            jp nz,.row
            exx
            ret

; make_xmask: the two tables
make_xmask:
            ld hl,XMASK
.l:         ld a,l
            rrca
            rrca
            rrca
            rrca
            call .n
            ld a,l
            inc h
            call .n
            dec h
            inc l
            jr nz,.l
            ret
.n:         and 15
            ld e,a
            ld d,0
            push hl
            ld hl,nib_mask
            add hl,de
            ld a,(hl)
            pop hl
            ld (hl),a
            ret

nib_mask:   db $00,$03,$0C,$0F,$30,$33,$3C,$3F,$C0,$C3,$CC,$CF,$F0,$F3,$FC,$FF
sc_flags:   db 0
sc_hi:      db 0
sc_tr0:     dw 0
sc_tr1:     dw 0
sc_list:    dw 0
sh_w:       db 0
sh_n:       db 0
sh_h:       db 0
sh_src:     dw 0
sh_col:     db 0
sh_row:     db 0
sh_c:       db 0
sh_d:       db 0
sh_i:       db 0
