; =====================================================================
;  video.asm - frame sync (with the tone generator), dirty-span copy,
;  sprites, restore, pixels, text, fills and blits
;  BG = the clean picture, FB = BG + sprites; only changed spans of FB
;  are copied to video RAM, during the 118 lines between field sync and
;  the picture, so nothing snows.
; =====================================================================

; ---------------------------------------------------------------------
; wait_fs: wait for the next field sync, toggling the speaker at the
; current tone while we wait (snd_per = loop count per half wave, 0 = quiet)
wait_fs:
            ld hl,LATCH
.in:        bit 7,(hl)              ; still inside the last sync: wait for it to end
            jr z,.in
            ld a,(snd_per)
            or a
            jr z,.quiet
            ld c,a
            ld a,(snd_cnt)
            ld b,a
            ld a,(latch_sh)
            ld e,a
.lp:        bit 7,(hl)
            jr z,.done
            djnz .lp
            ld a,e
            xor SPK
            ld e,a
            ld (hl),a
            ld b,c
            ld a,(snd_noise)
            or a
            jr z,.lp
            ld a,r
            and c
            or 3
            ld b,a
            jr .lp
.done:      ld a,e
            ld (latch_sh),a
            ld a,b
            ld (snd_cnt),a
            ret
.quiet:     bit 7,(hl)
            jr nz,.quiet
            ret

; frame_end: sound step, wait for the field sync, copy what changed
frame_end:
            call sound_tick
            call wait_fs
            ld a,(latch_sh)         ; one colour set for the whole picture
            and $FF-L_CSS
            ld (latch_sh),a
            ld (LATCH),a
            call copy_dirty
            ld hl,(frames)
            inc hl
            ld (frames),hl
            ret

; ---------------------------------------------------------------------
clear_dirty:
            ld hl,DLO
            ld b,64
.l:         ld (hl),$FF
            inc l
            djnz .l
            ld b,64
.h:         ld (hl),0
            inc l
            djnz .h
            ret

; copy_dirty: a whole new picture goes in two halves (one field each),
; otherwise just the changed spans
copy_dirty:
            ld a,(full_copy)
            or a
            jr z,.normal
            dec a
            jr nz,.second
            ld hl,FB
            ld de,VRAM
            ld bc,1024
            ldir
            ld a,2
            ld (full_copy),a
            ld hl,DLO
            ld b,32
.c1:        ld (hl),$FF
            set 6,l
            ld (hl),0
            res 6,l
            inc l
            djnz .c1
            ret
.second:    ld hl,FB+1024
            ld de,VRAM+1024
            ld bc,1024
            ldir
            xor a
            ld (full_copy),a
            ld hl,DLO+32
            ld b,32
.c2:        ld (hl),$FF
            set 6,l
            ld (hl),0
            res 6,l
            inc l
            djnz .c2
            ret                     ; the top rows' changes wait for the next field
.normal:    ld a,(dirty_any)
            or a
            ret z
            xor a
            ld (dirty_any),a
            ld a,64
copy_rows_a:
            ld (cr_end),a
            ld hl,800               ; time budget (units of one LDIR byte)
            ld (cr_left),hl
            ld hl,DLO
            ld de,FB
.row:       ld a,(hl)
            cp 32
            jr nc,.next
            ld b,a                  ; lo
            set 6,l
            ld a,(hl)               ; hi
            res 6,l
            sub b
            inc a
            ld c,a                  ; count
            push hl
            push bc
            ld hl,(cr_left)
            add a,11                ; per-row overhead
            ld c,a
            ld b,0
            or a
            sbc hl,bc
            pop bc
            jr c,.over              ; out of time: the rest waits a field
            ld (cr_left),hl
            pop hl
            ld (hl),$FF
            set 6,l
            ld (hl),0
            res 6,l
            push hl
            push de
            ld a,e
            add a,b
            ld l,a
            ld h,d                  ; FB source
            ld e,a
            ld a,d
            sub $88
            ld d,a                  ; VRAM destination
            ld b,0
            ldir
            pop de
            pop hl
.next:      ld a,e
            add a,32
            ld e,a
            jr nc,.nc
            inc d
.nc:        inc l
            ld a,(cr_end)
            cp l
            jr nz,.row
            ret
.over:      pop hl
            ld a,1
            ld (dirty_any),a
            ret
cr_end:     db 0
cr_left:    dw 0
clip_bot:   db 64
dirty_any:  db 0

; mark_dirty: A = first row, B = rows, C = first column, D = last column
mark_dirty:
            ld h,1
            ld l,a
            ld a,h
            ld (dirty_any),a
            ld a,l
            ld h,HIGH(DLO)
            ld l,a
.m:         ld a,(hl)
            cp c
            jr c,.k1
            ld (hl),c
.k1:        set 6,l
            ld a,(hl)
            cp d
            jr nc,.k2
            ld (hl),d
.k2:        res 6,l
            inc l
            djnz .m
            ret

; ---------------------------------------------------------------------
; draw_spr: HL = frame (4 shift pointers), D = x + 16, E = top row (signed)
; Clipped to columns 0-31 and rows TOPCLIP-63.  Remembered for restore_all.
draw_spr:
            ld a,d
            ld (sp_x),a
            and 3
            add a,a
            add a,l
            ld l,a
            jr nc,.n1
            inc h
.n1:        ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(hl)               ; W
            ld (sp_w),a
            add a,a
            ld (sp_stride),a
            inc hl
            ld b,(hl)               ; H
            inc hl
            ld (sp_src),hl
            ; --- top clip
            ld a,e
            bit 7,a
            jr nz,.clipt
            cp TOPCLIP
            jr nc,.notop
.clipt:     ld a,TOPCLIP
            sub e                   ; rows to skip
            cp b
            ret nc
            ld c,a
            ld a,b
            sub c
            ld b,a
            ld hl,(sp_src)
            ld a,(sp_stride)
            ld e,a
            ld d,0
.sk:        add hl,de
            dec c
            jr nz,.sk
            ld (sp_src),hl
            ld e,TOPCLIP
.notop:     ld a,(clip_bot)
            ld d,a
            ld a,e
            cp d
            ret nc
            ld (sp_row0),a
            add a,b
            sub d
            jr c,.nobot
            jr z,.nobot
            ld c,a
            ld a,b
            sub c
            ld b,a
.nobot:     ld a,b
            ld (sp_rows),a
            ; --- columns
            ld a,(sp_x)
            srl a
            srl a
            sub 4
            ld c,a                  ; first column (signed)
            ld a,(sp_w)
            ld b,a
            bit 7,c
            jr z,.noleft
            ld a,c
            neg
            cp b
            ret nc
            ld e,a
            ld a,b
            sub e
            ld b,a
            ld hl,(sp_src)
            ld a,e
            add a,a
            add a,l
            ld l,a
            jr nc,.n2
            inc h
.n2:        ld (sp_src),hl
            ld c,0
.noleft:    ld a,c
            cp 32
            ret nc
            add a,b
            sub 32
            jr c,.noright
            jr z,.noright
            ld e,a
            ld a,b
            sub e
            ld b,a
.noright:   ; c = first column, b = columns
            ld a,(sp_row0)
            ld l,a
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
            add a,HIGH(FB)
            ld h,a                  ; FB address
            push bc
            push hl
            ; remember it
            call add_rect
            ; mark it dirty
            ld a,c
            add a,b
            dec a
            ld d,a
            ld a,(sp_rows)
            ld b,a
            ld a,(sp_row0)
            call mark_dirty
            pop hl
            pop bc
            ; draw
            ld de,(sp_src)
            ld a,(sp_rows)
            ld c,a
.row:       push bc
            push hl
            push de
.col:       ld a,(de)
            and (hl)
            inc de
            ld c,a
            ld a,(de)
            or c
            inc de
            ld (hl),a
            inc l
            djnz .col
            pop hl                  ; source
            ld a,(sp_stride)
            add a,l
            ld l,a
            jr nc,.n3
            inc h
.n3:        ex de,hl
            pop hl
            ld bc,32
            add hl,bc
            pop bc
            dec c
            jr nz,.row
            ret

; add_rect: HL = FB address, B = columns, rows from sp_rows
add_rect:
            ld a,(rect_n)
            cp MAXRECT
            ret nc
            push hl
            push de
            ld e,a
            inc a
            ld (rect_n),a
            ld d,0
            ex de,hl
            add hl,hl
            add hl,hl
            push bc
            ld bc,rect_list
            add hl,bc
            pop bc
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),b
            inc hl
            ld a,(sp_rows)
            ld (hl),a
            pop de
            pop hl
            ret

; restore_all: put the clean picture back wherever we drew last frame
restore_all:
            ld a,(rect_n)
            or a
            ret z
            ld b,a
            ld ix,rect_list
.r:         push bc
            ld l,(ix+0)
            ld h,(ix+1)
            ld c,(ix+2)
            ld b,(ix+3)
            push hl
            push bc
            ; dirty: row = (hl - FB) >> 5, columns l&31 .. +c-1
            ld a,h
            sub HIGH(FB)
            ld d,a
            ld a,l
            ld e,a
            and 31
            push af
            ld a,e
            rlca
            rlca
            rlca
            and 7
            ld e,a
            ld a,d
            add a,a
            add a,a
            add a,a
            or e                    ; row
            pop de                  ; d = first column
            ld e,a
            ld a,d
            add a,c
            dec a
            ld c,d
            ld d,a
            ld a,e
            call mark_dirty
            pop bc
            pop hl
.rr:        push bc
            push hl
            ld d,h
            ld e,l
            ld a,h
            sub 8
            ld h,a
            ld b,0
            ldir
            pop hl
            ld bc,32
            add hl,bc
            pop bc
            djnz .rr
            ld de,4
            add ix,de
            pop bc
            djnz .r
            xor a
            ld (rect_n),a
            ret

; ---------------------------------------------------------------------
; plot: D = x (pixel 0-127), E = row, A = colour (0-3).  Into FB, remembered.
plot:
            ld (pl_c),a
            ld a,e
            cp TOPCLIP
            ret c
            cp 64
            ret nc
            ld a,d
            cp 128
            ret nc
            ld l,e
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,d
            rrca
            rrca
            and 31
            ld b,a                  ; column
            or l
            ld l,a
            ld a,h
            add a,HIGH(FB)
            ld h,a
            push hl
            ld a,d
            and 3
            ld hl,pmask
            add a,l
            ld l,a
            jr nc,.p1
            inc h
.p1:        ld c,(hl)               ; the pixel's bits
            ld a,(pl_c)
            ld hl,cfill
            add a,l
            ld l,a
            jr nc,.p2
            inc h
.p2:        ld a,(hl)
            and c
            ld d,a
            ld a,c
            cpl
            pop hl
            and (hl)
            or d
            ld (hl),a
            push bc
            ld a,1
            ld (sp_rows),a
            ld b,1
            call add_rect
            pop bc
            ld c,b
            ld d,b
            ld b,1
            ld a,e
            jp mark_dirty
pl_c:       db 0
            align 4
pmask:      db $C0,$30,$0C,$03
cfill:      db C_GREEN,C_YELLOW,C_BLUE,C_RED

; vline: D = x, E = top row, B = rows (>0, all inside TOPCLIP-63), A = colour
vline:
            ld (pl_c),a
            ld a,b
            ld (sp_rows),a
            ld l,e
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,d
            rrca
            rrca
            and 31
            ld (vl_col),a
            or l
            ld l,a
            ld a,h
            add a,HIGH(FB)
            ld h,a
            push hl
            push bc
            push hl
            ld a,d
            and 3
            ld hl,pmask
            add a,l
            ld l,a
            jr nc,.p1
            inc h
.p1:        ld c,(hl)
            ld a,(pl_c)
            ld hl,cfill
            add a,l
            ld l,a
            jr nc,.p2
            inc h
.p2:        ld a,(hl)
            and c
            ld d,a                  ; colour bits
            ld a,c
            cpl
            ld c,a                  ; keep mask
            pop hl
.l:         ld a,(hl)
            and c
            or d
            ld (hl),a
            ld a,l
            add a,32
            ld l,a
            jr nc,.n
            inc h
.n:         djnz .l
            pop bc
            pop hl
            push bc
            ld b,1
            call add_rect
            pop bc
            ld a,(vl_col)
            ld c,a
            ld d,a
            ld a,e
            jp mark_dirty
vl_col:     db 0

; ---------------------------------------------------------------------
; fill_rows: A = fill byte, C = first row, B = rows   (into BG)
; Fast: pushes from the end of the area (interrupts are off).
fill_rows:
            ld d,a
            ld e,a
            ld a,c
            add a,b                 ; end row
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            add a,HIGH(BG)
            ld h,a                  ; end address
            ld (fr_sp),sp
            ld sp,hl
.r:         push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            djnz .r
            ld sp,(fr_sp)
            ret
fr_sp:      dw 0

; bg_addr: B = column, C = row -> HL = BG address
bg_addr:
            ld l,c
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,l
            or b
            ld l,a
            ld a,h
            add a,HIGH(BG)
            ld h,a
            ret

; blit: DE = source (plain bytes), B = column, C = row, H' = width.  Uses
; blit_w / blit_h.  Into BG.
blit:
            call bg_addr
            ld a,(blit_h)
            ld c,a
.r:         push hl
            ld a,(blit_w)
            ld b,a
.c:         ld a,(de)
            ld (hl),a
            inc de
            inc hl
            djnz .c
            pop hl
            push bc
            ld bc,32
            add hl,bc
            pop bc
            dec c
            jr nz,.r
            ret

; blitm: as blit, but the source is (mask, data) pairs
blitm:
            call bg_addr
            ld a,(blit_h)
            ld (blit_t),a
.r:         push hl
            ld a,(blit_w)
            ld b,a
.c:         ld a,(de)
            and (hl)
            inc de
            ld c,a
            ld a,(de)
            or c
            inc de
            ld (hl),a
            inc hl
            djnz .c
            pop hl
            ld bc,32
            add hl,bc
            ld a,(blit_t)
            dec a
            ld (blit_t),a
            jr nz,.r
            ret
blit_w:     db 0
blit_h:     db 0
blit_t:     db 0

; bg_to_fb: copy the whole picture and ask for a full copy to the screen
bg_to_fb:
            ld hl,BG
            ld de,FB
            ld bc,2048
            ldir
            call clear_dirty
            xor a
            ld (rect_n),a
            ld a,1
            ld (full_copy),a
            ret

; refresh: B = first column, C = first row, D = columns, E = rows.
; Copies BG to FB there and marks it dirty.
refresh:
            ld a,d
            ld (rf_w),a
            ld a,e
            ld (rf_h),a
            ld (rf_n),a
            push bc
            call bg_addr
.r:         push hl
            ld e,l
            ld a,h
            add a,8
            ld d,a
            ld a,(rf_w)
            ld c,a
            ld b,0
            ldir
            pop hl
            ld bc,32
            add hl,bc
            ld a,(rf_n)
            dec a
            ld (rf_n),a
            jr nz,.r
            pop bc
            ld a,(rf_w)
            add a,b
            dec a
            ld d,a
            ld a,(rf_h)
            ld e,a
            ld a,c
            ld c,b
            ld b,e
            jp mark_dirty
rf_w:       db 0
rf_h:       db 0
rf_n:       db 0

; ---------------------------------------------------------------------
; draw_text: HL = string (0 ends), B = column, C = row.  Into BG and FB,
; marked dirty.  Colours txt_fg / txt_bg (fill bytes).
draw_text:
            ld a,c
            ld (dt_row),a
            ld a,b
            ld (dt_col),a
            push hl
            call bg_addr
            ex de,hl
            pop hl
            ld c,0
.ch:        ld a,(hl)
            or a
            jr z,.end
            inc hl
            push hl
            push de
            push bc
            sub FONT_FIRST
            ld l,a
            ld h,0
            ld c,l
            ld b,h
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            ld b,5
.gr:        ld a,(hl)
            ld c,a
            ld a,(txt_fg)
            and c
            ld (dt_t),a
            ld a,c
            cpl
            ld c,a
            ld a,(txt_bg)
            and c
            ld c,a
            ld a,(dt_t)
            or c
            ld (de),a
            ld c,a
            ld a,d
            add a,8
            ld d,a
            ld a,c
            ld (de),a
            ld a,d
            sub 8
            ld d,a
            ld a,e
            add a,32
            ld e,a
            jr nc,.g1
            inc d
.g1:        inc hl
            djnz .gr
            pop bc
            pop de
            pop hl
            inc de
            inc c
            jr .ch
.end:       ld a,c
            or a
            ret z
            ld a,(dt_col)
            ld b,a
            add a,c
            dec a
            ld d,a
            ld c,b
            ld b,5
            ld a,(dt_row)
            jp mark_dirty
dt_row:     db 0
dt_col:     db 0
dt_t:       db 0
