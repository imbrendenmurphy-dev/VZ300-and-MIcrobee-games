; Field sync and the SD card: V-MAX's stream.asm (proven on a real VZ300), with speaker ticks built in.
; Changed here: a sector is a piece of the land, 16 bytes by 32 rows, and is laid straight into its place on a canvas.
; The speaker lives in the other register set, so a tick costs 43 T and disturbs only A:
;   HL' how far round the wave (H' of 256)   DE' how far on each tick   B' the page with the wave, as latch bytes ready to put out   C' scratch
; A tick is due every 512 T, WHATEVER the program is doing: 6,927 a second.  (tests/ticks.py finds the places that are left alone too long.)
; The two speaker bits: opposite = up or down, both 0 = in the middle.  So two voices of one level each can sound at the same time.
TICKLEN     equ 8
tickcode:   exx
            add hl,de
            ld c,h
            ld a,(bc)
            ld (LATCH),a
            exx
            assert $-tickcode == TICKLEN
; and a look at the sync (what follows is not copied): a picture that is ready must start within 900 T of it, or its last rows are still being written when the
; beam is back at the top.  So every tick looks
            ld a,(LATCH)
            rlca
            ret c
looked:     push bc
            call pollfs
            pop bc
            ret
; The same where the time between two varies: A = the time since the last one in units of 128 T.  Keeps all but A
tickv:      add a,0                 ; (the time left over: written in here)
tickac      equ $-1
            sub 4
            jr c,.not               ; (not yet)
            exx
.more:      add hl,de
            sub 4
            jr nc,.more
            add a,4
            ld (tickac),a
            ld c,h
            ld a,(bc)
            ld (LATCH),a
            exx
            ld a,(LATCH)
            rlca
            ret c
            jr looked
.not:       add a,4
            ld (tickac),a
looking:    ld a,(LATCH)            ; (only the look; all but A kept)
            rlca
            ret c
            jp looked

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
            cp 2
            jr c,.early
            ld a,(ready)            ; a picture is waiting for its turn: here it is
            or a
            jp nz,flip
            ld a,(fields)
.early:     dec a
            exx
            jr nz,.hush
            ld de,(half)            ; a field into the picture: the second half of its note
            ld a,(halfp)
            ld (curp),a
            ld b,a
            ld a,d
            or e
            exx
            ret nz
            exx
.hush:      xor a                   ; and after two silence: a picture that is late does not hold its note
            ld d,a
            ld e,a
            ld h,a
            ld l,a
            exx
            inc a
            ret

; ---------------------------------------------------------------- SD card
; Three read loops.  Each byte is one OUT of $FF, which clocks the card, then one IN.
;  0  OUT (n),A / INI            27 T a byte
;  1  OUT (n),A / NOP / INI      31 T
;  2  like the DOS               62 T
; GENREAD is made for the loop that works: so many bytes, a tick, a wait to make 512 T of it; and again.  The last of its waits leaves room
; for the 190 T between one call and the next.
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
            ld a,(hl)
            ld (rparts),a
            inc hl
            ld de,GENREAD
.slot:      ld a,(hl)               ; bytes
            inc hl
            or a
            jr z,.end
            ld b,a
            ld a,(hl)               ; NOPs
            inc hl
            push af
            push hl
            ld a,(rmode)
            ld hl,rd0
            or a
            jr z,.r
            ld hl,rd1
            dec a
            jr z,.r
            ld hl,rd2
.r:         push bc
            push hl
            ld c,(hl)
            ld b,0
            inc hl
            ldir
            pop hl
            pop bc
            djnz .r
            pop hl
            pop af
            push af
            push hl
            rla                     ; bit 7 of the second number: with a look at the sync (every other piece)
            jr nc,.nols
            ld hl,look
            ld bc,LOOKLEN
            ldir
.nols:      ld hl,tickcode
            ld bc,TICKLEN
            ldir
            ld a,$3E                ; LD A,$FF: the tick has left a sound in A, and that is what clocks the card.  Anything but $FF is heard as
            ld (de),a               ; a command: $08 over and over is a reset, and every read after it is refused (a real VZ300 showed it, 2026-12-25)
            inc de
            ld a,$FF
            ld (de),a
            inc de
            pop hl
            pop af
            and 127
            jr z,.slot
            ld b,a
            xor a
.nop:       ld (de),a
            inc de
            djnz .nop
            jr .slot
.end:       ld a,$C9
            ld (de),a
            ret
readers:    dw rs0,rs1,rs2
rs0:        db 2, 17,0, 16,128, 17,0, 16,128, 17,0, 16,128, 17,0, 16,128, 17,0, 16,128, 17,0, 16,128, 17,0, 16,128, 16,128, 9,0, 0
rs1:        db 4, 15,0, 14,128, 15,0, 14,128, 15,0, 14,128, 15,0, 14,128, 12,0, 0
rs2:        db 8, 7,6, 7,128, 7,6, 7,128, 7,6, 7,128, 7,6, 7,128, 8,0, 0
rparts:     db 8
look:       ld a,(LATCH)
            rlca
            call nc,looked
LOOKLEN     equ $-look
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
.idle:      ld a,4
            call tickv
            pop af
            call r_sec
            ld a,3
            call tickv
            ld a,$52                ; CMD18: read blocks until told to stop
            call command
            call tickcode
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
            call tickcode
            ld a,(rparts)
            ld b,a
.part:      push bc
            ld bc,SPI
            ld a,$FF
            call GENREAD
            call pollfs             ; (the ticks look only while there is a sync: that it is over must be seen too, or the next one is no news)
            pop bc
            ld a,h                  ; (a picture's own things always go to META, wherever the picture itself is made)
.meta:      cp HIGH(META)
            jr nz,.on
            ld h,HIGH(META)
.on:        djnz .part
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

crc:        ld a,2
            call tickv
            ld a,$FF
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
token:      ld hl,$E800
.l:         call spi_in
            cp $FE
            ret z
            call pollfs
            call spi_in
            cp $FE
            ret z
            call tickcode
            call spi_in
            cp $FE
            ret z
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
            call tickcode
            ld b,10                 ; a stray byte, then the reply
.r:         call spi_in
            ld a,b
            and 3
            call z,tickcode
            djnz .r
            ld hl,$C000
.busy:      call spi_in
            inc a
            ret z
            call pollfs
            bit 0,l
            call z,tickcode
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
            call looking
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
