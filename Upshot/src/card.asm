; Field sync and the SD card: V-MAX's stream.asm (proven on a real VZ300), with speaker ticks built in.
; Changed here: a picture is read into one straight 2K buffer, or wherever (rdest) says.
; The speaker lives in the other register set, so a tick costs 43 T and disturbs only A:
;   HL' how far round the wave (H' of 256)   DE' how far on each tick   B' the page with the wave, as latch bytes   C' scratch
; A tick is due every 768 T, WHATEVER the program is doing: 4,618 a second.  (tests/ticks.py finds the places that are left alone too long.)
TICKLEN     equ 8
tickcode:   exx
            add hl,de
            ld c,h
            ld a,(bc)
            ld (LATCH),a
            exx
            assert $-tickcode == TICKLEN
            ret                     ; (not copied)
; The same where the time between two varies: A = the time since the last one in units of 256 T.  Keeps all but A
; I = the units left until the next, less one (nothing interrupts here, so it is free, and quicker than memory)
t3:         ld a,3
            jr tickn
t2:         ld a,2
            jr tickn
t1:         ld a,1
tickn:      ld (.n),a
            ld a,i
.n          equ $+1
            sub 0
            ld i,a
            ret nc
tickm:      add a,3
            jr nc,tickm.more            ; (more than one is due)
            ld i,a
            exx
            add hl,de
            ld c,h
            ld a,(bc)
            ld (LATCH),a
            exx
            ret
tickm.more: exx
            add hl,de
            exx
            jr tickm
; (in the busiest places its four lines stand themselves: 42 T)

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
            dec a
            jr nz,.nz
            exx                     ; a field into the picture: its second note
            ld de,(step2)
            ld a,(page2)
            ld b,a
            ld a,d
            or e
            jr nz,.on
            ld h,a
            ld l,a
.on:        exx
.nz:        or 1
            ret

; ---------------------------------------------------------------- SD card
; Three read loops.  Each byte is one OUT of $FF, which clocks the card,
; then one IN.
;  0  OUT (n),A / INI            27 T a byte (the tick puts A back to $FF)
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
            ld a,(hl)               ; bytes until the first tick, between two, and after the last
            ld (.more),a
            inc hl
            ld c,(hl)
            inc hl
            ld a,(hl)
            ld (.end),a
            inc hl
            ld b,(hl)               ; how many ticks
            inc hl
            ld de,GENREAD
            ld a,(.more)
.t:         push bc
            call .some
            push hl
            ld hl,tickcode
            ld bc,TICKLEN
            ldir
            ld a,$3E                ; LD A,$FF: that is what clocks the card.  Anything but $FF is heard as a command
            ld (de),a
            inc de
            ld a,$FF
            ld (de),a
            inc de
            pop hl
            pop bc
            ld a,c
            djnz .t
            ld a,(.end)             ; 
            call .some
            ld a,$C9
            ld (de),a
            ret
.some:      ld b,a
.s:         push bc
            push hl
            ld c,(hl)
            ld b,0
            inc hl
            ldir
            pop hl
            pop bc
            djnz .s
            ret
.more:      db 0
.end:       db 0
readers:    dw rd0,rd1,rd2
rd0:        db 9,27,11,5
            db 4,$D3,SPI,$ED,$A2
rd1:        db 9,22,9,6
            db 5,$ED,$51,$00,$ED,$A2
rd2:        db 6,13,5,10
            db 11,$7A,$D3,SPI,0,0,0,0,$DB,SPI,$77,$23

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
            ld a,$52                ; CMD18: read blocks until told to stop
            call command
            call t1
            ld a,1
            ld (pend),a
            ret
read_end:   xor a
            ld (pend),a
            ld hl,(rdest)
            ld b,4
.block:     push bc
            push hl
            call token
            pop hl
            jr c,.fail
            call .half
            pop bc
            push bc
            dec b                       ; the last of them: is anything wanted in its last quarter?  (the lists of most pictures end before)
            jr nz,.all
            call .qu
            ld a,(CAMR+16)
            inc a
            jr z,.q4                    ; (a film)
            rra
            jr c,.q4
            ld a,(rmode)                ; (only a card that was quick enough in the trial: a byte every 15 T)
            or a
            jr nz,.q4
            ld b,8                      ; no: only let it pass
.pass:      ld a,$FF
            REPT 16
            out (SPI),a
            nop
            ENDR
            bit 0,b
            call nz,t2
            djnz .pass
            jr .on
.q4:        call .qu
            jr .on
.all:       call .half
.on:        call crc
            call t1
            pop bc
            djnz .block
            call stop
            or a
            ret
.fail:      pop bc
            call stop
            scf
            ret
.half:      call .qu
            call .qu
            call pollfs
            ret z
            ld a,(sndon)                ; the blanking in the middle of a picture's time: the panel's turn, in a game
            or a
            ret z
            ld a,(fields)
            dec a
            ret nz
            push hl
            call panel
            pop hl
            ret
.qu:        ld bc,SPI
            ld d,$FF
            ld a,d
            jp GENREAD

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
            call t1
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
            ld a,$FF
.r:         out (SPI),a
            nop
            nop
            djnz .r
            call t1
            ld hl,$C000
.busy:      call spi_in
            inc a
            ret z
            call pollfs
            call t1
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
