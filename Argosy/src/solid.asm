; =====================================================================
;  solid.asm - ships with filled, shaded faces
;
;  The faces are those of the model's convex hull, so the ones towards
;  us (FVIS, from cull_faces) never overlap: each is filled as it comes.
;  A face's shade is its normal against a light over our left shoulder,
;  turned into the model's space once.  The outline of a face is walked
;  with rec_line into a span per row of its own (PMIN, PMAX).
; =====================================================================

; C if object IX may be filled: its faces are worked out and none of it
; is behind us
solid_ok:
        ld a,(culled)
        or a
        ret z
        ld hl,VOUT
        ld a,(nv)
        ld b,a
        xor a
.v:     or (hl)
        inc l
        inc l
        djnz .v
        rla
        ccf
        ret

; fill it.  (fc0) -> the face block, (ef0) -> the edges' faces, after
; which come the polygons: db face + 64 * kind, corners, the corners
; (the first again at the end); FFh ends.  Kinds: 0 the hull, 1 yellow,
; 2 green, 3 a hole
solid_faces:
        ld hl,LIGHT                     ; the light in the model's space
        ld de,dbx
        ld bc,3
        ldir
        ld de,lm
        xor a
.m:     push af
        push de
        call mcol
        add hl,hl
        add hl,hl
        ld a,h
        pop de
        ld (de),a
        inc de
        pop af
        inc a
        cp 3
        jr c,.m
        ld hl,PMIN                      ; no spans yet
        call span_clear.at
        ld a,high PMIN
        ld (rec_line.page+1),a
        xor a
        ld (span_pat),a
        ld a,(pixel_ink+1)              ; the shades of the ship's colour
        and 3
        add a,a
        add a,a
        add a,a
        add a,low SHADES
        ld (sh_base),a
        ld hl,(ef0)
        ld a,(ne)
        add a,a
        ld e,a
        ld d,0
        add hl,de
.p:     ld a,(hl)
        cp 0FFh
        jr z,.end
        ld c,a
        inc hl
        ld b,(hl)
        inc hl
        push hl
        push bc
        and 63
        call fvis
        jr z,.next
        call shade
        call poly
.next:  call poll
        pop bc
        pop hl
        ld e,b
        ld d,0
        add hl,de
        inc hl                          ; (the corner repeated)
        jr .p
.end:   ld a,high SPMIN
        ld (rec_line.page+1),a
        ret

; C = a polygon's first byte: its pattern -> span_pats
shade:  ld a,(small)
        or a
        jr z,.fine
        ld a,(pixel_ink+1)              ; a small ship: its plain colour
        ld l,a
        ld h,a
        ld (span_pats),hl
        ret
.fine:  ld a,c
        rlca
        rlca
        and 3
        jr z,.lit
        add a,a
        add a,low PANELS-2
        jr .put
.lit:   ld a,c                          ; n . light
        add a,a
        add a,a
        add a,c
        inc a                           ; (past the count)
        ld hl,(fc0)
        ld e,a
        ld d,0
        add hl,de
        ld de,0
        ld (macc),de
        ld de,lm
        ld a,3
.d:     push af
        ld a,(de)
        ld b,a
        inc de
        ld a,(hl)
        inc hl
        or a                            ; (many are 0)
        jr z,.z
        ld c,a
        push hl
        push de
        call mul8s
        ld de,(macc)
        add hl,de
        ld (macc),hl
        pop de
        pop hl
.z:
        pop af
        dec a
        jr nz,.d
        ld a,(macc+1)                   ; -16..16: a shade, 0..3
        ld e,0
        add a,2
        jp m,.lev
        inc e
        cp 7
        jr c,.lev
        inc e
        cp 13
        jr c,.lev
        inc e
.lev:   ld a,(sh_base)
        add a,e
        add a,e
.put:   ld l,a
        ld h,high SHADES
        ld a,(hl)
        inc l
        ld h,(hl)
        ld l,a
        ld (span_pats),hl
        ret

; fill the polygon (under two words on the stack: BC, then HL -> corners)
poly:   pop de
        pop bc
        pop hl
        push hl
        push bc
        push de
        ld de,63*256+0                  ; D, E = first and last row
        ld (py),de
        push hl                         ; does it reach off the view?
        push bc
        ld de,0FFh
        ld c,low VOUT
