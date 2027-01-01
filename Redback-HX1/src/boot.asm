; =====================================================================
;  REDBACK: the start-up program, sectors 1 to PSECS of REDBACK.DAT.  REDBACK.VZ (stub.asm) loads it.
;  Finds the file's pieces on the card, loads the resident part (res.asm) and starts the film.
; =====================================================================
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
FILE0       equ $7F00           ; the file's first sector, from the stub
VARS        equ $7B88
STACK       equ $7FF0
SECBUF      equ $B800
PICBUF      equ $C000
EXTS        equ $F000
MAXEXT      equ 327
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
            xor a                   ; the picture one looks at meanwhile
            ld hl,LOADU
            ld de,PICBUF
            ld b,1
            call r_load
            call nc,picture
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
            jp RES+4

text_page:  call picture.sync
            ld hl,VRAM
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
            call text_page
            pop hl
            call say
            jr $
; In field sync only, or it snows: first what text mode does not show, then over to the picture and the rest
picture:    ld hl,PICBUF+1024
            ld de,VRAM+1024
            ld bc,1024
            call .part
            ld hl,PICBUF+512
            ld de,VRAM+512
            ld bc,512
            call .part
            call .sync
            ld a,$09
            ld (LATCH),a
            ld hl,PICBUF
            ld de,VRAM
            ld bc,512
            ldir
            ret
.part:      call .sync
            ldir
            ret
.sync:      ld a,(LATCH)            ; low while it lasts: wait for the start of one
            rlca
            jr nc,.sync
.s2:        ld a,(LATCH)
            rlca
            jr c,.s2
            ret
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
r_odd       equ VARS+57
r_last      equ VARS+58
