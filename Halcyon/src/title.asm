; =====================================================================
;  HALCYON: the title.  In the pack's place, before a game.  All of it is film: out of the dark THE ROPE, then the title
;  (which runs too), THE MOORINGS, the title, HOW TO SAIL, the title, and again.  A key in a story goes to the title;
;  a key at the title begins, N a new game, S goes to the SOUND TEST: a film for each way the sound can go (1 the speaker,
;  2 the cassette socket, 3 both), and after each the sounds the game makes itself.  What is chosen is kept on the card
; =====================================================================
            include "../build/land.equ"
            org PACK
            jp title0
title0:     ld a,(s_go)
            or a
            jp nz,first             ; the first film of a new game is over
            ld hl,s_show
            ld a,(hl)
            inc a
            jr nz,.warm
            ld (hl),a               ; just switched on
            ld (s_dev),a
            ld (fret),a
            call svload
            call SAVEAT+9           ; (which way the sounds went the last time)
            ld a,(s_out)
            cp $06
            jr z,.warm
            cp $27
            jr z,.warm
            ld a,$21
            ld (s_out),a
.warm:      ld a,$09
            call set_rest
            ld hl,$FFFF
            ld (s_say),hl
            ld hl,fret              ; what was the last film, and how did it end?
            ld b,(hl)
            ld (hl),0
            ld a,(fclip)
            ld c,a
            cp FILM_OPEN
            jr c,.ours
            ld a,(s_dev)
            or a
            jp nz,dev
            jr show
.ours:
            ld hl,s_show
            ld a,(s_dev)            ; we came by the DEV menu, and the film or the game is over
            or a
            jr z,.nodev
            ld a,c
            cp FILM_SOUND0
            jp c,dev
            ld a,b
            or a
            jp z,dev
            jp sound
.nodev:     ld a,b
            cp 8                    ; CTRL and D
            jp z,dev
            or a
            jr z,show               ; none: we have just been switched on, or a game is over
            ld a,c
            cp FILM_SOUND0
            jr nc,sound
            ld a,b
            dec a
            jr nz,.key
            ld a,(hl)               ; it ran to its end: the next
            inc a
            cp SHOWN
            jr c,.n
            xor a
.n:         ld (hl),a
            jr show
.key:       ld a,c
            cp FILM_TITLE
            jr z,.go
            cp FILM_TITLEGO
            jr z,.go
            set 0,(hl)              ; from a story to the title
            jr show
.go:        ld a,b
            cp 4                    ; S
            jr z,test
            jr nc,show              ; (1, 2, 3 mean nothing here)
            cp 3                    ; N: a new game
            jp z,new
            call sv_peek
            jp c,new
            ld de,sv0               ; go on
            ld bc,sv1-sv0
            ldir
            ld a,1
            ld (s_go),a
            ld (s_show),a
            jp come
show:       ld a,(s_show)
            ld e,a
            ld d,0
            ld hl,SHOW
            add hl,de
            ld a,(hl)
            cp FILM_TITLE
            jr nz,.f
            call sv_peek            ; is there a game to go on with?
            ld a,FILM_TITLE
            jr c,.f
            ld a,FILM_TITLEGO
.f:         jp go_film
; ---- the sound test: the film for the way that is set
test:       ld a,(s_out)
            ld c,FILM_SOUND0
            cp $21
            jr z,.g
            inc c
            cp $06
            jr z,.g
            inc c
.g:         ld a,c
            jp go_film
; one of them has ended (B: how)
sound:      ld a,b
            dec a
            jr z,.own
            sub 4                   ; 1, 2, 3: another way
            jr c,.done
            ld e,a
            ld d,0
            ld hl,WAYS
            add hl,de
            ld a,(hl)
            ld (s_out),a
            ld a,$09
            call set_rest
            call svload
            call SAVEAT+6           ; (if the card will not take it, it lasts until the machine is switched off)
            jr test
.done:      ld a,(s_dev)
            or a
            jp nz,dev
            ld hl,s_show            ; space: the title
            set 0,(hl)
            jr show
.own:       ld a,SONG_HOME          ; the sounds the game makes itself, over the film's last picture: a tune ...
            call fanfare
            ld hl,OWN               ; ... and effects
.e:         ld a,(hl)
            inc hl
            cp 255
            jr z,test
            push hl
            call sfx
.p:         call pollfs
            jr z,.p
            call fxplay
            ld a,(fxp+1)
            or a
            jr nz,.p
            ld b,12
.q:         call pollkeep
            jr z,.q
            djnz .q
            pop hl
            jr .e
new:        ld hl,sv0
            ld de,sv0+1
            ld bc,sv1-sv0-1
            ld (hl),0
            ldir
            ld a,HEARTS0
            ld (s_hearts),a
            ld (s_most),a
            ld a,255
            ld (s_course),a
            ld a,1
            ld (s_tide),a
            ld (s_seen),a
            ld (s_go),a
            ld (s_show),a
            ld a,FILM_OPEN
            jp go_film
first:      ld hl,STARTAT
            ld (s_x),hl
            jp come
; the titles at the odd places
SHOW:       db FILM_ROPE,FILM_TITLE,FILM_MOORINGS,FILM_TITLE,FILM_HOWTO,FILM_TITLE
SHOWN       equ $-SHOW
WAYS:       db $21,$06,$27
OWN:        db FX_SWING,FX_HIT,FX_SPLASH,FX_PEARL,FX_CLANK,255
            include "dev.asm"
            assert $ <= PACK+PACKN*512
