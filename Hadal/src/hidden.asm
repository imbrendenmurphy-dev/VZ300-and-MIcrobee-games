; What only a game needs, at GAMEP: a film with recorded sound has its ring there, so it is fetched off the card again when a game goes on (gamepart)
; nothing of theirs is left, nor of what flies
nobody:     ld hl,shots
            ld de,shots+1
            ld bc,varsend-shots-1
            ld (hl),0
            ldir
            xor a
            ld (rayhp),a
            ret
; ================================================================ what is hidden.  B = y, E = what
hid_new:    ld hl,hid
            ld (hl),e
            inc hl
            ld (hl),63
            inc hl
            ld (hl),b
            ld a,e
            cp 7
            ret c
            ld a,F_CHIME
            jp z,sfx
            ld a,F_SONG
            jp sfx
hid_move:   ld hl,hid
            ld a,(hl)
            or a
            ret z
            inc hl
            dec (hl)
            jp p,.on
            xor a
            ld (hid),a
            ret
.on:        ld a,(hl)
            call lamp_ring
            cp 58
            ret nc
            add a,a
            ld (ex_),a
            inc hl
            ld a,(hl)
            ld (ey_),a
            ld a,(ping)             ; the sonar finds it wherever it is; a shot has to meet it
            or a
            jr nz,.found
            ld a,(hid)              ; (their road opens to the sonar alone)
            cp 8
            ret z
            ld hl,11*256+12
            ld (wb),hl
            ld hl,wb
            call shot_in
            ret nc
.found:     ld a,F_FOUND
            call sfx
            ld de,$0100
            call points
            ld hl,hid
            ld a,(hl)
            ld (hl),0
            cp 8
            jr z,.road
            ld de,pod
            ld (de),a
            inc de
            inc hl
            ld a,(hl)
            ld (de),a
            inc de
            inc hl
            ld a,(hl)
            ld (de),a
            ld (pody),a
            inc de
            xor a
            ld (de),a
            dec a
            ld (podcss),a
            ret
.road:      call nobody
            ld a,1
            ld (whale),a
            ld a,(mile)
            add a,a
            ld e,a
            ld d,0
            ld hl,ROADS
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (jump),de
            xor a
            ld (pod),a
            jp dazed                ; (voice.asm: there was no more room here)
; a glint, now and then; but a lost lantern glows as long as it is there
hid_draw:   ld a,(hid)
            or a
            ret z
            cp 7
            ld a,(blink)
            jr z,.lamp
            and 31
            cp 6
            ret nc
            xor a
.lamp:      and 12
            ld de,20                ; (a drawing moved by two dots comes after the other)
            ld hl,GLOW_S
            ld bc,5*256+3
            jr z,.small
            ld e,36
            ld l,LOW(GLOW)
            ld bc,9*256+1
.small:     ld a,(hid+1)
            add a,a
            bit 1,a
            jr z,.even
            add hl,de
.even:      ld d,b                  ; rows
            ld b,a
            push hl
            ld hl,cam
            ld a,(hid+2)
            sub (hl)
            add a,c
            pop hl
            ld c,b
            ld b,a
            ld a,c
            and $FC
            ld c,a
            ld a,4
            jp key_go
; a lost lantern is on board
lamp:       ld a,(mile)
            ld b,a
            inc b
            ld a,128
.b:         rlca
            djnz .b
            ld hl,lights
            ld c,a
            and (hl)
            jr nz,.had
            ld a,c
            or (hl)
            ld (hl),a
            ld a,1
            ld (lnew),a
.had:       ld a,F_FOUND
            call sfx
            ld de,$0500
            jp points
; Out by the only way there is (mile one): seen from outside, the sub is still in there, and is shot out.  build/out.inc is from tools/tall1.py
; -> A = how many pictures ago that began, CF if it is less than OUTC
outat:      ld hl,(cu)
            ld de,0-OUTP
            add hl,de
            ld a,h
            or a
            ret nz                  ; (no carry)
            ld a,l
            cp OUTC
            ret
; CF = the film steers
outside:    call outat
            ret nc
            cp OUTN
            ret nc
            ld c,a
            ld a,(gone)             ; (the last ship burst in there: the next one comes out)
            or a
            jr z,.on
            ld a,(ships)
            or a
            ret z
            ld a,1
            ld (gone),a
            ret                     ; (CF is 0)
.on:        ld b,0
            ld hl,outx
            add hl,bc
            ld b,(hl)
            ld hl,px
            ld (hl),b
            inc hl
            ld (hl),OUTY
            xor a
            ld (tilt),a
            ld a,2
            ld (cool),a
            ld a,c
            or a
            scf
            ret nz
            ld hl,shots             ; what we fired in there stays there; and nothing of ours has ever been anywhere else
            ld b,NSHOTS*2
.s:         ld (hl),a
            inc hl
            djnz .s
            ld hl,trail
            ld b,16
.t:         ld a,(px)
            ld (hl),a
            inc hl
            ld (hl),OUTY
            inc hl
            djnz .t
            call tickcode
            scf
            ret
RINGS:      include "../build/ring.inc"
