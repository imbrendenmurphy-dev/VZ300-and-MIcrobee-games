; Field sync and the SD card: V-MAX's stream.asm (proven on a real VZ300), with speaker ticks built in.
; Changed here: a picture is read into one straight 2K buffer, or wherever (rdest) says.
; The speaker lives in the other register set, so a tick costs 52 T and disturbs only A:
;   HL' phase   DE' what to add each tick   C' $21 (speaker), $06 (cassette socket) or $27, or 0 for silence   B' the latch byte at rest
; A tick comes about every 1,000 T while reading.  The two speaker bits must always be opposite.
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
.l:         ld b,a                  ; a speaker tick every 32 bytes
            and 31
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

; Read unit A:HL (2048 bytes) into BUF.  C = failed.
read_unit:  call read_begin
            jp read_end
; Ask the card for unit A:HL: it can get it ready while we do something else.
read_begin: push af
            ld a,(pend)
            or a
            jr z,.idle
            push hl                 ; another one was asked for and never read
            call quiet
            pop hl
.idle:      pop af
            call r_unit
            ld a,4
            ld (r_n1),a
            xor a
            ld (r_n2),a
r_ask:      ld a,$52                ; CMD18: read blocks until told to stop
            call command
            ld a,1
            ld (pend),a
            ret
read_end:   xor a
            ld (pend),a
            ld hl,BUF
            ld a,(r_n1)
            ld b,a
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
            ld a,(r_n2)             ; the rest lies elsewhere on the card?
            or a
            jr nz,.more
            call stop
            or a
            ret
.more:      ld b,a
            xor a
            ld (r_n2),a
            push bc
            push hl
            call stop
            ld hl,(r_lba2)
            ld (r_lba),hl
            ld hl,(r_lba2+2)
            ld (r_lba+2),hl
            ld a,$52
            call command
            pop hl
            pop bc
            jr .block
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
