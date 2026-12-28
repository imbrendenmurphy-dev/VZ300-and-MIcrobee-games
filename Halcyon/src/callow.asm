; Callow's own: its light by night, over the picture (P_OVER).  Two beams close together sweep the island from left to right, and then it is dark for a while: two flashes and
; a rest, as one sees them from the sea (sea.asm: drawlamp).  A beam gives back the dots that the night has taken away: every other one, yellow
k_over:     ld a,(s_flags)
            bit F_LIT,a
            ret z
            ld a,(s_night)
            or a
            ret z
            push ix
            push iy
            ld a,(clock)
            call beam
            ld a,(clock)
            sub BEAMGAP
            call beam
            ; ---- the lamp itself, where one sees the top of the tower: it burns, and flares up as each beam comes by us
            ld a,(clock)
            add a,64-29             ; (a beam points straight down at 32)
            and 63
            cp 6
            jr c,.flare
            sub BEAMGAP
            cp 6
            jr c,.flare
            ld iy,S_LAMPA
            ld b,LAMPTOP+3
            jr .lamp
.flare:     ld iy,S_LAMPB
            ld b,LAMPTOP+6
.lamp:      ld c,LAMPX
            call put
            pop iy
            pop ix
            ret
; A = when: where its two edges are.  Each: x (HL), and what is added to it every row (DE), with a byte after the point (C, B); the right one in the other registers
beam:       and 63
            ld l,a                  ; 12 bytes each
            ld h,0
            add hl,hl
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld de,BEAMS
            add hl,de
            push hl
            pop ix
            ld a,(camy)             ; the lamp is that many fours of rows above the picture
            sub LAMPTOP
            ld iyl,0                ; IYL = the picture's row
            jr nc,.n
            neg
            and $FC
            ld iyl,a
            xor a
.n:         srl a
            srl a
            ld iyh,a
            ld a,iyl                ; where the row lies
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            add a,HIGH(BUF)
            ld h,a
            ld (.at+1),hl
            ld a,(camy)             ; what comes: yellow on dots 0 and 2, or 1 and 3
            rra
            ld a,$44
            jr nc,.even
            ld a,$11
.even:      ld (.dots+1),a
            exx
            call .edge
            exx
            ld de,6
            add ix,de
            call .edge
            exx                     ; (the left one first)
            ; ---- four rows
.row:       ld a,h                  ; left edge
            or a
            jr z,.l1
            jp p,.beyond            ; beyond the right side
            xor a                   ; before the left side
            jr .l2
.l1:        ld a,l
            cp 128
            jr nc,.beyond
            rrca
            rrca
.l2:        exx
            push bc
            push hl
            push de
            ld c,a                  ; C = its first byte
            ld a,h                  ; right edge
            or a
            jr z,.r1
            jp m,.before
            ld a,31
            jr .r2
.r1:        ld a,l
            rrca
            rrca
            and $3F                 ; (127 and more: the last byte)
            cp 32
            jr c,.r2
            ld a,31
.r2:        ld b,a
            ld a,c
            and 31
            ld c,a
            ld a,b
            sub c
            jr c,.none
            ld e,a                  ; so many bytes and one: that much of what is below .fill, 5 each
            add a,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld ix,.last
            ld a,ixl
            sub e
            ld ixl,a
            ld a,ixh
            sbc a,d
            ld ixh,a
.at:        ld hl,0
            ld a,l
            add a,c
            ld l,a
.dots:      ld e,$44
            ld a,e                  ; what stays: the other two
            add a,a
            or e
            cpl
            ld d,a
            ld c,l                  ; (four rows lie within one page)
            call .fill
            ld a,c
            add a,64
            ld l,a
            call .fill
            ld a,d
            cpl
            ld d,a
            ld a,e
            xor $55
            ld e,a
            ld a,c
            add a,32
            ld l,a
            call .fill
            ld a,c
            add a,96
            ld l,a
            call .fill
.none:      pop de
            pop hl
            call pollfs
            pop bc
            exx
            jr .dark
.before:    pop de                  ; the whole of it is still to the left, or for good
            pop hl
            pop bc
            bit 7,d
            exx
            ret nz
            jr .dark
.beyond:    bit 7,d                 ; and here to the right
            ret z
.dark:      ld a,c                  ; and the next
            add a,b
            ld c,a
            adc hl,de
            exx
            ld a,c
            add a,b
            ld c,a
            adc hl,de
            exx
            ld a,(.at+1)
            add a,128
            ld (.at+1),a
            jr nc,.a
            ld a,(.at+2)
            inc a
            ld (.at+2),a
.a:         ld a,iyl
            add a,4
            ld iyl,a
            and 15                  ; (dark rows are quick, but there may be many)
            jr nz,.p
            exx
            push bc
            call pollfs
            pop bc
            exx
.p:         ld a,iyl
            cp VROWS
            jp c,.row
            ret
.fill:      jp (ix)
            rept 31
            ld a,(hl)
            and d
            or e
            ld (hl),a
            inc l
            endr
.last:      ld a,(hl)
            and d
            or e
            ld (hl),a
            ret
; an edge as it is IYH fours of rows under the lamp: sixteen at a time, and then one
.edge:      ld a,(camx)
            ld l,a
            ld a,LAMPX
            sub l
            ld l,a
            sbc a,a
            ld h,a
            ld c,128
            ld b,(ix+3)
            ld e,(ix+4)
            ld d,(ix+5)
            ld a,iyh
            rrca
            rrca
            rrca
            rrca
            and 15
            call .times
            ld b,(ix+0)
            ld e,(ix+1)
            ld d,(ix+2)
            ld a,iyh
            and 15
.times:     ret z
.t:         ex af,af'
            ld a,c
            add a,b
            ld c,a
            adc hl,de
            ex af,af'
            dec a
            jr nz,.t
            ret
            include "../build/beams.inc"
