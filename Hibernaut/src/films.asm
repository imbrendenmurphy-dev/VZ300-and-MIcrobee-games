; The films, seen from the engine.  player.asm shows them; it lies over BUF, its kernel over the game, its buffer over the overlay.
; A = is there a game to go on with?  Comes back only if no film can be shown (A = 0), or, after all has been loaded again and OM_TITLE entered anew,
; with what was chosen there: A = 1 go on, 2 a new game
films:      ld (filmsv),a
            ld hl,filmres
            ld a,(hl)
            ld (hl),0
            cp 3                    ; back from the sound screens
            jr nz,.no
            call out_save
            xor a
.no:        or a
            ret nz
            ld a,(rmode)            ; the kernel reads as fast as the fastest loop: where that one fails there is no film
            ld hl,nofilm
            or (hl)
            ld a,0
            ret nz
            ld hl,FPLAYU
            ld de,BUF
            ld b,1
            call r_load
            ld a,0
            ret c
films_go:   ld a,(filmat)
            jp BUF
films_back: ld sp,STACK
            call snd_reset
            call gen_blit
            xor a
            ld (musong),a
            ld (blp),a
            ld (ovl),a
            ld (fan),a
            ld hl,panhas
            ld b,32
.p:         ld (hl),$FF
            inc hl
            djnz .p
            jp game_load
filmres:    db 0
filmsv:     db 0
filmat:     db 0                    ; which clip first
nofilm:     db 0                    ; 1: the card was late all the time
; An empty panel
blank:      ld hl,panwant
            ld b,32
.b:         ld (hl),G_SP
            inc hl
            djnz .b
            ret
