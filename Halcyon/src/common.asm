
; What the sea and the land have in common.  Both begin so
            org $4000
            dw IDENT
r_sdhc:     db 0
joyok:      db 0
            jp begin
            jp resume               ; $4007: a film is over
begin:      di
            im 1
            ld sp,STACK
            call gen_blit
            ld a,(warm)
            or a
            jr nz,.warm
            ld a,2                  ; the fastest read loop that works
            ld (rmode),a
            call gen_read
            call check_pattern
            jp nz,dead
            xor a
.try:       ld (rmode),a
            call gen_read
            ld b,12
.again:     push bc
            call check_pattern
            pop bc
            jr nz,.bad
            djnz .again
            jr .found
.bad:       ld a,(rmode)
            inc a
            cp 2
            jr c,.try
            ld (rmode),a
            call gen_read
.found:     call joytest
            ld a,1
            ld (warm),a
            ld (muson),a
            ld a,$21
            ld (s_out),a
            ld a,255                ; (the title fetches what was chosen, and begins with the first film)
            ld (s_show),a
.warm:      call gen_read
            jp program
; after a film everything above the program is to be made again
refresh:    pop hl
            di
            im 1
            ld sp,STACK
            push hl
            call gen_blit
            jp gen_read
; Go to the other program: A = 0 the sea, 1 the land
nextprog:   push af
            call quiet
            xor a
            ld hl,NEXTU
            call read_unit
            pop bc
            jr nc,.ok
            ld a,b
            jr nextprog
.ok:        ld a,b
            jp BUF
; Film A.  When it is over it goes on at (resume)
go_film:    ld (fclip),a
            call quiet
            ld hl,PLAYU*4
            ld de,$8000
            ld bc,PLAYN*256+3
            call sectors
            jp $8000
; The tune in sector HL, with its player (blip.asm); and which lines it may use
tunein:     ld de,$7800
            ld bc,1*256+3
            call sectors
            ld a,(s_out)
            ld (BL_HM),a
            ld b,a
            and $26                 ; (one line each of the speaker; the cassette socket has only one, so both play on both its bits: bit 1 alone is not heard)
            ld (BL_MA),a
            ld a,b
            and 7
            ld (BL_MB),a
            ret
; The speaker's rest and the colours: A = the latch.  It is written into the code that makes noises
set_rest:   ld (rest),a
            ld (fxplay.r1+1),a
            ld (fxplay.r2+1),a
            ld (fxplay.r3+1),a
            ld (LATCH),a
            ld a,(s_out)
            ld (fxplay.m1+1),a
            ld (fxplay.m3+1),a
            ret
; The screen fills with A from the top
curtain:    push af                 ; the panel's letters go too
            ld hl,panhas
            ld b,32
.p:         ld (hl),255
            inc hl
            djnz .p
            pop af
            ld c,a
            ld hl,VRAM
            ld b,8
.b:         push bc
.w:         push bc
            call pollfs
            pop bc
            jr z,.w
            ld b,0
.l:         ld (hl),c
            inc hl
            djnz .l
            pop bc
            djnz .b
            ret
; B sectors from sector HL of the file to DE, with port $37 = C there
sectors:    push bc
            push de
            push hl
            xor a
            call read_begin
            pop hl
            pop de
            pop bc
            push hl
            ld a,c
            out ($37),a
            ex de,hl
            push bc
            ld de,0
            call read_sector
            pop bc
            ld a,3
            out ($37),a
            push af
            push hl
            push bc
            call read_stop
            pop bc
            pop de                  ; where to go on
            pop af
            pop hl
            jr c,.bad
            inc hl
            djnz sectors
            ret
.bad:       ld a,d                  ; (it did not get through: this one again)
            jp dead

dead:       ld hl,VRAM              ; the card has gone, or the file is not the one this belongs to: stripes
            ld bc,2048
            ld a,$08
            ld (LATCH),a
.l:         ld (hl),$0F
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            jr $

; Is there a joystick interface?  (FOX FORCE FIVE's test: without one its ports may read as anything.)
joytest:    ld bc,$001F
.l:         in a,($2C)
            and c
            ld c,a
            in a,($2E)
            or 15
            and c
            ld c,a
            djnz .l
            cp $1F
            ret nz
            ld (joyok),a
            ret

; once a picture: the time of day.  C = this day, or this night, is over.  It only passes once the lamp is lit
daytick:    ld a,(s_flags)
            and 1<<F_LIT
            ret z
            ld hl,ticks
            dec (hl)
            ret nz
            ld (hl),25
            ld hl,s_time
            ld a,(s_night)
            or a
            ld b,DAYLEN
            jr z,.d
            ld b,NIGHTLEN
.d:         ld a,(hl)
            cp b
            ccf
            ret c
            inc (hl)
            ret

rnd:        push hl
            ld hl,(seed)
            ld a,h
            rra
            ld a,l
            rra
            xor h
            ld h,a
            ld a,l
            rra
            ld a,h
            rra
            xor l
            ld l,a
            xor h
            ld h,a
            ld (seed),hl
            pop hl
            ret
; A (0 to 99) -> C, B its two digits
two:        ld c,0
.t:         cp 10
            jr c,.u
            sub 10
            inc c
            jr .t
.u:         ld b,a
            ret
; what has changed: found before the sync, up to four letters; two are put up after this picture and two after the next
panfind:    ld hl,panwant
            ld de,panhas
            ld ix,panput
            ld a,$FF
            ld (ix+0),a
            ld (ix+3),a
            ld (ix+6),a
            ld (ix+9),a
            ld b,32
.l:         ld a,(de)
            cp (hl)
            jr nz,.this
.n:         inc hl
            inc de
            djnz .l
            ret
.this:      ld a,(hl)
            ld (de),a
            ld (ix+0),a
            ld a,LOW(VRAM+58*32)+32
            sub b
            ld (ix+1),a
            ld (ix+2),HIGH(VRAM+58*32)
            inc ix
            inc ix
            inc ix
            ld a,LOW(panput+12)
            cp ixl
            jr nz,.n
            ret
panel:      ld hl,panput
            ld a,(clock)
            rra
            jr nc,.first
            ld hl,panput+6
.first:     call .one
.one:       ld a,(hl)
            ld (hl),$FF
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            cp $FF
            ret z
            push hl
            call glyph
            pop hl
            ret

sfx:        push hl
            push de
            ld e,a
            add a,a
            ld e,a
            ld d,0
            ld hl,FXTAB
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (fxp),de
            pop de
            pop hl
            ret
; one picture's worth of an effect, until the sync: db width (255 noise), pitch
fxplay:     ld hl,(fxp)
            ld a,(hl)
            inc hl
            ld e,(hl)
            inc hl
            ld (fxp),hl
            or a
            jr z,.end
            inc a
            jr z,.noise
            dec a
            ld (.w+1),a
            ld l,e
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ex de,hl
            ld hl,0
            ld bc,2
.t:         add hl,de
            ld a,h
.w:         cp 0
            sbc a,a
.m1:        and $21
.r1:        xor 0
            ld (LATCH),a
            ld a,(LATCH)
            rla
            jr nc,.out
            djnz .t
            dec c
            jr nz,.t
.out:
.r2:        ld a,0
            ld (LATCH),a
            ret
.end:       ld (fxp+1),a
            ret
.noise:     ld hl,$4100
            ld bc,220*256+1
            ld d,e
.n:         ld a,(hl)
.m3:        and $21
.r3:        xor 0
            ld (LATCH),a
            inc hl
            ld e,d
.h:         ld a,(LATCH)
            rla
            jr nc,.out
            dec e
            jr nz,.h
            djnz .n
            jr .out

gen_blit:   ld hl,GENBLIT           ; 56 rows of 16 words, over in the blanking after a field sync
            ld de,VRAM
            ld bc,VROWS*16
.word:      ld (hl),$E1             ; POP HL
            inc hl
            ld (hl),$22             ; LD (nn),HL
            inc hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            inc de
            inc de
            dec bc
            ld a,b
            or c
            jr nz,.word
            ld (hl),$C3
            inc hl
            ld (hl),LOW(blit_ret)
            inc hl
            ld (hl),HIGH(blit_ret)
            ret
; Show BUF, two fields or more after the last one.  What time is left is for a note or an effect
present:    call pollfs             ; a sync that began a while ago is no good: the copy needs the whole blanking
            ld a,(fxp+1)
            ld (fxnow),a
.wait:      call pollfs
            jr nz,.edge
            ld a,(fields)
            or a
            jr z,.wait
            ld a,(fslast)           ; the last field has begun, and its sync has gone by
            or a
            jr z,.wait
            ld a,(fxnow)
            or a
            jr z,.tune
            xor a
            ld (fxnow),a
            call fxplay
            jr .wait
.tune:      ld a,(blp)
            or a
            jr z,.wait
            exx
            ld a,(rest)
            ld b,a
            exx
            call TUNEPLAY
            jr .wait
.edge:      ld a,(fields)
            cp 2
            jr c,.wait
            ld (nfields),a
            xor a
            ld (fields),a
blitnow:    ld (savesp),sp
            ld sp,BUF
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            jp panel

ldi32:      include "../build/ldi.inc"
            ret

pollkeep:   push bc
            call pollfs
            pop bc
            ret
            include "card.asm"
            include "load.asm"
            include "draw.asm"
savesp:     dw 0
fslast:     db 0
fields:     db 0
nfields:    db 2
pend:       db 0
errors:     db 0
rest:       db 0
clock:      db 0
ticks:      db 25
seed:       dw $4D21
blp:        db 0
fxp:        dw 0
fxnow:      db 0
panput:     db 255,0,0,255,0,0,255,0,0,255,0,0
panwant:    ds 32
panhas:     include "../build/none32.inc"
