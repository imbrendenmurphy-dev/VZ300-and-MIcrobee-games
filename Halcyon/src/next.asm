; Loads the other program over the one that is running.  Itself loaded to BUF; A = 0 the sea, 1 the land, 2 fishing and the chart
            include "../build/const.inc"
SPI         equ $39
SPICS       equ $38
VARS        equ $7B88
r_lba       equ VARS+52
r_sdhc      equ VARS+56
r_sub       equ VARS+57
r_last      equ VARS+58
r_n         equ VARS+60
r_sect      equ VARS+61
            org $6000
            ld sp,$7FF0
            ld hl,($4002)           ; what the start-up found out: the card's kind, a joystick
            ld (kept),hl
            ld c,a
            ld a,l
            ld (r_sdhc),a
            ld a,c
            or a
            ld hl,MAINU
            jr z,.go
            ld hl,LANDPU
            dec a
            jr z,.go
            ld hl,EXTRAPU
.go:        ld de,$4000
            ld b,4
            xor a
            call r_load
            jr c,.go0
            ld hl,(kept)
            ld ($4002),hl
            jp $4004
.go0:       jr .go0
kept:       dw 0
            include "load.asm"
            assert $ <= $6800
