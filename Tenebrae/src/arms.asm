; =====================================================================
;  What she fights with, what she learns, and what is written over the picture.  In the engine's 8K: the game's own 10K is nearly full.
;  A weapon is 1.75K at BLADES, for this castle's colours: six pictures (back, out, after; right, left): dw the drawing, db dots, rows from her feet; then AR_...
; =====================================================================
AR_T        equ BLADES+24           ; how many pictures a stroke takes
AR_P1       equ BLADES+25           ; drawn back while that many are left; out while
AR_P2       equ BLADES+26
AR_HI       equ BLADES+27           ; it cuts while fewer than this are left, and no fewer than
AR_LO       equ BLADES+28
AR_X        equ BLADES+29           ; where its middle is: dots ahead, rows from her feet
AR_Y        equ BLADES+30
AR_BOX      equ BLADES+31           ; so near does it cut: rows, dots
AR_HARD     equ BLADES+33
AR_SOUND    equ BLADES+34
PSIZE       equ 6

; The weapon (arm).  By way of BUF.  C = the card failed.  Nothing may be on its way (drop)
load_arm:   ld a,(warm)
            ld l,a
            add a,a
            add a,l
            ld hl,arm
            add a,(hl)
            add a,LOW(BLADEU)
            ld l,a
            ld h,HIGH(BLADEU)
            xor a
            ld de,BUF
            ld b,1
            call r_load
            ret c
            ld hl,BUF
            ld de,BLADES
            ld bc,1792
            ldir
            ld hl,A_FSHAPE
            ld de,fshape
            ld bc,54
            ldir
            or a
            ret

; A stroke begins?  Up and strike, or W: the next weapon she has
fire:       ld hl,atkt
            call count
            ld a,(hl)
            or a
            ret nz
            ld a,(pressed)
            bit 6,a
            jr nz,.next
            and 16
            ret z
            ld a,(hmode)            ; not from a chain, not as a moth
            cp 2
            ret nc
            ld a,(held)
            rrca
            jr nc,.go
            ld a,(arms)
            dec a
            jr nz,.next
.go:        ld a,9
            ld (swung),a
            ld a,(AR_T)
            ld (hl),a
            xor a
            ld (cutl),a
            ld a,(AR_SOUND)
            jp sfx
.next:      ld a,(hound)            ; (jaws are jaws)
            or a
            ret nz
            ld a,(arms)
            dec a
            ret z
            ld a,(arm)
.n:         inc a
            cp 3
            jr c,.k
            xor a
.k:         ld c,a
            ld b,a
            inc b
            ld a,(arms)
.b:         rrca
            djnz .b
            ld a,c
            jr nc,.n
            ld (arm),a
            ld a,3
            ld (goto),a
            ret

; Where the blade is: -> HL, DE its middle, BC how near it cuts.  C = it is cutting now
blade:      ld a,(AR_HI)
            ld c,a
            ld a,(atkt)
            cp c
            ret nc
            ld c,a
            ld a,(AR_LO)
            dec a
            cp c
            ret nc
            ld a,(AR_X)
            ld c,a
            ld a,(hface)
            or a
            ld a,c
            jr z,.r
            neg
.r:         call sext
            ld hl,(hx)
            add hl,de
            push hl
            ld a,(hcurl)
            add a,a
            add a,a
            ld c,a
            ld a,(AR_Y)
            add a,c
            call sext
            ld hl,(hy)
            add hl,de
            ex de,hl
            pop hl
            ld bc,(AR_BOX)
            scf
            ret
; Does it cut (bx), (by)?  C = yes
cut:        call blade
            ret nc
            jp bnear
sext:       ld e,a
            rla
            sbc a,a
            ld d,a
            ret
; -> A = how hard she strikes
strength:   ld hl,level
            ld a,(AR_HARD)
            add a,(hl)
            ld hl,whet
            add a,(hl)
            ret

; She learns A more
learn:      ld e,a
            ld d,0
            ld hl,(learnt)
            add hl,de
            ld (learnt),hl
            ld de,(need)
            or a
            sbc hl,de
            ret c
            ld a,(level)
            cp 8
            ret nc
            inc a
            ld (level),a
            ld b,a                  ; the next one: 10, 30, 60, 100, then half as much again each time: 175, 265, 370, 490
            ld hl,(need)
            ld de,10
            cp 4
            jr c,.m
            ld e,15
.m:         add hl,de
            djnz .m
            add hl,de
            ld (need),hl
            ld a,(lifemax)
            ld (hlife),a
            ld a,F_LEVEL
            call sfx
            call panel_make
            ld hl,pan_level
            ld de,panwant+18
            ld bc,14
            ldir
            ld a,(level)
            inc a
            ld (panwant+31),a
            ld a,60
            ld (noticet),a
            ret

; The number C rises from (bx), (by)
pop_num:    ld hl,pop1
            ld a,(hl)
            or a
            jr z,.this
            ld hl,pop2
.this:      ld (hl),12
            inc hl
            ld de,(bx)
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld de,(by)
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),c
            ret
pop_draw:   ld hl,pop1
            call .one
            ld hl,pop2
.one:       ld a,(hl)
            or a
            ret z
            dec (hl)
            ld b,a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            ld hl,(camx)
            ex de,hl
            or a
            sbc hl,de
            ex de,hl                ; DE = across
            pop hl
            ld a,d
            or a
            ret nz
            ld a,e
            cp 116
            ret nc
            rrca
            rrca
            and 31
            ld c,a                  ; C = its cell
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            push af
            ld hl,-20
            add hl,de
            ld e,b                  ; up it goes
            ld d,0
            add hl,de
            ld de,(camy)
            or a
            sbc hl,de
            ld a,h
            or a
            jr nz,.out
            ld a,l
            cp VROWS-5
            jr nc,.out
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld b,HIGH(BUF)
            add hl,bc
            ex de,hl
            pop af
            ld b,-1
.ten:       inc b
            sub 10
            jr nc,.ten
            add a,10
            ld c,a
            ld a,b
            or a
            push bc
            call nz,glyph           ; (leaves DE a cell further on)
            pop bc
            ld a,c
            jp glyph
.out:       pop af
            ret

; The hound's pictures, from BUF to the upper bank (we run below $8000, the stack is there as well: both stay)
h_keep:     ld hl,BUF
            ld de,$B800
            ld bc,14*HPOSEN
            ld a,7
            out ($37),a
            ldir
            ld a,3
            out ($37),a
            ret
; Picture A of them (x 2, + 1 to the left), ready at POSE, if it is another than last time.  A seventh cell to the right, and two dots further along where she stands on an odd pair
h_fetch:    add a,a
            ld c,a
            ld a,(camx)
            ld hl,hx+0
            xor (hl)
            rrca
            and 1
            or c
            or $80                  ; (none of her own)
            ld hl,posewas
            cp (hl)
            ret z
            ld (hl),a
            and $7E
            ld e,a
            ld d,0
            ld hl,HPTAB
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,12
            call tickpoll
            ld de,POSE+5
            ld a,7
            out ($37),a
            ld a,11
.row:       db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            ex de,hl
            ld (hl),$FF
            inc hl
            ld (hl),0
            inc hl
            ex de,hl
            dec a
            jr nz,.row
            ld a,3
            out ($37),a
            ld a,12
            call tickpoll
            ld a,(posewas)
            rrca
            ret nc
            ld hl,POSE+5
            ld c,11
.sh:        ld a,c
            cp 6
            ld a,12
            call z,tickpoll
            ld b,7
            xor a
            ex af,af'
            ld a,$0F
.c:         rrd                     ; half a cell to the right: what is seen through, and what is seen
            inc hl
            ex af,af'
            rrd
            inc hl
            ex af,af'
            djnz .c
            dec c
            jr nz,.sh
            ld a,12
            jp tickpoll

; Her weapon, where the stroke has got to
draw_arm:   ld a,(atkt)
            or a
            ret z
            ld hl,AR_P1
            cp (hl)
            ld c,0
            jr nc,.b
            inc hl
            ld c,2
            cp (hl)
            jr nc,.b
            ld c,4
