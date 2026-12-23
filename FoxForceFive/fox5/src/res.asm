; =====================================================================
;  The resident part, $4800 in RAM bank 1 (port $37 = 3): it stays while the film player and the flying engine take
;  turns at $8000.  The card loader, what the game remembers, and (front.asm) the pages between flights.
; =====================================================================
            org RES
            dw IDENT
r_sdhc:     db 0
joyok:      db 0                    ; 0: no joystick interface (joytest)
            ; ---- the first start
            ld sp,STACK
            ld a,$FF
            ld (r_rmode),a
            call sc_load
            xor a
; ---------------------------------------------------------------- film: clip A
go_film:    di
            ld sp,STACK
            ld (r_clip),a
            call joytest
            ld hl,PLAYU
            ld de,$8000
            ld b,2
            ld ix,r_sums
            call r_prog
            ld hl,CLIPU
            ld de,$4000
            ld b,1
            ld ix,r_sums+2
            call r_prog
            ld hl,KERNU
            ld de,$8A00
            ld b,8
            ld ix,r_sums+4
            call r_prog
            jp $8000
; ---------------------------------------------------------------- the engine: A = what for (see front.asm)
go_eng:     di
            im 1
            ld sp,STACK
            ld (g_mode),a
            call joytest
            ld hl,ENGU
            ld de,$8000
            ld b,4
            ld ix,r_sums+6
            call r_prog
            jp $8000
; A program: B units from unit HL on to DE, and only the right one will do (its sum is at IX; build.py puts it there).  What
; comes from a card that has lost its place must never be run: then it is brought to order and asked again.
r_prog:     ld c,6
.try:       push bc
            push hl
            push de
            xor a
            call r_load
            pop de
            push de
            jr c,.bad
            ld h,d                  ; every 16th byte, as csum in build.py
            ld l,e
            ld a,b                  ; (r_load has counted B down)
            pop de
            pop af
            pop bc
            push bc
            push af
            push de
            ld a,b                  ; pages
            add a,a
            add a,a
            add a,a
            add a,h
            ld c,a                  ; the page after the end
            ld de,0
.s:         ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            ld a,l
            add a,16
            ld l,a
            jr nc,.s
            inc h
            ld a,h
            cp c
            jr nz,.s
            ld a,e
            cp (ix+0)
            jr nz,.bad
            ld a,d
            cp (ix+1)
            jr nz,.bad
            pop de
            pop hl
            pop bc
            ret
.bad:       ld bc,1100              ; whatever it is sending, let it, then stop it
.dr:        call r_in
            dec bc
            ld a,b
            or c
            jr nz,.dr
            call r_stop
            pop de
            pop hl
            pop bc
            dec c
            jr nz,.try
            jp r_dead
r_sums:     ds 8
; Is there a joystick interface?  Without one its ports read as whatever is left on the data bus: all ones, all zeros, the
; port's number, noise.  A line that seems held for ever would shut the keyboard out, so the joystick counts only once every line
; we use has been seen at rest 256 times running.  Asked again before each program until it is: a stick held now is found later.
joytest:    ld a,(joyok)
            or a
            ret nz
            ld bc,$001F
.l:         in a,($2C)
            and c
            ld c,a
            in a,($2E)
            or 15
            and c
            ld c,a
            in a,($2D)
            or 15
            and c
            ld c,a
            djnz .l
            cp $1F
            ret nz
            ld (joyok),a
            ret
r_dead:     ld a,(LATCH)            ; the card has gone: a striped screen says so
            ld hl,VRAM
            ld bc,2048
.l:         ld (hl),$0F
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            jr $

            include "load.asm"

; ---------------------------------------------------------------- the score table: one sector of the file (unit SCOREU)
; 8 "FOXTALES", furthest stage, then 8 x (3 initials, 6 digits, stage), a checksum
SCLEN       equ 90
sc_unit:    xor a
            ld hl,SCOREU
            jp r_unit
sc_load:    call sc_read
            jr c,.no
            ld hl,scbuf             ; a good one?
            call sc_sum
            ld a,(scbuf+SCLEN-1)
            cp c
            ret z
.no:        ld hl,sc_first          ; no: the table every new pilot finds
            ld de,scbuf
            ld bc,SCLEN
            ldir
            ret
sc_sum:     ld b,SCLEN-1
            ld c,$5A
.l:         ld a,(hl)
            add a,c
            rlca
            ld c,a
            inc hl
            djnz .l
            ret
; the sector -> scbuf.  C = it cannot be read, or it is not a score table
sc_read:    call sc_unit
            ld a,$51
            call r_command
            call r_token
            ret c
            ld de,scbuf
            ld bc,512
.b:         call r_in
            ld l,a
            ld a,b                  ; only the first SCLEN bytes are kept
            cp 2
            jr z,.k
            cp 1
            jr nz,.n
            ld a,c
            cp 512-SCLEN-256+1
            jr c,.n
.k:         ld a,l
            ld (de),a
            inc de
.n:         dec bc
            ld a,b
            or c
            jr nz,.b
            call r_in
            call r_in
            ld hl,scbuf
            ld de,sc_first
            ld b,8
.m:         ld a,(de)
            cp (hl)
            scf
            ret nz
            inc hl
            inc de
            djnz .m
            or a
            ret
