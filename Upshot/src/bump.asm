; ---------------------------------------------------------------- bumping the table: part of every table's own code (build.py), called once a picture while the ball is in play.
; Left, right or up, by stick or key.  A tap is a light bump, at once; held on for SHOVE pictures it becomes a shove.  Each costs some of what the table
; puts up with (nudged: down by one every second picture).  Over WARN: a warning.  Over TILT: dead flippers, kickbacks and saver until this ball is gone
SHOVE       equ 4
WARN        equ 90
TILT        equ 140
COST1       equ 45
COST2       equ 65                  ; (on top of the 45)
bump:       ld a,(tilted)
            or a
            ret nz
            ld hl,bheld
            ld a,(held)
            and $38
            jr nz,.on
            ld (hl),a
            ret
.on:        ld a,(pressed)
            and $38
            jr z,.still
            ld (hl),1
            ld (bway),a
            ld hl,light
            jr .push
.still:     ld a,(hl)
            or a
            ret z
            inc (hl)
            cp SHOVE
            ret nz
            ld (hl),0               ; once: let go before the next
            ld a,(bway)
            ld hl,hard
.push:      ld c,a                  ; which ways, as in (held)
            ld e,(hl)               ; its sound
            inc hl
            ld b,(hl)               ; its cost
            inc hl
            push bc
            push hl
            ld a,e
            call sfx
            pop hl
            pop bc
            bit 4,c
            call nz,.side
            inc hl
            inc hl
            inc hl
            inc hl
            bit 3,c
            call nz,.side
            inc hl
            inc hl
            inc hl
            inc hl
            ld e,(hl)               ; up the table: a little of it always, more for the stick up
            inc hl
            ld d,(hl)
            inc hl
            bit 5,c
            jr z,.v
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld hl,(camy)
            dec h
            ld (camy),hl
.v:         ld hl,(vy)
            call satadd
            ld (vy),hl
            ld hl,nudged
            ld a,(hl)
            add a,b
            ld (hl),a
            cp TILT
            jr nc,.tilt
            cp WARN
            ret c
            ld hl,s_warn
            ld a,30
            call say
            ld a,SND_WARN
            jp sfx
.side:      push hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            ld hl,(vx)
            call satadd
            ld (vx),hl
            pop hl
            ld e,(hl)               ; the view jumps the other way
            inc hl
            ld d,(hl)
            ld hl,(camx)
            add hl,de
            ld (camx),hl
            pop hl
            ret
.tilt:      ld (hl),0
            ld a,1                  ; until to_plunger
            ld (tilted),a
            xor a
            ld (saver),a
            ld a,(T_KICK)
            ld l,a
            ld h,HIGH(ONOFF)
            ld (hl),0
            inc hl
            ld (hl),0
            ld hl,s_tilt
            ld a,250
            call say
            ld a,SND_TILT
            jp sfx
light:      db SND_NUDGE,COST1
            dw U_LX,-160, -U_LX,160, U_LY,U_LUP
hard:       db SND_SHOVE,COST2
            dw U_HX,-320, -U_HX,320, U_HY,U_HUP
bheld:      db 0
bway:       db 0
s_warn:     txt "EASY ON THE TABLE!"
