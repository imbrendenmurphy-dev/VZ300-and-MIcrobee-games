; =====================================================================
;  input.asm - the keyboard (through the 6545's light pen, as the boot ROM
;  does it), the joystick, the demo's recording
; =====================================================================
K_C         equ 3
K_M         equ 13
K_W         equ 23
K_X         equ 24
K_ESC       equ 48
K_RET       equ 52
K_SPACE     equ 55

; key: A = key -> NZ if it is held.  (The latch on port 0Bh is on meanwhile.)
key:        ld c,a
            ld a,1
            out (P_ROM),a
            ld a,18
            out (P_CA),a
            ld a,c
            rrca
            rrca
            rrca
            rrca
            and 3
            out (P_CD),a
            ld a,19
            out (P_CA),a
            ld a,c
            rlca
            rlca
            rlca
            rlca
            and $F0
            out (P_CD),a
            ld a,16                 ; clear the light pen
            out (P_CA),a
            in a,(P_CD)
            ld a,31                 ; test it
            out (P_CA),a
            out (P_CD),a
            ld b,0
.w:         in a,(P_CA)
            bit 7,a
            jr nz,.d
            djnz .w
.d:         and $40
            ld a,0
            out (P_ROM),a
            ret

; read_input: the keys and the stick -> in_now, in_new (newly pressed)
read_input: ld a,(demo_mode)
            or a
            jp nz,demo_input
read_real:  in a,(P_JOY)
            cpl
            ld e,a
            and 15
            cp 15                   ; all four at once: nothing plugged in
            jr nz,.j
            ld e,0
            xor a
.j:         bit 7,e
            jr z,.nf
            or IN_FIRE
.nf:        ld e,a
            ld hl,keymap
.k:         ld a,(hl)
            cp 255
            jr z,.done
            inc hl
            call key
            jr z,.n
            ld a,(hl)
            or e
            ld e,a
.n:         inc hl
            jr .k
.done:      ld a,(in_now)
            cpl
            and e
            ld (in_new),a
            ld a,e
            ld (in_now),a
            jp walk_input
; up down left right fire pause: arrows, Q A O P, Z X, SPACE M, RETURN
keymap:     db 56,1, 17,1, 58,2, 1,2, 59,4, 15,4, 26,4, 62,8, 16,8, 24,8, 55,16, 13,16, 52,32, 255

; next_input: another tick with the same keys
next_input: ld a,(demo_mode)
            or a
            jr nz,demo_input
            xor a
            ld (in_new),a
; walk_input: the ending: Kit walks out into the valley by himself
walk_input: ld a,(auto_walk)
            or a
            ret z
            dec a
            ld (auto_walk),a
            jr nz,.w
            inc a
            ld (ending),a
.w:         ld a,IN_RIGHT
            ld (in_now),a
            xor a
            ld (in_new),a
            ret

; demo_input: the recording: (bits, ticks) ..., 0,0 ends it
demo_input: ld a,(demo_poll)        ; a real key ends it (one look every 8 ticks)
            inc a
            ld (demo_poll),a
            and 7
            jr nz,.nk
            call read_real
            ld a,(in_now)
            ld (demo_quit),a
            ld a,(demo_held)        ; (a key still down from before doesn't)
            or a
            jr z,.nk
            ld a,(demo_quit)
            ld (demo_held),a
            xor a
            ld (demo_quit),a
.nk:        ld a,(demo_cnt)
            or a
            jr nz,.same
            ld hl,(demo_ptr)
            ld a,(hl)
            ld (demo_bits),a
            inc hl
            ld a,(hl)
            inc hl
            ld (demo_ptr),hl
            or a
            jr nz,.go
            inc a
            ld (demo_quit),a
            ret
.go:        ld (demo_cnt),a
            ld hl,demo_bits
            ld a,(demo_last)
            cpl
            and (hl)
            ld (in_new),a
            jr .set
.same:      xor a
            ld (in_new),a
.set:       ld hl,demo_cnt
            dec (hl)
            ld a,(demo_bits)
            ld (in_now),a
            ld (demo_last),a
            ret

; wait_up: until everything is let go
wait_up:    call idle_field
            call read_real
            ld a,(in_now)
            or a
            jr nz,wait_up
            ret
; idle_field: a field of sound, nothing else
idle_field: call wait_vb
            xor a
            ld (fields),a
            jp aud_tick
; wait_fire: until fire or RETURN is pressed afresh
wait_fire:  call wait_up
.w:         call idle_field
            call read_real
            ld a,(in_new)
            and IN_FIRE|IN_PAUSE
            jr z,.w
            ret
; pause_fields: BC fields, or until fire / RETURN.  NZ = something was pressed
pause_fields:
            push bc
            call idle_field
            call read_real
            pop bc
            ld a,(in_new)
            and IN_FIRE|IN_PAUSE
            ret nz
            dec bc
            ld a,b
            or c
            jr nz,pause_fields
            ret
