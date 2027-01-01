; =====================================================================
;  The whole ark on one picture: eight small maps (painted by chart() in build.py) of which we only leave what has been seen.
;  Cold regions are green, warm ones yellow; of what we have not seen there are only dots.  -> A = what was pressed
;  CHPOS: dw where each lies   CHLINK: for each way between two: visited+n, its bit, visited+n at the other end, its bit, dw where, db bytes, rows, what to draw; $FF
; =====================================================================
chart:      xor a
            ld (css),a
            call blank
            ld hl,t_ark
            ld de,panwant+1
            ld bc,10
            ldir
            ld hl,rg_name
            ld de,panwant+18
            ld c,14
            ldir
.again:     ld hl,CHARTU
            xor a
            call read_unit
            jr c,.again
            xor a
.reg:       ld (chr),a
            call .pos
            push de
            ld a,(chr)
            call bitof
            ld hl,warms
            and (hl)
            ld (chw),a
            ld a,(chr)
            add a,a
            ld e,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,visited
            add hl,de
            pop de
            xor a
            ld (chany),a
            ld b,6
.row:       push bc
            ld c,(hl)
            inc hl
            ld a,(chany)
            or c
            ld (chany),a
            push hl
            ld b,8
.col:       ld hl,32                ; one of 128 x 64 dots is a byte in two rows here
            add hl,de
            rr c
            jr c,.seen
            push bc
            ld c,$22
            call dotted
            ex de,hl
            ld c,$88
            call dotted
            ex de,hl
            pop bc
            jr .next
.seen:      ld a,(chw)
            or a
            jr z,.next
            call .yellow
            ex de,hl
            call .yellow
            ex de,hl
.next:      inc de
            djnz .col
            ld hl,56
            add hl,de
            ex de,hl
            pop hl
            pop bc
            djnz .row
            ld a,(chany)            ; never been there: no name
            or a
            jr nz,.named
            ld hl,32
            add hl,de
            push hl
            ld bc,8*256+5
            ld a,$AA
            call .fill
            pop hl
            inc hl
            inc hl
            inc hl
            ex de,hl
            ld a,G_ASK
            call glyph
.named:     ld a,(chr)
            inc a
            cp 8
            jp c,.reg
            ld hl,CHLINK            ; the ways: only those of which we have seen one end
.link:      ld a,(hl)
            inc a
            jr z,.here
            call .been
            ld b,a
            call .been
            or b
            ld (chw),a
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld a,(chw)
            or a
            ld a,(hl)
            inc hl
            push hl
            ex de,hl
            call nz,.fill
            pop hl
            jr .link
.here:      ld a,(region)
            call .pos
            ld hl,(hy)
            dec hl
            add hl,hl
            add hl,hl
            add hl,hl               ; H = rows / 32
            ld a,h
            and 15
            call .x32
            add hl,de
            ex de,hl
            ld hl,(hx)
            add hl,hl               ; H = dots / 128
            ld l,h
            ld h,0
            add hl,de
.wait:      push hl
            call controls
            pop hl
            ld de,blink             ; red, or blue
            ld a,(de)
            inc a
            ld (de),a
            ld c,$FF
            and 8
            jr z,.buff
            ld c,$AA
.buff:      push hl                 ; (four dots, two rows)
            ld (hl),c
            ld de,32
            add hl,de
            ld (hl),c
            call present
            pop hl
            ld a,(pressed)
            and $7F
            jr z,.wait
            ret
.yellow:    ld a,(hl)               ; green to yellow
            cpl
            rrca
            and $55
            or (hl)
            ld (hl),a
            ret
.been:      ld a,(hl)               ; NZ = seen
            inc hl
            push hl
            ld e,a
            ld d,0
            ld hl,visited
            add hl,de
            ld a,(hl)
            pop hl
            and (hl)
            inc hl
            ret
.x32:       ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ret
.pos:       add a,a                 ; region A -> DE
            ld e,a
            ld d,0
            ld hl,CHPOS
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ret
; B bytes, C rows of A at HL
.fill:      ld de,32
.wr:        push bc
            push hl
.wc:        ld (hl),a
            inc hl
            djnz .wc
            pop hl
            add hl,de
            pop bc
            dec c
            jr nz,.wr
            ret
chr:        db 0
chw:        db 0
chany:      db 0
