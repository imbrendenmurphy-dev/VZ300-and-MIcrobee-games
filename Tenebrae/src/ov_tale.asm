; =====================================================================
; The Librarian, and the last candle (what becomes of it: ov_show.asm).  Loaded over the solid ground when it is wanted.
; =====================================================================
            include "../build/main.inc"
FX          equ BUF+1832            ; what comes with each picture of a film: a sound, whether it shakes, (two the fights use), the tune from here on + 1 (0: as before), its colours
            org COLL
            jp shop
            jp last                 ; the fifteenth candle.  C = not yet

done:       ld a,$FF
            ld (held),a
            xor a
            ld (pressed),a
            ld (jbuf),a
            ret
; ---------------------------------------------------------------- picture (cu): fetch it, sound, shake, show it
picture:    call fetched
shown_:     ld a,(FX)
            or a
            call nz,sfx
            ld a,(FX+5)
            ld (css),a
            ld a,(FX+4)
            or a
            jr z,.song
            dec a
            call set_song
.song:      ld a,(FX+1)
            or a
            jr z,.still
            ld hl,BUF+55*32
            ld de,BUF+56*32
            ld bc,32
            ldir
            ld a,LOW(BUF)+32
            ld (bufat),a
.still:     call present
            ld hl,BUF
            ld (bufat),hl
            ret
fetched:    ld hl,(cu)
            xor a
            call unit_ask
            ld a,8
            call tickpoll
            call controls
            ld a,28
            call tickpoll
            call unit_get
            ret nc
.again:     xor a
            ld hl,(cu)
            call read_unit
            jr c,.again
            ret

; ================================================================ the fifteenth candle
last:       xor a
            ld (row),a
            call set_song
            ld hl,pan_last
            call panel_text
            call all_got            ; whoever has found everything may do a third thing
            ld a,3
            jr z,.n
            dec a
.n:         ld (many),a
            ld a,F_SING
            call sfx
.again:     ld hl,CHOICEU
            ld (cu),hl
            ld b,24
.l:         push bc
            call fetched
            ld a,(many)
            ld b,a
            ld c,0
.opt:       push bc
            ld a,c
            ld hl,CHOICES
            call nth
            ld a,c
            call .at
            inc de
            inc de
            call print
            pop bc
            push bc
            ld a,(row)
            cp c
            ld a,c
            call z,.mark
            pop bc
            inc c
            djnz .opt
            call shown_
            ld hl,(cu)
            inc hl
            ld (cu),hl
            pop bc
            ld a,(pressed)
            ld c,a
            and $A0
            jr nz,.not
            bit 4,c
            jr nz,.so
            ld a,c
            and 3
            jr z,.on
            ld hl,row
            rrca                    ; up?
            ld a,(hl)
            jr nc,.dn
            dec a
            jp p,.set
            ld a,(many)
            dec a
            jr .set
.dn:        inc a
            push hl
            ld hl,many
            cp (hl)
            pop hl
            jr c,.set
            xor a
.set:       ld (hl),a
            ld a,F_GLANCE
            call sfx
.on:        djnz .l
            jr .again
.not:       call leave
            scf
            ret
.so:        call done
            ld a,(row)
            add a,4                 ; which film, then
            or a
            ret
.mark:      call .at
            ld a,G_MARK
            jp glyph
.at:        push hl
            ld l,a                  ; row A of the list -> DE.  Six rows each.  Keeps HL
            ld h,0
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF+37*32+9
            add hl,de
            ex de,hl
            pop hl
            ret
; Has she found everything?  Z = yes
all_got:    ld hl,items_got
            ld de,ALLOF
            ld b,24
.l:         ld a,(de)
            ld c,a
            and (hl)
            cp c
            ret nz
            inc hl
            inc de
            djnz .l
            ret
; ================================================================ the Librarian
shop:       ld a,F_OWL
            call sfx
            ld hl,pan_shop
            call panel_text
            xor a
            ld (row),a
            ld hl,s_hello
.redraw:    ld (says),hl
.again:     xor a
            ld (shut),a
            ld hl,SHOPU
            call page
            ld hl,t_lib
            ld de,BUF+1*32+14
            call print
            ld hl,(wax)
            ld de,BUF+1*32+29
            call number16
            ld b,0                  ; what he has
.goods:     push bc
            ld a,b
            call at                 ; -> DE
            push de
            inc de
            ld a,b
            ld hl,GOODS
            call nth
            call print
            pop de
            pop bc
            push bc
            ld a,b
            cp 4
            jr z,.free
            push de
            call price              ; -> HL, C = he has none left
            pop de
            push af
            ld a,e
            add a,17
            ld e,a
            jr nc,.nc
            inc d
.nc:        pop af
            jr c,.sold
            call number16
            jr .free
.sold:      ld hl,t_sold
            dec de
            call print
.free:      pop bc
            inc b
            ld a,b
            cp 5
            jr c,.goods
            ld hl,(says)
            ld de,BUF+44*32+1
            call lines
.wait:      ld hl,blink
            inc (hl)
            ld b,0                  ; the mark
.mk:        push bc
            ld a,b
            call at
            ld a,(row)
            cp b
            ld a,G_SP
            jr nz,.pm
            ld a,(blink)
            and 8
            ld a,G_SP
            jr nz,.pm
            ld a,G_MARK
.pm:        call glyph
            pop bc
            inc b
            ld a,b
            cp 5
            jr c,.mk
            call wink
            call controls
            call present
            ld a,(pressed)
            and $A0
            jp nz,leave
            ld a,(pressed)
            bit 4,a
            jr nz,.buy
            and 3
            jr z,.wait
            rrca                    ; up?
            ld hl,row
            ld a,(hl)
            jr nc,.dn
            dec a
            jp p,.setr
            ld a,4
            jr .setr
.dn:        inc a
            cp 5
            jr c,.setr
            xor a
.setr:      ld (hl),a
            ld hl,ABOUT
            call nth
.say:       ld a,F_WAX
            call sfx
            jp .redraw
.buy:       ld a,(row)
            cp 4
            jr z,.talk
            call price
            jr c,.none
            ex de,hl
            ld hl,(wax)
            or a
            sbc hl,de
            jr c,.poor
            ld (wax),hl
            ld a,(row)
            or a
            jr nz,.thing
            ld hl,whet              ; a keener edge
            inc (hl)
            jr .sold1
.thing:     ld b,a                  ; coat 1, chart 2, powder 4
            ld a,$80
.bit:       rlca
            djnz .bit
            ld hl,have
            or (hl)
            ld (hl),a
.sold1:     ld a,F_FOUND
            call sfx
            ld hl,s_thanks
            jp .redraw
.poor:      ld hl,s_poor
            jp .say
.none:      ld hl,s_none
            jp .say
.talk:      call gossip
            jp .say
; What he knows depends on what she has not done
gossip:     ld a,(arms)
            ld hl,g_pike
            bit 1,a
            ret z
            ld a,(got)
            ld hl,g_organ
            bit 0,a
            ret z
            ld hl,g_moth
            bit 1,a
            ret z
            ld a,(have)
            ld hl,g_ring
            bit 3,a
            ret z
            ld a,(arms)
            ld hl,g_chain
            bit 2,a
            ret z
            ld a,(got)
            ld hl,g_smoke
            bit 2,a
            ret z
            ld a,(got)
            ld hl,g_hound
            bit 3,a
            ret z
            ld a,(candles)
            cp NINE
            ld hl,g_more
            ret c
            cp 14
            jr nc,.last
            ld a,(items_got+LASTAT)
            and LASTBIT
            ld hl,g_end
            ret z
            ld hl,g_rest
            ret
.last:      call all_got
            ld hl,g_all
            ret z
            ld hl,g_last
            ret
; Row A of the list -> DE.  Keeps BC
at:         ld l,a
            ld h,0
            add hl,hl               ; 6 rows each: x 192
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF+9*32+12
            add hl,de
            ex de,hl
            ret
; What does row A cost?  -> HL.  C = she has it
price:      or a
            jr nz,.once
            ld a,(whet)
            cp 3
            ccf
            ret c
            inc a
            ld l,a
            ld h,0
            ld de,20
            ld h,d
            ld l,d
.x:         add hl,de
            dec a
            jr nz,.x
            or a
            ret
.once:      ld b,a
            ld e,a
            ld a,(have)
.r:         rrca
            djnz .r
            ret c
            ld d,0
            ld hl,PRICES-1
            add hl,de
            ld l,(hl)
            ld h,d
            or a
            ret
PRICES:     db 50,15,30
; He shuts his eyes now and then
wink:       ld a,(blink)
            and 63
            cp 60
            ld c,1
            jr nc,.w
            ld c,0
.w:         ld a,(shut)
            cp c
            ret z
            ld a,c
            ld (shut),a
            ld hl,EYES1
            or a
            jr nz,.x
            ld hl,EYES0
.x:         ld de,BUF+12*32+2
            ld b,EYEH
.row:       push bc
            ld bc,EYEW
            ldir
            ex de,hl
            ld bc,32-EYEW
            add hl,bc
            ex de,hl
            pop bc
            djnz .row
            ret

            include "pages.asm"
cu:         dw 0
many:       db 0
row:        db 0
shut:       db 0
says:       dw 0
            include "../build/tale.inc"
taleend:
