; =====================================================================
;  TORWAKE: the game waits (W): notes and map, satchel, go on, exit.  One unit of the card, at COLL (what is solid) while it is wanted: the
;  overlay below it is not touched, so it may be asked for anywhere, in the middle of a fight, too.  Called by menu_do (tools.asm), which has what is
;  solid fetched again afterwards: so nothing in here may ask for (complete), or it writes over us.
; =====================================================================
            include "../build/const.inc"
            include "../build/main.equ"
            org COLL
            jp menu                 ; 0
            jp hint                 ; 3
            jp show_scrap           ; 6
KEEPAT      equ BUF+14*32           ; rows 14 to 34, which the menu covers and the satchel does not
menu:       ld hl,KEEPAT
            ld de,kept
            ld bc,21*32
            ldir
            ld hl,t_paused
            ld de,t_choices
            ld b,4
            call pick
            ret c
            or a
            jr z,notes_
            dec a
            jr z,satchel
            dec a
            ret z
            ld hl,t_lost            ; exit: sure?
            ld de,t_sure2
            ld b,2
            call pick
            ret c
            dec a
            ret nz
            call tune_off
            call forget_solid
            ld a,(slot)             ; (a test: to its menu)
            cp 3
            jr nc,.x
            xor a                   ; to the books, as if fire had ended the last film
            ld (slot),a
            ld (fslot),a
            ld a,2
            ld (fret),a
            ld a,FILM_GONE
            ld (fclip),a
.x:         jp attract
back:       ld hl,kept
            ld de,KEEPAT
            ld bc,21*32
            ldir
            ret
notes_:     call back
            ld a,(css)
            push af
            ld a,(quest)
            cp ASLEEP
            jr nc,.n
            rra                     ; (a scrap whose place is dug up has shown all it had to)
            jr nc,.n
            xor a                   ; the note comes on the map, in the map's colours
            ld (css),a
            call show_scrap
.n:         call hint
            pop af
            ld (css),a
            ret
satchel:    call back
            call board
            ld hl,t_pages
            ld de,BUF+38*32+1
            call print
            call pagecount
            cp 10
            jr c,.one
            sub 10
            push af
            ld a,1
            call glyph
            pop af
.one:       call glyph
            ld hl,t_of12
            call print
            ld de,BUF+44*32+1
            ld a,(got)
            ld b,4
            ld hl,t_things
.i:         rrca
            push af
            push bc
            jr nc,.skip
            call print
            jr .ni
.skip:      ld a,(hl)
            inc hl
            inc a
            jr nz,.skip
.ni:        pop bc
            pop af
            djnz .i
            jp hold
show_scrap: ld a,(quest)
            or a
            ret z
            call drop
            ld a,(quest)            ; 1, 2 the first; 3, 4 the second ...
            dec a
            srl a
            ld l,a
            ld h,0
            ld de,SCRAPU
            add hl,de
            xor a
            call read_unit
            jr c,show_scrap
            ld a,(css)
            push af
            xor a
            ld (css),a
            call hold
            pop af
            ld (css),a
            ret
; ---------------------------------------------------------------- what is to be done next, as we wrote it down ourselves: when a book is opened again, too
; NEXT + 0 to 6 by (quest), 7 to 12 the first part of the lullaby that is missing, 13 to 17 inside the five deep places
hint:       ld a,(dung)
            add a,12
            cp 13
            jr nc,.got
            ld a,(quest)
            cp ASLEEP
            jr c,.got
            ld hl,notes
            ld b,(hl)
.n:         srl b
            jr nc,.got
            inc a
            jr .n
.got:       add a,NEXT
            ld l,a
            ld h,0
            call text_get
            push hl
            call board
            ld hl,BUF+28*32         ; (a taller board, with a heading)
            ld de,BUF+28*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld hl,BUF+29*32
            ld de,BUF+29*32+1
            ld bc,7*32-1
            ld (hl),$AA
            ldir
            ld hl,t_next
            ld de,BUF+30*32+1
            call print
            pop hl
            ld de,BUF+38*32+1
            call lines
            jp hold
; ---------------------------------------------------------------- one of B lines (the words of each after the other at DE), under the words at HL.  -> A = which.  C = W: none
pick:       ld (pk_h),hl
            ld (pk_i),de
            ld a,b
            ld (pk_n),a
            xor a
            ld (pk),a
.draw:      ld hl,KEEPAT
            ld de,KEEPAT+1
            ld bc,31
            ld (hl),$55
            ldir
            inc hl
            inc de
            ld (hl),$AA
            ld a,8                  ; (a piece at a time: a sync is soon over)
.wipe:      push af
            ld a,28
            call tickpoll
            ld bc,5*32
            ldir
            pop af
            dec a
            jr nz,.wipe
            ld bc,31
            ldir
            ld hl,(pk_h)
            ld de,BUF+17*32+1
            call lines
            ld b,0
            ld hl,(pk_i)
            ld de,BUF+31*32+2
            ld a,(pk_n)
            cp 4
            jr nz,.l
            ld de,BUF+25*32+2
.l:         push bc
            push de
            push hl
            ld a,30
            call tickpoll
            pop hl
            pop de
            pop bc
            push bc
            push de
            push hl
            ld a,(pk)
            cp b
            jr nz,.nc
            ld a,G_HEART
            call glyph
            ld a,G_HEART+1
            call glyph
.nc:        pop hl
            pop de
            push de
            inc de
            inc de
            inc de
            call print
            pop de
            push hl
            ld hl,6*32
            add hl,de
            ex de,hl
            pop hl
            pop bc
            inc b
            ld a,(pk_n)
            cp b
            jr nz,.l
            cp 4
            jr nz,.f
            call bird_ok
            jr z,.f
            ld hl,t_call
            ld de,BUF+50*32+1
            call print
.f:         call controls
            call present
            ld a,(pressed)
            ld c,a
            ld hl,pk
            bit 0,c
            jr z,.nu
            ld a,(hl)
            or a
            jr z,.nu
            dec (hl)
            jp .draw
.nu:        bit 1,c
            jr z,.nd
            ld a,(pk_n)
            dec a
            cp (hl)
            jr z,.nd
            inc (hl)
            jp .draw
.nd:        ld a,c
            rla
            rla
            ret c                   ; W
            bit 5,c
            jr z,.nr
            ld a,(pk_n)
            cp 4
            jr nz,.nr
            call bird_ok
            jr z,.nr
            ld a,9
            call sfx
            call call_bird
            ld a,2
            or a
            ret
.nr:        bit 4,c
            jr z,.f
            ld a,(hl)
            or a
            ret
bird_ok:    ld a,(inside)           ; NZ = the bird can hear us
            dec a
            ret z
            ld a,(got)
            and 1<<WHISTLE
            ret
            include "../build/menu.inc"
pk_h:       dw 0
pk_i:       dw 0
pk_n:       db 0
pk:         db 0
kept:       ds 21*32
ovend:
