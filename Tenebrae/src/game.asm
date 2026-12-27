; =====================================================================
;  The game: Ilse, those who live here, and the bell.
;  Places are 16-bit x (dots, even) and y (rows).  Somebody's place is the middle of their feet; y is the first row under them, so on a floor it is the floor's own.
; =====================================================================
; one of them: 0 kind (0 nobody, 1 bones, 2 a bat, 3 a lamp overhead, 4 a puff, 5 a heart, 6 wax, 7 a guard, 8 a singer)  1 x  3 y  5 time  6 life  7 way  8 hurt  9 more
ESIZE       equ 11                  ; (10: it is on the list of those near the view)
TALL        equ 15                  ; how high we are, standing and curled up
SMALL       equ 11
RUNV        equ 4                   ; dots a picture.  The streaming keeps up with 8 across, 6 down, or 4 and 6 at once: see CONCEPT.md
JUMPV       equ $FA40               ; -5.75 rows a picture (8.8)
JUMP2       equ $FB00               ; the second one
GRAV        equ $0098
FALLV       equ $0600

game_start: ld hl,POSE              ; what a drawing begins with: cells, rows; the shift is worked out in pose
            ld (hl),6
            inc hl
            ld (hl),17
            inc hl
            ld b,3
.h:         ld (hl),0
            inc hl
            djnz .h
            ld a,$09                ; the panel's ground, in one blanking
            ld (LATCH),a
            call waitfs
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,31
            ld (hl),$55             ; a line, then all dark
            ldir
            inc hl
            inc de
            ld bc,223
            ld (hl),$AA
            ldir
            call joytest
            xor a                   ; the opening, and then the title
            jp title.first
; Film A of ov_show.asm, which lies where the solid ground was, and works where the drawings were (set_ark fetches them again)
film:       push af
            call drop
            ld a,$FF
            ld (castwas),a
.again:     ld hl,SHOWU
            xor a
            ld de,COLL
            ld b,2
            call r_load
            jr c,.again
            pop af
            jp COLL
tale:       ld hl,SCENEU
            xor a
            ld de,COLL
            ld b,2
            call r_load
            jr c,tale
            ret

view:       call prefetch
            call fetch
            call complete
            jp copyview
; Nothing may be on its way when we want something else
drop:       xor a
            ld (asked),a
            ld (p_half),a
            jp quiet
; The other ark: its colours, its drawings, its everybody; the view is forgotten
set_ark:    call drop
            call herself
.again:     ld a,(warm)
            or a
            ld hl,ARTU
            jr z,.c
            ld hl,ARTU+NART
.c:         xor a
            ld a,$FF
            ld (castwas),a
            xor a
            ld de,ART+CASTART
            ld b,NART               ; (it reaches a little into COLL)
            call r_load
            jr c,.again
            call dress
            jr c,.again
            ld a,(warm)
            rrca                    ; 1 -> $10
            rrca
            rrca
            rrca
            ld (css),a
            call load_arm
            jr c,.again
            call set_sheet
            call forget_solid
            jp forget
; The wing she is in: who lives there, what lies about, what moves in its walls, what is said there.  2K off the card, by way of BUF, whenever she comes into another
zone_here:  call drop
.again:     ld a,(hx+1)             ; 1024 dots across
            rrca
            rrca
            and 3
            ld c,a
            ld hl,(hy)              ; 384 rows down
            ld de,385
            or a
            sbc hl,de
            jr c,.r
            set 2,c
            ld de,384
            sbc hl,de
            jr c,.r
            ld a,c
            xor 12
            ld c,a
.r:         ld a,c
            ld (zslot),a
            ld l,a
            ld a,(warm)
            or a
            ld a,l
            jr z,.c
            add a,12
.c:         ld l,a
            ld h,0
            ld de,ZONEU
            add hl,de
            xor a
            ld de,BUF
            ld b,1
            call r_load
            jr c,.again
            ld hl,BUF
            ld de,ents
            ld bc,ENTS*ESIZE
            ldir
            ld de,ZONE
            ld bc,ZLEN
            ldir
            ld hl,(z_live)
            ld (sh_live),hl
            ld hl,nearl
            ld (nearp),hl
            ld hl,ents
            ld (scan),hl
            ld h,0
            ld l,h
            ld (hintwas),hl
            xor a
            ld (itvis),a
            ld (atbed),a
            ld (fl_at),a
            ld a,$FF                ; (an old hint is of no use)
            ld (hintwas+1),a
            call cast_in
            ld a,(z_song)
            call set_song
; What is in the way?  1 = yes: ice, a cracked wall, bars, the veil
gates:      ld hl,broken
            ld a,(z_crid)
            add a,l
            ld l,a
            jr nc,.nc
            inc h
.nc:        ld a,(hl)
            xor 1
            ld (gate+1),a
            ld a,(got)              ; smoke goes through bars
            rrca
            rrca
            cpl
            and 1
            ld (gate+2),a
            ld a,(warm)
            or a
            ld b,1
            jr z,.v
            ld a,(candles)
            cp NINE
            jr c,.v
            dec b
.v:         ld a,b
            ld (gate+3),a
            ld a,(hound)            ; thorns
            xor 1
            ld (gate+4),a
            ret
gate:       db 1,1,1,1,1
; Those who live here, unless they are here already: their drawings to ART, their minds to CASTCODE.  6K, by way of BUF
cast_in:    ld a,(z_cast)
            ld hl,castwas
            cp (hl)
            ret z
            ld (hl),a
.again:     ld a,(warm)
            or a
            ld a,(z_cast)
            jr z,.c
            add a,NCAST
.c:         ld l,a
            add a,a
            add a,l
            ld l,a
            ld h,0
            ld de,CASTU
            add hl,de
            push hl
            xor a
            ld de,ART
            ld b,2
            call r_load
            pop hl
            jr c,.again
            inc hl
            inc hl
            xor a
            ld de,BUF
            ld b,1
            call r_load
            jr c,.again
            ld hl,BUF
            ld de,ART+4096
            ld bc,CASTART-4096
            ldir
            ld de,CASTCODE
            ld bc,CASTLEN
            ldir
            ret
castwas:    db $FF
; Has she gone over into another wing?  (Sixteen dots or rows further than its edge, or she could stand there and change it at every step.)  C = yes
zone_left:  ld a,(z_x0)             ; x 64
            ld h,a
            ld l,0
            srl h
            rr l
            srl h
            rr l
            ex de,hl
            ld hl,(hx)
            ld bc,16
            add hl,bc
            or a
            sbc hl,de
            ld de,1024+32
            call .in
            ret c
            ld a,(z_y0)             ; x 32
            ld h,a
            ld l,0
            srl h
            rr l
            srl h
            rr l
            srl h
            rr l
            ex de,hl
            ld hl,(hy)
            add hl,bc
            or a
            sbc hl,de
            ld de,384+32
.in:        or a
            sbc hl,de
            ccf
            ret

; Her poses for this castle, 10K, into the DOS's own bank of RAM at $4000 (port $37 = 1), which nothing else uses.  By way of COLL, 2K at a time.  C = the card failed
dress:      ld a,$FF
            ld (posewas),a
            ld a,(warm)
            or a
            ld hl,POSEU
            jr z,.c
            ld hl,POSEU+5
.c:         ld de,$4000
            ld b,5
.u:         push bc
            push hl
            push de
            xor a
            ld de,COLL
            ld b,1
            call r_load
            pop de
            pop hl
            pop bc
            ret c
            push hl
            push bc
            ld hl,COLL
            ld bc,2048
            ld a,1                  ; (we run at $9000, the stack is at $7FF0: both stay)
            out ($37),a
            ldir
            ld a,3
            out ($37),a
            pop bc
            pop hl
            inc hl
            djnz .u
            ld a,(warm)             ; and the hound's, 2K
            add a,LOW(HOUNDU)
            ld l,a
            ld h,HIGH(HOUNDU)
            xor a
            ld de,BUF
            ld b,1
            call r_load
            ret c
            call h_keep
            ld hl,BUF+14*HPOSEN     ; there it lies asleep, until she takes it
            ld de,HSLEEP
            ld bc,HSLEEPN
            ldir
            or a
            ret
; Pose A, ready at POSE; fetched only when it is another than last time.  Each lies there twice, the second time two dots further along: only the one we need
pose:       add a,a
            ld c,a
            ld a,(camx)
            ld hl,hx+0
            xor (hl)
            rrca
            cpl
            and 1
            or c
            ld hl,posewas
            cp (hl)
            ret z
            ld (hl),a
            add a,a
            ld e,a
            ld d,0
            ld hl,POSETAB
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,20
            call tickpoll
            ld de,POSE+5
            ld bc,POSEN
            ld a,1
            out ($37),a
            jp LDIS                 ; (LDI, POSEN times: a quarter quicker than LDIR)
pose_back:
            ld a,3
            out ($37),a
            ld a,20
            jp tickpoll

LDIS:       include "../build/ldis.inc"
            jp pose_back

; ================================================================ the title: all of it is streamed (ov_show.asm, tools/show.py)
title:      ld a,1
.first:     ld sp,STACK
            push af
            call joytest
            xor a
            ld (shake),a
            ld (choice),a
            call drop
            call set_song0
            call menus              ; is there a game to go on with?
            call COLL+9
            sbc a,a
            inc a
            ld (saved),a
            pop af
            or a                    ; switched on: where did the sound go last time?
            jr nz,.known
            push af
            ld a,(saved)
            or a
            jr z,.new
            ld de,10+svout-sv0
            add hl,de
            ld a,(hl)
            cp 3
            jr nc,.new
            ld (sndout),a
            call set_out
.new:       pop af
.known:
            call film
            dec a
            jp z,go_on
            dec a
            jp z,back_there         ; (tester.asm)
            dec a
            jr z,sounds
            jp new_game

; Where the sound goes (ov_sound.asm), and what an orchestra is like there.  It is written into the saved game, if there is one
sounds:     ld a,(sndout)
            ld (outwas),a
.again:     call drop
            ld hl,SOUNDU
            xor a
            ld de,COLL
            ld b,2
            call r_load
            jr c,.again
            call COLL
            or a
            jr z,.done
            ld a,7
            call film
            jr .again
.done:      ld a,(sndout)
            ld hl,outwas
            cp (hl)
            jr z,.back
            call menus
            call COLL+15
.back:      call wipe
            jp title
outwas:     db 0
sndrow:     db 0
; A = 0 the speaker, 1 the tape socket, 2 both
set_out:    ld hl,.bits-3
            ld de,3
            inc a
            ld b,a
.o:         add hl,de
            djnz .o
            ld de,snd_m
            ld bc,3
            ldir
            ret
.bits:      db $21,$20,$01, $06,$06,$06, $27,$26,$07 ; (a VZ300's tape socket hears bit 2 only: write both bits or none)

; (tdx) dots and (tdy) rows a picture towards (tourx), (toury).  C = there
tour_by:    ld (tdx),a              ; A, B = how fast
            ld a,b
            ld (tdy),a
            ld c,0
            ld hl,(tourx)
            ld de,(camx)
            ld a,(tdx)
            call .axis
            ld (camx),de
            ld (camdx),a
            ld hl,(toury)
            ld de,(camy)
            ld a,(tdy)
            call .axis
            ld (camy),de
            ld (camdy),a
            ld a,c
            or a
            ret nz
            scf
            ret
.axis:      ld b,a                  ; DE goes to HL by B at most.  -> A = which way; C is counted up if it moved
            or a
            sbc hl,de
            jr z,.at
            inc c
            jr c,.neg
            ld a,h
            or a
            jr nz,.far
            ld a,l
            cp b
            jr nc,.far
            ld b,l
.far:       ld l,b
            ld h,0
            add hl,de
            ex de,hl
            ld a,b
            ret
.neg:       ld a,h
            inc a
            jr nz,.farn
            ld a,l
            neg
            jr z,.farn
            cp b
            jr nc,.farn
            ld b,a
.farn:      ex de,hl
            ld e,b
            ld d,0
            or a
            sbc hl,de
            ex de,hl
            ld a,b
            neg
            ret
.at:        xor a
            ret

            include "tester.asm"

; ================================================================ a game
menus:      ld hl,MENUU             ; the map, the Librarian, the saved game: they lie where the solid ground was
            xor a
            ld de,COLL
            ld b,2
            call r_load
            jr c,menus
            ret
go_on:      call drop
            call wipe
            call menus
            call COLL+12
            jr c,new_game
            call set_ark
            call wake
            ld a,8
            ld (flash),a
            call redraw
            jp play
wipe:       ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            ret
new_game:   ld a,3                  ; how it began
            call film
            call drop
            call wipe
            xor a
            ld (warm),a
            ld a,LIFE
            ld (lifemax),a
            ld a,1
            ld (arms),a
            ld hl,10
            ld (need),hl
            ld hl,STARTX
            ld (restx),hl
            ld hl,STARTY
            ld (resty),hl
            call set_ark
            call wake
            ld a,8
            ld (flash),a
            call redraw
            ld hl,m_keys
            call message
            call redraw
            ld hl,m_start
            call message
play:       ld a,(tuneoff)
            xor 1
            ld (muson),a
.frame:     call prefetch           ; asked for now, fetched when we have moved
            ld a,13
            call tickpoll
            call controls
            call update
            ld a,(goto)             ; something large?
            or a
            jp nz,event
            call camera
            ld a,9
            call tickpoll
            call fetch
            call complete
            ld a,10
            call tickpoll
            call flames
            call copyview
            call people
            call present
            jr .frame
event:      push af
            xor a
            ld (goto),a
            call drop
            pop af
            dec a
            jp z,thaw
            dec a
            jp z,died
            dec a
            jr z,rearm
            dec a
            jp z,loft
            cp 5
            jr z,.last
            cp 4
            jr nz,.menu
            call zone_here          ; another wing
            jp play
.last:      call tale               ; the fifteenth candle
            call COLL+3
            push af
            ld a,0                  ; (that stroke is over, or it would strike the candle again)
            ld (swung),a
            ld (atkt),a
            pop af
            jr c,.back
            call film               ; as she has chosen
            ld a,(testing)
            or a
            jp nz,back_there
            jp title
.menu:      cp 2                    ; 1 a coffin, 2 the Librarian, 3 the map
            jr nz,.other
            call tale
            call COLL
            jr .back
.other:     push af
            call menus
            pop af
            ld l,a
            add a,a
            add a,l
            ld l,a
            ld h,0
            ld de,COLL-3
            add hl,de
            ld de,.back
            push de
            jp (hl)
.back:      call forget_solid
            call redraw
            ld hl,goes
            ld a,(hl)
            or a
            jp z,play
            ld (hl),0
; From one coffin to another (ov_menu.asm has set restx, resty): A = 1 + the castle it stands in.  If that is the other one, the castle turns over first; then she is carried there as when she has fallen
            dec a
            ld hl,warm
            cp (hl)
            jr z,.same
            ld a,F_BOOM
            call sfx
            call turnover
            call redraw
.same:      ld hl,pan_go
            jp died.go
rearm:      call load_arm           ; another weapon in her hand
            jr c,rearm
            xor a
            ld (atkt),a
            call panel_make
            ld a,F_GLANCE
            call sfx
            jp play

; The coffin (bedn) of this wing -> HL = where in (slept), A = its bit
bedbit:     ld a,(warm)
            or a
            ld a,(zslot)
            jr z,.s
            add a,12
.s:         ld e,a
            ld d,0
            ld hl,slept
            add hl,de
            ld a,(bedn)             ; 1 2 3 -> 1 2 4
            cp 3
            ret c
            inc a
            ret
; Up to the organ loft: the fight lies where the solid ground was
loft:       ld a,(gnum)             ; 0 the Organist, 1 the Escapement, 2 the Last Waltz, 3 the Prompter, 4 the Gardener's Wife, 5 the Ossuary, 6 the Drowned, 7 the Cook, 8 the Gargoyle, 9 the Lord, 10 the Portrait, 11 the Index (build.py, FIGHTS)
            ld e,a
            ld d,0
            ld hl,FSONGS
            add hl,de
            ld a,(hl)
            call set_song
            ld a,(gnum)
            or a
            ld hl,OVU
            jr z,.g
            add a,a
            add a,OVGU-2
            ld l,a
            ld h,0
.g:         xor a
            ld de,COLL
            ld b,2
            call r_load
            jr c,loft
            ld hl,seed              ; no two fights alike
            ld a,r
            xor (hl)
            or 1
            ld (hl),a
            call herself
            ld a,1
            ld (guarded),a
            call COLL+$380
            push af
            ld a,(z_song)
            call set_song
            call forget_solid
            xor a
            ld (guarded),a
            ld (atkt),a
            ld (goto),a
            ld (hcurl),a            ; (she may have come out of it as a moth)
            ld (hmode),a
            call panel_make
            ld a,(testing)
            and 2
            jr z,.game
            pop af
            jp tested
.game:      pop af
            jp c,died
            ld a,(gnum)             ; one of the others: its candle is hers now
            or a
            jr z,.organ
            ld a,(gbit)
            ld (itbit),a
            ld a,(gnum)
            cp LORD
            ld a,7
            jr nz,.t7
            inc a                   ; (his is the last)
.t7:        call take
            jp play
.organ:     ld hl,got
            set 0,(hl)
            ld a,1
            ld (beaten),a
            ld hl,candles
            inc (hl)
            call gates
            call redraw
            ld hl,m_candle
            call message
            call redraw
            ld hl,m_travel
            call message
            jp play

; Where we last rested, whole again
wake:       ld hl,(restx)
            ld (hx),hl
            ld hl,(resty)
            ld (hy),hl
            ld a,(lifemax)
            ld (hlife),a
            call herself
            xor a
            ld (guarded),a
            ld (atkt),a
            ld (hinv),a
            ld (hcurl),a
            ld (hmode),a
            ld (hvx),a
            ld (hface),a
            ld (hknock),a
            ld (shake),a
            ld (pop1),a
            ld (pop2),a
            ld (atbed),a
            ld a,DUSTN
            ld (dust),a
            ld hl,0
            ld (hvy),hl
            call zone_here
            call cam_home
            jp panel_make
; She has fallen.  What is left of her is a moth, and the castle rushes past it, back to the coffin where she last rested.  Nothing else is done
; meanwhile, so the card can bring the land five times as quickly as when she runs.  Fire: at once
died:       call drop
            ld hl,pan_dark
.go:        call panel_text
            ld a,F_MOTH
            call sfx
            ld hl,(hx)              ; where on the picture she is
            ld de,(camx)
            or a
            sbc hl,de
            call .onpic
            ld (mothx),a
            ld hl,(hy)
            ld de,(camy)
            or a
            sbc hl,de
            call .onpic
            ld (mothy),a
            ld hl,(camx)
            push hl
            ld hl,(camy)
            push hl
            ld hl,(restx)
            ld (hx),hl
            ld hl,(resty)
            ld (hy),hl
            call cam_home
            ld hl,(camx)
            ld (tourx),hl
            ld hl,(camy)
            ld (toury),hl
            pop hl
            ld (camy),hl
            pop hl
            ld (camx),hl
            xor a
            ld (hintup),a
            inc a
            ld (rwv),a
.fly:       ld a,(rwv)
            inc a
            ld (rwv),a
            sub 14                  ; half a second to see what has happened
            jr c,.hover
            add a,a
            add a,a
            jr c,.top
            cp RWMAX
            jr c,.lim
.top:       ld a,120
            ld (rwv),a
            ld a,RWMAX
.lim:       ld (rwl),a
            ld c,0
            ld hl,(tourx)
            ld de,(camx)
            call .axis
            res 0,e
            ld (camx),de
            ld hl,(toury)
            ld de,(camy)
            call .axis
            ld (camy),de
            ld a,c
            or a
            jr z,.home
.hover:     ld hl,mothx             ; to the middle of the picture
            ld c,64
            call .near
            ld hl,mothy
            ld c,34
            call .near
            call complete
            call copyview
            ld a,(blink)
            inc a
            ld (blink),a
            and 2
            ld e,a
            ld d,0
            ld hl,A_MOTH
            add hl,de
            push hl
            ld a,(mothx)
            ld l,a
            ld h,d
            ld de,(camx)
            add hl,de
            ld b,h
            ld c,l
            ld a,(blink)            ; it flutters
            and 7
            sub 4
            jr nc,.up
            cpl
.up:        ld l,a
            ld a,(mothy)
            add a,l
            ld l,a
            ld h,0
            ld de,(camy)
            add hl,de
            ex de,hl
            pop hl
            call draw
            call controls
            call present
            ld a,(rwv)
            cp 16
            jp c,.fly
            ld a,(pressed)
            and $30
            jp z,.fly
.home:      xor a
            ld (rwv),a
            dec a
            ld (held),a
            xor a
            ld (pressed),a
            ld (jbuf),a
            ld a,F_CURL
            call sfx
            call wake
            ld a,40                 ; (whoever may be there gives her time to get up)
            ld (hinv),a
            ld a,8
            ld (hcool),a
            call redraw
            jp play
; DE goes to HL: an eighth of the way, (rwl) at most
.axis:      push hl
            or a
            sbc hl,de
            jr nc,.abs
            xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
.abs:       srl h
            rr l
            srl h
            rr l
            srl h
            rr l
            ld a,h
            or a
            ld a,l
            pop hl
            ld b,a
            ld a,(rwl)
            jr nz,.lim1
            cp b
            jr c,.lim1
            ld a,b
.lim1:      or a
            jr nz,.some
            inc a
.some:      inc a
            and $FE
            jp tour_by.axis
.near:      ld a,(hl)               ; two dots nearer to C
            sub c
            ret z
            jr c,.lo
            dec (hl)
            dec a
            ret z
            dec (hl)
            ret
.lo:        inc (hl)
            inc a
            ret z
            inc (hl)
            ret
.onpic:     ld a,h                  ; (a guardian's hall lies nowhere in the castle)
            or a
            ld a,l
            ret z
            ld a,40
            ret
RWMAX       equ 40
rwv:        db 0                    ; not 0: on the way back
rwl:        db 0
mothx:      db 0
mothy:      db 0
redraw:     call drop
            xor a
            ld (hintup),a
            ld (camdx),a
            ld (camdy),a
            call complete
            call copyview
            jp people

; ---------------------------------------------------------------- the bell has been rung: the castle turns over, and we fall onto what was its ceiling
thaw:       xor a
            ld (ember),a
            ld b,24
.quake:     push bc
            ld a,b
            and 15
            ld a,F_CRACKLE
            call z,sfx
            ld a,2
            ld (shake),a
            call camera
            call complete
            call copyview
            call people
            call present
            pop bc
            djnz .quake
            call turnover
            ld hl,(z_bellx)         ; if she falls now, she wakes under this bell
            ld (restx),hl
            ld hl,(z_belly)
            ld (resty),hl
            call panel_make
            call redraw
            ld a,F_BOOM
            call sfx
            jp play
; The picture turns over, and she is in the other castle
turnover:   xor a
            ld (shake),a
            inc a
            ld (hush),a
            call redraw             ; the picture as it is, without the hint, kept where the solid ground was
            xor a
            ld (hush),a
            ld hl,BUF
            ld de,COLL
            ld bc,56*32
            ldir
            ld hl,TURNS
.t:         ld a,(hl)
            or a
            jr z,.over
            push hl
            call turnview
            pop hl
            inc hl
            inc hl
            inc hl
            push hl
            call present
            pop hl
            jr .t
.over:      ld a,(warm)
            xor 1
            ld (warm),a
            ld de,(camby)           ; where that picture lies in the other castle
            ld hl,WROWS-VROWS
            or a
            sbc hl,de
            ld (camby),hl
            ld (camy),hl
            ld de,(hy)
            ld hl,WROWS+TALL+1
            or a
            sbc hl,de
            ld (hy),hl
            xor a
            ld (hvx),a
            ld (hyf),a
            ld (atkt),a
            ld (hcurl),a
            ld h,a
            ld l,a
            ld (hvy),hl
            inc a
            ld (hmode),a
            ld a,60
            ld (hinv),a
            call set_ark
            jp zone_here
; One step of it: A = half as many rows as are seen, then dw how far on in the picture for each row (8.8; upside down if it is negative)
turnview:   ld c,a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            push bc
            ld hl,BUF               ; dark
            ld de,BUF+1
            ld bc,56*32-1
            ld (hl),$AA
            ldir
            ld a,20
            call tickpoll
            pop bc
            ld a,28                 ; the first row
            sub c
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF
            add hl,de
            ex de,hl                ; DE = to
            ld b,c
            sla b                   ; B = rows
            pop hl
            ld (.step+1),hl
            ld a,h
            rla
            ld hl,0
            jr nc,.row
            ld hl,55*256+255
.row:       push bc
            push hl
            ld l,h
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld bc,COLL
            add hl,bc
            ld bc,32
            ldir
            pop hl
.step:      ld bc,0
            add hl,bc
            pop bc
            ld a,b
            and 15
            jr nz,.nt
            push hl
            push de
            push bc
            ld a,20
            call tickpoll
            pop bc
            pop de
            pop hl
.nt:        djnz .row
            ret
; B pictures in which we only stand there
linger:     push bc
            call complete
            call copyview
            ld hl,blink
            inc (hl)
            call people
            call present
            pop bc
            djnz linger
            ret

; ================================================================ one picture's worth of happening
update:     ld hl,blink
            inc (hl)
            ld hl,hinv
            call count
            ld hl,swung
            call count
            ld hl,noticet
            ld a,(hl)
            or a
            jr z,.nn
            dec (hl)
            call z,panel_make
.nn:        call hero
            ld a,23
            call tickpoll
            call fire
            ld a,15
            call tickpoll
            call things
            ld a,20
            call tickpoll
            call items
            jp places
count:      ld a,(hl)
            or a
            ret z
            dec (hl)
            ret

; ---------------------------------------------------------------- what is solid, for somebody 8 dots wide
; A = what: C if nobody can go there
stops:      cp 1
            jr z,.yes
            cp 6
            ccf
            ret nc
            push hl                 ; ice, a cracked wall, bars, the veil: is it still in the way?
            sub 6
            ld hl,gate
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            pop hl
            rrca
            ret
.yes:       scf
            ret
; Would somebody B rows high fit at HL, DE?  C = no.  Keeps HL, DE, BC
fits:       push de
            push bc
            dec de
.row:       call .two
            jr c,.out
            ld a,b
            cp 5
            jr c,.last
            sub 4
            ld b,a
            dec de
            dec de
            dec de
            dec de
            jr .row
.last:      dec a
            jr z,.ok
            ld b,a
.d:         dec de
            djnz .d
            call .two
            jr .out
.ok:        or a
.out:       pop bc
            pop de
            ret
.two:       push hl
            ld a,l
            sub 4
            ld l,a
            jr nc,.a
            dec h
.a:         call cellat
            call stops
            jr c,.no
            ld a,l
            add a,7
            ld l,a
            jr nc,.b
            inc h
.b:         call cellat
            call stops
.no:        pop hl
            ret
; Is there a floor under HL, DE?  C = yes, (under) = what.  Keeps HL, DE, BC
floorat:    ld a,e
            and 3
            jr nz,.none
            push hl
            ld a,l
            sub 4
            ld l,a
            jr nc,.a
            dec h
.a:         call .one
            jr c,.yes
            ld a,l
            add a,7
            ld l,a
            jr nc,.b
            inc h
.b:         call .one
.yes:       pop hl
            ret
.none:      or a
            ret
.one:       call cellat
            ld (under),a
            cp 2
            jr z,.ledge
            jp stops
.ledge:     ld a,(hdrop)            ; we may be on our way down through it
            or a
            ret nz                  ; (NC)
            scf
            ret
how_tall:   ld a,(hcurl)
            or a
            ld b,TALL
            ret z
            dec a
            ld b,SMALL
            ret z
            ld b,MOTHH
            ret

; ---------------------------------------------------------------- the hibernaut.  hmode: 0 on a floor, 1 in the air, 2 on a vine
hero:       ld hl,hdrop
            call count
            ld hl,hcoy
            call count
            ld hl,jbuf
            call count
            ld a,(pressed)
            bit 5,a
            jr z,.nj
            ld (hl),4               ; a jump pressed a moment too early still counts
.nj:        ld hl,(hx)              ; in water?
            ld de,(hy)
            dec de
            dec de
            dec de
            dec de
            dec de
            call cellat
            cp 2                    ; (a ledge under water is as wet as what is round it)
            jr z,.same
            cp 4
            ld a,0
            jr nz,.dry
            inc a
.dry:       ld hl,hwet
            cp (hl)
            ld (hl),a
            jr z,.same
            ld a,(hvy+1)
            add a,2                 ; only if we go in or out with some speed
            cp 4
            ld a,F_SPLASH
            call nc,sfx
.same:      ld a,(hound)
            or a
            call nz,hounding
            ld a,(hmode)
            cp 2
            jp z,climbing
            jp nc,flying
            ; ---- up, before a vine
            ld a,(held)
            bit 0,a
            jr z,.novine
            bit 5,a
            jr nz,.novine
            ld a,(hcurl)
            or a
            jr nz,.novine
            ld de,-6                ; (as climbing itself asks, or we would let go at once)
            call vinenear
            jr z,.grab
            ld a,(hmode)            ; on a floor, and the chain's end hangs above her: she leaps for it.  (Until 1.6 up alone did nothing there, and who had fallen into the Catacombs took them for a trap)
            ld hl,hwet
            or (hl)
            ld hl,hound
            or (hl)
            jr nz,.novine
            ld de,-10
.look:      push de
            call vinenear
            pop de
            jr z,.leaps
            ld hl,-4
            add hl,de
            ex de,hl
            ld a,e
            cp -30
            jr nz,.look
            jr .novine
.leaps:     ld a,4
            ld (jbuf),a
            ld (reaching),a
            jr .novine
.grab:      ld (hx),hl
            ld a,2
            ld (hmode),a
            xor a
            ld (hvx),a
            ld (hyf),a
            ld h,a
            ld l,a
            ld (hvy),hl
            jp climbing
.novine:    call posture
            ; ---- left and right
            ld a,(hwet)
            or a
            jr nz,.wade
            ld a,(hound)
            or a
            ld c,RUNV
            jr z,.v
            ld c,HRUN
            jr .v
.wade:      ld c,2
.v:         ld a,(hknock)
            or a
            jr z,.free
            dec a
            ld (hknock),a
            jr .move
.free:      ld b,0
            ld a,(hound)            ; (and bites as it runs)
            or a
            jr nz,.may
            ld a,(hcurl)
            ld hl,atkt              ; nobody runs while ducking, or while striking on the ground
            or (hl)
            jr z,.may
            ld a,(hmode)
            or a
            jr z,.nl
.may:       ld a,(held)
            bit 3,a
            jr z,.nr
            ld b,c
            ld hl,hface
            ld (hl),0
.nr:        bit 2,a
            jr z,.nl
            ld a,c
            neg
            ld b,a
            ld a,1
            ld (hface),a
.nl:        ld a,(hmode)            ; ice lets go of us slowly
            or a
            jr nz,.grip
            ld a,(under)
            cp 6
            jr nz,.grip
            ld a,(blink)
            and 3
            jr nz,.move
.grip:      ld a,(hvx)
            cp b
            jr z,.move
            sub b                   ; two dots nearer to what we want
            jp m,.faster
            ld a,(hvx)
            sub 2
            jr .setv
.faster:    ld a,(hvx)
            add a,2
.setv:      ld (hvx),a
.move:      ld a,(hvx)
            or a
            jr z,.moved
            ld de,2
            jp p,.pos
            neg
            ld de,-2
.pos:       srl a
            ld b,a
.step:      push bc
            push de
            call hstep
            pop de
            pop bc
            jr c,.wall
            djnz .step
            ld a,(hmode)
            or a
            jr nz,.moved
            ld hl,hwalk
            inc (hl)
            ld a,(hl)
            and 7
            ld a,F_STEP
            call z,sfx
            jr .moved
.wall:      xor a
            ld (hvx),a
.moved:     ld a,(hwet)             ; under water, up swims up as well: one stroke after another
            or a
            jr z,.nup
            ld a,(held)
            rrca
            jr nc,.nup
            ld a,(hvy+1)
            rla
            jr c,.nup
            ld hl,(hy)
            ld de,-13
            add hl,de
            ex de,hl
            ld hl,(hx)
            call cellat
            cp 2                    ; (a ledge above us is no roof)
            jr z,.nupup
            cp 4
            jr nz,.nup
.nupup:     ld a,1
            ld (jbuf),a
.nup:       ; ---- on a floor?
            ld a,(hmode)
            or a
            jp nz,.air
            ld hl,(hx)
            ld de,(hy)
            call floorat
            jr c,.stand
            ld hl,4                 ; a step down
            add hl,de
            ex de,hl
            ld hl,(hx)
            call floorat
            jr nc,.off
            ld (hy),de
.stand:     ld a,(jbuf)
            or a
            jr nz,.still
            ld (reaching),a
.still:     ld a,DUSTN
            ld (dust),a
            ld a,1
            ld (twice),a
            ld hl,jbuf
            ld a,(hl)
            or a
            ret z
            ld (hl),0
            ld a,(held)             ; down and jump: through a ledge
            bit 1,a
            jr z,.jump
            ld a,(under)
            cp 2
            jp nz,change            ; and on solid ground: her third shape
            ld a,3
            ld (hdrop),a
            jr .air0
.jump:      ld a,(hound)
            or a
            ld hl,HJUMP
            jr nz,.j
            ld a,(hcurl)
            or a
            ret nz
            ld hl,JUMPV
            ld a,(hwet)
            or a
            jr z,.j
            ld hl,$FC00
.j:         ld (hvy),hl
            ld a,F_JUMP
            call sfx
            xor a
            ld (hcoy),a
.air0:      ld a,1
            ld (hmode),a
            xor a
            ld (hyf),a
            jp .rise
.off:       ld a,1                  ; walked off the edge: for a moment we may still jump
            ld (hmode),a
            ld a,3
            ld (hcoy),a
            ld hl,0
            ld (hvy),hl
            xor a
            ld (hyf),a
            ; ---- in the air
.air:       ld a,(hwet)
            or a
            jp nz,.swim
            ld a,(hcoy)
            or a
            jr z,.nocoy
            ld a,(jbuf)
            or a
            jr z,.nocoy
            xor a
            ld (jbuf),a
            jp .jump
.nocoy:     ld a,(pressed)          ; the organist's power: once more, in mid-air
            bit 5,a
            jr z,.once
            ld a,(hound)            ; (the hound has one leap; but it may take wing)
            or a
            jr nz,.wing
            ld a,(got)
            ld hl,twice
            and (hl)
            jr nz,.second
.wing:
            call to_moth            ; and once more: her other shape
            ret c
            jr .once
.second:    xor a
            ld (hl),a
            ld (jbuf),a
            ld hl,JUMP2
            ld (hvy),hl
            ld a,F_JUMP
            call sfx
.once:      ld a,(held)             ; let go early and the jump is short
            bit 5,a
            jr nz,.rise
            rrca                    ; (leaping for a chain: as long as up is held)
            jr nc,.short
            ld a,(reaching)
            or a
            jr nz,.rise
.short:
            ld a,(hknock)
            or a
            jr nz,.rise
            ld hl,(hvy)
            ld a,h
            or a
            jp p,.rise
            cp $FE
            jr nc,.rise
            ld hl,$FE00
            ld (hvy),hl
.rise:      ld hl,(hvy)
            ld de,GRAV
            add hl,de
            ld (hvy),hl
            ld a,h
            or a
            jp m,.fall
            cp HIGH(FALLV)
            jr c,.fall
            ld hl,FALLV
            ld (hvy),hl
            jr .fall
.swim:      ld a,(jbuf)             ; a stroke; at the surface it is a leap
            or a
            jr z,.sink
            xor a
            ld (jbuf),a
            ld a,F_SPLASH
            call sfx
            ld hl,(hy)
            ld de,-13
            add hl,de
            ex de,hl
            ld hl,(hx)
            call cellat
            cp 4
            ld hl,$FD40
            jr z,.stroke
            ld hl,JUMPV
.stroke:    ld (hvy),hl
.sink:      ld hl,(hvy)
            ld de,$0030
            add hl,de
            ld a,h
            or a
            jp m,.deep
            cp 1
            jr c,.deep
            ld a,l
            cp $80
            jr c,.deep
            ld hl,$0180
.deep:      ld (hvy),hl
.fall:      ; ---- so many rows up or down
            ld hl,(hvy)
            ld a,(hyf)
            add a,l
            ld (hyf),a
            ld a,h
            adc a,0
            ret z
            jp m,.up
            ld b,a
.down:      push bc
            ld hl,(hx)
            ld de,(hy)
            call floorat
            pop bc
            jr c,.land
            inc de
            ld (hy),de
            djnz .down
            ret
.land:      xor a
            ld (hmode),a
            ld a,(hvy+1)
            cp 4
            ld a,F_LAND
            call nc,sfx
            ld hl,0
            ld (hvy),hl
            ret
.up:        neg
            ld b,a
.rows:      push bc
            call how_tall
            ld hl,(hy)
            ld a,l
            sub b
            ld l,a
            jr nc,.nb
            dec h
.nb:        dec hl                  ; the row above our head
            ex de,hl
            ld hl,(hx)
            ld a,e
            and 3
            cp 3
            jr nz,.clear
            call fits.two
            jr c,.bump
.clear:     ld hl,(hy)
            dec hl
            ld (hy),hl
            pop bc
            djnz .rows
            ret
.bump:      pop bc
            ld hl,0
            ld (hvy),hl
            ret
; DE = two dots left or right.  C = no way
hstep:      ld hl,(hx)
            add hl,de
            ex de,hl                ; DE = there
            push de
            call how_tall
            pop hl
            ld de,(hy)
            call fits
            jr nc,.go
            ld a,(hmode)            ; a step up, or a slope
            or a
            scf
            ret nz
            dec de
            dec de
            dec de
            dec de
            call fits
            ret c
            ld (hy),de
.go:        ld (hx),hl
            or a
            ret
; Ducking, as long as down is held
posture:    ld a,(hound)
            or a
            ret nz
            ld a,(hmode)
            or a
            jr nz,.up
            ld a,(held)
            bit 1,a
            jr z,.up
            ld a,1
            ld (hcurl),a
            ret
.up:        ld a,(hcurl)
            or a
            ret z
            ld hl,(hx)
            ld de,(hy)
            ld b,TALL
            call fits
            ret c
            xor a
            ld (hcurl),a
            ret

; Is there a vine DE rows from her feet, up to four dots to a side?  Z = yes, HL = where.  (DE: a negative number of rows)
vinenear:   ld hl,(hy)
            add hl,de
            ex de,hl
            ld hl,(hx)
            call cellat
            cp 3
            ret z
            ld bc,4
            add hl,bc
            call cellat
            cp 3
            ret z
            ld bc,-8
            add hl,bc
            call cellat
            cp 3
            ret
; ---------------------------------------------------------------- on a vine
climbing:   ld a,(jbuf)
            or a
            jr z,.no
            xor a
            ld (jbuf),a
            inc a
            ld (hmode),a
            ld hl,$FB80
            ld a,(held)
            bit 1,a
            jr z,.leap
            ld hl,0
.leap:      ld (hvy),hl
            ld a,F_JUMP
            jp sfx
.no:        ld a,(held)
            ld c,a
            bit 0,c
            jr z,.nup
            ld b,3
.u:         push bc
            ld hl,(hy)
            ld de,-6                ; as long as there is some of it to hold
            add hl,de
            ex de,hl
            ld hl,(hx)
            call cellat
            cp 3
            jr nz,.ue
            ld hl,(hy)
            dec hl
            ex de,hl
            ld hl,(hx)
            ld b,TALL
            call fits
            jr c,.ue
            ld (hy),de
            pop bc
            djnz .u
            jr .nup
.ue:        pop bc
            jr .side
.nup:       bit 1,c
            jr z,.side
            ld b,3
.d:         push bc
            ld hl,(hx)
            ld de,(hy)
            call floorat
            jr nc,.dn
            pop bc
            xor a
            ld (hmode),a
            ret
.dn:        inc de
            ld (hy),de
            pop bc
            djnz .d
.side:      ld de,0
            bit 3,c
            jr z,.nr
            ld de,2
            xor a
            ld (hface),a
.nr:        bit 2,c
            jr z,.nl
            ld de,-2
            ld a,1
            ld (hface),a
.nl:        ld a,d
            or e
            call nz,hstep
            ld hl,(hy)              ; still a vine here?
            ld de,-6
            add hl,de
            ex de,hl
            ld hl,(hx)
            call cellat
            cp 3
            ret z
            ld a,1
            ld (hmode),a
            ld hl,0
            ld (hvy),hl
            ret

; Is (bx, by) near HL, DE?  B = dots, C = rows.  C = yes
bnear:      push de
            ld de,(bx)
            call apart
            pop de
            cp b
            ret nc
            ex de,hl
            ld de,(by)
            call apart
            cp c
            ret
; A = how far HL is from DE, 255 at most.  (sidebit) bit 0: HL is the smaller
apart:      or a
            sbc hl,de
            ld a,0
            jr nc,.pos
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
            ld a,1
.pos:       ld (sidebit),a
            ld a,h
            or a
            ld a,l
            ret z
            ld a,255
            ret
; Z = the fifteenth candle is there: the others are out, and the castle stands
fifteenth:  ld a,(candles)
            cp 14
            ret nz
            ld a,(warm)
            or a
            ret
; Are we near (bx, by)?  B = dots, C = rows
hnear:      ld a,(hcurl)
            or a
            ld de,-7
            jr z,.t
            ld de,-4
.t:         ld hl,(hy)
            add hl,de
            ex de,hl
            ld hl,(hx)
            jr bnear

; ---------------------------------------------------------------- everybody
; Only those near the view do anything: they are on the list at nearl.  Six of the others are looked at each picture, in turn
things:     call inview_at
            ld hl,nearl
            ld (nearq),hl           ; the list is written anew as it is read
.l:         ld de,(nearp)
            or a
            sbc hl,de
            jr z,.new
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            push de
            pop ix
            ld a,(ix+0)
            or a
            jr z,.gone
            call inview
            jr nc,.gone
            call .keep
            ld a,5
            call tickv
            call thing
            jr .n
.gone:      ld (ix+10),0
.n:         pop hl
            jr .l
.new:       ld ix,(scan)
            ld b,6
.s:         ld a,(ix+0)
            or a
            jr z,.sn
            ld a,(ix+10)
            or a
            jr nz,.sn
            call inview
            jr nc,.sn
            ld (ix+10),1
            call .keep
.sn:        ld de,ESIZE
            add ix,de
            ld a,ixl
            cp ENTS*ESIZE
            jr c,.k
            ld ix,ents
.k:         djnz .s
            ld (scan),ix
            ld hl,(nearq)
            ld (nearp),hl
            ret
.keep:      ld hl,(nearq)
            ld a,ixl
            ld (hl),a
            inc hl
            ld a,ixh
            ld (hl),a
            inc hl
            ld (nearq),hl
            ret
; Is IX's one near the view?  C = yes
inview:     ld a,(ix+1)             ; (most are far to one side: this must be quick)
.x0:        sub 0
            ld l,a
            ld a,(ix+2)
.x1:        sbc a,0
            jr nz,.no
            ld a,l
            cp 128+48
            ret nc
            ld a,(ix+3)
.y0:        sub 0
            ld l,a
            ld a,(ix+4)
.y1:        sbc a,0
            jr nz,.no
            ld a,l
            cp VROWS+28
            ret
.no:        or a
            ret
; Before a round of them: where the view is now
inview_at:  ld hl,(camx)
            ld de,-24
            add hl,de
            ld a,l
            ld (inview.x0+1),a
            ld a,h
            ld (inview.x1+1),a
            ld hl,(camy)
            ld de,-12
            add hl,de
            ld a,l
            ld (inview.y0+1),a
            ld a,h
            ld (inview.y1+1),a
            ret
thing:      ld a,(ix+8)
            or a
            jr z,.nh
            dec (ix+8)
.nh:        inc (ix+5)
            ld l,(ix+1)             ; its middle
            ld h,(ix+2)
            ld (bx),hl
            ld l,(ix+3)
            ld h,(ix+4)
            ld de,-7
            add hl,de
            ld (by),hl
            ld a,(ix+0)
            cp 4
            jp z,th_puff
            jr c,.cast
            cp 7
            jp c,th_ember
.cast:      jp CASTCODE             ; whoever lives in this wing: src/cast_*.asm, loaded with it
; Two dots on, the way it looks.  C = it cannot: no floor there, or a wall
ahead:      ld l,(ix+1)
            ld h,(ix+2)
            ld de,8
            ld a,(ix+7)
            or a
            jr z,.r
            ld de,-8
.r:         add hl,de
            ld e,(ix+3)
            ld d,(ix+4)
            call cellat
            cp 2
            jr z,.f
            call stops
            ccf
            ret c
.f:         dec de
            dec de
            call cellat
            call stops
            ret c
            ld de,2
            ld a,(ix+7)
            or a
            jr z,.shift
            ld de,-2
.shift:     ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            ld (ix+1),l
            ld (ix+2),h
            or a
            ret
try_x:      ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            push hl
            ld e,(ix+3)
            ld d,(ix+4)
            dec de
            dec de
            dec de
            call cellat
            pop hl
            call stops
            ret c
            ld (ix+1),l
            ld (ix+2),h
            ret
try_y:      ld l,(ix+3)
            ld h,(ix+4)
            add hl,de
            push hl
            bit 7,d
            jr z,.dn
            ld de,-9
            add hl,de
.dn:        ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call cellat
            pop hl
            call stops
            ret c
            ld (ix+3),l
            ld (ix+4),h
            ret
            ; ---- has it got us?  Have we got it?
th_touch:   ld bc,10*256+9
            call hnear
            jr nc,th_shots
            call hurt
th_shots:   ld a,(ix+8)             ; each stroke cuts once
            or a
            ret nz
            call cut
            ret nc
th_cuts:    ld (ix+8),6
            ld a,F_HIT
            call sfx
            call strength
            ld c,a
            call pop_num
            ld a,(ix+6)
            sub c
            ld (ix+6),a
            jp z,ent_dies
            jp c,ent_dies
            ret
th_puff:    ld a,(ix+5)
            cp 8
            ret c
            ld a,(ix+9)             ; and it may leave an ember behind
            ld (ix+0),a
            ld (ix+5),0
            ret
th_ember:   ld a,(ix+5)
            cp 200
            jr nc,.cold
            ld bc,11*256+11
            call hnear
            ret nc
            ld a,(ix+0)
            cp 6
            jp z,.wax
            ld a,(hlife)
            ld hl,lifemax
            cp (hl)
            jr nc,.full
            inc a
            ld (hlife),a
            call panel_make
.full:      ld a,F_FOUND
            call sfx
.cold:      ld (ix+0),0
            ret
.wax:       ld a,(have)             ; the ring: it counts double
            and 8
            ld a,(ix+6)
            jr z,.wx
            add a,a
.wx:        ld e,a
            ld d,0
            ld hl,(wax)
            add hl,de
            ld de,999
            call atmost
            ld (wax),hl
            call panel_make
            ld a,F_WAX
            call sfx
            jr .cold
; It is done for: what it taught us, and what it leaves behind
ent_dies:   ld a,F_GONE
            call sfx
            ld e,(ix+0)
            ld d,0
            ld hl,CASTCODE+6-3
            add hl,de
            add hl,de
            add hl,de
            ld a,(hl)               ; how much we learn
            inc hl
            ld b,(hl)               ; of 16 times: a heart so often,
            inc hl
            ld c,(hl)               ; else wax, so much
            push bc
            call learn
            pop bc
            ld (ix+6),c
            call rnd
            and 15
            cp b
            ld b,5
            jr c,.k
            inc b
            cp 13                   ; (or nothing)
            jr c,.k
            ld b,0
.k:         ld (ix+9),b
            ld (ix+0),4
            ld (ix+5),0
            ld (ix+8),0
            ret
; We are hurt, and thrown back from (bx)
hurt:       ld a,(hinv)
            or a
            ret nz
            ld a,(have)             ; the coat: we are left alone for longer, and no blow counts twice
            rrca
            ld a,30
            jr nc,.nc
            ld a,1
            ld (hurtn),a
            ld a,48
.nc:        ld (hinv),a
            ld a,3
            ld (hknock),a
            ld a,3
            ld (flash),a
            ld a,F_HURT
            call sfx
            ld hl,(hx)
            ld de,(bx)
            call apart
            ld a,(sidebit)
            or a
            ld a,4
            jr z,.w
            ld a,-4
.w:         ld (hvx),a
            ld a,(hmode)            ; a moth is herself again, if there is room
            cp 3
            jr nz,.hm
            call fold
            jr nc,.hk
.hm:        ld a,1
            ld (hmode),a
            ld hl,$FD00
            ld (hvy),hl
.hk:
            ld a,(hurtn)
            ld c,a
            ld a,1
            ld (hurtn),a
            ld a,(testing)          ; (only trying, and unhurt)
            rrca
            jr nc,.real
            ld a,(t_safe)
            rrca
            jr nc,.real
            ld c,0
.real:      ld hl,hlife
            ld a,(hl)
            sub c
            jr nc,.nd
            xor a
.nd:        ld (hl),a
            or a
            jp nz,panel_make
            ld a,2
            ld (goto),a
            jp panel_make
rnd:        push hl
            ld hl,(seed)
            ld a,h
            rra
            ld a,l
            rra
            xor h
            ld h,a
            ld a,l
            rra
            ld a,h
            rra
            xor l
            ld l,a
            xor h
            ld h,a
            ld (seed),hl
            pop hl
            ret

; ---------------------------------------------------------------- things to take: dw x, y  db what: 0 a lamp, 1 the pike, 2 the censer, 3 the ring, 4 the moth, 5 a hoard of wax, 6 smoke, 7 a great candle, 8 the last
items:      ld a,(blink)            ; two of them a picture: each every fourth.  (Every eighth was too seldom: she runs 32 dots meanwhile, and they reach only 26)
            and 3
            push af
            call .one
            pop af
            add a,4
.one:       ld b,a
            call taken
            ret nz
            ld a,c
            ld (itbit),a
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (bx),de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld de,-6
            add hl,de
            ld (by),hl
            ld bc,14*256+13
            ld a,(itemk)            ; a candle must be struck
            cp HOUNDK
            jr z,.touch
            cp 7
            jr c,.touch
            ld a,(swung)
            or a
            ret z
            ld bc,26*256+20
.touch:     call hnear
            ret nc
            ld a,(itemk)            ; somebody guards it
            cp HOUNDK
            jr z,.free
            sub 8
            jr c,.free
            jr z,.free
            ld (gnum),a
            ld a,(itbit)            ; (another thing is looked at before the fight begins)
            ld (gbit),a
            ld a,4
            jp want
.free:      ld a,(itemk)
; She has it: thing A, whose bit is (itbit).  -> NZ
take:       ld (itemk),a
            call its_got
            ld a,(itbit)
            or (hl)
            ld (hl),a
            ld a,F_FOUND
            call sfx
            ld a,(itemk)
            cp HOUNDK
            jr z,.hound
            or a
            jp z,.lamp
            cp 3
            jp c,.curl
            jr z,.ring
            cp 5
            jr c,.moth
            jr z,.hoard
            cp 7
            jr c,.smoke
            push af
            ld hl,candles
            ld a,(hl)
            cp 14                   ; (0.14 moved two of them: a game saved before may have had both already)
            jr nc,.all
            inc (hl)
.all:       ld a,F_BOOM
            call sfx
            ld a,8
            ld (flash),a
            call gates
            call panel_make
            call pan_count
            pop af
            ld b,a
            ld a,(candles)
            cp 14
            ld hl,m_last
            jp z,.say
            ld a,b
            cp 8
            ld hl,m_end
            jp z,.say
            ld a,(candles)
            cp NINE
            ld hl,m_nine
            jp z,.say
            ld hl,m_out
            jp .say
.hound:     ld hl,got
            set 3,(hl)
            ld hl,m_hound
            jp .say
.smoke:     ld hl,got
            set 2,(hl)
            call gates
            ld hl,m_smoke
            jp .say
.ring:      ld hl,have
            set 3,(hl)
            ld hl,m_ring
            jp .say
.moth:      ld hl,got
            set 1,(hl)
            ld hl,m_moth
            jr .say
.hoard:     ld hl,(wax)
            ld de,50
            add hl,de
            ld de,999
            call atmost
            ld (wax),hl
            call panel_make
            ld hl,m_hoard
            jr .say
.lamp:      ld hl,lifemax
            ld a,(hl)
            cp 12
            jr nc,.arm              ; twelve are enough: the rest go into her arm
            inc (hl)
.fl:        ld a,(hl)
            ld (hlife),a
            call panel_make
            ld hl,m_cell
            jr .say
.arm:       push hl
            ld hl,whet
            inc (hl)
            pop hl
            jr .fl
.curl:      ld (arm),a              ; (1 the pike, 2 the censer)
            ld b,a
            ld a,1
.wb:        add a,a
            djnz .wb
            ld hl,arms
            or (hl)
            ld (hl),a
            ld a,3
            ld (goto),a
            ld hl,m_pike
            ld a,(arm)
            dec a
            jr z,.say
            ld hl,m_chain
.say:       push hl
            call camera
            call redraw
            pop hl
            jp message
; Item B: -> HL = its entry, C = its bit, NZ if we have it already
taken:      ld a,b
            ld (itemn),a
            add a,a
            add a,a
            add a,b
            ld e,a
            ld d,0
            ld hl,z_items+4
            add hl,de
            ld a,(hl)
            ld (itemk),a
            dec hl
            dec hl
            dec hl
            dec hl
            ld c,1
            inc b
.b:         dec b
            jr z,.k
            sla c
            jr .b
.k:         push hl
            call its_got
            ld a,(hl)
            pop hl
            and c
            ret
its_got:    ld a,(warm)
            or a
            ld a,(z_id)
            jr z,.s
            add a,12
.s:         ld hl,items_got
            add a,l
            ld l,a
            ret nc
            inc h
            ret
; How many candles are out, where her level stood
pan_count:  ld hl,pan_cand
            ld de,panwant+18
            ld bc,14
            ldir
            ld a,(candles)
            cp 10
            jr c,.u
            sub 10
            ld hl,panwant+26
            ld (hl),1
.u:         ld (panwant+27),a
            ld a,150
            ld (noticet),a
            ret

; ---------------------------------------------------------------- places that do something
places:     call fifteenth          ; ---- her own candle: struck, like the others
            jr nz,.no15
            ld a,(swung)
            or a
            jr z,.no15
            ld hl,LASTX
            ld (bx),hl
            ld hl,LASTY-6
            ld (by),hl
            ld bc,26*256+20
            call hnear
            ld a,9
            call c,want
.no15:      ld a,(blink)
            and 3
            cp 3
            jr z,.edge
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,z_beds
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (bx),de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (cry),hl
            ld de,-7
            add hl,de
            ld (by),hl
            ld a,(blink)
            and 3
            inc a
            ld c,a
            ld (bedn),a
            ld bc,9*256+8
            call hnear
            ld hl,atbed
            ld a,(bedn)
            jr c,.near
            cp (hl)
            jr nz,.nocr
            ld (hl),0               ; she has left it
            jr .nocr
.near:      cp (hl)
            jr z,.nocr
            ld b,a
            ld a,(hmode)
            or a
            jr nz,.nocr
            ld (hl),b               ; a coffin: we wake here from now on, and it is written down
            ld hl,(bx)
            ld (restx),hl
            ld hl,(cry)
            ld (resty),hl
            call bedbit             ; and she has lain here: she may come back to it
            or (hl)
            ld (hl),a
            ld a,(lifemax)
            ld (hlife),a
            ld a,F_CRADLE
            call sfx
            call panel_make
            ld a,5
            call want
            jr .nocr
.edge:      call zone_left
            ld a,8
            call c,want
.nocr:      ld a,(arm)              ; ---- a cracked wall, and something heavy
            cp 2
            jr nz,.nocw
            ld a,(gate+1)
            or a
            jr z,.nocw
            ld hl,(z_crx)
            ld (bx),hl
            ld hl,(hy)
            ld de,-8
            add hl,de
            ld (by),hl
            ld de,(z_cry)           ; is she at its foot?
            call apart
            cp 40
            jr nc,.nocw
            call cut
            jr nc,.nocw
            ld hl,broken
            ld a,(z_crid)
            add a,l
            ld l,a
            jr nc,.nb
            inc h
.nb:        ld (hl),1
            call gates
            ld a,14
            ld (shake),a
            ld a,F_BOOM
            call sfx
.nocw:      ; ---- spikes
            ld hl,(hx)
            ld de,(hy)
            dec de
            call cellat
            cp 5
            jr nz,.nosp
            ld hl,(hx)
            ld (bx),hl
            call hurt
.nosp:      ; ---- the bell: three good strokes
            ld hl,ringt
            call count
            ld hl,(z_bellx)
            ld (bx),hl
            ld hl,(z_belly)
            ld de,-14               ; (at 20 the pike, which cuts 8 rows up and down, never reached it)
            add hl,de
            ld (by),hl
            ld a,(cutl)
            or a
            jr nz,.loft
            call cut
            jr nc,.loft
            ld a,1
            ld (cutl),a
            ld a,40
            ld (ringt),a
            ld a,F_CRACKLE
            call sfx
            ld hl,ember
            inc (hl)
            ld a,(hl)
            cp LIGHTS
            jr c,.loft
            ld a,1
            ld (goto),a
.loft:      call mark
            ld a,(pressed)          ; the map
            rla
            jr c,.map
            ld a,(hmode)
            or a
            ret nz
            ld a,(pressed)
            rrca
            ret nc
            ld a,(atbed)            ; from a coffin as well: there is no E on a joystick
            or a
            jr nz,.map
            ld a,(warm)
            or a
            ret nz
            ld hl,LIBX              ; the Librarian
            ld (bx),hl
            ld hl,LIBY-7
            ld (by),hl
            ld bc,18*256+8
            call hnear
            ld a,6
            jr c,want
            ld a,(beaten)           ; the organ: up its stairs
            or a
            ret nz
            ld hl,ORGANX
            ld (bx),hl
            ld hl,ORGANY-7
            ld (by),hl
            ld bc,10*256+8
            call hnear
            ret nc
            xor a
            ld (gnum),a
            ld a,4
            jr want
.map:       ld a,7
; Something large, unless there is something larger already
want:       push hl
            ld l,a
            ld a,(goto)
            or a
            ld a,l
            pop hl
            ret nz
            ld (goto),a
            ret

; ================================================================ where we look
; (camby) is where the view is up and down; (camy) shakes
cam_home:   ld hl,(hx)              ; at once
            ld de,-64
            add hl,de
            call clampx
            ld (camx),hl
            ld hl,(hy)
            ld de,-46
            add hl,de
            call clampy
            ld (camby),hl
            ld (camy),hl
            xor a
            ld (lead),a
            ld (camdx),a
            ld (camdy),a
            ret
clampx:     bit 7,h
            jr z,.a
            ld hl,0
.a:         ld de,WDOTS-128
            call atmost
            res 0,l
            ret
clampy:     bit 7,h
            jr z,.a
            ld hl,0
.a:         ld de,WROWS-VROWS
            jp atmost
camera:     ld a,(hface)            ; more of what lies ahead
            or a
            ld c,14
            jr z,.r
            ld c,-14
.r:         ld a,(lead)
            cp c
            jr z,.led
            sub c
            jp m,.more
            ld a,(lead)
            sub 2
            jr .setl
.more:      ld a,(lead)
            add a,2
.setl:      ld (lead),a
.led:       ld a,(lead)
            call sext
            ld hl,(hx)
            add hl,de
            ld de,-64
            add hl,de
            call clampx
            ld de,(camx)
            ld c,0
            ld a,8
            call tour_by.axis
            res 0,e
            ld (camx),de
            ld (camdx),a
            ; ---- up and down: in a jump it stays where it is, unless we would leave it
            ld a,(hmode)
            dec a
            jr nz,.ground
            ld a,(hvy+1)
            cp 5
            jr z,.dive
            cp 6
            jr z,.dive
            ld hl,(hy)
            ld de,(camby)
            or a
            sbc hl,de
            ld a,h
            or a
            jr nz,.follow
            ld a,l
            cp 52
            jr nc,.low
            cp 19
            jr nc,.stay
            ld hl,(hy)
            ld de,-19
            jr .to
.low:       ld hl,(hy)
            ld de,-51
            jr .to
.dive:      ld hl,(hy)              ; falling fast: look down
            ld de,-20
            jr .to
.stay:      ld hl,(camby)
            xor a
            ld (camdy),a
            jr .shake
.follow:
.ground:    ld hl,(hy)
            ld de,-46
            add hl,de
            call clampy
            push hl                 ; a quarter of the way, seven rows at most
            ld de,(camby)
            or a
            sbc hl,de
            jr nc,.p
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
.p:         ld a,h
            or a
            ld a,l
            pop hl
            jr nz,.max
            srl a
            srl a
            inc a
            cp 7
            jr c,.by
.max:       ld a,7
            jr .by
.to:        add hl,de
            call clampy
            ld a,7
.by:        ld de,(camby)
            ld c,0
            call tour_by.axis
            ld (camby),de
            ld (camdy),a
            ex de,hl
.shake:     ld a,(shake)
            or a
            jr z,.still
            dec a
            ld (shake),a
            and 1
            jr z,.still
            ld a,h
            or l
            jr z,.still
            dec hl
.still:     ld (camy),hl
            ret

; ================================================================ drawing
people:     ; ---- the bell
            ld a,(ringt)            ; (at rest it is painted in the land, and costs nothing)
            or a
            jr z,.nohearth
            ld hl,A_FIRE
            and 8
            jr z,.still
            inc hl
            inc hl
.still:     push hl
            ld hl,(z_belly)
            ld de,-14
            add hl,de
            ex de,hl
            pop hl
            ld bc,(z_bellx)
            call draw
.nohearth:  ld a,(gate+1)           ; ---- a cracked wall that still stands (the land is painted without it)
            or a
            jr z,.nowall
            ld bc,(z_crx)
            ld de,(z_cry)
            dec de
            ld hl,A_CRACK
            call draw
.nowall:    ; ---- what lies about
            ld a,(blink)
            and 7
            cp NITEMS
            jr nc,.itl
            ld b,a
            call taken
            ld b,c                  ; (its bit)
            jr nz,.itno
            inc hl
            ld a,(camx+1)
            sub (hl)
            inc a
            cp 3
            jr c,.ityes
.itno:      ld a,b
            cpl
            ld hl,itvis
            and (hl)
            jr .itset
.ityes:     ld hl,itvis
            ld a,b
            or (hl)
.itset:     ld (itvis),a
.itl:       ld a,(itvis)
            ld b,0
.it:        or a
            jr z,.itend
            rrca
            res 7,a                 ; (only NITEMS bits are ever set)
            jr nc,.itn
            push af
            push bc
            call taken
            jr nz,.its
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            dec de
            ld a,(itemk)            ; (a great candle stands still)
            cp 7
            jr nc,.itd
            dec de
            ld a,(blink)
            and 8
            jr z,.itd
            dec de
.itd:       ld a,(itemk)            ; what each looks like
            cp 8                    ; (a guarded candle is a candle, whoever guards it)
            jr c,.itk
            cp HOUNDK
            ld a,8
            jr z,.itk
            dec a
.itk:
            add a,a
            ld l,a
            ld h,0
            push de
            ld de,ITLOOK
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            pop de
.itw:       call draw
.its:       pop bc
            pop af
.itn:       inc b
            jr .it
.itend:     call fifteenth          ; ---- her own candle
            jr nz,.no15
            ld a,(camx+1)
            sub HIGH(LASTX)
            inc a
            cp 3
            jr nc,.no15
            ld bc,LASTX
            ld de,LASTY-1
            ld hl,A_CANDLE
            call draw
.no15:
            ; ---- everybody whom things found near the view
            ld hl,nearl
.l:         ld de,(nearp)
            or a
            sbc hl,de
            jr z,.shots
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            push de
            pop ix
            ld a,(ix+0)
            or a
            call nz,.one
.n:         pop hl
            jr .l
.shots:
            ld a,(absent)
            or a
            ret nz
            call draw_hero
            call pop_draw
            ld a,(hush)
            or a
            ret nz
            jp hints
.one:       ld a,(ix+8)
            and 1
            ret nz
            ld c,(ix+1)
            ld b,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            dec de
            ld a,(ix+0)
            cp 4
            jr z,.puff
            jp c,CASTCODE+3
            cp 7
            jp nc,CASTCODE+3
            ld a,(ix+5)             ; a heart, or wax: blinks before it is gone
            cp 150
            jr c,.em
            and 2
            ret z
.em:        ld hl,A_EMBER
            ld a,(ix+0)
            cp 6
            jp nz,draw
            ld hl,A_WAX
            jp draw
.puff:      ld a,(ix+5)
            rrca
            and 2
            ld hl,A_PUFF
dr_idx:     add a,l
            ld l,a
            jr nc,.go
            inc h
.go:        jp draw

ITLOOK:     dw A_CELL,A_WEAPON,A_WEAPON,A_RELIC,A_RELIC,A_WAX,A_PUFF,A_CANDLE,HSLEEPP
HSLEEPP:    dw HSLEEP
draw_hero:  ld hl,(hx)              ; between bars she is smoke
            ld de,(hy)
            ld a,e
            sub 5
            ld e,a
            jr nc,.sb
            dec d
.sb:        call cellat
            cp 8
            jr nz,.flesh
            ld bc,(hx)
            ld de,(hy)
            dec de
            ld hl,A_PUFF
            ld a,(blink)
            and 4
            jp z,draw
            inc hl
            inc hl
            jp draw
.flesh:     ld a,(hinv)
            and 2
            ret nz
            ld a,(hound)
            or a
            jp nz,hound_draw
            ld a,(hmode)
            cp 3
            jp z,moth_draw
            ld a,(atkt)
            or a
            jr z,.calm
            ld hl,AR_P1
            cp (hl)
            ld a,7
            jr nc,.f
            inc a
            jr .f
.calm:      ld a,(hcurl)
            or a
            ld a,9
            jr nz,.f
            ld a,(hmode)
            cp 2
            jr z,.climb
            or a
            jr nz,.air
            ld a,(hvx)
            or a
            jr z,.still
            ld a,(hwalk)
            rrca
            and 3
            inc a
            jr .f
.still:     ld a,(blink)
            and 16
            ld a,0
            jr z,.f
            ld a,10
            jr .f
.climb:     ld a,(hy)
            rrca
            rrca
            and 1
            or 22
            jr .fr
.air:       ld a,(hvy+1)
            rla
            ld a,5
            jr c,.f
            inc a
.f:         add a,a
            ld l,a
            ld a,(hface)
            or l
.fr:        call pose
            ld bc,(hx)
            ld de,(hy)
            dec de
            ld ix,POSE
            call draw_ix
            jp draw_arm
; Drawing (HL) with its feet at BC, DE in the land
draw:       ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            push hl
            pop ix
draw_ix:    ld a,6
            call tickpoll
            ld hl,(camy)
            ex de,hl
            or a
            sbc hl,de
            ld de,32
            add hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp 128
            ret nc
            sub 31
            sub (ix+1)
            ld e,a                  ; top
            ld h,b
            ld l,c
            ld bc,(camx)
            or a
            sbc hl,bc
            ld bc,48
            add hl,bc
            ld a,h
            or a
            ret nz
            ld a,l
            cp 128+80
            ret nc
            ld l,a
            ld a,(ix+0)             ; half of how wide it is
            add a,a
            sub 2
            ld c,a
            ld a,l
            sub c
            sub 48
            jp pe,.big
            ld c,a
            ld b,e
            jp sprite
.big:       cp 128                  ; over 127: past the right edge, or it was a long way to the left
            ret nc
            ld c,a
            ld b,e
            jp sprite

; ---------------------------------------------------------------- words at the top, where they are needed: db x0, y0, x1, y1 in cells, when; dw the words
; when: bits 0, 1 only standing, only turned   2 only without the second jump   3 only while the cracked wall stands   4 only until thing number (bits 5 to 7) is taken
hints:      ld hl,(hx)
            srl h
            rr l
            srl h
            rr l
            ld c,l
            ld hl,(hy)
            dec hl
            srl h
            rr l
            srl h
            rr l
            ld a,(z_y0)             ; (in this wing's own cells)
            add a,a
            add a,a
            add a,a
            neg
            add a,l
            ld b,a
            ld ix,z_hints
.l:         ld a,(ix+0)
            cp 255
            jr z,.none
            ld a,c
            cp (ix+0)
            jr c,.n
            cp (ix+2)
            jr nc,.n
            ld a,b
            cp (ix+1)
            jr c,.n
            cp (ix+3)
            jr nc,.n
            ld e,(ix+4)
            ld a,(warm)
            or a
            ld a,2
            jr z,.w
            ld a,1
.w:         and e
            jr nz,.n
            bit 2,e
            jr z,.g
            ld a,(got)
            rrca
            jr c,.n
.g:         bit 3,e
            jr z,.h
            ld a,(gate+1)
            or a
            jr z,.n
.h:         bit 4,e                 ; only until that thing has been taken
            jr z,.this
            ld a,e
            rlca
            rlca
            rlca
            and 7
            ld d,a
            inc d
            call its_got
            ld a,(hl)
.i:         rrca
            dec d
            jr nz,.i
            jr nc,.this
.n:         ld de,7
            add ix,de
            jr .l
.none:      xor a
            ld (hintup),a
            ret
.this:      ld a,8
            call tickpoll
            push ix                 ; the same words as last time?  they are kept ready
            pop hl
            ld de,(hintwas)
            or a
            sbc hl,de
            jr z,.kept
            ld (hintwas),ix
            ld hl,BUF               ; on a dark band: the letters alone would drown
            ld de,BUF+1
            ld bc,7*32-1
            ld (hl),$AA
            ldir
            ld a,20
            call tickpoll
            ld l,(ix+5)
            ld h,(ix+6)
            ld e,(hl)               ; how far from the left
            inc hl
            ld d,HIGH(BUF)
            call print
            ld hl,BUF
            ld de,hintbuf
            ld bc,7*32
            ldir
            ld a,7
            ld (hintup),a
            ld a,20
            jp tickpoll
.kept:      ld hl,hintbuf
            ld de,BUF
.cp:        ld a,7
            ld (hintup),a
.cpl:       db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            ld a,l
            cp LOW(hintbuf+224)
            jr z,.cpe
            ld a,e
            cp 224
            jr nz,.cpl
.cpe:
            ld a,20
            jp tickpoll

; Words at HL on a board at the bottom, until fire
message:    push hl
            ld hl,BUF+35*32
            ld de,BUF+35*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld hl,BUF+36*32
            ld de,BUF+36*32+1
            ld bc,20*32-1
            ld (hl),$AA
            ldir
            pop hl
            ld de,BUF+37*32+1
            call lines
; until fire is pressed anew
hold:       ld b,8
.l:         push bc
            call controls
            call present
            pop bc
            ld a,(held)
            and $30
            jr nz,hold
            djnz .l
.w:         call controls
            call present
            ld a,(pressed)
            and $30
            jr z,.w
            ld a,$FF
            ld (held),a
            xor a
            ld (pressed),a
            ld (jbuf),a
            ld (hvx),a
            ld a,8
            ld (hcool),a
            ret
; lines of letters: $FE ends one, $FF all
lines:      push de
.c:         ld a,(hl)
            inc hl
            cp $FE
            jr nc,.e
            push hl
            call glyph
            pop hl
            jr .c
.e:         pop de
            ret nz                  ; $FF
            ex de,hl
            ld bc,6*32
            add hl,bc
            ex de,hl
            jr lines

panel_text: ld a,1
            ld (pandirt),a
            ld de,panwant
            ld bc,32
            ldir
            ret
seed:       dw $ACE1
blink:      db 0
hurtn:      db 1                    ; how much the next thing takes from us
fl_at:      db 0
fl_n:       db 0
tourx:      dw 0
toury:      dw 0
tdx:        db 0
tdy:        db 0
itemk:      db 0
zslot:      db 0                    ; where in the castle, 4 x 3
posewas:    db $FF
hush:       db 0
saved:      db 0                    ; 1: the card has a game to go on with
choice:     db 0                    ; 0 go on, 1 a new one
shake:      db 0
hound:      db 0                    ; 1: she is one.  (Not among what is cleared: shape puts her weapon back)
guarded:    db 0                    ; before a guardian she stays as she is, or flies
under:      db 0                    ; what we stand on
goto:       db 0                    ; 1 the bell, 2 we fell, 3 another weapon, 4 the organ loft, 5 a coffin, 6 the Librarian, 7 the map
            ; ---- cleared for each game
hintwas:    dw 0
nearp:      dw nearl
nearq:      dw nearl
scan:       dw ents
itvis:      db 0                    ; which things to take are near the view
hintup:     db 0
goes:       db 0                    ; not 0: off to another coffin
tuneoff:    db 0                    ; T
gnum:       db 0                    ; whom she fights in the loft event
vars:
sv0:                                ; ---- from here on it is written down at a coffin (SAVEV in save.asm goes up if this changes)
lifemax:    db 0
restx:      dw 0                    ; where we wake if we fall
resty:      dw 0
svwarm:     db 0                    ; in which castle
got:        db 0                    ; the powers she has: bit 0 the second jump, 1 the moth, 2 smoke, 3 the hound
beaten:     db 0                    ; the Organist plays no more
arm:        db 0                    ; 0 the sabre, 1 the pike, 2 the censer
arms:       db 0                    ; which of them she has
level:      db 0                    ; less one
learnt:     dw 0
need:       dw 0
wax:        dw 0
items_got:  ds 24                   ; a bit for each thing, by wing: standing, turned
broken:     ds 12                   ; cracked walls that are no more
candles:    db 0                    ; how many are out
have:       db 0                    ; bit 0 the coat, 1 the chart, 2 the powder, 3 the ring
whet:       db 0                    ; how often her blades have been whetted
seen:       ds 288                  ; what the map knows: 64 x 18 squares, a bit each, standing, turned
svout:      db 0                    ; where the sound goes (new things come last, so that older books can still be read: there they are 0)
slept:      ds 24                   ; the coffins she has lain in: by wing, standing, turned
sv1:
dust:       db 0
swung:     db 0                    ; she has just struck
atbed:      db 0                    ; at which coffin she stands
bedn:       db 0
ringt:      db 0
atkt:       db 0
cutl:       db 0                    ; this stroke has rung the bell already
twice:      db 0
reaching:   db 0                    ; she leaps for the end of a chain
pop1:       ds PSIZE                ; numbers that rise: how long yet, x, y, the number
pop2:       ds PSIZE
ember:      db 0                    ; how warm the hearth is
hx:         dw 0
hy:         dw 0
hyf:        db 0
hvx:        db 0
hvy:        dw 0
hmode:      db 0
hface:      db 0                    ; 0 right, 1 left
hcurl:      db 0
hwalk:      db 0
hwet:       db 0
hlife:      db 0
hinv:       db 0
hknock:     db 0
hdrop:      db 0
hcoy:       db 0
jbuf:       db 0
hcool:      db 0
bx:         dw 0
by:         dw 0
cry:        dw 0
sidebit:    db 0
itemn:      db 0
itbit:      db 0
gbit:       db 0                    ; the bit of the candle she fights for
noticet:    db 0
absent:     db 0
lead:       db 0
camby:      dw 0
camsx:      dw 0
camsy:      dw 0
varsend:
