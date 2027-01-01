; =====================================================================
;  UPSHOT: the start-up program, sectors 1 to PSECS of UPSHOT.DAT.  UPSHOT.VZ (stub.asm) loads it.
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
EXTS        equ $E800
MAXEXT      equ 330             ; to $EFBC: the ball's pictures are at $F000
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
            ld hl,picture           ; the loading screen: it stays until the show begins
            ld de,$A000
.p:         ld a,(hl)
            inc hl
            bit 7,a
            jr nz,.back
            ld c,a
            ld b,0
            inc bc
            ldir
            jr .p
.back:      and 127
            add a,3
            ld c,a
            ld a,(hl)
            inc hl
            or a
            jr z,.pend
            push hl
            ld b,a
            ld a,e
            sub b
            ld l,a
            ld a,d
            sbc a,0
            ld h,a
            ld b,0
            ldir
            pop hl
            jr .p
.pend:      ld hl,$A400             ; 512 bytes a field, out of the beam's way; the lower half first: it does not show yet
            ld de,VRAM+1024
            call half
            ld hl,$A000
            ld de,VRAM
            call blank
            ld a,8
            ld (LATCH),a
            call quarter
            call blank
            call quarter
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

half:       call blank
            call quarter
            call blank
quarter:    ld bc,512
            ldir
            ret
; until the beam leaves the picture
blank:      ld a,(LATCH)
            rlca
            jr nc,blank
.w:         ld a,(LATCH)
            rlca
            jr c,.w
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
            call text_page          ; (the picture may be there)
            pop hl
            call say
            jr $
            include "pcard.asm"
            include "load.asm"
            include "../build/boot.inc"
r_tick:     ret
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
