; =====================================================================
;  warp.asm - hyperspace and the station's tunnel (upper bank 0)
;
;  Both fill the text screen with colour blocks, 32 x 16 cells, drawn
;  afresh every other field.  For each cell a table says how deep the line
;  of sight meets the wall and round which way; those two, moved on by a
;  depth and a turn, pick a block from a 256-byte texture:
;      cell = texture[((depth + t) & m) ^ ((angle + s) & n)]
;  The tables are copied to the low window, where one L serves the two of
;  them and the picture (pages 40, 42 and 46), and the texture is at 48.
; =====================================================================
W_DEPTH         equ $40
W_ANGLE         equ $42
W_OUT           equ $46
W_TEX           equ $48

; A = 0 hyperspace, 1 out of a station, 2 into one
warp:   ld (w_kind),a
        ld hl,HYPER_LUT
        or a
        jr z,$+5
        ld hl,HEX_LUT
        call mirror
        ld hl,0
        ld (w_t),hl                     ; t, s
        xor a
        ld (w_n),a
        dec a
        ld (w_lim),a
        ld a,(w_kind)
        or a
        jp nz,station
; ---------------------------------------------------------------------
; hyperspace: 74 frames in, a flash, 50 out
; ---------------------------------------------------------------------
        ld a,255
        ld (picture.m1+1),a
        ld (picture.m2+1),a
        ld hl,SFX_WARPUP
        ld a,9
        call sfx
.f:     ld a,(w_n)
        ld c,a
        cp 74
        jr c,.in
        cp 78
        jr c,.flash
        jr nz,.out
        ld hl,SFX_WARPDN
        ld a,10
        call sfx
.out:   ld a,128                        ; how far in we are, 0..74
        sub c
        add a,a
        cp 75
        jr c,$+4
        ld a,74
        ld c,a
.in:    ld a,c                          ; C = intensity: faster, tighter
        rrca
        rrca
        rrca
        and 15
        ld b,a
        inc a
        ld hl,w_t
        add a,(hl)
        ld (hl),a
        inc hl
        ld a,c
        cp 24                           ; (the twist comes in later, and
        jr c,.s                         ; swings one way and then the other)
        ld a,b
        bit 4,c
        jr z,$+4
        neg
        sra a
        add a,(hl)
        ld (hl),a
.s:     ld a,c                          ; the stage: 0..3
        cp 18
        ld b,0
        jr c,.st
        inc b
        cp 34
        jr c,.st
        inc b
        cp 52
        jr c,.st
        inc b
.st:    ld a,c                          ; spirals, and at the height of it a
        cp 56                           ; weave
        ld a,$83                        ; add a,e
        jr c,$+4
        ld a,$ab                        ; xor e
        ld (picture.op),a
        push bc
        call hyper_tex
        call picture
        pop bc
        ld a,c                          ; sparks: any colour, anywhere
        sub 22
        jr c,.show
        srl a
        jr z,.show
        call sparks
.show:  call w_show
        jr .next
.flash: ld hl,W_OUT*256                 ; everything, then white
        rra
        ld a,$cf
        jr c,$+4
        ld a,$9f
        ld b,0
.w:     ld (hl),a
        inc h
        ld (hl),a
        dec h
        inc l
        djnz .w
        call w_show
.next:  ld hl,w_n
        inc (hl)
        ld a,(hl)
        cp 128
        jp c,.f
        ret

; ---------------------------------------------------------------------
; the station: 60 frames of ribs, panels and lamps.  On the way out the
; mouth opens on space; on the way in, on the lit dock.
; ---------------------------------------------------------------------
station:
        ld a,$ab
        ld (picture.op),a
        ld a,$1f
        ld (picture.m1+1),a
        ld a,$e0
        ld (picture.m2+1),a
        ld hl,HEX_TEX
        ld de,W_TEX*256
        ld bc,256
        ldir
.f:     ld a,(w_n)
        ld c,a
        rrca                            ; out: ever faster; in: slowing
        rrca
        rrca
        and 7
        ld b,a
        ld a,(w_kind)
        dec a
        ld a,b
        jr z,$+5
        ld a,7
        sub b
        srl a
        inc a
        ld hl,w_t
        add a,(hl)
        ld (hl),a
        ld a,c                          ; the lamps chase: every fourth frame
        and 3                           ; their colours change over
        call z,lamps
        call picture
        ld a,(w_n)                      ; the mouth, from frame 18
        sub 18
        jr c,.show
        ld hl,w_lim                     ; it looks out at all that is deeper
        ld a,(hl)                       ; than this, which shrinks by a
        rrca                            ; sixteenth a frame: it opens steadily
        rrca
        rrca
        rrca
        and 15
        inc a
        ld b,a
        ld a,(hl)
        sub b
        ld (hl),a
        call mouth
.show:  call w_show
        ld hl,w_n
        inc (hl)
        ld a,(hl)
        cp 64
        jp c,.f
        ret

; red lamps to orange to yellow to red
lamps:  ld hl,W_TEX*256
.l:     ld a,(hl)
        cp $bf
        ld b,$ff
        jr z,.put
        cp $ff
        ld b,$9f
        jr z,.put
        cp $9f
        ld b,$bf
        jr nz,.n
.put:   ld (hl),b
.n:     inc l
        jr nz,.l
        ret

; cells deeper than A: space and a few stars, or the dock's lights
mouth:  ld c,a
        ld hl,W_DEPTH*256
.l:     ld a,(hl)
        cp c
        jr c,.n
        push hl
        ld a,h
        add a,W_OUT-W_DEPTH
        ld h,a
        ld a,(w_kind)
        dec a
        jr nz,.dock
        ld a,l                          ; a star here?  (cell * 93, mixed)
        add a,a
        add a,l
        ld b,a
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a
        sub b
        xor h
        ld b,a
        rrca
        rrca
        rrca
        xor b
        and 15
        ld a,$80
        jr nz,$+4
        ld a,$c2
        jr .put
.dock:  ld a,l                          ; a bright checked bay
        rrca
        rrca
        rrca
        rrca
        rrca
        xor l
        rra
        ld a,$9f
        jr c,$+4
        ld a,$cf
.put:   ld (hl),a
        pop hl
.n:     inc l
        jr nz,.l
        inc h
        ld a,h
        cp W_DEPTH+2
        jr c,.l
        ret

; ---------------------------------------------------------------------
; HL -> a quarter's depths (128), then its angles: fill the four quarters.
; A cell's place across is its low address byte ^ 31, its place down ^ $E0
; and the other page.
; ---------------------------------------------------------------------
mirror: ld b,0                          ; B = y * 16 + x of the quarter
.c:     push bc
        ld a,b
        and $70
        add a,a
        ld e,a
        ld a,b
        and 15
        or e
        or 16
        ld e,a
        ld c,(hl)                       ; its depth, and its angle
        push hl
        ld a,l
        add a,128
        ld l,a
        jr nc,$+3
        inc h
        ld b,(hl)
        ld d,W_DEPTH+1                  ; lower right
        xor a
        call .put
        ld a,e                          ; lower left
        xor 31
        ld e,a
        ld a,1
        call .put
        ld a,e                          ; upper left
        xor $e0
        ld e,a
        dec d
        ld a,2
        call .put
        ld a,e                          ; upper right
        xor 31
        ld e,a
        ld a,3
        call .put
        pop hl
        inc hl
        pop bc
        inc b
        bit 7,b
        jr z,.c
        ret
; C = depth, B = angle, A = which quarter: to DE
.put:   ld l,a
        ld a,c
        ld (de),a
        ld a,(w_kind)
        or a
        ld a,b
        jr nz,.hex
        dec l                           ; a, 128 - a, 128 + a, -a
        jp m,.ang
        jr z,.ll
        dec l
        jr z,.ul
        neg
        jr .ang
.ll:    neg
.ul:    add a,128
.ang:   set 1,d
        ld (de),a
        res 1,d
        ret
.hex:   add a,a                         ; a side of the hexagon, by quarter
        add a,a
        add a,l
        add a,low .sides
        ld l,a
        ld h,high .sides
        ld a,(hl)
        jr .ang
        align 16
.sides: db $00,$60,$60,$00, $20,$40,$80,$a0

; ---------------------------------------------------------------------
; the picture: 512 cells, 101 T each
; ---------------------------------------------------------------------
picture:
        ld bc,(w_t)                     ; C = t, B = s
        ld hl,W_DEPTH*256
        ld d,W_TEX
.l:     ld a,(hl)
        add a,c
.m1:    and 255
        ld e,a
        set 1,h
        ld a,(hl)
        add a,b
.m2:    and 255
.op:    xor e                           ; (or add a,e: spirals)
        ld e,a
        ld a,(de)
        set 2,h
        ld (hl),a
        res 2,h
        res 1,h
        inc l
        jr nz,.l
        call poll
        inc h
        bit 1,h
        jr z,.l
        ret

; the hyperspace texture: B = stage.  The colours run through the whole
; palette with depth, and the patterns crawl over them.
hyper_tex:
        ld a,b
        add a,a
        add a,a
        add a,a
        add a,a
        add a,low HYPER_PAT
        ld e,a
        ld d,high HYPER_PAT
        ld a,(w_n)
        ld c,a
        ld hl,W_TEX*256
.l:     ld a,l                          ; a colour each sixteen steps, and
        add a,c                         ; they move as well
        and $70
        or $80
        ld b,a
        ld a,l
        sub c
        and 15
        push de
        add a,e
        ld e,a
        ld a,(de)
        pop de
        or a
        jr z,.dark
        or b
        jr .put
.dark:  ld a,$80
.put:   ld (hl),a
        inc l
        jr nz,.l
        ret

; A cells, anywhere, of anything
sparks: ld b,a
        ld hl,(nz_reg)
.s:     add hl,hl
        jr nc,$+6
        ld a,l
        xor $2d
        ld l,a
        ld a,h
        and 1
        add a,W_OUT
        ld d,a
        ld e,l
        ld a,r
        xor h
        or $80
        ld (de),a
        djnz .s
        ld (nz_reg),hl
        ret

; to the screen, then wait for two fields since the last
w_show: call wait_page
        ld a,W_OUT
        ld (up_src),a
        xor a
        ld (up_split),a
        ld (up_latch),a
        ld a,16
        ld (up_main),a
        ld a,2
        call field_wait
        jp wait_page                    ; (it must have gone: we draw over it)
w_kind: db 0
w_n:    db 0
w_t:    dw 0
w_lim:  db 0
