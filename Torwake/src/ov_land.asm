; TORWAKE: the land's overlay: doors, people, the glass, the lookouts, cracked stones, the hill's eyes.  At $D000 while we are in the land or in a house
            include "../build/const.inc"
            include "../build/main.equ"
            org OVL
            jp first
            jp eyes
            jp ldraw
            jp use
            jp dig
            jp lsolid
            jp hourglass
            jp pause
            jp find_stone
            include "../build/score_land.inc"
first:      call places
            call doors
            ld a,(sheet)            ; the Crown Age: it turns in its sleep
            cp 4
            jp nz,find_stone
            ld hl,blink
            ld a,(hl)
            or a
            jp nz,find_stone
            call rnd
            rra
            jp c,find_stone
            ld a,14
            ld (shake),a
            ld a,8
            call sfx
            jp find_stone
lsolid:
            ld a,(stoneon)          ; the cracked stone nearby?
            or a
            ret z
            push de
            ld hl,(stoney)
            call apart
            pop de
            cp STONER
            ret nc
            push de
            ld d,b
            ld e,c
            ld hl,(stonex)
            call apart
            pop de
            cp STONED
            ret
; The ways into it from the land, walked up into: PLACES: which sheet, x, y, where to, which parts of the lullaby it takes
places:     ld a,(inside)
            or a
            ret nz
            ld a,(held)
            rra
            ret nc
            ld ix,PLACES
            ld b,NPLACES
.l:         push bc
            ld a,(sheet)
            cp (ix+0)
            jr nz,.n
            ld a,(notes)
            and (ix+6)
            cp (ix+6)
            jr nz,.n
            ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld bc,10*256+7
            call hnear
            jr nc,.n
            ld a,(ix+5)
            ld (goto),a
.n:         pop bc
            ld de,7
            add ix,de
            djnz .l
            ret
doors:      ld a,(inside)
            or a
            ld a,(held)
            jr nz,.out
            bit 0,a
            ret z
            jr .look
.out:       bit 1,a
            ret z
.look:      ld a,(hknock)
            or a
            ret nz
            ld ix,DOORS
            ld b,NDOORS
            ld de,8
            ld a,(hx)
            add a,6
            ld c,a
            ld a,(inside)
            or a
            jr nz,.li
.lo:        ld a,c                  ; (most are ruled out by this alone)
            sub (ix+0)
            cp 13
            jr c,.l
.next:      add ix,de
            djnz .lo
            ret
.li:        ld a,c
            sub (ix+4)
            cp 13
            jr c,.l
.nexti:     add ix,de
            djnz .li
            ret
.l:         push bc
            ld a,(inside)
            or a
            jr nz,.i
            call ixplace
            jr .t
.i:         call .in
.t:         ld bc,7*256+4
            call hnear
            pop bc
            jr nc,.nope
            bit 7,(ix+7)            ; (a house that only the Crown Age has)
            jr z,.go
            ld a,(age)
            cp 2
            jr z,.go
.nope:
            ld de,8
            ld a,(inside)
            or a
            jr z,.next
            jr .nexti
.in:        ld l,(ix+4)
            ld h,(ix+5)
            ld e,(ix+6)
            ld d,0
            ret
.go:        call drop
            ld a,(inside)
            xor 1
            ld (inside),a
            jr z,.outside
            ld a,(ix+7)
            and $7F
            ld (roomn),a
            call ixplace
            ld (outx),hl
            ld (outy),de
            call .in
            dec de                  ; a step in
            dec de
            dec de
            jr .put
.outside:   call ixplace
.put:       ld (hx),hl
            ld (hy),de
            call set_sheet
            call forget_solid
            call forget
            call lie_down
            xor a
            ld (scan),a
            ld (rockt),a
            ld (hearttab),a
            ld (shott),a
            ld (hswing),a
            ld a,12
            jp sfx

; ================================================================ what is solid
; Is the dot BC, DE solid?  C = yes.  Keeps BC, DE
; into place A, once this picture is done.  C = that was what the button was for
go_in:      ld (goto),a
            scf
            ret
folkplace:  ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,0
            ret
folk_do:    or a
            jr nz,.nbed
            ld hl,STARTX            ; the bed
            ld (restx),hl
            ld hl,STARTY
            ld (resty),hl
            ld a,(age)
            ld (restage),a
            ld a,(lifemax)
            ld (hlife),a
            ld a,5
            call sfx
            call panel_make
            ld hl,P_BED
            jp rested
.nbed:      dec a
            jr nz,.nhoney
            ld a,(honey)
            or a
            ld hl,P_HONEY2
            jp nz,found_say
            inc a
            ld (honey),a
            ld hl,P_HONEY
            jp found
.nhoney:    dec a
            jr nz,.words
            ld a,(quest)            ; it sleeps: the way in is open
            cp ASLEEP
            ld a,1
            jp nc,go_in
            ld a,(quest)            ; the drum: the bell rings best in its ear
            cp BELL
            ld hl,P_WARM
            jp nz,found_say
            ld a,(age)
            or a
            jp z,found_say
            ld hl,told
            bit 2,(hl)
            ld hl,P_WARM
            jp nz,found_say
            ld hl,told
            set 2,(hl)
            ld hl,eyelife
            ld b,2
.e:         ld a,(hl)
            or a
            jr nz,.e1
            inc (hl)
.e1:        inc hl
            djnz .e
            ld a,20
            ld (shake),a
            ld a,9
            call sfx
            ld hl,P_EAR
            jp found_say
.words:     dec a
            add a,a
            ld e,a
            ld d,0
            ld hl,FOLKSAY
            add hl,de
            jp gift
find_stone: xor a
            ld (stoneon),a
            ld a,(inside)
            or a
            ret nz
            ld a,(age)
            cp 2
            ret nc
            ld ix,STONES
            ld b,0
.l:         push bc
            ld l,(ix+0)
            ld h,(ix+1)
            ld de,(camx)
            ld a,l                  ; (cheaply)
            or a
            sbc hl,de
            ld de,60
            add hl,de
            ld a,h
            or a
            jr nz,.n
            ld l,(ix+2)
            ld h,(ix+3)
            ld de,(camy)
            or a
            sbc hl,de
            ld de,40
            add hl,de
            ld a,h
            or a
            jr nz,.n
            ld a,l
            cp 150
            jr nc,.n
            ld e,b
            ld d,0
            ld hl,broken
            add hl,de
            ld a,(age)
            inc a                   ; 1, 2
            and (hl)
            jr nz,.n
            call ixplace
            ld (stonex),hl
            ld (stoney),de
            ld a,b
            ld (stonen),a
            ld a,1
            ld (stoneon),a
.n:         pop bc
            ld de,4
            add ix,de
            inc b
            ld a,b
            cp NSTONES
            jr c,.l
            ret
strike_stone:
            ld a,(stoneon)
            or a
            ret z
            ld hl,(stonex)
            ld de,(stoney)
            ld bc,24*256+16
            call bnear
            ret nc
            ld a,(quest)
            cp BLADE
            jr nc,.break
            ld a,3
            call sfx
            ld hl,told
            bit 0,(hl)
            ret nz
            set 0,(hl)
            ld hl,P_CRACK
            jp found_say
.break:     ld a,(stonen)
            ld e,a
            ld d,0
            ld hl,broken
            add hl,de
            ld a,(age)
            or a
            ld a,3                  ; what is broken in the Green Age is broken a century on
            jr z,.k
            ld a,2
.k:         or (hl)
            ld (hl),a
            xor a
            ld (stoneon),a
            ld hl,(stonex)
            ld (rockx),hl
            ld hl,(stoney)
            ld (rocky),hl
            ld a,8
            ld (rockt),a
            ld (shake),a
            ld a,11
            jp sfx

