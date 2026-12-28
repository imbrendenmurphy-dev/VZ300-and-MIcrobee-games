; =====================================================================
;  The DEV menu: CTRL and D while the title's films run.  Jumps to places, guardians, films; tools/dev.py says where, and with what.
;  While (s_dev) is not 0 no game is written to the card (save.asm), and D over the chart comes back here (extra.asm)
; =====================================================================
dev:        ld hl,s_dev
            bit 0,(hl)
            jr nz,.k
            set 0,(hl)
            ld hl,0
            ld (s_devp),hl
.k:         xor a
            ld (s_go),a
            ld (blp),a
            ld a,$AA
            call curtain
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld hl,DEVFOOT
            ld de,panwant
            ld bc,32
            ldir
            ld a,255                ; (what is held down now is no choice)
            ld (held),a
.draw:      call devdraw
.l:         call panfind            ; (its letters go up two at a time)
            ld hl,clock
            res 0,(hl)
            call present
            ld hl,clock
            inc (hl)
            call present
            call controls
            ld a,(pressed)
            and $3F
            jr z,.l
            ld hl,s_devp            ; the page, then the line
            bit 5,a
            jp nz,.out
            bit 4,a
            jr nz,.do
            rrca
            jr c,.up
            rrca
            jr c,.down
            inc hl
            ld (hl),0
            dec hl
            rrca
            jr c,.left
            inc (hl)
            ld a,(hl)
            cp DEVPAGES
            jr c,.tick
            ld (hl),0
            jr .tick
.left:      dec (hl)
            jp p,.tick
            ld (hl),DEVPAGES-1
            jr .tick
.up:        inc hl
            dec (hl)
            jp p,.tick
            ld a,(devn)
            dec a
            ld (hl),a
            jr .tick
.down:      inc hl
            inc (hl)
            ld a,(devn)
            cp (hl)
            jr nz,.tick
            ld (hl),0
.tick:      ld a,FX_TICK
            call sfx
            jr .draw
.out:       xor a                   ; the title, and all as if we had not been here
            ld (s_dev),a
            inc a
            ld (s_show),a
            jp show
; ---- it is to be this one
.do:        ld a,(s_devp+1)
            call devline
            inc hl
            inc hl
            push hl
            pop ix
            ld a,(ix+0)
            dec a
            jr z,.film
            cp 4
            jr z,.opt
            cp 6
            jp z,test
            call devhave
            ld a,(ix+0)
            or a
            jr z,.area
            cp 6
            jp z,new
            cp 2
            jr z,.sea
            ld b,3                  ; the world from the lamp, or a line in the water
            cp 3
            jr z,.x
            ld b,0
.x:         ld hl,STARTAT
            ld (hx),hl
            jp extra
.sea:       ld a,1
            ld (s_go),a
            xor a
            ld sp,STACK
            jp nextprog
.film:      ld a,(ix+1)
            jp go_film
.opt:       ld a,(s_dev)
            xor (ix+1)
            ld (s_dev),a
            jr .tick
.area:      ld l,(ix+3)
            ld h,(ix+4)
            ld (s_x),hl
            ld a,l
            or a
            ld a,1
            jr nz,.at
            inc a
.at:        ld (s_go),a
            jp come
; ---- what one has by then, where, and when
devhave:    ld hl,sv0
            ld de,sv0+1
            ld bc,sv1-sv0-1
            ld (hl),0
            ldir
            ld l,(ix+2)
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,DEVLEV
            add hl,de
            ld a,(hl)
            ld (s_flags),a
            inc hl
            ld a,(hl)
            ld (s_flags2),a
            inc hl
            ld de,s_more
            ld bc,13
            ldir
            ld a,(hl)
            ld (s_hearts),a
            ld (s_most),a
            ld a,40
            ld (pearls),a
            ld hl,s_seen
            ld b,4
.s:         ld (hl),255
            inc hl
            djnz .s
            ld a,255
            ld (s_course),a
            ld a,1
            ld (s_otide),a
            ld (s_bag),a            ; (a soupfish, for Nob)
            ld (s_show),a
            ld a,(ix+1)
            ld (s_area),a
            ld a,(ix+6)
            ld (s_isle),a
            ld a,(s_dev)            ; the options: 4 night, 8 low water
            ld c,a
            ld b,(ix+5)
            ld a,b
            and 3
            cp 2
            jr nz,.t
            ld a,c
            rrca
            rrca
            rrca
            cpl
            and 1
.t:         ld (s_tide),a
            bit 3,b
            ret nz
            bit 2,b
            jr nz,.n
            bit 1,b                 ; (rooms have no night of their own)
            ret z
            bit 2,c
            ret z
.n:         ld a,1
            ld (s_night),a
            ret
; line A of this page -> HL; page -> (devn), and HL its title in devdraw
devline:    push af
            call devpage
            inc hl
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            pop af
            ld de,DEVREC
            jr .n
.l:         add hl,de
.n:         dec a
            jp p,.l
            ret
devpage:    ld a,(s_devp)
            ld hl,DEVPAGE
            ld de,5
            jr .n
.l:         add hl,de
.n:         dec a
            jp p,.l
            push hl
            ld de,4
            add hl,de
            ld a,(hl)
            ld (devn),a
            pop hl
            ret
; ---- the page into BUF
devdraw:    ld hl,BUF
            ld de,BUF+1
            ld bc,56*32-1
            ld (hl),$AA
            ldir
            call devpage
            ld de,BUF+1*32+2
            call devtext
            ld hl,BUF+6*32
            ld b,32
.r:         ld (hl),$FF
            inc hl
            djnz .r
            xor a
.l:         push af
            call devline
            pop af
            push af
            ld de,BUF+8*32+2
            or a
            jr z,.put
            ld b,a
            ex de,hl
            ld a,b
            ld bc,6*32
.d:         add hl,bc
            dec a
            jr nz,.d
            ex de,hl
.put:       push de
            call devtext
            ld a,(hl)               ; an option: on or off?
            cp 5
            jr nz,.no
            inc hl
            ld a,(s_dev)
            and (hl)
            ld hl,DEVOFF
            jr z,.of
            ld hl,DEVON
.of:        ex de,hl
            pop hl
            push hl
            ld bc,24
            add hl,bc
            ex de,hl
            call devput
.no:        call pollkeep
            pop hl
            pop af
            push af
            ld b,a
            ld a,(s_devp+1)
            cp b
            jr nz,.nx
            ld de,-34               ; the one we are at stands on red
            add hl,de
            ld bc,7*32
.i:         ld a,(hl)
            xor $55
            ld (hl),a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.i
.nx:        pop af
            inc a
            ld hl,devn
            cp (hl)
            jr c,.l
            ret
devtext:    push hl                 ; (HL: where the text is)
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call devput
            pop hl
            inc hl
            inc hl
            ret
devput:     ld a,(hl)
            inc hl
            cp 255
            ret z
            push hl
            cp G_SPACE
            jr z,.sp
            call glyph
            jr .n
.sp:        inc de
.n:         pop hl
            jr devput
devn:       db 0
            include "../build/dev.inc"
