; =====================================================================
;  The end of a mile: its last picture, open water, is held for a while, and what the mile came to is written on it.  And what is different in the deep game
; =====================================================================
TALLY       equ 115                 ; pictures: 4.6 seconds
; The mile is done.  C = its last picture once more
tallying:   ld hl,tally
            ld a,(hl)
            or a
            jr z,.first
            dec (hl)
            scf
            ret nz
            xor a                   ; (NC)
            ld (came),a
            ld (sunk),a
            ret
.first:     ld (hl),TALLY
            ld hl,0                 ; the bonus, in tens: 20 for each one hit, 500 for each piece of the hull that has held, and 500
            ld a,(sunk)
            ld b,a
            or a
            jr z,.hull
.s:         ld de,$0002
            call .add
            ld a,1
            call tickv
            djnz .s
.hull:      ld a,(shield)
            ld b,a
            inc b
.h:         ld de,$0050
            call .add
            djnz .h
            ld a,(deep)
            or a
            jr z,.calm
            ld d,h                  ; twice that in the deep game
            ld e,l
            call .add
.calm:      ld (bonus),hl
            scf
            ret
.add:       ld a,l
            add a,e
            daa
            ld l,a
            ld a,h
            adc a,d
            daa
            ld h,a
            ret
; On to the picture, a line after the other
tally_draw: ld a,(tally)
            or a
            ret z
            ld c,a
            xor a                   ; (no sea: the picture's one sound would stand)
            ld (M_PITCH),a
            ld (M_PITCH2),a
            ld a,c
            cp 96
            jr z,.ding
            cp 78
            jr z,.ding
            cp 60
            jr nz,.now
            ld de,(bonus)
            push bc
            call points
            ld a,F_START
            call sfx
            pop bc
            jr .now
.ding:      ld a,F_POD
            call sfx
.now:       ld a,c
            and 7
            ld a,F_TICK
            call z,sfx
            push bc
            ld a,(mile)             ; MILE ... CLEARED
            ld hl,T_MILES
            or a
            jr z,.this
            ld b,a
.skip:      ld a,(hl)
            inc hl
            inc a
            jr nz,.skip
            djnz .skip
.this:      ld c,(hl)               ; (first its place)
            inc hl
            ld a,9
            call words
            pop bc
            ld a,c
            cp 97
            ret nc
            push bc
            ld hl,T_SUNK
            ld c,9
            ld a,20
            call words
            ld a,(sunk)
            call number
            ld hl,T_OF
            call words.on
            ld a,(came)
            call number
            pop bc
            ld a,c
            cp 79
            ret nc
            push bc
            ld hl,T_HULL
            ld c,9
            ld a,28
            call words
            ld a,(shield)
            call number
            ld hl,T_OF
            call words.on
            ld a,SHIELD
            call number
            pop bc
            ld a,c
            cp 61
            ret nc
            ld hl,T_BONUS
            ld c,9
            ld a,36
            call words
            ld hl,(bonus)           ; four digits, and a nought
            ld b,4
            ld c,1                  ; (1: nothing but noughts so far)
.d:         xor a
            add hl,hl
            rla
            add hl,hl
            rla
            add hl,hl
            rla
            add hl,hl
            rla
            or a
            jr nz,.is
            bit 0,c
            jr z,.is
            ld a,G_SP
            jr .put
.is:        ld c,0
.put:       call letter
            djnz .d
            xor a
            call letter
            ld hl,T_LAMPS           ; and how many of the lost lanterns have been found, in this flight or another
            ld c,9
            ld a,44
            call words
            ld a,(lights)
            ld bc,$0600
.bit:       rra
            jr nc,.no
            inc c
.no:        djnz .bit
            ld a,c
            call number
            ld hl,T_OF
            call words.on
            ld a,6
            jp number
; HL = letters, $FF ends; A = row, C = cell; -> DE = the place after them
words:      push hl
            call shots_draw.row
            ex de,hl
            pop hl
.on:        ld a,(hl)
            inc hl
            cp $FF
            ret z
            call letter
            jr .on
; letter A at DE; keeps HL, BC
letter:     cp G_SP                 ; (open water: a gap needs no drawing)
            jr nz,.do
            inc de
            ret
.do:        push hl
            push bc
            call glyph
            ld a,5
            call tickv
            pop bc
            pop hl
            ret
; A in three places, noughts in front left out
number:     ld l,G_SP
            ld c,100
            call .digit
            ld c,10
            call .digit
            jr letter
.digit:     ld h,-1
.l:         inc h
            sub c
            jr nc,.l
            add a,c
            push af
            ld a,h
            or a
            jr z,.lead
            ld l,0
.lead:      add a,l
            call letter
            pop af
            ret

; what is written
            include "../build/more.inc"

; =====================================================================
;  Where the sound goes: the speaker (bits 0 and 5 of the latch), the cassette socket (1 and 2), or both.  Everything that is heard comes out of two tables of latch
;  bytes, WTAB in a game and RTAB with a film.  Each output has its own on the card (R_BOOK: three units with RTAB, three with WTAB), so playing takes no longer.
;  The VZ300's socket hears bit 2 alone: high or low, nothing between.  So 0 and 6 only, as VZ-DECK does it; at rest it is low
; =====================================================================
; (outp) is another one than (outset): its waves.  Nothing may be sounding
setout:     ld b,3
.try:       push bc
            ld hl,(outp)
            ld h,0
            ld de,R_BOOK+3
            add hl,de
            xor a
            call read_unit
            pop bc
            jr nc,.ok
            djnz .try
            ret
.ok:        ld hl,BUF
            ld de,WTAB
            ld bc,$800
            ldir
            ld a,(outp)
            ld (outset),a
            ld hl,tags
            ld b,8
.g:         ld (hl),255
            inc hl
            djnz .g
            ret
outset:     db 0                    ; the output WTAB is written for
; T at the title: a test screen for each output, heard through it.  Any direction: the next one; fire: this one stays
sndmenu:    xor a
            ld (cinef),a
            ld a,$BF
            ld (okeys),a
            ld a,(outp)
            ld (.was),a
.again:     ld a,1
            ld (muson),a
            ld hl,pan_out
            call panel_text
            ld a,(outp)
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,OFILMS
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ex de,hl
            ld d,b
            ld e,c
            call cine
            jr nc,.again
            ld a,(pressed)
            ld c,a
            and $B0
            jr nz,.keep
            ld a,(outp)
            ld b,a
            ld a,c
            and $0A                 ; down, right
            ld a,b
            jr z,.back
            inc a
            cp 3
            jr c,.set
            xor a
            jr .set
.back:      or a
            jr nz,.b1
            ld a,3
.b1:        dec a
.set:       ld (outp),a
            call setout
            jr .again
.keep:      ld a,(outp)
            ld hl,.was
            cp (hl)
            call nz,sv_save
            jp title
.was:       db 0
OFILMS:     dw C_SPK,C_SPKN,C_TAP,C_TAPN,C_DUO,C_DUON
