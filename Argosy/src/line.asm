; =====================================================================
;  line.asm - clipped lines, the fast Bresenham, the outline recorder
; =====================================================================

; ---------------------------------------------------------------------
; line16: draw from (lx0,ly0) to (lx1,ly1), signed words, clipped to
; the 80 x 36 view (Cohen-Sutherland).
; line16n: the same in VDG pixels, clipped to the view's 128 x 43
; (columns 0..127, rows 0..42): the ships' edges use every column.
; ---------------------------------------------------------------------
line16n:
        ld hl,127
        ld (cl_x1),hl
        ld hl,42*256+0
        ld a,1
        jr line16.in
line16:
        ld hl,VW-1
        ld (cl_x1),hl
        ld hl,(VH-1)*256
        xor a
.in:    ld (cl_y0),hl
        ld (cl_nat),a
        ld a,6
        ld (clipn),a
.loop:  ld hl,(lx0)
        ld de,(ly0)
        call outcode
        ld (oc0),a
        ld hl,(lx1)
        ld de,(ly1)
        call outcode
        ld (oc1),a
        ld b,a
        ld a,(oc0)
        or b
        jr nz,.cut
        ld a,(cl_nat)                   ; both inside
        or a
        jp z,line8
        ld a,(lx0)
        ld b,a
        ld a,(ly0)
        ld c,a
        ld a,(lx1)
        ld d,a
        ld a,(ly1)
        ld e,a
        jp nline
.cut:   ld a,(oc0)
        and b
        ret nz                          ; both off the same side
        ld hl,clipn
        dec (hl)
        ret z
        ld a,(oc0)
        or a
        jr z,.e1
        ; clip endpoint 0 against endpoint 1
        ld hl,(lx0)
        ld (ex_),hl
        ld hl,(ly0)
        ld (ey_),hl
        ld hl,(lx1)
        ld (fx_),hl
        ld hl,(ly1)
        ld (fy_),hl
        call clip_end
        ld hl,(ex_)
        ld (lx0),hl
        ld hl,(ey_)
        ld (ly0),hl
        jr .loop
.e1:    ld hl,(lx1)
        ld (ex_),hl
        ld hl,(ly1)
        ld (ey_),hl
        ld hl,(lx0)
        ld (fx_),hl
        ld hl,(ly0)
        ld (fy_),hl
        ld a,(oc1)
        call clip_end
        ld hl,(ex_)
        ld (lx1),hl
        ld hl,(ey_)
        ld (ly1),hl
        jp .loop

; HL = x, DE = y -> A = C = outcode (1 left, 2 right, 4 above, 8 below)
; for the window in cl_x1, cl_y0
outcode:
        ld c,0
        bit 7,h
        jr z,.a
        set 0,c
        jr .y
.a:     ld a,h
        or a
        jr nz,.r
        ld a,(cl_x1)
        cp l
        jr nc,.y
.r:     set 1,c
.y:     bit 7,d
        jr nz,.up
        ld a,d
        or a
        jr nz,.bt
        ld hl,(cl_y0)                   ; L = top row, H = bottom row
        ld a,e
        cp l
        jr nc,.b
.up:    set 2,c
        jr .e
.b:     ld a,h
        cp e
        jr nc,.e
.bt:    set 3,c
.e:     ld a,c
        ret

; move (ex_,ey_) along the line towards (fx_,fy_) onto the edge named
; by outcode A
clip_end:
        bit 2,a
        jr nz,.top
        bit 3,a
        jr nz,.bot
        bit 1,a
        jr nz,.right
        ; left: y = ey + (fy-ey)*(0-ex)/(fx-ex), x = 0
        ld hl,0
        jr .vert
.right: ld hl,(cl_x1)
.vert:  push hl                     ; target x
        ld de,(ex_)
        or a
        sbc hl,de                   ; target - ex
        ex de,hl
        ld hl,(fx_)
        ld bc,(ex_)
        or a
        sbc hl,bc
        ld (md_c),hl                ; fx - ex
        ld hl,(fy_)
        ld bc,(ey_)
        or a
        sbc hl,bc
        ld b,h
        ld c,l                      ; fy - ey
        call muldiv
        ld de,(ey_)
        add hl,de
        ld (ey_),hl
        pop hl
        ld (ex_),hl
        ret
.top:   ld a,(cl_y0)
        jr .edge
.bot:   ld a,(cl_y0+1)
.edge:  ld l,a
        ld h,0
        push hl                     ; target y
        ld de,(ey_)
        or a
        sbc hl,de
        ex de,hl                    ; DE = target - ey
        ld hl,(fy_)
        ld bc,(ey_)
        or a
        sbc hl,bc
        ld (md_c),hl                ; fy - ey
        ld hl,(fx_)
        ld bc,(ex_)
        or a
        sbc hl,bc
        ld b,h
        ld c,l                      ; fx - ex
        call muldiv
        ld de,(ex_)
        add hl,de
        ld (ex_),hl
        pop hl
        ld (ey_),hl
        ret

; ---------------------------------------------------------------------
; line8: between the (in-range) low bytes of lx0,ly0,lx1,ly1, in dots of
; the 80 x 36 view
; ---------------------------------------------------------------------
line8:
        ld h,high screen_x
        ld a,(lx0)
        ld l,a
        ld b,(hl)
        ld a,(lx1)
        ld l,a
        ld d,(hl)
        ld a,(ly0)
        call raster_y
        ld c,a
        ld a,(ly1)
        call raster_y
        ld e,a
; ---------------------------------------------------------------------
; nline: Bresenham from (B, C) to (D, E) in VDG pixels, left to right.
; The byte's address and the pixel's mask are stepped, not recomputed:
; about 90 T a pixel.
; ---------------------------------------------------------------------
nline:  ld a,(rec_flag)                 ; over a planet: note the outline
        or a
        call nz,rec_line
        ld a,d
        sub b
        jr nc,.right
        ld a,b
        ld b,d
        ld d,a
        ld a,c
        ld c,e
        ld e,a
        ld a,d
        sub b
.right: ld d,a                          ; D = dx
        ld a,e
        sub c
        jp c,.up
        ld e,a                          ; E = dy, downwards
        call pixel_addr
        ld a,e
        cp d
        ld a,d
        jr c,.xd
        ld (.ydx+1),a
        ld a,e
        ld (.ydy+1),a
        call .set
.yd:    ld a,(hl)                       ; steep, downwards
        xor c
        and d
        xor c
        ld (hl),a
        ld a,l
        add a,32
        ld l,a
        jr nc,$+3
        inc h
        ld a,e
.ydx:   sub 0
        jr nc,.yd1
.ydy:   add a,0
        rrc d
        rrc d
        jr c,.yd1
        inc l
.yd1:   ld e,a
        djnz .yd
        ret
.xd:    ld (.xdx+1),a
        ld a,e
        ld (.xdy+1),a
        ld e,d
        call .set
.xdl:   ld a,(hl)                       ; shallow, downwards
        xor c
        and d
        xor c
        ld (hl),a
        rrc d
        rrc d
        jr c,$+3
        inc l
        ld a,e
.xdy:   sub 0
        jr nc,.xd1
.xdx:   add a,0
        ld e,a
        ld a,l
        add a,32
        ld l,a
        jr nc,.xd2
        inc h
.xd2:   djnz .xdl
        ret
.xd1:   ld e,a
        djnz .xdl
        ret

.up:    neg
        ld e,a                          ; E = dy, upwards
        call pixel_addr
        ld a,e
        cp d
        ld a,d
        jr c,.xu
        ld (.yux+1),a
        ld a,e
        ld (.yuy+1),a
        call .set
.yu:    ld a,(hl)                       ; steep, upwards
        xor c
        and d
        xor c
        ld (hl),a
        ld a,l
        sub 32
        ld l,a
        jr nc,$+3
        dec h
        ld a,e
.yux:   sub 0
        jr nc,.yu1
.yuy:   add a,0
        rrc d
        rrc d
        jr c,.yu1
        inc l
.yu1:   ld e,a
        djnz .yu
        ret
.xu:    ld (.xux+1),a
        ld a,e
        ld (.xuy+1),a
        ld e,d
        call .set
.xul:   ld a,(hl)                       ; shallow, upwards
        xor c
        and d
        xor c
        ld (hl),a
        rrc d
        rrc d
        jr c,$+3
        inc l
        ld a,e
.xuy:   sub 0
        jr nc,.xu1
.xux:   add a,0
        ld e,a
        ld a,l
        sub 32
        ld l,a
        jr nc,.xu2
        dec h
.xu2:   djnz .xul
        ret
.xu1:   ld e,a
        djnz .xul
        ret
; E = the longer side: B = pixels, C = ink, D = the mask that keeps the
; other pixels, E = half the longer side
.set:   ld d,b
        ld b,e
        inc b
        srl e
        ld a,(pixel_ink+1)
        ld c,a
        ld a,d
        and 3
        ld d,$3f
        ret z
        ld d,$cf
        dec a
        ret z
        ld d,$f3
        dec a
        ret z
        ld d,$fc
        ret

; ---------------------------------------------------------------------
; rec_line: a line's outline joins the spans (the ship mask, or a
; polygon's: rec_page), walked downwards.  On a shallow line only the ends
; of each row's run count.  Keeps BC, DE.
; ---------------------------------------------------------------------
rec_line:
        push bc
        push de
        ld a,e
        sub c
        jr nc,.down
        ld a,c                          ; the other way up
        ld c,e
        ld e,a
        ld a,b
        ld b,d
        ld d,a
        ld a,e
        sub c
.down:  ld e,a                          ; E = dy
        ld l,c
        ld a,d
        sub b
        ld c,$04                        ; inc b
        jr nc,.dx
        neg
        ld c,$05                        ; dec b
.dx:    ld d,a                          ; D = |dx|
        ld a,c
        ld (.s1),a
        ld (.s2),a
        ld (.s3),a
.page:  ld h,high SPMIN
        ld a,e
        cp d
        jr c,.flat
        ld (.dy+1),a                    ; steep: a pixel a row
        ld c,e
        inc c                           ; C = rows
        srl e
        ld a,d
        ld (.ddx+1),a
.l:     ld a,b
        cp (hl)
        jr nc,$+3
        ld (hl),a
        set 6,l
        cp (hl)
        jr c,$+3
        ld (hl),a
        res 6,l
        inc l
        ld a,e
.ddx:   sub 0
        jr nc,.n
.dy:    add a,0
.s1:    inc b
.n:     ld e,a
        dec c
        jr nz,.l
        pop de
        pop bc
        ret
.flat:  ld (.fdy+1),a                   ; shallow
        ld a,d
        ld (.fdx+1),a
        ld c,d
        inc c                           ; C = pixels
        srl d
        ld e,d
        call .put
.f:     dec c
        jr z,.last
        ld a,e
.fdy:   sub 0
        jr nc,.same
.fdx:   add a,0
        ld e,a
        call .put                       ; the end of this row's run
        inc l
.s2:    inc b                           ; and the start of the next
        call .put
        jr .f
.same:  ld e,a
.s3:    inc b
        jp .f
.last:  call .put
        pop de
        pop bc
        ret
.put:   ld a,b
        cp (hl)
        jr nc,$+3
        ld (hl),a
        set 6,l
        cp (hl)
        jr c,$+3
        ld (hl),a
        res 6,l
        ret
