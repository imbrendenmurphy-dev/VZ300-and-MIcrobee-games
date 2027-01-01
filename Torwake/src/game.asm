; =====================================================================
;  The game: who walks about on the land, and what happens to them.
;  Places are 16-bit x (dots) and y (rows) in the land; somebody's place is the middle of their feet.
; =====================================================================
; one of them: 0 kind (0 nobody, 1 thistleback, 2 husk, 3 crow, 4 toad; + 128 while it is awake)  1 x  3 y  5 time  6 life  7 way  8 hurt  9 doing
ESIZE       equ 10
LIFE        equ 4                   ; hearts to begin with; the chests have more, up to 8
ACTIVE      equ 8                   ; so many can be awake at once
; the quest: 0, 1 the first scrap, 2 the hourglass, 3 the second scrap, 4 the iron blade, 5 the third scrap, 6 the bell, 7 the hill sleeps
GLASS       equ 2
BLADE       equ 4
BELL        equ 6
ASLEEP      equ 7

game_start: ld a,(css)              ; the panel's ground, in one blanking
            or $09
            ld (LATCH),a
            call waitfs
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,31
            ld (hl),$55             ; a line, then all blue
            ldir
            inc hl
            inc de
            ld bc,223
            ld (hl),$AA
            ldir
            jp attract

; ================================================================ left alone, the view wanders over the land in both its ages
view:       call prefetch
            call fetch
            call complete
            jp viewcopy
; Nothing may be on its way when we want something else
drop:       xor a
            ld (asked),a
            jp quiet

; ================================================================ a game
go_ending:  ld hl,(hx)              ; our book keeps this place, a few steps back
            ld (restx),hl
            ld hl,(hy)
            ld de,12
            add hl,de
            ld (resty),hl
            xor a
            ld (restage),a
            call drop
            call sv_save
            call redraw             ; (the land's overlay draws who is there; the title's cannot)
            xor a                   ; the last question; it comes back only if the answer is: not yet
            call ov_load
            call OV_ENDING
            ld a,1
            call ov_load
            jp redraw
attract:    ld sp,STACK
            xor a
            call ov_load
            jp OV_TITLE
game:       push af                 ; NZ: go on with book (slot)
            ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            call drop
.again:     xor a                   ; everybody in their places
            ld hl,PEOPLEU
            ld de,ents
            ld b,1
            call r_load
            jr c,.again
            ld hl,STARTX
            ld (restx),hl
            ld hl,STARTY
            ld (resty),hl
            ld a,LIFE
            ld (lifemax),a
            xor a
            inc a
            call ov_load
            pop af
            jr z,.new
            call sv_find
            jr c,.new
            ld de,10
            add hl,de
            ld de,sv0
            ld bc,sv1-sv0
            ldir
            call wake
            call redraw
            ld a,3                  ; what was to be done?  (it may have been a while)
            call menu_do
            jr play
.new:       call wake
            call redraw
            ld hl,m_start
            call message
play:
.frame:     call prefetch           ; asked for now, fetched when we have moved
            ld a,13
            call tickpoll
            call controls
            ld a,(mirror)           ; left is right, there
            or a
            call nz,mirrored
            ld a,6
            call tickv
            call tune_here
            call update
            ld a,(goto)             ; to another place?
            or a
            call nz,travel
            call camera
            ld a,9
            call tickpoll
            call fetch
            call complete
            ld a,12
            call tickpoll
            call viewcopy
            call people
            call present
            jp .frame

; Where we last rested, whole again
mirrored:   ld a,(held)
            ld b,a
            and $F3
            bit 2,b
            jr z,.l
            or 8
.l:         bit 3,b
            jr z,.r
            or 4
.r:         ld (held),a
            ret
wake:       call drop
            ld a,(restage)
            ld (age),a
            call group
            ld a,(restin)
            or a
            jp nz,dung_in
            ld (dung),a
            ld (inside),a
            ld (mirror),a
            inc a
            call ov_load
            call age_css
            ld hl,(restx)
            ld (hx),hl
            ld hl,(resty)
            ld (hy),hl
            xor a
            ld (hdir),a
woken:
            call set_sheet
            call forget_solid
            call forget
            call lie_down
            xor a
            ld (hswing),a
            ld (hearttab),a
            ld (shott),a
            ld (scan),a
            ld a,(lifemax)
            ld (hlife),a
            xor a
            ld (hinv),a
            ld (hknock),a
            ld (rockt),a
            call camera
            jp panel_make

; Who lives in this age: 0 those of the Green and the Grey, 1 of the Crown, 2 of the Gone.  They come with their drawings and their words
group:      ld a,(age)
            sub 1
            adc a,0
            ld hl,entg
            cp (hl)
            ret z
            ld (hl),a
