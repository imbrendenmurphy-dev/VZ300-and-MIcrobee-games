; =====================================================================
;  The log: the five who went deepest, and how far down one may begin.  Films with something written on them; three letters for a name
; =====================================================================
; The film at HL, DE pictures; (cinef): 0 only a film, 1 the log is written on it, 2 and a name is being put in.  C = somebody pressed fire
cine:       push hl
            push de
            call single
            pop de
            pop hl
            ld a,(rmode)            ; a card that is not quick enough for both: the film with the game's kind of music
            cp 2
            jr nc,.old
            ex de,hl
            ld hl,REELS
.find:      ld a,(hl)
            inc hl
            cp e
            ld a,(hl)
            inc hl
            jr nz,.not
            cp d
            jr z,.this
.not:       ld bc,5
            add hl,bc
            jr .find
.this:      ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld a,(hl)
            ex de,hl
            ld d,b
            ld e,c
            jp reel
.old:       ld (cu),hl
            ld (cn),de
            call ask
.pic:       call joytest
            call tickcode
            call controls
            ld a,10
            call tickpoll
            call get
            call read_stop
            ld a,(M_CSS)
            ld (css),a
            ld a,(M_SFX)
            or a
            call nz,sfx
            ld a,(cinef)
            or a
            call nz,log_draw
            ld hl,(cn)              ; the next one is asked for before this one is shown
            dec hl
            ld a,h
            or l
            jr z,.last
            ld hl,(cu)
            inc hl
            ld (cu),hl
            call ask
.last:      call present
            ld a,(cinef)
            cp 2
            jr nz,.fire
            call naming
            jr c,.out
            jr .next
.fire:      ld hl,okeys
            ld a,(pressed)
            and (hl)
            jr nz,.out
            call title_keys
.next:      ld hl,(cn)
            dec hl
            ld (cn),hl
            ld a,h
            or l
            jr nz,.pic
            ret                     ; NC
.out:       call quiet              ; (one may have been asked for)
            scf
            ret
; The table, on to the picture
log_draw:   ld hl,(logofs)          ; (a film with recorded sound begins at BUF with its sixth row)
            ld de,BUF+2*32+10
            add hl,de
            ex de,hl
            ld hl,T_LOG
            call print
            ld hl,(logofs)
            ld de,BUF+9*32+10
            add hl,de
            ex de,hl
            ld hl,scores
            ld b,5
.l:         push bc
            push hl
            push de
            ld bc,3
            add hl,bc               ; the name
            ld a,5
            sub b
            ld b,3
.n:         ld a,(hl)
            inc hl
            push hl
            push bc
            call .here
            call glyph
            call tickcode
            pop bc
            pop hl
            djnz .n
            inc de
            inc de
            ld bc,-4
            add hl,bc               ; the score, from its highest digits
            ld b,3
.d:         push bc
            ld a,(hl)
            dec hl
            push hl
            push af
            rrca
            rrca
            rrca
            rrca
            and 15
            call glyph
            pop af
            and 15
            call glyph
            pop hl
            pop bc
            call tickcode
            djnz .d
            xor a
            call glyph
            pop de
            ld hl,7*32
            add hl,de
            ex de,hl
            pop hl
            ld bc,6
            add hl,bc
            pop bc
            ld a,3
            call tickpoll
            djnz .l
            ret
.here:      ld c,a                  ; the letter being chosen comes and goes
            ld a,(cinef)
            cp 2
            ld a,c
            ret nz
            push hl
            push de
            ld de,(namep)
            inc de
            or a
            sbc hl,de
            pop de
            pop hl
            ld a,c
            ret nz
            ld a,(cn)
            and 4
            ld a,c
            ret nz
            ld a,G_SP
            ret
; up, down: another letter; fire or right: the next; left: back.  C = done
naming:     ld a,(pressed)
            ld c,a
            ld a,(held)
            and 3
            jr z,.idle
            ld hl,nhold             ; held for a while it runs
            inc (hl)
            ld a,(hl)
            cp 9
            jr c,.go
            and 1
            jr nz,.go
            ld a,(held)
            and 3
            or c
            ld c,a
            jr .go
.idle:      ld (nhold),a
.go:        ld hl,(namep)
            bit 0,c
            jr z,.dn
            inc (hl)
            ld a,(hl)
            cp G_A+26
            jr c,.dn
            ld (hl),G_A
.dn:        bit 1,c
            jr z,.lf
            dec (hl)
            ld a,(hl)
            cp G_A
            jr nc,.lf
            ld (hl),G_A+25
.lf:        bit 2,c
            jr z,.rt
            ld a,(namei)
            or a
            jr z,.rt
            dec a
            ld (namei),a
            dec hl
            ld (namep),hl
            ret                     ; (NC)
.rt:        ld a,c
            and $38
            ret z
            ld a,F_HIT
            call sfx
            inc hl
            ld (namep),hl
            ld a,(namei)
            inc a
            ld (namei),a
            cp 3
            ccf
            ret
; A flight is over.  Does it belong in the log?  Then its name is asked for
log_enter:  ld hl,scores
            ld b,5
.l:         push hl
            ld de,score
            ld a,(de)               ; the entry less ours: C = ours is more
            ld c,a
            ld a,(hl)
            sub c
            inc hl
            inc de
            ld a,(de)
            ld c,a
            ld a,(hl)
            sbc a,c
            inc hl
            inc de
            ld a,(de)
            ld c,a
            ld a,(hl)
            sbc a,c
            pop hl
            jr c,.in
            ld de,6
            add hl,de
            djnz .l
            ret
.in:        push hl                 ; those below move down
            dec b
            jr z,.last
            ld a,b
            add a,a
            ld c,a
            add a,a
            add a,c
            ld c,a
            ld b,0
            ld hl,scores+23
            ld de,scores+29
            lddr
.last:      pop de
            ld hl,score
            ld bc,3
            ldir
            ld (namep),de
            ld a,G_A
            ld (de),a
            inc de
            ld (de),a
            inc de
            ld (de),a
            xor a
            ld (namei),a
            ld (nhold),a
            ld a,2
            ld (cinef),a
            ld hl,pan_name
            call panel_text
.again:     ld hl,C_LOG
            ld de,C_LOGN
            call cine
            jr nc,.again
            jp sv_save
; at the title: left and right choose how far down to begin, when there is a choice
; and up and down which game: the calm or the deep one
title_keys: ld a,(pressed)
            ld b,a
            and 3
            jr z,.side
            ld hl,deep
            ld a,(hl)
            xor 1
            ld (hl),a
            jr .told
.side:      ld a,(reach)
            cp 2
            ret c
            ld c,a
            ld hl,mile0
            bit 2,b
            jr z,.r
            ld a,(hl)
            or a
            jr z,.r
            dec (hl)
.r:         bit 3,b
            jr z,.k
            ld a,(hl)
            inc a
            cp c
            jr nc,.k
            ld (hl),a
.k:         ld a,b
            and 12
            ret z
.told:      ld a,F_HIT
            call sfx
pan_miles:  ld a,48
            ld (tcount),a
            ld a,(reach)
            cp 2
            ld hl,pan_title
            jr c,.t
            ld hl,pan_mile
.t:         push af
            call panel_text
            pop af
            jr c,.w
            ld a,(mile0)
            inc a
            ld (panwant+18),a
.w:         ld a,(deep)
            or a
            ret z
            ld hl,T_DEEP
            ld de,panwant+4
            ld bc,4
            ldir
            ret
; what is kept
sv0:
reach:      db 1                    ; how many miles one may begin with
scores:     ds 30                   ; score (3, lowest first), three letters
outp:       db 0                    ; the sound goes to 0 the speaker, 1 the cassette socket, 2 both
lights:     db 0                    ; the lost lanterns that have been found, a bit a mile
sv1:
okeys:      db $30                  ; what ends a film (as in `pressed`)
cinef:      db 0
namep:      dw 0
namei:      db 0
nhold:      db 0
deep:       db 0                    ; 0 the calm game, 1 the deep one
mile0:      db 0                    ; where the next flight begins
logofs:     dw 6*32
