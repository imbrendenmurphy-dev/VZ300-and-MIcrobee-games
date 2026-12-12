; =====================================================================
;  render.asm - the scrolling 16 x 11 tile view, the status line and
;  messages
;
;  A tile is 8 x 5 pixels.  CUR[element] is this frame's look index;
;  LKTAB holds, for each look, its ten bytes on ten pages, and PSH (in
;  the second DOS bank) the same look shifted 1-3 pixels.
;
;  The view scrolls by single pixels both ways.  Four canvases in the
;  second upper bank each hold the region's width and 12 tile rows (a
;  ring), canvas s shifted s pixels; the blit reads a window out of
;  canvas cam_px & 3 (blit_layout).  A shadow per canvas keeps the look
;  in each of its tiles, so only tiles whose look changed are drawn: the
;  shown canvas every frame (diff), the others a few rows a frame
;  (bg_diff), and rows as they enter the ring (ring_move).
;
;  Moves the physics made this tick (rec_move) glide over its 3 frames:
;  mv_hide blanks each mover's new cell before the diff, mv_show puts it
;  back after, and mv_draw overlays it part-way along its way.
;
;  render runs straight after a field-sync edge and keeps calling poll,
;  so the music and the field count go on while it draws.
; =====================================================================

; ---------------------------------------------------------------------
; build_cur: CUR = ANIM row for this phase, then the themed elements, the
; player and the gate
; ---------------------------------------------------------------------
build_cur:
        ld a,(anim)
        and 7
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl                   ; phase * 64
        ld de,ANIM
        add hl,de
        ld de,CUR
        ld bc,64
        ldir
        ; themed elements
        ld a,(theme)
        add a,a
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,THEMELK
        add hl,de
        ld de,THEMED_E
        ld b,NTHEMED
.th:    ld a,(de)
        inc de
        push de
        ld e,a
        ld d,high CUR
        ld a,(hl)
        inc hl
        ld (de),a
        pop de
        djnz .th
        ; player
        ld a,(pl_dead)
        or a
        ld a,LK_PLDEAD
        jr nz,.pl
        ld a,(pl_moved)
        or a
        ld a,LK_PLIDLE
        jr z,.pl
        ld a,(pl_face)
        or a
        ld a,LK_PLLEFT
        jr z,.pl
        ld a,(pl_face)
        cp 2
        ld a,LK_PLRIGHT
        jr z,.pl
        ld a,LK_PLUP
.pl:    ld e,E_PLAYER
        call .extra
        ld a,(done_flag)
        or a
        ld a,LK_GATESHUT
        jr z,.g
        ld a,LK_GATEOPEN
.g:     ld e,E_GATE
; CUR[E] = ANIMX[A + phase]
.extra: ld b,a
        ld a,(anim)
        and 7
        add a,b
        ld l,a
        ld h,0
        ld bc,ANIMX
        add hl,bc
        ld a,(hl)
        ld d,high CUR
        ld (de),a
        ret

; ---------------------------------------------------------------------
; the camera.  The view scrolls a pixel at a time both ways.  The four
; canvases (main.asm) hold the region's full width, a pixel further left
; in their bytes each, and 12 tile rows of it as a ring; the blit shows
; the 32 x 55 window at (cam_px, cam_py) from canvas cam_px & 3.  Each
; canvas keeps its own SHADOWS (the look drawn in each tile), so it is
; brought up to date only when it is shown.  The player and whatever
; moved this tick glide from tile to tile over the tick's three frames
; and are drawn over the canvas where they have got to.
; ---------------------------------------------------------------------
; camera: jump straight to the player (new region, reset, transport)
camera:
        call cam_target
        ld a,(tg_fx)
        ld (ip_fx),a
        ld a,(tg_fy)
        ld (ip_fy),a
        ld a,3
        ld (ip_k),a
        jp view_calc

; camera_tick: after a tick - a step to a neighbouring tile is a glide
camera_tick:
        ld a,(tg_fx)
        ld c,a
        ld a,(tg_fy)
        ld b,a
        push bc
        call cam_target
        pop bc
        ld a,(tg_fy)
        cp b
        jr nz,.v
        ld a,(tg_fx)
        sub c
        cp 8
        jr z,.glide
        cp -8
        jr z,.glide
        jr camera
.v:     ld a,(tg_fx)
        cp c
        jr nz,camera
        ld a,(tg_fy)
        sub b
        cp TILEH
        jr z,.glide
        cp -TILEH
        jr nz,camera
.glide: ld a,c
        ld (ip_fx),a
        ld a,b
        ld (ip_fy),a
        xor a
        ld (ip_k),a
        ret

; tg_fx, tg_fy = the player's tile in pixels
cam_target:
        ld de,(pl_pos)
        ld a,e
        and 1Fh
        add a,a
        add a,a
        add a,a
        ld (tg_fx),a
        ld a,e
        rlca
        rlca
        rlca
        and 7
        ld b,a
        ld a,d
        add a,a
        add a,a
        add a,a
        or b                        ; tile row
        ld b,a
        add a,a
        add a,a
        add a,b
        ld (tg_fy),a
        ret

; once a frame: one more step of the glides, then the view
view_update:
        ld a,(shake)                ; a jolt: a row down, a row up ...
        or a
        jr z,.ns
        dec a
        ld (shake),a
        jr z,.so                    ; ... and back to rest
        and 1
        jr nz,.so
        dec a
.so:    ld (lay_sh),a
        ld a,0FEh                   ; (the blit's window has moved)
        ld (lay_ox),a
.ns:    ld a,(mv_k)
        cp 3
        jr nc,.m
        inc a
        ld (mv_k),a
.m:     ld a,(ip_k)
        cp 3
        jr nc,view_calc
        inc a
        ld (ip_k),a
; the player's place this frame, the view around it, cam_ptr, and the
; blit's window
view_calc:
        ld a,(ip_k)
        ld c,a
        ld hl,GLIDE_X
        ld a,(tg_fx)
        ld b,a
        ld a,(ip_fx)
        call glide
        ld (pl_fx),a
        ld hl,GLIDE_Y
        ld a,(tg_fy)
        ld b,a
        ld a,(ip_fy)
        call glide
        ld (pl_fy),a
        ld a,(pl_fx)
        sub 64                      ; the player at pixels 64-71
        jr nc,$+3
        xor a
        cp 8*(RW-VIEWW)+1
        jr c,$+4
        ld a,8*(RW-VIEWW)
        ld (cam_px),a
        ld b,a
        and 3
        ld (view_s),a
        ld a,b
        rrca
        rrca
        rrca
        and 1Fh
        ld (cam_x),a
        ld a,(pl_fy)
        sub TILEH*(VIEWH/2)-2
        jr nc,$+3
        xor a
        cp TILEH*(RH-VIEWH)+1
        jr c,$+4
        ld a,TILEH*(RH-VIEWH)
        ld (cam_py),a
        call div5
        ld (cam_y),a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(cam_x)
        ld e,a
        ld d,0
        add hl,de
        ld de,(rbase)
        add hl,de
        ld (cam_ptr),hl
        ; the blit's window, if the view is showing and it moved
        ld a,(lay_ox)
        cp 0FFh
        ret z
        or a
        jr nz,.lay
        ld a,(lay_px)
        ld b,a
        ld a,(cam_px)
        cp b
        jr nz,.lay
        ld a,(lay_py)
        ld b,a
        ld a,(cam_py)
        cp b
        ret z
.lay:   xor a
        ld (lay_ox),a
        ld a,(cam_px)
        ld (lay_px),a
        ld a,(cam_py)
        ld (lay_py),a
        ld a,(view_s)
        call cv_base
        ld a,(cam_px)
        rrca
        rrca
        and 3Fh
        inc a
        ld e,a
        ld d,0
        add hl,de
        ld (lay_w2),hl              ; ring row 0, where the rows wrap to
        ld hl,lay_sh
        ld a,(cam_py)
        add a,(hl)
        cp -1
        jr nz,$+4
        ld a,CANVH-1
        cp CANVH
        jr c,$+4
        sub CANVH
        ld b,a
        ld a,CANVH
        sub b
        ld (lay_wrap),a             ; rows before they do
        ld a,b
        call mul65
        ld de,(lay_w2)
        add hl,de
        ld de,CANVW
        call blit_layout
        ld a,(lay_sh)               ; shaking: the row that came in from
        or a                        ; outside the view shows its neighbour
        ret z
        ld hl,BLITCODE+26*2*VIEWTOP+1
        ld de,BLITCODE+26*2*(VIEWTOP+1)+1
        jp m,.edge
        ld hl,BLITCODE+26*2*63+1
        ld de,BLITCODE+26*2*62+1
.edge:  ld a,(de)
        ld (hl),a
        add a,16                    ; (both halves of a row)
        ld c,a
        inc hl
        inc de
        ld a,(de)
        ld (hl),a
        adc a,0                     ; (carry still from the add)
        ld de,25
        add hl,de
        ld (hl),c
        inc hl
        ld (hl),a
        ret

; A = from, B = to (a step apart or equal), C = frames into the glide,
; HL = how far by then -> A = where
glide:
        cp b
        ret z
        push af
        ld a,l
        add a,c
        ld l,a
        jr nc,$+3
        inc h
        pop af
        jr c,.up
        sub (hl)
        ret
.up:    add a,(hl)
        ret

GLIDE_X:        db 0,3,5,8          ; pixels after 1, 2, 3 frames of 8
GLIDE_Y:        db 0,2,3,5          ; rows after 1, 2, 3 frames of 5

; HL = canvas A's address, keeps BC, DE
cv_base:
        add a,a
        add a,low CVBASE
        ld l,a
        ld a,high CVBASE
        adc a,0
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
BGTAB:  db 1,3, 0,3, 0,1, 0,1        ; the background canvases for each shown
CVBASE: dw CANV, CANV+CSIZE, CANV+2*CSIZE, CANV+3*CSIZE

; HL = A * 65, keeps BC, DE
mul65:
        push de
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        pop de
        ret

; HL = the shadow of region row D (any), column E in canvas A's SHADOWS.
; Keeps BC, DE.
sh_cell:
        push bc
        ld c,a
        add a,a
        add a,c
        add a,a
        add a,a
        ld b,a                      ; canvas * 12 (384 = 12 rows of 32)
        ld a,d
        cp 12
        jr c,$+4
        sub 12
        add a,b
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,l
        or e
        ld l,a
        ld bc,SHADOWS
        add hl,bc
        pop bc
        ret

; DE = the canvas address of region row D, column E in canvas A.  Keeps
; BC, HL.
cv_cell:
        push hl
        push bc
        ld c,a
        call cv_base
        ld a,e
        add a,a
        ld b,a
        ld a,c
        or a
        ld a,b
        jr nz,$+3
        inc a                       ; canvas 0: a byte in
        ld c,a
        ld b,0
        add hl,bc
        ld a,d
        cp 12
        jr c,$+4
        sub 12
        add a,a
        ld c,a
        ex de,hl
        ld hl,CRING
        add hl,bc
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        add hl,de
        ex de,hl
        pop bc
        pop hl
        ret
CRING:
        dw 0*TILEH*CANVW, 1*TILEH*CANVW, 2*TILEH*CANVW, 3*TILEH*CANVW
        dw 4*TILEH*CANVW, 5*TILEH*CANVW, 6*TILEH*CANVW, 7*TILEH*CANVW
        dw 8*TILEH*CANVW, 9*TILEH*CANVW, 10*TILEH*CANVW, 11*TILEH*CANVW

; the play view on: every canvas forgotten, the blit pointed at the view
view_on:
        ld a,0FEh                   ; (forces the layout)
        ld (lay_ox),a
        ld a,3
        ld (mv_k),a
        ld hl,MOVES
        ld (mv_ptr),hl
        ld hl,shake                 ; nothing shaking, crumbling or falling
        ld b,digs_end-shake
.z:     ld (hl),0
        inc hl
        djnz .z
        call shadow_reset
        call view_calc
        ld a,(cam_y)
        ld (ring_top),a
        ld a,(view_s)
        jp cv_fill

shadow_reset:
        ld hl,SHADOWS
        ld de,SHADOWS+1
        ld bc,4*12*32-1
        ld (hl),0FFh
        ldir
        ret

; ---------------------------------------------------------------------
; render: bring the canvas being shown up to date, then draw what is
; gliding over it
; ---------------------------------------------------------------------
render:
        call build_cur
        ld a,(CUR+E_PLAYER)         ; the player is drawn on his own: his
        ld (pl_look),a              ; tile shows space
        ld a,(CUR+E_SPACE)
        ld (CUR+E_PLAYER),a
        call ring_move
        call mv_hide
        call dig_hide
        call diff
        call dig_show
        call mv_show
        ld a,(frame_ctr)            ; (not before a tick: its frame is the
        cp TICKF-1                  ; busiest)
        call nz,bg_diff
        call mv_draw
        ; the player
        ld hl,(pl_addr)
        ld a,(hl)
        and 3Fh
        cp E_PLAYER
        ret nz
        ld a,(pl_fx)
        ld b,a
        ld a,(pl_fy)
        ld c,a
        ld a,(pl_look)
        jp ovl_draw

; the rings: when the view's top tile row changes, the tile rows that
; come into it take the ring places of those that left - forget what
; every canvas has drawn there
ring_move:
        ld a,(ring_top)
        ld c,a
        ld a,(cam_y)
        cp c
        ret z
        ld (ring_top),a
        ld e,a
        ld b,12
.r:     ld a,e
        sub c
        cp 12
        jr c,.k                     ; in the old rows too
        ld d,e
        push de
        ld e,0
        xor a
        call sh_cell
        pop de
        push bc
        ld c,4
.c:     push hl
        ld b,32
.f:     ld (hl),0FFh
        inc hl
        djnz .f
        pop hl
        ld a,l
        add a,low 384
        ld l,a
        ld a,h
        adc a,high 384
        ld h,a
        dec c
        jr nz,.c
        pop bc
.k:     inc e
        djnz .r
        ret

; diff: every tile of the view whose look is not the one its shadow says
; the canvas shown has is drawn there
diff:
        ld a,(view_s)
        ld (d_s),a
        ld a,(cam_y)
        ld (d_row),a
        ld b,a
        ld a,RH
        sub b
        cp VIEWH+2
        jr c,$+4
        ld a,VIEWH+1
        ld ixh,a                    ; rows: 12, or fewer at the bottom
        ld hl,(cam_ptr)
        jr diff_rows

; bg_diff: the same for BGROWS rows of one of the canvases not shown that
; a moving view uses, so that it is ready (at most a row or so behind)
; when the view moves - each frame the next rows, then the other canvas
BGROWS          equ 3
bg_diff:
        ld a,(view_s)
        add a,a
        ld hl,bg_i
        add a,(hl)
        ld e,a
        ld d,0
        ld hl,BGTAB
        add hl,de
        ld a,(hl)
        ld (d_s),a
        ld a,(bg_row)
        ld c,a
        add a,BGROWS
        cp VIEWH+1
        jr c,.n
        ld a,(bg_i)
        xor 1
        ld (bg_i),a
        xor a
.n:     ld (bg_row),a
        ld a,(cam_y)
        add a,c
        ld (d_row),a
        ld b,a
        ld a,RH
        sub b
        ret c
        ret z
        cp BGROWS
        jr c,$+4
        ld a,BGROWS
        ld ixh,a
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,(cam_ptr)
        add hl,de
diff_rows:
        ld (d_map),hl
        ld a,(cam_x)
        ld b,a
        ld a,RW
        sub b
        cp VIEWW+2
        jr c,$+4
        ld a,VIEWW+1
        ld (d_nc),a                 ; columns: 17, or fewer at the right edge
        ld b,a                      ; the compare, unrolled: go in past
        ld a,VIEWW+1                ; the columns there are not
        sub b
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        add hl,de
        add hl,de                   ; * 11 bytes
        ld de,.unr
        add hl,de
        ld (.jp+1),hl
        ld a,(d_s)
        call cv_setup
.row:   ld a,(d_row)
        ld d,a
        ld e,0
        ld a,(d_s)
        call cv_cell
        ld (d_cv),de                ; the row's column 0 on the canvas
        ld a,(d_row)
        ld d,a
        ld a,(cam_x)
        ld e,a
        ld a,(d_s)
        call sh_cell                ; HL = the shadow
        ld de,(d_map)
        ld b,high CUR
.jp:    jp 0
.unr:   REPT VIEWW+1
        ld a,(de)                   ; (rows are 32-aligned, in the map
        and 3Fh                     ; and the shadows)
        ld c,a
        ld a,(bc)                   ; look index
        cp (hl)
        call nz,.chg
        inc e
        inc l
        ENDR
.unr_end:
        ASSERT .unr_end-.unr == 11*(VIEWW+1)
        ld hl,(d_map)
        ld de,RW
        add hl,de
        ld (d_map),hl
        ld hl,d_row
        inc (hl)
        call poll
        dec ixh
        jp nz,.row
        ret
.chg:   ld (hl),a                   ; shadow
        push bc
        push de
        push hl
        ld c,a
        ld a,l
        and 1Fh                     ; the column
        add a,a
        ld hl,(d_cv)
        add a,l
        ld e,a
        ld a,h
        adc a,0
        ld d,a
        ld a,c
        call cv_tile
        call poll                   ; (a field edge must not go by unseen)
        pop hl
        pop de
        pop bc
        ret

; ---------------------------------------------------------------------
; this tick's moves.  The physics notes each thing that moved (rec_move):
; the cell it moved to and the way.  While it glides, its cell shows
; space to diff, and it is drawn on top where it has got to.
; ---------------------------------------------------------------------
; rec_move: HL = the cell something moved to, A = the way (0 left, 1 up,
; 2 right, 3 down).  Keeps BC, DE, HL.
rec_move:
        push de
        ex de,hl
        ld hl,(mv_ptr)
        ld (hl),e
        inc l
        ld (hl),d
        inc l
        ld (hl),a
        inc l
        inc l
        ld a,l
        cp low MOVES_END
        jr z,$+5
        ld (mv_ptr),hl
        ex de,hl
        pop de
        ret

; each mover's cell to space for diff, keeping what was there
mv_hide:
        ld a,(mv_k)
        cp 3
        ret nc
        ld hl,MOVES
.l:     ld a,(mv_ptr)
        cp l
        ret z
        ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        inc l
        ld a,(de)
        ld (hl),a
        inc l
        xor a
        ld (de),a
        jr .l

; ... and back
mv_show:
        ld a,(mv_k)
        cp 3
        ret nc
        ld hl,MOVES
.l:     ld a,(mv_ptr)
        cp l
        ret z
        ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        inc l
        ld a,(hl)
        or a                        ; (two moves into one cell: the second
        jr z,$+3                    ; saved the space the first left)
        ld (de),a
        inc l
        jr .l

; earth just dug at cell DE: it crumbles.  Keeps BC, DE, HL.
dig_start:
        push hl
        ld a,(dig_n)
        inc a
        and NDIG-1
        ld (dig_n),a
        add a,a
        add a,a
        add a,low DIGS
        ld l,a
        ld h,high DIGS
        ld (hl),e
        inc l
        ld (hl),d
        inc l
        ld (hl),0
        pop hl
        ret

; for diff, the cells dug in the last 4 ticks hold one of the crumbling
; looks (unless something has moved in) ...
dig_hide:
        ld hl,DIGS
        ld b,NDIG
.l:     ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        ld a,d
        or a
        jr z,.n
        ld a,(de)
        and 3Fh
        jr z,.ok
        cp E_PLAYER
        jr nz,.off
.ok:    ld a,(hl)                   ; three frames a look
        inc (hl)
        ld c,E_CRUMB-1
.d:     inc c
        sub 3
        jr nc,.d
        ld a,c
        cp E_CRUMB+4
        jr nc,.off
        inc l
        ld a,(de)
        ld (hl),a
        dec l
        ld a,c
        ld (de),a
        jr .n
.off:   dec l
        ld (hl),0
        inc l
.n:     inc l
        inc l
        djnz .l
        ret

; ... and back
dig_show:
        ld hl,DIGS
        ld b,NDIG
.l:     ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        inc l
        ld a,d
        or a
        jr z,.n
        ld a,(hl)
        ld (de),a
.n:     inc l
        djnz .l
        ret

; draw each mover where its glide has got to
mv_draw:
        ld a,(mv_k)
        cp 3
        ret nc
        ld hl,MOVES
.l:     ld a,(mv_ptr)
        cp l
        ret z
        push hl
        ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        ld a,(hl)
        ld (mv_way),a
        inc l
        ld a,(hl)                   ; what moved
        and 3Fh
        jr z,.nx
        cp E_PLAYER
        jr z,.nx
        ld l,a
        ld h,high CUR
        ld a,(hl)
        ld (mv_look),a
        ld hl,(rbase)
        ex de,hl
        or a
        sbc hl,de                   ; the cell within the region
        ld a,l
        and 1Fh
        add a,a
        add a,a
        add a,a
        ld b,a                      ; its x
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        ld c,a
        add a,a
        add a,a
        add a,c
        ld c,a                      ; its y
        ld a,(mv_way)
        rra
        ld hl,GREM_X
        jr nc,$+5
        ld hl,GREM_Y
        ld a,(mv_k)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld d,(hl)                   ; how far it still has to go
        ld a,(mv_way)
        or a
        jr z,.left
        dec a
        jr z,.up
        dec a
        jr z,.right
        ld a,c
        sub d
        ld c,a
        jr .draw
.up:    ld a,c
        add a,d
        ld c,a
        jr .draw
.right: ld a,b
        sub d
        ld b,a
        jr .draw
.left:  ld a,b
        add a,d
        ld b,a
.draw:  ld a,(mv_look)
        call ovl_draw
.nx:    pop hl
        ld a,l
        add a,4
        ld l,a
        jr .l

GREM_X: db 8,5,3,0                  ; pixels still to go after 0-3 frames
GREM_Y: db 5,3,2,0

; ovl_draw: look A with its top-left at region pixel (B, C), drawn into
; the canvas shown (what is outside the view is left out), and the
; tiles it covers forgotten in that canvas's shadow
ovl_draw:
        ld (ov_look),a
        ld a,b
        ld (ov_x),a
        ld a,(cam_x)                ; across: is any of it in the view?
        add a,a
        add a,a
        add a,a
        ld e,a                      ; the view's first tile, in pixels
        ld a,b
        add a,7
        cp e
        ret c
        ld a,b
        sub e
        jr c,.inx
        cp 8*(VIEWW+1)
        ret nc
.inx:   ld a,(cam_y)                ; down: the rows inside the ring
        ld d,a
        add a,a
        add a,a
        add a,d
        ld d,a                      ; its first row
        ld a,c
        cp d
        jr nc,$+3
        ld a,d
        ld (ov_y0),a
        sub c
        cp TILEH
        ret nc                      ; all above it
        ld (ov_r0),a                ; the first look row drawn
        ld a,d
        add a,CANVH
        ld e,a                      ; the row after the ring
        ld a,c
        add a,TILEH
        cp e
        jr c,$+3
        ld a,e
        ld hl,ov_y0
        sub (hl)
        ret c
        ret z
        ld (ov_n),a
        ; the canvas address and shift
        ld a,(view_s)
        call cv_setup
        ld a,(view_s)
        ld e,a
        ld a,b
        add a,4
        sub e                       ; x + 4 - s
        ld b,a
        and 3
        call cv_setk
        ld a,b
        rrca
        rrca
        and 3Fh
        ld b,a                      ; the byte
        ld a,(ov_y0)
        cp CANVH
        jr c,$+4
        sub CANVH                   ; the ring row
        ld d,a
        ld a,CANVH
        sub d
        ld (cv_wrap),a              ; rows before the ring wraps
        ld a,d
        call mul65
        ld e,b
        ld d,0
        add hl,de
        ex de,hl
        ld a,(view_s)
        call cv_base
        add hl,de
        ex de,hl
        ld a,(ov_r0)
        ld c,a
        ld a,(ov_n)
        ld b,a
        ld a,(cv_wrap)
        cp b
        jr c,.slow                  ; it wraps round the ring
        ld a,b
        cp TILEH
        jr nz,.slow                 ; only part of it
        ld a,(ov_look)
        call cv_tile
        jr .done
.slow:  ld a,(ov_look)
        call cv_draw
.done:  call poll
        ; forget the tiles under it: the columns of its first and last
        ; pixel, in the rows of the first and last pixel row drawn
        ld a,(ov_x)
        rrca
        rrca
        rrca
        and 1Fh
        ld e,a
        ld a,(ov_x)
        add a,7
        rrca
        rrca
        rrca
        and 1Fh
        ld c,a
        ld a,(ov_y0)
        call div5
        ld d,a
        call .row
        ld a,(ov_y0)
        ld hl,ov_n
        add a,(hl)
        dec a
        call div5
        ld d,a
.row:   ld a,(view_s)
        call sh_cell
        ld (hl),0FFh
        ld a,c
        sub e
        ret z
        inc hl
        ld (hl),0FFh
        ret

; A = A / 5 (A < 128)
div5:
        push bc
        ld b,-1
.l:     inc b
        sub 5
        jr nc,.l
        ld a,b
        pop bc
        ret

; draw look A with its top-left byte at DE on the flat screen
draw_tile:
        ld l,a
        ld h,high LKTAB
        ld bc,32-1
        REPT 4
        ld a,(hl)
        ld (de),a
        inc h
        inc e
        ld a,(hl)
        ld (de),a
        inc h
        ex de,hl
        add hl,bc
        ex de,hl
        ENDR
        ld a,(hl)
        ld (de),a
        inc h
        inc de
        ld a,(hl)
        ld (de),a
        ret

; ---------------------------------------------------------------------
; dissolves: cover the view tile by tile in a random-looking order, or
; reveal it.  Each batch is drawn straight after a field-sync edge.
; ---------------------------------------------------------------------
cover_view:
        ld a,(view_s)
        call cv_setup
        ld hl,1
        ld (lfsr),hl
        ld b,16
.f:     push bc
        call wait_field
        ld b,16
.s:     push bc
        call lfsr_tile
        jr c,.sk
        ld a,(view_s)
        call sh_cell
        ld (hl),0FFh                ; forces a redraw later
        ld a,(view_s)
        call cv_cell
        ld a,(CUR+E_COVER)
        call cv_tile
        call poll
.sk:    pop bc
        djnz .s
        pop bc
        djnz .f
        ret

; reveal the view tile by tile, into the three canvases a still or
; gliding view uses (shifts 0, 1 and 3)
reveal_view:
        call build_cur
        ld hl,1
        ld (lfsr),hl
        ld b,16
.f:     push bc
        call wait_field
        ld b,16
.s:     push bc
        call lfsr_tile
        jr c,.sk
        push de
        ld l,d                      ; HL = the map cell
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld d,0
        add hl,de
        ld de,(rbase)
        add hl,de
        ld a,(hl)
        and 3Fh
        ld l,a
        ld h,high CUR
        ld c,(hl)                   ; the look
        pop de
        xor a
        call .one
        ld a,1
        call .one
        ld a,3
        call .one
.sk:    pop bc
        djnz .s
        ld hl,anim
        inc (hl)
        pop bc
        djnz .f
        ret
.one:   push de
        push af
        call sh_cell
        ld (hl),c
        pop af
        push af
        call cv_setup
        pop af
        call cv_cell
        push bc
        ld a,c
        call cv_tile
        call poll
        pop bc
        pop de
        ret

; the 8-bit LFSR over 1..255 picks a tile of the view: 0-191 are columns
; 0-15 of rows 0-11, 192-203 column 16.  D = its region row, E = column,
; or carry to skip (none there: below or right of the region).
lfsr_tile:
        ld a,(lfsr)
        srl a
        jr nc,.n
        xor 0B8h
.n:     ld (lfsr),a
        dec a
        cp 192
        jr nc,.c16
        ld e,a
        and 0Fh
        ld d,a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        ld e,d
        ld d,a
        jr .at
.c16:   cp 12+192
        ccf
        ret c
        sub 192
        ld d,a
        ld e,VIEWW
.at:    ld a,(cam_y)
        add a,d
        ld d,a
        cp RH
        ccf
        ret c
        ld a,(cam_x)
        add a,e
        ld e,a
        cp RW
        ccf
        ret

; ---------------------------------------------------------------------
; the status line: gems left, pieces found, monsters left, region name -
; or a message for a few seconds
; ---------------------------------------------------------------------
hud_draw:
        xor a
        ld (hud_dirty),a
        ld b,HUD_Y-1
        ld c,7
        ld a,F_BLUE
        call clear_rows
        ld b,0
        ld c,HUD_Y
        call vaddr
        ld a,(msg_time)
        or a
        jr nz,.msg
        ; gems left
        ld a,GREEN
        call ink
        ld a,1
        call putc
        inc de
        ld a,YELLOW
        call ink
        ld hl,(gems_left)
        call print_dec3w
        inc de
        ; pieces found / total
        ld a,YELLOW
        call ink
        ld a,2
        call putc
        inc de
        ld a,(trial)
        or a
        ld a,(pieces_left)
        jr z,.all
        call print_dec2             ; a time trial: how many are left
        inc de
        inc de
        inc de
        jr .mons
.all:   ld b,a
        ld a,TOTAL_PIECES
        sub b
        call print_dec2
        ld a,'/'
        call putc
        inc de
        ld a,TOTAL_PIECES
        call print_dec2
.mons:  inc de
        ; monsters left
        ld a,RED
        call ink
        ld a,3
        call putc
        inc de
        ld a,YELLOW
        call ink
        ld a,(mons_left)
        call print_dec2
        inc de
        inc de
        ; the region's name, or a time trial's clock
        ld a,(trial)
        or a
        jp nz,trial_clock
        ld a,(region)
        call region_hdr
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,GREEN
        call ink
        jp print
.msg:   ld hl,(msg_ptr)
        ld c,HUD_Y
        ld a,YELLOW
        jp print_centre

; the HUD frame: blue band, red rule under it
hud_frame:
        ld b,0
        ld c,8
        ld a,F_BLUE
        call clear_rows
        ld b,8
        ld c,1
        ld a,F_RED
        jp clear_rows

; msg_set: HL = message for the status line (shown for about 3 seconds)
msg_set:
        ld (msg_ptr),hl
        ld a,75
        ld (msg_time),a
        ld a,1
        ld (hud_dirty),a
        ret

; count the message down once per frame
msg_tick:
        ld a,(msg_time)
        or a
        ret z
        dec a
        ld (msg_time),a
        ret nz
        ld a,1
        ld (hud_dirty),a
        ret
