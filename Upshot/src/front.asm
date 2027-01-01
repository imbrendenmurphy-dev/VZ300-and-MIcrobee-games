; =====================================================================
;  What comes before and after the games: the show (title, tables, how to play, the scores), a name for the scores, the sound's output.
;  Assembled by itself at $A000, where a table is otherwise; loaded each time it is wanted.  (reel.asm) plays the films; the routines here named h_ are called by it
;  once a picture.  They share the time with the sound: a look (tk) is due every 207 T, and no rest may be longer than about that.
;  The scores are kept twice in UPSHOT.DAT itself, units BOOKU and BOOKU+1, a sector of each.  The older copy is written over, so if the power goes there
;  is still the other.  Nothing is written unless the book's mark is already there.  (HADAL's way.)
;  A copy: 8 the mark   1 its number, going up   1 SAVEV   then BOOK's 139 bytes   at 510 a checksum
; =====================================================================
            include "../build/r_play.inc"
SAVEV       equ 1
LWORDS      equ $F000               ; (as in reel.asm)
NWORDS      equ 408
            org FRONT
            ld a,(booked)
            or a
            call z,bk_load
            call frame_page
            xor a
            ld (cssnow),a
            inc a
            ld (rlw),a
            ld a,(fmode)
            or a
            jr z,title
            dec a
            jr z,scores
            dec a
            call z,naming
            ld a,(want)             ; after a game: that table's first
            rrca
            ld e,a
            and 127
            ld d,a
            xor e
            ld e,a                  ; x 128
            ld hl,ATTRU+SCOREAT
            add hl,de
            push hl
            ld hl,ATTRN-SCOREAT
            or a
            sbc hl,de
            ex de,hl
            pop hl
            jr show
; ---------------------------------------------------------------- the show, from its beginning, from the title, from the scores
title:      ld hl,ATTRU
            ld de,ATTRN
            jr show
title2:     ld hl,ATTRU+TITLEAT
            ld de,ATTRN-TITLEAT
            jr show
scores:     ld hl,ATTRU+SCOREAT
            ld de,ATTRN-SCOREAT
show:       push hl
            push de
            ld hl,s_show
            call line
            ld hl,h_show
            call hook
            pop de
            pop hl
            xor a
            call play_reel
            ld a,1
            jr nc,.demo
            ld a,(why)
            dec a
            jp nz,output
.demo:      ld (demo),a
            jp game
; HL = what is called
hook:       ld (rhook),hl
            xor a
            ld (shown_),a
            ld (cache),a
            ret
; HL = the panel's words
line:       push hl
            call waitfs
            pop hl
            ld de,VRAM+58*32
            jp print

; once a picture of the show: a button, T, and the scores
h_show:     ld a,(pressed)
            and 7
            ld a,1
            jr nz,.out
            ld a,($68FE)            ; T
            rrca
            jr c,.stay
            ld a,2
.out:       ld (why),a
            scf
            ret
.stay:      ld a,(rmark)
            and 3
            ld hl,shown_
            cp (hl)
            jr z,.same
            ld (hl),a               ; another page
            call tk
            ld a,(cache)
            cp 2
            ld e,$22                ; LD (nn),HL: all of the picture again
            call z,patch
.draw:      ld a,(shown_)
            or a
            jr z,.none
            ld a,1
            ld (rforce),a
            ld (cache),a
            xor a
            ld (rseen),a
            call page
            or a
            ret
.none:      ld (cache),a
            ret
.same:      ld a,(cache)            ; drawn once; when that has been seen the copy leaves those words alone
            dec a
            jr nz,.ok
            ld a,(rmode)            ; (a slow card: no such thing)
            cp 2
            jr nc,.draw
            ld a,(rseen)
            or a
            jr z,.draw
            ld a,2
            ld (cache),a
            ld e,$2A                ; LD HL,(nn): as long, and nothing is written
            call patch
.ok:        or a
            ret
patch:      ld hl,LWORDS
            ld bc,NWORDS
.p:         ld a,(hl)
            inc hl
            push hl
            ld h,(hl)
            ld l,a
            ld (hl),e
            pop hl
            inc hl
            call tk
            dec bc
            ld a,b
            or c
            jr nz,.p
            ret

; ---- page (shown_): five rows, rank, name, score
page:       ld a,(shown_)
            ld hl,BOOK-45
            ld de,45
.a:         add hl,de
            dec a
            jr nz,.a
            push hl
            pop ix
            ld de,BUF+16*32+5
            ld b,1
.row:       push bc
            push de
            ld a,b
            add a,28                ; the digits' glyphs begin at 28
            call mid
            inc e
            ld c,3
            push ix
            pop hl
            push hl
            ld a,6
            add a,l
            ld l,a
.name:      ld a,(hl)
            inc hl
            call mid
            dec c
            jr nz,.name
            call tk
            inc e
            pop hl
            ld c,6
            ld b,1                  ; no noughts before it
.dig:       ld a,(hl)
            inc hl
            or a
            jr nz,.sig
            bit 0,b
            jr z,.z
            ld a,26-28              ; a space
            jr .z
.sig:       ld b,0
.z:         add a,28
            call mid
            dec c
            jr nz,.dig
            ld bc,9
            add ix,bc
            pop de
            call tk
            ld hl,7*32
            add hl,de
            ex de,hl
            pop bc
            inc b
            ld a,b
            cp 6
            jr c,.row
            ret
; glyph A at DE, two bytes by six rows; DE two further on.  Keeps HL, BC
mid:        push hl
            push bc
            push de
            call tk_
            ld l,a                  ; x 12
            ld h,0
            add hl,hl
            add hl,hl
            ld b,h
            ld c,l
            add hl,hl
            add hl,bc
            ld bc,midfont
            add hl,bc
            ld b,6
.r:         call tk_
            push bc
            ldi
            ldi
            ld a,30
            add a,e
            ld e,a
            jr nc,.n
            inc d
.n:         pop bc
            djnz .r
            pop de
            pop bc
            pop hl
            inc e
            inc e
            ret
tk_:        push af
            call tk
            pop af
            ret

; ---------------------------------------------------------------- a name for the score just made
naming:     ld a,(want)             ; where does it belong?
            ld hl,BOOK+36
            ld de,45
            inc a
            jr .n
.a:         add hl,de
.n:         dec a
            jr nz,.a
            ld ixl,5                ; (the fifth goes, those below it move down)
.up:        dec ixl
            jr z,.here
            push hl
            ld de,-9
            add hl,de
            ld de,digits
            call higher             ; more than the one above?
            pop de
            jr nc,.here2
            push hl
            ld bc,9
            ldir
            pop hl
            jr .up
.here2:     ex de,hl
.here:
            ex de,hl
            ld hl,digits
            ld bc,6
            ldir
            ld (at),de
            ld hl,lastname
            ld de,nm
            ld bc,3
            ldir
            xor a
            ld (which_),a
            ld (rep),a
            ld (secs),a
            ld hl,s_name
            call line
            ld hl,h_name
            call hook
            ld hl,NAMEU
            ld de,NAMEN
            ld a,1
            call play_reel
            ld hl,nm
            ld de,lastname
            ld bc,3
            ldir
            ld hl,nm
            ld de,(at)
            ld bc,3
            ldir
            jp bk_save
h_name:     ld hl,secs              ; 15 seconds without a touch: it stays as it is
            inc (hl)
            ld a,(hl)
            cp 250
            jr z,.all
            call tk
            ld a,(pressed)
            and 3
            jr z,.turn
            xor a
            ld (secs),a
            ld hl,which_
            inc (hl)
            ld a,(hl)
            cp 3
            jr nz,.draw
.all:       scf
            ret
.turn:      call tk
            ld c,0                  ; up, right, . : the next letter.  Down, left, , : the one before
            ld a,(held)
            ld b,a
            and 16
            jr z,.t1
            inc c
.t1:        ld a,b
            and 12
            jr z,.t2
            dec c
.t2:        ld a,(joyok)
            or a
            jr z,.t3
            in a,($2C)
            rrca
            jr c,.t3
            ld c,1
.t3:        ld a,c
            or a
            ld hl,rep
            jr nz,.some
            ld (hl),a
            jr .draw
.some:      inc (hl)                ; at once, then after five pictures two in three
            ld a,(hl)
            dec a
            jr z,.step
            cp 5
            jr c,.draw
            ld (hl),5
.step:      call tk
            xor a
            ld (secs),a
            ld hl,nm
            ld a,(which_)
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            add a,c
            cp 255
            jr nz,.s1
            ld a,27
.s1:        cp 28
            jr c,.s2
            xor a
.s2:        ld (hl),a
.draw:      ld hl,nm
            ld de,BUF+21*32+9
            ld c,0
.l:         push bc
            ld a,(hl)
            inc hl
            push hl
            push de
            call tk_
            ld hl,bigfont           ; x 68
            ld bc,68
            inc a
            jr .f
.fa:        add hl,bc
            push af
            ld a,r                  ; (time)
            pop af
            dec a
            jr .f1
.f:         dec a
.f1:        or a
            jr nz,.fa
            call tk
            ld b,17
.r:         push bc
            ldi
            ldi
            ldi
            ldi
            call tk
            ld a,28
            add a,e
            ld e,a
            jr nc,.rn
            inc d
.rn:        pop bc
            djnz .r
            pop de
            pop hl
            pop bc
            push de                 ; a bar under the one that is being chosen
            push hl
            ld a,(which_)
            cp c
            jr nz,.nb
            ld a,(cn)
            and 4
            jr z,.nb
            ld hl,18*32
            add hl,de
            ld a,$55
            ld (hl),a
            inc hl
            ld (hl),a
            inc hl
            ld (hl),a
            inc hl
            ld (hl),a
.nb:        call tk
            pop hl
            pop de
            ld a,e
            add a,5
            ld e,a
            inc c
            ld a,c
            cp 3
            jr c,.l
            or a
            ret

; ---------------------------------------------------------------- where the sound goes: each choice is heard as it will be
output:     ld hl,s_out
            call line
            ld hl,h_out
            call hook
.again:     ld a,(outp)
            ld hl,OUTU
            ld de,OUTN
            inc a
            jr .n
.a:         add hl,de
.n:         dec a
            jr nz,.a
            ld a,1
            call play_reel
            ld a,(why)
            or a
            jr z,.keep
            ld b,a
            ld a,(outp)
            add a,b
            cp 255
            jr nz,.s1
            ld a,2
.s1:        cp 3
            jr c,.s2
            xor a
.s2:        ld (outp),a
            jr .again
.keep:      call bk_save
            jp title2
h_out:      ld a,(pressed)
            ld b,a
            and 24
            jr nz,.turn
            ld a,b
            and 7
            ret z
.end:       xor a
.out:       ld (why),a
            scf
            ret
.turn:      and 16
            ld a,1
            jr nz,.out
            ld a,-1
            jr .out

; ================================================================ the book
; copy A -> BUF; D = 2 good (E its number), 1 blank or of another version, 0 no book at all
bk_read:    ld hl,BOOKU
            add a,l
            ld l,a
            xor a
            call read_unit
            ld d,0
            ret c
            ld hl,bk_mark
            ld de,BUF
            ld b,8
.m:         ld a,(de)
            cp (hl)
            ld a,0
            jr nz,.no
            inc hl
            inc de
            djnz .m
            ld a,(BUF+9)
            cp SAVEV
            ld a,1
            jr nz,.no
            call bk_sum
            ld hl,(BUF+510)
            or a
            sbc hl,de
            ld a,1
            jr nz,.no
            inc a
.no:        ld d,a
            ld a,(BUF+8)
            ld e,a
            ret
; the sum of BUF's first 510 bytes -> DE
bk_sum:     ld hl,BUF
            ld bc,510
            ld de,$5A17
.l:         ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            ret
; the newer good one is the book.  (next) = the one to be written over next, 255: neither
bk_load:    ld a,1
            ld (booked),a
            ld hl,BOOK
            ld de,BOOK+1
            ld bc,BOOKLEN-1
            ld (hl),0
            ldir
            xor a
            call bk_read
            ld a,d
            ld (st0),a
            cp 2
            call z,.take
            ld a,1
            call bk_read
            ld a,d
            ld (st1),a
            cp 2
            jr nz,.next
            ld a,(st0)
            cp 2
            jr nz,.b
            ld a,(bk_num)           ; the higher number, going round
            ld b,a
            ld a,e
            sub b
            cp 128
            jr nc,.next
.b:         call .take
            ld a,1
            ld (good),a
.next:      ld a,(good)             ; the other one, if it is a book
            xor 1
            ld c,a
            call .state
            jr nz,.ok
            ld a,c
            xor 1
            ld c,a
            call .state
            jr nz,.ok
            ld c,255
.ok:        ld a,c
            ld (bk_next),a
            ld a,(outp)
            cp 3
            ret c
            xor a
            ld (outp),a
            ret
.state:     ld hl,st0
            or a
            jr z,.s
            inc hl
.s:         ld a,(hl)
            or a
            ret
.take:      ld a,e
            ld (bk_num),a
            ld hl,BUF+10
            ld de,BOOK
            ld bc,BOOKLEN
            ldir
            ret
; the book is written down, and read again.  C = the card did not take it
bk_save:    ld a,(bk_next)
            cp 255
            scf
            ret z
            ld hl,BUF
            ld de,BUF+1
            ld bc,511
            ld (hl),0
            ldir
            ld hl,bk_mark
            ld de,BUF
            ld bc,8
            ldir
            ld hl,bk_num
            inc (hl)
            ldi
            ld a,SAVEV
            ld (de),a
            inc de
            ld hl,BOOK
            ld bc,BOOKLEN
            ldir
            call bk_sum
            ld (BUF+510),de
            call .write
            ret c
            ld a,(bk_next)
            call bk_read
            ld a,d
            cp 2
            scf
            ret nz
            ld a,(bk_next)          ; the other one is the older now
            xor 1
            ld (bk_next),a
            or a
            ret
.write:     ld a,(bk_next)
            ld hl,BOOKU
            add a,l
            ld l,a
            xor a
            call r_unit
            ld a,$58                ; CMD24: write a block
            call command
            ld b,20
.r1:        call spi_in
            cp $FF
            jr nz,.got
            djnz .r1
.fail:      scf
            ret
.got:       or a
            jr nz,.fail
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
.resp:      call spi_in
            cp $FF
            jr nz,.rgot
            djnz .resp
            jr .fail
.rgot:      and $1F
            cp 5                    ; taken
            jr nz,.fail
            call spi_in             ; (some take a byte or two before they say they are busy)
            call spi_in
            ld hl,0
.busy:      call spi_in
            inc a
            jr z,.done
            dec hl
            ld a,h
            or l
            jr nz,.busy
            jr .fail
.done:      or a
            ret
bk_mark:    db "UPSHOTSV"
            include "../build/front.inc"
why:        db 0                    ; 1 a button, 2 T;  on the sound page: 0 keep it, 1 the next, 255 the one before
shown_:     db 0                    ; the page of scores drawn; 1 drawn, 2 left out of the copy
cache:      db 0
at:         dw 0                    ; where the name goes
nm:         ds 3
which_:     db 0
rep:        db 0
secs:       db 0
st0:        db 0
st1:        db 0
good:       db 0
