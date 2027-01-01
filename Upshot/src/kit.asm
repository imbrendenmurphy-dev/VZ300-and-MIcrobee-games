; Pieces of PLUMMET's main.asm, unchanged: multiplying, the screen copier, letters, the joystick test, sound.
mul:        ld b,a
            xor h
            push af                 ; its sign
            bit 7,h
            call nz,neghl
            ld a,b
            or a
            jp p,.a
            neg
.a:         call mulgo
            pop af
            ret p
            jp neghl
; ... with A unsigned
mulgo:      ld c,a
            ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld a,c                  ; A x HL / 256 by quarter squares: ab = f(a+b) - f(a-b), f(n) = n x n / 4 (SQ: low bytes, then high)
            ld b,h
            add a,l
            ld e,a
            ld a,HIGH(SQ)/2
            adc a,a
            ld d,a
            ld a,c
            sub l
            jr nc,.p
            neg
.p:         ld l,a
            ld h,HIGH(SQ)
            ld a,(de)
            sub (hl)
            inc d
            inc d
            inc h
            inc h
            ld a,(de)
            sbc a,(hl)
            ex af,af'
            ld a,b                  ; a small number: that was all of it
            or a
            jr z,.small
            add a,c
            ld e,a
            ld a,HIGH(SQ)/2
            adc a,a
            ld d,a
            ld a,c
            sub b
            jr nc,.q
            neg
.q:         ld l,a
            ld h,HIGH(SQ)
            ld a,(de)
            sub (hl)
            ld c,a
            inc d
            inc d
            inc h
            inc h
            ld a,(de)
            sbc a,(hl)
            ld h,a
            ex af,af'
            add a,c
            ld l,a
            ret nc
            inc h
            ret
.small:     ex af,af'
            ld l,a
            ld h,0
            ret

; (qx), (qy), (qz) -> D = dots across, E = rows down
gen_blit:   ld hl,GENBLIT
            ld de,VRAM
            ld b,ROWS
            ld ixl,10
.row:       ld c,16
.word:      ld (hl),$E1             ; POP HL
            inc hl
            ld (hl),$22             ; LD (nn),HL
            inc hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            inc de
            inc de
            dec ixl                 ; a tick after every 28 words
            jr nz,.nt
            ld ixl,28
            push bc
            push de
            ex de,hl
            ld hl,tickcode
            ld bc,TICKLEN
            ldir
            ex de,hl
            pop de
            pop bc
.nt:        dec c
            jr nz,.word
.no:        djnz .row
            ld (hl),$C3
            inc hl
            ld (hl),LOW(blit_ret)
            inc hl
            ld (hl),HIGH(blit_ret)
            ret

present:    call snd
            call pollfs             ; begun since snd's own look at it, 700 T ago at most: there is time.  Otherwise a sync
present2:   ld hl,0                 ; that began a while ago is no good: the copy needs 25,400 T, the blanking has 26,900
            jr nz,.edge
            ld e,5
.wait:      call pollfs
            jr nz,.edge
            inc hl
            dec e
            jr nz,.wait
            call tickcode
            ld e,5
            jr .wait
.edge:      ld a,(fields)
            cp 2
            jr c,.wait
            ld (nfields),a
            ld (idle),hl
            xor a
            ld (fields),a
            exx
            ld de,(step1)
            ld a,(page1)            ; every picture says which four colours it wants
            ld b,a
            ld a,d
            or e
            jr nz,.on
            ld h,a
            ld l,a
.on:        exx
            call tickcode
            ld (savesp),sp
            ld sp,BUF
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            ret

; The panel: one thing after each picture, while the blanking lasts
waitfs:     call pollfs             ; one that began a while ago is no good
.w:         call pollfs
            jr z,.w
            ret

frame_page: call waitfs             ; blue, and the panel's words
            ld a,$09
            ld (LATCH),a
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,1023
            ld (hl),$AA
            ldir
            call waitfs
            ld hl,VRAM+1024
            ld de,VRAM+1025
            ld bc,1023
            ld (hl),$AA
            ldir
            ret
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
            djnz .l
            cp $1F
            ret nz
            ld (joyok),a
            ret

print:      ld a,(hl)
            inc hl
            cp $FF
            ret z
            push hl
            call glyph
            pop hl
            jr print
glyph:      ld l,a
            call t2
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            push de
            ex de,hl
            ld bc,32
            ld a,(de)
            ld (hl),a
            inc de
            add hl,bc
            ld a,(de)
            ld (hl),a
            inc de
            add hl,bc
            ld a,(de)
            ld (hl),a
            inc de
            add hl,bc
            ld a,(de)
            ld (hl),a
            inc de
            add hl,bc
            ld a,(de)
            ld (hl),a
            pop de
            inc de
            ret

neghl:      xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
            ret
; ---------------------------------------------------------------- once a picture: what rolling takes off the speed
mulu:       bit 7,h
            jp z,mulgo
            ld b,a
            call neghl
            ld a,b
            call mulgo
            jp neghl
