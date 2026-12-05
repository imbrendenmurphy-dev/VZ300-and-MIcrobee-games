; =====================================================================
;  engine.asm - the picture.  Runs in the upper 32K (always block 0), so it can map any block of the 1 MB at 0000-7FFF.
;
;  40 x 27 cells of 8 x 8, 50 fields a second, 97 of 313 lines blanking (20,900 T).  Video RAM is touched only in the
;  vertical blanking, or with the picture off: the real machine garbles the 40-column picture otherwise.
;
;   rows 0-4    the far layer                    (2 pixels in 16 fields: banks 0-3, two phases)
;   rows 5-10   the middle layer over the far one
;   rows 11-18  the middle layer                 (2 pixels a field: banks 4-11, four phases of each character)
;   rows 19-24  the floor, in perspective        (16 phases, bank 12 and half of 13)
;   rows 25-26  health and score
;
;  Scrolling a pixel or two is a change of PCG bank (the attributes); every fourth field the characters move a cell.
;  Fighters are characters of their own, put together in ordinary RAM and sent to bank 14 or 15, whichever is not
;  showing; then the cells are changed over, all in one blanking.
; =====================================================================
            org HORG

; ---------------------------------------------------------------------
; unlz: unpack from HL (the block on port value A) to DE (upper RAM)
unlz:       out (P_MEM),a
.go:        ld a,(hl)
            inc hl
            cp $80
            jr nc,.m
            ld c,a
            ld b,0
            inc bc
            ldir
            jr .go
.m:         cp $FF
            ret z
            ld c,(hl)
            inc hl
            ld b,0
            bit 6,a
            jr z,.s
            ld b,(hl)
            inc hl
.s:         and $3F
            add a,3
            push hl
            ld h,d
            ld l,e
            or a
            sbc hl,bc
            ld c,a
            ld b,0
            ldir
            pop hl
            jr .go

; load_asset: A = asset, C = port value of the block to unpack it to (from 0000)
load_asset: ld b,a
            ld a,c
            ld (la_dst),a
            ld a,b
            ld l,a                  ; ast_tab: port, address
            ld h,0
            ld e,l
            ld d,h
            add hl,hl
            add hl,de
            ld de,ast_tab
            add hl,de
            ld a,(hl)
            ld (la_src),a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld de,0
.piece:     ld a,(la_src)
            out (P_MEM),a
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld a,b
            or c
            jr z,.end
            push bc
            push de
            ld de,SCRATCH
            ld a,(la_src)
            call unlz
            pop de
            pop bc
            push hl
            ld hl,SCRATCH
            ld a,(la_dst)
            out (P_MEM),a
            ldir
            pop hl
            jr .piece
.end:       ld a,HOME
            out (P_MEM),a
            ret

; to_bank: copy BC bytes HL (upper RAM) -> DE in the block on port value A
to_bank:    out (P_MEM),a
            ldir
            ld a,HOME
            out (P_MEM),a
            ret

; put_chars: B characters of 8 bytes from HL to the PCG bank selected, from DE on (C = 0)
put_chars:  ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ld c,0                  ; (the eight ldi have taken 1 from B)
            ld a,e
            add a,8
            ld e,a
            jr nc,.n
            inc d
.n:         ld a,b
            or a
            jp nz,put_chars
            ret

; pic_show: the picture unpacked in block T to the screen (the picture is off)
pic_show:   ld a,BT
            out (P_MEM),a
            ld bc,(0)               ; characters
            ld hl,2
            ld e,$80                ; E = bank
.bank:      ld a,e
            out (P_VID),a
            inc e
            push de
            ld de,$F800
            ld a,b
            or a
            jr nz,.full
            ld a,c
            cp 128
            jr nc,.full
            ld b,c                  ; the last ones
            ld c,0
            or a
            call nz,put_chars
            pop de
            jr .maps
.full:      push bc
            ld bc,$8000
            call put_chars
            pop bc
            pop de
            push hl
            ld hl,-128
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            ld a,b
            or c
            jr nz,.bank
.maps:      ld a,$80
            out (P_VID),a
            ld de,$F000
            ld bc,1080
            ldir
            ld a,$90
            out (P_VID),a
            ld de,$F000
            ld bc,1080
            ldir
            ld a,$80
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            ld de,$F800
            ld bc,1080
            ldir
            xor a
            out (P_COL),a
            ld a,HOME
            out (P_MEM),a
            ret

; tiles_show: a stage's characters, unpacked in block T, to the PCG (the picture is off)
tiles_show: ld a,BT
            out (P_MEM),a
            ld hl,0
            ld e,$80
.b:         ld a,e
            out (P_VID),a
            push de
            ld de,$F800
            ld bc,$8000
            call put_chars
            pop de
            inc e
            ld a,e
            cp $8D
            jr nz,.b
            out (P_VID),a           ; bank 13: the first half
            ld de,$F800
            ld bc,$4000
            call put_chars
            ld a,HOME
            out (P_MEM),a
            ret

; ---------------------------------------------------------------------
; engine_init: writes the long straight runs of code into block W
gblast:     ; B pairs of cells from SP to HL: pop hl : ld (address),hl ...  then back by IX
            ld a,$E1
            ld (de),a
            inc de
            ld a,$22
            ld (de),a
            inc de
            ld a,l
            ld (de),a
            inc de
            ld a,h
            ld (de),a
            inc de
            inc hl
            inc hl
            djnz gblast
            ret
