; =====================================================================
;  hero.asm - Rio Kane: walking, jumping, falling, ladders, the vine,
;  dying and coming back
; =====================================================================

; rows risen per frame (negative = down); $80 ends the jump
jump_tab:   db 1,1,1,1,0,1,0,1,0,0,0,0,0,0,-1,0,-1,0,-1,0,-1,-1,-1,-1,$80

hero_tab_r: dw spr_stand_r,spr_run0_r,spr_run1_r,spr_run2_r,spr_run3_r,spr_jump_r
            dw spr_climb0,spr_climbm,spr_climb1,spr_swing_r,spr_fall_r,spr_hurt_r,spr_dead0
            dw spr_fall1_r,spr_land_r,spr_teeter_r,spr_watch_r,spr_tap_r
            dw spr_keel_r,spr_flat,spr_cheer
hero_tab_l: dw spr_stand_l,spr_run0_l,spr_run1_l,spr_run2_l,spr_run3_l,spr_jump_l
            dw spr_climb0,spr_climbm,spr_climb1,spr_swing_l,spr_fall_l,spr_hurt_l,spr_dead0
            dw spr_fall1_l,spr_land_l,spr_teeter_l,spr_watch_l,spr_tap_l
            dw spr_keel_l,spr_flat,spr_cheer
HF_KEEL     equ 18
HF_FLAT     equ 19
HF_CHEER    equ 20
HF_STAND    equ 0
HF_RUN      equ 1
HF_JUMP     equ 5
HF_CLIMB0   equ 6
HF_CLIMBM   equ 7
HF_CLIMB1   equ 8
HF_SWING    equ 9
HF_FALL     equ 10
HF_HURT     equ 11
HF_DEAD     equ 12
HF_FALL1    equ 13
HF_LAND     equ 14
HF_TEETER   equ 15
HF_WATCH    equ 16
HF_TAP      equ 17
climb_seq:  db HF_CLIMB0,HF_CLIMBM,HF_CLIMB1,HF_CLIMBM

update_hero:
            ld a,(h_inv)
            or a
            jr z,.ni
            dec a
            ld (h_inv),a
.ni:        ld a,(v_cool)
            or a
            jr z,.nc
            dec a
            ld (v_cool),a
.nc:        ld a,(h_st)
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
.jt:        dw st_stand,st_jump,st_fall,st_climb,st_swing,st_hurt,st_dead,st_dunk
v_cool:     db 0
h_sinky:    db 0

; ---------------------------------------------------------------------
st_stand:
            xor a
            ld (h_moved),a
            ld hl,h_lock            ; just thrown back: the direction he was
            ld a,(hl)               ;  holding must be let go first
            or a
            jr z,.free
            dec (hl)
            jr nz,.lk
            ld a,(in_now)
            and IN_LEFT|IN_RIGHT
            jr z,.lk
            ld (hl),1
.lk:        ld hl,in_now
            ld a,(hl)
            and $FF-IN_LEFT-IN_RIGHT
            ld (hl),a
.free:      ld a,(in_new)
            and IN_FIRE
            jp nz,start_jump
            ld a,(in_now)
            and IN_UP
            jr z,.nu
            call ladder_up
            ret c
.nu:        ld a,(in_now)
            and IN_DOWN
            jr z,.nd
            call ladder_down
            ret c
.nd:        ld a,(in_now)
            and IN_LEFT|IN_RIGHT
            jr z,.idle
            and IN_RIGHT
            ld a,1
            jr nz,.r
            ld a,-1
.r:         ld (h_moved),a
            xor a
            ld (h_idle),a
            ld (h_teet),a
            ld (h_land),a
            ld a,(h_moved)
            call face
            ld a,(h_moved)
            call move_x
            ret c                   ; changed room
            ld hl,h_anim
            inc (hl)
            jr ground_check
.idle:      xor a
            ld (h_anim),a
            call teeter_check
            ld (h_teet),a
            ld a,(frames)
            and 1
            jr nz,ground_check
            ld hl,h_idle
            inc (hl)
            jr nz,ground_check
            ld (hl),60              ; the gags go round again
            ; fall through
; ground_check: standing at h_y; is there still floor?
ground_check:
            call support
            or a
            jr z,.drop
            dec a
            jp nz,sink
            ; firm ground: pits are only ever in the middle of a screen
            ld a,(h_x)
            cp 27
            jr c,.clear
            cp 96
            jr c,.mid
.clear:     ld (h_sfx),a
.mid:       ; and the comeback point for this room
            ld a,(h_spset)
            or a
            ret nz
            inc a
            ld (h_spset),a
            ld a,(h_x)
            ld (h_spx),a
            ld a,(h_y)
            ld (h_spy),a
            ret
.drop:      ld a,H_FALL
            ld (h_st),a
            xor a
            ld (h_t),a
            inc a
            ld (h_vy),a
            ld a,(h_moved)
            ld (h_jdx),a
            ld a,(h_y)
            ld (h_fall0),a
            ret

; face: A = -1 / +1 -> h_dir
face:
            rlca
            and 1
            ld (h_dir),a
            ret

start_jump:
            ld a,H_JUMP
            ld (h_st),a
            xor a
            ld (h_jt),a
            ld a,(h_y)
            sub 6
            ld (h_fall0),a
            ; direction from the stick at take-off
            ld a,(in_now)
            ld b,0
            bit 3,a
            jr z,.nr
            ld b,1
.nr:        bit 2,a
            jr z,.nl
            ld b,-1
.nl:        ld a,b
            ld (h_jdx),a
            or a
            call nz,face
            ld hl,sfx_jump
            ld a,2
            jp play_sfx

; ---------------------------------------------------------------------
st_jump:
            ld a,(h_jt)
            ld e,a
            ld d,0
            ld hl,jump_tab
            add hl,de
            ld a,(hl)
            cp $80
            jr nz,.go
            ld a,H_FALL
            ld (h_st),a
            ld a,1
            ld (h_vy),a
            xor a
            ld (h_t),a
            jp st_fall
.go:        inc e
            ld a,e
            ld (h_jt),a
            ld a,(hl)
            or a
            jr z,.side
            bit 7,a
            jr nz,.down
            ; rising: not through the ceiling
            ld b,a
            ld a,(h_y)
            sub b
            ld c,a                  ; new feet
            push bc
            call band_of            ; level we're in
            ld e,a
            ld d,0
            ld hl,r_ceil
            add hl,de
            pop bc
            ld a,c
            sub HERO_H-1            ; head row
            cp (hl)
            jr c,.side              ; would hit it: stay
            ld a,c
            ld (h_y),a
            jr .side
.down:      neg
            ld b,a
            ld a,(h_y)
            ld c,a
            add a,b
            ld b,c
            ld c,a
            call try_land
            ret c
            ld a,c
            ld (h_y),a
.side:      ld a,(h_jdx)
            or a
            call nz,move_x
            ret c
            jp vine_grab

; ---------------------------------------------------------------------
st_fall:
            ld hl,h_t
            inc (hl)
            ld a,(hl)
            and 3
            jr nz,.v
            ld a,(h_vy)
            cp 3
            jr nc,.v
            inc a
            ld (h_vy),a
.v:         ld a,(h_vy)
            or a
            jr z,.side
            ld b,a
            ld a,(h_y)
            ld c,a
            add a,b
            ld b,c
            ld c,a
            call try_land
            ret c
            ld a,c
            ld (h_y),a
            cp EXIT_DOWN
            jr c,.side
            ; out through the floor of the room
            call room_below
            ret c                   ; (killed: no room below)
            ld a,(h_y)
            sub ROOM_DY
            ld (h_y),a
            ld a,(h_fall0)
            sub ROOM_DY
            ld (h_fall0),a
            ret
.side:      ld a,(h_jdx)
            or a
            call nz,move_x
            ret c
            jp vine_grab

; try_land: B = old feet, C = new feet (lower).  Lands on any level
; crossed.  Carry = landed (or died).
try_land:
            ld a,(r_nlev)
            ld e,a
            ld hl,r_feet
.l:         ld a,(hl)
            cp b
            jr c,.n                 ; level above where we were
            ld a,c
            cp (hl)
            jr c,.n                 ; not down to it yet
            ; crossed this level: anything to stand on?
            push hl
            push bc
            push de
            ld a,(hl)
            ld (h_y),a
            call support
            pop de
            pop bc
            pop hl
            or a
            jr z,.n0
            dec a
            jr nz,.sink
            ; landed
            ld a,H_STAND
            ld (h_st),a
            xor a
            ld (h_anim),a
            ld a,(h_fall0)
            ld b,a
            ld a,(h_y)
            sub b
            cp SAFE_FALL+1
            jr c,.ok
            ld a,2
            call kill_hero
            scf
            ret
.ok:        cp 10                   ; a big drop: he lands with a bump
            jr c,.ok2
            ld a,10
            ld (h_land),a
.ok2:       ld hl,sfx_land
            ld a,1
            call play_sfx
            scf
            ret
.sink:      call sink
            scf
            ret
.n0:        ld a,b
            ld (h_y),a
.n:         inc hl
            dec e
            jr nz,.l
            or a
            ret

; support: at (h_x, h_y) -> A = 0 nothing, 1 floor, 2 a hazard (water, tar, swamp)
support:
            call level_at
            cp $FF
            jr nz,.lv
            xor a
            ret
.lv:        rrca
            rrca
            rrca
            ld e,a                  ; level * 32
            ld a,(h_x)
            add a,2
            call .cell
            jr z,.yes
            ld a,(h_x)
            add a,4
            call .cell
            jr z,.yes
            ld a,(h_x)
            add a,3
            srl a
            srl a
            add a,e
            ld l,a
            ld h,HIGH(FLOOR)
            ld a,(hl)
            cp F_WATER
            jr c,.no
            cp F_LADTOP
            jr nc,.no
            ld (h_dwet),a
            ld a,2
            ret
.no:        xor a
            ret
.yes:       ld a,1
            ret
.cell:      srl a
            srl a
            cp 32
            jr c,.c
            ld a,31
.c:         add a,e
            ld l,a
            ld h,HIGH(FLOOR)
            ld a,(hl)
            cp F_SOLID
            ret z
            cp F_LADTOP
            ret c                   ; (NZ)
            cp a                    ; ladder tops, bridges, cracked ledges
            ret

; level_at: the level whose feet row is h_y, or $FF
level_at:
            ld a,(r_nlev)
            ld b,a
            ld c,0
            ld hl,r_feet
            ld a,(h_y)
.l:         cp (hl)
            jr z,.y
            inc hl
            inc c
            djnz .l
            ld a,$FF
            ret
.y:         ld a,c
            ret

; band_of: the level whose space h_y is in (feet at or above its floor)
band_of:
            ld a,(r_nlev)
            ld b,a
            ld c,0
            ld hl,r_feet
            ld a,(h_y)
.l:         cp (hl)
            jr c,.y
            jr z,.y
            inc hl
            inc c
            djnz .l
            dec c
.y:         ld a,c
            ret

; ---------------------------------------------------------------------
; move_x: A = -1 / +1.  Walks, stopped by walls; off the edge into the
; next room.  Carry = changed room.
move_x:
            ld b,a
            ld a,(h_x)
            add a,b
            bit 7,a
            jr nz,.left
            cp 121
            jr nc,.right
            ld c,a                  ; new x
            push bc
            call band_of
            pop bc
            call wall_hit
            jr c,.blocked
            ld a,c
            ld (h_x),a
.blocked:   or a
            ret
.left:      call edge_step          ; the jungle wraps round; the tunnel skips ahead
            neg
            ld b,a
            ld a,(room_no)
            add a,b
            call go_room
            ld a,120
            ld (h_x),a
            ld (h_sfx),a
            scf
            ret
.right:     call edge_step
            ld b,a
            ld a,(room_no)
            add a,b
            call go_room
            xor a
            ld (h_x),a
            ld (h_sfx),a
            scf
            ret

; edge_step: screens moved by walking off the edge: 1 above, TUNNEL_STEP below
edge_step:
            ld a,(h_y)
            cp 48
            ld a,1
            ret c
            ld a,TUNNEL_STEP
            ret

; wall_hit: A = level, C = new x.  Carry = a wall is in the way.
wall_hit:
            ld e,a
            ld a,(r_nwall)
            or a
            ret z
            ld b,a
            ld hl,r_wall
.w:         ld a,(hl)               ; column
            inc hl
            push af
            ld a,(hl)               ; level
            inc hl
            cp e
            jr nz,.skip
            pop af
            add a,a
            add a,a
            ld d,a                  ; the wall's left pixel
            ld a,c
            add a,6
            cp d
            jr c,.no
            ld a,d
            add a,7
            cp c
            jr c,.no
            scf
            ret
.skip:      pop af
.no:        djnz .w
            or a
            ret

; ---------------------------------------------------------------------
ladder_up:  ; carry = started climbing
            ld a,(h_y)
            ld d,a
            call find_ladder
            ret nc
            ; ytop < y <= ybot ?
            ld a,(hl)               ; ytop
            cp d
            jr nc,.no
            inc hl
            ld a,(hl)
            dec hl
            cp d
            jr c,.no
            jr start_climb
.no:        or a
            ret
ladder_down:
            ld a,(h_y)
            ld d,a
            call find_ladder
            ret nc
            ld a,(hl)
            cp d
            jr z,.ok
            jr nc,.no
.ok:        inc hl
            ld a,(hl)
            dec hl
            cp d
            jr z,.no
            jr c,.no
            jr start_climb
.no:        or a
            ret
start_climb:
            ld a,c
            ld (h_lad),a
            dec hl
            ld a,(hl)
            add a,a
            add a,a
            ld (h_x),a
            ld a,H_CLIMB
            ld (h_st),a
            scf
            ret

; find_ladder: near h_x?  carry = found, C = index, HL -> its ytop
find_ladder:
            ld a,(r_nlad)
            or a
            ret z
            ld b,a
            ld c,0
            ld hl,r_lad
.l:         ld a,(hl)
            add a,a
            add a,a                 ; ladder x
            ld e,a
            ld a,(h_x)
            sub e
            jr nc,.p
            neg
.p:         cp 4
            jr nc,.n
            inc hl
            scf
            ret
.n:         inc hl
            inc hl
            inc hl
            inc c
            djnz .l
            or a
            ret

; the ladder in this room at column A -> h_lad (or start a fall)
relink_ladder:
            ld e,a
            ld a,(r_nlad)
            or a
            jr z,.none
            ld b,a
            ld c,0
            ld hl,r_lad
.l:         ld a,(hl)
            cp e
            jr z,.y
            inc hl
            inc hl
            inc hl
            inc c
            djnz .l
.none:      ld a,H_FALL
            ld (h_st),a
            xor a
            ld (h_vy),a
            ld (h_jdx),a
            ld a,(h_y)
            ld (h_fall0),a
            ret
.y:         ld a,c
            ld (h_lad),a
            ret

st_climb:
            ld a,(h_lad)
            ld c,a
            add a,a
            add a,c
            ld e,a
            ld d,0
            ld hl,r_lad
            add hl,de
            ld a,(hl)
            ld (cl_col),a
            inc hl
            ld a,(hl)
            ld (cl_top),a
            inc hl
            ld a,(hl)
            ld (cl_bot),a
            ld a,(frames)
            and 1
            ret nz                  ; climbing is half speed
            ld a,(in_now)
            bit 0,a
            jr nz,.up
            bit 1,a
            jr nz,.down
            ret
.up:        ld a,(cl_top)
            ld hl,h_y
            cp (hl)
            jr z,.off               ; already at the top
            dec (hl)
            ld a,(frames)
            and 6
            call z,climb_tick
            ld a,(h_y)
            cp EXIT_UP+1
            jr nc,.u1
            ; into the room above
            ld a,EXIT_UP+1          ; (nothing above the jungle)
            ld (h_y),a
            ret
.u1:        ld b,a
            ld a,(cl_top)
            cp b
            ret nz
            jr .off
.down:      ld a,(cl_bot)
            ld hl,h_y
            cp (hl)
            jr z,.off
            inc (hl)
            ld a,(frames)
            and 6
            call z,climb_tick
            ld a,(h_y)
            cp EXIT_DOWN
            jr c,.d1
            call room_below
            ret c
            ld a,(h_y)
            sub ROOM_DY
            ld (h_y),a
            ld a,(cl_col)
            jp relink_ladder
.d1:        ld b,a
            ld a,(cl_bot)
            cp b
            ret nz
.off:       call level_at
            cp $FF
            ret z
            ld a,H_STAND
            ld (h_st),a
            ret
cl_col:     db 0
cl_top:     db 0
cl_bot:     db 0

climb_tick:
            ld hl,sfx_climb
            ld a,0
            jp play_sfx

; room_below: move down a room (carry = there isn't one: you fall to your death)
room_below:
            ld a,2                  ; nothing under the tunnel
            call kill_hero
            scf
            ret

; ---------------------------------------------------------------------
; the vine
VINE_AX     equ 64
v_ay:       db 8

update_vine:
            ld a,(r_vine)
            or a
            ret z
            ld hl,v_ph
            inc (hl)
            ld a,(hl)
            and 127
            ld e,a
            ld d,0
            ld hl,vine_dx
            add hl,de
            ld a,(hl)
            add a,VINE_AX
            ld (v_ex),a
            ld hl,vine_dy
            add hl,de
            ld a,(v_ay)
            add a,(hl)
            ld (v_ey),a
            ret

; draw_vine: a line of pixels from the anchor to the end, one per row,
; remembered as one rectangle (its bounding box)
draw_vine:
            ld a,(r_vine)
            or a
            ret z
            ld a,(v_ph)
            and 127
            ld e,a
            ld d,0
            ld hl,vine_step
            add hl,de
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (dv_step),hl
            ; bounding box columns
            ld a,(v_ex)
            srl a
            srl a
            ld b,a
            ld a,VINE_AX/4
            cp b
            jr c,.lo
            ld c,b                  ; c = first column
            ld b,a                  ; b = last
            jr .bb
.lo:        ld c,a
.bb:        ld a,b
            sub c
            inc a
            ld b,a                  ; columns
            ld a,(v_ay)
            ld e,a
            ld a,(v_ey)
            sub e
            inc a
            ld (sp_rows),a
            ld (dv_rows),a
            ; rect address
            push bc
            ld l,e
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
            ld h,a
            call add_rect
            pop bc
            push de
            ld a,c
            add a,b
            dec a
            ld d,a
            ld a,(sp_rows)
            ld b,a
            ld a,e
            call mark_dirty
            pop de
            ; draw: row address in HL, x (8.8) in dv_x
            ld l,e
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            add a,HIGH(FB)
            ld h,a
            ld (dv_row),hl
            ld de,VINE_AX*256+128
            ld a,VINE_AX
            ld (dv_prev),a
            ld a,(dv_rows)
            ld b,a
.l:         push bc
            push de
            ld a,(dv_prev)          ; fill in between this row's pixel and the last
            add a,d
            rra
            call .px
            pop de
            push de
            ld a,d
            ld (dv_prev),a
            call .px
            ld hl,(dv_row)
            ld de,32
            add hl,de
            ld (dv_row),hl
            pop de
            ld hl,(dv_step)
            add hl,de
            ex de,hl
            pop bc
            djnz .l
            ret
; .px: A = pixel x on the current row
.px:        ld c,a
            rrca
            rrca
            and 31
            ld hl,(dv_row)
            or l
            ld l,a
            ld a,c
            and 3
            ld de,pmask
            add a,e
            ld e,a
            ld a,(de)
            ld c,a
            cpl
            and (hl)
            ld b,a
            ld a,c
            and C_YELLOW
            or b
            ld (hl),a
            ret
dv_prev:    db 0
dv_step:    dw 0
dv_row:     dw 0
dv_rows:    db 0

vine_grab:
            ld a,(r_vine)
            or a
            ret z
            ld a,(v_cool)
            or a
            ret nz
            ld a,(h_x)
            add a,3
            ld b,a
            ld a,(v_ex)
            sub b
            jr nc,.p
            neg
.p:         cp 4
            ret nc
            ld a,(h_y)
            sub HERO_H-1
            ld b,a
            ld a,(v_ey)
            sub b
            jr nc,.q
            neg
.q:         cp 5
            ret nc
            ld a,H_SWING
            ld (h_st),a
            ld hl,sfx_grab
            ld a,2
            jp play_sfx

st_swing:
            ld a,(v_ex)
            sub 3
            ld (h_x),a
            ld a,(v_ey)
            add a,HERO_H-1
            ld (h_y),a
            ; facing the way it swings
            call vine_dir
            push af
            call face
            pop af
            ld (h_jdx),a
            ld a,(in_new)
            and IN_FIRE|IN_DOWN
            ret z
            ld a,H_FALL
            ld (h_st),a
            xor a
            ld (h_vy),a
            ld (h_t),a
            ld a,(h_y)
            ld (h_fall0),a
            ld a,25
            ld (v_cool),a
            ret

; vine_dir: A = +1 if the end is moving right, else -1
vine_dir:
            ld a,(v_ph)
            and 127
            ld e,a
            ld d,0
            ld hl,vine_dx
            add hl,de
            ld b,(hl)
            inc a
            and 127
            ld e,a
            ld hl,vine_dx
            add hl,de
            ld a,(hl)
            sub b
            jp m,.l
            ld a,1
            ret
.l:         ld a,-1
            ret

; ---------------------------------------------------------------------
st_hurt:
            ld a,(h_t)              ; knocked back a little, never off a ledge
            cp 5                    ;  or out of the room
            jr c,.nk
            ld a,(h_x)
            ld c,a
            dec a
            cp 118
            jr nc,.nk
            ld a,(h_kdx)
            or a
            jr z,.nk
            push bc
            call move_x
            call support
            pop bc
            dec a
            jr z,.nk
            ld a,c                  ; nothing firm there: stay
            ld (h_x),a
            xor a
            ld (h_kdx),a
.nk:        ld hl,h_t
            dec (hl)
            ret nz
            ld a,H_STAND
            ld (h_st),a
            ret

; lose_heart: touched by creature or fire IX.  The last heart is a life.
lose_heart:
            ld a,(h_inv)
            or a
            ret nz
            ld a,(h_st)
            cp H_DEAD
            ret z
            ld a,1
            ld (hud_dirty),a
            ld hl,hearts
            dec (hl)
            jr nz,.left
            xor a                   ; the cause: a creature
            jp kill_hero
.left:
            ld a,75
            ld (h_inv),a
            ld hl,sfx_bump
            ld a,5
            call play_sfx
            ld a,(h_st)             ; in the air or on a ladder: just the flash
            cp H_STAND
            ret nz
            ld a,H_HURT
            ld (h_st),a
            ld a,16
            ld (h_t),a
            ld a,(h_x)              ; away from it
            add a,16
            cp (ix+OB_X)
            ld a,1
            jr nc,.k
            ld a,-1
.k:         ld (h_kdx),a
            ret

; hurt_hero: knocked by a log or a bat
hurt_hero:
            ld a,(h_inv)
            or a
            ret nz
            ld a,(h_st)
            cp H_STAND
            ret nz
            ld a,H_HURT
            ld (h_st),a
            ld a,16
            ld (h_t),a
            xor a
            ld (h_kdx),a
            ld a,60
            ld (h_inv),a
            ld hl,sfx_bump
            ld a,3
            call play_sfx
            ld a,$01                ; lose 100 points
            jp sub_score

; sink: into water, tar or swamp: a heart, and back to firm ground.
; (bitten: the same from a crocodile, without the ducking.)
DUNK_T      equ 32
bitten:     xor a
            jr sink.in
sink:       ld a,DUNK_T
.in:        ld (h_t),a
            ld a,1
            ld (hud_dirty),a
            ld hl,hearts
            dec (hl)
            ld a,(h_t)              ; the last one: a life (cause 1 sank, 0 bitten)
            jr nz,.left
            or a
            jp z,kill_hero
            ld a,1
            jp kill_hero
.left:      ld a,H_DUNK
            ld (h_st),a
            ld a,JUNGLE_FEET+1
            ld (h_sinky),a
            ld a,255
            ld (h_inv),a
            ld hl,sfx_bump
            ld a,5
            jp play_sfx

st_dunk:
            ld hl,h_t
            ld a,(hl)
            or a
            jr z,.arc
            dec (hl)
            jr z,.up
            and 3                   ; going under
            ret nz
            ld hl,h_y
            inc (hl)
            ret
.up:        ld a,JUNGLE_FEET        ; and out again
            ld (h_y),a
            ld hl,sfx_jump
            ld a,5
            call play_sfx
.arc:       ld a,JUNGLE_FEET        ; over to h_sfx: up while it's far, then down
            ld hl,h_y
            sub (hl)
            ld c,a                  ; rows up
            ld hl,h_x
            ld a,(h_sfx)
            sub (hl)
            ld d,1                  ; the way
            jr nc,.r
            neg
            ld d,-1
.r:         ld b,a                  ; how far
            or c
            jr z,.home
            ld a,b
            or a
            jr z,.x
            ld a,(hl)
            add a,d
            ld (hl),a
.x:         ld a,c
            ld hl,h_y
            cp b
            jr nc,.dn
            ld a,c
            cp 14
            ret nc
            dec (hl)
            ret
.dn:        ld a,c
            or a
            ret z
            inc (hl)
            ret
.home:      xor a
            ld (h_anim),a
            ld (h_idle),a
            ld (h_teet),a
            ld a,H_STAND
            ld (h_st),a
            ld a,75
            ld (h_inv),a
            ld a,12
            ld (h_land),a
            ld (h_lock),a
            ld hl,sfx_land
            ld a,1
            jp play_sfx

; kill_hero: A = cause (0 creature, 1 sank, 2 fell)
kill_hero:
            ld (h_dcause),a
            ld a,(h_y)
            inc a
            ld (h_sinky),a
            ld a,(h_st)
            cp H_DEAD
            ret z
            ld a,H_DEAD
            ld (h_st),a
            xor a                   ; every heart gone
            ld (hearts),a
            inc a
            ld (hud_dirty),a
            ld a,D_TIME
            ld (h_t),a
            ld hl,sfx_die
            ld a,9
            jp play_sfx

D_TIME      equ 130            ; frames from death to coming back
D_GHOST     equ 64             ; the ghost rises for the last of them
st_dead:
            ld a,(h_dcause)
            cp 1
            jr nz,.t
            ld a,(h_sinky)          ; sinking: until he's right under
            add a,HERO_H-1
            ld b,a
            ld a,(h_y)
            cp b
            jr nc,.t
            ld a,(h_dwet)
            cp F_WATER
            ld a,3                  ; water takes him quickly
            jr z,.sp0
            ld a,7                  ; tar and swamp slowly
.sp0:       ld b,a
            ld a,(h_t)
.mod:       sub b
            jr nc,.mod
            add a,b
            jr nz,.t
            ld hl,h_y
            inc (hl)
.t:         ld hl,h_t
            dec (hl)
            ret nz
            ; that's a life gone
            ld a,(lives)
            dec a
            ld (lives),a
            ld a,1
            ld (hud_dirty),a
            ld a,(lives)
            or a
            jr nz,.again
            ld a,1
            ld (game_over),a
            ret
.again:
.here:      ; back where you first stood in this room
            ld a,(h_spset)
            or a
            jr nz,.sp
            ld a,8
            ld (h_spx),a
            ld a,(r_feet)
            ld (h_spy),a
.sp:        ld a,(h_spx)
            ld (h_x),a
            ld a,(h_spy)
            ld (h_y),a
            ld a,H_STAND
            ld (h_st),a
            xor a
            ld (h_anim),a
            ld a,100
            ld (h_inv),a
            ld a,12
            ld (h_lock),a
            ld a,(hearts_max)
            ld (hearts),a
            ret

; ---------------------------------------------------------------------
draw_hero:
            ld a,(h_st)
            cp H_DUNK
            jr z,.dunk
            cp H_DEAD
            jp nz,.alive
            ld a,(h_dcause)
            dec a
            jr z,.sank
            dec a
            jr z,.flat
            ; a creature: he staggers, then down he goes
            ld a,(h_t)
            cp D_TIME-24
            ld a,HF_KEEL
            jr nc,.d1
            ld a,HF_DEAD
.d1:        call .fr
            ld a,(h_y)
            sub 12
            jp .ghost
.dunk:      ld a,(h_t)              ; splashing about, then flying back
            or a
            jr z,.k0
            call .k0
            jr .k4
.flat:      ; a fall or a rock from above: flat as a tortilla, seeing stars
            ld a,HF_FLAT
            call .fr
            ld a,(h_t)
            cp D_GHOST
            jr c,.f2
            ld a,(frames)
            and 8
            ld hl,spr_stars0
            jr z,.f1
            ld hl,spr_stars1
.f1:        ld a,(h_x)
            add a,16
            ld d,a
            ld a,(h_y)
            sub 6
            ld e,a
            call draw_spr
.f2:        ld a,(h_y)
            sub 12
            jr .ghost
.k0:        ; arms waving, nothing showing below the surface
            ld a,(h_t)
            or a
            ld a,64
            jr z,.ka
            ld a,(h_sinky)
.ka:        ld (clip_bot),a
            ld a,(frames)
            and 4
            ld a,HF_FALL
            jr z,.k1
            ld a,HF_FALL1
.k1:        call .fr
            ld a,64
            ld (clip_bot),a
            ret
.sank:      call .k0
            ld a,(h_t)
            cp D_TIME-30
            call nc,.k4
            jr .k3
.k4:        ld a,(h_dwet)           ; water splashes
            cp F_WATER
            ret nz
            ld a,(frames)
            and 4
            ld hl,spr_splash0
            jr z,.k2
            ld hl,spr_splash1
.k2:        ld a,(h_x)
            add a,16-1
            ld d,a
            ld a,(h_sinky)
            sub 3
            ld e,a
            jp draw_spr
.k3:        ld a,(h_sinky)
            sub 9
            ; fall through
; .ghost: A = the row it starts from.  In the last frames his spirit rises.
.ghost:     ld b,a
            ld a,(h_t)
            cp D_GHOST
            ret nc
            ld c,a
            ld a,D_GHOST
            sub c
            srl a                   ; rows risen
            ld c,a
            ld a,b
            sub c
            ld e,a
            ld a,(frames)
            and 16
            rrca
            rrca
            rrca
            rrca
            ld b,a
            ld a,(h_x)
            add a,16
            add a,b
            ld d,a
            ld a,(frames)
            and 8
            ld hl,spr_ghost0
            jr z,.g1
            ld hl,spr_ghost1
.g1:        jp draw_spr
.alive:     ld a,(h_inv)
            or a
            jr z,.vis
            ld a,(frames)
            and 2
            ret nz
.vis:       ld a,(h_st)
            cp H_STAND
            jr z,.stand
            ld b,a
            xor a
            ld (h_idle),a
            ld (h_teet),a
            ld (h_cheer),a
            ld a,b
            ld b,HF_JUMP
            cp H_JUMP
            jp z,.frb
            cp H_FALL
            jr nz,.nf
            ld a,(h_t)
            cp 8
            jp c,.frb               ; a short drop: still the jump pose
            ld a,(frames)
            and 4
            ld a,HF_FALL            ; then arms and legs everywhere
            jp z,.fr
            ld a,HF_FALL1
            jp .fr
.nf:        ld b,HF_SWING
            cp H_SWING
            jr z,.frb
            ld b,HF_HURT
            cp H_HURT
            jr z,.frb
            ld a,(h_y)
            rrca
            and 3
            ld e,a
            ld d,0
            ld hl,climb_seq
            add hl,de
            ld a,(hl)
            jr .fr
.stand:     ld a,(h_cheer)          ; a little hop for the treasure
            or a
            jr z,.s1
            dec a
            ld (h_cheer),a
            ld a,HF_JUMP
            jr .fr
.s1:        ld a,(h_moved)
            or a
            jr nz,.run
            ld a,(h_land)
            or a
            jr z,.s2
            dec a
            ld (h_land),a
            ld a,HF_LAND
            jr .fr
.s2:        ld a,(h_teet)           ; one foot over the edge: wobble
            or a
            jr z,.s3
            ld a,(frames)
            and 8
            ld a,HF_TEETER
            jr z,.fr
            ld a,HF_STAND
            jr .fr
.s3:        ld a,(h_idle)           ; kept waiting: checks the time, taps a foot
            cp 75
            jr c,.std
            cp 100
            ld a,HF_WATCH
            jr c,.fr
            ld a,(h_idle)
            cp 140
            jr c,.std
            cp 180
            jr nc,.std
            ld a,(frames)
            and 8
            ld a,HF_TAP
            jr z,.fr
.std:       ld a,HF_STAND
            jr .fr
.run:       ld a,(h_anim)
            rrca
            rrca
            and 3
            inc a
            jr .fr
.frb:       ld a,b
.fr:        add a,a
            ld e,a
            ld d,0
            ld hl,hero_tab_r
            ld a,(h_dir)
            or a
            jr z,.r
            ld hl,hero_tab_l
.r:         add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(h_x)
            add a,16
            ld d,a
            ld a,(h_y)
            sub HERO_H-1
            ld e,a
            jp draw_spr

; teeter_check: standing with one foot over a drop?  A = 1 (and faces it) or 0
teeter_check:
            call level_at
            cp $FF
            jr z,.no
            rrca
            rrca
            rrca
            ld e,a
            ld a,(h_x)
            add a,2
            call .w
            ld d,a
            ld a,(h_x)
            add a,4
            call .w
            cp d
            jr z,.no
            ; the drop is on the side that isn't firm
            ld (h_dir),a            ; right foot firm (1) -> the drop is left
            ld a,1
            ret
.no:        xor a
            ret
.w:         srl a
            srl a
            cp 32
            jr c,.c
            ld a,31
.c:         add a,e
            ld l,a
            ld h,HIGH(FLOOR)
            ld a,(hl)
            cp F_SOLID
            jr z,.y
            cp F_LADTOP
            jr nc,.y
            xor a
            ret
.y:         ld a,1
            ret
