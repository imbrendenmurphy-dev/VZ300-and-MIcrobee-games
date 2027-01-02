; What the creatures say, at VOX, in a game only (gamepart fetches it; while a film runs reel.asm has the place).  The sounds are written in tools/score.py
; What comes with the picture to be heard: an effect, or the voice of a creature (32 quick, 64 slow, 96 the big one), if one of its kind is there and nothing else sounds
voice:      ld a,(M_SFX)
            and 127
            ret z
            ld e,a
            and 96
            ld a,e
            jp z,sfx
            ld hl,alive
            ld d,V_QUICK-32
            cp 64
            jr c,.is
            inc hl
            ld d,V_SLOW-64
            cp 96
            jr c,.is
            ld hl,rayhp
            ld d,V_BIG-96
.is:        ld a,(hl)
            or a
            ret z
            call looking
            ld a,(sfxp+1)
            or a
            jr z,.say
            ld a,(sfxpri)
            cp F_VOICE
            ret nz
.say:       ld a,F_VOICE
            ld (sfxpri),a
            ld a,e
            add a,d
            add a,a
            ld e,a
            ld d,0
            ld hl,voicetab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (sfxp),de
            ld a,r                  ; (a little higher or lower each time)
            and 1
            ld (fxoff),a
            ret
            include "../build/voice.inc"
OUTY        equ 56
OUTROWS     equ 28
OUTKEEP     equ $ED20               ; 8 cells of 28 rows (nothing else is there, up to $EE00)
; us and the small one (no bubbles: they would be in there); and then what is left of the opening is as it was before
me_out:     call outat
            jp nc,me_draw
            cp OUTH                 ; (not yet)
            ret c
            ld hl,outc
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            sub OUTL
            push af
            ld a,4
            ld (busy),a
            call out_at
.k:         push bc
            push hl
            ld bc,8
            ldir
            pop hl
            ld c,32
            add hl,bc
            call tickcode
            pop bc
            djnz .k
            call me_draw
            pop af
            ret z
            ld (out_back.n+1),a
            call out_at
            ex de,hl
            jp out_back
; ---------------------------------------------------------------- from here on a second unit off the card (gamepart)
            ds VOX+512-$
            include "../build/glow.inc"     ; (all in one page, for key_go)
; it rings three times while it is there.  A = where it is; keeps A and HL
lamp_ring:  cp 41
            jr z,.r
            cp 20
            ret nz
.r:         push af
            ld a,(hid)
            cp 7
            ld a,F_CHIME
            call z,sfx
            pop af
            ret
; -> HL = the picture there, DE = where it is kept, B = rows
out_at:     ld a,(cam)
            ld b,a
            ld a,OUTY-11
            sub b
            jr nc,.a1
            xor a
.a1:        cp 56-OUTROWS
            jr c,.a2
            ld a,56-OUTROWS
.a2:        ld c,OUTL
            call shots_draw.row
            ld de,OUTKEEP
            ld b,OUTROWS
            ret
dazed:      ld a,75
            ld (inv),a
            ld a,8
            ld (flash),a
            ret
