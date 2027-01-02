; =====================================================================
;  UPSHOT: three pinball tables.   VZ300/VZ200 + BennVenn SD loader with 128K
;  Each table was ray traced from every place the close camera may stand, for the ways its flippers can be.  Each turn we ask the card
;  for the picture that belongs to where the ball is, put in what comes and goes (bars, lamps: the picture brings its own list, see
;  tools/Rast.cs), draw the ball and show it: 25 a second.
;  kit.asm, card.asm, load.asm are PLUMMET's.  build.py makes the lists, tools/table.py is the tables themselves.
;  A table's rules are code of its own (mine.asm, mars.asm, bliz.asm), loaded with its lists: see the header below.
;  Places: words, 256 = one unit (the ball's radius is .6), y is 2 more than in table.py.  Speeds: 65536ths of a unit a step of 1/100 s.
;  The second upper RAM bank holds the distance map; only probe1 and load_sdf ever switch to it.
; =====================================================================
            include "../build/const.inc"
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
VARS        equ $7B88
r_lba       equ VARS+52
r_odd       equ VARS+57
r_last      equ VARS+58             ; (as in boot.asm, which has just used it)
STACK       equ $7FF0
RTAB        equ $D400               ; the waves of a game (sound.asm), or the player's tables
FX          equ $CC00               ; fx.asm: what is seen of what is heard: to begin, each picture, each sound, the demonstration's player, the place's sound
fxp         equ $E7E0
fxwind      equ $E7E2
PLAYER      equ $C000               ; reel.asm
FRONT       equ $A000               ; front.asm, where a table is otherwise
BOOK        equ $9720               ; the scores: three tables x five x (six digits, three letters), then the output and the last name
outp        equ BOOK+135            ; 0 the speaker, 1 the cassette socket, 2 both
lastname    equ BOOK+136
BOOKLEN     equ 139
GENBLIT     equ $8000
GENREAD     equ $9000
BUF         equ $9800               ; one picture, 2K
CAMR        equ BUF+1792            ; its camera: see build.py
DATA        equ $A000               ; 18K: what every table needs, then the one being played
PIXBALL       equ $F000               ; the ball's pictures
BIG         equ 4                   ; the closest of the ball's sizes
SIZEN       equ 5
ROWS        equ 56
MAPB        equ $B800               ; in the second bank: the distance map
PART        equ $7C00               ; half a K on its way there
ONOFF       equ $7D00               ; what comes and goes: 0 away, 1 there, 2 blinking

; ---- the table's header (build.py)
T_NAME      equ TORG
T_OBJS      equ TORG+2              ; what is round; bars; ramps' mouths; flippers; cups; magnets
T_BARS      equ TORG+4
T_RAMPS     equ TORG+6
T_FLIPS     equ TORG+8
T_CUPS      equ TORG+10
T_MAGS      equ TORG+12
T_CROWS     equ TORG+14             ; each row of places: its first picture, which flippers vary
T_GRAV      equ TORG+16
T_CAMY1     equ TORG+18
T_RY        equ TORG+20             ; three heights where the camera can close in to
T_FLYU      equ TORG+26             ; the films
T_FALLU     equ TORG+28
T_DOORU     equ TORG+30
T_BASE      equ TORG+32             ; its first picture in the file (24 bits)
T_LATCH     equ TORG+36
T_DIV       equ TORG+37             ; where the plunger's lane ends
T_KICK      equ TORG+38             ; the kickbacks' numbers: this and the next
T_NEW       equ TORG+40             ; its rules: a new table;  every picture;  bar A is hit;  ramp A is ridden;  the ball leaves cup A;
T_TICK      equ TORG+43             ; something round of kind 5 is hit;  magnet A lets go;  HL = what to do now
T_BAR       equ TORG+46
T_RAMP      equ TORG+49
T_CUP       equ TORG+52
T_OBJ       equ TORG+55
T_MAG       equ TORG+58
T_GOAL      equ TORG+61

T_SFXS      equ TORG+64             ; its sounds: each kind's list;  the place's in peace, and in a rush
T_PLACE     equ TORG+66
T_RUSH      equ TORG+68
T_GAUGE     equ TORG+75             ; the plunger's pictures
T_SHADE     equ TORG+70             ; the colour of a shadow, four times, and the bare floor's
T_FLOOR     equ TORG+71
T_BUMP      equ TORG+72             ; the table is pushed (bump.asm)

            org $4000
            dw IDENT
r_sdhc:     db 0
joyok:      db 0
            di
            im 1
            ld sp,STACK
            ld hl,RTAB                  ; (nothing to hear yet)
            ld de,RTAB+1
            ld bc,$FFF
            ld (hl),8
            ldir
            call hush
            call gen_blit
            ld a,2                  ; the fastest read loop that works
            ld (rmode),a
            call gen_read
            call check_pattern
            jp nz,dead
            xor a
.try:       ld (rmode),a
            call gen_read
            ld b,12
.again:     push bc
            call check_pattern
            pop bc
            jr nz,.bad
            djnz .again
            jr .found
.bad:       ld a,(rmode)
            inc a
            cp 2
            jr c,.try
            ld (rmode),a
            call gen_read
.found:     xor a                       ; the player stays where it is
            ld hl,PLAYU
            ld de,PLAYER
            ld b,2
            call r_load
            jp c,dead

; ================================================================ the title, the show, the scores (front.asm), then a demonstration or a game
attract:    ld sp,STACK                 ; (fmode): 0 from the start, 1 the scores, 2 a name for the scores first, 3 the scores of the table just played
            xor a
            ld (sndon),a
            call hush
            call joytest
            ld a,$FF                    ; it lies where a table does
            ld (loaded),a
            xor a
            ld hl,FRONTU
            ld de,FRONT
            ld b,FRONTN
            call r_load
            jp c,dead
            jp FRONT

; ================================================================ a game
game:       ld sp,STACK
            xor a
            ld (sndon),a
            ld (jackp),a
            call hush
            call joytest
            ld hl,0
            ld (demot),hl
            ld hl,digits
            ld de,digits+1
            ld bc,8
            ld (hl),0
            ldir
            ld a,3
            ld (balls),a
            ld a,1
            ld (mult),a
            xor a
            ld (filmn),a
            ld (frz),a
            ld (flash),a
            ld (msgt),a
            ld a,(want)
            ld hl,loaded
            cp (hl)
            call nz,load_table
            call waves
            jp c,dead
            call waitfs
            ld hl,$FFFF                 ; (the score is not there yet)
            ld (digshown),hl
            ld (digshown+3),hl
            ld hl,s_panel
            ld de,VRAM+58*32
            call print
            ld a,1
            ld (fresh),a
            call newtable
            ld a,(T_LATCH)
            ld (cssnow),a
            ld hl,(T_NAME)
            ld a,100
            call say
            ld a,1
            ld (sndon),a
            call tour               ; the table shows itself
.go:        call plan
            call ask
frame:      call read_end
            jr nc,.good
            ld hl,errors
            inc (hl)
            call ask                ; a bad read: ask again
            jr frame
.good:      ld a,(T_LATCH)
            ld (BUF+2041),a
            call patches
            call draw_ball
            call words
            call colours
            call t2
            ld a,(jackp)
            or a
            call nz,jackreel
.upd:       call update
            jp c,game
            call plan
            call ask
            call snd                ; (as at `present`, and while it waits: what is seen of what is heard)
            call pollfs
            call z,FX+3
            call present2
            jp frame

ask:        ld a,(unith)
            ld hl,(unitn)
            jp read_begin

; table A: its lists and rules, distance map and ball
load_table: ld (hl),a
            ld b,a
            ld hl,TABU
            ld de,TABSTEP
            inc b
            jr .n
.a:         add hl,de
.n:         djnz .a
            push hl
            xor a
            ld de,DATA
            ld b,TABN
            call r_load
            jp c,dead
            pop hl
            ld de,TABN
            add hl,de
            push hl
            call load_sdf
            jp c,dead
            pop hl
            ld de,SDFN
            add hl,de
            xor a
            ld de,PIXBALL
            ld b,SPRN
            call r_load
            ret nc
            jp dead
next_table: ld a,(want)
            inc a
            cp TABLES
            jr c,.k
            xor a
.k:         ld (want),a
            ret

; the distance map goes to the second bank, by way of RAM that both can see
load_sdf:   ld de,MAPB
            ld b,SDFN
.u:         push bc
            push hl
            push de
            xor a
            ld de,BUF
            ld b,1
            call r_load
            pop de
            pop hl
            pop bc
            ret c
            push bc
            push hl
            ld hl,BUF
            ld b,4
.p:         push bc
            push de
            ld de,PART
            ld bc,512
            ldir
            pop de
            push hl
            ld a,7
            out ($37),a
            ld hl,PART
            ld bc,512
            ldir
            ld a,3
            out ($37),a
            pop hl
            pop bc
            djnz .p
            pop hl
            inc hl
            pop bc
            djnz .u
            or a
            ret

; everything shut, and the ball at the plunger
newtable:   ld hl,ONOFF
            ld de,ONOFF+1
            ld bc,31
            ld (hl),0
            ldir
            call T_NEW
            jp to_plunger

tour:       ld hl,(T_FLYU)
            ld bc,NFLY*256
; HL = first picture, B = how many, C = what then
film:       ld (filmu),hl
            ld a,b
            ld (filmn),a
            ld a,c
            ld (filmend),a
            xor a
            ld (filmcue),a
            ret

; which four colours: the other set in the storm, and for a moment when something great happens
colours:    ld hl,flash
            ld a,(hl)
            or a
            jr z,.no
            dec (hl)
            jr .on
.no:        ld a,(filmn)            ; (a film is in its own colours)
            or a
            ret nz
            ld a,(frz)
            or a
            ret z
            cp 20                   ; it is nearly over
            jr nc,.on
            and 4
            ret z
.on:        ld a,(T_LATCH)
            xor $10
            ld (BUF+2041),a
            ret

; ---------------------------------------------------------------- once a picture.  C = start a new game
update:     call t1
            ld hl,tick
            inc (hl)
            ld a,(nfields)
            cp 3
            jr c,.ontime
            ld hl,digits+8
            call add_one
.ontime:    call controls
            call numkey             ; 1 to 3: that table
            jr nc,.nokey
            xor a
            ld (demo),a
            scf
            ret
.nokey:     call update2
            ret c
            or a
            ret
update2:
            ld a,(real)             ; what a person has just pressed
            ld b,a
            ld a,(demo)
            or a
            jr z,.ours
            ld a,b
            and 7
            jr z,.auto
            xor a
            ld (demo),a
            scf
            ret
.auto:      ld hl,(demot)               ; 40 seconds of it, then the show again
            inc hl
            ld (demot),hl
            ld a,h
            cp 4
            jr c,.auto2
            xor a
            jp gone
.auto2:     call FX+9
            jr .cams
.ours:      call stick
            ret c
            ld a,(held)
            or a
            jr nz,.busy
            ld a,(state)
            or a
            jr z,.quiet
            cp 3
            jr nz,.busy
.quiet:     ld hl,(idle_)
            inc hl
            ld (idle_),hl
            ld a,h
            cp 2                    ; 20 seconds with nobody there: the show
            jr c,.cams
            xor a
            jp gone
.busy:      ld hl,0
            ld (idle_),hl
.cams:      ld a,(filmn)
            or a
            jp nz,filming
            ld hl,msgt
            call down1
            ld hl,saver
            call down1
            ld hl,nocatch
            call down1
            ld a,(tick)
            and 1
            jr nz,.slow
            ld hl,nudged            ; (what the table puts up with: bump.asm)
            call down1
            ld hl,frz
            call down1
            ld a,(tick)
            and 2
            jr nz,.slow
            ld hl,magt
            call down1
            ld hl,turnp             ; what moves on the table: every fourth picture
            inc (hl)
            ld a,(hl)
            sub 3
            jr nz,.slow
            ld (hl),a
.slow:      call t3
            call T_TICK
            call t1
            ld a,(state)
            or a
            jp z,plunge
            dec a
            jp z,play
            dec a
            jp z,ride
            dec a
            jp nz,holding
            ld hl,overt             ; the game is over
            inc (hl)
            jr nz,.o
            dec (hl)
.o:         ld a,(demo)
            or a
            jr z,.ours2
            ld a,(hl)
            cp 100
            ccf
            ret nc
            ld a,1
            jp gone
.ours2:     ld a,(hl)
            cp 25
            ccf
            ret nc
            push hl
            call high_one
            pop hl
            jr nc,.low
            ld a,(hl)                   ; good enough for the scores: a name for it
            cp 70
            jr nc,.name
            ld a,(pressed)
            and 7
            ret z
.name:      ld a,2
.show:      ld (fmode),a
            jp attract
.low:       ld a,(hl)
            cp 250                      ; any button: another one.  Nobody there: the scores
            ld a,3
            jr nc,.show
            ld a,(pressed)
            and 7
            ret z
            scf
            ret
gone:       ld (fmode),a            ; the show again
            call next_table
            jp attract
; C = more than the fifth of this table
high_one:   ld a,(want)
            ld hl,BOOK+36
            ld de,45
            inc a
            jr .n
.a:         add hl,de
.n:         dec a
            jr nz,.a
            ld de,digits                ; C = the score is more than the six digits at HL.  Keeps HL
higher:     push hl
            ld b,6
.l:         ld a,(de)
            cp (hl)
            jr nz,.e
            inc hl
            inc de
            djnz .l
            or a
            pop hl
            ret
.e:         ccf
            pop hl
            ret
down1:      ld a,(hl)
            or a
            ret z
            dec (hl)
            ret

filming:    ld a,(pressed)          ; the plunger skips it
            bit 2,a
            jr z,.on
            ld a,1
            ld (filmn),a
.on:        ld a,(filmn)            ; a sound in the middle of it?
            ld hl,filmcue
            cp (hl)
            inc hl
            ld a,(hl)
            call z,sfx
            ld hl,(filmu)
            inc hl
            ld (filmu),hl
            ld hl,filmn
            dec (hl)
            jr nz,.ret
            ld a,(demo)             ; while a table is being chosen: round and round, until the plunger is pulled
            ld hl,fresh
            cp (hl)
            jr nc,.end
            ld a,(held)
            and 4
            jr nz,.ret
            call tour
            jr .ret
.end:       ld a,4
            ld (flash),a
            ld a,(filmend)
            or a
            call nz,again_
.ret:       or a
            ret
again_:     ld hl,mult              ; it has all fallen: again, for more
            ld a,(hl)
            cp 9
            jr nc,.m
            inc (hl)
.m:         call newtable
            ld hl,s_again
            ld a,75
            jp say
play_reel   equ PLAYER
; the jackpot's own film, with its music, off the card
jackreel:   xor a
            ld (jackp),a
            ld (sndon),a
            ld (rlw),a
            ld a,(T_LATCH)
            and $10
            ld (cssnow),a
            call hush
            ld c,4                      ; the line below first, all of it, score and words: the film leaves it as it is.  Four times four turns, in the blanking
.f:         push bc
            call waitfs
            ld b,4
.p:         push bc
            call panel
            pop bc
            djnz .p
            pop bc
            dec c
            jr nz,.f
            ld hl,nohook
            ld (rhook),hl
            ld hl,JACKU
            ld de,JACKN
            ld a,(want)
            inc a
            jr .n
.a:         add hl,de
.n:         dec a
            jr nz,.a
            call play_reel              ; (A = 0: once)
            call waves
            jp c,dead
            ld a,1
            ld (sndon),a
            ld a,6
            ld (flash),a
            call again_
            jp controls
nohook:     or a
            ret

; C = another table is wanted.  Keys 1 to 3
numkey:     ld a,($68F7)
            ld b,0
            bit 4,a
            jr z,want_b
            inc b
            bit 1,a
            jr z,want_b
            inc b
            bit 3,a
            jr z,want_b
            or a
            ret
want_b:     ld a,(want)
            cp b
            ret z
            ld a,b
            ld (want),a
            scf
            ret
; ... and before the first ball the stick, left or right
stick:      ld a,(fresh)
            or a
            ret z
            ld a,(pressed)
            and 24
            ret z
            ld b,1
            and 16
            jr nz,.r
            ld b,TABLES-1
.r:         ld a,(want)
            add a,b
            cp TABLES
            jr c,.s
            sub TABLES
.s:         ld b,a
            jr want_b

play:       call T_BUMP
            call pull_mag
            ld b,4                  ; always four: making up for a late picture makes the next one late too
.step:      push bc
            call calm               ; slow, and the flippers still: two steps in one
            pop bc
            ld a,1
            jr nc,.pace
            bit 0,b
            jr nz,.pace
            inc a
            dec b
            ld hl,(vx)              ; all but at rest, as on a flipper held up: those two will do for the whole picture
            inc h
            ld c,h
            ld hl,(vy)
            inc h
            ld l,a
            ld a,c
            or h
            cp 2
            ld a,l
            jr nc,.pace
            ld b,1
.pace:      ld (pace),a
            push bc
            call step
            pop bc
            ld a,(state)
            dec a
            jr nz,.off              ; it has drained, or is riding or held
            ld a,(filmn)
            or a
            jr nz,.off
            djnz .step
            ld a,(px+1)             ; off the table?  (it should not happen.)  Back to the plunger, and nothing is lost
            cp 21
            jr nc,.gone
            ld a,(py+1)
            cp 60
            jr nc,.gone
            call unstick
.off:       call follow
            or a
            ret
.gone:      ld hl,escapes
            inc (hl)
            call to_plunger
            jr .off

; C = two steps in one will do: slower than 25 units a second either way (the fastest there is goes as far in one), and no flipper
; on its way with the ball near one
calm:       ld hl,(T_FLIPS)             ; near one?
            ld b,(hl)
            inc hl
            ld de,8
.f:         ld a,(py+1)
            sub (hl)
            add a,2
            cp 11
            jr c,.moving
            add hl,de
            djnz .f
            ld a,(clear)                ; how far are the walls, at the corner of its cell (.35 off at most)?  A step may end no deeper in one than
            ld c,46                     ; a slow ball's: 18 units a second each way beside one (or a slanting one gets past the middle of it), 31 from .47, 35 from .94
            cp 60
            jr c,.both
            ld c,80
            cp 120
            jr c,.both
            ld c,90
.both:      ld a,(vx+1)
            call .slow
            ret nc
            ld a,(vy+1)
.slow:      bit 7,a
            jr z,.up
            neg
.up:        cp c
            ret
.moving:    ld c,64
            call .both
            ret nc
            ld hl,flipl
            ld a,(held)
            ld c,a
            call .rests
            ret nz
            srl c
            ld hl,flipr
            call .rests
            ret nz
            scf
            ret
.rests:     ld a,(tilted)           ; Z = where it is wanted.  (NC either way)
            or a
            jr nz,.down
            bit 0,c
            jr z,.down
            ld a,(hl)
            xor 7
            ret
.down:      ld a,(hl)
            or a
            ret

unstick:    ld a,(held)             ; still in the same place (.25 either way), whatever speed it has, with both flippers down: a push after two
            and 3                   ; seconds, two and a half, three; then back to the plunger, and nothing is lost.  (A ball wedged between a
            jr nz,.no               ; target and a wall has speed, and goes nowhere)
            ld hl,(px)
            ld de,(stillx)
            call .near
            jr nz,.no
            ld hl,(py)
            ld de,(stilly)
            call .near
            jr nz,.no
            ld hl,still
            inc (hl)
            ld a,(hl)
            sub 50
            jr z,.push
            sub 12
            jr z,.push
            sub 13
            jr z,.push
            cp 50
            ret nz
            ld hl,escapes
            inc (hl)
            jp to_plunger
.push:      ld hl,U_NINE
            ld (vy),hl
            ld a,r
            and 15
            sub 8
            ld h,a
            ld l,0
            ld (vx),hl
            ret
.no:        xor a
            ld (still),a
            ld hl,(px)
            ld (stillx),hl
            ld hl,(py)
            ld (stilly),hl
            ret
.near:      or a
            sbc hl,de
            ld de,64
            add hl,de
            ld a,l
            and 128
            or h
            ret

; ---------------------------------------------------------------- the plunger
to_plunger: xor a
            ld (state),a
            ld (pull),a
            ld (kick_),a
            ld (tilted),a
            ld (px_f),a
            ld (py_f),a
            ld hl,4890              ; 19.1
            ld (px),hl
            ld hl,1024
            ld (py),hl
            ld hl,0
            ld (vx),hl
            ld (vy),hl
            ld (pz),hl
            ld (idle_),hl
            ld a,(T_KICK)
            ld l,a
            ld h,HIGH(ONOFF)
            ld (hl),1
            inc hl
            ld (hl),1
            ld a,16
            ld (zoom),a
            ld a,F_READY
            jp sfx
plunge:     call flips4
            ld a,(held)
            bit 2,a
            ld hl,pull
            jr z,.let
            ld a,(hl)
            cp 44
            jr nc,.ret
            add a,2
            ld (hl),a
            cp 44
            ld c,F_FULL
            jr z,.s
            and 7
            jr nz,.ret
            ld a,(hl)               ; higher and higher
            rlca
            rlca
            rlca
            rlca
            and 3
            add a,F_PULL
            ld c,a
.s:         ld a,c
            call sfx
.ret:       or a
            ret
.let:       ld a,(hl)
            ld (hl),0
            cp 4
            jr c,.ret
            push af                 ; how hard, in three: the plunger's film
            rlca
            rlca
            rlca
            rlca
            and 3
            add a,GKICK
            ld (kick_),a
            pop af
            ld hl,U_PUL0
            ld de,U_PULL
            ld b,a
.v:         add hl,de
            djnz .v
            ld (vy),hl
            xor a
            ld (fresh),a
            inc a
            ld (state),a
            ld a,250                ; 10 seconds of ball saver
            ld (saver),a
            ld a,1
            call sfx
            or a
            ret
flips4:     call flips
            call flips
            call flips
            jp flips

; ---------------------------------------------------------------- on the rails: a place a picture
ride:       call flips4
            ld hl,ridep
            inc (hl)
            ld a,(riden)
            cp (hl)
            jr z,.off
.place:     ld a,(ridep)
            ld l,a
            ld h,0
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld de,(ridea)
            add hl,de
            ld de,px
            ldi
            ldi
            ld de,py
            ldi
            ldi
            ld de,pz
            ldi
            ldi
            ld a,(ridep)
            and 3
            ld a,10
            call z,sfx
            jr .cam
.off:       ld hl,(ridev)
            ld (vx),hl
            ld hl,(ridev+2)
            ld (vy),hl
            ld a,1
            ld (state),a
            ld hl,0
            ld (pz),hl
            ld a,(ridetype)
            call T_RAMP
.cam:            call follow
            or a
            ret

; the door sinks: its film.  HL = what to say
opendoor:   push hl
            ld hl,(T_DOORU)
            ld bc,NDOOR*256
            call film
            ld a,4
            ld (flash),a
            ld a,11
            call sfx
            pop hl
            ld a,75
            jp say
jackpot:    ld a,12                 ; 50,000, and that is the end of this table: once more, for more
            call sfx
            ld bc,$0105
            call score
            ld hl,s_jackpot
            ld a,120
            call say
            ld a,(rmode)                ; (a slow card: the old way)
            cp 2
            ld a,1
            ld (jackp),a
            ret c
            xor a
            ld (jackp),a
            ld hl,(T_FALLU)
            ld bc,NFALL*256+1
            call film
            ld a,4
            ld (flash),a
            ld hl,s_jackpot
            ld a,120
            jp say

; ---------------------------------------------------------------- held: 4 in a cup, 5 on a magnet
holding:    call flips4
            ld hl,hold
            dec (hl)
            jr nz,.cam
            ld a,30
            ld (nocatch),a
            ld a,(state)
            ld b,a
            ld a,1
            ld (state),a
            ld a,b
            cp 5
            ld a,(which)
            jr z,.throw
            call T_CUP
            jr .cam
.throw:     ld hl,magt              ; 12 seconds until it pulls again
            ld (hl),75
            call T_MAG
.cam:       call follow
            or a
            ret

; a ball near a magnet whose lamp is lit is drawn to it
pull_mag:   ld hl,(T_MAGS)
            ld b,(hl)
            inc hl
.l:         ld a,b
            or a
            ret z
            push bc
            push hl
            call .one
            pop hl
            ld de,7
            add hl,de
            pop bc
            dec b
            jr .l
.one:       push hl                 ; its height - 1, x, y, kind, lamp
            pop ix
            ld l,(ix+6)
            ld h,HIGH(ONOFF)
            ld a,(hl)
            or a
            ret z
            ld a,(ix+5)
            or a
            jr z,.on
            ld a,(nocatch)
            or a
            ret nz
.on:        ld l,(ix+1)
            ld h,(ix+2)
            ld de,(px)
            or a
            sbc hl,de
            ld a,h
            add a,4
            cp 8
            ret nc
            push hl
            ld l,(ix+3)
            ld h,(ix+4)
            ld de,(py)
            or a
            sbc hl,de
            pop de
            ld a,h
            add a,4
            cp 8
            ret nc
            ld a,(ix+5)
            or a
            jr nz,.full
            sra h                   ; the kind that never catches: half as strong
            rr l
            sra d
            rr e
.full:      ld (fxp),ix             ; (seen and heard: fx.asm)
            push af
            push hl
            ld hl,(vx)
            call satadd
            ld (vx),hl
            pop de
            ld hl,(vy)
            call satadd
            pop af
            ld de,4*GRAV            ; a catching one holds it up, or it would hang below for ever
            call nz,satadd
            ld (vy),hl
            ret
; ================================================================ 1/100 second
; one step up (quickly) or down (half as fast) for each flipper
flips:      ld hl,half
            inc (hl)
            ld a,(tilted)
            or a
            ld a,(held)
            jr z,.ok
            xor a
.ok:        ld c,a
            ld hl,flipl
            call .one
            srl c
            ld hl,flipr
.one:       bit 0,c                 ; HL = its position 0-7, then whether it is going up
            jr z,.down
            ld a,(hl)
            cp 7
            jr nc,.rest
            or a
            jr nz,.up
            ld a,2
            push hl
            call sfx
            pop hl
.up:        inc (hl)
            inc hl
            ld (hl),1
            ret
.down:      ld a,(hl)
            or a
            jr z,.rest
            ld a,(half)
            rra
            jr c,.rest
            dec (hl)
            ld a,F_DOWN
            call z,sfx
.rest:      inc hl
            ld (hl),0
            ret

step:       ld a,i                  ; (2 units)
            sub 2
            ld i,a
            call c,tickm
            call flips
            ld a,(pace)
            dec a
            call nz,flips
            ld hl,(vy)
            ld de,(T_GRAV)
            call satadd
            ld a,(pace)
            dec a
            call nz,satadd
            ld (vy),hl
            ex de,hl
            call twice
            ld hl,(py_f)
            add hl,de
            ld (py_f),hl
            ld a,(py+1)
            adc a,0
            ld d,a                  ; (its own sign: twice the speed may be more than DE holds)
            ld a,(vy+1)
            rla
            ld a,d
            jr nc,.up
            dec a
.up:        ld (py+1),a
            ld de,(vx)
            call twice
            ld hl,(px_f)
            add hl,de
            ld (px_f),hl
            ld a,(px+1)
            adc a,0
            ld d,a                  ; (its own sign: twice the speed may be more than DE holds)
            ld a,(vx+1)
            rla
            ld a,d
            jr nc,.right
            dec a
.right:     ld (px+1),a
            ld a,(px+1)             ; straight up or down the plunger's lane: nothing to hit
            cp 18
            jr c,.table
            ld a,(T_DIV)
            dec a
            ld b,a
            ld a,(py+1)
            cp b
            jr nc,.table
            ld hl,(px)
            ld de,LANEX
            or a
            sbc hl,de
            jr c,.table
            ld hl,4890
            ld (px),hl
            ld hl,0
            ld (vx),hl
            xor a
            ld (clear),a
            ld a,(py+1)
            cp 6
            jp c,low
            ret
.table:     ; ---- the walls: how far is the nearest?
            ld hl,(px)
            add hl,hl
            add hl,hl
            ld a,l
            srl a
            srl a
            ld (frx),a
            ld a,h
            ld (qxb),a
            ld hl,(py)
            ld a,i                  ; (3 units)
            sub 3
            ld i,a
            call c,tickm
            call .cell
            ld de,MAPB
            add hl,de
            call probe1
            call c,wall
            ld a,(px+1)             ; the gate at the top of the lane
            cp 17
            jr c,.nogate
            ld a,(T_DIV)
            dec a
            ld b,a
            ld a,(py+1)
            sub b
            cp 5
            call c,gate
.nogate:    ; ---- the flippers
            ld hl,(T_FLIPS)         ; how many, then: lowest height, from where across, how wide, left?, y, x
            ld b,(hl)
            inc hl
.fl:        ld a,(py+1)
            sub (hl)
            cp 7
            jr nc,.fn
            inc hl
            ld a,(px+1)
            sub (hl)
            inc hl
            cp (hl)
            dec hl
            dec hl
            jr nc,.fn
            push bc
            push hl
            inc hl
            inc hl
            inc hl
            ld c,(hl)
            inc hl
            ld de,fl_y
            ld a,c
            ldi
            ldi
            ld de,fl_x
            ldi
            ldi
            or a
            jr z,.rflip
            ld hl,flipl
            call flipper
            jr .fd
.rflip:     call mirror
            ld hl,flipr
            call flipper
            call mirror
.fd:        pop hl
            pop bc
.fn:        ld de,8
            add hl,de
            djnz .fl
            call bars
            ld a,i                  ; (3 units)
            sub 3
            ld i,a
            call c,tickm
            ; ---- places where something happens
            ld a,(py+1)
            cp 6
            jp c,low
            ld a,(pace)                 ; (every second of the short steps: a cup is 1.6 wide)
            rra
            jr nc,.look
            ld a,(half)
            rra
.look:      call nc,catch
            ld a,(state)
            dec a
            ret nz
            ; ---- the mouths of the ramps, going up
            ld a,(vy+1)
            cp 128
            ret nc
            cp 20
            ret c
            ld ix,(T_RAMPS)
.ramp:      ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld d,(ix+3)
            ld a,d
            inc a
            ret z
            ld e,(ix+2)
            ld hl,(py)
            or a
            sbc hl,de
            ld a,h
            or a
            jr nz,.next
            ld e,(ix+0)
            ld d,(ix+1)
            ld hl,(px)
            sbc hl,de
            ld a,h
            cp 2
            jr c,.board
.next:      ld de,12
            add ix,de
            jr .ramp
.board:     ld l,(ix+4)
            ld h,(ix+5)
            ld (ridea),hl
            ld a,(ix+6)
            ld (riden),a
            ld l,(ix+8)
            ld h,(ix+9)
            ld (ridev),hl
            ld l,(ix+10)
            ld h,(ix+11)
            ld (ridev+2),hl
            xor a
            ld (ridep),a
            ld a,(ix+7)
            ld (ridetype),a
            ld a,2
            ld (state),a
            ret
; HL = height -> (qyb), (fry), HL = where its cell is in the map (with (qxb))
.cell:      add hl,hl
            add hl,hl
            ld a,l
            srl a
            srl a
            ld (fry),a
            ld a,h
            ld (qyb),a
            ld l,a                  ; x 82
            ld h,0
            add hl,hl
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            add hl,bc
            ld a,(qxb)
            ld e,a
            ld d,0
            add hl,de
            ret

; the cups, and the magnets that catch, take the ball
catch:      ld a,(nocatch)
            or a
            ret nz
            ld c,a
            ld hl,(T_CUPS)          ; how many, then: height - 1, x, y
            ld b,(hl)
            inc hl
.l:         ld a,b
            or a
            jr z,.mags
            ld a,(py+1)
            sub (hl)
            cp 3
            jr nc,.n
            push hl
            pop ix
            call .here
            ld de,4*256+25
            ld a,15
            jr c,.take
.n:         ld de,5
            add hl,de
            inc c
            dec b
            jr .l
.mags:      ld c,0
            ld hl,(T_MAGS)
            ld b,(hl)
            inc hl
.m:         ld a,b
            or a
            ret z
            ld a,(py+1)
            sub (hl)
            cp 3
            jr nc,.mn
            push hl
            pop ix
            ld a,(ix+5)
            or a
            jr z,.mn
            ld e,(ix+6)
            ld d,HIGH(ONOFF)
            ld a,(de)
            or a
            jr z,.mn
            call .here
            ld de,5*256+20
            ld a,14
            jr c,.take
.mn:        ld de,7
            add hl,de
            inc c
            dec b
            jr .m
.take:      call sfx
            ld a,c
            ld (which),a
            ld a,d
            ld (state),a
            ld a,e
            ld (hold),a
            ld l,(ix+1)
            ld h,(ix+2)
            ld (px),hl
            ld l,(ix+3)
            ld h,(ix+4)
            ld (py),hl
            ld hl,0
            ld (vx),hl
            ld (vy),hl
            ret
.here:      push hl                 ; C = the ball is there
            ld e,(ix+1)
            ld d,(ix+2)
            ld hl,(px)
            call .near
            jr nc,.away
            ld e,(ix+3)
            ld d,(ix+4)
            ld hl,(py)
            call .near
.away:      pop hl
            ret
.near:      or a                    ; C = within .8
            sbc hl,de
            ld de,205
            add hl,de
            ld a,h
            or a
            ret m
            cp 1
            ret c
            ret nz
            ld a,l
            cp 154
            ret

; the bars that are there now: across the table, half a unit thick
bars:       ld hl,(T_BARS)          ; how many, then: height, across, how wide, height again, kind, which
            ld b,(hl)
            inc hl
            ld a,(qyb)
            add a,5
            ld c,a
            ld de,7
.l:         ld a,c
            sub (hl)
            cp 11
            jr c,.look
.n:         add hl,de
            djnz .l
            ret
.look:      push hl
            pop ix
            ld a,(ix+6)
            push hl
            ld l,a
            ld h,HIGH(ONOFF)
            ld a,(hl)
            pop hl
            or a
            jr z,.n
            ld a,(qxb)
            sub (ix+1)
            cp (ix+2)
            jr nc,.n
            push hl
            ld hl,(py)
            ld e,(ix+3)
            ld d,(ix+4)
            or a
            sbc hl,de
            ld c,126
            bit 7,h
            jr z,.up
            call neghl
            ld c,-126
.up:        ld de,218
            or a
            sbc hl,de
            jr c,.hit
            pop hl
            ld a,(qyb)
            add a,5
            ld c,a
            ld de,7
            jr .n
.hit:       pop de
            ld h,l                  ; x 128, and it is negative
            ld l,0
            scf
            rr h
            rr l
            ld (dist),hl
            ld a,c
            ld (ny),a
            xor a
            ld (nx),a
            ld h,a
            ld l,a
            ld (sxh),hl
            ld (syh),hl
            ld a,64
            ld (el),a
            push ix
            call respond
            pop ix
            ld a,(hit)
            or a
            ret z
            ld a,(ix+5)
            or a
            jr z,.door
            ld l,(ix+6)
            ld h,HIGH(ONOFF)
            ld (hl),0
            ld a,l
            jp T_BAR
.door:      ld a,(hit)
            cp 4
            ret c
            ld a,3
            jp sfx
twice:      ld a,(pace)
            dec a
            ret z
            sla e
            rl d
            ret
mirror:     ld hl,MIRX
            ld de,(px)
            or a
            sbc hl,de
            ld (px),hl
            ld hl,(vx)
            call neghl
            ld (vx),hl
            ret

low:        ld a,(vy+1)
            rlca
            ret nc
            ld hl,(px)
            ld de,LANEX
            or a
            sbc hl,de
            jr c,.table
            ld a,(py+1)             ; back at the plunger
            cp 4
            ret nc
            jp to_plunger
.table:     ld a,(py+1)
            or a
            jr z,.gone
            sub 3
            cp 2
            ret nc
            ld a,(px+1)             ; the outer lanes
            ld b,a
            ld a,(T_KICK)
            ld l,a
            ld h,HIGH(ONOFF)
            ld a,b
            cp 2
            ld de,205               ; .8
            jr c,.kick
            cp 16
            ret c
            inc hl
            ld de,MIRX-205
.kick:      ld a,(hl)
            or a
            ret z
            ld (hl),0
            ld (px),de
            ld hl,0
            ld (vx),hl
            ld hl,U_KICK
            ld (vy),hl
            ld hl,s_kick
            ld a,25
            call say
            ld a,1
            jp sfx
.gone:      ld a,(saver)
            or a
            jr z,.lost
            call to_plunger
            xor a
            ld (saver),a
            inc a
            ld (state),a
            ld hl,U_SAVE
            ld (vy),hl
            ld hl,s_save
            ld a,25
            call say
            ld a,8
            jp sfx
.lost:      ld a,7
            call sfx
            ld hl,balls
            dec (hl)
            jr z,.over
            ld a,(hl)
            dec a
            jr nz,.more
            ld hl,s_last
            ld a,40
            call say
            ld a,F_LAST
            call sfx
.more:      jp to_plunger
.over:      ld a,3
            ld (state),a
            xor a
            ld (overt),a
            ld a,16
            ld (zoom),a
            ld a,F_OVER
            call sfx
            ld hl,s_over
            ld a,255
; HL = 16 letters for the panel, for A pictures
say:        ld (msg),hl
            ld (msgt),a
            ret

; ---------------------------------------------------------------- how far is the nearest thing?
; HL = the distance at the corner below and left (128 = a unit, signed), (stride) + 1 to the next row up, (frx), (fry) 0-63 within the cell.
; NC = nothing near.  C = too far in: dist (x 256), nx, ny (126 = 1) which way is out
; the same, in the second bank
probe1:     ld a,7
            out ($37),a
            ld b,(hl)
            ld a,b
            or a
            jp m,.close
            ld (clear),a
            cp 46
            jr nc,.far
            jr .near
.close:     xor a
            ld (clear),a
.near:      inc hl
            ld c,(hl)
            ld de,81
            add hl,de
            ld d,(hl)
            inc hl
            ld e,(hl)
            ld a,3
            out ($37),a
            jr phave
.far:       ld a,3
            out ($37),a
            or a
            ret
probe:      ld a,(hl)
            ld b,a
            or a
            jp m,.near
            cp 46                   ; the far corner of the cell is .354 units away
            ret nc
.near:      inc hl
            ld c,(hl)
            ld de,17
            add hl,de
            ld d,(hl)
            inc hl
            ld e,(hl)
phave:      ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld a,c
            sub b
            ld l,a
            ld a,e
            sub d
            add a,l
            call .clamp
            ld (nx),a
            ld a,d
            sub b
            ld l,a
            ld a,e
            sub c
            add a,l
            call .clamp
            ld (ny),a
            ld a,b                  ; the four together
            xor 128
            ld l,a
            ld h,0
            ld a,c
            call .plus
            ld a,d
            call .plus
            ld a,e
            call .plus
            ld a,h                  ; less 4 x 128, x 64
            sub 2
            ld h,l
            ld l,0
            sra a
            rr h
            rr l
            sra a
            rr h
            rr l
            push hl
            ld a,(nx)
            ld h,a
            ld l,0
            ld a,(frx)
            sub 32
            call mul
            pop de
            add hl,de
            push hl
            ld a,(ny)
            ld h,a
            ld l,0
            ld a,(fry)
            sub 32
            call mul
            pop de
            add hl,de
            ld (dist),hl
            ld a,h
            rla
            ret
.plus:      xor 128
            add a,l
            ld l,a
            ret nc
            inc h
            ret
.clamp:     jp m,.neg
            cp 64
            jr c,.twice
            ld a,63
.twice:     add a,a
            ret
.neg:       cp 193
            jr nc,.twice
            ld a,193
            jr .twice

; ---------------------------------------------------------------- off what was found: nx, ny, dist, (el) how springy, (sxh), (syh) half its own speed
; A, (hit) = how hard: 1 is about 1.5 units a second
respond:    ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld hl,(dist)
            call neghl
            xor a
            add hl,hl
            rla
            add hl,hl
            rla
            ld l,h
            ld h,a
            push hl
            ld a,(nx)
            call mul
            ld de,(px)
            add hl,de
            ld (px),hl
            pop hl
            ld a,(ny)
            call mul
            ld de,(py)
            add hl,de
            ld (py),hl
            ld hl,(vx)
            sra h
            rr l
            ld de,(sxh)
            or a
            sbc hl,de
            ld a,(nx)
            call mul
            push hl
            ld hl,(vy)
            sra h
            rr l
            ld de,(syh)
            or a
            sbc hl,de
            ld a,(ny)
            call mul
            pop de
            add hl,de
            xor a
            bit 7,h
            jr nz,.in
            ld (hit),a
            ret
.in:        call neghl
            ld a,h
            ld (hit),a
            push hl
            ld a,(el)
            call mulu
            pop de
            add hl,de
            push hl
            ld a,(nx)
            call mul
            ld de,(vx)
            call .four
            ld (vx),hl
            pop hl
            ld a,(ny)
            call mul
            ld de,(vy)
            call .four
            ld (vy),hl
            ld a,(hit)
            ret
.four:      add hl,hl
            ex de,hl
            call satadd
            call satadd
            call satadd
satadd:     or a
            adc hl,de
            ret po
            ld hl,$7FFF
            bit 7,d
            ret z
            ld hl,$8001
            ret

; no faster than 42 units a second, or things would be flown through
slower:     ld a,(px+1)
            cp 18
            ret nc
.again:     ld a,(vx+1)
            call .abs
            ld b,a
            ld a,(vy+1)
            call .abs
            cp b
            jr nc,.m
            ld c,a
            ld a,b
            ld b,c
.m:         srl b                   ; the larger + 3/8 of the smaller
            srl b
            add a,b
            srl b
            add a,b
            cp HIGH(U_CAP)
            ret c
            ld hl,(vx)
            call .less
            ld (vx),hl
            ld hl,(vy)
            call .less
            ld (vy),hl
            jr .again
.less:      ld d,h
            ld e,l
            sra d
            rr e
            sra d
            rr e
            sra d
            rr e
            or a
            sbc hl,de
            ret
.abs:       or a
            ret p
            neg
            ret

; ---------------------------------------------------------------- something that does not move
wall:       ld hl,0
            ld (sxh),hl
            ld (syh),hl
            ld a,(py+1)
            sub HIGH(FYP)
            ld b,51                 ; the guides
            cp 5
            jr c,.e
            ld b,115
            ld a,(px+1)             ; the curve at the top of the lane
            cp 13
            jr c,.e
            ld a,(T_DIV)
            ld c,a
            ld a,(py+1)
            cp c
            jr c,.e
            jr z,.e
            ld b,26
.e:         ld a,b
            ld (el),a
            ld hl,(T_OBJS)              ; is it one of these?
.o:         ld a,(hl)
            inc a
            jr z,.plain
            ld a,(qxb)
            sub (hl)
            jp p,.x
            neg
.x:         ld c,a
            inc hl
            ld a,(qyb)
            sub (hl)
            jp p,.y
            neg
.y:         inc hl
            cp (hl)
            jr nc,.no
            ld a,c
            cp (hl)
            jr c,.this
.no:        inc hl
            inc hl
            jr .o
.plain:     call respond
            cp 6
            ret c
            call slower
            ld a,3
            jp sfx
.this:      inc hl
            ld (objp),hl
            ld a,(hl)
            dec a
            jr z,.bumper
            dec a
            jr z,.slingl
            dec a
            jr z,.slingr
            call respond            ; the table knows what this is
            cp 2
            ret c
            jp T_OBJ
.bumper:    xor a
            ld (el),a
            call respond
            or a
            ret z
            ld hl,U_BUMP
            push hl
            ld a,(nx)
            call mul
            ld de,(vx)
            call satadd
            ld (vx),hl
            pop hl
            ld a,(ny)
            call mul
            ld de,(vy)
            call satadd
            ld (vy),hl
            call slower
            ld a,6
            call sfx
            ld bc,$0401
            jp score
.slingl:    ld a,(nx)
            ld de,U_SL1
            jr .sling
.slingr:    ld a,(nx)
            neg
            ld de,-U_SL1
.sling:     bit 7,a
            jp nz,.plain
            cp 90
            jp c,.plain
            ld a,(ny)
            cp 25
            jp c,.plain
            bit 7,a
            jp nz,.plain
            push de
            call respond
            pop de
            cp 2
            ret c
            ld hl,(vx)
            call satadd
            ld (vx),hl
            ld hl,(vy)
            ld de,U_SL2
            call satadd
            ld (vy),hl
            call slower
            ld a,4
            call sfx
            ld bc,$0301
            jp score

; the gate: from the end of the lane, (18.2, d) to (20, d + 2.4), only in the way coming down
gate:       ld hl,(px)
            ld de,LANEX
            or a
            sbc hl,de
            ld a,-102
            call mul
            push hl
            ld hl,(py)
            ld a,(T_DIV)
            ld d,a
            ld e,0
            or a
            sbc hl,de
            ld a,77
            call mul
            pop de
            add hl,de               ; half the distance above it
            ld a,h
            or a
            ret nz
            ld a,l
            cp 90
            ret nc
            ld h,l
            ld l,0
            ld de,22938
            or a
            sbc hl,de
            ld (dist),hl
            ld a,-101
            ld (nx),a
            ld a,76
            ld (ny),a
            ld hl,(vx)              ; on the way up it swings open
            ld a,-101
            call mul
            push hl
            ld hl,(vy)
            ld a,76
            call mul
            pop de
            add hl,de
            bit 7,h
            ret z
            ld hl,0
            ld (sxh),hl
            ld (syh),hl
            ld a,76
            ld (el),a
            jp respond

; ---------------------------------------------------------------- the left flipper (the right one is done in a mirror)
flipper:    ld a,(hl)
            inc hl
            ld c,(hl)               ; going up?
            ld (fpos),a
            ld a,c
            ld (fup),a
            ld hl,(py)
            ld de,(fl_y)
            or a
            sbc hl,de
            inc h                   ; its map begins 2 below the pivot and 1 beside it
            inc h
            bit 7,h
            ret nz
            ld a,h
            cp 4
            ret nc
            add hl,hl
            add hl,hl
            ld a,l
            srl a
            srl a
            ld (fry),a
            ld l,h                  ; x 18
            ld h,0
            add hl,hl
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,bc
            push hl
            ld hl,(px)
            ld de,(fl_x)
            or a
            sbc hl,de
            inc h
            pop bc
            bit 7,h
            ret nz
            ld a,h
            cp 5
            ret nc
            add hl,hl
            add hl,hl
            ld a,h
            cp 17
            ret nc
            ld a,l
            srl a
            srl a
            ld (frx),a
            ld l,h
            ld h,0
            add hl,bc
            ex de,hl
            ld a,(fpos)
            add a,a
            ld c,a
            ld b,0
            ld hl,.maps
            add hl,bc
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            add hl,de
            call probe
            ret nc
            ld a,(fup)
            or a
            ld hl,0
            ld d,h
            ld e,l
            ld a,31
            jr z,.still
            ld hl,(px)              ; its own speed there: .14 radians a step, halved
            ld de,(fl_x)
            call .x18
            push hl
            ld hl,(py)
            ld de,(fl_y)
            call .x18
            call neghl
            pop de
            ld a,64
.still:     ld (el),a
            ld (sxh),hl
            ld (syh),de
            call respond
            jp slower
.x18:       or a
            sbc hl,de
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            ret
.maps:      dw FLIPM,FLIPM+324,FLIPM+648,FLIPM+972,FLIPM+1296,FLIPM+1620,FLIPM+1944,FLIPM+2268

; ================================================================ the camera
; it follows the ball, looking a little ahead, and gathers and loses speed gently
follow:     ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld hl,zoom
            ld a,(hl)
            or a
            jp z,.near
            cp 16
            jr z,.far
            dec (hl)
            ret
.far:       ld a,(state)
            dec a
            ret nz
            ld a,(px+1)             ; wide until the ball is out of the lane
            cp 17
            ret nc
            ld (hl),ZN
            ld hl,(vx)              ; which of the 15 ways in?
            ld a,40
            call mulu
            ld de,(px)
            add hl,de
            ld b,0
            ld de,5*256-288
            or a
            sbc hl,de
            jr c,.got
            bit 7,h
            jr nz,.got
            ld de,576               ; 2.25 apart
.x:         or a
            sbc hl,de
            jr c,.got
            inc b
            ld a,b
            cp 4
            jr c,.x
.got:       ld a,(T_RY+1)
            ld c,a
            ld a,(py+1)
            cp c
            ld c,0
            ld de,(T_RY)
            jr nc,.y
            ld a,(T_RY+3)
            ld c,a
            ld a,(py+1)
            cp c
            ld c,5
            ld de,(T_RY+2)
            jr nc,.y
            ld c,10
            ld de,(T_RY+4)
.y:         ld (camy),de
            ld a,b
            add a,c
            ld (way),a
            ld hl,5*256
            ld de,576
            inc b
            jr .xx
.xl:        add hl,de
.xx:        djnz .xl
            ld (camx),hl
            ld hl,0
            ld (cvx),hl
            ld (cvy),hl
            ret
.near:      ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld hl,(vx)
            ld a,5
            call mulu
            ld de,(px)
            add hl,de
            ld de,CAMX0
            ld bc,CAMX1
            call .in
            ld de,(camx)
            ld bc,(cvx)
            call .part
            ld (cvx),bc
            ld de,CAMX0
            ld bc,CAMX1
            call .in
            ld (camx),hl
            ld hl,(vy)              ; (four times as far when it falls: the flippers are seen in time)
            ld a,6
            bit 7,h
            jr z,.up
            ld a,24
.up:        call mulu
            ld de,(py)
            add hl,de
            push hl                 ; near its flippers, look further up: 3 units until 3.5 above them, then less and less, none from 9.5
            ld hl,FYP+2432
            ld de,(py)
            or a
            sbc hl,de
            jr c,.none
            srl h
            rr l
            ld a,h
            cp 3
            jr c,.some
            ld hl,3*256
            cp 7                    ; (under the flippers: less again)
            jr c,.some
.none:      ld hl,0
.some:      pop de
            add hl,de
            ld de,CAMY0
            ld bc,(T_CAMY1)
            call .in
            ld de,(camy)
            ld bc,(cvy)
            call .part
            ld (cvy),bc
            ld de,CAMY0
            ld bc,(T_CAMY1)
            call .in
            ld (camy),hl
            ret
.part:      or a                    ; HL = where to, DE = where from, BC = its speed -> HL, BC: half the speed + 3/16 of the way
            sbc hl,de
            sra h
            rr l
            sra h
            rr l
            push de
            ld d,h
            ld e,l
            sra h
            rr l
            add hl,de
            pop de
            add hl,bc
            sra h
            rr l
            ld b,h
            ld c,l
            add hl,de
            ret
.in:        bit 7,h
            jr nz,.lo
            or a
            sbc hl,de
            jr c,.lo
            add hl,de
            or a
            sbc hl,bc
            jr nc,.hi
            add hl,bc
            ret
.lo:        ex de,hl
            ret
.hi:        ld h,b
            ld l,c
            ret

; which picture belongs to all this?
plan:       ld a,i                  ; (3 units)
            sub 3
            ld i,a
            call c,tickm
            ld a,(flipr)            ; bit 0: the left flippers are up, bit 1: the right ones.  (They count as up from 3: by the time it is seen
            cp 3                    ; the press is long enough ago)
            ccf
            rla
            and 1
            add a,a
            ld b,a
            ld a,(flipl)
            cp 3
            ccf
            ld a,b
            adc a,0
            ld (stand),a
            ld a,(filmn)
            or a
            ld hl,(filmu)
            jr nz,.film
            ld a,(zoom)
            or a
            jr z,.near
            cp 16
            ld a,(stand)
            ld l,a
            ld h,0
            jr z,.wide
            ld a,(way)              ; closing in: way x 12
            ld l,a
            add hl,hl
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld a,(zoom)
            ld b,a
            ld a,ZN
            sub b
            ld e,a
            ld d,0
            add hl,de
            ld de,RAILU
            add hl,de
.film:      jp .set
.wide:      ld b,a                  ; the whole table, and the plunger beside it
            ld a,(state)
            or a
            jr nz,.gone
            ld a,(pull)
            or a
            jr z,.rest
            rrca
            add a,3
            ld b,a
            cp GKICK-2
            jr nz,.rest
            ld a,(tick)             ; full: it rattles
            and 1
            add a,b
            ld b,a
.rest:      ld a,b
.g:         ld hl,(T_GAUGE)
            add a,l
            ld l,a
            jp nc,.set
            inc h
            jp .set
.gone:      ld a,(kick_)            ; let go: every third is of this strength
            or a
            jr z,.film
            ld b,a
            add a,3
            cp GKICK+24
            jr c,.k
            xor a
.k:         ld (kick_),a
            jr .rest
.near:      ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld hl,(camy)            ; eight rows a unit
            ld de,CAMY0-16
            or a
            sbc hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            ld l,h
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld de,(T_CROWS)
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)               ; bit 0: the left flippers vary in this row, bit 1: the right ones, bit 7: things move there
            ld (alive_),a
            and 3
            ld b,a
            push de
            ld hl,(camx)            ; eight places a unit
            ld de,CAMX0-16
            or a
            sbc hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            ld l,h
            ld h,0
            pop de
            ld a,(stand)
            ld c,a
            dec b
            jp m,.one
            jr z,.left
            dec b
            jr z,.right
            add hl,hl
            jr .two
.right:     srl c
.left:      ld a,c
            and 1
            ld c,a
.two:       add hl,hl
            ld b,0
            add hl,bc
.one:       add hl,de
            ld a,(alive_)
            add a,a
            jr nc,.set
            ld de,NROW              ; the whole row, once for each phase
            jr z,.ph
            ld de,2*NROW
.ph:        ld a,(turnp)
.pl:        or a
            jr z,.set
            add hl,de
            dec a
            jr .pl
.set:       ld de,(T_BASE)
            ld a,(T_BASE+2)
            add hl,de
            adc a,0
            ld (unitn),hl
            ld (unith),a
            ret

; ================================================================ what comes and goes
; after the camera: which one, how long the rest is, where, bytes across (0: packed), rows, then what to change (exclusive or)
patches:    ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            ld hl,CAMR+17
.next:      ld a,(hl)
            inc a
            ret z
            dec a
            inc hl
            ld c,(hl)
            inc hl
            ld b,0
            push hl
            add hl,bc
            ex (sp),hl              ; the next one is on the stack
            ld e,a
            ld d,HIGH(ONOFF)
            ld a,(de)
            or a
            jr z,.skip
            dec a
            jr z,.do
            ld a,(tick)
            and 8
            jr nz,.do
.skip:      pop hl
            ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            jr .next
.do:        ld e,(hl)
            inc hl
            ld a,(hl)
            inc hl
            add a,HIGH(BUF)
            ld d,a
            ld c,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld ixh,a
            ld a,c
            or a
            jp z,.packed
            cp 5                    ; most are narrow: no counting
            jr nc,.raw
            ld a,32
            sub c
            ld (.adv),a
            ld a,4
            sub c
            ld b,a
            add a,a
            add a,a
            add a,b
            ld (.in),a
.thin:
.in         equ $+1
            jr $+2
            REPT 4
            ld a,(de)
            xor (hl)
            ld (de),a
            inc hl
            inc de
            ENDR
.adv        equ $+1
            ld a,0
            add a,e
            ld e,a
            jr nc,.at
            inc d
.at:        ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            dec ixh
            jr nz,.thin
            jp .skip
.raw:       ld b,c
            push de
            srl b
            jr nc,.r2
            ld a,(de)
            xor (hl)
            ld (de),a
            inc hl
            inc e
.r2:        srl b
            jr nc,.r4
            REPT 2
            ld a,(de)
            xor (hl)
            ld (de),a
            inc hl
            inc e
            ENDR
.r4:        inc b
            jr .rn4
.rb:        REPT 4
            ld a,(de)
            xor (hl)
            ld (de),a
            inc hl
            inc e
            ENDR
.rn4:       djnz .rb
            pop de
            ld a,e
            add a,32
            ld e,a
            jr nc,.rn
            inc d
.rn:        ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            dec ixh
            jr nz,.raw
            jp .skip
.packed:    xor a
            ld ixl,a                ; how often the same row still
.row:       ld a,(hl)
            sub $21
            cp $1F
            jr nc,.fresh
            inc a
            ld ixl,a
            inc hl
            ld (back),hl
            ld hl,(last)
            jr .dec
.fresh:     ld (last),hl
.dec:       push de
.tok:       ld a,(hl)
            inc hl
            or a
            jr z,.eor
            jp m,.lit
            bit 6,a
            jr nz,.fill
            add a,e
            ld e,a
            jr .tok
.lit:       and 63
            ld b,a
.lb:        ld a,(de)
            xor (hl)
            ld (de),a
            inc hl
            inc e
            djnz .lb
            jr .tok
.fill:      and 63
            ld b,a
            ld c,(hl)
            inc hl
.fb:        ld a,(de)
            xor c
            ld (de),a
            inc e
            djnz .fb
            jr .tok
.eor:       pop de
            ld a,e
            add a,32
            ld e,a
            jr nc,.en
            inc d
.en:        ld a,i                  ; (two)
            sub 2
            ld i,a
            call c,tickm
            dec ixh
            jp z,.skip
            ld a,ixl
            or a
            jr z,.row
            dec ixl
            jr z,.go
            ld hl,(last)
            jr .dec
.go:        ld hl,(back)
            jr .row

; ---------------------------------------------------------------- the plunger's gauge and hint
words:      ld a,(state)
            or a
            ret nz
            ld a,(filmn)
            or a
            jr z,.still
            ld a,(fresh)
            or a
            ret z
            jr .hint
.still:     ld a,(CAMR+16)
            inc a
            ret z
            ld a,(pull)
            or a
            ret nz                  ; (the plunger itself is in the picture: tools/gauge.py)
.hint:      ld a,(demo)
            or a
            ret nz
            ld hl,BUF+48*32         ; on a plain band, one after the other
            ld b,8
.band:      push bc
            ld d,h
            ld e,l
            inc de
            ld (hl),$AA
            ld bc,31
            ldir
            inc hl
            call t3
            pop bc
            djnz .band
            ld hl,s_pull
            ld de,BUF+49*32+2
            ld a,(fresh)
            or a
            jr z,.say
            ld a,(tick)
            and 64
            jr z,.say
            ld hl,s_pick
            inc de
.say:       jp print

; ---------------------------------------------------------------- the score: C more in digit B (0 = the first of six), times what counts now
score:      ld a,b
            cp 3
            ld a,F_TALLY
            call c,sfx
            ld a,(mult)
            ld e,a
            ld a,(frz)
            or a
            ld a,e
            jr z,.once
            add a,a
            add a,e
.once:      ld e,a
.t:         push bc
            push de
            call .add
            pop de
            pop bc
            dec e
            jr nz,.t
            ret
.add:       ld hl,digits
            ld e,b
            ld d,0
            add hl,de
            ld a,(hl)
            add a,c
            ld (hl),a
.carry:     ld a,(hl)
            sub 10
            ret c
            ld (hl),a
            ld a,b
            or a
            ret z
            dec b
            dec hl
            inc (hl)
            jr .carry
add_one:    ld b,3                  ; one more in the three digits ending at HL
.l:         inc (hl)
            ld a,(hl)
            cp 10
            ret c
            ld (hl),0
            dec hl
            djnz .l
            ret
; three letters in each picture's second blanking, which comes while it is read: score, ball, and the words on the right
panel:      ld hl,pjob
            inc (hl)
            ld a,(hl)
            rra
            jr nc,.words
            rra
            jr nc,.a
            rra
            jr nc,.b
            ld a,(balls)
            ld de,VRAM+58*32+12
            jp glyph
.a:         ld hl,digits
            ld de,VRAM+58*32
            ld ix,digshown
            jr .same
.b:         ld hl,digits+3
            ld de,VRAM+58*32+3
            ld ix,digshown+3
.same:      ld a,(hl)                   ; only if they are not there already
            cp (ix+0)
            jr nz,.new
            inc hl
            ld a,(hl)
            inc hl
            cp (ix+1)
            jr nz,.new2
            ld a,(hl)
            cp (ix+2)
            ret z
.new2:      dec hl
            dec hl
.new:       ld a,(hl)
            ld (ix+0),a
            inc hl
            ld a,(hl)
            ld (ix+1),a
            inc hl
            ld a,(hl)
            ld (ix+2),a
            dec hl
            dec hl
            jr .three
.words:     ld a,(msgt)
            or a
            ld hl,(msg)
            jr nz,.this
            ld a,(demo)
            or a
            jr z,.goal
            ld a,(tick)
            and 64
            ld hl,s_demo
            jr nz,.this
.goal:      ld a,(fresh)
            or a
            ld hl,(T_NAME)
            jr nz,.this
            call T_GOAL
.this:      ld de,(shown)
            or a
            sbc hl,de
            add hl,de
            jr z,.on
            ld (shown),hl
            xor a
            ld (shpos),a
.on:        ld a,(shpos)
            cp 18
            ret nc
            ld e,a
            add a,3
            ld (shpos),a
            ld d,0
            add hl,de
            ld a,e
            add a,LOW(VRAM+58*32+14)
            ld e,a
            ld d,HIGH(VRAM+58*32+14)
.three:     ld b,3
.l:         ld a,(hl)
            inc hl
            push hl
            push bc
            call glyph
            pop bc
            pop hl
            djnz .l
            ret

; ================================================================ the ball in the picture
dotp:       ld a,(ix+0)             ; the two numbers at IX with (qx), (qy)
            ld hl,(qx)
            call mul
            push hl
            ld a,(ix+1)
            ld hl,(qy)
            call mul
            pop de
            add hl,de
            ret
draw_ball:  ld a,(state)
            cp 3
            ret z
            ld a,(CAMR+16)          ; a film
            inc a
            ret z
            xor a
            ld (high_),a
            call project                ; where it is on the floor: there is its shadow
            jr nc,.ball
            call size
            ld a,(state)
            cp 2
            jr nz,.by
            xor a                       ; (on the rails it lies apart: all of it is seen)
            ld b,3
            call blit
            jr .ball
.by:        ld a,(szi)                  ; (the closest: the ball's own picture has it)
            cp BIG
            jr z,.cover
            ld de,8*SIZEN               ; (the shadows' list is the second: only what the ball leaves of them)
            add iy,de
            xor a                       ; the first four
            ld b,2
            call blit
.cover:     ld hl,(px)                  ; may something be in front of it?
            add hl,hl
            ld b,h
            ld hl,(py)
            add hl,hl
            ld l,h                      ; x 6
            ld h,0
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld a,b
            srl a
            srl a
            srl a
            ld e,a
            ld d,0
            add hl,de
            ld de,COVER
            add hl,de
            ld a,b
            and 7
            inc a
            ld b,a
            ld a,(hl)
.bit:       rrca
            djnz .bit
            ld b,0
            rl b
            jr .draw
.ball:      ld a,(state)            ; on the rails: up there, and in front of everything
            cp 2
            ret nz
            ld a,1
            ld (high_),a
            call project
            ret nc
            call size
            ld b,0
            ld a,(szi)
            cp BIG
            jr nz,.roll
            ld b,4                      ; (without the shadow in its picture)
            jr .roll
.draw:      push bc
            call size
            pop bc
.roll:      push bc
            call rolled
            pop bc
            jp blit
; -> (dotx), (doty), (far).  NC = nowhere near the picture
project:    ld a,i                  ; (two)
            sub 2
            ld i,a
            call c,tickm
            ld hl,(px)
            ld de,(CAMR)
            or a
            sbc hl,de
            ld (qx),hl
            ld hl,(py)
            ld de,(CAMR+2)
            or a
            sbc hl,de
            ld (qy),hl
            ld ix,CAMR+8            ; how far away
            call dotp
            ld de,(CAMR+4)
            add hl,de
            ld a,(CAMR+10)
            call .height
            ld a,i                  ; (a unit: see t1)
            dec a
            ld i,a
            call m,tickm
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            ld (far),a
            ld l,h
            ld h,HIGH(PERS)
            ld a,(hl)
            ld (pers),a
            ld ix,CAMR+11
            call dotp
            ld a,(pers)
            call .dots
            ret nc
            add a,64
            ld (dotx),a
            ld ix,CAMR+13
            call dotp
            ld de,(CAMR+6)
            add hl,de
            ld a,(CAMR+15)
            call .height
            ld a,(pers)
            call .dots
            ret nc
            ld b,a
            ld a,27                 ; (rows count down from the middle)
            sub b
            ld (doty),a
            scf
            ret
.height:    ld b,a                  ; on the cart track: higher up
            ld a,(high_)
            or a
            ret z
            ld a,b
            push hl
            ld hl,(pz)
            call mul
            pop de
            add hl,de
            ret
.dots:      call mulu               ; x 32; NC = nowhere near the picture
            ld a,h
            add a,3
            cp 6
            ret nc
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            scf
            ret
size:       ld a,(far)              ; which size
            rrca
            rrca
            rrca
            and 31
            ld b,a
            ld a,(CAMR+16)          ; (its lowest bit: see read_end)
            and $E0
            add a,b
            ld e,a
            ld d,0
            ld hl,SIZES
            add hl,de
            ld a,(hl)
            ld (szi),a
            add a,a
            add a,a
            add a,a
            ld l,a
            ld h,HIGH(PIXBALL)
            push hl
            pop iy                  ; bytes across, rows, half width, half height, where, bytes of one
            ret
            ; ---- how it has rolled: 6 pictures for half a turn.  -> A, x 4
rolled:
            ld hl,(px)
            srl h
            rr l
            ld de,(py)
            add hl,de
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld a,h
.six:       sub 24
            jr nc,.six
            add a,24
.six2:      sub 6
            jr nc,.six2
            add a,6
            add a,a
            add a,a
            ret
; the one at IY, from its picture A on: B 0 before everything, 1 only on the bare floor, 2 a shadow, 3 a whole one, 4 on the rails
blit:       ld c,a
            ld a,b
            ld (how),a
            ld a,i                  ; (5 units)
            sub 5
            ld i,a
            call c,tickm
            ld b,c
            ld a,(iy+0)
            ld (bw),a
            ld a,(dotx)
            sub (iy+2)
            ld c,a                  ; its left edge
            and 3
            ld (shift),a
            add a,b
            ld b,a                  ; which of the 24
            ld l,(iy+4)
            ld h,(iy+5)
            ld e,(iy+6)
            ld d,0
            inc b
            jr .pic
.picl:      add hl,de
.pic:       djnz .picl
            ld (from),hl
            ld a,c                  ; the byte it begins in, maybe before the first
            cp 200
            ld b,0
            jr c,.pos
            ld b,$C0
.pos:       srl a
            srl a
            or b
            ld c,a
            xor a                   ; how many to leave out at the left ...
            bit 7,c
            jr z,.l0
            sub c
.l0:        ld (skipl),a
            add a,c
            ld (atcol),a
            ld b,a
            ld a,(bw)               ; ... and to draw
            add a,c
            ret m                   ; all of it is off the left
            cp 33
            jr c,.r0
            ld a,32
.r0:        sub b
            ret z
            ret c
            ld (wide),a
            ld a,(how)              ; (on the rails only the ball's outline counts: the last rows of the biggest are shadow)
            cp 3
            ld a,(szi)
            jr c,.all
            cp BIG
            jr nz,.all
            ld a,(iy+1)
            sub 2
            jr .rows
.all:       ld a,(iy+1)             ; rows: leave out those above or below the picture
.rows:      ld ixh,a
            ld a,(doty)
            sub (iy+3)
            ld c,a                  ; the first
            ld hl,(from)
            ld a,(bw)
            ld e,a
            ld d,0
.above:     bit 7,c
            jr z,.in
            add hl,de
            inc c
            dec ixh
            jr nz,.above
            ret
.in:        ld a,ROWS
            sub c
            ret z
            ret c
            cp ixh
            jr nc,.fits
            ld ixh,a
.fits:      ld a,(skipl)
            ld e,a
            add hl,de
            push hl
            ld l,c                  ; x 32
            ld h,d
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(atcol)
            ld e,a
            ld d,HIGH(BUF)
            add hl,de
            pop de
            ld a,(wide)
            ld c,a
            ld a,32
            sub c
            ld (gapd),a             ; from one row's end to the next one's start: in the table's picture ...
            ld a,(bw)
            sub c
            ld (gapm),a             ; ... and in the ball's
            ld (gaps),a
            ld a,(how)
            cp 2
            jp z,.shadow
            push hl                 ; what the ball leaves of the picture: a list for each size, four places in a byte
            ld hl,(from)
            ex de,hl
            or a
            sbc hl,de
            push hl                 ; (rows and bytes left out)
            ld a,(szi)
            cp BIG                      ; (two lists for that one: the last with the shadow)
            jr nz,.one
            ld e,a
            ld a,(how)
            cp 2
            ld a,e
            jr nc,.one
            inc a
.one:       add a,a
            ld e,a
            ld d,0
            ld hl,MATS
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(shift)
            ld e,(iy+6)
            inc a
            jr .m
.ml:        add hl,de
.m:         dec a
            jr nz,.ml
            pop de
            push de
            add hl,de
            ld b,h
            ld c,l
            ld hl,(from)
            pop de
            add hl,de
            ex de,hl
            pop hl
            ld a,(how)
            or a
            jr z,.front
            cp 3
            jp z,.full
            jp c,.behind
; on the rails: what its outline holds and no more
.rails:     ld a,i                  ; (two)
            sub 2
            ld i,a
            call c,tickm
            ld a,(wide)
            ld ixl,a
.rl:        ld a,(bc)
            cpl
            or a
            jr z,.rn                    ; (nothing of it here)
            ex de,hl
            and (hl)
            ex de,hl
            ld iyl,a
            ld a,(bc)
            and (hl)
            or iyl
            ld (hl),a
.rn:        inc hl
            inc de
            inc bc
            dec ixl
            jr nz,.rl
            call .gaps3
            dec ixh
            jr nz,.rails
            ret
.front:
            ld a,(gapd)
            ld (.gd0),a
            ld a,(gapm)
            or a
            ld a,.g0-.jr-1
            jr z,.whole
            xor a
.whole:     ld (.jr),a
            ld a,(wide)                 ; nine bytes each
            push hl
            ld l,a
            add a,a
            add a,a
            add a,a
            add a,l
            ld l,a
            ld a,LOW(.uend)
            sub l
            ld (.entry),a
            ld a,HIGH(.uend)
            sbc a,0
            ld (.entry+1),a
            pop hl
.row:
.entry      equ $+1
            jp 0
            REPT 6
            ld a,(bc)
            and (hl)
            ex de,hl
            or (hl)
            ex de,hl
            ld (hl),a
            inc hl
            inc de
            inc bc
            ENDR
.uend:
.jr         equ $+1
            jr .g0                      ; (or on: some of it is off the sides)
gapd        equ $+1
            ld a,0
            add a,l
            ld l,a
            jr nc,.g1
            inc h
.g1:
gaps        equ $+1
            ld a,0
            add a,e
            ld e,a
            jr nc,.g2
            inc d
.g2:
gapm        equ $+1
            ld a,0
            add a,c
            ld c,a
            jr nc,.g3
            inc b
.g3:        ld a,ixh
            rra
            call c,tickcode             ; (two rows: 770 T)
            dec ixh
            jr nz,.row
            ret
.g0:
.gd0        equ $+1
            ld a,0
            add a,l
            ld l,a
            jr nc,.g3
            inc h
            jr .g3
; what is seen of a shadow: its picture is as it looks on the bare floor, and elsewhere only the dots of bare floor change
.shadow:    call t3
            ld a,(gapd)
            ld (.gd),a
            ld a,(gapm)
            ld (.gm),a
            ld a,(T_FLOOR)
            ld (.fl),a
.srow:      ld a,(wide)
            ld b,a
.sb:        ld a,(hl)
.fl         equ $+1
            cp 0
            jr nz,.slow
            ld a,(de)
.sd:        ld (hl),a
            inc hl
            inc de
            djnz .sb
.gd         equ $+1
            ld a,0
            add a,l
            ld l,a
            jr nc,.g4
            inc h
.g4:
.gm         equ $+1
            ld a,0
            add a,e
            ld e,a
            jr nc,.g5
            inc d
.g5:        ld a,ixh
            and 3
            call z,tickcode
            dec ixh
            jr nz,.srow
            ret
.slow:      push hl
            ld h,HIGH(KEYF)
            ld l,a
            ld c,a
            ld a,(hl)                   ; 11 where there is anything but the bare floor
            cpl
            ld l,a
            ld a,(de)
            xor c
            and l
            xor c
            pop hl
            jr .sd
; all of it, on the rails: the ball's outline
.full:      ld a,(T_SHADE)
            ld (.fs),a
            ld e,a
            ld a,(T_FLOOR)
            ld (.ff),a
            xor e
            ld (.fx),a
.frow:      ld a,i                  ; (two)
            sub 2
            ld i,a
            call c,tickm
            ld a,(.fk)              ; (11 stays the floor: every second dot, the others in the next row)
            cpl
            ld (.fk),a
            ld a,(wide)
            ld ixl,a
.fb:        ld a,(bc)
            inc bc
.fk         equ $+1
            or $33
            ld e,a
            inc a
            jr z,.fn                    ; (nothing of it here)
            ld a,(hl)
.ff         equ $+1
            cp 0
            jr nz,.fslow
            ld a,e                      ; bare floor: 11 stays the floor, 00 the shadow
.fx         equ $+1
            and 0
.fs         equ $+1
            xor 0
.fw:        ld (hl),a
.fn:        inc hl
            dec ixl
            jr nz,.fb
            call .gaps3
            dec ixh
            jr nz,.frow
            ret
.fslow:     push bc
            push hl
            ld c,a
            ld h,HIGH(KEYF)
            ld l,a
            ld a,e
            or (hl)
            pop hl
            ld b,a
            ld a,(T_SHADE)
            xor c
            cpl
            or b
            cpl
            xor c
            pop bc
            jr .fw
.gaps3:     push bc
            ld b,0
            ld a,(gapd)
            ld c,a
            add hl,bc
            ld a,(gapm)
            ld c,a
            ex de,hl
            add hl,bc
            ex de,hl
            ex (sp),hl
            add hl,bc
            ld b,h
            ld c,l
            pop hl
            ret
.behind:    ld a,(T_FLOOR)
            ld (.bf),a
.brow:      ld a,i                  ; (two)
            sub 2
            ld i,a
            call c,tickm
            ld a,(wide)
            ld ixl,a
.bb:        ld a,(hl)
.bf         equ $+1
            cp 0
            jr nz,.bslow
            ld a,(bc)                   ; bare floor: as if nothing were in front
            and (hl)
            ex de,hl
            or (hl)
            ex de,hl
.bd:        ld (hl),a
            inc hl
            inc de
            inc bc
            dec ixl
            jp nz,.bb
            call .gaps3
            dec ixh
            jr nz,.brow
            ret
.bslow:     ld a,(bc)
            inc a
            jr z,.bskip                 ; (nothing of the ball here)
            dec a
            push hl
            ld l,(hl)
            ld h,HIGH(KEYF)
            or (hl)
            cpl
            or a
            jr z,.bnone                 ; (all of it covered)
            ld h,a                      ; 11 where the ball shows
            ld a,(de)
            xor l
            and h
            xor l
            pop hl
            jr .bd
.bnone:     pop hl
.bskip:     ld a,(hl)
            jr .bd

; ================================================================ keys and joystick 1
; held: 0 left flipper (Z, fire), 1 right flipper (M, arm), 2 plunger (SPACE, down), 3, 4 and 5 bump the table left, right, up (, . and L)
; Directions come from port $2C only, and the buttons never do: there both look alike (a real VZ300 showed it).
controls:   call t1
            ld e,0
            ld a,($68FB)
            bit 4,a                 ; Z
            jr nz,.k1
            set 0,e
.k1:        ld a,($68EF)
            bit 5,a                 ; M
            jr nz,.k2
            set 1,e
.k2:        bit 4,a                 ; SPACE
            jr nz,.k3
            set 2,e
.k3:        bit 3,a                 ; ,
            jr nz,.k4
            set 3,e
.k4:        bit 1,a                 ; .
            jr nz,.k5
            set 4,e
.k5:        ld a,($687F)
            bit 1,a                 ; L
            jr nz,.k8
            set 5,e
.k8:        call t1
            ld a,(joyok)
            or a
            jr z,.k7
            in a,($2C)
            cpl
            and 15
            add a,a                 ; down 2 -> 4, left 4 -> 8, right 8 -> 16
            bit 1,a
            jr z,.k9
            xor $22                 ; up 1 -> 32
.k9:
            or e
            ld e,a
            in a,($2E)              ; fire
            bit 4,a
            jr nz,.k6
            set 0,e
.k6:        in a,($2D)              ; arm
            bit 4,a
            jr nz,.k7
            set 1,e
.k7:        call t1
            ld a,(was)
            cpl
            and e
            ld (real),a
            ld a,e
            ld (was),a
set_held:   ld a,(held)
            cpl
            and e
            ld (pressed),a
            ld a,e
            ld (held),a
            ret

            include "sound.asm"
            include "kit.asm"
            include "card.asm"
            include "load.asm"
            include "../build/data.inc"
r_tick      equ t2
dead:       ld hl,VRAM              ; the card has gone, or the file is not the one this belongs to: stripes
            ld bc,2048
.l:         ld (hl),$0F
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            jr $

objp:       dw 0
rdest:      dw BUF
fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
pend:       db 0
idle:       dw 0
savesp:     dw 0
demo:       db 1
demot:      dw 0
fmode:      db 0                    ; what front.asm is to begin with
jackp:      db 0
bk_num:     db 0                    ; the book of scores: its number, the copy to be written over next (front.asm)
bk_next:    db 255
booked:     db 0                    ; the scores have been read
high_:      db 0
how:        db 0
szi:        db 0
shift:      db 0
cssnow:     db 0                    ; (the player's, reel.asm): the colours shown;  once a picture;  what is written on it;  the scores may be;  drawn and shown;  wait for it
rhook:      dw nohook
rmark:      db 0
rlw:        db 0
rseen:      db 0
rforce:     db 0
sndon:      db 0                    ; (sound.asm)
layers:     ds 16
turn:       db 0
rot:        db 0
ptimer:     db 50
seed:       db 77
colp:       db HIGH(RTAB)
step1:      dw 0
page1:      db HIGH(RTAB)
step2:      dw 0
page2:      db HIGH(RTAB)
state:      db 0                    ; 0 at the plunger, 1 in play, 2 on the cart track, 3 over
want:       db 0                    ; which table, and which is loaded
loaded:     db $FF
fresh:      db 1                    ; nothing played yet: another table can be chosen
which:      db 0
px_f:       db 0                    ; the ball; a byte of fraction before x and y
px:         dw 0
py_f:       db 0
py:         dw 0
pz:         dw 0
vx:         dw 0
vy:         dw 0
nx:         db 0
ny:         db 0
dist:       dw 0
frx:        db 0
fry:        db 0
qxb:        db 0
qyb:        db 0
el:         db 0
hit:        db 0
sxh:        dw 0
syh:        dw 0
flipl:      db 0,0
flipr:      db 0,0
fpos:       db 0
fup:        db 0
half:       db 0
pace:       db 1
stand:      db 0
pull:       db 0
kick_:      db 0                    ; the plunger just let go: which picture of that is next
saver:      db 0
tilted:     db 0
nudged:     db 0
still:      db 0
stillx:     dw 0
stilly:     dw 0
clear:      db 0                    ; how far the nearest wall is (128 = a unit), by the last look at the map
ridep:      db 0
overt:      db 0
zoom:       db 16                   ; 16 the whole table, 15 to 1 closing in, 0 near
way:        db 0
camx:       dw 0
camy:       dw 0
unitn:      dw 0
idle_:      dw 0
held:       db 0
pressed:    db 0
real:       db 0
was:        db $FF
botl:       db 0
botr:       db 0
botw:       db 40
msg:        dw 0
msgt:       db 0
balls:      db 3
digits:     ds 9                    ; the score, then pictures that came late (for tests)
pjob:       db 0
qx:         dw 0
qy:         dw 0
far:        db 0
pers:       db 0
dotx:       db 0
doty:       db 0
bw:         db 0
from:       dw 0
skipl:      db 0
atcol:      db 0
wide:       db 0
unith:      db 0
cvx:        dw 0                    ; how fast the camera is going
cvy:        dw 0
turnp:      db 0                    ; which phase;  what the row says
alive_:     db 0
filmcue:    db 0,0                  ; with so many pictures of the film left: this sound
filmn:      db 0                    ; pictures left of the film, the one now, and what comes after: 1 a new table
filmu:      dw 0
filmend:    db 0
flash:      db 0
frz:        db 0                    ; the storm: threefold points, other colours
tick:       db 0
mult:       db 1
hold:       db 0
nocatch:    db 0
magt:       db 0
fl_x:       dw 0
fl_y:       dw 0
ridea:      dw 0
riden:      db 0
ridetype:   db 0
ridev:      dw 0,0
shown:      dw 0                    ; the panel's words: which, and how far
shpos:      db 0
escapes:    db 0                    ; (for the tests)
digshown:   ds 6
last:       dw 0
back:       dw 0
codeend:
            assert codeend <= SQ
