; =====================================================================
;  The game.  One step for each picture of the film; everything that depends on the scenery comes with the picture (META, laid out in build.py).
; =====================================================================
SOLID       equ META                ; a bit for each 4 dots x 2 rows, 4 bytes a line, 28 lines
M_CSS       equ META+112
M_SFX       equ META+113
M_WAVE      equ META+114
M_PITCH     equ META+115
M_TYPES     equ META+116            ; for each of three kinds: dw drawing; db cells, rows, move (2 dots), fires?, (M_TO); how far down its first row is
M_RAY       equ META+140            ; where the ray is: x (2 dots), y
M_WEAK      equ META+142            ; x0 y0 x1 y1, 255 = nowhere
M_KEYED     equ META+163            ; so many bytes of small enemies are packed: 0 clear, 1 light, 2 dark, 3 red; `unpack` gives them their masks
M_TO        equ META+122            ; where `unpack` puts them: low here, high 8 further on
M_PITCH2    equ META+138            ; what is heard in its second field; M_WAVE has both waves, four bits each
M_ART       equ META+164
M_EVENTS    equ META+146            ; how many; then kind, x, y, what: 1 and 2 an enemy, 3 the ray is here, 4 a shot at us, 5 a shot in a direction, 6 the big one leaves,
                                    ; 7 on to picture x + 256 y (what = 1: only if we are low), 8 the mile is done, 9 the one at its end is here, 10 a pod, 11 the lit film is so far on (0: no more), 12 something hidden (more.asm)
NFOES       equ 12
FSIZE       equ 8                   ; +0 kind (0 none) +1 x in 2 dots +2 y at the start +3 age +4 path +5 hits it takes +6 y now +7 pictures yet until it fires.  Path: 0-15; bits 4-6 how it fires (FIRST), bit 7 it comes after us
NSHOTS      equ 7
NBULLS      equ 10
BSIZE       equ 9                   ; +0 there? +1 vx +3 x +5 vy +7 y, in 256ths of a dot
NBOOMS      equ 6                   ; +0 picture (0 none) +1 last +2 x +3 y

game_start: ld a,$08
            ld (LATCH),a
            ld hl,VRAM              ; blank, and a line above the panel
            ld de,VRAM+1
            ld bc,2047
            ld (hl),$AA
            ldir
            ld hl,VRAM+VROWS*32
            ld de,VRAM+VROWS*32+1
            ld bc,31
            ld (hl),$00
            ldir
            ld hl,KEYMASK           ; the tables for `unpack`
.tab:       ld c,l
            ld de,0                 ; D = mask, E = dots
            ld b,4
.dot:       sla d
            sla d
            sla e
            sla e
            rlc c
            rlc c
            ld a,c
            and 3
            jr z,.clear
            dec a
            jr z,.next1             ; 1: the light one, 0 in this set
            inc a
            or e
            ld e,a
            jr .next1
.clear:     ld a,d
            or 3
            ld d,a
.next1:     djnz .dot
            ld (hl),d
            inc h
            ld (hl),e
            dec h
            inc l
            jr nz,.tab
            call clear
            ld hl,FIRST_            ; the log as it was kept; or a new one
            ld de,sv0
            ld bc,sv1-sv0
            ldir
            call sv_find
            jr c,title
            ld de,10
            add hl,de
            ld de,sv0
            ld bc,sv1-sv0
            ldir
            call setout
; ================================================================ the title: film, with the tune; and the log
title:      call single
            ld a,$B0                ; fire, sonar; and T
            ld (okeys),a
            xor a
            ld (flash),a
            ld (tcount),a
            ld (boss),a
            ld hl,score             ; the last flight's score stays on the panel for a while
            ld a,(hl)
            inc hl
            or (hl)
            inc hl
            or (hl)
            call nz,panel_play
            xor a
            ld (shown),a
            ld a,(rmode)
            cp 2
            jr nc,.loop
            ld hl,R_ATTR
            ld de,R_ATTRN
            ld a,2
            call reel
            jr picked
.loop:      ld hl,SHOWS             ; the title, stories, pieces of the game, the log: db what is written on it (cinef), what the panel says (0 how to begin, 1 the keys); dw film, pictures
.show:      ld a,(hl)
            inc a
            jr z,.loop
            dec a
            ld (cinef),a
            inc hl
            ld a,(hl)
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            push hl
            push de
            push bc
            call show_word
            pop de
            pop hl
            call cine.old
            pop hl
            jr nc,.show
picked:     ld a,(pressed)
            rlca
            jp c,sndmenu
            jr start
show_word:  or a
            jr z,.w
            ld hl,pan_keys
            jp panel_text
.w:         ld hl,score             ; (the last flight's score stays for a while)
            ld a,(hl)
            inc hl
            or (hl)
            ld hl,shown
            jr z,.w1
            ld a,(hl)
            inc (hl)
            or a
            ret z
.w1:        jp pan_miles
; ================================================================ a new game
start:      call clear
            ld hl,0
            ld (best),hl
            xor a
            ld (best+2),a
            ld a,$30
            ld (okeys),a
            ld a,F_START
            call sfx
            xor a
            ld (cinef),a
            ld a,(mile0)
            ld (mile),a
            or a
            jr nz,.go
            ld hl,panwant
            ld b,32
.bl:        ld (hl),G_SP
            inc hl
            djnz .bl
            ld a,1
            ld (pannew),a
            ld hl,C_OPEN
            ld de,C_OPENN
            call cine
.go:
start_on:   call gamepart
            call twice
            ld a,3
            ld (ships),a
            ld (pings),a
            ld a,1
            ld (wpn),a
            ld a,SHIELD
            ld (shield),a
            ld (dirty),a
            ld a,14
            ld (px),a
            ld a,24
            ld (py),a
            ld a,50
            ld (inv),a
            call mile_at
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (cu),de
            ld a,(mile)             ; (deeper down, a better gun to begin with)
            or a
            jr z,.w
            ld a,2
            ld (wpn),a
.w:         call carry
            call set_gun
            call ask_t
            jr picture
clear:      ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            ret
; -> HL = this mile's entry: where it begins, where the end of its one is, how many forms, and what each can take
mile_at:    ld a,(mile)
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,MILET
            add hl,de
            ret
; ================================================================ a picture
; the next one is asked for before this one is shown: the card gets it ready meanwhile
show:       ld a,(savenow)
            or a
            jr z,.no
            xor a
            ld (savenow),a
            call present            ; (what is saved goes by way of BUF)
            call sv_save
            ld a,(bufhi)
            call setbuf
            call ask_t
            jr picture
.no:        call ask_t
            call queue
picture:    call tickcode
            call get_t
            call read_stop
            ld a,4
            call tickpoll
            call controls           ; (as late as can be: what is made now is seen a picture later)
            ld a,(pressed)
            bit 6,a
            call nz,pause
            call tickcode
            call move
            call ping_key
            call tickcode
            call shots_move
            call pod_move
            call hid_move
            ld a,4
            call tickpoll
            ld a,(M_CSS)
            ld (css),a
            call voice
            call tickcode
            call foes_move
            call tickcode
            call unpack
            call events
            ld a,4
            call tickpoll
            call foes_fire
            call ping_hits
            call tickcode
            call foes_hit
            ld a,4
            call tickv
            call weak
            call pod_take
            call tickcode
            call shots_wall
            call tickcode
            call bulls_wall
            call tickcode
            call walls
            ld a,4
            call tickpoll
            ld a,(ready)            ; behind?  (the last picture is on the screen already, and half its time gone.)  Then what is only for show is left out: bubbles,
            or a                    ; every other look of an explosion
            jr nz,.time
            ld a,(fields)
            or a
            jr z,.time
            ld a,6
            ld (busy),a
.time:      call foes_draw
            call tickcode
            call pod_draw
            call shots_draw
            call tickcode
            call me_out
            call bulls_draw
            call tickcode
            call booms_draw
            call ring_draw
            call hid_draw
            call tally_draw
            ld a,(overt)            ; no ships left: a last look
            or a
            jr z,.on
            ld hl,t_over
            ld a,(bufhi)
            add a,3
            ld d,a
            ld e,24*32+9-$300
            call print
.on:        ld a,4
            call tickpoll
            ld a,(dirty)
            or a
            call nz,panel_play
            call tickcode
            call shaken
            ld hl,blink
            inc (hl)
            ld a,(overt)
            or a
            jr z,.film
            dec a
            ld (overt),a
            jr nz,.film
            jp gameover
.film:      ld a,(goclip)           ; it has been hit once too often
            or a
            jr nz,.other
            ld a,(cleared)
            or a
            jp nz,.mile
            call forward
            call tickcode
            jp show
.other:     xor a
            ld (goclip),a
            call forward            ; (its films are in step, one after the other: the next form is LOOPN further on)
            call mile_at
            inc hl
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(boss)
            cp (hl)
            jr z,.dies
            inc a
            ld (boss),a
            call boss_hp
            ld hl,(cu)
            ld de,LOOPN
            add hl,de
            ld (cu),hl
            jp show
.dies:      ld (cu),de
            ld a,DYING
            ld (boss),a
            ld (dirty),a
            call nobody
            call fallen
            jp show
.mile:      call tallying           ; what it came to, first
            jp c,show
            xor a                   ; a mile further down
            ld (cleared),a
            ld (boss),a
            ld (wantlit),a
            ld hl,mile
            inc (hl)
            ld a,(hl)
            cp MILES
            jr z,finale
            inc a
            ld hl,reach
            cp (hl)
            jr c,.had
            jr z,.had
            ld (hl),a
            ld (savenow),a
.had:       ld hl,lnew
            ld a,(hl)
            ld (hl),0
            ld hl,savenow
            or (hl)
            ld (hl),a
            ld a,SHIELD
            ld (shield),a
            ld (dirty),a
            call forward
            call tickcode
            jp show
finale:     ld a,(ships)            ; 5000 for each ship that is left
            ld b,a
            inc b
.b:         push bc
            ld de,$0500
            call points
            pop bc
            djnz .b
            xor a
            ld (cinef),a
            ld (mile0),a
            ld hl,panwant
            ld b,24
.bl:        ld (hl),G_SP
            inc hl
            djnz .bl
            call panel_score
            ld hl,C_END
            ld de,C_ENDN
            call cine
            ld a,(lights)
            cp 63
            ld hl,C_ALL             ; (whoever has found all six lanterns sees where they belong)
            ld de,C_ALLN
            call z,cine
            jp flown
; form A of the one at the end: what it can take
boss_hp:    push hl
            push af
            call mile_at
            pop af
            push de
            ld e,a
            ld d,0
            add hl,de
            ld de,4
            add hl,de
            pop de
            ld a,(hl)
            push bc
            call boss_deep
            pop bc
            ld (dirty),a
            pop hl
            ret
pause:      call read_stop0
            call flush
            ld hl,(bufat)           ; (the one last shown, over and over)
            push hl
            ld hl,(readyat)
            ld (bufat),hl
            ld a,1
            ld (paused),a
.w:         call controls
            call present
            ld a,(pressed)
            bit 6,a
            jr z,.w
            xor a
            ld (paused),a
            pop hl
            ld (bufat),hl
            ret
read_stop0: call quiet              ; (a real card must be heard out before it is told to stop)
            ret

; ================================================================ the film
; The next picture is asked for: 2K
ask:        ld hl,(cu)
            ld a,(bhit)             ; the one at the end has been hit: the same picture of it, but alight and knocked back
            or a
            jr z,.calm
            dec a
            ld (bhit),a
            ld a,(boss)
            dec a
            cp 3
            jr nc,.calm
            ld a,(mile)
            add a,a
            ld e,a
            ld d,0
            push hl
            ld hl,HURTAT
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            pop hl
            add hl,de
.calm:
            ld de,T0                ; (what is two screens high has a place of its own on the card: ask_2)
            or a
            sbc hl,de
            ld de,FILMU+T0
            jr c,.k
            ld de,FILMU+T0-TN
.k:         add hl,de
            xor a
            add hl,hl
            rla
            add hl,hl
            rla
            jp read_begin
get:        ld hl,(bufhi-1)
            ld l,0
            ld de,0
            ld b,4
.s:         push bc
            call read_sector
            pop bc
            jr c,.bad
            djnz .s
            ret
.bad:       ld hl,errors
            inc (hl)
            call read_stop
            call ask
            jr get
; On by a picture, or where its events said; and between the dark film and the lit one
forward:    ld hl,(jump)
            ld a,h
            or l
            jr z,.next
            ld (cu),hl
            ld hl,0
            ld (jump),hl
            ret
.next:      ld hl,(cu)
            inc hl
            ld de,(zone)
            ld a,d
            or e
            jr z,.put
            ld a,(wantlit)
            or a
            jr z,.lit
            xor a
            ld (wantlit),a
            ld a,(lit)
            or a
            ld a,LITN
            ld (lit),a
            jr nz,.put              ; (it was lit already: longer, then)
            add hl,de
            jr .put
.lit:       ld a,(lit)
            or a
            jr z,.put
            dec a
            ld (lit),a
            jr nz,.put
            sbc hl,de
.put:       ld (cu),hl
            ret
LITN        equ 90
DYING       equ 255
; It shakes: a row further down, every other time
shaken:     ld a,(M_SFX)
            and 128
            ld hl,quake
            or (hl)
            ret z
            ld a,(hl)
            or a
            jr z,.f
            dec (hl)
.f:         ld a,(blink)
            rra
            ret c
            ld a,(bufhi)
            ld b,a
            add a,6
            ld h,a
            inc a
            ld d,a
            ld a,b
            ld bc,32
            ld l,55*32-$600
            ld e,b
            ldir
            ld h,a
            ld l,32
            ld (bufat),hl
            ret
; what the picture says happens now
events:     ld hl,M_EVENTS
            ld a,(hl)
            or a
            ret z
            ld b,a
            inc hl
.e:         push bc
            ld a,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld e,(hl)
            inc hl
            push hl
            push af
            ld a,2
            call tickv
            pop af
            call .do
            pop hl
            pop bc
            djnz .e
            ret
.do:        cp 3
            jr c,foe_new
            jr z,.ray
            cp 5
            jp c,bull_aimed
            jp z,bull_dir
            cp 7
            jr z,.jump
            jr nc,.more
            xor a                   ; it leaves
            ld (rayhp),a
            ret
.ray:       ld a,c
            ld (rayhp),a
            ld hl,came
            inc (hl)
            ret
.jump:      ld a,e                  ; the low way only for those who are low
            or a
            jr z,.j
            ld a,(py)
            cp FORKY
            ret c
.j:         ld (jump),bc
            ld a,(whale)            ; back from the whales' road
            or a
            ret z
            xor a
            ld (whale),a
            jp dazed
.more:      cp 9
            jr c,.clear
            jr z,.boss
            cp 11
            jr c,.pod
            jp nz,hid_new
            ld (zone),bc
            ld a,b
            or c
            ret nz
            ld (lit),a
            ld (wantlit),a
            ret
.clear:     ld (cleared),a
            ret
.boss:      ld a,1
            ld (boss),a
            jp boss_hp
.pod:       call pod_deep
            ret nz
            ld hl,pod
            ld (hl),e
            ld a,255                ; (its drawing has yet to be unpacked)
            ld (podcss),a
            inc hl
            ld (hl),63
            inc hl
            ld (hl),b
            inc hl
            ld (hl),0
            ret
; ================================================================ enemies.  A = 1 or 2, C = x, B = y, E = path
foe_new:    ld d,a
            ld hl,foes
            ld a,NFOES
.f:         inc (hl)
            dec (hl)
            jr z,.here
            push de
            ld de,FSIZE
            add hl,de
            pop de
            dec a
            jr nz,.f
            ret
.here:      ld a,(nfoes)            ; only the first of them is announced: the creatures have voices (tools/score.py)
            or a
            jr nz,.quiet
            ld a,F_FOE
            call sfx
.quiet:
            ld (hl),d
            inc hl
            ld (hl),c
            inc hl
            ld (hl),b
            inc hl
            ld (hl),0
            inc hl
            ld (hl),e
            inc hl
            push de
            ld a,(mile)             ; what it takes: more, further down
            add a,a
            add a,d
            ld e,a
            ld d,0
            push hl
            ld hl,TOUGH-1
            add hl,de
            ld a,(hl)
            pop hl
            pop de
            ld (hl),a
            inc hl
            ld (hl),b
            inc hl
            ld a,e
            rrca
            rrca
            rrca
            rrca
            and 7
            push hl
            ld hl,FIRST
            add a,l
            ld l,a
            jr nc,.f1
            inc h
.f1:        ld a,(hl)
            pop hl
            ld (hl),a
            ld hl,alive-1
            ld e,d
            ld d,0
            add hl,de
            ld (hl),1
            ld hl,nfoes
            inc (hl)
            ld hl,came
            inc (hl)
            ret
TOUGH:      db 1,3,1,3,1,4,2,4,2,5,2,6
; how the quick ones fire: 0 not, 1 at us, 2 at us and again, 3 straight ahead, 4 three ways, 5 up and down, 6 at us, late, 7 straight ahead, again and again.  First after so many pictures; then again
FIRST:      db 0,20,14,16,24,22,32,12
AGAIN:      db 0,0,30,0,0,24,0,22
foes_move:  ld hl,0
            ld (alive),hl
            ld hl,nfoes             ; so many at most: no need to look further than the last of them
            ld a,(hl)
            or a
            ret z
            ld (left),a
            ld (hl),0
            ld ix,foes
            ld b,NFOES
.f:         ld a,(ix+0)
            or a
            jp z,.z
            ld c,a
            ld a,3
            call tickv
            ld a,c
            ld hl,M_TYPES+4
            dec a
            jr z,.k
            ld hl,M_TYPES+12
.k:         ld c,a
            ld a,(ix+1)
            add a,(hl)
            ld (ix+1),a
            cp -12
            jr nc,.in
            cp 128
            jr c,.in
            ld (ix+0),0             ; gone past us
            jr .n
.in:        ld a,c
            ld hl,alive
            add a,l
            ld l,a
            jr nc,.nc
            inc h
.nc:        ld (hl),1
            ld hl,nfoes
            inc (hl)
            ld a,(ix+3)
            inc a
            and 127
            ld (ix+3),a
            ld e,a
            bit 7,(ix+4)            ; after us: for a while, a row every other picture
            jr z,.own
            sub 12
            cp 20
            jr nc,.own
            rra
            jr c,.own
            ld a,(py)
            cp (ix+6)
            jr z,.own
            jr c,.up
            inc (ix+2)
            jr .own
.up:        dec (ix+2)
.own:       ld a,(ix+4)             ; its path: 128 bytes each
            and 15
            srl a
            ld d,a
            ld a,e
            jr nc,.lo
            or 128
.lo:        ld e,a
            ld hl,PATHS
            add hl,de
            ld a,(ix+2)
            add a,(hl)
            ld (ix+6),a
            ld a,(ix+7)
            or a
            jr z,.n
            dec a
            ld (ix+7),a
            jr nz,.n
            dec a                   ; 255: now
            ld (ix+7),a
            ld (firing),a
.n:         ld hl,left
            dec (hl)
            ret z
.z:         ld de,FSIZE
            add ix,de
            dec b
            jp nz,.f
            ret
; those whose moment it is fire at us
foes_fire:  ld a,(overt)
            ld hl,gone
            or (hl)
            ret nz
            ld hl,firing
            ld a,(M_TYPES+13)
            or (hl)
            ld (hl),0
            jp z,.ray
            ld ix,foes
            ld b,NFOES
.f:         ld a,(ix+0)
            or a
            jr z,.n
            dec a
            jr z,.quick
            ld a,(M_TYPES+13)       ; the slow ones: all together, when they light up
            or a
            jr z,.n
            jr .now
.quick:     ld a,(ix+7)             ; the others each in its own time
            inc a
            jr nz,.n
            call .how
            ld de,AGAIN
            add hl,de
            ld a,(hl)
            ld (ix+7),a
.now:       ld a,(ix+6)          ; (only who can be seen)
            ld hl,cam
            sub (hl)
            cp 48
            jr nc,.n
            ld a,(ix+1)
            cp 58
            jr nc,.n
            cp 20                   ; (not from so near that nobody could see it come)
            jr c,.n
            add a,a
            add a,4
            ld c,a
            push bc
            ld a,(ix+6)
            add a,3
            ld b,a
            call .fire
            call tickcode
            pop bc
.n:         ld de,FSIZE
            add ix,de
            djnz .f
            call tickcode
.ray:       ld a,(rayhp)
            or a
            ret z
            ld a,(M_TYPES+21)
            or a
            ret z
            ld a,(M_RAY)
            cp 52
            ret nc
            add a,a
            add a,16
            ld c,a
            ld a,(M_RAY+1)
            add a,12
            ld b,a
            push bc
            call bull_aimed
            pop bc
            push bc
            ld e,1
            call bull_dir
            pop bc
            ld e,3
            jp bull_dir
.how:       ld a,(ix+4)             ; -> HL, A: how it fires
            rrca
            rrca
            rrca
            rrca
            and 7
            ld l,a
            ld h,0
            ret
.fire:      call .how
            or a
            jr z,.aim               ; (a slow one that has not been told)
            cp 3
            jr c,.aim
            jr z,.ahead
            cp 5
            jr c,.three
            jr z,.updown
            cp 7
            jr z,.ahead
.aim:       jp bull_aimed
.ahead:     ld e,3
            jp bull_dir
.three:     push bc
            ld e,3
            call bull_dir
            pop bc
            push bc
            ld e,0
.pair:      push de
            call bull_dir
            pop de
            pop bc
            inc e
            jp bull_dir
.updown:    push bc
            ld e,5
            jr .pair
; Half of the ray, packed: kept until the picture that shows it
unpack:     ld a,(M_TO+8)
            or a
            ret z
            ld d,a
            ld a,(M_TO)
            ld e,a
            ld a,(M_KEYED)
            or a
            ret z
            ld c,a
            ld b,0
            ld hl,M_ART
.l:         ld a,c
            sub 22
            jr c,.last
            jr z,.last
            push af
            ld c,22
            ldir
            call tickcode
            pop af
            ld c,a
            jr .l
.last:      ldir
            jp tickcode
; A packed drawing, as `spr_go`: HL = its bytes (all in one page), A = cells, D = rows, C = left (a multiple of 4), B = top.  0 clear, 1 the light one, 2 dark, 3 red
key_go:     ld e,a
            ld a,b
            or a
            jp p,.top
            neg
            ld b,a
            ld a,d
            sub b
            ret c
            ret z
            ld d,a
            ld a,l
.sk:        add a,e
            djnz .sk
            ld l,a
.top:       ld a,ROWS
            sub b
            ret c
            ret z
            cp d
            jr nc,.fits
            ld d,a
.fits:      xor a
            ld (.cut+1),a
            sra c
            sra c
            jp p,.left
            ld a,c
            neg
            cp e
            ret nc
            ld (.cut+1),a
            ld c,a
            add a,l
            ld l,a
            ld a,e
            sub c
            ld e,a
            ld c,0
.left:      ld a,32
            sub c
            ret c
            ret z
            cp e
            jr nc,.in
            push af
            sub e
            neg
            ld (.cut+1),a
            pop af
            ld e,a
.in:        push de
            ex de,hl
            ld a,b
            call shots_draw.row     ; HL = row A, cell C
            pop bc                  ; B = rows, C = cells
            ld ixl,b
            ld a,33                 ; (one more than the way to the next row: see there)
            sub c
            ld (.stride+1),a
            ld a,c
            cp 4
            ld a,1
            jr nc,.m
            ld a,3
.m:         ld (.due+1),a
            ld a,(busy)
            inc a
            ld (busy),a
            push hl
            ld b,0
            ld h,b
            ld l,c
            ld a,(css)
            or a
            jr nz,.cold
            add hl,hl               ; 8 bytes a cell
            add hl,hl
            add hl,hl
            ld bc,.end
            jr .far
.cold:      ld a,c
            add hl,hl               ; 12
            add hl,bc
            add hl,hl
            add hl,hl
            ld bc,.cend
.far:       ld a,c
            sub l
            ld (.go+1),a
            ld a,b
            sbc a,h
            ld (.go+2),a
            pop hl
            ld b,HIGH(KEYMASK)
.go:        jp 0
            rept 14
            ld a,(de)
            ld c,a
            inc e
            ld a,(bc)
            and (hl)
            or c
            ld (hl),a
            inc l
            endr
.end:       dec ixl
            ret z
            ld a,ixl
.due:       and 1
            jr nz,.skip
            exx
            add hl,de
            ld c,h
            ld a,(bc)
            ld (LATCH),a
            exx
.skip:      ld a,(LATCH)
            rlca
            call nc,looked
.cut:       ld a,0
            add a,e
            ld e,a
.stride:    ld a,0                  ; from the last cell, not the one after it: INC L of a last cell at $FF is 0 already, and
            dec l                   ; the carry would be lost (it was: cut off by the right edge, the rest was drawn eight rows up)
            add a,l
            ld l,a
            jp nc,.go
            inc h
            jp .go
            rept 12
            ld a,(de)               ; (the light one is 0 here: its dots come from a table)
            ld c,a
            inc e
            ld a,(bc)
            and (hl)
            ld (hl),a
            inc b
            ld a,(bc)
            or (hl)
            ld (hl),a
            dec b
            inc l
            endr
.cend:      jp .end
; ---------------------------------------------------------------- shots against enemies, and enemies against us
foes_hit:   ld a,(nfoes)
            or a
            jp z,.ray
            ld (left),a
            ld ix,foes
            ld b,NFOES
.f:         push bc
            ld a,(ix+0)
            or a
            jr z,.z
            ld a,(blink)            ; (half of them in each picture: nothing can cross one in two)
            xor b
            rra
            jr c,.n
            ld a,(ix+1)
            cp 62
            jr nc,.n                ; (off the right or the left)
            ld c,a
            ld a,(ix+6)             ; (or above or below the screen)
            ld hl,cam
            sub (hl)
            cp 56
            jr c,.v
            cp 236
            jr c,.n
.v:         ld a,c
            add a,a
            ld (ex_),a
            ld a,(ix+6)
            ld (ey_),a
            ld hl,W1
            ld a,(ix+0)
            dec a
            jr z,.k
            ld hl,W2
.k:         ld a,1
            call tickv
            ld a,(ix+1)             ; (not before all of it is in the picture)
            cp 56
            jr nc,.us
            call shot_in
            jr nc,.us
            ld a,(ix+5)
            ld hl,dmg
            sub (hl)
            ld (ix+5),a
            jr z,.dies
            jr c,.dies
            ld a,F_HIT
            call sfx
            jr .us
.dies:      call foe_dies
            jr .n
.us:        call me_in
            jr nc,.n
            call foe_dies
            call hurt
.n:         ld hl,left
            dec (hl)
            jr nz,.z
            pop bc
            jr .ray
.z:         ld de,FSIZE
            add ix,de
            pop bc
            ld a,b
            cp 5
            call z,tickcode
            dec b
            jp nz,.f
; the ray
.ray:       ld a,(rayhp)
            or a
            ret z
            ld a,(M_RAY)
            cp 60
            ret nc
            add a,a
            ld (ex_),a
            ld a,(M_RAY+1)
            add a,5
            ld (ey_),a
            ld hl,W3
            ld a,(M_RAY)
            cp 48
            jr nc,.rus
            call shot_in
            jr nc,.rus
            ld a,F_HIT
            call sfx
            ld a,(dmg)
            ld c,a
            ld hl,rayhp
            ld a,(hl)
            sub c
            jr nc,.rh
            xor a
.rh:        ld (hl),a
            jr nz,.rus
            ld hl,sunk
            inc (hl)
            ld de,$0200
            call points
            ld a,F_BOOM
            call sfx
            ld a,8
            ld (quake),a
            ld a,(ex_)
            ld c,a
            ld a,(ey_)
            ld b,a
            push bc
            call boom
            pop bc
            ld a,c
            add a,12
            ld c,a
            ld a,b
            add a,3
            ld b,a
            push bc
            call boom
            pop bc
            ld a,c
            add a,12
            ld c,a
            ld a,b
            sub 5
            ld b,a
            jp boom
.rus:       call me_in
            ret nc
            jp hurt
foe_dies:   ld hl,sunk
            inc (hl)
            ld a,(ix+0)
            ld (ix+0),0
            ld de,$0010
            dec a
            jr z,.p
            ld de,$0020
.p:         call points
            ld a,F_GONE
            call sfx
            ld a,(ex_)
            ld c,a
            ld a,(ey_)
            sub 2
            ld b,a
            jp boom
; Is a shot in the box at (ex_, ey_), HL: its width, height?  C = yes; the shot is used up
shot_in:    push hl                 ; (the box is kept: `me_in` wants it next)
            ld a,(hl)
            add a,7
            ld (.w+1),a
            inc hl
            ld a,(wext)             ; (a better gun's shot is taller)
            ld e,a
            add a,a
            add a,(hl)
            ld (.h+1),a
            ld a,(ey_)
            sub e
            dec a
            ld e,a
            ld a,(ex_)
            sub 7
            ld d,a
            ld hl,shots
            ld b,NSHOTS
.s:         ld a,(hl)
            inc hl
            or a
            jr z,.n
            sub d
.w:         cp 0
            jr nc,.n
            ld a,(hl)
            sub e
.h:         cp 0
            jr c,.hit
.n:         inc hl
            djnz .s
            pop hl
            or a
            ret
.hit:       ld a,(hl)
            ld (shoty),a
            sub 2
            ld b,a
            dec hl
            ld a,(hl)
            add a,4
            ld c,a
            ld (hl),0
            call spark
            pop hl
            scf
            ret
; Are we in it?  C = yes
me_in:      ld a,(inv)
            ld c,a
            ld a,(gone)
            or c
            ret nz                  ; (NC)
            ld a,(px)
            add a,16
            ld de,ex_
            ex de,hl
            sub (hl)
            ex de,hl
            ld c,a
            ld a,(hl)
            add a,11
            ld b,a
            ld a,c
            cp b
            ret nc
            inc hl
            ld a,(py)
            add a,6
            ld de,ey_
            ex de,hl
            sub (hl)
            ex de,hl
            ld c,a
            ld a,(hl)
            add a,3
            ld b,a
            ld a,c
            cp b
            ret
; ---------------------------------------------------------------- drawing them, with what came with the picture
foes_draw:  ld a,(rayhp)
            or a
            jr z,.small
            ld a,(M_RAY)
            ld b,a
            add a,32
            cp 96
            ld a,b
            jr nc,.small
            add a,a
            and $FC
            ld c,a
            ld a,(M_RAY+1)
            ld b,a
            ld ix,M_TYPES+16
            ld hl,M_KEYED           ; (the ray is always packed)
            ld a,(hl)
            push af
            ld (hl),1
            call .put
            pop af
            ld (M_KEYED),a
            ld a,16
            call tickpoll
.small:     ld a,(nfoes)
            or a
            ret z
            ld (left),a
            ld iy,foes
            ld b,NFOES
.f:         push bc
            ld a,(iy+0)
            or a
            jr z,.z
            ld c,a
            ld a,(iy+6)             ; above or below the screen: nothing to draw
            ld hl,cam
            sub (hl)
            cp 56
            jr c,.v
            cp 228
            jr nc,.v
            ld a,1
            call tickv
            jr .n
.v:         call tickcode
            ld a,c
            ld ix,M_TYPES
            dec a
            jr z,.k
            ld ix,M_TYPES+8
.k:         ld a,(iy+1)
            ld b,a
            add a,64
            cp 128
            jr nc,.n                ; (still beyond the right edge)
            ld a,b
            add a,a
            and $FC
            ld c,a
            ld b,(iy+6)
            call .put
            ld a,7
            call tickv
.n:         ld hl,left
            dec (hl)
            jr z,.last
.z:         ld de,FSIZE
            add iy,de
            pop bc
            djnz .f
            push bc
.last:      pop bc
            ld a,1
            jp tickpoll
.put:       ld l,(ix+0)
            ld h,(ix+1)
            ld a,(ix+2)
            or a
            ret z
            ld e,a
            ld a,b
            add a,(ix+7)            ; (empty rows are not sent)
            ld b,a
            ld a,(cam)
            ld d,a
            ld a,b
            sub d
            ld b,a
            ld a,e
            ld d,(ix+3)
            ld a,(M_KEYED)
            or a
            ld a,e
            jp nz,key_go
            jp spr_go
; ================================================================ explosions and sparks.  C = x, B = y
boom:       ld de,$0601
            jr fx_new
spark:      ld de,$0807
fx_new:     ld hl,booms
            ld a,NBOOMS
.l:         inc (hl)
            dec (hl)
            jr z,.here
            inc hl
            inc hl
            inc hl
            inc hl
            dec a
            jr nz,.l
            ret
.here:      ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld a,c
            and $FE
            ld (hl),a
            inc hl
            ld (hl),b
            ret
booms_draw: ld hl,booms             ; (mostly there is none)
            ld de,4
            ld b,NBOOMS
            xor a
.any:       or (hl)
            add hl,de
            djnz .any
            or a
            ret z
            ld iy,booms
            ld b,NBOOMS
.b:         ld a,(iy+0)
            or a
            jr z,.n
            push bc
            ld c,a
            ld a,(busy)             ; (on a crowded picture they flicker)
            cp 6
            ld a,c
            jr c,.d
            rrca
            jr c,.old
            ld a,c
.d:         add a,a
            ld e,a
            ld d,0
            ld hl,A_BOOM-2
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            pop ix
            ld c,(ix-2)             ; (how far in and down what is left of the drawing begins)
            ld a,(iy+2)
            add a,c
            ld c,a
            ld a,(iy+3)
            add a,(ix-1)
            ld b,a
            bit 7,c                 ; (127 and more would be left of the picture)
            call z,sprite
            ld a,1
            call tickpoll
.old:       pop bc
            ld a,(iy+0)
            cp (iy+1)
            inc a
            jr c,.k
            xor a
.k:         ld (iy+0),a
.n:         ld de,4
            add iy,de
            djnz .b
            ret
; ================================================================ us
move:       call outside
            ret c
            ld a,(gone)
            or a
            jr z,.here
            dec a                   ; the next ship comes when the last one has burnt out
            ld (gone),a
            ret nz
            ld a,(ships)
            or a
            ret z
            ld a,8
            ld (px),a
            call berth
            ld a,75
            ld (inv),a
            ld a,SHIELD
            ld (shield),a
            ld (dirty),a
            ret
.here:      ld hl,inv
            ld a,(hl)
            or a
            jr z,.i
            dec (hl)
.i:         ld hl,held
            ld de,px
            ld a,(de)
            bit 2,(hl)
            jr z,.r
            sub 2
            jr nc,.r
            xor a
.r:         bit 3,(hl)
            jr z,.x
            add a,2
            cp 106
            jr c,.x
            ld a,104
.x:         ld (de),a
            inc de
            ld a,(de)
            ld c,0
            bit 0,(hl)
            jr z,.d
            inc c
            sub 2
            jr nc,.d
            xor a
.d:         bit 1,(hl)
            jr z,.y
            ld c,2
            add a,2
.ym:        cp 48
            jr c,.y
            sub 2
.y:         ld (de),a
            ld a,c
            ld (tilt),a
            ld a,(cool)
            or a
            jr z,.may
            dec a
            ld (cool),a
            ret
.may:       bit 4,(hl)
            ret z
            ld a,(rapid)
            or a
            ld a,FIRERATE
            jr z,.slow
            ld a,FASTRATE
.slow:      ld (cool),a
            ld a,(px)
            add a,16
            ld c,a
            ld a,(py)
            add a,5
            ld b,a
            call .shoot
            ld a,(drone)            ; the little one fires every other time
            or a
            ret z
            ld hl,dturn
            inc (hl)
            bit 0,(hl)
            ret z
            call drone_at
            ld a,c
            add a,8
            ld c,a
            inc b
            inc b
.shoot:     ld hl,shots
            ld e,NSHOTS
.s:         ld a,(hl)
            or a
            jr z,.new
            inc hl
            inc hl
            dec e
            jr nz,.s
            ret
.new:       ld a,c
            and $FC
            ld (hl),a
            inc hl
            ld (hl),b
            ld a,F_SHOT
            call sfx
            ld a,(sfxpri)
            cp F_SHOT
            ret nz                  ; (something greater is to be heard)
            ld a,(wext)             ; 0, 2, 4
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,fx_shot
            add hl,de
            ld (sfxp),hl
            ret
; where the little one is, C, B: where we were some pictures ago, and a little above
drone_at:   ld a,(blink)
            sub 11
            call trail_at
            ld a,(hl)
            sub 4
            jr nc,.x
            xor a
.x:         ld c,a
            inc hl
            ld a,(hl)
            add a,11
            cp 13+11                ; (no room above: below)
            jr c,.y
            sub 20
.y:         ld b,a
            ret
trail_at:   and 15
            add a,a
            ld l,a
            ld h,0
            ld de,trail
            add hl,de
            ret
; A free place for a new ship, as near the middle as can be
berth:      ld b,12
            ld hl,BERTHS
.t:         ld a,(hl)
            inc hl
            push hl
            push bc
            ld hl,cam
            add a,(hl)
            ld (py),a
            call inwall
            pop bc
            pop hl
            ret z
            djnz .t
            ret
BERTHS:     db 24,20,28,16,32,12,36,8,40,4,44,24
; Is C = x, B = y solid?  NZ = yes.  Keeps BC
solidat:    ld a,b
.m:         and $FE                 ; (get_t sees to it that this fits the place)
            add a,a
            ld l,a
            ld a,c
            rlca
            rlca
            rlca
            and 3
            or l
            ld l,a
            ld h,HIGH(SOLID)
            ld a,c
            rrca
            rrca
            and 7
            ld e,a
            ld d,0
            ld a,(hl)
            ld hl,SBITS
            add hl,de
            and (hl)
            ret
SBITS:      db 128,64,32,16,8,4,2,1
            assert LOW(SOLID) == 0
inwall:     ld a,(px)
            add a,4
            ld c,a
            ld a,(py)
            add a,2
            ld b,a
            call .two
            ret nz
            ld a,c
            add a,6
            ld c,a
            call .two
            ret nz
            ld a,c
            add a,6
            ld c,a
.two:       call solidat
            ret nz
            ld a,b
            add a,4
            ld b,a
            call solidat
            ret nz
            ld a,b
            sub 4
            ld b,a
            xor a
            ret
walls:      ld a,(inv)
            ld hl,gone
            or (hl)
            ret nz
            call inwall
            ret z
; Something has hit us
hurt:       ld a,(inv)
            ld hl,gone
            or (hl)
            ret nz
            ld a,(boss)             ; (it is dead: nothing hurts now)
            inc a
            ret z
            ld hl,bubble
            ld a,(hl)
            or a
            jr z,.hull
            dec (hl)
            ld a,40
            ld (inv),a
            ld a,F_GLANCE
            jp sfx
.hull:      ld hl,hits
            inc (hl)
            ld a,F_HURT
            call sfx
            ld a,60
            ld (inv),a
            ld (dirty),a
            ld a,6
            ld (quake),a
            ld hl,shield
            dec (hl)
            ret nz
            ld a,(px)               ; the ship is lost
            ld c,a
            ld a,(py)
            sub 2
            ld b,a
            push bc
            call boom
            pop bc
            ld a,c
            add a,8
            ld c,a
            inc b
            call boom
            ld a,F_BOOM
            call sfx
            ld a,16
            ld (quake),a
            ld a,30
            ld (gone),a
            xor a
            ld (rapid),a
            ld (drone),a
            ld hl,wpn               ; the next one's gun is not as good
            ld a,(hl)
            dec a
            jr z,.gun
            ld c,a
            ld a,(mile)             ; (past the first mile never the poorest: there it takes too long)
            or a
            ld a,c
            jr z,.pt
            cp 2
            jr c,.gun
.pt:        ld (hl),a
.gun:       call set_gun
            ld a,(pings)
            cp 2
            jr nc,.png
            ld a,2
            ld (pings),a
.png:       ld hl,ships
            dec (hl)
            ret nz
            ld a,255
            ld (gone),a
            ld a,60
            ld (overt),a
            ret
; (the end of me_out, voice.asm)
out_back:   push bc
            push hl
            push de
.n:         ld bc,0
            ldir
            pop de
            ld hl,32
            add hl,de
            ex de,hl
            pop hl
            ld c,8
            add hl,bc
            call tickcode
            pop bc
            djnz out_back
            ret
me_draw:    ld a,(blink)            ; where we are is remembered, 16 pictures
            call trail_at
            ld a,(px)
            ld (hl),a
            inc hl
            ld a,(py)
            ld (hl),a
            ld a,(gone)
            or a
            ret nz
            ld a,(css)              ; our drawings are kept once: in other colours they are done over
            ld hl,mecss
            cp (hl)
            call nz,recolour
            call bubbles
            ld a,(drone)
            or a
            jr z,.us
            call drone_at
            ld ix,DRONE
            call sprite
.us:        ld a,(inv)
            and 2
            jp nz,.ring
            ld a,(held)             ; the screw: faster ahead, slower back
            ld hl,screw
            inc (hl)
            bit 3,a
            jr z,.s1
            inc (hl)
.s1:        bit 2,a
            jr z,.s2
            dec (hl)
            ld a,(blink)
            and 1
            add a,(hl)
            ld (hl),a
.s2:        ld a,(hl)
            and 6
            ld e,a
            ld d,0
            ld hl,A_SCREW
            call .one
            ld a,(px)
            sub 6
            ld c,a
            ld a,(tilt)             ; (its shaft goes up and down with the stern)
            ld b,a
            or a
            jr z,.lev
            ld a,3
            sub b
            sub b
            neg
.lev:       ld b,a
            ld a,(py)
            sub b
            ld b,a
            call sprite
            ld a,(tilt)
            add a,a
            ld e,a
            ld d,0
            ld hl,A_ME
            call .one
            ld a,(px)
            dec a
            dec a
            ld c,a
            ld a,(py)
            dec a
            add a,(ix-1)            ; (without its empty rows)
            ld b,a
            call sprite
            ld a,(cool)             ; the flash of the gun
            cp FASTRATE-1
            jr c,.ring
            ld hl,rapid
            inc (hl)
            dec (hl)
            jr nz,.fl
            cp FIRERATE-1
            jr c,.ring
.fl:        ld a,(px)
            add a,18
            and $FE
            ld c,a
            ld a,(css)
            or a
            ld a,$55
            jr z,.fc
            xor a
.fc:        ld e,a
            ld a,(py)
            add a,3
            ld hl,cam
            sub (hl)
            call shots_draw.at
            ld bc,32
            ld (hl),e
            add hl,bc
            ld (hl),e
            inc l
            ld (hl),e
            add hl,bc
            ld (hl),e
            dec l
            ld (hl),e
            add hl,bc
            ld (hl),e
.ring:      ld a,6
            call tickpoll
            ld a,(busy)
            cp 6
            jr c,.rg
            ld a,(blink)
            rra
            ret c
.rg:        ld a,(bubble)           ; what is left of the bubble: every fourth dot of a ring, turn about; fewer as it wears
            or a
            ret z
            ld c,a
            ld a,(blink)
            ld b,a
            ld a,c
            cp 1
            jr nz,.sh
            bit 1,b
            ret z
.sh:        ld a,(px)
            add a,9
            ld (ringx),a
            ld a,(py)
            add a,4
            ld (ringy),a
            ld a,b
            and 3
            add a,a
            ld e,a
            ld d,0
            ld hl,RING+64
            add hl,de
            ld bc,$0806             ; 8 dots, three left out after each
            jp ring_draw.go
.one:       add hl,de               ; -> IX = drawing E / 2 of the table at HL
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            pop ix
            ret
; two bubbles from the screw, behind where we were
bubbles:    ld a,(busy)             ; (not on a crowded picture)
            cp 3
            ret nc
            ld b,2
.b:         push bc
            ld a,b
            add a,a
            add a,a
            ld c,a
            ld a,(blink)
            and 3
            add a,c                 ; so many pictures old, 4 to 11
            ld c,a
            ld a,(blink)
            sub c
            push bc
            call trail_at
            pop bc
            ld a,(hl)
            sub c
            sub c
            sub 4
            jr c,.n
            ld d,a
            inc hl
            ld a,(hl)
            add a,6
            srl c
            sub c
            jr c,.n
            ld hl,cam
            sub (hl)
            cp 56
            jr nc,.n
            ld c,d
            call shots_draw.at      ; (HL = its four dots)
            ld a,c
            and 3
            ld e,a
            ld d,0
            push hl
            ld hl,DOTS
            add hl,de
            ld a,(hl)
            pop hl
            cpl
            and (hl)
            ld (hl),a               ; green, or buff
.n:         call tickcode
            pop bc
            djnz .b
            ret
DOTS:       db $C0,$30,$0C,$03
; our drawings from one set's colours to the other's: where nothing is clear, the light one and the other change places.  A = the set, HL = mecss
recolour:   ld (hl),a
            ld hl,ME_RUNS
.r:         ld e,(hl)               ; dw where, db how many pairs of mask and dots
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld b,a
            or a
            ret z
            push hl
            ex de,hl
.l:         ld e,(hl)
            inc hl
            ld a,(hl)
            cpl
            rrca
            and $55                 ; 1 where the high bit is 0
            ld d,a
            ld a,e
            cpl
            and d
            xor (hl)
            ld (hl),a
            inc hl
            ld a,b
            and 3
            call z,tickcode
            djnz .l
            pop hl
            jr .r
mecss:      db 0
; ================================================================ our shots: x (0 none, always a multiple of 4), y
shots_move: ld hl,shots
            ld b,NSHOTS
.s:         ld a,(hl)
            or a
            jr z,.n
            add a,8
            cp 121
            jr c,.k
            xor a
.k:         ld (hl),a
.n:         inc hl
            inc hl
            djnz .s
            ret
shots_wall: ld hl,shots
            ld b,NSHOTS
.s:         ld a,(hl)
            or a
            jr z,.n
            push bc
            push hl
            add a,6
            ld c,a
            inc hl
            ld b,(hl)
            call solidat
            pop hl
            jr z,.free
            ld (hl),0
            push hl
            dec b
            dec b
            call spark
            pop hl
.free:      pop bc
.n:         inc hl
            inc hl
            djnz .s
            ret
shots_draw: ld a,(css)
            or a
            ld de,$5500             ; yellow, green
            jr z,.c
            ld de,$0055
.c:         ld ix,shots
            ld b,NSHOTS
.s:         ld a,(ix+0)
            or a
            jr z,.n
            ld c,a
            ld a,(ix+1)
            ld hl,cam
            sub (hl)
            ld (shy),a
            sub 4
            cp 48                   ; (the camera has left it behind)
            jr c,.in
            ld (ix+0),0
            jr .n
.in:
            push bc
            ld a,(wpn)
            cp 2
            jr c,.one
            jr z,.two
            ld a,(shy)             ; three: a bow of light, ten rows
            sub 4
            call .at
            ld bc,31                ; (left cell, then the right one: 1 on, 31 on)
            ld (hl),e
            inc c
            add hl,bc
            ld (hl),e
            inc l
            ld (hl),d
            add hl,bc
            ld (hl),e
            add hl,bc
            ld (hl),e
            add hl,bc
            ld (hl),e
            add hl,bc
            ld (hl),e
            add hl,bc
            ld (hl),e
            add hl,bc
            ld (hl),e
            add hl,bc
            ld (hl),d
            dec l
            ld (hl),e
            add hl,bc
            ld (hl),e
            jr .done
.two:       ld a,(shy)
            sub 2
            call .bar
            ld c,(ix+0)
            ld a,(shy)
            add a,2
            call .bar
            jr .done
.one:       ld a,(shy)
            call .bar
.done:      pop bc
            ld a,1
            call tickv
.n:         inc ix
            inc ix
            djnz .s
            ld a,1
            jp tickpoll
.bar:       call .at
            ld (hl),e
            inc l
            ld (hl),d
            ld bc,32
            add hl,bc
            ld (hl),d
            dec l
            ld (hl),e
            ret
.row:       ld h,a                  ; row A, cell C -> HL
            ld a,c
            add a,a
            add a,a
            jr .go
.at:        ld h,a                  ; row A, dot C -> HL (keeps all but A)
            ld a,c
.go:        ld l,a
            ld a,h
            rrca
            rrca
            rrca
            ld h,a
            and $E0
            srl l
            srl l
            or l
            ld l,a
            ld a,h
            and 31
.buf:       add a,HIGH(BUF)
            ld h,a
            ret
; ================================================================ pods: 1 the gun, 2 the hull, 3 the sonar.  +0 which +1 x in 2 dots +2 y +3 age
pod_move:   ld hl,pod
            ld a,(hl)
            or a
            ret z
            inc hl
            dec (hl)
            jp p,.on
            xor a
            ld (pod),a
            ret
.on:        inc hl
            inc hl
            inc (hl)
            ld a,(hl)
            and 127
            ld e,a
            ld d,0
            ld hl,PATHS+7*128
            add hl,de
            ld a,(pod+2)
            add a,(hl)
            ld (pody),a
            ret
pod_take:   ld a,(pod)
            or a
            ret z
            ld a,(gone)
            or a
            ret nz
            ld a,(pod+1)
            add a,a
            add a,5
            ld c,a
            ld a,(px)
            add a,10
            sub c
            add a,16
            cp 33
            ret nc
            ld a,(pody)
            ld c,a
            ld a,(py)
            sub c
            add a,10
            cp 21
            ret nc
            ld hl,pod
            ld a,(hl)
            ld (hl),0
            cp 7
            jp z,lamp
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,PODT-4
            add hl,de
            ld e,(hl)               ; what it is about, its most, how much more
            inc hl
            ld d,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld c,(hl)
            ex de,hl
            ld a,(hl)
            cp b
            jr nc,.full
            add a,c
            cp b
            jr c,.fits
            ld a,b
            jr .fits
.full:      ld de,$0100             ; there was no need: 1000
            push bc
            push hl
            call points
            pop hl
            pop bc
            ld a,b
.fits:      ld (hl),a
            call set_gun
            ld a,1
            ld (dirty),a
            ld a,F_POD
            jp sfx
PODT:       dw wpn
            db 3,1
            dw shield
            db SHIELD,2
            dw pings
            db 4,1
            dw drone
            db 1,1
            dw bubble
            db 2,2
            dw rapid
            db 1,1
pod_draw:   ld a,(pod)
            or a
            ret z
            ld a,(css)
            ld hl,podcss
            cp (hl)
            jr z,.have
            ld (hl),a               ; both its shifts, 44 cells each: mask and dots
            ld a,(pod)
            dec a
            ld b,a
            ld hl,PODART
            ld de,88
            jr z,.at
.skip:      add hl,de
            djnz .skip
.at:        ld ix,podbuf
            ld b,88
.u:         ld c,(hl)               ; packed: 0 clear, 1 the light one, 2 dark, 3 red
            inc hl
            push hl
            ld h,HIGH(KEYMASK)
            ld l,c
            ld a,(hl)
            pop hl
            ld (ix+0),a
            ld a,(css)
            or a
            ld a,c
            jr z,.warm
            rrca
            cpl
            and c
            and $55
            xor c
.warm:      ld (ix+1),a
            inc ix
            inc ix
            ld a,b
            and 1
            call z,tickcode
            djnz .u
.have:      ld a,(pod+1)
            add a,a
            ld c,a
            ld hl,podbuf
            bit 1,c
            jr z,.sh
            ld de,88
            add hl,de
.sh:        ld a,c
            and $FC
            ld c,a
            ld a,(cam)
            ld b,a
            ld a,(pody)
            sub b
            ld b,a
            ld d,11
            ld a,4
            call spr_go
            ld a,2
            jp tickpoll
; what the gun does goes with how good it is
set_gun:    ld a,(wpn)
            dec a
            add a,a
            ld (wext),a
            cp 4
            ld a,1
            jr c,.d
            inc a
.d:         ld (dmg),a
            ret
; ================================================================ the sonar.  In the dark it shows the walls and costs nothing; elsewhere it is worth being careful with
ping_key:   ld a,(pressed)
            bit 5,a
            ret z
            ld a,(gone)
            ld hl,ping
            or (hl)
            ret nz
            ld hl,(zone)
            ld a,h
            or l
            jr z,.dear
            ld a,1
            ld (wantlit),a
            jr .ring
.dear:      ld hl,pings
            ld a,(hl)
            or a
            ret z
            dec (hl)
            ld a,1
            ld (dirty),a
            ld (blast),a            ; (it strikes when the next picture is here)
.ring:      ld a,1
            ld (ping),a
            ld a,(px)
            add a,10
            ld (pingx),a
            ld a,(py)
            add a,4
            ld (pingy),a
            ld a,F_PING
            jp sfx
ping_hits:  ld a,(blast)
            or a
            ret z
            xor a
            ld (blast),a
            call bulls_clear
            ld ix,foes
            ld b,NFOES
.f:         push bc
            ld a,(ix+0)
            or a
            jr z,.n
            ld a,(ix+1)
            cp 62
            jr nc,.n
            add a,a
            ld (ex_),a
            ld a,(ix+6)
            ld (ey_),a
            call foe_dies
.n:         ld de,FSIZE
            add ix,de
            pop bc
            djnz .f
            ld hl,rayhp
            call .five
            ld a,(boss)
            dec a
            cp 3
            ret nc
            ld a,(M_WEAK)
            inc a
            ret z
            ld a,1
            ld (dirty),a
            ld hl,bosshp
.five:      ld a,(hl)               ; five off, but the last blow is the gun's
            or a
            ret z
            sub 5
            jr z,.one
            jr nc,.put
.one:       ld a,1
.put:       ld (hl),a
            ret
ring_draw:  ld a,(ping)
            or a
            ret z
            ld c,a
            inc a
            cp 11
            jr c,.k
            xor a
.k:         ld (ping),a
            ld a,c
            dec a
            ld l,0                  ; 64 bytes a ring
            srl a
            rr l
            srl a
            rr l
            ld h,a
            ld de,RING
            add hl,de
            ld de,(pingx)
            ld (ringx),de
            ld bc,$2000
.go:        ld a,c
            ld (.gap+1),a
            ld a,(css)
            or a
            ld a,$55
            jr z,.c
            xor a
.c:         ld (.w+1),a
            ld de,(ringx)
            ld a,(cam)
            ld c,a
            ld a,d
            sub c
            ld d,a
.p:         ld a,e                  ; DE = its middle
            add a,(hl)
            inc hl
            ld c,a
            ld a,d
            add a,(hl)
            inc hl
            bit 7,c
            jr nz,.n
            cp VROWS
            jr nc,.n
            push hl
            call shots_draw.at
.w:         ld (hl),$55
            pop hl
.n:         ld a,l
.gap:       add a,0
            ld l,a
            jr nc,.g
            inc h
.g:
            ld a,b
            and 3
            call z,tickcode
            djnz .p
            jp tickcode
; ================================================================ theirs.  C = x, B = y
bull_free:  ld hl,bulls             ; -> HL = a free place, or C
            ld a,NBULLS
            ld de,BSIZE
.l:         inc (hl)
            dec (hl)
            ret z
            add hl,de
            dec a
            jr nz,.l
            scf
            ret
; E = which direction
bull_dir:   push de
            call bull_free
            pop de
            ret c
            ld d,0
            ex de,hl
            add hl,hl
            push bc
            ld bc,DIRS
            add hl,bc
            pop bc
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a                  ; L = vx, H = vy
            ex de,hl
bull_put:   ld (hl),1               ; HL = the place, E = vx, D = vy, in 32nds
            inc hl
            ld a,e
            call .v
            ld (hl),0
            inc hl
            ld (hl),c
            inc hl
            ld a,d
            call .v
            ld (hl),0
            inc hl
            ld (hl),b
            ld a,F_SPIT
            jp sfx
.v:         push de                 ; A x 8, signed, to (HL)
            ld e,a
            rla
            sbc a,a
            ld d,a
            ex de,hl
            push de
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(deep)             ; (x 11 in the deep game)
            or a
            jr z,.calm
            add hl,de
            add hl,de
            add hl,de
.calm:      pop de
            ex de,hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            pop de
            ret
bull_aimed: ld a,(gone)
            or a
            ret nz
            call bull_free
            ret c
            push hl
            ld a,(px)               ; how far, and which way
            add a,8
            sub c
            ld d,a
            call absa
            ld l,a
            ld a,(py)
            add a,3
            sub b
            ld e,a
            call absa
            ld h,a                  ; about how long: the longer and half the shorter
            cp l
            jr c,.x
            srl l
            add a,l
            jr .len
.x:         srl a
            add a,l
.len:       or a
            jr nz,.l1
            inc a
.l1:        ld (blen),a
            call looking
            ld a,d
            call .part
            push af
            call looking
            ld a,e
            call .part
            pop de                  ; D = vx
            ld e,d
            ld d,a
            call looking
            pop hl
            jr bull_put
; A x BSPEED / length, signed
.part:      ld l,a
            call absa
            push de
            push bc
            push hl
            ld e,a
            ld d,0
            ld hl,0
            ld b,8
            ld a,BSPEED
.m:         add hl,hl
            add a,a
            jr nc,.m1
            add hl,de
.m1:        djnz .m
            ld a,(blen)
            ld c,a
            xor a
            ld b,16
.d:         add hl,hl
            rla
            jr c,.d2                ; (a ninth bit)
            cp c
            jr c,.d1
.d2:        sub c
            inc l
.d1:        djnz .d
            ld a,l
            pop hl
            pop bc
            pop de
            bit 7,l
            ret z
            neg
            ret
absa:       or a
            ret p
            neg
            ret
bulls_clear:
            ld hl,bulls
            ld de,bulls+1
            ld bc,NBULLS*BSIZE-1
            ld (hl),0
            ldir
            ret
; do they hit us, or a wall?
bulls_wall: ld hl,bulls
            ld bc,NBULLS*256        ; C = how many there are
.b:         ld a,(hl)
            or a
            jr nz,.go
            ld de,BSIZE
            add hl,de
            djnz .b
.end:       ld a,c
            ld (nbulls),a
            ld a,6
            jp tickpoll
.go:        inc c
            push bc
            push hl
            ld a,3
            call tickv
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            add a,e
            ld (hl),a
            inc hl
            ld a,(hl)
            adc a,d
            ld (hl),a
            cp 125
            jr nc,.out
            ld c,a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            add a,e
            ld (hl),a
            inc hl
            ld a,(hl)
            adc a,d
            ld (hl),a
            ld b,a
            ld a,(cam)
            ld e,a
            ld a,b
            sub e
            cp 54
            jr nc,.out
            ld a,(px)               ; -> middle to middle
            add a,15
            sub c
            cp 13
            jr nc,.miss
            ld a,(py)
            add a,6
            sub b
            cp 7
            jr nc,.miss
            ld a,(inv)
            ld de,(gone)
            or e
            jr nz,.miss
            call hurt
            jr .out
.miss:      ld a,(boss)             ; (the walls every other picture, half of them in each)
            or a
            jr nz,.m
            ld a,(blink)
            xor l
            rra
            jr c,.m
            inc c
            inc b
            call solidat
            jr z,.m
.out:       pop hl
            ld (hl),0
            pop bc
            dec c
            jr .n
.m:         pop hl
            pop bc
.n:         ld de,BSIZE
            add hl,de
            dec b
            jp nz,.b
            jp .end
bulls_draw: ld a,(nbulls)
            or a
            ret z
            ld (left),a
            ld iy,bulls
            ld ix,A_BULL
            ld a,(css)
            or a
            jr z,.c
            ld ix,A_BULL1
.c:         push ix
            pop hl
            ld de,5
            add hl,de
            ld (bullart),hl
            ld b,NBULLS
.b:         ld a,(iy+0)
            or a
            jr z,.n
            push bc
            ld c,(iy+4)
            ld b,(iy+8)
            ld a,b                  ; all of it in the picture: the quick way, two cells by four rows
            ld hl,cam
            sub (hl)
            cp 53
            jr nc,.slow
            ld (.row+1),a
            ld a,c
            cp 121
            jr nc,.slow
            and 3
            rlca
            rlca
            rlca
            rlca
            ld e,a
            ld d,0
            ld hl,(bullart)
            add hl,de
            ex de,hl
.row:       ld a,0
            call shots_draw.at
            ex de,hl
            call looking
            ld b,4
.r:         ld a,(de)
            and (hl)
            inc hl
            or (hl)
            inc hl
            ld (de),a
            inc e
            ld a,(de)
            and (hl)
            inc hl
            or (hl)
            inc hl
            ld (de),a
            ld a,e
            add a,31
            ld e,a
            jr nc,.e
            inc d
.e:         djnz .r
            jr .drawn
.slow:      call sprite
.drawn:     ld a,8
            call tickv
            pop bc
            ld hl,left
            dec (hl)
            ret z
.n:         ld de,BSIZE
            add iy,de
            djnz .b
            ret
; ================================================================ the fish: where it can be hurt
weak:       ld a,(M_WEAK)
            cp 255
            ret z
            ld a,(boss)
            or a
            ret z
            inc a
            ret z
            ld hl,M_WEAK
            ld a,(hl)
            ld (ex_),a
            inc hl
            ld a,(hl)
            ld (ey_),a
            inc hl
            ld a,(ex_)
            ld c,a
            ld a,(hl)
            sub c
            ld (wb),a
            inc hl
            ld a,(ey_)
            ld c,a
            ld a,(hl)
            sub c
            ld (wb+1),a
            ld hl,wb
            call shot_in
            ret nc
            ld a,(ex_)
            add a,2
            ld c,a
            ld a,(shoty)
            sub 6
            ld b,a
            ld de,$0301
            call fx_new
            ld a,2
            ld (bhit),a
            ld a,F_BHIT
            call sfx
            ld a,1
            ld (dirty),a
            ld hl,bosshp
            ld a,(hl)
            or a
            ret z
            ld a,(dmg)
            ld c,a
            ld a,(hl)
            sub c
            jr nc,.left
            xor a
.left:      ld (hl),a
            ret nz
            ld a,1
            ld (goclip),a
            ld a,20
            ld (quake),a
            ld a,3
            ld (flash),a
            ld a,F_BOOM
            call sfx
            ld a,(ex_)
            ld c,a
            ld a,(ey_)
            ld b,a
            push bc
            call boom
            pop bc
            push bc
            ld a,c
            sub 8
            jr nc,.b1
            xor a
.b1:        ld c,a
            inc b
            inc b
            call boom
            pop bc
            ld a,c
            add a,8
            ld c,a
            dec b
            call boom
            call mile_at            ; its last form: 10000; another, 5000
            ld de,4
            add hl,de
            ld a,(boss)
            cp (hl)
            ld de,$0500
            jr nz,points
            ld de,$1000
; DE more points (BCD, in tens)
points:     ld hl,score
            ld a,(hl)
            add a,e
            daa
            ld (hl),a
            inc hl
            ld a,(hl)
            adc a,d
            daa
            ld (hl),a
            inc hl
            ld a,(hl)
            adc a,0
            daa
            ld (hl),a
            ld a,1
            ld (dirty),a
            ld a,(hl)               ; another ship at every 100000
            ld hl,extra
            cp (hl)
            ret z
            ld (hl),a
            ld hl,ships
            ld a,(hl)
            or a
            ret z
            cp 9
            ret nc
            inc (hl)
            ld a,F_START
            jp sfx
; ================================================================ the panel
panel_text: ld a,1
            ld (pannew),a
            ld de,panwant
            ld bc,32
            ldir
            ret
panel_play: ld a,1                  ; (panel_text says so too soon for what follows it, but it is shown only in present)
            ld (pannew),a
            xor a
            ld (dirty),a
            ld hl,pan_play
            ld a,(boss)
            dec a
            cp 3
            jr nc,.t
            ld hl,pan_boss
.t:         call tickcode
            call panel_text
            call tickcode
            call panel_score
            call tickcode
            ld a,(boss)
            dec a
            cp 3
            jr c,.boss
            ld a,(ships)
            ld (panwant+15),a
            ld a,(pings)
            ld (panwant+22),a
            ld hl,panwant+5
            jr .hull
.boss:      ld a,(ships)
            ld (panwant+5),a
            ld a,(pings)
            ld (panwant+7),a
            ld a,(hpsh)
            ld b,a
            ld a,(bosshp)
            ld c,a
            or a
            jr z,.z
.h:         inc c
            srl c
            djnz .h
.z:         ld b,14
            ld hl,panwant+9
            ld de,G_HEAT*256+G_NOPIP
            call .bar
            ld hl,panwant
.hull:      ld a,(shield)
            ld c,a
            ld b,SHIELD
            ld de,G_PIP*256+G_NOPIP
            call looking
.bar:       ld a,c
            or a
            ld a,e
            jr z,.p
            dec c
            ld a,d
.p:         ld (hl),a
            inc hl
            djnz .bar
            ret

panel_score:
            ld a,1
            ld (pannew),a
            ld hl,score+2           ; the score
            ld de,panwant+25
            ld b,3
.s:         ld a,(hl)
            rrca
            rrca
            rrca
            rrca
            and 15
            ld (de),a
            inc de
            ld a,(hl)
            and 15
            ld (de),a
            inc de
            dec hl
            djnz .s
            xor a
            ld (de),a
            ret
            include "save.asm"
            include "log.asm"
            include "again.asm"
