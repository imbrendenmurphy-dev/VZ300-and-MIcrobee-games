; TORWAKE: the Ear.  Chimes to be struck in the order the drum plays them; the Mite is blind, and goes where the noise is
            include "../build/const.inc"
            include "../build/main.equ"
            org OVL
            jp first
            jp last
            jp ddraw
            jp d_use
            jp strike
            jp d_solid
            jp d_glass
            jp d_look
            jp d_sight
            include "../build/ear_head.inc"
;  seqs: the two tunes, 255 ends each
first:      call d_first
            ld hl,ringing
            call count
            ld hl,hush              ; the music is only its clock while a chime or the drum is listened to
            call count
            ld a,(tunecur)
            cp TN_EAR
            jr nz,.nohush
            ld a,(hush)
            or a
            ld a,W_EAR
            jr z,.width
            xor a
.width:     ld (T_WIDTH),a
.nohush:    ld a,(playing)          ; the drum plays its tune
            or a
            ret z
            ld hl,playt
            dec (hl)
            ret nz
            ld (hl),13
            ld hl,(playat)
            ld a,(hl)
            inc hl
            ld (playat),hl
            cp 255
            jr nz,ring
            xor a
            ld (playing),a
            ret
; chime A sounds
ring:       ld (ringwhat),a
            ld a,75                 ; (three seconds)
            ld (hush),a
            ld a,(ringwhat)
            add a,13
            call sfx
            ld a,9
            ld (ringing),a
            ret
strike:     ld a,(bon)
            or a
            jr z,.things
            call b_struck
            jr nc,.things
            ld a,(bst)
            cp 2                    ; only while it is stunned
            jp nz,b_no
            jp b_hurt
.things:    ld hl,.one
            jp d_each
.one:       ld a,(ix+0)
            sub 4
            cp 2
            jr c,.mine
            or a
            ret
.mine:      ld c,a
            call thingat
            push bc
            ld bc,15*256+13
            call bnear
            pop bc
            ret nc
            ld a,c
            or a
            jr z,.chime
            ld a,(ix+5)             ; the drum
            call tune
            ld (playat),hl
            ld a,1
            ld (playing),a
            ld a,75
            ld (hush),a
            ld a,10
            ld (playt),a
            xor a
            ld (seqn),a
            ld a,8
            call sfx
            scf
            ret
.chime:     xor a
            ld (playing),a
            ld a,(ix+5)
            call ring
            call thingat            ; (somebody hears that)
            ld (noisex),hl
            ld (noisey),de
            ld a,2
            ld (noise),a
            ld a,(ix+4)
            cp 255
            scf
            ret z
            call f_test
            scf
            ret nz
            ld a,(ix+4)             ; its flag: which tune it belongs to
            cp FL_P1
            call tunez
            ld a,(seqn)
            ld e,a
            ld d,0
            push hl
            add hl,de
            ld a,(hl)
            pop de                  ; (the beginning)
            cp (ix+5)
            jr z,.right
            xor a
            ld (seqn),a
            ld a,(de)               ; wrong, but perhaps the first one anew
            cp (ix+5)
            scf
            ret nz
            ld a,1
            ld (seqn),a
            scf
            ret
.right:     ld a,(seqn)
            inc a
            ld (seqn),a
            inc hl
            ld a,(hl)
            inc a
            scf
            ret nz
            ld a,(ix+4)
            call f_set
            ld a,5
            call sfx
            scf
            ret
tune:       or a
tunez:      ld hl,seq1
            ret z
            ld hl,seq2
            ret
seq1:       db 0,1,2,1,255
seq2:       db 0,1,2,3,2,0,255
ddraw:      call d_draw
            ld a,(bon)
            or a
            ret z
            ld hl,A_MITE
            ld a,(bst)
            cp 2
            jr z,.st
            ld a,(blink)
            and 4
            jr z,.d
            ld hl,A_MITE+2
            jr .d
.st:        ld hl,A_MITE+4
.d:         jp b_draw
; bst: 0 it listens   1 it runs at a noise   2 it has run its head into a chime
last:       call b_on
            ret nc
            ld hl,bct
            call count
            ld a,(bst)
            or a
            jr z,.listen
            dec a
            jr z,.run
            ld a,(bct)
            or a
            ret nz
            ld (bst),a
            ld (noise),a
            ld a,30
            ld (bct),a
            ret
.listen:    ld bc,15*256+10
            call b_touch
            ld a,(bct)
            or a
            ret nz
            ld a,(noise)
            or a
            jr nz,.heard
            ld a,(held)             ; our steps
            and 15
            ret z
            call b_aim
            ld a,1
            ld (noise),a
            jr .go
.heard:     ld hl,(noisex)
            ld (btx),hl
            ld hl,(noisey)
            ld (bty),hl
.go:        ld a,1
            ld (bst),a
            ld a,46                 ; how long it runs
            ld (bct),a
            ld a,10
            jp sfx
.run:       ld bc,15*256+10
            call b_touch
            ld a,(noise)            ; a chime is louder than we are
            cp 2
            jr nz,.r
            ld hl,(noisex)
            ld (btx),hl
            ld hl,(noisey)
            ld (bty),hl
.r:         call b_step
            jr z,.there
            ld a,(bct)
            or a
            ret nz
.there:     ld a,(noise)
            cp 2
            jr z,.bang
            xor a
            ld (noise),a
            ld (bst),a
            ld a,16
            ld (bct),a
            ret
.bang:      ld a,2
            ld (bst),a
            ld a,60
            ld (bct),a
            ld a,8
            ld (shake),a
            jp sfx
playing:    db 0
hush:       db 0
playt:      db 0
playat:     dw 0
seqn:       db 0
noise:      db 0
noisex:     dw 0
noisey:     dw 0
            include "../build/ear.inc"
            include "dung_in.asm"
phase:      dw phase
ovend:
