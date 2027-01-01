; =====================================================================
;  What lies between the engine and the game: overlays, films, the dark, and small sums.
; =====================================================================
; Overlay A (1 the fights, 2 title, saving, endings, 3 the map, travelling, what we carry) to where the solid ground lay
ovl_load:   ld (ovl),a
            call drop
.again:     ld a,(ovl)
            dec a
            add a,a
            ld l,a
            ld h,0
            ld de,OVU
            add hl,de
            xor a
            ld de,COLL
            ld b,2
            call r_load
            jr c,.again
            ret
ovl_drop:   call drop
            xor a
            ld (ovl),a
            jp forget_solid
; A = 0 to 7 -> A = its bit
bitof:      push hl
            ld hl,BITS
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            pop hl
            ret
BITS:       db 1,2,4,8,16,32,64,128
; The film at unit HL, B pictures, each shown C times.  Fire ends it: C then
film:       ld a,c
            ld (filmc),a
.f:         push bc
            push hl
.again:     pop hl
            push hl
            xor a
            call read_unit
            jr c,.again
            ld a,(musong)           ; what is heard in the picture: not over a tune, which would lose notes
            or a
            jr z,.heard
            ld a,(muson)
            or a
            jr nz,.tune
.heard:     ld a,(BUF+1832)
            or a
            call nz,sfx
.tune:
            ld hl,(filmcap)         ; something to say meanwhile?
            ld a,h
            or a
            call nz,.words
            ld a,(filmc)
            ld b,a
.p:         push bc
            call controls
            call present
            pop bc
            ld a,(pressed)
            and $30
            jr nz,.stop
            djnz .p
            pop hl
            pop bc
            inc hl
            djnz .f
            or a
            ret
.stop:      pop hl
            pop bc
            scf
            ret
.words:     call band
            ld hl,(filmcap)
            ld de,BUF+37*32+1
            jp lines
filmc:      db 0
filmcap:    dw 0
; a dark board at the bottom of the picture
band:       ld hl,BUF+35*32
            ld de,BUF+35*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld a,5
            call tickpoll
            ld hl,BUF+36*32
            ld de,BUF+36*32+1
            ld bc,10*32
            ld (hl),$AA
            push hl
            ldir
            ld a,52
            call tickpoll
            pop hl
            ld bc,10*32-1
            ldir
            ld a,52
            jp tickpoll

; ---------------------------------------------------------------- the dark: all of BUF but a window round us.  18 bytes x 40 rows with the lamp, 8 x 22 without
; (interrupts are always off, so the stack pointer can fill)
; first darkwin, before copyview: which part is to be seen at all
darkwin:    ld hl,(hx)
            ld de,(camx)
            or a
            sbc hl,de
            srl h
            rr l
            srl h
            rr l                    ; our byte in the picture
            ld a,(got+P_LAMP)
            or a
            ld bc,18*256+40
            jr nz,.lamp
            ld bc,8*256+22
.lamp:      ld a,b
            srl a
            ld e,a
            ld a,l
            sub e
            jr nc,.l0
            xor a
.l0:        and $FE
            ld e,a
            ld a,32
            sub b
            cp e
            jr nc,.l1
            ld e,a
.l1:        ld a,e
            ld (darken.wl),a              ; the window's left byte
            ld a,32
            sub b
            sub e
            ld (darken.wr),a              ; bytes to the right of it
            push bc
            ld hl,(hy)
            ld de,(camy)
            or a
            sbc hl,de
            pop bc
            ld a,c
            srl a
            add a,7
            ld e,a
            ld a,l
            sub e
            jr nc,.t0
            xor a
.t0:        ld e,a
            ld a,VROWS
            sub c
            cp e
            jr nc,.t1
            ld e,a
.t1:        ld a,e                  ; its top row
            ld (darken.wt),a
            ld (cv_top),a
            add a,c
            ld (darken.wb),a
            ld a,c
            ld (cv_n),a
            ret
darken:     ld hl,BUF               ; above
            ld a,(.wt)
            call .rows
            ld a,(.wb)
            ld c,a
            call .rowat
            ld a,VROWS
            sub c
            call .rows              ; below
            ld a,(.wt)              ; beside
            ld c,a
            call .rowat
            ld a,(.wl)              ; pushes left out: 16 - half of the bytes
            srl a
            neg
            add a,16
            ld (.j1+1),a
            ld a,(.wr)
            srl a
            neg
            add a,16
            ld (.j2+1),a
            ld a,(.wl)
            ld e,a
            ld d,0
            add hl,de               ; the end of a row's left part
            ld a,(.wt)
            ld c,a
            ld a,(.wb)
            sub c
            ld b,a
            ld (sprsp),sp
.row:       ld sp,hl
            ld de,$AAAA
.j1:        jr .p1
.p1:        db $D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5
            ld a,(.wl)              ; to the end of the row
            neg
            add a,32
            ld e,a
            ld d,0
            add hl,de
            ld sp,hl
            ld de,$AAAA
.j2:        jr .p2
.p2:        db $D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5
            ld a,(.wl)
            ld e,a
            ld d,0
            add hl,de
            ld a,b
            and 7
            jr nz,.n
            exx                     ; (a tick without the stack)
            add hl,de
            ld a,h
            add a,a
            sbc a,a
            and c
            xor b
            ld (LATCH),a
            exx
.n:         djnz .row
            ld sp,(sprsp)
            ld a,10
            jp tickpoll
.rowat:     ld l,c                  ; row C -> HL
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF
            add hl,de
            ret
; A whole rows from HL on
.rows:      or a
            ret z
            ld b,a
            ld e,0                  ; HL + A x 32: the end is where the stack starts
            srl a
            rr e
            srl a
            rr e
            srl a
            rr e
            ld d,a
            add hl,de
            ld (sprsp),sp
            ld sp,hl
            ld de,$AAAA
.r:         db $D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5,$D5
            ld a,b
            and 7
            jr nz,.rn
            exx
            add hl,de
            ld a,h
            add a,a
            sbc a,a
            and c
            xor b
            ld (LATCH),a
            exx
.rn:        djnz .r
            ld sp,(sprsp)
            ld a,8
            jp tickpoll
.wl:        db 0
.wr:        db 0
.wt:        db 0
.wb:        db 0