; ---------------------------------------------------------------- everybody else
; IX = the first of this age's
eyes:       ld a,(quest)            ; they are shut for good
            cp ASLEEP
            jr c,.awake
            ld hl,$FFFF
            ld (eyeshut),hl
            ld a,(rockt)
            or a
            ret z
.awake:     ld a,(rockt)            ; a stone on its way?
            or a
            call nz,.stone
            ld a,(sheet)
            dec a
            ret nz
            ld hl,eyeshut
            call count
            ld hl,eyeshut+1
            call count
            ld hl,EYEMX             ; are we by its face?
            ld de,EYEY+14
            ld bc,130*256+62
            call hnear
            ret nc
            ld a,(quest)
            cp ASLEEP
            ret nc
            ld a,(rockt)
            or a
            jr nz,.strike
            ld a,(blink)
            and 15
            jr nz,.strike
            ld hl,(hx)              ; one more, where we are now
            ld (rockx),hl
            ld hl,(hy)
            ld (rocky),hl
            ld a,34
            ld (rockt),a

.strike:    ld a,(quest)
            cp ASLEEP
            ret nc
            ld a,(hswing)
            cp 4
            ret nz
            ld hl,EYE1X
            call .at
            ld hl,eyelife
            jr c,.hit
            ld hl,EYE2X
            call .at
            ld hl,eyelife+1
            ret nc
.hit:       ld a,(quest)
            cp BELL
            jr z,.bell
            ld hl,P_NOBELL
            jp found_say
.bell:      push hl
            ld de,eyeshut-eyelife
            add hl,de
            ld a,(hl)
            or a
            ld (hl),50
            pop hl
            jr z,.open
            push hl                 ; (shut: it stays as long as it would have)
            add hl,de
            ld (hl),a
            pop hl
            ret
.open:
            ld a,(hl)
            cp 3                    ; blows so far
            jr z,.sleep
            inc (hl)
.sleep:     ld a,9
            call sfx
            ld a,12
            ld (shake),a
            ld hl,(eyelife)
            ld a,h
            cp l
            jr nz,.not
            cp 3
.not:       ret nz
            ld a,ASLEEP
            ld (quest),a
            ld a,128+FILM_EYES
            ld (goto),a
            ld hl,P_ASLEEP
            jp found
.at:        ld de,EYEY
            ld bc,39*256+18
            jp bnear
.stone:     dec a
            ld (rockt),a
            cp 8                    ; it lands
            ret nz
            ld a,8
            call sfx
            ld a,4
            ld (shake),a
            ld hl,(rockx)
            ld de,(rocky)
            ld bc,11*256+8
            call hnear
            ret nc
            ld a,(hdir)
            xor 1
            jp hurt

; ================================================================ drawing them all
draw_eyes:  ld hl,(camy)            ; anywhere near?
            ld de,EYEY+20
            or a
            sbc hl,de
            ret nc
            ld hl,(camx)
            ld de,EYE1X-160
            or a
            sbc hl,de
            ret c
            ld a,(eyelife)
            ld l,a
            ld a,(eyeshut)
            ld bc,EYE1X
            call .one
            ld a,(eyelife+1)
            ld l,a
            ld a,(eyeshut+1)
            ld bc,EYE2X
.one:       or a
            jr nz,.shut
            ld a,l
            cp 3
            jr z,.shut
            push bc                 ; the pupil goes our way
            ld h,b
            ld l,c
            ld de,(hx)
            call apart
            srl a
            srl a
            cp 19
            jr c,.k
            ld a,18
.k:         ld l,a
            ld h,0
            ld a,(sidebit)
            or a
            jr nz,.r
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
.r:         pop bc
            add hl,bc
            ld b,h
            ld c,l
            ld hl,(hy)
            ld de,EYEY
            or a
            sbc hl,de
            ld de,EYEY+5
            jr c,.up
            inc de
            inc de
.up:        res 0,c
            ld hl,A_PUPIL
            jp draw
.shut:      ld hl,A_LID
            ld de,EYEY+12
            jp draw

; From lookout IX the view draws back over its part of the land (over all of it from the last one, and then goes to look at something).
; It is also where we wake if we fall
use:        ld a,(hdir)             ; a lookout's door, from below
            dec a
            jr nz,.chests
            ld ix,TOWERS
            ld b,NTOWERS
            ld a,(inside)
            or a
            jr nz,.chests
.tower:     push bc
            call ixplace
            ld bc,8*256+8
            call hnear
            pop bc
            jr nc,.nt
            call lookout
            scf
            ret
.nt:        ld de,10
            add ix,de
            djnz .tower
.chests:    ld ix,CHESTS
            ld b,0
.c:         push bc
            call ixplace
            ld bc,13*256+10
            call hnear
            pop bc
            jp nc,.nc
            ld a,(sheet)
            cp (ix+4)
            jr nz,.nc
            ld hl,opened
            ld e,b
            ld d,0
            add hl,de
            ld a,(hl)
            or a
            jr nz,.nc
            ld a,(ix+5)
            cp 16
            jr c,.nopage
            ld (hl),1
            call page_got
            scf
            ret
.nopage:    cp 4
            jr z,.heart
            jr nc,.coat
            dec a                   ; a scrap: is it its turn?
            add a,a
            ld c,a
            ld a,(quest)
            cp c
            jr nz,.nc
            ld (hl),1
            inc a
            ld (quest),a
            ld hl,M_SCRAPS
            ld e,c
            add hl,de
            call found
            ld a,6
            call menu_do
            scf
            ret
.coat:      ld (hl),1
            sub 6
            jr nc,.worn
            ld a,1
            ld (coat),a
            ld hl,P_COAT
            call found
            scf
            ret
.worn:      ld c,16                 ; the moth paint, or the brooch
            ld hl,P_TIN
            jr z,.w
            ld c,32
            ld hl,P_BROOCH
.w:         ld a,(got)
            or c
            ld (got),a
            call found
            scf
            ret
.heart:     ld (hl),1
            ld hl,lifemax
            inc (hl)
            ld a,(hl)
            ld (hlife),a
            ld hl,P_HEART
            call found
            scf
            ret
.nc:        ld de,6
            add ix,de
            inc b
            ld a,b
            cp NCHESTS
            jp c,.c
            call deeds
            ret c
            ld a,(inside)
            or a
            jr nz,.in
            call links
            ret c
            call bird_here
            ret c
            ld a,(entg)             ; out of doors, in the later ages
            or a
            ret z
            ld ix,(AGEX+12)
            ld a,(AGEX+14)
            ld b,a
.o:         push bc
            call ixplace
            ld bc,18*256+16
            call hnear
            pop bc
            jr nc,.no
            push ix
            pop hl
            ld de,5
            add hl,de
            call gift
            scf
            ret
.no:        ld de,7
            add ix,de
            djnz .o
            or a
            ret
.in:
; ---- somebody to talk to?  FOLK: sheet, x, y (a byte), drawing, what they do: 0 a bed, 1 honey, 2 the drum in the ear, else the words
            ld ix,FOLK
            ld b,NFOLK
.f:         push bc
            ld a,(sheet)
            cp (ix+0)
            jr nz,.nf
            call folkplace
            ld bc,18*256+16
            call hnear
            jr nc,.nf
            pop bc
            ld a,(ix+5)
            call folk_do
            scf
            ret
.nf:        ld de,6
            add ix,de
            pop bc
            djnz .f
            or a
            ret
dig:        call strike_stone
            ld a,(sheet)            ; what the scraps show is in the Green Age
            or a
            ret nz
            ld a,(quest)
            bit 0,a
            ret z
            dec a
            add a,a                 ; 0, 4, 8
            ld e,a
            ld d,0
            ld ix,SPOTS
            add ix,de
            push de
            call ixplace
            ld bc,15*256+14
            call bnear
            jr c,.here
            call ixplace            ; or we stand on it, whichever way we face
            call hnear
.here:      pop de
            ret nc
            ld hl,quest
            inc (hl)
            srl e
            jr nz,.ng               ; the hourglass: and its film
            ld a,128+FILM_GLASS
            ld (goto),a
.ng:        ld hl,M_SPOTS
            add hl,de
            jp found

; ---------------------------------------------------------------- the cracked stones.  broken: bit 0 in the Green Age, bit 1 in the Grey
; the one near the view, if any -> (stonex), (stoney), (stonen), (stoneon)
ldraw:      ld ix,CHESTS
            ld b,0
.chest:     ld a,(sheet)
            cp (ix+4)
            jr nz,.nc
            push bc
            push ix
            ld hl,opened
            ld e,b
            ld d,0
            add hl,de
            ld a,b                  ; (one is behind a wall)
            cp TINCHEST
            jr nz,.there
            ld a,(opened+FNICHE)
            or a
            jr z,.nodraw
.there:     ld a,(hl)
            add a,a
            ld e,a
            ld hl,A_CHEST
            add hl,de
            push hl
            call ixplace
            ld b,h
            ld c,l
            pop hl
            call draw
.nodraw:    pop ix
            pop bc
.nc:        ld de,6
            add ix,de
            inc b
            ld a,b
            cp NCHESTS
            jp c,.chest
            ld a,5
            call tickpoll
            ld a,(inside)
            or a
            jr nz,.in
            call links_draw
            ld a,(roping)
            or a
            call nz,hang
            ld a,(entg)
            or a
            jp z,.nobody
            ld ix,(AGEX+12)
            ld a,(AGEX+14)
            ld b,a
.o:         push bc
            push ix
            ld a,(ix+4)
            add a,a
            ld c,a
            ld b,0
            ld hl,A_FOLK
            add hl,bc
            push hl
            call ixplace
            ld b,h
            ld c,l
            ld a,(blink)
            add a,c
            and 24
            jr nz,.up
            dec de
.up:        pop hl
            call draw
            pop ix
            ld de,7
            add ix,de
            pop bc
            djnz .o
            ret
.in:
            ld ix,FOLK
            ld b,NFOLK
.folk:      push bc
            ld a,(sheet)
            cp (ix+0)
            jr nz,.nof
            ld a,(ix+4)
            cp 255
            jr z,.nof
            push ix
            add a,a
            ld c,a
            ld b,0
            ld hl,A_FOLK
            add hl,bc
            push hl
            call folkplace
            ld b,h
            ld c,l
            ld a,(blink)            ; they breathe
            add a,c
            and 24
            jr nz,.still
            dec de
.still:     pop hl
            call draw
            pop ix
.nof:       ld de,6
            add ix,de
            pop bc
            djnz .folk
.nobody:
            ld a,(stoneon)
            or a
            jr z,.nostone
            ld bc,(stonex)
            ld hl,(stoney)
            ld de,7
            add hl,de
            ex de,hl
            ld hl,A_STONE
            call draw
.nostone:
            ld a,(sheet)
            dec a
            ret nz
            jp draw_eyes
; hanging from it: seen from behind, hand over hand
hang:       ld a,(ropedip)
            ld e,a
            ld d,0
            ld hl,(ropey)
            add hl,de
            push hl
            ld de,4
            add hl,de
            ex de,hl
            ld bc,(hx)
            ld a,(blink)
            and 4
            ld hl,A_HERO+4
            jr z,.h
            inc hl
            inc hl
.h:         call draw
            pop de
            push de
            ld bc,(hx)
            dec bc
            dec bc
            dec bc
            dec bc
            ld a,(blink)
            call .hand
            pop de
            ld hl,(hx)
            ld bc,4
            add hl,bc
            ld b,h
            ld c,l
            ld a,(blink)
            cpl
.hand:      ld hl,-8
            add hl,de
            ex de,hl
            and 4
            jr z,.low
            dec de
.low:       ld hl,A_ARM
            jp draw
            include "../build/art_land.inc"
phase:      dw phase
ovend:
