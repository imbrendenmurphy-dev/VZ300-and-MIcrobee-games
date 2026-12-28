; =====================================================================
;  HALCYON: fishing, the chart, the book of fish.   The third program at $4000 (sea.asm and land.asm are the others); common.asm is in all
;  (s_mode) 0 fishing from the shore, 1 from the boat, 2 the chart; (s_back) which program it goes back to
;  $6000 BUF, the picture being made   $7A00 the state   $9000 drawings, words   second upper bank: $C000 pictures of 2K: the water (four, it sways), or the chart and the book
; =====================================================================
            include "../build/const.inc"
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
VARS        equ $7B88
r_lba       equ VARS+52
r_sub       equ VARS+57
r_last      equ VARS+58
r_n         equ VARS+60
r_sect      equ VARS+61
STACK       equ $7FF0
GENBLIT     equ $8000
GENREAD     equ $7BD0
BUF         equ $6000
VROWS       equ 56
FISHES      equ 3
FISHN       equ 9                   ; 0 which kind (255 none), 1 x + 32, 2 y (its middle), 3 way (1 left), 4 what it does, 5 time, 6 parts of a dot, 7 the row it likes, 8 not used
; what it does: 0 swims by, 1 comes to look, 2 is at the lure, 3 flees
TOP         equ 9                   ; rows: the lure's highest and lowest
DEEP        equ 46
SNAPS       equ 80
            include "state.inc"
            include "common.asm"

program:    ld a,(s_mode)
            cp 3
            jp z,world
            cp 2                    ; the map and the book: always in the colours that have a blue sea
            ld a,(s_night)
            jr nz,.dk
            ld a,1
.dk:        ld (dark),a
            or a
            ld a,$19
            jr z,.d
            ld a,$09
.d:         call set_rest
            ld a,$AA
            call curtain
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,255
            ld (hl),$AA
            ldir
            ld a,(dark)
            call loadx
            ld a,(s_mode)           ; pictures: eight for the day, eight for the night: the shore's four, the boat's four.  Then the map, the book, the paper over the map, whose piece is whose (tools/chart.py)
            ld b,a
            add a,a
            add a,a                 ; 2K each: 4 sectors
            add a,a
            add a,a
            ld l,a
            ld h,0
            ld a,b
            cp 2
            ld b,16
            jr nz,.c
            ld l,64
            jr .dd
.c:         ld a,(s_night)
            or a
            jr z,.dd
            ld de,32
            add hl,de
.dd:        ld de,XPICU*4
            add hl,de
            ld de,$C000
            ld c,7
            call sectors
            ld a,(s_mode)
            cp 2
            jp z,chart

; ================================================================ fishing
            ld hl,p_idle
            ld bc,1
            call message
frame:      call pollkeep
            call controls
            ld a,(pressed)          ; enough?
            and 32
            jp nz,goback
            call angler
            ld ix,fish
            ld b,FISHES
.f:         push bc
            call fishgo
            pop bc
            ld de,FISHN
            add ix,de
            djnz .f
            call hud
            call sounds
            call scene
framedone:  call present
            ld hl,clock
            inc (hl)
            ld a,(leave)
            or a
            jp z,frame

loadx:      ld hl,XDATAU*4          ; drawings: by day, by night (A)
            or a
            jr z,.x
            ld hl,XDATAU*4+NXDATA*4
.x:         ld de,$9000
            ld bc,NXDATA*4*256+3
            call sectors
            ld hl,($9000)
            ld de,IDENT
            or a
            sbc hl,de
            jp nz,dead
            ret
goback:     ld a,(s_back)
            jp nextprog
resume:     jp goback               ; (no films from here)

; ---------------------------------------------------------------- we
; (doing): 0 the lure is ours to move, 1 something nibbles, 2 it has bitten, 3 we reel it in
angler:     ld a,(doing)
            or a
            jr z,.free
            dec a
            jp z,.nibble
            dec a
            jp z,.bite
            jp reel
.free:      ld hl,jig               ; a lure that has just moved is a lure that lives
            ld a,(hl)
            or a
            jr z,.j
            dec (hl)
.j:         ld a,(held)
            ld c,a
            and 15
            jr z,.still
            ld (hl),50
.still:     bit 0,c
            jr z,.down
            ld a,(lurd)
            cp TOP
            jr z,.top
            dec a
            ld (lurd),a
            jr .side
.top:       ld hl,upt               ; held up against the rod for a while: home
            inc (hl)
            ld a,(hl)
            cp 25
            jr c,.side
            ld (leave),a
.down:      bit 1,c
            jr z,.side
            ld a,(lurd)
            cp DEEP
            jr z,.side
            inc a
            ld (lurd),a
.side:      bit 0,c
            jr nz,.s
            xor a
            ld (upt),a
.s:         ld a,(lurx)
            bit 2,c
            jr z,.r
            cp 26
            jr c,.r
            sub 2
.r:         bit 3,c
            jr z,.x
            cp 100
            jr nc,.x
            add a,2
.x:         ld (lurx),a
            ret
.nibble:    ld a,(pressed)          ; too soon
            and 16
            ld hl,p_soon
            jr nz,lost
            ld a,(clock)
            and 7
            ld a,FX_TICK
            call z,sfx
            ld hl,mtime
            dec (hl)
            ret nz
            ld (hl),20
            ld a,2
            ld (doing),a
            ld hl,p_bite
            ld bc,20
            call message
            ld a,FX_BITE
            jp sfx
.bite:      ld a,(pressed)
            and 16
            jr nz,.hook
            ld hl,mtime
            dec (hl)
            ret nz
            ld hl,p_late
            jr lost
.hook:      ld a,3
            ld (doing),a
            ld hl,0
            ld (msgt),hl
            ld a,14
            ld (tens),a
            ld a,60
            ld (slack),a
            xor a
            ld (runs),a
            ld a,16
            ld (mtime),a
            ld a,FX_HOOK
            jp sfx
; it is off, and HL is what one says to that
lost:       ld bc,70
            call message
            ld ix,(who)
            ld (ix+4),3
            ld a,(ix+3)             ; the other way
            xor 1
            ld (ix+3),a
            xor a
            ld (doing),a
            ld (jig),a
            ld a,FX_LOST
            jp sfx
; Hold to reel; not while it pulls.  (tens) goes up to SNAPS; (slack) is how long it stays on a line that hangs
reel:       ld ix,(who)
            call kind               ; IY = what is known of its kind
            ld hl,mtime
            dec (hl)
            jr nz,.on
            ld a,(runs)             ; it pulls, or it is tired
            xor 1
            ld (runs),a
            jr z,.tired
            call rnd
            and 15
            add a,(iy+3)
            add a,(iy+3)
            add a,(iy+3)
            add a,(iy+3)
            add a,8
            jr .t
.tired:     call rnd
            and 31
            add a,46
            sub (iy+3)
            sub (iy+3)
            sub (iy+3)
            sub (iy+3)
.t:         ld (hl),a
            ld a,(runs)
            or a
            ld a,FX_RUN
            call nz,sfx
.on:        ld a,(held)
            and 16
            jr z,.loose
            ld a,60
            ld (slack),a
            ld a,(runs)
            or a
            ld hl,tens
            jr z,.wind
            ld a,(iy+3)             ; it pulls and we hold: that cannot go on for long
            srl a
            inc a
            add a,(hl)
            ld (hl),a
            cp SNAPS
            ret c
            ld hl,p_snap
            jp lost
.wind:      ld a,(hl)
            cp 15
            jr c,.w1
            dec (hl)
.w1:        ld a,(clock)
            and 1
            ret nz
            ld hl,lurd
            dec (hl)
            ld a,(clock)
            and 7
            ld a,FX_REEL
            call z,sfx
            ld a,(lurd)
            cp TOP
            ret nc
            jp caught
.loose:     ld hl,tens
            ld a,(hl)
            sub 2
            jr nc,.l
            xor a
.l:         ld (hl),a
            ld a,(runs)
            or a
            jr z,.hang
            ld a,(clock)            ; it takes line
            and 3
            ret nz
            ld a,(lurd)
            cp DEEP
            ret nc
            inc a
            ld (lurd),a
            ret
.hang:      ld hl,slack
            dec (hl)
            ret nz
            ld hl,p_slack
            jp lost
; IY = what is known of the kind IX is: 0 half its width, 1 how fast, 2 how shy, 3 how strong, 4 pearls, 5 and 6 between which rows, 7 half its height
kind:       ld a,(ix+0)
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld iy,KINDS
            add iy,de
            ret

; it is ours: show it, say what it is, write it down
caught:     ld ix,(who)
            call kind
            ld a,(ix+0)
            ld (got),a
            ld (ix+0),255
            ld (ix+5),60
            ld b,a
            inc b
            xor a
            scf
.b:         rla
            djnz .b
            ld hl,s_fish
            ld c,a
            and (hl)
            ld (known),a
            ld a,(hl)
            or c
            ld (hl),a
            ld a,(got)              ; the one that Nob is waiting for
            cp SOUPFISH
            jr nz,.n
            ld a,1
            ld (s_bag),a
.n:         ld a,(pearls)
            add a,(iy+4)
            cp 100
            jr c,.p
            ld a,99
.p:         ld (pearls),a
            ld a,(got)              ; supper.  (A boot is not, and the Baron goes home)
            cp 6
            jr nc,.nos
            ld a,(s_most)
            ld b,a
            ld a,(s_hearts)
            cp b
            jr nc,.nos
            inc a
            ld (s_hearts),a
.nos:       xor a
            ld (doing),a
            ld (jig),a
            ld a,20
            ld (lurd),a
            ; ---- the picture: the water, a box, the fish above it
            call water
            call box
            ld a,(got)
            ld c,a
            add a,a
            add a,c
            ld e,a
            ld d,0
            ld hl,CAUGHT            ; three lines of 30
            ld b,0
            or a
            jr z,.at
            ld b,a
            ld de,30
.m:         add hl,de
            djnz .m
.at:        ld de,BUF+36*32+1
            ld b,3
.ln:        push bc
            push de
            ld b,30
.ch:        ld a,(hl)
            inc hl
            push hl
            push bc
            cp G_SPACE
            jr z,.sp
            call glyph
            jr .dn
.sp:        inc de
.dn:        pop bc
            pop hl
            djnz .ch
            call pollkeep
            pop de
            ld a,e
            add a,LOW(6*32)
            ld e,a
            jr nc,.nc
            inc d
.nc:        pop bc
            djnz .ln
            ld a,(got)
            ld hl,$4014             ; H = x of its middle, L = y
            ld b,0
            call drawkind
            call present
            ld a,(muson)
            or a
            ld a,SONG_FOUND
            call nz,fanfare
.wait:      call pollfs
            jr z,.wait
            ld hl,p_got             ; (the panel, two letters at a time)
            ld de,panwant
            ld bc,32
            ldir
            ld hl,clock
            inc (hl)
            ld a,(hl)
            rra
            call c,panfind
            call panel
            call controls
            ld a,(pressed)
            and 16
            jr z,.wait
            ld a,255
            ld (got),a
            xor a
            ld (fields),a
            ret
box:        ld hl,BUF+33*32
            ld b,32
.t:         ld (hl),$55
            inc hl
            djnz .t
            ld de,BUF+34*32+1
            ld bc,22*32-1
            ld (hl),$AA
            ldir
            jp pollkeep

; ---------------------------------------------------------------- they.  IX = one
fishgo:     ld a,(ix+0)
            inc a
            jp z,born
            call kind
            ld a,(ix+4)
            or a
            jr z,swims
            dec a
            jp z,looks
            dec a
            jp z,.at
            ld a,12                 ; it flees: 3 dots a picture
            jr swims.on
.at:        ld a,(lurx)               ; it is at the lure: its mouth there
            add a,32
            ld b,a
            ld a,(iy+0)
            bit 0,(ix+3)
            jr nz,.l
            neg
.l:         add a,b
            ld b,a
            ld a,(runs)             ; it tugs
            ld c,a
            ld a,(doing)
            cp 3
            jr nz,.q
            ld a,c
            or a
            jr z,.q
            ld a,(clock)
            and 2
            add a,b
            ld b,a
.q:         ld (ix+1),b
            ld a,(lurd)
            ld (ix+2),a
            ret
swims:      ld a,(ix+0)
            cp BOOT
            ld a,1                  ; (a boot drifts)
            jr z,.on
            ld a,(iy+1)
.on:        add a,(ix+6)
            ld b,a
            and 3
            ld (ix+6),a
            ld a,b
            srl a
            srl a
            bit 0,(ix+3)
            jr z,.r
            neg
.r:         add a,(ix+1)
            ld (ix+1),a
            cp 4
            jr c,.gone
            cp 188
            jr nc,.gone
            ld a,(ix+4)
            cp 3
            ret z
            ld a,(clock)            ; up and down to where it likes to be
            and 7
            jr nz,.look
            ld a,(ix+7)
            cp (ix+2)
            jr z,.new
            jr c,.up
            inc (ix+2)
            jr .look
.up:        dec (ix+2)
            jr .look
.new:       call depth
.look:      ld a,(doing)            ; does it see the lure?  Only a lure that moves
            or a
            ret nz
            ld a,(jig)
            or a
            ret z
            ld a,(clock)
            and 7
            ret nz
            ld a,(ix+1)
            sub 32
            ld b,a
            ld a,(lurx)
            sub b
            call abs
            cp 42
            ret nc
            ld a,(lurd)
            sub (ix+2)
            call abs
            cp 13
            ret nc
            call rnd
            and 7
            cp (iy+2)
            ret c
            ld (ix+4),1
            ld (ix+5),90
            ret
.gone:      ld (ix+0),255
            call rnd
            and 63
            add a,15
            ld (ix+5),a
            ret
; it comes nearer
looks:      ld a,(doing)            ; (another was quicker)
            or a
            jp nz,.no
            dec (ix+5)
            jr z,.no
            ld a,(lurx)               ; where its mouth is to go
            add a,32
            ld c,a
            sub (ix+1)
            ld b,0
            jr nc,.r
            inc b
.r:         ld a,(ix+1)
            sub c
            call abs
            cp (iy+0)               ; so close that it would have to turn: it keeps its way
            jr c,.k
            ld (ix+3),b
.k:         ld a,(iy+0)
            bit 0,(ix+3)
            jr nz,.l
            neg
.l:         add a,c
            sub (ix+1)
            jr z,.ok
            ld b,1
            jr nc,.p
            ld b,-1
.p:         ld a,(ix+1)
            add a,b
            ld (ix+1),a
.ok:        ld a,(lurd)
            cp (ix+2)
            jr z,.lev
            ld b,1
            jr nc,.d
            ld b,-1
.d:         ld a,(clock)
            rra
            ret c
            ld a,(ix+2)
            add a,b
            ld (ix+2),a
            ret
.lev:       ld a,(ix+1)
            sub c
            call abs
            sub (iy+0)
            call abs
            cp 2
            ret nc
            ld (ix+4),2             ; at the lure
            ld (who),ix
            ld a,1
            ld (doing),a
            call rnd
            and 31
            add a,16
            ld (mtime),a
            ret
.no:        ld (ix+4),0
            ret
born:       dec (ix+5)
            ret nz
            call rnd
            and 7
            ld e,a
            ld d,0
            ld hl,COMES
            add hl,de
            ld a,(s_mode)           ; shore or boat, day or night
            add a,a
            ld b,a
            ld a,(s_night)
            add a,b
            add a,a
            add a,a
            add a,a
            ld e,a
            add hl,de
            ld a,(hl)
            ld (ix+0),a
            call kind
            ld (ix+4),0
            ld (ix+6),0
            call rnd
            and 1
            ld (ix+3),a
            ld a,6
            jr z,.w
            ld a,186
.w:         ld (ix+1),a
            call depth
            ld a,(ix+7)
            ld (ix+2),a
            ret
; a row it likes, between its two
depth:      ld a,(iy+6)
            sub (iy+5)
            inc a
            ld b,a
            call rnd
            and 31
.m:         cp b
            jr c,.in
            sub b
            jr .m
.in:        add a,(iy+5)
            ld (ix+7),a
            ret
abs:        ret nc
            neg
            ret

; ---------------------------------------------------------------- the picture
water:      ld a,(clock)
            rrca
            rrca
            rrca
            and 3
picture:    add a,a                 ; picture A -> BUF
            add a,a
            add a,a
            add a,HIGH($C000)
            ld h,a
            ld l,0
            ld de,BUF
            ld a,7
            out ($37),a
            ld a,14
.r:         push af
            call ldi32
            call ldi32
            call ldi32
            call ldi32
            call pollfs
            pop af
            dec a
            jr nz,.r
            ld a,3
            out ($37),a
            ret
scene:      call water
            call line
            ld ix,fish
            ld b,FISHES
.f:         push bc
            push ix
            ld a,(ix+0)
            inc a
            jr z,.n
            dec a
            ld h,(ix+1)
            ld l,(ix+2)
            ld b,(ix+3)
            ld c,a
            ld a,h
            sub 32
            ld h,a
            ld a,c
            call drawkind
.n:         pop ix
            pop bc
            ld de,FISHN
            add ix,de
            djnz .f
            ld a,(lurx)
            sub 2
            ld c,a
            call lurey
            sub 1
            ld b,a
            ld ix,S_LURE
            jp sprite
; which row the lure is on: it dips under a nibble, and goes down when it is taken
lurey:      ld a,(doing)
            ld b,a
            ld a,(lurd)
            dec b
            jr z,.nib
            dec b
            ret nz
            add a,3
            ret
.nib:       ld b,a
            ld a,(clock)
            rrca
            rrca
            and 1
            add a,b
            ret
; kind A, its middle at H (signed), L, looking B (1 left)
drawkind:   push hl
            ld c,a
            add a,a
            add a,a
            add a,b
            add a,b
            ld e,a
            ld a,(clock)            ; its tail
            rrca
            rrca
            rrca
            and 1
            add a,e
            add a,a
            ld e,a
            ld d,0
            ld hl,FISHT
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            pop ix
            ld a,c
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld iy,KINDS
            add iy,de
            pop hl
            ld a,h                  ; -32 to 159
            sub (iy+0)
            cp 128
            jr c,.in
            cp 208                  ; past the right edge, not before the left
            ret c
.in:        ld c,a
            ld a,l
            sub (iy+7)
            ld b,a
            jp sprite
; the line, from the rod to the lure: a dot in every row
line:       call lurey
            sub 4
            ret c
            ret z
            ld b,a                  ; rows
            ld a,(lurx)
            sub 64
            ld l,0                  ; HL = how far to the side in every row, in 256ths
            push af
            jr nc,.p
            neg
.p:         ld h,a
            ld c,b
            ld a,h                  ; 256 A / B
            ld de,0
            ld l,0
            ld h,0
            push bc
            ld b,16
            ld d,a
            ld e,0
.dv:        sla e
            rl d
            adc hl,hl
            ld a,l
            sub c
            jr c,.ds
            ld l,a
            inc e
.ds:        djnz .dv
            pop bc
            pop af
            jr nc,.pos
            xor a                   ; to the left
            sub e
            ld e,a
            sbc a,a
            sub d
            ld d,a
.pos:       ld hl,64*256+128
            ld iy,BUF+4*32
.l:         push de
            push bc
            ld a,h
            rrca
            rrca
            and 31
            ld c,a
            ld b,0
            push iy
            add iy,bc
            ld a,h
            and 3
            ld c,a
            push hl
            ld hl,DOTS
            add hl,bc
            ld a,(hl)
            ld c,a
            cpl
            and (iy+0)
            ld b,a
            ld a,c
            and LINEC
            or b
            ld (iy+0),a
            pop hl
            pop iy
            ld bc,32
            add iy,bc
            pop bc
            pop de
            add hl,de
            djnz .l
            jp pollkeep
DOTS:       db $C0,$30,$0C,$03
LINEC       equ $00                 ; buff by day, green by night

; ================================================================ the chart, and the book of fish
chart:      ld a,(s_more+(F_MAP-16)/8) ; no map yet?  Then there is only the book
            and 1<<(F_MAP&7)
            ld (hasmap),a
            ld a,0
            jr nz,.has
            inc a
.has:       ld (page),a
            call whereami
            ld (cury),a
            ld a,b
            ld (curx),a
            call choose
            call bake
cframe:     call pollkeep
            call controls
            ld a,(s_dev)            ; DEV: D, and back to the menu
            or a
            jr z,.nodev
            ld a,($68FD)
            bit 3,a
            jr nz,.nodev
            xor a
            ld (s_go),a
            inc a
            jp nextprog
.nodev:     ld a,(page)
            or a
            ld a,(pressed)
            jr z,.cc
            and 16+32+64            ; the book: any of them, and back
            jp nz,goback
            jr .same
.cc:        bit 5,a
            jp nz,goback
            bit 6,a
            jr z,.nob
            ld a,1
            ld (page),a
            ld a,FX_TICK
            call sfx
            jr .same
.nob:       bit 4,a
            jr z,.mv
            call course             ; SPACE: that is where we are going
            jp z,goback
.mv:        ld a,(pressed)          ; from island to island: one for every press, and on and on while it is held
            and 15
            ld b,10
            jr nz,.hop
            ld a,(held)
            and 15
            jr z,.same
            ld hl,again
            dec (hl)
            jr nz,.same
            ld b,5
.hop:       ld c,a
            ld a,b
            ld (again),a
            ld a,(chosen)
            ld b,4
            ld hl,HOPS
.h:         push hl
            rr c
            jr nc,.hn
            add a,a
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
.hn:        pop hl
            inc hl
            djnz .h
            ld hl,chosen
            cp (hl)
            jr z,.same
            ld (hl),a
            ld a,FX_TICK
            call sfx
.same:      ld a,(page)
            call picture
            ld a,(page)
            or a
            jr nz,.book
            call islands
            call leads
            call heading
            ld hl,(chosen)          ; the frame round what is chosen: all of it is on the paper wherever that lies
            ld h,0
            add hl,hl
            ld de,MARKS
            add hl,de
            ld a,(hl)
            sub 12                  ; (tools/chart.py: BOX)
            ld c,a
            inc hl
            ld a,(hl)
            sub 6
            ld b,a
            ld ix,S_FRAME0
            ld a,(clock)
            and 8
            jr z,.fr
            ld ix,S_FRAME1
.fr:        call sprite
            call saychosen
            jr .p
.book:      call book
            ld a,(hasmap)
            or a
            ld hl,p_book
            jr nz,.has2
            ld hl,p_nomap
.has2:      ld de,panwant
            ld bc,32
            ldir
            jr z,.p
            ld a,(s_fish)           ; how many of eight
            ld b,8
            ld c,1
.c:         rrca
            jr nc,.z
            inc c
.z:         djnz .c
            ld a,c
            dec a
            ld (panwant+PBOOKN),a
.p:         ld a,(clock)            ; (it puts up two letters a picture)
            rra
            call c,panfind
            call present
            ld hl,clock
            inc (hl)
            jp cframe
hasmap:     db 0
; where the bird leads: it sits there (src/sea.asm: guide)
leads:      ld a,(s_isle)
            ld c,a
            ld a,(s_course)
            cp c
            jr z,.story
            cp NPLACE
            jr c,.at
.story:     ld hl,STORY
.s:         ld a,(hl)
            inc hl
            cp 255
            ret z
            call flagup
            ld a,(hl)
            inc hl
            jr nz,.s
.at:        ld l,a
            ld a,(clock)            ; it hops
            rrca
            rrca
            rrca
            and 1
            add a,5
            ld b,a
            ld h,0
            add hl,hl
            ld de,MARKS
            add hl,de
            ld a,(hl)
            inc hl
            ld c,a
            ld a,(hl)
            sub b
            jr nc,.y
            xor a
.y:         ld b,a
            ld a,c
            add a,4                 ; (at its right shoulder)
            ld c,a
            ld ix,S_BIRDY
            jp sprite
; flag A: NZ = it is up.  HL stays
flagup:     push hl
            ld e,a
            rrca
            rrca
            rrca
            and 31
            ld hl,s_flags
            jr z,.f
            ld hl,s_flags2-1
            cp 1
            jr z,.f
            ld hl,s_more-2
.f:         ld d,0
            push de
            ld e,a
            add hl,de
            pop de
            ld a,e
            and 7
            ld b,a
            inc b
            ld a,128
.r:         rlca
            djnz .r
            and (hl)
            pop hl
            ret
; at sea: two dots ahead of the little sail, the way she heads
heading:    ld a,(s_back)
            or a
            ret nz
            call whereami
            ld c,b
            sub 5                   ; (the middle of the sail)
            ld b,a
            push bc
            ld a,(s_boat+7)
            add a,8
            rrca
            rrca
            and 60
            ld e,a
            ld d,0
            ld hl,PIPAT
            add hl,de
            pop bc
            call .one
.one:       ld a,(hl)
            inc hl
            push bc
            add a,c
            ld c,a
            ld a,(hl)
            inc hl
            add a,b
            ld b,a
            push hl
            ld ix,S_PIP
            call sprite
            pop hl
            pop bc
            ret
; the place nearest to (curx), (cury) -> (chosen).  Half dots across count like whole rows
choose:     ld hl,MARKS
.at:        ld bc,NPLACE*256+255    ; C = how near
            ld d,0
.l:         ld a,(curx)
            sub (hl)
            jr nc,.a
            neg
.a:         srl a
            ld e,a
            inc hl
            ld a,(cury)
            sub (hl)
            jr nc,.b
            neg
.b:         inc hl
            add a,e
            cp c
            jr nc,.n
            ld c,a
            ld a,d
            ld (chosen),a
.n:         inc d
            djnz .l
            ret
; its name, if we know it
saychosen:  ld hl,p_course
            ld de,panwant
            ld bc,32
            ldir
            ld a,(chosen)
            call isseen
            ret z
            ld a,(chosen)
            ld hl,NAMES
            ld de,NAMELEN
            or a
            jr z,.at
.l:         add hl,de
            dec a
            jr nz,.l
.at:        ld de,panwant+2
            ld bc,NAMELEN
            ldir
            ld a,(clock)            ; nothing left to find there: it says so now and then
            and 64
            ret z
            ld a,(chosen)
            call allfound
            ret nz
            ld hl,p_all
            ld de,panwant+14
            ld bc,17
            ldir
            ret
; Do we know place A?  NZ = yes
isseen:     ld e,a
            rrca
            rrca
            rrca
            and 3
            add a,LOW(s_seen)
            ld l,a
            ld h,HIGH(s_seen)
            ld a,e
            and 7
            ld b,a
            inc b
            ld a,128
.r:         rlca
            djnz .r
            and (hl)
            ret
; set the course for the place chosen, known or not: where to is the bird's business.  Z = done
course:     ld a,(chosen)
            ld (s_course),a
            ld a,FX_READY
            call sfx
            xor a
            ret
; where we are on the chart: B, A
whereami:   ld a,(s_back)
            or a
            jr nz,.land
            ld de,(s_boat+4)        ; at sea: from the boat's place.  51 units a dot, 114 a row (tools/fish.py: spot)
            ld hl,6300
            or a
            sbc hl,de
            jr nc,.y0
            ld hl,0
.y0:        ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            srl h
            srl h
            ld c,h
            ld hl,(s_boat+1)
            bit 7,h
            jr z,.x0
            ld hl,0
.x0:        ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            ld a,h
            add a,2
            ld b,a
            ld a,c
            inc a
            ret
.land:      ld a,(s_isle)
            add a,a
            ld e,a
            ld d,0
            ld hl,MARKS
            add hl,de
            ld b,(hl)
            inc hl
            ld a,(hl)
            ret
; Z: nothing is left to find at place A (areas.py: found)
allfound:   ld hl,FOUND
            ld b,a
            inc b
.skip:      dec b
            jr z,.f
.n:         ld a,(hl)
            inc hl
            inc a
            jr nz,.n
            jr .skip
.f:         ld a,(hl)
            inc hl
            cp 255
            ret z
            call flagup
            jr nz,.f
            or 1
            ret
; The map as we know it, made once in the second upper bank: the sea with every island ($C000), over it pieces of the paper ($D000) where nobody has been, and the little stars
bake:       ld a,7
            out ($37),a
            ld ix,$D800             ; whose piece is whose: row, first dot, the one after the last; 255
            ld c,0
.p:         push bc
            ld a,c
            call isseen
            ld (known),a
.s:         ld a,(ix+0)
            inc ix
            cp 255
            jr z,.next
            ld l,a
            ld e,(ix+0)
            ld a,(ix+1)
            inc ix
            inc ix
            sub e
            ld b,a
            ld a,(known)
            or a
            jr nz,.s
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,e
            rrca
            rrca
            and 31
            or l
            ld l,a
            ld a,h
            or $C0
            ld h,a
            ld a,e
            and 3
            inc a
            ld c,$03
.m:         rrc c
            rrc c
            dec a
            jr nz,.m
.d:         set 4,h                 ; dot by dot
            ld a,(hl)
            and c
            ld e,a
            res 4,h
            ld a,c
            cpl
            and (hl)
            or e
            ld (hl),a
            rrc c
            rrc c
            jr nc,.same
            inc hl
.same:      djnz .d
            call pollfs
            jr .s
.next:      pop bc
            inc c
            ld a,c
            cp NPLACE
            jr c,.p
            ld a,3
            out ($37),a
            xor a
            call picture
            ld hl,MARKS
            ld c,0
.l:         push bc
            push hl
            ld a,c
            call isseen
            jr z,.n
            pop hl
            push hl
            ld a,(hl)
            inc hl
            ld b,(hl)
            add a,9
            ld l,a
            ld a,b
            sub 5
            ld h,a
            ld a,c
            push hl
            call allfound
            pop bc
            jr nz,.n
            ld ix,S_DONE
            call sprite
.n:         call pollfs
            pop hl
            pop bc
            inc hl
            inc hl
            inc c
            ld a,c
            cp NPLACE
            jr c,.l
            ld a,7
            out ($37),a
            ld hl,BUF
            ld de,$C000
            ld a,VROWS
.r:         ld bc,32
            ldir
            push af
            call pollfs
            pop af
            dec a
            jr nz,.r
            ld a,3
            out ($37),a
            ret
; where we are
islands:
            ld a,(clock)            ; it winks
            and 12
            ret z
            call whereami
            ld c,a
            ld a,(s_back)
            or a
            jr nz,.shore
            ld a,b
            sub 4
            ld b,a
            ld a,c
            sub 9
            jr nc,.y
            xor a
.y:         ld c,b
            ld b,a
            jr .dr
.shore:     ld a,b                  ; ashore: moored to its left
            sub 12
            ld b,c
            ld c,a
            dec b
            dec b
.dr:
            ld ix,S_SAIL
            jp sprite

; ================================================================ the whole world, from the top of the lamp (tools/lookout.py)
; The sheet, 384 x 208 dots: 170 rows of it at $C000 of the second upper bank, the other 38 at $C000 of this one
SHEETW      equ 96
world:      ld a,$09
            call set_rest
            ld b,32                 ; (no curtain: the picture stands until we rise from it.  Only the panel is emptied)
            ld hl,panhas
.ph:        ld (hl),255
            inc hl
            djnz .ph
            call pollfs             ; (in the blanking)
.vs:        call pollfs
            jr z,.vs
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,255
            ld (hl),$AA
            ldir
            ld a,1                  ; (its drawings want the night's colours)
            call loadx
            ld a,FX_GUST1
            call sfx
            xor a                   ; ---- up we go
.up:        push af
            call zoompic
            pop af
            inc a
            cp ZOOMN
            jr c,.up
            ld hl,WORLDU*4
            ld a,(s_night)
            or a
            jr z,.d
            ld hl,WORLDU*4+40
.d:         push hl
            ld de,$C000
            ld bc,32*256+7
            call sectors
            pop hl
            ld de,32
            add hl,de
            ld de,$C000
            ld bc,8*256+3
            call sectors
            ld c,0                  ; clouds where nobody has been: once, into the sheet itself
.cl:        push bc
            ld a,c
            call isseen
            pop bc
            push bc
            ld a,c
            call z,stamp
            pop bc
            inc c
            ld a,c
            cp NPLACE
            jr c,.cl
            ld a,HOMEX
            ld (vx),a
            ld a,HOMEY
            ld (vy),a
wframe:     call pollkeep
            call controls
            ld a,(pressed)
            bit 4,a
            jr z,.k
            call course
            jp z,down
.k:         ld a,(pressed)
            and 32+64
            jp nz,down
            ld a,(held)             ; four dots, or two rows, a picture
            ld c,a
            ld hl,vx
            bit 3,c
            jr z,.r
            ld a,(hl)
            cp SHEETW-32
            jr nc,.r
            inc (hl)
.r:         bit 2,c
            jr z,.l
            ld a,(hl)
            or a
            jr z,.l
            dec (hl)
.l:         inc hl
            bit 1,c
            jr z,.dn
            ld a,(hl)
            cp 208-VROWS
            jr nc,.dn
            inc (hl)
            inc (hl)
.dn:        bit 0,c
            jr z,.u
            ld a,(hl)
            or a
            jr z,.u
            dec (hl)
            dec (hl)
.u:         call sheetview
            ld a,(vx)               ; what is in the middle?
            add a,a
            add a,32
            ld (curx),a
            ld a,(vy)
            add a,28
            ld (cury),a
            ld hl,WMARKS
            call choose.at
            ld a,(chosen)
            ld de,18
            ld ix,S_HERE
            call wsprite
            ld a,(clock)
            and 12
            jr z,.nb
            ld a,(s_isle)           ; our boat, and the lamp on Callow
            ld de,2
            ld ix,S_SAIL
            call wsprite
.nb:        ld a,(clock)
            and 31
            cp 6
            jr nc,.ns
            xor a
            ld de,20
            ld ix,S_STAR
            call wsprite
.ns:        call saychosen
            ld a,(clock)
            rra
            call c,panfind
            call sounds
            call present
            ld hl,clock
            inc (hl)
            jp wframe
down:       ld a,HOMEX              ; ---- back to over Callow, and down
            ld hl,vx
            call .to
            ld a,HOMEY/2
            inc hl
            srl (hl)
            call .to
            sla (hl)
            push af
            call sheetview
            call present
            ld hl,clock
            inc (hl)
            pop af
            ld hl,vx
            ld a,(hl)
            cp HOMEX
            jr nz,down
            inc hl
            ld a,(hl)
            cp HOMEY
            jr nz,down
            ld a,FX_GUST1
            call sfx
            ld a,ZOOMN-1
.dn:        push af
            call zoompic
            pop af
            sub 1
            jr nc,.dn
            jp goback
.to:        sub (hl)                ; (HL) goes to A, two at a time
            ret z
            jr c,.less
            inc (hl)
            dec a
            ret z
            inc (hl)
            ret
.less:      dec (hl)
            inc a
            ret z
            dec (hl)
            ret
; picture A of the way up
zoompic:    ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld de,ZOOMU*4
            ld a,(s_night)
            or a
            jr z,.d
            ld de,ZOOMU*4+ZOOMN*4
.d:         add hl,de
            ld de,BUF
            ld bc,4*256+3
            call sectors
            call present
            ld hl,clock
            inc (hl)
            ret
; row A of the sheet -> HL, and its bank is there
sheetrow:   cp 170
            ld b,7
            jr c,.b
            sub 170
            ld b,3
.b:         ld l,a
            ld a,b
            out ($37),a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,de               ; x 3 x 32
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            add a,$C0
            ld h,a
            ret
sheetview:  ld a,(vy)
            ld c,a
            ld de,BUF
.r:         push bc
            push de
            ld a,c
            call sheetrow
            ld a,(vx)
            add a,l
            ld l,a
            jr nc,.n
            inc h
.n:         pop de
            call ldi32
            pop bc
            inc c
            ld a,c
            and 7
            jr nz,.np
            ld a,3
            out ($37),a
            push bc
            push de
            call pollkeep
            pop de
            pop bc
.np:        ld a,(vy)
            add a,VROWS
            cp c
            jr nz,.r
            ld a,3
            out ($37),a
            ret
; drawing IX over place A of the sheet, E rows above its middle
wsprite:    add a,a
            ld c,a
            ld b,0
            ld hl,WMARKS
            add hl,bc
            ld a,(vx)
            add a,a
            ld c,a
            ld a,(hl)               ; half dots: -32 to ... of the picture
            sub c
            jr c,.lf
            cp 68
            ret nc
            jr .x
.lf:        cp 248
            ret c
.x:         add a,a
            sub 5
            ld c,a
            inc hl
            ld a,(vy)
            ld b,a
            ld a,(hl)
            sub b
            jr c,.up
            cp 80
            ret nc
.up:        sub e
            cp 200
            jr nc,.y
            cp VROWS
            ret nc
.y:         ld b,a
            jp sprite
; clouds over place A
stamp:      add a,a
            ld c,a
            ld b,0
            ld hl,WMARKS
            add hl,bc
            ld a,(hl)
            srl a
            sub 6
            ld c,a                  ; C = its first cell
            inc hl
            ld a,(hl)
            sub 18
            ld b,a                  ; B = its first row
            ld ix,WCLOUD
            ld iyl,36
.r:         ld a,b
            cp 208
            jr nc,.skip
            push bc
            ld l,c
            push hl
            call sheetrow
            pop de
            ld a,e
            add a,l
            ld l,a
            jr nc,.n
            inc h
.n:         ld b,12
.c:         ld a,(hl)
            and (ix+0)
            or (ix+1)
            ld (hl),a
            inc hl
            inc ix
            inc ix
            djnz .c
            ld a,3
            out ($37),a
            pop bc
            jr .on
.skip:      ld de,24
            add ix,de
.on:        inc b
            ld a,iyl
            and 7
            jr nz,.np
            push bc
            call pollkeep
            pop bc
.np:        dec iyl
            jr nz,.r
            ret
book:       ld a,(s_fish)
            ld c,a
            ld b,0
.l:         push bc
            ld a,b
            and 3
            rrca
            rrca
            rrca
            add a,16
            ld h,a
            ld l,11
            bit 2,b
            jr z,.u
            ld l,39
.u:         srl c
            ld a,b
            jr nc,.no
            push af
            push hl
            ld b,0
            call drawkind
            pop hl
            pop af
            call name
            jr .n
.no:        ld a,h                  ; nobody has caught this one
            rrca
            rrca
            and 31
            ld e,a
            ld a,l
            sub 2
            ld l,a
            ld h,0
            ld d,h
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            ld de,BUF
            add hl,de
            ex de,hl
            ld a,G_WHAT
            call ink
.n:         pop bc
            srl c
            inc b
            ld a,b
            cp 8
            jr c,.l
            ret
; Letter A at DE as on paper: the font's colours are the panel's
ink:        push de
            call glyph
            pop hl
            ld c,$FF                ; red on yellow
.d:         ld b,5
.r:         ld a,(hl)
            xor c
            ld (hl),a
            ld a,l
            add a,32
            ld l,a
            jr nc,.n
            inc h
.n:         djnz .r
            ret                     ; (DE is one further)
; its name (A) under it, eight letters
name:       ld c,a
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,SHORT
            add hl,de
            ld a,c
            and 3
            rlca
            rlca
            rlca
            ld e,a
            ld d,HIGH(BUF+20*32)
            ld a,e
            add a,LOW(BUF+20*32)
            ld e,a
            bit 2,c
            jr z,.t
            ex de,hl
            ld bc,28*32
            add hl,bc
            ex de,hl
.t:         ld b,8
.l:         ld a,(hl)
            inc hl
            push hl
            push bc
            cp G_SPACE
            jr z,.sp
            call ink
            jr .d
.sp:        inc de
.d:         pop bc
            pop hl
            djnz .l
            jp pollkeep

; ================================================================ keys, panel, sound
; held, pressed: 0 up, 1 down, 2 left, 3 right, 4 SPACE, 5 RETURN, 6 the chart
controls:   ld e,0
            ld a,($68EF)
            bit 5,a                 ; M
            jr nz,.k1
            set 2,e
.k1:        bit 3,a                 ; ,
            jr nz,.k2
            set 3,e
.k2:        bit 4,a                 ; SPACE
            jr nz,.k3
            set 4,e
.k3:        ld a,($68FE)
            bit 4,a                 ; Q
            jr nz,.k4
            set 0,e
.k4:        ld a,($68FD)
            bit 4,a                 ; A
            jr nz,.k5
            set 1,e
.k5:        ld a,($68BF)
            bit 2,a                 ; RETURN
            jr nz,.k6
            set 5,e
.k6:        ld a,($68FB)
            bit 3,a                 ; C
            jr nz,.k7
            set 6,e
.k7:        ld a,(joyok)
            or a
            jr z,.k8
            in a,($2C)              ; joystick 1 (active low)
            cpl
            and 15
            or e
            ld e,a
            in a,($2E)
            cpl
            and 16
            or e
            ld e,a
            in a,($2D)
            cpl
            and 16
            add a,a
            or e
            ld e,a
.k8:        ld a,(held)
            cpl
            and e
            ld (pressed),a
            ld a,e
            ld (held),a
            ret
message:    ld (msgp),hl
            ld (msgt),bc
            ret
hud:        ld a,(clock)            ; every second picture (panel puts up two letters at a time)
            rra
            ret c
            ld hl,(msgt)
            ld a,h
            or l
            jr z,.usual
            dec hl
            ld a,h
            or l
            jr z,.last
            dec hl
.last:      ld (msgt),hl
            ld hl,(msgp)
            jr .put
.usual:     ld a,(s_night)          ; by day, with Nob waiting for his soupfish: now and then a word about it
            or a
            jr nz,.idle
            ld a,(s_bag)
            or a
            jr nz,.idle
            ld a,(s_flags2)         ; Nob has asked (bit 3), and we have no pen for it yet (bit 4)
            and 8+16
            cp 8
            jr nz,.idle
            ld a,(clock)
            rla
            ld hl,p_dark
            jr c,.now
.idle:      ld hl,p_idle
.now:       ld a,(doing)
            cp 3
            jr nz,.put
            ld hl,p_reel
            ld a,(runs)
            or a
            jr z,.put
            ld hl,p_run
.put:       ld de,panwant
            ld bc,32
            ldir
            ld a,(doing)            ; how tight the line is: ten letters of eight each
            cp 3
            jr nz,.done
            ld hl,panwant+21
            ld a,(tens)
            srl a
            ld b,10
.bar:       cp 4
            jr nc,.f
            add a,G_BAR
            ld (hl),a
            xor a
            jr .n
.f:         ld (hl),G_BAR+4
            sub 4
.n:         inc hl
            djnz .bar
.done:      jp panfind
; no tune under water: now and then a bubble, or a wave overhead
sounds:     ld hl,airt
            dec (hl)
            ret nz
            call rnd
            and 63
            add a,45
            ld (hl),a
            ld a,(fxp+1)
            or a
            ret nz
            ld a,(doing)
            or a
            ret nz
            call rnd
            and 1
            ld a,FX_WAVE
            jp z,sfx
            ld a,FX_BUBBLE
            jp sfx
RINGS       equ 0
            include "play.asm"
; ---------------------------------------------------------------- what changes
held:       db $FF
dark:       db 0
again:      db 0
curx:       db 0
cury:       db 0
chosen:     db 0
vx:         db 0
vy:         db 0
pressed:    db 0
msgp:       dw 0
msgt:       dw 0
airt:       db 30
doing:      db 0
jig:        db 0
lurx:         db 56
lurd:         db 20
upt:        db 0
mtime:      db 0
who:        dw 0
tens:       db 0
slack:      db 0
runs:       db 0
got:        db 0
known:      db 0
leave:      db 0
page:       db 0
fish:       db 255,0,0,0,0,5,0,0,0
            db 255,0,0,0,0,30,0,0,0
            db 255,0,0,0,0,70,0,0,0
engineend:
            assert $ <= $6000
            org $9000
            dw IDENT
            include "../build/xdata.inc"
dataend:
            assert $ <= $C000
