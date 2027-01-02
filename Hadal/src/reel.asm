; =====================================================================
;  The films with recorded sound (title, stories, pieces of the game, log, opening, end): both come off the card together.
;  A unit is a picture (56 rows of 32, the whole screen, at BUF) and 256 bytes of sound.  A picture lasts three fields.  1,024 looks at the speaker a picture,
;  17,129 a second, 207 T each, and a look is TWO PULSES, of 69 and 138 T, high or low each: four steps, evenly spaced, the same at the speaker and the
;  cassette socket.  Bass, hook and a third voice add up to them (tools/song.py); step 0 is rest, and the only one besides 3 that does not move.  A byte is four looks, so a page is gone through four times; two tables, one a pulse, for each
;  time.  They come off the card too (R_BOOK).
;  The beam is out of the picture for 27,000 T, too short for 56 rows: the last six follow a field later (rlow).
;  The sound is the clock.  It is LEAD pictures ahead on the card, so a slow answer of the card is not heard; a picture that comes too late is left out.
;  The lowest bits of a picture's first byte of sound say what belongs to it: the colours, is the log written on it, does a new film begin, what the panel says.
;  HL' the sound   B' the first of the two tables, in the colours shown   DE' the latch (0: the sound is off)   C' scratch
;  The card sends one picture after the other without being asked again (one CMD18), except where the file is broken.
; =====================================================================
SRING       equ $CC00               ; 8 pages, one a picture
SPAGES      equ 8
RTAB        equ $D400               ; eight pages, and eight in the other colours
RGEN        equ $EE00               ; 64 bytes off the card (GENREAD stays as it is)
LWORDS      equ $F100               ; where, in the copy to the screen, the 180 words are that the log is written on
RAW         equ $F504               ; the looks that fall into the copy to the screen, ready to put out: two bytes each
LEAD        equ 3
SYNCAT      equ 24                  ; the look, of its picture, at which it is shown
PROWS       equ 50                  ; rows shown at once; the others a field later
NRAW        equ 140

; a look (look.asm): 117 T.  The pulses are 69 and 138 T long, or nearly

; one look, wherever it is due.  Uses A.  With CALL and RET 144 T: 63 are left for something else until the next
tk:
            include "look.asm"
            ret
rnext:      ld a,(rtabat)           ; the page once more, for the next look of each byte
            add a,6
            cp b
            jr z,.pg
            inc b
            inc b
            ret
.pg:        sub 6
            ld b,a
            inc h                   ; the next page
            ld a,h
            cp HIGH(SRING)+SPAGES
            jr nz,.r
            ld h,HIGH(SRING)
.r:         ld a,(rwp)              ; nothing has come yet: the last one again
            cp h
            ret nz
            dec h
            ld a,h
            cp HIGH(SRING)-1
            ret nz
            ld h,HIGH(SRING)+SPAGES-1
            ret

; the old player's ticks become this one's, and back
rswap:      ld hl,.t
            ld c,4
.n:         ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld b,3
.b:         push bc
            ld b,(hl)
            ld a,(de)
            ld (hl),a
            ld a,b
            ld (de),a
            pop bc
            inc hl
            inc de
            djnz .b
            dec c
            jr nz,.n
            ret
.t:         dw tickcode
            jp tk
            dw tickv
            jp tk
            dw tickpoll
            jp tk
            dw rt
            jp tk

; the tables, off the card (before anything else: the game's own reader does it)
rtabs:      xor a
            ld hl,R_BOOK
            ld de,(outp)
            ld d,a
            add hl,de               ; those of this output
            call read_unit
            ld hl,BUF
            ld de,RTAB
            ld bc,$800
            ldir
            ld de,RTAB+$800
            ld hl,RTAB
            ld bc,$800
.x:         ld a,(hl)
            xor $10
            ld (de),a
            inc hl
            inc de
            dec bc
            ld a,b
            or c
            jr nz,.x
            ret

; 64 bytes to HL (C = SPI, D = $FF), four to a look, the first asked for already and one more asked for at the end; and the copy to the screen
rgen:       ld de,RGEN
            ld b,16
.slot:      push bc
            ld hl,.s0
            ld bc,.s1-.s0
            ldir
            pop bc
            ld a,b                  ; (205 T, every fourth 201: that makes up for what comes between two sectors)
            and 3
            jr nz,.n
            dec de
.n:         djnz .slot
            dec de                  ; (its last NOP)
            ld a,$C9
            ld (de),a
; GENBLIT: words with POP HL / LD (nn),HL; a look every 207 T: a pulse, two words, the other.  BC = where they are ready, DE = the latch.  (rnb) looks in all
            ld hl,LWORDS
            ld (lwp),hl
            ld hl,GENBLIT
            ld de,VRAM
            ld b,0
            ld c,221                ; the time since the last look and fourteen
            ld ix,0                 ; IXH looks, IXL what comes yet before a look's second pulse
.word:      ld a,c
            cp 221
            jr c,.w1
            sub 207-18
            ld c,a
            ld (hl),$0A             ; LD A,(BC) / INC C / LD (DE),A
            inc hl
            ld (hl),$0C
            inc hl
            ld (hl),$12
            inc hl
            ld ixl,5
            inc ixh
.w1:        ld a,ixl
            or a
            jr z,.op
            dec a
            ld ixl,a
            jr nz,.op
            call .third
.op:        bit 0,b                 ; (B: the word is in HL already)
            jr nz,.put
            ld a,d
            cp HIGH(VRAM+PROWS*32)
            jr nz,.more
            ld a,e
            cp LOW(VRAM+PROWS*32)
            jr z,.bend
.more:      ld (hl),$E1             ; POP HL
            inc hl
            ld b,1
            ld a,10
            jr .w2
.put:       call .islog
            ld (hl),$22             ; LD (nn),HL
            inc hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            inc de
            inc de
            ld b,0
            ld a,16
.w2:        add a,c
            ld c,a
            jr .word
.bend:      ld a,ixl
            or a
            call nz,.third
            ld (hl),$C3
            inc hl
            ld (hl),LOW(reel.shown)
            inc hl
            ld (hl),HIGH(reel.shown)
            ld a,ixh
            ld (rnb),a
            ret
.islog:     ld a,e                  ; columns 10 to 21 of the table's rows
            and 31
            sub 10
            cp 12
            ret nc
            push hl
            ld h,d
            ld l,e
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            pop hl
            sub (VRAM/32&255)+8
            ret c                   ; (the rows over it)
            cp 5
            jr c,.isl
            sub 7
            ret c
.im:        sub 7
            jr nc,.im
            add a,7
            cp 5
            ret nc
.isl:       push de
            ex de,hl
            ld hl,(lwp)
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (lwp),hl
            ex de,hl
            pop de
            ret
.third:     ld (hl),$0A             ; LD A,(BC) / INC BC / LD (DE),A
            inc hl
            ld (hl),$03
            inc hl
            ld (hl),$12
            inc hl
            ld a,c
            add a,20
            ld c,a
            ret
.s0:        exx
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc b
            ld a,(bc)
            exx
            ini
            out (c),d               ; (every byte is asked for well before it is fetched: at least a NOP between the two, for cards that are no quicker)
            exx
            dec b
            nop
            nop
            inc l
            ld (de),a
            call z,rnext
            exx
            REPT 3
            ini
            out (c),d
            nop
            ENDR
.s1:

; Strip: HL its first unit, DE how many pictures, A: 1 it goes round and round, 2 it is the title's (panel, choice of a mile), 0 it ends.  C = somebody pressed fire
reel:       ld (rkind),a
            ld (ru0),hl
            ld (ru),hl
            ld (rn0),de
            ld (cn),de
            call rtabs
            ld a,(cssnow)
            or $08
            ld (LATCH),a
            call rgen
            call rswap
            ld hl,SRING
            ld de,SRING+1
            ld bc,SPAGES*256-1
            ld (hl),0               ; (at rest)
            ldir
            ld a,HIGH(SRING)+LEAD+1
            ld (rwp),a
            xor a
            ld (ropen),a
            ld (rsync),a
            ld (rcache),a
            ld (rlowf),a
            ld (sfxp+1),a
            ld a,(cssnow)
            call rbase
            ld (rtabat),a
            exx
            ld b,a
            ld hl,SRING
            ld de,0
            exx
            call rmute
; ---- a picture off the card
.next:      ld a,(ropen)
            or a
            jr z,.ask
            ld hl,(ru)              ; does another piece of the file begin here?
            srl h
            rr l
            jr c,.read
            call tk
            ex de,hl
            ld hl,(r_last)
            ld bc,6
            call tk
            add hl,bc
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            or a
            sbc hl,de
            jr nz,.read
            call rstop
.ask:       call tk
            ld hl,(ru)
            xor a
            call r_unit
            call tk
            ld a,$52
            call command
            ld a,1
            ld (ropen),a
.read:      call tk
            ld (savesp),sp
            ld hl,BUF
            call .sect
            call .sect0
            call .half
            call rlow               ; (now the beam is out of the picture, unless the card was slow)
            call .half
            call .sect2
            call rlow
            call rlet
            call .sect0
            call .qu
            call rlow
            call rlet
            call .qu
            call .half
            call .sect2
.low:       call tk                 ; what comes now goes where the last six rows are
            call rlow
            ld a,(rlowf)
            or a
            jr nz,.low
            call rlet               ; (a slow card is only here when the beam is out)
            call .sect0
            call .qu
            call rlet
            call .qu
            ld a,(rwp)
            ld h,a
            ld l,0
            call .qu
            call rlet
            call .qu
            out (c),d
            call rlet
            jr .have
; a sector: its mark; half of it, a quarter; its checksum (half of it has been asked for)
.sect:      call .sect0
            call .half
            call .half
.sect2:     out (c),d
            jp tk
.half:      call .qu
.qu:        call RGEN
            jp RGEN
.sect0:     call rtoken
            ret nc
            ld sp,(savesp)
            jp .bad
.bad:       ld hl,errors
            inc (hl)
            call rstop
            jp .next
; ---- what came with it
.have:      ld a,(rwp)
            ld h,a
            ld l,0
            ld b,(hl)               ; what belongs to the picture
            inc l                   ; (and is not to be heard: four short pulses a picture would be a buzz)
            ld c,(hl)
            dec l
            ld (hl),c
            inc a
            cp HIGH(SRING)+SPAGES
            jr c,.w1
            ld a,HIGH(SRING)
.w1:        ld (rwp),a
            call tk
            ld a,(rwp)              ; the page that is heard while this picture is seen
            sub LEAD+1
            cp HIGH(SRING)
            jr nc,.w2
            add a,SPAGES
.w2:        ld (rwant),a
            call tk
            ld a,b
            rrca
            sbc a,a
            and $10
            ld (css),a
            call tk
            ld a,(rkind)
            cp 2
            jr nz,.own
            ld a,b
            rrca
            rrca
            and 1
            ld (cinef),a
            call tk
            bit 4,b                 ; a new film: what does the panel say?
            jr z,.own
            ld a,b
            rlca
            rlca
            and 1
            call show_word
.own:       call tk
            ld hl,(ru)
            inc hl
            ld (ru),hl
            ld hl,(cn)
            dec hl
            ld (cn),hl
            call tk
            ld hl,(cn)
            ld a,h
            or l
            jr nz,.keys
            ld a,(rkind)
            or a
            jr z,.keys
            call rstop              ; round again
            ld hl,(ru0)
            ld (ru),hl
            ld hl,(rn0)
            ld (cn),hl
.keys:      call tk
            call rjoy
            call tk
            call controls
            call tk
            call rmute
            call rlog
            call tk
            call rpanel
; ---- the looks that fall into the copy, made ready
.ready:     call tk
            ld a,(css)
            call rbase
            ld (rbnew),a
            ld b,a
            ld a,(rwant)
            ld h,a
            ld l,SYNCAT-7
            ld de,RAW
            ld ixl,NRAW
.raw:
            include "look.asm"
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc e
            inc b
            ld a,(bc)
            ld (de),a
            inc de
            dec b
            inc l
            ds 6
            dec ixl
            jp nz,.raw
; ---- when is it due?
            call tk
            ld (savesp),sp
            ld de,(rlatch)
            ld a,(rwant)
            ld (rhl+1),a
            ld c,a
            ld a,(rpll)
            ld b,a
            call tk
            ld a,(rsync)
            or a
            jr z,.any
            exx
            ld a,(rwant)
            sub h
            exx
            jr z,.now
            jr nc,.w3
            add a,SPAGES
.w3:        cp SPAGES-3
            jp nc,.late             ; its time has gone by
            jr .wait
.now:       call tk
            exx                     ; (its field is running: early enough?)
            ld a,(rtabat)
            cp b
            ld a,l
            exx
            jp nz,.late
            cp SYNCAT-8
            jp nc,.late
.wait:                              ; until its page begins: 210 T a turn, but the first (rpll) of them 193, so that the sound keeps step with the screen
            include "look.asm"
            ld a,c
            exx
            cp h
            exx
            jr z,.soon
            ld a,b
            or a
            jr z,.p1
            dec b
            ds 8
            jr .wait
.p1:        ds 12
            jr .wait
.soon:      ld a,(LATCH)            ; the field has ended already: the sound is behind.  Put in step again, with the next picture
            rlca
            jr c,.edge
            xor a
            ld (rsync),a
            jp .late
.any:                    ; the first one: whenever the field ends
            include "look.asm"
            ld a,(LATCH)
            rlca
            jr nc,.any
.edge:
            include "look.asm"
            ld a,(LATCH)
            rlca
            jr nc,.go
            ds 16
            jr .edge
; ---- the field has ended: show it
.go:        ds 13
            call tk
            exx
            ld a,l
            exx
            sub SYNCAT-9         ; (two more looks come before the copy)
            cp 16
            jr c,.there
            ld a,8                  ; (out of step: put right)
.there:
            ld (rl),a
            ld c,a
            call tk
            ld a,(rnb)
            add a,c
            add a,SYNCAT-7
            ld (rhl),a
            ld a,c
            add a,a
            add a,LOW(RAW)
            ld c,a
            ld b,HIGH(RAW)
            call tk
            exx
            ld hl,(rhl)
            ld a,(rbnew)
            ld b,a
            exx
            ld a,(rlatch+1)         ; (with the sound off nothing else puts the colours out)
            or a
            jr nz,.snd
            ld a,(css)
            or $08
            ld (LATCH),a
.snd:       ds 6
            ld sp,BUF
            jp GENBLIT
.shown:     ld sp,(savesp)
            ex (sp),hl
            ex (sp),hl
            ex (sp),hl
            ex (sp),hl
            call tk
            ld a,(rbnew)
            ld (rtabat),a
            ld a,(css)
            ld (cssnow),a
            ld a,1
            ld (rsync),a
            ld (rlowf),a
            ld a,(rl)               ; the further behind the sound is, the more short turns next time
            ld c,a
            ld a,15
            sub c
            add a,a
            ld c,a
            add a,a
            add a,c
            ld (rpll),a
            xor a
            ld (rforce),a
            jr .done
.late:      ld hl,rforce            ; the first with the log on it takes long to draw: it is shown a little later
            ld a,(hl)
            or a
            jr z,.lost
            ld (hl),0
            call tk
            exx
            ld a,h
            exx
            inc a
            cp HIGH(SRING)+SPAGES
            jr c,.l1
            sub SPAGES
.l1:        ld (rwant),a
            jp .ready
.lost:      ld hl,rlate
            inc (hl)
.done:      call tk
            ld a,(cinef)
            cp 2
            jr nz,.fire
            call naming
            jr c,.out
            jr .more
.fire:      ld hl,okeys
            ld a,(pressed)
            and (hl)
            jr nz,.out
            call tk
            ld a,(rkind)
            cp 2
            call z,title_keys
.more:      call tk
            ld hl,(cn)
            ld a,h
            or l
            jp nz,.next
            call .off
            or a
            ret
.out:       call .off
            scf
            ret
; ---- everything as the game wants it
.off:       call rstop
            call rswap
            ld a,(cssnow)
            or $08
            ld (LATCH),a
            ld hl,$F700             ; silence
            ld b,8
.q:         ld (hl),a
            inc l
            djnz .q
            ld hl,tags
            ld b,8
.g:         ld (hl),255
            inc hl
            djnz .g
            ld hl,0
            ld (step),hl
            ld (step2),hl
            ld (half),hl
            ld a,$F7
            ld (page),a
            ld (page2),a
            ld (halfp),a
            ld (curp),a
            exx
            ld b,a
            ld de,0
            ld h,d
            ld l,e
            exx
            xor a
            ld (sfxp+1),a
            ld (fields),a
            ld (pend),a
            ld hl,BUF
            ld (bufat),hl
            jp gen_blit
; the tables for the colours A
rbase:      and $10
            ld a,HIGH(RTAB)
            ret z
            add a,8
            ret
; is the tune on?  If not, the looks go into the ROM
rmute:      ld a,(muson)
            ld de,LATCH
            or a
            jr nz,.on
            ld d,a
.on:        ld (rlatch),de
            exx
            ld de,(rlatch)
            exx
            jp tk

; Is the beam out of the picture?  The sound knows, it runs with the screen.  -> NC and A, how many looks ago it left it (in the second or third field of a picture)
rblank:     exx
            ld a,(rtabat)
            sub b
            cp $FE
            jr z,.one
            cp $FC
            jr z,.two
            cp $FA
            scf
            jr nz,.e
            ld a,l
            add a,59
            jr .e
.one:       ld a,l
            sub 113
            jr .e
.two:       ld a,l
            sub 197
.e:         exx
            ret
; The last six rows of the picture that is shown, as soon as the beam is out of it.  Keeps BC, DE, HL
rlow:       ld a,(rlowf)
            or a
            ret z
            call rblank
            ret c
            cp 86
            ret nc
            xor a
            ld (rlowf),a
            call tk
            push bc
            push de
            push hl
            ld hl,BUF+PROWS*32
            ld de,VRAM+PROWS*32
            ld ixl,(VROWS-PROWS)*32/6
.l:         exx
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc b
            ld a,(bc)
            exx
            ldi
            ldi
            exx
            dec b
            inc l
            ld (de),a
            call z,rnext
            exx
            REPT 4
            ldi
            ENDR
            ds 5
            dec ixl
            jp nz,.l
            pop hl
            pop de
            pop bc
            ret
; One letter of the panel, if there is one and the beam is out of the picture.  Keeps BC, DE, HL
rlet:       call tk
            ld a,(pan_c)
            inc a
            ret z
            call rblank
            ret c
            cp 90
            ret nc
            call tk
            push bc
            push de
            push hl
            ld hl,(rga)
            ld de,(pan_at)
            REPT 5
            call tk
            ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,$+3
            inc d
            ENDR
            pop hl
            pop de
            pop bc
            ld a,$FF
            ld (pan_c),a
            ret

; Wait for the start-of-data mark, a look every 184 T.  Keeps HL; -> C = SPI, D = $FF.  Carry = it does not come
rtoken:     ld ix,$3000
            ld d,$FF
            ld bc,SPI
.l:
            include "look.asm"
            out (c),d
            ds 4
            in a,(c)
            ds 3
            cp $FE
            jr z,.first             ; (NC)
            dec ix
            ld a,ixh
            or a
            jr nz,.l
            scf
            ret
.first:     out (c),d               ; the first byte is asked for
            ret
; End the read, if there is one, and wait until the card is ready
rstop:      ld a,(ropen)
            or a
            ret z
            xor a
            ld (ropen),a
            ld hl,0
            ld (r_lba),hl
            ld (r_lba+2),hl
            ld a,$4C
            call send
            ld b,10
.r:         call spi_in
            call tk
            djnz .r
            ld hl,$4000
.busy:      call spi_in
            inc a
            ret z
            call tk
            dec hl
            ld a,h
            or l
            jr nz,.busy
            ret

; joytest, sixteen looks a picture
rjoy:       ld a,(joyok)
            or a
            ret nz
            ld bc,(rjc)
            ld d,16
.l:         in a,($2C)
            and c
            ld c,a
            in a,($2E)
            or 15
            and c
            ld c,a
            call tk
            dec b
            dec d
            jr nz,.l
            ld (rjc),bc
            ld a,b
            or a
            ret nz
            ld a,c
            ld hl,$001F
            ld (rjc),hl
            cp l
            ret nz
            ld (joyok),a
            ret

; panel_find, without a rest longer than 200 T
rpanel:     ld a,(css)
            ld hl,pancss
            cp (hl)
            jr z,.same
            ld (hl),a
            ld hl,panhas
            ld b,8
.z:         ld a,$FF
            ld (hl),a
            inc hl
            ld (hl),a
            inc hl
            ld (hl),a
            inc hl
            ld (hl),a
            inc hl
            call tk
            djnz .z
            ld a,1
            ld (pannew),a
.same:      ld a,(pan_c)            ; (one that was not shown, with its picture)
            inc a
            ret nz
            ld a,(pannew)
            or a
            ret z
            call tk
            ld hl,panwant
            ld de,panhas
            ld b,32
.l:         ld a,(de)
            cp (hl)
            jr nz,.this
            inc hl
            inc de
            djnz .l2
            jr .l3
.l2:
            ld a,(de)
            cp (hl)
            jr nz,.this
            inc hl
            inc de
            call tk
            djnz .l
.l3:
            xor a
            ld (pannew),a
            ret
.this:      call tk
            call panel_find.this
            call tk
            ld a,(pan_c)            ; where the letter is in the font, worked out beforehand
            ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            call tk
            ld bc,font
            ld a,(css)
            or a
            jr z,.w0
            ld bc,font2
.w0:        add hl,bc
            ld (rga),hl
            ret

; The log: drawn once.  After that the copy to the screen leaves out the words it is written on
rlog:
            call tk
            ld a,(cinef)
            or a
            ld a,(rcache)
            jr nz,.on
            cp 2
            ld a,0
            ld (rcache),a
            ret nz
            ld e,$22                ; LD (nn),HL: the film is over
            jr .patch
.on:        or a
            jr z,.first
            dec a
            jr nz,.named
            ld a,2
            ld (rcache),a
            ld e,$2A                ; LD HL,(nn), as long, and nothing is written
            call .patch
            ld a,(cinef)
            cp 2
            ret nz
            call .line                ; but the name being put in changes
            ld hl,LWORDS+60-60
            ld de,60
.i:         add hl,de
            dec a
            jr nz,.i
            ld b,5
            ld e,$22
.r5:        push bc
            ld b,2
            call .p
            ld bc,8
            add hl,bc
            pop bc
            djnz .r5
            ret
.first:     inc a
            ld (rcache),a
            ld (rforce),a
            jp log_draw
.patch:     ld hl,LWORDS
            ld b,180
.p:         ld a,(hl)
            inc hl
            push hl
            ld h,(hl)
            ld l,a
            ld (hl),e
            pop hl
            inc hl
            call tk
            djnz .p
            ret
.line:      call .name
            ld b,0
.li:        inc b
            ld a,l
            or a
            ld a,b
            ret z
            ld a,l
            sub 6
            ld l,a
            jr .li
.name:      ld hl,(namep)
            ld a,(namei)
            ld c,a
            ld b,0
            or a
            sbc hl,bc
            ld bc,scores+3
            sbc hl,bc
            ret
.named:     ld a,(cinef)
            cp 2
            ret nz
            call .name
            ld a,l
            ld bc,scores+3
            add hl,bc
            push hl                 ; its first letter
            ld l,a
            ld de,BUF+15*32+10
.find:      ld a,l
            or a
            jr z,.at
            ld a,l
            sub 6
            ld l,a
            ld a,224
            call .down
            jr .find
.at:        pop hl
            ld b,3
.let:       ld a,(hl)
            inc hl
            push hl
            push bc
            call log_draw.here
            call glyph
            call tk
            pop bc
            pop hl
            djnz .let
            ret
.down:      add a,e
            ld e,a
            jr nc,.d1
            inc d
.d1:        jp tk

rkind:      db 0
rlatch:     dw LATCH
rlowf:      db 0                    ; the last six rows are not shown yet
rbnew:      db 0
rnb:        db 0
ru0:        dw 0
ru:         dw 0                    ; the unit that is read next
rn0:        dw 0
rwp:        db 0                    ; the page of the ring that is filled next
rwant:      db 0
rtabat:     db HIGH(RTAB)
ropen:      db 0                    ; the card is sending
rsync:      db 0
rcache:     db 0                    ; the log: 1 drawn, 2 left out of the copy
lwp:        dw 0
rforce:     db 0
rl:         db 0
rhl:        dw 0                    ; the sound's place after the copy
rpll:       db 0                    ; short turns to come
rlate:      db 0
rjc:        dw $001F
rga:        dw 0
