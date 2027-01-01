; =====================================================================
;  The line.  Once we have it, one ring within reach is always chosen and marked; Q looks up at it, M and , choose another, S throws the chain and pulls us up.
;  Hanging from a ring: M and , choose the next, S goes there at once.  tests/Pilot.cs does the same sums.
; =====================================================================
RDX         equ 96                  ; how far a ring may be: dots to a side,
RDY         equ 52                  ; rows up (the view must hold us both),
RDN         equ 20                  ; and from one ring to another so many rows down
THROW       equ 4                   ; pictures that the chain flies
MARKR       equ 8

; Once a picture, before hero.  (sel): 0 none, 1 the best one, 2 chosen by hand
rings:      ld a,(got+P_LINE)
            or a
            ret z
            ld hl,(rg_rings)
            inc hl
            ld a,(hl)
            inc a
            jr z,.none
            ld a,(hmode)
            cp 4
            ret z
            ld a,(sel)              ; another one?
            or a
            jr z,.auto
            ld a,(pressed)
            and 12
            jr z,.stay
            call aiming
            jr nz,.stay
            ld a,(pressed)
            and 8
            ld (rside),a            ; to the right?
            ld a,1
            call .scan              ; (none that way: it stays as it is)
            jr nc,.stay
            ld a,2
            ld (sel),a
            ret
.stay:      ld a,(sel)
            cp 2
            jr nz,.auto
            call aiming             ; what was chosen by hand stays chosen while we aim, and it is within reach
            jr nz,.auto
            ld hl,(selx)
            ld (ringx),hl
            ld hl,(sely)
            ld (ringy),hl
            call inreach
            ret c
.auto:      ld a,(blink)
            rrca
            ret c
            xor a
            call .scan
            ld a,0
            jr nc,.none1
            inc a
.none1:     ld (sel),a
            ret
.none:      xor a
            ld (sel),a
            ret
; A = 0: the nearest, better ahead of us than behind; 1: the next one on (rside) from the chosen one.  C = found, -> (selx), (sely)
.scan:      ld (rhow),a
            ld a,255
            ld (rbest),a
            ld hl,(rg_rings)
.l:         ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,d
            inc a
            jp z,.end
            ld (rtx),de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (rty),de
            push hl
            ld hl,(rtx)
            ld a,(rhow)
            or a
            jr z,.near
            ld de,(selx)
            call apart              ; which side of the chosen one, how far?
            or a
            jr z,.n
            ld c,a
            ld a,(sidebit)          ; 1 = to the left
            ld b,a
            ld a,(rside)
            or a
            ld a,1
            jr z,.s
            xor a
.s:         cp b
            jr nz,.n
            jr .rate
.near:      ld de,(hx)
            call apart
            cp RDX+1
            jr nc,.n
            ld c,a
            cp 8
            jr c,.rate
            ld a,(sidebit)
            ld b,a
            ld a,(hface)
            cp b
            jr z,.rate
            ld a,c
            add a,128
            ld c,a
.rate:      ld a,(rbest)
            cp c
            jr c,.n
            jr z,.n
            push bc                 ; ((ringx) only matters while a line pulls us)
            ld hl,(rtx)
            ld (ringx),hl
            ld hl,(rty)
            ld (ringy),hl
            call inreach
            pop bc
            jr nc,.n
            ld a,c
            ld (rbest),a
            ld hl,(rtx)
            ld (rfx),hl
            ld hl,(rty)
            ld (rfy),hl
.n:         pop hl
            jp .l
.end:       ld a,(rbest)
            cp 255
            ret nc
            ld hl,(rfx)
            ld (selx),hl
            ld hl,(rfy)
            ld (sely),hl
            scf
            ret
; Z = we are choosing: on a floor with Q held, or hanging from a ring
aiming:     ld a,(hmode)
            cp 5
            ret z
            or a
            ret nz
            ld a,(hcurl)
            or a
            ret nz
            ld a,(held)
            cpl
            and 1
            ret
; Can we throw a line to (ringx, ringy)?  C = yes
inreach:    ld hl,(ringx)
            ld de,(hx)
            or a
            sbc hl,de
            ld a,l                  ; -96 to 96
            add a,RDX
            jr c,.w
            ld b,a
            ld a,h
            or a
            jr z,.w0
            ld a,b                  ; (negative, and too far)
            or a
            ret
.w0:        ld a,b
            jr .w1
.w:         ld a,h                  ; the sum went over: right only for a small negative one
            inc a
            jr z,.wn
            or a
            ret
.wn:        ld a,l
            add a,RDX
