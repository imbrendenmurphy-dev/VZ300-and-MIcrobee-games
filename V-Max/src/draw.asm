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
            ld b,5
.g:         ld a,(hl)
            inc hl
            ld (de),a
            inc de
            inc de
            ld (de),a
            inc de
            inc de
            djnz .g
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

; Columns of 5 bytes at HL ($FF ends) into BUF: column C, virtual row B, each row three times.
bufbig:     ld a,(hl)
            cp $FF
            ret z
            push bc
            push hl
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
            bit 0,c
            jr z,.e
            inc hl
.e:         ex de,hl
            pop hl
            ld b,5
.r:         ld a,(hl)
            inc hl
            ld (de),a
            inc de
            inc de
            ld (de),a
            inc de
            inc de
            ld (de),a
            inc de
            inc de
            djnz .r
            pop bc
            inc c
            jr bufbig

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
.r:         call rival
            call pollfs
            call tick2
            pop hl
            inc hl
            pop bc
            djnz .l
            ld a,(pdrawn)
            or a
            ret nz
player:     ld a,1
            ld (pdrawn),a
            ld ix,PSHIP             ; level, left, right
            ld a,(steer)
            cp 5
            jp m,.p1
            ld ix,PSHIP+16
            jr .p2
.p1:        cp -4
            jp p,.p2
            ld ix,PSHIP+8
.p2:        ld a,(plat)
            call sext
            ex de,hl
            ld a,(meta)
            call sext
            add hl,de
            ld de,52
            add hl,de
            ld (sprx),hl
            ld a,(meta+10)
            ld (spry),a
            jp sprite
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
            ld a,(ix+RC)
            or a
            jr z,.col
            ld de,RSHIP+NSIZE*8
.col:       add hl,de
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
            ld a,l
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
            jp sprite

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
            ld b,4
.l:         rra
            jr nc,.n
            add hl,de
.n:         sla e
            rl d
            djnz .l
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

; Sprite IX at (sprx) signed, bottom row (spry), masked into BUF, clipped.
; IX: dw picture ; db bytes wide, rows ; dw size of one shift ; db half width, 0
sprite:     ld l,(ix+0)
            ld h,(ix+1)
            ld a,(sprx)
            and 3
            jr z,.s0
            ld b,a
            ld e,(ix+4)
            ld d,(ix+5)
.s:         add hl,de
            djnz .s
.s0:        ld (sprp),hl
            ; ---- rows
            ld a,(spry)
            inc a
            sub (ix+3)              ; top row
            cp 72
            ret nc
            ld c,a
            ld b,(ix+3)
            ld a,72
            sub c
            cp b
            jr nc,.rows
            ld b,a
.rows:      ld a,b
            ld hl,srows
            ld (hl),a
            ld a,15                 ; enter the 15 unrolled rows (6 bytes each) part way
            sub (hl)
            ld e,a
            add a,a
            add a,e
            add a,a
            ld e,a
            ld d,0
            ld hl,cells
            add hl,de
            ld (cjump+1),hl
            ld a,(ix+3)
            add a,a
            ld (sskip),a            ; bytes a column
            ld hl,srows
            sub (hl)
            sub (hl)
            ld (sclip),a
            ld a,c
            inc a
            add a,a
            ld (sofs),a             ; offset in a strip
            ; ---- columns
            ld hl,(sprx)
            sra h
            rr l
            sra h
            rr l
            ld a,h
            rlca
            jr c,.nc1               ; left of the screen, maybe partly
            ld a,h
            or a
            ret nz
.nc1:       ld a,l
            ld (scol),a
            ld b,(ix+2)
sprite_col: push bc
            ld a,(scol)
            cp 32
            jp nc,sprite_off
            ld c,a
            and $FE
            ld e,a
            ld d,0
            ld hl,striptab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(sofs)
            ld e,a
            add hl,de
            bit 0,c
            jr z,.even
            inc hl
.even:      ld (savesp),sp          ; interrupts are always off
            ld sp,(sprp)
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
            ld (sprp),sp
            ld sp,(savesp)
            ld a,(sclip)            ; rows below the edge?
            or a
            jr nz,.cut
.on:        ld hl,scol
            inc (hl)
            pop bc
            dec b
            jp nz,sprite_col
            ret
.cut:       ld hl,(sprp)
            ld e,a
            ld d,0
            add hl,de
            ld (sprp),hl
            jr .on
sprite_off: ld a,(sskip)            ; a column off the side
            ld hl,(sprp)
            ld e,a
            ld d,0
            add hl,de
            ld (sprp),hl
            ld hl,scol
            inc (hl)
            pop bc
            dec b
            jp nz,sprite_col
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
.k4:        ld a,($68FD)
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
.k7:        in a,($2C)              ; joystick 1 (active low)
            cpl
            ld c,a
            and 15                  ; up go, down brake, left, right
            or e
            ld e,a
            in a,($2E)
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
            ret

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
