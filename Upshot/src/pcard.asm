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

; Read sector (lba) into SECBUF, slowly.  C = failed.
read_sec:   call fix_lba
            ld a,$51
            call command
            call token
            ret c
            ld hl,SECBUF
            ld b,32                 ; (the same pause for the card as in spi_in, but no calls)
.l:         REPT 16
            ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            in a,(SPI)
            ld (hl),a
            inc hl
            ENDR
            dec b
            jp nz,.l
            call crc
            or a
            ret

; ---------------------------------------------------------------- where is the film on the card?
; Build the list of unbroken runs: dw first unit, dd sector.  C = too many.
find_extents:
            ld hl,(extbase)
            ld (extend),hl
            ld de,0
            ld hl,(filelba)
            ld (exlba),hl
            ld hl,(filelba+2)
            ld (exlba+2),hl
            call add_extent
            ; ---- the volume's layout
            ld hl,0
            ld (lba),hl
            ld (lba+2),hl
            ld (part),hl
            ld (part+2),hl
            call read_sec
            ret c
            ld hl,(SECBUF+11)
            ld de,512
            or a
            sbc hl,de
            jr z,.bpb
            ld hl,(SECBUF+$1BE+8)
            ld (part),hl
            ld (lba),hl
            ld hl,(SECBUF+$1BE+10)
            ld (part+2),hl
            ld (lba+2),hl
            call read_sec
            ret c
.bpb:       ld hl,(SECBUF+22)       ; sectors per FAT: FAT16 keeps it here, FAT32 at 36
            ld de,0
            ld a,h
            or l
            ld (fat16),a            ; (not 0: FAT16)
            jr nz,.f16
            ld hl,(SECBUF+36)
            ld de,(SECBUF+38)
.f16:       ld (fatsz),hl
            ld (fatsz+2),de
            ld hl,(part)            ; fat0 = part + reserved
            ld de,(SECBUF+14)
            add hl,de
            ld (fat0),hl
            ld hl,(part+2)
            ld de,0
            adc hl,de
            ld (fat0+2),hl
            ld hl,(fat0)            ; data0 = fat0 + fats * size
            ld (data0),hl
            ld hl,(fat0+2)
            ld (data0+2),hl
            ld a,(SECBUF+16)
            ld b,a
.fats:      ld hl,(data0)
            ld de,(fatsz)
            add hl,de
            ld (data0),hl
            ld hl,(data0+2)
            ld de,(fatsz+2)
            adc hl,de
            ld (data0+2),hl
            djnz .fats
            ld hl,(SECBUF+17)       ; FAT16's root folder comes before the data: entries / 16 sectors
            ld b,4
.rs:        srl h
            rr l
            djnz .rs
            ld de,(data0)
            add hl,de
            ld (data0),hl
            jr nc,.rnc
            ld hl,(data0+2)
            inc hl
            ld (data0+2),hl
.rnc:
            ld a,(SECBUF+13)        ; sectors per cluster: 8 or more, please (blocks are 4K)
            ld c,a
            cp 8
            ret c
            rrca
            rrca
            rrca
            and $1F
            ld (upc),a
            ld b,-1                 ; log2
.log:       inc b
            srl c
            jr nz,.log
            ld a,b
            ld (spclog),a
            ; ---- first cluster = (filelba - data0) / spc + 2
            ld hl,(filelba)
            ld de,(data0)
            or a
            sbc hl,de
            push hl
            ld hl,(filelba+2)
            ld de,(data0+2)
            sbc hl,de
            ex de,hl
            pop hl
.sh:        srl d
            rr e
            rr h
            rr l
            djnz .sh
            ld bc,2
            add hl,bc
            jr nc,.nc
            inc de
.nc:        ld (clus),hl
            ld (clus+2),de
            ld hl,$FFFF
            ld (fatsec),hl
            ld (fatsec+2),hl
            ld hl,0
            ld (unit),hl
            ; ---- follow the chain
.walk:      ld hl,(unit)
            ld a,(upc)
            ld e,a
            ld d,0
            add hl,de
            ld (unit),hl
            ld de,UNITS
            or a
            sbc hl,de
            jp nc,.done
            call next_clus
            ret c
            ld hl,(clus)            ; the one right after?
            ld de,1
            add hl,de
            ld (clus),hl
            jr nc,.nc2
            ld hl,(clus+2)
            inc hl
            ld (clus+2),hl
.nc2:       ld hl,(clus)
            ld de,(nclus)
            or a
            sbc hl,de
            jr nz,.jump
            ld hl,(clus+2)
            ld de,(nclus+2)
            or a
            sbc hl,de
            jp nz,.jump
            ; ---- FAT32: on through this FAT sector for as long as each cluster is followed by the next one
            ld a,(fat16)
            or a
            jp nz,.walk
            ld a,(clus)
            and 127
            jp z,.walk              ; (its entry is in the next sector)
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld bc,SECBUF
            add hl,bc
            neg
            add a,128
            ld b,a                  ; entries left in the sector
            ld c,0
            ld de,(clus)
.fast:      inc de
            ld a,d
            or e
            jr z,.fend              ; (64K clusters on: the slow way)
            ld a,(hl)
            cp e
            jr nz,.fend
            inc l
            ld a,(hl)
            cp d
            jr nz,.fend
            inc l
            ld a,(clus+2)
            cp (hl)
            jr nz,.fend
            inc hl
            ld a,(clus+3)
            xor (hl)
            and $0F
            jr nz,.fend
            inc hl
            inc c
            djnz .fast
.fend:      ld b,0                  ; C clusters on
            ld hl,(clus)
            add hl,bc
            ld (clus),hl
            ld a,c
            or a
            jp z,.walk
            ld b,a
            ld a,(upc)
            ld e,a
            ld d,0
            ld hl,(unit)
.fu:        add hl,de
            djnz .fu
            ld (unit),hl
            jp .walk
.jump:      ld hl,(nclus)
            ld (clus),hl
            ld de,(nclus+2)
            ld (clus+2),de
            ld bc,2                 ; exlba = data0 + (clus - 2) * spc
            or a
            sbc hl,bc
            jr nc,.nb
            dec de
.nb:        ld a,(spclog)
            ld b,a
.sl:        add hl,hl
            rl e
            rl d
            djnz .sl
            ld bc,(data0)
            add hl,bc
            ld (exlba),hl
            ld hl,(data0+2)
            adc hl,de
            ld (exlba+2),hl
            ld de,(unit)
            call add_extent
            jp nc,.walk
            ret
.done:      or a
            ret

add_extent: ld hl,(extbase)         ; DE = first unit, (exlba)
            ld bc,MAXEXT*6
            add hl,bc
            ld b,h
            ld c,l
            ld hl,(extend)
            or a
            sbc hl,bc
            ccf
            ret c
            add hl,bc
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ex de,hl
            ld hl,exlba
            ld bc,4
            ldir
            ld (extend),de
            or a
            ret

next_clus:  ld hl,(clus)            ; FAT sector = clus >> 7 (FAT16: >> 8)
            ld de,(clus+2)
            ld b,7
            ld a,(fat16)
            or a
            jr z,.s
            inc b
.s:         srl d
            rr e
            rr h
            rr l
            djnz .s
            push hl
            push de
            ld bc,(fatsec)
            or a
            sbc hl,bc
            jr nz,.load
            ex de,hl
            ld bc,(fatsec+2)
            or a
            sbc hl,bc
            jr z,.have
.load:      pop de
            pop hl
            push hl
            push de
            ld (fatsec),hl
            ld (fatsec+2),de
            ld bc,(fat0)
            add hl,bc
            ld (lba),hl
            ld hl,(fat0+2)
            adc hl,de
            ld (lba+2),hl
            call read_sec
            jr nc,.have
            pop de
            pop hl
            ret
.have:      pop de
            pop hl
            ld a,(fat16)
            or a
            jr nz,.h16
            ld a,(clus)
            and 127
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld de,SECBUF
            add hl,de
            ld de,nclus
            ld bc,4
            ldir
            or a
            ret
.h16:       ld a,(clus)             ; FAT16: two bytes an entry
            ld l,a
            ld h,0
            add hl,hl
            ld de,SECBUF
            add hl,de
            ld de,nclus
            ldi
            ldi
            xor a
            ld (nclus+2),a
            ld (nclus+3),a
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
