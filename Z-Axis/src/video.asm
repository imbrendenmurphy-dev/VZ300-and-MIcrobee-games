; =====================================================================
;  video.asm - the scroll ring (decode, render, restore), sprites, text
;
;  The level is a pre-sheared picture P, 128 bytes a row.  The ring keeps
;  the 64 rows around the screen, as is (RING0) and two pixels to the
;  left (RING1).  Screen row y (k = 63 - y) shows ring row (scroll + k)
;  from pixel 116 - 2k + cam_x: each row up starts two pixels further
;  right, which stands the walls up, and cam_x pans the whole view.  A
;  start on a 4-pixel boundary reads RING0, otherwise RING1.
;  Sprites are drawn straight into the ring; afterwards each row is put
;  back from its other copy, which the screen didn't use this frame.
; =====================================================================

; ---------------------------------------------------------------------
; ring_addr: A = ring row (0-63) -> HL = its RING0 address
ring_addr:
            and 63
            srl a
            ld h,a
            ld a,0
            rra
            ld l,a
            ld a,h
            add a,RING0>>8
            ld h,a
            ret

ks_tab:     db 1,2,3,4,8,16,32,48

; ---------------------------------------------------------------------
; decode_row: the next level row (lv_row) into the ring
decode_row:
            ld hl,(lv_row)
            ld de,(lv_len)
            or a
            sbc hl,de
            jr c,.go
            ; past the end: plain space
            ld hl,TMP+DEC_LO
            ld b,DEC_N
.sp:        ld (hl),C_BLUE
            inc l
            djnz .sp
            jp dec_store
.go:        ld a,(dec_rep)
            or a
            jr z,.rd
            dec a
            ld (dec_rep),a
            ld a,(dec_pred)
            ld c,a
            call predict_tmp
            jp dec_store
.rd:        ld hl,(lv_ptr)
.rd2:       ld a,(hl)
            inc hl
            cp $40
            jr c,.norm
            cp WRAP
            jr nz,.run
            ld hl,(ZHDR+18)         ; the rows go on in the second segment
            jr .rd2
.run:       sub $40
            ld (dec_rep),a
            ld a,(hl)
            inc hl
            ld (lv_ptr),hl
            ld (dec_pred),a
            ld c,a
            call predict_tmp
            jp dec_store
.norm:      ld (lv_ptr),hl
            ld c,a
            call predict_tmp
            jp dec_patch

; predict_tmp: C = mode*8 + k index -> TMP (upper bank 0 in again after)
predict_tmp:
            xor a
            ld b,DEC_N
; predict_part: C = predictor, A = position in the window, B = bytes -> TMP
predict_part:
            push bc
            add a,DEC_LO
            ld (.pp+1),a
            ld a,c
            and 7
            ld e,a
            ld d,0
            ld hl,ks_tab
            add hl,de
            ld a,(lv_row)
            sub (hl)
            call ring_addr          ; HL = RING0 source row
.pp:        ld a,0
            add a,l
            ld l,a
            ld a,(map1)
            out ($37),a
            ld a,c
            rrca
            rrca
            rrca
            and 7
            jr z,.go
            dec a
            jr z,.m1
            dec a
            jr z,.m2
            dec a
            jr z,.m3
            dec hl                  ; 4: right 4 pixels
            jr .go
.m1:        set 5,h                 ; RING1
            jr .go
.m2:        set 5,h                 ; right 2: RING1 one byte back
            dec hl
            jr .go
.m3:        inc hl                  ; left 4
.go:        ld a,(.pp+1)
            ld e,a
            ld d,TMP>>8
            pop bc
            ld c,b
            ld b,0
            ldir
            ld a,(map0)
            out ($37),a
            ret

; the patches over the window: 0x00+p len data (literal), 0x40+p len pred
; (copy from another predictor), 0x80+p len val (fill), $FF end
dec_patch:
            ld a,(map0)
            out ($37),a
            ld hl,(lv_ptr)
.pl:        ld a,(hl)
            inc hl
            cp $FF
            jr z,.pdone
            cp $40
            jr c,.lit
            cp $80
            jr nc,.fill
            and $3F
            ld b,(hl)
            inc hl
            ld c,(hl)
            inc hl
            push hl
            call predict_part
            pop hl
            jr .pl
.lit:       add a,DEC_LO
            ld e,a
            ld d,TMP>>8
            ld c,(hl)
            inc hl
            ld b,0
            ldir
            jr .pl
.fill:      and $3F
            add a,DEC_LO
            ld e,a
            ld d,TMP>>8
            ld b,(hl)
            inc hl
            ld a,(hl)
            inc hl
.f:         ld (de),a
            inc e
            djnz .f
            jr .pl
.pdone:     ld (lv_ptr),hl
dec_store:  ld a,(map1)
            out ($37),a
            ld a,(lv_row)
            call ring_addr
            ld a,l
            add a,DEC_LO
            ld l,a
            push hl
            ex de,hl
            ld hl,TMP+DEC_LO
            ld bc,DEC_N
            ldir                    ; RING0
            pop hl
            push hl
            ld a,h
            add a,$20
            ld d,a
            ld e,l
            ld hl,TMP+DEC_LO
            ld bc,DEC_N
            ldir                    ; RING1, then shift it
            dec de
            ex de,hl                ; its last byte
            ld a,$0A                ; space comes in at the right
            ld b,DEC_N
.sh:        rld
            dec l
            djnz .sh
            pop hl
            ld a,(map0)
            out ($37),a
            ld hl,(lv_row)
            inc hl
            ld (lv_row),hl
            ret

; ---------------------------------------------------------------------
; build_rowtab: ROWTAB[y] for the playfield rows, for the scroll now
build_rowtab:
            ld a,(cam_x)
            ld c,a
            srl a
            srl a
            ld e,a                  ; whole bytes of pan
            ld a,(scroll)
            and 63
            srl a
            ld h,a
            ld a,0
            rra
            or e
            ld l,a                  ; HL = the bottom row's ring offset + the pan
            ld d,h
            ld e,l
            bit 1,c
            jr nz,.half
            ld b,RING0>>8           ; even rows RING0, odd rows RING1
            push de
            exx
            pop de
            ld b,RING1>>8
            exx
            jr .go
.half:      ld b,RING1>>8           ; two pixels over: even rows RING1,
            inc hl                  ; odd rows RING0 a byte on
            push hl
            exx
            pop de
            ld b,RING0>>8
            exx
.go:
            di
            ld (rowtab_sp+1),sp
            jp rowtab_fill          ; (generated, in render.asm)
rowtab_done:
rowtab_sp:  ld sp,0
            ei
            ret

; ---------------------------------------------------------------------
; render: the ring to the screen, rows 6-63.  Called just after the
; field sync, it keeps ahead of the picture.
render:
            di
            ld a,(map1)
            out ($37),a
            ld (rd_sp),sp
            ld (rd_ix),ix
            ld (rd_iy),iy
            jp render_rows
render_done:
            ld sp,(rd_sp)
            ; the altimeter: column 31, rows 24-51, still before the picture
            ld hl,alt_col
            ld de,VRAM+24*32+31
            ld bc,32
            ld a,28
.al:        ldi
            inc bc
            ex de,hl
            add hl,bc
            dec hl
            ex de,hl
            dec a
            jr nz,.al
            ld ix,(rd_ix)
            ld iy,(rd_iy)
            ld a,(map0)
            out ($37),a
            ei
            ret
rd_sp:      dw 0
rd_ix:      dw 0
rd_iy:      dw 0

; ---------------------------------------------------------------------
; restore: put back what the sprites covered, newest first.  Each record in
; SAVEBUF (upper bank 1, $B800-$BFFF) is the bytes, then their address and count.
restore:
            ld a,(map1)
            out ($37),a
            ld hl,(save_ptr)
.l:         ld a,h
            cp SAVEBUF>>8
            jr nz,.r
            ld a,l
            or a
            jr z,.end
.r:         dec hl
            ld c,(hl)
            dec hl
            ld d,(hl)
            dec hl
            ld e,(hl)
            ld b,0
            or a
            sbc hl,bc
            push hl
            ldir
            pop hl
            jr .l
.end:       ld (save_ptr),hl
            ld a,(map0)
            out ($37),a
            ret

; ---------------------------------------------------------------------
; draw_spr: sprite A at sp_x (left + 16), sp_y (top + 32).  Bank 1 must be in.
draw_spr:
            ld bc,spr_tab
            sub NRES
            jr c,.rs
            ld bc,ZSPR              ; a zone sprite: its table heads ZSPR
            jr .t
.rs:        add a,NRES
.t:         ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,bc
            ld a,(sp_x)
            and 3
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(hl)
            ld (sp_wb),a
            ld b,a
            inc hl
            ld a,(hl)
            ld (sp_h),a
            inc hl
            ld a,(sp_x)
            srl a
            srl a
            sub 4
            ld (sp_col),a
            ld e,a
            add a,a
            sbc a,a
            ld d,a
            ld (ds_cole),de         ; the column, 16 bits
            ld a,e
            bit 7,a
            jr nz,.neg
            cp 32
            ret nc                  ; all right of the screen
            ld (ds_lo),a
            add a,b
            cp 33
            jr nc,.clr              ; off the right edge
            dec a
            ld (ds_hi),a
            xor a
            ld (ds_clip),a
            jr .vis
.clr:       ld a,31
            ld (ds_hi),a
            ld a,1
            ld (ds_clip),a
            jr .vis
.neg:       add a,b
            ret z
            ret m                   ; all left of it
            dec a
            ld (ds_hi),a
            xor a
            ld (ds_lo),a
            inc a
            ld (ds_clip),a
.vis:       ld a,(ds_lo)
            ld b,a
            ld a,(ds_hi)
            sub b
            inc a
            ld (ds_n),a
            ld a,(ds_clip)
            or a
            jp z,dsf                ; all on the screen across: the quick way
            ld a,(sp_y)
            sub 32
            ld c,a                  ; row
            ld a,(sp_h)
            ld b,a
.row:       ld a,c
.cb:        cp 64                   ; (draw_ship: rows hidden below)
            jp nc,.skip
.ct:        cp TOPROW               ; (draw_ship moves this down under a beam)
            jp c,.skip
            push bc
            push hl                 ; the sprite's data
            ld a,c
            add a,a
            add a,ROWTAB & 255
            ld l,a
            ld h,ROWTAB>>8
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a                  ; the screen row's first byte in the ring
            push hl
            ld de,(save_ptr)
            ld a,d
            cp SAVEEND>>8
            jr nc,.full             ; no room to save: leave the row out
            ld a,(ds_lo)
            add a,l
            ld l,a                  ; (rows never cross 256)
            ld a,(ds_n)
            ld c,a
            ld b,0
            push hl
            ldir                    ; what is under it
            pop hl
            ex de,hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),a
            inc hl
            ld (save_ptr),hl
            pop hl
            ld de,(ds_cole)
            add hl,de
            ex de,hl
            pop hl
            ld a,(sp_wb)
            ld b,a
            ld a,(ds_clip)
            or a
            jr nz,.cl
.f:         ld a,(de)
            and (hl)
            inc hl
            or (hl)
            inc hl
            ld (de),a
            inc de
            djnz .f
            pop bc
            inc c
            dec b
            jp nz,.row
            ret
.cl:        ld a,(sp_col)
            ld c,a
.bl:        ld a,c
            cp 32
            jr nc,.clip
            ld a,(de)
            and (hl)
            inc hl
            or (hl)
            inc hl
            ld (de),a
            inc de
            inc c
            djnz .bl
            pop bc
            inc c
            dec b
            jp nz,.row
            ret
.clip:      inc hl
            inc hl
            inc de
            inc c
            djnz .bl
            pop bc
            inc c
            dec b
            jp nz,.row
            ret
.full:      pop de
            pop hl
            pop bc
.skip:      ld a,(sp_wb)
            add a,a
            ld e,a
            ld d,0
            add hl,de
            inc c
            dec b
            jp nz,.row
            ret
; dsf: draw_spr for a sprite not cut at the sides.  HL = its data
dsf:
            ld a,(sp_y)
            sub 32
            ld c,a                  ; the top row
            ld a,(sp_h)
            ld b,a
            ld a,(sp_wb)
            ld (dsf_n1+1),a
            ld (dsf_n2+1),a
            ld (dsf_n3+1),a
            add a,a
            ld e,a
            ld d,0
.sk:        ld a,c                  ; rows above the playfield
.ct:        cp TOPROW               ; (as in draw_spr)
            jr nc,.in
.skr:       add hl,de
            inc c
            djnz .sk
            ret
.in:
.cb:        cp 64                   ; (as in draw_spr)
            jr c,.vis
            cp $80
            jr nc,.skr              ; (above the screen)
            ret                     ; below it
.vis:
.cb2:       ld a,64
            sub c
            cp b
            jr nc,.k
            ld b,a
.k:         ld a,b
            ld (dsf_cnt),a
            ld a,(ds_lo)
            ld (dsf_col+1),a
            ld a,(save_ptr+1)
            cp SAVEEND>>8
            ret nc                  ; no room to save: leave it out
            push ix
            ld a,c
            add a,a
            add a,ROWTAB & 255
            ld e,a
            ld d,ROWTAB>>8
            push de
            pop ix
dsf_r:      ld a,(ix+0)
dsf_col:    add a,0
            ld e,a
            ld d,(ix+1)             ; DE = where it goes (rows never cross 256)
            inc ix
            inc ix
            push hl
            ld h,d
            ld l,e
dsf_n1:     ld bc,0
            push de
            ld de,(save_ptr)
            ldir                    ; what is under it
            ex de,hl
            pop de
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
dsf_n2:     ld (hl),0
            inc hl
            ld (save_ptr),hl
            pop hl
dsf_n3:     ld b,0
dsf_f:      ld a,(de)
            and (hl)
            inc hl
            or (hl)
            inc hl
            ld (de),a
            inc de
            djnz dsf_f
            ld a,(dsf_cnt)
            dec a
            ld (dsf_cnt),a
            jr nz,dsf_r
            pop ix
            ret
dsf_cnt:    db 0

ds_cole:    dw 0
ds_lo:      db 0
ds_hi:      db 0
ds_clip:    db 0
ds_n:       db 0

; ---------------------------------------------------------------------
; ring_byte: B = x, C = y (screen) -> HL = ring byte, saved for restore.  NC = off screen
ring_byte:
            ld a,c
            cp 64
            ret nc
            cp TOPROW
            ccf
            ret nc
            ld a,b
            cp 128
            ret nc
            push de
            rrca
            rrca
            and $1F
            ld e,a                  ; column
            ld a,c
            add a,a
            add a,ROWTAB & 255
            ld l,a
            ld h,ROWTAB>>8
            ld a,(hl)
            inc hl
            ld h,(hl)
            add a,e
            ld l,a
            ld de,(save_ptr)
            ld a,d
            cp SAVEEND>>8
            jr nc,.full
            ld a,(hl)
            ld (de),a
            inc de
            ld a,l
            ld (de),a
            inc de
            ld a,h
            ld (de),a
            inc de
            ld a,1
            ld (de),a
            inc de
            ld (save_ptr),de
            pop de
            scf
            ret
.full:      pop de
            or a
            ret

; plot_star: B = x, C = y, A = colour fill byte; only on blue
plot_star:
            ld e,a
            call ring_byte
            ret nc
            ld a,b
            and 3
            ld d,$C0
            jr z,.m
.s:         srl d
            srl d
            dec a
            jr nz,.s
.m:         ld a,(hl)
            and d
            ld c,a
            ld a,d
            and C_BLUE
            cp c
            ret nz                  ; not blue there
            ld a,d
            cpl
            and (hl)
            ld c,a
            ld a,d
            and e
            or c
            ld (hl),a
            ret

; hline: C = y, B = first byte column (0-31), E = count (to the right edge at
; most), A = pattern (whole bytes).  One save record for the run.
hline:
            ld d,a
            ld a,c
            cp 64
            ret nc
            cp TOPROW
            ret c
            ld a,e
            or a
            ret z
            ld hl,(save_ptr)
            ld a,h
            cp SAVEEND>>8
            ret nc
            ld a,c
            add a,a
            add a,ROWTAB & 255
            ld l,a
            ld h,ROWTAB>>8
            ld a,(hl)
            inc hl
            ld h,(hl)
            add a,b
            ld l,a                  ; the first byte (rows never cross 256)
            push hl
            push de
            ld c,e
            ld b,0
            ld de,(save_ptr)
            ldir                    ; what is under it
            pop bc                  ; B = pattern, C = count
            pop hl
            ex de,hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),c
            inc hl
            ld (save_ptr),hl
            ex de,hl
            ld a,b
            ld b,c
.f:         ld (hl),a
            inc hl
            djnz .f
            ret

; ---------------------------------------------------------------------
; text.  set_txt: B = fg fill, C = bg fill -> the nibble expansion table
set_txt:
            ld hl,txt_exp
            ld e,0                  ; nibble
.n:         ld a,e
            add a,a
            add a,a
            add a,a
            add a,a
            ld d,a                  ; bit 7 = pixel 0
            push hl
            ld h,0
            ld l,$C0
.p:         sla d
            ld a,c
            jr nc,.b
            ld a,b
.b:         and l
            or h
            ld h,a
            srl l
            srl l
            jr nz,.p
            ld a,h
            pop hl
            ld (hl),a
            inc hl
            inc e
            ld a,e
            cp 16
            jr c,.n
            ret

; txt_vram: HL = string (0 end), DE = VRAM address of the top-left
txt_vram:
.c:         ld a,(hl)
            or a
            ret z
            inc hl
            push hl
            push de
            call glyph
            ld b,5
.r:         ld a,(hl)
            inc hl
            push hl
            ld hl,txt_exp
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            ld (de),a
            ld a,e
            add a,32
            ld e,a
            jr nc,.k2
            inc d
.k2:        pop hl
            djnz .r
            pop de
            inc de
            pop hl
            jr .c

; glyph: A = character -> HL = its 5 rows
glyph:
            sub $20
            jr nc,.ok
            xor a
.ok:        cp $40
            jr c,.ok2
            sub $20                 ; lower case as upper
.ok2:       ld l,a
            ld h,0
            ld c,l
            ld b,h
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            ret

; txt_ring: HL = string, B = column, C = row (playfield).  Bank 1 must be in.
txt_ring:
.c:         ld a,(hl)
            or a
            ret z
            inc hl
            push hl
            push bc
            call glyph
            pop bc
            push bc
            ld e,5
.r:         push de
            push hl
            push bc
            ld a,b
            add a,a
            add a,a
            ld b,a
            call ring_byte
            ex de,hl
            pop bc
            pop hl
            jr nc,.n
            ld a,(hl)
            push hl
            ld hl,txt_exp
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            ld (de),a
            pop hl
.n:         inc hl
            inc c
            pop de
            dec e
            jr nz,.r
            pop bc
            inc b
            pop hl
            jr .c

; ---------------------------------------------------------------------
; the picture on the title: RLE into video RAM.  HL = data
unrle_vram:
            ld de,VRAM
.l:         ld a,(hl)
            inc hl
            cp $FF
            ret z
            cp $80
            jr nc,.run
            ld c,a
            ld b,0
            inc bc
            ldir
            jr .l
.run:       sub $7F
            ld b,a
            ld a,(hl)
            inc hl
.r:         ld (de),a
            inc de
            djnz .r
            jr .l

; cls_vram: A = fill
cls_vram:
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,2047
            ld (hl),a
            ldir
            ret
