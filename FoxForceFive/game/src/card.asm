; Field sync and the SD card: V-MAX's stream.asm (proven on a real VZ300), with speaker ticks built in.
; Changed here: a picture is read into one straight 2K buffer.
; The speaker lives in the other register set, so a tick costs 52 T and disturbs only A:
;   HL' phase   DE' what to add each tick   C' $21, or 0 for silence   B' the latch byte at rest
; A tick comes about every 1,950 T while reading.  The two speaker bits must always be opposite.
TICKLEN     equ 11
tickcode:   exx
            add hl,de
            ld a,h
            add a,a
            sbc a,a
            and c
            xor b
            ld (LATCH),a
            exx
            ret                     ; (not copied)
            assert $-tickcode == TICKLEN+1
tick2:      exx
            add hl,de
            exx
            jr tickcode

; ---------------------------------------------------------------- field sync
; NZ if field sync has begun since the last call.  Uses A, B, C.
pollfs:     ld a,(LATCH)
            rlca
            sbc a,a                 ; 0 during field sync
            ld b,a
            ld a,(fslast)
            ld c,a
            ld a,b
            ld (fslast),a
            cpl
            and c
            ret z
            ld a,(fields)
            inc a
            ld (fields),a
            ret

; ---------------------------------------------------------------- SD card
; Three read loops.  Each byte is one OUT of $FF, which clocks the card,
; then one IN.
;  0  OUT (C),D / INI            28 T a byte
;  1  OUT (C),D / NOP / INI      32 T
;  2  like the DOS               55 T
gen_read:   ld a,(rmode)
            add a,a
            ld e,a
            ld d,0
            ld hl,readers
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld de,GENREAD
            ld a,128
.l:         ld b,a                  ; a speaker tick every 64 bytes
            and 63
            ld a,b
            jr nz,.no
            push hl
            ld hl,tickcode
            ld bc,TICKLEN
            ldir
            pop hl
.no:        push hl
            ld c,(hl)
            ld b,0
            inc hl
            ldir
            pop hl
            dec a
            jr nz,.l
            ld a,$C9
            ld (de),a
            ret
readers:    dw rd0,rd1,rd2
rd0:        db 4,$ED,$51,$ED,$A2
rd1:        db 5,$ED,$51,$00,$ED,$A2
rd2:        db 11,$7A,$D3,SPI,0,0,0,0,$DB,SPI,$77,$23

; Read unit HL (2048 bytes) into BUF.  C = failed.
read_unit:  call read_begin
            jp read_end
; Ask the card for unit HL: it can get it ready while we do something else.
read_begin: ld a,(pend)
            or a
            jr z,.idle
            push hl                 ; another one was asked for and never read
            call stop
            pop hl
.idle:      call unit_lba
            ld a,$52                ; CMD18: read blocks until told to stop
            call command
            ld a,1
            ld (pend),a
            ret
read_end:   xor a
            ld (pend),a
            ld hl,BUF
            ld b,4
.block:     push bc
            push hl
            call token
            pop hl
            jr c,.fail
            ld b,4
.part:      push bc
            ld bc,SPI
            ld d,$FF
            call GENREAD
            call pollfs
            pop bc
            djnz .part
            call crc
            pop bc
            djnz .block
            call stop
            or a
            ret
.fail:      pop bc
            call stop
            scf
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

; one byte from the card -> A
spi_in:     ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            in a,(SPI)
            ret

; Wait for the start-of-data mark.  C = timed out (about 0.7 s).
token:      ld hl,$C000
.l:         call spi_in
            cp $FE
            ret z
            call pollfs
            inc hl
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
            call pollfs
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
            ld bc,512
.l:         call spi_in
            ld (hl),a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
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
.bpb:       ld hl,(SECBUF+22)       ; FAT16? then trust the file is in one piece
            ld a,h
            or l
            ret nz                  ; (carry is clear)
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
            ld de,(SECBUF+36)
            add hl,de
            ld (data0),hl
            ld hl,(data0+2)
            ld de,(SECBUF+38)
            adc hl,de
            ld (data0+2),hl
            djnz .fats
            ld a,(SECBUF+13)        ; sectors per cluster: 4 or more, please
            ld c,a
            cp 4
            ret c
            rrca
            rrca
            and $3F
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
            push hl
            ld hl,(npics)
            ld de,HDR
            add hl,de
            ex de,hl
            pop hl
            or a
            sbc hl,de
            jr nc,.done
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
            jr z,.walk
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

add_extent: ld bc,EXTTOP-5          ; DE = first unit, (exlba)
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

next_clus:  ld hl,(clus)            ; FAT sector = clus >> 7
            ld de,(clus+2)
            ld b,7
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

; unit HL -> (lba), ready for the card.  Starts from the piece used last: a much broken file costs no time
unit_lba:   ex de,hl                ; DE = unit
            ld hl,(lastrun)
.back:      ld c,(hl)
            inc hl
            ld b,(hl)
            dec hl
            push hl
            ld h,d
            ld l,e
            or a
            sbc hl,bc
            pop hl
            jr nc,.fwd
            ld bc,-6
            add hl,bc
            jr .back
.fwd:       push hl
            ld bc,6
            add hl,bc
            ld c,(hl)               ; the next one's start ($FFFF after the last)
            inc hl
            ld b,(hl)
            ld h,d
            ld l,e
            or a
            sbc hl,bc
            pop hl
            jr c,.here
            ld bc,6
            add hl,bc
            jr .fwd
.here:      ld (lastrun),hl
            push hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld h,d
            ld l,e
            or a
            sbc hl,bc               ; units into this run
.found:     add hl,hl
            add hl,hl
            ex de,hl                ; DE = sectors into it
            pop hl
            inc hl
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a                  ; HL:BC = its first sector
            ex de,hl
            add hl,bc
            ld (lba),hl
            jr nc,.nc
            inc de
.nc:        ld (lba+2),de
            jp fix_lba

; Read the test pattern and compare its checksum.  Z = good.
check_pattern:
            ld hl,0
            call read_unit
            jr nc,.ok
            or 1
            ret
.ok:        ld de,DATA
            call buf_to
            ld hl,DATA
            ld bc,2048
            ld de,0                 ; E = sum, D = sum of sums
.l:         ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            ld hl,PATSUM
            or a
            sbc hl,de
            ret

; BUF -> 2048 bytes at DE
buf_to:     ld hl,BUF
            ld bc,2048
            ldir
            ret
