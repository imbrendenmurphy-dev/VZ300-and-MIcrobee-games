; ===========================================================================
;  ovl_split.asm (1.0) - overlay slot 12: bold and underline in the 32 x 16 text
;  styles.  The overlay only copies the code at SPLA to the hidden part of the
;  video RAM (VRAM+512, free in text mode); st_idle (styles.asm) copies it back to
;  SPLA and jumps there while no key is down.
; ===========================================================================
        include "mainsym.inc"
        org OVLA
        dw 0                ; build id (build.py)
        ld hl,SPLA
        ld de,VRAM+512
        ld bc,SPLN
        ldir
        ld a,2
        ld (splld),a
        xor a
        ret
kt      equ $8600           ; what the beam code shows: region, 0, lines; ...
scol    equ $8700           ; 32 columns as 0 / 1, end mark
kssp    equ $8730           ; (ksb and ksv must be on one page)
ksb     equ $8732           ; blink counter
ksv     equ $8733           ; cursor cell: on, off
sgp     equ $8744           ; free region RAM
sgb     equ $8746           ; the all-green region
sgt     equ $8748           ; next entry in kt
sgn     equ $874A           ; green lines not yet in kt
sgr     equ $874B           ; row's first byte in STY (low)
sg4     equ $874C           ; 4 bytes

        org SPLA
; ---- 32 x 16 text: bold = the letters (lines 2-9 of 12) in orange, underline =
; lines 10 and 11.  A line is 228 T, a character 4 T (a NOP).  IM 2 + HALT meets
; the field sync, one look at its end trims the jitter to 1 T.  Ends when a key
; or the joystick is used.
split:  call sg_gen
        ret c
        push iy
        ld hl,SECBUF        ; IM 2: the vector table in the (free) sector buffer
        ld de,SECBUF+1
        ld bc,256
        ld (hl),$F9
        ldir
        ld a,$C3
        ld ($F9F9),a
        ld hl,ks_irq
        ld ($F9FA),hl
        ld hl,$FFFF         ; (a FAT sector kept there is gone)
        ld (fatcache),hl
        ld a,l
        ld (fatcache+2),a
        ld a,SECBUF/256
        ld i,a
        ld hl,(curcell)     ; the two looks of the cursor cell
        ld de,0             ; (none: a write to the ROM)
        ld a,h
        inc a
        jr z,sl_nc
        ld b,h
        ld c,l
        ld de,SCR
        add hl,de
        ld a,(hl)
        and $7F
        push bc
        push af
        call draw_cell
        pop af
        pop bc
        ld hl,VRAM
        add hl,bc
        ld e,(hl)
        push hl
        push de
        or $80
        call draw_cell
        pop de
        pop hl
        ld a,e
        ld (ksv+1),a
        ld a,(hl)
        ld (ksv),a
        ex de,hl
sl_nc:  ld (ksw+1),de
        xor a
        ld (ksb),a
        ld (kssp),sp
        im 2
sl_w:   ld a,(LATCH)        ; not in the middle of a field sync
        rla
        jr nc,sl_w
ks_hlt: ei
        halt
ks_irq: ld sp,(kssp)        ; 20   (from here to the picture every T counts)
        ld hl,ksb           ; 10
        inc (hl)            ; 11
        ld a,(hl)           ; 7
        and 16              ; 7
        rrca                ; 16
        rrca
        rrca
        rrca
        add a,ksv&255       ; 7
        ld l,a              ; 4
        ld a,(hl)           ; 7
ksw:    ld (0),a            ; 13   = 102
        ld bc,525           ; 10
stks_1:   dec bc              ; 24 each
        ld a,b
        or c
        jp nz,stks_1
        ld a,i              ; 25   = 12,737
        nop
        nop
        nop
        nop
        ld a,(LATCH+$7FF)   ; 13   field sync over yet?
        rla                 ; 4
        jr c,stks_2           ; 12 / 7 + 7
        ld a,0
stks_2:   ld bc,586           ; 10
ks_3:   dec bc
        ld a,b
        or c
        jp nz,ks_3
        jp ks_4             ; 10
ks_4:   ld hl,LATCH         ; 10
        ld de,$1000         ; 10   D = orange, E = green
        ld iy,ks_ret        ; 14
        ld sp,kt            ; 10
        pop ix              ; 14
        pop bc              ; 10
ks_l:   jp (ix)             ; 8    the region: 162 T, jp (iy)  8
ks_ret: dec b               ; 4
        jr z,ks_nx          ; 12 / 7
        ld a,i              ; 29
        nop
        nop
        nop
        nop
        nop
        jp ks_l             ; 10
ks_nx:  pop ix              ; 14
        pop bc              ; 10
        jp ks_l             ; 10   = 228
ks_end: ld sp,(kssp)        ; the last "region": under 2 lines to the next field sync
        ld a,(LATCH)
        or $C0
        inc a
        jr nz,ks_out
        ld a,(joyon)
        or a
        jr z,ks_hlt
        in a,($2C)
        cpl
        and $0F
        jr nz,ks_out
        in a,($2E)
        bit 4,a
        jr nz,ks_hlt
ks_out: im 1
        pop iy
        ld hl,(curcell)     ; (its cell was written past flush)
        jp rn_inv

; ---- the table kt and the line regions, from STY.  C = no room
sg_gen: ld hl,CLIPF         ; free RAM: the overlay area after a small clipboard
        ld a,(clipbank)
        or a
        jr nz,sg_1
        ld de,(cliplen)
        add hl,de
sg_1:   ld (sgp),hl
        ld hl,kt
        ld (sgt),hl
        ld hl,0
        ld (sg4),hl
        ld (sg4+2),hl
        call sg_reg
        ret c
        ld (sgb),de
        ld a,12             ; the title bar
        ld (sgn),a
        ld a,4
        ld (sgr),a
        ld a,(docrows)
        ld b,a
