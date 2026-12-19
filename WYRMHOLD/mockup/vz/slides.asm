; WYRMHOLD mockup slideshow: shows the key frames in hires (128x64, colour set 0),
; each for about 4 seconds.  Frames are copied to video RAM in two halves, each
; during field blanking, so there is no snow.
LATCH   equ $6800
VRAM    equ $7000
NFRAMES equ 6
HOLD    equ 200             ; fields per frame

        org $8000
start:  di
        ld sp,$7F00
        ld a,$09            ; hires, colour set 0, speaker bits opposite
        ld (LATCH),a
loop:   ld hl,frames
        ld b,NFRAMES
next:   push bc
        call vwait
        ld de,VRAM
        ld bc,1024
        ldir                ; top half
        call vwait
        ld bc,1024
        ldir                ; bottom half
        push hl
        ld b,HOLD
hold:   call vwait
        djnz hold
        pop hl
        pop bc
        djnz next
        jr loop

; wait for the start of field sync (bit 7 of the latch goes low)
vwait:  ld a,(LATCH)
        rla
        jr nc,vwait         ; still in sync: wait for it to end
vw2:    ld a,(LATCH)
        rla
        jr c,vw2
        ret

frames:
