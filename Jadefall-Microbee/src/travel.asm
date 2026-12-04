; do_exit: Kit left the room through edge exit_dir (1 left, 2 right, 3 up, 4 down)
do_exit:
            ld a,(exit_dir)
            dec a
            ld e,a
            ld d,0
            ld hl,rm_exit
            add hl,de
            ld a,(hl)
            or a
            jr nz,.go
            xor a
            ld (exit_dir),a
            ld a,e
            cp 3
            jp z,player_die_now     ; a pit (grace or not)
            ret
.go:        push af
            ld a,(p_state)
            cp ST_ROPE
            jr nz,.nr
            ld a,ST_AIR
            ld (p_state),a
.nr:        xor a
            ld (p_rope),a
            ld (p_on),a
            ld a,e
            or a
            jr nz,.r
            ld a,126                ; left: appear at the right edge
            ld (p_x+1),a
            jr .in
.r:         cp 1
            jr nz,.u
            ld a,1
            ld (p_x+1),a
            jr .in
.u:         cp 2
            jr nz,.d
            ld a,PF_ROWS-1
            ld (p_y+1),a
            jr .in
.d:         ld a,12
            ld (p_y+1),a
.in:        pop af
            call enter_room
            ld a,25                 ; half a second's grace in a new room
            ld (p_invuln),a
            ; respawn here if Kit dies in this room - but only from a footing
            ; in this room: the point is taken on the first tick he stands or
            ; climbs here (rs_check).  Die before that and it's the last room's.
            ld a,1
            ld (rs_pend),a
            ret
; rs_here: the respawn point is where Kit is now (standing or climbing)
rs_here:
            xor a
            ld (rs_pend),a
            ld a,(cur_room)
            ld (rs_room),a
            ld hl,(p_x)
            ld (rs_x),hl
            ld hl,(p_y)
            ld (rs_y),hl
            ld a,(p_state)
            ld (rs_state),a
            ret
; rs_check: a respawn point pending, and Kit on firm ground (not a platform)
; or a ladder?
rs_check:
            ld a,(p_state)
            cp ST_CLIMB
            jr z,rs_here
            or a
            ret nz
            ld a,(p_on)
            or a
            ret nz
            jr rs_here

; respawn_now: back to the respawn point
respawn_now:
            xor a
            ld (respawn),a
            ld (rs_pend),a
            call player_init
            ld a,100                ; two seconds of grace, blinking
            ld (p_invuln),a
            ld hl,(rs_x)
            ld (p_x),hl
            ld hl,(rs_y)
            ld (p_y),hl
            ld a,(rs_state)
            ld (p_state),a
            ld a,(rs_room)
            jp enter_room

; ---------------------------------------------------------------------

