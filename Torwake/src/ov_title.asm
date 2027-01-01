; TORWAKE: the title's overlay: the wandering view, the three books, the ending.  At $D000 before a game and after it
            include "../build/const.inc"
            include "../build/main.equ"
            org OVL
            jp title
            jp ending
            jp cutscene
; Left alone it shows a film with sound, then the view wanders over the land for a while, then the next film ...
WANDER      equ 480                 ; pictures of wandering between two films
title:      call joytest
            ld a,(fret)             ; back from a film in the middle of a game?
            or a
            jr z,.t
            ld a,(fslot)            ; (a film of the test menu's)
            cp 5                    ; (or 6: the sound's test screen)
            jr nc,.t
            ld a,(fclip)
            cp FILM_RIDE            ; (the bird has taken us somewhere)
            jp nc,back_in
            cp FILM_GREEN           ; (the flights belong to the title)
            jr nc,.t
            cp FILM_NIGHT+1
            jp nc,back_in
.t:         xor a
            ld (css),a
            ld (age),a
            ld (inside),a
            ld (dung),a             ; (we may have left from in there)
            ld hl,panhas            ; (the panel is empty)
            ld de,panhas+1
            ld bc,31
            ld (hl),$FF
            ldir
            ld a,(fslot)            ; a test is over: its menu again
            cp 5
            jp z,dev
            jp nc,tosound
            ld a,(slot)
            cp 3
            jp nc,dev
            ld hl,WANDER
            ld (tcount),hl
            ld hl,fret
            ld c,(hl)
            ld (hl),0
            ld a,(fclip)
            ld b,a
            ld a,c
            or a
            jr nz,.back
            ld (fclip),a
            ld a,3                  ; which way does the sound go?  (kept behind the books)
            ld (slot),a
            call sv_find
            jr c,.none
            ld de,10
            add hl,de
            ld a,(hl)
            ld (snd+1),a
.none:      xor a
            ld (slot),a
            ld b,a
            ld a,(muson)            ; here for the first time, or a game is over: the title film.  Without music no films
            or a
            jr z,.wander
            xor a
            jp go_film
.back:      ld a,b
            cp FILM_NIGHT           ; the night before is over: the game begins
            jr nz,.att
            ld a,(fslot)
            ld (slot),a
            xor a
            jp game
.att:       cp FILM_GREEN           ; whichever comes next: after each of the four a flight over the land, after that the next of the four
            jr nc,.fl
            add a,FILM_GREEN
            jr .nx
.fl:        sub FILM_GREEN-1
            cp FILM_NIGHT
            jr c,.nx
            xor a
.nx:        ld (fclip),a
            dec c                   ; the last one has run to its end: on
            jp z,go_film
            inc c
.wander:    ld a,b                  ; (another part of the land after each)
            and 3
            add a,a
            ld (tourn),a
            push bc
            ld hl,pan_title
            call panel_text
            call tour_next
            pop bc
            dec c                   ; 2: fire has ended it
            dec c
            jr z,.books
.frame:     call controls
            ld a,(pressed)
            bit 6,a                 ; W: from the beginning
            jp nz,title.none
            and 16
            jr z,.no
.books:     ld a,17
            call sfx
            call books
            jp nz,game
            ld a,(muson)            ; a new one begins the night before
            or a
            jr z,.still
            ld a,(slot)
            ld (fslot),a
            ld a,FILM_NIGHT
            jp go_film
.still:     call night
            xor a
            jp game
.no:        ld hl,(tcount)
            dec hl
            ld (tcount),hl
            ld a,h
            or l
            jr nz,.nt
            ld hl,WANDER
            ld (tcount),hl
            ld a,(muson)
            or a
            ld a,(fclip)
            jp nz,go_film
.nt:        call wander
            ld a,18                 ; (time for the tone)
            call tickpoll
            ld ix,A_LOGO
            ld b,4
            ld c,16
            call sprite
            ld hl,blink
            inc (hl)
            ld a,(hl)
            and 16
            jr z,.dark
            ld hl,BUF+47*32+10      ; a dark board, or the letters drown in a yellow path
            ld c,7
.bd:        ld b,12
.bl:        ld (hl),$AA
            inc hl
            djnz .bl
            ld de,20
            add hl,de
            dec c
            jr nz,.bd
            ld hl,t_press
            ld de,BUF+48*32+11
            call print
.dark:
            ld a,(blink)
            and 16
            ld a,40
            call nz,tickpoll
            call present
            ld a,(tuneno)           ; (for tests/music.py)
            or a
            jp z,.frame
            call playsong
            xor a
            ld (tuneno),a
            jp .frame
; Film A, with sound.  The player and its kernel come over the game, and it is this that ends when the film begins
go_film:    ld (fclip),a
            call tune_off
            call drop
.again:     xor a
            ld hl,PLAYU
            ld de,$8000
            ld b,2
            call r_load
            jr c,.again
            xor a
            ld hl,KERNU
            ld de,KERN_ORG
            ld b,8
            call r_load
            jr c,.again
            jp $8000
; ---------------------------------------------------------------- a film in the middle of a game
; The film takes all of the memory above the engine, but not the page the tunes are played from: there the game waits, all of it that is
; not on the card.  Film (fclip); when it is over the engine fetches the game again and comes to title, and that to back_in
GAMEN       equ varsend-sv0
            assert GAMEN <= 512
cutscene:   call tune_off
            ld a,(slot)
            ld (fslot),a
            ld hl,sv0
            ld de,songbuf
            ld bc,GAMEN
            ldir
            ld a,(fclip)            ; the colours of its last picture
            cp FILM_SLEEP+1
            ld a,0
            jr nz,.c
            ld a,$10
.c:         ld (css),a
            ld a,(fclip)
            jp go_film
back_in:    xor a
            ld (fret),a
            ld a,(fslot)
            ld (slot),a
            ld hl,songbuf
            ld de,sv0
            ld bc,GAMEN
            ldir
            ld hl,panhas            ; (the panel is empty)
            ld b,32
.p:         ld (hl),$FF
            inc hl
            djnz .p
            ld a,$FF                ; (the fire that ended it does nothing more)
            ld (held),a
            ld hl,fclip
            ld a,(hl)
            ld (hl),0
            cp FILM_RIDE
            jr nc,.on
            sub FILM_SLEEP
            jr nc,.end
.on:
            ld hl,play
            push hl
            ld a,(goto)             ; it was on the way out of a dungeon
            or a
            jp nz,travel
            call age_css
            ld a,255
            ld (entg),a
            call group
            call set_sheet
            call forget_solid
            call forget
            call lie_down
            call panel_make
            ld hl,redraw            ; the land's overlay over this one, then redraw, then play
            push hl
            ld a,1
            jp ov_load
.end:       push af                 ; an ending: its last picture stands, and the words come on it
            ld hl,VRAM              ; (in two blankings, or it snows)
            ld de,BUF
            call .half
            call .half
            ld hl,pan_night
            call panel_text
            pop af
            ld hl,m_under
            jr z,.say
            dec a
            ld hl,m_gone
            jr z,.say
            ld hl,m_maps
.say:       jp ending.words
.half:      call waitfs
            ld bc,VROWS*16
            ldir
            ret
; The land wanders by, with the tune of the place
wander:     call tour_move
            call c,tour_next
            call view
            ld a,(muson)
            or a
            jp z,tune_off
            ld a,(tourn)
            ld e,a
            ld d,0
            ld hl,TTUNES
            add hl,de
            ld a,(hl)
            jp tune_on
tcount:     dw 0

tour_next:  call drop
            ld a,(tourn)            ; from x, y; to x, y; which age
            ld l,a
            inc a
            cp TOURS
            jr c,.k
            xor a
.k:         ld (tourn),a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de               ; x 9
            ld de,TOUR
            add hl,de
            ld de,camx
            ld bc,4
            ldir
            ld de,tourx
            ld bc,4
            ldir
            ld a,(hl)
            ld (age),a
            ld b,a
            xor a
            srl b
            jr nc,.g
            ld a,$10
.g:         ld (css),a
            ld a,8
            ld (flash),a
            call set_sheet
            call forget_solid
            jp forget
; two dots and a row a picture.  C = there
tour_move:  ld hl,(camx)
            ld de,(tourx)
            ld b,0
            or a
            sbc hl,de
            jr z,.x
            inc b
            ld hl,(camx)
            jr c,.r
            dec hl
            dec hl
            jr .sx
.r:         inc hl
            inc hl
.sx:        ld (camx),hl
.x:         ld a,(blink)
            and 1
            ret nz
            ld hl,(camy)
            ld de,(toury)
            or a
            sbc hl,de
            jr z,.y
            inc b
            ld hl,(camy)
            jr c,.d
            dec hl
            jr .sy
.d:         inc hl
.sy:        ld (camy),hl
.y:         ld a,b
            or a
            ret nz
            scf
            ret

; The land under the view, from the card if need be, into BUF
; DE pictures from unit HL on; fire ends them
film:       push de
            push hl
            xor a
            call read_unit
            call controls
            call present
            pop hl
            pop de
            inc hl
            ld a,(pressed)
            and 16
            ret nz
            dec de
            ld a,d
            or e
            jr nz,film
            ret
; the night before, for whoever has turned the music off: no sound
night:      call drop
            xor a
            ld (css),a
            ld hl,pan_night
            call panel_text
            ld hl,NIGHTU
            ld de,NIGHTN
            jp film
; ================================================================ how it ends: at its brow, with all of the lullaby
ending:     call drop
            xor a
            ld (pick),a
            ld (played),a
.frame:     call controls
            call slab
            ld hl,t_how
            ld de,BUF+21*32+1
            call print
            ld b,0
            ld de,BUF+29*32+2
.l:         push bc
            push de
            ld a,(pick)
            cp b
            jr nz,.nc
            ld a,(blink)
            inc a
            ld (blink),a
            and 8
            jr z,.nc
            push bc
            ld a,G_HEART
            call glyph
            ld a,G_HEART+1
            call glyph
            pop bc
.nc:        pop de
            push de
            inc de
            inc de
            inc de
            ld a,b
            add a,a
            ld c,a
            ld b,0
            ld hl,ANSWERS
            add hl,bc
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call print
            pop hl
            ld bc,6*32
            add hl,bc
            ex de,hl
            pop bc
            inc b
            ld a,b
            cp 4
            jr c,.l
            call present
            ld a,(played)
            or a
            jr nz,.pl
            inc a
            ld (played),a
            ld a,S_TITLE
            call playsong
            ld a,$FF                ; (the fire that ends it answers nothing)
            ld (held),a
            xor a
            ld (pressed),a
.pl:        ld a,(pressed)
            ld b,a
            ld hl,pick
            bit 0,b
            jr z,.nu
            ld a,(hl)
            or a
            jr z,.nu
            dec (hl)
.nu:        bit 1,b
            jr z,.nd
            ld a,(hl)
            cp 3
            jr z,.nd
            inc (hl)
.nd:        bit 4,b
            jp z,.frame
            ld a,17
            call sfx
            ld a,(pick)
            cp 3
            jr nz,.sure
            ld hl,(hy)              ; not yet: a few steps back
            ld de,12
            add hl,de
            ld (hy),hl
            jp set_sheet
.sure:      call view
            call draw_hero
            ld a,(pick)
            ld hl,m_end
            or a
            jr z,.told
            ld hl,m_gently
            dec a
            jr z,.told
            ld hl,m_badly
.told:      call message
            ld a,(pick)
            ld b,a
            ld a,(muson)            ; with sound, or as it was before there was any
            or a
            jr z,.silent
            ld a,b
            add a,FILM_SLEEP
            ld (fclip),a
            jp cutscene
.silent:    call drop
            ld a,(pick)
            or a
            jr z,.sleep
            dec a
            jr nz,.bad
            ld a,$10
            ld hl,SEAU
            ld de,SEAN
            call .show
            ld a,S_GREEN
            ld hl,m_gone
            jr .fin
.bad:       xor a
            ld hl,BADU
            ld de,BADN
            call .show
            ld a,S_GREY
            ld hl,m_maps
            jr .fin
.show:      ld (css),a
            push hl
            push de
            ld hl,pan_night
            call panel_text
            pop de
            pop hl
            jp film
.sleep:     xor a
            ld (age),a
            ld (css),a
            ld (inside),a
            ld hl,pan_night
            call panel_text
            ld hl,FARU+FARN-1       ; back out from its face, in the Green Age, asleep
            ld b,FARN-33
.f:         push bc
            push hl
            xor a
            call read_unit
            pop hl
            push hl
            ld hl,t_sleeps
            ld de,BUF+49*32+3
            call print
            call present
            pop hl
            dec hl
            pop bc
            djnz .f
            ld a,S_TITLE
            ld hl,m_under
.fin:       push hl                 ; the last picture stands, and a tune
            call playsong
            pop hl
.words:     call message
            ld hl,m_fin
            call message
            ld a,(lvl)
            cp 3
            ld hl,m_whole
            call nc,message
            jp attract
pick:       db 0
played:     db 0
ANSWERS:    dw t_ans0,t_ans1,t_ans2,t_ans3

; ================================================================ the panel
; ================================================================ which book?  Over the wandering view
books:      xor a
            ld (devn),a
            ld a,2
.s:         ld (slot),a
            call sv_find
            ld b,0
            ld c,b
            jr c,.none
            ld de,10+(lifemax-sv0)
            add hl,de
            ld b,(hl)
            ld de,quest-lifemax
            add hl,de
            ld c,(hl)
            ld de,notes-quest       ; and one more for each part of the lullaby
            add hl,de
            ld a,(hl)
.pc:        srl a
            jr nc,.pz
            inc c
.pz:        or a
            jr nz,.pc
.none:      ld a,(slot)
            add a,a
            ld e,a
            ld d,0
            ld hl,bookinfo
            add hl,de
            ld (hl),b
            inc hl
            ld (hl),c
            ld a,(slot)
            sub 1
            jr nc,.s
            xor a
            ld (slot),a
            ld (sure),a
.frame:     call controls
            call wander
            call .board
            call present
            call devkeys
            ld hl,sure
            ld a,(pressed)
            bit 6,a                 ; W: back to the title, from the beginning
            jr z,.nw
            pop hl
            jp title.none
.nw:        and $1F
            jr z,.r
            ld (hl),0
.r:         ld a,(pressed)
            bit 0,a
            jr z,.nu
            ld a,(slot)
            sub 1
            jr c,.nu
            ld (slot),a
.nu:        ld a,(pressed)
            bit 1,a
            jr z,.nd
            ld a,(slot)
            inc a
            cp 3
            jr nc,.nd
            ld (slot),a
.nd:        ld a,(pressed)
            bit 5,a
            jr z,.ne
            call .info
            ld a,(hl)
            or a
            jr z,.ne
            ld hl,sure
            inc (hl)
            ld a,(hl)
            cp 2
            jr c,.ne
            ld (hl),0
            call .info
            ld (hl),0
            call drop
            call sv_erase
.ne:        ld a,(pressed)
            and 16
            jr z,.frame
            call .info
            ld a,(hl)
            or a
            ret                     ; NZ = go on with it
.info:      ld a,(slot)
            add a,a
            ld e,a
            ld d,0
            ld hl,bookinfo
            add hl,de
            ret
.board:     call slab
            ld hl,t_books
            ld de,BUF+21*32+1
            call print
            ld b,0
            ld de,BUF+29*32+2
.l:         push bc
            push de
            ld a,(slot)
            cp b
            jr nz,.nc
            ld a,(blink)
            inc a
            ld (blink),a
            and 8
            jr z,.nc
            push bc
            ld a,G_HEART
            call glyph
            ld a,G_HEART+1
            call glyph
            pop bc
.nc:        pop de
            push de
            inc de
            inc de
            inc de
            ld a,b
            inc a
            push bc
            call glyph
            pop bc
            inc de
            inc de
            ld a,b
            add a,a
            ld c,a
            ld b,0
            ld hl,bookinfo
            add hl,bc
            ld a,(hl)
            or a
            jr nz,.used
            ld hl,t_new
            call print
            jr .nl
.used:      push hl
            call glyph
            pop hl
            push hl
            ld a,G_HEART
            call glyph
            ld a,G_HEART+1
            call glyph
            pop hl
            inc de
            inc hl
            ld a,(hl)
            add a,a
            ld c,a
            ld b,0
            ld hl,CHAPTERS
            add hl,bc
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call print
.nl:        pop hl
            ld bc,7*32
            add hl,bc
            ex de,hl
            pop bc
            inc b
            ld a,b
            cp 3
            jr c,.l
            ld hl,t_erase
            ld a,(sure)
            or a
            jr z,.k
            ld hl,t_sure
.k:         ld de,BUF+50*32+1
            jp print
slab:       ld hl,BUF+18*32
            ld de,BUF+18*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld hl,BUF+19*32
            ld de,BUF+19*32+1
            ld bc,37*32-1
            ld (hl),$AA
            ldir
            ret
; ================================================================ the test menu: D, E, V at the books (tools/dev.py has its pages)
; A test is a game in no book: slot 3, or 4 if its hearts never end.  sv_save writes nothing then, and X (controls) comes back here
RECN        equ 14                  ; what a test is: name (2)  kind  age  x (2)  y (2)  quest ages notes got planted hearts; of a film only its name
; its kind: 0 on the land   1 to 5 in at that dungeon's door   (+ 128 on the second page: before its guardian)
devkeys:    ld a,($68FD)            ; S
            and 2
            jr z,tosound
            ld hl,devn              ; at the books, each picture: the next letter?
            ld a,(hl)
            or a
            ld a,($68FD)            ; D
            jr z,.d
            dec (hl)
            jr z,.e
            inc (hl)
            ld a,($68FB)            ; V
            and 32
            ret nz
            jr dev
.e:         inc (hl)
            ld a,($68FE)            ; E
.d:         and 8
            ret nz
            inc (hl)
            ret
tosound:    ld a,8
            ld hl,OVL
            push hl
            jp ov_load
dev:        ld sp,STACK
            call drop
            call tune_off
            xor a
            ld (slot),a
            ld (fslot),a
            ld (fret),a
            dec a
            ld (held),a             ; (the fire that brought us here chooses nothing)
            ld hl,pan_dev
            call panel_text
.frame:     call controls
            call .draw
            call present
            ld a,(pressed)
            ld c,a
            ld hl,devline
            bit 0,c
            jr z,.nu
            ld a,(hl)
            or a
            jr z,.nu
            dec (hl)
.nu:        bit 1,c
            jr z,.nd
            call .page
            inc hl
            inc hl
            inc hl
            inc hl
            ld a,(devline)
            inc a
            cp (hl)
            jr nc,.nd
            ld (devline),a
.nd:        ld a,(devpage)
            bit 2,c
            jr z,.nl
            sub 1
            jr nc,.turn
            ld a,DEVN-1
            jr .turn
.nl:        bit 3,c
            jr z,.nr
            inc a
            cp DEVN
            jr c,.turn
            xor a
.turn:      ld (devpage),a
            xor a
            ld (devline),a
.nr:        bit 5,c
            jr z,.nh
            ld a,(devlife)
            xor 1
            ld (devlife),a
.nh:        bit 6,c
            jp nz,attract
            bit 4,c
            jr z,.frame
            ld a,(devpage)
            sub DEVFILMS
            jr c,.go
            ld b,a                  ; a film, and then here again: a mark in fslot, for (slot) is lost
            add a,a
            add a,a
            add a,b
            ld hl,devline
            add a,(hl)
            ld hl,fslot
            ld (hl),5
            jp go_film
.go:        ld a,(devline)
            call .rec
            inc hl
            inc hl
            jp devgo
.page:      ld a,(devpage)
            ld e,a
            add a,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,DEVPAGES
            add hl,de
            ret
.rec:       push af                 ; line A of this page -> HL its record
            call .page
            inc hl
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            pop af
            ld de,RECN
            push af
            ld a,(devpage)
            cp DEVFILMS
            jr c,.r0
            ld e,2
.r0:        pop af
            or a
.r:         ret z
            add hl,de
            dec a
            jr .r
.draw:      ld hl,BUF
            ld de,BUF+1
            ld bc,56*32-1
            ld (hl),$AA
            ldir
            call .page
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld de,BUF+1*32+1
            call print
            call .page
            inc hl
            inc hl
            inc hl
            inc hl
            ld b,(hl)
            ld c,0
            ld de,BUF+8*32+2
.l:         push bc
            push de
            ld a,(devline)
            cp c
            jr nz,.nc
            ld a,G_HEART
            call glyph
            ld a,G_HEART+1
            call glyph
.nc:        pop de
            pop bc
            push bc
            push de
            ld a,c
            call .rec
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            pop de
            push de
            inc de
            inc de
            inc de
            call print
            pop hl
            ld bc,6*32
            add hl,bc
            ex de,hl
            pop bc
            inc c
            djnz .l
            ld hl,t_real
            ld a,(devlife)
            or a
            jr z,.h
            ld hl,t_endless
.h:         ld de,BUF+44*32+1
            call print
            ld hl,t_dkeys
            ld de,BUF+50*32+1
            jp print
; Into the test at HL (its kind)
devgo:      push hl
            ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            pop hl
            ld a,(devlife)
            add a,3
            ld (slot),a
            ld a,(hl)
            ld (restin),a
            inc hl
            ld a,(hl)
            ld (restage),a
            inc hl
            ld de,restx
            ld c,4
.xy:        ld a,(hl)
            ld (de),a
            inc hl
            inc de
            dec c
            jr nz,.xy
            ld de,quest
            ldi
            ld de,ages
            ldi
            ld de,notes
            ldi
            ld de,got
            ldi
            ld de,planted
            ldi
            ld de,lifemax
            ldi
            ld de,play              ; (what follows, last first; this overlay goes under)
            push de
            ld de,redraw
            push de
            ld a,(quest)
            cp ASLEEP
            jr c,.early
            ld a,7                  ; the stones are cracked, the lookouts known, the blade is keen, there is honey
            ld (told),a
            ld a,15
            ld (seen),a
            ld a,1
            ld (edge),a
            inc a
            ld (honey),a
.early:     ld a,255
            ld (entg),a
            ld a,(devpage)
            dec a
            jr nz,.go
            ld a,(restin)           ; all of that dungeon is done, but for its guardian
            dec a
            add a,a
            add a,a
            ld c,a
            add a,a
            ld e,a
            ld d,0
            ld hl,DEVDONE
            add hl,de
            push hl
            ld hl,dbits
            ld b,d
            add hl,bc
            ex de,hl
            pop hl
            ld bc,4
            ldir
            ld de,.bx+1             ; and we stand at the gate of its room, not at the door
            ldi
            ldi
            ld de,.by+1
            ldi
            ldi
            ld hl,.at               ; (from where the tunes are played: there is none now)
            ld de,songbuf
            ld bc,.go-.at
            ldir
            ld hl,woken
            push hl
            ld hl,songbuf
            push hl
            jr .go2
.at:
.bx:        ld hl,0
            ld (hx),hl
.by:        ld hl,0
            ld (hy),hl
            ret
.go:
.go2:       ld a,$FF
            ld (held),a
            jp wake
devn:       db 0
sure:       db 0
bookinfo:   ds 6
            include "../build/dev.inc"
            include "../build/art_title.inc"
phase:      dw phase
ovend:
