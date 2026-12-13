; =====================================================================
;  room.asm - unpack a room record, draw its picture, set up its objects
; =====================================================================

lev_jungle: db 2, JUNGLE_FEET, TUNNEL_FEET, 0,   6, 45, 0

; tree patterns: trunk columns, $FF ends
trees_tab:  dw .t0,.t1,.t2,.t3
.t0:        db 3,11,19,27,$FF
.t1:        db 1,9,22,29,$FF
.t2:        db 5,15,25,$FF
.t3:        db 2,13,17,28,$FF

; ---------------------------------------------------------------------
; load_room: room_no -> everything set up, picture in BG and FB, the
; screen copy requested.  The hero is placed by the caller.
load_room:
            ld a,(room_no)          ; one long ring of jungle screens
            ld l,a
            ld h,0
            add hl,hl
            ld de,room_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ; b0: vine, decor seed, trees, carving
            ld a,(hl)
            inc hl
            ld c,a
            rrca
            ld b,a
            ld a,0
            ld (r_kind),a
            ld (r_nwall),a
            ld (r_nlad),a
            jr nc,.nv
            ld a,VINE_AX
.nv:        ld (r_vine),a
            ld a,b
            and 7
            ld (r_dseed),a
            ld a,b
            rrca
            rrca
            rrca
            ld b,a
            and 3
            ld (r_trees),a
            ld a,b
            rrca
            rrca
            and 1
            ld (r_nmur),a
            push hl
            ld hl,lev_jungle
            ld de,r_nlev
            ld bc,7
            ldir
            ld hl,FLOOR             ; every cell solid first
            ld b,96
.fs:        ld (hl),F_SOLID
            inc hl
            djnz .fs
            pop hl
            ; b1: floor shape, objects, decorations
            ld a,(hl)
            inc hl
            ld (lr_b1),a
            push hl
            and 7
            add a,a
            ld e,a
            ld d,0
            ld hl,shape_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld de,FLOOR
            ld c,32
.run:       ld a,(hl)               ; type<<5 | cells-1
            inc hl
            push hl
            ld b,a
            rlca
            rlca
            rlca
            and 7
            ld h,a
            ld a,b
            and 31
            inc a
            ld b,a
.put:       ld a,h
            ld (de),a
            inc de
            dec c
            djnz .put
            pop hl
            ld a,c
            or a
            jr nz,.run
            pop hl
            ; b2: ladder, tunnel walls
            ld a,(hl)
            inc hl
            ld b,a
            and 31
            jr z,.nolad
            ld (r_lad),a
            ld e,a
            ld d,HIGH(FLOOR)        ; (FLOOR is on a page)
            ld a,F_LADTOP
            ld (de),a
            inc e
            ld (de),a
            ld a,JUNGLE_FEET
            ld (r_lad+1),a
            ld a,TUNNEL_FEET
            ld (r_lad+2),a
            ld a,1
            ld (r_nlad),a
.nolad:     ld a,b
            rlca
            rlca
            rlca
            and 3
            jr z,.nowall
            ld (r_nwall),a
            ld b,a
            ld de,r_wall
.wl:        ld a,(hl)
            inc hl
            ld (de),a
            inc de
            ld a,1                  ; all in the tunnel
            ld (de),a
            inc de
            djnz .wl
.nowall:    ; objects
            push hl
            ld hl,objs
            ld de,objs+1
            ld bc,MAXOBJ*OBJSZ-1
            ld (hl),0
            ldir
            pop hl
            ld a,(lr_b1)
            rrca
            rrca
            rrca
            and 7
            jr z,.noobj
            ld b,a
            ld ix,objs
.ob:        push bc
            ld a,(hl)               ; type | level<<7
            inc hl
            ld b,a
            and $7F
            ld (ix+OB_TYPE),a
            ld a,b
            rlca
            and 1
            ld (ix+OB_LEV),a
            ld a,(hl)
            inc hl
            add a,16
            ld (ix+OB_X),a
            ld a,(hl)
            inc hl
            ld (ix+OB_PAR),a
            push hl
            call init_obj
            pop hl
            ld de,OBJSZ
            add ix,de
            pop bc
            djnz .ob
.noobj:     ; decorations: column | kind<<5
            ld a,(lr_b1)
            rlca
            rlca
            and 3
            ld (r_ndec),a
            jr z,.nodec
            ld b,a
            ld de,r_dec
.dc:        ld a,(hl)
            inc hl
            push hl
            ld c,a
            rlca
            rlca
            rlca
            and 7
            add a,a
            ld hl,dec_kinds
            add a,l
            ld l,a
            jr nc,.dn
            inc h
.dn:        ld a,(hl)
            ld (de),a               ; picture
            inc de
            ld a,c
            and 31
            ld (de),a               ; column
            inc de
            inc hl
            ld a,(hl)
            ld (de),a               ; row
            inc de
            pop hl
            djnz .dc
.nodec:     ; the carving
            ld a,(r_nmur)
            or a
            jr z,.nomur
            ld de,r_mur
            ld bc,3
            ldir
.nomur:
            ; draw it
            call draw_room          ; (the status line stays as it is)
            call bg_to_fb
            xor a
            ld (h_spset),a
            ld (v_ph),a
            ld (h_lock),a
            ld a,8
            ld (h_sfx),a
            ret
lr_b1:      db 0

; ---------------------------------------------------------------------
draw_room:
draw_jungle:
            call scene_get
            call draw_canopy
            call draw_scene
            ; trunks
            ld a,(r_trees)
            add a,a
            ld l,a
            ld h,0
            ld de,trees_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
.tr:        ld a,(hl)
            cp $FF
            jr z,.trd
            inc hl
            push hl
            ld b,a
            ld c,12
            ld a,2
            ld (blit_w),a
            ld a,TRUNK_H
            ld (blit_h),a
            ld hl,(sc_tr0)          ; the two kinds in turn
            ld de,(sc_tr1)
            ld (sc_tr0),de
            ld (sc_tr1),hl
            ex de,hl
            call blitm
            pop hl
            jr .tr
.trd:       ; undergrowth
            ld a,32
            ld (blit_w),a
            ld a,10
            ld de,bg_bushes
            ld c,28
            ld hl,sc_flags
            bit 1,(hl)
            jr z,.bu
            ld a,4                  ; only the low undergrowth
            ld de,bg_bushes+6*64
            ld c,34
.bu:        ld (blit_h),a
            ld b,0
            call blitm
            ; path and dirt
            ld hl,bg_ground
            ld de,BG+38*32
            ld bc,7*32
            ldir
            ld c,0
.gc:        push bc
            call draw_ground_cell
            pop bc
            inc c
            ld a,c
            cp 32
            jr nz,.gc
            ; the tunnel
            ld a,C_BLUE
            ld c,45
            ld b,19
            call fill_rows
            call draw_mural
            ld a,1
            call draw_slabs
            jp draw_fixtures

draw_fixtures:
            ; ladder style: 12 bytes each; the jungle always has wooden ones
            ld hl,bg_ladder
            ld a,(r_kind)
            or a
            jr z,.ls
            ld a,(r_trees)
            ld e,a
            add a,a
            add a,e
            add a,a
            add a,a
            ld e,a
            ld d,0
            add hl,de
.ls:        ld (lad_base),hl
            ; ladders
            ld a,(r_nlad)
            or a
            jr z,.nol
            ld b,a
            ld hl,r_lad
.lad:       push bc
            ld b,(hl)               ; column
            inc hl
            ld c,(hl)               ; ytop
            inc hl
            ld e,(hl)               ; ybot
            inc hl
            push hl
            ld a,c
            inc a
            cp JUNGLE_FEET+1
            jr nz,.l1
            ld a,(r_kind)
            or a
            ld a,JUNGLE_FEET+1
            jr nz,.l1
            ld a,45                 ; the hole is drawn with the path
.l1:        ld c,a
            ld a,c
            cp EXIT_UP+1
            jr nc,.l2
            ld c,TOPCLIP
.l2:        ld a,e
            cp 64
            jr c,.l3
            ld e,63
.l3:        ; rows c..e
            ld a,c
.mod3:      cp 3
            jr c,.m3
            sub 3
            jr .mod3
.m3:        ld (lad_ph),a
.lr:        push bc
            push de
            ld a,(lad_ph)
            add a,a
            add a,a                 ; *4 bytes a row (2 mask,data pairs)
            ld e,a
            ld d,0
            ld hl,(lad_base)
            add hl,de
            ex de,hl
            ld a,2
            ld (blit_w),a
            ld a,1
            ld (blit_h),a
            call blitm
            ld a,(lad_ph)
            inc a
            cp 3
            jr c,.lp
            xor a
.lp:        ld (lad_ph),a
            pop de
            pop bc
            ld a,c
            inc c
            cp e
            jr c,.lr
            pop hl
            pop bc
            djnz .lad
.nol:       ; walls
            ld a,(r_nwall)
            or a
            jr z,.now
            ld b,a
            ld hl,r_wall
.wa:        push bc
            ld b,(hl)               ; column
            inc hl
            ld a,(hl)               ; level
            inc hl
            push hl
            ld e,a
            ld d,0
            ld hl,r_ceil
            add hl,de
            ld c,(hl)               ; first row
            ld hl,r_feet
            add hl,de
            ld e,(hl)               ; last row
.wr:        push bc
            push de
            ld a,c
.mod6:      cp 6
            jr c,.m6
            sub 6
            jr .mod6
.m6:        add a,a
            ld e,a
            ld d,0
            ld hl,bg_wall
            add hl,de
            ex de,hl
            ld a,2
            ld (blit_w),a
            ld a,1
            ld (blit_h),a
            call blit
            pop de
            pop bc
            ld a,c
            inc c
            cp e
            jr c,.wr
            pop hl
            pop bc
            djnz .wa
.now:       ; decorations
            ld a,(r_ndec)
            or a
            ret z
            ld b,a
            ld hl,r_dec
.de:        push bc
            ld a,(hl)
            ld (dec_id),a
            inc hl
            ld b,(hl)
            inc hl
            ld c,(hl)
            inc hl
            push hl
            add a,a
            ld e,a
            ld d,0
            ld hl,decor_tab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,(dec_id)
            cp DEC_BIG
            ld a,1
            ld h,4
            jr c,.small
            ld a,2
            ld h,8
.small:     ld (blit_w),a
            ld a,h
            ld (blit_h),a
            call blitm
            pop hl
            pop bc
            djnz .de
            ret

; ---------------------------------------------------------------------
; draw_ground_cell: C = cell.  The jungle path rows 38-43 for that cell:
; the path itself, a pit (with banks) or a ladder hole.  Into BG.
draw_ground_cell:
            ld b,0
            ld hl,FLOOR
            add hl,bc
            ld a,(hl)
            or a
            jp z,.gap
            cp F_LADTOP
            jp z,.hole
            cp F_WATER
            jr c,.path
            cp F_LADTOP
            jr nc,.path
            ; a pit: which piece?
            ld d,a                  ; type
            ld e,6                  ; middle piece (variant 0)
            ld a,c
            and 1
            jr z,.v0
            ld e,12
.v0:        ld a,c
            or a
            jr z,.lb
            dec hl
            ld a,(hl)
            inc hl
            cp d
            jr z,.nl
.lb:        ld e,0
            jr .pk
.nl:        ld a,c
            cp 31
            jr z,.rb
            inc hl
            ld a,(hl)
            dec hl
            cp d
            jr z,.pk
.rb:        ld e,18
.pk:        ld a,d
            ld hl,pit_water
            cp F_WATER
            jr z,.pp
            ld hl,pit_tar
            cp F_TAR
            jr z,.pp
            ld hl,pit_swamp
.pp:        ld d,0
            add hl,de
            ex de,hl
            ld b,c
            ld c,38
            ld a,1
            ld (blit_w),a
            ld a,6
            ld (blit_h),a
            jp blit
.path:      ; copy the column from the path picture
            ld hl,bg_ground
            add hl,bc
            push hl
            ld b,c
            ld c,38
            call bg_addr
            pop de
            ld b,6
.pc:        ld a,(de)
            ld (hl),a
            push bc
            ld bc,32
            add hl,bc
            ex de,hl
            add hl,bc
            ex de,hl
            pop bc
            djnz .pc
            ret
.gap:       ld b,c                  ; a hole right through to the tunnel
            ld c,38
            call bg_addr
            ld de,32
            ld b,7
.gp:        ld (hl),C_BLUE
            add hl,de
            djnz .gp
            ret
.hole:      ; only the left cell of the pair draws (2 wide)
            ld a,c
            or a
            jr z,.hl
            dec hl
            ld a,(hl)
            cp F_LADTOP
            ret z
.hl:        ld b,c
            ld c,38
            ld a,2
            ld (blit_w),a
            ld a,7
            ld (blit_h),a
            ld de,bg_hole
            jp blit

; ---------------------------------------------------------------------
; draw_slabs: A = level.  Rock slabs (2 rows) under that level's feet row.
draw_slabs:
            ld c,0
            ld b,32
; draw_slab_range: A = level, C = first cell, B = cells
draw_slab_range:
            ld (ds_lev),a
            ld a,c
            add a,b
            ld (ds_end),a
            ld a,(ds_lev)
            ld e,a
            ld d,0
            ld hl,r_feet
            add hl,de
            ld a,(hl)
            inc a
            ld (ds_row),a
            ld a,e
            rrca
            rrca
            rrca                    ; *32
            ld l,a
            ld h,HIGH(FLOOR)
            ld (ds_fl),hl
.cell:      push bc
            ld hl,(ds_fl)
            ld b,0
            add hl,bc
            ld a,(hl)
            cp F_WATER
            jp z,.pool
            cp F_SOLID
            jr z,.rock
            cp F_BRIDGE
            jp z,.bridge
            cp F_CRUMB
            jp z,.crack
            cp F_LADTOP
            jp nz,.next
.rock:      ; ends?
            ld a,c
            or a
            jr z,.notl
            dec hl
            call walkable
            inc hl
            jr nz,.notl
            ld de,slab_l
            jr .masked
.notl:      ld a,c
            cp 31
            jr z,.notr
            inc hl
            call walkable
            dec hl
            jr nz,.notr
            ld de,slab_r
.masked:    ld a,1
            ld (blit_w),a
            ld a,2
            ld (blit_h),a
            ld b,c
            ld a,(ds_row)
            ld c,a
            call blitm
            jr .base
.notr:      ld a,c                  ; middle: one of four looks
            add a,a
            add a,a
            add a,c
            ld b,a
            ld a,(ds_lev)
            add a,a
            add a,b
            and 3
            add a,a
            ld e,a
            ld d,0
            ld hl,slab_m
            add hl,de
            ex de,hl
.plain:     ld a,1
            ld (blit_w),a
            ld a,2
            ld (blit_h),a
            ld b,c
            ld a,(ds_row)
            ld c,a
            call blit
.base:      ; the bottom level sits on bedrock (row 63); the others drip
            pop bc
            push bc
            ld a,(ds_row)
            cp 61
            jr nz,.drip
            ld b,c
            ld c,63
            call bg_addr
            ld (hl),C_RED
            jr .next
.pool:      ld a,c
            and 1
            add a,a
            ld e,a
            ld d,0
            ld hl,pool_m
            add hl,de
            ex de,hl
            ld a,1
            ld (blit_w),a
            ld a,2
            ld (blit_h),a
            ld b,c
            ld a,(ds_row)
            ld c,a
            call blit
            pop bc
            push bc
            ld a,(ds_row)
            cp 61
            jr nz,.next
            ld b,c
            ld c,63
            call bg_addr
            ld (hl),C_GREEN
.next:      pop bc
            inc c
            ld a,(ds_end)
            cp c
            jp nz,.cell
            ret
.bridge:    ld hl,slab_bridge
            call .tile
            jp .next
.crack:     ld hl,slab_crack
            call .tile
            jp .base
; .tile: HL = 2 variants of 2 rows; C = cell
.tile:      ld a,c
            and 1
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ex de,hl
            ld a,1
            ld (blit_w),a
            ld a,2
            ld (blit_h),a
            push bc
            ld b,c
            ld a,(ds_row)
            ld c,a
            call blit
            pop bc
            ret
.drip:      ld a,c
            add a,a
            add a,a
            add a,c
            ld b,a
            ld a,(ds_lev)
            ld e,a
            add a,a
            add a,e
            add a,b
            and 7
            add a,a
            ld e,a
            ld d,0
            ld hl,slab_drip
            add hl,de
            ex de,hl
            ld a,1
            ld (blit_w),a
            ld (blit_h),a
            ld b,c
            ld a,(ds_row)
            add a,2
            ld c,a
            call blitm
            jp .next
ds_lev:     db 0
ds_end:     db 32
lad_ph:     db 0
lad_base:   dw 0
dec_id:     db 0
ds_row:     db 0
ds_fl:      dw 0

; ---------------------------------------------------------------------
; draw_mural: the room's carving (if any), faint: every other pixel, into BG
draw_mural:
            ld a,(r_nmur)
            or a
            ret z
            ld a,(r_mur)
            ld b,a
            and 15
            add a,a
            ld e,a
            ld d,0
            ld hl,mural_tab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)               ; DE = the mural
            ld a,b
            rrca
            rrca
            rrca
            rrca
            and 3
            ld c,a
            ld b,0
            ld hl,cfill
            add hl,bc
            ld a,(hl)
            ld (mu_c),a
            ld a,(de)
            inc de
            ld (mu_w),a
            ld a,(de)
            inc de
            ld (mu_h),a
            ld a,(r_mur+2)
            ld (mu_y),a
.row:       push de
            ld a,(mu_y)
            ld c,a
            ld b,0
            call bg_addr
            ld (mu_rb),hl
            pop de
            ld a,(r_mur+1)
            ld (mu_px),a
            ld a,(mu_w)
            ld b,a
.byte:      push bc
            ld a,(de)
            inc de
            ld c,a
            ld b,8
.bit:       sla c
            jr nc,.nx
            ld a,(mu_y)
            ld l,a
            ld a,(mu_px)
            xor l
            rra
            jr c,.nx                ; the dither: (x + y) even only
            push bc
            push de
            ld a,(mu_px)
            ld e,a
            rrca
            rrca
            and 31
            ld hl,(mu_rb)
            add a,l
            ld l,a
            ld a,e
            and 3
            ld de,pmask
            add a,e
            ld e,a
            ld a,(de)
            ld c,a
            cpl
            and (hl)
            ld b,a
            ld a,(mu_c)
            and c
            or b
            ld (hl),a
            pop de
            pop bc
.nx:        ld hl,mu_px
            inc (hl)
            djnz .bit
            pop bc
            djnz .byte
            ld hl,mu_y
            inc (hl)
            ld hl,mu_h
            dec (hl)
            jr nz,.row
            ret
mu_c:       db 0
mu_w:       db 0
mu_h:       db 0
mu_y:       db 0
mu_px:      db 0
mu_rb:      dw 0

; walkable: (HL) cell -> NZ if you can stand on it
walkable:
            ld a,(hl)
            cp F_SOLID
            jr z,.y
            cp F_LADTOP
            jr nc,.y
            xor a
            ret
.y:         or a
            ret

; redraw_ground: C = cell.  Redraws one path cell (BG) and puts it in FB.
redraw_ground:
            push bc
            call draw_ground_cell
            pop bc
            ld b,c
            ld c,38
            ld d,1
            ld e,6
            jp refresh