.w1:        cp RDX*2+1
            ret nc
            ld a,l
            ld (rdx_),a
            ld hl,(hy)
            ld de,(ringy)
            or a
            sbc hl,de               ; so many rows up
            ld de,RDN
            add hl,de
            ld a,h
            or a
            jr nz,.no
            ld a,l
            cp RDN+RDY+1
            ret nc
            ld b,a
            ld a,(hmode)
            cp 5
            jr nz,.floor
            ld a,b                  ; hanging: any but the one we hang from
            cp RDN+11
            jr nz,.free
            ld a,(rdx_)
            or a
            jr nz,.free
.no:        or a
            ret
.floor:     ld a,b
            cp RDN+14
            ccf
            ret nc
.free:      ld a,RDN+8              ; from our chest to the ring, seen from us
            sub b
            call .x32               ; an eighth of the way, 8.8
            ld (.dy+1),hl
            ld a,(rdx_)
            call .x32
            ld (.dx+1),hl
            ld hl,0
            ld (.ax+1),hl
            ld (.ay+1),hl
            ld b,7
.step:
.ax:        ld hl,0
.dx:        ld de,0
            add hl,de
            ld (.ax+1),hl
            ld a,h
            call sext
            ld hl,(hx)
            add hl,de
            push hl
.ay:        ld hl,0
.dy:        ld de,0
            add hl,de
            ld (.ay+1),hl
            ld a,h
            call sext
            ld hl,(hy)
            add hl,de
            ld de,-8
            add hl,de
            ex de,hl
            pop hl
            call cellat
            call stops
            ccf
            ret nc
            djnz .step
            scf
            ret
.x32:       ld h,a                  ; signed A x 256 / 8
            ld l,0
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            ret
; Fire has just been pressed.  C = we are on our way
findring:   ld a,(sel)
            or a
            ret z
            ld a,(hmode)
            cp 5
            jr z,.go
            cp 4                    ; (one at a time)
            ret z
            ld a,(held)
            rrca
            ret nc
.go:        ld hl,(selx)
            ld (ringx),hl
            ld hl,(sely)
            ld (ringy),hl
            call inreach
            ret nc
            ld hl,(hx)
            ld (zx),hl
            ld hl,(hy)
            ld (zy),hl
            ld a,4
            ld (hmode),a
            xor a
            ld (zt),a
            ld (hvx),a
            ld (hdash),a
            ld (hrun),a
            ld (hwind),a
            ld h,a
            ld l,a
            ld (hvy),hl
            ld a,(rdx_)
            or a
            jr z,.f
            rlca
            and 1
            ld (hface),a
.f:         ld a,F_LINE
            call sfx
            scf
            ret
; the chain flies; then it pulls us, along a straight line: 8 pictures, or 16 if it is far
zipping:    ld hl,zt
            inc (hl)
            ld a,(hl)
            sub THROW
            jr z,.caught
            ret c
            ld c,a
            ld hl,(ringx)
            ld de,(zx)
            or a
            sbc hl,de
            ld b,l                  ; B = across, D = down
            ld hl,(ringy)
            ld de,11
            add hl,de
            ld de,(zy)
            or a
            sbc hl,de
            ld d,l
            ld e,16
            ld a,b
            call .far
            jr nc,.long
            ld a,d
            call .far
            jr nc,.long
            sla c
.long:      ld a,c                  ; so many sixteenths
            cp e
            jr nc,.there
            push de
            ld a,b
            call .part
            ld hl,(zx)
            add hl,de
            res 0,l
            ld (hx),hl
            pop de
            ld a,d
            call .part
            ld hl,(zy)
            add hl,de
            ld (hy),hl
            ret
.there:     ld hl,(ringx)
            ld (hx),hl
            ld hl,(ringy)
            ld de,11
            add hl,de
            ld (hy),hl
            ld a,5
            ld (hmode),a
            xor a
            ld (sel),a
.caught:    ld a,F_GLANCE
            jp sfx
.far:       or a                    ; NC = more than 64
            jp p,.p
            neg
.p:         cp 65
            ret
.part:      ld l,a                  ; signed A x C / 16 -> DE
            rlca
            sbc a,a
            ld h,a
            ex de,hl
            ld hl,0
            ld b,c
.m:         add hl,de
            djnz .m
            ld b,4
.d:         sra h
            rr l
            djnz .d
            ex de,hl
            ret
hanging:    ld a,(held)
            and 12
            jr z,.nof
            bit 2,a
            ld a,0
            jr z,.f
            inc a
.f:         ld (hface),a
.nof:       ld a,(jbuf)
            or a
            jr nz,.leap
            ld a,(held)
            bit 1,a
            ret z
            ld hl,0
            jr .go
.leap:      xor a
            ld (jbuf),a
            ld a,F_JUMP
            call sfx
            ld hl,JUMPV
.go:        ld (hvy),hl
            ld a,1
            ld (hmode),a
            ret