; scbuf -> the sector, but only if what is there now is a score table.  (Superbikes' writer.)
sc_save:    ld hl,scbuf
            ld de,sc_new
            ld bc,SCLEN
            ldir
            ld hl,sc_new
            call sc_sum
            ld a,c
            ld (sc_new+SCLEN-1),a
            call sc_read
            push af
            ld hl,sc_new
            ld de,scbuf
            ld bc,SCLEN
            ldir
            pop af
            ret c
            call sc_unit
            ld a,$58                ; CMD24
            call r_command
            ld b,20
.r1:        call r_in
            cp $FF
            jr nz,.got
            djnz .r1
            ret
.got:       or a
            ret nz
            ld a,$FF
            out (SPI),a
            nop
            nop
            ld a,$FE
            out (SPI),a
            ld hl,scbuf
            ld bc,512
.d:         ld a,(hl)
            out (SPI),a
            inc hl
            dec bc
            ld a,b
            cp 1                    ; past the table: zeros
            jr nz,.z
            ld a,c
            cp 512-SCLEN-256
            jr nz,.z
            ld hl,zeros
.z:         ld a,h
            cp HIGH(zeros)
            jr nz,.nz
            ld a,l
            cp LOW(zeros)+1
            jr nz,.nz
            dec hl
.nz:        ld a,b
            or c
            jr nz,.d
            ld a,$FF
            out (SPI),a
            nop
            nop
            out (SPI),a
            nop
            ld b,20
.resp:      call r_in
            cp $FF
            jr nz,.rgot
            djnz .resp
            ret
.rgot:      call r_in               ; (some take a byte or two before they say they are busy)
            call r_in
            ld hl,0
.busy:      call r_in
            inc a
            ret z
            dec hl
            ld a,h
            or l
            jr nz,.busy
            ret
zeros:      db 0,0

; ---------------------------------------------------------------- shield cells (here because the engine is full)
; Enemy (ohdr) was a big ship.  Keeps A, BC
cell_new:   push af
            ld hl,ohdr+1
            ld a,(hl)
            cp 14
            jr nc,.x1
            ld a,14
.x1:        cp 114
            jr c,.x2
            ld a,113
.x2:        ld (cellx),a
            cp 64                   ; across the picture: it has to be chased a little
            ld a,2
            jr c,.r
            ld a,-2
.r:         ld (celld),a
            inc hl
            ld a,(hl)
            cp 8
            jr nc,.y1
            ld a,8
.y1:        cp 43
            jr c,.y2
            ld a,42
.y2:        ld (celly),a
            ld a,1
            ld (cell),a
            ld hl,s_cell
            ld (note),hl
            ld a,40
            ld (notet),a
            pop af
            ret

; It hangs there for five seconds, is thrown aside, drifts to the middle, and is ours when the sight is on it.  Then their fire, as before
cell_go:    ld hl,cell
            ld a,(hl)
            or a
            jp z,balls_go
            inc a
            cp 126
            jr c,.on
            xor a
.on:        ld (hl),a
            jp z,balls_go
            ld e,a
            ld a,(over)
            or a
            jp nz,balls_go
            ld a,e
            cp 17
            jr nc,.drift
            ld hl,cellx
            ld a,(celld)
            add a,(hl)
            ld (hl),a
            jr .still
.drift:     and 3
            jr nz,.still
            ld hl,cellx
            ld b,64
            call .to
            inc hl
            ld b,26
            call .to
.still:     ld a,(cellx)
            ld (bx),a
            ld (tgx),a              ; (the demo pilot wants it, too)
            ld d,a
            ld a,(celly)
            ld (by),a
            ld (tgy),a
            ld c,a
            ld a,e
            cp 12                   ; let it be seen first
            jr c,.small
            ld a,(sightx)
            sub d
            add a,10
            cp 21
            jr nc,.draw
            ld a,(sighty)
            sub c
            add a,8
            cp 17
            jr c,.ours
.draw:      ld a,e
            cp 96                   ; it is going: be quick
            jr c,.big
            bit 1,a
            jp nz,balls_go
.big:       rrca
            rrca
            and 1
            inc a
            jr .art
.small:     xor a
.art:       ld hl,A_CELL
            call centred
            jp balls_go
.to:        ld a,(hl)
            cp b
            ret z
            jr c,.up
            dec (hl)
            ret
.up:        inc (hl)
            ret
.ours:      xor a
            ld (cell),a
            ld a,(shield)           ; half a shield, and points
            add a,MAXSH/2
            cp MAXSH
            jr c,.s
            ld a,MAXSH
.s:         ld (shield),a
            ld hl,s_got
            ld (note),hl
            ld a,30
            ld (notet),a
            ld a,11
            call sfx
            ld b,5
            call add_score
            call bars
            jp balls_go

            include "../build/front.inc"       ; words and tables

; ---------------------------------------------------------------- what the game remembers
r_lba:      ds 4
r_odd:      db 0
r_last:     dw EXTS
r_clip:     db 0
r_next:     db 0                    ; the clip after a page with numbers
r_rmode:    db $FF
g_mode:     db 0
g_stage:    db 1                    ; 1-7
g_score:    ds 6
g_lives:    db 3
g_kills:    dw 0                    ; in this stage
g_total:    dw 0
g_lost:     db 0                    ; ships lost in this stage
g_demo:     db 0                    ; which stage the demo flies next
scbuf:      ds 90
sc_new:     ds 90
resend:
            assert resend <= SCRIPT
SCRIPTEND   equ $6400               ; (above: other games' saves in this bank)
