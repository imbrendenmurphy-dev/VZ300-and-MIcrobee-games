; V-MAX's title and standings pages with their music.  4K, kept in every track file (units 7-8) and
; loaded to $C800 over the rivals' sprites while one of these pages is up.
            org FE
ULEAN       equ $4800
LOGOH       equ 13                  ; rows in each half of the name
LOGOY       equ 17                  ; the top one's last row
            jp title_page
            jp stand_page
            jp name_page

; ================================================================ title
; Returns when a race or championship is started.  The picture moves on a bar at a time.
title_page: call snd_reset          ; (from the records the player's registers are still in use, and reading would send them to the latch)
            ld hl,inited            ; the first time only: the records
            ld a,(hl)
            ld (hl),1
            or a
            call z,x_init
            ld hl,6                 ; the lean table, and the game's name, where a pilot's craft will be
            ld de,ULEAN
            ld b,1
            call load_units
            ld hl,ULEAN
            ld de,leantab
            ld bc,33*16
            ldir
            call cls
            ld hl,s_help
            ld de,VRAM+32+1         ; in the middle, as the menu is
            call print
            xor a
            ld (lean),a
            call aim_lean
            ld a,$FF
            ld (held),a             ; a key still down from before doesn't count
            call crude_off
            call new_pic
            ld hl,song_title
            call song_start
            xor a
            ld (idlebars),a
.loop:      call play
            call controls
            ld a,(held)
            or a
            jr z,.quiet
            xor a
            ld (idlebars),a
.quiet:
            ld a,(pressed)
            bit 4,a
            jr nz,.start
            ld b,a
            and 10                  ; right or down: the next choice
            ld c,1
            jr nz,.move
            ld a,b
            and 5                   ; left or up: the one before
            ld c,-1
            jr z,.same
.move:      ld hl,menu
            ld a,(hl)
            add a,c
            and 3
            ld (hl),a
            call again
            jr .loop
.start:     ld a,(menu)
            cp 3
            ret nz
            call recs_page
            jp title_page
.same:      ld a,(turn)             ; near the end of a bar: the next picture
            or a
            jr z,.loop
            xor a
            ld (turn),a
            ld hl,idlebars          ; once through the tune and nobody here?
            inc (hl)
            ld a,(hl)
            cp 16
            jr z,.alone
            call new_pic
            jr .loop
.alone:     ld hl,idles             ; what next?
            ld a,(hl)
            inc a
            cp 5
            jr c,.idle
            xor a
.idle:      ld (hl),a
            ld e,a
            ld d,0
            ld hl,idletab
            add hl,de
            ld a,(hl)
            or a
            jr z,.recs
            ld hl,sound             ; no films without sound
            bit 0,(hl)
            jr z,.nofilm
            ld hl,rmode             ; nor on a card too slow for their reading (the fastest loop's timing)
            inc (hl)
            dec (hl)
            jr z,.film
.nofilm:    ld a,1
.film:      ld (demo),a
            ret
.recs:      ld hl,300
            call recs_for
            jp title_page

; Read and show another picture.  The ticks in the reading and copying code hold the tune's
; notes meanwhile, and the player skips the fields it took.
new_pic:    ld hl,(film)
            ld de,74
            add hl,de
            call wrap
            ld (film),hl
            call crude
            xor a
            ld (fslast),a
            call picture
            jr c,caught             ; a bad read: keep the old one
            ld ix,ULEAN+33*16       ; in two halves
            ld a,LOGOY
            call .half
            ld ix,ULEAN+33*16+8
            ld a,LOGOY+LOGOH
            call .half
            xor a
            jr show
.half:      ld (spry),a
            ld hl,0
            ld (sprx),hl
            jp sprite
again:      call crude
            xor a
            ld (fslast),a
            inc a                   ; (present waits for two fields: one will do)
show:       ld (extra),a
            ld hl,fields
            add a,(hl)
            ld (hl),a
            ld hl,s_menu            ; the choices, dashes round the one chosen
            ld bc,31*256            ; B = row, C = which
.item:      push bc
            push hl
            ld a,(menu)
            cp c
            ld a,10                 ; ' '
            jr nz,.m
            ld a,12                 ; '-'
.m:         ld (hl),a
            ld de,15
            add hl,de
            ld (hl),a
            pop hl
            push hl
            ld c,8
            call bufsmall
            pop hl
            ld de,17
            add hl,de
            pop bc
            ld a,b
            add a,7
            ld b,a
            inc c
            ld a,c
            cp 4
            jr nz,.item
            call present_raw
            ld a,(nfields)
            ld hl,extra
            sub (hl)
            ld (fields),a
caught:     ld hl,fields            ; the tune catches up
            ld b,(hl)
            ld (hl),0
            ld a,(tempo)            ; (there is none yet)
            or a
            ret z
.c:         ld a,b
            or a
            ret z
            push bc
            call seq
            pop bc
            dec b
            jr .c

; The other registers ready to hold the lead's note, for the ticks in the main program.
crude_off:  ld hl,0
            jr crude1
crude:      ld hl,(st1)
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            or a
            sbc hl,de               ; a tick comes 15 times slower than the player's loop
crude1:     ld (step),hl
            ld d,h
            ld e,l
            srl d
            rr e
            srl d
            rr e
            or a
            sbc hl,de
            ld (stepb),hl
            xor a
            ld (fields),a
            ld hl,(step)
            ld a,(sound)
            or a
            jr z,.m
            ld a,$21
.m:         push hl
            exx
            pop de
            ld c,a
            ld a,(spk)
            ld b,a
            ld hl,0
            exx
            ret

; ================================================================ standings
stand_page: ld hl,song_stand
            ld (tune),hl
            ld a,(round)            ; STANDINGS, or after the last round FINAL ORDER
            inc a
            cp NROUNDS
            ld a,1
            jr nz,.pg
            inc a
.pg:        call C_BACK
            ld hl,listed
            ld b,6
.z:         ld (hl),0
            inc hl
            djnz .z
            ld hl,ranked
            ld (rankp),hl
            ld hl,round
            inc (hl)
            ld a,(hl)
            ld (s_after+12),a
            ld hl,s_after
            cp NROUNDS
            jr nz,.head
            ld a,(points+5)         ; the player's place: 1 + those with more
            ld c,a
            ld hl,points
            ld de,places
            ld b,5
.pl:        ld a,c
            cp (hl)
            jr nc,.pl1
            inc de
            inc de
            inc de
            inc de
.pl1:       inc hl
            djnz .pl
            ld hl,song_win
            ld (tune),hl
            call s_mine
            ld a,e
            cp LOW(places)
            jr z,.verdict
            ld hl,song_stand
            ld (tune),hl
            ex de,hl
            ld de,s_lost+13
            jr .lost
.lost:      ld bc,3
            ldir
            ld hl,s_lost
.verdict:   ld de,VRAM+32*10+4
            jr .hd
.head:      ld de,VRAM+32*10+7
.hd:        call print
            ld de,VRAM+32*16+1
            ld b,1
.line:      push bc
            push de
            ld a,b                  ; place
            call glyph
            inc de
            ; ---- the most points not listed yet; the player first if level
            ld bc,5*256+$FF         ; B = who to try, C = the best so far
            ld l,0                  ; L = its points + 1
.find:      push de
            push hl
            ld e,b
            ld d,0
            ld hl,listed
            add hl,de
            ld a,(hl)
            ld hl,points
            add hl,de
            ld e,(hl)
            inc e
            pop hl
            or a
            jr nz,.no
            ld a,l
            cp e
            jr nc,.no
            ld l,e
            ld c,b
.no:        pop de
            dec b
            jp p,.find
            ld b,0
            ld hl,listed
            add hl,bc
            ld (hl),1
            ld hl,(rankp)
            ld (hl),c
            inc hl
            ld (rankp),hl
            push bc
            ld h,b                  ; its name, 6 letters
            ld l,c
            add hl,hl
            add hl,bc
            add hl,hl
            add hl,bc
            ld bc,teams
            add hl,bc
            call print
            inc de
            pop bc
            ld hl,points
            add hl,bc
            ld l,(hl)
            push hl                 ; [points]
            push bc                 ; [who]
            ld a,10                 ; no leading 0
            call number
            inc de
            ld a,11                 ; +
            call glyph
            pop bc
            push bc
            ld hl,gained
            add hl,bc
            ld l,(hl)
            ld a,$FF                ; number to the left
            call number
            pop bc
            pop hl
            ld a,c                  ; ---- a bar, a quarter of a column a point
            pop de
            push de
            push hl
            ld hl,16
            add hl,de
            ex de,hl
            pop hl
            ld c,$FF
            cp 5
            jr nz,.c
            ld c,$55
.c:            ld a,l
            srl a
            srl a
            jr z,.nobar
            ld b,a
.bar:       push de
            ld h,d
            ld l,e
            ld de,32
            ld (hl),c
            add hl,de
            ld (hl),c
            add hl,de
            ld (hl),c
            add hl,de
            ld (hl),c
            add hl,de
            ld (hl),c
            pop de
            inc de
            djnz .bar
.nobar:     pop de
            ld hl,32*7
            add hl,de
            ex de,hl
            pop bc
            inc b
            ld a,b
            cp 7
            jp nz,.line
            call won
            jr nz,.nowin
            ld a,(level)            ; champion at this level: for the records page
            ld b,a
            inc b
            ld a,$80
.bit:       rlca
            djnz .bit
            ld hl,(cup)
            ld h,0
            ld de,wins
            add hl,de
            or (hl)
            ld (hl),a
            call save_recs
.nowin:     ; ---- wait, with music
            ld a,$FF
            ld (held),a
            ld hl,(tune)
            call song_start
            ld b,50                 ; a second before it can go
.hold:      push bc
            call play
            call controls
            pop bc
            djnz .hold
            ld hl,s_start
            ld de,VRAM+32*59+10
            call print
.wait:      call play
            call controls
            ld a,(pressed)
            bit 4,a
            jr z,.wait
            ld a,(round)
            cp NROUNDS
            ret nz

; ================================================================ the podium, after the last round
podium:     call won                ; CHAMPION!, or just the podium
            ld a,4
            jr z,.pg
            dec a
.pg:        call C_BACK
            ld de,VRAM+32*2+26
            call levname
            call print
            ld ix,steps
            ld a,(font)             ; the steps: not in the colour of the lettering
            and $10
            ld a,0
            jr nz,.c
            ld a,$55
.c:         ld (.f1+1),a
            ld iy,ranked
            ld b,1
.step:      push bc
            ld e,(ix+0)             ; ---- the craft
            ld d,(ix+1)
            push de
            ld a,(iy+0)
            call C_ART
            pop de
            ld b,12
.row:       push bc
            push de
            ld bc,6
            ldir
            pop de
            ex de,hl
            ld bc,32
            add hl,bc
            ex de,hl
            pop bc
            djnz .row
            dec de                  ; ---- its step: DE = the top left corner
            ld b,(ix+2)
.fill:      push bc
            ld h,d
            ld l,e
            ld b,8
.f1:        ld (hl),0
            inc hl
            djnz .f1
            ld hl,32
            add hl,de
            ex de,hl
            pop bc
            djnz .fill
            pop bc
            push bc
            push de
            ld hl,-32*8+3           ; ---- place and name
            add hl,de
            ex de,hl
            ld a,b
            call glyph
            pop de
            ld hl,32+1
            add hl,de
            ex de,hl
            ld a,(iy+0)
            ld c,a
            add a,a
            add a,a
            add a,a
            sub c
            ld c,a
            ld b,0
            ld hl,teams
            add hl,bc
            call print
            ld de,3
            add ix,de
            inc iy
            pop bc
            inc b
            ld a,b
            cp 4
            jr nz,.step
            ld hl,sparks
.z:         ld (hl),0
            inc l
            jr nz,.z
            call s_mine
            call won
            ld hl,(mine)
            ld de,VRAM+32*59+4
            call z,print
            xor a                   ; the tune goes on
            ld (fields),a
            ld b,50
.hold:      push bc
            call play
            call sparkle
            call controls
            pop bc
            djnz .hold
.wait:      call play
            call sparkle
            call controls
            ld a,(pressed)
            bit 4,a
            jr z,.wait
            ret
; HL -> what to say to the winner of this cup.  Keeps DE
s_mine:     push de
            ld a,(cup)
            ld hl,s_won
            ld de,24
.l:         or a
            jr z,.x
            add hl,de
            dec a
            jr .l
.x:         ld (mine),hl
            pop de
            ret
mine:       dw 0
; Z = the player has won the championship
won:        ld hl,(tune)
            ld de,song_win
            or a
            sbc hl,de
            ret
; For the champion: dots that come and go in the sky, 16 at a time
sparkle:    call won
            ret nz
            ld hl,spark
            ld a,(hl)
            add a,2
            and 31
            ld (hl),a
            ld e,a
            ld d,0
            ld hl,sparks
            add hl,de
            push hl
            ld e,(hl)               ; the oldest goes
            inc hl
            ld d,(hl)
            ld a,d
            or a
            jr z,.new
            ld a,$AA
            ld (de),a
.new:       call random
            ld a,h
            and 3
            cp 3
            jr z,.new
            add a,HIGH(VRAM)+1      ; rows 8 to 31
            ld h,a
            ld a,(hl)
            cp $AA                  ; only on empty sky
            jr nz,.skip
            ld a,r
            and 3
            ld e,a
            ld d,0
            ex de,hl
            ld bc,dots
            add hl,bc
            ld a,(hl)
            ex de,hl
            ld (hl),a
            ex de,hl
            pop hl
            ld (hl),e
            inc hl
            ld (hl),d
            ret
.skip:      pop hl
            inc hl
            ld (hl),0
            ret
dots:       db $A2,$8A,$AE,$A6      ; buff, buff, orange, cyan
steps:      dw VRAM+32*10+13        ; craft, then rows of step under it
            db 28
            dw VRAM+32*17+3
            db 21
            dw VRAM+32*22+23
            db 16

; L (0-99) at DE; A = what to print for no tens, $FF nothing
number:     ld h,a
            ld a,l
            ld l,$FF
.t:         inc l
            sub 10
            jr nc,.t
            add a,10
            push af
            ld a,l
            or a
            jr nz,.p
            ld a,h
            inc a
            jr z,.one
            dec a
.p:         call glyph
.one:       pop af
            jp glyph


; ================================================================ records
recs_page:  ld hl,0
recs_for:   ld (showfor),hl         ; HL fields for each cup, 0 = until a key
            xor a
.page:      ld (rcup),a
            call crude
            xor a
            ld (fslast),a
            call C_BACK
            ld a,(rcup)
            ld c,a
            ld b,0
            ld hl,wins              ; at which levels it has been won: N P E
            add hl,bc
            ld a,(hl)
            ld b,3
            ld de,s_npe
            ld hl,s_recs+3
.w:         inc hl
            ld c,a
            ld a,(de)
            inc de
            rr c
            jr c,.w1
            ld a,12                 ; -
.w1:        ld (hl),a
            ld a,c
            djnz .w
            ld a,(rcup)
            call cupname
.sp:        ld a,(hl)
            inc hl
            cp 10
            jr z,.sp
            dec hl
            ld de,VRAM+23
            call print
            ld hl,s_recs            ; CUP, and those
            ld de,VRAM+32*6+23
            call print
            ld de,VRAM+32*13+8      ; and s_cols
            call print
            ld a,(rcup)             ; ---- its five tracks
            ld c,a
            add a,a
            add a,a
            add a,c
            ld c,a
            ld b,0
            ld hl,cups
            add hl,bc
            ld de,VRAM+32*21+1
            ld b,NROUNDS
.l:         push bc
            push de
            ld a,(hl)
            inc hl
            push hl
            push af
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ld bc,s_short
            add hl,bc
            call print              ; the track
            pop af
            call rec_of
            push hl
            ld bc,4
            call recline
            pop hl
            inc hl
            inc hl
            inc de
            inc de
            ld bc,5
            call recline
            pop bc
            pop de
            ld hl,32*8
            add hl,de
            ex de,hl
            ld h,b
            ld l,c
            pop bc
            djnz .l
            ld a,$FF
            ld (held),a
            call caught
            ld hl,(showfor)
            ld (left_),hl
.wait:      call play
            call controls
            ld a,(pressed)
            bit 6,a
            ret nz
            and $18                 ; RETURN or right: the next one
            jr nz,.next
            ld hl,(left_)
            ld a,h
            or l
            jr z,.wait
            dec hl
            ld (left_),hl
            ld a,h
            or l
            jr nz,.wait
.next:      ld a,(rcup)
            inc a
            cp 3
            jp c,.page
            ret
rcup:       db 0
left_:      dw 0
; "0:00.00 AAA" at DE: the time at HL, initials BC after it
recline:      push de
            ld ix,s_time
            call rec_text
            pop de
            ld hl,s_time
            jp nc,print
            ld hl,s_none
            jp print

; ---------------------------------------------------------------- a new record: whose?
name_page:  ld a,5
            call C_BACK
            ld hl,thisname
            ld a,(hl)               ; a column for twice the size: / 2 + 8
            inc hl
            srl a
            add a,8
            ld e,a
            ld d,0
            push hl
            ld hl,VRAM+32*13
            add hl,de
            ex de,hl
            pop hl
            call print
            call rec_at
            ld a,(newrec)
            rra
            jr nc,.nolap
            push hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld ix,s_nlap+10
            call time100
            ld hl,s_nlap
            ld de,VRAM+32*20+7
            call print
            pop hl
.nolap:     ld a,(newrec)
            and 2
            jr z,.norace
            inc hl
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld ix,s_nrace+10
            call time100
            ld hl,s_nrace
            ld de,VRAM+32*26+7
            call print
.norace:    ld hl,s_your
            ld de,VRAM+32*34+9
            call print
            ld hl,s_hown
            ld de,VRAM+32*59+3
            call print
            ld a,$FF
            ld (held),a
            xor a
            ld (letter),a
            call .show
            ld hl,song_win
            call song_start
            ld b,25                 ; keys held from the race don't count
.calm:      push bc
            call play
            call controls
            pop bc
            djnz .calm
.loop:      call play
            call controls
            ld a,(pressed)
            bit 4,a
            jr nz,.next
            bit 1,a
            jr nz,.back
            ld a,(held)             ; left and right repeat
            and 12
            ld hl,rept
            jr nz,.press
            ld (hl),0
            jr .loop
.press:     ld b,a
            ld a,(hl)
            inc (hl)
            or a
            jr z,.do
            cp 20
            jr c,.loop
            ld (hl),15
.do:        ld hl,initials
            ld a,(letter)
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            bit 2,b
            call nz,let_less
            bit 3,b
            call nz,let_more
            ld (hl),a
            call .show
            jr .loop
.back:      ld hl,letter
            ld a,(hl)
            or a
            jr z,.loop
            dec (hl)
            call .show
            jr .loop
.next:      ld hl,letter
            inc (hl)
            ld a,(hl)
            cp 3
            jr nc,.done
            call .show
            jr .loop
.done:      call .show
            call rec_at             ; ---- put them in, and save
            inc hl
            inc hl
            inc hl
            inc hl
            ex de,hl
            ld a,(newrec)
            rra
            push af
            call c,.put
            pop af
            rra
            ld hl,3
            jr nc,.norace2
            push de
            call rec_at
            ld de,7
            add hl,de
            ex de,hl
            call .put
            pop de
.norace2:   xor a
            ld (newrec),a
            ld hl,s_saving
            call .say
            call save_recs
            ld hl,s_saved
            jr nc,.ok
            ld hl,s_notsaved
.ok:        call .say
            xor a                   ; the tune goes on from here
            ld (fields),a
            ld (fslast),a
            ld b,100
.hold:      push bc
            call play
            call controls
            pop bc
            djnz .hold
            ret
.say:       ld de,VRAM+32*59+3
            jp print
.put:       ld hl,initials
            ld bc,3
            push de
            ldir
            pop de
            ret
; the three letters, and a mark under the one being chosen
.show:      ld hl,initials
            ld de,VRAM+32*42+13
            ld c,0
.sl:        push bc
            push de
            ld a,(hl)
            inc hl
            push hl
            call glyph
            pop hl
            pop de
            pop bc
            push de
            push hl
            ld hl,32*7
            add hl,de
            ld a,(letter)
            cp c
            ld a,$55
            jr z,.sm
            ld a,$AA
.sm:        ld (hl),a
            pop hl
            pop de
            inc de
            inc de
            inc c
            ld a,c
            cp 3
            jr nz,.sl
            ret
letter:     db 0
showfor:    dw 0
idlebars:   db 0
idletab:    db 4,2,1,3,0            ; the first one is last.  0 records, 1 the demo, 2 to 4 films
rankp:      dw 0
ranked:     ds 6
thisname:   ds 16                   ; this file's track: db column, name (build.py)
sparks      equ $BF00               ; 16 places (free memory)
spark:      db 0
rept:       db 0

; ================================================================ the tune
song_start: ld a,(hl)
            ld (tempo),a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (bassp),de
            ld (barp),hl
            ld a,1
            ld (cnt),a
            ld a,15
            ld (row),a
            ld hl,0
            ld (st1),hl
            ld (st2),hl
            xor a
            ld (turn),a
            ld (drum),a
            ret

; One field of the sequencer.
seq:        ld hl,age1
            inc (hl)
            ld hl,age2
            inc (hl)
            ld hl,age3
            inc (hl)
            ld hl,cnt
            dec (hl)
            jp nz,envs
            ld a,(tempo)
            ld (hl),a
            ld a,(row)
            inc a
            and 15
            ld (row),a
            jr nz,.inbar
            ld hl,(barp)            ; the next bar
            ld a,(hl)
            or a
            jr nz,.bar
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
.bar:       ld de,barnow
            ld bc,6
            ldir
            ld (barp),hl
            xor a
.inbar:     cp 14
            jr nz,.noturn
            ld a,1
            ld (turn),a
            ld a,14
.noturn:    ld e,a                  ; DE = row from here on
            ld d,0
            ; ---- lead
            ld hl,(barnow+2)
            add hl,de
            ld a,(hl)
            cp 1
            jr z,.held
            ld c,0
            or a
            jr nz,.note
            ld hl,arps              ; nothing: the chord, two octaves up
            ld a,(barnow+1)
            or a
            jr z,.minor
            ld hl,arps+4
.minor:     ld a,e
            and 3
            ld c,a
            ld b,0
            add hl,bc
            ld a,(barnow)
            add a,(hl)
            ld c,1
.note:      call pitch
            ld (st1),hl
            ld a,c
            ld (arp),a
            xor a
            ld (age1),a
.held:      ; ---- bass
            ld hl,(bassp)
            add hl,de
            ld a,(hl)
            or a
            jr z,.nobass
            ld hl,bassadd-1
            ld c,a
            ld b,0
            add hl,bc
            ld a,(barnow)
            add a,(hl)
            call pitch
            ld (st2),hl
            xor a
            ld (age2),a
.nobass:    ; ---- drums
            ld hl,(barnow+4)
            add hl,de
            ld a,(hl)
            or a
            jr z,envs
            ld (drum),a
            xor a
            ld (age3),a
            ; ---- how bright each voice is now: thinner pulses sound quieter
envs:       ld hl,env_lead
            ld a,(arp)
            or a
            jr z,.l
            ld hl,env_arp
.l:         ld a,(age1)
            call envat
            ld (d1),a
            ld hl,env_bass
            ld a,(age2)
            call envat
            ld (d2),a
            ld hl,(st2)
            ld (sv2),hl
            xor a
            ld (noisy),a
            ld hl,(st1)             ; a little vibrato once a note has settled
            ld a,(arp)
            or a
            jr nz,.nv
            ld a,(age1)
            cp 12
            jr c,.nv
            bit 2,a
            jr z,.nv
            ld a,h
            add a,a
            add a,a
            ld e,a
            ld a,l
            rlca
            rlca
            and 3
            or e
            ld e,a                  ; 1/64
            srl e
            ld d,0
            add hl,de
.nv:        ld (sv1),hl
            ld a,(drum)
            or a
            ret z
            ld b,a
            ld a,(age3)
            ld c,a
            djnz .notkick
            cp 4
            ret nc
            add a,a
            ld e,a
            ld d,0
            ld hl,kicks
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (sv2),de
            ld a,128
            ld (d2),a
            ret
.notkick:   djnz .hat
            cp 4                    ; snare: four fields of noise, hat: one
            ret nc
            jr .noise
.hat:       or a
            ret nz
.noise:     ld a,1
            ld (noisy),a
            ld hl,(sv1)             ; that loop is slower: keep the lead in tune
            ld d,h
            ld e,l
            srl d
            rr e
            srl d
            rr e
            srl d
            rr e
            add hl,de
            ld (sv1),hl
            ret

envat:      cp 16
            jr c,.a
            ld a,15
.a:         ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            ret
; note A -> HL its step.  Keeps BC, DE.
pitch:      push de
            ld l,a
            ld h,0
            add hl,hl
            ld de,notes
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            pop de
            ret

; The tune until the next field sync begins.  Both voices are pulse waves: the lead on speaker
; bit 5, the bass or a drum on bit 0.
play:       call seq
            ld a,(sound)
            or a
            ld bc,0
            jr z,.m
            ld bc,$2001
.m:         ld a,b
            ld (mk1+1),a
            ld (nk1+1),a
            ld a,c
            ld (mk2+1),a
            ld (nk2+1),a
            ld a,(spk)
            ld (bs1+1),a
            ld (bs2+1),a
            ld a,(d2)
            ld hl,(ph2)
            ld de,(sv2)
            ld b,a
            exx
            ld a,(d1)
            ld hl,(ph1)
            ld de,(sv1)
            ld b,a
            ld a,(noisy)
            or a
            jr nz,.n
            ld a,$30                ; JR NC: while field sync lasts
            ld (jr1),a
            call loop1
            ld a,$38                ; JR C: until the next
            ld (jr1),a
            call loop1
            ld (ph1),hl
            exx
            ld (ph2),hl
            exx
            ret
.n:         exx
            ld hl,(lfsr)
            exx
            ld a,$30
            ld (jr2),a
            call loop2
            ld a,$38
            ld (jr2),a
            call loop2
            ld (ph1),hl
            exx
            ld (lfsr),hl
            exx
            ret

loop1:      add hl,de               ; 125 T
            ld a,h
            cp b
            sbc a,a
mk1:        and $20
            ld c,a
            exx
            add hl,de
            ld a,h
            cp b
            sbc a,a
mk2:        and 1
            exx
            or c
bs1:        xor 9
            ld (LATCH),a
            ld a,(LATCH)
            rla
jr1:        jr c,loop1
            ret
loop2:      add hl,de               ; about 142 T
            ld a,h
            cp b
            sbc a,a
nk1:        and $20
            ld c,a
            exx
            add hl,hl
            jr nc,.z
            ld a,l
            xor $2D
            ld l,a
.z:         ld a,h
            rlca
            sbc a,a
nk2:        and 1
            exx
            or c
bs2:        xor 9
            ld (LATCH),a
            ld a,(LATCH)
            rla
jr2:        jr c,loop2
            ret

arps:       db 24,27,31,36          ; minor, major
            db 24,28,31,36
bassadd:    db 0,12,7
env_lead:   db 128,120,110,100,90,82,74,66,60,54,50,46,42,40,38,36
env_arp:    db 40,28,20,14,10,8,6,5,4,4,3,3,3,2,2,2
env_bass:   db 110,104,96,88,78,68,58,50,42,36,30,25,20,16,12,8
kicks:      dw 560,330,200,130
tune:       dw 0
extra:      db 0
tempo:      db 0
cnt:        db 1
row:        db 15
barp:       dw 0
bassp:      dw 0
barnow:     ds 6
turn:       db 0
arp:        db 0
drum:       db 0
noisy:      db 0
age1:       db 0
age2:       db 0
age3:       db 0
d1:         db 0
d2:         db 0
st1:        dw 0
st2:        dw 0
sv1:        dw 0
sv2:        dw 0
ph1:        dw 0
ph2:        dw 0
lfsr:       dw $ACE1
            include "../build/songs.inc"
            include "../build/fetext.inc"
feend:
            assert feend <= FE+4096
