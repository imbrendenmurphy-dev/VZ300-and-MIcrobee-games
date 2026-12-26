; =====================================================================
;  PLUMMET: a marble, a very long way down.   VZ300/VZ200 + BennVenn SD loader with 128K
;
;  The course was ray traced from every place on the camera's rail, and 16 times over where machinery is in view.  Each turn we
;  ask the card for the picture that belongs to where the marble is, draw the marble into it, and show it: 25 a second.
;
;  boot.asm loads this at $4000 (RAM bank 1).  card.asm, load.asm: the card (V-MAX, THE CHAMBER).  build.py makes the tables.
;  Lengths: 512 = one marble radius (words).  Speeds: 655 = one radius a second; a picture is 4 steps of 1/100 s.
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
GENBLIT     equ $8000
GENREAD     equ $9000
BUF         equ $9800               ; one picture, 2K
CAMR        equ BUF+1792            ; its camera: see build.py
BCOLS       equ CAMR+14             ; how big the marble is in it
BROWS       equ CAMR+15
BVIEW       equ CAMR+16
BTOP        equ CAMR+17
BPIC        equ CAMR+18
BTOPZ       equ CAMR+20
BROW        equ CAMR+22
BALL        equ CAMR+24
BTWICE      equ CAMR+26
BHIGH       equ CAMR+27
BSHADE      equ CAMR+28
BSROWS      equ CAMR+30
BPOS        equ CAMR+32
BGROUND     equ CAMR+76             ; its shadow on the floor it stands on
DATA        equ $A000               ; 18K of tables from the file
EXTS        equ $E800
; the head of a section's tables (build.py)
H_NSAFE     equ DATA+2              ; how many safe floors
H_NEXT      equ DATA+3              ; its way out is a pipe: 1 to the next section, 2 to the next course.  0: home
H_EXITX     equ DATA+4
H_EXITY     equ DATA+6
H_NB        equ DATA+8              ; beetles
H_FLAIL     equ DATA+9              ; which of them are flails: a bit each
H_FILM      equ DATA+10             ; its first picture
H_REACH     equ DATA+12             ; how near the middle of the way out is near enough
H_ECAM      equ DATA+14             ; the camera's place when the marble goes into the pipe
H_SAFE      equ DATA+16             ; x, y, z, camera
H_BZ        equ DATA+72             ; the beetles' floors (and the flails')
H_BEET      equ DATA+80             ; x, y in each phase, for each: four at most
PHASEL      equ DATA+336
H_FILMH     equ DATA+368            ; its first picture's highest byte
H_BIG       equ DATA+370            ; the close-up marble's pictures (0: none)
H_ANTI      equ DATA+369            ; 1: slopes pull up
H_HINT      equ DATA+384            ; where across, letters
STAMP       equ $FC00               ; the close-up marble, four turns x four places in a byte, 64 bytes each: stamps makes them
HIPROG        equ $F800               ; a second piece of the program (over.asm), above the list of the file's pieces
BELT_       equ 110
BELTV       equ 23                  ; x 256 / 655: as fast as a belt carries
BOING_      equ 14700
FLYOFF      equ 650                 ; half as much again as gravity takes off in a step: the floor falls away quicker than we would
PUSH_       equ 170                 ; what the user settled on
DIAG_       equ 120
SLOPE_      equ 122
GRAV_       equ 406
BREAK_      equ -17695
DRAG_       equ 6
ROWS        equ 56
FEEL        equ 486                 ; .95: how near a wall the marble's middle comes
STEP_       equ 410                 ; .8: anything higher than this is a wall
STEP2_      equ 640
FASTEST     equ 19660               ; 30 radii a second

            org $4000
            dw IDENT
r_sdhc:     db 0
joyok:      db 0
            di
            im 1
            ld sp,STACK
            call snd_reset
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
.found:     call frame_page
            call load_over
            call sc_load
            ld a,$FF
            ld (cursec),a

; ================================================================ the title and the demonstration by turns; fire starts a game
attract:    xor a
            call colours
            call title
            jr c,choice
            ld a,(democ)            ; before every other demonstration: what the floors are made of
            rra
            jr c,.demo
            call guide
            jr c,choice
.demo:
            ld a,1
            ld (demo),a
            ld hl,democ             ; the six courses by turns
            ld a,(hl)
            ld (course),a
            inc a
            cp 6
            jr c,.d
            xor a
.d:         ld (hl),a
            call play
            jr nc,attract
choice:     call choose
            jr nc,attract
            ld hl,0
            ld (total),hl
            ld a,(pick)
            ld (first),a
game:       xor a
            ld (demo),a
            ld a,(pick)
            ld (course),a
            call play
            ld a,(course)
            ld hl,first
            cp 6
            jr nc,.home             ; (C from play does not matter there)
            ld (pick),a
            ld (hl),9               ; begun again: no time for all six
            jr c,.go
.home:      jr attract
.go:        ld a,(leave)
            or a
            jr nz,game
            jr attract

; One run.  C = fire was pressed (in the demo, or after the end).
play:       call joytest
            ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            ld a,$FF
            ld (held),a
            call new_clock
            ld a,(upmode)
            ld (upnow),a
            ld a,(demo)
            or a
            jr z,.ours
            ld a,5                  ; the demonstration was recorded this way
            ld (upnow),a
.ours:      ld a,(course)
            ld b,a
            add a,a
            add a,b
            ld hl,skip              ; (tests begin further on)
            add a,(hl)
            ld hl,cursec
            cp (hl)
            jr z,.rewind
            call load_section
            jr .enter
.rewind:    call rest_phase         ; the machinery starts from the beginning
            ld a,(phase)
            or a
            jr z,.enter
            call next_phase
            jr .rewind
.enter:     call stamps
            call come_back
            ld hl,LOG               ; what the demonstration does in this section
            ld (logp),hl
            xor a
            ld (logn),a
            ld (secage),a
            ld (ticks),a            ; (so that a section always runs the same way)
            ld (px_f),a
            ld (py_f),a
            ld (onkind),a
            ld (boinged),a
            ld (pressed),a
            call plan
            call ask
.frame:     call read_end
            jr nc,.good
            ld hl,errors
            inc (hl)
            call ask                ; a bad read: ask again
            jr .frame
.good:      call draw_marble
            call drops
            call words
            call update
            jr c,.leave
            ld a,(over)
            cp 6
            jr z,.pipe
            call plan
            call ask
            call present
            call panel
            jr .frame
.pipe:      call present
            ld a,(H_NEXT)
            dec a
            jr z,.ride
            ld a,(demo)             ; a course is done
            or a
            ret nz
            call course_done
.ride:      call pipe
            jr .enter
.leave:     call present
            ld a,(leave)
            rra
            ret

ask:        ld a,(unith)
            ld hl,(unitn)
            jp read_begin

; ================================================================ where the camera is -> which picture
plan:       ld hl,(camn)
            add hl,hl
            ld de,INDEX
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            bit 7,h
            jr z,.still
            res 7,h
            ld a,(phase)
            ld e,a
            ld d,0
            add hl,de
.still:     ld de,(H_FILM)
            add hl,de
            ld (unitn),hl
            ld a,(H_FILMH)
            adc a,0
            ld (unith),a
            ret

; The camera goes after the marble: a quarter of the way each picture, five places at most
follow:     ld hl,(vx)              ; it looks a little ahead: an eighth of the speed
            call eighth
            ld de,(px)
            add hl,de
            ld b,h
            ld hl,(vy)
            call eighth
            ld de,(py)
            add hl,de
            ld d,b
            ld e,h
            call camspot
            ret c
            ld de,(camn)
            or a
            sbc hl,de
            ret z
            bit 7,h
            jr nz,.back
            ld a,h
            or a
            ld a,5
            jr nz,.fw
            ld a,l
            cp 3
            ret c                   ; near enough
            srl a
            srl a
            jr nz,.f1
            inc a
.f1:        cp 6
            jr c,.fw
            ld a,5
.fw:        ld l,a
            ld h,0
            jr .add
.back:      ld a,h
            inc a
            ld a,5
            jr nz,.bw
            ld a,l
            neg
            cp 3
            ret c
            srl a
            srl a
            jr nz,.b1
            inc a
.b1:        cp 6
            jr c,.bw
            ld a,5
.bw:        neg
            ld l,a
            ld h,$FF
.add:       add hl,de
            ld (camn),hl
            ret
eighth:     sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            ret

; D, E = high bytes of a place on the course -> HL = the camera's place for it (a map of spots 2 radii wide).  C = outside
camspot:    ld a,d
            srl a
            srl a
            cp 32
            ccf
            ret c
            ld l,a
            ld a,e
            srl a
            srl a
            cp 42
            ccf
            ret c
            rrca
            rrca
            rrca
            ld h,a
            and $E0
            or l
            ld l,a
            ld a,h
            and 7
            ld h,a
            ld de,CAMT
            add hl,de
            ld l,(hl)
            ld h,0
            add hl,hl
            or a
            ret

; D, E = high bytes of a place on the course (half radii) -> HL = its number in the maps of spots.  C = outside
spot:       ld a,e
            srl a
            cp 84
            ccf
            ret c
            ld h,0
            rra                     ; row x 64 + column
            rr h
            rra
            rr h
            and 31
            ld l,h
            ld h,a
            ld a,d
            srl a
            cp 64
            ccf
            ret c
            or l
            ld l,a
            or a
            ret

; ================================================================ the rules
update:     call controls
            call tuning
            ld hl,ticks
            inc (hl)
            ld hl,secage
            inc (hl)
            jr nz,.age
            dec (hl)
.age:       ld a,(over)
            or a
            jp nz,.over
            ld a,(demo)
            or a
            jr z,.ours
            ld a,(pressed)
            and 16
            jp nz,.start
            call replay
            jp c,.quit
            jr .go
.ours:      ld a,(held)
            ld (stick),a
            ld a,(H_NEXT)
            or a
            jr nz,.nh
            ld a,(secage)           ; home: fire ends it, after a while
            cp 90
            jr c,.nh
            ld a,(pressed)
            and 16
            jp nz,.quit
.nh:
            ld a,(restart)
            or a
            jp nz,.start
.go:        ld a,(H_NEXT)
            or a
            jr z,.time              ; home: no clock any more
            ld hl,(clock)
            dec hl
            ld (clock),hl
            ld a,h
            or l
            jr nz,.more
            ld a,4
            jp .end
.more:      ld a,h                  ; 20 seconds left, and 10: an alarm.  From then on a tick each second
            cp 2
            jr nc,.time
            inc l
            ld a,14
            jr z,.warn
            ld a,h
            or a
            jr nz,.time
            ld hl,tock
            dec (hl)
            jp p,.time
            ld (hl),24
            ld a,15
.warn:      call sfx
.time:      call machinery
            call push
            ld b,4
.step:      push bc
            call step
            pop bc
            ld a,(over)
            or a
            jr nz,.ended
            djnz .step
            call beetles
            call wear
            call safe_floor
            call way_out
            call follow
            ld a,(pz+1)             ; far below everything?
            cp -6*2 & 255
            jp p,.still0
            ld a,1
.end:       ld (over),a
            jr .ended
.still0:    ld a,(over)             ; home, or into a pipe?
            or a
            jr z,.still
.ended:     ld a,(over)
            add a,5                 ; 6 lost, 7 smashed, 8 home, 9 out of time
            call sfx
            xor a
            ld (otime),a
            ld a,(over)
.still:     or a
            ret
.over:      ld hl,otime
            inc (hl)
            cp 5
            jr z,.swallow
            cp 3
            jr nc,.finish
            ld hl,(clock)           ; lost or smashed: the clock runs on, and it comes back
            ld a,h
            or a
            jr nz,.tk
            ld a,l
            cp 2
            jr c,.tk2
.tk:        dec hl
            ld (clock),hl
.tk2:       call machinery
            ld a,(otime)
            cp 22
            jr c,.still
            ld a,(demo)
            or a
            jr nz,.quit
            call come_back
            or a
            ret
.finish:    call machinery
            ld a,(demo)
            or a
            ld a,(otime)
            jr z,.wait
            cp 60
            jr nc,.quit
.wait:      cp 252
            jr nc,.quit
            cp 15
            jr c,.still
            ld a,(restart)
            or a
            jr nz,.start
            ld a,(pressed)
            and 16
            jr z,.still
.start:     ld a,1
            ld (leave),a
            scf
            ret
.quit:      xor a
            ld (leave),a
            scf
            ret

; Into the pipe: the marble is drawn to its middle, and the camera to where the ride begins (over = 6)
.swallow:   call machinery
            ld hl,(H_EXITX)
            ld de,(px)
            call .near
            ld (px),hl
            ld hl,(H_EXITY)
            ld de,(py)
            call .near
            ld (py),hl
            ld hl,(H_ECAM)
            ld de,(camn)
            or a
            sbc hl,de
            jr z,.there
            ld bc,1
            bit 7,h
            jr z,.fwd
            call neghl
            ld bc,-1
.fwd:       ld a,l                  ; one place a picture, three when it is far
            cp 8
            ld h,b
            ld l,c
            jr c,.one
            add hl,bc
            add hl,bc
.one:       add hl,de
            ld (camn),hl
            or a
            ret
.there:     ld a,(otime)
            cp 10
            ccf
            ret nc
            ld a,6
            ld (over),a
            or a
            ret
.near:      or a                    ; DE + (HL - DE) / 4
            sbc hl,de
            sra h
            rr l
            sra h
            rr l
            add hl,de
            ret

; The demonstration's stick: how many pictures, which way; 0 ends it.  C = over
replay:     ld hl,logn
            ld a,(hl)
            or a
            jr nz,.on
            ld hl,(logp)
            ld a,(hl)
            or a
            scf
            ret z
            ld (logn),a
            inc hl
            ld a,(hl)
            ld (stick),a
            inc hl
            ld (logp),hl
            ld hl,logn
.on:        dec (hl)
            or a
            ret

; To the last safe floor
come_back:  ld a,(safen)
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,H_SAFE
            add hl,de
            ld de,px
            ldi
            ldi
            inc de
            ldi
            ldi
            ldi
            ldi
            ld a,(px+1)             ; the camera goes straight there
            ld d,a
            ld a,(py+1)
            ld e,a
            call camspot
            ld (camn),hl
            ld hl,vx
            ld b,7
            xor a
            ld (over),a
.z:         ld (hl),a
            inc hl
            djnz .z
            ld a,1
            jp sfx

; On a floor beyond the next safe place?  Then that is where we come back to
safe_floor: ld a,(air)
            or a
            ret nz
            ld a,(safen)
            inc a
            ld c,a
            ld a,(H_NSAFE)
            cp c
            ret z
            ret c
            ld a,c
            add a,a
            add a,a
            add a,a
            add a,6
            ld e,a
            ld d,0
            ld hl,H_SAFE
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld hl,(camn)
            or a
            sbc hl,de
            ret c
            ld a,c
            ld (safen),a
            ret

; At the middle of the way out?
way_out:    ld a,(air)
            or a
            ret nz
            ld hl,(px)
            ld de,(H_EXITX)
            call .far
            ret nc
            ld hl,(py)
            ld de,(H_EXITY)
            call .far
            ret nc
            ld a,5                  ; into the pipe
            ld (over),a
            ret
.far:       or a                    ; C = near enough
            sbc hl,de
            bit 7,h
            call nz,neghl
            ld de,(H_REACH)
            or a
            sbc hl,de
            ret

; The beetles are in the pictures; here they only shove: not before they touch, and not twice in a second
beetles:    ld hl,mercy
            ld a,(hl)
            or a
            jr z,.any
            dec (hl)
            ret
.any:       ld a,(H_NB)
            or a
            ret z
            ld b,a
            ld a,(H_FLAIL)
            ld (flails),a
            ld hl,H_BZ
            ld (bzp),hl
            ld a,(phase)
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,H_BEET
            add hl,de
.b:         push bc
            push hl
            pop ix
            ld de,64
            add hl,de
            push hl
            call .one
            ld hl,flails
            srl (hl)
            pop hl
            pop bc
            djnz .b
            ret
.one:       ld hl,(bzp)
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (bzp),hl
            ld hl,(pz)
            or a
            sbc hl,de
            ld a,h
            add a,2
            cp 6                    ; over it, or far below
            ret nc
            ld e,(ix+0)
            ld d,(ix+1)
            ld hl,(px)
            or a
            sbc hl,de
            push hl
            bit 7,h
            call nz,neghl
            ld b,h
            ld c,l
            ld e,(ix+2)
            ld d,(ix+3)
            ld hl,(py)
            or a
            sbc hl,de
            push hl
            bit 7,h
            call nz,neghl
            add hl,bc
            ld de,1600              ; 3.1 straight on, 2.2 round the corner
            ld a,(flails)
            rra
            jr nc,.bug
            ld de,1790              ; a flail is as wide as 3.5, and it bats
.bug:       or a
            sbc hl,de
            pop de
            pop hl
            ret nc
            ld a,16
            ld (mercy),a
            call .off               ; away from it
            ld (vx),hl
            ex de,hl
            call .off
            ld (vy),hl
            ld a,(sfxp+1)           ; a knock that still sounds is let finish
            or a
            ld a,4
            jp z,sfx
            ld hl,sfxpri
            cp (hl)
            jp nz,sfx
            ret
.off:       ld b,h                  ; x 4: at most 12 radii a second; a flail x 5
            ld c,l
            add hl,hl
            add hl,hl
            ld a,(flails)
            rra
            ret nc
            add hl,bc
            ret

; What the machinery changes in the maps, going on to the next phase
next_phase: ld a,(phase)
            inc a
            and 15
            ld (phase),a
            add a,a
            ld e,a
            ld d,0
            ld hl,PHASEL
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(hl)               ; how many pairs now, how many with the next picture
            inc hl
            ld b,(hl)
            inc hl
            push af
            ld a,b
            ld (restn),a
            pop af
            call change
            ld (restp),hl
            ret
rest_phase: ld a,(restn)
            or a
            ret z
            ld b,a
            xor a
            ld (restn),a
            ld a,b
            ld hl,(restp)
; A pairs from HL on: two places, two bytes for them.  (Interrupts are off: the stack pointer is free to read with)
change:     ld (.sp+1),sp
            ld sp,hl
.l:         pop hl
            pop de
            pop bc
            ld (hl),c
            ex de,hl
            ld (hl),b
            dec a
            jp nz,.l
            ld hl,0
            add hl,sp
.sp:        ld sp,0
            ret
; every picture
machinery:  ld a,(ticks)
            rra
            jr c,rest_phase
            jr next_phase

; ---------------------------------------------------------------- the stick -> a push along each side of the course
; SCREEN: up is up the screen, so a course's side is a diagonal.  SLOPE: the stick turned an eighth: right is down to the right.
push:       ld a,(stick)
            ld c,a
            ld de,0                 ; D along x, E along y
            ld a,(upnow)
            cp 5
            jr nz,.slope
            bit 0,c
            jr z,.s1
            dec d
            dec e
.s1:        bit 1,c
            jr z,.s2
            inc d
            inc e
.s2:        bit 2,c
            jr z,.s3
            dec d
            inc e
.s3:        bit 3,c
            jr z,.set
            inc d
            dec e
            jr .set
.slope:     bit 0,c
            jr z,.t1
            dec e
.t1:        bit 1,c
            jr z,.t2
            inc e
.t2:        bit 2,c
            jr z,.t3
            dec d
.t3:        bit 3,c
            jr z,.t4
            inc d
.t4:        ld a,d                  ; one way alone is a full push
            or a
            jr nz,.t5
            sla e
.t5:        ld a,e
            or a
            jr nz,.set
            sla d
.set:       ld a,d
            call .one
            ld (ax),hl
            ld a,e
            call .one
            ld (ay),hl
            ld a,(onkind)           ; ice: hardly any hold
            cp 3
            ret nz
            call .soft
            ld (ay),hl
            ld hl,(ax)
            call .soft
            ld (ax),hl
            ret
.soft:      sra h
            rr l
            sra h
            rr l
            ret
.one:       ld hl,0
            or a
            ret z
            ld b,a
            bit 0,a
            ld hl,PUSH_
            jr z,.full
            ld hl,DIAG_
.full:      bit 7,b
            ret z
neghl:      xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
            ret
; ---------------------------------------------------------------- once a picture: what rolling takes off the speed
wear:       ld a,(air)
            or a
            ret nz
            ld hl,drags             ; by what the floor is made of
            ld a,(onkind)
            add a,l
            ld l,a
            jr nc,.h
            inc h
.h:         ld c,(hl)
            ld a,(stick)            ; fire is a brake
            and 16
            jr z,.nb
            ld a,c
            add a,44
            ld c,a
.nb:        ld hl,(vx)
            call .one
            ld (vx),hl
            ld hl,(vy)
            call .one
            ld (vy),hl
            ret
.one:       push hl                 ; - speed x C / 256, and a little more, but never past 0
            ld a,c
            call mul
            bit 7,h
            jr nz,.neg
            ld de,12
            add hl,de
            ex de,hl
            pop hl
            or a
            sbc hl,de
            ret nc
            ld hl,0
            ret
.neg:       ld de,-12
            add hl,de
            ex de,hl
            pop hl
            or a
            sbc hl,de
            bit 7,h
            ret nz
            ld hl,0
            ret

drags:      db DRAG_,22,58,1,DRAG_,DRAG_,DRAG_,DRAG_,DRAG_
; ---------------------------------------------------------------- the floor under DE = x, HL = y -> HL = its height
; A cell is a height, and for each direction one of 15 curves (CURVES: 48 heights and 48 slopes across a cell).  Leaves the cell in
; (gptr), its curves in (gkind), and where in them we are in (gpx), (gpy)
ground:     ld b,HIGH(DIV6)
            ld c,d
            ld a,(bc)
            ld (gcx),a
            ld c,h
            ld a,(bc)
            ld (gcy),a
            push hl
            rrca
            rrca
            rrca
            ld h,a
            and $E0
            ld l,a
            ld a,(gcx)
            or l
            ld l,a
            ld a,h
            and 3
            add a,HIGH(CELLS)
            ld h,a
            ld c,(hl)               ; quarters of a radius
            set 3,h
            res 2,h                 ; (CELLS is at $xx400, CELLK at $xx800, CELLM at $xxC00)
            ld a,(hl)
            ld (gptr),hl
            ld (gkind),a
            or a
            jr nz,.curved
            pop hl
            sra c
            ld h,c
            rra                     ; (A was 0)
            ld l,a
            ret
.curved:    pop hl
            push bc
            push hl
            ld b,a
            and $F0
            rrca
            rrca
            rrca
            rrca
            rrca                    ; the curve's number: bit 7 its lowest bit, below that the rest
            call .at
            ld (gpx),hl
            pop de
            ld c,(hl)
            push bc
            ld a,b
            and 15
            rrca
            call .at
            ld (gpy),hl
            pop bc
            ld a,(hl)
            add a,c                 ; 32nds of a radius
            pop bc
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ex de,hl
            sra c
            ld h,c
            ld a,0
            rra
            ld l,a
            add hl,de
            ret
; DE = a place, A = a curve -> HL = where in the table
.at:        ld (.n+1),a
            ld h,HIGH(REM6)
            ld l,d
            ld a,e
            rlca
            rlca
            rlca
            and 7
            ld e,a
            ld a,(hl)
            add a,a
            add a,a
            add a,a
            or e
            ld e,a                  ; 0-47
.n:         ld a,0
            ld d,a
            and $80
            or e
            ld l,a
            ld a,d
            and 7
            add a,HIGH(CURVES)
            ld h,a
            ret

; The slopes at the place ground has just looked at -> (slx), (sly) = halves of the push they give; HL = how fast that floor takes us up
slopes:     ld a,(gkind)
            or a
            ld hl,0
            ld (slx),hl
            ret z
            ld hl,(gpx)
            set 6,l
            ld a,(hl)
            ld (slx),a
            or a
            ld hl,0
            jr z,.nx
            ld hl,(vx)
            call short
.nx:        push hl
            ld hl,(gpy)
            set 6,l
            ld a,(hl)
            ld (sly),a
            or a
            ld hl,0
            jr z,.ny
            ld hl,(vy)
            call short
.ny:        pop de
            add hl,de
            call neghl
            ld a,h                  ; 24 radii a second is enough
            or a
            jp m,.m
            cp 31
            jr c,.c
            ld h,31
            jr .c
.m:         cp -31 & 255
            jr nc,.c
            ld h,-31 & 255
.c:         add hl,hl
            ld a,(H_ANTI)
            or a
            ret z
            ld a,(slx)              ; upside down: they pull the other way
            neg
            ld (slx),a
            ld a,(sly)
            neg
            ld (sly),a
            ret

; HL = (HL, signed) x (A, signed) / 256, from HL's upper byte, rounded: quick when that is small
short:      ld c,h
            xor h
            push af
            xor h
            jp p,.a
            neg
.a:         ld e,a
            ld d,0
            ld a,l                  ; round
            add a,a
            ld a,c
            adc a,d
            jp p,.b
            neg
.b:         ld h,d
            ld l,d
.l:         srl a
            jr nc,.n
            add hl,de
.n:         sla e
            rl d
            or a
            jr nz,.l
            pop af
            ret p
            jp neghl

; ---------------------------------------------------------------- 1/100 second
step:       ld de,(px)
            ld hl,(py)
            call ground
            ld (gz),hl
            ld hl,(gptr)
            set 2,h
            ld a,(hl)               ; what it is made of
            ld (onkind),a
            ld a,(air)
            or a
            jp nz,.inair
            ; ---- rolling: does the floor fall away quicker than we would?
            call slopes
            ld (vzf),hl
            ex de,hl
            ld hl,(vz)
            or a
            sbc hl,de
            jp m,.hold
            ld de,FLYOFF
            or a
            sbc hl,de
            jr nc,.off
.hold:      ld hl,(pz)
            ld de,(gz)
            or a
            sbc hl,de
            jp m,.up
            ld a,h
            or a
            jr nz,.off
            ld a,(gkind)
            or a
            ld a,l
            jr nz,.steep
            cp 62
            jr nc,.off
            jr .floor
.steep:     cp 230
            jr nc,.off
            jr .floor
.off:       ld a,1
            ld (air),a
            jp .fly
.up:        ld a,h                  ; the floor is coming up: with it, but not at once
            cp $FF
            jr nz,.lift
            ld a,l
            cp 256-179
            jr nc,.floor
.lift:      ld hl,(pz)
            ld de,179
            add hl,de
            jr .put
.floor:     ld hl,(gz)
.put:       ld (pz),hl
            ld hl,(vzf)
            ld (vz),hl
            jp .roll
            ; ---- in the air
.inair:     ld hl,(pz)
            ld de,(gz)
            or a
            sbc hl,de
            jp m,.under
            ld a,(vz+1)             ; going up?
            or a
            jp m,.down
            ld a,(vz)
            ld b,a
            ld a,(vz+1)
            or b
            jp nz,.fly
.down:      ld a,h
            or a
            jp nz,.fly
            ld a,l
            cp 62
            jp nc,.fly
            jr .down1
.under:     ld a,h
            cp -4 & 255
            jp c,.fly
            cp $FF
            jr nz,.lift1
            ld a,l
            cp 256-179
            jr nc,.down1
.lift1:     ld hl,(pz)
            ld de,179
            add hl,de
            jr .put1
.down1:     ld hl,(gz)
.put1:      ld (pz),hl
            ; ---- down on a floor
            call slopes
            ld (vzf),hl
            ex de,hl
            ld a,(onkind)
            dec a
            jp z,.splash
            dec a
            jp z,.squelch
            cp 6
            jp z,.boing
            ld hl,(vz)              ; how hard, against that floor
            or a
            sbc hl,de
            jp p,.quietly
            ex de,hl
            ld hl,-(BREAK_)
            add hl,de
            jp nc,.smash
            ld hl,1300
            add hl,de
            jr c,.quietly
            ld hl,3930
            add hl,de
            ld a,10                 ; a tick
            jr c,.tick
            ld hl,10500             ; a good fall: a chink, and it bounces a little
            add hl,de
            ld a,3
            jr c,.chink
            ld a,5
.chink:     call sfx
            ex de,hl
            call neghl
            srl h
            rr l
            srl h
            rr l
            ld de,(vzf)
            add hl,de
            ld (vz),hl
            ld a,1
            ld (air),a
            jr .roll1
.splash:    ld hl,(vz)
            ld de,2000
            add hl,de
            jr c,.quietly
            ld a,11
            jr .tick
.squelch:   ld hl,(vx)
            call eighth
            add hl,hl
            ld (vx),hl
            ld hl,(vy)
            call eighth
            add hl,hl
            ld (vy),hl
            ld a,12
.tick:      call sfx
.quietly:   ld hl,(vzf)
            ld (vz),hl
            jr .roll
.boing:     ld hl,BOING_
            ld (vz),hl
            ld a,1
            ld (air),a
            ld (boinged),a
            ld a,13
            call sfx
            jp .fly
.roll:      ld a,(onkind)
            cp 8
            jr z,.boing
            xor a
            ld (air),a
            ld (boinged),a
.roll1:     ld a,(slx)
            ld hl,(ax)
            call .slope
            ld de,(vx)
            add hl,de
            call .limit
            ld (vx),hl
            ld a,(sly)
            ld hl,(ay)
            call .slope
            ld de,(vy)
            add hl,de
            call .limit
            ld (vy),hl
            ld a,(onkind)           ; a belt?  4 to +x, 5 to -x, 6 to +y, 7 to -y
            sub 4
            jr c,.nobelt
            cp 4
            jr nc,.nobelt
            ld hl,vx
            bit 1,a
            jr z,.bx
            ld hl,vy
.bx:        ld e,(hl)
            inc hl
            ld d,(hl)
            push hl
            rra
            ld a,d
            jr c,.back
            ld hl,BELT_
            or a
            jp m,.carry
            cp BELTV
            jr c,.carry
            jr .full
.back:      ld hl,-BELT_
            or a
            jp p,.carry
            cp -BELTV & 255
            jr nc,.carry
.full:      pop hl
            jr .nobelt
.carry:     add hl,de
            ex de,hl
            pop hl
            ld (hl),d
            dec hl
            ld (hl),e
.nobelt:    jp .move
.slope:     or a                    ; HL + A x 2
            ret z
            ld e,a
            rla
            sbc a,a
            ld d,a
            add hl,de
            add hl,de
            ret
.smash:     ld a,2
            ld (over),a
            ret
.fly:       ld hl,air
            ld a,(hl)
            inc a
            jr z,.many
            ld (hl),a
.many:      ld hl,(vz)
            ld de,GRAV_
            or a
            sbc hl,de
            ld a,h
            cp -115 & 255           ; 45 radii a second is as fast as it falls
            jr nc,.vz
            or a
            jp p,.vz
            ld h,-115 & 255
.vz:        ld (vz),hl
            ld a,h                  ; vz x 2 / 256
            rla
            sbc a,a
            ld d,a
            ld a,l
            rla
            ld a,h
            rla
            ld e,a
            ld hl,(pz)
            add hl,de
            ld (pz),hl
            ld de,(gz)
            or a
            sbc hl,de
            jp p,.steer
            ld a,h                  ; far below a pane that has come back: on down
            cp -4 & 255
            jr c,.move
            ld (pz),de
.steer:     ld a,(boinged)          ; off a bounce pad the stick still does something
            or a
            jr z,.move
            ld hl,(ax)
            sra h
            rr l
            ld de,(vx)
            add hl,de
            call .limit
            ld (vx),hl
            ld hl,(ay)
            sra h
            rr l
            ld de,(vy)
            add hl,de
            call .limit
            ld (vy),hl
.move:      ld hl,px-1
            ld de,(vx)
            call .add
            ld hl,py-1
            ld de,(vy)
            call .add
            ; ---- four feelers for walls, higher than we are, or than the floor that is just raising us
            ld de,(pz)
            ld hl,(gz)
            or a
            sbc hl,de
            jp m,.low
            ld a,h
            cp 4
            ret nc                  ; (well below a floor that came back: straight down)
            add hl,de
            ex de,hl
.low:       ld (wallz),de
            ld b,HIGH(REM6)         ; only where the edge of a cell is near enough to feel over it
            ld a,(px+1)
            ld c,a
            ld a,(bc)
            cp 4
            jr c,.w1
            ld hl,(px)
            ld de,FEEL
            add hl,de
            ex de,hl
            ld hl,(py)
            call wall
            jr c,.w1
            ld a,(gcx)
            call .edge
            ld de,-FEEL-1
            add hl,de
            ld (px),hl
            ld hl,vx
            call .hit
.w1:        ld b,HIGH(REM6)
            ld a,(px+1)
            ld c,a
            ld a,(bc)
            cp 2
            jr nc,.w2
            ld hl,(px)
            ld de,-FEEL
            add hl,de
            ex de,hl
            ld hl,(py)
            call wall
            jr c,.w2
            ld a,(gcx)
            inc a
            call .edge
            ld de,FEEL
            add hl,de
            ld (px),hl
            ld hl,vx
            call .hitb
.w2:        ld b,HIGH(REM6)
            ld a,(py+1)
            ld c,a
            ld a,(bc)
            cp 4
            jr c,.w3
            ld hl,(py)
            ld de,FEEL
            add hl,de
            ld de,(px)
            call wall
            jr c,.w3
            ld a,(gcy)
            call .edge
            ld de,-FEEL-1
            add hl,de
            ld (py),hl
            ld hl,vy
            call .hit
.w3:        ld b,HIGH(REM6)
            ld a,(py+1)
            ld c,a
            ld a,(bc)
            cp 2
            ret nc
            ld hl,(py)
            ld de,-FEEL
            add hl,de
            ld de,(px)
            call wall
            ret c
            ld a,(gcy)
            inc a
            call .edge
            ld de,FEEL
            add hl,de
            ld (py),hl
            ld hl,vy
.hitb:      inc hl                  ; a wall on the low side: only if we go that way
            bit 7,(hl)
            ret z
            jr .turn
.hit:       inc hl
            bit 7,(hl)
            ret nz
.turn:      ld d,(hl)               ; back at three eighths of the speed
            dec hl
            ld e,(hl)
            push hl
            ex de,hl
            call neghl
            sra h
            rr l
            sra h
            rr l
            ld d,h
            ld e,l
            sra d
            rr e
            add hl,de
            ex de,hl
            pop hl
            ld (hl),e
            inc hl
            ld (hl),d
            ld a,d
            or a
            jp p,.p
            cpl
.p:         cp 4                    ; hard enough to hear?
            ret c
            ld a,2
            jp sfx
.edge:      ld b,a                  ; a cell's edge: 6 half radii each
            add a,a
            add a,b
            add a,a
            ld h,a
            ld l,0
            ret
.add:       ld a,d                  ; (HL) 24 bits + DE x 2
            rla
            sbc a,a
            ld b,a
            sla e
            rl d
            ld a,(hl)
            add a,e
            ld (hl),a
            inc hl
            ld a,(hl)
            adc a,d
            ld (hl),a
            inc hl
            ld a,(hl)
            adc a,b
            ld (hl),a
            ret
.limit:     ld a,h
            or a
            jp m,.lm
            cp HIGH(FASTEST)
            ret c
            ld hl,FASTEST
            ret
.lm:        cp -HIGH(FASTEST) & 255
            ret nc
            ld hl,-FASTEST
            ret
; Is the floor at DE, HL too high to roll on to?  C = no
wall:       call ground
            ld de,(wallz)
            or a
            sbc hl,de
            jp m,.no
            ld de,STEP_
            ld a,(gkind)            ; a curve may begin steeply
            or a
            jr z,.flat
            ld de,STEP2_
.flat:      or a
            sbc hl,de
            ret
.no:        scf
            ret

; ================================================================ drawing into the picture
; HL = (HL, signed) x (A, signed) / 256
mul:        ld b,a
            xor h
            push af                 ; its sign
            bit 7,h
            call nz,neghl
            ld a,b
            or a
            jp p,.a
            neg
.a:         call mulgo
            pop af
            ret p
            jp neghl
; ... with A unsigned
mulu:       bit 7,h
            jr z,mulgo
            ld b,a
            call neghl
            ld a,b
            call mulgo
            jp neghl
mulgo:      ex de,hl
            ld hl,0                 ; (eight times over: a loop would cost a third more)
            add hl,hl
            rla
            jr nc,.n0
            add hl,de
            adc a,0
.n0:
            add hl,hl
            rla
            jr nc,.n1
            add hl,de
            adc a,0
.n1:
            add hl,hl
            rla
            jr nc,.n2
            add hl,de
            adc a,0
.n2:
            add hl,hl
            rla
            jr nc,.n3
            add hl,de
            adc a,0
.n3:
            add hl,hl
            rla
            jr nc,.n4
            add hl,de
            adc a,0
.n4:
            add hl,hl
            rla
            jr nc,.n5
            add hl,de
            adc a,0
.n5:
            add hl,hl
            rla
            jr nc,.n6
            add hl,de
            adc a,0
.n6:
            add hl,hl
            rla
            jr nc,.n7
            add hl,de
            adc a,0
.n7:
            ld l,h
            ld h,a
            ret

; (qx), (qy), (qz) -> D = dots across, E = rows down
project:    ld hl,(qx)
            ld de,(CAMR)
            or a
            sbc hl,de
            ld (qx),hl
            ld hl,(qy)
            ld de,(CAMR+2)
            or a
            sbc hl,de
            ld (qy),hl
            ld hl,(qz)
            ld de,(CAMR+4)
            or a
            sbc hl,de
            ld (qz),hl
            ld ix,CAMR+11           ; how far away: the marble looks smaller, and nearer the middle
            call .three
            add hl,hl
            add hl,hl
            add hl,hl
            ld l,h
            ld h,HIGH(PERS)
            ld a,(hl)
            ld (pers),a
            ld a,(CAMR+6)
            ld hl,(qx)
            call mul
            push hl
            ld a,(CAMR+7)
            ld hl,(qy)
            call mul
            pop de
            add hl,de
            ld a,(pers)
            call mulu
            add hl,hl
            add hl,hl
            ld a,(BTWICE)           ; close up these numbers are halves
            or a
            jr z,.near
            add hl,hl
.near:      ld a,h
            add a,64
            push af
            ld ix,CAMR+8
            call .three
            ld a,(pers)
            call mulu
            add hl,hl
            add hl,hl
            ld a,(BTWICE)
            or a
            jr z,.up
            add hl,hl
.up:        ex de,hl
            ld hl,27*256
            or a
            sbc hl,de
            ld e,h
            pop af
            ld d,a
            ret
.three:     ld a,(ix+0)
            ld hl,(qx)
            call mul
            push hl
            ld a,(ix+1)
            ld hl,(qy)
            call mul
            pop de
            add hl,de
            push hl
            ld a,(ix+2)
            ld hl,(qz)
            call mul
            pop de
            add hl,de
            ret

; In the air: a shadow on the floor shows where it will come down.  It is straight below the marble, which is at D, E
draw_shadow:
            ld a,(air)
            cp 3
            ret c
            ld hl,(gz)
            bit 7,h                 ; nothing under us
            ret nz
            push de
            ex de,hl
            ld hl,(qz0)
            or a
            sbc hl,de
            ld a,(BHIGH)            ; rows for a radius of height, x 32
            call mulgo
            add hl,hl
            add hl,hl
            ld a,h
            pop de
            add a,e
            dec a
            ld (doty),a
            cp ROWS
            ret nc
            ld a,d
            ld hl,BCOLS
            ld b,(hl)
            ld c,b
            srl c
            sub c
            ld (dotx),a
            push de
            ld hl,(BSHADE)
            ld a,h
            or a
            jr nz,.c
            ld hl,shade
.c:         push bc
            ld a,(BSROWS)
            ld c,a
            call column
            ld a,(dotx)
            inc a
            ld (dotx),a
            pop bc
            djnz .c
            pop de
            ret

; In water and goo bubbles rise round the marble; for a while after it, drops fall off it.  Three at a time, each: what (1 bubble in water,
; 2 in goo, 3 a drop to the right, 4 to the left), its age, dot, row
drops:      ld a,(over)
            or a
            ret nz
            ld a,(air)
            or a
            jr nz,.dry
            ld a,(onkind)
            dec a
            cp 2
            jr nc,.dry
            inc a
            ld d,a
            ld a,60
            ld (wet),a
            jr .due
.dry:       ld hl,wet
            ld a,(hl)
            or a
            jr z,.move
            dec (hl)
            and 1
            add a,3
            ld d,a
.due:       ld hl,dropn
            ld a,(hl)
            or a
            jr z,.new
            dec (hl)
            jr .move
.new:       ld a,(seen)
            or a
            jr z,.move
            ld a,r
            and 3
            add a,4
            ld (hl),a
            ld hl,dropt
            ld b,3
.free:      ld a,(hl)
            or a
            jr z,.here
            ld a,l
            add a,4
            ld l,a
            jr nc,.f1
            inc h
.f1:        djnz .free
            jr .move
.here:      ld (hl),d
            inc hl
            ld (hl),0
            inc hl
            ld a,d
            cp 3
            ld a,r
            jr nc,.drip
            and 7
            sub 5
            ld b,a
            ld a,(mx)
            add a,b
            ld (hl),a
            inc hl
            ld a,(my)
            ld (hl),a
            ld a,16
            jr .sound
.drip:      ld a,(mx)
            ld (hl),a
            inc hl
            ld a,(my)
            inc a
            ld (hl),a
            ld a,18
.sound:     ld b,a
            ld a,(sfxp+1)           ; only when nothing else sounds, and anything else may cut it short
            or a
            jr nz,.move
            ld a,r
            rrca
            and 1
            add a,b
            call sfx
            xor a
            ld (sfxpri),a
.move:      ld hl,dropt
            ld b,3
.each:      ld a,(hl)
            or a
            jr z,.next
            push bc
            push hl
            call .one
            pop hl
            pop bc
.next:      ld de,4
            add hl,de
            djnz .each
            ret
.one:       ld b,a
            push hl
            inc hl
            inc (hl)
            ld c,(hl)
            ld a,8
            cp c
            pop de
            jr nz,.on
            xor a                   ; it is over
            ld (de),a
            ret
.on:        inc hl
            ld a,b
            cp 3
            jr nc,.fall
            ld a,c                  ; up, and from side to side
            and 2
            dec a
            add a,(hl)
            ld (hl),a
            ld (dotx),a
            inc hl
            dec (hl)
            ld a,(hl)
            ld (doty),a
            ld hl,bubble
            dec b
            jr z,.b
            ld hl,bubble+9
.b:         ld b,3
.c:         push bc
            push hl
            ld c,3
            call column
            pop hl
            inc hl
            inc hl
            inc hl
            ld a,(dotx)
            inc a
            ld (dotx),a
            pop bc
            djnz .c
            ret
.fall:      ld a,(hl)
            jr z,.right
            dec a
            dec a
.right:     inc a
            ld (hl),a
            ld (dotx),a
            inc hl
            ld a,c
            srl a
            dec a
            add a,(hl)
            ld (hl),a
            ld (doty),a
            ld hl,bubble+1          ; two bright dots
            ld c,1
            call column
            ld hl,doty
            inc (hl)
            ld hl,bubble+1
            ld c,1
            jp column

draw_marble:
            ld a,(over)
            cp 2
            jp z,.bits
            ld hl,(px)
            ld (qx),hl
            ld hl,(py)
            ld (qy),hl
            ld hl,(pz)
            ld de,512
            add hl,de
            ld (qz),hl
            ld (qz0),hl
            ld de,(BTOPZ)           ; the top row's height
            add hl,de
            ld (topz),hl
            call project
            call draw_shadow
            ld a,d
            ld (mx),a
            ld hl,BCOLS
            ld b,(hl)
            srl b
            sub b
            ld (dotx),a
            ld a,e
            ld hl,BTOP
            sub (hl)
            ld (doty),a
            ld (my),a
            ld a,(px+1)             ; it turns as it rolls
            ld hl,py+1
            add a,(hl)
            and 3
            ld (turned),a
            ld hl,(BPIC)
            inc h
            dec h
            jr nz,.big
            ld hl,marble
.big:       ld de,(BVIEW)
            ld d,0
            or a
            jr z,.turned
            ld b,a
.turn:      add hl,de
            djnz .turn
.turned:    push hl                 ; all of it on the screen?  Then where it goes is worked out once
            xor a
            ld (quick),a
            ld a,(doty)
            cp ROWS-7
            jr nc,.slowly
            ld l,a
            ld a,(BCOLS)
            ld b,a
            ld a,(dotx)
            ld c,a
            add a,b
            cp 128
            jr nc,.slowly
            bit 7,c
            jr nz,.slowly
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,c
            rrca
            rrca
            and 31
            ld e,a
            ld d,HIGH(BUF)          ; (BUF ends in 00)
            add hl,de
            ld (adr),hl
            ld a,c
            and 3
            ld e,a
            ld d,0
            ld hl,dotmask
            add hl,de
            ld a,(hl)
            ld (msk),a
            ld a,1
            ld (quick),a
.slowly:    ld hl,(adr)
            ld (gadr),hl
            ld a,(msk)
            ld (gmsk),a
            xor a
            ld (cut),a
            ld a,(quick)
            or a
            jp z,.piecemeal
            ; ---- nothing in front of it?  Three or four places tell
            ld ix,BPOS
            ld a,(BCOLS)
            ld b,3
            cp 11
            jr nz,.eye
            inc b
            ld ix,BPOS+4
.eye:       push bc
            ld l,(ix+0)
            ld h,(ix+1)
            ld de,(px)
            add hl,de
            ld b,h
            ld l,(ix+2)
            ld h,(ix+3)
            ld de,(py)
            add hl,de
            ld e,h
            ld d,b
            call spot
            jr c,.sees
            ld de,HIDE
            add hl,de
            ld d,(hl)
            srl d
            ld e,0
            rr e
            ld hl,(topz)
            or a
            sbc hl,de
            jp m,.hidden
            ld de,(BALL)
            or a
            sbc hl,de
            jp m,.hidden
.sees:      ld de,12
            add ix,de
            pop bc
            djnz .eye
            ld a,1
            ld (seen),a
            pop de                  ; its picture
            ld hl,(adr)
            ld a,(BCOLS)
            cp 11
            jr z,.stamp
            ld b,a
            ld a,(msk)
            ld c,a
.fc:        push bc
            push hl
            ld a,(BROWS)
            ld b,a
.fd:        ld a,(de)
            inc de
            cp 1
            jr z,.f1
            xor (hl)
            and c
            xor (hl)
            ld (hl),a
.f1:        ld a,l
            add a,32
            ld l,a
            jr nc,.f2
            inc h
.f2:        djnz .fd
            pop hl
            pop bc
            rrc c
            rrc c
            jr nc,.f3
            inc hl
.f3:        djnz .fc
            jp .shadow
.stamp:     ld a,(turned)
            add a,HIGH(STAMP)
            ld d,a
            ld a,(dotx)
            rrca
            rrca
            and $C0
            ld e,a
            ld (.sp+1),sp
            ex de,hl
            ld sp,hl
            ex de,hl
            ld de,7*256+29
.row:       pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc hl
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc hl
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            inc hl
            pop bc
            ld a,(hl)
            and c
            or b
            ld (hl),a
            ld a,l
            add a,e
            ld l,a
            jr nc,.r1
            inc h
.r1:        dec d
            jr nz,.row
.sp:        ld sp,0
            jp .shadow
.hidden:    pop bc
.piecemeal: pop hl
            ld ix,BPOS
            ld a,(BCOLS)
            ld b,a
.col:       push bc
            push hl
            ld a,(BPIC+1)           ; close up two columns share a spot
            or a
            jr z,.look
            bit 0,b
            jr nz,.look
            ld a,(seen)
            ld c,a
            jr .all
.look:      ld l,(ix+0)             ; where this column stands on the floor
            ld h,(ix+1)
            ld de,(px)
            add hl,de
            ld b,h
            ld l,(ix+2)
            ld h,(ix+3)
            ld de,(py)
            add hl,de
            ld e,h
            ld d,b
            call spot
            ld a,(BROWS)
            ld c,a
            jr c,.all
            ld de,HIDE
            add hl,de
            ld a,(hl)               ; what is lower than this is hidden: how many rows are not?
            srl a
            ld d,a
            ld a,0
            rra
            ld e,a
            ld hl,(topz)
            or a
            sbc hl,de
            jp m,.none
            ld de,(BALL)            ; nearly always all of it shows
            or a
            sbc hl,de
            jp p,.whole
            add hl,de               ; (this leaves the sign flag alone: the top row is known to show)
            ld c,0
            ld de,(BROW)
.cnt:       inc c
            ld a,(BROWS)
            cp c
            jr z,.all
            or a
            sbc hl,de
            jp p,.cnt
            jr .all
.none:      ld c,0
            jr .all
.whole:     ld a,(BROWS)
            ld c,a
.all:       pop hl
            push hl
            ld a,(BROWS)
            cp c
            jr z,.full
            ld (cut),a
.full:      ld a,c
            ld (seen),a
            or a
            jr z,.drawn
            ld a,(quick)
            or a
            jr z,.slow
            ex de,hl
            ld b,c
            ld a,(msk)
            ld c,a
            ld hl,(adr)
            call column.fast
            jr .drawn
.slow:      call column
.drawn:     ld hl,msk
            rrc (hl)
            rrc (hl)
            jr nc,.same
            ld hl,(adr)
            inc hl
            ld (adr),hl
.same:      pop hl
            ld de,(BROWS)
            ld d,0
            add hl,de
            ld de,4
            add ix,de
            ld a,(dotx)
            inc a
            ld (dotx),a
            pop bc
            dec b
            jp nz,.col
.shadow:    ld a,(air)              ; rolling, and all of it to be seen: its shadow on the floor, beside and below it
            cp 3
            ret nc
            ld a,(quick)
            or a
            ret z
            ld a,(cut)
            or a
            ret nz
            ld a,(my)
            cp ROWS-10
            ret nc
            ld a,(BCOLS)
            ld b,a
            ld a,(mx)
            srl b
            add a,b
            cp 125
            ret nc
            ld hl,(gadr)
            ld a,(gmsk)
            ld c,a
            ld a,(BCOLS)
            add a,2
            ld b,a
            ld de,BGROUND
.g:         ld a,(de)
            inc de
            or a
            jr z,.g3
            push hl
            push bc
            ld b,a
            and $F0
            add a,a                 ; row x 32
            jr nc,.g1
            inc h
.g1:        add a,l
            ld l,a
            jr nc,.g2
            inc h
.g2:        ld a,b
            and 7
            ld b,a
.gd:        ld a,$AA
            xor (hl)
            and c
            xor (hl)
            ld (hl),a
            ld a,l
            add a,32
            ld l,a
            jr nc,.g4
            inc h
.g4:        djnz .gd
            pop bc
            pop hl
.g3:        rrc c
            rrc c
            jr nc,.g5
            inc hl
.g5:        djnz .g
            ret
.bits:      ld hl,(px)              ; smashed: pieces fly
            ld (qx),hl
            ld hl,(py)
            ld (qy),hl
            ld hl,(pz)
            ld (qz),hl
            call project
            ld (dotx),de            ; (E = row -> dotx for a moment)
            ld b,8
            ld hl,shards
.b:         push bc
            push de
            ld a,(otime)
            srl a
            cp 8
            jr c,.b1
            ld a,8
.b1:        ld c,a
            ld a,(hl)
            call .fly
            add a,d
            ld (dotx),a
            inc hl
            ld a,(hl)
            call .fly
            add a,e
            ld (doty),a
            inc hl
            push hl
            ld hl,shardc
            ld c,2
            call column
            pop hl
            pop de
            pop bc
            djnz .b
            ret
.fly:       push de                 ; A (-2 to 2) x C
            ld b,c
            inc b
            ld e,a
            xor a
.f:         add a,e
            djnz .f
            pop de
            ret

; The close-up marble again, ready to be stamped four dots at a time: 7 rows of 4 x (what stays, what comes)
stamps:     ld hl,(H_BIG)
            ld a,h
            or a
            ret z
            ld de,STAMP
.v:         xor a
.s:         ld (.sh+1),a
            push hl
            ld b,28
.c:         ld a,$FF
            ld (de),a
            inc e
            xor a
            ld (de),a
            inc e
            djnz .c
            ld c,b
.col:       ld a,c
.sh:        add a,0
            ld b,a
            push hl
            and 3
            ld l,a
            ld h,0
            ld de,dotmask
            add hl,de
            ld a,(hl)
            pop hl
            ld (.m+1),a
            cpl
            ld (.k+1),a
            ld a,(.sh+1)            ; where this one is made
            rrca
            rrca
            ld e,a
            ld a,b
            srl a
            and $FE
            or e
            ld e,a
            ld a,(.page+1)
            ld d,a
            ld b,7
.r:         ld a,(hl)
            cp 1
            jr z,.n
            ld a,(de)
.k:         and 0
            ld (de),a
            inc e
            ld a,(hl)
.m:         and 0
            push hl
            ex de,hl
            or (hl)
            ld (hl),a
            ex de,hl
            pop hl
            dec e
.n:         inc hl
            ld a,e
            add a,8
            ld e,a
            djnz .r
            inc c
            ld a,c
            cp 11
            jr nz,.col
            pop de                  ; the same picture, a dot further on
            ex de,hl
            ld a,(.sh+1)
            inc a
            push af
            and 3
            rrca
            rrca
            ld e,a
.page:      ld d,HIGH(STAMP)
            pop af
            cp 4
            jr nz,.s
            ld de,77
            add hl,de
            ld de,.page+1
            ld a,(de)
            inc a
            ld (de),a
            ld d,a
            ld e,0
            or a
            jr nz,.v
            ld a,HIGH(STAMP)
            ld (.page+1),a
            ret

; HL = C colours, going down from (dotx), (doty).  1 = clear.  -> HL after 3 (for the shadow)
column:     ld a,(dotx)
            cp 128
            jr nc,.skip
            ld b,a
            and 3
            ld e,a
            ld d,0
            push hl
            ld hl,dotmask
            add hl,de
            ld a,(hl)
            ld (.m+1),a
            ld a,(doty)
            ld (.y+1),a
            ld l,a
            ld h,0
            bit 7,a
            jr z,.pos
            dec h
.pos:       add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,b
            rrca
            rrca
            and 31
            ld e,a
            add hl,de
            ld de,BUF
            add hl,de
            pop de                  ; DE = the colours, HL = the picture
            ld a,(doty)
            cp ROWS-7
            jr nc,.careful
            ld b,c
            ld a,(.m+1)
            ld c,a
.fast:      ld a,(de)
            inc de
            cp 1
            jr z,.f1
            xor (hl)
            and c
            xor (hl)
            ld (hl),a
.f1:        dec b
            jr z,.f3
            ld a,l
            add a,32
            ld l,a
            jr nc,.fast
            inc h
            jr .fast
.f3:        ex de,hl
            ret
.careful:   ld b,c
.r:
.y:         ld a,0
            cp ROWS
            jr nc,.next
            ld a,(de)
            cp 1
            jr z,.next
            xor (hl)
.m:         and 0
            xor (hl)
            ld (hl),a
.next:      inc de
            ld a,(.y+1)
            inc a
            ld (.y+1),a
            ld a,l
            add a,32
            ld l,a
            jr nc,.nc
            inc h
.nc:        djnz .r
            ex de,hl
            ret
.skip:      ld b,0
            add hl,bc
            ret
dotmask:    db $C0,$30,$0C,$03
; seven columns of five, four times: a patch goes round as it rolls
marble:
            db 1,170,170,170,1
            db 170,85,85,85,170
            db 170,85,85,85,170
            db 170,85,85,255,170
            db 170,255,255,255,170
            db 170,85,255,255,170
            db 1,170,170,170,1
            db 1,170,170,170,1
            db 170,85,85,255,170
            db 170,85,85,255,170
            db 170,85,255,255,170
            db 170,85,85,255,170
            db 170,85,85,255,170
            db 1,170,170,170,1
            db 1,170,170,170,1
            db 170,255,255,255,170
            db 170,85,255,255,170
            db 170,85,85,255,170
            db 170,85,85,85,170
            db 170,85,85,85,170
            db 1,170,170,170,1
            db 1,170,170,170,1
            db 170,85,85,85,170
            db 170,255,85,85,170
            db 170,255,85,255,170
            db 170,85,85,255,170
            db 170,85,255,255,170
            db 1,170,170,170,1
bubble:     db 1,85,1, 85,1,85, 1,85,1    ; in water; and in goo   (colours: changed with the marble's)
            db 170,170,170, 170,85,170, 170,170,170
shade:      db 1,$AA,1, $AA,$AA,$AA, $AA,$AA,$AA, $AA,$AA,$AA, $AA,$AA,$AA, $AA,$AA,$AA, 1,$AA,1
shardc:     db $55,$FF
shards:     db -2,0, 2,0, -1,-1, 1,-1, 0,-2, -1,1, 1,1, 0,1

; words over the picture
words:      ld a,(H_NEXT)
            or a
            jr nz,.course
            ld hl,s_home1           ; home
            ld de,BUF+3*32+7
            call print
            ld a,(first)
            or a
            ret nz
            ld hl,s_home2           ; all six in one go: how long
            ld de,BUF+10*32+8
            call print
            ld hl,(total)
            jp seconds
.course:    ld a,(over)
            or a
            jr z,.no
            cp 5
            ret nc
            dec a
            add a,a
            ld e,a
            ld d,0
            ld hl,.tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld de,BUF+3*32+10
            jp print
.no:        ld a,(demo)
            or a
            jr z,.help
            ld a,(ticks)
            and 16
            ret z
            ld hl,s_press
            ld de,BUF+3*32+11
            jp print
.help:      ld hl,(clock)           ; 20 seconds left, and 10
            ld a,h
            cp 2
            jr nc,.calm
            ld a,l
            cp 170
            jr c,.calm
            ld a,(H_NEXT)
            or a
            jr z,.calm
            ld a,l
            and 8
            ret z
            ld hl,s_hurry
            ld de,BUF+3*32+11
            jp print
.calm:      ld a,(cursec)           ; the first few seconds say what to do
            or a
            jr z,.first
            ld a,(secage)
            cp 90
            ret nc
            ld hl,H_HINT
            ld e,(hl)
            inc hl
            ld d,0
            push hl
            ld hl,BUF+2*32
            add hl,de
            ex de,hl
            pop hl
            jp print
.first:
            call taken
            ld de,75
            sbc hl,de
            ld hl,s_help1
            jr c,.h
            call taken
            ld de,150
            sbc hl,de
            ld hl,s_help2
            jr c,.h
            call taken
            ld de,225
            sbc hl,de
            ret nc
            ld hl,s_help3
.h:         ld de,BUF+2*32+4
            jp print
.tab:       dw s_lost,s_broke,s_home,s_time
taken:      ld hl,(clock0)          ; pictures since the start.  NC
            ld bc,(clock)
            or a
            sbc hl,bc
            ret

; HL pictures as seconds and tenths at DE
seconds:    ld b,0                  ; / 25
            push de
            ld de,25
.s:         or a
            sbc hl,de
            jr c,.u
            inc b
            jr .s
.u:         add hl,de
            pop de
            ld a,l
            add a,a                 ; x 10 / 25
            ld c,0
.t:         sub 5
            jr c,.v
            inc c
            jr .t
.v:         push bc
            ld a,b
            ld c,0
.hun:       sub 100
            jr c,.nh
            inc c
            jr .hun
.nh:        add a,100
            ld b,a
            ld a,c
            or a
            push bc
            call nz,glyph
            pop bc
            ld a,b
            call number
            ld a,15                 ; .
            call glyph
            pop bc
            ld a,c
            jp glyph

; ================================================================ showing it
; 56 rows of 16 words, over in the blanking after a field sync
gen_blit:   ld hl,GENBLIT
            ld de,VRAM
            ld b,ROWS
.row:       ld c,16
.word:      ld (hl),$E1             ; POP HL
            inc hl
            ld (hl),$22             ; LD (nn),HL
            inc hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            inc de
            inc de
            dec c
            jr nz,.word
            ld a,b
            and 3
            jr nz,.no
            push bc                 ; a speaker tick after every fourth row
            push de
            ex de,hl
            ld hl,tickcode
            ld bc,TICKLEN
            ldir
            ex de,hl
            pop de
            pop bc
.no:        djnz .row
            ld (hl),$C3
            inc hl
            ld (hl),LOW(blit_ret)
            inc hl
            ld (hl),HIGH(blit_ret)
            ret

present:    call snd
            call pollfs             ; a sync that began a while ago is no good: the copy needs the whole blanking
            ld hl,0
.wait:      call pollfs
            jr nz,.edge
            inc hl
            ld a,l
            and 15
            jr nz,.wait
            call tickcode
            jr .wait
.edge:      ld a,(fields)
            cp 2
            jr c,.wait
            ld (nfields),a
            ld (idle),hl
            xor a
            ld (fields),a
            ld a,(BUF+2041)         ; every picture says which four colours it wants
            ld (LATCH),a
            exx
            ld b,a
            ld de,(stepb)
            exx
            ld (savesp),sp
            ld sp,BUF
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            exx
            ld de,(step_)
            exx
            ret

; The panel: one thing after each picture, while the blanking lasts
panel:      ld a,(H_NEXT)
            or a
            ret z
            ld hl,pjob
            inc (hl)
            ld a,(hl)
            and 3
            jr z,panel_time
            dec a
            jr z,panel_sec
            dec a
            ret z
whole_secs: ld hl,(clock)           ; seconds left: worked out a picture early, as it takes a while
            ld b,0
            ld de,250
.t:         or a
            sbc hl,de
            jr c,.v
            ld a,b
            add a,10
            ld b,a
            jr .t
.v:         add hl,de
            ld de,25
.s:         or a
            sbc hl,de
            jr c,.u
            inc b
            jr .s
.u:         ld a,b
            ld (secs),a
            ret
panel_sec:  ld a,(cursec)
            ld b,0
.t:         inc b
            sub 3
            jr nc,.t
            add a,4
            push af
            ld a,b
            ld de,VRAM+58*32+15
            call glyph
            pop af
            inc de
            jp glyph
panel_time: ld a,(secs)
            ld de,VRAM+58*32+2
            cp 100
            jr nc,.hun
            cp 10
            jr c,.last
            call number
            ld a,10                 ; (where a third digit was)
            jp glyph
.hun:       sub 100
            push af
            ld a,1
            call glyph
            pop af
            jp number
.last:      ld b,a
            xor a                   ; the last ten in red
            push bc
            push de
            call redglyph
            pop de
            inc de
            pop bc
            ld a,b
redglyph:   push de                 ; yellow letters turn red
            call glyph
            pop hl
            ld de,32
            ld b,5
.l:         ld a,(hl)               ; (or cream ones orange)
            cpl
            rrca
            and $55
            ld c,a
            add a,a
            or c
            or (hl)
            ld (hl),a
            add hl,de
            djnz .l
            ret

; HL = 32 letters for the bottom line, in the blanking
panel_line: push hl
            call waitfs
            pop hl
            ld de,VRAM+58*32
            jp print
; A as two digits at DE
number:     ld b,0
.t:         sub 10
            jr c,.u
            inc b
            jr .t
.u:         add a,10
            push af
            ld a,b
            call glyph
            pop af
            jp glyph

waitfs:     call pollfs             ; one that began a while ago is no good
.w:         call pollfs
            jr z,.w
            ret

frame_page: call waitfs             ; blue, and the panel's words
            ld a,$09
            ld (LATCH),a
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,1023
            ld (hl),$AA
            ldir
            call waitfs
            ld hl,VRAM+1024
            ld de,VRAM+1025
            ld bc,1023
            ld (hl),$AA
            ldir
            ret
dead:       ld hl,VRAM              ; the card has gone, or the file is not the one this belongs to: stripes
            ld bc,2048
.l:         ld (hl),$0F
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            jr $

; ================================================================ keys and joystick 1
controls:   ld e,0                  ; 0 up, 1 down, 2 left, 3 right, 4 fire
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
            set 4,e
.k6:        ld a,(joyok)
            or a
            jr z,.k7
            in a,($2C)              ; joystick 1 (active low)
            cpl
            ld c,a
            and 15
            or e
            ld e,a
            in a,($2E)
            cpl
            or c
            and 16
            or e
            ld e,a
.k7:        ld a,(held)
            cpl
            and e
            ld (pressed),a
            ld a,e
            ld (held),a
            ret

; C which way is up;  R from the top;  S sound
tuning:     ld e,0
            ld a,($68FB)
            bit 3,a                 ; C
            jr nz,.g
            set 0,e
.g:         ld a,($68FD)
            bit 1,a                 ; S
            jr nz,.h
            set 1,e
.h:         ld a,($68FE)
            bit 5,a                 ; R
            jr nz,.i
            set 2,e
.i:         ld a,(theld)
            cpl
            and e
            ld d,a
            ld a,e
            ld (theld),a
            bit 0,d
            jr z,.k
            ld a,(upmode)           ; 5 screen, 4 slope
            xor 1
            ld (upmode),a
            ld a,(demo)
            or a
            jr nz,.k
            ld a,(upmode)
            ld (upnow),a
.k:         bit 1,d
            jr z,.l
            ld a,(quietly)
            xor 1
            ld (quietly),a
.l:         ld a,d
            and 4
            ld (restart),a
            ret

; Is there a joystick interface?  (FOX FORCE FIVE's test: without one its ports may read as anything.)
joytest:    ld a,(joyok)
            or a
            ret nz
            ld bc,$001F
.l:         in a,($2C)
            and c
            ld c,a
            in a,($2E)
            or 15
            and c
            ld c,a
            djnz .l
            cp $1F
            ret nz
            ld (joyok),a
            ret

; ================================================================ sound: one note a picture; the ticks in card.asm play it
snd_reset:  exx
            ld b,$09
            ld c,0
            ld de,0
            ld h,d
            ld l,e
            exx
            ret
sfx:        push hl
            push de
            ld e,a
            ld a,(sfxp+1)
            or a
            jr z,.go
            ld a,(sfxpri)
            cp e
            jr z,.go
            jr nc,.no
.go:        ld a,e
            ld (sfxpri),a
            add a,a
            ld e,a
            ld d,0
            ld hl,sfxtab-2
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (sfxp),de
.no:        pop de
            pop hl
            ret
snd:        ld c,$21
            ld hl,(sfxp)
            ld a,h
            or a
            jr z,.quiet
            ld a,(hl)
            inc hl
            ld (sfxp),hl
            or a
            jr z,.end
            cp 4
            jr nc,.tone
            dec a                   ; 1 a random low note, 2 a lower one, 3 a chink
            jr z,.lowish
            dec a
            jr z,.low
            ld a,r
            and 31
            add a,222
            jr .tone
.lowish:
            ld a,r
            and 63
            add a,60
            jr .tone
.low:       ld a,r
            and 31
            add a,18
.tone:      cp 160                  ; under 160: x 1.776 Hz.  From there (A - 140) x 14.2: up to 1,630
            jr nc,.bright
            ld h,a
            ld l,0
            srl h
            rr l
            srl h
            rr l
            srl h
            rr l
            jp .set
.bright:    sub 140
            ld h,a
            ld l,0
            jp .set
.end:       ld (sfxp+1),a
.quiet:     ld a,(riding)
            or a
            jr z,.t
            ld a,(ridesnd)
            cp 2                    ; 2: a random low note: the marble rattles
            jr nz,.high
            ld a,r
            and 31
            add a,14
            jr .high
.t:         ld a,(tuneon)
            or a
            jr z,.game
            call tune_note
.high:      or a
            jr z,.none
            ld h,a                  ; (an octave above the other sounds)
            ld l,0
            srl h
            rr l
            srl h
            rr l
            jr .set
.game:      ld a,(over)             ; nothing else: the rumble of its rolling, higher when it is quicker
            or a
            jr nz,.none
            ld a,(air)
            cp 3
            jr nc,.whistle
            ld a,(vx+1)
            call .abs
            ld b,a
            ld a,(vy+1)
            call .abs
            add a,b
            cp 6
            jr c,.none
            ld b,a
            ld a,(onkind)
            dec a
            jr z,.wet
            cp 2
            jr nz,.dry
            ld a,b                  ; ice sings
            add a,70
            ld b,a
            jr .dry
.wet:       ld a,r
            and 63
            add a,40
            jp .tone
.dry:       ld a,r
            and 7
            add a,b
            jp .tone
.abs:       or a
            ret p
            neg
            ret
.whistle:   ld a,(vz+1)             ; falling: down and down
            or a
            jp p,.none
            cp -46 & 255
            jr nc,.none
            add a,a
            add a,250
            jp .tone
.none:      ld c,0
            ld hl,0
.set:       ld a,(quietly)
            or a
            jr z,.loud
            ld c,0
.loud:      ld (step_),hl
            ex de,hl
            ld h,d
            ld l,e
            srl h
            rr l
            add hl,de               ; half as much again: the copy ticks more slowly
            ld (stepb),hl
            ld a,c
            push de
            exx
            pop de
            ld c,a
            exx
            ret
;  1 off we go   2 a wall   3 a chink   4 beetle   5 a louder one   6 over the edge   7 smashed   8 home   9 out of time   10 a tick   11 splash   12 squelch   13 boing
sfxtab:     dw fx_go,fx_wall,fx_land,fx_beetle,fx_land2,fx_lost,fx_smash,fx_home,fx_time,fx_tick,fx_splash,fx_squelch,fx_boing,fx_hurry,fx_tock,fx_bub1,fx_bub2,fx_drip1,fx_drip2
fx_go:      db 210,0
fx_wall:    db 196,24,0
fx_beetle:  db 60,1,90,1,120,0
fx_land:    db 3,0
fx_land2:   db 250,226,3,2,0
fx_tick:    db 216,0
fx_splash:  db 1,1,1,50,70,100,140,0
fx_squelch: db 40,26,18,30,0
fx_hurry:   db 200,200,226,226,200,200,226,226,200,200,226,226,0
fx_tock:    db 186,0
fx_bub1:    db 161,171,184,0
fx_bub2:    db 165,178,195,0
fx_drip1:   db 204,238,0
fx_drip2:   db 192,215,0
fx_boing:   db 30,50,80,120,158,170,0
fx_lost:    db 120,100,84,70,58,48,40,33,28,24,20,2,0
fx_smash:   db 252,240,1,246,228,1,214,1,1,2,0
fx_home:    db 190,190,200,200,210,210,230,230,230,210,210,230,230,230,230,0
fx_time:    db 60,60,60,48,48,48,36,36,36,36,36,36,0

            include "front.asm"
            include "card.asm"
            include "load.asm"
; Letters at HL ($FF ends) to DE, on the screen or in BUF
print:      ld a,(hl)
            inc hl
            cp $FF
            ret z
            push hl
            call glyph
            pop hl
            jr print
; For course A: in the Glasshouse's colours the letters and the marble's light side are cream, elsewhere yellow
colours:    sub 3
            ld a,0
            jr nz,.s
            inc a
.s:         ld hl,cream
            cp (hl)
            ret z
            ld (hl),a
            ld hl,font
            ld bc,FONTN
            call .t
            ld hl,marble
            ld bc,140+18
.t:         ld a,(hl)
            dec a                   ; (1 is a clear dot)
            jr z,.n
            inc a
            ld e,a
            cpl
            rrca
            and $55
            xor e
            ld (hl),a
.n:         inc hl
            dec bc
            ld a,b
            or c
            jr nz,.t
            ret
glyph:      ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            push de
            ex de,hl
            ld bc,32
            ld a,(de)
            ld (hl),a
            inc de
            add hl,bc
            ld a,(de)
            ld (hl),a
            inc de
            add hl,bc
            ld a,(de)
            ld (hl),a
            inc de
            add hl,bc
            ld a,(de)
            ld (hl),a
            inc de
            add hl,bc
            ld a,(de)
            ld (hl),a
            pop de
            inc de
            ret
            include "../build/data.inc"

secs:       db 0
upmode:     db 5                    ; which way is up: 5 the screen, 4 the slope
cursec:     db $FF                  ; the section whose tables are loaded
course:     db 0                    ; the course being played, 6 = home
pick:       db 0                    ; the one chosen
tabc:       db 0                    ; the one whose best times are shown
first:      db 9                    ; the one this game began with (9: it does not count)
total:      dw 0                    ; pictures for all of them so far
democ:      db 0
skip:       db 0
cream:      db 0
clip:       db 0                    ; which film: 0 the title, 1 the guide, 2 the guide without sound
wallz:      dw 0
clock0:     dw 2000
tuneon:     db 0
tunep:      dw 0
tunec:      db 0
rdest:      dw BUF
scbuf:      ds SCLEN                ; "PLUMTIME", 5 x (3 initials, pictures), a checksum
newline:    db $FF                  ; the line just won
ttime:      dw 0
fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
pend:       db 0
step_:      dw 0
stepb:      dw 0
restn:      db 0
restp:      dw 0
sfxp:       dw 0
sfxpri:     db 0
idle:       dw 0
savesp:     dw 0
demo:       db 1
quietly:    db 0
leave:      db 0
pjob:       db 0
phase:      db 0
theld:      db 0
restart:    db 0
            ; ---- cleared for each run
vars:
upnow:      db 0
wet:        db 0
dropn:      db 0
dropt:      ds 12
mx:         db 0
my:         db 0
seen:       db 0
tock:       db 0
quick:      db 0
cut:        db 0
turned:     db 0
gmsk:       db 0
gadr:       dw 0
msk:        db 0
adr:        dw 0
mercy:      db 0
flails:     db 0
bzp:        dw 0
held:       db 0
pressed:    db 0
stick:      db 0
clock:      dw 0
ticks:      db 0
over:       db 0                    ; 1 lost, 2 smashed, 3 home, 4 out of time
otime:      db 0
safen:      db 0
logp:       dw 0
logn:       db 0
camn:       dw 0
unitn:      dw 0
unith:      db 0
secage:     db 0                    ; pictures since we came into this section, 255 at most
px_f:       db 0                    ; where the marble touches the floor; a byte of fraction before x and y
px:         dw 0
py_f:       db 0
py:         dw 0
pz:         dw 0
vx:         dw 0
vy:         dw 0
vz:         dw 0
air:        db 0                    ; steps since it touched a floor
ax:         dw 0
ay:         dw 0
gz:         dw 0
gcx:        db 0
gcy:        db 0
gkind:      db 0
gptr:       dw 0
gpx:        dw 0
gpy:        dw 0
slx:        db 0
sly:        db 0
vzf:        dw 0                    ; how fast the floor takes us up
onkind:     db 0
boinged:    db 0
qx:         dw 0
qy:         dw 0
qz:         dw 0
pers:       db 0
dotx:       db 0
doty:       db 0
topz:       dw 0
qz0:        dw 0
varsend:
codeend:
            assert codeend <= $6500      ; (build.py puts DIV6, REM6 and PERS there)
            include "over.asm"
