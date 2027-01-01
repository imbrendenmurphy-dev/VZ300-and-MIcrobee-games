; =====================================================================
;  Water that moves.  Called at the end of copyview, so whoever is in it is drawn over it, and the dark hides it.
;  Every surface is a wave that travels; on the ripples below run glints; currents carry foam; and rings go out from us.
;  rg_surf: db row, first cell, last+1, ... $FF   (cells of 4 x 4 dots)
;  rg_pools: 0, or for each fifth row of the land (1, 6, 11 ..., where the ripples are painted) dw 0 or where its still waters are, from left to right: db last cell+1, first, ... $FF,$FF
;  rg_flow: the same for those that run (all to the left), after a db: the first row that has any
;  WAVE (build.py): for each of 4 shifts, 40 bytes of the upper row and 40 of the lower; it repeats after 32 dots
; =====================================================================
water:      ld a,(wcalm)
            or a
            ret nz
            ld a,(warm)
            or a
            ret z
            ld hl,wclk
            inc (hl)
            call viewx
            ld (wcx),a
            ld a,$FF
            ld (hsurf),a
            ld hl,(camy)            ; which of them are in the picture at all?
            srl h
            rr l
            srl h
            rr l
            ld e,l
            ld hl,(rg_surf)
            jr .s
.not:       inc hl
            inc hl
            inc hl
.s:         ld a,(hl)
            sub e
            cp VROWS/4+1
            jr c,.see
            inc (hl)
            dec (hl)
            jp m,.under             ; ($FF)
            jr .not
.see:       ld a,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld c,(hl)
            inc hl
            push hl
            push de
            call .surf
            pop de
            pop hl
            jr .s
.under:     call pools
            ld a,(absent)
            ld hl,ovl               ; (what is solid is not there now)
            or (hl)
            ret nz
            jp wrings
; the surface A, cells B to C
.surf:      ld (sy),a
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld de,(camy)
            or a
            sbc hl,de
            ret c
            ld a,h
            or a
            ret nz
            ld a,l
            cp VROWS-1
            ret nc
            ld (srow),a
            ld a,(wcx)              ; is it ours?
            ld e,a
            ld a,b
            sub e
            jr nc,.l
            xor a
.l:         cp 32
            ret nc
            ld d,a                  ; D = its first byte in the picture
            ld a,(camx)
            and 2                   ; the view may start in the middle of a cell
            rrca
            ld l,a
            ld a,c
            sub e
            ret c
            sub l
            ret c
            cp 33
            jr c,.r
            ld a,32
.r:         sub d
            ret c
            ret z
            ld e,a                  ; E = bytes
            push de
            call .ours
            pop de
            ld a,(wclk)             ; which dot of the wave comes first
            rrca
            rrca
            and 31
            ld l,a
            ld a,(camx)
            add a,l
            ld l,a
            ld a,d
            add a,a
            add a,a
            add a,l
            and 31
            ld c,a
            and 3                   ; x 80
            add a,a
            add a,a
            add a,a
            add a,a
            ld l,a
            ld h,0
            ld b,h
            add a,a
            add a,a
            add a,l
            ld l,a
            srl c
            srl c
            add hl,bc
            ld bc,WAVE
            add hl,bc
            push hl
            ld a,(srow)
            call wrow
            ld c,d
            ld b,0
            add hl,bc
            ld c,e                  ; HL = there, DE = the wave
            pop de
            ex de,hl
            push bc
            push hl
            push de
            ldir
            pop hl
            ld bc,32
            add hl,bc
            ex de,hl
            pop hl
            ld c,40
            add hl,bc
            pop bc
            ldir
            ld a,20
            jp tickpoll
.ours:      ld hl,(hx)              ; do we stand in this one, head out?
            srl h
            rr l
            srl h
            rr l
            ld a,(wcx)
            ld h,a
            ld a,l
            sub h
            sub d
            ret c
            cp e
            ret nc
            ld a,(sy)
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ex de,hl
            ld hl,(hy)
            or a
            sbc hl,de
            ret c
            ld a,h
            or a
            ret nz
            ld a,l
            cp 16
            ret nc
            ld a,(srow)
            ld (hsurf),a
            ret
; row A of the picture -> HL.  Keeps BC, DE
wrow:       ld l,a
            ld h,HIGH(BUF)/8
            assert BUF == $6000
            sla l                   ; (row x 4 fits in L)
            sla l
            add hl,hl
            add hl,hl
            add hl,hl
            ret

; ---------------------------------------------------------------- what is below: on every fifth row, by turns, light on the ripple or a ripple that drifts
pools:      ld hl,(rg_pools)
            ld a,h
            or l
            ret z
            push hl
            ld hl,(camy)            ; the first such row in the picture, and which it is
            ld de,-40
            ld b,0
.f:         add hl,de
            jr nc,.s
            ld a,b
            add a,8
            ld b,a
            jr .f
.s:         ld a,l
            add a,40
.m:         sub 5
            jr c,.r
            inc b
            jr .m
.r:         neg                     ; 5 - (camy mod 5): 1 to 5
            inc a
            cp 5
            jr c,.k
            sub 5
            jr .n                   ; (camy is one, or the next one is less than a whole step away)
.k:         inc b
.n:         ld c,a                  ; C = its row in the picture, B = its number
            ld hl,(camdx)           ; while the view moves there is less time (the tune needs it), and a slow drift is not to be seen:
            ld a,h                  ; the ripples rest, and come back one after another; of the foam there is every other row
            or l
            ld hl,wstill
            jr z,.all
            ld (hl),0
            ld a,1
            jr .hv
.all:       ld a,(hl)
            cp 16
            jr nc,.hv0
            inc (hl)
.hv0:       xor a
.hv:        ld (whalf),a
            pop hl
            ld a,(camx)
            ld e,a
            ld a,(wclk)             ; the still ones go half a dot a picture, one to the right, one to the left
            srl a
            ld d,a
            sub e
            ld (wright),a
            xor a
            sub d
            sub e
            ld (wleft),a
            push bc
            ld a,(whalf)
            or a
            call z,.pass
            pop bc
            ld hl,(rg_flow)
            ld a,h
            or l
            ret z
            ld e,(hl)               ; are we so far down?
            inc hl
            ld a,b
            add a,VROWS/5
            cp e
            ret c
            ld a,(camx)             ; the currents: four dots, all to the left
            ld e,a
            ld a,(wclk)
            add a,a
            add a,a
            add a,e
            neg
            ld (wright),a
            ld (wleft),a
            ld a,1
.pass:      ld (wflow),a
            ld a,(whalf)            ; always the same ones, or they would jump about: the even numbers
            and b
            jr z,.even
            inc b
            ld a,c
            add a,5
            ld c,a
.even:
            ld e,b
            ld d,0
            add hl,de
            add hl,de
            ld a,b                  ; each has a place of its own: number x 55
            add a,a
            add a,a
            add a,a
            add a,b
            neg
            bit 0,b
            jr z,.line
            xor 64
.line:      ld (wplace),a
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            inc d
            dec d
            jr z,.dry
            ld a,(wflow)
            or a
            jr nz,.foam
            ld a,b
            and 7
            add a,a
            ld d,a
            ld a,(wstill)
            cp d
            jr c,.dry
.foam:      dec hl
            ld d,(hl)
            inc hl
            push hl
            push bc
            call one
            pop bc
            pop hl
.dry:       ld a,(whalf)
            or a
            jr z,.next
            inc hl                  ; (two rows on)
            inc hl
            inc b
            ld a,c
            add a,5
            ld c,a
            ld a,(wplace)
            add a,55
            ld (wplace),a
.next:      inc b
            ld a,c
            add a,5
            cp VROWS-2
            ld c,a
            jr nc,.done
            and 1
            ld a,12
            call z,tickv
            ld a,(wplace)
            add a,55
            jr .line
.done:      ld a,4
            jp tickpoll
; Row C, number B, the waters on it at DE, (wplace) in A as well
one:        ld a,(wright)
            bit 0,b
            jr nz,.w
            ld a,(wleft)
.w:         ld hl,wplace
            add a,(hl)
            and 127
            ld l,a                  ; L = its dot in the picture
            rrca
            rrca
            and 31
            cp 30
            ret nc
            ld h,a                  ; H = its byte
            ld a,(wcx)
            add a,h
            ret c
            add a,4                 ; does it lie in one of these waters?
            ret c
            ex de,hl
            push bc
            ld b,a
            ld a,(hl)
.past:      cp b
            jr nc,.here
            inc hl
            inc hl
            ld a,(hl)
            jr .past
.here:      inc hl
            ld a,b
            pop bc
            sub 4
            cp (hl)
            ret c
            ld a,(wflow)
            or a
            ld a,c
            jr nz,.f
            bit 1,b
            jr z,.li
            inc a                   ; a ripple that drifts, between two painted ones
            inc a
            call .at
            call .dr
            call .dr
.dr:        ld a,(de)
            cpl
            and (hl)
            ld (hl),a
            inc l
            inc de
            ret
.li:        call .at                ; green turns yellow, blue stays
            call .l1
            call .l1
.l1:        ld a,(de)
            and $55
            ld c,a
            ld a,(hl)
            rrca
            cpl
            and c
            or (hl)
            ld (hl),a
            inc l
            inc de
            ret
.f:         call .at                ; foam
            call .fo
            call .fo
.fo:        ld a,(de)
            and $55
            ld c,a
            ld a,(de)
            cpl
            and (hl)
            or c
            ld (hl),a
            inc l
            inc de
            ret
; row A, byte D, dot E -> HL = there, DE = its three masks
.at:        call wrow
            ld a,d
            or l
            ld l,a
            ld a,e
            and 3
            add a,a
            add a,a
            push hl
            ld hl,WIN
            ld e,a
            ld d,0
            add hl,de
            ex de,hl
            pop hl
            ret
WIN:        db $FF,$FF,0,0, $3F,$FF,$C0,0, $0F,$FF,$F0,0, $03,$FF,$FC,0

; ---------------------------------------------------------------- the rings we make: along the surface, or, below it, to both sides; and a bubble
wrings:     ld a,(hwet)
            or a
            ret z
            ld hl,rclk
            inc (hl)
            ld a,(hvx)              ; the more we move, the more of them
            or a
            jr z,.q
            inc (hl)
.q:         ld a,(hsurf)
            inc a
            jr z,.deep
            ld a,(hl)               ; ---- on the surface: two crests, half a turn apart
            call .crest
            ld a,(rclk)
            add a,16
.crest:     and 31
            srl a
            cp 13                   ; it dies away
            ret nc
            add a,6
            ld c,a
            ld a,(hx)               ; (the middle of the view is never far: 8 bits do)
            ld hl,camx
            sub (hl)
            ld b,a
            push bc
            add a,c
            call .top
            pop bc
            ld a,b
            sub c
            dec a
            dec a
.top:       cp 124
            ret nc
            ld e,a
            rrca
            rrca
            and 31
            ld d,a
            ld a,(hsurf)
            or a
            ret z
            dec a
            call wrow
            ld a,d
            or l
            ld l,a
            ld bc,32                ; only over the wave
            add hl,bc
            ld a,(hl)
            sbc hl,bc
            and $55
            ret z
            ld a,e
            and 3
            ld c,$FC                ; three dots
            ld b,0
            jr z,.t0
.ts:        srl c
            rr b
            srl c
            rr b
            dec a
            jr nz,.ts
.t0:        ld a,c
            call .t1
            inc l
            ld a,b
.t1:        ld d,a
            and $55
            ld e,a
            ld a,d
            cpl
            and (hl)
            or e
            ld (hl),a
            ret
.deep:      ld a,(hl)               ; ---- below: an arc to each side
            and 31
            cp 18
            jr nc,.bub
            srl a
            add a,6
            ld c,a
            ld b,0
            ld hl,(hx)
            push bc
            add hl,bc
            ld de,ARCR
            call .arc
            pop bc
            ld hl,(hx)
            or a
            sbc hl,bc
            ld de,ARCL
            call nc,.arc
.bub:       ld a,(wclk)             ; ---- the bubble: from our mouth up, as far as there is water
            and 63
            cp 24
            ret nc
            ld c,a
            ld hl,(hy)
            ld de,-13
            add hl,de
            ld e,c
            or a
            sbc hl,de
            ex de,hl
            ld hl,(hx)
            ld a,c
            and 4
            jr z,.w
            inc hl
            inc hl
.w:         call cellat
            cp 4
            ret nz
            call .place
            ret c
            ld c,$55
            jp .dot
; HL = its middle, DE = its shape: how much further in the first of its seven rows is, then the step to each next one
.arc:       push de
            ld de,(hy)
            push hl
            ld hl,-7
            add hl,de
            ex de,hl
            pop hl
            call cellat
            call iswet
            jr nz,.pop
            dec de
            dec de
            dec de
            call .place
            jr c,.pop
            ld a,d
            cp VROWS-6
            jr nc,.pop
            pop hl                  ; E = dot, D = row, HL = shape
            ld a,(hl)
            inc hl
            add a,e
            cp 124
            ret nc
            ld e,a
            push hl
            ld a,d
            call wrow
            ld a,e
            rrca
            rrca
            and 31
            or l
            ld l,a
            ld a,e
            and 3
            ld b,a
            ld a,$3F
            jr z,.a1
.a0:        rrca
            rrca
            djnz .a0
.a1:        ld c,a                  ; C = all but the dot
            pop de
            ld b,7
.a:         ld a,(hl)               ; (green is 0)
            and c
            ld (hl),a
            ld a,(de)               ; the next row: a dot to the right, to the left, or straight down
            inc de
            or a
            jr z,.down
            rla
            jr c,.lefta
            rrc c
            rrc c
            ld a,c
            cp $3F
            jr nz,.down
            inc l
            jr .down
.lefta:     rlc c
            rlc c
            ld a,c
            cp $FC
            jr nz,.down
            dec l
.down:      ld a,l
            add a,32
            ld l,a
            jr nc,.a2
            inc h
.a2:        djnz .a
            ld a,9
            jp tickpoll
.pop:       pop de
            ret
; HL, DE in the land -> E, D in the picture.  C = outside
.place:     push de
            ld de,(camx)
            or a
            sbc hl,de
            pop de
            ret c
            ld a,h
            or a
            jr nz,.no
            ld a,l
            cp 128
            ccf
            ret c
            ex de,hl
            push de
            ld de,(camy)
            or a
            sbc hl,de
            pop de
            ret c
            ld a,h
            or a
            jr nz,.no
            ld a,l
            cp VROWS
            ccf
            ld d,l
            ret
.no:        scf
            ret
; the dot E, row D in the colour C (0 green, $55 yellow).  Keeps BC, DE
.dot:       ld a,d
            call wrow
            ld a,e
            rrca
            rrca
            and 31
            or l
            ld l,a
            push bc
            ld a,e
            and 3
            ld b,a
            ld a,$C0
            jr z,.d0
.ds:        rrca
            rrca
            djnz .ds
.d0:        ld b,a
            and c
            ld c,a
            ld a,b
            cpl
            and (hl)
            or c
            ld (hl),a
            pop bc
            ret
ARCR:       db -2, 1,1,0,0,-1,-1,0
ARCL:       db 2, -1,-1,0,0,1,1,0

wcalm:      db 0                    ; 1: the water stands still (tests/bytes.py)
wclk:       db 0
rclk:       db 0
wcx:        db 0                    ; the view's first cell
sy:         db 0
srow:       db 0
hsurf:      db 0                    ; the row of the surface we are in, or $FF
wflow:      db 0
whalf:      db 0
wstill:     db 0                    ; pictures since the view last moved, up to 16
wleft:      db 0
wright:     db 0
wplace:     db 0
