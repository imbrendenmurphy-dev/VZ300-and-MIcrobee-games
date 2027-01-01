; =====================================================================
;  What is seen when something is heard: dots thrown about in the picture after the ball is in it, live, at the place on the table where it happened.
;  Assembled by itself at $CC00 (the films' sound goes there, so it is loaded again after one), its dots (tools/fxdots.py) behind it and at $E400, its variables after those.
;  From $E800 on is the list of the file's pieces (EXTS): not to be touched.
;  sfx calls fx_sfx with every sound: the table (kinds) says what that sound looks like, so none goes without.
;  A kind: how many pictures it lasts, then where each one's dots are: how many, then for each: across, (down + 32) x 4 + which of two colours.
; =====================================================================
            include "../build/r_main.inc"
FXD         equ $E400
V           equ $E7C0
NSLOT       equ 4
slots       equ V                   ; each: kind (0 free), age, x, y
fxp         equ V+32                ; what pulls the ball in this picture (0 nothing): its entry in the table's list
fxwind      equ V+34                ; specks over everything: 1 to the right, 2 to the left, 3 up, 4 down
shake       equ V+35
nslot_      equ V+36
c0          equ V+37                ; the two colours, four times in a byte
c1          equ V+38
bx          equ V+39                ; where the ball is in the picture
by          equ V+40
sx          equ V+41
sy          equ V+43
ex_         equ V+45
ey_         equ V+47
placeq      equ V+51
fxsp        equ V+52
fsl         equ V+54                ; the sync was on when we began
sv          equ V+56                ; where the ball is
act         equ V+50                ; pictures until all that was begun is surely over
            org FX
            jp fx_init
            jp fx_draw
            jp fx_sfx
            jp autopilot
            jp fx_place

fx_init:    ld hl,V
            ld b,64
.l:         ld (hl),0
            inc hl
            djnz .l
            ld hl,$0055             ; yellow and green; in the snow orange and magenta
            ld a,(T_LATCH)
            and $10
            jr z,.c
            ld hl,$AAFF
.c:         ld (c0),hl
            or a
            ret

; E = a sound.  Keeps DE
fx_sfx:     ld hl,kinds-1
            add hl,de
            ld a,(hl)
            or a
            ret z
            cp 7                    ; (in the snow that sound is the wind)
            jr nz,.k
            ld a,(T_LATCH)
            and $10
            ret nz
            ld a,14
            ld (shake),a
            ld a,7
.k:         cp 20
            jr c,.n
            ld a,5                  ; the table is pushed, or shoved
            jr z,.sh
            ld a,14
.sh:        ld (shake),a
            ret
.n:         push de
            ld c,a
            call new
            ld a,c
            cp 4                    ; a bumper: round its middle, not the ball's
            jr nz,.ball
            ex de,hl
            ld hl,(objp)
            dec hl
            dec hl
            ld b,(hl)
            dec hl
            ld a,(hl)
            call .q
            ld a,b
            call .q
            pop de
            ret
.ball:      pop de
            ret
.q:         ld l,a                  ; quarters of a unit -> 256ths
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ex de,hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ex de,hl
            ret
; a slot for kind C -> HL where its x goes
new:        ld a,12
            ld (act),a
            ld a,(nslot_)
            inc a
            and NSLOT-1
            ld (nslot_),a
            add a,a
            ld l,a
            add a,a
            add a,l                 ; x 6
            add a,LOW(V)
            ld l,a
            ld h,HIGH(V)
            ld (hl),c
            inc hl
            ld (hl),0
            inc hl
            ret

; the place itself has made a sound: somewhere near by something is seen.  Keeps DE
fx_place:   ld a,1                  ; (there is no time here: the sync may be about to come)
            ld (placeq),a
            ret
place_:     xor a
            ld (placeq),a
            call chk
            push de
            ld a,(want)
            add a,10
            ld c,a
            call new
            push hl
            ld hl,(camx)
            ld de,3*256
            call .near
            ld hl,(camy)
            ld de,1*256
            call .near
            pop hl
            pop de
            ret
.near:      ld a,r                  ; HL -3 to 3, or -3 to 5
            and 31
            ld b,a
            or a
            sbc hl,de
            ex de,hl
            ld hl,0
            ld a,b
            ld h,a
            srl h
            rr l
            srl h
            rr l
            add hl,de
            ex de,hl
            pop bc                  ; (the way back)
            pop hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            push hl
            push bc
            ret

; ---------------------------------------------------------------- once a picture, over the ball: while it waits to be shown, which would be lost time otherwise.
; The field sync ends it there and then (chk), whatever is still to be drawn, so nothing here ever makes a picture late.  NZ = the sync has just begun
fx_draw:    ld a,(filmn)
            or a
            jr nz,.no
            ld a,(zoom)
            or a
            jr nz,.no
            ld a,(CAMR+16)
            inc a
            ret z
            ld hl,(fxwind)          ; nothing at all going on?  (H = shake)
            ld a,(fxp+1)
            or h
            or l
            ld b,a
            assert shake == fxwind+1
            ld hl,act
            ld a,(hl)
            or a
            jr z,.none
            dec (hl)
.none:      or b
            ld b,a
            ld a,(state)
            and 4
            or b
            ld hl,placeq
            or (hl)
            ret z
            ld (fxsp),sp
            ld a,(fslast)           ; in the sync already when last looked at (not: now): too late for this one, and the next is a whole field away
            cpl
            ld (fsl),a
            ld hl,(px)
            ld (sv),hl
            ld hl,(py)
            ld (sv+2),hl
            ld hl,(dotx)
            ld a,(doty)
            ld h,a
            ld (bx),hl
            call fx_all
            call .back
.no:        xor a
            ret
.back:      ld hl,(sv)
            ld (px),hl
            ld hl,(sv+2)
            ld (py),hl
            ld hl,(bx)
            ld a,l
            ld (dotx),a
            ld a,h
            ld (doty),a
            ret
; every 500 T or so.  Uses A
chk:        ld a,(LATCH)
            add a,a
            ret c
            ld a,(fsl)
            or a
            ret nz
            ld sp,(fxsp)
            call fx_draw.back
            jp pollfs               ; NZ
fx_all:     call rattle
            ld a,(placeq)
            or a
            call nz,place_
            call pulled
            ld a,(state)            ; held: it whirls
            cp 4
            jr c,.slots
            ld hl,(bx)
            ld (dotx),hl            ; (the y goes with it: below)
            ld a,h
            ld (doty),a
            ld c,9
            call turning
.slots:     ld hl,slots
            ld b,NSLOT
            ld de,6
.s:         ld a,(hl)
            or a
            jr z,.e
            push bc
            push hl
            call one
            pop hl
            pop bc
            ld de,6
.e:         add hl,de
            djnz .s
            jp specks
; the slot at HL: a picture older
one:        ld c,a
            call chk
            inc hl
            ld a,(hl)
            inc (hl)
            push af
            push hl
            call lists              ; -> HL its list
            pop de
            pop af
            cp (hl)                 ; that was all of it
            jr c,.on
            dec de
            xor a
            ld (de),a
            ret
.on:        push af
            push hl
            ex de,hl
            inc hl
            ld a,c
            cp 4
            jr z,.there
            cp 10
            jr nc,.there
            pop de                  ; where the ball was in the picture when it began: no sums
            pop af
            or a
            jr nz,.old
            ld bc,(bx)
            ld (hl),c
            inc hl
            ld (hl),b
            dec hl
.old:       push af
            ld a,(hl)
            ld (dotx),a
            inc hl
            ld a,(hl)
            ld (doty),a
            pop af
            ex de,hl
            jr frame_
.there:     ld de,px                ; a bumper's ring, and what the place does: on the table
            ldi
            ldi
            ld de,py
            ldi
            ldi
            call proj
            pop hl
            pop bc
            ret nc
            ld a,b
; picture A of the list HL, round (dotx), (doty)
frame_:     inc hl
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld b,(hl)
            inc hl
            ld a,(dotx)
            ld d,a
            ld a,(doty)
            sub 32
            ld e,a
; B dots from HL, D = across, E = down - 32
dots:       push hl
            ld a,(c0)
            ld ixl,a
            ld a,(c1)
            ld ixh,a
            pop hl
            ld a,b
            or a
            ret z
.d:         ld iyh,a
            call chk
            ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld a,(hl)
            inc hl
            add a,d
            jp m,.n
            ld c,a
            ld a,(hl)
            push hl
            ld l,a
            rrca
            rrca
            and 63
            add a,e
            call dot
            pop hl
.n:         inc hl
            ld a,iyh
            dec a
            jp nz,.d
            ret
; one: A = down, C = across, L's lowest bit which colour; two dots wide and two high.  Uses A, B, C, HL
dot:        cp ROWS-1
            ret nc
            ld b,ixl
            bit 0,l
            jr z,.c
            ld b,ixh
.c:         ld iyl,b
            rrca
            rrca
            rrca
            ld l,a
            and 7
            add a,HIGH(BUF)
            ld h,a
            ld a,c
            rrca
            rrca
            xor l
            and 31
            xor l
            ld l,a
            ld a,c
            and 3
            add a,LOW(mtab)
            ld c,a
            ld b,HIGH(mtab)
            ld a,(bc)
            ld c,a                  ; 11 what stays
            ld b,iyl
            ld a,(hl)
            xor b
            and c
            xor b
            ld (hl),a
            ld a,l
            add a,32
            ld l,a
            jr nc,.h
            inc h
.h:         ld a,(hl)
            xor b
            and c
            xor b
            ld (hl),a
            ret
; main's project, for what lies on the floor, looking out for the sync
proj:       ld hl,(px)
            ld de,(CAMR)
            or a
            sbc hl,de
            ld (qx),hl
            ld hl,(py)
            ld de,(CAMR+2)
            or a
            sbc hl,de
            ld (qy),hl
            ld ix,CAMR+8
            call .dotp
            ld de,(CAMR+4)
            add hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld l,h
            ld h,HIGH(PERS)
            ld a,(hl)
            ld (pers),a
            ld ix,CAMR+11
            call .dotp
            call .dots
            ret nc
            add a,64
            ld (dotx),a
            ld ix,CAMR+13
            call .dotp
            ld de,(CAMR+6)
            add hl,de
            call .dots
            ret nc
            ld b,a
            ld a,27
            sub b
            ld (doty),a
            scf
            ret
.dotp:      call chk
            ld a,(ix+0)
            ld hl,(qx)
            call mul
            call chk
            push hl
            ld a,(ix+1)
            ld hl,(qy)
            call mul
            pop de
            add hl,de
            jp chk
.dots:      ld a,(pers)
            call mulu
            call chk
            ld a,h
            add a,3
            cp 6
            ret nc
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            scf
            ret
; C = a kind -> HL its list
lists:      ld b,0
            ld hl,FXD-2
            add hl,bc
            add hl,bc
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ret
; kind C, which goes round and round, round (dotx), (doty)
turning:    call lists
            ld a,(tick)
            and 7
            jp frame_

; the table shakes: the camera does
rattle:     ld hl,shake
            ld a,(hl)
            or a
            ret z
            dec (hl)
            rra
            ld hl,150
            jr c,.r
            ld hl,-150
.r:         ld de,(cvx)
            add hl,de
            ld (cvx),hl
            ret

; something pulls: dots run from the ball to it, a ring closes round it, and it hums
pulled:     ld hl,(fxp)
            ld a,h
            or a
            ret z
            inc hl
            ld de,px
            ldi
            ldi
            ld de,py
            ldi
            ldi
            ld hl,0
            ld (fxp),hl
            call proj
            ret nc
            ld c,8
            call turning
            call chk
            ld a,(layers+13)
            or a
            ld a,F_HUM
            call z,sfx
            call chk
            ld a,(bx)               ; an eighth of the way a step, in 256ths
            ld b,a
            ld a,(dotx)
            call .step
            ld (sx),hl
            call .from
            ld (ex_),hl
            ld a,(by)
            ld b,a
            ld a,(doty)
            call .step
            ld (sy),hl
            call chk
            call .from
            ld (ey_),hl
            ld a,(c0)
            ld ixl,a
            ld a,(c1)
            ld ixh,a
            ld b,7
.d:         call t2
            call chk
            ld hl,(ex_)
            ld c,h
            ld de,(sx)
            add hl,de
            ld (ex_),hl
            ld hl,(ey_)
            ld a,h
            ld de,(sy)
            add hl,de
            ld (ey_),hl
            push bc
            ld l,b
            bit 7,c
            call z,dot
            pop bc
            djnz .d
            ret
.step:      sub b
            ld h,a
            ld l,0
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            ret
.from:      push hl                 ; a quarter of a step further each picture
            ld d,h
            ld e,l
            sra d
            rr e
            sra d
            rr e
            ld a,(tick)
            and 3
            ld h,b
            ld l,0
            jr z,.f
.a:         add hl,de
            dec a
            jr nz,.a
.f:         pop de                  ; (begins clear of the ball)
            add hl,de
            ret

; wind, dust, or things that weigh nothing: specks across the whole picture
specks:     ld a,(fxwind)
            or a
            ret z
            cp 3
            jr nc,.slow
            rra                     ; the wind: eight long ones, a byte each, half of them slower.  C = to the right
            ld a,(tick)
            jr c,.r
            neg
.r:         ld d,a                  ; 8 dots a picture
            add a,a
            ld e,a                  ; ... or 4
            call t3
            ld hl,places_
            ld b,8
.w:         ld a,(hl)               ; across
            inc hl
            rrca
            rrca
            bit 0,b
            jr z,.fast
            add a,d
            jr .x
.fast:      add a,e
.x:         and 31
            ld c,a
            ld a,(hl)               ; down
            inc hl
            push hl
            rrca
            rrca
            rrca
            ld l,a
            and 7
            add a,HIGH(BUF)
            ld h,a
            ld a,l
            and $E0
            or c
            ld l,a
            ld a,(c0)
            bit 1,b
            jr z,.c
            ld a,(c1)
.c:         ld (hl),a
            ld a,l
            add a,32
            ld l,a
            jr nc,.h
            inc h
.h:         ld a,(c0)
            bit 1,b
            jr z,.c2
            ld a,(c1)
.c2:        ld (hl),a
            pop hl
            call t1
            call chk
            djnz .w
            ret
.slow:      ld c,a
            ld a,(c0)
            ld ixl,a
            ld a,(c1)
            ld ixh,a
            ld a,(tick)
            ld d,a
            bit 0,c                 ; 3: up
            jr z,.dn
            neg
            ld d,a
            jr .go
.dn:        add a,a
            ld d,a
.go:        ld hl,places_
            ld b,6
.s:         call t2
            call chk
            ld c,(hl)
            inc hl
            ld a,(hl)
            inc hl
            push hl
            push bc
            add a,d
            bit 0,b
            jr z,.v
            add a,d
.v:         and 63
            ld l,b
            call dot
            pop bc
            pop hl
            djnz .s
            ret
places_:    db 5,5, 83,12, 40,19, 110,26, 64,33, 20,40, 92,46, 50,52
            IF LOW($)>252
            ds 256-LOW($)
            ENDIF
mtab:       db $0F,$C3,$F0,$FC

; what each sound looks like (effects.py's ID): launch flip wall sling target bump lost saved nudge rail opens big bonus pull lock blow down ready over tally last hum shove warn tilt ride
kinds:      db 0,0,1,2,3,4,0,6,20,0,0,5,6,0,6,7,0,0,0,0,0,0,21,0,21,0,0,0,0

; a middling player, for the demonstration
autopilot:  ld e,0
            ld a,(state)
            or a
            jr nz,.play
            ld a,(botw)
            ld b,a
            ld a,(pull)
            cp b
            jr nc,.set
            set 2,e
            jr .set
.play:      ld a,r
            and 15
            add a,28
            ld (botw),a
            ld hl,(px)
            ld de,FXP
            or a
            sbc hl,de
            ex de,hl
            ld hl,botl
            call .side
            ld hl,MIRX-FXP
            ld de,(px)
            or a
            sbc hl,de
            ex de,hl
            ld hl,botr
            call .side
            ld e,0
            ld a,(botl)
            cp 4
            jr c,.r
            set 0,e
.r:         ld a,(botr)
            cp 4
            jr c,.set
            set 1,e
.set:       jp set_held
.side:      ld a,(hl)               ; DE = how far along the flipper.  8 to 4: held, 3 to 1: down again
            or a
            jr z,.look
            dec (hl)
            ret
.look:      ld a,(state)
            dec a
            ret nz
            ld a,(vy+1)
            rlca
            ret nc
            push hl
            ld a,(py+1)
            sub HIGH(FYP)
            pop hl
            inc a
            ld c,a
            ld a,(vy+1)             ; a slow ball is let nearer
            neg
            rrca
            rrca
            rrca
            rrca
            and 15
            inc a
            cp 4
            jr c,.lead
            ld a,3
.lead:      ld b,a
            ld a,c
            cp b
            ret nc
            ld a,d
            cp 3
            ret nc
            ld a,d
            or a
            ret z
            ld a,r
            and 3
            ret z                   ; late, now and then
            ld (hl),8
            ret
