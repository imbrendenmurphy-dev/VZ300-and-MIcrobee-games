; The soundscape of a race.  One note is chosen for each picture (25 a second); the ticks in
; stream.asm play it.  A note n of an effect is about 1.8 x n Hz.

snd_reset:  exx                     ; silence, and the other registers ready
            ld a,(spk)
            ld b,a
            ld c,0
            ld de,0
            ld h,d
            ld l,e
            exx
            ret

; Start effect A, unless a more important one is playing.  Keeps BC, DE, HL.
sfx:        push hl
            push de
            ld e,a
            ld a,(sfxp+1)
            or a
            jr z,.go
            ld a,(sfxpri)
            cp e
            jr z,.go
            jr nc,.no
.go:        ld a,e
            ld (sfxpri),a
            add a,a
            ld e,a
            ld d,0
            ld hl,sfxtab-2
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (sfxp),de
.no:        pop de
            pop hl
            ret

; Once a picture: choose the note.
snd:        ld a,(sound)
            or a
            ld c,a
            jr z,.mask
            ld c,$21
.mask:      ld hl,(sfxp)
            ld a,h
            or a
            jr z,.eng
            ld a,(hl)
            inc hl
            ld (sfxp),hl
            or a
            jr z,.end
            dec a
            jr nz,.tone
            ld a,r                  ; 1: a random note each time, rough
            and 127
            add a,70
.tone:      ld h,a
            ld l,0
            srl h
            rr l
            srl h
            rr l
            jr .set
.end:       ld (sfxp+1),a
            ; ---- nothing else: the engine, with something mixed in every other picture
.eng:       ld a,(engon)
            or a
            jr nz,.on
            ld c,a
            ld h,a
            ld l,a
            jr .set
.on:        ld a,c                  ; the engine on one speaker bit: half as loud as the effects
            and $20
            ld c,a
            ld a,(meta+24)
            cp 2
            jr nz,.nog
            ld a,1                  ; under a gantry
            call sfx
.nog:       ld hl,(pspd)
            add hl,hl
            add hl,hl
            ld de,2048
            add hl,de
            ld a,(sndt)
            inc a
            ld (sndt),a
            rrca
            jr c,.set
            ld a,(meta+24)
            dec a
            jr nz,.open
            add hl,hl               ; a tunnel rings an octave up
            jr .set
.open:      push hl                 ; somebody close?  They sound higher coming than going
            ld hl,rivals+RG+1
            ld de,16
            ld b,NRIV
.r:         ld a,(hl)
            or a
            jr z,.front
            inc a
            jr nz,.next
            dec l                   ; behind
            ld a,(hl)
            inc l
            cp 256-72
            jr c,.next
            pop hl
            ld d,h
            ld e,l
            srl d
            rr e
            srl d
            rr e
            add hl,de               ; a fourth, roughly, above ours
            jr .set
.front:     dec l
            ld a,(hl)
            inc l
            cp 72                   ; within 9 pictures
            jr nc,.next
            pop hl
            ld d,h
            ld e,l
            srl d
            rr e
            add hl,de               ; a fifth
            jr .set
.next:      add hl,de
            djnz .r
            pop hl
            ld d,0                  ; alone: a slight shimmer
            ld e,h
            add hl,de
            add hl,de
            add hl,de
            add hl,de
.set:       ld (step),hl
            ex de,hl
            ld h,d
            ld l,e
            srl h
            rr l
            srl h
            rr l
            ld a,e                  ; three quarters of it, for the copy
            sub l
            ld l,a
            ld a,d
            sbc a,h
            ld h,a
            ld (stepb),hl
            ld a,c
            push de
            exx
            pop de
            ld c,a
            exx
            ret

; 1 gantry, 2 scrape, 3 bump, 4 boost, 5 move, 6 beep, 7 go, 8 lap, 9 final lap, 10 finish, 11 charging, 12 power low
sfxtab:     dw fx_gantry,fx_scrape,fx_bump,fx_boost,fx_move,fx_beep,fx_go,fx_lap,fx_final,fx_finish,fx_charge,fx_low,fx_tow
fx_gantry:  db 1,30,0
fx_scrape:  db 1,1,0
fx_bump:    db 1,30,1,22,0
fx_boost:   db 70,86,104,124,146,168,190,210,228,240,226,200,174,150,0
fx_move:    db 148,222,0
fx_beep:    db 125,125,125,125,0
fx_go:      db 249,249,249,249,249,249,249,249,249,249,0
fx_lap:     db 148,186,222,222,148,186,222,222,0
fx_final:   db 222,222,186,186,222,222,186,186,249,249,249,249,0
fx_finish:  db 148,148,148,2,148,2,148,148,186,186,186,148,186,186,222,222,222,222,222,2
            db 186,186,222,222,249,249,249,249,249,249,249,249,0
fx_charge:  db 0,0,0                ; (set in extra.asm: higher as it fills)
fx_tow:     db 60,66,74,84,96,110,96,84,0
fx_low:     db 190,190,2,2,190,190,2,2,150,150,150,0