sg_row: push bc
        ld a,(LATCH)        ; a key: not now
        or $C0
        inc a
        jp nz,sg_x
        ld a,(sgr)
        ld l,a
        ld h,STY/256
        call sg_4
        jr z,sg_nb
        ld a,2              ; bold: lines 2-9
        call sg_grn
        call sg_reg
        jr c,sg_x
        ld a,8
        call sg_put
        jr sg_u
sg_nb:  ld a,10
        call sg_add
sg_u:   ld a,(sgr)          ; underline: lines 10, 11 (only 11 under bold letters)
        or 64
        ld l,a
        ld h,STY/256
        call sg_4
        ld a,2
        jr z,sg_nu
        ld hl,sg4           ; line 10: underline and not bold
        ld a,(sgr)
        ld e,a
        ld d,STY/256
        ld b,4
sg_m:   ld a,(de)
        cpl
        and (hl)
        ld (hl),a
        inc hl
        inc de
        djnz sg_m
        xor a
        call sg_grn
        call sg_reg
        jr c,sg_x
        ld a,1
        call sg_put
        ld a,(sgr)
        or 64
        ld l,a
        ld h,STY/256
        call sg_4
        call sg_reg
        jr c,sg_x
        ld a,1
        call sg_put
        xor a
sg_nu:  call sg_add
        ld hl,sgr
        ld a,(hl)
        add a,4
        ld (hl),a
        pop bc
        djnz sg_row
        ld de,ks_end
        ld a,1
        call sg_put
        or a
        ret
sg_x:   pop bc
        scf
        ret
sg_add: ld hl,sgn           ; A more green lines
        add a,(hl)
        ld (hl),a
        ret
sg_grn: call sg_add         ; ... and all of them into the table
        ld a,(hl)
        ld (hl),0
        or a
        ret z
        ld de,(sgb)
sg_put: ld hl,(sgt)         ; A lines of region DE
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld (hl),0
        inc hl
        ld (hl),a
        inc hl
        ld (sgt),hl
        ret
sg_4:   ld de,sg4           ; 4 bytes of a bitmap -> sg4; Z = none set
        ld bc,$0400
sg_4l:  ld a,(hl)
        inc hl
        ld (de),a
        inc de
        or c
        ld c,a
        djnz sg_4l
        or a
        ret

; sg4 (32 columns) -> DE = code that shows one line of them in exactly 162 T, then
; jp (iy).  LD (HL),r takes 7 T, so a change needs 2 columns (a single column
; goes with its neighbour) and is 1 T short, made up by LD A,I (9 T for 2 columns).
sg_reg: ld hl,(sgp)
        ld de,$10000-SPLA+60
        add hl,de
        ret c
        ld hl,sg4
        ld de,scol
        ld b,4
stsr_1:   ld c,(hl)
        inc hl
        push bc
        ld b,8
sr_2:   xor a
        rl c
        rla
        ld (de),a
        inc de
        djnz sr_2
        pop bc
        djnz stsr_1
        ld a,$FF
        ld (de),a
        ld a,(scol+1)
        ld (scol),a
        ld hl,scol+1
        ld b,31
sr_3:   ld a,(hl)
        dec hl
        ld c,(hl)
        inc hl
        cp c
        jr z,sr_4
        inc hl
        cp (hl)
        dec hl
        jr z,sr_4
        ld (hl),c
sr_4:   inc hl
        djnz sr_3
        ld hl,scol
        ld de,(sgp)
        push de
        ld c,0              ; C = T to make up
sr_run: ld a,(hl)
        cp $FF
        jr z,sr_fin
        ld b,0
sr_5:   inc b
        inc hl
        cp (hl)
        jr z,sr_5
        or a
        ld a,$73            ; ld (hl),e
        jr z,sr_6
        dec a               ; ld (hl),d
sr_6:   ld (de),a
        inc de
        inc c
        dec b
        dec b
sr_7:   ld a,b
        or a
        jr z,sr_run
        dec a
        jr z,sr_8
        ld a,c
        or a
        jr z,sr_8
        ld a,$ED            ; ld a,i
        ld (de),a
        inc de
        ld a,$57
        ld (de),a
        inc de
        dec c
        dec b
        dec b
        jr sr_7
sr_8:   ld a,c              ; inc hl = 6 T for 1 column (the latch is the whole of
        sub 2               ; $6800-$6FFF, so HL may move a little)
        jr c,sr_n
        ld c,a
        ld a,$23
        jr sr_e
sr_n:   xor a               ; nop
sr_e:   ld (de),a
        inc de
        dec b
        jr sr_7
sr_fin: ld a,$73            ; green for the border, then 27 + C T
        ld (de),a
        inc de
        ld a,c
        and 3
        ld l,a
        add a,a
        add a,a
        add a,a
        sub l
        ld hl,sr_pad
        add a,l
        ld l,a
        jr nc,sr_9
        inc h
sr_9:   ld a,c
        ld bc,7
        ldir
        rrca
        rrca
        and 63
        jr z,sr_b
        ld b,a
        xor a
sr_a:   ld (de),a
        inc de
        djnz sr_a
sr_b:   ex de,hl
        ld (hl),$FD         ; jp (iy)
        inc hl
        ld (hl),$E9
        inc hl
        ld (sgp),hl
        pop de
        or a
        ret
sr_pad: db $3E,0,0,0,0,0,0  ; 27 T
        db 0,0,0,0,0,0,0    ; 28
        db $ED,$57,0,0,0,0,0 ; 29
        db $ED,$57,$ED,$57,0,0,0 ; 30

        assert $ <= SPLA+SPLN
        assert $ <= OVLA+OVLSEC*512
