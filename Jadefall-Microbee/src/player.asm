; =====================================================================
;  player.asm - Kit Calloway: movement, collision, states, animation
;
;  Position: p_x, p_y are 8.8 fixed point.  p_x = centre of the feet,
;  p_y = the first row below the feet.  Hit box: columns x-2..x+1,
;  rows y-10..y-1.  Velocities are 8.8 pixels per 50 Hz tick.
; =====================================================================
ST_GROUND   equ 0
ST_AIR      equ 1
ST_CLIMB    equ 2
ST_ROPE     equ 3
ST_SWIM     equ 4
ST_DEAD     equ 5

MAXV        equ $00D8          ; run speed
ACC_G       equ $001C
DEC_G       equ $0030
ACC_A       equ $0012
GRAV        equ $0012
GRAV_HOLD   equ $000C          ; lighter while fire is held on the way up
JUMPV       equ $0118
MAXFALL     equ $0200
CLIMBV      equ $00A0
COYOTE      equ 6
JBUF        equ 7
HBOX_H      equ 10

; ---------------------------------------------------------------------
; cell: D = x pixel, E = y pixel (both signed bytes) -> A = cell (type|flags)
cell:
            ld a,d
            cp 128
            jr nc,.outx
            ld a,e
            cp PF_ROWS
            jr nc,.outy
            and $FC
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl               ; (y >> 2) * 32
            ld a,d
            rrca
            rrca
            and 31
            or l
            ld l,a
            ld a,h
            add a,HIGH(COLL)
            ld h,a
            ld a,(hl)
            ret
.outx:      ; off the left or right edge: open if the room has an exit there
            ld a,d
            cp 192                  ; 128-191 right, 192-255 left
            ld a,(rm_exit+0)        ; left exit
            jr nc,.ex
            ld a,(rm_exit+1)        ; right exit
.ex:        or a
            ld a,C_EMPTY
            ret nz
            ld a,C_SOLID
            ret
.outy:      bit 7,e
            jr z,.below
            ld a,(rm_exit+2)        ; up
            or a
            ld a,C_EMPTY
            ret nz
            ld a,C_SOLID
            ret
.below:     xor a                   ; below the floor: open (a pit, or the exit down)
            ret

; ctype: as cell, but only the type nibble
ctype:
            call cell
            and C_TYPE
            ret

; solid at D,E?  -> Z set if NOT solid
is_solid:
            call ctype
            cp C_SOLID
            jr z,.y
            cp C_CRUMBLE
            jr z,.y
            xor a                   ; Z
            ret
.y:         or a                    ; NZ (A = 1 or 9)
            ret

; standable top at D,E (solid, platform, ladder top)?  -> NZ if so
is_stand:
            call ctype
            cp C_SOLID
            jr z,.y
            cp C_PLAT
            jr z,.y
            cp C_LADTOP
            jr z,.y
            cp C_CRUMBLE
            jr z,.y
            xor a
            ret
.y:         or a
            ret

; ---------------------------------------------------------------------
player_init:
            xor a
            ld (p_state),a
            ld (p_vx),a
            ld (p_vx+1),a
            ld (p_vy),a
            ld (p_vy+1),a
            ld (p_coyote),a
            ld (p_jbuf),a
            ld (p_anim),a
            ld (p_land),a
            ld (p_idle),a
            ret

; ---------------------------------------------------------------------
; player_tick: one 50 Hz step
player_tick:
            ld a,(p_invuln)
            or a
            jr z,.ni
            dec a
            ld (p_invuln),a
.ni:        ld a,(p_regrab)
            or a
            jr z,.rg
            dec a
            ld (p_regrab),a
.rg:
            ; jump buffer: fire pressed now -> remember it for a few ticks
            ld a,(in_new)
            and IN_FIRE
            jr z,.nb
            ld a,JBUF
            ld (p_jbuf),a
.nb:        ld a,(p_state)
            cp ST_CLIMB
            jp z,climb_tick
            cp ST_DEAD
            jp z,dead_tick
            cp ST_ROPE
            jp z,rope_tick
            cp ST_SWIM
            jp z,swim_tick
            ; ---------------- ground and air
            call run_accel
            ; jump?
            ld a,(p_jbuf)
            or a
            jr z,.nojump
            ld a,(p_state)
            or a                    ; ST_GROUND
            jr z,.jump
            ld a,(p_coyote)
            or a
            jr z,.nojump
.jump:      ld hl,-JUMPV
            ld (p_vy),hl
            ld a,ST_AIR
            ld (p_state),a
            xor a
            ld (p_coyote),a
            ld (p_jbuf),a
            ld a,1
            ld (p_jcut),a           ; may still be cut short
            ld hl,sfx_jump
            ld a,1
            call sfx
.nojump:    ; ladder: up or down onto something climbable
            ld a,(in_now)
            and IN_UP|IN_DOWN
            call nz,try_climb
            ld a,(p_state)
            cp ST_CLIMB
            ret z
            ; gravity (lighter while fire is held on the way up)
            ld a,(p_state)
            or a
            jr z,.grounded
            ld de,GRAV
            ld hl,(p_vy)
            bit 7,h
            jr z,.g1
            ld a,(in_now)
            and IN_FIRE
            jr z,.cut
            ld de,GRAV_HOLD
            jr .g1
.cut:       ld a,(p_jcut)           ; released while rising: cut the jump
            or a
            jr z,.g1
            xor a
            ld (p_jcut),a
            sra h
            rr l
.g1:        add hl,de
            ld de,MAXFALL
            ld a,h
            cp HIGH(MAXFALL)
            jr c,.g2
            bit 7,h
            jr nz,.g2
            ex de,hl
.g2:        ld (p_vy),hl
            ld a,(p_coyote)
            or a
            jr z,.grounded
            dec a
            ld (p_coyote),a
.grounded:  call move_x
            call move_y
            call check_env
            jp anim_player

; run_accel: steer p_vx toward the stick (ground: brisk, air: gentle)
run_accel:
            ld a,(in_now)
            ld hl,(p_vx)
            bit IN_B_RIGHT,a
            jr nz,.right
            bit IN_B_LEFT,a
            jr nz,.left
            ; no stick: slow down
            ld de,DEC_G
            ld a,(p_state)
            or a
            jr z,.dec
            ld de,ACC_A/2
.dec:       bit 7,h
            jr nz,.decn
            or a
            sbc hl,de
            jr nc,.st
            ld hl,0
            jr .st
.decn:      add hl,de
            bit 7,h
            jr nz,.st
            ld hl,0
            jr .st
.right:     xor a
            ld (p_face),a
            call .acc
            add hl,de
            ld de,MAXV
            jr .clamp_hi
.left:      ld a,1
            ld (p_face),a
            call .acc
            or a
            sbc hl,de
            ld de,-MAXV
            ; clamp low: if hl < -MAXV -> -MAXV
            ld a,h
            bit 7,a
            jr z,.st
            push hl
            or a
            sbc hl,de
            pop hl
            jp p,.st
            ex de,hl
            jr .st
.clamp_hi:  bit 7,h
            jr nz,.st
            push hl
            or a
            sbc hl,de
            pop hl
            jr c,.st
            ex de,hl
.st:        ld (p_vx),hl
            ret
.acc:       ld de,ACC_G
            ld a,(p_state)
            or a
            ret z
            ld de,ACC_A
            ret

; ---------------------------------------------------------------------
; move_x: apply p_vx, stop at walls
move_x:
            ld hl,(p_x)
            ld de,(p_vx)
            ld a,d
            or e
            ret z
            add hl,de
            ld (p_nx),hl
            ld a,h                  ; new pixel x
            bit 7,d
            jr nz,.left
            add a,1                 ; right edge = x + 1
            ld d,a
            call wall_hit
            jr z,.ok
            ; push back: x = cell*4 - 2, keep sub-pixel 0
            ld a,d
            and $FC
            sub 2
            ld h,a
            ld l,$FF
            ld (p_x),hl
            jr .stop
.left:      sub 2                   ; left edge = x - 2
            ld d,a
            call wall_hit
            jr z,.ok
            ld a,d
            and $FC
            add a,6
            ld h,a
            ld l,0
            ld (p_x),hl
.stop:      ld hl,0
            ld (p_vx),hl
            ld a,1
            ld (p_push),a
            ret
.ok:        ld hl,(p_nx)
            ld (p_x),hl
            xor a
            ld (p_push),a
            ret

; wall_hit: column D, the hit box rows -> NZ if any is solid
wall_hit:
            ld a,(p_y+1)
            sub HBOX_H
            ld e,a
            call is_solid
            ret nz
            ld a,(p_y+1)
            sub 7
            ld e,a
            call is_solid
            ret nz
            ld a,(p_y+1)
            sub 4
            ld e,a
            call is_solid
            ret nz
            ld a,(p_y+1)
            dec a
            ld e,a
            jp is_solid

; ---------------------------------------------------------------------
; move_y: apply p_vy; land on tops, bump heads
move_y:
            ld a,(p_state)
            or a
            jp nz,.air
            ; on the ground: still something to stand on?
            ld a,(p_on)
            or a
            jr z,.cells
            call obj_support
            ret nz
.cells:     ld a,(p_y+1)
            ld e,a
            call feet_stand
            jp nz,crumble_check
            ld a,ST_AIR             ; walked off an edge: coyote time
            ld (p_state),a
            ld a,COYOTE
            ld (p_coyote),a
            ld hl,0
            ld (p_vy),hl
            ret
.air:       ld hl,(p_y)
            ld de,(p_vy)
            add hl,de
            ld (p_ny),hl
            bit 7,d
            jr nz,.up
            ; falling: did the feet cross the top of a cell?
            ld a,(p_y+1)            ; old feet row
            dec a
            and $FC
            ld c,a
            ld a,h
            dec a
            and $FC
            cp c
            jr z,.fall_obj          ; same cell row: nothing new under us
            add a,0                 ; A = top of the new cell row
            ld e,a
            push de
            call feet_stand
            pop de
            jr z,.fall_obj
            ; landed
            ld a,e
            ld h,a
            ld l,0
            ld (p_y),hl
            ld hl,(p_vy)
            ld a,h
            cp 1
            jr c,.soft
            ld a,5
            ld (p_land),a
            ld hl,sfx_land
            xor a
            call sfx
.soft:      ld hl,0
            ld (p_vy),hl
            xor a
            ld (p_state),a
            ld (p_coyote),a
            ld (p_on),a
            jp landed_on
.fall_obj:  call obj_land
            ret nz
.fall_ok:   ld hl,(p_ny)
            ld (p_y),hl
            ret
.up:        ; rising: head row = new y - HBOX_H
            ld a,h
            sub HBOX_H
            ld e,a
            ld a,(p_x+1)
            sub 2
            ld d,a
            push de
            call is_solid
            pop de
            ld b,a                  ; left blocked?
            ld a,d
            add a,3
            ld d,a
            push bc
            push de
            call is_solid
            pop de
            pop bc
            ld c,a                  ; right blocked?
            or b
            jr z,.fall_ok
            ; corner correction: only one side blocked -> slide round it
            ld a,b
            or a
            jr z,.nudge_r
            ld a,c
            or a
            jr nz,.bonk
            ; left blocked only: nudge right if within 2 px
            ld a,(p_x+1)
            sub 2
            and 3
            cp 2
            jr c,.bonk
            ld a,(p_x+1)
            add a,2
            ld (p_x+1),a
            jr .fall_ok
.nudge_r:   ; right blocked only: nudge left
            ld a,(p_x+1)
            inc a
            and 3
            cp 2
            jr nc,.bonk
            ld a,(p_x+1)
            sub 2
            ld (p_x+1),a
            jr .fall_ok
.bonk:      ld a,e                  ; head cell row bottom
            and $FC
            add a,4+HBOX_H
            ld h,a
            ld l,0
            ld (p_y),hl
            ld hl,0
            ld (p_vy),hl
            ret

; feet_stand: E = row just below the feet -> NZ if either foot column stands
feet_stand:
            ld a,(p_x+1)
            sub 2
            ld d,a
            push de
            call is_stand
            pop de
            ret nz
            ld a,d
            add a,3
            ld d,a
            jp is_stand

; landed_on / crumble_check: rotten boards under Kit start to give way
landed_on:
crumble_check:
            ld a,(cr_t)
            or a
            ret nz
            ld a,(p_x+1)
            ld d,a
            ld a,(p_y+1)
            ld e,a
            call ctype
            cp C_CRUMBLE
            ret nz
            ld (cr_idx),hl          ; (cell left HL at the cell)
            ld a,20
            ld (cr_t),a
            ld hl,sfx_crack
            ld a,1
            jp sfx

; crumble_tick: the boards go (three cells), the mine shows behind
crumble_tick:
            ld a,(cr_t)
            or a
            ret z
            dec a
            ld (cr_t),a
            ret nz
            ld hl,(cr_idx)
            dec hl
            ld b,3
.c:         push bc
            push hl
            ld a,(hl)
            and C_TYPE
            cp C_CRUMBLE
            jr nz,.n
            ld (hl),C_EMPTY
            ld de,COLL
            or a
            sbc hl,de
            call bd_cell
.n:         pop hl
            inc hl
            pop bc
            djnz .c
            ld hl,sfx_land
            ld a,2
            jp sfx

; ---------------------------------------------------------------------
; check_env: water, hazards, room exits
check_env:
            ; body centre cell
            ld a,(p_x+1)
            ld d,a
            ld a,(p_y+1)
            sub 5
            ld e,a
            call ctype
            cp C_SPIKE
            jp z,player_die
            cp C_LAVA
            jp z,player_die
            cp C_SAND               ; swallowed by the quicksand
            jp z,player_die
            cp C_WATER
            jr nz,.nw
            ld a,ST_SWIM
            ld (p_state),a
            ld hl,(p_vy)
            sra h
            rr l
            sra h
            rr l
            ld (p_vy),hl
            ld hl,sfx_splash
            ld a,1
            call sfx
.nw:        ; feet cell (spikes on the floor)
            ld a,(p_y+1)
            dec a
            ld e,a
            ld a,(p_x+1)
            ld d,a
            call ctype
            cp C_SPIKE
            jp z,player_die
            jp check_exits

; check_exits: walked or fell off an edge of the room
check_exits:
            ld a,(p_x+1)
            cp 128
            jr c,.y
            cp 192
            ld a,0                  ; left (x went negative)
            jr nc,.go
            ld a,1                  ; right
            jr .go
.y:         ld a,(p_y+1)
            cp 128
            jr nc,.upx              ; feet above the top: up
            cp PF_ROWS+12
            ret c
            ld a,3                  ; down
            jr .go
.upx:       ld a,2
.go:        inc a
            ld (exit_dir),a
            ret

; ---------------------------------------------------------------------
; try_climb: up/down pressed on something climbable
try_climb:
            ld a,(p_x+1)
            ld d,a
            ld a,(in_now)
            and IN_UP
            jr z,.down
            ld a,(p_y+1)
            sub 6
            ld e,a
            call ctype
            cp C_LADDER
            jr z,.grab
            cp C_LADTOP
            jr z,.grab
            ret
.down:      ld a,(p_state)
            or a
            ret nz                  ; only from the ground
            ld a,(p_y+1)
            ld e,a
            call ctype
            cp C_LADTOP
            jr z,.grabd
            cp C_LADDER
            ret nz
.grabd:     ld a,(p_y+1)            ; step onto the ladder below
            add a,2
            ld (p_y+1),a
.grab:      ld a,(p_x+1)            ; snap to the middle of the cell
            and $FC
            add a,2
            ld (p_x+1),a
            xor a
            ld (p_x),a
            ld a,ST_CLIMB
            ld (p_state),a
            ld hl,0
            ld (p_vx),hl
            ld (p_vy),hl
            ret

climb_tick:
            ; jump off sideways
            ld a,(p_jbuf)
            or a
            jr z,.nj
            ld a,(in_now)
            and IN_LEFT|IN_RIGHT
            jr z,.nj
            xor a
            ld (p_jbuf),a
            ld hl,-JUMPV*3/4
            ld (p_vy),hl
            ld a,ST_AIR
            ld (p_state),a
            ld a,1
            ld (p_jcut),a
            ld hl,MAXV
            ld a,(in_now)
            and IN_LEFT
            jr z,.jr
            ld hl,-MAXV
            ld a,1
            ld (p_face),a
            jr .js
.jr:        xor a
            ld (p_face),a
.js:        ld (p_vx),hl
            ret
.nj:        ld a,(in_now)
            and IN_UP
            jr z,.dn
            ; up: is there ladder above the hands?
            ld a,(p_x+1)
            ld d,a
            ld a,(p_y+1)
            sub 11
            ld e,a
            call ctype
            cp C_LADDER
            jr z,.goup
            cp C_LADTOP
            jr z,.goup
            ; ladder ends: step off on top if the feet reached a top
            ld a,(p_y+1)
            and 3
            jr nz,.goup             ; finish the cell first
            ld a,(p_y+1)
            ld e,a
            call feet_stand
            jr z,.goup
            xor a
            ld (p_state),a
            ret
.goup:      ld hl,(p_y)
            ld de,-CLIMBV
            add hl,de
            ld (p_y),hl
            ld hl,p_anim
            inc (hl)
            jp check_exits
.dn:        ld a,(in_now)
            and IN_DOWN
            jr z,.still
            ld a,(p_x+1)
            ld d,a
            ld a,(p_y+1)
            ld e,a
            call ctype
            cp C_LADDER
            jr z,.godn
            cp C_LADTOP
            jr z,.godn
            ; bottom of the ladder: stand if there is ground, else drop
            ld a,(p_y+1)
            ld e,a
            call feet_stand
            ld a,ST_GROUND
            jp nz,.set
            ld a,ST_AIR
.set:       ld (p_state),a
            ret
.godn:      ld hl,(p_y)
            ld de,CLIMBV
            add hl,de
            ld (p_y),hl
            ld hl,p_anim
            inc (hl)
            jp check_exits
.still:     ret

; ---------------------------------------------------------------------
swim_tick:
            ; slow, floaty: the stick moves in all directions, fire strokes up
            ld a,(in_now)
            ld hl,0
            bit IN_B_RIGHT,a
            jr z,.l
            ld hl,MAXV*2/3
            ld b,a
            xor a
            ld (p_face),a
            ld a,b
.l:         bit IN_B_LEFT,a
            jr z,.v
            ld hl,-MAXV*2/3
            ld b,a
            ld a,1
            ld (p_face),a
            ld a,b
.v:         ld (p_vx),hl
            ld hl,$0028             ; sink slowly
            bit IN_B_DOWN,a
            jr z,.u
            ld hl,$0070
.u:         bit IN_B_UP,a
            jr z,.f
            ld hl,-$0070
.f:         ld a,(p_jbuf)
            or a
            jr z,.sv
            xor a
            ld (p_jbuf),a
            ld hl,-$0100            ; a stroke
.sv:        ld (p_vy),hl
            call move_x
            ; vertical with simple blocking
            ld hl,(p_y)
            ld de,(p_vy)
            add hl,de
            ld a,h
            ld (p_ny),hl
            bit 7,d
            jr nz,.sup
            ld e,a
            call feet_stand
            jr nz,.anim
            jr .sok
.sup:       sub HBOX_H
            ld e,a
            ld a,(p_x+1)
            ld d,a
            call is_solid
            jr nz,.anim
.sok:       ld hl,(p_ny)
            ld (p_y),hl
.anim:      ld hl,p_anim
            inc (hl)
            ; still in water?  (body centre)
            ld a,(p_x+1)
            ld d,a
            ld a,(p_y+1)
            sub 5
            ld e,a
            call ctype
            cp C_WATER
            jp z,check_exits
            ; out of the water: a little hop onto the bank
            ld a,ST_AIR
            ld (p_state),a
            ld hl,-$00E0
            ld (p_vy),hl
            jp check_exits

; ---------------------------------------------------------------------
player_die:
            ld a,(p_invuln)           ; just respawned: a moment's grace
            or a
            ret nz
player_die_now:                       ; (a pit kills even then)
            ld a,(p_state)
            cp ST_DEAD
            ret z
            ld a,(deaths)           ; counted for the ending
            cp 99
            jr nc,.cap
            inc a
            ld (deaths),a
.cap:       ld a,ST_DEAD
            ld (p_state),a
            ld a,70
            ld (p_dtime),a
            xor a
            ld (p_rope),a
            ld hl,0
            ld (p_vx),hl
            ld (p_vy),hl
            ld hl,sfx_die
            ld a,3
            jp sfx

; dead_tick: Kit crumples where he is (or drops to the ground, or out of a pit)
dead_tick:
            ld hl,p_dtime
            dec (hl)
            jr nz,.on
            ld a,1
            ld (respawn),a
            ret
.on:        ld a,(hl)
            cp 50
            ld a,FR_DEAD0
            jr nc,.fr
            ld a,FR_DEAD1
.fr:        ld (p_frame),a
            ld a,(p_y+1)              ; nothing under him: fall
            cp PF_ROWS+4
            ret nc
            ld e,a
            call feet_stand
            ret nz
            ld hl,(p_vy)
            ld de,GRAV
            add hl,de
            ld (p_vy),hl
            ld de,(p_y)
            add hl,de
            ld (p_y),hl
            ret
rope_tick:
            ld a,(in_new)
            and IN_FIRE
            ret z
            xor a
            ld (p_jbuf),a
            ld a,(p_rope)
            dec a
            ld (p_rope_was),a
            call rope_letgo
            ld ix,OBJS
            ld a,(p_rope_was)
            or a
            jr z,.h
            ld b,a
            ld de,OB_SIZE
.s:         add ix,de
            djnz .s
.h:         jp hook_release

; ---------------------------------------------------------------------
; anim_player: choose the frame
anim_player:
            ld a,(p_land)
            or a
            jr z,.nl
            dec a
            ld (p_land),a
            ld a,FR_LAND
            jp .set
.nl:        ld a,(p_state)
            or a
            jp nz,.air
            ; on the ground
            ld hl,(p_vx)
            ld a,h
            or l
            jp z,.idle
            xor a
            ld (p_idle),a
            ld a,(p_push)
            or a
            jp z,.run
            ld a,(p_anim)
            inc a
            ld (p_anim),a
            and 16
            ld a,FR_PUSH0
            jp z,.set
            inc a
            jp .set
.run:       ; advance the run cycle by distance: |vx| accumulates
            bit 7,h
            jp z,.pos
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
.pos:       ld de,(p_runacc)
            add hl,de
            ld (p_runacc),hl
            ld a,h
            srl a
            srl a                   ; a step every 4 pixels
.mod6:      cp 6
            jr c,.r6
            sub 6
            jr .mod6
.r6:        add a,FR_RUN0
            ld hl,p_frame           ; a footstep as each foot comes down
            cp (hl)
            jp z,.set
            cp FR_RUN0
            jp z,.step
            cp FR_RUN3
            jp nz,.set
.step:      push af
            ld hl,sfx_step
            xor a
            call sfx
            pop af
            jp .set
.idle:      ld hl,p_idle
            inc (hl)
            ld a,(hl)
            cp 200
            jr c,.i1
            ld (hl),100
.i1:        and 63
            cp 60
            ld a,FR_BLINK
            jp nc,.set
            ld a,(hl)
            and 32
            ld a,FR_IDLE0
            jp z,.set
            ld a,FR_IDLE1
            jp .set
.air:       cp ST_AIR
            jp nz,.other
            ld a,(p_vy+1)
            bit 7,a
            ld a,FR_JUMP
            jp nz,.set
            ld a,FR_FALL
            jp .set
.other:     cp ST_CLIMB
            jr nz,.o1
            ld a,(p_anim)
            and 8
            ld a,FR_CLIMB0
            jp z,.set
            inc a
            jp .set
.o1:        cp ST_ROPE
            jr nz,.o2
            ld a,(in_now)
            and IN_LEFT|IN_RIGHT
            ld a,FR_HANG
            jp z,.set
            ld a,FR_SWING
            jp .set
.o2:        cp ST_SWIM
            jr nz,.o3
            ld a,(p_anim)
            and 16
            ld a,FR_SWIM0
            jp z,.set
            ld a,FR_SWIM1
            jp .set
.o3:        ld a,(p_dtime)
            cp 40
            ld a,FR_DEAD0
            jp nc,.set
            ld a,FR_DEAD1
.set:       ld (p_frame),a
            ret