.b:         ld a,(hface)
            or c
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,BLADES
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push de
            pop ix
            ld a,(hl)
            inc hl
            push hl
            call sext
            ld hl,(hx)
            add hl,de
            ld b,h
            ld c,l
            pop hl
            ld a,(hcurl)
            add a,a
            add a,a
            add a,(hl)
            dec a
            call sext
            ld hl,(hy)
            add hl,de
            ex de,hl
            jp draw_ix

; LIFE, her level, how much wax, what she fights with
panel_make: ld a,1
            ld (pandirt),a
            ld hl,pan_play
            call panel_text
            ld a,(hlife)
            ld c,a
            ld a,(lifemax)
            ld b,a
            ld hl,panwant+5
.h:         ld a,c
            or a
            ld a,G_COLD
            jr z,.p
            dec c
            ld a,G_HOT
.p:         ld (hl),a
            inc hl
            djnz .h
            ld a,(level)
            inc a
            ld (panwant+20),a
            ld hl,(wax)
            ld de,panwant+23
            ld bc,-100
            call .digit
            ld bc,-10
            call .digit
            ld a,l
            ld (de),a
            ld a,(arm)
            ld l,a
            add a,a
            add a,a
            add a,l
            ld l,a
            ld h,0
            ld de,ARMNAMES
            add hl,de
            ld de,panwant+27
            ld bc,5
            ldir
            ret
.digit:     ld a,-1
.d:         inc a
            add hl,bc
            jr c,.d
            or a
            sbc hl,bc
            ld (de),a
            inc de
            ret

; ---------------------------------------------------------------- flames: a few of them looked at each picture; one in view gets another shape, on both canvases.
; db its cell across; dw its first row.  A shape: six rows of three bytes, two for the one canvas and one for the other, two dots further along
fshape:     ds 54
flames:     ld a,(z_x0)             ; they know their place in a wing only: none while the view lies across the edge of one
            rrca
            rrca
            ld b,a
            ld a,(camx+1)
            sub b
            cp 4
            ret nc
            cp 3
            jr c,.whole
            ld a,(camx)
            cp 129
            ret nc
.whole:     ld a,(fl_at)
            cp FLAMES0              ; (both castles have as many, or it is FLAMES1)
            jr c,.in
            xor a
            ld hl,fl_n
            inc (hl)
.in:        ld (fl_at),a
            ld c,a
            add a,a
            add a,c
            ld e,a
            ld d,0
            ld ix,z_flames
            add ix,de
            ld hl,(camx)            ; the first cell in view
            srl h
            rr l
            srl h
            rr l
            ld c,l
            ld b,8
.l:         ld a,(ix+0)
            sub c
            cp 31
            jr nc,.n
            push bc
            call .one
            pop bc
.n:         inc ix
            inc ix
            inc ix
            ld hl,fl_at
            inc (hl)
            ld a,(hl)
            cp FLAMES0
            ret nc
            djnz .l
            ld a,6
            jp tickpoll
.one:       ld l,(ix+1)
            ld h,(ix+2)
            ld de,(camy)
            or a
            sbc hl,de
            ld a,h
            or a
            ret nz
            ld a,l                  ; (only if all of it is in view: elsewhere another piece may lie in its place)
            cp VROWS-5
            ret nc
            ld a,(fl_n)
            ld hl,fl_at
            add a,(hl)
.mod:       sub 3
            jr nc,.mod
            add a,3
            add a,a                 ; x 18
            ld e,a
            add a,a
            add a,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,fshape            ; (not A_FSHAPE itself: the canvases are switched in there)
            add hl,de
            ex de,hl                ; DE = the shape
            ld a,(ix+1)
            and 127
            ld h,a
            ld l,0
            srl h
            rr l
            srl h
            rr l
            ld a,(ix+0)
            and 63
            or l
            ld l,a
            ld a,h
            or HIGH(CANV)
            ld h,a
            ld a,7
            out ($37),a
            ld bc,63
            ld a,6
.row:       push af
            ld a,(de)
            inc de
            ld (hl),a
            inc hl
            ld a,(de)
            inc de
            ld (hl),a
            dec hl
            set 5,h
            ld a,(de)
            inc de
            ld (hl),a
            res 5,h
            inc bc
            add hl,bc
            dec bc
            pop af
            dec a
            jr nz,.row
            ld a,3
            out ($37),a
            ret
