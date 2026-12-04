; VZ joystick interface: port 2E selects stick 1, 2D its arm button.
joy_read:
        ld a,(joy_on)
        or a
        ret z
        push bc
        in a,($2d)
        cpl
        and $1f
        jr z,.arm
        ld a,8
.arm:   ld (joy_sw2),a
        in a,($2e)
        cpl
        and 31
        ld b,a
        and 3
        add a,a
        add a,a
        ld c,a
        ld a,b
        and 12
        rrca
        rrca
        or c
        ld c,a
        ld a,b
        and 16
        or c
        pop bc
        ret
joy_toggle:
        ld a,(joy_on)
        xor 1
        ld (joy_on),a
        ld hl,on_text
        ret nz
        ld (joy_sw2),a
        ld hl,off_text
        ret

