; =====================================================================
;  The land, streamed.  Two canvases in the second upper bank, 64 bytes x 128 rows each: the same piece of land, the second one
;  two dots further along.  Both are rings in both directions: the piece of land at (cx, cy), 64 x 32 dots, always lies at
;  (cx & 3, cy & 3).  So as the view moves, pieces come off the card into the places of those left behind, and nothing is ever moved.
; =====================================================================
CANV        equ $C000               ; and $E000
VROWS       equ 56

; (sh_piece), (sh_solid): pieces and blocks before this region's; (sh_pp), (sh_sp): those that change when a wall goes: dw which, which instead, db whose bit in (broken), ... $FFFF.  All four come with the region, at $F000
sh_last:    dw WROWS-1
; HL = which.  Is it one of those at DE that have changed?  C = yes, and HL is the other
patched:    ld a,(broken)
            or a
            ret z
.l:         ld a,(de)
            ld c,a
            inc de
            ld a,(de)
            ld b,a
            inc de
            inc a
            jr z,.none
            push hl
            or a
            sbc hl,bc
            pop hl
            inc de
            inc de
            jr nz,.next
            ld a,(broken)           ; it is one; but is that wall down?
            ld b,a
            ld a,(de)
            and b
            jr z,.next
            dec de
            ld a,(de)
            ld h,a
            dec de
            ld a,(de)
            ld l,a
            scf
            ret
.next:      inc de
            jr .l
.none:      or a                    ; (the carry may still be there from the last comparison)
            ret
; The changed ones are to be fetched again
repatch:    ld hl,(sh_pp)
.p:         ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            inc hl
            inc hl
            inc hl
            ld a,d
            inc a
            jp z,forget_solid
            push hl
            ld a,e                  ; WDOTS / 64 across: x in the low bits
            and 3
            ld c,a
            ex de,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            assert WDOTS == 1024
            ld a,h                  ; its y
            and 3
            add a,a
            add a,a
            or c
            ld e,a
            ld d,0
            ld hl,tagok
            add hl,de
            ld (hl),d
            pop hl
            jr .p

; Everything on the canvases is of no use any more
forget:     ld hl,tagok
            ld b,16
.z:         xor a
.l:         ld (hl),a
            inc hl
            djnz .l
            ret
forget_solid:
            ld hl,sblok
            ld b,8
            jr forget.z

; Rows and dots round the view -> which pieces: D, E = how far to look past it above and to the left, B, C = below and to the right,
; both counted from its top left corner.  -> (sk_x) to (sk_x1), (sk_y) to (sk_y1) in dots and rows
range:      push bc
            push de
            ld e,d
            ld d,0
            ld hl,(camy)
            call .less
            ld (sk_y),hl
            pop de
            ld d,0
            ld hl,(camx)
            call .less
            ld (sk_x),hl
            pop bc
            push bc
            ld c,b
            ld b,0
            ld hl,(camy)
            add hl,bc
            ld de,(sh_last)
            call atmost
            ld (sk_y1),hl
            pop bc
            ld b,0
            ld hl,(camx)
            add hl,bc
            ld de,WDOTS-1
            call atmost
            ld (sk_x1),hl
            ret
.less:      or a
            sbc hl,de
            ret nc
            ld hl,0
            ret
atmost:     push hl                 ; HL = the smaller of HL, DE
            or a
            sbc hl,de
            pop hl
            ret c
            ex de,hl
            ret

; Which piece is wanted next, in that range?  C = one is: C = its x, B = its y
seek:       call range
            ld hl,(sk_y1)
            call d32
            ld (sk_y1),a
            ld hl,(sk_x1)
            call d64
            ld (sk_x1),a
            ld hl,(sk_x)
            call d64
            ld (sk_x),a
            ld hl,(sk_y)
            call d32
            ld b,a
.row:       ld a,(sk_x)
            ld c,a
.col:       ld a,b                  ; its place on the canvas
            and 3
            add a,a
            add a,a
            ld l,a
            ld a,c
            and 3
            or l
            ld e,a
            ld d,0
            ld hl,tagok
            add hl,de
            ld a,(hl)
            or a
            jr z,.want
            ld hl,tagx
            add hl,de
            ld a,(hl)
            cp c
            jr nz,.want
            ld hl,tagy
            add hl,de
            ld a,(hl)
            cp b
            jr nz,.want
            ld a,(sk_x1)
            cp c
            jr z,.eol
            inc c
            jr .col
.eol:       ld a,(sk_y1)
            cp b
            ret z                   ; (and NC)
            inc b
            ld a,15
            call tickv
            jr .row
.want:      scf
            ret
d32:        add hl,hl               ; A = HL / 32
d64:        add hl,hl               ; ... / 64
            add hl,hl
            ld a,h
            ret

; What is solid comes in blocks of 128 x 128 dots, a sector each: half a byte for 4 x 4 dots.  They lie on a ring, four across and two down, at COLL: 64 bytes a row.
; Is one wanted?  C = yes, C = its x, B = its y
seek_solid: call range
            ld hl,(sk_y1)
            add hl,hl
            ld a,h
            ld (sk_y1),a
            ld hl,(sk_x1)
            add hl,hl
            ld a,h
            ld (sk_x1),a
            ld hl,(sk_x)
            add hl,hl
            ld a,h
            ld (sk_x),a
            ld hl,(sk_y)
            add hl,hl
            ld b,h
.row:       ld a,(sk_x)
            ld c,a
.col:       call sslot
            ld hl,sblok
            add hl,de
            ld a,(hl)
            or a
            jr z,seek.want
            ld hl,sblx
            add hl,de
            ld a,(hl)
            cp c
            jr nz,seek.want
            ld hl,sbly
            add hl,de
            ld a,(hl)
            cp b
            jr nz,seek.want
            ld a,(sk_x1)
            cp c
            jr z,.eol
            inc c
            jr .col
.eol:       ld a,(sk_y1)
            cp b
            ret z
            inc b
            jr .row
sslot:      ld a,b
            and 1
            add a,a
            add a,a
            ld e,a
            ld a,c
            and 3
            or e
            ld e,a
            ld d,0
            ret
; Ask for block C, B, and fetch it
solid_ask:  ld (p_x),bc
            call sslot
            ld a,e
            ld (p_slot),a
            ld hl,sblok
            add hl,de
            ld (hl),0
            ld l,b                  ; (WDOTS / 128) blocks across
            ld h,0
            ld b,h
            if WDOTS == 4096
            add hl,hl
            endif
            if WDOTS >= 2048
            add hl,hl
            endif
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,bc
            ld de,(sh_sp)
            call patched
            jr c,.other
            ld de,(sh_solid)
            add hl,de
.other:     ld de,SOLIDS
            add hl,de
            xor a
            jp read_begin
solid_get:  ld a,(p_slot)
            ld c,a
            and 4
            add a,a
            add a,HIGH(COLL)
            ld h,a
            ld a,c
            and 3
            rlca
            rlca
            rlca
            rlca
            ld l,a
            ld de,48
            call read_sector
            push af
            call read_stop
            pop af
            jr c,.fail
            ld a,(p_slot)
            ld e,a
            ld d,0
            ld bc,(p_x)
            ld hl,sblx
            add hl,de
            ld (hl),c
            ld hl,sbly
            add hl,de
            ld (hl),b
            ld hl,sblok
            add hl,de
            ld (hl),1
            or a
            ret
.fail:      ld hl,errors
            inc (hl)
            scf
            ret
; What is at HL, DE (dots, rows)?  -> A: 0 air 1 rock 2 a ledge 3 a vine 4 water 5 harm 6 ice 7 cracked.  Keeps the rest
cellat:     push hl
            push de
            push bc
            ld c,l
            srl h
            rr l
            srl h
            rr l
            srl h
            rr l
            srl d
            rr e
            srl d
            rr e
            ld a,l
            and 63
            ld l,a
            ld a,e
            rrca
            rrca
            ld b,a
            and $C0
            or l
            ld l,a
            ld a,b
            and 15
            add a,HIGH(COLL)
            ld h,a
            ld a,(hl)
            bit 2,c
            jr nz,.right
            rrca
            rrca
            rrca
            rrca
.right:     and 15
            pop bc
            pop de
            pop hl
            ret
; A = the view's left edge in bytes, as far as the ring goes
viewx:      ld hl,(camx)
            ld a,l
            srl h
            rra
            srl h
            rra
            ret

; Ask the card for piece C, B
piece_ask:  ld (p_x),bc
            ld a,b
            and 3
            add a,a
            add a,a
            ld h,a
            ld a,c
            and 3
            or h
            ld (p_slot),a
            ld l,b                  ; WDOTS / 64 pieces across
            ld h,0
            ld b,h
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            if WDOTS >= 2048
            add hl,hl
            endif
            if WDOTS == 4096
            add hl,hl
            endif
            add hl,bc
            ld de,(sh_pp)
            call patched
            jr c,.other
            ld de,(sh_piece)
            add hl,de
.other:     xor a
            add hl,hl               ; two sectors each
            rla
            ld de,LANDS
            add hl,de
            adc a,0
            ld b,a
            ld a,(p_half)
            cp 2
            jr nz,.first
            inc hl
.first:     ld a,b
            jp read_begin
; ... and here it is.  C = failed.  p_half: 0 all of it, 1 only its first sector (the other comes with the next picture: p_half = 2 then)
piece_get:  ld a,(p_half)
            cp 2
            jr z,.second
            ld a,(p_slot)
            ld c,a
            ld b,0
            ld hl,tagok
            add hl,bc
            ld (hl),b               ; not to be trusted until it is all there
            and 12                  ; rows / 32 x 4 -> x 2048
            add a,a
            add a,HIGH(CANV)
            ld h,a
            ld a,c
            and 3
            rlca
            rlca
            rlca
            rlca
            ld l,a
            ld a,7
            out ($37),a
            ld de,48
            push hl
            call read_sector
            pop hl
            jr c,.fail
            ld a,(p_half)
            or a
            jr z,.both
            ld a,3
            out ($37),a
            call read_stop
            ld hl,(p_x)
            ld (h_x),hl
            ld a,2
            ld (p_half),a
            or a
            ret
.second:    xor a
            ld (p_half),a
            ld a,(p_slot)
            ld c,a
            and 12
            add a,a
            add a,HIGH(CANV)
            ld h,a
            ld a,c
            and 3
            rlca
            rlca
            rlca
            rlca
            ld l,a
            ld a,7
            out ($37),a
.both:      ld a,h
            add a,$20
            ld h,a
            ld de,48
            call read_sector
            jr c,.fail
            ld a,3
            out ($37),a
            call read_stop
            ld a,(p_slot)
            ld c,a
            ld b,0
            ld de,(p_x)
            ld hl,tagx
            add hl,bc
            ld (hl),e
            ld hl,tagy
            add hl,bc
            ld (hl),d
            ld hl,tagok
            add hl,bc
            ld (hl),1
            or a
            ret
.fail:      ld a,3
            out ($37),a
            xor a
            ld (p_half),a
            call read_stop
            ld hl,errors
            inc (hl)
            scf
            ret

; One piece ahead of time, if any is wanted, or a block of what is solid: asked for here and fetched by fetch, with work done in between.
; We look the way the view is moving: somebody who falls six rows a picture would otherwise reach the end of what is there
prefetch:
            ld a,13
            call tickpoll
            ld a,(blp)              ; a blip at the end of this picture: what the card is asked for can wait for the next, unless we fall
            or a
            jr z,.any
            ld a,(camdy)
            add a,4
            cp 9
            ret c
.any:
            ld a,(p_half)           ; the other half of the last one?
            cp 2
            jr nz,.new
            ld bc,(h_x)
            call piece_ask
            ld a,1
            jr .set
.new:
            ld a,(camdx)
            ld de,16*256+24
            ld bc,(VROWS+15)*256+151
            or a
            jr z,.dx
            ld e,0
            ld c,191
            jp p,.dx
            ld e,64
            ld c,127
.dx:        ld a,(camdy)
            or a
            jr z,.dy
            ld d,0
            ld b,VROWS+39
            jp p,.dy
            ld d,40
            ld b,VROWS-1
.dy:        call seek
            jr nc,.solid
            ld a,(camdy)            ; by halves, so that no picture has too much to do; but somebody who falls needs them sooner
            add a,4
            cp 9
            ld a,1
            jr c,.half
            ld a,(p_alt)            ; somebody who falls fast: a whole one, then one by halves, and so on
            xor 1
            ld (p_alt),a
.half:      ld (p_half),a
            call piece_ask
            ld a,1
            jr .set
.solid:
            ld a,9
            call tickv
            ld a,(ovl)              ; (no solid ground while an overlay lies there)
            or a
            ret nz
            ld de,24*256+72
            ld bc,(VROWS+44)*256+200
            call seek_solid
            ret nc
            call solid_ask
            ld a,2
.set:       ld (asked),a
            ret
fetch:      ld a,(asked)
            or a
            ret z
            dec a
            ld a,0
            ld (asked),a
            jp z,piece_get
            jp solid_get
; Whatever the view itself still lacks, now
complete:   ld de,0
            ld bc,(VROWS-1)*256+127
            call seek
            jr nc,complete_solid
            ld hl,misses
            inc (hl)
            xor a
            ld (p_half),a
            call piece_ask
            call piece_get
            jr complete
complete_solid:
            ld a,(ovl)
            or a
            ret nz
            ld a,8
            call tickpoll
            ld de,16*256+32
            ld bc,(VROWS+24)*256+160
            call seek_solid
            ret nc
            call solid_ask
            call solid_get
            jr complete_solid

; ================================================================ canvas -> BUF
copyview:   exx                     ; its ticks are even, but further apart
            ld de,(stepc)
            exx
            ld a,7
            out ($37),a
            call viewx
            and 63
            ld (cv_s),a
            ld a,(camy)
            ld hl,cv_top
            add a,(hl)
            and 127
            ld b,a
            ld a,(cv_n)
            ld c,a
            ld a,128
            sub b                   ; rows before the ring goes round
            cp c
            jr c,.two
            ld a,c
.two:       ld c,a
            ld l,(hl)
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF
            add hl,de
            ex de,hl
            push bc
            call .some
            pop bc
            ld a,(cv_n)
            sub c
            jr z,.done
            ld c,a
            ld b,0
            call .some
.done:      ld a,3
            out ($37),a
            ld a,VROWS
            ld (cv_n),a
            xor a
            ld (cv_top),a
            exx
            ld de,(step)
            exx
            jp water
; C rows from row B on, to DE
.some:      ld a,(camx)
            and 2                   ; which canvas
            rlca
            rlca
            rlca
            rlca
            or HIGH(CANV)
            ld h,a
            ld a,b
            rrca
            rrca
            ld l,a
            and $1F
            or h
            ld h,a
            ld a,l
            and $C0
            ld l,a
            ld a,(cv_s)
            or l
            ld l,a
            ld a,c                  ; BC = bytes
            rrca
            rrca
            rrca
            ld b,a
            and $E0
            ld c,a
            ld a,b
            and $1F
            ld b,a
            ld a,(cv_s)
            cp 33
            jr nc,.wrap
.rowa:
            db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            jp po,.out
            ld a,l
            add a,32
            ld l,a
            jp nc,.rowa
            inc h
            call tickeven
            jp .rowa
.out:       ret
; the row goes round its own end: some bytes, 64 back, the rest
.wrap:      sub 33
            add a,a
            ld (.j1+1),a
            neg
            add a,60
            ld (.j2+1),a            ; 2 x (63 - s)
.rowb:
.j1:        jr .seg1
.seg1:      db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            ld a,l
            sub 64
            ld l,a
            jr nc,.j2
            dec h
.j2:        jr .seg2
.seg2:      db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            jp po,.out
            ld a,l
            add a,96
            ld l,a
            jp nc,.rowb
            inc h
            call tickeven
            jp .rowb

; a sync is over in a moment: whatever takes long must look for it now and then.  Keeps all but A
tickpoll:   push bc                 ; (A = the time, as for tickv)
            push af
            call pollfs
            pop af
            pop bc
            jp tickv
; the same where the step itself has been set for the loop
tickeven:   push bc
            call pollfs
            pop bc
            jp tickcode

p_half:     db 0
p_alt:      db 0
cv_top:     db 0                    ; copyview: only from this row on, so many (put back after each time)
cv_n:       db VROWS
h_x:        dw 0
tagx:       ds 16
tagy:       ds 16
sblx:       ds 8
sbly:       ds 8
sblok:      ds 8
tagok:      ds 16
sk_x:       dw 0
sk_x1:      dw 0
sk_y:       dw 0
sk_y1:      dw 0
p_x:        dw 0                    ; and y
p_slot:     db 0
asked:      db 0
cv_s:       db 0
misses:     db 0
