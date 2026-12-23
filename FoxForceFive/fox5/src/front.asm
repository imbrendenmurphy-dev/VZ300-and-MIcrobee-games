; The pages between flights: which stage, how it went, the score table, initials.  Uses the engine's lettering and controls.
; g_mode  0 the film has ended: fly a demo, show the scores   1 somebody pressed fire: a new game   2 fly stage (g_stage)
;         3 the game is over: initials?
engine_on:  ld a,(g_mode)
            or a
            jr z,m_demo
            dec a
            jp z,m_new
            dec a
            jp z,m_stage
            jp m_over

; ---------------------------------------------------------------- nobody there
m_demo:     ld hl,g_demo
            ld a,(hl)
            inc a
            cp 7
            jr c,.k
            xor a
.k:         ld (hl),a
            inc a
            ld (g_stage),a
            ld a,1
            ld (demo),a
            call new_game
            call fly_stage
            ld a,(pressed)
            and 16
            jp nz,m_new
            xor a                   ; the scores, then the film again
            jp show_tales

new_game:   ld a,3
            ld (g_lives),a
            ld hl,g_score
            ld b,6
            xor a
.z:         ld (hl),a
            inc hl
            djnz .z
            ret

;---------------------------------------------------------------- a new game: from the start, or any stage reached before
m_new:      xor a
            ld (demo),a
            call new_game
            ld a,1
            ld (g_stage),a
            ld a,(scbuf+8)
            cp 2
            jr c,.go
            call live_on
            ld hl,900               ; pictures before it goes on by itself
.frame:     push hl
            call live_pic
            ld hl,BUF+12*32+2
            ld bc,$1C1C             ; rows, cells
            call box
            ld hl,t_from
            ld de,BUF+15*32+9
            call print
            ld a,(g_stage)
            ld de,BUF+22*32+4
            call glyph2
            ld hl,s_blank
            ld de,BUF+25*32+7
            push de
            call print
            call stage_name
            pop de
            inc de
            call print
            ld hl,t_pick
            ld de,BUF+34*32+4
            call print
.key:       call live_show
            pop hl
            dec hl
            ld a,h
            or l
            jr z,.go
            ld a,(pressed)
            ld b,a
            bit 4,a
            jr nz,.go
            and 12
            jr z,.frame
            push hl
            ld hl,g_stage
            ld a,(hl)
            bit 2,b
            jr nz,.less
            ld c,a
            ld a,(scbuf+8)
            cp c
            jr z,.same
            inc (hl)
            jr .moved
.less:      dec a
            jr z,.same
            ld (hl),a
.moved:     ld a,9
            call sfx
.same:      pop hl
            jr .frame
.go:        call quiet              ; (live_show has asked for a picture)
            ld a,4
            call sfx
            ld a,(g_stage)
            cp 1
            jr nz,m_stage
            ld a,C_LAUNCH
            jp go_film

; ---------------------------------------------------------------- one stage
m_stage:    xor a
            ld (demo),a
            call fly_stage          ; C = the last ship is gone
            jr c,.lost
            call tally
            ld hl,g_stage
            ld a,(hl)
            inc (hl)
            push af
            ld hl,scbuf+8           ; the furthest yet?
            inc a
            cp 8
            jr nc,.nf
            cp (hl)
            jr c,.nf
            jr z,.nf
            ld (hl),a
            call sc_save
.nf:        pop af                  ; the cutscene after stage n is clip n
            ld (r_next),a
            ld a,C_TALLY
            jp go_film
.lost:      ld a,C_LOST
            jp go_film

; ---------------------------------------------------------------- how the stage went
; The page itself is film (tools/cuts.py: tally).  Here the sums are done and written out as a list for the player (SCRIPT):
; at which picture, which cells of the screen get which bytes.  The times are the film's: its sounds are at the same pictures.
tally:      ld hl,SCRIPT
            ld (sout),hl
            ld b,6
            call chunk
            call stage_name
            ld de,cellbuf           ; 12 cells
            ld b,12
.nm:        ld a,(hl)
            cp $FF
            jr z,.sp
            inc hl
            jr .put
.sp:        ld a,10                 ; a space
.put:       ld (de),a
            inc de
            djnz .nm
            ld hl,cellbuf
            ld de,VRAM+14*32+2
            ld b,6
            call cells
            call chend
            ; ---- hits: up to what they were in 16 steps
            ld b,36
            call chunk
            xor a
            ld (acc),a
            ld l,a
            ld h,a
            ld (num),hl
            ld b,16
.hit:       push bc
            ld de,(g_kills)
            ld bc,(num)             ; num counts sixteenths
            ex de,hl
            add hl,bc
            ld (num),hl
            ld b,4
.d16:       srl h
            rr l
            djnz .d16
            call three
            ld de,VRAM+22*32+8
            ld b,2
            call cells
            pop bc
            djnz .hit
            ld hl,(g_total)
            call three
            ld de,VRAM+22*32+16
            ld b,2
            call cells
            call chend
            ; ---- the bonus: 100 for every percent
            ld bc,100*256           ; kills x 100 / total, by steps
            ld hl,0
.p:         ld de,(g_kills)
            add hl,de
            ld de,(g_total)
            ld a,d
            or e
            jr z,.nop
.q:         or a
            sbc hl,de
            jr c,.qr
            inc c
            jr .q
.qr:        add hl,de
            djnz .p
.nop:       ld a,c
            cp 101
            jr c,.pc
            ld a,100
.pc:        ld (pct),a
            ld b,72
            call chunk
            ld hl,0
            call bonus
            ld b,3
            call cells
            call scoreout
            ld b,3
            call cells
            call chend
            ld b,84                 ; it runs into the score: 24 steps
            call chunk
            xor a
            ld (acc),a
            ld l,a
            ld h,a
            ld (num),hl
            ld b,24
.run:       push bc
            ld a,(pct)
            ld hl,acc
            add a,(hl)
            ld b,0
.tw:        cp 24
            jr c,.tw1
            sub 24
            inc b
            jr .tw
.tw1:       ld (hl),a
            ld a,b
            or a
            jr z,.none
            ld l,b
            ld h,0
            ld de,(num)
            add hl,de
            ld (num),hl
            call add_points
.none:      ld hl,(num)
            call bonus
            ld b,2
            call cells
            call scoreout
            ld b,2
            call cells
            pop bc
            djnz .run
            call chend
            ; ---- not a ship lost
            ld b,144
            call chunk
            ld a,(g_lost)
            or a
            jr nz,.ls
            ld hl,50
            call bonus
            ld de,VRAM+38*32+8
            ld b,3
            call cells
            ld b,5
.cl:        push bc
            ld b,10
            call add_points
            call scoreout
            ld b,2
            call cells
            pop bc
            djnz .cl
            jr .lsd
.ls:        ld hl,0
            call bonus
            ld de,VRAM+38*32+8
            ld b,3
            call cells
.lsd:       call chend
            ; ---- the rank, 8 cells by 12 rows
            ld b,168
            call chunk
            ld a,(pct)
            ld hl,RANKS
            ld de,96
            cp 50
            jr c,.r
            add hl,de
            cp 80
            jr c,.r
            add hl,de
.r:         ld de,VRAM+46*32+22
            ld c,12
.rr:        ld b,4
.rw:        push bc
            ld b,(hl)
            inc hl
            ld c,(hl)
            inc hl
            call op
            inc de
            inc de
            pop bc
            djnz .rw
            ld a,e
            add a,24
            ld e,a
            jr nc,.rc
            inc d
.rc:        dec c
            jr nz,.rr
            call chend
            ; ---- a ship for every stage, up to five
            ld a,(g_stage)
            cp 7
            jr z,.five
            ld hl,g_lives
            ld a,(hl)
            cp 5
            jr nc,.five
            inc (hl)
            ld b,192
            call chunk
            ld hl,t_extra
            ld de,VRAM+55*32+2
            ld b,7
            call cells
            call chend
.five:
; the list ends
sdone:      ld hl,(sout)
            ld (hl),255
            inc hl
            ld de,(sout)
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld b,40
.z:         ld (hl),LOW(DUMMY)      ; harmless, should it ever be read
            inc hl
            ld (hl),HIGH(DUMMY)
            inc hl
            djnz .z
            ret

; a part of the list begins: from picture B on
chunk:      ld hl,(sout)
            ld (hl),b
            inc hl
            ld (chdr),hl
            inc hl
            inc hl
            ld (sout),hl
            xor a
            ld (ops),a
            ret
; and ends: whole pictures, 10 pairs each
chend:      ld a,(ops)
            or a
            jr z,.full
            ld de,DUMMY
            ld bc,0
            call op
            jr chend
.full:      ld hl,(chdr)
            ld de,(sout)
            ld (hl),e
            inc hl
            ld (hl),d
            ret
; B, C -> the cells at DE and DE + 1.  Keeps HL, DE
op:         push hl
            ld hl,(sout)
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),b
            inc hl
            ld (hl),c
            inc hl
            ld (sout),hl
            ld hl,ops
            inc (hl)
            ld a,(hl)
            cp 10
            jr nz,.k
            ld (hl),0
.k:         pop hl
            ret
; B pairs of letters at HL to DE, in (scol)'s colour.  HL and DE move on
cells:      ld (scr),de
.pair:      push bc
            ld a,(hl)
            inc hl
            ld c,(hl)
            inc hl
            push hl
            call .font
            push hl
            ld a,c
            call .font
            pop de                  ; DE the left one's rows, HL the right one's
            ld b,5
.r:         push bc
            ld a,(scol)
            ld b,a
            and (hl)
            ld c,a
            inc hl
            ld a,(de)
            and b
            ld b,a
            inc de
            push de
            ld de,(scr)
            call op
            ld a,e
            add a,32
            ld e,a
            jr nc,.n
            inc d
.n:         ld (scr),de
            pop de
            pop bc
            djnz .r
            ld hl,(scr)
            ld de,2-160
            add hl,de
            ld (scr),hl
            pop hl
            pop bc
            djnz .pair
            ld de,(scr)
            ret
.font:      ld l,a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            ld de,FONT
            add hl,de
            ret
; HL (0-999) -> three digits and a space at cellbuf, HL = cellbuf
three:      ld de,cellbuf
            ld bc,100
            call .d
            ld bc,10
            call .d
            ld a,l
            ld (de),a
            inc de
            ld a,10
            ld (de),a
            ld hl,cellbuf
            ret
.d:         xor a
.t:         or a
            sbc hl,bc
            jr c,.u
            inc a
            jr .t
.u:         add hl,bc
            ld (de),a
            inc de
            ret
; HL hundred -> five digits and a space, DE = the bonus's window
bonus:      call three
            xor a
            ld (cellbuf+3),a
            ld (cellbuf+4),a
            ld a,10
            ld (cellbuf+5),a
            ld de,VRAM+30*32+8
            ret
scoreout:   ld hl,g_score
            ld de,VRAM+46*32+8
            ret

; ---------------------------------------------------------------- the end of a game
m_over:     ld hl,scbuf+9           ; good enough for the table?
            ld b,8
            ld c,0
.f:         push hl
            push bc
            inc hl
            inc hl
            inc hl
            ld de,g_score
            ld b,6
.c:         ld a,(de)
            cp (hl)
            jr c,.less
            jr nz,.more
            inc hl
            inc de
            djnz .c
.less:      pop bc
            pop hl
            ld de,10
            add hl,de
            inc c
            djnz .f
            jr .page
.more:      pop bc
            ld a,c
            ld (myline),a
            pop hl
            ; ---- make room: B entries from here to the end
            push hl
            dec b
            jr z,.last
            ld a,b                  ; bytes = 10 x B
            add a,a
            ld c,a
            add a,a
            add a,a
            add a,c
            ld c,a
            ld b,0
            ld hl,scbuf+9+69
            ld de,scbuf+9+79
            lddr
.last:      pop hl
            push hl
            inc hl
            inc hl
            inc hl
            ex de,hl
            ld hl,g_score
            ld bc,6
            ldir
            ld a,(g_stage)
            cp 8
            jr c,.s
            ld a,8                  ; 8 = to the end
.s:         ld (de),a
            pop hl
            call initials
            call quiet
            call sc_save
            ld a,(myline)           ; that line shines
            jr show_tales
.page:      xor a
; ---------------------------------------------------------------- FOX TALES, line A shining: film again (tools/cuts.py: tales), the table written into it
show_tales: push af
            xor a
            ld (r_next),a
            call use_set
            ld hl,SCRIPT
            ld (sout),hl
            xor a
.l:         push af                 ; a line every eighth picture
            add a,a
            add a,a
            add a,a
            add a,14
            ld b,a
            pop af
            push af
            call line
            pop af
            inc a
            cp 8
            jr nz,.l
            pop af
            ld c,a
            ld b,84                 ; and one of them goes on and off with the beat
.b:         push bc
            ld a,b                  ; (84, 96, 108 ...: every other one is green)
            sub 84
            rrca
            rrca
            and 1
            ld hl,yellow
            jr nz,.y
            inc hl
.y:         ld a,(hl)
            ld (scol),a
            ld a,c
            call line
            ld a,$FF
            ld (scol),a
            pop bc
            ld a,b
            add a,12
            ld b,a
            cp 229
            jr c,.b
            call sdone
            ld a,C_TALES
            jp go_film
yellow:     db $FF,$AA
; line A of the table, from picture B on
line:       push af
            call chunk
            pop af
            ld l,a
            ld h,0
            add hl,hl
            ld d,h
            ld e,l                  ; x 2
            add hl,hl
            add hl,hl
            add hl,de               ; x 10
            ld bc,scbuf+9
            add hl,bc
            push de
            ld de,cellbuf
            ld bc,3
            ldir
            ld a,10
            ld (de),a
            inc de
            ld bc,6
            ldir
            ld (de),a
            inc de
            ld (de),a
            inc de
            ld a,(hl)
            ld hl,t_home
            cp 8
            jr nc,.h
            ld (cellbuf+15),a
            ld a,10
            ld (cellbuf+14),a
            ld a,L_A+18             ; ST n
            ld (de),a
            inc de
            inc a
            ld (de),a
            jr .w
.h:         ld bc,4
            ldir
.w:         pop hl                  ; x 2 -> 6 rows a line
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            add hl,hl               ; x 192: 6 rows of 32
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,VRAM+14*32+4
            add hl,de
            ex de,hl
            ld hl,cellbuf
            ld b,8
            call cells
            jp chend

; three letters into (HL), over the moving stars
initials:   push hl
            pop ix
            ld a,L_A
            ld (ix+0),a
            ld (ix+1),a
            ld (ix+2),a
            push ix
            call live_on
            pop hl
            ld (inhl),hl
            xor a
            ld (inat),a
            ld hl,1500              ; a minute
.frame:     push hl
            call live_pic
            ld hl,BUF+8*32+2
            ld bc,$241C
            call box
            ld hl,t_name
            ld de,BUF+11*32+4
            call print
            ld hl,t_pick2
            ld de,BUF+37*32+3
            call print
            ld hl,(inhl)
            ld de,BUF+20*32+10
            ld b,0
.l:         push bc
            push hl
            push de
            ld a,(inat)             ; the one being chosen goes on and off
            cp b
            jr nz,.on
            ld a,(blink)
            and 8
            jr z,.off
.on:        ld a,(hl)
            call glyph2
.off:       pop de
            pop hl
            pop bc
            push bc
            push hl
            push de
            ld a,(inat)
            cp b
            jr nz,.nl
            ld hl,11*32             ; and has a line under it
            add hl,de
            ld a,(CFX)
            ld (hl),a
            inc hl
            ld (hl),a
.nl:        pop de
            pop hl
            pop bc
            inc hl
            inc de
            inc de
            inc de
            inc de
            inc b
            ld a,b
            cp 3
            jr nz,.l
            call live_show
            pop hl
            dec hl
            ld a,h
            or l
            ret z
            push hl
            ld a,(inat)
            ld e,a
            ld d,0
            ld hl,(inhl)
            add hl,de
            ld a,(pressed)
            bit 4,a
            jr nz,.next
            ld c,a
            and 15
            jr z,.same
            ld a,c
            and 1+8
            ld a,(hl)
            jr z,.dn
            inc a
            cp L_A+26
            jr c,.set
            ld a,L_A
            jr .set
.dn:        dec a
            cp L_A
            jr nc,.set
            ld a,L_A+25
.set:       ld (hl),a
            ld a,2
            call sfx
.same:      pop hl
            jp .frame
.next:      ld a,9
            call sfx
            pop hl
            ld a,(inat)
            inc a
            ld (inat),a
            cp 3
            jp c,.frame
            ret

; ---------------------------------------------------------------- a page over flying film: segment LIVESEG without anybody in it
live_on:    xor a
            call use_set
            call snd_reset
            xor a
            ld (velx),a
            ld (flash),a
            ld (shake),a
            ld (lat),a
            dec a
            ld (held),a
            call waitfs
            ld a,(rest)
            ld (LATCH),a
            ld hl,BOTTOM            ; no panel
            ld de,BOTTOM+1
            ld bc,383
            ld (hl),$AA
            ldir
            ld a,LIVESEG
            call seg_load
            ld hl,430
            ld (pic),hl
            jp ask
live_pic:   call read_end
            jr nc,.ok
            call ask
            jr live_pic
.ok:        ld hl,(pic)
            inc hl
            ld (pic),hl
            ex de,hl
            ld hl,700
            or a
            sbc hl,de
            ret nz
            ld hl,60
            ld (pic),hl
            ret
live_show:  ld hl,blink
            inc (hl)
            call ask
            call present
            jp controls
; an empty box in BUF at HL, B rows by C cells, a red line above and below
box:        ld a,$FF
            call .row
.r:         ld a,$AA
            call .row
            djnz .r
            ld a,$FF
.row:       push bc
            push hl
            push de
            ld (hl),a
            ld d,h
            ld e,l
            inc de
            dec c
            ld b,0
            ldir
            pop de
            pop hl
            ld bc,32
            add hl,bc
            pop bc
            ret
stage_name: ld a,(g_stage)
            ld b,a
            ld hl,t_names
.l:         dec b
            ret z
.s:         ld a,(hl)
            inc hl
            inc a
            jr nz,.s
            jr .l

