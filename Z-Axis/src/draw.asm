; =====================================================================
;  draw.asm - everything drawn into the ring (upper bank 1 in): must be
;  below $B800, with all it reads
; =====================================================================

; ---------------------------------------------------------------------
; rel_a: HL = world along -> A = along from the bottom row (signed),
; carry if it is between -30 and 100
rel_a:
            ld de,(scroll)
            or a
            sbc hl,de
            ld de,30
            add hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp 131
            ret nc
            sub 30
            scf
            ret

; place: A = sprite, E = along (signed), B = lateral, C = height
;  -> sp_x, sp_y for the sprite centred on the point, its bottom row there.
;  Carry = on the screen
place:
            ld (pl_spr),a
            ld a,63
            sub e
            sub c
            ld (pl_y),a
            ld a,e
            ld l,a
            add a,a
            sbc a,a
            ld h,a
            add hl,hl
            ld a,l
            add a,b
            ld l,a
            jr nc,.c1
            inc h
.c1:        ld de,16-24
            add hl,de               ; x + 16
            ld a,(cam_x)
            ld e,a
            ld d,0
            or a
            sbc hl,de               ; less the camera's pan
            push hl
            ld hl,spr_wh
            ld a,(pl_spr)
            sub NRES
            jr c,.rs
            ld hl,ZSPR+NZSPR*8      ; a zone sprite's size
            jr .t
.rs:        add a,NRES
.t:         add a,a
            ld e,a
            ld d,0
            add hl,de
            ld b,(hl)
            inc hl
            ld c,(hl)
            pop hl
            ld a,b
            srl a
            ld e,a
            ld d,0
            or a
            sbc hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp 160
            ret nc
            ld (sp_x),a
            ld a,(pl_y)
            add a,33
            sub c
            ld (sp_y),a
            bit 7,a
            jr nz,.off
            cp 96
            jr nc,.off
            ld a,(pl_y)
            bit 7,a
            jr nz,.off
            cp TOPROW
            jr c,.off
            scf
            ret
.off:       or a
            ret
pl_spr:     db 0
pl_y:       db 0

; put_spr: A = sprite, E = along, B = lateral, C = height: draw it if it shows
put_spr:
            call place
            ret nc
            ld a,(pl_spr)
            jp draw_spr

; ---------------------------------------------------------------------
; draw everything into the ring (bank 1 is put in and taken out here)
draw_all:
            ld a,(map1)
            out ($37),a
            call stars_draw
            ; the ship's shadow on the deck
            ld a,(s_dead)
            or a
            jr nz,.nsh
            ld a,(s_deck)
            or a
            jr z,.nsh
            ld e,SHIP_AR
            ld a,(s_lx)
            dec a
            ld b,a
            ld c,0
            ld a,SP_SHADOW
            call put_spr
.nsh:       ; things beyond the ship
            ld a,1
            ld (dr_far),a
            call draw_objs
            call draw_ship
            xor a
            ld (dr_far),a
            call draw_objs
            call draw_shots
            call draw_shells
            call draw_msg
            ld a,(map0)
            out ($37),a
            jp draw_alt
dr_far:     db 0

draw_ship:
            ld a,(s_dead)
            or a
            ret nz
            ld a,(s_inv)
            and 2
            ret nz
            ld e,SHIP_AR
            ld a,(s_lx)
            ld b,a
            ld a,(s_h)
            ld c,a
            ld a,(s_clip)
            ld (draw_spr.ct+1),a
            ld (dsf.ct+1),a
            ld a,(s_clipb)
            ld (draw_spr.cb+1),a
            ld (dsf.cb+1),a
            ld (dsf.cb2+1),a
            ld a,(frames)
            and 4
            ld a,SP_SHIP
            jr z,.a
            inc a
.a:         call put_spr
            ld a,TOPROW
            ld (draw_spr.ct+1),a
            ld (dsf.ct+1),a
            ld a,64
            ld (draw_spr.cb+1),a
            ld (dsf.cb+1),a
            ld (dsf.cb2+1),a
            ret

draw_objs:
            ld ix,objs
            ld b,MAXOBJ
.l:         push bc
            ld a,(ix+OB_TYPE)
            or a
            call nz,draw_obj
            ld de,OBJSZ
            add ix,de
            pop bc
            djnz .l
            ret

draw_obj:
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            call rel_a
            ret nc
            ld e,a
            ; far pass: along > SHIP_AR; near pass: the rest
            ld a,(dr_far)
            or a
            ld a,e
            jr z,.near
            cp SHIP_AR+1
            ret m
            jr .go
.near:      cp SHIP_AR+1
            ret p
.go:        ld b,(ix+OB_LX)
            ld c,(ix+OB_H)
            ld a,(ix+OB_TYPE)
            cp OT_ZAP
            jp z,draw_zap
            cp OT_PZAP
            jp z,draw_zap
            cp OT_SWEEP
            jp z,draw_zap
            cp OT_VENT
            jp z,draw_vent
            cp OT_WARDEN
            jp z,draw_warden
            cp OT_HEART
            jp z,draw_heart
            cp OT_SHIELD
            ret z                   ; drawn with the Heart
            cp OT_SILO
            jr nz,.ns
            ld a,(ix+OB_ST)
            or a
            ld a,SP_SILO
            jp z,.spr
            push bc
            push de
            ld a,SP_SILO
            call put_spr
            pop de
            pop bc
            ld a,c
            sub 2
            ld c,a
            ret c
            ld a,(frames)
            and 1
            ret z
            ld a,SP_FLAME
            jp .spr
.ns:        cp OT_DISH
            jr nz,.nd
            ld a,(frames)
            rrca
            rrca
            and 3
            cp 3
            jr nz,.d
            ld a,1
.d:         add a,SP_DISH0
            jp .spr
.nd:        cp OT_MINE
            jr nz,.nm
            ld a,(frames)
            and 4
            ld a,SP_MINE0
            jp z,.spr
            inc a
            jp .spr
.nm:        cp OT_BOOM
            jr nz,.nb
            ld a,(ix+OB_T)
            cp 3
            ld a,SP_BOOM0
            jp c,.spr
            ld a,(ix+OB_T)
            cp 7
            ld a,SP_BOOM1
            jp c,.spr
            ld a,SP_BOOM2
            jp .spr
.nb:        ld a,(ix+OB_TYPE)
            cp OT_TANK
            jr c,.old
            sub OT_TANK             ; the newer hands: a sprite, and a frame bit
            add a,a
            push hl
            ld hl,nt_tab
            add a,l
            ld l,a
            jr nc,.k2
            inc h
.k2:        ld a,(frames)
            inc hl
            and (hl)
            dec hl
            ld a,(hl)
            pop hl
            jp z,.spr
            inc a
            jp .spr
.old:       push hl
            ld hl,spr_of-1
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            pop hl
.spr:       jp put_spr

nt_tab:     db SP_TANK0,2, SP_HUNTER0,4, SP_VENT,0, SP_ORB0,8, SP_CANNON,0, 0,0, 0,0
            db SP_LAYER,0, SP_BEACON0,16

; the vent, and its plume stacked up to OB_D
draw_vent:
            push de
            push bc
            ld c,0
            ld a,SP_VENT
            call put_spr
            pop bc
            pop de
            ld a,(ix+OB_D)
            or a
            ret z
            ld (zp_h1),a
            xor a
            ld (zp_h),a
.l:         push de
            push bc
            ld a,(zp_h)
            ld c,a
            ld a,(frames)
            rlca
            rlca
            xor c
            and 4
            ld a,SP_PLUME0
            jr z,.p
            inc a
.p:         call put_spr
            pop bc
            pop de
            ld a,(zp_h)
            add a,6
            ld (zp_h),a
            ld hl,zp_h1
            cp (hl)
            jr c,.l
            ret

spr_of:     db SP_GUN, SP_FUEL, SP_DISH0, SP_SILO, SP_FIGHTER, 0, SP_WARDEN, SP_MINE0, SP_SAT, SP_BOOM0

; the barrier: posts at both sides, crackling lines between
draw_zap:
            ld a,(ix+OB_TYPE)
            cp OT_PZAP
            ld a,0
            jr nz,.on
            ld a,(ix+OB_ST)
            xor 1                   ; a pulse barrier, off: only its posts
.on:        ld (zp_off),a
            push de
            ld a,c                  ; h0
            ld (zp_h),a
            ld a,(ix+OB_E)
            ld (zp_h1),a
            ; posts
.post:      ld a,(zp_h)
            ld c,a
            pop de
            push de
            ld b,0
            ld a,SP_POST
            call put_spr
            ld a,(zp_h)
            ld c,a
            pop de
            push de
            ld b,DECKW-1
            ld a,SP_POST
            call put_spr
            ld a,(zp_h)
            add a,5
            ld (zp_h),a
            ld b,a
            ld a,(zp_h1)
            cp b
            jr nc,.post
            ld a,(zp_off)
            or a
            jr nz,.done
            ; lines every 3 rows
            ld a,(ix+OB_H)
            add a,2
            ld (zp_h),a
.ln:        pop de
            push de
            ld a,63
            sub e
            ld hl,zp_h
            sub (hl)
            ld c,a                  ; screen row
            ld l,e
            ld a,e
            add a,a
            sbc a,a
            ld h,a
            add hl,hl               ; 2 x along
            ld de,-24
            add hl,de
            ld a,(cam_x)
            ld e,a
            ld d,0
            or a
            sbc hl,de               ; the screen x of lateral 0
            sra h
            rr l
            sra h
            rr l                    ; its byte column
            ld e,DECKW/4
            bit 7,h
            jr z,.bp
            ld a,l
            add a,e
            jr z,.skip
            jp m,.skip
            ld e,a
            ld l,0
            jr .bq
.bp:        ld a,h
            or a
            jr nz,.skip
            ld a,l
            cp 32
            jr nc,.skip
.bq:        ld b,l
            ld a,b
            add a,e
            cp 33
            jr c,.bw
            ld a,32
            sub b
            ld e,a                  ; no further than the right edge
.bw:        push de
            call random
            and 3
            ld hl,zap_pat
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            pop de
            call hline
.skip:
            ld a,(zp_h)
            add a,3
            ld (zp_h),a
            ld b,a
            ld a,(zp_h1)
            cp b
            jr nc,.ln
.done:      pop de
            ret
zp_off:     db 0
zp_h:       db 0
zp_h1:      db 0
zap_pat:    db $5A,$A5,$D7,$7D

draw_warden:
            push bc
            push de
            ld a,SP_WARDEN
            call put_spr
            pop de
            pop bc
            ld a,c
            add a,8
            ld c,a
            ld a,(ix+OB_F)
            or a
            ld a,SP_CORE0
            jr z,.c
            ld a,SP_CORE1
.c:         ld h,a
            ld a,(frames)
            and 2
            ld a,h
            jr z,.d
            ld a,SP_CORE1
            ld h,a
            ld a,(ix+OB_F)
            or a
            ld a,h
            jr nz,.d
            ld a,SP_CORE0
.d:         jp put_spr

; the Heart: the plates on the far side of the cage, the core and its glow, then the
; plates on the near side
draw_heart:
            push bc
            push de
            xor a
            call dh_plates
            pop de
            pop bc
            push bc
            push de
            ld a,SP_HEART
            call put_spr
            pop de
            pop bc
            ld a,(ix+OB_F)          ; hit: its glow flashes
            or a
            jr z,.f
            ld a,(frames)
            and 2
            jr z,.f
            ld a,c
            add a,4
            ld c,a
            push bc
            push de
            ld a,SP_CORE1
            call put_spr
            pop de
            pop bc
            ld a,c
            sub 4
            ld c,a
.f:         ld a,1
dh_plates:                          ; A = the side: 0 far, 1 near
            ld (.s+1),a
            push ix
            ld hl,cage
            ld b,4
.l:         push bc
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            push de
            pop ix
            ld a,(ix+OB_TYPE)
            cp OT_SHIELD
            jr nz,.n
            ld a,(ix+OB_ST)
.s:         cp 0
            jr nz,.n
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            call rel_a
            jr nc,.n
            ld e,a
            ld b,(ix+OB_LX)
            ld c,(ix+OB_H)
            ld a,SP_SHIELD
            call put_spr
.n:         pop hl
            pop bc
            djnz .l
            pop ix
            ret

draw_shots:
            ld ix,shots
            ld b,MAXSHOT
.l:         push bc
            ld a,(ix+3)
            or a
            jr z,.n
            ld l,(ix+0)
            ld h,(ix+1)
            call rel_a
            jr nc,.n
            ld e,a
            ld b,(ix+2)
            ld c,(ix+3)
            ld a,SP_SHOT
            call put_spr
.n:         ld de,SHOTSZ
            add ix,de
            pop bc
            djnz .l
            ret

draw_shells:
            ld iy,shells
            ld b,MAXSHELL
.l:         push bc
            ld a,(iy+3)
            or a
            jr z,.n
            ld l,(iy+0)
            ld h,(iy+1)
            call rel_a
            jr nc,.n
            ld e,a
            ld b,(iy+2)
            ld c,(iy+4)
            ld a,(iy+7)
            or a
            ld a,SP_SHELL
            jr z,.s
            ld a,SP_WSHOT
.s:         call put_spr
.n:         ld de,SHELLSZ
            add iy,de
            pop bc
            djnz .l
            ret

; ---------------------------------------------------------------------
; a message across the playfield.  show_msg: HL = the text; it is made
; into a picture here once, then put in the ring each frame
show_msg:
            ld (msg_ptr),hl
            ld a,60
            ld (msg_t),a
            push hl
            ld b,0
.ln:        ld a,(hl)
            or a
            jr z,.lz
            inc hl
            inc b
            jr .ln
.lz:        ld a,b
            cp 31
            jr c,.lk
            ld b,30
.lk:        ld a,b
            ld (msg_n),a
            ld a,32
            sub b
            srl a
            ld (msg_col),a
            ld b,C_YELLOW
            ld c,C_BLUE
            call set_txt
            pop hl
            ld de,msg_img
            ld a,(msg_n)
            ld b,a
.ch:        push bc
            ld a,(hl)
            inc hl
            push hl
            push de
            call glyph
            pop de
            push de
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
            pop bc
            djnz .ch
            ret

draw_msg:
            ld a,(msg_t)
            or a
            ret z
            dec a
            ld (msg_t),a
            ld hl,msg_img
            ld (dm_src),hl
            ld c,14
.row:       ld a,c
            add a,a
            add a,ROWTAB & 255
            ld l,a
            ld h,ROWTAB>>8
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(msg_col)
            add a,l
            ld l,a                  ; the ring bytes under it
            ld de,(save_ptr)
            ld a,d
            cp SAVEEND>>8
            ret nc
            push bc
            push hl
            ld a,(msg_n)
            ld c,a
            ld b,0
            ldir
            pop hl
            ex de,hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),a
            inc hl
            ld (save_ptr),hl
            ld hl,(dm_src)
            push hl
            ld c,a
            ld b,0
            ldir                    ; the text
            pop hl
            ld bc,32
            add hl,bc
            ld (dm_src),hl
            pop bc
            inc c
            ld a,c
            cp 19
            jr c,.row
            ret
dm_src:     dw 0
msg_n:      db 0
msg_col:    db 0
msg_img:    ds 5*32

stars_draw:
            ld hl,stars
            ld b,NSTARS
.l:         push bc
            ld c,(hl)
            inc hl
            ld a,(hl)
            inc hl
            push hl
            ld b,c
            ld c,a
            ld a,(frames)
            add a,b
            and 15
            ld a,C_YELLOW
            jr nz,.c
            ld a,C_RED
.c:         call plot_star
            pop hl
            pop bc
            djnz .l
            ret

; the altimeter: a scale at the right edge, the ship's height on it.
; Made here into alt_col; render puts it on the screen.
draw_alt:
            ld a,(s_h)
            ld b,a
            ld a,(near_h)
            ld c,a
            ld hl,(alt_last)
            or a
            sbc hl,bc
            ret z                   ; the same as it is
            ld (alt_last),bc
            ld hl,alt_col
            ld c,24
.l:         ld a,51
            sub c                   ; height of this row
            ld e,a
            ld a,(s_h)
            cp e
            ld a,$15                ; ship: a yellow pip
            jr z,.w
            ld a,(near_h)
            cp e
            ld a,$3F                ; the nearest enemy: red
            jr z,.w
            ld a,e
            ld d,$A8                ; the scale: a green line
            and 3
            jr nz,.s
            ld d,$A0                ; every 4: a longer tick
.s:         ld a,c
            cp 25
            ld a,d
            jr nc,.w
            ld a,C_BLUE             ; above the ceiling
.w:         ld (hl),a
            inc hl
            inc c
            ld a,c
            cp 52
            jr c,.l
            ret

; near_find: the height of the nearest flying enemy ahead (for the altimeter)
near_find:
            ld a,$FF
            ld (near_h),a
            ld ix,objs
            ld b,MAXOBJ
            ld c,127                ; best along
.l:         ld a,(ix+OB_TYPE)
            cp OT_FIGHTER
            jr z,.c
            cp OT_WARDEN
            jr z,.w
            cp OT_HEART
            jr z,.hh
            cp OT_HUNTER
            jr z,.c
            cp OT_ORB
            jr z,.c
            cp OT_LAYER
            jr z,.c
            cp OT_SAT
            jr nz,.n
.c:         push bc
            ld l,(ix+OB_A)
            ld h,(ix+OB_A+1)
            call rel_a
            pop bc
            jr nc,.n
            cp SHIP_AR
            jr c,.n
            cp c
            jr nc,.n
            ld c,a
            ld a,(ix+OB_H)
            ld (near_h),a
.n:         ld de,OBJSZ
            add ix,de
            djnz .l
            ret
.hh:        ld a,(ix+OB_H)
            add a,5
            jr .w2
.w:         ld a,(ix+OB_H)
            add a,9
.w2:        ld (near_h),a
            ld c,0
            jr .n


random:
            push hl
            ld hl,(rng)
            ld a,h
            rra
            ld a,l
            rra
            xor h
            ld h,a
            ld a,l
            rra
            ld a,h
            rra
            xor l
            ld l,a
            xor h
            ld h,a
            ld (rng),hl
            pop hl
            ret

txt_buf:    ds 34
alt_col:    ds 28
alt_last:   dw $FFFF
hud_ready:  db 0
HUDBUF:     ds 256              ; rows 0-7, put on the screen by the interrupt
tb_a0:      dw 0
tb_a1:      dw 0
tb_x0:      db 0
tb_x1:      db 0
tb_h0:      db 0
tb_h1:      db 0
