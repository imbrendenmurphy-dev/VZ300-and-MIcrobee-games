; input.asm - the keyboard (through the 6545's light pen, as the boot ROM does it) and the joystick
K_A         equ 1
K_B         equ 2
K_D         equ 4
K_E         equ 5
K_M         equ 13
K_N         equ 14
K_Q         equ 17
K_S         equ 19
K_W         equ 23
K_X         equ 24
K_Z         equ 26
K_COMMA     equ 44
K_ESC       equ 48
K_RET       equ 52
K_SPACE     equ 55
K_UP        equ 56
K_DOWN      equ 58
K_LEFT      equ 59
K_RIGHT     equ 62
KN_FIRE     equ 1
KN_L        equ 2
KN_R        equ 4
KN_D        equ 8
KN_M        equ 16
KN_E        equ 32
KN_S        equ 64
KN_ESC      equ 128

; key: A = key -> NZ if it is held.  (The latch on port 0Bh is on meanwhile.)
key:        ld c,a
            ld a,1 : out (P_ROM),a
            ld a,18 : out (P_CA),a : ld a,c : rrca : rrca : rrca : rrca : and 3 : out (P_CD),a
            ld a,19 : out (P_CA),a : ld a,c : rlca : rlca : rlca : rlca : and $F0 : out (P_CD),a
            ld a,16 : out (P_CA),a : in a,(P_CD)            ; clear the light pen
            ld a,31 : out (P_CA),a : out (P_CD),a           ; test it
            ld b,0
.w:         in a,(P_CA) : bit 7,a : jr nz,.d
            djnz .w
.d:         and $40
            ld a,0 : out (P_ROM),a : ret

joy:        in a,(P_JOY) : cpl : and $8F : ld e,a : and 15 : cp 15 : ld a,e : ret nz
            xor a : ret                     ; all four at once: nothing plugged in

; read_keys: the menus' keys -> k_now, k_new (just pressed)
read_keys:  call joy : ld e,0
            bit 7,a : jr z,.j1 : set 0,e
.j1:        bit 2,a : jr z,.j2 : set 1,e
.j2:        bit 3,a : jr z,.j3 : set 2,e
.j3:        ld hl,menukeys : call scan
            ld a,(k_now) : cpl : and e : ld (k_new),a
            ld a,e : ld (k_now),a : ret
scan:       ld a,(hl) : cp 255 : ret z
            inc hl : call key : jr z,.n
            ld a,(hl) : or e : ld e,a
.n:         inc hl : jr scan
menukeys:   db K_SPACE,KN_FIRE, K_RET,KN_FIRE, K_M,KN_L|KN_M, K_LEFT,KN_L, K_COMMA,KN_R, K_RIGHT,KN_R, K_D,KN_D, K_E,KN_E, K_S,KN_S, K_ESC,KN_ESC, 255

; anykey: SPACE, RETURN or fire held -> NZ
anykey:     call joy : and $80 : ret nz
            ld a,K_SPACE : call key : ret nz
            ld a,K_RET : jp key

; readin: the fight's keys -> cmd, cmdh.  0 back, 1 forward, 2 punch, 3 kick, 4 stance, 5 bow, 6 guard; height 0 high 1 mid 2 low
; One button: fire punches, with forward it kicks, with back it guards; up and down aim.
readin:     call joy : ld d,1 : ld e,0
            bit 0,a : jr z,.j1 : dec d
.j1:        bit 1,a : jr z,.j2 : inc d
.j2:        bit 7,a : jr z,.move
            bit 3,a : jr nz,.kick
            bit 2,a : jr nz,.guard
            set 2,e : jr .keys
.kick:      set 3,e : jr .keys
.guard:     set 6,e : jr .keys
.move:      bit 2,a : jr z,.j3 : set 0,e
.j3:        bit 3,a : jr z,.keys : set 1,e
.keys:      ld hl,fightkeys
.l:         ld a,(hl) : cp 255 : jr z,.done
            inc hl : push de : call key : pop de : jr z,.n
            ld a,(hl) : or e : ld e,a : inc hl : ld a,(hl) : inc hl
            cp 3 : jr nc,.l
            ld d,a : jr .l
.n:         inc hl : inc hl : jr .l
.done:      ld a,(prevst) : ld b,a : ld a,e : and $10 : ld (prevst),a       ; SPACE counts once
            ld a,b : or a : jr z,.st
            res 4,e
.st:        ld a,e : ld (cmd),a : ld a,d : ld (cmdh),a : ret
fightkeys:  db K_M,$01,9, K_LEFT,$01,9, K_COMMA,$02,9, K_RIGHT,$02,9, K_SPACE,$10,9, K_N,$40,9, K_B,$20,9
            db K_Q,$04,0, K_W,$08,0, K_A,$04,1, K_S,$08,1, K_Z,$04,2, K_X,$08,2, 255

; ---------------------------------------------------------------------
; idle_field: a field of sound, nothing else
idle_field: call aud_tick : jp wait_vb
wait_up:    call idle_field : call read_keys : ld a,(k_now) : or a : jr nz,wait_up
            ret
; wait_key: BC fields or until fire or RETURN is pressed -> NZ if it was
wait_key:   push bc : call idle_field : call read_keys : pop bc
            ld a,(k_new) : and KN_FIRE : ret nz
            dec bc : ld a,b : or c : jr nz,wait_key
            ret
