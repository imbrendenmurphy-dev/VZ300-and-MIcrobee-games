; =====================================================================
;  Saving: three books, each kept twice, in sectors of TORWAKE.DAT itself (SAVES on: book x 2 + copy).  The older copy is written over,
;  so if the power goes there is still the other.  Nothing is written unless a book's mark is already there.  (Fox Force Five's writer.)
;  A copy: 8 the mark   1 its number, going up   1 SAVEV   then sv0 to sv1   at 510 a checksum
; =====================================================================
SVA         equ BUF                 ; the two copies as read, and what is to be written
SVB         equ BUF+$200
SVN         equ BUF+$400
; Read copy A of (slot) to HL.  C = it cannot be read, or is no book.  Z = it is a good one
sv_read:    push hl
            call sv_sect
            xor a
            call read_begin
            pop hl
            push hl
            ld de,0
            call read_sector
            push af
            call read_stop
            pop af
            pop hl
            ret c
            push hl
            ld de,sv_mark
            ld b,8
.m:         ld a,(de)
            cp (hl)
            jr nz,.bad
            inc hl
            inc de
            djnz .m
            inc hl
            ld a,(hl)
            pop hl
            cp SAVEV
            jr nz,.no               ; a blank one, or from another version
            push hl
            call sv_sum
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            or a
            sbc hl,de               ; (NC or C, Z if equal)
            pop hl
.no:        scf
            ccf
            ret
.bad:       pop hl
            scf
            ret
sv_sect:    ld l,a                  ; copy A -> HL its sector
            ld a,(slot)
            add a,a
            add a,l
            ld l,a
            ld h,0
            ld de,SAVES
            add hl,de
            ret
; the sum of 510 bytes at HL -> DE; HL after them
sv_sum:     ld bc,510
            ld de,$5A17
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
            ret
; The newer good copy of (slot) -> HL, NC; its number in A.  C = there is none.  (svold) = which one to write over next, 255 neither
sv_find:    call drop
            ld a,255
            ld (svold),a
            xor a
            ld (svgood),a
            ld hl,SVA
            call sv_read
            jr c,.b
            ld a,0
            ld (svold),a
            jr nz,.b
            inc a
            ld (svgood),a
.b:         ld a,1
            ld hl,SVB
            call sv_read
            jr c,.which
            ld a,1
            jr z,.bgood
            ld (svold),a            ; not a good one: that is the one to write
            jr .which
.bgood:     ld a,(svgood)
            or 2
            ld (svgood),a
.which:     ld a,(svgood)
            or a
            scf
            ret z
            cp 3
            jr z,.both
            dec a
            ld hl,SVA
            jr z,.got
            ld hl,SVB
            jr .got
.both:      ld a,(SVB+8)            ; the higher number, going round
            ld hl,SVA+8
            sub (hl)
            cp 128
            ld hl,SVB
            ld a,0
            jr c,.k
            ld hl,SVA
            inc a
.k:         ld (svold),a
.got:       push hl
            ld de,8
            add hl,de
            ld a,(hl)
            pop hl
            or a
            ret
; The game as it stands into (slot).  C = the card did not take it
sv_save:    ld a,(slot)             ; a test is not written down
            cp 3
            ret nc
            call sv_find
            ld b,0
            jr c,.first
            ld b,a
.first:     push bc
            ld hl,SVN
            ld de,SVN+1
            ld bc,511
            ld (hl),0
            ldir
            ld hl,sv_mark
            ld de,SVN
            ld bc,8
            ldir
            pop bc
            inc b
            ld a,b
            ld (de),a
            inc de
            ld a,SAVEV
            ld (de),a
            inc de
            ld hl,sv0
            ld bc,sv1-sv0
            ldir
            ld hl,SVN
            call sv_sum
            ld (hl),e
            inc hl
            ld (hl),d
sv_put:     ld a,(svold)
            cp 255
            scf
            ret z
            call sv_write
            ret c
            ld a,(svold)            ; and is it there?
            ld hl,SVA
            call sv_read
            ret c
            ret z
            scf
            ret
; Blank (slot), both copies
sv_erase:   ld hl,SVN
            ld de,SVN+1
            ld bc,511
            ld (hl),0
            ldir
            ld hl,sv_mark
            ld de,SVN
            ld bc,8
            ldir
            ld a,1
.c:         push af
            ld hl,SVA
            call sv_read
            pop bc
            ld a,b
            push af
            call nc,sv_write
            pop af
            dec a
            jr z,.c
            ret
; SVN -> copy A of (slot)
sv_write:   call sv_sect
            xor a
            call r_sec
            ld a,$58                ; CMD24: write a block
            call command
            ld b,20
.r1:        call spi_in
            cp $FF
            jr nz,.got
            djnz .r1
.fail:      scf
            ret
.got:       or a
            jr nz,.fail
            ld a,$FF
            out (SPI),a
            nop
            nop
            ld a,$FE
            out (SPI),a
            ld hl,SVN
            ld bc,512
.d:         ld a,(hl)
            out (SPI),a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.d
            ld a,$FF
            out (SPI),a
            nop
            nop
            out (SPI),a
            nop
            ld b,20
.resp:      call spi_in
            cp $FF
            jr nz,.rgot
            djnz .resp
            jr .fail
.rgot:      and $1F
            cp 5                    ; taken
            push af
            call spi_in             ; (some take a byte or two before they say they are busy)
            call spi_in
            ld hl,0
.busy:      call spi_in
            inc a
            jr z,.done
            dec hl
            ld a,h
            or l
            jr nz,.busy
            pop af
            jr .fail
.done:      pop af
            ret z
            jr .fail
sv_mark:    db "TORWSAVE"

slot:       db 0
svold:      db 0
svgood:     db 0
