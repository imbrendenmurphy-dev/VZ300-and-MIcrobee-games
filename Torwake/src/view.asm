; =====================================================================
;  The land, streamed.  Two canvases in the second upper bank, 64 bytes x 128 rows each: the same piece of land, the second one
;  two dots further along.  Both are rings in both directions: the piece of land at (cx, cy), 64 x 32 dots, always lies at
;  (cx & 3, cy & 3).  So as the view moves, pieces come off the card into the places of those left behind, and nothing is ever moved.
; =====================================================================
CANV        equ $C000               ; and $E000
VROWS       equ 56

; Four sheets are painted: 0 the land in the Green Age, 1 in the Grey, 2 and 3 what is indoors in each.  (age), (inside) -> all about the one we are on
set_sheet:  ld a,(dung)             ; 6 to 10 are inside the giant
            add a,5
            cp 6
            jr nc,.s
            ld a,(age)              ; 0 1 the land, 2 3 indoors, 4 5 the land in the Crown Age and the Gone
            ld l,a
            ld a,(inside)
            or a
            ld a,l
            jr z,.out
            cp 2                    ; 11 12 indoors in the Crown Age and the Gone
            jr nc,.late
            add a,2
            jr .s
.out:       cp 2
            jr c,.s
            add a,2
            jr .s
.late:      add a,9
.s:         ld (sheet),a
            ld l,a                  ; x 10
            ld h,0
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            ld de,SHEETS
            add hl,de
            ld de,sh_piece
            ld bc,10
            ldir
            ret
;           pieces, blocks before it   its last row   its first of everybody, how many, how many to look at in each picture
SHEETS:     dw 0,0,WROWS-1,ents
            db ENTS,12
            dw (WDOTS/64)*(WROWS/32),(WDOTS/512)*(WROWS/128),WROWS-1,ents+ENTS*ESIZE
            db ENTS,12
            dw (WDOTS/64)*(WROWS/16),(WDOTS/512)*(WROWS/64),INROWS-1,ents+ENTS*ESIZE*2
            db INENTS,6
            dw (WDOTS/64)*(WROWS/16+INROWS/32),(WDOTS/512)*(WROWS/64+INROWS/128),INROWS-1,ents+(ENTS*2+INENTS)*ESIZE
            db INENTS,6
; the land in the Crown Age, and in the Gone
            dw LPIECES*2+IPIECES*5,LSOLIDS*2+ISOLIDS*5,WROWS-1,ents
            db ENTS2,12
            dw LPIECES*3+IPIECES*5,LSOLIDS*3+ISOLIDS*5,WROWS-1,ents
            db ENTS2,12
; inside the giant: two to a sheet
            dw LPIECES*2+IPIECES*2,LSOLIDS*2+ISOLIDS*2,INROWS-1,OVL+52
            db INENTS,6
            dw LPIECES*2+IPIECES*2,LSOLIDS*2+ISOLIDS*2,INROWS-1,OVL+52
            db INENTS,6
            dw LPIECES*2+IPIECES*3,LSOLIDS*2+ISOLIDS*3,INROWS-1,OVL+52
            db INENTS,6
            dw LPIECES*2+IPIECES*3,LSOLIDS*2+ISOLIDS*3,INROWS-1,OVL+52
            db INENTS,6
            dw LPIECES*2+IPIECES*4,LSOLIDS*2+ISOLIDS*4,INROWS-1,OVL+52
            db INENTS,6
; indoors, in the Crown Age and in the Gone
            dw LPIECES*4+IPIECES*5,LSOLIDS*4+ISOLIDS*5,INROWS-1,ents+ENTS2*ESIZE
            db INENTS,6
            dw LPIECES*4+IPIECES*6,LSOLIDS*4+ISOLIDS*6,INROWS-1,ents+ENTS2*ESIZE
            db INENTS,6
LPIECES     equ (WDOTS/64)*(WROWS/32)
IPIECES     equ (WDOTS/64)*(INROWS/32)
LSOLIDS     equ (WDOTS/512)*(WROWS/128)
ISOLIDS     equ (WDOTS/512)*(INROWS/128)
sh_piece:   dw 0
sh_solid:   dw 0
sh_last:    dw WROWS-1
sh_ents:    dw ents
sh_n:       db ENTS
sh_step:    db 12
sheet:      db 0
inside:     db 0

; Everything on the canvases is of no use any more
forget:     ld hl,tagok
            ld b,16
.z:         xor a
.l:         ld (hl),a
            inc hl
            djnz .l
            ret
forget_solid:
            ld hl,sblok
            ld b,4
            jr forget.z

; Rows and dots round the view -> which pieces: D, E = how far to look past it above and to the left, B, C = below and to the right,
; both counted from its top left corner.  -> (sk_x) to (sk_x1), (sk_y) to (sk_y1) in dots and rows
range:      push bc
            push de
            ld e,d
            ld d,0
            ld hl,(camy)
            call .less
            ld (sk_y),hl
            pop de
            ld d,0
            ld hl,(camx)
            call .less
            ld (sk_x),hl
            pop bc
            push bc
            ld c,b
            ld b,0
            ld hl,(camy)
            add hl,bc
            ld de,(sh_last)
            call atmost
            ld (sk_y1),hl
            pop bc
            ld b,0
            ld hl,(camx)
            add hl,bc
            ld de,WDOTS-1
            call atmost
            ld (sk_x1),hl
            ret
.less:      or a
            sbc hl,de
            ret nc
            ld hl,0
            ret
atmost:     push hl                 ; HL = the smaller of HL, DE
            or a
            sbc hl,de
            pop hl
            ret c
            ex de,hl
            ret

; Which piece is wanted next, in that range?  C = one is: C = its x, B = its y
seek:       call range
            ld hl,(sk_y1)
            call d32
            ld (sk_y1),a
            ld hl,(sk_x1)
            call d64
            ld (sk_x1),a
            ld hl,(sk_x)
            call d64
            ld (sk_x),a
            ld hl,(sk_y)
            call d32
            ld b,a
.row:       ld a,(sk_x)
            ld c,a
.col:       ld a,b                  ; its place on the canvas
            and 3
            add a,a
            add a,a
            ld l,a
            ld a,c
            and 3
            or l
            ld e,a
            ld d,0
            ld hl,tagok
            add hl,de
            ld a,(hl)
            or a
            jr z,.want
            ld hl,tagx
            add hl,de
            ld a,(hl)
            cp c
            jr nz,.want
            ld hl,tagy
            add hl,de
            ld a,(hl)
            cp b
            jr nz,.want
            ld a,(sk_x1)
            cp c
            jr z,.eol
            inc c
            jr .col
.eol:       ld a,(sk_y1)
            cp b
            ret z                   ; (and NC)
            inc b
            ld a,13
            call tickv
            jr .row
.want:      scf
            ret
d32:        add hl,hl               ; A = HL / 32
d64:        add hl,hl               ; ... / 64
            add hl,hl
            ld a,h
            ret

; What is solid comes in blocks of 512 x 128 dots, a sector each, laid on a ring of two by two at COLL.
; Is one wanted?  C = yes, C = its x, B = its y
seek_solid: call range
            ld hl,(sk_y1)
            add hl,hl
            ld a,h
            ld (sk_y1),a
            ld a,(sk_x1+1)
            srl a
            ld (sk_x1),a
            ld a,(sk_x+1)
            srl a
            ld (sk_x),a
            ld hl,(sk_y)
            add hl,hl
            ld b,h
.row:       ld a,(sk_x)
            ld c,a
.col:       call sslot
            ld hl,sblok
            add hl,de
            ld a,(hl)
            or a
            jr z,seek.want
            ld hl,sblx
            add hl,de
            ld a,(hl)
            cp c
            jr nz,seek.want
            ld hl,sbly
            add hl,de
            ld a,(hl)
            cp b
            jr nz,seek.want
            ld a,(sk_x1)
            cp c
            jr z,.eol
            inc c
            jr .col
.eol:       ld a,(sk_y1)
            cp b
            ret z
            inc b
            jr .row
sslot:      ld a,b
            and 1
            add a,a
            ld e,a
            ld a,c
            and 1
            or e
            ld e,a
            ld d,0
            ret
; Ask for block C, B, and fetch it
solid_ask:  ld (p_x),bc
            call sslot
            ld a,e
            ld (p_slot),a
            ld hl,sblok
            add hl,de
            ld (hl),0
            ld ix,SVARIANTS
            ld d,NSVAR
            call variant
            ld de,SOLIDS
            jr c,.have
            ld l,b                  ; (WDOTS / 512) blocks across
            ld h,0
            ld b,h
            if WDOTS == 4096
            add hl,hl
            endif
            if WDOTS >= 2048
            add hl,hl
            endif
            add hl,hl
            add hl,bc
            ld de,SOLIDS
            add hl,de
            ld de,(sh_solid)
.have:      add hl,de
            xor a
            jp read_begin
solid_get:  ld a,(p_slot)
            ld l,0
            ld h,HIGH(COLL)
            rra
            jr nc,.l
            ld l,16
.l:         rra
            jr nc,.u
            set 2,h
.u:         ld de,16
            call read_sector
            push af
            call read_stop
            pop af
            jr c,.fail
            ld a,(p_slot)
            ld e,a
            ld d,0
            ld bc,(p_x)
            ld hl,sblx
            add hl,de
            ld (hl),c
            ld hl,sbly
            add hl,de
            ld (hl),b
            ld hl,sblok
            add hl,de
            ld (hl),1
            or a
            ret
.fail:      ld hl,errors
            inc (hl)
            scf
            ret
; A = the view's left edge in bytes, as far as the ring goes
viewx:      ld hl,(camx)
            ld a,l
            srl h
            rra
            srl h
            rra
            ret

; Ask the card for piece C, B
piece_ask:  ld (p_x),bc
            ld a,b
            and 3
            add a,a
            add a,a
            ld h,a
            ld a,c
            and 3
            or h
            ld (p_slot),a
            ld ix,VARIANTS          ; (another in its place?)
            ld d,NVAR
            call variant
            jr c,.have
            ld l,b                  ; WDOTS / 64 pieces across
            ld h,0
            ld b,h
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            if WDOTS >= 2048
            add hl,hl
            endif
            if WDOTS == 4096
            add hl,hl
            endif
            add hl,bc
            ld de,(sh_piece)
            add hl,de
.have:      xor a
            add hl,hl               ; two sectors each
            rla
            ld de,LANDS
            add hl,de
            adc a,0
            jp read_begin
; ... and here it is.  C = failed
piece_get:  ld a,(p_slot)
            ld c,a
            ld b,0
            ld hl,tagok
            add hl,bc
            ld (hl),b               ; not to be trusted until it is all there
            and 12                  ; rows / 32 x 4 -> x 2048
            add a,a
            add a,HIGH(CANV)
            ld h,a
            ld a,c
            and 3
            rlca
            rlca
            rlca
            rlca
            ld l,a
            ld a,7
            out ($37),a
            ld de,48
            push hl
            call read_sector
            pop hl
            jr c,.fail
            ld a,h
            add a,$20
            ld h,a
            ld de,48
            call read_sector
            jr c,.fail
            ld a,3
            out ($37),a
            call read_stop
            ld a,(p_slot)
            ld c,a
            ld b,0
            ld de,(p_x)
            ld hl,tagx
            add hl,bc
            ld (hl),e
            ld hl,tagy
            add hl,bc
            ld (hl),d
            ld hl,tagok
            add hl,bc
            ld (hl),1
            or a
            ret
.fail:      ld a,3
            out ($37),a
            call read_stop
            ld hl,errors
            inc (hl)
            scf
            ret

; One piece ahead of time, if any is wanted, or a block of what is solid: asked for here and fetched by fetch, with work done in between
prefetch:
            ld a,3
            call tickpoll
            ld de,16*256+28
            ld bc,(VROWS+15)*256+155
            call seek
            jr nc,.solid
            call piece_ask
            ld a,1
            jr .set
.solid:
            ld a,9
            call tickv
            ld de,24*256+90
            ld bc,(VROWS+44)*256+250
            call seek_solid
            ret nc
            call solid_ask
            ld a,2
.set:       ld (asked),a
            ret
fetch:      ld a,(asked)
            or a
            ret z
            dec a
            ld a,0
            ld (asked),a
            jp z,piece_get
            jp solid_get
; Whatever the view itself still lacks, now
complete:   ld de,0
            ld bc,(VROWS-1)*256+127
            call seek
            jr nc,complete_solid
            ld hl,misses
            inc (hl)
            call piece_ask
            call piece_get
            jr complete
complete_solid:
            ld a,8
            call tickpoll
            ld de,16*256+40
            ld bc,(VROWS+30)*256+168
            call seek_solid
            ret nc
            call solid_ask
            call solid_get
            jr complete_solid

; ================================================================ canvas -> BUF
copyview:   ld a,5
            call tickv
            exx                     ; its ticks are even, and closer
            ld de,(stepc)
            exx
            ld a,7
            out ($37),a
            call viewx
            and 63
            ld (cv_s),a
            cp 33
            ld b,LOW(VROWS*5)
            jr c,.t
            ld b,LOW(VROWS*11/2)
.t:         call tell
            ld a,(camy)
            and 127
            ld b,a
            ld a,128
            sub b                   ; rows before the ring goes round
            cp VROWS
            jr c,.two
            ld a,VROWS
.two:       ld c,a
            ld de,BUF
            push bc
            call .some
            pop bc
            ld a,VROWS
            sub c
            jr z,.done
            ld c,a
            ld b,0
            call .some
.done:      ld a,3
            out ($37),a
            exx
            ld de,(step)
            exx
            ret
; C rows from row B on, to DE
.some:      ld a,(camx)
            and 2                   ; which canvas
            rlca
            rlca
            rlca
            rlca
            or HIGH(CANV)
            ld h,a
            ld a,b
            rrca
            rrca
            ld l,a
            and $1F
            or h
            ld h,a
            ld a,l
            and $C0
            ld l,a
            ld a,(cv_s)
            or l
            ld l,a
            ld a,c                  ; BC = bytes
            rrca
            rrca
            rrca
            ld b,a
            and $E0
            ld c,a
            ld a,b
            and $1F
            ld b,a
            ld a,(cv_s)
            cp 33
            jr nc,.wrap
            cp 32
            ld a,LOW(.rowa)
            jr nz,.n
            ld a,LOW(.even)         ; (then no carry ever comes, below, and until 1.7 no sync was seen either)
.n:         ld (.br+1),a
.rowa:
            db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            jp po,.out
.t1:        exx                     ; a tick after every row
            add hl,de
            ld a,h
            add a,a
            sbc a,a
            and c
            xor b
            ld (LATCH),a
            exx
            ld a,l
            add a,32
            ld l,a
.br:        jp nc,.rowa
            inc h
.look:      call pollkeep
            jp .rowa
.even:      and $C0
            jp nz,.rowa
            jr .look
            assert HIGH(.even) == HIGH(.rowa)
.out:       ret
; the row goes round its own end: some bytes, 64 back, the rest
.wrap:      exx
            ld de,(stepd)
            exx
            sub 33
            add a,a
            ld (.j1+1),a
            neg
            add a,60
            ld (.j2+1),a            ; 2 x (63 - s)
.rowb:
.j1:        jr .seg1
.seg1:      db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            ld a,l
            sub 64
            ld l,a
            jr nc,.j2
            dec h
.j2:        jr .seg2
.seg2:      db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            jp po,.out
.t2:        exx                     ; a tick after every row
            add hl,de
            ld a,h
            add a,a
            sbc a,a
            and c
            xor b
            ld (LATCH),a
            exx
            ld a,l
            add a,96
            ld l,a
            jp nc,.rowb
            inc h
            call pollkeep
            jp .rowb

; a sync is over in a moment: whatever takes long must look for it now and then.  Keeps all but A
tickpoll:   push bc                 ; (A = the time, as for tickv)
            push af
            call pollfs
            pop af
            pop bc
            jp tickv
pollkeep:   push bc
            call pollfs
            pop bc
            ret

tagx:       ds 16
tagy:       ds 16
sblx:       ds 4
sbly:       ds 4
sblok:      ds 4
tagok:      ds 16
sk_x:       dw 0
sk_x1:      dw 0
sk_y:       dw 0
sk_y1:      dw 0
p_x:        dw 0                    ; and y
p_slot:     db 0
asked:      db 0
cv_s:       db 0
misses:     db 0
