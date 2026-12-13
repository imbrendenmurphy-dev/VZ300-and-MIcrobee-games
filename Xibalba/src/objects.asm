; =====================================================================
;  objects.asm - logs, fire, cobras, crocodiles, shifting pits,
;  scorpions, bats, spiders, eels and the treasures
;  OB_X is the pixel x + 16 (so things can roll off the edges)
; =====================================================================

; init_obj: IX = object with type, level, x, param filled in
init_obj:
            ld e,(ix+OB_LEV)
            ld d,0
            ld hl,r_feet
            add hl,de
            ld a,(hl)
            ld (ix+OB_A),a          ; A = feet row of its level (most use it)
            ld c,a
            ld a,(ix+OB_TYPE)
            dec a
            add a,a
            ld l,a
            ld h,0
            ld de,.jt
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            jp (hl)
.jt:        dw in_log,in_fire,in_cobra,in_croc,in_shift,in_scorp,in_bat,in_spider,in_eel,in_treas
            dw in_boulder,in_frog,in_drop,in_dart,in_crumb,in_fruit

in_log:     ld a,c
            sub 3
            ld (ix+OB_Y),a
            ld (ix+OB_W),8
            ld (ix+OB_H),4
            ld hl,spr_log0
            jp set_fr
in_fire:    ld a,c
            sub 5
            ld (ix+OB_Y),a
            ld (ix+OB_W),8
            ld (ix+OB_H),6
            ld hl,spr_fire0
            jp set_fr
in_cobra:   ld a,c
            sub 6
            ld (ix+OB_Y),a
            ld (ix+OB_W),8
            ld (ix+OB_H),7
            ld hl,spr_cobra0_l
            jp set_fr
in_croc:    ld a,c
            ld (ix+OB_Y),a
            ; phase from the position so the three don't snap together
            ld a,(ix+OB_X)
            sub 16
            add a,a
            ld (ix+OB_T),a
            ld (ix+OB_ST),0
            call croc_cells
            ld hl,spr_croc_shut
            jp set_fr
in_shift:   ; x (minus the 16) is the centre cell, param = kind<<4 | half width
            ld a,(ix+OB_X)
            sub 16
            ld (ix+OB_B),a
            ld a,(ix+OB_PAR)
            and 15
            ld (ix+OB_C),a
            ld a,(ix+OB_PAR)
            rrca
            rrca
            rrca
            rrca
            and 15
            ld (ix+OB_D),a
            ld (ix+OB_ST),0
            ld (ix+OB_T),40
            ld (ix+OB_A),0          ; open half width
            ld hl,0
            jp set_fr
in_scorp:   ld a,c
            sub 4
            ld (ix+OB_Y),a
            ld (ix+OB_W),8
            ld (ix+OB_H),5
            ld (ix+OB_DIR),1
            ld hl,spr_scorp0_l
            jp set_fr
in_bat:     ld a,c
            sub 15
            ld (ix+OB_B),a          ; top of its flight
            ld (ix+OB_Y),a
            ld (ix+OB_W),8
            ld (ix+OB_H),4
            ld a,(ix+OB_PAR)
            ld (ix+OB_T),a
            and 1
            ld (ix+OB_DIR),a
            ld hl,spr_bat0
            jp set_fr
set_fr:     ld (ix+OB_FR),l
            ld (ix+OB_FR+1),h
            ret
in_spider:  ; B = ceiling row, C = lowest length
            ld e,(ix+OB_LEV)
            ld d,0
            ld hl,r_ceil
            add hl,de
            ld a,(hl)
            ld (ix+OB_B),a
            ld a,(ix+OB_A)          ; feet
            sub 7
            sub (hl)
            ld (ix+OB_C),a          ; longest thread
            ld (ix+OB_D),0          ; starts up at the ceiling...
            ld a,(ix+OB_PAR)
            and 63
            inc a
            ld (ix+OB_T),a          ; ...and waits a while
            ld (ix+OB_ST),3
            ld (ix+OB_W),7
            ld (ix+OB_H),4
            ld hl,spr_spider0
            jp set_fr
in_eel:     ld a,c
            ld (ix+OB_B),a          ; water surface (feet row)
            ld (ix+OB_ST),0
            ld a,(ix+OB_PAR)
            ld (ix+OB_T),a
            ld (ix+OB_W),8
            ld (ix+OB_H),3
            ld hl,0
            jp set_fr
in_treas:   ; collected already?
            ld a,(ix+OB_PAR)
            ld e,a
            ld d,0
            ld hl,treas_got
            add hl,de
            ld a,(hl)
            or a
            jr z,.here
            ld (ix+OB_TYPE),0
            ret
.here:      ld a,c
            sub 5
            ld (ix+OB_Y),a
            ld (ix+OB_W),8
            ld (ix+OB_H),6
            ld a,(ix+OB_PAR)
.m6:        cp N_TKIND
            jr c,.k
            sub N_TKIND
            jr .m6
.k:         ld (ix+OB_D),a          ; kind
            add a,a
            ld e,a
            ld d,0
            ld hl,treas_frames
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            jp set_fr
N_TKIND     equ 10
treas_frames: dw spr_gold,spr_silver,spr_ring,spr_bag,spr_idol,spr_mask
              dw spr_crown,spr_chalice,spr_gem,spr_jaguar
treas_value:  db $40,$30,$50,$20,$60,$45,$80,$55,$75,$65   ; hundreds (BCD)

; ---------------------------------------------------------------------
; boulder: rolls to and fro along its ledge
in_boulder: ld a,c
            sub 6
            ld (ix+OB_Y),a
            ld (ix+OB_W),8
            ld (ix+OB_H),7
            ld a,(ix+OB_PAR)
            and 1
            ld (ix+OB_DIR),a
            ld hl,spr_boulder0
            jp set_fr
up_boulder:
            ld a,(frames)
            and 3
            jr z,.hit
            ld a,(ix+OB_X)
            ld b,1
            bit 0,(ix+OB_DIR)
            jr z,.r
            ld b,-1
.r:         add a,b
            ld c,a
            call obj_can_walk
            jr c,.go
            ld a,(ix+OB_DIR)
            xor 1
            ld (ix+OB_DIR),a
            jr .hit
.go:        ld (ix+OB_X),c
            ld hl,spr_boulder0
            bit 2,c
            jr z,.f
            ld hl,spr_boulder1
.f:         call set_fr
.hit:       call hit_hero
            ret nc
            jp hurt_hero

; frog: sits, then hops (towards you if you're on its ledge)
in_frog:    ld a,c
            sub 4
            ld (ix+OB_Y),a
            ld (ix+OB_B),a
            ld (ix+OB_W),8
            ld (ix+OB_H),5
            ld a,(ix+OB_PAR)
            and 63
            add a,20
            ld (ix+OB_T),a
            ld (ix+OB_ST),0
            ld hl,spr_frog0
            jp set_fr
up_frog:
            ld a,(ix+OB_ST)
            or a
            jr nz,.hop
            dec (ix+OB_T)
            jr z,.choose
            ld a,(ix+OB_T)          ; the throat swells before it jumps
            cp 20
            ld hl,spr_frog0
            jr nc,.sf
            and 4
            jr nz,.sf
            ld hl,spr_frog2
.sf:        call set_fr
            jr .chk
.choose:    ; choose a way: towards the hero on this ledge, else carry on
            call band_of
            cp (ix+OB_LEV)
            jr nz,.way
            ld a,(h_x)
            add a,16
            cp (ix+OB_X)
            ld (ix+OB_DIR),0
            jr nc,.way
            ld (ix+OB_DIR),1
.way:       ld b,16
            bit 0,(ix+OB_DIR)
            jr z,.w1
            ld b,-16
.w1:        ld a,(ix+OB_X)
            add a,b
            ld c,a
            call obj_can_walk
            jr c,.go
            ld a,(ix+OB_DIR)
            xor 1
            ld (ix+OB_DIR),a
            ld (ix+OB_T),30
            jr .chk
.go:        ld (ix+OB_ST),1
            ld (ix+OB_T),0
            ld hl,spr_frog1
            call set_fr
.chk:       jp deadly
.hop:       ld a,(ix+OB_T)
            inc a
            ld (ix+OB_T),a
            cp 17
            jr c,.air
            ld (ix+OB_ST),0
            ld a,(frames)
            and 31
            add a,35
            ld (ix+OB_T),a
            ld a,(ix+OB_B)
            ld (ix+OB_Y),a
            ld hl,spr_frog0
            call set_fr
            jp deadly
.air:       ld e,a
            ld d,0
            ld hl,hop_tab-1
            add hl,de
            ld a,(ix+OB_B)
            sub (hl)
            ld (ix+OB_Y),a
            ld a,(ix+OB_X)
            ld b,1
            bit 0,(ix+OB_DIR)
            jr z,.ar
            ld b,-1
.ar:        add a,b
            ld (ix+OB_X),a
            jp deadly
hop_tab:    db 2,4,5,6,7,7,8,8,8,8,7,7,6,5,4,2

; drop: a stalactite that lets go when you pass under it, then grows back
in_drop:    ld e,(ix+OB_LEV)
            ld d,0
            ld hl,r_ceil
            add hl,de
            ld a,(hl)
            inc a
            ld (ix+OB_B),a          ; where it hangs
            ld (ix+OB_Y),a
            ld (ix+OB_W),3
            ld (ix+OB_H),6
            ld (ix+OB_ST),0
            ld hl,spr_drop
            jp set_fr
up_drop:
            ld a,(ix+OB_ST)
            or a
            jr z,.hang
            dec a
            jr z,.shake
            dec a
            jr z,.fall
            ; 3: gone; grows back
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),0
            ld a,(ix+OB_B)
            ld (ix+OB_Y),a
            ld hl,spr_drop
            jp set_fr
.hang:      call band_of
            cp (ix+OB_LEV)
            ret nz
            ld a,(h_x)
            add a,16+3
            sub (ix+OB_X)
            add a,12
            cp 24
            ret nc
            ld (ix+OB_ST),1
            ld (ix+OB_T),14
            ret
.shake:     ld a,(ix+OB_B)
            bit 1,(ix+OB_T)
            jr z,.s1
            inc a
.s1:        ld (ix+OB_Y),a
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),2
            ld (ix+OB_D),0
            ret
.fall:      inc (ix+OB_D)
            ld a,(ix+OB_D)
            srl a
            srl a
            inc a
            add a,(ix+OB_Y)
            ld (ix+OB_Y),a
            add a,5
            cp (ix+OB_A)            ; reached the floor?
            jr c,.hurts
            ld (ix+OB_ST),3
            ld (ix+OB_T),220
            ld hl,sfx_bump
            ld a,0
            call play_sfx
            ld hl,0
            jp set_fr
.hurts:     call hit_hero
            ret nc
            ld a,2                  ; flattened
            jp kill_hero

; ---------------------------------------------------------------------
; fruit: gives a heart back (points if you have them all).  Param: number,
; b7 = only in an easy game.  Each one is there once a game.
in_fruit:   ld a,(ix+OB_PAR)
            rlca
            jr nc,.any
            ld a,(hard)
            or a
            jr nz,.gone
.any:       call fruit_flag
            ld a,(hl)
            or a
            jr z,.here
.gone:      ld (ix+OB_TYPE),0
            ret
.here:      ld a,c
            sub 6
            ld (ix+OB_Y),a
            ld (ix+OB_W),8
            ld (ix+OB_H),7
            ld a,e
.m3:        sub 3
            jr nc,.m3
            ld hl,spr_mango
            inc a
            jr z,set_fr_j
            ld hl,spr_banana
            inc a
            jr z,set_fr_j
            ld hl,spr_papaya
set_fr_j:   jp set_fr
; fruit_flag: -> HL = its flag in fruit_got, E = its number
fruit_flag: ld a,(ix+OB_PAR)
            and 127
            ld e,a
            ld d,0
            ld hl,fruit_got
            add hl,de
            ret
up_fruit:
            call hit_hero
            ret nc
            call fruit_flag
            ld (hl),1
            ld (ix+OB_TYPE),0
            ld a,14
            ld (h_cheer),a
            ld hl,sfx_fruit
            ld a,7
            call play_sfx
            ld a,1
            ld (hud_dirty),a
            ld hl,hearts
            ld a,(hearts_max)
            cp (hl)
            jr z,.full
            inc (hl)
            ret
.full:      ld a,$05                ; 500 points
            jp add_score

; dart: a carved head in the wall spits darts along its ledge
in_dart:    ld a,c
            sub 4
            ld (ix+OB_Y),a
            ld (ix+OB_W),5
            ld (ix+OB_H),1
            ld a,(ix+OB_X)
            ld (ix+OB_B),a          ; the mouth
            ld a,(ix+OB_PAR)
            and 1
            ld (ix+OB_DIR),a
            ld a,(ix+OB_PAR)
            and 63
            add a,40
            ld (ix+OB_T),a
            ld (ix+OB_ST),0
            ld hl,0
            jp set_fr
up_dart:
            ld a,(ix+OB_ST)
            or a
            jr nz,.fly
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),1
            ld a,(ix+OB_B)
            ld (ix+OB_X),a
            ld hl,spr_dart_r
            bit 0,(ix+OB_DIR)
            jr z,.f
            ld hl,spr_dart_l
.f:         call set_fr
            ld hl,sfx_tick
            ld a,0
            jp play_sfx
.fly:       ld a,(ix+OB_X)
            ld b,3
            bit 0,(ix+OB_DIR)
            jr z,.r
            ld b,-3
.r:         add a,b
            ld (ix+OB_X),a
            sub 16
            cp 124
            jr nc,.stop
            ld c,a
            ld a,(ix+OB_LEV)
            call wall_hit
            jr c,.stop
            jp deadly
.stop:      ld (ix+OB_ST),0
            ld a,(frames)
            and 63
            add a,70
            ld (ix+OB_T),a
            ld hl,0
            jp set_fr

; crumbling ledge: cracks when you stand on it, falls away, then re-forms
; x = its first cell * 4, param = cells
in_crumb:   ld a,(ix+OB_X)
            sub 16
            srl a
            srl a
            ld (ix+OB_B),a          ; first cell
            ld a,(ix+OB_PAR)
            ld (ix+OB_C),a
            ld (ix+OB_ST),0
            ld hl,0
            jp set_fr
up_crumb:
            ld a,(ix+OB_ST)
            or a
            jr z,.firm
            dec a
            jr z,.creak
            ; 2: gone - re-form later
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),0
            ld e,F_CRUMB
            jr crumb_set
.firm:      ld a,(h_st)
            cp H_STAND
            ret nz
            ld a,(h_y)
            cp (ix+OB_A)
            ret nz
            ld a,(h_x)
            add a,3
            srl a
            srl a
            sub (ix+OB_B)
            ret c
            cp (ix+OB_C)
            ret nc
            ld (ix+OB_ST),1
            ld (ix+OB_T),28
            ret
.creak:     ld a,(ix+OB_T)
            and 7
            jr nz,.c1
            ld hl,sfx_tick
            ld a,0
            call play_sfx
.c1:        dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),2
            ld (ix+OB_T),200
            ld e,F_AIR
; crumb_set: E = the cell type for the ledge; set it and redraw that bit of the room
crumb_set:
            ld a,(ix+OB_LEV)
            rrca
            rrca
            rrca
            add a,(ix+OB_B)
            ld l,a
            ld h,HIGH(FLOOR)
            ld b,(ix+OB_C)
.s:         ld (hl),e
            inc l
            djnz .s
            ; the cells and one each side: blank, then draw again
            ld a,(ix+OB_B)
            or a
            jr z,.l0
            dec a
.l0:        ld c,a                  ; first
            ld a,(ix+OB_B)
            add a,(ix+OB_C)
            cp 32
            jr z,.r0
            inc a
.r0:        sub c
            ld b,a                  ; count
            push bc
            ld a,(ix+OB_A)
            inc a
            ld (cs_row),a
            ld e,3
.bl:        push bc
            push de
            ld a,(cs_row)
            add a,3
            sub e
            ld e,c
            ld c,a
            push bc
            ld b,e
            call bg_addr
            pop bc
.bb:        ld (hl),C_BLUE
            inc hl
            djnz .bb
            pop de
            pop bc
            dec e
            jr nz,.bl
            pop bc
            push bc
            ld a,(ix+OB_LEV)
            call draw_slab_range
            pop bc
            ld d,b
            ld b,c
            ld a,(cs_row)
            ld c,a
            ld e,3
            ld hl,sfx_bump
            push bc
            push de
            ld a,0
            call play_sfx
            pop de
            pop bc
            jp refresh
cs_row:     db 0

; ---------------------------------------------------------------------
update_objects:
            ld ix,objs
            ld b,MAXOBJ
.l:         ld a,(ix+OB_TYPE)
            or a
            jr z,.n
            push bc
            dec a
            add a,a
            ld l,a
            ld h,0
            ld de,.jt
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call .go
            pop bc
.n:         ld de,OBJSZ
            add ix,de
            djnz .l
            ret
.go:        jp (hl)
.jt:        dw up_log,up_fire,up_cobra,up_croc,up_shift,up_scorp,up_bat,up_spider,up_eel,up_treas
            dw up_boulder,up_frog,up_drop,up_dart,up_crumb,up_fruit

up_log:
            ld a,(ix+OB_PAR)
            or a
            jr z,.hit
            ld a,(frames)
            and 1
            jr nz,.hit
            dec (ix+OB_X)
            ld a,(ix+OB_X)
            cp 8                    ; rolled off the left (x = -8)
            jr nz,.fr
            ld (ix+OB_X),16+128
.fr:        ld hl,spr_log0
            bit 2,(ix+OB_X)
            jr z,.f
            ld hl,spr_log1
.f:         call set_fr
.hit:       call hit_hero
            ret nc
            jp hurt_hero

up_fire:
            ld a,(frames)
            and 12
            rrca
            ld e,a
            ld d,0
            ld hl,.fr
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call set_fr
            jr low_deadly
.fr:        dw spr_fire0,spr_fire1,spr_fire2,spr_fire1

up_cobra:
            ld a,20                 ; close by on its level: it rears and strikes
            call near_hero
            ld hl,spr_cobra2_l
            ld de,spr_cobra2_r
            jr c,.f
            ld a,(frames)
            and 16
            ld hl,spr_cobra0_l
            ld de,spr_cobra0_r
            jr z,.f
            ld hl,spr_cobra1_l
            ld de,spr_cobra1_r
.f:         ld a,(h_x)
            add a,16
            cp (ix+OB_X)
            jr c,.l
            ex de,hl
.l:         call set_fr
; low_deadly: fires and snakes can be jumped: feet 4 rows up are clear
low_deadly: ld a,(ix+OB_Y)
            add a,(ix+OB_H)
            sub 4                   ; its feet row - 3
            ld hl,h_y
            cp (hl)
            jr z,deadly
            ret nc
deadly:     call hit_hero
            ret nc
            jp lose_heart

; crocodile: jaws shut (you can stand on its head and snout) or open
up_croc:
            dec (ix+OB_T)
            jr nz,.same
            ld a,(ix+OB_ST)
            xor 1
            ld (ix+OB_ST),a
            ld (ix+OB_T),70
            ld hl,spr_croc_shut
            or a
            jr z,.sh
            ld (ix+OB_T),45
            ld hl,spr_croc_open
            push hl
            ld hl,sfx_snap
            ld a,1
            call play_sfx
            pop hl
.sh:        call set_fr
            call croc_cells
.same:      ; open jaws bite whoever stands on the snout
            ld a,(ix+OB_ST)
            or a
            ret z
            ld a,(h_st)
            cp H_STAND
            ret nz
            ld a,(h_y)
            cp JUNGLE_FEET
            ret nz
            ld a,(h_x)
            add a,3+16
            sub (ix+OB_X)
            ret c
            cp 5
            ret c                   ; on its head: safe
            cp 11
            ret nc
            jp bitten

; croc_cells: the croc's head cell is always firm; its snout only when shut
croc_cells:
            ld a,(ix+OB_X)
            sub 16
            srl a
            srl a
            ld l,a
            ld h,HIGH(FLOOR)
            ld (hl),F_SOLID
            inc l
            ld a,(ix+OB_ST)
            or a
            ld (hl),F_SOLID
            ret z
            ld (hl),F_WATER
            ret

; shifting pit: opens a cell at a time, stays, closes, stays
up_shift:
            dec (ix+OB_T)
            ret nz
            ld a,(ix+OB_ST)
            or a
            jr z,.opening
            dec a
            jr z,.opened
            dec a
            jr z,.closing
            ; 3: closed - wait then start opening
            ld (ix+OB_ST),0
            ld (ix+OB_T),1
            ret
.opening:   ld a,(ix+OB_A)
            cp (ix+OB_C)
            jr nc,.full
            inc (ix+OB_A)
            ld (ix+OB_T),7
            jr shift_cells
.full:      ld (ix+OB_ST),1
            ld (ix+OB_T),90
            ret
.opened:    ld (ix+OB_ST),2
            ld (ix+OB_T),1
            ret
.closing:   ld a,(ix+OB_A)
            or a
            jr z,.shut
            dec (ix+OB_A)
            ld (ix+OB_T),7
            jr shift_cells
.shut:      ld (ix+OB_ST),3
            ld (ix+OB_T),110
            ret
; set the floor cells and redraw the path there
shift_cells:
            ld a,(ix+OB_B)
            sub (ix+OB_C)
            dec a
            ld c,a                  ; first cell to redraw (one beyond)
            ld a,(ix+OB_C)
            add a,a
            add a,2
            ld b,a                  ; cells to redraw
.c:         push bc
            ; inside the open part?  B-A <= c < B+A
            ld a,(ix+OB_B)
            sub (ix+OB_A)
            ld d,a
            ld a,c
            cp d
            jr c,.firm
            ld a,(ix+OB_B)
            add a,(ix+OB_A)
            ld d,a
            ld a,c
            cp d
            jr nc,.firm
            ld a,(ix+OB_D)
            jr .set
.firm:      ld a,F_SOLID
.set:       ld l,c
            ld h,HIGH(FLOOR)
            ld (hl),a
            pop bc
            inc c
            djnz .c
            ; redraw them all
            ld a,(ix+OB_B)
            sub (ix+OB_C)
            dec a
            ld c,a
            ld a,(ix+OB_C)
            add a,a
            add a,2
            ld b,a
.d:         push bc
            call redraw_ground
            pop bc
            inc c
            djnz .d
            ret

; scorpion: comes after you on its level, else patrols
up_scorp:
            ld a,(frames)
            and 3
            jr nz,.chk
            ; which way?
            call band_of
            cp (ix+OB_LEV)
            jr nz,.patrol
            ld a,(h_st)
            cp H_DEAD
            jr z,.patrol
            ld a,(h_x)
            add a,16
            sub (ix+OB_X)
            jr z,.chk
            ld (ix+OB_DIR),0
            jr nc,.step
            ld (ix+OB_DIR),1
            jr .step
.patrol:
.step:      ld a,(ix+OB_X)
            ld b,1
            bit 0,(ix+OB_DIR)
            jr z,.r
            ld b,-1
.r:         add a,b
            ld c,a
            call obj_can_walk
            jr nc,.turn
            ld (ix+OB_X),c
            jr .fr
.turn:      ld a,(ix+OB_DIR)
            xor 1
            ld (ix+OB_DIR),a
.fr:        ld hl,spr_scorp0_r
            ld de,spr_scorp1_r
            bit 0,(ix+OB_DIR)
            jr z,.d
            ld hl,spr_scorp0_l
            ld de,spr_scorp1_l
.d:         bit 2,(ix+OB_X)
            jr z,.e
            ex de,hl
.e:         push hl
            ld a,14                 ; close: up goes the sting
            call near_hero
            pop hl
            jr nc,.e2
            ld a,(frames)
            and 4
            jr z,.e2
            ld hl,spr_scorp2_r
            bit 0,(ix+OB_DIR)
            jr z,.e2
            ld hl,spr_scorp2_l
.e2:        call set_fr
.chk:       jp deadly

; near_hero: A = distance.  Carry = the hero is on this object's level and
; that close (centre to centre), and alive.
near_hero:
            ld c,a
            ld a,(h_st)
            cp H_DEAD
            jr z,.no
            push bc
            call band_of
            pop bc
            cp (ix+OB_LEV)
            jr nz,.no
            ld a,(h_x)
            add a,16
            sub (ix+OB_X)
            jr nc,.p
            neg
.p:         cp c
            ret
.no:        or a
            ret

; obj_can_walk: C = new OB_X.  Carry = the floor goes on and no wall.
obj_can_walk:
            ld a,c
            sub 16
            jr c,.no
            cp 121
            jr nc,.no
            ld d,a
            ; floor under both ends
            ld a,(ix+OB_LEV)
            rrca
            rrca
            rrca
            ld e,a
            ld a,d
            call .cell
            jr nz,.no
            ld a,d
            add a,7
            call .cell
            jr nz,.no
            ; walls on its level
            push bc
            ld a,(ix+OB_LEV)
            ld c,d
            call wall_hit
            pop bc
            ccf
            ret
.no:        or a
            ret
.cell:      srl a
            srl a
            add a,e
            ld l,a
            ld h,HIGH(FLOOR)
            ld a,(hl)
            cp F_SOLID
            ret z
            cp F_LADTOP
            ret c
            cp a
            ret

; bat: flits along its level, bobbing up and down
up_bat:
            inc (ix+OB_T)
            ld a,(ix+OB_X)
            ld b,1
            bit 0,(ix+OB_DIR)
            jr z,.r
            ld b,-1
.r:         add a,b
            ld c,a
            sub 16
            cp 121
            jr nc,.turn
            push bc
            ld c,a
            ld a,(ix+OB_LEV)
            call wall_hit
            pop bc
            jr c,.turn
            ld (ix+OB_X),c
            jr .y
.turn:      ld a,(ix+OB_DIR)
            xor 1
            ld (ix+OB_DIR),a
.y:         ld a,(ix+OB_T)
            rrca
            and 63
            ld e,a
            ld d,0
            ld hl,bob_tab
            add hl,de
            ld a,(hl)
            add a,(ix+OB_B)
            ld (ix+OB_Y),a
            ld a,(ix+OB_T)
            and 12
            rrca
            ld e,a
            ld d,0
            ld hl,.fr
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call set_fr
            call hit_hero
            ret nc
            jp hurt_hero
.fr:        dw spr_bat0,spr_bat2,spr_bat1,spr_bat2

; spider: lets itself down on its thread, waits, climbs back
up_spider:
            ld a,(frames)
            and 1
            jr nz,.pos
            ld a,(ix+OB_ST)
            or a
            jr z,.down
            dec a
            jr z,.wait
            dec a
            jr z,.up
            ; 3: waiting at the top
            dec (ix+OB_T)
            jr nz,.pos
            ld (ix+OB_ST),0
            jr .pos
.down:      ld a,(ix+OB_D)
            cp (ix+OB_C)
            jr nc,.bot
            inc (ix+OB_D)
            jr .pos
.bot:       ld (ix+OB_ST),1
            ld (ix+OB_T),30
            jr .pos
.wait:      dec (ix+OB_T)
            jr nz,.pos
            ld (ix+OB_ST),2
            jr .pos
.up:        ld a,(ix+OB_D)
            or a
            jr z,.top
            dec (ix+OB_D)
            jr .pos
.top:       ld (ix+OB_ST),3
            ld (ix+OB_T),70
.pos:       ld a,(ix+OB_B)
            add a,(ix+OB_D)
            inc a
            ld (ix+OB_Y),a
            ld hl,spr_spider0
            ld a,(frames)
            and 8
            jr z,.f
            ld hl,spr_spider1
.f:         call set_fr
            jp deadly

; eel: hides in the river, then leaps
EEL_ARC     equ 28
up_eel:
            ld a,(ix+OB_ST)
            or a
            jr nz,.leap
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),1
            ld (ix+OB_T),0
            ld a,(ix+OB_DIR)
            xor 1
            ld (ix+OB_DIR),a
            ret
.leap:      ld a,(ix+OB_T)
            inc a
            ld (ix+OB_T),a
            cp EEL_ARC
            jr c,.fly
            ld (ix+OB_ST),0
            ld (ix+OB_T),90
            ld hl,0
            jp set_fr
.fly:       ld e,a
            ld d,0
            ld hl,eel_arc
            add hl,de
            ld a,(ix+OB_B)
            sub (hl)
            ld (ix+OB_Y),a
            ld a,(ix+OB_T)
            and 1
            jr nz,.fr
            ld a,(ix+OB_X)
            ld b,1
            bit 0,(ix+OB_DIR)
            jr z,.r
            ld b,-1
.r:         add a,b
            ld (ix+OB_X),a
.fr:        ld hl,spr_eel0_r
            bit 0,(ix+OB_DIR)
            jr z,.f
            ld hl,spr_eel0_l
.f:         ld a,(ix+OB_T)
            cp EEL_ARC/2
            jr c,.g
            ld hl,spr_eel1_r
            bit 0,(ix+OB_DIR)
            jr z,.g
            ld hl,spr_eel1_l
.g:         call set_fr
            jp deadly

eel_arc:    db 0,2,4,6,7,8,9,10,11,12,12,13,13,13,13,13,13,12,12,11,10,9,8,7,6,4,2,0

; treasure: pick it up
up_treas:
            call hit_hero
            ret nc
            ld a,(h_st)
            cp H_DEAD
            ret z
            ld (ix+OB_TYPE),0
            ld a,(ix+OB_PAR)
            ld e,a
            ld d,0
            ld hl,treas_got
            add hl,de
            ld (hl),1
            ld hl,treas_n
            inc (hl)
            ld e,(ix+OB_D)
            ld hl,treas_value
            add hl,de
            ld a,(hl)
            call add_score
            ld a,1
            ld (hud_dirty),a
            ld a,24
            ld (h_cheer),a
            ld hl,sfx_treasure
            ld a,8
            call play_sfx
            ld a,(treas_n)          ; a little tune for every eighth one
            and 7
            ret nz
            ld a,(treas_n)
            cp N_TREASURE
            ret z                   ; (the last one has its own)
            ld a,(hearts_max)       ; and all your hearts back
            ld (hearts),a
            ld hl,mus_river
            xor a
            jp play_tune

; ---------------------------------------------------------------------
; hit_hero: does object IX overlap the hero?  Carry = yes.
; hero box: x+1..x+5, feet-8..feet.  Object box: x+1..x+W-2, y..y+H-1
hit_hero:
            ld a,(h_st)
            cp H_DEAD
            jr z,.no
            ld a,(ix+OB_FR)
            or (ix+OB_FR+1)
            jr z,.no                ; not showing
            ; x
            ld a,(h_x)
            add a,16+1
            ld b,a                  ; hero left
            ld a,(ix+OB_X)
            add a,(ix+OB_W)
            sub 2                   ; object right
            cp b
            jr c,.no
            ld a,(ix+OB_X)
            inc a                   ; object left
            ld c,a
            ld a,b
            add a,4                 ; hero right
            cp c
            jr c,.no
            ; y
            ld a,(h_y)
            sub HERO_H-2
            ld b,a                  ; hero top
            ld a,(ix+OB_Y)
            add a,(ix+OB_H)
            dec a                   ; object bottom
            cp b
            jr c,.no
            ld a,(h_y)
            cp (ix+OB_Y)
            jr c,.no
            scf
            ret
.no:        or a
            ret

; ---------------------------------------------------------------------
draw_objects:
            ld ix,objs
            ld b,MAXOBJ
.l:         ld a,(ix+OB_TYPE)
            or a
            jr z,.n
            ld l,(ix+OB_FR)
            ld h,(ix+OB_FR+1)
            ld a,h
            or l
            jr z,.n
            push bc
            cp a
            ld a,(ix+OB_TYPE)
            cp O_SPIDER
            call z,draw_thread
            ld l,(ix+OB_FR)
            ld h,(ix+OB_FR+1)
            ld d,(ix+OB_X)
            ld e,(ix+OB_Y)
            call draw_spr
            pop bc
.n:         ld de,OBJSZ
            add ix,de
            djnz .l
            ret

draw_thread:
            ld a,(ix+OB_D)
            or a
            ret z
            ld b,a
            ld a,(ix+OB_X)
            sub 16-3
            ld d,a
            ld a,(ix+OB_B)
            inc a
            ld e,a
            ld a,1
            jp vline
