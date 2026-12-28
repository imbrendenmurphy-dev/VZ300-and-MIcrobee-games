; =====================================================================
;  The conch's song goes out over everything: rings about us (part of pack.asm).
;  While it is played, every note sends one more (notering); after the last they run to the edge of the picture, and what is
;  within them is already as the song has made it (outwards).
;  A ring K is 3 K dots wide to a side and 2 K high; no multiplying: E = what is left of 4 r r - 9 dy dy - 4 w w, row by row
; =====================================================================
NEWV        equ $B800               ; (bank 7) the picture to come lies where the poses do, which come off the card again after
; a note of the song, A = (waves).  All registers are the player's
notering:   push af
            push bc
            push de
            push hl
            push ix
            push iy
            exx
            push bc
            push de
            push hl
            ld a,(rest)
            ld (LATCH),a
            call wv_middle
            ld a,(waves)
            ld b,a
            cp 38
            jr nc,.f
            add a,4
            ld (waves),a
.f:         ld a,b
            ld c,1
            call wv_ring
            call pollfs             ; (one that began while the ring was drawn is no good)
.w:         call pollfs             ; at once, in the next blanking
            jr z,.w
            call blitnow
            xor a
            ld (fields),a
            pop hl
            pop de
            pop bc
            exx
            pop iy
            pop ix
            pop hl
            pop de
            pop bc
            pop af
            ret
; where in the picture the conch is
wv_middle:     ld a,(camx)
            ld b,a
            ld a,(hx)
            sub b
            ld (wv_rcx),a
            ld a,(camy)
            add a,7
            ld b,a
            ld a,(hy)
            sub b
            jr nc,.y
            xor a
.y:         ld (wv_rcy),a
            ret
; BUF has the picture to come, the screen the one that was
outwards:   ld hl,BUF
            ld de,NEWV
            ld bc,VROWS*32
            call ldir7
            ld hl,VRAM              ; (off the screen in two blankings: no snow)
            ld de,BUF
            call .half
            call .half
            call wv_middle
            ld hl,ECHO
            ld (fxp),hl
            xor a
            ld (fields),a
            ld hl,OUTK
.l:         ld a,(hl)
            or a
            jr z,.all
            push hl
            push af
            ld hl,wv_discrow
            call wv_walk
            pop af
            push af
            ld c,1
            call wv_ring
            pop af
            cp 17                   ; (the one behind it dies away: far out there is much to draw)
            jr nc,.n
            sub 6
            jr c,.n
            cp 2
            ld c,3
            call nc,wv_ring
.n:         call present
            pop hl
            inc hl
            jr .l
.all:       ld hl,NEWV
            ld de,BUF
            ld bc,VROWS*32
            call ldir7
            call present
            ld hl,HEROU*4
            ld de,$B800
            ld bc,4*256+7
            call sectors
            xor a
            ld (fields),a
            ret
.half:      call pollfs             ; (as above)
.hw:        call pollfs
            jr z,.hw
            ld a,28
.r:         call ldi32
            dec a
            jr nz,.r
            ret
OUTK:       db 2,3,4,5,6,7,8,9,10,12,14,16,18,21,24,27,30,33,37,42,0
; ring A, one dot in C + 1
wv_ring: ld hl,wv_ringrow.and+1
            ld (hl),c
            ld hl,wv_ringrow
            jp wv_walk
wv_ringrow:    ld a,(wv_rcy)              ; ---- the two rows: H = 0 is not in the picture
            sub b
            ld h,0
            jr c,.t
            cp VROWS
            call c,wv_rowat
.t:         ld (wv_rowt),hl
            ld a,(wv_rcy)
            add a,b
            ld h,0
            cp VROWS
            call c,wv_rowat
            ld (wv_rowb),hl
            ld a,(wv_rowt+1)
            or h
            ret z
            ld a,e
            cp c
            jr z,.l
            inc e
.l:         ld a,e
            add a,b
.and:       and 1
            jr nz,.sk
            ld a,(wv_rcx)
            add a,e
            call wv_dots
            ld a,(wv_rcx)
            sub e
            call nc,wv_dots
.sk:        ld a,e
            cp c
            inc e
            jr c,.l
            ret
; A = a row -> HL, where it begins in BUF
wv_rowat:      ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            add a,HIGH(BUF)
            ld h,a
            ret
; a dot at x = A in both rows: yellow, or blue where it is yellow already
wv_dots: cp 128
            ret nc
            push de
            ld d,a
            and 3
            add a,LOW(DOTM)
            ld l,a
            ld a,HIGH(DOTM)
            adc a,0
            ld h,a
            ld e,(hl)
            ld a,d
            rrca
            rrca
            and 31
            ld d,a
            ld hl,(wv_rowt)
            call .p
            ld hl,(wv_rowb)
            call .p
            pop de
            ret
.p:         ld a,h
            or a
            ret z
            ld a,l
            add a,d
            ld l,a
            push bc
            ld a,e
            and $55
            ld b,a                  ; B = yellow here
            ld a,(hl)
            and e
            cp b
            jr nz,.y
            ld a,e
            and $AA
            ld b,a
.y:         ld a,e
            cpl
            and (hl)
            or b
            ld (hl),a
            pop bc
            ret
DOTM:       db $C0,$30,$0C,$03
; what is within, out of the picture to come
wv_discrow:    ld a,(wv_rcx)
            sub c
            jr nc,.a
            xor a
.a:         rrca
            rrca
            and 31
            ld d,a                  ; D = its first cell
            ld a,(wv_rcx)
            add a,c
            cp 128
            jr c,.b
            ld a,127
.b:         rrca
            rrca
            and 31
            sub d
            inc a
            ld e,a                  ; E = how many
            ld a,(wv_rcy)
            sub b
            call nc,.row
            ld a,b
            or a
            ret z
            ld a,(wv_rcy)
            add a,b
.row:       cp VROWS
            ret nc
            push bc
            push de
            call wv_rowat
            ld a,l
            add a,d
            ld l,a
            ld c,e
            ld b,0
            ld d,h
            ld e,l
            ld a,h
            add a,HIGH(NEWV-BUF)
            ld h,a
            call ldir7
            pop de
            pop bc
            ret
; ellipse A: HL for every row from the farthest to the middle, with B = how far from the middle, C = half its width, E = that of the row before
wv_walk: ld (.do+1),hl
            add a,a
            ld l,a
            ld h,0
            push af
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            ld de,-9
            add hl,de
            ld b,h
            ld c,l                  ; BC = 18 dy - 9
            ld hl,0
            ld de,4                 ; DE = 8 w + 4
            pop af
            exx
            ld b,a
            ld c,0
            ld e,c
.row:       push bc
.do:        call wv_ringrow
            pop bc
            ld e,c
            ld a,b
            or a
            ret z
            dec b
            exx
            add hl,bc
            ld a,c
            sub 18
            ld c,a
            jr nc,.in
            dec b
.in:        or a
            sbc hl,de
            jr c,.out
            ld a,e
            add a,8
            ld e,a
            jr nc,.i
            inc d
.i:         exx
            inc c
            exx
            jr .in
.out:       add hl,de
            exx
            jr .row
wv_rcx:  db 0
wv_rcy:  db 0
wv_rowt: dw 0
wv_rowb: dw 0
