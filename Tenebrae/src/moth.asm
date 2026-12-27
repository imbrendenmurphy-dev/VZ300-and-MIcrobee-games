; =====================================================================
;  Her other shape: the moth.  hmode 3, hcurl 2 (seven rows high).  A third jump in mid-air, or the second without the organist's power.
;  It flies as long as there is dust on its wings, and gets new dust from any floor.  Too low to stand up?  Then it stays a moth.
; =====================================================================
DUSTN       equ 75                  ; pictures of flight
MOTHH       equ 7
; C = she is one now
to_moth:    ld a,(got)
            and 2
            ret z
            ld a,(dust)
            or a
            ret z
            call to_wing            ; (a hound may be under thorns)
            ccf
            ret nc
            xor a
            ld (atkt),a
            ld (hvx),a
            ld (hyf),a
            ld h,a
            ld l,a
            ld (hvy),hl
            ld a,3
            ld (hmode),a
            dec a
            ld (hcurl),a
            ld a,F_MOTH
            call sfx
            call moth_pan
            scf
            ret
; Herself again, in the air, if there is room.  C = yes
fold:       ld hl,(hx)
            ld de,(hy)
            ld b,TALL
            call fits
            ccf
            ret nc
            xor a
            ld (hcurl),a
            ld (hyf),a
            ld h,a
            ld l,a
            ld (hvy),hl
            inc a
            ld (hmode),a
            call panel_make
            scf
            ret
flying:     ld a,(pressed)
            and $30
            jr z,.on
            call fold
            jr nc,.on
            xor a
            ld (jbuf),a
            ld a,F_MOTH
            jp sfx
.on:        ld hl,dust
            ld a,(hl)
            or a
            jr z,.out
            ld a,(have)             ; the Librarian's powder: it lasts twice as long
            and 4
            jr z,.less
            ld a,(blink)
            rrca
            jr c,.dusty
.less:      dec (hl)
            call z,panel_dirty
            ld a,(hl)
.mod:       sub 15
            jr nc,.mod
            inc a
            call z,moth_pan         ; (at 14, 29 ...)
            jr .dusty
.out:       call fold
            ret c
.dusty:     ld a,(held)
            ld c,a
            bit 3,c
            jr z,.nr
            ld de,2
            xor a
            jr .side
.nr:        bit 2,c
            jr z,.ns
            ld de,-2
            ld a,1
.side:      ld (hface),a
            push bc
            push de
            call hstep
            pop de
            call nc,hstep
            pop bc
.ns:        bit 0,c
            jr z,.down
            ld a,(dust)
            or a
            jr z,.sink
            ld a,(blink)            ; its wings
            and 7
            ld a,F_WING
            call z,sfx
            ld b,2
.u:         push bc
            ld hl,(hx)
            ld de,(hy)
            dec de
            ld b,MOTHH
            call fits
            pop bc
            ret c
            ld (hy),de
            djnz .u
            ret
.down:      ld b,3
            bit 1,c
            jr nz,.d
.sink:      ld a,(blink)
            and 1
            ret z
            ld b,1
.d:         push bc
            ld hl,(hx)
            ld de,(hy)
            call floorat
            pop bc
            jr c,.floor
            inc de
            ld (hy),de
            djnz .d
            ret
.floor:     ld a,(dust)
            cp DUSTN
            ld a,DUSTN
            ld (dust),a
            call nz,moth_pan
            call fold
            ret nc
            xor a
            ld (hmode),a
            ld a,F_LAND
            jp sfx
panel_dirty:
            ld a,1
            ld (pandirt),a
            xor a
            ret
; Five specks of dust where the weapon's name was
moth_pan:   push hl
            push bc
            ld a,1
            ld (pandirt),a
            ld a,(dust)
            ld c,a
            ld hl,panwant+27
            ld b,5
.p:         ld a,c
            or a
            ld a,G_COLD
            jr z,.s
            ld a,c
            sub 15
            jr nc,.k
            xor a
.k:         ld c,a
            ld a,G_HOT
.s:         ld (hl),a
            inc hl
            djnz .p
            pop bc
            pop hl
            ret
moth_draw:  ld a,(blink)
            and 2
            ld hl,A_MOTH
            add a,l
            ld l,a
            jr nc,.h
            inc h
.h:         ld bc,(hx)
            ld de,(hy)
            dec de
            jp draw

; ---------------------------------------------------------------- where she has been: 64 x 18 squares of 64 x 64 dots, a bit each.  Two to four of them round the middle of the view, in turn
mark:       ld a,(blink)            ; (every other picture is often enough)
            rrca
            ret c
            ld c,a
            and 1                   ; x = camx + 32, or + 96
            rrca
            rrca
            add a,32
            ld e,a
            ld d,0
            ld hl,(camx)
            add hl,de
            add hl,hl               ; / 64
            add hl,hl
            ld b,h                  ; B = 0 to 63
            ld a,c
            and 2                   ; y = camy + 12, or + 44
            add a,a
            add a,a
            add a,a
            add a,a
            add a,12
            ld e,a
            ld d,0
            ld hl,(camy)
            add hl,de
            add hl,hl
            add hl,hl
            ld a,b                  ; H rows of 8
            rrca
            rrca
            rrca
            and 7
            ld l,a
            ld a,h
            add a,a
            add a,a
            add a,a
            or l
            ld e,a
            ld a,(warm)
            or a
            ld hl,seen
            jr z,.c
            ld hl,seen+144
.c:         ld d,0
            add hl,de
            ld a,b
            and 7
            inc a
            ld b,a
            ld a,$80
.b:         rlca
            djnz .b
            or (hl)
            ld (hl),a
            ret
