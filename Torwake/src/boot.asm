; =====================================================================
;  TORWAKE: the start-up program, sectors 1 to PSECS of TORWAKE.DAT.  TORWAKE.VZ (stub.asm) loads it.
;  Finds the file's pieces on the card, loads main.asm at $4000 and starts it.
; =====================================================================
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
FILE0       equ $7F00           ; the file's first sector, from the stub
VARS        equ $7B88
STACK       equ $7FF0
SECBUF      equ $B800
EYES        equ $9000           ; to $AFFF
EXTS        equ $F800
MAXEXT      equ 341             ; to $FFFD, and the end mark
            org $8000
start:      di
            ld sp,STACK
            ld hl,VARS
            ld de,VARS+1
            ld bc,95
            xor a
            ld (hl),a
            ldir
            call text_page
            ld hl,s_load
            call say
            ld hl,(FILE0)
            ld (filelba),hl
            ld hl,(FILE0+2)
            ld (filelba+2),hl
            ld a,3                  ; the DOS is done: its 10K and the upper 18K are ours
            out ($37),a
            call card_type
            jp c,e_card
            ld hl,EXTS
            ld (extbase),hl
            call find_extents
            jp c,e_frag
            ld hl,(extend)
            ld (hl),$FF
            inc hl
            ld (hl),$FF
            ld a,(sdhc)
            ld (r_sdhc),a
            ld hl,EXTS
            ld (r_last),hl
            xor a                   ; the picture: an eye, asleep, and how it opens (tools/scenes1.py: loading)
            ld hl,LOADU
            ld de,EYES
            ld b,4
            call r_load
            jp c,e_card
            ld hl,EYES
            call show
            ld a,$18                ; buff, cyan, magenta, orange
            ld (LATCH),a
            xor a
            ld hl,RESU
            ld de,RES
            ld b,RESN
            call r_load
            jp c,e_card
            ld hl,(RES)             ; is it the one this was built with?
            ld de,IDENT
            or a
            sbc hl,de
            jp nz,e_old
            ld a,(sdhc)
            ld (RES+2),a
            ld b,75                 ; a moment to look at it; any key cuts that short
            call hold
            ld hl,EYES+2048
            call show
            ld b,4
            call hold
            ld hl,EYES+4096
            call show
            ld b,4
            call hold
            ld hl,EYES+6144
            call show
            ld b,40
            call hold
            jp RES+4

show:       push hl                 ; a picture to the screen
            call sync
            pop hl
            ld de,VRAM
            call .half              ; in two halves, each inside one blanking: no specks
            push hl
            push de
            call sync
            pop de
            pop hl
.half:      ld bc,1024
            ldir
            ret
hold:       push bc                 ; B fields, or none while a key is down
            call sync
            pop bc
            ld a,(LATCH)            ; (every row of keys at once)
            cpl
            and $3F
            ret nz
            djnz hold
            ret
sync:       ld a,(LATCH)            ; until the next field sync begins
            rla
            jr nc,sync
.on:        ld a,(LATCH)
            rla
            jr c,.on
            ret

text_page:  ld hl,VRAM
            ld de,VRAM+1
            ld bc,511
            ld (hl),$80
            ldir
            ld hl,s_title
            ld de,VRAM+32*5
            ld bc,32
            ldir
            xor a
            ld (LATCH),a
            ret
say:        ld de,VRAM+32*9
            ld bc,32
            ldir
            ret
e_card:     ld hl,s_ecard
            jr fatal
e_frag:     ld hl,s_efrag
            jr fatal
e_old:      ld hl,s_eold
fatal:      push hl
            call text_page          ; (there may be a picture)
            pop hl
            call say
            jr $
            include "pcard.asm"
            include "load.asm"
            include "../build/boot.inc"
bootend:
filelba     equ VARS
lba         equ VARS+4
sdhc        equ VARS+8
extbase     equ VARS+10
extend      equ VARS+12
exlba       equ VARS+14
part        equ VARS+18
fat0        equ VARS+22
data0       equ VARS+26
upc         equ VARS+30
spclog      equ VARS+31
clus        equ VARS+32
nclus       equ VARS+36
fatsec      equ VARS+40
unit        equ VARS+44
fat16       equ VARS+46
fatsz       equ VARS+48
r_lba       equ VARS+52
r_sdhc      equ VARS+56
r_sub       equ VARS+57
r_last      equ VARS+58
r_n         equ VARS+60
r_sect      equ VARS+61
