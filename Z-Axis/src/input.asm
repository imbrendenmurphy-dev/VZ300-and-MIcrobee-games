; =====================================================================
;  input.asm - keyboard and joysticks (from XIBALBA)
;  Q climb, A dive, O left, P right (also Z / X), SPACE or M fire,
;  RETURN pause.  Either joystick.
; =====================================================================

read_input:
            ld e,0
            ld a,($68FE)            ; row 0: T W - E Q R  (Q = bit 4)
            bit 4,a
            jr nz,.n1
            set 0,e
.n1:        ld a,($68FD)            ; row 1: G S CTRL D A F  (A = bit 4)
            bit 4,a
            jr nz,.n2
            set 1,e
.n2:        ld a,($68BF)            ; row 6: Y O RETURN I P U
            bit 1,a
            jr nz,.n3
            set 2,e
.n3:        bit 4,a
            jr nz,.n4
            set 3,e
.n4:        bit 2,a
            jr nz,.n5
            set 5,e
.n5:        ld a,($68EF)            ; row 4: N . - , SPACE M
            and $30
            cp $30
            jr z,.n6
            set 4,e
.n6:        ld a,($68FB)            ; row 2: B X SHIFT C Z V
            bit 4,a
            jr nz,.n7
            set 2,e
.n7:        bit 1,a
            jr nz,.n8
            set 3,e
.n8:        call joy_read
            or e
            ld e,a
            ld a,(inv_ctl)          ; pull back to climb: swap up and down
            or a
            jr z,.n9
            ld a,e
            and 3
            jr z,.n9
            cp 3
            jr z,.n9
            ld a,e
            xor 3
            ld e,a
.n9:        ld a,(in_now)
            cpl
            and e
            ld (in_new),a
            ld a,e
            ld (in_now),a
            ret

; key_i: Z if I is held (the title: pull back to climb, on / off)
key_i:
            ld a,($68BF)
            bit 3,a
            ret

; key_s: Z if S is held (sound on/off)
key_s:
            ld a,($68FD)
            bit 1,a
            ret

; any_key: NZ if anything is pressed
any_key:
            ld a,($6800)
            and $3F
            cp $3F
            ret nz
            call joy_read
            and IN_FIRE
            ret

; both sticks (ports: directions $2C / $29, fire $2E / $2B, arm $2D / $27)
joy_read:
            ld a,(joyok)
            or a
            ret z
            push bc
            push de
            ld b,0
            ld c,$2C
            in d,(c)
            ld c,$29
            in a,(c)
            and d
            and $0F
            ld e,a
            ld c,$2E
            in d,(c)
            ld c,$2B
            in a,(c)
            and d
            ld c,$2D
            in d,(c)
            and d
            ld c,$27
            in d,(c)
            and d
            and $10
            or e
            cpl
            and $1F
            pop de
            pop bc
            ret

joy_detect:
            ld b,8
            ld c,$FF
.l:         in a,($2E)
            and c
            ld c,a
            in a,($2D)
            and c
            ld c,a
            in a,($2C)
            and c
            ld c,a
            djnz .l
            ld a,c
            and $1F
            cp $1F
            ld a,1
            jr z,.ok
            xor a
.ok:        ld (joyok),a
            ret

