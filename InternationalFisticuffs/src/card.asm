; ============================================================================
;  THE SD CARD, read directly (from V-Max, Wyrmhold and Superbikes).
;  VZDOS only finds FISTDATA.DAT; from then on every sector is read here with
;  its whole 32-bit number, following the file through the FAT.  Always
;  visible; must sit in the first 3K (the part FISTICUF.VZ loads).
; ============================================================================
SPI      equ $39
SPICS    equ $38
EXTS     equ $7800              ; the file's unbroken runs: dw first unit, dd sector
MAXEXT   equ 120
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
            ld hl,EXTS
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
            ld de,UNITS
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
            jr nc,.walk
            ld a,1                  ; a very scattered file: no room to note where the
            ld (pieces),a           ; rest is.  Only the voices and the film are out there
.done:      or a
            ret

add_extent: ld hl,EXTS         ; DE = first unit, (exlba)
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

; ---- variables (in the program itself: the others are cleared at start-up)
lba:        ds 4
sdhc:       ds 1
filelba:    ds 4
exlba:      ds 4
extend:     ds 2
part:       ds 4
fat16:      ds 1
fatsz:      ds 4
fat0:       ds 4
data0:      ds 4
upc:        ds 1
spclog:     ds 1
clus:       ds 4
nclus:      ds 4
fatsec:     ds 4
unit:       ds 2
pieces:     db 0                    ; 1: no voices, no film
cur_ext:    ds 2
sl_sec:     ds 2
ls_map:     ds 1
ls_try:     ds 1

; sec_lba: HL = sector of the file -> (lba), ready to send, and (cur_ext)
sec_lba:    ld (sl_sec),hl
            srl h
            rr l
            srl h
            rr l
            ld b,h
            ld c,l                  ; its unit (4 sectors)
            ld hl,EXTS
.n:         push hl                 ; the run so far
            ld de,6
            add hl,de
            ld de,(extend)
            or a
            sbc hl,de
            jr nc,.last
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            dec hl
            ex de,hl                ; HL = the next run's first unit
            or a
            sbc hl,bc
            jr z,.take
            jr nc,.last
.take:      pop hl
            ex de,hl
            jr .n
.last:      pop hl
            ld (cur_ext),hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            ex de,hl
            add hl,hl
            add hl,hl
            ex de,hl
            ld hl,(sl_sec)
            or a
            sbc hl,de
            ex de,hl                ; DE = sectors into the run
            pop hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ex de,hl
            add hl,bc
            jr nc,.nc
            inc de
.nc:        ld (lba),hl
            ld (lba+2),de
            jp fix_lba

; load_secs: HL = first sector of the file, B = how many, DE = where to,
; A = the mapping to write under.  Leaves the game's mapping in.  C = failed.
; Interrupts may stay on (the card waits for us, never the other way round).
load_secs:  ld (ls_map),a
.s:         push bc
            push hl
            push de
            ld a,4
            ld (ls_try),a
.again:     push hl
            call sec_lba
            ld a,$51
            call command
            call token
            pop hl
            jr nc,.go
            ld a,(ls_try)
            dec a
            ld (ls_try),a
            jr nz,.again
            pop de
            pop hl
            pop bc
            scf
            ret
.go:        ld a,(ls_map)
            out ($37),a
            pop hl                  ; where to
            ld bc,SPI               ; B = 0: 256 at a time
            ld a,$FF
.b1:        out (SPI),a
            ini
            jr nz,.b1
.b2:        out (SPI),a
            ini
            jr nz,.b2
            call crc
            ld a,7                  ; (MAP_H1)
            out ($37),a
            ex de,hl
            pop hl
            inc hl
            pop bc
            djnz .s
            ld a,1
            out (SPICS),a
            or a
            ret

; run_len: is the film (or a voice) in one unbroken run?  HL = first sector,
; DE = last sector -> Z if so.  Leaves (lba) at the first.
one_run:    push hl
            ex de,hl
            call sec_lba
            ld hl,(cur_ext)
            ex (sp),hl
            call sec_lba
            ld hl,(cur_ext)
            pop de
            or a
            sbc hl,de
            ret

; boot1: the first 3K is in: find the rest of the file, load the rest of the
; always-visible program, and start.
boot1:      di
            ld sp,$7EF0
            ld hl,($7F00)
            ld (filelba),hl
            ld hl,($7F02)
            ld (filelba+2),hl
            ld a,($7F08)
            ld (sdhc),a
            call find_extents
            jr c,.bad
            ld hl,S_LOW2
            ld de,$8C00
            ld b,N_LOW2
            ld a,1
            call load_secs
            ld a,1
            out ($37),a
            jp nc,boot
.bad:       ld hl,.msg
            ld de,$7000+32*3
            ld bc,27
            ldir
.h:         jr .h
.msg:       db 6,9,19,20,4,1,20,1,46,4,1,20,96,3,1,14,14,15,20,96,2,5,96,18,5,1,4
