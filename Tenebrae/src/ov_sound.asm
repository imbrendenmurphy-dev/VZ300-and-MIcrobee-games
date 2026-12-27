; =====================================================================
;  Where does the sound go: the speaker, the tape socket, both?  A page for each (tools/soundpage.py), and four things to hear on it.  O at the title.
;  Loaded over the solid ground.     -> A = 0 back to the title, 1 show the film with the orchestra, and come back here
;  The latch: bits 0 and 5 are the speaker, one the other way round than the other; bits 1 and 2 the tape socket, which has more than two levels as well.
; =====================================================================
            include "../build/main.inc"
            org COLL
page:       xor a
            ld (css),a
            ld hl,pan_sound
            call panel_text
            ld a,(sndout)
            call set_out
            ld hl,SOUNDU+2
            ld a,(sndout)
            ld e,a
            ld d,0
            add hl,de
            xor a
            ld de,BUF
            ld b,1
            call r_load
            jr c,page
.wait:      call marks
            call controls
            call show
            ld a,(pressed)
            ld b,a
            bit 5,b
            jr nz,.back
            bit 7,b
            jr nz,.back
            bit 4,b
            jr nz,.play
            ld a,b
            and 12
            jr nz,.turn
            ld a,b
            and 3
            jr z,.wait
            ld hl,sndrow
            rrca
            ld a,(hl)
            jr nc,.down
            dec a
            jp p,.row
            ld a,3
            jr .row
.down:      inc a
            and 3
.row:       ld (hl),a
            ld a,F_GLANCE
            call sfx
            jr .wait
.turn:      ld hl,sndout
            ld a,(hl)
            bit 3,b
            jr z,.less
            inc a
            cp 3
            jr c,.t1
            xor a
            jr .t1
.less:      dec a
            jp p,.t1
            ld a,2
.t1:        ld (hl),a
            ld a,F_FOUND
            call sfx
            jr page
.back:      call hushed
            xor a
            ret
.play:      ld a,(sndrow)
            cp 3
            jr nz,.here
            call hushed
            ld a,1
            ret
.here:      cp 2
            jr z,.noises
            push af
            call hushed
            pop af
            ld hl,ONE
            or a
            jr z,.t2
            ld hl,EIGHT
.t2:        call tones
            jp .wait
.noises:    ld hl,NOISES
.n:         ld a,(hl)
            inc hl
            or a
            jp z,.wait
            push hl
            call sfx
            ld b,16
.f:         push bc
            call show
            pop bc
            djnz .f
            pop hl
            jr .n
show:       jp present
hushed:     ld hl,0                 ; whatever still sounds stops
            ld (sfxp),hl
            jp present
marks:      ld a,(blink)
            inc a
            ld (blink),a
            ld bc,4*256
.m:         push bc
            ld a,c                  ; row 33 and six more for each: x 192
            ld l,a
            ld h,0
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF+SNDTOP*32+1
            add hl,de
            ex de,hl
            ld a,(sndrow)
            cp c
            ld a,G_SP
            jr nz,.p
            ld a,(blink)
            and 8
            ld a,G_SP
            jr nz,.p
            ld a,G_MARK
.p:         call glyph
            pop bc
            inc c
            djnz .m
            ret
; Notes at HL: db how long half a wave is (45 T and 16 for each; 0: that was all)  dw how many half waves
tones:      ld a,(hl)
            or a
            ret z
            ld d,a
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            push hl
            ld hl,snd_m
            ld a,$09
.half:      xor (hl)
            ld (LATCH),a
            ld e,d
.d:         dec e
            jr nz,.d
            dec bc
            bit 7,b
            jr z,.half
            ld a,$09
            ld (LATCH),a
            pop hl
            ld bc,2500              ; a breath
.b:         dec bc
            ld a,b
            or c
            jr nz,.b
            jr tones
NOISES:     db F_JUMP,F_SHOT,F_HIT,F_GONE,F_FOUND,0
            include "../build/sound.inc"
soundend:
