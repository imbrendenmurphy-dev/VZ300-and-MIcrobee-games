; Text and craft drawn into BUF, sound, controls, the top line.

; Glyphs at HL ($FF ends) into BUF: column C, virtual row B, double height.
bufprint:   push hl
            ld a,c
            and $FE
            ld e,a
            ld d,0
            ld hl,striptab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld l,b
            ld h,0
            inc hl
            add hl,hl
            add hl,de
            ld a,c
            and 1
            jr z,.e
            inc hl
.e:         ex de,hl
            pop hl
            ld c,a                  ; C = 1: the right byte of a strip
.ch:        ld a,(hl)
            inc hl
            cp $FF
            ret z
            push hl
            push de
            push bc
            ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            dec de                  ; paper above and below: the sky may be the letters' colour
            dec de
            ld a,$AA
            ld (de),a
            inc de
            inc de
            ld bc,4*256+$AA         ; two colours: the last row without its low bits
.g:         ld a,(hl)
            inc hl
            ld (de),a
            inc de
            inc de
            ld (de),a
            inc de
            inc de
            djnz .g
            ld b,1
.g2:        ld a,(hl)
            inc hl
            and c
            ld (de),a
            inc de
            inc de
            ld (de),a
            inc de
            inc de
            djnz .g2
            ld a,$AA
            ld (de),a
            pop bc
            pop de
            inc de
            ld a,c
            xor 1
            ld c,a
            jr nz,.nx
            ld hl,STRIP-2
            add hl,de
            ex de,hl
.nx:        pop hl
            jr .ch

; A ready-made message at HL into BUF, 14 rows from virtual row 15: db first column + $80, then for each
; column db rows to skip x 2, where to enter the copy (3 x (14 - rows)), the rows ...  $FF ends a column, $FE all.
banner:     ld a,(hl)
            and $7F
            ld (.col+1),a
            inc hl
.next:      push hl
            call tick2
.col:       ld a,0
            ld c,a
            inc a
            ld (.col+1),a
            ld a,c
            and $FE
            ld e,a
            ld d,0
            ld hl,striptab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,c
            and 1
            add a,2*(15+1)
            ld l,a
            ld h,0
            add hl,de
            ex de,hl
            pop hl
.run:       ld a,(hl)
            inc hl
            cp $FE
            ret z
            jr nc,.next
            add a,e
            ld e,a
            jr nc,.nc
            inc d
.nc:        ld a,(hl)
            inc hl
            ld (.j+1),a
.j:         jr .copy
.copy:
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            ldi
            inc de
            jr .run

; ---------------------------------------------------------------- the craft, farthest first
cars:       xor a
            ld (pdrawn),a
            ld hl,order
            ld b,NRIV
.l:         push bc
            push hl
            ld e,(hl)
            ld d,HIGH(rivals)
            push de
            pop ix
            bit 7,(ix+RG+1)
            jr z,.r
            ld a,(pdrawn)           ; the first one behind: the player goes before it
            or a
            jr nz,.r
            push ix
            call player
            pop ix
.r:         call C_RIVAL
            call pollfs
            call tick2
            pop hl
            inc hl
            pop bc
            djnz .l
            ld a,(pdrawn)
            or a
            ret nz
player:     jp C_PLAYER
RBIAS       equ 8
level0:     ds 34,RBIAS                 ; (a track's name can be that wide)
sext:       ld l,a                  ; HL = signed A
            rlca
            sbc a,a
            ld h,a
            ret

; IX = rival
rival:      ld l,(ix+RG)
            ld h,(ix+RG+1)
            ld b,0
            bit 7,h
            jr z,.front
            ld a,h                  ; behind: slides off the bottom
            inc a
            ret nz
            ld a,l
            cp 256-16
            ret c
            neg
            ld b,a
            ld hl,0
            jr .idx
.front:     ld a,h
            or a
            jr nz,.far
            bit 7,l
            jr z,.idx
.far:       cp 3
            jr c,.f2
            ret nz
            ld a,l
            cp 960-768
            ret nc
.f2:        srl h
            rr l
            srl h
            rr l
            srl h
            rr l                    ; 16..119 pictures
            ld de,112
            add hl,de
.idx:       add hl,hl
            add hl,hl
            ld de,PROJ
            add hl,de
            ld c,(hl)               ; knot
            inc hl
            ld a,(hl)               ; sixteenths on to the next
            ld (lf),a
            inc hl
            ld a,(hl)               ; scale x 256
            ld (scale),a
            inc hl
            ld e,(hl)               ; sprite size
            push bc
            ; ---- can that bit of road be seen?
            ld hl,(meta+20)
            ld a,c
            or a
            jr z,.vis
            ld b,c
.sh:        srl h
            rr l
            djnz .sh
.vis:       bit 0,l
            pop bc
            ret z
            ; ---- which sprite
            ld l,e
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,RSHIP
            add hl,de
            ld de,NSIZE*8
            ld a,(ix+RC)            ; which team
            or a
            jr z,.col
            add hl,de
            dec a
            jr z,.col
            add hl,de
.col:
            push hl                 ; [sprite]
            push bc                 ; [rows down, knot]
            ld l,(ix+RL)
            ld a,(scale)
            call smul
            ld a,l
            add a,a
            ld a,h
            adc a,0                 ; / 256, rounded
            call sext
            ex de,hl
            pop bc
            push bc
            call EXT+39             ; the road turned over there?
            push de
            ld b,0
            ld hl,meta
            add hl,bc
            call lerp
            pop de
            add hl,de
            pop bc
            push hl                 ; [x]
            push bc
            ld b,0
            ld hl,meta+10
            add hl,bc
            call lerp
            pop bc
            ld a,(tilted)
            add a,l
            add a,b
            ld (spry),a
            pop hl
            pop ix
            ld a,64
            sub (ix+6)
            ld e,a
            ld d,0
            add hl,de
            ld (sprx),hl
            ld hl,(roll2)
            ld a,(ix+2)             ; columns
            cp 5
            jp c,sprite             ; too small to tell
            jp nz,sprite_l
            inc hl
            jp sprite_l

; HL -> two signed bytes; HL = the value (lf)/16 of the way between
lerp:       ld a,(hl)
            inc hl
            ld h,(hl)
            push hl
            call sext
            ex (sp),hl              ; [a], H = b
            ld a,h
            call sext
            pop de
            push de
            or a
            sbc hl,de
            ex de,hl                ; DE = b - a
            ld hl,8
            ld a,(lf)
            rra
            jr nc,.n0
            add hl,de
.n0:       sla e
            rl d
            rra
            jr nc,.n1
            add hl,de
.n1:       sla e
            rl d
            rra
            jr nc,.n2
            add hl,de
.n2:       sla e
            rl d
            rra
            jr nc,.n3
            add hl,de
.n3:
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            pop de
            add hl,de
            ret

; ---------------------------------------------------------------- controls
; held / pressed: 0 go, 1 brake, 2 left, 3 right, 4 start, 5 sound, 6 give up
controls:   ld e,0
            ld a,($68EF)
            bit 5,a                 ; M
            jr nz,.k1
            set 2,e
.k1:        bit 3,a                 ; ,
            jr nz,.k2
            set 3,e
.k2:        bit 4,a                 ; SPACE
            jr nz,.k3
            set 0,e
            set 4,e
.k3:        ld a,($68FE)
            bit 5,a                 ; R
            jr nz,.k3r
            set 6,e
.k3r:       bit 4,a                 ; Q
            jr nz,.k4
            set 0,e
.k4:        ld a,($68FE)
            bit 1,a                 ; W: turbo
            jr nz,.k4w
            set 7,e
            set 0,e
.k4w:        ld a,($68FD)
            bit 4,a                 ; A
            jr nz,.k5
            set 1,e
.k5:        bit 1,a                 ; S
            jr nz,.k6
            set 5,e
.k6:        ld a,($68BF)
            bit 2,a                 ; RETURN
            jr nz,.k7
            set 4,e
.k7:        ld a,(joyok)
            or a
            jr z,.k8                ; no joystick interface: its ports read as anything at all
            in a,($2C)              ; joystick 1 (active low)
            cpl
            ld c,a
            and 15                  ; up go, down brake, left, right
            or e
            ld e,a
            in a,($2D)              ; the other button: turbo
            and 16
            jr nz,.k7a
            set 7,e
.k7a:       in a,($2E)
            cpl
            or c
            and 16                  ; fire: go and start
            jr z,.k8
            set 0,e
            set 4,e
.k8:        ld a,(held)
            cpl
            and e
            ld (pressed),a
            ld d,a
            ld a,e
            ld (held),a
            bit 5,d
            ret z
            ld a,(sound)
            xor 1
            ld (sound),a
            ret
; Is there a joystick interface?  Without one its ports read as whatever is left on the data bus, often buttons held for ever.
; So joystick 1 counts only once every line of it has been seen at rest 256 times running.  Asked before each film and title page.
joytest:    ld a,(joyok)
            or a
            ret nz
            ld b,a
.l:         in a,($2C)
            cpl
            and 15
            ret nz
            in a,($2D)
            and 16
            ret z
            in a,($2E)
            and 16
            ret z
            djnz .l
            ld (joyok),a
            ret

; ---------------------------------------------------------------- sprites
; Sprite IX at (sprx) signed, bottom row (spry), masked into BUF, clipped.
; IX: dw picture ; db bytes wide, rows ; dw size of one shift ; db half width, 0
; A picture is columns: db blank rows on top x 2, where to enter the copy below
; (LOW(cells+90) - rows x 6) ; then for each row mask, data.
sprite:     ld hl,level0
; ... each column moved down by the bytes at HL (two a row)
sprite_l:   ld a,(spry)
            ld c,a
            cp 70                   ; (they would leave the strip)
            jr c,.r
            ld hl,level0
.r:         ld (rollp),hl
            ; ---- rows
            ld a,c
            inc a
            sub (ix+3)              ; top row
            cp 72
            ret nc
            ld c,a
            inc a
            add a,a
            ld (sofs),a             ; offset in a strip
            ld a,72
            sub c
            ld (srows),a            ; room for so many
            ld hl,sprite_go
            cp (ix+3)
            jr nc,.whole
            ld hl,sprite_cut        ; some are below the edge
.whole:     ld (sprite_j+1),hl
            ; ---- columns: A the first on the screen, B to skip, C to draw
            ld hl,(sprx)
            sra h
            rr l
            sra h
            rr l
            ld b,0
            ld c,(ix+2)
            ld a,h
            or a
            jr z,.right
            inc a
            ret nz
            sub l                   ; left of the screen, maybe partly
            ret z
            ld b,a
            ld a,c
            sub b
            ret c
            ret z
            ld c,a
            xor a
            jr .in
.right:     ld a,32
            sub l
            ret c
            ret z
            cp c
            jr nc,.fits
            ld c,a
.fits:      ld a,l
.in:        ld l,a
            ld a,c
            ld (sskip),a
            ld a,l
            and 30
            ld e,a
            ld d,0
            xor l                   ; 0, 1: which half of the strip
            ld hl,striptab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld l,a
            ld a,(sofs)
            add a,l
            ld l,a
            ld h,0
            add hl,de
            ld de,-RBIAS            ; (what the roll tables have too much, so that no sum is below 0)
            add hl,de
            ld (sprite_d+1),hl
            ld l,(ix+0)
            ld h,(ix+1)
            ld a,(sprx)
            and 3
            jr z,.s0
            ld e,(ix+4)
            ld d,(ix+5)
.s:         add hl,de
            dec a
            jr nz,.s
.s0:        push iy
            ld iy,(rollp)
            inc b
            jr .skip1
.skip:      inc hl                  ; over a column off the left
            ld a,LOW(cells+90)
            sub (hl)
            inc hl
            jr z,.e
.over:      inc hl
            inc hl
            sub 6
            jr nz,.over
.e:         inc iy
.skip1:     djnz .skip
            ld (savesp),sp          ; interrupts are always off
            ld sp,hl
sprite_col: pop bc                  ; C = rows down x 2, B = where to enter
            ld a,(iy+0)
            inc iy
            add a,c
            ld e,a
            ld d,0
sprite_d:   ld hl,0                 ; (the column's place in BUF)
            add hl,de
sprite_j:   jp sprite_go            ; or sprite_cut
sprite_go:  ld a,b
            ld (cjump+1),a
            ld de,2
cjump:      jp cells
cells:      ; C = mask, B = data: 43 T a cell, 6 bytes each
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            assert HIGH(cells) == HIGH(cells+90)
sprite_nx:  ld hl,(sprite_d+1)
            bit 0,l
            jr z,.even
            ld de,STRIP-2           ; on to the next strip
            add hl,de
.even:      inc hl
            ld (sprite_d+1),hl
            ld hl,sskip
            dec (hl)
            jp nz,sprite_col
            ld sp,(savesp)
            pop iy
            ret
            ; ---- some of it below the edge
sprite_cut: ld a,LOW(cells+90)
            sub b
            ld e,-1
.n:         inc e
            sub 6
            jr nc,.n                ; E = rows there
            ld a,(srows)
            srl c
            sub c
            jr c,.none
            jr z,.none
            cp e
            jp nc,sprite_go
            ld c,a
            ld b,e
            ld (scut),bc
            ld de,2
.c:         pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            add hl,de
            ld bc,(scut)            ; C to draw, B there
            dec b
            dec c
            ld (scut),bc
            jr nz,.c
            ld e,b                  ; over the rest
.none:      ld l,e
            ld h,0
            add hl,hl
            add hl,sp
            ld sp,hl
            jr sprite_nx

; ---------------------------------------------------------------- the top line
; Half of it each picture: the clock, then the rest.
hud_make:   ld hl,hudt
            inc (hl)
            bit 0,(hl)
            jr nz,.clock
            ld a,(rank)
            ld (hudnew),a
            ld a,(lap)
            or a
            jr nz,.l1
            inc a
.l1:        ld hl,lapmax
            cp (hl)
            jr c,.l2
            ld a,(hl)
.l2:        ld (hudnew+1),a
            ld hl,(pspd)            ; km/h = v / 2 + v / 16
            srl h
            rr l
            ld d,h
            ld e,l
            srl d
            rr e
            srl d
            rr e
            srl d
            rr e
            add hl,de
            ld de,100
            call digits
            ld (hudnew+2),a
            ld e,10
            call digits
            ld (hudnew+3),a
            ld a,l
            ld (hudnew+4),a
            ret
.clock:     ld hl,(clock)
            ld ix,htime
            call timetext
            ld a,(htime)
            ld (hudnew+5),a
            ld hl,(htime+2)
            ld (hudnew+6),hl
            ld a,(htime+5)
            ld (hudnew+8),a
            ret

; write only the digits that changed, in what is left of the field sync
hud_show:   ld hl,hudnew
            ld de,hudold
            ld ix,hudpos
            ld b,NHUD
.l:         ld a,(de)
            cp (hl)
            jr z,.same
            ld a,(hl)
            ld (de),a
            push hl
            push de
            push bc
            ld e,(ix+0)
            ld d,HIGH(VRAM)
            call glyph
            pop bc
            pop de
            pop hl
.same:      inc hl
            inc de
            inc ix
            djnz .l
            jp EXT+33               ; and the power

cls:        ld hl,VRAM
            ld de,VRAM+1
            ld bc,2047
            ld (hl),$AA
            ldir
            ret

; glyph A at DE on the screen; DE moves on one
glyph:      ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            push de
            ld b,5
.g:         ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,.g1
            inc d
.g1:        djnz .g
            pop de
            inc de
            ret

print:      ld a,(hl)
            inc hl
            cp $FF
            ret z
            push hl
            call glyph
            pop hl
            jr print

e_file:     ld hl,s_efile
            jr fatal
e_card:     ld hl,s_ecard
            jr fatal
e_old:      ld hl,s_eold
            jr fatal
e_frag:     ld hl,s_efrag
fatal:      ld de,VRAM+32*50+2
            call print
.h:         jr .h
