; Field sync and the SD card: V-MAX's stream.asm (proven on a real VZ300), with speaker ticks built in.
; Changed here: a sector is a piece of the land, 16 bytes by 32 rows, and is laid straight into its place on a canvas.
; The speaker lives in the other register set, so a tick costs 52 T and disturbs only A:
;   HL' phase   DE' what to add each tick   C' $21, or 0 for silence   B' the latch byte at rest
; A tick comes about every 1,000 T while reading (1.3: twice as often as before; the notes were rough).  The two speaker bits must always be opposite.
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
; The same where the time between two varies: A = the time since the last one in units of 128 T.  The tone moves on by that much, so its
; pitch is right on the whole, and the speaker is set each time 16 units are full (DE' is for 8, the 1,000 T of the read loop).  Keeps all but A
tickv:      push hl
            ld hl,tickac
            add a,(hl)
            cp 16
            jr c,.not
            cp 224                  ; (we are ahead)
            jr nc,.not
.more:      exx
            add hl,de
            add hl,de
            exx
            inc hl                  ; (tickn)
            inc (hl)
            dec hl
            sub 16
            cp 16
            jr nc,.more
            ld (hl),a
            pop hl
            exx
            ld a,h
            add a,a
            sbc a,a
            and c
            xor b
            ld (LATCH),a
            exx
            ret
.not:       ld (hl),a               ; (nothing to change yet)
            pop hl
            ret
tickac:     db 0                    ; the time the tone has been told of and that is not used yet
tickn:      db 0                    ; the sixteens used since the last picture
tktold:     db 0                    ; and what else it was told (units, the low byte)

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
; Three read loops.  Each byte is one OUT of $FF, which clocks the card, then one IN.
;  0  OUT (n),A / INI            27 T a byte
;  1  OUT (n),A / NOP / INI      31 T
;  2  like the DOS               62 T
; GENREAD: two rows of 16 bytes, DE added after each, then a speaker tick.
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
            ld b,2
.row:       push bc
            ld b,16
.e:         push bc
            push hl
            ld c,(hl)
            ld b,0
            inc hl
            ldir
            pop hl
            pop bc
            djnz .e
            ld a,$19                ; ADD HL,DE
            ld (de),a
            inc de
            pop bc
            djnz .row
            ld hl,tickcode
            ld bc,TICKLEN
            ldir
            ld a,$C9
            ld (de),a
            ret
readers:    dw rd0,rd1,rd2
rd0:        db 4,$D3,SPI,$ED,$A2
rd1:        db 5,$D3,SPI,$00,$ED,$A2
rd2:        db 12,$3E,$FF,$D3,SPI,0,0,0,0,$DB,SPI,$77,$23

; Ask the card for sector A:HL and those after it: it can get them ready while we do something else.  Map 3 only (the list of pieces).
read_begin: push af
            ld a,(pend)
            or a
            jr z,.idle
            push hl                 ; another one was asked for and never read
            call quiet
            pop hl
.idle:      pop af
            call r_sec
            ld a,$52                ; CMD18: read blocks until told to stop
            call command
            ld a,1
            ld (pend),a
            ret
; The next sector to HL, 16 bytes at a time, DE between them.  C = failed.  -> HL after it
read_sector:
            push hl
            push de
            call token
            pop de
            pop hl
            ret c
            ld b,16
.part:      push bc
            ld bc,SPI
            ld a,$FF
            call GENREAD
            pop bc
            ld a,b
            and 3
            dec a
            call z,pollkeep         ; (or a sync goes by unseen, and the picture waits for the next)
            djnz .part
            ld b,128
            call tell
            call pollfs
            call crc
            or a
            ret
; Unit A:HL (2K) into BUF.  C = failed.
read_unit:  call unit_ask
unit_get:   ld hl,BUF
            ld de,0
            ld b,4
.s:         push bc
            call read_sector
            pop bc
            jr c,.fail
            djnz .s
            call read_stop
            or a
            ret
.fail:      call read_stop
            scf
            ret
unit_ask:   add hl,hl
            rla
            add hl,hl
            rla
            jr read_begin
read_stop:  xor a
            ld (pend),a
            jp stop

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

; Nothing may be left asked for when somebody else talks to the card (go_film, sc_save): a card in the middle of a multi-block
; read ignores every command but CMD12 and goes on sending pictures, which would then be taken for a program.
; And CMD12 may not follow straight after CMD18: a card still answering one command does not hear the next (a real VZ300 showed
; it: the name page and the stage menu ran into the film that was still coming).  So a block is read first, as always in flight.
quiet:      ld a,(pend)
            or a
            ret z
            xor a
            ld (pend),a
            call token
            ld bc,514               ; the block and its checksum
.b:         call spi_in
            dec bc
            ld a,b
            or c
            jr nz,.b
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

lba         equ r_lba

; Read the test pattern and compare its checksum.  Z = good.
check_pattern:
            xor a
            ld hl,PATU
            call read_unit
            jr nc,.ok
            or 1
            ret
.ok:        ld hl,BUF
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
