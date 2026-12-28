; Reading whole 2K units of FOXFORCE.DAT into RAM, for the start-up program and the resident part.
; The list of the file's pieces is at EXTS: dw first 4K block, dd sector; a first block of $FFFF ends it.  (24-bit units: the
; file is bigger than 128 MB.)
; unit A:HL (2K) -> (r_lba), ready for the card.  Starts from the piece used last: a much broken file costs no time
r_unit:     add hl,hl
            rla
            add hl,hl
            rla
; sector A:HL of the file -> (r_lba); (r_n) = how many of the next four lie together there
r_sec:      ld (r_sect),hl
            ld (r_sect+2),a
            ld b,a
            ld a,l
            and 7
            ld (r_sub),a
            ld a,b
            ld b,3
.sh:        srl a
            rr h
            rr l
            djnz .sh
            ex de,hl                ; DE = 4K block
            ld hl,(r_last)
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
            ld c,(hl)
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
.here:      ld (r_last),hl
            push hl
            ld bc,6                 ; is this the piece's last block?
            add hl,bc
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld h,b
            ld l,c
            or a
            sbc hl,de
            dec hl
            ld a,h
            or l
            ld a,4
            jr nz,.all
            ld a,(r_sub)
            neg
            add a,8
            cp 4
            jr c,.all
            ld a,4
.all:       ld (r_n),a
            pop hl
            push hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ex de,hl
            or a
            sbc hl,bc               ; blocks into this piece
            xor a
            add hl,hl
            rla
            add hl,hl
            rla
            add hl,hl
            rla
            ld b,a                  ; B:HL = sectors into it
            ld a,(r_sub)
            or l
            ld l,a
            ex de,hl
            pop hl
            inc hl
            inc hl
            ld c,(hl)
            inc hl
            ld a,(hl)
            inc hl
            push hl
            ld h,a
            ld l,c
            add hl,de
            ld (r_lba),hl
            pop hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,e
            adc a,b
            ld e,a
            ld a,d
            adc a,0
            ld d,a
            ld (r_lba+2),de
; byte-addressed cards want the sector number times 512
r_fix:      ld a,(r_sdhc)
            or a
            ret nz
            ld hl,(r_lba)
            ld a,(r_lba+2)
            ld d,a
            ld a,h
            ld e,a
            ld a,l
            add a,a
            ld h,a
            ld l,0
            rl e
            rl d
            ld (r_lba),hl
            ld (r_lba+2),de
            ret

; B units from unit A:HL on to DE.  C = it cannot be read.
r_load:     push bc
            push af
            push hl
            push de
            ld b,5
.try:       push bc
            call r_one
            pop bc
            jr nc,.ok
            pop de
            pop hl
            pop af
            push af
            push hl
            push de
            djnz .try
            pop de
            pop hl
            pop af
            pop bc
            scf
            ret
.ok:        pop de
            ld a,d
            add a,8
            ld d,a
            pop hl
            pop af
            inc l
            jr nz,.n
            inc h
            jr nz,.n
            inc a
.n:         pop bc
            djnz r_load
            or a
            ret
r_one:      push de
            call r_unit
            ld a,$52                ; CMD18
            call r_command
            pop de
            ld b,4
.sec:       push bc
            call r_sector
            pop bc
            jr c,.bad
            djnz .sec
            call r_stop
            or a
            ret
.bad:       call r_stop
            scf
            ret
r_sector:   call r_token
            ret c
            ld bc,512
.b:         ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            in a,(SPI)
            ld (de),a
            inc de
            dec bc
            ld a,b
            or c
            jr nz,.b
            call r_in
            call r_in
            or a
            ret
r_in:       ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            in a,(SPI)
            ret
r_token:    ld hl,0
.l:         call r_in
            cp $FE
            ret z
            dec hl
            ld a,h
            or l
            jr nz,.l
            scf
            ret
r_stop:     ld hl,0
            ld (r_lba),hl
            ld (r_lba+2),hl
            ld a,$4C
            call r_send
            ld b,10
.r:         call r_in
            djnz .r
            ld hl,$C000
.busy:      call r_in
            inc a
            ret z
            inc hl
            ld a,h
            or l
            jr nz,.busy
            ret
r_command:  push af
            ld a,1
            out (SPICS),a
            ld a,$FF
            out (SPI),a
            nop
            ld a,3
            out (SPICS),a
            pop af
r_send:     out (SPI),a
            nop
            ld a,(r_lba+3)
            out (SPI),a
            nop
            ld a,(r_lba+2)
            out (SPI),a
            nop
            ld a,(r_lba+1)
            out (SPI),a
            nop
            ld a,(r_lba)
            out (SPI),a
            nop
            ld a,1
            out (SPI),a
            nop
            ret
