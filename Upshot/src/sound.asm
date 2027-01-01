; What is heard in a game (tools/effects.py): four layers of sounds, 0 great events, 1 what the ball hits, 2 the machine, 3 the place itself, which take turns,
; one each field.  A sound is words: how far on at each tick (noise: 32 times that), the lowest three bits which wave; under 256: a rest; 0 the end.
; A layer: where its sound is (high byte 0: nothing), fields of rest to come, how much it matters
; The waves are latch bytes, at RTAB: eight pages, and eight in the other colours.  They begin at rest.
;
; A = which (F_...): one of its kinds.  One that matters more is not broken off.  Keeps HL, DE, BC
sfx:        push hl
            push de
            push bc
            ld e,a
            ld d,0
            call FX+6                ; what it looks like
            ld hl,fxv-1
            add hl,de
            ld c,(hl)               ; 2 bits the layer, 6 how much it matters
            ld a,c
            rlca
            rlca
            and 3
            add a,a
            add a,a
            ld l,a
            ld h,d
            ld a,c
            and 63
            ld c,a
            push de
            ld de,layers
            add hl,de
            pop de
            inc hl
            ld a,(hl)
            or a
            jr z,.free
            inc hl
            inc hl
            ld a,c
            cp (hl)
            dec hl
            dec hl
            jr c,.no
.free:      dec hl
            push hl
            ld hl,(T_SFXS)
            add hl,de
            add hl,de
            dec hl
            ld d,(hl)
            dec hl
            ld e,(hl)
            ex de,hl
            call pick
            pop hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),0
            inc hl
            ld (hl),c
.no:        pop bc
            pop de
            pop hl
            ret
; HL = a list (how many, then where each is) -> DE one of them
pick:       call rnd
            and 15
.m:         cp (hl)
            jr c,.k
            sub (hl)
            jr .m
.k:         add a,a
            inc a
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ret
rnd:        push bc
            ld a,(seed)
            ld b,a
            ld a,r
            add a,b
            rrca
            add a,37
            ld (seed),a
            pop bc
            ret

hush:       ld hl,layers
            ld b,16
.l:         ld (hl),0
            inc hl
            djnz .l
            ld hl,0
            ld (step1),hl
            ld (step2),hl
snd_reset:  ld a,2
            ld i,a
            exx
            ld a,(cssnow)           ; (at rest, in the colours there are)
            and $10
            rrca
            add a,HIGH(RTAB)
            ld b,a
            ld de,0
            ld h,d
            ld l,e
            exx
            ret

; the two notes of a picture, a field each
snd:        ld a,(BUF+2041)
            and $10
            rrca
            add a,HIGH(RTAB)
            ld (colp),a
            call slot
            ld (step1),de
            ld (page1),a
            call pollfs                 ; (so that present knows a blanking that has only just begun: see there)
            call t1
            call slot
            ld (step2),de
            ld (page2),a
            jp t1
; -> DE how far on at each tick, A the wave's page
slot:       ld a,(sndon)
            or a
            jr z,.still
            ld hl,layers+5          ; what the ball hits comes first, then the machine, then the great events: a short one holds a long one up, and it goes on
            ld a,(hl)               ; after.  (Two in turn, field by field, sound like a scratch)
            or a
            jr nz,.have
            ld hl,layers+9
            ld a,(hl)
            or a
            jr nz,.have
            ld hl,layers+1
            ld a,(hl)
            or a
            jr nz,.have
            ld hl,layers+13         ; none: the place
            ld a,(hl)
            or a
            jr nz,.have
            ld a,(zoom)             ; (nothing is heard that is not seen)
            ld hl,filmn
            or (hl)
            jr nz,.still
            ld hl,ptimer
            dec (hl)
            jr nz,.still
            ld hl,(T_PLACE)         ; it is never quite still
            ld b,60
            ld a,(frz)
            or a
            jr z,.calm
            ld hl,(T_RUSH)
            ld b,20
.calm:      call rnd
            and 127
            add a,b
            ld (ptimer),a
            call pick
            call FX+12
            ld hl,layers+12
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),0
            dec hl
            dec hl
            jr .play
.have:      dec hl
.play:      ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            or a
            jr z,.word
            dec (hl)
.still:     ld de,0
            ld a,(colp)
            ret
.word:      push hl
            ex de,hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld b,h
            ld c,l
            pop hl
            ld a,d
            or a
            jr nz,.note
            or e
            jr nz,.rest
            dec hl                  ; the end
            ld (hl),a
            jr .still
.rest:      dec a
            ld (hl),a
            call .on
            jr .still
.on:        dec hl
            ld (hl),b
            dec hl
            ld (hl),c
            ret
.note:      call .on
            ld a,e
            and 7
            ld c,a
            xor e
            ld e,a
            ld a,c
            cp 7
            jr z,.noise
            dec a
            cp 2
            jr nc,.tone
.noise:     ld b,5
.n:         srl d
            rr e
            djnz .n
.tone:      ld a,(colp)
            add a,c
            ret
; the other table of waves: those of the output chosen, off the card.  C = it cannot be read
waves:      call hush
            ld a,(outp)
            ld l,a
            ld h,0
            ld de,WAVEU
            add hl,de
            call rtab_in
            ret c
            xor a                   ; what is seen of what is heard: code, then dots
            ld hl,FXU
            ld de,FX
            ld b,1
            call r_load
            ret c
            xor a
            ld hl,FXU+1
            call read_unit
            ret c
            ld hl,BUF
            ld de,$E400              ; (no further than $E7C0: EXTS is at $E800)
            ld bc,$3C0
            ldir
            jp FX
; a unit to RTAB, and after it the same in the other colours
rtab_in:    xor a
            call read_unit
            ret c
            ld hl,BUF
            ld de,RTAB
            ld bc,$800
            ldir
            ld hl,RTAB
            ld bc,$800
.x:         ld a,(hl)
            xor $10
            ld (de),a
            inc hl
            inc de
            dec bc
            ld a,b
            or c
            jr nz,.x
            or a
            ret
