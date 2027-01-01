; =====================================================================
;  The line, drawn (the rest of it is in rings.asm; this lies in the engine only because there is room)
; =====================================================================
; ---------------------------------------------------------------- drawn: the mark on the chosen ring, the chain, the arc
lines_of:   ld a,(hmode)
            cp 4
            jp z,chain
            ld a,(sel)
            or a
            call nz,mark
            ld a,(arct)
            cp ARCT
            ret c
            jp arcdraw
.dot:       ld a,(blink)
            and 1
            add a,a
            ld hl,A_SPARK
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         jp draw
mark:       ld hl,(selx)
            ld de,(camx)
            or a
            sbc hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            sub 13
            cp 128-26
            ret nc
            add a,13
            ld b,a                  ; B = where, C = which row
            ld hl,(sely)
            ld de,(camy)
            or a
            sbc hl,de
            ld a,h
            or a
            ret nz
            ld c,l
            ld a,(blink)            ; its corners breathe, faster while we aim
            ld d,a
            call aiming
            ld a,d
            jr z,.q
            rrca
.q:         and 4
            rrca
            add a,MARKR
            ld d,a
            ld a,$FF
            ld (plotc),a
            ld e,4
.c:         ld a,b                  ; four corners, each a row of four dots and two more towards the ring
            bit 0,e
            jr z,.l
            add a,d
            jr .x
.l:         sub d
.x:         ld h,a
            ld a,c
            bit 1,e
            jr z,.t
            add a,d
            ld l,a
            call plot
            dec l
            jr .in
.t:         sub d
            ld l,a
            call plot
            inc l
.in:        call plot
            ld a,h
            bit 0,e
            ld a,-2
            jr nz,.i2
            ld a,2
.i2:        add a,h
            ld h,a
            ld a,c
            bit 1,e
            jr z,.t2
            add a,d
            jr .p2
.t2:        sub d
.p2:        ld l,a
            call plot
            dec e
            jr nz,.c
            ret
; Two dots at column H, row L of the picture, two rows high.  Keeps all but A
plot:       ld a,h
            cp 128
            ret nc
            ld a,l
            cp VROWS-1
            ret nc
            push hl
            push de
            push bc
            ld c,h
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,c
            rrca
            rrca
            and 31
            or l
            ld l,a
            ld a,h
            add a,HIGH(BUF)
            ld h,a
            ld b,$F0
            bit 1,c
            jr z,.b
            ld b,$0F
.b:         ld a,(plotc)
            and b
            ld c,a
            ld a,b
            cpl
            ld b,a
            and (hl)
            or c
            ld (hl),a
            ld de,32
            add hl,de
            ld a,(hl)
            and b
            or c
            ld (hl),a
            pop bc
            pop de
            pop hl
            ret
; From our hand to the ring, or as far as it has flown
chain:      ld hl,(hx)
            ld de,(camx)
            or a
            sbc hl,de
            ld b,l                  ; B, C = our hand in the picture
            ld hl,(hy)
            ld de,(camy)
            or a
            sbc hl,de
            ld a,l
            sub 9
            ld c,a
            ld hl,(ringx)
            ld de,(hx)
            or a
            sbc hl,de
            ld a,l
            ld (rdx_),a
            ld hl,(ringy)
            ld de,(hy)
            or a
            sbc hl,de
            ld a,l
            add a,9
            ld d,a
            ld a,(zt)               ; how many links are out: 32 are the whole way
            cp THROW
            jr c,.fly
            ld a,THROW
.fly:       add a,a
            add a,a
            add a,a
            ld (.n+1),a
            ld a,d
            call .x8
            ld (.dy+1),hl
            ld a,(rdx_)
            call .x8
            ld (.dx+1),hl
            ld h,b
            ld l,$80
            ld (.x+1),hl
            ld h,c
            ld (.y+1),hl
.n:         ld b,0
            ld a,b
            or a
            ret z
.l:
.x:         ld hl,0
.dx:        ld de,0
            add hl,de
            ld (.x+1),hl
            ld c,h
.y:         ld hl,0
.dy:        ld de,0
            add hl,de
            ld (.y+1),hl
            ld l,h
            ld h,c
            ld a,(warm)             ; links light and dark by turns
            or a
            ld a,$AA
            jr z,.w
            ld a,$55
.w:         bit 1,b
            jr z,.c
            ld a,$FF
.c:         ld (plotc),a
            call plot
            push hl
            ld a,b
            and 7
            ld a,7
            call z,tickpoll
            pop hl
            djnz .l
            ld a,(zt)               ; its hook
            cp THROW
            ret nc
            ld a,h
            ld c,a
            ld b,0
            ld e,l
            ld d,0
            ld hl,(camx)
            add hl,bc
            ld b,h
            ld c,l
            ld hl,(camy)
            add hl,de
            ex de,hl
            inc de
            inc de
            jp lines_of.dot
.x8:        ld h,a                  ; signed A x 256 / 32
            ld l,0
            ld e,5
.s:         sra h
            rr l
            dec e
            jr nz,.s
            ret
