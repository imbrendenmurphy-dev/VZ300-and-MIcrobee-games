; =====================================================================
;  canvas.asm - drawing into the play view's canvases, which live in the
;  BennVenn's second upper bank (see main.asm).  Everything here runs
;  with that bank mapped in, so it sits below 9000h, where a VZ200 has
;  its own RAM; the tile looks it reads (LKTAB) are copied to the same
;  address in the second bank at start-up, for the VZ200, whose upper
;  bank starts at 9000h.
; =====================================================================

; bank_init: once, at start-up: the shift tables, the copy of LKTAB
; (first: the shifted looks are made from it), the shifted looks
bank_init:
        ld a,MAP1
        out (37h),a
        ld hl,STAB
        ld c,1                      ; k
.k:     ld a,l                      ; page 2k-2: b >> 2k
        ld b,c
.sr:    srl a
        srl a
        djnz .sr
        ld (hl),a
        inc h
        ld a,4                      ; page 2k-1: b << 8-2k
        sub c
        ld b,a
        ld a,l
.sl:    add a,a
        add a,a
        djnz .sl
        ld (hl),a
        dec h
        inc l
        jr nz,.k
        inc h
        inc h
        inc c
        ld a,c
        cp 4
        jr c,.k
        ; LKTAB, a page at a time through XBUF
        ld hl,LKTAB
.pg:    push hl
        ld a,MAP0
        out (37h),a
        ld de,XBUF
        ld bc,256
        ldir
        ld a,MAP1
        out (37h),a
        pop de
        push de
        ld hl,XBUF
        ld bc,256
        ldir
        pop hl
        inc h
        ld a,h
        cp high LKTAB+10            ; (ten bytes a look)
        jr c,.pg
        ld a,MAP1
        out (37h),a
        ; every look shifted right 1-3 pixels, in the second DOS RAM bank:
        ; 5 rows of 3 bytes (b0 >> 2k, b0 << 8-2k | b1 >> 2k, b1 << 8-2k).
        ; The stack is mapped out meanwhile.
        ld a,MAPPS
        out (37h),a
        ld de,PSH
        ld iyl,high STAB
.gk:    ld ixl,0
.gl:    ld h,high LKTAB
        ld ixh,TILEH
.gr:    ld a,ixl
        ld l,a
        ld c,(hl)
        inc h
        ld b,(hl)
        inc h
        ld a,h
        ex af,af'
        ld a,iyl
        ld h,a
        ld l,c
        ld a,(hl)
        ld (de),a
        inc de
        inc h
        ld a,(hl)
        ld l,b
        dec h
        or (hl)
        ld (de),a
        inc de
        inc h
        ld a,(hl)
        ld (de),a
        inc de
        ex af,af'
        ld h,a
        dec ixh
        jr nz,.gr
        inc ixl
        ld a,ixl
        cp NLOOKS
        jr c,.gl
        ld a,iyl
        add a,2
        ld iyl,a
        cp high STAB+6
        jr c,.gk
        ld a,MAP0
        out (37h),a
        ret

; cv_draw: rows C to C+B-1 of look A, the first of them at DE, shifted
; right cv_k pixels (0-3, so 3 bytes a row instead of 2).  Rows are
; (cv_s1)+1 bytes apart; after cv_wrap rows (0: never) DE goes back
; CSIZE, round the canvas ring.  Uses AF, BC, DE, HL; keeps IX, IY.
cv_draw:
        ld (.lk0+1),a
        ld (.lk1+1),a
        ld a,c
        add a,a
        add a,high LKTAB
        ld (.lk0+2),a
        ld (.lk1+2),a
        ld a,MAP1
        out (37h),a
        ld a,(cv_k)
        or a
        jr nz,.shift
.lk0:   ld hl,0                     ; look, page
        ld a,(hl)
        ld (de),a
        inc h
        inc de
        ld a,(hl)
        ld (de),a
        inc h
        ld a,h
        ld (.lk0+2),a
        ld hl,(cv_s1)
        add hl,de
        ex de,hl
        ld a,(cv_wrap)
        dec a
        ld (cv_wrap),a
        jr nz,.n0
        ld hl,-CSIZE
        add hl,de
        ex de,hl
.n0:    djnz .lk0
        ld a,MAP0
        out (37h),a
        ret
.shift: ld c,a                      ; tables and masks for k
        dec a
        add a,a
        add a,high STAB
        ld (.tp+1),a
        ld a,c
        add a,low (MASKS-1)
        ld l,a
        ld a,high (MASKS-1)
        adc a,0
        ld h,a
        ld a,(hl)
        ld (.m2+1),a                ; keep the right 4-k pixels
        cpl
        ld (.m1+1),a                ; keep the left k pixels
.lk1:   ld hl,0                     ; look, page
        ld c,(hl)                   ; left byte
        inc h
        ld a,(hl)
        ld (.b1+1),a                ; right byte
        inc h
        ld a,h
        ld (.lk1+2),a
.tp:    ld h,0                      ; b >> 2k
        ld l,c
        ld a,(de)
.m1:    and 0
        or (hl)
        ld (de),a
        inc de
        inc h                       ; b << 8-2k
        ld a,(hl)
.b1:    ld l,0
        dec h
        or (hl)
        ld (de),a
        inc de
        inc h
        ld a,(de)
.m2:    and 0
        or (hl)
        ld (de),a
        ld hl,(cv_s2)
        add hl,de
        ex de,hl
        ld a,(cv_wrap)
        dec a
        ld (cv_wrap),a
        jr nz,.n1
        ld hl,-CSIZE
        add hl,de
        ex de,hl
.n1:    djnz .lk1
        ld a,MAP0
        out (37h),a
        ret

MASKS:  db 3Fh,0Fh,03h              ; FFh >> 2k

; cv_setup: cv_draw and cv_tile onto canvas A (shift 0-3): its pixel
; shift, the strides, no wrap.  Keeps BC, DE, HL.
cv_setup:
        push hl
        ld hl,CANVW-1
        ld (cv_s1),hl
        dec hl
        ld (cv_s2),hl
        pop hl
        push af
        xor a
        ld (cv_wrap),a
        pop af
        neg                         ; shift (4 - canvas) & 3
        and 3
; cv_setk: shift A (0-3) for cv_draw and cv_tile: cv_k, and for cv_tile
; the edge masks and the shifted looks.  Keeps BC, DE, HL.
cv_setk:
        ld (cv_k),a
        or a
        ret z
        push hl
        ld hl,cv_kc
        cp (hl)
        jr z,.x                     ; set up for this shift last time
        ld (hl),a
        push bc
        push de
        ld c,a
        ld hl,MASKS-1
        ld b,0
        add hl,bc
        ld a,(hl)
        ld (cv_mask+1),a            ; keep the right 4-k pixels
        cpl
        ld (cv_mask),a              ; keep the left k pixels
        ld hl,PSH-15*NLOOKS
        ld de,15*NLOOKS
.p:     add hl,de
        dec c
        jr nz,.p
        ld (cv_psh),hl
        pop de
        pop bc
.x:     pop hl
        ret

; cv_tile: the whole of look A at DE on a canvas, set up by cv_setup:
; five rows, no wrap.  Uses AF, BC, DE, HL; keeps IX, IY.
cv_tile:
        ld l,a
        ld a,(cv_k)
        or a
        jp z,.k0
        push iy
        ld iy,(cv_mask)
        ld h,0
        ld b,h
        ld c,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        or a
        sbc hl,bc                   ; look * 15
        ld bc,(cv_psh)
        add hl,bc
        ld bc,CANVW-2
        ld a,MAPPS
        out (37h),a
        REPT TILEH
        ld a,(de)
        and iyl
        or (hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(de)
        and iyh
        or (hl)
        ld (de),a
        inc hl
        ex de,hl
        add hl,bc
        ex de,hl
        ENDR
        ld a,MAP0
        out (37h),a
        pop iy
        ret
.k0:    ld h,high LKTAB
        ld bc,CANVW-1
        ld a,MAP1
        out (37h),a
        REPT TILEH
        ld a,(hl)
        ld (de),a
        inc h
        inc de
        ld a,(hl)
        ld (de),a
        inc h
        ex de,hl
        add hl,bc
        ex de,hl
        ENDR
        ld a,MAP0
        out (37h),a
        ret

; cv_fill: canvas A all blue (before a reveal)
cv_fill:
        call cv_base
        ld a,MAP1
        out (37h),a
        ld d,h
        ld e,l
        inc de
        ld bc,CSIZE-1
        ld (hl),F_BLUE
        ldir
        ld a,MAP0
        out (37h),a
        ret
