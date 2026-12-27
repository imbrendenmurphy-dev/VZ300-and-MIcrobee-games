; =====================================================================
;  Everything during which the castle stands still: the map, the saved game.  Loaded over the solid ground when it is wanted.
; =====================================================================
            include "../build/main.inc"
            org COLL
            jp save_it
            jp map                  ; (the Librarian has moved to ov_tale.asm)
            jp map
            jp sv_find              ; C = there is no game to go on with
            jp sv_get               ; C = it cannot be read
            jp sv_out

; ================================================================ written down
save_it:    ld a,(warm)
            ld (svwarm),a
            ld a,(sndout)
            ld (svout),a
            ld a,(testing)          ; only trying: the real game stays as it is
            or a
            ld hl,t_trying
            jr nz,.ok
            call sv_save
            ld hl,t_nosave          ; the card did not take it
            jr c,.ok
            call another
            ld hl,t_travel
            jr nc,.ok
            ld hl,t_rest
            jr .ok
.ok:        ld de,panwant+18
            ld bc,14
            ldir
            ld a,1
            ld (pandirt),a
            ld a,75
            ld (noticet),a
            ret
; Only where the sound goes is new in the saved game
sv_out:     call sv_get
            ret c
            ld a,(sndout)
            ld (svout),a
            jp sv_save
sv_get:     call sv_find
            ret c
            ld de,10
            add hl,de
            ld de,sv0
            ld bc,sv1-sv0
            ldir
            ld a,(svwarm)
            ld (warm),a
            or a
            ret

; ================================================================ the map, a wing at a time.  The cursor keys: the wings next to it, once we have been there.  Fire: this wing in the other castle
PG_ITEMS    equ BUF+1792            ; what comes with each page: what can be taken (dw x, y  db what: in the wing), its number, its name
PG_ID       equ PG_ITEMS+40
PG_NAME     equ PG_ITEMS+41
PG_STONE    equ BUF+2044            ; (of the whole castle's page: four rows of stone)
map:        ld a,(css)
            push af
            ld a,(warm)
            ld (shown),a
            ld a,(zslot)
            ld (wing),a
            ld a,F_GLANCE
            call sfx
            ld a,(pressed)          ; up, at a coffin
            rrca
            jr nc,map_wing
            call another
            jp nc,travel
map_wing:   ld hl,pan_map
            call panel_text
.load:      call draw_wing
            jp map_wait
draw_wing:  ld a,(shown)
            or a
            jr z,.c
            ld a,$10
.c:         ld (css),a
            ld a,(shown)
            or a
            ld a,(wing)
            jr z,.p
            add a,12
.p:         ld l,a
            ld h,0
            ld de,MAPU
            add hl,de
            call page
            ld a,(wing)
            ld bc,(shown)
            call squares            ; what we have not seen stays dark
            ld de,BUF
            ld b,6
.row:       push bc
            push hl
            ld c,(hl)
            inc hl
            call map_eight
            ld c,(hl)
            call map_eight
            ex de,hl
            ld bc,7*32
            add hl,bc
            ex de,hl
            pop hl
            ld bc,8
            add hl,bc
            pop bc
            djnz .row
            ld hl,PG_NAME
            jp legend
map_wait:
.wait:      ld hl,blink
            inc (hl)
            ld a,(shown)
            ld hl,warm
            cp (hl)
            jr nz,.nothere
            ld a,(wing)
            ld hl,zslot
            cp (hl)
            jr nz,.nothere
            ld bc,(hx)
            ld a,b
            and 3
            ld b,a
            ld hl,(hy)
            ld de,-9
            add hl,de
            ld de,-384
.mod:       add hl,de
            jr c,.mod
            ld de,384
            add hl,de
            call hercol
            call plot
.nothere:   ld a,(have)             ; the chart: whatever has not been taken yet
            and 2
            call nz,lamps
            call controls
            call present
            ld a,(pressed)
            and $A0
            jr nz,map_out
            ld a,(wing)
            ld c,a                  ; C = where to, B = which castle
            ld a,(shown)
            ld b,a
            ld a,(pressed)
            bit 6,a                 ; W
            jp nz,whole
            and $1F
            jp z,.wait
            bit 4,a
            jr nz,.turn
            ld e,-4
            rrca
            jr c,.go
            ld e,4
            rrca
            jr c,.go
            rrca
            jr c,.left
            ld a,c                  ; right: not past the edge
            and 3
            cp 3
            jp z,.wait
            ld e,1
            jr .go
.left:      ld a,c
            and 3
            jp z,.wait
            ld e,-1
.go:        ld a,c
            add a,e
            cp 12
            jp nc,.wait
            ld c,a
            jr .there
.turn:      ld a,b
            xor 1
            ld b,a
            ld a,c
            call over
            ld c,a
.there:     call been
            jp z,.wait              ; we have never been there
            ld a,c
            ld (wing),a
            ld a,b
            ld (shown),a
            ld a,F_GLANCE
            call sfx
            jp map_wing.load
map_out:
            pop af
            ld (css),a
            jp leave
; ---------------------------------------------------------------- from coffin to coffin, once the Organist is beaten.  Left, right: which; strike: there; up: the map as it always is
; BEDS (build.py): db where in (slept), its bit   dw x, y: all of them
; May she, and is there another than the one she lies in?  NC = yes.  IX = where she is
another:    ld a,(got)
            rrca
            ccf
            ret c
            ld ix,BEDS
            ld b,NBEDS
.here:      ld l,(ix+2)
            ld h,(ix+3)
            ld de,(restx)
            or a
            sbc hl,de
            jr nz,.no
            ld l,(ix+4)
            ld h,(ix+5)
            ld de,(resty)
            or a
            sbc hl,de
            jr nz,.no
            ld a,(warm)             ; (two may lie at the same place, one in each castle)
            ld c,a
            ld a,(ix+0)
            cp 12
            ld a,0
            ccf
            adc a,a
            cp c
            jr z,.found
.no:        ld de,6
            add ix,de
            djnz .here
            scf
            ret
.found:     push ix
            ld de,6
            call bed_on
            pop de
            push ix
            pop hl
            push de
            pop ix
            or a
            sbc hl,de
            scf
            ret z                   ; round again: there is only this one
            or a
            ret
; IX goes on by DE (6 or -6) to the next one she has lain in, round and round.  (She has lain in one at least)
bed_on:     add ix,de
            push ix
            pop hl
            ld bc,BEDS
            or a
            sbc hl,bc
            jr nc,.nl
            ld ix,BEDS+6*NBEDS-6
.nl:        push ix
            pop hl
            ld bc,BEDS+6*NBEDS
            or a
            sbc hl,bc
            jr c,.nh
            ld ix,BEDS
.nh:        ld c,(ix+0)
            ld b,0
            ld hl,slept
            add hl,bc
            ld a,(hl)
            and (ix+1)
            jr z,bed_on
            ret
travel:     push ix
            pop hl
            ld (lies),hl
            ld de,6                 ; the next one, to begin with
            call bed_on
            ld hl,pan_trav
            call panel_text
.show:      ld a,(ix+0)
            ld b,0
            cp 12
            jr c,.st
            sub 12
            inc b
.st:        ld (wing),a
            ld a,b
            ld (shown),a
            push ix
            call draw_wing
            pop ix
.wait:      ld hl,blink
            inc (hl)
            ld c,(ix+2)             ; it blinks: three marks side by side
            ld a,(ix+3)
            and 3
            ld b,a
            ld l,(ix+4)
            ld h,(ix+5)
            ld de,-9
            add hl,de
            ld de,-384
.mod:       add hl,de
            jr c,.mod
            ld de,384
            add hl,de
            push hl
            push bc
            call hercol
            call plot
            pop bc
            pop hl
            push hl
            push bc
            push hl
            ld hl,8
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            call hercol
            call plot
            pop bc
            pop hl
            push hl
            ld hl,-8
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            call hercol
            call plot
            push ix
            call controls
            call present
            pop ix
            ld a,(pressed)
            ld b,a
            and $A0
            jp nz,map_out
            bit 0,b
            jr nz,.map
            bit 4,b
            jr nz,.go
            ld de,6
            bit 3,b
            jr nz,.on
            ld de,-6
            bit 2,b
            jr z,.wait
.on:        call bed_on
            ld a,F_GLANCE
            call sfx
            jp .show
.map:       ld a,(warm)             ; the map, where she is
            ld (shown),a
            ld a,(zslot)
            ld (wing),a
            ld a,F_GLANCE
            call sfx
            jp map_wing
.go:        push ix
            pop hl
            ld de,(lies)
            or a
            sbc hl,de
            jp z,map_out            ; she is there
            ld l,(ix+2)
            ld h,(ix+3)
            ld (restx),hl
            ld l,(ix+4)
            ld h,(ix+5)
            ld (resty),hl
            ld a,(shown)
            inc a
            ld (goes),a
            ld a,F_CRADLE
            call sfx
            jp map_out
; Wing A, where the castle is turned over: what is at the top is at the bottom.  Keeps BC
over:       ld e,a
            and 12
            ld d,a
            ld a,e
            and 3
            add a,8
            sub d
            ret
; What colour she is just now: she blinks
hercol:     ld a,(blink)
            and 8
            ld a,$FF
            ret z
            ld a,$55
            ld de,(shown)
            bit 0,e
            ret z
            xor a
            ret
; Has she been in wing C of castle B?  Z = never.  Keeps BC
been:       push bc
            ld a,c
            ld c,b
            call squares
            ld de,7
            ld b,6
            xor a
.any:       or (hl)
            inc hl
            or (hl)
            add hl,de
            djnz .any
            pop bc
            or a
            ret

; ---------------------------------------------------------------- the whole castle at once: 32 x 12 dots a wing.  W: closer
WTOP        equ 7                   ; (pages.py, TOPROW)
whole:      ld a,F_GLANCE
            call sfx
            ld hl,pan_all
            call panel_text
.load:      ld a,(shown)
            ld l,a
            or a
            jr z,.c
            ld a,$10
.c:         ld (css),a
            ld a,l                  ; its walls first; then we look inside
            or a
            ld hl,FADEU
            ld ix,SQUARES
            ld de,seen
            jr z,.f0
            ld hl,FADEU+NFADE
            ld ix,SQUARES+144
            ld de,seen+144
.f0:        push de
            push ix
            ld b,NFADE
.fade:      push bc
            push hl
            call page
            call present
            pop hl
            inc hl
            pop bc
            djnz .fade
            ld a,(shown)
            add a,LOW(WHOLEU)
            ld l,a
            ld h,HIGH(WHOLEU)
            call page
            xor a
            ld (framed),a
            pop ix
            pop hl
            ld de,BUF+WTOP*32
            ld b,18
.row:       push bc
            ld b,8
.byte:      push bc
            ld a,(ix+0)             ; where there is nothing to see the page is right as it is
            inc ix
            cpl
            or (hl)
            ld c,a
            inc hl
            ld b,4                  ; two squares each: 2 x 2 dots
.two:       xor a
            rr c
            jr nc,.a
            ld a,$F0
.a:         rr c
            jr nc,.b
            or $0F
.b:         push hl
            push bc
            ld c,a
            ex de,hl
            call .dark
            ld de,32
            add hl,de
            call .dark
            ld de,-31
            add hl,de
            ex de,hl
            pop bc
            pop hl
            djnz .two
            pop bc
            djnz .byte
            ex de,hl
            ld bc,32
            add hl,bc
            ex de,hl
            pop bc
            djnz .row
.name:      ld hl,BUF+50*32         ; which wing: its name, if she has been there
            ld de,BUF+50*32+1
            ld bc,6*32-1
            ld (hl),$AA
            ldir
            ld a,(wing)
            ld c,a
            ld a,(shown)
            ld b,a
            call been
            ld a,12
            jr z,.dots
            ld a,c
.dots:      ld hl,WNAMES
            call nth
            call legend
.wait:      ld hl,blink
            inc (hl)
            ld a,(framed)           ; what is under the frame first
            or a
            call nz,frame
            ld a,(shown)
            ld hl,warm
            cp (hl)
            jr nz,.nothere
            ld hl,(hy)              ; / 32
            ld de,-12
            add hl,de
            call .by32
            ld a,l
            add a,WTOP
            ld c,a
            ld hl,(hx)
            call .by32
            ld b,l
            call hercol
            call spot
.nothere:   ld a,(have)             ; the chart
            and 2
            call nz,.things
            ld a,(blink)
            and 4
            call z,frame
            call controls
            call present
            ld a,(pressed)
            ld b,a
            and $A0
            jp nz,map_out
            bit 6,b
            jr nz,.closer
            bit 4,b
            jr nz,.turn
            ld a,(wing)
            ld c,a
            bit 0,b
            jr z,.nu
            sub 4
.nu:        bit 1,b
            jr z,.nd
            add a,4
.nd:        cp 12
            jr nc,.wait
            ld c,a
            and 3
            bit 2,b
            jr z,.nl
            or a
            jp z,.wait
            dec c
.nl:        bit 3,b
            jr z,.nr
            cp 3
            jp z,.wait
            inc c
.nr:        ld hl,wing
            ld a,c
            cp (hl)
            jp z,.wait
            ld a,(framed)           ; the frame goes with it
            or a
            push bc
            call nz,frame
            pop bc
            ld a,c
            ld (wing),a
            ld a,F_GLANCE
            call sfx
            jp .name
.turn:      ld hl,shown
            ld a,(hl)
            xor 1
            ld (hl),a
            ld a,(wing)             ; what is at the top is at the bottom
            call over
            ld (wing),a
            ld a,F_GLANCE
            call sfx
            jp .load
.closer:    ld a,(wing)
            ld c,a
            ld a,(shown)
            ld b,a
            call been
            jp z,.wait
            ld a,F_GLANCE
            call sfx
            jp map_wing
.by32:      add hl,hl
            add hl,hl
            add hl,hl
            ld l,h
            ld h,0
            ret
; (HL): only what C lets through; the rest is walled up
.dark:      ld a,l                  ; which row of the stone?
            rlca
            rlca
            rlca
            and 3
            add a,LOW(PG_STONE)
            ld (.st+1),a
            ld a,c
            cpl
            ld b,a
.st:        ld a,(PG_STONE)
            and b
            ld b,a
            ld a,(hl)
            and c
            or b
            ld (hl),a
            ret
; What has not been taken blinks: db which byte of items_got, its bit, across, down
.things:    ld hl,PG_ITEMS
.t:         ld a,(hl)
            cp $FF
            ret z
            inc hl
            ex de,hl
            ld hl,items_got
            add a,l
            ld l,a
            jr nc,.nc
            inc h
.nc:        ld a,(de)
            inc de
            and (hl)
            ex de,hl
            ld b,(hl)
            inc hl
            ld c,(hl)
            inc hl
            jr nz,.t
            push hl
            ld a,(blink)
            and 8
            ld a,$FF
            jr nz,.tc
            ld a,$AA
.tc:        call spot
            pop hl
            jr .t
; One dot of colour A at B across, C down
spot:       ld (.col+1),a
            ld l,c
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,b
            rrca
            rrca
            and 31
            ld e,a
            ld d,HIGH(BUF)
            add hl,de
            ld a,b
            and 3
            ld b,a
            inc b
            ld a,%11111100
.m:         rrca
            rrca
            djnz .m
            ld e,a
            cpl
.col:       and 0
            ld d,a
            ld a,(hl)
            and e
            or d
            ld (hl),a
            ret
; Round the wing: twice, and it is as it was
frame:      ld hl,framed
            ld a,(hl)
            xor 1
            ld (hl),a
            ld a,(wing)
            ld c,a
            and 3
            add a,a
            add a,a
            add a,a
            ld e,a                  ; 8 cells each
            ld a,c
            and 12                  ; / 4 x 12 rows
            ld l,a
            add a,a
            add a,l
            add a,WTOP
            ld l,a
            ld h,0
            ld d,HIGH(BUF)
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            call .line
            ld de,32
            add hl,de
            ld b,10
.side:      ld a,(hl)
            xor $C0
            ld (hl),a
            ld de,7
            add hl,de
            ld a,(hl)
            xor 3
            ld (hl),a
            ld e,25
            add hl,de
            djnz .side
.line:      push hl
            ld b,8
.l:         ld a,(hl)
            cpl
            ld (hl),a
            inc hl
            djnz .l
            pop hl
            ret
; Eight squares, bits of C: those not seen go dark.  DE = where; goes on
map_eight:  ld b,8
.sq:        rr c
            jr c,.seen
            push bc
            push hl
            push de
            ex de,hl
            ld de,31
            ld b,8
.d:         ld (hl),$AA
            inc hl
            ld (hl),$AA
            add hl,de
            djnz .d
            pop de
            pop hl
            pop bc
.seen:      inc de
            inc de
            djnz .sq
            ret
; Wing A of castle C -> HL = what we have seen of it: two bytes a row, eight on to the next
squares:    ld l,a
            and 3
            add a,a
            ld e,a
            ld a,l
            and 12                  ; x 12: six rows of eight for each four
            ld l,a
            add a,a
            add a,l
            add a,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,seen
            add hl,de
            bit 0,c
            ret z
            ld de,144
            add hl,de
            ret
; The name at HL; which castle, and how much of it all she has seen.  Of 200
legend:     ld de,BUF+50*32+1
            call print
            ld hl,t_stand
            ld a,(shown)
            or a
            jr z,.n
            ld hl,t_turn
.n:         ld de,BUF+50*32+18
            call print
            ld hl,seen
            ld ix,SQUARES
            call percent
            push af
            call percent            ; (HL, IX go on to the turned one)
            pop bc
            add a,b
            ld de,BUF+50*32+28
            jp number
; A mark of colour A for the place BC, HL
plot:       ld (.col+1),a
            ld a,l                  ; the row / 8, x 32
            and $F8
            ld l,a
            add hl,hl
            add hl,hl
            ld a,b                  ; the cell: / 32
            and 3
            ld d,a
            ld a,c
            ld b,5
.r:         srl d
            rra
            djnz .r
            ld e,a
            ld d,HIGH(BUF)
            add hl,de
            ld a,c                  ; which dot of the four
            rrca
            rrca
            rrca
            and 3
            ld b,a
            inc b
            ld a,%11111100
.m:         rrca
            rrca
            djnz .m
            ld e,a                  ; what stays
            call .one
            ld bc,-32
            add hl,bc
.one:       ld a,e
            cpl
.col:       and 0
            ld b,a
            ld a,(hl)
            and e
            or b
            ld (hl),a
            ret
; What is still to be had blinks
lamps:      ld a,(PG_ID)
            ld e,a
            ld a,(shown)
            or a
            ld a,e
            jr z,.s
            add a,12
.s:         ld e,a
            ld d,0
            ld hl,items_got
            add hl,de
            ld c,(hl)
            ld hl,PG_ITEMS
            ld b,8
.l:         push bc
            push hl
            rr c
            jr c,.n
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            bit 6,b                 ; (there is none)
            jr nz,.n
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld de,-9
            add hl,de
            ld a,(blink)
            and 8
            ld a,$FF
            jr nz,.c
            ld a,$AA
.c:         call plot
.n:         pop hl
            ld de,5
            add hl,de
            pop bc
            rr c
            djnz .l
            ret

            include "pages.asm"
            include "save.asm"
framed:     db 0
lies:       dw 0
shown:      db 0
wing:       db 0
            include "../build/menu.inc"
menuend:
