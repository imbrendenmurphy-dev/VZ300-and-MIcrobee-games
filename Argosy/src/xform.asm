; =====================================================================
;  xform.asm - a model's vertices to VDG pixels
;
;  The matrix is multiplied once by each distinct coordinate the model
;  uses (tools/models.py), so a vertex is three additions an axis.  The
;  projection uses reciprocals and quarter squares, not division.
; =====================================================================
NCX             equ 64                  ; the view's centre, VDG pixels
NCY             equ 25

; view coordinate: the sum of three products, / 64, + the position
        macro vrow skip,pos
        ld h,high PP
        ld l,(iy+0)
        rept skip
        inc l
        endr
        ld e,(hl)
        inc l
        ld d,(hl)
        ld l,(iy+1)
        rept skip
        inc l
        endr
        ld a,e
        add a,(hl)
        ld e,a
        inc l
        ld a,d
        adc a,(hl)
        ld d,a
        ld l,(iy+2)
        rept skip
        inc l
        endr
        ld a,e
        add a,(hl)
        ld e,a
        inc l
        ld a,d
        adc a,(hl)
        ld d,a
        ld a,e
        add a,a
        rl d
        add a,a
        rl d
        ld a,d
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(pos)
        add hl,de
        endm

; IX = object, (mdl), (mtx) set: fills TVX..TSY, VOUT, nv, ne;
; IY -> the edges
vertices:
        push ix                         ; the object's place
        pop hl
        inc hl
        inc hl
        ld de,obx
        ld bc,6
        ldir
        ld hl,(mdl)
        ld a,(hl)
        ld (nv),a
        inc hl
        ld a,(hl)
        ld (ne),a
        inc hl
        inc hl
        call products
        push hl
        pop iy                          ; IY -> vertices
        xor a
        ld (vi),a
.v:
        vrow 0,obx
        ld (vx_),hl
        vrow 2,oby
        ld (vy_),hl
        vrow 4,obz
        ld (vz_),hl
        ex de,hl
        ld h,high TVZ
        ld a,(vi)
        add a,low TVZ
        ld l,a
        ld (hl),e
        inc l
        ld (hl),d
        ld hl,-NEAR                     ; behind the near plane?
        add hl,de
        bit 7,h
        ld c,$80
        jr nz,.behind
        call project_n
        ld h,high TSX
        ld a,(vi)
        ld l,a
        ld de,(psx)
        ld (hl),e
        inc l
        ld (hl),d
        add a,low TSY
        ld l,a
        ld de,(psy)
        ld (hl),e
        inc l
        ld (hl),d
.behind:
        ld h,high VOUT
        ld a,(vi)
        ld b,a
        add a,low VOUT
        ld l,a
        ld (hl),c
        ld l,b                          ; (for edges the near plane cuts)
        ld de,(vx_)
        ld (hl),e
        inc l
        ld (hl),d
        ld a,b
        add a,low TVY
        ld l,a
        ld de,(vy_)
        ld (hl),e
        inc l
        ld (hl),d
        ld de,3
        add iy,de
        ld a,b
        add a,2
        ld (vi),a
        srl a
        ld hl,nv
        cp (hl)
        jp c,.v
        jp poll

; HL -> a model's coordinate lists.  Fills PP with each value times its
; column of the matrix; returns HL -> the vertices.
products:
        ld de,PP
        ld (pp_at),de
        ld de,mtx
        call .axis
        ld de,mtx+1
        call .axis
        ld de,mtx+2
.axis:  call poll
        ld (mcp),de
        ld b,(hl)
        inc hl
.val:   push bc
        ld b,(hl)                       ; the value
        inc hl
        ld a,(hl)                       ; and whether -value is used too
        inc hl
        push hl
        push af
        ld hl,(mcp)
        call .mul
        push de
        call .mul
        push de
        call .mul
        ld hl,(pp_at)
        ld a,l
        add a,4
        ld l,a
        ld (hl),e                       ; z
        inc l
        ld (hl),d
        sub 2
        ld l,a
        pop de
        ld (hl),e                       ; y
        inc l
        ld (hl),d
        sub 2
        ld l,a
        pop de
        ld (hl),e                       ; x
        inc l
        ld (hl),d
        ld l,a
        add a,6
        ld e,a
        ld d,h
        pop af
        or a
        jr z,.one
        ld b,3                          ; the same, negated
.neg:   xor a
        sub (hl)
        ld (de),a
        inc l
        inc e
        ld a,0
        sbc a,(hl)
        ld (de),a
        inc l
        inc e
        djnz .neg
.one:   ld (pp_at),de
        pop hl
        pop bc
        djnz .val
        ret
; DE = B * (HL), HL += 3 (the next row of the matrix)
.mul:   ld c,(hl)
        inc hl
        inc hl
        inc hl
        push hl
        call mul8s
        ex de,hl
        pop hl
        ret

; ---------------------------------------------------------------------
; project_n: (vx_, vy_, vz_), vz_ >= NEAR, to VDG pixels:
;   psx = 64 + x*51.2/z, psy = 25 - y*32/z, C = outcode for the view
; z is scaled to 128..255, x and y with it, and multiplied by a table of
; reciprocals.  Points far off the view take the long way.
; ---------------------------------------------------------------------
project_n:
        ld hl,(vz_)
        ld bc,(vx_)
        ld de,(vy_)
        ld a,h
        or a
        jr z,.small
.down:  sra b
        rr c
        sra d
        rr e
        srl h
        rr l
        ld a,h
        or a
        jr nz,.down
        jr .norm
.small: ld a,b                          ; (room to shift left by three)
        add a,16
        cp 32
        jp nc,.long
        ld a,d
        add a,16
        cp 32
        jp nc,.long
        ld a,l
        or a
        jp m,.norm
.up:    sla c
        rl b
        sla e
        rl d
        sla l
        jp p,.up
.norm:  ld a,b                          ; |x|, |y| < 256?
        or a
        jr z,.xpos
        inc a
        jp nz,.long
        sub c                           ; (A was 0)
        jp z,.long
        ld c,a
.xpos:  ld a,d
        or a
        jr z,.ypos
        inc a
        jp nz,.long
        sub e
        jp z,.long
        ld e,a
.ypos:  push de
        ld h,high RECIPY
        ld a,(hl)
        ld h,high RECIPX
        ld d,(hl)
        ld (.ry+1),a
        call .mulu                      ; A = |x| * 51.2*512/z / 256
        inc a
        srl a
        ld e,a
        ld d,0
        ld hl,NCX
        bit 7,b
        jr nz,.left
        add hl,de
        ld c,d
        cp 128-NCX
        jr c,.x
        ld c,2
        jr .x
.left:  ld c,d
        or a
        sbc hl,de
        jr nc,.x
        inc c
.x:     ld (psx),hl
        pop de
        push bc
        ld b,d                          ; y's sign
        ld c,e
.ry:    ld d,0
        call .mulu                      ; A = |y| * 32*1024/z / 256
        add a,2
        jr nc,$+4
        ld a,255
        srl a
        srl a
        ld e,a
        ld d,0
        bit 7,b
        pop bc
        ld hl,NCY
        jr nz,.below
        cp NCY+1
        jr c,$+4
        set 2,c
        or a
        sbc hl,de
        ld (psy),hl
        ret
.below: cp 42-NCY+1
        jr c,$+4
        set 3,c
        add hl,de
        ld (psy),hl
        ret

; A = C * D / 256, unsigned (quarter squares).  Keeps B.
.mulu:  push bc
        ld a,c
        sub d
        jr nc,$+4
        neg
        ld l,a
        ld h,high QSQLO+1               ; (C - D) squared / 4
        ld a,c
        ld c,(hl)
        inc h
        inc h
        ld b,(hl)
        add a,d                         ; (C + D) squared / 4: 256 and up
        ld l,a                          ; has a table of its own
        jr c,.hi
        ld h,high QSQLO+1
        ld a,(hl)
        inc h
        inc h
        jr .sub
.hi:    ld h,high USQ
        ld a,(hl)
        inc h
.sub:   sub c
        ld a,(hl)
        sbc a,b
        pop bc
        ret

.long:  ld a,(lazy)                     ; (dust: only whether it shows)
        ld c,a
        or a
        ret nz
        ld hl,(vx_)
        ld (tx),hl
        ld hl,(vy_)
        ld (ty),hl
        call project.scale
        call .x51
        ld de,NCX
        add hl,de
        ld (psx),hl
        ld hl,(ty)
        call project.q
        ex de,hl
        ld hl,NCY
        or a
        sbc hl,de
        ld (psy),hl
        ld hl,127                       ; the view, for outcode
        ld (cl_x1),hl
        ld hl,42*256+0
        ld (cl_y0),hl
        ld hl,(psx)
        ld de,(psy)
        jp outcode
.x51:   ld hl,(tx)                      ; x * 51 / z
        ld a,h
        push af
        call abs_hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,de                       ; 3
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de                       ; 51
        jp project.div                  ; (pops the sign)

; ---------------------------------------------------------------------
; obj_edges: draw the edges whose faces are towards us
; (ed0) -> edge list, (ef0) -> per-edge faces, (ne) edges
; ---------------------------------------------------------------------
obj_edges:
        ld iy,(ed0)
        ld hl,(ef0)
        ld a,(pixel_ink+1)
        ld (part_inks),a
        ld a,(ne)
        ld b,a
.e:     ld a,(hl)
        inc hl
        ld c,(hl)
        inc hl
        push hl
        cp 0FFh
        jr z,.draw
        call fvis
        jr nz,.draw
        ld a,c
        cp 0FFh
        jr z,.skip
        call fvis
        jr z,.skip
.draw:  push bc
        ld a,(iy+0)                     ; the part's colour
        rlca
        rlca
        and 3
        jr nz,.part
        ld a,(seams)                    ; plain: not on a small filled ship
        or a
        jp z,.gone
        xor a
.part:  ld e,a                          ; (nor any trim on a tiny one)
        ld a,(small)
        or a
        ld a,e
        jr z,$+3
        xor a
        add a,low part_inks
        ld l,a
        ld h,high part_inks
        ld a,(hl)
        ld (pixel_ink+1),a
        ld h,high VOUT                  ; both ends in the view?
        ld a,(iy+0)
        and 63
        ld e,a
        add a,low VOUT
        ld l,a
        ld c,(hl)
        ld a,(iy+1)
        add a,low VOUT
        ld l,a
        ld a,(hl)
        or c
        jr nz,.clip
        ld h,high TSX
        ld l,e
        ld b,(hl)
        set 6,l
        ld c,(hl)
        ld l,(iy+1)
        ld d,(hl)
        set 6,l
        ld e,(hl)
        call nline
.gone:  pop bc
.skip:  pop hl
        inc iy
        inc iy
        djnz .e
        ld a,(part_inks)
        ld (pixel_ink+1),a
        jp poll
.clip:  ld b,a
        ld a,(hl)
        and c
        jr nz,.gone                     ; both off one side, or both behind
        ld a,e
        ld (ea),a
        ld a,(iy+1)
        ld (eb),a
        push iy
        ld a,b
        rla
        call draw_edge                  ; (C: one end is behind us)
        pop iy
        call poll
        jr .gone

; ---------------------------------------------------------------------
; draw_edge: vertices (ea), (eb) (byte offsets into the T* tables) where
; one leaves the view, or (C set) lies behind the near plane
; ---------------------------------------------------------------------
draw_edge:
        jr c,.clip
        ld a,(ea)
        call .end0
        ld a,(eb)
        ld hl,TSX
        call getw
        ld (lx1),hl
        ld a,(eb)
        ld hl,TSY
        call getw
        ld (ly1),hl
        jp line16n
.end0:  push af
        ld hl,TSX
        call getw
        ld (lx0),hl
        pop af
        ld hl,TSY
        call getw
        ld (ly0),hl
        ret
.clip:  ld a,(ea)                       ; make ea the visible end
        ld hl,VOUT
        add a,l
        ld l,a
        bit 7,(hl)
        jr z,.ok
        ld a,(ea)
        ld b,a
        ld a,(eb)
        ld (ea),a
        ld a,b
        ld (eb),a
.ok:    ld a,(ea)                       ; md_c = zB - zA, DE = NEAR - zA
        ld hl,TVZ
        call getw
        push hl
        ld a,(eb)
        ld hl,TVZ
        call getw
        pop de
        or a
        sbc hl,de
        ld (md_c),hl
        ld hl,NEAR
        or a
        sbc hl,de
        ld (num_),hl
        ld hl,TVX
        call .interp
        ld (vx_),hl
        ld hl,TVY
        call .interp
        ld (vy_),hl
        ld hl,NEAR
        ld (vz_),hl
        call project_n
        ld a,(ea)
        call .end0
        ld hl,(psx)
        ld (lx1),hl
        ld hl,(psy)
        ld (ly1),hl
        jp line16n
; HL = table: returns A + (B - A) * num / md_c
.interp:
        push hl
        ld a,(ea)
        call getw
        ex (sp),hl                      ; (sp) = vA, HL = table
        ld a,(eb)
        call getw
        pop de
        push de
        or a
        sbc hl,de
        ld b,h
        ld c,l
        ld de,(num_)
        call muldiv
        pop de
        add hl,de
        ret

; word tables: HL = table, A = byte offset
getw:
        add a,l
        ld l,a
        ld a,(hl)
        inc l
        ld h,(hl)
        ld l,a
        ret
