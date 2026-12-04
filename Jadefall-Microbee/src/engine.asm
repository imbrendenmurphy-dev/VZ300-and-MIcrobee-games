; =====================================================================
;  engine.asm - the picture.  Runs in the upper 32K (always block 0), so
;  it can map any block of the 1 MB at 0000-7FFF while it works.
;
;  The screen is 40 x 30 cells of 8 x 8.  A room is a set of PCG tiles.
;  Every cell that a sprite or a rope covers gets a PCG character of its
;  own (a SLOT) built in ordinary RAM: the sprite over plain paper, or, on
;  solid ground (mode KEEP), over the room's own pixels in their colour.
;  Video RAM is only touched in the vertical blanking, or while the
;  picture is switched off: the real machine garbles the 40-column picture
;  otherwise.  Interrupts are off, so SP is used to read tables.
; =====================================================================
P_JOY       equ $00
P_SPK       equ $02
P_COL       equ $08             ; bit 6: F800 = colour RAM
P_ROM       equ $0B
P_CA        equ $0C             ; 6545 register / status (bit 5: vertical blanking)
P_CD        equ $0D
P_VID       equ $1C             ; bit 7 extended graphics, bit 4 attributes, bits 0-3 PCG bank
P_MEM       equ $50
HOME        equ $04             ; the program's own block at 0000, video at F000

BK_ANIM     equ 5               ; PCG banks: 0-4 the room, 5 animated, 6 slots, 15 font
BK_SLOT     equ 6
BK_FONT     equ 15
ROWS        equ 30
NSLOT       equ 98

; ---- tables (8000-C39F)
ROOMBITS    equ $8000           ; the room's tiles, 8 bytes each
MAXTILE     equ 608
RCODE       equ $9300           ; per cell, 40 x 28 (each table $480 long):
RATTR       equ $9780
RCOL        equ $9C00
RMODE       equ $A080           ;   paper << 4, or $80 = KEEP
RSLOT       equ $A500           ;   the slot on it, 0 none
STAMP       equ $AA00           ; by slot: the frame it was drawn in
SLCOL       equ $AA80           ;   (same page) its colour now
SLOTBUF     equ $AB00           ; 8 bytes a slot
SLADR       equ $AF00           ; by slot: its cell in RSLOT, low; high at +$80
OLDCOL      equ $B000           ; by slot: the colour on the screen, 0 = not shown yet
ACT         equ $B080           ; the slots drawn this frame
SLRT        equ $B100           ; by slot * 2: its upload routine
FREE        equ $B200           ; the free slots
ULIST       equ $B280           ; uploads this frame: routine addresses
BUFTAB      equ $B400           ; by slot: its buffer, low; high at +$80
CLIST       equ $B500           ; cells to change: address, code, attribute, colour, 0
META        equ CLIST           ; (a room's data on its way to low RAM)
SLCODE      equ $BA00           ; the upload routines, 25 bytes each 
HORG        equ $C3A0

            org HORG
; ---------------------------------------------------------------------
; unlz: unpack from HL (in the block on port value A) to DE
;  00-7F n+1 literals  80-BF match, 1-byte offset  C0-FE 2-byte offset  FF end
unlz:       out (P_MEM),a
            call .go
            ld a,HOME
            out (P_MEM),a
            ret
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

; to_bank: copy BC bytes HL -> DE in the block on port value A
to_bank:    out (P_MEM),a
            ldir
            ld a,HOME
            out (P_MEM),a
            ret

; ---------------------------------------------------------------------
; engine_init: the slots' upload routines and address tables
engine_init:
            ld ix,SLCODE
            ld de,SLOTBUF+8
            ld hl,$F810
            ld b,1                  ; B = slot
.s:         push hl
            ld h,HIGH(SLRT)         ; where its routine is
            ld a,b
            add a,a
            ld l,a
            ld a,ixl
            ld (hl),a
            inc l
            ld a,ixh
            ld (hl),a
            ld h,HIGH(BUFTAB)       ; where its buffer is
            ld l,b
            ld (hl),e
            set 7,l
            ld (hl),d
            pop hl
            ld c,4
.w:         ld (ix+0),$2A           ; ld hl,(buffer)
            ld (ix+1),e
            ld (ix+2),d
            ld (ix+3),$22           ; ld (pcg),hl
            ld (ix+4),l
            ld (ix+5),h
            inc de
            inc de
            inc hl
            inc hl
            push bc
            ld bc,6
            add ix,bc
            pop bc
            dec c
            jr nz,.w
            ld (ix+0),$C9           ; ret
            inc ix
            push bc
            ld bc,8                 ; (a PCG character is 16 bytes)
            add hl,bc
            pop bc
            inc b
            ld a,b
            cp NSLOT+1
            jr nz,.s
            ret
; slots_clear: nothing on the screen but the room
slots_clear:
            ld hl,RSLOT
            ld de,RSLOT+1
            ld bc,$47F
            ld (hl),0
            ldir
            ld hl,STAMP
            ld de,STAMP+1
            ld bc,127
            ld (hl),0
            ldir
            ld hl,FREE
            ld b,NSLOT
.f:         ld (hl),b
            inc l
            djnz .f
            ld (freep),hl
            xor a
            ld (npatch),a
            ld (dl_old),a
            ret

; ---------------------------------------------------------------------
; drawimg: the sprite i_* at i_sx, i_sy (its top left, pixels, signed)
;  block: 8 phase pointers, h + 7 colours, then for each phase
;  (n x (first row, last row)) and n columns of h + 16 x (not mask, ink)
drawimg:    ld (spsave),sp
            ld a,(i_bank)
            out (P_MEM),a
            ld hl,(i_sx)
            ld a,l
            and 7
            add a,a
            ld e,a
            ld d,0
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            ld a,l
            ld (d_col),a
            ld hl,(i_base)
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (d_ext),de
            ld a,(i_n)
            ld (d_n),a
            add a,a
            ld l,a
            ld h,0
            add hl,de
            ld de,16
            add hl,de
            ld (d_data),hl          ; row 0 of column 0
            ld a,(frameno)
            ld (di_f1+1),a
            ld (di_f2+1),a
            ld hl,(i_base)          ; the colour of a cell whose top is row 0
            ld de,16+7
            add hl,de
            ld (d_tab),hl
di_col:     ld a,(d_col)
            cp 40
            jp nc,di_nextc
            ld hl,(d_ext)
            ld a,(hl)
            inc a
            jp z,di_nextc           ; nothing in this column
            inc hl
            ld c,(hl)               ; last row
            dec a
            ld hl,(i_sy)
            ld e,a
            ld d,0
            ld b,d
            push hl
            add hl,bc               ; the last cell
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            bit 7,h
            ld c,l
            pop hl
            jp nz,di_nextc          ; all above the screen
            ld a,c
            cp 28
            jr c,.b1
            ld c,27
.b1:        add hl,de               ; the first cell
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            bit 7,h
            jr z,.t1
            ld l,0
.t1:        ld a,l
            cp 28
            jp nc,di_nextc
            ld e,a
            ld a,c
            sub e
            inc a
            ld iyl,a                ; cells
            ld h,0                  ; HL = first row of the sprite in that cell
            add hl,hl
            add hl,hl
            add hl,hl
            ld bc,(i_sy)
            or a
            sbc hl,bc
            ld b,h
            ld c,l
            ld ix,(d_tab)
            add ix,bc
            add hl,hl
            ld bc,(d_data)
            add hl,bc
            ld (di_src+1),hl
            ld d,0                  ; DE = the cell in RSLOT
            ld hl,rowtab
            add hl,de
            add hl,de
            ld a,(d_col)
            add a,(hl)
            inc hl
            ld d,(hl)
            ld e,a
            jr nc,.nc
            inc d
.nc:
di_src:     ld sp,0
di_cell:    ld a,(de)               ; the cell's slot
            or a
            jp z,di_new
            ld l,a
            ld h,HIGH(STAMP)
di_f1:      ld a,0
            cp (hl)
            jp nz,di_first
            ; ---- on top of what is there
            ld c,l
            ld hl,RMODE-RSLOT
            add hl,de
            ld a,(hl)
di_o1:      or 0
            jp m,di_k1
            or (ix+0)
            ld b,a
            ld a,c
            or $80
            ld l,a
            ld h,HIGH(SLCOL)
            ld (hl),b
di_k1:      ld h,HIGH(BUFTAB)
            ld l,c
            ld a,(hl)
            set 7,l
            ld h,(hl)
            ld l,a
di_over:    pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc l
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc l
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc l
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc l
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc l
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc l
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc l
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
di_next:    ld hl,40
            add hl,de
            ex de,hl
            ld bc,8
            add ix,bc
            dec iyl
            jp nz,di_cell
di_nextc:   ld sp,(spsave)
            ld hl,(d_ext)
            inc hl
            inc hl
            ld (d_ext),hl
            ld hl,(d_data)
            ld a,(i_cs)             ; column size
            ld c,a
            ld b,0
            add hl,bc
            ld (d_data),hl
            ld hl,d_col
            inc (hl)
            ld hl,d_n
            dec (hl)
            jp nz,di_col
            ld a,HOME
            out (P_MEM),a
            ret

di_new:     ; ---- a slot for this cell
            ld hl,(freep)
            ld a,l
            or a
            jr z,.full
            dec l
            ld (freep),hl
            ld c,(hl)               ; C = slot
            ld a,c
            ld (de),a
            ld l,c
            ld h,HIGH(SLADR)
            ld (hl),e
            set 7,l
            ld (hl),d
            res 7,l
            inc h                   ; OLDCOL
            ld (hl),0
            ld h,HIGH(STAMP)
            ld l,c
            jp di_first
.full:      ld hl,nfull             ; none left: leave this cell out (and count it)
            inc (hl)
            ld hl,16
            add hl,sp
            ld sp,hl
            jp di_next

di_first:   ; ---- the first thing on this cell this frame
di_f2:      ld (hl),0
            ld c,l
            ld hl,(drp)             ; on the list of slots drawn
            ld (hl),c
            inc l
            ld (drp),hl
            ld hl,RMODE-RSLOT
            add hl,de
            ld a,(hl)
di_o2:      or 0
            jp m,di_keep
            or (ix+0)
            ld b,a
            ld a,c
            or $80
            ld l,a
            ld h,HIGH(SLCOL)
            ld (hl),b
            ld h,HIGH(BUFTAB)
            ld l,c
            ld a,(hl)
            set 7,l
            ld h,(hl)
            ld l,a
            pop bc
            ld (hl),b
            inc l
            pop bc
            ld (hl),b
            inc l
            pop bc
            ld (hl),b
            inc l
            pop bc
            ld (hl),b
            inc l
            pop bc
            ld (hl),b
            inc l
            pop bc
            ld (hl),b
            inc l
            pop bc
            ld (hl),b
            inc l
            pop bc
            ld (hl),b
            jp di_next

di_keep:    ; ---- solid ground: the room's pixels and colour, the sprite over them
            ld (d_de),de
            ld hl,RCOL-RSLOT
            add hl,de
            ld b,(hl)
            ld a,c
            or $80
            ld l,a
            ld h,HIGH(SLCOL)
            ld (hl),b
            ld h,HIGH(BUFTAB)
            ld l,c
            ld a,(hl)
            set 7,l
            ld h,(hl)
            ld l,a
            ld (d_buf),hl
            ld hl,RCODE-RSLOT
            add hl,de
            ld a,(hl)
            ld de,RATTR-RCODE
            add hl,de
            ld l,(hl)
            ld h,0                  ; HL = bank * 128 + code
            add a,a                 ; (code has bit 7 set: drop it)
            srl l
            rra
            ; now A = (bank bit 0) << 7 | code & 127 ; L = bank >> 1
            ld h,l
            ld l,a
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,ROOMBITS
            add hl,de
            ex de,hl
            ld a,d                  ; (an animated character: plain)
            cp HIGH(RCODE)
            jr c,.t
            ld de,ROOMBITS
.t:         ld hl,(d_buf)
            ld a,8
            ex af,af'
.k:         pop bc
            ld a,(de)
            and c
            or b
            ld (hl),a
            inc l
            inc e
            ex af,af'
            dec a
            jp z,.kd
            ex af,af'
            jp .k
.kd:        ld de,(d_de)
            jp di_next

; ---------------------------------------------------------------------
; drawline: a rope.  l_x (9.7), l_y (8.8), steps l_xi, l_yi, l_n steps, l_c ink.
; Each step is two rows tall and two pixels wide.
drawline:   ld a,255
            ld (l_cell),a
            ld hl,(l_x)
            ld de,(l_xi)
            exx
            ld hl,(l_y)
            ld de,(l_yi)
            exx
            ld a,(l_n)
            ld b,a
.s:         add hl,de
            exx
            add hl,de
            ld a,h
            exx
            cp 224
            jr nc,.n
            ld c,a                  ; C = row of pixels
            ld a,h
            cp $A0                  ; off the right or the left
            jr nc,.n
            push bc
            push de
            push hl
            rrca
            rrca
            and 63
            ld e,a                  ; E = column of cells
            ld a,c
            rrca
            rrca
            rrca
            and 31
            ld d,a                  ; D = row of cells
            push hl
            ld hl,(l_cell)
            or a
            sbc hl,de
            jr z,.same
            ld (l_cell),de
            push bc
            call linecell           ; -> HL = buffer, 0 if there's no slot
            pop bc
            ld (d_buf),hl
.same:      pop hl                  ; phase = (H & 3) * 2 + bit 7 of L
            ld a,l
            rlca
            ld a,h
            rla
            and 7
            ld e,a
            ld d,0
            ld hl,(d_buf)
            ld a,h
            or a
            jr z,.no
            ld a,c
            and 6
            or l
            ld l,a
            push hl
            ld hl,linebits
            add hl,de
            ld c,(hl)               ; ink
            ld de,8
            add hl,de
            ld b,(hl)               ; not mask
            pop hl
            ld a,(hl)
            and b
            or c
            ld (hl),a
            inc l
            ld a,(hl)
            and b
            or c
            ld (hl),a
.no:        pop hl
            pop de
            pop bc
.n:         djnz .s
            ret
linebits:   db $C0,$60,$30,$18,$0C,$06,$03,$01
            db $1F,$0F,$87,$C3,$E1,$F0,$F8,$FC

; linecell: D = row, E = column -> HL = the buffer of its slot (0 = none left)
linecell:   ld l,d
            ld h,0
            ld b,h
            ld c,l
            ld a,e
            ld hl,rowtab
            add hl,bc
            add hl,bc
            add a,(hl)
            inc hl
            ld d,(hl)
            ld e,a
            jr nc,.nc
            inc d
.nc:        ld a,(de)
            or a
            jr nz,.have
            ld hl,(freep)
            ld a,l
            or a
            jr nz,.got
            ld h,a
            ret
.got:       dec l
            ld (freep),hl
            ld c,(hl)
            ld a,c
            ld (de),a
            ld l,c
            ld h,HIGH(SLADR)
            ld (hl),e
            set 7,l
            ld (hl),d
            res 7,l
            inc h
            ld (hl),0
            ld a,c
            jr .first
.have:      ld c,a
            ld l,a
            ld h,HIGH(STAMP)
            ld a,(frameno)
            cp (hl)
            jr z,.buf
.first:     ld l,c
            ld h,HIGH(STAMP)
            ld a,(frameno)
            ld (hl),a
            ld hl,(drp)
            ld (hl),c
            inc l
            ld (drp),hl
            ld hl,RMODE-RSLOT
            add hl,de
            ld a,(hl)
            or a
            jp m,.keep
            ld hl,l_c
            or (hl)
            ld b,a
            ld a,c
            or $80
            ld l,a
            ld h,HIGH(SLCOL)
            ld (hl),b
            call .buf
            push hl
            xor a
            ld (hl),a
            inc l
            ld (hl),a
            inc l
            ld (hl),a
            inc l
            ld (hl),a
            inc l
            ld (hl),a
            inc l
            ld (hl),a
            inc l
            ld (hl),a
            inc l
            ld (hl),a
            pop hl
            ret
.buf:       ld h,HIGH(BUFTAB)
            ld l,c
            ld a,(hl)
            set 7,l
            ld h,(hl)
            ld l,a
            ret
.keep:      ld hl,RCOL-RSLOT
            add hl,de
            ld b,(hl)
            ld a,c
            or $80
            ld l,a
            ld h,HIGH(SLCOL)
            ld (hl),b
            call .buf
            push hl
            push hl
            call cellbits
            pop de
            ld bc,8
            ldir
            pop hl
            ret
; cellbits: DE = cell in RSLOT -> HL = its tile in ROOMBITS
cellbits:   ld hl,RCODE-RSLOT
            add hl,de
            ld a,(hl)
            ld bc,RATTR-RCODE
            add hl,bc
            ld l,(hl)
            add a,a
            srl l
            rra
            ld h,l
            ld l,a
            add hl,hl
            add hl,hl
            add hl,hl
            ld bc,ROOMBITS
            add hl,bc
            ret

; ---------------------------------------------------------------------
; build_lists: what the next blanking has to do
build_lists:
            ld hl,CLIST
            ld a,(npatch)           ; cells of the room itself that changed
            or a
            jr z,.np
            ld b,a
            ld de,patches
.p:         push bc
            ld a,(de)
            ld c,a
            inc de
            ld a,(de)
            inc de
            push de
            ld d,a
            ld e,c
            ld a,(de)
            or a                    ; (a sprite is on it: later)
            call z,cell_entry
            pop de
            pop bc
            djnz .p
            xor a
            ld (npatch),a
.np:        ld (clp),hl
            ld hl,ULIST
            ld (ulp),hl
; ---- the slots drawn this frame: upload them
            ld a,(drp)
            sub LOW(ACT)
            jr z,bl_free
            ld b,a
            ld de,ACT
bl_dr:      ld a,(de)
            inc e
            push bc
            push de
            ld c,a                  ; C = slot
            add a,a
            ld l,a
            ld h,HIGH(SLRT)
            ld e,(hl)
            inc l
            ld d,(hl)
            ld hl,(ulp)
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (ulp),hl
            ld a,c                  ; and the colour, if that changed (or it's new)
            or $80
            ld l,a
            ld h,HIGH(SLCOL)
            ld a,(hl)
            ld h,HIGH(OLDCOL)
            ld l,c
            cp (hl)
            jr z,.same
            ld (hl),a
            ld b,a
            ld h,HIGH(SLADR)
            ld e,(hl)
            set 7,l
            ld d,(hl)
            ld hl,$F000-RSLOT
            add hl,de
            ex de,hl
            ld hl,(clp)
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld a,c
            or $80
            ld (hl),a
            inc hl
            ld (hl),BK_SLOT
            inc hl
            ld (hl),b
            inc hl
            inc hl
            ld (clp),hl
.same:      pop de
            pop bc
            djnz bl_dr
; ---- where things were: slots not drawn again go, the room's own cell comes back
bl_free:    ld hl,orects
            ld a,(norect)
.r:         or a
            jp z,bl_end
            push af
            ld b,(hl)               ; columns B-C, rows D-E
            inc hl
            ld c,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld e,(hl)
            inc hl
            push hl
            ld a,c
            sub b
            inc a
            ld (hb_w),a
            ld a,e
            sub d
            inc a
            ld (hb_h),a
            ld l,d
            ld h,0
            add hl,hl
            ld de,rowtab
            add hl,de
            ld a,(hl)
            inc hl
            ld d,(hl)
            add a,b
            ld e,a
            jr nc,.nc
            inc d
.nc:        ld a,(frameno)
            ld c,a
            ld h,HIGH(STAMP)
.row:       push de
            ld a,(hb_w)
            ld b,a
.c:         ld a,(de)
            or a
            jr z,.n
            ld l,a
            ld a,(hl)
            cp c
            jr z,.n
            push bc
            push de
            ld c,l
            xor a
            ld (de),a
            push bc
            ld hl,(clp)
            call cell_entry
            ld (clp),hl
            pop bc
            ld hl,(freep)
            ld (hl),c
            inc l
            ld (freep),hl
            pop de
            pop bc
            ld h,HIGH(STAMP)
.n:         inc de
            djnz .c
            pop de
            ld a,40
            add a,e
            ld e,a
            jr nc,.k
            inc d
.k:         ld a,(hb_h)
            dec a
            ld (hb_h),a
            jr nz,.row
            pop hl
            pop af
            dec a
            jr .r
bl_end:
            ld hl,(ulp)             ; end the upload list
            ld (hl),LOW(u_done)
            inc hl
            ld (hl),HIGH(u_done)
            ld de,ULIST
            or a
            sbc hl,de
            srl l
            ld a,l
            ld (nu),a
            ld hl,(clp)             ; three dummies, then count the cells in fours
            ld b,3
.d:         ld (hl),$F0
            inc hl
            ld (hl),$F7
            ld de,5
            add hl,de
            djnz .d
            ld hl,(clp)
            ld de,CLIST
            or a
            sbc hl,de
            ld de,24
            ld c,0
.q:         ld a,h
            or l
            jr z,.qe
            inc c
            or a
            sbc hl,de
            jr nc,.q
.qe:        ld a,c
            ld (nc4),a
            ret

; cell_entry: DE = cell in RSLOT -> its own code, attribute and colour on the list at HL
cell_entry: push hl
            ld hl,$F000-RSLOT
            add hl,de
            ld b,h
            ld c,l
            pop hl
            ld (hl),c
            inc hl
            ld (hl),b
            inc hl
            ex de,hl
            ld bc,RCODE-RSLOT
            add hl,bc
            ld a,(hl)
            ld (de),a
            inc de
            ld bc,RATTR-RCODE
            add hl,bc
            ld a,(hl)
            ld (de),a
            inc de
            ld bc,RCOL-RATTR
            add hl,bc
            ld a,(hl)
            ld (de),a
            ex de,hl
            inc hl
            inc hl
            ret

; ---------------------------------------------------------------------
; flush: wait for the vertical blanking (playing sound) and bring the screen up
; to date.  About 139 T an upload and 130 T a cell; there are 15,700 T.  What
; doesn't fit in one blanking is done in two: new pixels first, then the cells.
FITS        equ 96
flush:      call wait_vb
            ld a,(nu)
            or a
            jr z,fl_c
            ld a,$80+BK_SLOT
            out (P_VID),a
            ld (spsave),sp
            ld sp,ULIST
            ret                     ; through the slots' routines to u_done
u_done:     ld sp,(spsave)
fl_c:       ld a,(nc4)
            or a
            jr z,fl_rest
            add a,a
            add a,a
            ld b,a
            ld a,(nu)
            add a,b
            cp FITS
            call nc,wait_vb
            call cells
fl_rest:     ld a,(nc4)              ; room for the animated characters and the status rows?
            add a,a
            add a,a
            ld b,a
            ld a,(nu)
            add a,b
            cp 62
            ret nc
            ld b,a
            ld a,(hud_dirty)
            or a
            jp z,anim_up
            ld a,b
            cp 40
            ret nc
            xor a
            ld (hud_dirty),a
; hud_up: the two status rows to the screen (codes, then colours)
hud_up:     ld a,$80
            out (P_VID),a
            ld hl,HUDBUF
            ld de,$F000+28*40
            ld bc,80
            ldir
            ld a,$40
            out (P_COL),a
            ld de,$F800+28*40
            ld bc,80
            ldir
            xor a
            out (P_COL),a
            ret

cells:      ld (spsave),sp
            ld a,$80
            out (P_VID),a
            ld sp,CLIST
            ld a,(nc4)
.p1:        pop hl
            pop de
            pop bc
            ld (hl),e
            pop hl
            pop de
            pop bc
            ld (hl),e
            pop hl
            pop de
            pop bc
            ld (hl),e
            pop hl
            pop de
            pop bc
            ld (hl),e
            dec a
            jp nz,.p1
            ld a,$90
            out (P_VID),a
            ld sp,CLIST
            ld a,(nc4)
.p2:        pop hl
            pop de
            pop bc
            ld (hl),d
            pop hl
            pop de
            pop bc
            ld (hl),d
            pop hl
            pop de
            pop bc
            ld (hl),d
            pop hl
            pop de
            pop bc
            ld (hl),d
            dec a
            jp nz,.p2
            ld a,$80
            out (P_VID),a
            ld a,$40
            out (P_COL),a
            ld sp,CLIST
            ld a,(nc4)
.p3:        pop hl
            pop de
            pop bc
            set 3,h
            ld (hl),c
            pop hl
            pop de
            pop bc
            set 3,h
            ld (hl),c
            pop hl
            pop de
            pop bc
            set 3,h
            ld (hl),c
            pop hl
            pop de
            pop bc
            set 3,h
            ld (hl),c
            dec a
            jp nz,.p3
            xor a
            out (P_COL),a
            ld sp,(spsave)
            ret

; anim_up: 8 of the 24 animated characters (water, falls, mud), if the room has any
anim_up:    ld a,(rm_anim)
            or a
            ret z
            ld hl,anim_ct
            inc (hl)
            ld a,(hl)
            and 15                  ; 24 characters in 3 parts, then rest: a new picture
            cp 12                   ; every 4 uploads of each part
            jr c,.ok
            ld (hl),0
            xor a
.ok:        and 3
            cp 3
            jr nz,.part
            ld hl,anim_fr
            ld a,(hl)
            inc a
            and 7
            ld (hl),a
            ret
.part:      add a,a                 ; part * 64 bytes of source, * 128 of PCG
            add a,a
            add a,a
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,$F800
            add hl,de
            add hl,de
            push hl
            ld hl,ANIMDATA
            add hl,de
            ld a,(anim_fr)          ; + frame * 192
            or a
            jr z,.f0
            ld b,a
            ld de,NANIM*8
.f:         add hl,de
            djnz .f
.f0:        pop de
            ld a,$80+BK_ANIM
            out (P_VID),a
            ld a,8
.c:         ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ex de,hl
            ld bc,8
            add hl,bc
            ex de,hl
            dec a
            jp nz,.c
            ret

; ---------------------------------------------------------------------
; poll_vb: call at least every 15,000 T: counts the fields that go by
poll_vb:    in a,(P_CA)
            and $20
            jr z,.lo
            ld a,(vbl)
            or a
            ret nz
            inc a
            ld (vbl),a
            ld a,(fields)
            inc a
            ld (fields),a
            ret
.lo:        ld (vbl),a
            ret

; poll_snd: the same from inside a long frame: the blanking that goes by is filled with
; sound, so the voices are heard in every field.  Changes every register.
poll_snd:   ld hl,fields
            ld b,(hl)
            call poll_vb
            ld a,(fields)
            cp b
            ret z
            ld a,(snd_on)
            or a
            ret z
            ld a,$C2
            jp synth

; wait_vb: to the start of the next vertical blanking, playing the voices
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

; synth: three pulse voices ORed on the speaker until the 6545's blanking bit
; changes.  A = $C2 (jp nz: while it is 1) or $CA (jp z: while it is 0).
; 214 T a sample, 15.8 kHz.
synth:      ld (syn_e1),a
            ld (syn_e2),a
            ld hl,(syn_ph1)
            exx
            ld hl,(syn_ph2)
            exx
            ld ix,(syn_ph3)
            ld d,0
syn_loop:
syn_s1:     ld bc,0                 ; 10
            add hl,bc               ; 11
            ld a,h                  ; 4
syn_d1:     cp 0                    ; 7
            sbc a,a                 ; 4
            ld e,a                  ; 4
            exx                     ; 4
syn_s2:     ld bc,0                 ; 10
            add hl,bc               ; 11
            ld a,h                  ; 4
syn_d2:     cp 0                    ; 7
            exx                     ; 4
            sbc a,a                 ; 4
            or e                    ; 4
            ld e,a                  ; 4
syn_j3:     jp syn_tone             ; 10  (patched: syn_noise)
syn_tone:
syn_s3:     ld bc,0                 ; 10
            add ix,bc               ; 15
            ld a,ixh                ; 8
syn_d3:     cp 0                    ; 7
            sbc a,a                 ; 4
            ld r,a                  ; 9   (padding: the same length as the noise)
            or e                    ; 4
            and $40                 ; 7
            out (P_SPK),a           ; 11
            in a,(P_CA)             ; 11
            and $20                 ; 7
syn_e1:     jp z,syn_loop           ; 10
            jp syn_exit
syn_noise:  add ix,ix               ; 15  16-bit Galois noise
            sbc a,a                 ; 4
            and $2D                 ; 7
            xor ixl                 ; 8
            ld ixl,a                ; 8
syn_d3n:    cp 0                    ; 7
            sbc a,a                 ; 4
            or e                    ; 4
            and $40                 ; 7
            out (P_SPK),a           ; 11
            in a,(P_CA)             ; 11
            and $20                 ; 7
syn_e2:     jp z,syn_loop           ; 10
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

; ---------------------------------------------------------------------
; gen_image: from the record at (WORK) make an image's 8 shifted pictures in the
; block on port value A at DE.  Record: n, h, then 8 x n x (first, last row), h + 7
; colours, n columns of h x (mask, ink).  -> DE = after it.
WORK        equ ROOMBITS
gen_image:  out (P_MEM),a
            ld (g_base),de
            ld a,(WORK)
            ld (g_n),a
            ld a,(WORK+1)
            ld (g_h),a
            ld hl,WORK+2
            ld (g_ext),hl
            ld a,(g_n)              ; the colours
            add a,a
            add a,a
            add a,a
            add a,a
            ld c,a
            ld b,0
            add hl,bc
            push hl
            ex de,hl                ; HL = base
            ld bc,16
            add hl,bc
            ex de,hl
            pop hl
            ld a,(g_h)
            add a,7
            ld c,a
            ldir
            ld (g_src),hl           ; the columns
            xor a
            ld (g_ph),a
.ph:        ld a,(g_ph)             ; ---- a phase: its pointer
            add a,a
            ld c,a
            ld b,0
            ld hl,(g_base)
            add hl,bc
            ld (hl),e
            inc hl
            ld (hl),d
            ld hl,(g_ext)           ; its extents
            ld a,(g_n)
            add a,a
            ld c,a
            ldir
            ld (g_ext),hl
            ld hl,(g_src)
            ld a,(g_n)
.col:       push af                 ; its columns, each with 8 blank rows above and below
            call .blank
            ld a,(g_h)
            ld b,a
.row:       ld a,(hl)
            cpl
            ld (de),a
            inc hl
            inc de
            ld a,(hl)
            ld (de),a
            inc hl
            inc de
            djnz .row
            call .blank
            pop af
            dec a
            jr nz,.col
            ld hl,g_ph
            inc (hl)
            ld a,(hl)
            cp 8
            jr z,.done
            push de                 ; ---- shift everything one pixel to the right
            ld hl,(g_src)
            ld a,(g_h)
            ld c,a                  ; C = rows
            add a,a
            ld e,a
            ld d,0                  ; DE = from column to column
.sr:        push hl
            call .shift
            pop hl
            inc hl
            push hl
            call .shift
            pop hl
            inc hl
            dec c
            jr nz,.sr
            pop de
            jr .ph
.done:      ld a,HOME
            out (P_MEM),a
            ret
.shift:     ld a,(g_n)
            ld b,a
            or a                    ; (clears carry; DJNZ, EX and INC keep it)
            ex af,af'
.sh:        ex af,af'
            rr (hl)
            ex af,af'
            add hl,de
            djnz .sh
            ret
.blank:     ld b,8
.bl:        ld a,$FF
            ld (de),a
            inc de
            xor a
            ld (de),a
            inc de
            djnz .bl
            ret

rowtab:     dw RSLOT+0,RSLOT+40,RSLOT+80,RSLOT+120,RSLOT+160,RSLOT+200,RSLOT+240,RSLOT+280
            dw RSLOT+320,RSLOT+360,RSLOT+400,RSLOT+440,RSLOT+480,RSLOT+520,RSLOT+560,RSLOT+600
            dw RSLOT+640,RSLOT+680,RSLOT+720,RSLOT+760,RSLOT+800,RSLOT+840,RSLOT+880,RSLOT+920
            dw RSLOT+960,RSLOT+1000,RSLOT+1040,RSLOT+1080
hcode_end:
; ---- variables (cleared at the start)
hvars:
spsave:     ds 2
i_bank:     ds 1                    ; the image: block, address, columns, column size
i_base:     ds 2
i_n:        ds 1
i_cs:       ds 1
i_sx:       ds 2
i_sy:       ds 2
d_col:      ds 1
d_n:        ds 1
d_ext:      ds 2
d_data:     ds 2
d_tab:      ds 2
d_de:       ds 2
d_buf:      ds 2
l_x:        ds 2
l_xi:       ds 2
l_y:        ds 2
l_yi:       ds 2
l_n:        ds 1
l_c:        ds 1
l_cell:     ds 2
hb_w:       ds 1
hb_h:       ds 1
freep:      ds 2
npatch:     ds 1
patches:    ds 64
clp:        ds 2
ulp:        ds 2
drp:        ds 2
nfull:      ds 1                    ; cells left out for want of a slot, ever
norect:     ds 1
orects:     ds 100
nu:         ds 1
nc4:        ds 1
frameno:    ds 1
fields:     ds 1
vbl:        ds 1
dispoff:    ds 1
hud_dirty:  ds 1
anim_ct:    ds 1
anim_fr:    ds 1
rm_anim:    ds 1
g_base:     ds 2
g_ext:      ds 2
g_src:      ds 2
g_n:        ds 1
g_h:        ds 1
g_ph:       ds 1
syn_ph1:    ds 2
syn_ph2:    ds 2
syn_ph3:    ds 2
hvars_end:
            assert hvars_end < $CD60
STACKTOP    equ $CE00