gend:       ld a,$DD
            ld (de),a
            inc de
            ld a,$E9
            ld (de),a
            inc de
            ret
gfill:      ; B times the C bytes at HL
            push bc
            push hl
            ld b,0
            ldir
            pop hl
            pop bc
            djnz gfill
            ret
engine_init:
            ld a,BW
            out (P_MEM),a
            ld de,G_CMID
            ld hl,$F000+200
            ld b,0
            call gblast
            ld b,24
            call gblast
            call gend
            ld hl,$F000+200
            ld b,120
            call gblast
            call gend
            ld hl,$F000
            ld b,100
            call gblast
            call gend
            ld hl,$F800+200
            ld b,0
            call gblast
            ld b,24
            call gblast
            call gend
            ld hl,$F800
            ld b,100
            call gblast
            call gend
            ld hl,$F000+760
            ld b,120
            call gblast
            call gend
            ld hl,.push
            ld bc,160*256+1
            call gfill
            call gend
            ld hl,.pc
            ld bc,126*256+3
            call gfill
            call gend
            ld hl,.pa
            ld bc,126*256+2
            call gfill
            call gend
            ld hl,.pl
            ld bc,126*256+3
            call gfill
            call gend
            ld hl,SBUF+8            ; uploads: slot 1 to 126, 24 bytes each
            ld bc,$F810
            ld a,126
.slot:      push af
            ld a,4
.w:         push af
            ld a,$2A
            ld (de),a
            inc de
            ld a,l
            ld (de),a
            inc de
            ld a,h
            ld (de),a
            inc de
            ld a,$22
            ld (de),a
            inc de
            ld a,c
            ld (de),a
            inc de
            ld a,b
            ld (de),a
            inc de
            inc hl
            inc hl
            inc bc
            inc bc
            pop af
            dec a
            jr nz,.w
            ld a,c
            add a,8
            ld c,a
            jr nc,.nc
            inc b
.nc:        pop af
            dec a
            jr nz,.slot
            call gend
            ld a,HOME
            out (P_MEM),a
            ret
.push:      push hl
.pc:        pop hl
            ld (hl),e
            dec e
.pa:        pop hl
            ld (hl),e
.pl:        pop hl
            pop de
            ld (hl),e

; ---------------------------------------------------------------------
; The background, in BGC (characters), BGK (kinds) and BGL (colours)
; over: 6 rows of the middle layer (HL) over the far one (BC) to DE, nothing where the middle one has 0
over:       ld a,6
.r:         push af
            push hl
            push bc
            ld ixl,10
.c:
            rept 4
            ld a,(hl)
            or a
            jr nz,$+3
            ld a,(bc)
            ld (de),a
            inc l
            inc c
            inc de
            endr
            dec ixl
            jp nz,.c
            pop bc
            ld a,c
            add a,64
            ld c,a
            jr nc,.f
            inc b
.f:         pop hl
            ld a,l
            add a,128
            ld l,a
            jr nc,.m
            inc h
.m:         pop af
            dec a
            jr nz,.r
            ret
; overl: the same for colours: 80h + ink = the far layer's paper
overl:      ld a,6
.r:         push af
            push hl
            push bc
            ld ixl,40
.c:         ld a,(hl)
            or a
            jp m,.t
            jr nz,.p
            ld a,(bc)
.p:         ld (de),a
            inc l
            inc c
            inc de
            dec ixl
            jp nz,.c
            jr .e
.t:         and 15
            ld ixh,a
            inc b                   ; (FARP = FARL + 300h)
            inc b
            inc b
            ld a,(bc)
            dec b
            dec b
            dec b
            and $70
            or ixh
            jr .p
.e:         pop bc
            ld a,c
            add a,64
            ld c,a
            jr nc,.f
            inc b
.f:         pop hl
            ld a,l
            add a,128
            ld l,a
            jr nc,.m
            inc h
.m:         pop af
            dec a
            jr nz,.r
            ret
; mrows: 8 rows of 40 from HL, 128 apart, to DE
mrows:      ld a,8
.r:         ld bc,40
            ldir
            ld bc,88
            add hl,bc
            dec a
            jr nz,.r
            ret
; frows: 5 rows of the far layer from HL, 64 apart
frows:      ld a,5
.r:         ld bc,40
            ldir
            ld bc,24
            add hl,bc
            dec a
            jr nz,.r
            ret

bg_codes:   ; characters and kinds at columns (cc) and (fc)
            ld a,(cc)
            ld l,a
            ld h,HIGH(MIDC)
            ld a,(fc)
            add a,LOW(FARC+320)
            ld c,a
            ld b,HIGH(FARC+320)
            ld de,BGC+200
            call over
            call mrows
            ld a,(cc)
            ld l,a
            ld h,HIGH(MIDK)
            ld a,(fc)
            ld c,a
            ld b,0
            push hl
            ld hl,FARK+320
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            ld de,BGK+200
            call over
            jp mrows
bg_cols:    ; colours at columns (lc) and (fc)
            ld a,(lc)
            ld l,a
            ld h,HIGH(MIDL)
            ld a,(fc)
            ld c,a
            ld b,0
            push hl
            ld hl,FARL+320
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            ld de,BGL+200
            call overl
            jp mrows
bg_far:     ; rows 0-4
            ld a,(fc)
            ld c,a
            ld b,0
            push bc
            ld hl,FARC
            add hl,bc
            ld de,BGC
            call frows
            pop bc
            push bc
            ld hl,FARK
            add hl,bc
            ld de,BGK
            call frows
            pop bc
            ld hl,FARL
            add hl,bc
            ld de,BGL
            jp frows

; kinds -> attributes
sa_over:    ld hl,BGK+200
            ld de,SA
            ld ixl,60
sa_go:      ld b,HIGH(PHT)          ; (a page of 16 bytes)
.l:
            rept 4
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc hl
            inc de
            endr
            dec ixl
            jp nz,.l
            ret
sa_far:     ld hl,BGK
            ld de,SAF
            ld ixl,50
            jr sa_go

; ---------------------------------------------------------------------
; set_view: from dpos: phases, columns, what has to be built again
set_view:   ld hl,(dpos)
            ld a,l
            and 3
            ld b,a
            ld a,l
            rrca
            rrca
            rrca
            and 1
            ld c,a                  ; B = the middle layer's phase, C = the far one's
            ld hl,PHT
            ld (hl),c
            ld l,2
            ld a,c
            add a,l
            ld (hl),a
            ld l,4
            ld a,b
            add a,l
            ld (hl),a
            ld l,8
            ld a,b
            add a,l
            ld (hl),a
            ld a,(fph)
            cp c
            ld a,c
            ld (fph),a
            jr z,.sf
            ld hl,farpend
            set 0,(hl)
.sf:        ld a,(dpos)             ; the floor
            and 15
            ld l,a                  ; x 240
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            or a
            sbc hl,de
            ld de,FLOORM
            add hl,de
            ld (floorp),hl
            ld hl,(dpos)            ; columns
            ld d,h
            ld e,l
            srl h
            rr l
            srl h
            rr l
            ld a,l                  ; A = characters' column
            ld hl,cc
            cp (hl)
            jr z,.nc
            ld (hl),a
            ld a,1
            ld (do_c),a
.nc:        ld h,d
            ld l,e
            srl h
            rr l
            srl h
            rr l
            srl h
            rr l
            srl h
            rr l
            ld a,l
            ld hl,fc
            cp (hl)
            jr z,.nf
            ld (hl),a
            ld hl,farpend
            set 1,(hl)
.nf:        inc de
            inc de
            srl d
            rr e
            srl d
            rr e
            ld a,e
            ld hl,lc
            cp (hl)
            ret z
            ld (hl),a
            ld a,1
            ld (do_l),a
            ret

; field_prep: one field on: moves the view a step towards where the game wants it and gets ready what present will write
field_prep: xor a
            ld (moved),a
            ld (do_c),a
            ld (do_l),a
            ld a,(fl_state)
            or a
            jr nz,.held
            ld a,(starve)           ; the fighters have waited too long: hold the scenery a field
            cp 4
            jr nc,.held
            ld a,(scrollpos)
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld de,(dpos)
            or a
            sbc hl,de
            jr z,.held
            jr c,.back
            inc de
            jr .set
.back:      dec de
.set:       ld (dpos),de
            ld a,1
            ld (moved),a
            ld a,BW
            out (P_MEM),a
            call set_view
            ld a,(do_c)
            or a
            call nz,bg_codes
            ld a,(do_l)
            or a
            jr z,.nl
            call bg_cols
            call cur_cols
.nl:        ld a,(farpend)
            or a
            jr z,.nf
            and 2
            call nz,bg_far
            ld a,(farpend)
            and 3
            call nz,sa_far
.nf:        call sa_over
            ld a,(sstate)
            or a
            call nz,flip_prep
            ld a,HOME
            out (P_MEM),a
            ret
.held:      ld a,(sstate)
            or a
            ret z
            ld a,(prepd)
            or a
            ret nz
            ld a,BW
            out (P_MEM),a
            call flip_prep
            ld a,HOME
            out (P_MEM),a
            ret

; ---------------------------------------------------------------------
; Fighters.  spr_begin, draw_frame for each, spr_end; present does the rest.
NSL         equ 126
spr_begin:  ld a,(dn)               ; what the last ones covered
            or a
            jr z,.n
            ld b,a
            ld hl,(al_base)
.c:         ld e,(hl)
            inc l
            ld a,(hl)
            inc l
            sub $F0-HIGH(CMAP)
            ld d,a
            xor a
            ld (de),a
            djnz .c
.n:         ld a,(pool)             ; the pool that is not showing
            xor 1
            ld (pend),a
            add a,HIGH(ADDRL0)
            ld h,a
            ld l,0
            ld (al_base),hl
            ld (alp),hl
            ld a,(pend)
            add a,HIGH(INK0)
            ld (df_ink+1),a
            ld (df_ink2+1),a
            ld a,NSL
            ld (nfree),a
            ret

; draw_frame: A = frame, (d_port) its block, (d_x) the cell across, (d_y) added to the cell offset
draw_frame: ld l,a
            ld h,0
            add hl,hl
            ld a,(d_port)
            out (P_MEM),a
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,(de)
            inc de
            or a
            jp z,df_end
            ld iyl,a
            ld a,(d_x)
            ld (df_x+1),a
            ld hl,(d_y)
            ld a,h
            add a,HIGH(CMAP)
            ld h,a
            ld (df_y+1),hl
            ld ix,(alp)
df_cell:    ld a,(de)
df_x:       add a,0
            cp 40
            jp nc,df_skip
            ld l,a
            inc de
            ld a,(de)
            add a,l
            ld l,a
            inc de
            ld a,(de)
            adc a,0
            ld h,a
            inc de
df_y:       ld bc,0
            add hl,bc
            ld a,(hl)
            or a
            jr nz,df_merge
            ld a,(nfree)
            cp 4
            jr c,df_full
            ld (hl),a
            ld c,a
            dec a
            ld (nfree),a
            ex de,hl
            ld (ix+0),e
            ld a,d
            add a,$F0-HIGH(CMAP)
            ld (ix+1),a
            inc ix
            inc ix
df_ink:     ld b,0
            ld a,(hl)
            ld (bc),a
            inc hl
            ld a,c                  ; its buffer
            rlca
            rlca
            rlca
            ld e,a
            and 7
            or HIGH(SBUF)
            ld d,a
            ld a,e
            and $F8
            ld e,a
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ld bc,8
            add hl,bc
            ex de,hl
            dec iyl
            jp nz,df_cell
            jr df_done
df_merge:   ex de,hl                ; another fighter is there: over it
            ld c,a
df_ink2:    ld b,0
            ld a,(hl)
            ld (bc),a
            inc hl
            ld a,c
            rlca
            rlca
            rlca
            ld e,a
            and 7
            or HIGH(SBUF)
            ld d,a
            ld a,e
            and $F8
            ld e,a
            rept 8
            ld a,(de)
            or (hl)
            ld (de),a
            inc hl
            inc de
            endr
            ld a,e
            sub 8
            ld e,a
            jr nc,$+3
            dec d
            rept 8
            ld a,(de)
            and (hl)
            ld (de),a
            inc hl
            inc de
            endr
            ex de,hl
            dec iyl
            jp nz,df_cell
            jr df_done
df_full:    ld hl,17
            jr df_sk2
df_skip:    ld hl,20
df_sk2:     add hl,de
            ex de,hl
            dec iyl
            jp nz,df_cell
df_done:    ld (alp),ix
df_end:     ld a,HOME
            out (P_MEM),a
            ret

spr_end:    ld a,(nfree)
            ld b,a
            ld a,NSL
            sub b
            ld (dn),a
            ld (upleft),a
            xor a
            ld (prepd),a
            ld (starve),a
            inc a
            ld (sstate),a
            ret

; colours of the sprite cells of a pool: their ink on the paper behind.  HL = addresses, DE = list to make, B = ink page, A = n
cols_go:    or a
            ret z
            ld ixl,a
            ld c,NSL                ; slot
.l:         push hl
            ld a,(hl)               ; the address (F000 +)
            inc hl
            ld h,(hl)
            ld l,a
            set 3,h
            ld a,l
            ld (de),a
            inc de
            ld a,h
            ld (de),a
            inc de
            push de
            ld de,BGL-$F800
            add hl,de
            pop de
            ld a,(bc)
            xor (hl)                ; ink from (bc), paper from (hl)
            and 15
            xor (hl)
            ld (de),a
            inc de
            inc de
            dec c
            pop hl
            inc hl
            inc hl
            dec ixl
            jp nz,.l
            ret
cur_cols:   ld a,(pool)
            ld c,a
            ld a,(curn)
            jr pool_cols
pool_cols:  ; C = pool, A = n
            push af
            ld a,c
            add a,HIGH(ADDRL0)
            ld h,a
            ld l,0
            ld a,c
            add a,HIGH(INK0)
            ld b,a
            ld a,c
            or a
            ld de,COLL0
            jr z,.p
            ld de,COLL1
.p:         pop af
            jr cols_go

; flip_prep: (block W is mapped) the new cells' colours, and what to put back where the old ones were
flip_prep:  ld a,(pend)
            ld c,a
            ld a,(dn)
            call pool_cols
            ld iy,0
            ld ix,RLIST
            ld a,(curn)
            or a
            jr z,.none
            ld b,a
            ld a,(pool)
            add a,HIGH(ADDRL0)
            ld h,a
            ld l,0
.l:         ld e,(hl)
            inc l
            ld d,(hl)
            inc l
            push hl
            ld hl,CMAP-$F000
            add hl,de
            ld a,(hl)
            or a
            jr nz,.next             ; a new one covers it
            inc iy
            ld (ix+0),e
            ld (ix+1),d
            ld hl,BGL-$F000
            add hl,de
            ld a,(hl)
            ld (ix+4),a
            ld hl,BGK-$F000
            add hl,de
            ld l,(hl)
            ld h,HIGH(PHT)
            ld a,(hl)
            ld (ix+3),a
            ld hl,-($F000+760)      ; the floor's characters come from its map
            add hl,de
            jr nc,.mid
            ld de,(floorp)
            add hl,de
            jr .code
.mid:       ld hl,BGC-$F000
            add hl,de
.code:      ld a,(hl)
            ld (ix+2),a
            ld de,6
            add ix,de
.next:      pop hl
            djnz .l
.none:      ld a,iyl
            ld (rn),a
            or a
            jr z,.q
.pad:       ld a,iyl                ; a multiple of 4, the last one again
            and 3
            jr z,.q
            push ix
            pop de
            ld hl,-6
            add hl,de
            ld bc,6
            ldir
            push de
            pop ix
            inc iyl
            jr .pad
.q:         ld a,iyl
            rrca
            rrca
            and 63
            ld (rn4),a
            ld a,1
            ld (prepd),a
            ret

; ---------------------------------------------------------------------
; present: everything that goes to the screen, at the start of the blanking.  Costs are in 100 T; LIMIT is what fits.
LIMIT       equ 197
present:    ld (spsave),sp
            ld a,BW
            out (P_MEM),a
            xor a
            ld (cost),a
            ld a,(fl_state)
            or a
            jp nz,pr_flash
pr_scroll:  ld a,(moved)
            or a
            jp z,pr_jobs
            ld a,(do_c)
            or a
            ld b,84
            jr z,.c1
            ld a,$80                ; ---- characters of rows 5-18
            out (P_VID),a
            ld sp,BGC+200
            ld ix,.c2
            jp G_CMID
.c2:        ld b,160
.c1:        ld a,b
            ld (cost),a
            ld a,$80                ; ---- the floor's
            out (P_VID),a
            ld sp,(floorp)
            ld ix,.f2
            jp G_CFLR
.f2:        ld a,(curn)             ; ---- the fighters' over them
            or a
            jr z,.nopc
            ld hl,(pc_entry)
            ld e,$80+NSL
            ld ix,.pc2
            ld sp,(cur_al)
            jp (hl)
.pc2:
.nopc:      ld a,$90                ; ---- attributes: rows 5-10, 11-18, the fighters
            out (P_VID),a
            ld sp,SA
            ld ix,.a2
            jp G_AOV
.a2:        ld a,(PHT+8)
            ld l,a
            ld h,a
            ld sp,$F000+760
            ld ix,.a3
            jp G_FILL
.a3:        ld a,(curn)
            or a
            jr z,.nopa
            ld hl,(pa_entry)
            ld a,(pool)
            add a,14
            ld e,a
            ld ix,.pa2
            ld sp,(cur_al)
            jp (hl)
.pa2:
.nopa:      ld a,(do_l)
            or a
            jr z,.nol
            ld a,$80                ; ---- colours of rows 5-18
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            ld sp,BGL+200
            ld ix,.l2
            jp G_LMID
.l2:        ld a,(curn)
            or a
            jr z,.nopl
            ld hl,(pl_entry)
            ld ix,.pl2
            ld sp,(cur_cl)
            jp (hl)
.pl2:
.nopl:      xor a
            out (P_COL),a
            ld a,(cost)
            add a,76
            ld (cost),a
.nol:       ld a,(curn)             ; (the fighters' share, 0.4 each)
            srl a
            ld b,a
            ld a,(cost)
            add a,b
            ld (cost),a

pr_jobs:    ld a,(farpend)          ; ---- rows 0-4
            or a
            jr z,.nofar
            ld b,30                 ; (the colours a field or two after the characters)
            cp 4
            jr z,.fa
            bit 1,a
            jr z,.fa
            ld b,58
.fa:        ld a,(cost)
            add a,b
            jr c,.nofar
            cp LIMIT
            jr nc,.nofar
            ld (cost),a
            ld a,(farpend)
            cp 4
            jr z,.fl
            ld a,$90
            out (P_VID),a
            ld sp,SAF
            ld ix,.fb
            jp G_CFAR
.fb:        ld a,$80
            out (P_VID),a
            ld a,(farpend)
            bit 1,a
            jr z,.fd
            ld sp,BGC
            ld ix,.fc
            jp G_CFAR
.fc:        ld a,4
            jr .fz
.fl:        ld a,$40
            out (P_COL),a
            ld sp,BGL
            ld ix,.fe
            jp G_LFAR
.fe:        xor a
            out (P_COL),a
            jr .fe2
.fd:        ld a,(farpend)
            and 4
            jr .fz
.fe2:       xor a
.fz:        ld (farpend),a
.nofar:
            ; ---- the fighters: new shapes to the pool that is not showing, as many as fit
            ld sp,(spsave)
            ld a,(sstate)
            or a
            jp z,pr_rest
            cp 2
            jr z,pr_flip
            ld a,(upleft)
            or a
            jr z,.upd
            ld c,a
            ld a,(cost)
            ld b,a
            ld a,LIMIT-3
            sub b
            jr c,pr_rest0
            ld l,a                  ; T left / 139 = * 0.72
            srl a
            ld h,a
            srl a
            srl a
            add a,h
            ld h,a
            ld a,l
            srl a
            srl a
            srl a
            srl a
            add a,h
            or a
            jr z,pr_rest0
            cp c
            jr c,.some
            ld a,c
.some:      ld b,a                  ; B = how many now: slots 126 - done down
            ld a,c
            sub b
            ld (upleft),a
            push bc
            call up_range
            pop bc
            ld a,b                  ; * 1.4
            srl a
            add a,b
            ld b,a
            ld a,(cost)
            add a,b
            ld (cost),a
            ld a,(upleft)
            or a
            jr nz,pr_rest0
.upd:       ld a,2
            ld (sstate),a
            jr pr_flip
pr_rest0:   jp pr_rest

            ; ---- and the cells changed over
pr_flip:    ld a,(prepd)
            or a
            jr z,pr_rest0
            ld a,(dn)               ; 0.65 each, and 1.3 for each put back
            ld b,a
            srl a
            srl a
            srl a
            srl b
            add a,b
            ld b,a
            ld a,(rn)
            ld c,a
            srl c
            srl c
            add a,c
            add a,b
            jr c,.no
            ld hl,cost
            add a,(hl)
            jr c,.no
            add a,4
            cp LIMIT
            jr c,.fits
.no:        ld hl,starve
            inc (hl)
            jp pr_rest
.fits:      ld (cost),a
            call do_flip
            jp pr_rest

; up_range: send slots to the PCG.  C = left before, B = how many: the highest numbers first
up_range:   ld a,NSL
            ld hl,dn
            sub (hl)
            add a,c                 ; the highest slot not sent
            ld e,a
            sub b                   ; from A + 1 to E
            ld l,a
            call .adr
            push hl                 ; where to start
            ld l,e
            call .adr               ; where to stop: a jump back goes there for now
            ld c,(hl)
            ld (hl),$DD
            inc hl
            ld b,(hl)
            ld (hl),$E9
            dec hl
            ld (ur_at),hl
            ld (ur_was),bc
            ld a,(pend)
            add a,$80+14
            out (P_VID),a
            pop hl
            ld ix,.back
            jp (hl)
.back:      ld hl,(ur_at)
            ld bc,(ur_was)
            ld (hl),c
            inc hl
            ld (hl),b
            ret
.adr:       ld h,0                  ; HL = L * 24 + G_UP
            add hl,hl
            add hl,hl
            add hl,hl
            ld b,h
            ld c,l
            add hl,hl
            add hl,bc
            ld bc,G_UP
            add hl,bc
            ret

; do_flip: the cells of the pool just sent on, the old ones off
do_flip:    pop hl
            ld (ret_at),hl
            ld a,(pend)
            ld (pool),a
            ld a,(dn)
            ld (curn),a
            ld c,a                  ; the entries into the runs: from their ends back
            ld b,0
            ld h,b
            ld l,c
            add hl,hl
            ld de,G_PAE
            ex de,hl
            or a
            sbc hl,de
            ld (pa_entry),hl
            ex de,hl
            add hl,bc
            ld d,h
            ld e,l
            ld hl,G_PCE
            or a
            sbc hl,de
            ld (pc_entry),hl
            ld hl,G_PLE
            or a
            sbc hl,de
            ld (pl_entry),hl
            ld a,(pool)
            add a,HIGH(ADDRL0)
            ld h,a
            ld l,0
            ld (cur_al),hl
            ld a,(pool)
            or a
            ld hl,COLL0
            jr z,.p
            ld hl,COLL1
.p:         ld (cur_cl),hl
            ld a,$80
            out (P_VID),a
            ld hl,(pc_entry)
            ld e,$80+NSL
            ld ix,.c
            ld sp,(cur_al)
            jp (hl)
.c:         ld sp,RLIST
            ld a,(rn4)
            or a
            jr z,.r1
.r1l:
            rept 4
            pop hl
            pop de
            pop bc
            ld (hl),e
            endr
            dec a
            jp nz,.r1l
.r1:        ld a,$90
            out (P_VID),a
            ld hl,(pa_entry)
            ld a,(pool)
            add a,14
            ld e,a
            ld ix,.a
            ld sp,(cur_al)
            jp (hl)
.a:         ld sp,RLIST
            ld a,(rn4)
            or a
            jr z,.r2
.r2l:
            rept 4
            pop hl
            pop de
            pop bc
            ld (hl),d
            endr
            dec a
            jp nz,.r2l
.r2:        ld a,$80
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            ld hl,(pl_entry)
            ld ix,.l
            ld sp,(cur_cl)
            jp (hl)
.l:         ld sp,RLIST
            ld a,(rn4)
            or a
            jr z,.r3
.r3l:
            rept 4
            pop hl
            pop de
            pop bc
            set 3,h
            ld (hl),c
            endr
            dec a
            jp nz,.r3l
.r3:        xor a
            out (P_COL),a
            ld (sstate),a
            ld (starve),a
            ld sp,(spsave)
            ld hl,(ret_at)
            jp (hl)

pr_rest:    ld sp,(spsave)
            ld a,(hud_dirty)        ; ---- the bars and the score
            or a
            jr z,.nohud
            ld a,(cost)
            add a,42
            jr c,.nohud
            cp LIMIT
            jr nc,.nohud
            ld (cost),a
            xor a
            ld (hud_dirty),a
            call hud_up
.nohud:     ld a,(m_na)             ; ---- moving things: one phase's bank a field
            or a
            jr z,.noan
            ld c,a
            ld a,(cost)
            add a,c
            add a,c
            jr c,.noan
            cp LIMIT
            jr nc,.noan
            call anim_up
.noan:      ld a,HOME
            out (P_MEM),a
            ret
hud_up:     ld a,$80
            out (P_VID),a
            ld hl,HUDC
            ld de,$F000+1000
            ld bc,80
            ldir
            ld a,$40
            out (P_COL),a
            ld de,$F800+1000
            ld bc,80
            ldir
            xor a
            out (P_COL),a
            ret
anim_up:    ld hl,m_phase           ; a new picture once all four phases have been sent, every m_period rounds
            ld a,(hl)
            inc a
            and 3
            ld (hl),a
            jr nz,.same
            ld hl,m_wait
            dec (hl)
            jr nz,.skip
            ld a,(m_period)
            ld (hl),a
            ld hl,m_frame
            ld a,(m_nf)
            inc (hl)
            cp (hl)
            jr nz,.same
            ld (hl),0
.same:      ld a,(m_phase)          ; MOVING + (frame * 4 + phase) * na * 8
            add a,$80+8
            out (P_VID),a
            ld a,(m_frame)
            add a,a
            add a,a
            ld hl,m_phase
            add a,(hl)
            ld b,a
            ld a,(m_na)
            ld c,a
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,MOVING
            inc b
.m:         dec b
            jr z,.go
            add hl,de
            jr .m
.go:        ld b,c
            ld c,0
            ld de,$F800
            jp put_chars
.skip:      ld a,3                  ; (nothing to send until the round is over)
            ld (m_phase),a
            ret

; ---------------------------------------------------------------------
; the flash: the whole picture black on white for a few fields
pr_flash:   dec a
            jr nz,.on
            ld a,(moved)            ; 1: switch it on
            or a
            jp nz,pr_scroll
            inc a
            inc a
            ld (fl_state),a
            ld a,$40
            out (P_COL),a
            ld hl,$F0F0
            ld sp,$F800+1000
            ld b,25
.f:
            rept 20
            push hl
            endr
            djnz .f
            xor a
            out (P_COL),a
            ld sp,(spsave)
            ld a,HOME
            out (P_MEM),a
            ret
.on:        ld a,(fl_hold)
            or a
            jr z,.off
            dec a
            ld (fl_hold),a
            ld a,HOME
            out (P_MEM),a
            ret
.off:       xor a                   ; the colours back
            ld (fl_state),a
            ld a,$40
            out (P_COL),a
            ld sp,BGL
            ld ix,.o1
            jp G_LFAR
.o1:        ld sp,BGL+200
            ld ix,.o2
            jp G_LMID
.o2:        ld a,(BGL+760)
            ld h,a
            ld l,a
            ld sp,$F800+1000
            ld b,12
.o3:
            rept 10
            push hl
            endr
            djnz .o3
            ld a,(curn)
            or a
            jr z,.o5
            ld hl,(pl_entry)
            ld ix,.o5
            ld sp,(cur_cl)
            jp (hl)
.o5:        xor a
            out (P_COL),a
            ld sp,(spsave)
            ld a,HOME
            out (P_MEM),a
            ret

; ---------------------------------------------------------------------
; full_view: the whole stage screen at scrollpos (the picture is off)
full_view:  ld a,BW
            out (P_MEM),a
            ld hl,CMAP
            ld de,CMAP+1
            ld bc,999
            ld (hl),0
            ldir
            ld a,(scrollpos)
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld (dpos),hl
            ld a,255
            ld (cc),a
            ld (fc),a
            ld (lc),a
            ld (fph),a
            ld a,12
            ld (PHT+12),a
            inc a
            ld (PHT+13),a
            call set_view
            call bg_far
            call bg_codes
            call bg_cols
            ld a,(m_split)          ; the floor: rows of bank 12, then of 13
            ld b,a
            ld hl,BGK+760
            ld c,12
            ld e,6
.k:         ld d,40
.k1:        ld (hl),c
            inc hl
            dec d
            jr nz,.k1
            dec e
            jr z,.kd
            djnz .k
            inc c
            ld b,6
            jr .k
.kd:        ld hl,BGL+760
            ld de,BGL+761
            ld bc,239
            ld a,(m_fcol)
            ld (hl),a
            ldir
            ld a,$80                ; characters
            out (P_VID),a
            ld hl,BGC
            ld de,$F000
            ld bc,760
            ldir
            ld hl,(floorp)
            ld bc,240
            ldir
            ld a,$90                ; attributes
            out (P_VID),a
            ld hl,BGK
            ld de,$F000
            ld bc,1000
.a:         push bc
            ld c,(hl)
            ld b,HIGH(PHT)
            ld a,(bc)
            ld (de),a
            inc hl
            inc de
            pop bc
            dec bc
            ld a,b
            or c
            jr nz,.a
            ld a,13
            ld b,80
.h:         ld (de),a
            inc de
            djnz .h
            ld a,$80
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            ld hl,BGL
            ld de,$F800
            ld bc,1000
            ldir
            xor a
            out (P_COL),a
            call hud_up
            xor a
            ld (farpend),a
            ld (moved),a
            ld (do_c),a
            ld (do_l),a
            call spr_clear
            ld a,HOME
            out (P_MEM),a
            ret
spr_clear:  xor a
            ld (curn),a
            ld (dn),a
            ld (sstate),a
            ld (starve),a
            ld (fl_state),a
            ret

; blank_view: for pictures of fighters on an empty page: black behind them
blank_view: ld hl,BGL
            ld de,BGL+1
            ld bc,999
            ld (hl),0
            ldir
            ld hl,CMAP
            ld de,CMAP+1
            ld bc,999
            ld (hl),0
            ldir
            jr spr_clear
; spr_now: what was drawn to the screen at once (the picture is off)
spr_now:    ld (spsave),sp
            ld a,BW
            out (P_MEM),a
            call flip_prep
            ld a,(dn)
            or a
            jr z,.x
            ld b,a
            ld c,a
            call up_range
            call do_flip
.x:         xor a
            ld (sstate),a
            ld a,HOME
            out (P_MEM),a
            ret

; ---------------------------------------------------------------------
; poll_vb: counts the fields that go by
poll_vb:    in a,(P_CA)
            and $20
            jr z,.lo
            ld a,(vbl)
            or a
            ret nz
            inc a
            ld (vbl),a
            ld hl,fields
            inc (hl)
            ret
.lo:        ld (vbl),a
            ret

; wait_vb: to the start of the next vertical blanking, playing the voices.  Changes every register.
wait_vb:    ld a,(dispoff)
            or a
            jr nz,.off
            call poll_vb
            ld a,(vbl)
            or a
            jr z,.hi
            ld a,$C2                ; in one already: first until it ends
            call synth
.hi:        ld a,$CA                ; then until the next begins
            call synth
            ld a,1
            ld (vbl),a
            ld hl,fields
            inc (hl)
            ret
.off:       ld hl,fields            ; no picture: about a field's time
            inc (hl)
            ld bc,2000
.o:         dec bc
            ld a,b
            or c
            jr nz,.o
            ret

; synth: three pulse voices ORed on the speaker until the 6545's blanking bit changes.  A = $C2 (jp nz: while it is 1)
; or $CA (jp z: while it is 0).  214 T a sample, 15.8 kHz.
synth:      ld (syn_e1),a
            ld (syn_e2),a
            ld hl,(syn_ph1)
            exx
            ld hl,(syn_ph2)
            exx
            ld ix,(syn_ph3)
            ld d,0
syn_loop:
syn_s1:     ld bc,0
            add hl,bc
            ld a,h
syn_d1:     cp 0
            sbc a,a
            ld e,a
            exx
syn_s2:     ld bc,0
            add hl,bc
            ld a,h
syn_d2:     cp 0
            exx
            sbc a,a
            or e
            ld e,a
syn_j3:     jp syn_tone             ; (patched: syn_noise)
syn_tone:
syn_s3:     ld bc,0
            add ix,bc
            ld a,ixh
syn_d3:     cp 0
            sbc a,a
            ld r,a
            or e
            and $40
            out (P_SPK),a
            in a,(P_CA)
            and $20
syn_e1:     jp z,syn_loop
            jp syn_exit
syn_noise:  add ix,ix
            sbc a,a
            and $2D
            xor ixl
            ld ixl,a
syn_d3n:    cp 0
            sbc a,a
            or e
            and $40
            out (P_SPK),a
            in a,(P_CA)
            and $20
syn_e2:     jp z,syn_loop
syn_exit:   ld (syn_ph1),hl
            exx
            ld (syn_ph2),hl
            exx
            ld (syn_ph3),ix
            xor a
            out (P_SPK),a
            ret

; ---------------------------------------------------------------------
; the picture off and on: with it off, video RAM can be written at any time
display_off:
            ld a,(dispoff)
            or a
            ret nz
            call wait_vb
            ld a,6
            out (P_CA),a
            xor a
            out (P_CD),a
            inc a
            ld (dispoff),a
            ret
display_on: ld a,6
            out (P_CA),a
            ld a,ROWS
            out (P_CD),a
            xor a
            ld (dispoff),a
            inc a
            ld (vbl),a
            ret
hcode_end:
; ---------------------------------------------------------------------
hvars:
spsave:     ds 2
ret_at:     ds 2
la_src:     ds 1
la_dst:     ds 1
dpos:       ds 2                    ; the view, in steps of 2 pixels
scrollpos:  ds 1                    ; where the game wants it, in cells
cc:         ds 1                    ; the columns built: characters, colours, the far layer's
lc:         ds 1
fc:         ds 1
fph:        ds 1
floorp:     ds 2
moved:      ds 1
do_c:       ds 1
do_l:       ds 1
farpend:    ds 1                    ; rows 0-4: bit 0 attributes, 1 everything
starve:     ds 1
pool:       ds 1                    ; the sprite pool showing, its cells
curn:       ds 1
cur_al:     ds 2
cur_cl:     ds 2
pc_entry:   ds 2
pa_entry:   ds 2
pl_entry:   ds 2
pend:       ds 1                    ; the pool being made ready
dn:         ds 1
sstate:     ds 1                    ; 0 nothing, 1 shapes to send, 2 cells to change
prepd:      ds 1
upleft:     ds 1
nfree:      ds 1
alp:        ds 2
al_base:    ds 2
rn:         ds 1
rn4:        ds 1
ur_at:      ds 2
ur_was:     ds 2
cost:       ds 1
d_port:     ds 1
d_x:        ds 1
d_y:        ds 2
hud_dirty:  ds 1
fl_state:   ds 1
fl_hold:    ds 1
m_na:       ds 1                    ; the stage's moving characters, pictures, rounds a picture
m_nf:       ds 1
m_period:   ds 1
m_split:    ds 1
m_fcol:     ds 1
m_phase:    ds 1
m_frame:    ds 1
m_wait:     ds 1
fields:     ds 1
vbl:        ds 1
dispoff:    ds 1
syn_ph1:    ds 2
syn_ph2:    ds 2
syn_ph3:    ds 2
hvars_end:
STACKTOP    equ $CE00
            assert hvars_end <= $CD80
