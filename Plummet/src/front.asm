; Between the runs: loading a section, the pipe, the title page and its tune, the table of best times.

; ================================================================ a section's tables
; A = which.  Straight in, without a film
load_section:
            ld (cursec),a
            ld b,0
.u:         push bc
            call sec_unit
            pop bc
            inc b
            ld a,b
            cp NDATA
            jr nz,.u
; loaded: is it right, and the machinery is at its beginning
sec_ready:  ld hl,BUF
            ld (rdest),hl
            ld hl,(DATA)
            ld de,IDENT
            or a
            sbc hl,de
            jp nz,dead
            xor a
            ld (phase),a
            ld (restn),a
            ld (safen),a
            ret
; unit B of section (cursec)'s tables, to its place
sec_unit:   ld a,b
            add a,a
            add a,a
            add a,a
            add a,HIGH(DATA)
            ld h,a
            ld l,0
            ld (rdest),hl
            ld a,(cursec)           ; x 9
            ld l,a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            ld e,b
            add hl,de
            ld de,SECTU
            add hl,de
; unit HL, tried ten times
sure_unit:  ld b,10
.try:       push bc
            push hl
            xor a
            call read_unit
            pop hl
            pop bc
            ret nc
            djnz .try
            jp dead

; The ride through the pipe (tools/ride.py): one shot from our last view to the next section's first.  Each picture brings 192 bytes
; of that section's tables and a note of its sound along, so nothing waits for the card.  The first DIVE pictures are there 16 times,
; for where the machinery round the mouth was
pipe:       ld hl,0
            ld (sfxp),hl
            ld hl,BUF
            ld (rdest),hl
            ld hl,DATA
            ld (ridep),hl
            ld a,1
            ld (riding),a
            ld hl,cursec
            ld b,(hl)
            inc (hl)
            ld hl,RIDEU
            ld de,RIDEN
            inc b
            jr .m
.m1:        add hl,de
.m:         djnz .m1
            ld (rideu),hl
            ld b,0
.p:         push bc
            ld a,b
            cp DIVE
            jr nc,.once
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            srl a
            ld e,a
            ld a,(phase)
            add a,e
            and 15
            or l
            ld l,a
            jr .got
.once:      ld e,a
            ld d,0
            ld hl,DIVE*15
            add hl,de
.got:       ld de,(rideu)
            add hl,de
            call sure_unit
            pop bc
            push bc
            ld a,b
            cp 96
            jr nc,.all
            ld hl,BUF+1792
            ld de,(ridep)
            ld bc,192
            ldir
            ld (ridep),de
.all:       ld a,(BUF+2040)
            ld (ridesnd),a
            call present
            pop bc
            inc b
            ld a,b
            cp RIDEF
            jr nz,.p
            xor a
            ld (riding),a
            jp sec_ready

; ================================================================ the title.  C = fire
; With sound it is a film (film.asm).  With the sound off: letters made of course, words below, 26 seconds, from here
title:      call joytest
            ld a,(newline)          ; a new time: show the course it belongs to
            inc a
            jr z,.old
            ld a,(newc)
            ld (tabc),a
.old:
            ld a,(quietly)
            or a
            jr nz,.still
.film:      call film
            or a
            ret z
            dec a
            jr nz,.s
            scf
            ret
.s:         ld a,1
            ld (quietly),a
.still:     ld hl,0
            ld (ttime),hl
            ld a,(newline)          ; a new time: the table first
            inc a
            jr z,title_go
            ld hl,T_TABLE
            ld (ttime),hl
title_go:   ld a,$FF
            ld (held),a
            xor a
            ld (over),a
            call tune_start
            ld hl,s_blank
            call panel_line
.l:         call title_pic
            ld hl,(ttime)
            ld de,T_TABLE
            or a
            sbc hl,de
            jr nc,.table
            ld hl,s_course
            ld de,BUF+26*32+4
            call print
            ld a,(ticks)
            and 16
            jr z,.nf
            ld hl,s_press
            ld de,BUF+36*32+11
            call print
.nf:        ld hl,s_stick
            ld de,BUF+47*32+2
            call print
            ld a,(upmode)
            cp 5
            ld hl,s_scr
            jr z,.m
            ld hl,s_slo
.m:         call print
            ld hl,s_sound
            call print
            ld a,(quietly)
            or a
            ld hl,s_on
            jr z,.o
            ld hl,s_off
.o:         call print
            jr .shown
.table:     call draw_table
.shown:     call title_end
            ld a,(pressed)
            and 16
            jr nz,.fire
            ld hl,(ttime)
            inc hl
            ld (ttime),hl
            ld de,T_TABLE*2
            or a
            sbc hl,de
            jr nc,.end
            ld a,(quietly)          ; the sound is wanted again?
            or a
            jr nz,.l
            call .off
            jp title.film
.end:       call .off
            or a
            ret
.fire:      call .off
            scf
            ret
.off:       xor a
            ld (tuneon),a
            dec a
            ld (newline),a
            ret

; The film about the floors.  C = fire
guide:      ld a,(quietly)
            inc a
            ld (clip),a
            call film
            ld hl,clip
            ld (hl),0
            or a
            ret z
            dec a
            jr nz,.s
            scf
            ret
.s:         ld hl,quietly           ; S: the sound on or off
            ld a,(hl)
            xor 1
            ld (hl),a
            ret                     ; NC

; Loads the film player and its kernel over the game's buffers and tables, and runs it.  -> A: 0 it ended, 1 fire, 2 the S key
film:       call quiet
            ld (filmsp),sp
            ld c,6
.try:       push bc
            xor a
            ld hl,PLAYU
            ld de,$8000
            ld b,2
            call r_load
            jr c,.bad
            ld hl,$8000             ; is it right?  (the kernel is checked by the player)
            ld bc,PLAYLEN
            ld de,0
.sum:       ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.sum
            ld hl,PLAYSUM
            or a
            sbc hl,de
            jr nz,.bad
            xor a
            ld hl,KERNU
            ld de,KERN_ORG
            ld b,8
            call r_load
            jr c,.bad
            pop bc
            jp $8000
.bad:       pop bc
            dec c
            jr nz,.try
            jp dead
film_done:  ld sp,(filmsp)
            push af
            ld a,$09
            ld (LATCH),a
            ld hl,EXTS              ; the player's variables were on top of it
            ld (r_last),hl
            call snd_reset
            call gen_blit
            call gen_read
            ld hl,BUF
            ld (rdest),hl
            ld a,$FF
            ld (cursec),a
            ld (newline),a
            call waitfs             ; the film is 64 rows high, a picture of the course 56
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,255
            ld (hl),$AA
            ldir
            call load_over          ; (the film's buffers were there)
            pop af
            ret
load_over:  xor a
            ld hl,OVERU
            ld de,HIPROG
            ld b,1
            call r_load
            jp c,dead
            ret
; the best times in the cells the film leaves alone, a line in each blanking; a new one in red
film_table: call waitfs
            ld hl,VRAM+36*32+8      ; nothing of the last course may show in them
            ld de,30
            ld b,5
.n1:        ld (hl),$AA
            inc hl
            ld (hl),$AA
            add hl,de
            inc hl
            djnz .n1
            ld hl,VRAM+42*32
            ld de,18
            ld c,5
.n2:        ld b,14
.n3:        ld (hl),$AA
            inc hl
            djnz .n3
            add hl,de
            dec c
            jr nz,.n2
            ld a,(tabc)             ; which course they belong to
            inc a
            ld de,VRAM+36*32+8
            call glyph
            call name_of
            ld de,VRAM+42*32+1
            call print
            ld b,0
.l:         push bc
            call waitfs
            pop bc
            push bc
            ld a,b                  ; row 34 + 6 x B
            add a,a
            add a,b
            add a,a
            add a,34
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,VRAM+20
            add hl,de
            push hl
            push bc
            ld b,6
.c:         push bc
            push hl
            ld b,12
.cc:        ld (hl),$AA
            inc hl
            djnz .cc
            pop hl
            ld de,32
            add hl,de
            pop bc
            djnz .c
            pop bc
            call entry
            pop de
            push de
            push hl
            ld a,b
            inc a
            call glyph
            inc de
            pop hl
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
            pop hl
            pop bc
            push bc
            ld a,(newline)
            cp b
            jr nz,.next
            ld b,5
.r:         push bc
            ld b,12
.rr:        ld a,(hl)
            and $55
            add a,a
            or (hl)
            ld (hl),a
            inc hl
            djnz .rr
            ld de,20
            add hl,de
            pop bc
            djnz .r
.next:      pop bc
            inc b
            ld a,b
            cp 5
            jr nz,.l
            ret

; the letters' next picture -> BUF
title_pic:  ld hl,BUF
            ld (rdest),hl
            ld a,(ticks)
            srl a
            and 15
            ld e,a
            ld d,0
            ld hl,TITLEU
            add hl,de
            jp sure_unit
title_end:  call present
            call controls
            call tuning
            ld hl,ticks
            inc (hl)
            ret

; five lines: place, initials, time.  The new one blinks
draw_table: ld b,0
.l:         push bc
            ld a,(newline)
            cp b
            jr nz,.show
            ld a,(ticks)
            and 8
            jr z,.next
.show:      call entry
            push hl
            ld a,b                  ; row 25 + 6 x B
            add a,a
            add a,b
            add a,a
            add a,25
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF+9
            add hl,de
            ex de,hl
            ld a,b
            inc a
            call glyph
            inc de
            inc de
            pop hl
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
            inc de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call seconds
.next:      pop bc
            inc b
            ld a,b
            cp 5
            jr nz,.l
            ret
; HL = line B of course (tabc)'s table
entry:      ld a,(tabc)             ; 9 + 25 x course + 5 x line
            ld e,a
            add a,a
            add a,a
            add a,e
            add a,b
            ld e,a
            ld d,0
            ld h,d
            ld l,e
            add hl,hl
            add hl,hl
            add hl,de
            ld de,scbuf+9
            add hl,de
            ret
; HL = course (tabc)'s name
name_of:    ld a,(tabc)
            add a,a
            ld e,a
            ld d,0
            ld hl,names
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ret

; ================================================================ the tune: a note and its length in pictures; 255 = again
tune_start: ld hl,tunedata
            ld (tunep),hl
            ld a,1
            ld (tuneon),a
            xor a
            ld (tunec),a
            ret
; -> A = the tone for this picture, 0 = none
tune_note:  ld hl,(tunep)
            ld a,(hl)
            inc a
            jr nz,.n
            ld hl,tunedata
            ld (tunep),hl
.n:         inc hl
            ld a,(tunec)
            inc a
            cp (hl)
            dec hl
            jr c,.on
            ld b,(hl)               ; its last picture is silent, so notes stand apart
            inc hl
            inc hl
            ld (tunep),hl
            xor a
            ld (tunec),a
            ret
.on:        ld (tunec),a
            ld a,(hl)
            ret

; ================================================================ the table on the card: one sector of our own file (unit SCOREU), as FOX FORCE FIVE does it
SCLEN       equ 160
sc_lba:     xor a
            ld hl,SCOREU
            jp r_unit
sc_load:    call sc_read
            jr c,.no
            ld hl,BUF
            call sc_sum
            ld a,(BUF+SCLEN-1)
            cp c
            ld hl,BUF
            jr z,.copy
.no:        ld hl,sc_first
.copy:      ld de,scbuf
            ld bc,SCLEN
            ldir
            ret
sc_sum:     ld b,SCLEN-1
            ld c,$5A
.l:         ld a,(hl)
            add a,c
            rlca
            ld c,a
            inc hl
            djnz .l
            ret
; the sector -> BUF.  C = it cannot be read, or it is not our table
sc_read:    call sc_lba
            ld a,$51                ; CMD17
            call r_command
            ld de,BUF
            call r_sector
            ret c
            ld hl,BUF
            ld de,sc_first
            ld b,8
.m:         ld a,(de)
            cp (hl)
            scf
            ret nz
            inc hl
            inc de
            djnz .m
            or a
            ret
; scbuf -> the sector, but only if what is there now is a table
sc_save:    ld hl,scbuf
            call sc_sum
            ld a,c
            ld (scbuf+SCLEN-1),a
            call sc_read
            ret c
            ld hl,BUF
            ld de,BUF+1
            ld bc,511
            ld (hl),0
            ldir
            ld hl,scbuf
            ld de,BUF
            ld bc,SCLEN
            ldir
            call sc_lba
            ld a,$58                ; CMD24
            call r_command
            ld b,20
.r1:        call r_in
            cp $FF
            jr nz,.got
            djnz .r1
            ret
.got:       or a
            ret nz
            ld a,$FF
            out (SPI),a
            nop
            nop
            ld a,$FE
            out (SPI),a
            ld hl,BUF
            ld bc,512
.d:         ld a,(hl)
            out (SPI),a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.d
            ld a,$FF
            out (SPI),a
            nop
            nop
            out (SPI),a
            nop
            ld b,20
.resp:      call r_in
            cp $FF
            jr nz,.rgot
            djnz .resp
            ret
.rgot:      call r_in               ; (some take a byte or two before they say they are busy)
            call r_in
            ld hl,0
.busy:      call r_in
            inc a
            ret z
            dec hl
            ld a,h
            or l
            jr nz,.busy
            ret
mytime:     dw 0
newc:       db 0
filmsp:     dw 0
ridep:      dw 0
rideu:      dw 0
ridesnd:    db 0
riding:     db 0
letter:     db 0
rept:       db 0
