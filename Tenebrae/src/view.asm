; =====================================================================
;  The land, streamed.  Two canvases in the second upper bank, 64 bytes x 128 rows each: the same piece of land, the second one
;  two dots further along.  Both are rings in both directions: the piece of land at (cx, cy), 64 x 32 dots, always lies at
;  (cx & 3, cy & 3).  So as the view moves, pieces come off the card into the places of those left behind, and nothing is ever moved.
; =====================================================================
CANV        equ $C000               ; and $E000
VROWS       equ 56

; Two sheets are painted, the standing castle and the turned one
set_sheet:  ld a,(warm)
            or a
            ld hl,0
            ld de,0
            jr z,.s
            ld hl,NPIECE
            ld de,NSOLID
.s:         ld (sh_piece),hl
            ld (sh_solid),de
            ret
sh_piece:   dw 0                    ; pieces, blocks before it
sh_solid:   dw 0
sh_last:    dw WROWS-1
; Where all was found to be there last time: x0, x1, y0, y1 in pieces (or blocks).  For prefetch and for complete.  Nothing asked for since: no need to look again
sk_key:     dw k_pre
k_pre:      ds 4,$FF
k_com:      ds 4,$FF
k_pres:     ds 4,$FF
k_coms:     ds 4,$FF
; Is B = y0, and (sk_x), (sk_x1), (sk_y1), what (sk_key) says?  Z = yes
known:      ld hl,(sk_key)
            ld a,(sk_x)
            cp (hl)
            ret nz
            inc hl
            ld a,(sk_x1)
            cp (hl)
            ret nz
            inc hl
            ld a,b
            cp (hl)
            ret nz
            inc hl
            ld a,(sk_y1)
            cp (hl)
            ret
know:       ld hl,(sk_key)
            ld a,(sk_x)
            ld (hl),a
            inc hl
            ld a,(sk_x1)
            ld (hl),a
            inc hl
            ld a,(sk_y0)
            ld (hl),a
            inc hl
            ld a,(sk_y1)
            ld (hl),a
            or a
            ret
; Everything on the canvases is of no use any more
forget:     ld a,$FF
            ld (k_pre),a
            ld (k_com),a
            ld hl,tagok
            ld b,16
.z:         xor a
.l:         ld (hl),a
            inc hl
            djnz .l
            ret
forget_solid:
            ld a,$FF
            ld (k_pres),a
            ld (k_coms),a
            ld hl,sblok
            ld b,8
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
            ld (sk_y0),a
            call known
            ret z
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
            jp z,know               ; (NC)
            inc b
            ld a,15
            call tickv
            jr .row
.want:      scf
            ret
d32:        add hl,hl               ; A = HL / 32
d64:        add hl,hl               ; ... / 64
            add hl,hl
            ld a,h
            ret

; What is solid comes in blocks of 128 x 128 dots, a sector each: half a byte for 4 x 4 dots.  They lie on a ring, four across and two down, at COLL: 64 bytes a row.
; Is one wanted?  C = yes, C = its x, B = its y
seek_solid: call range
            ld hl,(sk_y1)
            add hl,hl
            ld a,h
            ld (sk_y1),a
            ld hl,(sk_x1)
            add hl,hl
            ld a,h
            ld (sk_x1),a
            ld hl,(sk_x)
            add hl,hl
            ld a,h
            ld (sk_x),a
            ld hl,(sk_y)
            add hl,hl
            ld b,h
            ld a,h
            ld (sk_y0),a
            call known
            ret z
.row:       ld a,(sk_x)
            ld c,a
.col:       call sslot
            ld hl,sblok
            add hl,de
            ld a,(hl)
            or a
            jp z,seek.want
            ld hl,sblx
            add hl,de
            ld a,(hl)
            cp c
            jp nz,seek.want
            ld hl,sbly
            add hl,de
            ld a,(hl)
            cp b
            jp nz,seek.want
            ld a,(sk_x1)
            cp c
            jr z,.eol
            inc c
            jr .col
.eol:       ld a,(sk_y1)
            cp b
            jp z,know
            inc b
            jr .row
sslot:      ld a,b
            and 1
            add a,a
            add a,a
            ld e,a
            ld a,c
            and 3
            or e
            ld e,a
            ld d,0
            ret
; Ask for block C, B, and fetch it
solid_ask:  ld (p_x),bc
            ld a,$FF
            ld (k_pres),a
            ld (k_coms),a
            call sslot
            ld a,e
            ld (p_slot),a
            ld hl,sblok
            add hl,de
            ld (hl),0
            ld l,b                  ; (WDOTS / 128) blocks across
            ld h,0
            ld b,h
            if WDOTS == 4096
            add hl,hl
            endif
            if WDOTS >= 2048
            add hl,hl
            endif
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,bc
            ld de,(sh_solid)
            add hl,de
            ld de,SOLIDS
            add hl,de
            xor a
            jp read_begin
solid_get:  ld a,(p_slot)
            ld c,a
            and 4
            add a,a
            add a,HIGH(COLL)
            ld h,a
            ld a,c
            and 3
            rlca
            rlca
            rlca
            rlca
            ld l,a
            ld de,48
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
; What is at HL, DE (dots, rows)?  -> A: 0 air 1 rock 2 a ledge 3 a vine 4 water 5 harm 6 ice 7 cracked.  Keeps the rest
cellat:     push hl
            push de
            push bc
            ld c,l
            srl h
            rr l
            srl h
            rr l
            srl h
            rr l
            srl d
            rr e
            srl d
            rr e
            ld a,l
            and 63
            ld l,a
            ld a,e
            rrca
            rrca
            ld b,a
            and $C0
            or l
            ld l,a
            ld a,b
            and 15
            add a,HIGH(COLL)
            ld h,a
            ld a,(hl)
            bit 2,c
            jr nz,.right
            rrca
            rrca
            rrca
            rrca
.right:     and 15
            pop bc
            pop de
            pop hl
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
            xor a
            ld (p_live),a
            dec a
            ld (k_pre),a
            ld (k_com),a
            ld a,b
            and 3
            add a,a
            add a,a
            ld h,a
            ld a,c
            and 3
            or h
            ld (p_slot),a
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
.number:    ld (p_num),hl
.again:     xor a
            add hl,hl               ; two sectors each
            rla
            ld de,LANDS
            add hl,de
            adc a,0
            ld b,a
            ld a,(p_half)
            cp 2
            jr nz,.first
            inc hl
.first:     ld a,b
            jp read_begin
; ... and here it is.  C = failed.  p_half: 0 all of it, 1 only its first sector (the other comes with the next picture: p_half = 2 then)
piece_get:  ld a,(p_half)
            cp 2
            jr z,.second
            ld a,(p_slot)
            ld c,a
            ld b,0
            ld a,(p_live)           ; (a living one is there already, and stays good)
            or a
            ld a,c
            jr nz,.lives
            ld hl,tagok
            add hl,bc
            ld (hl),b               ; not to be trusted until it is all there
.lives:     and 12                  ; rows / 32 x 4 -> x 2048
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
            ld a,(p_half)
            or a
            jr z,.both
            ld a,3
            out ($37),a
            call read_stop
            ld hl,(p_x)
            ld (h_x),hl
            ld a,(p_slot)
            ld (h_slot),a
            ld a,2
            ld (p_half),a
            or a
            ret
.second:    xor a
            ld (p_half),a
            ld a,(p_slot)
            ld c,a
            and 12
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
.both:      ld a,h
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
            xor a
            ld (p_half),a
            call forget             ; (rare: all of it anew)
            call read_stop
            ld hl,errors
            inc (hl)
            scf
            ret

; One piece ahead of time, if any is wanted, or a block of what is solid: asked for here and fetched by fetch, with work done in between.
; We look the way the view is moving: somebody who falls six rows a picture would otherwise reach the end of what is there
prefetch:   ld a,(atkt)             ; in the middle of a stroke, or if this picture is to end with a blip, the card can wait, five pictures at most, unless we fall
            ld hl,blp
            or (hl)
            jr z,.ask
            ld a,(camdy)
            add a,4
            cp 9
            jr nc,.ask
            ld hl,defer
            ld a,(hl)
            cp 5
            jr nc,.ask
            inc (hl)
            ret
.ask:       xor a
            ld (defer),a
            ld a,13
            call tickpoll
            ld a,(p_half)           ; the other half of the last one?
            cp 2
            jr nz,.new
            ld hl,(h_x)             ; (a block of solid ground may have come in between)
            ld (p_x),hl
            ld a,(h_slot)
            ld (p_slot),a
            ld hl,(p_num)
            call piece_ask.again
            ld a,1
            jp .set
.new:
            ld a,(camdx)
            ld de,16*256+24
            ld bc,(VROWS+15)*256+151
            or a
            jr z,.dx
            ld e,0
            ld c,191
            jp p,.dx
            ld e,64
            ld c,127
.dx:        ld a,(camdy)
            or a
            jr z,.dy
            ld d,0
            ld b,VROWS+39
            jp p,.dy
            ld d,40
            ld b,VROWS-1
.dy:        ld hl,k_pre
            ld (sk_key),hl
            call seek
            jr nc,.solid
            ld a,(camdy)            ; by halves, so that no picture has too much to do; but somebody who falls needs them sooner
            add a,2
            cp 5
            ld a,0
            rla
            ld (p_half),a
            call piece_ask
            ld a,1
            jr .set
.solid:
            ld a,9
            call tickv
            ld hl,k_pres
            ld (sk_key),hl
            ld de,24*256+72
            ld bc,(VROWS+44)*256+200
            call seek_solid
            jp nc,living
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
complete:   ld hl,k_com
            ld (sk_key),hl
            ld de,0
            ld bc,(VROWS-1)*256+127
            call seek
            jr nc,.solid
            ld hl,misses
            inc (hl)
            xor a
            ld (p_half),a
            call piece_ask
            call piece_get
            jr complete
complete.solid:
            ld a,(rwv)              ; (on the way back to a coffin nobody stands on anything)
            or a
            ret nz
complete_solid:
            ld a,8
            call tickpoll
            ld hl,k_coms
            ld (sk_key),hl
            ld de,16*256+32
            ld bc,(VROWS+24)*256+160
            call seek_solid
            ret nc
            call solid_ask
            call solid_get
            jr complete_solid

; ================================================================ what moves in the walls
; Nothing is wanted, and the last picture had time to spare: a piece in view that has other versions (0 none, else which) gets its next one, by halves.
; All in view have had theirs: the next of four
living:     ld a,(nfields)
            cp 3
            ret nc
            ld a,(slack)
            cp LIVESLACK
            ccf
            ret nc
            ld hl,(camx)
            call d64
            ld (lv_x0),a
            ld hl,(camx)
            ld de,127
            add hl,de
            call d64
            ld (lv_x1),a
            ld hl,(camy)
            call d32
            ld (lv_y0),a
            ld hl,(camy)
            ld de,VROWS-1
            add hl,de
            call d32
            ld (lv_y1),a
            ld bc,(lv_c)            ; C = x, B = y: from where we were
            ld a,10
.l:         push af
            inc c
            ld hl,lv_x0
            ld a,c
            cp (hl)
            jr c,.x0
            ld a,(lv_x1)
            cp c
            jr nc,.xok
            inc b
.x0:        ld a,(lv_x0)
            ld c,a
.xok:       ld a,(lv_y1)
            cp b
            jr c,.wrap
            ld a,(lv_y0)
            ld d,a
            ld a,b
            cp d
            jr nc,.yok
.wrap:      ld a,(lv_y0)
            ld b,a
            ld a,(lv_x0)
            ld c,a
            ld a,(lv_ph)
            inc a
            and 3
            ld (lv_ph),a
.yok:       ld hl,z_y0              ; 16 x 12 pieces a wing
            ld a,b
            sub (hl)
            cp 12
            jr nc,.other_wing
            add a,a
            add a,a
            add a,a
            add a,a
            ld e,a
            ld hl,z_x0
            ld a,c
            sub (hl)
            cp 16
            jr nc,.other_wing
            add a,e
            ld e,a
            ld d,0
            ld hl,z_living
            add hl,de
            ld a,(hl)
            or a
            jr nz,.this
.other_wing:
            pop af
            dec a
            jr nz,.l
            ld (lv_c),bc
            or a
            ret                     ; (A = 0)
.this:      ld l,a
            pop af
            ld (lv_c),bc
            ld (p_x),bc
            ld a,(lv_ph)
            or a
            jr nz,.other
            ld h,b                  ; as it was painted: 64 a row
            ld l,0
            srl h
            rr l
            srl h
            rr l
            ld a,l
            or c
            ld l,a
            ld de,(sh_piece)
            add hl,de
            jr .go
.other:     ld h,0                  ; three each
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld e,a
            add hl,de
            ld de,(sh_live)
            add hl,de
.go:        ld a,b
            and 3
            add a,a
            add a,a
            ld e,a
            ld a,c
            and 3
            or e
            ld (p_slot),a
            ld a,1
            ld (p_live),a
            ld (p_half),a
            call piece_ask.number
            ld a,1
            ld (asked),a
            ret
lv_c:       dw 0
lv_ph:      db 0
lv_x0:      db 0
lv_x1:      db 0
lv_y0:      db 0
lv_y1:      db 0
sh_live:    dw 0                    ; the first other version less 4

; ================================================================ canvas -> BUF
copyview:   exx                     ; its ticks are even, but further apart
            ld de,(stepc)
            exx
            ld a,7
            out ($37),a
            call viewx
            and 63
            ld (cv_s),a
            ld hl,hintup            ; a hint will stand there: from below it
            ld e,(hl)
            ld (hl),0
            ld a,VROWS
            sub e
            ld (cv_n),a
            ld a,(camy)
            add a,e
            and 127
            ld b,a
            ld a,(cv_n)
            ld c,a
            ld a,128
            sub b                   ; rows before the ring goes round
            cp c
            jr c,.two
            ld a,c
.two:       ld c,a
            ld a,e                  ; (0 or 7 rows)
            rrca
            rrca
            rrca
            ld e,a
            ld d,HIGH(BUF)
            push bc
            call .some
            pop bc
            ld a,(cv_n)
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
.rowa:
            db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            jp po,.out
            ld a,l
            add a,32
            ld l,a
            jp nc,.rowa
            inc h
            call tickeven
            jp .rowa
.out:       ret
; the row goes round its own end: some bytes, 64 back, the rest
.wrap:      sub 33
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
            ld a,l
            add a,96
            ld l,a
            jp nc,.rowb
            inc h
            call tickeven
            jp .rowb

; a sync is over in a moment: whatever takes long must look for it now and then.  Keeps all but A
tickpoll:   push bc                 ; (A = the time, as for tickv)
            push af
            call pollfs
            pop af
            pop bc
            jp tickv
; the same where the step itself has been set for the loop
tickeven:   jp .loud                ; (.quiet while there is no sound: snd sees to that)
.quiet:     ld a,(cv_t)
            xor 1
            ld (cv_t),a
            ret nz
            push bc
            call pollfs
            pop bc
            ret
.loud:      push bc
            call pollfs
            pop bc
            jp tickcode

p_half:     db 0
p_live:     db 0
h_x:        dw 0
h_slot:     db 0
p_num:      dw 0
tagx:       ds 16
tagy:       ds 16
sblx:       ds 8
sbly:       ds 8
sblok:      ds 8
tagok:      ds 16
sk_x:       dw 0
sk_x1:      dw 0
sk_y:       dw 0
sk_y1:      dw 0
sk_y0:      db 0
p_x:        dw 0                    ; and y
p_slot:     db 0
asked:      db 0
cv_s:       db 0
cv_n:       db 0
cv_t:       db 0
defer:      db 0
misses:     db 0
