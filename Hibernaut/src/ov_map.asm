; =====================================================================
;  The map, travelling, the whole ark, and what we carry.  Loaded over the solid ground when W is pressed.
;  All in green, yellow, blue, red.  (plan() and chart() in build.py paint them; tools/demos.py films what we carry.)
; =====================================================================
            include "../build/main.inc"
            org COLL
NPAGES      equ 12                  ; the suit, the ten powers, how it stands

map:        xor a
            ld (trav),a
            ld a,(region)
            ld (shown),a
            ld a,F_GLANCE
            call sfx
            call old_book
            ld hl,rested            ; the cradle that we woke in knows us, though we have never gone back to it
            set 0,(hl)
.load:      xor a
            ld (css),a
            call blank
            ld a,(shown)
            ld hl,rgnames
            call nth14
            ld de,panwant+18
            ld bc,14
            ldir
            ld a,(shown)
            call bitof
            ld hl,warms
            and (hl)
            ld hl,t_warm
            jr nz,.cw
            ld hl,t_cold
.cw:        ld de,panwant+1
            ld bc,4
            ldir
.again:     ld a,(shown)
            call bitof
            ld hl,warms
            and (hl)
            add a,$FF               ; C = warm
            ld a,(shown)
            rla
            ld l,a
            ld h,0
            ld de,MAPU
            add hl,de
            xor a
            call read_unit
            jr c,.again
            ld a,(shown)            ; what we have not seen: only a hint of its rooms, green dots in the blue
            call x6
            ld hl,visited
            add hl,de
            ld de,BUF
            ld b,6
.row:       push bc
            ld a,(hl)
            inc hl
            push hl
            ld b,8
.col:       rrca
            jr c,.seen
            push af
            push bc
            push de
            ex de,hl
            ld b,8
.dk:        push bc
            ld c,$88
            bit 0,b
            jr z,.dkc
            ld c,$22
.dkc:       ld b,4
.dk4:       call dotted
            inc hl
            djnz .dk4
            ld de,28
            add hl,de
            pop bc
            djnz .dk
            pop de
            pop bc
            pop af
.seen:      inc de
            inc de
            inc de
            inc de
            djnz .col
            ld hl,7*32
            add hl,de
            ex de,hl
            pop hl
            pop bc
            djnz .row
.words:     ld hl,BUF+48*32         ; the words below it
            ld de,BUF+48*32+1
            ld bc,8*32-1
            ld (hl),$AA
            ldir
            ld a,(trav)
            ld hl,t_mapk
            or a
            jr z,.say
            ld hl,t_travk
            dec a
            jr z,.say
            ld hl,t_none
            dec a
            jr z,.say
            ld hl,t_notnow
.say:       ld de,BUF+49*32+1
            call print
            call spot               ; the mark: we, or the cradle to go to.  What lies under it is kept
            jr nc,.nomark
            ld (markat),hl
            ld de,under_
            ld b,4
.keep:      ld a,(hl)
            ld (de),a
            inc de
            push de
            ld de,32
            add hl,de
            pop de
            djnz .keep
            ld a,1
.nomark:    ld (ishere),a
.wait:      ld hl,blink
            inc (hl)
            ld a,(ishere)
            or a
            jr z,.nob
            ld hl,(markat)
            ld de,under_
            ld b,4
.mk:        ld a,(blink)
            and 8
            ld a,(de)
            jr nz,.mk1
            ld a,$FF
.mk1:       ld (hl),a
            inc de
            push de
            ld de,32
            add hl,de
            pop de
            djnz .mk
.nob:       ld a,(trav)             ; before a hearth burns the cradles only know their neighbours: say so by turns
            dec a
            jr nz,.nofar
            call far_ok
            jr nz,.nofar
            ld a,(blink)
            and 63
            jr nz,.nofar
            ld hl,BUF+49*32
            ld de,BUF+49*32+1
            ld bc,5*32-1
            ld (hl),$AA
            ldir
            ld a,(blink)
            and 64
            ld hl,t_near
            jr nz,.tn
            ld hl,t_travk
.tn:        ld de,BUF+49*32+1
            call print
.nofar:     call controls
            call present
            ld a,(trav)
            dec a
            jp z,travel
            ld a,(pressed)
            and $60
            ret nz
            ld a,(pressed)
            bit 4,a
            jp nz,.go
            rrca
            jr c,.ark
            rrca
            jr c,.items
            ld a,(pressed)
            and 12
            jr z,.wait
            and 4
            ld b,1
            jr z,.step
            ld b,7
.step:      ld a,(shown)            ; the next one of which we have seen anything
            add a,b
            and 7
            ld (shown),a
            call x6
            ld hl,visited
            add hl,de
            ld c,6
            xor a
.any:       or (hl)
            inc hl
            dec c
            jr nz,.any
            or a
            jr z,.step
            ld a,F_GLANCE
            call sfx
            jp .plain
.ark:       call chart
            and $70
            ret nz
            jp .plain
.items:     call carried
            and $60
            ret nz
.plain:     xor a
            ld (trav),a
            jp .load
.go:        ld a,F_CURL
            call sfx
            call racing             ; (time runs)
            ld a,3
            jr z,.no
            call gather
            ld a,(trn)
            or a
            ld a,2
            jr z,.no
            ld a,1
.no:        ld (trav),a
            dec a
            jp nz,.words
            call entry
            jp .load
; ---------------------------------------------------------------- travelling: M and , choose, S goes, W does not
travel:     ld a,(pressed)
            bit 6,a
            jr nz,map.plain
            bit 4,a
            jr nz,.go
            and 12
            jp z,map.wait
            ld hl,(trn)             ; L = how many, H = which
            and 4
            jr nz,.left
            inc h
            ld a,h
            cp l
            jr c,.set
            ld h,0
            jr .set
.left:      ld a,h
            or a
            jr nz,.l1
            ld h,l
.l1:        dec h
.set:       ld (trn),hl
            ld a,F_GLANCE
            call sfx
            call entry
            jp map.load
.go:        call entry
            ld (tor),a
            ld l,(ix+1)
            ld h,0
            add hl,hl
            add hl,hl
            ld (tox),hl
            ld l,(ix+2)
            ld h,0
            add hl,hl
            add hl,hl
            ld (toy),hl
            ld a,4
            ld (goto),a
            ret
; the chosen one: IX = its entry, A = (shown) = its region
entry:      ld a,(tri)
            ld e,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld ix,trlist
            add ix,de
            ld a,(ix+0)
            ld (shown),a
            ret
; NZ = the cradles all answer each other: a hearth has burnt
far_ok:     ld a,(got+P_DAMPER)
            ld hl,warms
            or (hl)
            ret
; every cradle that we have rested in and can go to: db region, x, y in cells
gather:     ld hl,0
            ld (trn),hl
            ld iy,CRADS
            ld ix,trlist
            ld c,0                  ; C = region
.r:         call far_ok
            jr nz,.known
            ld a,(region)
            cp c
            ld a,0
            jr nz,.have
.known:     ld b,0
            ld hl,rested
            add hl,bc
            ld a,(hl)
.have:      ld e,a                  ; E = its bits
.c:         ld a,(iy+0)
            inc iy
            inc a
            jr z,.nextr
            srl e
            jr nc,.no
            dec a
            ld (ix+0),c
            ld (ix+1),a
            ld a,(iy+0)
            ld (ix+2),a
            push de
            ld a,(region)           ; first of all one that is here
            cp c
            jr nz,.nh
            ld a,(trn)
            ld (tri),a
.nh:        ld hl,trn
            inc (hl)
            ld de,3
            add ix,de
            pop de
.no:        inc iy
            jr .c
.nextr:     inc c
            ld a,c
            cp 8
            jr c,.r
            ret
; a game saved by an older version does not say where we rested: wherever we have been, then
old_book:   ld hl,rested
            ld b,8
            xor a
.o:         or (hl)
            inc hl
            djnz .o
            or a
            ret nz
            ld iy,CRADS
            ld c,0
.r:         ld b,1                  ; B = the cradle's bit
.c:         ld a,(iy+0)
            inc iy
            cp 255
            jr z,.nextr
            rlca                    ; x / 32: its column
            rlca
            rlca
            and 7
            call bitof
            ld e,a
            ld a,(iy+0)             ; (y - 1) / 16: its row
            inc iy
            dec a
            rrca
            rrca
            rrca
            rrca
            and 7
            push de
            ld l,a
            ld a,c
            call x6
            ld h,0
            add hl,de
            ld de,visited
            add hl,de
            pop de
            ld a,(hl)
            and e
            jr z,.no
            push bc
            ld a,b
            ld b,0
            ld hl,rested
            add hl,bc
            or (hl)
            ld (hl),a
            pop bc
.no:        sla b
            jr .c
.nextr:     inc c
            ld a,c
            cp 8
            jr c,.r
            ret
; Where the mark goes: C = there is one, HL = its first row in BUF.  (A dot for 8 x 8 of the land)
spot:       ld a,(trav)
            dec a
            jr nz,.we
            call entry
            ld a,(ix+1)
            rrca
            rrca
            rrca
            and 31
            ld c,a
            ld a,(ix+2)
            srl a
            jr .at
.we:        ld a,(shown)
            ld hl,region
            sub (hl)
            jr z,.here
            or a
            ret
.here:
            ld hl,(hx)
            add hl,hl
            add hl,hl
            add hl,hl
            ld c,h                  ; / 32
            ld hl,(hy)
            dec hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h                  ; / 8
            inc a
.at:        sub 4
            jr nc,.k
            xor a
.k:         ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld b,HIGH(BUF)
            add hl,bc
            scf
            ret
; The byte at HL: its rooms as green dots where C has one, all else blue
dotted:     ld a,(hl)
            add a,a                 ; blue is 10
            cpl
            and (hl)
            or $55
            cpl                     ; 1 in each high bit: not blue
            and c
            cpl
            and $AA
            ld (hl),a
            ret
; A x 6 -> DE
x6:         ld e,a
            add a,a
            add a,e
            add a,a
            ld e,a
            ld d,0
            ret
; HL + A x 14
nth14:      or a
            ret z
            ld de,14
.l:         add hl,de
            dec a
            jr nz,.l
            ret

; ================================================================ what we carry: somebody shows how each thing is used.  M and , the next; Q back to the map.  -> A = what was pressed
carried:    ld a,F_CURL
            call sfx
            ld a,(pagen)
.new:       ld (pagen),a
            ld hl,t_carry
            call panel_text
            ld a,(pagen)
            ld e,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,CLIPS
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (clipu),de
            ld a,(hl)
            ld (clipn),a
.loop:      ld hl,(clipu)
            ld a,(clipn)
            ld b,a
.pic:       push bc
            push hl
.again:     pop hl
            push hl
            xor a
            call read_unit
            jr c,.again
            ld a,(BUF+1833)         ; each picture brings its colours
            ld (css),a
            ld a,(pagen)
            cp NPAGES-1
            jr nz,.nt
            call tally
            ld hl,t_tally2
            ld de,BUF+44*32+2
            call lines
.nt:        ld b,2
.twice:     push bc
            call controls
            call present
            pop bc
            ld a,(pressed)
            and $7F
            jr nz,.key
            djnz .twice
            pop hl
            pop bc
            inc hl
            djnz .pic
            jr .loop
.key:       pop hl
            pop bc
            ld a,(pressed)
            and 12
            jr nz,.other
            ld a,(pressed)
            ret
.other:     and 4
            ld b,1
            jr z,.st
            ld b,NPAGES-1
.st:        ld a,F_GLANCE
            call sfx
            ld a,(pagen)
.next:      add a,b                 ; the next of those we have
            cp NPAGES
            jr c,.in
            sub NPAGES
.in:        or a
            jp z,.new
            cp NPAGES-1
            jp z,.new
            ld e,a
            ld d,0
            ld hl,got-1
            add hl,de
            bit 0,(hl)
            jr z,.next
            jp .new

            include "chart.asm"
            include "tally.asm"
t_cold:     db 19,31,28,20
t_warm:     db 39,17,34,29
shown:      db 0
ishere:     db 0
trav:       db 0                    ; 1 choosing where to go, 2 nowhere to go, 3 not now
trn:        db 0                    ; how many cradles,
tri:        db 0                    ; which one
markat:     dw 0
under_:     ds 4
pagen:      db 0
clipu:      dw 0
clipn:      db 0
            include "../build/map.inc"
phase:      dw phase
trlist      equ phase+2             ; 3 bytes for each cradle
            assert trlist+3*NCRADS <= COLL+$1000
