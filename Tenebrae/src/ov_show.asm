; =====================================================================
;  Everything that is shown with real sound: the opening, the title, the stories, pieces of the game, the endings.  Pictures and sound come off the card together.
;  HADAL's player (VZshmup_VZ300/src/reel.asm), loaded over the solid ground when it is wanted; it uses the drawings' place, which set_ark fills again.
;  A unit is a picture (55 rows of 32; the 56th stays dark), 32 bytes that belong to it (INFO, tools/show.py) and 256 bytes of sound.  A byte holds three looks at
;  the speaker, each 0 to 5: down, rest or up, and the tape socket low or high.  The page is gone through three times, with a table each, 768 looks a picture, one every
;  184 T.  (1.2 and 1.3 had three pulses a look, for an orchestra: 43 rows and 16.7 pictures a second were all that was left.  Six voices need one: tools/speaker.py.)
;  The sound is the clock.  It is LEAD pictures ahead on the card, so a slow answer of the card is not heard; a picture that comes too late is left out.
;  HL' the sound (H' the page in the ring)   B' the table for this third of the page, in the colours shown   DE' the latch   C' scratch
;  The card sends one picture after the other without being asked again (one CMD18), except where the file is broken.
; =====================================================================
            include "../build/main.inc"
RAW         equ $BF00               ; the looks that fall into the copy to the screen, ready to put out
SRING       equ $C000               ; 16 pages
RTAB        equ $D000               ; 0-2: byte -> latch, for each third; 4-6 in the other colours
RREAD       equ $D700               ; the read loop, up to $DF10
LEAD        equ 6
PROWS       equ VROWS-1
INFO        equ BUF+PROWS*32        ; colours (bit 7), the last page (6), the right half of the line (5); what the panel says (0, 1): 0 the title, 1 the letters that follow, 2 her numbers; 16 letters
SYNCAT      equ 48                  ; the look at which a new picture is shown
RAWLO       equ 40
RAWHI       equ 200
WPAD        equ 18
            org COLL
; What: A = 0 the opening, then the title's round; 1 the round from the title; 2 the opening once; 3 how it began; 4, 5, 6 the endings.
; -> A = 0 a new game (or it is over), 1 go on with the old one, 2 the test room
show:       ld l,a                  ; x 16
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,STRIPS
            add hl,de
            ld de,ru
            ld bc,10
            ldir
            xor a
            ld (rans),a
            ld (rmsg),a
            ld (musong),a
            ld (blp),a
            ld (cinef),a
            ld (ropen),a
            ld (rsync),a
            ld (rpll),a
            dec a
            ld (held),a
            ld (pan_c),a
            ld (pancss),a           ; (whatever stands there: all of it anew)
            ld a,(tuneoff)
            xor 1
            ld (muson),a
            ld a,(css)
            ld (cssnow),a
            ld a,(rkind)
            cp 2
            call z,score_make       ; an ending: her numbers, worked out beforehand
            ld a,(cssnow)
            ld (css),a
            or $08
            ld (LATCH),a
            call rtabs
            call rgen
            ld hl,VRAM+PROWS*32
            ld b,32
.dark:      ld (hl),$AA
            inc hl
            djnz .dark
            ld hl,SRING
            ld de,SRING+1
            ld bc,16*256-1
            ld (hl),43              ; (1 + 6 + 36: at rest)
            ldir
            ld a,HIGH(SRING)+LEAD+1
            ld (rwp),a
            exx
            ld hl,SRING
            ld de,LATCH
            ld a,(cssnow)
            rrca
            rrca
            add a,HIGH(RTAB)
            ld b,a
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
            ds 8
            ld hl,BUF
            ld a,4
.sector:    ld (rs),a
            ds 10
            call rtoken
            jr c,.bad
            call RREAD
            ld a,(rs)
            dec a
            jr nz,.half
            ld a,(rwp)              ; the last 256 are the sound
            ld h,a
            ld l,0
.half:      ld bc,SPI
            call RREAD
            ld bc,SPI
            out (c),d               ; its checksum
            ds 4
            out (c),d
            ds 9
            call tk                 ; (the NOPs here and there make 184 T of the time between two looks: tests/sound.py)
            ld a,(rs)
            dec a
            jr nz,.sector
            jr .have
.bad:       ld hl,errors
            inc (hl)
            call rstop
            jp .next
; ---- what came with it
.have:      ds 19
            call tk
            ld a,(rwp)
            inc a
            cp HIGH(SRING)+16
            jr nz,.w1
            ld a,HIGH(SRING)
.w1:        ld (rwp),a
            sub LEAD+1              ; the page that is heard while this picture is seen
            cp HIGH(SRING)
            jr nc,.w2
            add a,16
.w2:        ld (rwant),a
            ds 5
            call tk
            ld a,(INFO)
            ld b,a
            rlca                    ; colours
            sbc a,a
            and $10
            ld (css),a
            ld a,b
            rlca
            rlca
            and 1
            ld (cinef),a
            ds 9
            call tk
            ld a,b
            and 3
            ld (rmsg),a
            ld a,b
            rrca
            and 16
            ld (rhalf),a
            ds 15
.own:       call tk
            ds 4
            ld hl,(ru)
            inc hl
            ld (ru),hl
            ld hl,(cn)
            dec hl
            ld (cn),hl
            ld a,h
            or l
            call z,round
.keys:      call tk
            call rjoy
            ds 15
            call tk
            call rkeys
            call rmute
            call saying
            call rpanel
; ---- the looks that fall into the copy, made ready
            call tk
            ld a,(css)
            rrca
            rrca
            add a,HIGH(RTAB)
            ld (rtabat),a
            ld b,a
            ld a,(rwant)
            ld h,a
            ld l,RAWLO
            ld de,RAW+RAWLO
            ds 13
.raw:       exx
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc l
            call z,rnext
            exx
            REPT 4
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc l
            inc e
            ENDR
            nop
            ld a,e
            cp RAWHI
            jp nz,.raw
; ---- when is it due?
            call tk
            ld a,(rsync)
            or a
            jp z,.any
            ds 8
            exx
            ld a,(rwant)
            sub h
            exx
            and 15
            jr z,.now
            cp 9
            jp nc,.late
            jr .wait
.now:       exx
            ld a,b
            and 3
            ld a,l
            exx
            jp nz,.late
            cp SYNCAT-7
            jp nc,.late
.wait:      exx                     ; until its page begins: 184 T a turn, or 6 more or less, to keep the sound in step with the screen
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc l
            call z,rnext
            ld a,(rwant)
            cp h
            exx
            jr z,.page
            ld a,(rpll)
            or a
            jr z,.p1
.p1:        ds WPAD
            ld a,0
            jr .wait
.page:      exx
            ld a,b
            and 3
            ld a,l
            exx
            jp nz,.late             ; (cannot be)
            cp SYNCAT-24
            jr nc,.soon
            ds 14
            jr .wait
.soon:      ds 7
            ld a,(LATCH)            ; the field has ended already: the sound is behind.  Put in step again, with the next picture
            rlca
            jr c,.edge
            xor a
            ld (rsync),a
            jp .late
.any:       ld a,(LATCH)            ; the first one: whenever the field ends
            rlca
            call tk
            jr nc,.any
.edge:      exx
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc l
            call z,rnext
            exx
            ld a,(LATCH)
            rlca
            jr nc,.go
            ds 26
            jr .edge
; ---- the field has ended: show it
.go:        exx
            ld a,l
            exx
            ld (rl),a
            sub SYNCAT-7
            cp 19
            jr c,.there
            ld a,SYNCAT           ; (out of step: put right)
            ld (rl),a
.there:     ld a,(rl)
            ld c,a
            ld b,HIGH(RAW)
            ld de,(rlatch)
            ld (savesp),sp
            ld sp,BUF
            jp GENBLIT
.shown:     ld sp,(savesp)
            ld a,c
            exx
            ld l,a
            ld a,(rwant)
            ld h,a
            ld a,(rtabat)
            ld b,a
            exx
            call tk
            ld a,(pan_c)            ; one letter of the panel, first of all: the blanking is soon over.  A look every 184 T here too
            inc a
            jr z,.none
            ld hl,(rga)
            ld de,(pan_at)
            ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,.gw1
            inc d
.gw1:
            nop
            call tk
            ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,.gw2
            inc d
.gw2:
            ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,.gw3
            inc d
.gw3:
            ds 5
            call tk
            ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,.gw4
            inc d
.gw4:
            ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,32
            ld e,a
            jr nc,.gw5
            inc d
.gw5:
            ld a,$FF
            ld (pan_c),a
            jr .set
.none:      ds 21
.set:       call tk
            ld a,1
            ld (rsync),a
            ld a,(css)
            ld (cssnow),a
            ld a,(rlatch+1)         ; muted, the looks do not set the colours
            or a
            jr z,.mut
            ds 7
            jr .nopan
.mut:       ld a,(css)
            or 8
            ld (LATCH),a
.nopan:     call tk
            ld a,(rl)
            cp SYNCAT+1
            sbc a,a
            ds 16
            ld (rpll),a             ; NZ the sound is behind: shorter turns
            jr .done
.late:      ld hl,rlate
            inc (hl)
.done:      call tk
            call asked_             ; A = 0: on with it
            or a
            jr nz,.out
            ds 14
            call tk
            ld hl,(cn)
            ld a,h
            or l
            jp nz,.next
.out:       ld a,(rans)
; ---- everything as the game wants it
            push af
            call rstop
            ld a,(cssnow)
            ld (css),a
            or $09
            ld (LATCH),a
            call snd_reset
            ld hl,0
            ld (step),hl
            ld (stepb),hl
            ld (stepc),hl
            ld a,$C9
            ld (tickv),a
            xor a
            ld (sfxp+1),a
            ld (fields),a
            ld (pend),a
            ld hl,BUF
            ld (bufat),hl
            ld a,$FF                ; (what was pressed is still held down)
            ld (held),a
            xor a
            ld (pressed),a
            ld (jbuf),a
            call gen_blit
            pop af
            ret

; one look, wherever it is due.  Uses A
tk:         exx
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc l
            call z,rnext
            exx
            ret
TKLEN       equ 9                   ; (so much of it is copied into the read loop and the like)
rnext:      inc b                   ; the page once more, for its next two bits
            ld a,b
            and 3
            cp 3
            ret nz
            dec b
            dec b
            dec b
            inc h                   ; the next page
            ld a,h
            cp HIGH(SRING)+16
            jr nz,.r
            ld h,HIGH(SRING)
.r:         ld a,(rwp)              ; nothing has come yet: the last one again
            cp h
            ret nz
            dec h
            ld a,h
            cp HIGH(SRING)-1
            ret nz
            ld h,HIGH(SRING)+15
            ret

; the tables, off the card: a unit for the speaker, one for the tape socket, one for both (tools/speaker.py, tables)
rtabs:      ld a,(sndout)
            add a,LOW(SHOWU+2)
            ld l,a
            ld a,HIGH(SHOWU+2)
            adc a,0
            ld h,a
            xor a
            ld de,RTAB
            ld b,1
            call r_load
            jr c,rtabs
            ld hl,RTAB
            ld de,RTAB+$400
            ld bc,$300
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
; is the tune on?  If not, the looks go into the ROM
rmute:      ld a,(muson)
            ld de,LATCH
            or a
            jr nz,.on
            ld d,a
.on:        ld (rlatch),de
            call tk
            exx
            ld de,(rlatch)
            exx
            ret

; 256 bytes to HL (C = SPI, D = $FF), a look before every fifth (or fourth, for a slower card); and the copy to the screen, a look before every 6 or 7 words
rgen:       ld de,RREAD
            ld a,(rmode)
            or a
            ld a,51
            jr z,.slot
            ld a,64
.slot:      push af
            call .tick
            ld a,(rmode)
            or a
            ld b,5
            ld hl,.b0
            jr nz,.slow
            pop af                  ; (183 T; every fourth has four more, so that all in all it is 184)
            push af
            and 3
            jr nz,.by
            ld (de),a
            inc de
            jr .by
.slow:      xor a
            ld (de),a
            inc de
            ld (de),a
            inc de
            ld (de),a
            inc de
            ld b,4
            ld hl,.b1
.by:        push bc
            push hl
            ld c,(hl)
            ld b,0
            inc hl
            ldir
            pop hl
            pop bc
            djnz .by
            pop af
            dec a
            jr nz,.slot
            ld a,(rmode)
            or a
            jr nz,.rend
            call .tick
            ld hl,.b0+1
            ld bc,4
            ldir
.rend:      ld a,$C9
            ld (de),a
            ld hl,GENBLIT
            ld de,VRAM
            ld b,0
            ld c,170                ; the time since the last look and ten: one is put in where it is nearest to 184 T, between POP and LD too
.word:      ld a,c
            cp 170
            jr c,.w1
            sub 166
            ld c,a
            ld (hl),$0A             ; LD A,(BC) / INC C / LD (DE),A
            inc hl
            ld (hl),$0C
            inc hl
            ld (hl),$12
            inc hl
.w1:        bit 0,b                 ; (B: the word is in HL already)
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
.put:       ld (hl),$22             ; LD (nn),HL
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
.bend:      ld (hl),$C3
            inc hl
            ld (hl),LOW(show.shown)
            inc hl
            ld (hl),HIGH(show.shown)
            ret
.tick:      ld hl,tk
            ld bc,TKLEN
            ldir
            ret
.b0:        db 4,$ED,$51,$ED,$A2    ; OUT (C),D / INI
.b1:        db 5,$ED,$51,$00,$ED,$A2

; Wait for the start-of-data mark, a look every 177 T.  Keeps HL; -> C = SPI, D = $FF.  Carry = it does not come
rtoken:     ld ix,$3000
            ld d,$FF
            ld bc,SPI
.l:         exx
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc l
            call z,rnext
            exx
            out (c),d
            ds 4
            in a,(c)
            cp $FE
            jr z,.now
            dec ix
            ld a,ixh
            or a
            jr z,.no
            out (c),d
            ds 4
            in a,(c)
            cp $FE
            jr nz,.l
            ret
.now:       ds 12
            ret                     ; (NC)
.no:        scf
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

; joytest, eight looks a picture
rjoy:       ld a,(joyok)
            or a
            ret nz
            ld bc,(rjc)
            ld d,8
.l:         in a,($2C)
            and c
            ld c,a
            in a,($2E)
            or 15
            and c
            ld c,a
            ds 12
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

; the keys, as in main.asm, but never longer than a look or two without one
rkeys:      ld e,0
            ld a,($68EF)
            bit 5,a                 ; M
            jr nz,.k1
            set 2,e
.k1:        bit 3,a                 ; ,
            jr nz,.k2
            set 3,e
.k2:        bit 4,a                 ; SPACE
            jr nz,.k3
            set 5,e
.k3:        call tk
            ld a,($68FE)
            bit 4,a                 ; Q
            jr nz,.k3b
            set 0,e
.k3b:       bit 1,a                 ; W: her other weapon
            jr nz,.kw
            set 6,e
.kw:        bit 3,a                 ; E
            jr nz,.k4
            set 7,e
.k4:        ds 9
            call tk
            ld a,($68FD)
            bit 4,a                 ; A
            jr nz,.k5
            set 1,e
.k5:        bit 1,a                 ; S (tk needs A: so not before this)
            jr nz,.k6
            set 4,e
.k6:        ds 12
            call tk
            ld a,(joyok)
            or a
            jr nz,.k6j
            ds 17
            jr .k7
.k6j:       in a,($2C)              ; joystick 1 (active low)
            cpl
            and 15
            or e
            ld e,a
            in a,($2E)
            cpl
            and 16                  ; (not $2C's as well: there both buttons are the same bit, and a jump would strike)
            or e
            ld e,a
            in a,($2D)              ; its second button: jump
            cpl
            and 16
            add a,a
            or e
            ld e,a
.k7:        call tk
            ld a,($68FE)            ; T: the tune, on or off
            cpl
            and 1
            ld hl,keyt
            cp (hl)
            ld (hl),a
            jr z,.k8
            jr c,.k8
            ld hl,tuneoff
            xor (hl)
            ld (hl),a
            xor 1
            ld (muson),a
.k8:        ds 11
            call tk
            ld a,($68BF)            ; O: where the sound goes
            rrca
            cpl
            and 1
            ld hl,rowas
            ld c,(hl)
            ld (hl),a
            ld a,c
            cpl
            and (hl)
            ld (rokey),a
            ds 7
            call tk
            ld a,(held)
            cpl
            and e
            ld (pressed),a
            ld a,e
            ld (held),a
            ret

; Sixteen letters, one half of the line: as they should be -> panwant
saying:     ds 13
            call tk
            ld a,(rhalf)
            ld c,a
            ld b,0
            ld a,(rmsg)
            ld hl,INFO+1
            dec a
            jr z,.set
            ld hl,scline
            dec a
            jr z,.add
            ld hl,INFO+1            ; the title: PRESS FIRE, or the two that can be chosen, marked
            ld a,(saved)
            or a
            jr z,.set
            call tk
            ld hl,MENU
            ld a,(choice)
            or a
            jr z,.add
            ld hl,MENU+32
.add:       add hl,bc
.set:       ex de,hl
            ld hl,panwant
            add hl,bc
            ex de,hl
            ld a,4
.c:         ld (rs),a
            call tk
            ldi
            ldi
            ldi
            ldi
            ld a,(rs)
            dec a
            jr nz,.c
            ret
; The first of them that is not there yet: where it goes, where it is in the font
rpanel:     call tk
            ld a,(css)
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
.same:      ld a,(pan_c)            ; (one that was not shown, with its picture)
            inc a
            ret nz
            ld a,(rhalf)
            ld c,a
            ld b,a
            add a,LOW(panhas)
            ld e,a
            ld a,HIGH(panhas)
            adc a,0
            ld d,a
            call tk
            ld a,b
            add a,LOW(panwant)
            ld l,a
            ld a,HIGH(panwant)
            adc a,0
            ld h,a
            ld b,16
            ds 6
.l:         ld a,(de)
            cp (hl)
            jr nz,.this
            inc hl
            inc de
            inc c
            bit 0,b
            call z,tk
            djnz .l
            ret
.this:      ld a,(hl)
            ld (de),a
            ld (pan_c),a
            ld l,c
            ld h,0
            ld de,VRAM+58*32
            add hl,de
            ld (pan_at),hl
            call tk
            ld a,(pan_c)            ; where the letter is in the font, worked out beforehand
            ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            ld a,(css)
            or a
            jr z,.w0
            ld bc,font2
.w0:        add hl,bc
            ld (rga),hl
            ret


; The end of the strip: where does it go on?  (Nowhere: then it is over)
round:      ld hl,(rb)
            ld a,h
            or l
            ret z
; There
jump:       call rstop
            ld hl,(rb)
            ld (ru),hl
            ld hl,(rn)
            ld (cn),hl
            ret
; What do the keys say?  -> A = 0 go on, else it is over, and (rans) the answer
asked_:     ld a,(pressed)
            ld b,a
            ld a,(rkind)
            or a
            jr z,.once
            dec a
            jr nz,.ending
            ds 10
            call tk
            ld a,(rmsg)             ; the title's round: is it the title?
            or a
            jr z,.title
            ld a,b
            or a
            ret z
            call jump               ; any key: to the title
            xor a
            ret
.once:      ld a,b
            and $B0
            ret
.ending:    call tk
            ld a,b
            and $B0
            ret z
            ld a,(cinef)            ; the last page?  Then it is over.  Else to that
            or a
            ret nz
            call jump
            xor a
            ret
.title:     ds 19
            call tk
            ld a,(rokey)
            or a
            ld a,3
            jr nz,.is
            ds 18
            call tk
            ld a,b
            or a
            ret z
            push bc
            call secret             ; (tester.asm)
            pop bc
            ld a,2
            jr z,.is
            call tk
            ld a,b
            and $30
            jr z,.which
            ld a,(choice)
            xor 1
            ld hl,saved
            and (hl)
.is:        ld (rans),a
            ld a,1
            ret
.which:     call tk
            ld a,b
            and 15
            ret z
            ld a,(saved)
            ld hl,choice
            xor (hl)
            ld (hl),a
            xor a
            ret
; Her numbers, for the last page of an ending
score_make: ld hl,seen
            ld ix,SQUARES
            call percent
            push af
            call percent
            pop bc
            add a,b
            ld hl,scline+SCAT+2
            call .num
            call count_got
            ld a,c
            ld hl,scline+SCTH+1
            call .num
            ld a,(level)
            inc a
            ld hl,scline+SCLV+1
.num:       ld c,-1                 ; A in figures, the last of them at HL
.d:         inc c
            sub 10
            jr nc,.d
            add a,10
            ld (hl),a
            dec hl
            ld a,c
            or a
            jr nz,.num
            ret
; How many things -> C
count_got:  ld hl,items_got
            ld de,ALLOF
            ld b,24
            ld c,0
.l:         ld a,(de)
            and (hl)
            inc hl
            inc de
.b:         add a,a
            jr nc,.n
            inc c
.n:         or a
            jr nz,.b
            djnz .l
            ret
            include "pages.asm"

ru:         dw 0                    ; ---- as in STRIPS: the unit that is read next
cn:         dw 0                    ; how many are left
rb:         dw 0                    ; where it goes on at its end (0: nowhere)
rn:         dw 0                    ; and how many there are from there
rkind:      db 0                    ; 0 once, 1 the title's round, 2 an ending
rcss:       db 0
rans:       db 0
rmsg:       db 0
rhalf:      db 0
rokey:      db 0                    ; O has just been pressed
rowas:      db 1
rlatch:     dw LATCH
cinef:      db 0
cssnow:     db 0
rwp:        db 0                    ; the page of the ring that is filled next
rwant:      db 0
rtabat:     db 0
ropen:      db 0                    ; the card is sending
rsync:      db 0
rs:         db 0
rl:         db 0
rpll:       db 0
rlate:      db 0
rjc:        dw $001F
rga:        dw 0
            include "../build/show.inc"
showend:
