; Native 128x64, 2bpp raster. Simulation and chart positions are mapped
; before line stepping so the wireframes traverse individual VDG pixels.
plot:   jp projected_dot
; dot (B, C) of the 80 x 36 view.  Keeps BC, DE.
projected_dot:
        push de
        ld h,high flight_y
        ld a,c
dot_y:  add a,low flight_y              ; (chart_geometry patches it)
        ld l,a
        ld a,(hl)
        rrca                            ; y: bits 2-0 to 7-5, 5-3 to 2-0
        rrca
        rrca
        ld d,a
        and $e0
        ld e,a
        ld h,high screen_x
        ld l,b
        ld a,(hl)
        ld l,a
        rrca
        rrca
        and 31
        or e
        ld e,a
        ld a,d
        and 7
        ld d,a
        ld a,(draw_bank)
        or d
        ld d,a                          ; DE -> the byte
        ld a,l
        and 3
        add a,low pixel_masks
        ld l,a
        ld h,high pixel_masks
        ld h,(hl)
        ld a,(pixel_ink+1)
        ld l,a
        ld a,(de)
        xor l
        and h
        ld h,a
        ld a,(de)
        xor h
        ld (de),a
        pop de
        ret
chart_geometry:
        ld hl,36*256+0                  ; view_top, view_end
        ld (view_top),hl
        xor a
        ld (view_dy),a
        ld a,low chart_y
        ld (raster_y+1),a
        ld (dot_y+1),a
        ret
raster_y:
        add a,low flight_y
        ld l,a
        ld h,high flight_y
        ld a,(hl)
        ret
set_col:
        push hl
        ld (surface_pen),a
        and 7
        add a,low line_inks
        ld l,a
        ld h,high line_inks
        ld a,(hl)
        ld (pixel_ink+1),a
        pop hl
        ret
pixel_addr:                             ; HL -> the byte of pixel (B, C)
        ld a,c
        rrca
        rrca
        rrca
        ld h,a
        and $e0
        ld l,a
        ld a,b
        rrca
        rrca
        and 31
        or l
        ld l,a
        ld a,h
        and 7
        ld h,a
        ld a,(draw_bank)
        or h
        ld h,a
        ret
native_pixel:
        push de
        call pixel_addr
        ex de,hl
.at:    ld a,b
        and 3
        add a,low pixel_masks
        ld l,a
        ld h,high pixel_masks
        ld a,(de)
pixel_ink: xor $55
        and (hl)
        ld l,a
        ld a,(de)
        xor l
        ld (de),a
        pop de
        ret

; span_pats: the surface (pl_col's) two patterns, for even and odd rows,
; and the same at half strength
surface_pats:
        push hl
        ld a,(surface_pen)
        and 7
        add a,a
        add a,low surface_inks
        ld l,a
        ld h,high surface_inks
        ld d,(hl)
        inc l
        ld e,(hl)
        ld hl,span_pats
        ld (hl),d
        inc hl
        ld (hl),e
        inc hl
        ld a,d
        xor $aa
        and $cc
        xor $aa
        ld (hl),a
        inc hl
        ld a,e
        xor $aa
        and $33
        xor $aa
        ld (hl),a
        xor a
        ld (span_pat),a
        pop hl
        ret

; Fill pixels B..E of VDG row C with pattern pair (span_pat)
nspan:  ld a,e
        and 3
        add a,low right_masks
        ld l,a
        ld h,high right_masks
        ld a,(hl)
        ld (.rmask+1),a
        ld a,b
        and 3
        add a,low left_masks
        ld l,a
        ld a,(hl)
        ld (.lmask+1),a
        ld a,c                          ; this row's pattern
        rrca
        ld a,(span_pat)
        adc a,low span_pats
        ld l,a
        ld h,high span_pats
        ld d,(hl)
        srl e                           ; E = bytes after the first
        srl e
        call pixel_addr
        ld a,b
        rrca
        rrca
        and 31
        ld b,a
        ld a,e
        sub b
.lmask: ld c,0
        jr z,.one
        ld b,a
        ld a,(hl)
        xor d
        and c
        xor (hl)
        ld (hl),a
        inc l
        ld c,$ff
        dec b
        jr z,.one
.mid:   ld (hl),d
        inc l
        djnz .mid
.one:
.rmask: ld a,0
        and c
        ld c,a
        ld a,(hl)
        xor d
        and c
        xor (hl)
        ld (hl),a
        ret

; dot (HL, DE) if it lies in the 80 x 36 view, or (in flight) in the six
; rows above it
plot_clip:
        ld a,h
        or a
        ret nz
        ld a,l
        cp VW
        ret nc
        ld a,d
        or a
        jr nz,.above
        ld a,e
        cp VH
        ret nc
        push bc
        ld b,l
        ld c,e
        call plot
        pop bc
        ret
.above: inc a
        ret nz
        ld a,(view_dy)
        dec a                           ; (6 in flight)
        ret m
        add a,e
        ret nc
        push bc
        ld c,a
        ld h,high screen_x
        ld b,(hl)
        call ndot
        pop bc
        ret

; the drawn page is finished: hand it over, swap pages, clear the other
present:
        ld a,(display_kind)
        or a
        jr nz,.k
        ld a,3                          ; the first page over a menu: what
        ld (display_kind),a             ; kind it is, the caller has yet to
        ld a,1                          ; say (refresh_display queues it)
        ld (page_ready),a
        jr .swap
.k:     cp 5
        jr nc,.swap                     ; charts: queued when composed
        ld a,(draw_bank)
        call submit_page
        jr .s2                          ; (the other page has gone already)
.swap:  call wait_page
        call wait_split
.s2:    ld a,(draw_bank)
        xor 8
        ld (draw_bank),a
        ld c,a
        ld a,(display_kind)             ; the title: below the logo only
        dec a
        ld a,c
        ld b,43
        jr nz,clear_rows43
        ld b,27
        ld hl,43*32
        jr clear_page
view_reset:
        ld hl,43*256+0                  ; view_top, view_end
        ld (view_top),hl
        ld a,7
        ld (view_dy),a
        ld a,low flight_y
        ld (raster_y+1),a
        ld (dot_y+1),a
        ld a,2
        ld (logo_need),a
        ld a,high FRAME_B
        ld b,43
        call clear_rows43
        ld a,high FRAME_A
        ld (draw_bank),a
        ld b,64
        ld hl,64*32
        jr clear_page
clear_rows43:
        ld hl,43*32
; Clear B rows of page A, up to the one that ends at offset HL, by
; pushing.  The field interrupt has its own stack, so it may break in;
; only its return address lands here, on bytes yet to be cleared.  For
; the last row there are none below, so that one is done in peace.
clear_page:
        add a,h
        ld h,a
        call poll
        di
        ld (clear_sp),sp
        ld sp,hl
        ld hl,$aaaa
        dec b
        ld a,(irq_armed)
        or a
        jr z,.row
        ei
.row:   rept 16
        push hl
        endr
        djnz .row
        di
        rept 16
        push hl
        endr
        ld sp,(clear_sp)
        ld a,(irq_armed)
        or a
        ret z
        ei
        ret

; ---------------------------------------------------------------------
; circle: centre (ccx, ccy) signed words, radius A (1..127), clipped
; ---------------------------------------------------------------------
circle:
        ld (cr_x),a
        xor a
        ld (cr_y),a
        ld a,(cr_x)
        neg
        inc a
        ld l,a
        ld h,0FFh                   ; d = 1 - r
        ld (cr_d),hl
.l:     ld a,(cr_x)
        ld b,a
        ld a,(cr_y)
        ld c,a
        call .oct
        ld a,(cr_y)
        ld b,a
        ld a,(cr_x)
        ld c,a
        call .oct
        ld a,(cr_y)                 ; y++
        inc a
        ld (cr_y),a
        ld hl,(cr_d)
        bit 7,h
        jr nz,.dneg
        ld a,(cr_x)                 ; d += 2(y - x) + 1, x--
        dec a
        ld (cr_x),a
        ld a,(cr_y)
        ld c,a
        ld a,(cr_x)
        ld e,a
        ld d,0
        ld b,0
        or a
        push hl
        ld h,b
        ld l,c
        sbc hl,de
        add hl,hl
        inc hl
        pop de
        add hl,de
        ld (cr_d),hl
        jr .t
.dneg:  ld a,(cr_y)                 ; d += 2y + 1
        ld e,a
        ld d,0
        ex de,hl
        add hl,hl
        inc hl
        add hl,de
        ld (cr_d),hl
.t:     ld a,(cr_x)
        ld b,a
        ld a,(cr_y)
        cp b
        jr c,.l
        jr z,.l
        ret
; four points (cx +- B, cy +- C)
.oct:   ld e,b
        ld d,0
        ld hl,(ccx)
        add hl,de
        ld (cpx1),hl
        ld hl,(ccx)
        or a
        sbc hl,de
        ld (cpx2),hl
        ld e,c
        ld hl,(ccy)
        add hl,de
        ld (cpy1),hl
        ld hl,(ccy)
        or a
        sbc hl,de
        ld (cpy2),hl
        ld hl,(cpx1)
        ld de,(cpy1)
        call plot_clip
        ld hl,(cpx2)
        ld de,(cpy1)
        call plot_clip
        ld hl,(cpx1)
        ld de,(cpy2)
        call plot_clip
        ld hl,(cpx2)
        ld de,(cpy2)
        jp plot_clip