.again:     ld a,(entg)
            ld e,a
            ld d,0
            ld hl,PEOPLEU
            add hl,de
            xor a
            ld de,ents
            ld b,1
            call r_load
            jr c,.again
            ret
; the colours of the age: Green 0, Grey 1, Crown 2, Gone 3
age_css:    ld a,(age)
            and 1
            rlca
            rlca
            rlca
            rlca
            ld (css),a
            ret
camera:     ld ix,LANDVIEW          ; we in the middle, but never over the edge of the land, or of the room
            ld a,(inside)
            or a
            jr z,.k
            ld a,(roomn)
            add a,a
            ld e,a
            add a,a
            add a,a
            ld l,a
            ld h,0
            ld d,h
            or a
            sbc hl,de               ; x 6
            ld de,ROOMS
            add hl,de
            push hl
            pop ix
.k:         ld hl,(hx)
            ld de,-64
            add hl,de
            jr c,.x0
            ld hl,0
.x0:        ld e,(ix+0)
            ld d,(ix+1)
            call atleast
            ld e,(ix+3)
            ld d,(ix+4)
            call atmost
            res 0,l
            ld (camx),hl
            ld hl,(hy)
            ld de,-32
            add hl,de
            jr c,.y0
            ld hl,0
.y0:        ld e,(ix+2)
            ld d,0
            call atleast
            ld e,(ix+5)
            ld a,(inside)
            or a
            jr nz,.in
            ld de,WROWS-VROWS
.in:        call atmost
            ld a,(shake)
            or a
            jr z,.still
            dec a
            ld (shake),a
            and 1
            jr z,.still
            ld a,h
            or l
            jr z,.still
            dec hl
.still:     ld (camy),hl
            ret

LANDVIEW:   db 0,0,0,LOW(WDOTS-128),HIGH(WDOTS-128),0
atleast:    push hl                 ; HL = the larger of HL, DE
            or a
            sbc hl,de
            pop hl
            ret nc
            ex de,hl
            ret

; ================================================================ doors: walk up into one from outside, down out of it from inside
; DOORS: x, y outside; x, y (a byte) inside; which room
solid:      ld a,e
            and $FC
            ld l,a
            ld h,d
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,c
            rlca
            rlca
            rlca
            and 7
            or l
            ld l,a
            ld a,b
            rlca
            rlca
            rlca
            and $18
            or l
            ld l,a
            ld a,h
            and 7
            add a,HIGH(COLL)
            ld h,a
            push hl
            ld a,c
            rrca
            rrca
            and 7
            ld hl,bits
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            pop hl
            and (hl)
            ret z
            scf
            ret
bits:       db 128,64,32,16,8,4,2,1
; Can somebody not stand at BC, DE?  C = no, they can't.  Keeps BC, DE
blocked:    push bc
            push de
            call .row
            jr c,.no
            dec de
            dec de
            call .row
.no:        pop de
            pop bc
            ret c
            jp OV_SOLID
.row:       push bc
            dec bc
            dec bc
            dec bc
            dec bc
            call solid
            jr c,.r
            inc bc
            inc bc
            inc bc
            inc bc
            call solid
            jr c,.r
            inc bc
            inc bc
            inc bc
            call solid
.r:         pop bc
            ret

; ================================================================ one picture's worth of happening
update:     ld hl,hstop             ; a blow has struck: all stands still, unless we do something
            ld a,(pressed)
            or a
            jr nz,.go
            ld a,(hl)
            or a
            jr z,.go
            dec (hl)
            ret
.go:        ld (hl),0
            ld hl,blink
            inc (hl)
            ld hl,hinv
            call count
            ld a,(pressed)
            bit 6,a
            jp nz,OV_LOOK
            bit 5,a
            call nz,OV_GLASS
            call hero
            ld a,(held)             ; (standing takes less)
            and 15
            ld a,8
            jr z,.st
            ld a,28
.st:        call tickpoll
            call OV_FIRST
            call spade
            ld a,15
            call tickpoll
            call rouse
            ld a,29
            call tickpoll
            call creatures
            call shot
            ld a,15
            call tickpoll
            call hearts
            jp OV_LAST
count:      ld a,(hl)
            or a
            ret z
            dec (hl)
            ret

hero:       ld a,(hknock)           ; thrown back
            or a
            jr z,.own
            dec a
            ld (hknock),a
            ld a,(hkdir)
            ld c,a
            call .step
            ld a,(hkdir)
            ld c,a
            jp .step
.own:       ld a,(hswing)           ; digging: the foot is on the spade; once the earth is out we may go
            or a
            jr z,.free
            ld b,a
            ld a,(digging)
            or a
            jr z,.free
            ld a,b
            cp 8
            jp c,.stand
            ld a,(held)
            and 15
            jp z,.stand
            xor a
            ld (hswing),a
.free:      ld a,(held)
            and 15
            jr z,.stand
            ld b,a
            ld a,(hswing)           ; the way we face stays while the spade is out
            or a
            jr nz,.faced
            ld a,b
            ld c,0
            bit 2,a
            jr z,.f1
            ld c,2
.f1:        bit 3,a
            jr z,.f2
            ld c,3
.f2:        and 12
            jr nz,.f3
            bit 1,b
            jr nz,.f3
            ld c,1
.f3:        ld a,c
            ld (hdir),a
.faced:     ld hl,hwalk
            inc (hl)
            ld a,(hl)
            and 7
            jr nz,.quiet
            ld a,1
            call sfx
.quiet:     push bc
            ld c,1
            bit 0,b
            call nz,.step
            pop bc
            push bc
            ld c,0
            bit 1,b
            call nz,.step
            pop bc
            push bc
            ld c,2
            bit 2,b
            call nz,.step
            pop bc
            ld c,3
            bit 3,b
            jr nz,.step
            ret
.stand:     xor a
            ld (hwalk),a
            ret
; one step: C = 0 down, 1 up, 2 left, 3 right.  Against a corner we slide round it
.step:      ld hl,(hx)
            ld de,(hy)
            ld a,c
            or a
            jr z,.d
            dec a
            jr z,.u
            dec a
            jr z,.l
            inc hl
            inc hl
            jr .try
.l:         dec hl
            dec hl
            jr .try
.u:         dec de
            jr .try
.d:         inc de
.try:       ld a,c
            ld b,h
            ld c,l
            push af
            call blocked
            pop hl                  ; H = the way
            jr c,.corner
            ld (hx),bc
            ld (hy),de
            ret
.corner:    ld a,(held)             ; pressing one way only?
            and 15
            ld l,a
            dec a
            and l
            ret nz
            ld a,h
            cp 2
            jr nc,.side
            push bc                 ; up and down: is it clear a little to the left, or right?
            ld hl,-6
            add hl,bc
            ld b,h
            ld c,l
            call blocked
            pop bc
            ld hl,-2
            jr nc,.gox
            ld hl,6
            add hl,bc
            ld b,h
            ld c,l
            call blocked
            ld hl,2
            ret c
.gox:       ld de,(hx)
            add hl,de
            ld b,h
            ld c,l
            ld de,(hy)
            jr .last
.side:      push de
            ld hl,-5
            add hl,de
            ex de,hl
            call blocked
            pop de
            ld hl,-1
            jr nc,.goy
            ld hl,5
            add hl,de
            ex de,hl
            call blocked
            ld hl,1
            ret c
.goy:       ld de,(hy)
            add hl,de
            ex de,hl
            ld bc,(hx)
.last:      call blocked
            ret c
            ld (hx),bc
            ld (hy),de
            ret

; Is (bx, by) near HL, DE?  B = dots, C = rows.  C = yes
bnear:      push de
            ld de,(bx)
            call apart
            pop de
            cp b
            ret nc
            ld hl,(by)
            call apart
            cp c
            ret
; and we ourselves?
hnear:      push de
            ld de,(hx)
            call apart
            pop de
            cp b
            ret nc
            ld hl,(hy)
            call apart
            cp c
            ret
; A = how far HL is from DE, 255 at most.  (sidebit) bit 0: HL is the smaller
apart:      or a
            sbc hl,de
            ld a,0
            jr nc,.pos
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
            ld a,1
.pos:       ld (sidebit),a
            ld a,h
            or a
            ld a,l
            ret z
            ld a,255
            ret

ixplace:    ld l,(ix+0)
            ld h,(ix+1)
            ld e,(ix+2)
            ld d,(ix+3)
            ret
; something is found: the words are at (HL)
found:      push hl
            ld a,5
            call sfx
            pop hl
.say:       ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            push hl
            call panel_make
            call redraw
            pop hl
            jp message

firstent:   ld ix,(sh_ents)
            ret
; Is IX's one near the view?  C = yes
inview:     ld l,(ix+1)
            ld h,(ix+2)
            ld de,(camx)
            or a
            sbc hl,de
            ld de,24
            add hl,de
            ld a,h
            or a
            ret nz                  ; (NC)
            ld a,l
            cp 128+48
            ret nc
            ld l,(ix+3)
            ld h,(ix+4)
            ld de,(camy)
            or a
            sbc hl,de
            ld de,12
            add hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp VROWS+36
            ret

; everybody to sleep, in both ages
lie_down:   ld hl,awake
            ld b,ACTIVE*2
            xor a
.z:         ld (hl),a
            inc hl
            djnz .z
            ld hl,ents
            ld de,ESIZE
            ld b,ENTS2+INENTS
            ld a,(entg)             ; (after those of the later ages come their drawings)
            or a
            jr nz,.l
            ld b,(ENTS+INENTS)*2
.l:         res 7,(hl)
            add hl,de
            djnz .l
            ld a,(dung)
            or a
            ret z
            ld hl,DENTS
            ld b,INENTS
.d:         res 7,(hl)
            add hl,de
            djnz .d
            ret
; a few are looked at in each picture: whoever is near the view wakes
rouse:      ld a,(bon)
            or a
            ret nz
            call firstent
            ld a,(scan)
            ld c,a
            ld hl,sh_step
            add a,(hl)
            ld hl,sh_n
            cp (hl)
            jr c,.k
            xor a
.k:         ld (scan),a
            ld l,c                  ; x 10
            ld h,0
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            ex de,hl
            add ix,de
            ld a,(sh_step)
            ld b,a
.l:         push bc
            ld a,(ix+0)
            dec a                   ; nobody, or awake already
            cp 127
            jr nc,.n
            call inview
            jr nc,.n
            ld hl,awake+1
            ld b,ACTIVE
.free:      ld a,(hl)
            or a
            jr z,.here
            inc hl
            inc hl
            djnz .free
            jr .n
.here:      push ix
            pop de
            ld (hl),d
            dec hl
            ld (hl),e
            set 7,(ix+0)
.n:         ld de,ESIZE
            add ix,de
            pop bc
            djnz .l
            ret
; call (HL) for everybody awake, IX = each
each:       ld (.go+1),hl
            ld hl,awake
            ld b,ACTIVE
.l:         push bc
            push hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,h
            or a
            jr z,.n
            push hl
            pop ix
            ld a,4
            call tickv
.go:        call 0
.n:         pop hl
            inc hl
            inc hl
            pop bc
            djnz .l
            ret
creatures:  ld hl,.one
            call each
            ld hl,awake             ; who has gone, or is out of sight?
            ld b,ACTIVE
.l:         ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,d
            or a
            jr z,.n
            push hl
            push bc
            push de
            pop ix
            ld a,(ix+0)
            and 127
            jr z,.off
            call inview
            jr c,.stay
            res 7,(ix+0)
.off:       pop bc
            pop hl
            ld (hl),0
            jr .n
.stay:      pop bc
            pop hl
.n:         inc hl
            djnz .l
            ret
.one:       ld a,(ix+0)
            and 127
            ret z
one:        ld a,(ix+8)             ; struck: it flies back
            or a
            jr z,.well
            dec (ix+8)              ; (and while it does it cannot hurt us)
            cp 6
            ret c
            ld a,(hdir)
            ld (ix+7),a
            call estep
            jp estep
.well:      ld a,(hswing)           ; is the spade on it?
            cp 3
            jr c,.free
            cp 6
            jr nc,.free
            ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld bc,13*256+10
            ld a,(lvl)              ; (his book teaches a longer reach)
            or a
            jr z,.reach
            ld bc,18*256+14
.reach:     call bnear
            jr nc,.free
            ld (ix+8),9
            ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            call struck
            dec (ix+6)
            ld a,(ix+0)             ; one that lies in the rope takes a blow more
            and 127
            cp 2
            jr nz,.upright
            ld a,(ix+9)
            cp 3
            jr nz,.upright
            dec (ix+6)
.upright:
            ld a,(quest)            ; the iron blade counts double
            cp BLADE
            jr c,.wood
            dec (ix+6)
            jp z,beaten
.wood:      bit 7,(ix+6)
            jp nz,beaten
            ld a,(ix+6)
            or a
            jp z,beaten
            ld a,3
            jp sfx
.free:      dec (ix+5)
            ld a,(ix+0)
            and 127
            cp 3
            jp z,crow
            jr c,.legs
            cp 5                    ; a moth: a slower crow, and it comes to the light
            jp nz,toad
            ld a,(blink)
            rra
            jp c,.touch
            jp crow
.legs:
            dec a
            jr nz,.husk
            ; the thistleback: sits, then hops our way
            ld a,(ix+5)
            cp 12
            jr c,.hop
            cp 200                  ; (the time went below 0)
            jp c,.touch
            call rnd
            and 15
            add a,20
            ld (ix+5),a
            jp .touch
.hop:       cp 11
            jr nz,.hop2
            call toward
.hop2:      call estep
            ld a,(ix+5)
            rra
            call c,estep
            jr .touch
            ; the husk: walks after us; in line with us it stops, shakes, and charges
.husk:      ld a,(ix+9)
            or a
            jr z,.walk
            dec a
            jr z,.ready
            dec a
            jr nz,.down
            call estep              ; charging
            call estep
            call trip
            ret c
            ld a,(ix+5)
            or a
            jr nz,.touch
            ld (ix+9),0
            ld (ix+5),30
            jr .touch
.down:      ld a,(ix+5)             ; in the rope: it can do nothing until it is out of it
            or a
            ret nz
            ld (ix+9),a
            ld (ix+5),30
            ret
.ready:     ld a,(ix+5)
            or a
            jr nz,.touch
            ld (ix+9),2
            ld (ix+5),16
            jr .touch
.walk:      ld a,(ix+5)
            and 7
            jr nz,.go
            call toward
            ld a,(eline)            ; in line?
            cp 7
            jr nc,.go
            ld a,(efar)
            cp 54
            jr nc,.go
            ld a,(ix+5)
            cp 25                   ; (not again at once)
            jr nc,.go
            ld (ix+9),1
            ld (ix+5),12
            jr .touch
.go:        ld a,(ix+5)
            and 1
            call z,estep
.touch:     ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld bc,10*256+8
            call hnear
            ret nc
            ld a,(ix+0)             ; moths know their own paint
            and 127
            cp 5
            jr nz,.bite
            ld a,(got)
            and 16
            ret nz
.bite:      ld a,(ix+7)
            jp hurt
; The surveyor's rope: a charge that goes past us close by, because we have stepped out of its way, ends in it.  C = it does
trip:       ld a,(got)
            and 4
            ret z
            ld a,(hinv)             ; (not when it has just hit us)
            or a
            ret nz
            ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld bc,10*256+8          ; it runs into us
            push de
            call hnear
            pop de
            ccf
            ret nc
            ld l,(ix+1)
            ld h,(ix+2)
            ld bc,28*256+7          ; it goes up or down: beside us; or across: over or under us
            bit 1,(ix+7)
            jr z,.ud
            ld bc,9*256+24
.ud:        call hnear
            ret nc
            ld (ix+9),3
            ld (ix+5),60
            ld a,8
            call sfx
            scf
            ret
; the crow: comes straight at us, over everything, then sweeps on past
crow:       ld a,(ix+5)
            or a
            jr nz,.k
            ld (ix+5),70
.k:         cp 30
            jr c,.past
            call toward
            ld l,(ix+1)
            ld h,(ix+2)
            ld de,(hx)
            or a
            sbc hl,de
            jr z,.y
            ld de,2
            jr c,.x
            ld de,-2
.x:         ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            ld (ix+1),l
            ld (ix+2),h
.y:         bit 0,(ix+5)
            jr z,.t
            ld l,(ix+3)
            ld h,(ix+4)
            ld de,(hy)
            or a
            sbc hl,de
            jr z,.t
            ld de,1
            jr c,.v
            ld de,-1
.v:         ld l,(ix+3)
            ld h,(ix+4)
            add hl,de
            ld (ix+3),l
            ld (ix+4),h
.t:         jp one.touch
.past:      call onward
            jr .t
; the toad: sits, and spits at us when we are in line
toad:       ld a,(ix+5)
            and 7
            jr nz,.t
            call toward
            ld a,(ix+5)
            cp 128
            jr c,.t                 ; (still full from the last one)
            ld a,(shott)
            or a
            jr nz,.t
            ld a,(eline)
            cp 9
            jr nc,.t
            ld a,(efar)
            cp 66
            jr nc,.t
            ld l,(ix+1)
            ld h,(ix+2)
            ld (shotx),hl
            ld l,(ix+3)
            ld h,(ix+4)
            dec hl
            dec hl
            ld (shoty),hl
            ld a,(ix+7)
            ld (shotway),a
            ld a,26
            ld (shott),a
            ld (ix+5),50
            ld a,10
            call sfx
.t:         ld a,(ix+5)
            or a
            jr nz,.u
            ld (ix+5),255
.u:         jp one.touch
shot:       ld hl,shott
            ld a,(hl)
            or a
            ret z
            dec (hl)
            ld bc,(shotx)
            ld de,(shoty)
            ld a,(shotway)
            call along
            ld a,(shotway)
            call along
            ld (shotx),bc
            ld (shoty),de
            call solid
            jr c,.gone
            ld h,b
            ld l,c
            ld bc,8*256+8
            call hnear
            ret nc
            ld a,(shotway)
            call hurt
.gone:      xor a
            ld (shott),a
            ret
; BC, DE a step the way A
along:      or a
            jr z,.d
            dec a
            jr z,.u
            dec a
            jr z,.l
            inc bc
            inc bc
            ret
.l:         dec bc
            dec bc
            ret
.u:         dec de
            ret
.d:         inc de
            ret
; IX's one a step its way, over anything
onward:     ld c,(ix+1)
            ld b,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld a,(ix+7)
            call along
            jp estep.put
; We are hurt, and thrown the way A
hurt:       ld b,a
            ld a,(hinv)
            or a
            ret nz
            ld a,b
            ld (hkdir),a
            ld a,4
            ld (hknock),a
            ld a,(got)              ; (the brooch: longer)
            and 32
            add a,28
            ld (hinv),a
            ld a,(coat)             ; the coat takes every other blow
            or a
            jr z,.bare
            xor 2
            ld (coat),a
            and 2
            ld a,3
            jp nz,sfx
.bare:      ld a,6
            ld (flash),a
            call sfx
            ld hl,hlife
            dec (hl)
            jp nz,panel_make
            ld a,(honey)
            or a
            jr z,.fall
            dec a
            ld (honey),a
            ld a,(lifemax)
            ld (hl),a
            ld hl,P_SWEET
            jp found
.fall:
            jp falling

beaten:     ld (ix+0),0
            ld a,4
            call sfx
            ld a,(lvl)              ; (and at last where the hearts are)
            cp 3
            jr nc,.sure
            call rnd
            and 1
            ret z
.sure:      ld hl,hearttab          ; it leaves a heart
            ld (hl),200
            inc hl
            ld a,(ix+1)
            ld (hl),a
            inc hl
            ld a,(ix+2)
            ld (hl),a
            inc hl
            ld a,(ix+3)
            ld (hl),a
            inc hl
            ld a,(ix+4)
            ld (hl),a
            ret
hearts:     ld hl,hearttab
            ld a,(hl)
            or a
            ret z
            dec (hl)
            ld hl,(hearttab+1)
            ld de,(hearttab+3)
            ld bc,10*256+9
            call hnear
            ret nc
            xor a
            ld (hearttab),a
            ld a,17
            call sfx
            ld hl,hlife
            ld a,(hl)
            ld b,a
            ld a,(lifemax)
            ld c,a
            ld a,b
            cp c
            ret nc
            inc (hl)
            jp panel_make

; IX's one turns to us, along the longer side.  -> (efar) that way, (eline) the other
toward:     ld l,(ix+1)
            ld h,(ix+2)
            ld de,(hx)
            call apart
            ld b,a
            ld a,(sidebit)
            add a,2
            ld c,a                  ; 2 left, 3 right
            ld l,(ix+3)
            ld h,(ix+4)
            ld de,(hy)
            push bc
            call apart
            pop bc
            ld d,a
            add a,a                 ; (rows are taller)
            jr nc,.k
            ld a,255
.k:         cp b
            ld a,d
            jr c,.across
            ld (efar),a
            ld a,b
            ld (eline),a
            ld a,(sidebit)
            xor 1                   ; 0 down, 1 up
            jr .set
.across:    ld (eline),a
            ld a,b
            ld (efar),a
            ld a,c
.set:       ld (ix+7),a
            ret
; one step its way: two dots or a row
estep:      ld c,(ix+1)
            ld b,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld a,(ix+7)
            call along
            call blocked
            jr c,.no
.put:       ld (ix+1),c
            ld (ix+2),b
            ld (ix+3),e
            ld (ix+4),d
            ret
.no:        call rnd                ; another way, then
            and 3
            ld (ix+7),a
            ret
rnd:        push hl
            ld hl,(seed)
            ld a,h
            rra
            ld a,l
            rra
            xor h
            ld h,a
            ld a,l
            rra
            ld a,h
            rra
            xor l
            ld l,a
            xor h
            ld h,a
            ld (seed),hl
            pop hl
            ret

; ---------------------------------------------------------------- the hill's eyes, and the stones it shakes loose
; eyelife: blows each can take yet    eyeshut: pictures it stays shut
people:     call OV_DRAW
            ld a,(hearttab)
            or a
            jr z,.noheart
            cp 40
            jr nc,.solid
            and 2
            jr z,.noheart
.solid:     ld bc,(hearttab+1)
            ld de,(hearttab+3)
            ld hl,A_HEART
            call draw
.noheart:
            ld a,(rockt)            ; its shadow grows
            cp 9
            jr c,.nosh
            ld hl,A_SHADOW
            cp 24
            jr nc,.sh
            inc hl
            inc hl
.sh:        ld bc,(rockx)
            ld de,(rocky)
            call draw
.nosh:      ld hl,.one
            call each
            ld a,(shott)
            or a
            jr z,.noshot
            ld bc,(shotx)
            ld de,(shoty)
            ld hl,A_SHOT
            call draw
.noshot:
            call draw_hero
            ld a,(rockt)
            or a
            ret z
            ld bc,(rockx)
            ld de,(rocky)
            ld hl,A_BITS
            cp 8
            jp c,draw
            cp 18
            ret nc
            sub 8                   ; how high it is yet
            add a,a
            add a,a
            ld h,0
            ld l,a
            ex de,hl
            or a
            sbc hl,de
            ex de,hl
            ld hl,A_ROCK
            jp draw
.one:       ld a,(hstop)            ; struck: it flickers, once the blow has been seen
            cp 1
            sbc a,a
            and (ix+8)
            and 1
            ret nz
            ld c,(ix+1)
            ld b,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld a,(ix+0)
            and 127
            ret z
            cp 3
            jr z,.crow
            jr c,.legs
            cp 5
            jr nz,.toad
            dec de
            dec de
            dec de
            ld hl,AGEX+8
            bit 2,(ix+5)
            jp z,draw
            inc hl
            inc hl
            jp draw
.legs:
            dec a
            jr nz,.husk
            ld hl,A_THISTLE
            ld a,(ix+5)
            cp 12
            jr nc,draw
            inc hl
            inc hl
            sub 3
            jr c,draw
            cp 6
            jr nc,draw
            dec de                  ; in the air
            dec de
            jr draw
.crow:      dec de                  ; it flies: higher than where it is
            dec de
            dec de
            ld hl,A_CROW
            bit 2,(ix+5)
            jr z,draw
            inc hl
            inc hl
            jr draw
.toad:      ld hl,A_TOAD
            ld a,(ix+5)
            cp 40
            jr c,draw
            cp 51
            jr nc,draw
            inc hl
            inc hl
            jr draw
.husk:      ld a,(ix+9)
            cp 3                    ; it lies in the rope
            jr nz,.up
            inc de
            inc de
            push bc
            push de
            call .calm
            pop de
            pop bc
            inc de
            ld hl,A_COIL
            jp draw
.up:        dec a
            jr nz,.calm
            ld a,(blink)            ; it shakes before it charges
            and 2
            jr z,.calm
            inc bc
            inc bc
.calm:      ld a,(ix+7)
            and 1
            add a,a
            ld l,a
            ld a,(ix+5)
            rrca
            rrca
            and 1
            or l
            add a,a
            ld l,a
            ld a,(entg)             ; a guard, or a shade
            or a
            ld a,l
            ld hl,A_HUSK
            jr z,.skin
            ld hl,AGEX
.skin:      add a,l
            ld l,a
            jr nc,draw
            inc h
; Drawing (HL) with its feet at BC, DE in the land
draw:       ld a,(dark)             ; (in the dark only what is near)
            or a
            jr z,.lit
            call unseen
            ret c
.lit:       ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            push hl
            pop ix
draw_ix:    ld a,8
            call tickpoll
            ld hl,(camy)
            ex de,hl
            or a
            sbc hl,de
            ld de,32
            add hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp 128
            ret nc
            sub 31
            sub (ix+1)
            ld e,a                  ; top
            ld h,b
            ld l,c
            ld bc,(camx)
            or a
            sbc hl,bc
            ld bc,48
            add hl,bc
            ld a,h
            or a
            ret nz
            ld a,l
            cp 128+80
            ret nc
            ld l,a
            ld a,(ix+0)             ; half of how wide it is
            add a,a
            sub 2
            ld c,a
            ld a,l
            sub c
            sub 48
            jp pe,.big
            ld c,a
            ld b,e
            jp sprite
.big:       cp 128                  ; over 127: past the right edge, or it was a long way to the left
            ret nc
            ld c,a
            ld b,e
            jp sprite

; Its eyes look at us; one that is struck stays shut for a while
redraw:     call camera
            call drop
            call complete
            call OV_FIND
            call viewcopy
            jp people
; Words at HL on a board at the bottom, until fire
message:    ld a,h                  ; (below 256: they are on the card)
            or a
            call z,text_get
            push hl
            call board
            pop hl
            ld de,BUF+37*32+1
            call lines
; until fire is pressed anew
hold:       ld b,8
.l:         push bc
            call controls
            call present
            pop bc
            ld a,(held)
            and 16
            jr nz,hold
            djnz .l
            ld bc,0
.w:         push bc
            call controls
            call present
            pop bc
            ld a,(pressed)
            ld (lastkey),a
            and $70
            jr z,.w
            ld a,$FF
            ld (held),a
            xor a
            ld (pressed),a
            ld (hswing),a
            ret
; lines of letters: $FE ends one, $FF all
lines:      push de
.c:         ld a,(hl)
            inc hl
            cp $FE
            jr nc,.e
            push hl
            call glyph
            pop hl
            jr .c
.e:         pop de
            ret nz                  ; $FF
            ex de,hl
            ld bc,6*32
            add hl,bc
            ex de,hl
            jr lines

; The scrap, all of the view, in the colours of the age it was painted in
rested:     push hl
            call sv_save
            pop hl
            jp nc,found.say
            ld hl,P_NOSAVE
            jp found.say

panel_text: ld de,panwant
            ld bc,32
            ldir
            ret
panel_make: ld hl,pan_green
            ld a,(age)
            add a,a                 ; x 32
            add a,a
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            add hl,de
            call panel_text
            ld a,(dung)
            or a
            jr z,.land
            ld hl,(dh_name)
            ld de,panwant+27
            ld bc,5
            ldir
.land:
            ld hl,panwant+1
            ld a,(hlife)
            ld c,a
            ld a,(lifemax)
            ld b,a
.h:         push bc
            ld b,G_HEART
            ld a,c
            or a
            jr z,.none
            dec c
            jr .hn
.none:      ld b,G_HOLLOW
.hn:        ld (hl),b
            inc hl
            inc b
            ld (hl),b
            ld a,c
            pop bc
            ld c,a
            inc hl
            djnz .h
            ld a,(honey)
            or a
            jr z,.nojar
            ld a,G_JAR
            ld (panwant+17),a
.nojar:     ld hl,panwant+19
            ld a,(dung)             ; in there: how many keys
            or a
            jr z,.quest
            push hl
            call mykeys
            ld a,(hl)
            pop hl
            ld b,a
            ld a,G_KEY
            call .two
            inc hl
            ld (hl),b
            ret
.quest:     ld a,(quest)
            or a
            ret z
            ld b,a
            ld a,G_SCRAP
            call .two
            ld a,b
            cp GLASS
            ret c
            ld a,G_GLASS
            call .two
            ld a,b
            cp BLADE
            ret c
            ld a,G_BLADE
            call .two
            ld a,b
            cp BELL
            ret c
            ld a,G_BELL
.two:       ld (hl),a
            inc hl
            inc a
            ld (hl),a
            inc hl
            ret

seed:       dw $ACE1
blink:      db 0
tourn:      db 0
tourx:      dw 0
toury:      dw 0
scan:       db 0
farsee:     db 0
            ; ---- cleared for each game
vars:
sv0:        ; ---- what goes into the book (change SAVEV in build.py if this changes)
quest:      db 0
lifemax:    db 0
restx:      dw 0                    ; where we wake if we fall
resty:      dw 0
restin:     db 0                    ; the place inside the giant we are in, 0 none
told:       db 0                    ; bit 0: that the stones are cracked   2: the bell has rung in its ear
eyelife:    ds 2                    ; blows each has had: 3 and it sleeps
coat:       db 0                    ; 1, or 3 when it took the last blow
honey:      db 0                    ; jars, 2 at most
notes:      db 0                    ; of the lullaby: a bit for each part of it
ages:       db 0                    ; which other ages the glass knows
dbits:      ds 5*4                  ; what is done in each of the five: gates, chests, chimes
dkeys:      ds 5
opened:     ds 24                   ; the chests, then what else is done: the spring, the house, the wall (FSPRING ...)
broken:     ds 8
restage:    db 0                    ; the age our resting place is in
edge:       db 0                    ; the blade is keen: twice as hard on those who guard the lullaby
got:        db 0                    ; the side tools: bit 0 acorns, 1 the lamp, 2 the rope, 3 the whistle, 4 the moth paint, 5 the brooch
planted:    db 0                    ; bits 0 to 3 the acorns in the ground, 4 to 7 the ropes that hang
seen:       db 0                    ; the lookouts we have rested at
pages:      dw 0                    ; of his sketchbook
lvl:        db 0                    ; what it has taught us, a step for every four
            ds 8
sv1:
hx:         dw 0
hy:         dw 0
hdir:       db 0                    ; 0 down, 1 up, 2 left, 3 right
hwalk:      db 0
hswing:     db 0
hlife:      db 0
hinv:       db 0
hknock:     db 0
hkdir:      db 0
bx:         dw 0
by:         dw 0
sidebit:    db 0
efar:       db 0
eline:      db 0
shake:      db 0
rockt:      db 0
rockx:      dw 0
rocky:      dw 0
eyeshut:    ds 2
hearttab:   ds 5
awake:      ds ACTIVE*2
roomn:      db 0
shott:      db 0                    ; what the toad spat
shotx:      dw 0
shoty:      dw 0
shotway:    db 0
stoneon:    db 0
stonex:     dw 0
stoney:     dw 0
stonen:     db 0
dung:       db 0                    ; where we are: 0 the land, or a room; 1 to 5
goto:       db 0
mirror:     db 0
entg:       db 0                    ; whose everybody is there, see group
newpart:    db 0                    ; of the lullaby: we have just taken it
dfl:        dw 0                    ; its flags, in dbits
tbx:        dw 0
tby:        dw 0
nvis:       db 0
vis:        ds 2*SEEN
dv0:        ; ---- cleared each time we come in
dphase:     db 0                    ; what a valve goes by
dtimer:     db 0
dtflag:     db 0
ringing:    db 0
ringwhat:   db 0
bon:        db 0                    ; the fight
bst:        db 0
bct:        db 0
bhp:        db 0
bfl:        db 0
bossx:      dw 0
bossy:      dw 0
btx:        dw 0
bty:        dw 0
dv1:
outx:       dw 0                    ; the door we came in by, from outside
outy:       dw 0
varsend:
