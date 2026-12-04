; STYLETST - bold and underline in the standard 32 x 16 text mode.  VIBED BY BPM 2026
; build.py fills in the @...@ parts (exact delays and the picture's 192 lines).
LATCH   equ $6800
FSREAD  equ $6FFF
KEYROW  equ $68EF           ; bit 4 SPACE, bit 3 ',', bit 2 '.'
VRAM    equ $7000
IM2TAB  equ $B500
IM2VEC  equ $B6B6
STACK   equ $B500

        org $8000
start:  di
        ld sp,STACK
        xor a
        ld (LATCH),a
        ld a,$40            ; light green
        ld (pol),a
        ld a,14
        ld (phase),a
        call setup
        ld hl,IM2TAB
        ld de,IM2TAB+1
        ld bc,256
        ld (hl),HIGH(IM2VEC)
        ldir
        ld a,$C3
        ld (IM2VEC),a
        ld hl,irq
        ld (IM2VEC+1),hl
        ld a,HIGH(IM2TAB)
        ld i,a
        im 2
wait:   ld sp,STACK
        ei
        halt                ; -> irq at field sync (0-3 T jitter)

irq:    ld sp,STACK         ; 10    (111 T here and 27 x 456 T below, as OCTOCHROME)
        push hl             ; 11
        pop hl              ; 10
        push hl             ; 11
        pop hl              ; 10
        push hl             ; 11
        pop hl              ; 10
        ld hl,LATCH         ; 10
        ld a,0              ; 7
        ld a,0              ; 7
        ld a,0              ; 7
        ld a,0              ; 7
        jp lead             ; 10 (taken off the delay below)
lead:
@LEAD@
        ; ---- the fine sync: one look at the end of field sync trims the jitter
        ld hl,(prep)        ; 16
        jp (hl)             ; 4
preb:
@P1@
        ld a,(FSREAD)       ; 13
        rla                 ; 4
        jp c,fs_hi          ; 10
        inc de              ; 6
        jp fs_join          ; 10
fs_hi:  nop                 ; 4
        jp fs_join          ; 10
fs_join: ld hl,(postp)      ; 16
        jp (hl)             ; 4
postb:  ld hl,LATCH         ; 10
@P2@
        ld c,0              ; 7   the three and the delay below: 30 x 456 T of border
        ld d,$10            ; 7
        ld e,0              ; 7
        jp $+3              ; 10 + 4 (make up for pop de / ld b,e / ld c,d / ret = 28)
@BORDER@
        ; ---- the picture: 192 lines of 228 T
@KERNEL@
        ; ---- line 310: 2 lines left.  A key costs a frame, so look quickly.
        ld a,(KEYROW)
        cpl
        and $1C
        jp z,nokey
        ld b,a
        ld a,(held)
        or a
        jp nz,wait
        ld a,b
        ld (held),a
        bit 4,a
        jr z,k1
        ld a,(pol)
        xor $40
        ld (pol),a
        jr k3
k1:     ld hl,phase
        bit 3,a
        jr z,k2
        dec (hl)
        dec (hl)
k2:     inc (hl)
        ld a,(hl)
        and 15
        ld (hl),a
k3:     call setup
        jp wait
nokey:  ld (held),a
        jp wait

setup:  ld hl,img           ; the page in light or dark green
        ld de,VRAM
        ld bc,512
        ld a,(pol)
        ld (s1+1),a
s0:     ld a,(hl)
s1:     xor 0
        ld (de),a
        inc hl
        inc de
        dec bc
        ld a,b
        or c
        jr nz,s0
        ld a,(pol)          ; the phase number
        ld c,a
        ld a,(phase)
        ld b,$30
        cp 10
        jr c,s2
        sub 10
        inc b
s2:     add a,$30
        xor c
        ld (VRAM+15*32+8),a
        ld a,b
        xor c
        ld (VRAM+15*32+7),a
        ld a,(phase)
        add a,a
        ld e,a
        ld d,0
        ld hl,pretab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld (prep),hl
        ld a,(phase)
        cpl
        and 15
        add a,a
        ld e,a
        ld hl,posttab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld (postp),hl
        ret
@PRE@
@POST@
pretab:
@PRETAB@
posttab:
@POSTTAB@
img:
@IMG@
pol:    db 0
phase:  db 0
held:   db 0
prep:   dw 0
postp:  dw 0
