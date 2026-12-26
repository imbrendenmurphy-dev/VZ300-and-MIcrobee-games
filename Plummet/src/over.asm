; The second piece of the program, at $F800: above the list of the file's pieces.  The title film's buffers use that place, so it is loaded
; again after each film.  Choosing a course, the end of one, the initials.
            org HIPROG
; the clock for (course), and its best time on the panel
new_clock:  ld a,(course)
            call colours
            ld a,(course)
            ld (tabc),a
            cp 6
            ld hl,s_bottom
            jp nc,panel_line
            add a,a
            ld e,a
            ld d,0
            ld hl,clocks
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (clock),de
            ld (clock0),de
            call whole_secs
            ld hl,s_panel
            call panel_line
            ld b,0
            call entry
            inc hl
            inc hl
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            push hl
            call waitfs
            pop hl
            ld de,VRAM+58*32+28
            jp seconds

; The picture of where we are, with the machinery running and no marble -> BUF
live:       call machinery
            call plan
            ld b,10
.try:       push bc
            call ask
            call read_end
            pop bc
            ret nc
            djnz .try
            jp dead

; Plain rows behind words: from HL, BC + 1 bytes
band:       ld d,h
            ld e,l
            inc de
            ld (hl),$AA
            ldir
            ret

; ================================================================ which course?  Each is seen from its start.  C = go
choose:     ld a,(scbuf+8)          ; only one so far: that one
            or a
            jr nz,.some
            ld (pick),a
            scf
            ret
.some:      ld a,$FF
            ld (held),a
            call tune_start
            ld hl,s_blank
            call panel_line
.load:      ld a,(pick)
            call colours
            ld a,(pick)
            ld (tabc),a
            ld b,a
            add a,a
            add a,b
            call load_section
            call come_back
            ld hl,0
            ld (ttime),hl
.l:         call live
            ld hl,BUF+2*32
            ld bc,7*32-1
            call band
            ld hl,BUF+41*32
            ld bc,15*32-1
            call band
            ld hl,s_cou
            ld de,BUF+3*32+4
            call print
            ld a,(tabc)
            inc a
            call glyph
            inc de
            inc de
            push de
            call name_of
            pop de
            call print
            ld hl,s_best
            ld de,BUF+42*32+9
            call print
            push de
            ld b,0
            call entry
            pop de
            ld b,3
.i:         ld a,(hl)
            inc hl
            push hl
            push bc
            call glyph
            pop bc
            pop hl
            djnz .i
            inc de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call seconds
            ld hl,s_pick
            ld de,BUF+49*32+2
            call print
            call title_end
            ld hl,(ttime)           ; nobody there?
            inc hl
            ld (ttime),hl
            ld a,h
            cp 4
            jr nc,.none
            ld a,(pressed)
            ld c,a
            bit 4,c
            jr nz,.go
            ld hl,pick
            ld a,c
            and 10                  ; down, right
            jr z,.nn
            ld a,(scbuf+8)
            cp (hl)
            jp z,.l
            inc (hl)
            jp .load
.nn:        ld a,c
            and 5
            jp z,.l
            ld a,(hl)
            or a
            jp z,.l
            dec (hl)
            jp .load
.go:        call .off
            scf
            ret
.none:      call .off
            or a
            ret
.off:       xor a
            ld (tuneon),a
            ret

; ================================================================ a course is done: its time, perhaps with initials for the table, and what is reached is saved
course_done:
            ld a,(course)
            ld (tabc),a
            ld a,8
            call sfx
            xor a
            ld (ttime),a
.w:         call live
            ld hl,BUF+2*32
            ld bc,7*32-1
            call band
            ld hl,s_home
            ld de,BUF+3*32+10
            call print
            inc de
            call taken
            call seconds
            call title_end
            ld hl,ttime
            inc (hl)
            ld a,(hl)
            cp 60
            jr c,.w
            call taken
            ld de,(total)
            add hl,de
            ld (total),hl
            call new_time
            ld b,0
            rl b                    ; 1: there is something to save
            ld hl,course
            inc (hl)
            ld a,(hl)
            cp 6
            jr nc,.same
            ld hl,scbuf+8
            cp (hl)
            jr c,.same
            jr z,.same
            ld (hl),a
            inc b
.same:      ld a,b
            or a
            jr z,.kept
            call quiet
            call sc_save
.kept:      jp new_clock

; In a time for the table?  Then the initials.  C = it was
new_time:   call taken
            ld (mytime),hl
            ld b,0                  ; which line?
.find:      call entry
            inc hl
            inc hl
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld hl,(mytime)
            or a
            sbc hl,de
            jr c,.here
            inc b
            ld a,b
            cp 5
            jr nz,.find
.no:        or a
            ret
.here:      ld a,b
            ld (newline),a
            ld a,(tabc)
            ld (newc),a
            ld b,4                  ; the others move down
            call entry
            ld de,4
            add hl,de
            ld d,h
            ld e,l
            ld bc,-5
            add hl,bc
            ld a,(newline)
            ld b,a
            ld a,4
            sub b
            jr z,.moved
            ld c,a
            add a,a
            add a,a
            add a,c
            ld c,a
            ld b,0
            lddr
.moved:     ld a,(newline)
            ld b,a
            call entry
            ld (hl),17              ; AAA
            inc hl
            ld (hl),17
            inc hl
            ld (hl),17
            inc hl
            ld de,(mytime)
            ld (hl),e
            inc hl
            ld (hl),d
            call initials
            scf
            ret

initials:   ld a,$FF
            ld (held),a
            xor a
            ld (letter),a
            ld hl,0
            ld (ttime),hl
            call tune_start
.l:         call live
            ld hl,BUF+2*32
            ld bc,21*32-1
            call band
            ld hl,BUF+48*32
            ld bc,8*32-1
            call band
            ld hl,s_new
            ld de,BUF+3*32+8
            call print
            ld hl,(mytime)
            ld de,BUF+10*32+14
            call seconds
            ld a,(newline)
            ld b,a
            call entry
            ld de,BUF+17*32+13
            ld b,0
.i:         ld a,(letter)
            cp b
            jr nz,.show
            ld a,(ticks)            ; the one being chosen blinks
            and 4
            ld a,10
            jr z,.g
.show:      ld a,(hl)
.g:         push hl
            push bc
            call glyph
            pop bc
            pop hl
            inc hl
            inc de
            inc b
            ld a,b
            cp 3
            jr nz,.i
            ld hl,s_how
            ld de,BUF+49*32+3
            call print
            call title_end
            ld hl,(ttime)           ; a minute at most
            inc hl
            ld (ttime),hl
            ld a,h
            cp 6
            jr nc,.done
            ld a,(held)             ; held: a letter every fifth picture
            and 3
            jr z,.idle
            ld hl,rept
            inc (hl)
            ld a,(hl)
            cp 5
            jr c,.once
            ld (hl),0
            ld a,(held)
            jr .move
.once:      ld a,(pressed)
            jr .move
.idle:      xor a
            ld (rept),a
            ld a,(pressed)
.move:      ld c,a
            ld a,(newline)
            ld b,a
            call entry
            ld a,(letter)
            ld e,a
            ld d,0
            add hl,de
            bit 0,c
            jr z,.nu
            inc (hl)
            ld a,(hl)
            cp 43
            jr c,.nu
            ld (hl),17
.nu:        bit 1,c
            jr z,.nd
            dec (hl)
            ld a,(hl)
            cp 17
            jr nc,.nd
            ld (hl),42
.nd:        ld a,(pressed)
            and 16
            jp z,.l
            ld a,3
            call sfx
            ld hl,letter
            inc (hl)
            ld a,(hl)
            cp 3
            jp nz,.l
.done:      xor a
            ld (tuneon),a
            ret
            include "../build/over.inc"
overend:
