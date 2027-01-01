; =====================================================================
;  The side tools and what they are for, in the engine's half of memory: words from the card, the hourglass, the lookouts, acorns and ropes,
;  the bird, the satchel, the dark.  (The tables LINKS, TOWERS, GIFTS and BIRDS are made by build.py.)
; =====================================================================
ACORNS      equ 0                   ; the bits of (got)
LAMP        equ 1
ROPE        equ 2
WHISTLE     equ 3

; ---------------------------------------------------------------- words.  Most lie on the card, five to a sector: L = which.  -> HL, in TXB
text_get:   push hl
            call drop
            pop hl
            ld a,l
            ld hl,TEXTS
.d:         cp 5
            jr c,.k
            sub 5
            inc hl
            jr .d
.k:         ld (txr),a
            ld (txs),hl
.again:     ld hl,(txs)
            xor a
            call read_begin
            ld hl,BUF+35*32         ; (the board they stand on will cover this)
            ld de,0
            call read_sector
            push af
            call read_stop
            pop af
            jr c,.again
            ld hl,BUF+35*32
            ld de,102
            ld a,(txr)
            or a
            jr z,.c
.m:         add hl,de
            dec a
            jr nz,.m
.c:         ld de,TXB
            ld bc,102
            ldir
            ld hl,TXB
            ret
; the board at the bottom of the picture
board:      ld hl,BUF+35*32
            ld de,BUF+35*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld hl,BUF+36*32
            ld de,BUF+36*32+1
            ld bc,20*32-1
            ld (hl),$AA
            ldir
            ret

; ---------------------------------------------------------------- what somebody says: HL -> dw the words.  The first time they may have something for us instead
; GIFTS: whose words; what it is (0 to 7 a tool, 16 on a page); what it takes of (got), (notes), (planted); the words that go with it
gift:       ld a,(hl)
            ld ix,GIFTS
            ld b,NGIFTS
            ld de,6
.l:         cp (ix+0)
            jr z,.it
            add ix,de
            djnz .l
.usual:     jp found.say
.it:        ld a,(got)
            and (ix+2)
            cp (ix+2)
            jr nz,.usual
            ld a,(notes)
            and (ix+3)
            cp (ix+3)
            jr nz,.usual
            ld a,(planted)
            and (ix+4)
            cp (ix+4)
            jr nz,.usual
            ld a,(ix+1)
            push hl
            call has
            pop hl
            jr nz,.usual
            ld a,(ix+5)
            ld (gtext),a
            ld a,(ix+1)
            cp 16
            jr nc,.page
            call bitof
            ld hl,got
            or (hl)
            ld (hl),a
            ld hl,gtext
            jp found
.page:      push af
            ld hl,gtext
            call found
            pop af
; a page of his sketchbook, A = 16 to 27: what is on it, and what so many of them teach us
page_got:   push af
            call has
            ld a,(de)
            or c
            ld (de),a
            pop af
            add a,M_PAGES-16
            ld (gtext),a
            ld hl,gtext
            call found
            call pagecount
            ld c,a
            and 3
            ret nz
            ld a,c
            rrca
            rrca
            ld (lvl),a
            add a,M_LEVELS-1
            ld (gtext),a
            ld hl,gtext
            jp found
; Have we A?  NZ = yes.  -> DE = the byte, C = its bit
has:        ld de,got
            cp 16
            jr c,.b
            sub 16
            ld de,pages
            cp 8
            jr c,.b
            sub 8
            inc de
.b:         call bitof
            ld c,a
            ld a,(de)
            and c
            ret
bitof:      ld b,a                  ; A = 1 << A.  Uses B
            inc b
            ld a,128
.l:         rlca
            djnz .l
            ret
pagecount:  ld hl,(pages)
            xor a
            ld b,12
.l:         srl h
            rr l
            adc a,0
            djnz .l
            ret

; ---------------------------------------------------------------- ways that only a tool opens, between two places: an oak grown from an acorn, a rope between two posts
; LINKS: x, y; x, y; in which ages; its bit in (planted): 1 to 8 the oaks, 16 on the ropes.  C = the button was for this
links:      ld ix,LINKS
            ld b,NLINKS
.l:         push bc
            call ixplace
            ld bc,11*256+8
            call hnear
            ld a,0
            jr c,.hit
            ld l,(ix+4)
            ld h,(ix+5)
            ld e,(ix+6)
            ld d,(ix+7)
            ld bc,11*256+8
            call hnear
            ld a,1
            jr c,.hit
            pop bc
            ld de,10
            add ix,de
            djnz .l
.no:        or a
            ret
.hit:       pop bc
            ld c,a                  ; which end
            ld a,(ix+9)
            cp 16
            jr nc,.rope
            ld a,(age)
            or a
            jr z,.earth
            ld a,(planted)
            and (ix+9)
            jr z,.no
            jp .go
.earth:     ld a,c
            or a
            jr nz,.no
            ld a,(planted)
            and (ix+9)
            ld hl,P_SPROUT
            jr nz,.say
            ld a,(got)
            bit ACORNS,a
            ld hl,P_EARTH
            jr z,.say
            ld a,(planted)
            or (ix+9)
            ld (planted),a
            ld hl,P_PLANTED
            call found
            scf
            ret
.say:       call found.say
            scf
            ret
.rope:      call lk_age
            jr z,.no
            ld a,(got)
            bit ROPE,a
            ld hl,P_POSTS
            jr z,.say
            ld a,(planted)
            ld b,a
            or (ix+9)
            ld (planted),a
            ld a,c
            ld (ropenear),a
            ld l,(ix+2)
            ld h,(ix+3)
            ld (ropey),hl
            ld a,b                  ; for the first time: it flies across
            and (ix+9)
            jr nz,.strung
            push bc
            push ix
            ld a,2
            call sfx
            xor a
.fly:       ld (ropeg),a
            call controls
            call redraw
            call present
            ld a,(ropeg)
            inc a
            ld hl,ropelen
            cp (hl)
            jr c,.fly
            ld a,255
            ld (ropeg),a
            ld a,3
            call sfx
            pop ix
            pop bc
.strung:    ld a,1
            ld (roping),a
.go:        ld a,c                  ; to the other end
            or a
            jr nz,.a
            ld de,4
            add ix,de
.a:         call ixplace
            ld (gox),hl
            ld (goy),de
            ld a,2
            call sfx
.f:         call prefetch
            ld a,13
            call tickpoll
            ld hl,blink
            inc (hl)
            ld hl,(gox)
            ld de,(hx)
            ld bc,2
            call .toward
            ld (hx),hl
            push af
            ld hl,(goy)
            ld de,(hy)
            ld bc,1
            call .toward
            ld (hy),hl
            pop bc
            or b
            push af
            ld a,(roping)
            inc a
            ld (hinv),a             ; (nobody touches us; and 2: we are not drawn, for we hang)
            call camera
            ld a,(roping)
            or a
            jr z,.nr
            ld hl,(hx)
            call cell
            ld (ropeme),a
.nr:
            ld a,9
            call tickpoll
            call fetch
            call complete
            ld a,10
            call tickpoll
            call viewcopy
            call people
            call present
            pop af
            jr nz,.f
            ld (roping),a
            ld (hinv),a
            ld a,127
            ld (ropeme),a
            xor a
            ld (hwalk),a
            scf
            ret
; HL = DE, BC nearer to HL.  A = 0 if it is there
.toward:    ld (.last+1),hl
            or a
            sbc hl,de
            jr z,.there
            jr c,.less
            sbc hl,bc
            jr c,.last
            ex de,hl
            add hl,bc
            ld a,1
            ret
.less:      add hl,bc
            jr c,.last
            ex de,hl
            or a
            sbc hl,bc
            ld a,1
            ret
.last:      ld hl,0                 ; (a dot short)
            xor a
            ret
.there:     ex de,hl
            xor a
            ret
; Is there anything to cross in this age?  NZ = yes
lk_age:     push bc
            ld a,(age)
            call bitof
            pop bc
            and (ix+8)
            ret
; ... and how they look, with the birds beside the lookouts
links_draw: ld a,8
            call tickpoll
            ld ix,LINKS
            ld b,NLINKS
.l:         push bc
            push ix
            ld a,(planted)
            and (ix+9)
            jr z,.n
            cp 16
            jr nc,.rope
            call ixplace
            call faroff
            jr nz,.n
            ld b,h
            ld c,l
            ld hl,A_OAK
            ld a,(age)
            or a
            jr nz,.oak
            ld hl,A_SPROUT
.oak:       call draw
            jr .n
.rope:      call lk_age
            jr z,.n
            call .line
.n:         pop ix
            pop bc
            ld de,10
            add ix,de
            djnz .l
            ld a,(age)              ; the round stone by the spring, or on it
            or a
            jr nz,.nospring
            ld hl,PLUGX
            ld de,PLUGY
            ld a,(opened+FSPRING)
            or a
            jr z,.plug
            ld hl,SPRINGX
            ld de,SPRINGY
.plug:      call faroff
            jr nz,.nospring
            ld b,h
            ld c,l
            ld hl,A_ROCK
            call draw
.nospring:  ld a,14                 ; (time for the tone)
            call tickv
            ld ix,TOWERS
            ld b,NTOWERS
.t:         push bc
            push ix
            call birdplace
            call faroff
            jr nz,.nb
            ld b,h
            ld c,l
            ld hl,A_BIRD
            call draw
.nb:        
            pop ix
            pop bc
            ld de,10
            add ix,de
            djnz .t
            ld a,14
            jp tickv
; it sags, and more where we hang; two rows of it: light over dark, to be seen on the water and on the grass
.line:      ld l,(ix+0)
            ld h,(ix+1)
            ld de,8
            add hl,de
            call cell
            ret nc
            ld b,a                  ; from
            ld l,(ix+4)
            ld h,(ix+5)
            ld de,-6
            add hl,de
            call cell
            ret nc
            sub b
            ld (ropelen),a
            ld c,a                  ; so many
            ld l,(ix+2)
            ld h,(ix+3)
            ld de,-12
            add hl,de
            ld de,(camy)
            or a
            sbc hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp VROWS-8
            ret nc
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF
            add hl,de
            ex de,hl                ; DE = its row
            ld l,0                  ; L = from its left end, C = to its right end
.c:         dec c
            ld a,(ropenear)         ; flying yet?
            or a
            ld a,l
            jr z,.ln
            ld a,c
.ln:        ld h,a
            ld a,(ropeg)
            cp h
            jr c,.no2
            ld a,l                  ; the nearer end
            cp c
            jr c,.k1
            ld a,c
.k1:        cp 2
            jr c,.k2
            ld a,2
.k2:        ld h,a
            ld a,(ropeme)
            sub b
            jr nc,.k3
            neg
.k3:        cp 3
            jr nc,.k4
            push af
            sub 3
            neg
            add a,h
            ld h,a
            pop af
            or a
            ld a,h
            jr nz,.k4
            ld (ropedip),a
.k4:        ld a,b
            cp 32
            jr nc,.no2
            push hl
            push bc
            ld l,h                  ; x 32
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld c,b
            ld b,0
            add hl,bc
            add hl,de
            ld (hl),$77
            ld c,32
            add hl,bc
            ld (hl),$AA
            pop bc
            pop hl
.no2:       inc b
            inc l
            ld a,c
            or a
            jr nz,.c
            ret
; HL -> A, which cell of the view it is in, -64 to 63.  C = it is that near.  Keeps B, C
cell:       ld de,(camx)
            or a
            sbc hl,de
            ld a,h
            inc a
            cp 2
            ret nc
            sra h
            rr l
            sra h
            rr l
            ld a,l
            scf
            ret
roping:     db 0
ropenear:   db 0
ropeg:      db 255                  ; how far it has flown
ropeme:     db 127                  ; the cell we hang in
ropedip:    db 0
ropelen:    db 0
ropey:      dw 0
; How much it has left, a heart for each blow, at the top of the picture while we fight
b_life:     ld a,(bon)
            or a
            ret z
            ld a,(bhp)
            or a
            ret z
            ld b,a
            ld de,BUF+32+31
.l:         push bc
            dec de
            dec de
            push de
            ld a,G_HEART
            call glyph
            ld a,G_HEART+1
            call glyph
            pop de
            pop bc
            djnz .l
            ret
; Is HL, DE well out of the picture?  NZ = yes.  Keeps both
faroff:     push hl
            push de
            ld bc,(camx)
            or a
            sbc hl,bc
            ld bc,40
            add hl,bc
            ex de,hl                ; D = 0: from 40 left of it to 88 right of it
            ld bc,(camy)
            or a
            sbc hl,bc
            ld bc,20
            add hl,bc
            ld a,h
            or d
            pop de
            pop hl
            ret
birdplace:  call ixplace
            ld bc,22
            add hl,bc
            inc de
            inc de
            ret

; ---------------------------------------------------------------- what one age leaves for the next, and paint that shows by lamplight: some pieces of the painting have others on the card that take their place.
; VARIANTS, SVARIANTS (what is solid): where the flag is, its bit; which sheet; x, y, how many across and down; the first of the others.
; C, B = the piece that is wanted, IX, D = the table and how long it is -> C = it has another now: HL.  Keeps BC, and changes IX
variant:    ld a,(sheet)
            cp (ix+3)
            jr nz,.n
            ld a,c
            sub (ix+4)
            cp (ix+6)
            jr nc,.n
            ld a,b
            sub (ix+5)
            cp (ix+7)
            jr nc,.n
            ld l,(ix+0)
            ld h,(ix+1)
            ld a,(hl)
            and (ix+2)
            jr nz,.hit
.n:         ld a,d
            ld de,10
            add ix,de
            ld d,a
            dec d
            jr nz,variant
            or a
            ret
.hit:       ld a,c
            sub (ix+4)
            ld e,a
            ld d,0
            ld l,(ix+8)
            ld h,(ix+9)
            add hl,de
            ld e,(ix+6)
            ld a,b
            sub (ix+5)
            jr z,.one
.m:         add hl,de
            dec a
            jr nz,.m
.one:       scf
            ret
; Is there something here to be done, or read?  DEEDS: x, y; sheet; how near; what it takes of (got); which of (opened) it sets, 255 none, 254 the bees; the words, and those for the next time.  C = the button was for this
deeds:      ld ix,DEEDS
            ld b,NDEEDS
.l:         push bc
            ld a,(sheet)
            cp (ix+4)
            jr nz,.n
            ld a,(got)
            and (ix+7)
            cp (ix+7)
            jr nz,.n
            call ixplace
            ld b,(ix+5)
            ld c,(ix+6)
            call hnear
            jr nc,.n
            ld a,(ix+8)
            cp 254
            jr z,.bees
            jr nc,.first
            ld hl,opened
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            or a
            jr nz,.again
            ld (hl),1
            push ix
            call drop
            call forget
            call forget_solid
            pop ix
            ld a,8
            call sfx
.first:     ld a,(ix+9)
            jr .say
.again:     ld a,(ix+10)
            or a
            jr nz,.say
.n:         pop bc
            ld de,11
            add ix,de
            djnz .l
            or a
            ret
.bees:      ld a,(opened+FSHED)
            or a
            jr z,.again
            ld hl,honey
            ld a,(hl)
            cp 2
            ld (hl),2
            jr c,.first
            ld a,m_bees2
.say:       pop bc
            ld (gtext),a
            ld hl,gtext
            call found.say
            scf
            ret

; ---------------------------------------------------------------- the bird: it carries us to any lookout we have rested at
; Is one beside us?  C = yes, and it is asked for
bird_here:  ld ix,TOWERS
            ld b,NTOWERS
.l:         push bc
            call birdplace
            ld bc,14*256+13
            call hnear
            pop bc
            jr c,call_bird
            ld de,10
            add ix,de
            djnz .l
            or a
            ret
call_bird:  ld a,100
            ld (goto),a
            scf
            ret
; (between two pictures) where to?
bird:       call drop
            ld a,(seen)
            or a
            ld hl,P_BIRD
            jp z,found.say
            ld a,4
            ld (bpick),a
            ld a,$FF
            ld (held),a
            call view
            call people
.frame:     call controls
            ld hl,BUF+15*32
            ld de,BUF+15*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld hl,BUF+16*32
            ld de,BUF+16*32+1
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
            ld hl,t_where
            ld de,BUF+18*32+1
            call print
            ld b,0
            ld de,BUF+26*32+2
.l:         push bc
            push de
            ld a,(bpick)
            cp b
            jr nz,.nc
            ld a,(blink)
            inc a
            ld (blink),a
            and 8
            jr z,.nc
            push bc
            ld a,G_HEART
            call glyph
            ld a,G_HEART+1
            call glyph
            pop bc
.nc:        pop de
            push de
            inc de
            inc de
            inc de
            ld a,b
            call .may
            ld hl,t_notyet
            jr z,.p
            ld a,b
            add a,a
            ld c,a
            ld b,0
            ld hl,BIRDS
            add hl,bc
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
.p:         call print
            ld a,30
            call tickpoll
            pop hl
            ld bc,6*32
            add hl,bc
            ex de,hl
            pop bc
            inc b
            ld a,b
            cp 5
            jr c,.l
            call present
            ld a,(pressed)
            ld b,a
            ld hl,bpick
            bit 0,b
            jr z,.nu
            ld a,(hl)
            or a
            jr z,.nu
            dec (hl)
.nu:        bit 1,b
            jr z,.nd
            ld a,(hl)
            cp 4
            jr z,.nd
            inc (hl)
.nd:        bit 4,b
            jp z,.frame
            ld a,(hl)
            cp 4
            jp z,redraw
            call .may
            ld a,(bpick)
            jr nz,fly
            ld a,3
            call sfx
            jp .frame
.may:       cp 4                    ; have we rested at A?  NZ = yes
            jr nz,.bit
            or a
            ret
.bit:       push bc
            call bitof
            ld hl,seen
            and (hl)
            pop bc
            ret
; the flight itself is with the other journeys (ov_away.asm)
fly:        ld (bto),a
            ld a,OAWAY
            call ov_load
            call OVL+6
            ld a,1
            call ov_load
            jp redraw
; ---------------------------------------------------------------- the spade (spade.asm), what found no room beside the rest
; Is this a dig?  Out of doors, standing still, and nobody and nothing by us to be struck.  A = 1 yes
digs:       ld a,(inside)
            ld hl,dung
            or (hl)
            ld hl,stoneon
            or (hl)
            jr nz,.no
            ld a,(held)
            and 15
            jr nz,.no
            ld (near),a
            ld a,(sheet)            ; by its eyes?
            dec a
            jr nz,.far
            ld hl,EYEMX
            ld de,EYEY+14
            ld bc,130*256+62
            call hnear
            jr c,.no
.far:       ld hl,.one
            call each
            ld a,(near)
            xor 1
            ret
.no:        xor a
            ret
.one:       ld a,(ix+0)
            and 127
            ret z
            ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld bc,48*256+34
            call hnear
            ret nc
            ld a,1
            ld (near),a
            ret
; something is struck: a spark, and all stands still for two pictures
struck:     ld (sparkx),hl
            ld (sparky),de
            ld a,2
            ld (hstop),a
            ld a,4
            ld (sparkt),a
            ret
; where its blade comes down
sext:       ld e,a
            rla
            sbc a,a
            ld d,a
            ret
where:      ld hl,REACH
            call hole.at
            ld (bx),bc
            ld (by),de
            ret
hole:       ld hl,DIGAT             ; (where we dig, a little nearer)
.at:        ld a,(hdir)
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld bc,(hx)
            ld de,(hy)
; and on: BC, DE moved by the two signed bytes at (HL)
off:        ld a,(hl)
            inc hl
            push hl
            ld l,a
            rla
            sbc a,a
            ld h,a
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            ld a,(hl)
            push hl
            ld l,a
            rla
            sbc a,a
            ld h,a
            add hl,de
            ex de,hl
            pop hl
            ret
; IX = a lookout -> HL = the first picture of its film in this age
towerfilm:  ld l,(ix+4)
            ld h,(ix+5)
            ld a,(age)
            rra
            jr nc,.even
            ld l,(ix+6)
            ld h,(ix+7)
.even:      ld a,(age)              ; the later two ages' views lie all together, further on
            cp 2
            ret c
            ld de,FAROFF
            add hl,de
            ret

; ---------------------------------------------------------------- we fall.  (Whoever lives in a dungeon is put by, for its overlay comes anew)
STASH       equ $7A00
OAWAY       equ 7
falling:    call panel_make
            ld hl,DHEAD
            ld de,STASH
            ld bc,DENTS-DHEAD+INENTS*10
            ldir
            ld a,OAWAY
            call ov_load
            call OVL
            call wake
            ld a,(dung)
            or a
            ret z
            ld hl,STASH+DENTS-DHEAD
            ld de,DENTS
            ld bc,INENTS*10
            ldir
            jp lie_down

; ---------------------------------------------------------------- the lookouts, from the door of IX: the view draws back
lookout:    ld a,7
            call sfx
            call drop
            ld hl,(hx)
            ld (restx),hl
            ld hl,(hy)
            ld (resty),hl
            ld a,(age)
            ld (restage),a
            ld a,(lifemax)
            ld (hlife),a
            ld a,(lvl)              ; (one of the things his book teaches: where the wild bees are)
            cp 2
            jr c,.nobees
            ld hl,honey
            ld a,(hl)
            or a
            jr nz,.nobees
            inc (hl)
.nobees:    push ix                 ; which one is it?
            pop hl
            ld de,TOWERS
            or a
            sbc hl,de
            ld a,l
            ld b,1
.w:         sub 10
            jr c,.w1
            sla b
            jr .w
.w1:        ld hl,seen
            ld a,(hl)
            or b
            ld (hl),a
            push ix
            call panel_make
            pop ix
            ld a,OAWAY
            call ov_load
            call OVL+3              ; up, and a look about
            ld a,1
            call ov_load
            ld hl,P_REST
            jp rested

; ---------------------------------------------------------------- the game waits: ov_menu.asm, over what is solid, which is fetched anew afterwards.  0 the menu, 3 the note, 6 the scrap
pause:      xor a
menu_do:    ld hl,MENUU
; The same for any unit HL of the card, from its byte A on
coll_do:    push af
            push hl
            call drop
.again:     pop hl
            push hl
            xor a
            ld de,COLL
            ld b,1
            call r_load
            jr c,.again
            pop hl
            pop af
            ld l,a
            ld h,HIGH(COLL)
            call .go
            call forget_solid
            jp redraw
.go:        jp (hl)

; ---------------------------------------------------------------- the hourglass: the same place, in the next age that the glass knows
hourglass:  ld a,(quest)
            cp GLASS
            ret c
            call drop
            ld a,(age)
            ld (age0),a
.try:       ld a,(age)
.skip:      ld e,a
            ld d,0
            ld hl,AFTER
            add hl,de
            ld a,(hl)
            cp 2
            jr c,.known
            ld b,a
            ld hl,ages              ; bit 0 the Crown, bit 1 the Gone
            dec a
            and (hl)
            ld a,b
            jr z,.skip
.known:     ld (age),a
            push af
            call tune_off           ; (another age, another tune, at once)
            pop af
            call .turn
            ld a,(age0)
            ld hl,age
            cp (hl)
            jr z,.back
            ld hl,NUDGE             ; room to stand there, or a step away?
.near:      ld a,(hl)
            cp 127
            jr z,.try
            push hl
            call sext
            ld hl,(hx)
            add hl,de
            ld b,h
            ld c,l
            pop hl
            inc hl
            ld a,(hl)
            inc hl
            push hl
            call sext
            ld hl,(hy)
            add hl,de
            ex de,hl
            call blocked
            pop hl
            jr c,.near
            ld (hx),bc
            ld (hy),de
            call forget
            call lie_down
            call drop
            call group
            call lie_down
            xor a
            ld (rockt),a
            ld (hearttab),a
            ld (shott),a
            ld hl,TURNU             ; and the rest is to be seen: ov_turn.asm
            jp coll_do
.back:      call redraw
            ld hl,m_inway
            jp message
.turn:      call set_sheet
            call forget_solid
            call complete_solid
            jp OV_FIND
age0:       db 0
AFTER:      db 2,3,1,0              ; Green, Crown, Grey, Gone
NUDGE:      db 0,0, 4,0, -4,0, 0,3, 0,-3, 4,3, -4,3, 4,-3, -4,-3, 8,0, -8,0, 0,6, 0,-6, 8,6, -8,6, 8,-6, -8,-6, 12,0, -12,0, 0,9, 0,-9, 127

; ---------------------------------------------------------------- the caves of the later ages are dark: only a round of the picture is copied, on to darkness.  A lamp makes it a wide one
DARKR       equ 27                  ; rows, at most
viewcopy:   xor a
            ld (dark),a
            ld a,(sheet)
            cp 11
            jp c,copyview
            ld a,(roomn)
            sub NHOUSES+1
            cp 4
            jp nc,copyview
            ld hl,DARK0
            ld bc,14*256+10         ; how far off a thing can still be seen
            ld a,(got)
            bit LAMP,a
            jr z,.t
            ld hl,DARK1
            ld bc,42*256+25
.t:         ld (.tab+1),hl
            ld (dkr),bc
            ld a,1
            ld (dark),a
            ld hl,BUF+VROWS*32      ; the darkness, eight rows at a time
            ld b,VROWS/8
.fill:      ld a,12
            call tickpoll
            ld c,b
            ld (.sp+1),sp
            ld sp,hl
            ld de,$AAAA
            ld b,8
.f8:        push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            djnz .f8
            ld hl,0
            add hl,sp
.sp:        ld sp,0
            ld b,c
            djnz .fill
.lit:       call viewx              ; (ov_turn.asm: a round of any size, on what is there)
            and 63
            ld (cv_s),a
            ld a,(camx)             ; which canvas
            and 2
            rlca
            rlca
            rlca
            rlca
            or HIGH(CANV)
            ld (.canv+1),a
            ld hl,(hx)              ; the cell we are in
            ld de,(camx)
            or a
            sbc hl,de
            ld a,l
            srl a
            srl a
            and 31
            ld (dkx),a
            ld a,(camy)
            ld b,a
            ld a,(hy)
            sub b
            sub 7
            ld c,a                  ; the row of our middle
            ld b,VROWS
            ld ix,BUF
.row:       ld a,b
            and 3
            jr nz,.nt
            ld a,13
            call tickpoll
.nt:        ld a,c                  ; how far from it is this row?
            or a
            jp p,.p
            neg
.p:         cp DARKR
            jp nc,.next
.tab:       ld hl,DARK0
            add a,l
            ld l,a
            jr nc,.h
            inc h
.h:         ld e,(hl)
            ld a,e
            inc a
            jp z,.next
            push bc
            ld a,(dkx)              ; from cell D on
            sub e
            jr nc,.l
            xor a
.l:         ld d,a
            ld a,(dkx)
            add a,e
            cp 32
            jr c,.r
            ld a,31
.r:         sub d
            inc a
            ld c,a                  ; so many
            ld a,VROWS
            sub b
            ld b,a
            ld a,(camy)
            add a,b
            and 127
            rrca                    ; that row of the canvas
            rrca
            ld l,a
            and $1F
.canv:      or 0
            ld h,a
            ld a,l
            and $C0
            ld l,a
            ld a,(cv_s)
            add a,d
            and 63
            ld b,a                  ; its byte there
            or l
            ld l,a
            ld a,d
            push ix
            pop de
            add a,e
            ld e,a
            ld a,7
            out ($37),a
            ld a,b                  ; does the canvas go round on the way?
            add a,c
            sub 65
            jr c,.whole
            inc a
            ld b,a                  ; so many after that
            ld a,c
            sub b
            ld c,b
            push bc
            ld b,0
            ld c,a
            ldir
            dec hl
            ld a,l
            and $C0
            ld l,a
            pop bc
.whole:     ld a,32                 ; (into the right place of a row of LDI)
            sub c
            add a,a
            ld (.j+1),a
.j:         jr .j
            db $ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0,$ED,$A0
            ld a,3
            out ($37),a
            pop bc
.next:      ld de,32
            add ix,de
            dec c
            dec b
            jp nz,.row
            ret
; C = what is drawn at BC, DE is beyond the light.  Keeps HL BC DE
unseen:     push hl
            ld hl,(hx)
            or a
            sbc hl,bc
            ld a,(dkr+1)
            call .far
            jr c,.x
            ld hl,(hy)
            or a
            sbc hl,de
            ld a,(dkr)
            call .far
.x:         pop hl
            ret
.far:       push de                 ; |HL| > A ?
            bit 7,h
            jr z,.pos
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
.pos:       ld e,a
            ld d,0
            ex de,hl
            or a
            sbc hl,de
            pop de
            ret
dark:       db 0
dkr:        dw 0
            include "../build/tools.inc"
dkx:        db 0
bpick:      db 0
bto:        db 0
lastkey:    db 0
gtext:      dw 0
gox:        dw 0
goy:        dw 0
txr:        db 0
txs:        dw 0
TXB:        ds 102
