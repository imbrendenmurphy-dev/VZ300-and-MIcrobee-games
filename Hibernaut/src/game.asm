; =====================================================================
;  The game: the hibernaut, what they shoot at, and the hearth.
;  Places are 16-bit x (dots, even) and y (rows).  Somebody's place is the middle of their feet; y is the first row under them, so on a floor it is the floor's own.
; =====================================================================
; one of them: 0 kind (0 nobody, 1 crawler, 2 flit, 3 icicle, 4 a puff, 5 an ember, 6 one that spits, 7 what it spat)  1 x  3 y  5 time  6 life  7 way  8 hurt  9 more
ESIZE       equ 10
TALL        equ 13                  ; how high we are, standing and curled up
SMALL       equ 7
DASHV       equ 8
BOUNCE      equ $FB80               ; off a creature's back.  Never more than a jump from its own floor would give: so it leads nowhere new
FLITB       equ $0200               ; off a flit, at most, and never faster than we came down on it
DAZED       equ 50                  ; pictures that it is dazed for
RACE        equ 60                  ; seconds, from the last hearth to the bridge
OM_TITLE    equ COLL                ; ov_menu
OM_SAVE     equ COLL+3
OM_END      equ COLL+6
OP_MAP      equ COLL                ; ov_map
OF_FIGHT    equ COLL+$380           ; ov_fight
RUNV        equ 4                   ; dots a picture.  The streaming keeps up with 8 across, 6 down, or 4 and 6 at once: see CONCEPT.md
JUMPV       equ $FA40               ; -5.75 rows a picture (8.8)
GRAV        equ $0098
FALLV       equ $0600

game_start: ld a,$09                ; the panel's ground, in one blanking
            ld (LATCH),a
            call waitfs
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,31
            ld (hl),$55             ; a line, then all dark
            ldir
            inc hl
            inc de
            ld bc,223
            ld (hl),$AA
            ldir
            ld a,2
            call ovl_load
            call out_load
            jp OM_TITLE

view:       call prefetch
            call fetch
            call complete
            jp copyview
; Nothing may be on its way when we want something else
drop:       xor a
            ld (asked),a
            ld (p_half),a
            jp quiet
; (region), as (warms), (opened) say it is now
set_region: ld a,(region)
            ld e,a
            ld d,0
            call bitof
            ld hl,warms
            and (hl)
            jr z,.c
            ld a,1
.c:         ld (warm),a
            ld hl,opened
            add hl,de
            ld a,(hl)
            ld (broken),a
; (region), (warm): its colours, its drawings, its everybody; the view is forgotten
set_ark:    call drop
.again:     call set_ark.which
            ld e,a
            add a,a
            add a,a
            add a,e                 ; x NART
            assert NART == 5
            ld l,a
            ld h,0
            ld de,ARTU
            add hl,de
            xor a
            ld de,ART
            ld b,NART
            call r_load
            jr c,.again
            ld a,(warm)
            or a
            ld a,0
            jr nz,.w
            ld a,$10
.w:         ld (css),a
            call forget_solid
            call forget
; everybody in their places, and the region's own 2K
populate:   call drop
.again:     call set_ark.which
            ld l,a
            ld h,0
            ld de,REGU
            add hl,de
            xor a
            ld de,ents
            ld b,1
            call r_load
            jr c,.again
            ld hl,nearl
            ld (nearp),hl
            ld hl,0
            ld (hintwas),hl
            ld (hintcur),hl
            ret
set_ark.which:
            ld a,(warm)
            ld l,a
            ld a,(region)
            add a,a
            add a,l
            ret

; ================================================================ the camera on its own
; (tdx) dots and (tdy) rows a picture towards (tourx), (toury).  C = there
tour_move:  ld a,2
            ld b,1
tour_by:    ld (tdx),a              ; A, B = how fast
            ld a,b
            ld (tdy),a
            ld c,0
            ld hl,(tourx)
            ld de,(camx)
            ld a,(tdx)
            call .axis
            ld (camx),de
            ld (camdx),a
            ld hl,(toury)
            ld de,(camy)
            ld a,(tdy)
            call .axis
            ld (camy),de
            ld (camdy),a
            ld a,c
            or a
            ret nz
            scf
            ret
.axis:      ld b,a                  ; DE goes to HL by B at most.  -> A = which way; C is counted up if it moved
            or a
            sbc hl,de
            jr z,.at
            inc c
            jr c,.neg
            ld a,h
            or a
            jr nz,.far
            ld a,l
            cp b
            jr nc,.far
            ld b,l
.far:       ld l,b
            ld h,0
            add hl,de
            ex de,hl
            ld a,b
            ret
.neg:       ld a,h
            inc a
            jr nz,.farn
            ld a,l
            neg
            jr z,.farn
            cp b
            jr nc,.farn
            ld b,a
.farn:      ex de,hl
            ld e,b
            ld d,0
            or a
            sbc hl,de
            ex de,hl
            ld a,b
            neg
            ret
.at:        xor a
            ret

; ================================================================ a game
; ov_menu has cleared or loaded everything; at BUF+1792 there may be something to say first
begin:      call ovl_drop
            call wake
            ld a,8
            ld (flash),a
            call redraw
            ld a,(BUF+1792)
            inc a
            jp z,arrived
            ld hl,BUF+1793
            call message
            call redraw
            ld hl,BUF+1793          ; (the second one lies after the end of the first)
.skip:      ld a,(hl)
            inc hl
            inc a
            jr nz,.skip
            call message
            jr arrived
play:
.frame:     call prefetch           ; asked for now, fetched when we have moved
            ld a,13
            call tickpoll
.ctl:       call controls
            call update
            ld a,(pressed)
            bit 6,a
            jr z,.nomap
            ld a,7
            ld (goto),a
.nomap:     ld a,(goto)             ; something large?
            or a
            jp nz,event
            call camera
            ld a,9
            call tickpoll
            call fetch
            call complete
            ld a,10
            call tickpoll
            ld a,(zone)
            dec a
            push af
            call z,darkwin
            call copyview
            pop af
            call z,darken
            call people
            call present
            jr .frame
event:      push af
            xor a
            ld (goto),a
            call drop
            pop af
            dec a
            add a,a
            ld e,a
            ld d,0
            ld hl,EVENTS
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            jp (hl)
EVENTS:     dw thaw,died,awakes,through,the_end,save,themap

; The first time in a cold region: a look at who sleeps there
arrived:    ld a,(warm)
            or a
            jr nz,play
            ld a,(region)
            call bitof
            ld hl,shown_g
            ld c,a
            and (hl)
            jp nz,play
            ld a,(hl)
            or c
            ld (hl),a
            ld hl,(rg_meet)
            ld a,h
            or a
            jp z,play
            ld a,F_CRACKLE
            call sfx
            xor a
            call jaunt
            call redraw
            jp play
; The view goes to (rg_lookx), (rg_looky) without us, HL is said there, and it comes back.  A: a jingle first?
jaunt:      push af
            push hl
            ld hl,(camx)
            ld (camsx),hl
            ld (tourx),hl
            ld hl,(camy)
            ld (camsy),hl
            ld a,1
            ld (absent),a
            ld hl,(rg_looky)
            ld (toury),hl
            call .fly
            ld hl,(rg_lookx)
            ld (tourx),hl
            call .fly
            ld b,24
.look:      push bc
            call .pic
            pop bc
            djnz .look
            pop hl
            pop af
            or a
            jr z,.say
            push hl
            ld c,0
            call jingle
            pop hl
.say:       call message
            call drop
            xor a
            ld (absent),a
            ld hl,(camsx)
            ld (camx),hl
            ld hl,(camsy)
            ld (camy),hl
            ld a,8
            ld (flash),a
            ret
.fly:       ld a,8
            ld b,6
            call tour_by
            ret c
            call .pic
            jr .fly
.pic:       ld hl,blink
            inc (hl)
            call view
            call people
            jp present
; Where we last rested, whole again
wake:       ld a,(restr)
            ld (region),a
            call set_region
            ld a,(rg_song)
            call set_song
            ld hl,(restx)
            ld (hx),hl
            ld hl,(resty)
            ld (hy),hl
            ld a,(lifemax)
            ld (hlife),a
            xor a
            ld (hinv),a
            ld (hcurl),a
            ld (hmode),a
            ld (hvx),a
            ld (hface),a
            ld (hknock),a
            ld (sparkt),a
            ld (shake),a
            ld (hdash),a
            ld (hrun),a
            ld (hwind),a
            ld (hmant),a
            ld (arct),a
            ld (zone),a
            ld (hflow),a
            ld (goto),a
            ld a,RACE
            ld (raceleft),a
            ld hl,0
            ld (hvy),hl
            ld hl,shots
            ld b,4*SSIZE
.z:         ld (hl),a
            inc hl
            djnz .z
            call cam_home
            jp panel_make
died:       call redraw
            ld a,J_FELL
            ld c,0
            call jingle
            ld hl,m_dead
            call racing
            jr nz,.say
            ld a,(raceleft)
            or a
            jr nz,.say
            ld hl,m_late
.say:       call message
            call wake
            call redraw
            jp play
redraw:     call drop
            xor a
            ld (camdx),a
            ld (camdy),a
            call complete
            ld a,(zone)
            dec a
            push af
            call z,darkwin
            call copyview
            pop af
            call z,darken
            jp people
; Z = the last hearth is lit, and time runs
racing:     ld a,(region)
            cp 7
            ret nz
            ld a,(warm)
            dec a
            ret

; ---------------------------------------------------------------- through a bulkhead
through:    ld a,F_CURL
            call sfx
.go:        ld b,0
.shut:      push bc
            call copyview
            call people
            pop bc
            push bc
            call shutter
            call present
            pop bc
            ld a,b
            add a,4
            ld b,a
            cp 32
            jr c,.shut
            ld a,(tor)
            ld (region),a
            ld hl,(tox)
            ld (hx),hl
            ld hl,(toy)
            ld (hy),hl
            xor a
            ld (hvx),a
            ld (sparkt),a
            ld (zone),a
            ld (hdash),a
            ld hl,shots
            ld b,4*SSIZE
.z:         ld (hl),a
            inc hl
            djnz .z
            call set_region
            ld a,(rg_song)
            call set_song
            call cam_home
            call panel_make
            ld b,28
.open:      push bc
            call complete
            call copyview
            call people
            pop bc
            push bc
            call shutter
            call present
            pop bc
            ld a,b
            sub 4
            ld b,a
            jr nc,.open
            jp arrived
; B rows of dark above and below
shutter:    ld a,b
            or a
            ret z
            cp 28
            jr c,.k
            ld a,28
.k:         push af
            ld hl,BUF
            call darken.rows
            pop af
            ld b,a
            ld a,VROWS
            sub b
            ld c,a
            call darken.rowat
            ld a,b
            jp darken.rows

; ---------------------------------------------------------------- a cradle: write it all down
save:       ld a,2
            call ovl_load
            call OM_SAVE
            call ovl_drop
            call redraw
            jp play
themap:     ld a,3
            call ovl_load
            call OP_MAP             ; ((goto) is 4 if we want to travel)
            call ovl_drop
            ld a,(warm)
            or a
            ld a,0
            jr nz,.w
            ld a,$10
.w:         ld (css),a
            call panel_make
            call redraw
            ld a,(goto)
            or a
            jp z,play
            xor a                   ; from cradle to cradle: we stand there, and rest
            ld (goto),a
            ld (hmode),a
            ld (hcurl),a
            ld (hknock),a
            ld (jbuf),a
            ld h,a
            ld l,a
            ld (hvy),hl
            ld a,F_CRADLE
            call sfx
            jp through.go
the_end:    ld a,2
            call ovl_load
            jp OM_END

; ---------------------------------------------------------------- the hearth is lit (or, with the damper, put out)
thaw:       xor a
            ld (ember),a
            call set_song
            ld b,46                 ; it catches: the ark shakes, and its colours flicker, faster and faster
.quake:     push bc
            ld a,b
            and 15
            ld a,F_THAW
            call z,sfx
            ld a,b
            and 1
            add a,2
            ld (shake),a
            call camera
            call complete
            call copyview
            call people
            pop bc
            push bc
            ld a,b
            and 7                   ; (no faster than three times a second: more can harm some people)
.f:         jr nz,.nof
            ld a,3
            ld (flash),a
.nof:       call present
            pop bc
            dec b
            jp nz,.quake
            ld a,(region)
            call bitof
            ld hl,warms
            xor (hl)
            ld (hl),a
            call set_region
            ld hl,shots
            ld b,4*SSIZE
            xor a
.z:         ld (hl),a
            inc hl
            djnz .z
            ld (sparkt),a
            ld (shake),a
            ld hl,(rg_hx)           ; from now on we wake here
            ld de,-36
            add hl,de
            ld (restx),hl
            ld hl,(rg_hy)
            ld (resty),hl
            ld a,(region)
            ld (restr),a
            ld a,(lifemax)
            ld (hlife),a
            call panel_make
            ld a,14
            ld (flash),a
            ld a,F_GONE
            call sfx
            ld b,40
            call linger
            ld a,(rg_song)
            call set_song
            ld b,20
            call linger
            ld a,(warm)
            or a
            jr nz,.warmed
            call redraw
            ld a,J_FROZEN
            ld c,0
            call jingle
            ld hl,m_cold
            call message
            jr .kept
.warmed:    ld hl,(rg_gone)
            ld a,J_THAWED
            call jaunt
            ld a,(got+P_DAMPER)     ; the first hearth of all: from now on we can travel
            or a
            jr nz,.kept
            ld a,(warms)
            ld b,a
            dec a
            and b
            jr nz,.kept
            call redraw
            ld hl,m_far
            call message
.kept:      call redraw
            call racing
            jp z,play               ; (time runs: no waiting for the card)
            jp save
; B pictures in which we only stand there
linger:     push bc
            call complete
            call copyview
            ld hl,blink
            inc (hl)
            call people
            call present
            pop bc
            djnz linger
            ret

; ---------------------------------------------------------------- she is awake: a film, and the end of this slice
awakes:     xor a
            call set_song
            ld a,1
            call ovl_load
            ld a,(rg_boss)
            cp 3
            jr c,.f3
            sub 3
.f3:        add a,S_FIGHT
            call set_song
            call OF_FIGHT           ; C = it got us
            push af
            call ovl_drop
            call forget
            ld a,(rg_song)
            call set_song
            call cam_home
            pop af
            jp c,died
            ld a,(lifemax)
            ld (hlife),a
            call panel_make
            ld a,8
            ld (flash),a
            call redraw
            jp play

; ================================================================ one picture's worth of happening
update:     ld hl,blink
            inc (hl)
            ld hl,hinv
            call count
            ld hl,noticet
            ld a,(hl)
            or a
            jr z,.nn
            dec (hl)
            call z,panel_make
.nn:        call clock
            call rings
            call hero
            ld a,23
            call tickpoll
            call fire
            call shoot
            call zones
            ld a,15
            call tickpoll
            call spark
            call things
            ld a,20
            call tickpoll
            call items
            jp places
count:      ld a,(hl)
            or a
            ret z
            dec (hl)
            ret

; ---------------------------------------------------------------- what is solid, for somebody 8 dots wide
; A = what: C if nobody can go there
stops:      cp 1
            jr z,.yes
            cp 6
            ccf
            ret nc
            cp 10                   ; 6 ice  7 cracked  8 plated  9 a gate
            ret
.yes:       scf
            ret
; A = what: Z = water, still or running
iswet:      cp 4
            ret z
            cp 10
            ret z
            cp 11
            ret
; Would somebody B rows high fit at HL, DE?  C = no.  Keeps HL, DE, BC
fits:       push de
            push bc
            dec de
.row:       call .two
            jr c,.out
            ld a,b
            cp 5
            jr c,.last
            sub 4
            ld b,a
            dec de
            dec de
            dec de
            dec de
            jr .row
.last:      dec a
            jr z,.ok
            ld b,a
.d:         dec de
            djnz .d
            call .two
            jr .out
.ok:        or a
.out:       pop bc
            pop de
            ret
.two:       push hl
            ld a,l
            sub 4
            ld l,a
            jr nc,.a
            dec h
.a:         call cellat
            call stops
            jr c,.no
            ld a,l
            add a,7
            ld l,a
            jr nc,.b
            inc h
.b:         call cellat
            call stops
.no:        pop hl
            ret
; Is there a floor under HL, DE?  C = yes, (under) = what.  Keeps HL, DE, BC
floorat:    ld a,e
            and 3
            jr nz,.none
            push hl
            ld a,l
            sub 4
            ld l,a
            jr nc,.a
            dec h
.a:         call .one
            jr c,.yes
            ld a,l
            add a,7
            ld l,a
            jr nc,.b
            inc h
.b:         call .one
.yes:       pop hl
            ret
.none:      or a
            ret
.one:       call cellat
            ld (under),a
            cp 2
            jr z,.ledge
            cp 3
            jp nz,stops
            push de                 ; the top of a vine carries us like a ledge
            dec de
            dec de
            dec de
            dec de
            call cellat
            pop de
            sub 3
            ret z                   ; (NC: there is more of it above)
.ledge:     ld a,(hdrop)            ; we may be on our way down through it
            or a
            ret nz                  ; (NC)
            scf
            ret
how_tall:   ld a,(hcurl)
            or a
            ld b,TALL
            ret z
            ld b,SMALL
            ret

; ---------------------------------------------------------------- the hibernaut.  hmode: 0 on a floor, 1 in the air, 2 on a vine, 3 on ice, by the picks, 4 pulled up a line, 5 hanging from a ring
hero:       ld a,(hmant)            ; over the edge of the ice, without being asked twice
            or a
            jr z,.nom
            dec a
            ld (hmant),a
            ld a,(hside)
            or a
            ld a,8
            jr z,.mr
            ld a,4
.mr:        ld hl,held
            or (hl)
            ld (hl),a
.nom:       ld hl,hdrop
            call count
            ld hl,hcoy
            call count
            ld hl,hbnc
            call count
            ld hl,jbuf              ; (last: what follows wants HL here)
            call count
            ld a,(pressed)
            bit 5,a
            jr z,.nj
            ld (hl),4               ; a jump pressed a moment too early still counts
.nj:        ld hl,(hx)              ; in water?
            ld de,(hy)
            dec de
            dec de
            dec de
            dec de
            dec de
            call cellat
            ld c,0
            cp 10
            jr nz,.nfr
            inc c
.nfr:       cp 11
            jr nz,.nfl
            ld c,2
.nfl:       ld hl,hflow
            ld (hl),c
            call iswet
            ld a,0
            jr nz,.dry
            inc a
.dry:       ld hl,hwet
            cp (hl)
            ld (hl),a
            jr z,.same
            ld a,(hvy+1)
            add a,2                 ; only if we go in or out with some speed
            cp 4
            ld a,F_SPLASH
            call nc,sfx
.same:      ld a,(hmode)
            cp 2
            jp z,climbing
            cp 3
            jp z,icing
            cp 4
            jp z,zipping
            cp 5
            jp z,hanging
            ; ---- up, before a vine
            ld a,(held)
            bit 0,a
            jr z,.novine
            bit 5,a
            jr nz,.novine
            ld a,(hcurl)
            or a
            jr nz,.novine
            ld hl,(hx)
            ld de,(hy)
            ld bc,-6                ; (as climbing itself asks, or we would let go at once)
            ex de,hl
            add hl,bc
            ex de,hl
            call cellat
            cp 3
            jr nz,.novine
            ld a,2
            ld (hmode),a
            xor a
            ld (hvx),a
            ld (hyf),a
            ld h,a
            ld l,a
            ld (hvy),hl
            jp climbing
.novine:    ld a,(hmode)            ; down, from the top of a vine
            or a
            jr nz,.notop
            ld a,(held)
            and $22
            cp 2
            jr nz,.notop
            ld a,(hcurl)
            or a
            jr nz,.notop
            ld hl,(hx)
            ld de,(hy)
            call cellat
            cp 3
            jr nz,.notop
            ld hl,4                 ; half of us over the floor beside it?  Then first to its middle
            add hl,de
            ex de,hl
            ld hl,(hx)
            ld b,TALL
            call fits
            jr nc,.fitsd
            ld bc,-4
            add hl,bc
            ld de,(hy)
            call cellat
            cp 3
            ld de,2
            jr nz,.nudge
            ld de,-2
.nudge:     xor a
            ld (hvx),a
            jp hstep
.fitsd:     ld de,(hy)
            inc de
            ld (hy),de
            ld a,2
            ld (hmode),a
            xor a
            ld (hvx),a
            ld (hyf),a
            jp climbing
.notop:     call icegrab
            jp c,icing
            call posture
            ; ---- left and right
            ld a,(hwet)
            or a
            ld a,(hdash)
            ld c,RUNV
            jr z,.dryv
            ld a,(got+P_FINS)
            or a
            jr nz,.v
            ld c,2
            jr .v
.dryv:      or a
            jr z,.v
            ld c,DASHV
            ld a,(hmode)
            or a
            jr z,.v
            ld c,6
.v:         ld a,(hknock)
            or a
            jr z,.free
            dec a
            ld (hknock),a
            jr .move
.free:      ld b,0
            ld a,(sel)
            or a
            jr z,.walk
            call aiming
            jr z,.nl
.walk:      ld a,(held)
            bit 3,a
            jr z,.nr
            ld b,c
            ld hl,hface
            ld (hl),0
.nr:        bit 2,a
            jr z,.nl
            ld a,c
            neg
            ld b,a
            ld a,1
            ld (hface),a
.nl:        call dashing
            ld a,(hmode)            ; ice lets go of us slowly
            or a
            jr nz,.grip
            ld a,(under)
            cp 6
            jr nz,.grip
            ld a,(blink)
            and 3
            jr nz,.move
.grip:      ld a,(hvx)
            cp b
            jr z,.move
            sub b                   ; two dots nearer to what we want
            jp m,.faster
            ld a,(hvx)
            sub 2
            jr .setv
.faster:    ld a,(hvx)
            add a,2
.setv:      ld (hvx),a
.move:      ld a,(hvx)
            or a
            jr z,.moved
            ld de,2
            jp p,.pos
            neg
            ld de,-2
.pos:       srl a
            ld b,a
.step:      push bc
            push de
            call hstep
            pop de
            pop bc
            jr c,.wall
            djnz .step
            ld a,(hmode)
            or a
            jr nz,.moved
            ld hl,hwalk
            inc (hl)
            ld a,(hl)
            and 7
            ld a,F_STEP
            call z,sfx
            jr .moved
.wall:      ld a,(hdash)
            or a
            call nz,smash
            xor a
            ld (hvx),a
            ld (hdash),a
            ld (hrun),a
.moved:     ld a,(hflow)            ; running water takes us along, unless we have the fins
            or a
            jr z,.still
            ld hl,got+P_FINS
            bit 0,(hl)
            jr nz,.still
            dec a
            ld de,2
            jr z,.fl
            ld de,-2
.fl:        push de
            call hstep
            pop de
            call hstep
.still:     ld a,(hwet)             ; under water, up swims up as well: one stroke after another
            or a
            jr z,.nup
            ld a,(held)
            rrca
            jr nc,.nup
            ld a,(hvy+1)
            rla
            jr c,.nup
            ld hl,(hy)
            ld de,-13
            add hl,de
            ex de,hl
            ld hl,(hx)
            call cellat
            call iswet
            jr nz,.nup
            ld a,1
            ld (jbuf),a
.nup:       ; ---- on a floor?
            ld a,(hmode)
            or a
            jp nz,.air
            ld hl,(hx)
            ld de,(hy)
            call floorat
            jr c,.stand
            ld hl,4                 ; a step down
            add hl,de
            ex de,hl
            ld hl,(hx)
            call floorat
            jr nc,.off
            ld (hy),de
.stand:     xor a
            ld (hwind),a
            ld hl,jbuf
            ld a,(hl)
            or a
            ret z
            ld (hl),0
            ld a,(held)             ; down and jump: through a ledge
            bit 1,a
            jr z,.jump
            ld a,(under)            ; (2 a ledge, 3 the top of a vine)
            and $FE
            cp 2
            jr nz,.jump
            ld a,3
            ld (hdrop),a
            jr .air0
.jump:      ld a,(hcurl)
            or a
            ret nz
            ld hl,JUMPV
            ld a,(hwet)
            or a
            jr z,.j
            ld hl,$FC00
.j:         ld (hvy),hl
            ld a,F_JUMP
            call sfx
            xor a
            ld (hcoy),a
.air0:      ld a,1
            ld (hmode),a
            xor a
            ld (hyf),a
            jr .rise
.off:       ld a,1                  ; walked off the edge: for a moment we may still jump
            ld (hmode),a
            ld a,3
            ld (hcoy),a
            ld hl,0
            ld (hvy),hl
            xor a
            ld (hyf),a
            ; ---- in the air
.air:       ld a,(hwet)
            or a
            jr nz,.swim
            ld a,(hcoy)
            or a
            jr z,.nocoy
            ld a,(jbuf)
            or a
            jr z,.nocoy
            xor a
            ld (jbuf),a
            jr .jump
.nocoy:     ld a,(pressed)          ; second wind
            bit 5,a
            jr z,.nowind
            ld a,(got+P_WIND)
            ld hl,hwind
            or a
            jr z,.nowind
            ld a,(hl)
            or a
            jr nz,.nowind
            inc (hl)
            ld (jbuf),a
            ld hl,JUMPV
            ld (hvy),hl
            ld a,F_JUMP
            call sfx
            jr .rise
.nowind:    ld a,(held)             ; let go early and the jump is short
            bit 5,a
            jr nz,.rise
            ld a,(hknock)
            ld hl,hbnc              ; (a bounce is not cut short)
            or (hl)
            jr nz,.rise
            ld hl,(hvy)
            ld a,h
            or a
            jp p,.rise
            cp $FE
            jr nc,.rise
            ld hl,$FE00
            ld (hvy),hl
.rise:      ld hl,(hvy)
            ld de,GRAV
            add hl,de
            ld (hvy),hl
            ld a,h
            or a
            jp m,.fall
            cp HIGH(FALLV)
            jr c,.fall
            ld hl,FALLV
            ld (hvy),hl
            jr .fall
.swim:      ld a,(jbuf)             ; a stroke; at the surface it is a leap
            or a
            jr z,.sink
            xor a
            ld (jbuf),a
            ld a,F_SPLASH
            call sfx
            ld hl,(hy)
            ld de,-13
            add hl,de
            ex de,hl
            ld hl,(hx)
            call cellat
            call iswet
            ld hl,$FD40
            jr z,.stroke
            ld hl,JUMPV
.stroke:    ld (hvy),hl
.sink:      ld hl,(hvy)
            ld de,$0030
            add hl,de
            ld a,h
            or a
            jp m,.deep
            cp 1
            jr c,.deep
            ld a,l
            cp $80
            jr c,.deep
            ld hl,$0180
.deep:      ld (hvy),hl
.fall:      ; ---- so many rows up or down
            ld hl,(hvy)
            ld a,(hyf)
            add a,l
            ld (hyf),a
            ld a,h
            adc a,0
            ret z
            jp m,.up
            ld b,a
.down:      push bc
            ld hl,(hx)
            ld de,(hy)
            call floorat
            pop bc
            jr c,.land
            inc de
            ld (hy),de
            djnz .down
            ret
.land:      xor a
            ld (hmode),a
            ld a,(hvy+1)
            cp 6                    ; from higher up than one can jump: the knees give
            jr c,.soft
            ld hl,hsquat
            ld (hl),8
.soft:      cp 4
            ld a,F_LAND
            call nc,sfx
            ld hl,0
            ld (hvy),hl
            ret
.up:        neg
            ld b,a
.rows:      push bc
            call how_tall
            ld hl,(hy)
            ld a,l
            sub b
            ld l,a
            jr nc,.nb
            dec h
.nb:        dec hl                  ; the row above our head
            ex de,hl
            ld hl,(hx)
            ld a,e
            and 3
            cp 3
            jr nz,.clear
            call fits.two
            jr c,.bump
.clear:     ld hl,(hy)
            dec hl
            ld (hy),hl
            pop bc
            djnz .rows
            ret
.bump:      pop bc
            ld hl,0
            ld (hvy),hl
            ret
; DE = two dots left or right.  C = no way
hstep:      ld hl,(hx)
            add hl,de
            ex de,hl                ; DE = there
            push de
            call how_tall
            pop hl
            ld de,(hy)
            call fits
            jr nc,.go
            ld a,(hmode)            ; a step up, or a slope
            or a
            scf
            ret nz
            dec de
            dec de
            dec de
            dec de
            call fits
            ret c
            ld (hy),de
.go:        ld (hx),hl
            or a
            ret
; Curling up, and standing again
posture:    ld a,(hcurl)
            or a
            jr nz,.curled
            ld a,(pressed)
            bit 1,a
            ret z
            ld a,(got+P_CURL)
            or a
            ret z
            ld a,(hmode)
            or a
            ret nz
            ld a,(under)            ; (down on a ledge may be the first half of a drop through it)
            cp 2
            jr nz,.cu
            ld a,(held)
            bit 5,a
            ret nz
.cu:        ld a,1
            ld (hcurl),a
            ld a,F_CURL
            jp sfx
.curled:    ld a,(pressed)
            and $21
            ret z
            ld hl,(hx)
            ld de,(hy)
            ld b,TALL
            call fits
            ret c
            xor a
            ld (hcurl),a
            ld a,F_CURL
            jp sfx

; ---------------------------------------------------------------- on a vine
climbing:   ld a,(jbuf)
            or a
            jr z,.no
            xor a
            ld (jbuf),a
            inc a
            ld (hmode),a
            ld hl,$FB80
            ld a,(held)
            bit 1,a
            jr z,.leap
            ld hl,0
.leap:      ld (hvy),hl
            ld a,F_JUMP
            jp sfx
.no:        ld a,(held)
            ld c,a
            bit 0,c
            jr z,.nup
            ld b,3
.u:         push bc
            call .hold              ; as long as there is some of it to hold
            jr nz,.top
            ld hl,(hy)
            dec hl
            ex de,hl
            ld hl,(hx)
            ld b,TALL
            call fits
            jr c,.ue
            ld (hy),de
            pop bc
            djnz .u
            jr .nup
.top:       pop bc                  ; at its top we stand
            xor a
            ld (hmode),a
            ret
.ue:        pop bc
            jr .side
; Z = there is vine at our chest or at our feet
.hold:      ld hl,(hy)
            ld de,-6
            add hl,de
            ex de,hl
            ld hl,(hx)
            call cellat
            cp 3
            ret z
            ld de,(hy)
            dec de
            call cellat
            cp 3
            ret
.nup:       bit 1,c
            jr z,.side
            ld b,3
.d:         push bc
            ld hl,(hx)
            ld de,(hy)
            call floorat
            jr nc,.dn
            pop bc
            xor a
            ld (hmode),a
            ret
.dn:        inc de
            ld (hy),de
            pop bc
            djnz .d
.side:      ld de,0
            bit 3,c
            jr z,.nr
            ld de,2
            xor a
            ld (hface),a
.nr:        bit 2,c
            jr z,.nl
            ld de,-2
            ld a,1
            ld (hface),a
.nl:        ld a,d
            or e
            call nz,hstep
            call .hold              ; still a vine here?
            ret z
            ld a,1
            ld (hmode),a
            ld hl,0
            ld (hvy),hl
            ret

; ---------------------------------------------------------------- shots: 0 how long yet  1 x  3 y  5 dots, 6 rows a picture
SSIZE       equ 7
; Which way do we aim?  -> A: 0 ahead 1 up and ahead 2 up 3 down and ahead 4 down
aim:        ld a,(held)
            ld c,a
            bit 0,c
            jr z,.nup
            ld a,(hmode)
            cp 2
            jr z,.vine              ; (on a vine up is up the vine; and on the ice)
            cp 3
.vine:      ld a,0
            ret z
            ld a,c
            and 12
            ld a,2
            ret z
            dec a
            ret
.nup:       ld a,(hmode)
            dec a
            ld a,0
            ret nz
            bit 1,c
            ret z
            ld a,c
            and 12
            ld a,4
            ret z
            dec a
            ret
fire:       ld hl,hcool
            call count
            ld a,(hcurl)
            or a
            jp nz,.spark
            ld a,(pressed)          ; a ring to go to?
            and 16
            jr z,.noring
            call findring
            ret c
.noring:    call arc
            ret c
            ld a,(held)
            and 16
            ret z
            ld a,(hcool)
            or a
            ret nz
            ld hl,shots
            ld b,4
.l:         ld a,(hl)
            or a
            jr z,.here
            ld de,SSIZE
            add hl,de
            djnz .l
            ret
.here:      push hl
            ld a,5
            ld (hcool),a
            ld a,F_SHOT
            call sfx
            call aim
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,AIMS
            add hl,de
            ld c,(hl)               ; where it starts, how it goes
            inc hl
            ld b,(hl)
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,(hface)
            or a
            jr z,.right
            ld a,c
            neg
            ld c,a
            ld a,e
            neg
            ld e,a
.right:     pop hl
            ld (hl),15
            inc hl
            push de
            push bc
            ld a,c
            call sext
            push hl
            ld hl,(hx)
            add hl,de
            ex de,hl
            pop hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            pop bc
            ld a,b
            call sext
            push hl
            ld hl,(hy)
            add hl,de
            ex de,hl
            pop hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            pop de
            ld (hl),e
            inc hl
            ld (hl),d
            ret
.spark:     ld a,(pressed)
            and 16
            ret z
            ld a,(sparkt)
            or a
            ret nz
            ld a,32
            ld (sparkt),a
            ld hl,(hx)
            ld (sparkx),hl
            ld hl,(hy)
            ld (sparky),hl
            ld a,F_CURL
            jp sfx
AIMS:       db 6,-7,8,0, 6,-10,6,-4, 0,-13,0,-6, 6,-4,6,4, 0,0,0,6
sext:       ld e,a
            rla
            sbc a,a
            ld d,a
            ret
shoot:      ld ix,shots
            ld b,4
.l:         push bc
            ld a,(ix+0)
            or a
            jr z,.n
            dec (ix+0)
            jr z,.n
            ld a,(ix+5)
            call sext
            ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            ld (ix+1),l
            ld (ix+2),h
            push hl
            ld a,(ix+6)
            call sext
            ld l,(ix+3)
            ld h,(ix+4)
            add hl,de
            ld (ix+3),l
            ld (ix+4),h
            ex de,hl
            pop hl
            call cellat
            call stops
            jr nc,.n
            ld a,(ix+0)             ; something hard: it glances off
            cp 4
            jr c,.n
            ld (ix+0),3
            ld (ix+5),0
            ld (ix+6),0
            ld a,F_GLANCE
            call sfx
.n:         ld de,SSIZE
            add ix,de
            pop bc
            djnz .l
            ret

; ---------------------------------------------------------------- the spark we leave behind when curled up: lies there, then bursts
spark:      ld hl,sparkt
            ld a,(hl)
            or a
            ret z
            dec (hl)
            cp 9
            jr z,.bang
            ret nc
            ret
.bang:      ld a,F_BOOM
            call sfx
            ld a,8
            ld (shake),a
            ld hl,(sparkx)
            ld (bx),hl
            ld hl,(sparky)
            ld de,-4
            add hl,de
            ld (by),hl
            ld b,ENTS               ; whoever is near
            ld ix,ents
.e:         push bc
            ld a,(ix+0)
            dec a
            cp 3
            jr nc,.en
            ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld bc,18*256+14
            call bnear
            call c,ent_dies
.en:        ld de,ESIZE
            add ix,de
            pop bc
            djnz .e
            ld a,7                  ; a cracked wall?
            ld bc,26*256+36
; Any wall of kind A near (bx, by), B dots, C rows?  Then it goes
wallnear:   ld (wkind),a
            ld hl,(rg_walls)
.l:         ld a,(hl)
            or a
            ret z
            ld (wbit),a
            inc hl
            push hl
            ld a,(broken)
            ld e,a
            ld a,(wbit)
            and e
            jr nz,.n
            ld a,(wkind)
            cp (hl)
            jr nz,.n
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ex de,hl
            push bc
            call bnear
            pop bc
            jr c,.this
.n:         pop hl
            ld de,9
            add hl,de
            jr .l
.this:      pop hl
; The wall (wbit) is open from now on
openwall:   ld a,(wbit)
            ld hl,broken
            or (hl)
            ld (hl),a
            ld c,a
            ld a,(region)
            ld e,a
            ld d,0
            ld hl,opened
            add hl,de
            ld (hl),c
            call drop
            ld a,F_BOOM
            call sfx
            ld a,16
            ld (shake),a
            ld a,3
            ld (flash),a
            jp repatch
; We ran into something: was it plated?
smash:      ld hl,(hx)
            ld (bx),hl
            ld hl,(hy)
            ld de,-7
            add hl,de
            ld (by),hl
            ld a,8
            ld bc,16*256+34
            jr wallnear

; Is (bx, by) near HL, DE?  B = dots, C = rows.  C = yes
bnear:      push de
            ld de,(bx)
            call apart
            pop de
            cp b
            ret nc
            ex de,hl
            ld de,(by)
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
; Are we near (bx, by)?  B = dots, C = rows
hnear:      ld a,(hcurl)
            or a
            ld de,-7
            jr z,.t
            ld de,-4
.t:         ld hl,(hy)
            add hl,de
            ex de,hl
            ld hl,(hx)
            jr bnear

; ---------------------------------------------------------------- everybody
things:     call inview_at
            ld hl,nearl
            ld (nearp),hl
            ld b,ENTS
            ld ix,ents
.l:         push bc
            ld a,(ix+0)
            or a
            jr z,.n
            call inview
            jr nc,.n
            ld hl,(nearp)           ; people draws only these
            ld a,ixl
            ld (hl),a
            inc hl
            ld a,ixh
            ld (hl),a
            inc hl
            ld (nearp),hl
            ld a,5
            call tickv
            call thing
.n:         ld de,ESIZE
            add ix,de
            pop bc
            djnz .l
            ret
; Is IX's one near the view?  C = yes
inview:     ld a,(ix+1)             ; (most are far to one side: this must be quick)
.x0:        sub 0
            ld l,a
            ld a,(ix+2)
.x1:        sbc a,0
            jr nz,.no
            ld a,l
            cp 128+32
            ret nc
            ld a,(ix+3)
.y0:        sub 0
            ld l,a
            ld a,(ix+4)
.y1:        sbc a,0
            jr nz,.no
            ld a,l
            cp VROWS+28
            ret
.no:        or a
            ret
; Before a round of them: where the view is now
inview_at:  ld hl,(camx)
            ld de,-16
            add hl,de
            ld a,l
            ld (inview.x0+1),a
            ld a,h
            ld (inview.x1+1),a
            ld hl,(camy)
            ld de,-12
            add hl,de
            ld a,l
            ld (inview.y0+1),a
            ld a,h
            ld (inview.y1+1),a
            ret
thing:      ld a,(ix+8)
            or a
            jr z,.nh
            dec (ix+8)
.nh:        inc (ix+5)
            ld l,(ix+1)             ; its middle
            ld h,(ix+2)
            ld (bx),hl
            ld l,(ix+3)
            ld h,(ix+4)
            ld de,-5
            add hl,de
            ld (by),hl
            ld a,(ix+0)
            bit 7,(ix+9)            ; dazed?
            jr z,.awake
            cp 7
            jp nz,.dazed
.awake:     cp 6
            jp z,spitter
            jp nc,spat
            cp 4
            jp z,.puff
            jp nc,.ember
            cp 2
            jp z,.flit
            jp nc,.icicle
            ; ---- the crawler: along its floor, and back at the end of it
            ld a,(warm)             ; quicker when it is warm
            or a
            jr nz,.go
            bit 0,(ix+5)
            jp nz,.touch
.go:        ld l,(ix+1)
            ld h,(ix+2)
            ld de,8
            ld a,(ix+7)
            or a
            jr z,.r
            ld de,-8
.r:         add hl,de
            ld e,(ix+3)
            ld d,(ix+4)
            call cellat             ; no floor ahead, or a wall?
            cp 2
            jr z,.f
            call stops
            jr nc,.turn
.f:         dec de
            dec de
            call cellat
            call stops
            jr c,.turn
            ld de,2
            ld a,(ix+7)
            or a
            jr z,.r2
            ld de,-2
.r2:        call .shift
            jp .touch
.turn:      ld a,(ix+7)
            xor 1
            ld (ix+7),a
            jp .touch
.shift:     ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            ld (ix+1),l
            ld (ix+2),h
            ret
            ; ---- the flit: hangs in the air, and drifts to where it is warm: us
.flit:      ld bc,60*256+44
            call hnear
            jr nc,.bob
            bit 0,(ix+5)
            jp nz,.touch
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 3
            jr c,.level
            ld de,2
            ld a,(sidebit)
            or a
            jr z,.fx
            ld de,-2
.fx:        call .try
.level:     ld hl,(hy)
            ld de,-7
            add hl,de
            ld de,(by)
            call apart
            cp 2
            jr c,.bob
            ld a,(sidebit)
            or a
            ld de,1
            jr z,.fy
            ld de,-1
.fy:        call .tryy
            jr .touch
.bob:       ld a,(ix+5)
            and 7
            jr nz,.touch
            bit 3,(ix+5)
            ld de,1
            jr z,.by
            ld de,-1
.by:        call .tryy
            jr .touch
.try:       ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            push hl
            ld e,(ix+3)
            ld d,(ix+4)
            dec de
            dec de
            dec de
            call cellat
            pop hl
            call stops
            ret c
            ld (ix+1),l
            ld (ix+2),h
            ret
.tryy:      ld l,(ix+3)
            ld h,(ix+4)
            add hl,de
            push hl
            bit 7,d
            jr z,.dn
            ld de,-9
            add hl,de
.dn:        ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call cellat
            pop hl
            call stops
            ret c
            ld (ix+3),l
            ld (ix+4),h
            ret
            ; ---- has it got us?  Have we got it?
.touch:     ld bc,10*256+9
            call hnear
            jr nc,.shots
            ld a,(hdash)            ; (at a dash it is the other one who is hurt)
            or a
            jp nz,ent_dies
            bit 7,(ix+9)            ; dazed already: one bounce, then we fall past it; again and again only for those who hold jump,
            jr z,.fresh             ; and never on a flit, or one could stay up there
            ld a,(ix+0)
            cp 2
            jr z,.shots
            ld a,(held)
            bit 5,a
            jr z,.shots
.fresh:     call stomp
            jr c,.shots
            ld a,(hbnc)
            or a
            jr nz,.shots
            bit 7,(ix+9)
            call z,hurt
.shots:     ld iy,shots
            ld b,4
.s:         push bc
            ld a,(iy+0)
            cp 4
            jr c,.sn
            ld l,(iy+1)
            ld h,(iy+2)
            ld e,(iy+3)
            ld d,(iy+4)
            ld bc,10*256+8
            call bnear
            jr nc,.sn
            ld (iy+0),3
            ld (iy+5),0
            ld (iy+6),0
            pop bc
            ld (ix+8),4
            ld a,F_HIT
            call sfx
            dec (ix+6)
            jp z,ent_dies
            ret
.sn:        ld de,SSIZE
            add iy,de
            pop bc
            djnz .s
            ret
            ; ---- we have landed on it: it stays where it is (a flit sinks), and does nobody any harm until it comes round
.dazed:     dec (ix+5)
            ld a,(ix+9)
            dec a
            cp $80
            jr nz,.dz
            xor a
.dz:        ld (ix+9),a
            and 1
            jp nz,.touch
            ld a,(ix+0)
            cp 2
            jp nz,.touch
            ld de,1
            call .tryy
            jp .touch
            ; ---- the icicle: hangs there until somebody walks under it, trembles, and comes down
.icicle:    ld a,(ix+9)
            or a
            jr nz,.loose
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 14
            jp nc,.shots
            ld hl,(by)              ; are we below?
            ld de,(hy)
            or a
            sbc hl,de
            jp nc,.shots
            ld (ix+9),1
            ld a,F_CRACKLE
            jp sfx
.loose:     inc (ix+9)
            cp 9
            jp c,.shots
            sub 9
            cp 5
            jr c,.v
            ld a,5
.v:         inc a
            ld b,a
            ld l,(ix+3)
            ld h,(ix+4)
.dr:        inc hl
            ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call cellat
            ex de,hl
            cp 2
            jr z,.smash
            call stops
            jr c,.smash
            djnz .dr
            ld (ix+3),l
            ld (ix+4),h
            ld bc,8*256+11
            call hnear
            ret nc
            call hurt
.smash:     ld (ix+3),l
            ld (ix+4),h
            ld a,F_GONE
            call sfx
            ld (ix+0),4
            ld (ix+5),0
            ld (ix+9),0
            ret
.puff:      ld a,(ix+5)
            cp 8
            ret c
            ld a,(ix+9)             ; and it may leave an ember behind
            ld (ix+0),a
            ld (ix+5),0
            ret
.ember:     ld a,(ix+5)
            cp 200
            jr nc,.cold
            ld bc,11*256+11
            call hnear
            ret nc
            ld a,(hlife)
            ld hl,lifemax
            cp (hl)
            jr nc,.full
            inc a
            ld (hlife),a
            call panel_make
.full:      ld a,F_FOUND
            call sfx
.cold:      ld (ix+0),0
            ret
; It is done for
ent_dies:   ld a,F_GONE
            call sfx
            ld a,(ix+0)
            cp 3
            ld b,0
            jr z,.no
            call rnd
            and 1
            jr z,.no
            ld b,5
.no:        ld (ix+9),b
            ld (ix+0),4
            ld (ix+5),0
            ret
; It touches us, but did we come down on its back?  Then C = yes: we bounce, and it is dazed
stomp:      ld a,(hmode)
            dec a
            jr nz,.no
            ld hl,(hvy)
            ld a,h
            or l
            jr z,.no
            bit 7,h
            jr nz,.no
            ld e,h                  ; were our feet above its middle a picture ago?
            ld d,0
            ld hl,(hy)
            or a
            sbc hl,de
            ld de,(by)
            scf
            sbc hl,de
            dec hl
            bit 7,h
            jr z,.no
            ld hl,$FE80
            ld a,(hwet)
            or a
            jr nz,.go
            ld a,(ix+0)
            cp 2
            jr z,.flit
            ld hl,BOUNCE
            jr .go
.flit:      ld de,(hvy)
            ld hl,FLITB
            or a
            sbc hl,de
            jr nc,.slow
            ld de,FLITB
.slow:      ld hl,0
            or a
            sbc hl,de
.go:        ld (hvy),hl
            xor a
            ld (hyf),a
            ld (hcoy),a
            ld a,8
            ld (hbnc),a
            ld (ix+9),$80+DAZED
            ld a,F_BOUNCE
            call sfx
            scf
            ret
.no:        or a
            ret
; We are hurt, and thrown back from (bx)
hurt:       ld a,(hmode)            ; (nobody is thrown off a line)
            cp 4
            ret z
            ld a,(hinv)
            or a
            ret nz
            ld a,(ovl)              ; the cradle that we rest in is a shelter
            or a
            jr nz,.harm
            ld a,(restr)
            ld hl,region
            cp (hl)
            jr nz,.harm
            ld hl,(restx)
            ld de,(hx)
            call .near8
            jr nc,.harm
            ld hl,(resty)
            ld de,(hy)
            call .near8
            ret c
.harm:
            ld a,30
            ld (hinv),a
            ld a,3
            ld (hknock),a
            ld a,3
            ld (flash),a
            ld a,F_HURT
            call sfx
            ld hl,(hx)
            ld de,(bx)
            call apart
            ld a,(sidebit)
            or a
            ld a,4
            jr z,.w
            ld a,-4
.w:         ld (hvx),a
            ld hl,$FD00
            ld (hvy),hl
            ld a,1
            ld (hmode),a
            ld hl,hlife
            dec (hl)
            jp nz,panel_make
            ld a,2
            ld (goto),a
            jp panel_make
.near8:     or a                    ; C = no more than 8 apart
            sbc hl,de
            ld de,8
            add hl,de
            ld de,17
            or a
            sbc hl,de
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

; ---------------------------------------------------------------- things to take: db what (0 to 9 a power, 20 a heat cell, 21 a log, 30 to 32 an ending); dw x, y; dw what is said
items:      ld a,(blink)            ; one of them a picture
            and 7
            ld hl,rg_nitems
            cp (hl)
            ret nc
            ld b,a
            call taken
            ret nz
            ld a,c
            ld (itbit),a
            ld a,(hl)
            ld (itkind),a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (bx),de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (ittext),hl
            ld hl,-6
            add hl,de
            ld (by),hl
            ld bc,14*256+13
            call hnear
            ret nc
            ld a,(itkind)
            cp 30
            jp nc,.ending
            ld a,(region)
            ld e,a
            ld d,0
            ld hl,items_got
            add hl,de
            ld a,(itbit)
            or (hl)
            ld (hl),a
            ld a,(itkind)
            cp 10
            ld a,J_POWER
            jr c,.jin
            ld a,J_FOUND
.jin:       ld c,F_FOUND
            call jingle
            ld a,(itkind)
            cp 20
            jr z,.cell
            jr nc,.log
            ld e,a
            ld d,0
            ld hl,got
            add hl,de
            ld (hl),1
            jr .say
.log:       ld hl,logs
            inc (hl)
            jr .say
.cell:      ld hl,cells
            inc (hl)
            ld a,(hl)
.m3:        sub 3
            jr z,.more
            jr nc,.m3
            jr .full
.more:      ld hl,lifemax
            ld a,(hl)
            cp 12
            jr nc,.full
            inc (hl)
.full:      ld a,(lifemax)
            ld (hlife),a
            call panel_make
            ld hl,pan_cells         ; which of the three this was
            ld de,panwant+18
            ld bc,14
            ldir
            ld a,(cells)
.t3:        cp 4
            jr c,.nth
            sub 3
            jr .t3
.nth:       ld (panwant+18+8),a
            ld a,60
            ld (noticet),a
.say:       call camera
            call redraw
            ld hl,(ittext)
            jp message
.ending:    ld b,a
            ld a,(held)
            rrca
            ret nc
            ld a,b
            sub 30
            ld (endno),a
            cp 2
            jr nz,.do
            ld a,(spared)           ; three of the five old ones at least
            and $1F
            ld b,0
.cnt:       or a
            jr z,.cnted
            rrca
            jr nc,.cnt0
            inc b
.cnt0:      and $7F
            jr .cnt
.cnted:     ld a,b
            cp 3
            jr nc,.do
            call redraw
            ld hl,m_few
            jp message
.do:        ld a,5
            ld (goto),a
            ret
; Item B: -> HL = its entry, C = its bit, NZ if we have it already
taken:      ld a,b
            ld (itemn),a
            call bitof
            ld c,a
            ld a,b
            add a,a
            add a,a
            add a,a
            sub b                   ; x 7
            ld e,a
            ld d,0
            ld hl,(rg_items)
            add hl,de
            push hl
            ld a,(region)
            ld e,a
            ld hl,items_got
            add hl,de
            ld a,(hl)
            pop hl
            and c
            ret

; ---------------------------------------------------------------- places that do something
places:     ld a,(blink)
            and 3
            ld hl,rg_ncrad
            cp (hl)
            jp nc,.nocr
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,(rg_crad)
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (bx),de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (cry),hl
            ld de,-7
            add hl,de
            ld (by),hl
            ld bc,9*256+8
            call hnear
            jr nc,.nocr
            ld a,(hmode)
            or a
            jr nz,.nocr
            call racing             ; (no rest now)
            jr z,.nocr
            ld hl,(bx)              ; a cradle: we wake here from now on
            ld de,(restx)
            or a
            sbc hl,de
            jr nz,.new
            ld a,(region)
            ld hl,restr
            cp (hl)
            jr nz,.new
            ld a,(hlife)
            ld hl,lifemax
            cp (hl)
            jr z,.nocr
.new:       ld hl,(bx)
            ld (restx),hl
            ld hl,(cry)
            ld (resty),hl
            ld a,(region)
            ld (restr),a
            ld e,a                  ; and can travel here
            ld d,0
            ld hl,rested
            add hl,de
            ld a,(blink)
            and 3
            call bitof
            or (hl)
            ld (hl),a
            ld a,(lifemax)
            ld (hlife),a
            ld a,J_CRADLE
            ld c,F_CRADLE
            call jingle
            call panel_make
            ld hl,pan_rest
            ld de,panwant+18
            ld bc,14
            ldir
            ld a,60
            ld (noticet),a
            ld a,6                  ; and write it down
            ld (goto),a
            ret
.nocr:      ; ---- spikes
            ld hl,(hx)
            ld de,(hy)
            dec de
            call cellat
            cp 5
            jr nz,.nosp
            ld hl,(hx)
            ld (bx),hl
            call hurt
.nosp:      ; ---- the hearth: shots warm it; and with the damper they put it out
            ld hl,(rg_hx)
            ld a,h
            or l
            jr z,.nohe
            ld (bx),hl
            ld hl,(rg_hy)
            ld de,-14
            add hl,de
            ld (by),hl
            ld a,(warm)
            or a
            jr z,.he
            ld a,(got+P_DAMPER)
            or a
            jr z,.nohe
            call racing
            jr z,.nohe
.he:        ld ix,shots
            ld b,4
.s:         push bc
            ld a,(ix+0)
            cp 4
            jr c,.n
            ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld bc,14*256+15
            call bnear
            jr nc,.n
            ld (ix+0),0
            call .ember
.n:         ld de,SSIZE
            add ix,de
            pop bc
            djnz .s
            ld a,(arct)             ; the arc does it as well
            cp ARCT
            jr c,.nohe
            ld a,(blink)
            and 3
            jr nz,.nohe
            ld bc,34*256+30
            call hnear
            call c,.ember
.nohe:      ; ---- a guardian's hall
            ld a,(rg_boss)
            cp 8
            jr nc,.nob
            call bitof
            ld hl,beaten
            and (hl)
            jr nz,.nob
            ld ix,rg_bx0
            call inbox
            jr nc,.nob
            ld a,3
            ld (goto),a
            ret
.nob:       ; ---- the doors
            ld ix,(rg_doors)
.d:         ld a,(ix+1)
            inc a
            ret z
            call inbox
            jr c,.door
            ld de,13
            add ix,de
            jr .d
.door:      call racing
            ret z
            ld a,(ix+8)
            ld (tor),a
            ld l,(ix+9)
            ld h,(ix+10)
            ld (tox),hl
            ld l,(ix+11)
            ld h,(ix+12)
            ld (toy),hl
            ld a,4
            ld (goto),a
            ret
.ember:     ld a,F_CRACKLE
            call sfx
            ld hl,ember
            inc (hl)
            ld a,(hl)
            cp LIGHTS
            ret c
            ld a,1
            ld (goto),a
            ret
; Are we in the box at IX: dw x0, x1, y0, y1?  C = yes
inbox:      ld hl,(hx)
            ld e,(ix+0)
            ld d,(ix+1)
            or a
            sbc hl,de
            ccf
            ret nc
            ld hl,(hx)
            ld e,(ix+2)
            ld d,(ix+3)
            or a
            sbc hl,de
            ret nc
            ld hl,(hy)
            ld e,(ix+4)
            ld d,(ix+5)
            scf                     ; (feet on y0 are above it)
            sbc hl,de
            ccf
            ret nc
            ld hl,(hy)
            ld e,(ix+6)
            ld d,(ix+7)
            or a
            sbc hl,de
            ret

; ================================================================ where we look
; (camby) is where the view is up and down; (camy) shakes
; Is there a ring we aim at, or fly to?  C = yes: C = how far the view leads, B how fast it gets there; (cry_) = the ring's row
camring:    xor a
            ld (camr),a
            ld hl,(ringx)
            ld de,(ringy)
            ld a,(hmode)
            cp 4
            jr z,.this
            ld a,(sel)
            or a
            ret z
            call aiming
            jr nz,.no
            ld hl,(selx)
            ld de,(sely)
.this:      ld (camry),de
            ld de,(hx)
            or a
            sbc hl,de               ; (-96 to 96)
            ld a,l
            sra a
            and $FE
            ld c,a
            ld b,4
            ld a,1
            ld (camr),a
            scf
            ret
.no:        or a
            ret
; HL = where the view would be: higher, so that the ring is in it, as long as we are too
camup:      ld a,(camr)
            or a
            ret z
            push hl
            ld hl,(hy)
            ld de,-53
            add hl,de
            ex de,hl
            ld hl,(camry)
            ld bc,-11
            add hl,bc
            push hl                 ; the lower of the two
            or a
            sbc hl,de
            pop hl
            jp p,.a
            ex de,hl
.a:         pop de                  ; but never lower than it was
            push hl
            or a
            sbc hl,de
            pop hl
            ret m
            ex de,hl
            ret
cam_home:   ld hl,(hx)              ; at once
            ld de,-64
            add hl,de
            call clampx
            ld (camx),hl
            ld hl,(hy)
            ld de,-38
            add hl,de
            call clampy
            ld (camby),hl
            ld (camy),hl
            xor a
            ld (lead),a
            ld (camdx),a
            ld (camdy),a
            ret
clampx:     bit 7,h
            jr z,.a
            ld hl,0
.a:         ld de,WDOTS-128
            call atmost
            res 0,l
            ret
clampy:     bit 7,h
            jr z,.a
            ld hl,0
.a:         ld de,WROWS-VROWS
            jp atmost
camera:     call camring            ; at a ring we aim at, or
            jr c,.r
            ld a,(hface)            ; more of what lies ahead
            or a
            ld bc,2*256+14
            jr z,.r
            ld c,-14
.r:         ld a,(lead)             ; B at a time towards C
            sub c
            jr z,.led
            jp m,.more
            cp b
            jr c,.setc
            ld a,(lead)
            sub b
            jr .setl
.more:      neg
            cp b
            jr c,.setc
            ld a,(lead)
            add a,b
            jr .setl
.setc:      ld a,c
.setl:      ld (lead),a
.led:       ld a,(lead)
            call sext
            ld hl,(hx)
            add hl,de
            ld de,-64
            add hl,de
            call clampx
            ld de,(camx)
            ld c,0
            ld a,8
            call tour_by.axis
            res 0,e
            ld (camx),de
            ld (camdx),a
            ; ---- up and down: in a jump it stays where it is, unless we would leave it
            ld a,(hmode)
            dec a
            jr nz,.ground
            ld a,(hvy+1)
            cp 5
            jr z,.dive
            cp 6
            jr z,.dive
            ld hl,(hy)
            ld de,(camby)
            or a
            sbc hl,de
            ld a,h
            or a
            jr nz,.follow
            ld a,l
            cp 47
            jr nc,.low
            cp 19
            jr nc,.stay
            ld hl,(hy)
            ld de,-19
            jr .to
.low:       ld hl,(hy)
            ld de,-46
            jr .to
.dive:      ld hl,(hy)              ; falling fast: look down
            ld de,-20
            jr .to
.stay:      ld hl,(camby)
            xor a
            ld (camdy),a
            jr .shake
.follow:
.ground:    ld hl,(hy)
            ld de,-38
            add hl,de
            call camup
            call clampy
            push hl                 ; a quarter of the way, seven rows at most
            ld de,(camby)
            or a
            sbc hl,de
            jr nc,.p
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
.p:         ld a,h
            or a
            ld a,l
            pop hl
            jr nz,.max
            srl a
            srl a
            inc a
            cp 7
            jr c,.by
.max:       ld a,7
            jr .by
.to:        add hl,de
            call clampy
            ld a,7
.by:        ld de,(camby)
            ld c,0
            call tour_by.axis
            ld (camby),de
            ld (camdy),a
            ex de,hl
.shake:     ld a,(shake)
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

; ================================================================ drawing
people:     ld a,(rg_boss)          ; ---- Eleven, waiting at the end of the hull
            cp 5
            jr nz,.noel
            ld a,(beaten)
            and 32
            jr nz,.noel
            ld hl,(camx)            ; (only if in view: turning round takes time)
            ld de,140-ELEVENX
            add hl,de
            jr nc,.noel
            ld bc,ELEVENX
            ld de,ELEVENY
            ld hl,A_HERO
            call drawm
.noel:      ; ---- the hearth's fire
            ld bc,(rg_hx)
            ld a,b
            or c
            jr z,.nohearth
            ld a,(warm)
            or a
            jr z,.nofire
            ld a,(ember)            ; (put out by and by)
            ld c,a
            ld a,(blink)
            and 7
            cp c
            jr c,.nohearth
            ld a,(blink)
            rrca
            and 2
            ld hl,A_FIRE
            jr .firein
.nofire:    ld a,(ember)            ; or how far it has caught
            or a
            jr z,.nohearth
            ld hl,A_FIRE
            ld c,a
            ld a,(blink)
            and 7
            cp c
            jr nc,.nohearth
            ld a,4
.firein:    add a,l
            ld l,a
            jr nc,.f1
            inc h
.f1:        push hl
            ld hl,(rg_hy)
            ld de,-22
            add hl,de
            ex de,hl
            ld bc,(rg_hx)
            pop hl
            call draw
.nohearth:  ; ---- what lies about
            xor a
.it:        push af
            ld hl,rg_nitems
            cp (hl)
            jr nc,.itn
            ld b,a
            add a,a                 ; most are far away: a quick look first
            add a,a
            add a,a
            sub b
            ld e,a
            ld d,0
            ld hl,(rg_items)
            add hl,de
            inc hl
            inc hl
            ld a,(camx+1)
            sub (hl)
            inc a
            cp 3
            jr nc,.itn
            call taken
            jr nz,.itn
            ld a,(hl)
            cp 30
            jr nc,.itn
            ld (itkind),a
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            dec de
            dec de
            ld a,(blink)
            and 8
            jr z,.itd
            dec de
.itd:       ld a,(itkind)
            ld hl,A_GIFT
            cp 20
            jr c,.itw
            ld hl,A_CELL
            jr z,.itw
            ld hl,A_LOG
.itw:       call draw
.itn:       pop af
            inc a
            cp 8
            jr c,.it
            ; ---- everybody whom things found near the view
            call inview_at
            ld hl,nearl
.l:         ld de,(nearp)
            or a
            sbc hl,de
            jr z,.shots
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            push de
            pop ix
            ld a,(ix+0)
            or a
            jr z,.n
            call inview
            call c,.one
.n:         pop hl
            jr .l
.shots:     call lines_of
            call draw_shots
            jr .sp
draw_shots:
            ld ix,shots
            ld b,4
.s:         push bc
            ld a,(ix+0)
            or a
            jr z,.sn
            push ix
            ld c,(ix+1)
            ld b,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            ld hl,A_SHOTV
            ld a,(ix+5)
            or a
            jr z,.sv
            ld hl,A_SHOTD
            ld a,(ix+6)
            or a
            jr nz,.sv
            ld hl,A_SHOT
.sv:        ld a,(ix+0)
            cp 4
            jr nc,.sd
            ld hl,A_SPLAT
.sd:        call draw
            pop ix
.sn:        ld de,SSIZE
            add ix,de
            pop bc
            djnz .s
            ret
            ; ---- the spark
people.sp:  ld a,(sparkt)
            or a
            jr z,.nospark
            ld bc,(sparkx)
            ld de,(sparky)
            ld hl,A_BOOM
            cp 5
            jr c,.big
            inc hl
            inc hl
            cp 9
            jr c,.big
            dec de
            ld hl,A_SPARK
            bit 1,a
            jr z,.spd
            inc hl
            inc hl
            jr .spd
.big:       inc de
            inc de
            inc de
            inc de
.spd:       call draw
.nospark:   ld a,(absent)
            or a
            ret nz
            call draw_hero
            jp hints
people.one: ld a,(ix+8)
            and 1
            ret nz
            ld c,(ix+1)
            ld b,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            dec de
            bit 7,(ix+9)
            call nz,stars
            ld a,(ix+0)
            dec a
            jr z,.crawl
            dec a
            jr z,.flit
            dec a
            jr z,.ice
            dec a
            jr z,.puff
            cp 2
            jr nc,.em
            dec a
            jr z,.spat
            ld a,(ix+5)             ; an ember: blinks before it goes out
            cp 150
            jr c,.em
            and 2
            ret z
.em:        ld hl,A_EMBER
            jp draw
.spat:      ld a,(ix+9)             ; (about to spit)
            bit 7,a
            jr z,.sp
            xor a
.sp:
            and 2
            ld hl,A_SPIT
            jr .idx
.crawl:     ld a,(ix+5)
            rrca
            rrca
            and 1
            ld l,a
            ld a,(ix+7)
            add a,a
            or l
            add a,a
            ld hl,A_CRAWL
            jr .idx
.flit:      ld a,(ix+5)
            rrca
            rrca
            and 2
            ld hl,A_FLIT
            jr .idx
.ice:       ld a,(ix+9)             ; it trembles first
            dec a
            cp 8
            jr nc,.icd
            and 2
            jr z,.icd
            inc bc
            inc bc
.icd:       ld hl,A_ICICLE
            jp draw
.puff:      ld a,(ix+5)
            rrca
            and 2
            ld hl,A_PUFF
.idx:       add a,l
            ld l,a
            jr nc,.go
            inc h
.go:        jp draw

; Two stars go round the head of whoever is dazed; and it trembles before it comes round.  Keeps DE; BC may move by a dot
stars:      ld a,(ix+0)
            cp 7
            ret z
            push ix                 ; (draw spoils it)
            push bc
            push de
            ld hl,-11
            add hl,de
            ex de,hl
            ld a,(ix+9)
            rrca
            and 3
            ld hl,.ways
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            push af
            push bc
            push de
            call .one
            pop de
            pop bc
            pop af
            ld hl,(camdx)           ; (one will do while the view moves: the tune needs the time)
            inc l
            dec l
            jr nz,.last
            inc h
            dec h
            jr nz,.last
            neg
            inc de
            call .one
.last:      pop de
            pop bc
            pop ix
            ld a,(ix+9)
            cp $80+14
            ret nc
            and 2
            ret z
            inc bc
            inc bc
            ret
.one:       ld l,a
            add a,a
            sbc a,a
            ld h,a
            add hl,bc
            ld b,h
            ld c,l
            jp lines_of.dot
.ways:      db -8,-4,8,4

draw_hero:  ld hl,(hmode)           ; has anything been pressed, or happened?
            ld a,(held)
            or l
            ld hl,hinv
            or (hl)
            ld hl,hvx
            or (hl)
            ld hl,hcurl
            or (hl)
            ld hl,hidle
            jr z,.calm
            ld (hl),0
.calm:      ld a,(blink)
            and 3
            jr nz,.same
            inc (hl)                ; no: some six times a second (and for ever: 192 to 255)
            jr nz,.same
            ld (hl),192
.same:      ld hl,hsquat
            call count
            ld a,(hinv)
            cp 20                   ; (30 when we are hurt: thrown back at first, then it flickers)
            jr nc,.hit
            and 2
            ret nz
.hit:       ld a,(hcurl)
            or a
            jr z,.up
            ld a,(hx)
            rrca
            rrca
            and 3
            add a,10
            jp .f
.up:        ld a,(hmode)
            cp 4
            ld a,4
            jp z,.f
            ld a,(hmode)
            cp 2
            jr c,.nc
            ld a,(hy)
            rrca
            rrca
            and 1
            ld l,a
            ld a,8
            add a,l
            jp .f                   ; (the vine has no left and right, only two frames)
.nc:        ld a,(hinv)
            cp 20
            ld hl,A_IDLE+14
            jp nc,drawn
            call aim
            ld c,a
            ld a,(held)             ; (whoever fires stands up to it)
            and 16
            or c
            jr nz,.busy
            ld a,(hmode)
            or a
            jr nz,.wet
            ld a,(hsquat)           ; down from high up: a moment in the knees, a shorter one at a run
            ld b,a
            ld a,(hvx)
            or a
            ld a,b
            jr z,.sq
            sub 4
            jr c,.busy
.sq:        or a
            ld hl,A_IDLE+16
            jp nz,drawn
            jr .busy
.wet:       ld a,(hwet)             ; swimming
            or a
            jr z,.busy
            ld a,(held)
            and 12
            jr z,.busy
            ld a,(blink)
            rrca
            and 2
            add a,LOW(A_IDLE+22)
            ld l,a
            ld h,HIGH(A_IDLE+22)
            ld de,-3
            jp drawn.up
.busy:
            ld a,(hmode)
            or a
            jr nz,.air
            ld a,(hvx)
            or a
            jr z,.still
            ld a,(held)             ; sliding on ice we do not run
            and 12
            jr z,.still
            ld a,(hwalk)
            rrca
            and 3
            cp 3
            jr nz,.r3
            ld a,1
.r3:        inc a
            jr .f
.still:     ld a,c
            cp 1
            ld a,6
            jr z,.f
            ld a,c
            cp 2
            ld a,5
            jr z,.f
            ld a,(hidle)
            cp 10
            jr nc,idle
            xor a
            jr .f
.air:       ld a,c
            cp 2
            ld a,5
            jr z,.f
            ld a,c
            cp 4
            ld a,7
            jr z,.f
            ld a,4
.f:         add a,a                 ; frames 0 to 7 look to the right; 8 and 9 the vine, 10 to 13 the curl
            ld e,a
            ld d,0
            ld hl,A_HERO
            add hl,de
            cp 16
            jp c,drawn
            ld bc,(hx)
            ld de,(hy)
            dec de
            jp draw
; Nobody presses anything: 12 breathes, looks back now and then, has a stretch, sits down, and dozes off.  A = (hidle)
idle:       ld c,a
            ld a,(warm)             ; ---- by a burning hearth: warms the hands
            or a
            jr z,.nohe
            ld hl,(rg_hx)
            ld a,h
            or l
            jr z,.nohe
            ld de,(hx)
            or a
            sbc hl,de
            ld a,h                  ; (A = 0 to the right of us, 255 to the left)
            ld de,40
            add hl,de
            ld de,81
            or a
            sbc hl,de
            jr nc,.nohe
            ld b,a
            ld hl,(rg_hy)
            ld de,(hy)
            or a
            sbc hl,de
            ld de,8
            add hl,de
            ld de,17
            or a
            sbc hl,de
            jr nc,.nohe
            ld hl,A_IDLE+18
            bit 2,c
            jr z,.ha
            ld hl,A_IDLE+20
.ha:        ld a,b
            ld de,0
            jp drawn.way
.nohe:      ld hl,A_IDLE+6
            ld a,c
            cp 112
            jr nc,.pose             ; sits
            ld hl,A_IDLE+4
            cp 88
            jr c,.stand
            cp 100
            jr c,.pose              ; stretches
.stand:     ld hl,A_HERO
            bit 3,c
            jr z,.pose
            ld hl,A_IDLE
.pose:      push bc
            call drawn
            pop bc
            ld a,c                  ; ---- over it: the head turned, or the visor gone dark
            cp 176
            ld hl,A_IDLE+8
            ld de,-6
            jr nc,.over
            cp 88
            jr nc,.breath
            and 32+16
            cp 32
            jr nz,.breath
            ld hl,A_IDLE+2
            ld de,-9
            bit 3,c
            jr z,.over
            inc de
.over:      push bc
            call drawn.up
            pop bc
.breath:    ld a,(warm)             ; ---- and the breath, where it is cold
            or a
            ret nz
            bit 3,c
            ret z
            ld a,c
            and 7
            sub 6
            ret nc                  ; (A = -6 to -1)
            ld hl,A_IDLE+10
            add a,3
            jr nc,.one
            ld hl,A_IDLE+12
.one:       ld de,-10
            ld a,c
            cp 112
            jr c,.h
            ld de,-6
.h:         ld a,(hface)
            or a
            ld bc,9
            jr z,.r
            ld bc,-9
.r:         push hl
            ld hl,(hy)
            add hl,de
            ex de,hl
            ld hl,(hx)
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            jp draw
; 12 as (HL), where we are; .up: DE higher or lower; .way: to the left if A
drawn:      ld de,0
.up:        ld a,(hface)
.way:       push hl
            ld hl,(hy)
            add hl,de
            dec hl
            ex de,hl
            pop hl
            ld bc,(hx)
            or a
            jp z,draw
; The drawing (HL) turned round, its feet at BC, DE.  Its width is four times so many dots, and four clear ones after them: so back to front it lies right two dots on, and four to the right as it is
; Done once: four such copies are kept (A_BUF: two in a page, 120 bytes each: the drawing, then which one it is), so the steps of a run are all there
drawm:      push de
            ld a,(camx)             ; which of the four: by where it lies to two dots (as the view catches up with us that changes each time) ...
            ld e,a
            ld a,c
            sub e
            sub 6
            and 2
            push af
            ld de,A_BUF
            jr z,.even
            ld e,LOW(A_BUF)+120
.even:      bit 1,l                 ; ... and by its place in the table
            jr z,.page
            inc d
.page:      pop af
            push de
            push af
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            pop af
            jr nz,.two
            dec bc
            dec bc
            dec bc
            dec bc
.two:       pop ix
            push bc
            ld c,a                  ; what it is: where it lies, and one more if it is the one two dots on
            ld b,0
            add hl,bc
            ld a,(ix+117)
            cp l
            jr nz,.new
            ld a,(ix+118)
            cp h
            jr z,.have
.new:       ld (ix+117),l
            ld (ix+118),h
            or a
            sbc hl,bc
            ld b,(hl)
            inc hl
            ld a,(hl)
            inc hl
            inc hl
            ld (ix+0),b
            ld (ix+1),a
            ex af,af'
            ld a,c                  ; (0: as it is)
            ld c,(hl)
            inc hl
            push bc                 ; (B = cells)
            ld b,(hl)
            inc hl
            or a
            jr z,.one
            add hl,bc               ; the drawing two dots on
.one:       pop af                  ; A = cells
            call mirror
.have:      pop bc
            pop de
            jr draw_ix
; Drawing (HL) with its feet at BC, DE in the land
draw:       ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            push hl
            pop ix
draw_ix:    ld a,6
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

; ---------------------------------------------------------------- words at the top, where they are needed: db x0, y0, x1, y1 in cells, with which power only, without which (255 any), while which wall stands; dw the words
hints:      ld a,(camr)             ; (not over a ring that we look up at)
            or a
            ret nz
            ld a,(blink)            ; looked for now and then, shown always
            and 3
            jr z,.look
            ld hl,(hintcur)
            ld a,h
            or a
            ret z
            push hl
            pop ix
            jp .this
.look:      ld (hintcur+1),a
            ld hl,(hx)
            srl h
            rr l
            srl h
            rr l
            ld c,l
            ld hl,(hy)
            dec hl
            srl h
            rr l
            srl h
            rr l
            ld b,l
            ld ix,(rg_hints)
.l:         ld a,(ix+0)
            cp 255
            ret z
            ld a,c
            cp (ix+0)
            jr c,.n
            cp (ix+2)
            jr nc,.n
            ld a,b
            cp (ix+1)
            jr c,.n
            cp (ix+3)
            jr nc,.n
            ld a,(ix+4)
            cp 255
            jr z,.any
            call has
            jr z,.n
.any:       ld a,(ix+5)
            cp 255
            jr z,.any2
            call has
            jr nz,.n
.any2:      ld a,(broken)
            and (ix+6)
            jr z,.this
.n:         ld de,9
            add ix,de
            jr .l
has:        ld hl,got               ; power A?  NZ = we have it
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            or a
            ret
hints.this: ld (hintcur),ix
            ld a,8
            call tickpoll
            push ix                 ; the same words as last time?  they are kept ready
            pop hl
            ld de,(hintwas)
            or a
            sbc hl,de
            jr z,.kept
            ld (hintwas),ix
            ld hl,BUF               ; on a dark band: the letters alone would drown
            ld de,BUF+1
            ld bc,7*32-1
            ld (hl),$AA
            ldir
            ld a,20
            call tickpoll
            ld l,(ix+7)
            ld h,(ix+8)
            ld e,(hl)               ; how far from the left
            inc hl
            ld d,HIGH(BUF)
            call print
            ld hl,BUF
            ld de,hintbuf
            jr .cp
.kept:      ld hl,hintbuf
            ld de,BUF
.cp:        ld bc,7*32
            ldir
            ld a,20
            jp tickpoll

; Words at HL on a board at the bottom, until fire
message:    push hl
            ld hl,BUF+35*32
            ld de,BUF+35*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld hl,BUF+36*32
            ld de,BUF+36*32+1
            ld bc,20*32-1
            ld (hl),$AA
            ldir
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
            and $30
            jr nz,hold
            djnz .l
.w:         call controls
            call present
            ld a,(pressed)
            and $30
            jr z,.w
            ld a,$FF
            ld (held),a
            xor a
            ld (pressed),a
            ld (jbuf),a
            ld (hvx),a
            ld a,8
            ld (hcool),a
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

panel_text: ld de,panwant
            ld bc,32
            ldir
            ret
panel_make: ld hl,panwant
            ld b,32
.sp:        ld (hl),G_SP
            inc hl
            djnz .sp
            ld hl,rg_name
            ld de,panwant+18
            ld bc,14
            ldir
            ld a,(hlife)
            ld c,a
            ld a,(lifemax)
            ld b,a
            ld hl,panwant+1
.h:         ld a,c
            or a
            ld a,G_COLD
            jr z,.p
            dec c
            ld a,G_HOT
.p:         ld (hl),a
            inc hl
            djnz .h
            ret
; A as two digits at HL
two:        ld (hl),0
.t:         cp 10
            jr c,.u
            sub 10
            inc (hl)
            jr .t
.u:         inc hl
            ld (hl),a
            ret

seed:       dw $ACE1
blink:      db 0
tourn:      db 0
tourx:      dw 0
toury:      dw 0
tdx:        db 0
tdy:        db 0
shake:      db 0
under:      db 0                    ; what we stand on
goto:       db 0                    ; 1 the thaw, 2 we fell, 3 she wakes
ittext:     dw 0
itkind:     db 0
wkind:      db 0
wbit:       db 0
ringx:      dw 0                    ; the ring that a line pulls us to
ringy:      dw 0
zx:         dw 0                    ; from where
zy:         dw 0
rdx_:       db 0
rtx:        dw 0
rty:        dw 0
rfx:        dw 0
rfy:        dw 0
rhow:       db 0
rbest:      db 0
rside:      db 0
plotc:      db 0
camr:       db 0
camry:      dw 0
tor:        db 0                    ; through a door: to which region, where
tox:        dw 0
toy:        dw 0
endno:      db 0
hintwas:    dw 0
hintcur:    dw 0
nearp:      dw nearl
arca:       db 0
            ; ---- cleared for each game
vars:
sv0:                                ; ---- written down: up to sv1
lifemax:    db 0
restx:      dw 0                    ; where we wake if we fall
resty:      dw 0
restr:      db 0
got:        ds 10                   ; the powers
items_got:  ds 8                    ; a bit for each thing taken, by region
opened:     ds 8                    ; a bit for each wall
warms:      db 0                    ; a bit for each region
beaten:     db 0                    ; ... each guardian, one way or the other
spared:     db 0
logs:       db 0
cells:      db 0
ticks:      db 0
secs:       db 0
mins:       dw 0
visited:    ds 48                   ; region x 6 + row: a bit for each 128 x 64 dots
rested:     ds 8                    ; (from 1.7 on; 0 in older books) a bit for each cradle
shown_g:    db 0                    ; a bit for each region whose guardian we have been shown
sv1:
met:        db 0                    ; has been told how to deal with guardians
ember:      db 0                    ; how warm the hearth is, or how cold
hx:         dw 0
hy:         dw 0
hyf:        db 0
hvx:        db 0
hvy:        dw 0
hmode:      db 0
hface:      db 0                    ; 0 right, 1 left
hside:      db 0                    ; the same for the ice we hang on
hcurl:      db 0
hwalk:      db 0
hwet:       db 0
hflow:      db 0                    ; 1 the water runs right, 2 left
hlife:      db 0
hsquat:     db 0                    ; in the knees, after a fall
hidle:      db 0                    ; how long nobody has pressed anything
hinv:       db 0
hknock:     db 0
hdrop:      db 0
hcoy:       db 0
jbuf:       db 0
hcool:      db 0
hwind:      db 0                    ; the second jump is spent
hrun:       db 0                    ; pictures at a run
hdash:      db 0
hbnc:       db 0                    ; pictures since we bounced off somebody, counted down: until then nobody hurts us by a touch
hmant:      db 0
zt:         db 0                    ; pictures since we threw the line
sel:        db 0                    ; a ring is chosen: 1 the best one, 2 by hand
selx:       dw 0
sely:       dw 0
arct:       db 0                    ; pictures that fire has been held, standing still
zone:       db 0                    ; 1 dark, 2 deep cold or great heat
drain:      db 0
raceleft:   db 0
racet:      db 0
bx:         dw 0
by:         dw 0
cry:        dw 0
sidebit:    db 0
itemn:      db 0
itbit:      db 0
noticet:    db 0
absent:     db 0
sparkt:     db 0
sparkx:     dw 0
sparky:     dw 0
lead:       db 0
camby:      dw 0
camsx:      dw 0
camsy:      dw 0
shots:      ds 4*SSIZE
varsend:
