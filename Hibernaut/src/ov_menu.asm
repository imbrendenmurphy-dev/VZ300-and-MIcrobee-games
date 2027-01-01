; =====================================================================
; The title, the saved game, the endings.  Loaded over the solid ground when one of them is wanted.
; =====================================================================
            include "../build/main.inc"
            org COLL
            jp title
            jp save_it
            jp ending

; ================================================================ the title: the view wanders through the whole ark
title:      ld sp,STACK
            call joytest
            xor a
            ld (tourn),a
            ld (shake),a
            ld (absent),a
            ld (zone),a
            ld (hintwas+1),a
            ld (logow),a
            ld (choice),a
            ld h,a
            ld l,a
            ld (filmcap),hl
            call sv_find            ; is there a game to go on with?
            ld a,0
            jr c,.none
            inc a
.none:      ld (saved),a
            call films
            dec a
            jp z,goon
            dec a
            jp z,woken
            ld a,S_TITLE
            call set_song
            ld hl,pan_title
            call panel_text
            call out_name
            call tour_next
.frame:     call controls
            ld a,(saved)
            or a
            jr z,.one
            ld a,(pressed)
            and $4F
            jr z,.one
            ld a,(choice)
            xor 1
            ld (choice),a
            ld a,F_GLANCE
            call sfx
.one:       ld a,(pressed)
            and $30
            jr nz,.go
            call tour_move
            call c,tour_next
            call view
            ld ix,LOGO
            ld b,4
            ld c,12
            call sprite
            ld hl,blink
            inc (hl)
            ld a,(saved)
            or a
            jr nz,.two
            call board
            ld a,(blink)
            and 16
            ld hl,t_press
            ld de,BUF+44*32+11
            call nz,print
            jr .show
.two:       call board
            ld hl,t_cont
            ld de,BUF+41*32+12
            call print
            ld hl,t_new
            ld de,BUF+47*32+12
            call print
            ld a,(blink)
            and 8
            jr z,.show
            ld a,(choice)
            or a
            ld de,BUF+41*32+10
            jr z,.mark
            ld de,BUF+47*32+10
.mark:      ld a,G_GT
            call glyph
.show:      call present
            jp .frame
.go:        ld a,F_FOUND
            call sfx
            ld a,(saved)
            or a
            jr z,new
            ld a,(choice)
            or a
            jr nz,new
goon:       call wipe               ; ---- go on
            call sv_find
            jr c,new
            ld de,10
            add hl,de
            ld de,sv0
            ld bc,sv1-sv0
            ldir
            ld a,(warms)            ; (the race, once begun, goes on from the last hearth)
            ld a,$FF
            ld (BUF+1792),a
            jp begin
woken:      call clean              ; (the film of the waking has been shown)
            jr new.told
; a dark board: words would drown in what goes by
board:      ld hl,BUF+39*32+9
            ld b,15
.b:         push bc
            push hl
            ld b,14
.bb:        ld (hl),$AA
            inc hl
            djnz .bb
            pop hl
            ld de,32
            add hl,de
            pop bc
            djnz .b
            ret
clean:      call wipe
            ld a,LIFE
            ld (lifemax),a
            ld hl,STARTX
            ld (restx),hl
            ld hl,STARTY
            ld (resty),hl
            ret
new:        call clean
            call drop               ; the opening: the ark goes by, in the dark
            ld a,$10
            ld (css),a
            call blank
            ld a,S_OPENING
            call set_song
            ld hl,m_open0
            ld (filmcap),hl
            ld hl,FILM0
            ld bc,(FILM0N/3)*256+2
            call film
            jr c,.told
            ld hl,m_open1
            ld (filmcap),hl
            ld hl,FILM0+FILM0N/3
            ld bc,(FILM0N/3)*256+2
            call film
            jr c,.told
            ld hl,m_open2
            ld (filmcap),hl
            ld hl,FILM0+FILM0N/3*2
            ld bc,(FILM0N/3)*256+2
            call film
.told:      ld hl,0
            ld (filmcap),hl
            ld hl,m_keys            ; two things to say once we are there
            ld de,BUF+1793
            ld bc,pmend-m_keys
            assert pmend-m_keys < 255
            ldir
            xor a
            ld (BUF+1792),a
            jp begin
; A clean slate
wipe:       ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            ret
tour_next:  ld a,(tourn)            ; which region, which ark, from x, y; to x, y
            ld l,a
            inc a
            cp NTOURS
            jr c,.k
            xor a
.k:         ld (tourn),a
            ld h,0
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de               ; x 10
            ld de,TOUR
            add hl,de
            ld a,(hl)
            ld (region),a
            inc hl
            ld a,(hl)
            ld (warm),a
            inc hl
            ld de,camx
            ld bc,4
            ldir
            ld de,tourx
            ld bc,4
            ldir
            xor a
            ld (broken),a
            ld a,8
            ld (flash),a
            call set_ark
; The logo's light dots are 0 in the cold, 1 in the warm
            ld a,(warm)
            ld hl,logow
            cp (hl)
            ret z
            ld (hl),a
            ld hl,LOGO+5
            ld b,0
            ld de,26*18
.l:         ld c,(hl)               ; the mask, 11 where it is clear
            inc hl
            ld a,(warm)
            or a
            ld a,(hl)
            jr z,.cold
            cpl
            rrca
            or $AA                  ; a dot whose high bit is 0 ...
            xor $AA
            ld b,a
            ld a,c
            cpl
            and b                   ; ... and which is not clear
            or (hl)
            jr .put
.cold:      cpl
            rrca
            and $55
            cpl
            and (hl)
.put:       ld (hl),a
            inc hl
            dec de
            ld a,d
            or e
            jr nz,.l
            ret

; ================================================================ an ending
ending:     call drop
            xor a
            ld (absent),a
            ld (zone),a
            call blank
            ld a,(endno)
            ld b,a
            add a,a
            add a,b
            add a,a
            add a,b                 ; x 7
            ld e,a
            ld d,0
            ld hl,ENDS
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            push hl
            push de
            push af
            ld a,(endno)            ; the one who sleeps on stays in the cold
            cp 1
            ld a,$10
            jr z,.css
            xor a
.css:       ld (css),a
            ld a,S_HOME
            call set_song
            pop bc                  ; B = half of its pictures
            pop de
            pop hl
            push hl
            push bc
            push de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (filmcap),hl
            pop hl
            push hl
            ld c,3
            call film
            pop hl
            pop bc
            ld e,b
            ld d,0
            add hl,de
            pop de
            push hl
            ex de,hl
            inc hl
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (filmcap),hl
            pop hl
            ld c,3
            call film
            call tally              ; THE END, and how it was; over what we have just seen, again and again
            ld hl,t_tally
            ld (filmcap),hl
.end:       ld a,(endno)
            add a,a
            ld e,a
            ld d,0
            ld hl,LASTS
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld bc,60*256+3
            call film
            jr nc,.end
            jp title

; ================================================================ the saved game
save_it:    call sv_save
            ret nc
            ld hl,t_nosave          ; the card did not take it
            ld de,panwant+18
            ld bc,14
            ldir
            ld a,75
            ld (noticet),a
            ret

logow:      db 0
choice:     db 0
saved:      db 0
            include "tally.asm"
            include "../build/menu.inc"
phase:      dw phase
