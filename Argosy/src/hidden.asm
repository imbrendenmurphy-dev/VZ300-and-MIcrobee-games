; =====================================================================
;  hidden.asm - hidden-line ships and the back-lit crescent planet
;
;  Back faces: each model carries the planes of its convex hull
;  (build.py model_faces): a normal n (unit 64) and d = n.v.  The camera
;  is moved into the model's space once per object (c = -M'P, scaled to
;  bytes), then a face is towards us when n.c > d: three byte multiplies
;  a face.  An edge is drawn when either face it lies on is towards us
;  (edges on no hull face, in a ship's hollows, are always drawn).
;
;  Ships hide the planet behind them: the planet is placed first but
;  drawn after the ships.  While a ship that overlaps it is drawn, plot
;  is patched to note each dot row's leftmost and rightmost dot; the
;  planet then skips every dot inside those spans.
; =====================================================================

SPMIN           equ 05600h              ; per dot row: span of the outline
SPMAX           equ 05640h
FVIS            equ 05680h              ; per face: 1 = towards us
HWT             equ 05700h              ; planet: half width per row offset

; ---------------------------------------------------------------------
; cull_faces: IY -> the model's face block (db nfaces, faces), IX =
; object, mtx set.  Fills FVIS; returns IY -> the per-edge face table.
; ---------------------------------------------------------------------
cull_faces:
        ld (fc0),iy
        xor a
        ld (culled),a
        ld a,(iy+0)
        ld (nfc),a
        inc iy
        ld a,(mrad)                     ; far away (under ~4 dots across):
        ld l,a                          ; hidden lines would not show, so
        ld h,0                          ; draw every edge and save the time
        add hl,hl
        add hl,hl
        add hl,hl                       ; radius * 8
        ld e,(ix+O_Z)
        ld d,(ix+O_Z+1)
        or a
        sbc hl,de
        jr nc,.near
        ld a,(nfc)
        or a
        ret z
        ld b,a
        ld hl,FVIS
        ld de,5
.fa:    ld (hl),1
        inc hl
        add iy,de
        djnz .fa
        ret
.near:  push iy
        push ix
        pop hl
        ld de,O_X
        add hl,de
        call vtb_fast                   ; P >> s
        ld (cs_k),a
        xor a                           ; c' = -M'P (three columns)
        call mcol
        call neg_hl
        ld (cwv),hl
        ld a,1
        call mcol
        call neg_hl
        ld (cwv+2),hl
        ld a,2
        call mcol
        call neg_hl
        ld (cwv+4),hl
        ld hl,cwv
        call vtb_fast                   ; c''' = c' >> s2
        ld hl,cs_k
        add a,(hl)
        sub 6                           ; k = s + s2 - 6
        ld (hl),a
        pop iy
        ld hl,FVIS
        ld a,(nfc)
        or a
        ret z
        ld b,a
        ld c,0                          ; faces towards us
.f:     push bc
        push hl
        ld hl,0                         ; n.c''' (zero parts skipped)
        ld a,(iy+0)
        or a
        jr z,.f1
        ld c,a
        ld a,(dbx)
        ld b,a
        call mul8s
.f1:    push hl
        ld hl,0
        ld a,(iy+1)
        or a
        jr z,.f2
        ld c,a
        ld a,(dby)
        ld b,a
        call mul8s
.f2:    pop de
        add hl,de
        push hl
        ld hl,0
        ld a,(iy+2)
        or a
        jr z,.f3
        ld c,a
        ld a,(dbz)
        ld b,a
        call mul8s
.f3:    pop de
        add hl,de
        ld e,(iy+3)
        ld d,(iy+4)                     ; DE = d
        ld a,(cs_k)
        or a
        jr z,.cmp
        jp m,.lsh
        cp 16                           ; d >>= k
        jr c,$+4
        ld a,15
        ld b,a
.ds:    sra d
        rr e
        djnz .ds
        jr .cmp
.lsh:   neg                             ; n.c''' >>= -k
        cp 16
        jr c,$+4
        ld a,15
        ld b,a
.ls:    sra h
        rr l
        djnz .ls
.cmp:   or a                            ; towards us if HL > DE (signed)
        sbc hl,de
        ld a,0
        jp pe,.ovf
        jr z,.put
        bit 7,h
        jr nz,.put
        inc a
        jr .put
.ovf:   bit 7,h                         ; overflowed: the sign is flipped
        jr z,.put
        inc a
.put:   pop hl
        ld (hl),a
        inc hl
        pop bc
        add a,c
        ld c,a
        ld de,5
        add iy,de
        dec b
        jp nz,.f
        ld a,c                          ; none towards us: we are inside
        or a                            ; it (flying into the station),
        ld (culled),a
        ret nz                          ; so draw every edge
        ld a,(nfc)
        ld b,a
        ld hl,FVIS
.all:   ld (hl),1
        inc hl
        djnz .all
        ret

; ---------------------------------------------------------------------
; vtb_fast: as vec_to_bytes (3 words at HL -> dbx, dby, dbz within
; -100..100, A = the shift), but finds the shift at once
; ---------------------------------------------------------------------
vtb_fast:
        ld de,tvec
        ld bc,6
        ldir
        ld hl,(tvec)                    ; M = |x| or |y| or |z|
        call abs_hl
        ex de,hl
        ld hl,(tvec+2)
        call abs_hl
        ld a,h
        or d
        ld d,a
        ld a,l
        or e
        ld e,a
        ld hl,(tvec+4)
        call abs_hl
        ld a,h
        or d
        ld h,a
        ld a,l
        or e
        ld l,a
        ld b,0                          ; shift until M <= 100
.s:     ld a,h
        or a
        jr nz,.more
        ld a,l
        cp 101
        jr c,.got
.more:  srl h
        rr l
        inc b
        jr .s
.got:   ld a,b
        ld (vtb_s),a
        ld hl,tvec
        ld de,dbx
        call .one
        ld de,dby
        call .one
        ld de,dbz
        call .one
        ld a,(vtb_s)
        ret
; (HL) word >> shift -> (DE) byte; HL += 2
.one:   ld c,(hl)
        inc hl
        ld a,(hl)
        inc hl
        push hl
        ld h,a
        ld l,c
        ld a,(vtb_s)
        or a
        jr z,.put
        cp 8
        jr c,.sh
        sub 8                           ; take the high byte first
        ld b,a
        ld a,h
        jr z,.put1
.sb:    sra a
        djnz .sb
.put1:  ld (de),a
        pop hl
        ret
.sh:    ld b,a
.sw:    sra h
        rr l
        djnz .sw
.put:   ld a,l
        ld (de),a
        pop hl
        ret

; HL = mtx[A]*dbx + mtx[A+3]*dby + mtx[A+6]*dbz
mcol:   ld e,a
        ld d,0
        ld hl,mtx
        add hl,de
        ld (mcp),hl
        ld c,(hl)
        ld a,(dbx)
        ld b,a
        call mul8s
        ld (macc),hl
        ld hl,(mcp)
        inc hl
        inc hl
        inc hl
        ld (mcp),hl
        ld c,(hl)
        ld a,(dby)
        ld b,a
        call mul8s
        ld de,(macc)
        add hl,de
        ld (macc),hl
        ld hl,(mcp)
        inc hl
        inc hl
        inc hl
        ld c,(hl)
        ld a,(dbz)
        ld b,a
        call mul8s
        ld de,(macc)
        add hl,de
        ret

; A = face -> NZ if it is towards us.  Keeps BC, DE.
fvis:   add a,low FVIS
        ld l,a
        ld h,high FVIS
        ld a,(hl)
        or a
        ret

; ---------------------------------------------------------------------
; occlusion: NZ if object IX lies in front of the planet drawn this
; frame and overlaps its disc (then its outline is cleared first)
; ---------------------------------------------------------------------
occl_check:
        call occl_one                   ; the planet
        ret nz
        ld a,(mn_blk+pl_r-PL_BLK)       ; then the moon, if it is drawn
        cp 6                            ; and big enough to matter
        jr nc,.m
        xor a
        ret
.m:     ld a,(mn_blk)
        or a
        ret z
        call body_swap_blk
        call occl_one
        push af
        call body_swap_blk
        pop af
        ret
occl_one:
        ld a,(pl_on)
        or a
        ret z
        ld l,(ix+O_Z)
        ld h,(ix+O_Z+1)
        ld de,(pl_vz)
        or a
        sbc hl,de
        jr nc,.no                       ; not in front of it
        call obj_screen
        ld l,(ix+O_Z)                   ; rs = radius * 32 / z
        ld h,(ix+O_Z+1)
        ld a,h
        or a
        jr nz,.zok
        ld a,l
        cp 16
        jr nc,.zok
        ld hl,16
.zok:   ex de,hl
        ld a,(mrad)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        call div16u
        ld a,h                          ; tiny (under 2 dots): no need
        or a
        jr nz,.big
        ld a,l
        cp 2
        jr c,.no
.big:   ld (oc_rs),hl
        call .night                     ; wholly on the dark side: nothing
        jr c,.no                        ; lit lies behind it
        ld hl,(oc_rs)
        ld a,(pl_r)
        ld e,a
        ld d,0
        add hl,de
        ex de,hl                        ; DE = reach
        ld hl,(psx)
        ld bc,(pl_cx)
        call .near
        jr nc,.no
        ld hl,(psy)
        ld bc,(pl_cy)
        call .near
        jr nc,.no
        or 1
        ret
.no:    xor a
        ret
; C if the ship's disc (psx, psy, oc_rs) lies inside both the planet
; and its dark disc, where the screen is black anyway
.night: ld hl,(pl_cx)
        ld de,(pl_cy)
        call .inside
        ret nc
        ld a,(pl_ox)
        call sext_a
        ld hl,(pl_cx)
        add hl,de
        push hl
        ld a,(pl_oy)
        call sext_a
        ld hl,(pl_cy)
        add hl,de
        ex de,hl
        pop hl
; C if |psx - HL| + |psy - DE| + rs + 2 < r
.inside:
        push de
        ld de,(psx)
        or a
        sbc hl,de
        call abs_hl
        ex (sp),hl
        ld de,(psy)
        or a
        sbc hl,de
        call abs_hl
        pop de
        add hl,de
        ld de,(oc_rs)
        add hl,de
        inc hl
        inc hl
        ld a,(pl_r)
        ld e,a
        ld d,0
        or a
        sbc hl,de
        ret
; C if |HL - BC| < DE
.near:  or a
        sbc hl,bc
        call abs_hl
        or a
        sbc hl,de
        ret

; ---------------------------------------------------------------------
; the ship mask: per dot row, the span of the ships drawn over the planet
; ---------------------------------------------------------------------
span_clear:
        ld hl,SPMIN
.at:    ld b,43
.i:     ld (hl),0FFh
        set 6,l
        ld (hl),0
        res 6,l
        inc l
        djnz .i
        ret

plot_hook:
        ld (plot+1),hl
        ret
plot_unhook:
        xor a
        ld (rec_flag),a
        ld hl,projected_dot
        jr plot_hook
rec_on: ld a,1
        ld (rec_flag),a
        ret
; dot (B, C) of the 80 x 36 view, unless masked
plot_mask:
        push bc
        ld h,high screen_x
        ld l,b
        ld b,(hl)
        ld a,c
        call raster_y
        ld c,a
        call ndot
        pop bc
        ret
; pixel (B, C), unless masked.  Keeps BC, DE.
ndot:   ld h,high SPMIN
        ld l,c
        ld a,b
        cp (hl)
        jp c,native_pixel
        set 6,l
        cp (hl)
        ret z
        ret c
        jp native_pixel

; pixels D - 64 .. E - 64 of row C, clipped to the view, less the mask
bfill:  ld a,e
        sub 64
        ret c
        jp p,$+5
        ld a,127
        ld e,a
        ld a,d
        sub 64
        jr nc,$+3
        xor a
        ret m
        ld b,a
; pixels B..E of row C, less the mask's span on that row
mfill:  ld h,high SPMIN
        ld l,c
        ld d,(hl)
        set 6,l
        ld a,(hl)
        cp d
        jp c,nspan                      ; nothing on this row
        ld (mf_m1),a
        ld a,e
        ld (mf_e),a
        ld a,d                          ; left of it: B .. min(E, m0 - 1)
        or a
        jr z,.right
        dec a
        cp e
        jr c,$+3
        ld a,e
        cp b
        jr c,.right
        ld e,a
        push bc
        call nspan
        pop bc
.right: ld a,(mf_m1)                    ; right of it: max(B, m1 + 1) .. E
        cp 127
        ret nc
        inc a
        cp b
        jr nc,$+3
        ld a,b
        ld b,a
        ld a,(mf_e)
        ld e,a
        cp b
        ret c
        jp nspan

; ---------------------------------------------------------------------
; the planet: a dark limb in blue and a lit crescent in cyan where the
; sun (sunv, which turns with the world) shines past it.  The lit part
; is the disc minus the same disc shifted away from the sun by
; r * (p - s) on screen, p and s unit vectors to the planet and the sun.
; In: (ccx), (ccy) = centre, A = r (2..119)
; ---------------------------------------------------------------------
crescent:
        ld (pl_r),a
        ld hl,(ccx)
        ld (pl_cx),hl
        ld hl,(ccy)
        ld (pl_cy),hl
        ld a,1
        ld (pl_on),a
        call project_n                  ; the centre in pixels
        ld hl,(psx)
        ld (pl_nx),hl
        ld hl,(pl_cy)
        ld a,(view_dy)
        ld e,a
        ld d,0
        add hl,de
        ld (pl_ny),hl
        call half_widths
        ld hl,(bp_v)                    ; p: the body's direction, unit 64
        call vtb_fast
        call vlen                       ; A = |(dbx,dby,dbz)|
        ld (pl_len),a
        ld a,(dbx)
        call unit64
        ld b,a
        ld a,(sunv+1)                   ; s.x (unit 64)
        ld c,a
        ld a,b
        sub c
        ld hl,0
        jp pe,.sx
        call shift_r                    ; ox = r * (p - s).x * 3/4 / 64,
        ld d,h                          ; * 1.56 for pixels
        ld e,l                          ; (HL = ox * 128)
        sra d
        rr e
        add hl,de
        rept 3
        sra d
        rr e
        endr
        add hl,de
        rept 7
        sra h
        rr l
        endr
.sx:    ld (pl_ox),hl
        ld a,(dby)
        call unit64
        ld b,a
        ld a,(sunv+3)
        ld c,a
        ld a,c                          ; screen y is down: (s - p).y
        sub b
        jp pe,.cy
        call shift_r
        jr .sy
.cy:    xor a
.sy:    ld (pl_oy),a
        ret

; NC if every x of both discs lies in -64..191 and every y in a byte
cres_fits:
        ld a,(pl_r)
        cp 60
        ccf
        ret c
        ld e,a
        ld d,0
        ld hl,(pl_ny)                   ; y: the centre well inside a byte
        ld bc,64
        add hl,bc
        ld a,h
        or a
        scf
        ret nz
        bit 7,l
        scf
        ret nz
        ld a,(HWT)
        ld e,a
        ld hl,(pl_nx)
        call .one
        ret c
        ld bc,(pl_ox)
        add hl,bc
; NC if HL - DE - 1 >= -64 and HL + DE + 1 <= 191.  Keeps HL, DE.
.one:   push hl
        ld bc,63
        add hl,bc                       ; HL - DE + 63 >= 0
        or a
        sbc hl,de
        bit 7,h
        jr nz,.bad
        add hl,de
        add hl,de                       ; HL + DE + 63 <= 253
        ld a,h
        or a
        jr nz,.bad
        ld a,l
        cp 254
        ccf
        pop hl
        ret
.bad:   pop hl
        scf
        ret

; the crescent in bytes: x is kept as x + 64, so it compares unsigned
cres_fast:
        call poll
        ld a,(pl_nx)
        add a,64
        ld (.cx0+1),a
        ld (.cx1+1),a
        ld c,a
        ld a,(pl_ox)
        add a,c
        ld (.dx0+1),a
        ld (.dx1+1),a
        ld a,(pl_r)
        ld b,a
        inc a
        ld (.r1+1),a
        rrca                            ; the softened edge: r / 8 + 1
        rrca
        rrca
        and 15
        inc a
        ld (.k0+1),a
        ld (.k1+1),a
        ld a,(pl_ny)
        ld c,a
        ld (.cy+1),a
        ld a,(pl_oy)
        add a,c
        ld (.dy+1),a
        ld a,(view_top)                 ; rows max(top, cy - r) ..
        ld e,a
        ld a,c
        sub b
        jp m,.top
        cp e
        jr c,.top
        ld e,a
.top:   ld a,c                          ; .. min(bottom, cy + r)
        add a,b
        ret m
        ld d,a
        ld a,(view_end)
        dec a
        cp d
        jr c,$+3
        ld a,d
        inc a
        ld (.last+1),a
        dec a
        cp e
        ret c
        ld c,e
.row:   ld h,high HWT
        ld a,c
        ld (cr_row),a
.cy:    sub 0
        jp p,$+5
        neg
        ld l,a
        ld b,(hl)                       ; the lit disc: D .. E
.cx0:   ld a,0
        sub b
        ld d,a
.cx1:   ld a,0
        add a,b
        ld e,a
        ld a,c                          ; the dark disc's row
.dy:    sub 0
        jp p,$+5
        neg
.r1:    cp 0
        jr nc,.whole
        ld l,a
        ld b,(hl)
.dx0:   ld a,0
        sub b
        dec a                           ; up to the dark disc
        cp e
        jr nc,.whole                    ; (it starts beyond: all lit)
        cp d
        jr c,.right
        push bc
        push de
        ld e,a
        push de
        call bfill
        pop de
        ld d,e                          ; and a little into it, dimmed
        inc d
        ld a,e
.k0:    add a,0
        pop hl                          ; (L = the disc's right edge)
        push hl
        cp l
        jr c,$+3
        ld a,l
        ld e,a
        cp d
        call nc,.dim
        pop de
        pop bc
.right:
.dx1:   ld a,0                          ; from its far side on
        add a,b
        inc a
        cp e
        jr z,.r2
        jr nc,.next                     ; nothing lit there
.r2:    cp d
        jr c,.whole                     ; (it ended before: all lit)
        push bc
        push de
        ld h,d
        ld d,a
        push hl
        push de
        call bfill
        pop de
        pop hl
        ld e,d
        dec e
        ld a,d
.k1:    sub 0
        cp h
        jr nc,$+3
        ld a,h
        ld d,a
        ld a,e
        cp d
        call nc,.dim
        pop de
        pop bc
        jr .next
.whole: push bc
        call bfill
        pop bc
.next:  inc c
        ld a,c
.last:  cp 0
        jp c,.row
        ret
; D..E of this row in the dimmed pattern
.dim:   ld a,2
        ld (span_pat),a
        ld a,(cr_row)
        ld c,a
        call bfill
        xor a
        ld (span_pat),a
        ret

; draw the crescent (after the ships: the fill skips the mask)
crescent_rows:
        ld a,(pl_col)
        or 8                            ; mark a planetary surface for the VDG
        call set_col
        call surface_pats
        call cres_fits                  ; small enough for bytes (the usual
        jp nc,cres_fast                 ; case): the quick way
        ld a,(pl_r)                     ; rows cy - r .. cy + r in the view
        ld e,a
        ld d,0
        ld hl,(pl_ny)
        or a
        sbc hl,de
        bit 7,h
        jr z,$+5
        ld hl,0
        ld a,h
        or a
        ret nz
        ld a,(view_top)
        cp l
        jr nc,$+3
        ld a,l
        ld c,a
        ld a,(view_end)
        dec a
        cp c
        ret c
.row:   push bc
        call .span
        pop bc
        jr nc,.rnext
        ld hl,(pl_ny)                   ; outside the disc: below it?
        bit 7,h
        ret nz
        ld a,h
        or a
        jr nz,.rnext
        ld a,c
        cp l
        ret nc
.rnext: inc c
        ld a,(view_end)
        dec a
        cp c
        jr nc,.row
        ret
; dot row C: the lit spans
.span:  ld hl,(pl_ny)
        call .hw                        ; A = half width at this row, C if none
        ret c
        ld (pl_w),a
        ld e,a
        ld d,0
        ld hl,(pl_nx)
        or a
        sbc hl,de
        ld (pl_a0),hl                   ; a0 = cx - w
        add hl,de
        add hl,de
        ld (pl_a1),hl                   ; a1 = cx + w
        ld a,(pl_oy)                    ; the dark disc
        call sext_a
        ld hl,(pl_ny)
        add hl,de
        call .hw
        jr c,.whole                     ; no dark disc on this row
        ld e,a
        ld d,0
        push de
        ld hl,(pl_nx)
        ld de,(pl_ox)
        add hl,de
        pop de
        push hl
        or a
        sbc hl,de
        dec hl
        ld (pl_b0),hl                   ; b0 - 1
        pop hl
        add hl,de
        inc hl
        ld (pl_b1),hl                   ; b1 + 1
        ld hl,(pl_a1)                   ; [a0, min(a1, b0-1)]
        ld de,(pl_b0)
        call min_s
        ex de,hl
        ld hl,(pl_a0)
        push bc
        call .fill
        pop bc
        ld hl,(pl_b1)                   ; [max(a0, b1+1), a1]
        ld de,(pl_a0)
        call max_s
        ld de,(pl_a1)
        call .fill
        or a
        ret
.whole: ld hl,(pl_a0)
        ld de,(pl_a1)
        call .fill
        or a
        ret
; fill dots HL..DE (signed) of row C, clipped to the view
.fill:  bit 7,h                         ; x0 < 0: 0
        jr z,$+5
        ld hl,0
        ld a,d                          ; x1 < 0: nothing
        bit 7,a
        ret nz
        or a
        jr nz,.x1c
        ld a,e
        cp 128
        jr c,.x1k
.x1c:   ld de,127
.x1k:   ld a,h
        or a
        ret nz
        ld a,l
        cp 128
        ret nc
        ld a,e
        cp l
        ret c                           ; empty
        ld b,l
        call mfill
        or a
        ret
; A = half width of the disc centred on row HL at row C; C if outside
.hw:    ld e,c
        ld d,0
        ex de,hl
        or a
        sbc hl,de                       ; y - centre
        call abs_hl
        ld a,h
        or a
        scf
        ret nz
        ld a,(pl_r)
        cp l
        ret c
        ld h,high HWT
        ld a,(hl)
        or a
        ret

; HWT[dy] = half width, in pixels, of a disc (pl_r) rows high each way:
; the most x with x*x <= 2.5 * (r*(r+1) - dy*dy)  (a pixel is 2/3 as wide
; as it is tall).  DE keeps the difference, x steps down with dy.
half_widths:
        call poll
        ld a,(pl_r)
        ld b,a
        ld c,a
        inc c
        call mul8s                      ; HL = r * (r + 1)
        srl h
        rr l
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de                       ; * 5 / 2
        push hl
        ld a,(pl_r)                     ; x = r * 1.625, a little too much
        ld c,a
        srl a
        ld b,a
        srl a
        srl a
        add a,b
        add a,c
        ld c,a                          ; HL = x * x
        ld e,a
        ld d,0
        ld hl,0
        ld b,8
.sq:    add hl,hl
        rla
        jr nc,$+3
        add hl,de
        djnz .sq
        ex de,hl
        pop hl
        or a
        sbc hl,de
        ex de,hl                        ; DE = 2.5 r(r+1) - x*x
        ld hl,HWT
        ld a,(pl_r)
        ld b,a
        inc b
        push ix
        ld ix,2                         ; what the next row takes off, *1
.row:   bit 7,d
        jr z,.ok
.less:  ld a,c                          ; x too wide: DE += 2x - 1
        add a,a
        jr nc,$+3
        inc d
        dec a
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        dec c
        bit 7,d
        jr nz,.less
.ok:    ld (hl),c
        ld a,e                          ; next dy: 5 dy + 2, then 5 dy + 3
        sub ixl
        ld e,a
        ld a,d
        sbc a,ixh
        ld d,a
        ld a,l
        rrca
        ld a,6                          ; (from an even row to an odd: 5 + 1)
        jr nc,$+4
        ld a,4
        add a,ixl
        ld ixl,a
        jr nc,$+4
        inc ixh
        inc l
        djnz .row
        pop ix
        ret

; A = |(dbx, dby, dbz)| ~ max + 3/8 (the other two)
vlen:   ld a,(dbx)
        call .abs
        ld b,a
        ld a,(dby)
        call .abs
        ld c,a
        ld a,(dbz)
        call .abs
        ld d,a
        ld a,b                          ; the largest
        cp c
        jr nc,$+3
        ld a,c
        cp d
        jr nc,$+3
        ld a,d
        ld (vl_max),a
        ld h,0                          ; HL = the sum of all three
        ld l,b
        ld a,c
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,d
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(vl_max)                   ; less the largest
        ld e,a
        ld d,0
        or a
        sbc hl,de
        ld d,h                          ; * 3 / 8
        ld e,l
        add hl,hl
        add hl,de
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,(vl_max)
        add a,l
        ret
.abs:   or a
        ret p
        neg
        ret

; A = byte component -> A = component * 64 / (pl_len)
unit64: push af
        call vlen.abs
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(pl_len)
        ld e,a
        ld d,0
        or a
        jr z,.z
        call div16u
        ld a,h
        or a
        ld a,l
        jr z,$+4
        ld a,127
        cp 128
        jr c,$+4
        ld a,127
.z:     ld b,a
        pop af
        or a
        ld a,b
        ret p
        neg
        ret

; A = (p - s) component (-128..127) -> A = A * r * 3 / 256 (an offset)
shift_r:
        ld b,a
        ld a,(pl_r)
        ld c,a
        call mul8s
        sra h                           ; / 2, so that * 3 fits
        rr l
        ld d,h
        ld e,l
        add hl,hl
        add hl,de                       ; * 3
        push hl
        add hl,hl                       ; / 128
        ld a,h
        pop hl
        ret

; DE = A sign-extended
sext_a: ld e,a
        add a,a
        sbc a,a
        ld d,a
        ret

; HL = min(HL, DE) / max(HL, DE), signed
min_s:  call cmp_s
        ret c
        ex de,hl
        ret
max_s:  call cmp_s
        ret nc
        ex de,hl
        ret
; C if HL < DE (signed)
cmp_s:  push hl
        ld a,h
        xor d
        jp m,.diff
        or a
        sbc hl,de
        pop hl
        ret
.diff:  pop hl
        bit 7,h
        scf
        ret nz
        or a
        ret

; the sun's direction at launch and arrival (unit 4000h): beyond the
; planet, so it shows as a crescent; one of four sides by system
SUN0:           dw -2735,5083,15334             ; up and left
                dw 10292,3051,12378             ; up and right
                dw -4014,-7316,14100            ; down and left
                dw 9025,-7249,11595             ; down and right

; ---------------------------------------------------------------------
; the quick way, in bytes, when the whole disc lies in the view (the
; usual case): per row, the limb as two short runs and the lit spans
; ---------------------------------------------------------------------
; NC if cx - r >= 0, cx + r < VW, cy - r >= 0, cy + r < VH
sys_look:
        ld a,(cur_sys)
        ld l,a
        ld h,high SYS_LOOK
        ld a,(hl)
        and 7
        ld (pl_col),a
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 7
        ld (sun_col),a
        ld a,(hl)                       ; the corona: bits 7 and 3
        rlca
        rlca                            ; bit 7 -> 1
        and 2
        bit 3,(hl)
        jr z,$+3
        inc a
        ld (sun_var),a
        ret

; ---------------------------------------------------------------------
; the sun: a solid disc in the star's colour with a corona of rays that
; flicker in and out, where sunv points (it lights the crescents too).
; Drawn last, round the mask: ships and the bodies' whole discs.
; ---------------------------------------------------------------------
; first, where it is (bodies_draw: do they hide it?)
sun_place:
        call poll
        xor a
        ld (sun_seen),a
        ld hl,(sunv+4)                  ; ahead of us, inside the view's
        ld de,-2800h                    ; angle (z > 0.62)?
        add hl,de
        bit 7,h
        ret nz
        ld hl,sunv
        call load_v
        call project
        ld hl,(psx)                     ; in the view, give or take the rays
        ld de,8
        add hl,de
        ld a,h
        or a
        ret nz
        ld a,l
        cp VW+16
        ret nc
        sub 8
        ld (sun_x),a
        ld hl,(psy)
        add hl,de
        ld a,h
        or a
        ret nz
        ld a,l
        cp VH+16
        ret nc
        sub 8
        ld (sun_y),a
        ld hl,view_dy
        add a,(hl)
        ld (sun_ny),a
        ld a,1
        ld (sun_seen),a
        call project_n
        ld a,(psx)                      ; -16..143: as x + 64
        add a,64
        ld (sun_nx),a
        ld hl,(sun_d)                   ; close in, twice the size
        ld de,4000
        or a
        sbc hl,de
        sbc a,a
        ld (sun_dbl),a
        ret

sun_draw:
        ld a,(sun_seen)
        or a
        ret z
        ld a,(sun_col)
        call set_col
        ld a,(pixel_ink+1)              ; solid
        ld (span_pats),a
        ld (span_pats+1),a
        ld a,(sun_dbl)
        or a
        ld hl,SUN_W
        ld bc,3
        jr z,.disc
        ld hl,SUN_W2
        ld c,6
.disc:  add hl,bc                       ; rows -C .. C
        ld a,c
        neg
        ld b,c
        sla b
        inc b
.row:   push bc
        push hl
        push af
        ld c,a
        ld a,(sun_ny)
        add a,c
        ld c,a
        ld a,(view_top)                 ; in the view?
        dec a
        cp c
        jp p,.out
        ld a,(view_end)
        dec a
        cp c
        jp m,.out
        ld b,(hl)
        ld a,(sun_nx)
        ld d,a
        sub b
        ld e,a
        ld a,d
        add a,b
        ld d,e
        ld e,a
        call bfill
.out:   pop af
        pop hl
        pop bc
        inc a                           ; the widths: out along the table
        jr z,.mid                       ; and back
        jp m,.in
        inc hl
        jr .n
.in:    dec hl
        jr .n
.mid:   dec hl
.n:     djnz .row
        call poll
        ld a,(sun_col)                  ; the corona: eight rays, each one
        add a,a                         ; or two pixels long by turns, in
        add a,a                         ; this star's own colour
        ld hl,sun_var
        add a,(hl)
        ld e,a
        ld d,0
        ld hl,CORONA
        add hl,de
        ld a,(hl)
        call set_col
        ld hl,RAYS
        ld b,8
.ray:   push bc
        push hl
        call .pt                        ; the inner one
        pop hl
        pop bc
        push bc
        push hl
        ld a,(frame)
        rrca
        add a,b
        and 3
        jr z,.rn                        ; short this time
        inc hl
        inc hl
        call .pt                        ; the outer one
.rn:    pop hl
        ld de,4
        add hl,de
        pop bc
        djnz .ray
        ret
; plot sun + (HL) if it lies in the view
.pt:    ld b,(hl)
        inc hl
        ld c,(hl)
        ld a,(sun_dbl)
        or a
        jr z,.p1
        sla b
        sla c
.p1:    ld a,(sun_nx)
        sub 64
        add a,b
        ret m                           ; (off either side: 128 and up)
        ld b,a
        ld a,(sun_ny)
        add a,c
        ret m
        ld c,a
        ld hl,view_top
        cp (hl)
        ret c
        ld a,(view_end)
        dec a
        cp c
        ret c
        jp ndot

; half widths by row offset, 0..radius
SUN_W:  db 5,5,4,2
SUN_W2: db 10,10,9,9,8,6,3
; the rays: the inner pixel, then the outer one
RAYS:   db 8,0, 10,0,  5,4, 7,5,  0,5, 0,6,  -5,4, -7,5
        db -8,0, -10,0,  -5,-4, -7,-5,  0,-5, 0,-6,  5,-4, 7,-5
; the corona's colour: four choices for each star colour
CORONA: db BLUE,BLUE,BLUE,BLUE, BLUE,BLUE,BLUE,BLUE
        db MAGENTA,YELLOW,WHITE,BLUE            ; red dwarf
        db BLUE,BLUE,BLUE,BLUE, BLUE,BLUE,BLUE,BLUE
        db BLUE,WHITE,MAGENTA,GREEN             ; blue giant
        db RED,WHITE,MAGENTA,CYAN               ; yellow
        db YELLOW,CYAN,BLUE,MAGENTA             ; white

; ---------------------------------------------------------------------
; the moon: a second body, drawn with the planet's code.  Its state
; (PL_BLK, BLKSZ bytes, and its half widths) lives in mn_blk / mn_hwt
; and is swapped in to draw it.  The nearer body is drawn first and its
; whole disc joins the ship mask, so the farther body and the sun are
; hidden behind it.
; ---------------------------------------------------------------------
MOON_R          equ 3000

; exchange the body in PL_BLK (and HWT) with the one in mn_blk (mn_hwt)
body_swap:
        ld a,(pl_r)                     ; the half widths: the larger disc's
        ld hl,mn_blk+1
        cp (hl)
        jr nc,$+3
        ld a,(hl)
        inc a
        ld b,a
        ld hl,HWT
        ld de,mn_hwt
        call xchg_b
body_swap_blk:
        ld hl,PL_BLK
        ld de,mn_blk
        ld b,BLKSZ
; exchange B bytes at HL and DE (flags kept)
xchg_b: ld c,(hl)
        ld a,(de)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz xchg_b
        ret

; before planet_prep: the moon's place and shape, into mn_blk
moon_prep:
        ld a,(mn_on)
        or a
        ret z
        ld hl,moon
        ld de,MOON_R
        call body_prep
        ld a,(mn_on)                    ; its colour
        and 7
        ld (pl_col),a
        jp body_swap

; the sun and the bodies, round the ships (in place of sun_draw and
; planet_draw)
bodies_draw:
        call sun_place
        ld a,(mn_on)
        or a
        jr z,.plain
        ld a,(mn_blk+pl_mode-PL_BLK)
        or a
        jr z,.plain                     ; the moon is out of sight
        ld hl,(mn_blk+pl_vz-PL_BLK)
        ld de,(pl_vz)
        or a
        sbc hl,de
        sbc a,a                         ; FFh: the moon is the nearer
        push af
        or a
        call nz,body_swap
        call planet_draw                ; the nearer
        call discs_meet                 ; over the farther, or the sun:
        call c,sun_by                   ; it hides it
        call nc,disc_mask
        call body_swap
        call planet_draw                ; the farther
        call sun_by                     ; by the sun: it hides it
        call nc,disc_mask
        pop af
        or a
        call z,body_swap                ; the planet back in place
        jp sun_draw
.plain: call planet_draw
        call sun_by
        call nc,disc_mask
        jp sun_draw

; NC if the two bodies' discs (PL_BLK, mn_blk) may overlap on screen
discs_meet:
        ld a,(mn_blk+pl_r-PL_BLK)
        ld hl,pl_r
        add a,(hl)
        add a,2
        ld e,a
        ld d,0                          ; DE = reach
        ld hl,(pl_cx)
        ld bc,(mn_blk+pl_cx-PL_BLK)
        call .far
        ret c
        ld hl,(pl_cy)
        ld bc,(mn_blk+pl_cy-PL_BLK)
; C if |HL - BC| > DE
.far:   push de
        or a
        sbc hl,bc
        call abs_hl
        pop de
        ex de,hl
        or a
        sbc hl,de
        ret

; NC if the sun (sun_place) may lie behind the body in PL_BLK
sun_by: ld a,(sun_seen)
        or a
        scf
        ret z                           ; out of sight
        ld hl,sun_dbl                   ; the disc and its rays: no more, as
        ld a,(pl_r)                     ; the mask has one span a row and two
        add a,6                         ; bodies would hide all between them
        bit 0,(hl)
        jr z,$+4
        add a,2
        ld e,a
        ld d,0
        ld a,(sun_x)
        call .sx
        ld bc,(pl_cx)
        push de
        call discs_meet.far
        pop de
        ret c
        ld a,(sun_y)
        call .sx
        ld bc,(pl_cy)
        jr discs_meet.far
.sx:    ld l,a                          ; HL = A sign-extended
        add a,a
        sbc a,a
        ld h,a
        ret

; the body's whole disc joins the mask (SPMIN / SPMAX) row by row
disc_mask:
        call poll
        ld a,(pl_mode)
        cp 2
        ret nz
        call cres_fits
        jr c,.long
        ld a,(pl_nx)                    ; in bytes, x + 64
        add a,64
        ld (.f0+1),a
        ld (.f1+1),a
        ld a,(pl_ny)
        ld (.cy+1),a
        ld hl,(view_top)                ; L = first row, H = after the last
        ld c,l
.fr:    ld a,c
.cy:    sub 0
        jp p,$+5
        neg
        ld l,a
        ld a,(pl_r)
        cp l
        jr c,.fn
        push hl
        ld h,high HWT
        ld b,(hl)
        pop hl
.f0:    ld a,0                          ; from here
        sub b
        sub 64
        jr nc,$+3
        xor a
        or a
        jp m,.fn
        ld d,a
.f1:    ld a,0                          ; to here
        add a,b
        sub 64
        jr c,.fn
        jp p,$+5
        ld a,127
        ld b,a
        push hl
        ld h,high SPMIN
        ld l,c
        ld a,d
        cp (hl)
        jr nc,$+3
        ld (hl),a
        set 6,l
        ld a,b
        cp (hl)
        jr c,$+3
        ld (hl),a
        pop hl
.fn:    inc c
        ld a,c
        cp h
        jr c,.fr
        ret
.long:  ld a,(pl_r)                     ; rows cy - r .. cy + r
        ld e,a
        ld d,0
        ld hl,(pl_ny)
        or a
        sbc hl,de
        bit 7,h
        jr z,$+5
        ld hl,0
        ld a,h
        or a
        ret nz
        ld a,(view_top)
        cp l
        jr nc,$+3
        ld a,l
        ld c,a
        ld a,(view_end)
        dec a
        cp c
        ret c
.row:   push bc
        ld hl,(pl_ny)
        call crescent_rows.hw           ; A = half width, C if off the disc
        pop bc
        jr nc,.in
        ld hl,(pl_ny)                   ; off the disc: past it?
        bit 7,h
        ret nz
        ld a,h
        or a
        jr nz,.next
        ld a,c
        cp l
        ret nc
        jr .next
.in:    ld e,a
        ld d,0
        ld hl,(pl_nx)
        or a
        sbc hl,de
        push hl                         ; x0 = cx - w
        add hl,de
        add hl,de                       ; x1 = cx + w
        bit 7,h
        jr nz,.off                      ; all left of the view
        ld a,h
        or a
        jr nz,.c1
        ld a,l
        cp 128
        jr c,$+4
.c1:    ld a,127
        ld b,a
        pop hl
        bit 7,h
        jr z,$+5
        ld hl,0
        ld a,h
        or a
        jr nz,.next
        ld a,l
        cp 128
        jr nc,.next                     ; all right of it
        ld h,high SPMIN
        ld l,c
        cp (hl)
        jr nc,$+3
        ld (hl),a
        set 6,l
        ld a,b
        cp (hl)
        jr c,$+3
        ld (hl),a
        jr .next
.off:   pop hl
.next:  inc c
        ld a,(view_end)
        dec a
        cp c
        jr nc,.row
        ret

; the moon's place by its planet (world_init), by SYS_MOON bits 4-5
moon_place:
        push ix
        call .p
        pop ix
        ret
.p:     ld a,(cur_sys)
        ld l,a
        ld h,high SYS_MOON
        ld a,(hl)
        ld (mn_on),a
        rrca
        rrca
        rrca
        rrca
        and 3
        ld e,a
        add a,a
        add a,e
        add a,a                         ; * 6
        ld e,a
        ld d,0
        ld hl,MOFF
        add hl,de
        ex de,hl                        ; DE -> the offset
        ld hl,planet
        ld ix,moon
        ld b,3
.c:     push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ex de,hl
        ld a,(hl)
        inc hl
        push hl
        ld h,(hl)
        ld l,a
        add hl,bc
        ld (ix+0),l
        ld (ix+1),h
        pop hl
        inc hl
        ex de,hl
        inc ix
        inc ix
        pop bc
        djnz .c
        ret

; where a moon lies from its planet: left and up, right and up, left and
; down, right and down (|x|+|y|+|z| stays near clamp_far's 31000)
MOFF:   dw -16000,3000,0
        dw 8000,5000,-4000
        dw -10000,-4000,-2000
        dw 4000,-5000,-5000