.o:     ld a,(hl)
        inc hl
        push hl
        add a,c
        ld l,a
        ld h,high VOUT
        ld a,(hl)
        ld h,a
        or d
        ld d,a
        ld a,h
        and e
        ld e,a
        pop hl
        djnz .o
        pop bc
        pop hl
        ld a,e
        or a
        ret nz                          ; all of it, off one side
        ld a,d
        ld (p_off),a
        ld e,(hl)
        inc hl
.c:     push bc                         ; B = corners left, E = this one
        ld a,(hl)                       ; the next
        inc hl
        push hl
        push af
        ld d,a
        ld a,(p_off)
        or a
        ld a,d
        jr nz,.cut
        ld h,high TSX
        ld l,e
        ld b,(hl)
        set 6,l
        ld c,(hl)
        ld l,a
        ld d,(hl)
        set 6,l
        ld e,(hl)
        call side
        jr .n
.cut:   ld hl,lx0
        call .words
        ld e,a
        call .words
        call side_clip
.n:     pop af
        ld e,a
        pop hl
        pop bc
        djnz .c
        ld hl,(py)
        ld c,h
        ld a,l
        cp h
        ret c                           ; nothing came inside
.r:     ld h,high PMIN                  ; row C's span, then none again
        ld l,c
        ld b,(hl)
        ld (hl),0FFh
        set 6,l
        ld e,(hl)
        ld (hl),0
        ld h,high SPMIN                 ; it hides what lies beyond
        ld a,e
        cp (hl)
        jr c,$+3
        ld (hl),a
        res 6,l
        ld a,b
        cp (hl)
        jr nc,$+3
        ld (hl),a
        push bc
        call nspan
        pop bc
        ld a,(py)
        cp c
        ret z
        inc c
        jr .r
; corner E's x and y to HL, HL += 4.  Keeps A.
.words: push af
        ld d,high TSX
        ld a,(de)
        ld (hl),a
        inc hl
        inc e
        ld a,(de)
        ld (hl),a
        inc hl
        ld a,e
        add a,low TSY-1
        ld e,a
        ld a,(de)
        ld (hl),a
        inc hl
        inc e
        ld a,(de)
        ld (hl),a
        inc hl
        pop af
        ret

; a side inside the view, (B, C) to (D, E)
side:   ld hl,(py)
        ld a,c
        call .see
        ld a,e
        call .see
        ld (py),hl
        jp rec_line
.see:   cp h
        jr nc,$+3
        ld h,a
        cp l
        ret c
        ld l,a
        ret

; a side from (lx0, ly0) to (lx1, ly1), words.  What lies above or below
; goes; what lies left or right is laid along that edge of the view.
side_clip:
        ld hl,127
        ld (cl_x1),hl
        ld hl,42*256+0
        ld (cl_y0),hl
        call .code0
        ld b,a
        push bc
        call .swap
        call .code0
        pop bc
        and b
        and 12
        ret nz                          ; all above, or all below
        ld b,2
.y:     push bc
        call .code0
        and 12
        call nz,.cut0
        call .swap
        pop bc
        djnz .y
        call .code0
        ld b,a
        push bc
        call .swap
        call .code0
        pop bc
        and b
        and 3
        jr z,.x
        rra                             ; all to one side: 1 left, 2 right
        ld b,0
        jr c,$+4
        ld b,127
        ld d,b
        ld a,(ly0)
        ld c,a
        ld a,(ly1)
        ld e,a
        jp side
.x:     ld b,2
.x2:    push bc
        call .code0
        and 3
        jr z,.in
        ld hl,(ly0)
        push hl
        call .cut0
        pop bc                          ; down the edge, from where it was
        ld a,(lx0)
        ld b,a
        ld d,a
        ld a,(ly0)
        ld e,a
        call side
.in:    call .swap
        pop bc
        djnz .x2
        ld a,(lx0)
        ld b,a
        ld a,(ly0)
        ld c,a
        ld a,(lx1)
        ld d,a
        ld a,(ly1)
        ld e,a
        jp side
.code0: ld hl,(lx0)
        ld de,(ly0)
        jp outcode
; move end 0 along to the edge named by A
.cut0:  push af
        ld hl,lx0                       ; (ex_, ey_, fx_, fy_ follow lx0 ..)
        ld de,ex_
        ld bc,8
        ldir
        pop af
        call clip_end
        ld hl,(ex_)
        ld (lx0),hl
        ld hl,(ey_)
        ld (ly0),hl
        ret
.swap:  ld hl,lx0
        ld de,lx1
        ld b,4
        jp xchg_b

LIGHT:  db -29,42,-38                   ; towards it: left, up, behind us
