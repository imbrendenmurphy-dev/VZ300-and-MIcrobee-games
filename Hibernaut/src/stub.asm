; =====================================================================
;  HIBERNAU.VZ: a one-sector start (from the silly season demo, SILLY.VZ), because VZDOS 2.32 loads only the first
;  sector of a file right when the file is more than 8 GB into the card
;  (it loses the top of the sector number going on to the next one).
;  VZDOS still finds HIBERNAU.DAT's first sector; this reads the player that
;  follows it (sectors 1 to PSECS, all in the file's first cluster) itself,
;  with the whole sector number, checks it and runs it.
; =====================================================================
VRAM        equ $7000
SPI         equ $39
SPICS       equ $38
DOS_OPEN    equ $5F00
DOS_FIRST   equ $5F03
DOS_BUFPTR  equ $FB80
DOS_STAT1   equ $FB03
DOS_STAT2   equ $FB05
DOS_LBA     equ $FB06
DOSBUF      equ $F800
PLAYER      equ $8000
STACK       equ $7FF0
base        equ $7F00               ; the DAT's first sector (4 bytes): the player takes it from here
lba         equ $7F04               ; the sector being read (4 bytes)
sdhc        equ $7F08

            org $7B00               ; clear of BASIC's variables, which the DOS still uses while it loads this
            di
            ld sp,STACK
            ld hl,DOSBUF
            ld (DOS_BUFPTR),hl
            xor a                   ; (it may still say 1 from loading this)
            ld (DOS_STAT1),a
            ld hl,s_file
            ld a,1
            call DOS_OPEN
            di
            ld hl,e_file
            ld a,(DOS_STAT1)
            cp 1
            jp nz,fail
            ld a,(DOS_STAT2)
            cp 1
            jp z,fail
            ld a,1
            call DOS_FIRST
            di
            ld sp,STACK
            call card_type
            ld hl,e_card
            jp c,fail
            ; The DOS keeps only the low 24 bits of the sector number at $FB06, but it did read the DAT's first
            ; sector right, into DOSBUF: try each top byte until the card's sector there is the same.
            ld hl,DOS_LBA
            ld de,base
            ld bc,3
            ldir
            xor a
            ld (base+3),a
.try:       ld hl,(base)
            ld (lba),hl
            ld hl,(base+2)
            ld (lba+2),hl
            call fix_lba
            ld a,$51
            call command
            call token
            jr c,.next
            ld de,DOSBUF
            ld bc,0                 ; B = 0: 256 pairs, C = differences
.cmp:       call spi_in
            ex de,hl
            xor (hl)
            or c
            ld c,a
            inc hl
            ex de,hl
            call spi_in
            ex de,hl
            xor (hl)
            or c
            ld c,a
            inc hl
            ex de,hl
            djnz .cmp
            call spi_in
            call spi_in
            ld a,c
            or a
            jr z,.found
.next:      ld hl,base+3
            inc (hl)
            jr nz,.try
            ld hl,e_card
            jp fail
.found:
            ld de,PLAYER
            ld c,1                  ; sector 1 of the DAT on
.sec:       ld hl,(base)            ; lba = base + C, all 32 bits
            ld a,l
            add a,c
            ld l,a
            ld a,h
            adc a,0
            ld h,a
            ld (lba),hl
            ld hl,(base+2)
            ld a,l
            adc a,0
            ld l,a
            ld a,h
            adc a,0
            ld h,a
            ld (lba+2),hl
            call fix_lba
            ld a,$51                ; CMD17: read one block
            call command
            call token
            ld hl,e_card
            jp c,fail
            ld b,0                  ; 512 bytes
.byte:      call spi_in
            ld (de),a
            inc de
            call spi_in
            ld (de),a
            inc de
            djnz .byte
            call spi_in             ; the CRC
            call spi_in
            inc c
            ld a,c
            cp PSECS+1
            jr nz,.sec
            ld a,1
            out (SPICS),a
            ld hl,PLAYER            ; is it the player this was built with?
            ld bc,PSIZE
            ld e,0
.sum:       ld a,e
            add a,(hl)
            ld e,a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.sum
            ld a,e
            cp PSUM
            ld hl,e_old
            jp z,PLAYER
fail:       ld de,VRAM+32*3         ; HL = the message, in screen codes, 0 at the end
.l:         ld a,(hl)
            or a
            jr z,$
            ld (de),a
            inc hl
            inc de
            jr .l

spi_in:     ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            in a,(SPI)
            ret
token:      ld hl,0                 ; C = no data (about 1 s); keeps BC, DE
.l:         call spi_in
            cp $FE
            ret z
            dec hl
            ld a,h
            or l
            jr nz,.l
            scf
            ret
command:    push af                 ; command A with (lba): deselect, clock, select as the DOS does
            ld a,1
            out (SPICS),a
            ld a,$FF
            out (SPI),a
            nop
            ld a,3
            out (SPICS),a
            pop af
            out (SPI),a
            nop
            ld a,(lba+3)
            out (SPI),a
            nop
            ld a,(lba+2)
            out (SPI),a
            nop
            ld a,(lba+1)
            out (SPI),a
            nop
            ld a,(lba)
            out (SPI),a
            nop
            ld a,1
            out (SPI),a
            nop
            ret
card_type:  ld hl,0                 ; CMD58: block (SDHC) or byte addressed?  C = no answer
            ld (lba),hl
            ld (lba+2),hl
            ld a,$7A
            call command
            ld b,20
.l:         call spi_in
            or a
            jr z,.got
            djnz .l
            scf
            ret
.got:       call spi_in
            and $40
            ld (sdhc),a
            call spi_in
            call spi_in
            call spi_in
            or a
            ret
fix_lba:    ld a,(sdhc)             ; byte-addressed cards want the sector number times 512 (keeps BC, DE)
            or a
            ret nz
            push de
            ld hl,(lba)
            ld a,(lba+2)
            ld d,a
            ld a,h                  ; lba << 8
            ld e,a
            ld a,l
            add a,a
            ld h,a                  ; then << 1
            ld l,0
            rl e
            rl d
            ld (lba),hl
            ld (lba+2),de
            pop de
            ret

s_file:     db 34,"HIBERNAU",34,0
            include "../build/stub.inc"
            assert $ <= $7B00 + 512 - 24      ; HIBERNAU.VZ must stay one sector
