; VZ joystick interface, both sticks (active low: 1 up, 2 down, 4 left, 8 right, 16 a button).
; On a real VZ300 a stick's own port ($2E, $2B) misses a plain up or down, and sees them only
; along with left or right. The directions are on $2C, and $29 and $23 for joystick 2. Buttons:
; fire $2E / $2B, arm $2D / $27, bit 4 alone, as the other bits can show the stick.
; A = the K_ bits; joy_sw2 = 8 if an arm button is down. Keeps BC, DE, HL.
joy_read:
        ld a,(joy_on)
        or a
        ret z
        push bc
        in a,($2d)
        ld b,a
        in a,($27)
        and b
        cpl
        and 16
        rrca                            ; 16 -> 8
        ld (joy_sw2),a
        in a,($2e)
        ld b,a
        in a,($2b)
        and b
        cpl
        and 16
        ld c,a
        in a,($2c)
        ld b,a
        in a,($29)
        and b
        ld b,a
        in a,($23)
        and b
        cpl
        and 15
        cp 15                           ; all four at once: no interface
        jr nz,.dirs
        xor a
.dirs:  ld b,a                          ; up, down to bits 2, 3; left, right to bits 0, 1
        add a,a
        add a,a
        and 12
        or c
        ld c,a
        ld a,b
        rrca
        rrca
        and 3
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

