; Reading the SD card and following a file through the FAT: from V-Max (stream.asm).
; one byte from the card -> A
spi_in:     ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            in a,(SPI)
            ret

; Wait for the start-of-data mark.  C = timed out (about 1 s).
token:      ld hl,0
.l:         call spi_in
            cp $FE
            ret z
            dec hl
            ld a,h
            or l
            jr nz,.l
            scf
            ret

; End a multi-block read and wait until the card is ready.
stop:       ld hl,0
            ld (lba),hl
            ld (lba+2),hl
            ld a,$4C                ; CMD12
            call send
            ld b,10                 ; a stray byte, then the reply
.r:         call spi_in
            djnz .r
            ld hl,$C000
.busy:      call spi_in
            inc a
            ret z
            inc hl
            ld a,h
            or l
            jr nz,.busy
            ret

; Command A with (lba): deselect, clock, select as the DOS does, then send.
command:    push af
            ld a,1
            out (SPICS),a
            ld a,$FF
            out (SPI),a
            nop
            ld a,3
            out (SPICS),a
            pop af
send:       out (SPI),a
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

; CMD58: block-addressed (SDHC) or byte-addressed card?  C = no answer.
card_type:  ld hl,0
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

; byte-addressed cards want the sector number times 512
fix_lba:    ld a,(sdhc)
            or a
            ret nz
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
            ret

crc:        ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            out (SPI),a
            nop
            nop
            nop
            ret
