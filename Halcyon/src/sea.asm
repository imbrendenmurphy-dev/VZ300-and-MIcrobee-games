; =====================================================================
;  HALCYON: the sea.   VZ300/VZ200 + BennVenn SD loader with 128K
;  One of two programs that take turns at $4000 (the other is land.asm); common.asm is in both, and what they tell each other is at $7A00 (state.inc).
;  $4000 program   $6000 BUF, the picture being made   $7800 the tune and its player   $7A00 the state   $7BD0 GENREAD   $7F00 stack   $8000 GENBLIT
;  $9000 drawings, tables   $D000 the sky   $E000 four island pictures, 1.5K each   $F800 the file's pieces on the card
;  second upper bank (port $37 = 7): $C000 the sea, 16 pictures of it
;  By night it is the other four colours: sea, sky and drawings lie on the card a second time, the islands are recoloured as they come in
; =====================================================================
            include "../build/const.inc"
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
VARS        equ $7B88
r_lba       equ VARS+52             ; (as in boot.asm, which has just used them)
r_sub       equ VARS+57
r_last      equ VARS+58
r_n         equ VARS+60
r_sect      equ VARS+61
STACK       equ $7FF0
GENBLIT     equ $8000
GENREAD     equ $7BD0
BUF         equ $6000
VROWS       equ 56
HZ          equ 25                  ; rows of sky
ISBUF       equ $E000

            include "state.inc"
            include "common.asm"
; ================================================================ the game
program:    ld a,(s_night)
            or a
            ld a,$19                ; graphics, the other four colours, speaker at rest
            jr z,.d
            ld a,(s_flags)          ; the night without the lamp has its own story; later ones a lullaby
            bit F_LIT,a
            ld a,1
            jr z,.n
            ld a,3
.n:         ld (mood),a
            ld a,$09
.d:         call set_rest
            call blank
            call loadsea
            ld a,(s_go)             ; back from fishing, or it has only got dark?
            cp 9
            jr nz,.from
            ld hl,s_boat
            ld de,bx
            ld bc,6
            ldir
            ld de,hd
            ldi
            ldi
            ld a,(hl)
            ld (wd),a
            ld (wto),a
            ld a,255
            call guide
            jp play
.from:      ld a,(s_isle)           ; which island do we leave?
            push af
            call guide
            pop af
            call placeat
            ld de,bx+1
            ldi
            ldi
            ld de,by+1
            ldi
            ldi
            ld a,(hl)
            ld (hd+1),a
            add a,8
            ld (wd),a
            ld (wto),a
            ld a,125                ; a little way out already: 285, in steps of no more than 127 (0.9.14: 250 at once came to nothing, and one began in the island's middle)
            call .out
            ld a,125
            call .out
            ld a,35
            call .out
            jr play0
.out:       ld e,a
            ld a,(hd+1)
            call ahead
            ld hl,(px)
            ld (bx+1),hl
            ld hl,(py)
            ld (by+1),hl
            ret
play0:      ld a,1
            ld (s_tide),a
            ld hl,m_none
            ld a,(s_flags)
            bit F_LIT,a
            jr nz,.m
            ld hl,m_start
            ld a,(s_night)
            or a
            jr z,.m
            ld hl,m_dark
.m:         ld bc,120
            call message
            jp play
; back from a film: the whale's, or we land
resume:     call refresh
            ld a,(fclip)
            cp FILM_WHALE
            ld a,1
            jp nz,nextprog
            ld a,3
            ld (mood),a
            ld a,$09
            call set_rest
            call loadsea
            ld hl,$0C00
            ld (sp8),hl
            ld hl,m_none
            ld bc,150
            call message
            jp play
; all sea, and the panel
blank:      ld a,(s_night)
            or a
            ld a,$55
            jr z,.d
            ld a,$AA
.d:         call curtain
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,31
            ld (hl),0
            ldir
            ld hl,VRAM+57*32
            ld de,VRAM+57*32+1
            ld bc,223
            ld (hl),$AA
            ldir
            ret
loadsea:    ld a,(s_night)          ; the night's lie behind the day's
            or a
            ld hl,DATAU*4
            jr z,.d
            ld hl,DATAU*4+NIGHT*4
.d:         push hl
            ld de,$9000
            ld bc,NDATA*4*256+3
            call sectors
            pop hl
            push hl
            ld de,NDATA*4
            add hl,de
            ld de,SKY
            ld bc,8*256+3
            call sectors
            pop hl
            ld de,NDATA*4+8
            add hl,de
            ld de,$C000
            ld bc,32*256+7
            call sectors
            ld hl,($9000)
            ld de,IDENT
            or a
            sbc hl,de
            jp nz,dead
            ld a,(mood)             ; the shanty, the night's few notes, or the lullaby
            ld hl,TUNEU*4
            or a
            jr z,.t
            inc hl
            dec a
            jr z,.t
            inc hl
.t:         jp tunein
; Where does the bird lead?  To where the story goes on; or, if we have just been there (A = that island), round to the next
guide:      ld c,a
            ld a,(s_course)         ; or to where we have set our course
            cp c
            jr z,.there
            cp NPLACE
            jr c,.set
.story:     ld hl,STORY
.s:         ld a,(hl)
            inc hl
            cp 255
            jr z,.wander
            push hl
            push bc
            call flagat
            pop bc
            and (hl)
            pop hl
            ld a,(hl)
            inc hl
            jr nz,.s
            cp c
            jr nz,.set
.wander:    ld b,NPLACE             ; round to one nobody has found
            ld a,c
.w:         inc a
            cp NPLACE
            jr c,.w1
            xor a
.w1:        cp QUIET
            jr z,.w2
            push af
            push bc
            call seenbit
            pop bc
            and (hl)
            pop hl
            ld a,h
            jr z,.set
.w2:        djnz .w
            xor a
.set:       ld (target),a
            call placeat
            ld de,TARG
            ld bc,4
            ldir
            ret
.there:     ld a,255
            ld (s_course),a
            jr .story
; place A: HL = its x, y, the way out
placeat:    ld e,a
            ld d,0
            ld h,d
            ld l,e
            add hl,hl
            add hl,hl
            add hl,de
            ld de,PLACES
            add hl,de
            ret
; Is place A on the chart?  (HL) and A
seenbit:    ld de,s_seen
            jr bitof
; flag A
flagat:     cp 16
            ld de,s_flags
            jr c,.f
            ld de,s_more-2
            jr bitof
.f:         cp 8
            jr c,bitof
            ld de,s_flags2-1
bitof:      ld l,a
            rrca
            rrca
            rrca
            and 31
            add a,e
            ld e,a
            ld a,l
            and 7
            ld b,a
            inc b
            ld a,128
.r:         rlca
            djnz .r
            ex de,hl
            ret
; We leave the boat as it is: for the third program, or to come back by another light.  A = which program
asweare:    push af
            ld hl,bx
            ld de,s_boat
            ld bc,6
            ldir
            ld hl,hd
            ldi
            ldi
            ld a,(wd)
            ld (de),a
            ld a,9
            ld (s_go),a
            pop af
            jp nextprog
; the keys that are not for sailing, and the time of day
others:     ld a,(s_dev)            ; DEV: D, and back to the menu
            or a
            jr z,.nodev
            ld a,($68FD)
            bit 3,a
            jr nz,.nodev
            xor a
            ld (s_go),a
            inc a
            ld sp,STACK
            jp nextprog
.nodev:     ld a,(jz+1)             ; not in the air
            or a
            jr nz,.time
            ld a,(mood)             ; and not while something is afoot
            dec a
            cp 2
            jr c,.time
            ld a,(pressed)
            bit 5,a
            jr z,.chart
            ld a,(s_flags2)
            bit F2_ROD,a
            ld b,1
            jr nz,.go
            ld hl,m_norod
            ld bc,60
            jp message
.chart:     ld b,2
            bit 6,a
            jr nz,.go
            ld a,(held)             ; the stick towards you for half a second, too
            and 14
            cp 2
            ld hl,downt
            jr z,.d
            ld (hl),0
.d:         inc (hl)
            ld a,(hl)
            cp 14
            jr c,.time
.go:        ld a,b
            ld (s_mode),a
            xor a
            ld (s_back),a
            ld a,2
            jp asweare
.time:      call daytick
            ld hl,duskt
            ld a,(hl)
            jr nc,.on
            or a
            jr nz,.on
            ld (hl),70              ; the sun goes down, or comes up
            ld hl,m_dusk
            ld a,(s_night)
            or a
            jr z,.say
            ld hl,m_dawn
.say:       ld bc,70
            jp message
.on:        or a
            ret z
            dec (hl)
            ret nz
            ld hl,s_night
            ld a,(hl)
            xor 1
            ld (hl),a
            xor a
            ld (s_time),a
            jp asweare
play:
frame:      call pollkeep
            call controls
            call others
            call steer
            call windy
            call speed
            call move
            call swell
            call camera
            call isles
            call moment
            call music
            ld a,(clock)            ; the card and the panel take turns: both in one picture are too much
            rra
            push af
            jr nc,.even
            ld a,(recp)
            cp 2
            call z,recnow
            call stream_ask
.even:      pop af
            jr c,.odd
            call hud
            call recnow
.odd:
            call gust
            call barrels
            call pollkeep
            call seaview
            call stream_get
            call drawmoon
            call drawisles
            call drawlamp           ; (over all of them: it is brighter than any hill)
            call drawswell
            xor a
            call drawthings         ; those behind the boat
            call drawboat
            ld a,1
            call drawthings         ; and those before it
            call drawbird
            call drawdial
framedone:  call present
            ld hl,clock
            inc (hl)
            jp frame

; ---------------------------------------------------------------- keys and joystick 1
; held, pressed: 1 back, 2 left, 3 right, 4 the sail, 5 cast the line, 6 the chart, 7 the tune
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
            bit 0,a                 ; T
            jr nz,.k4
            set 7,e
.k4:        ld a,($68BF)
            bit 2,a                 ; RETURN
            jr nz,.k5
            set 5,e
.k5:        ld a,($68FB)
            bit 3,a                 ; C
            jr nz,.k6
            set 6,e
.k6:        ld a,(joyok)
            or a
            jr z,.k7
            in a,($2C)              ; joystick 1 (active low)
            cpl
            and 14
            or e
            ld e,a
            in a,($2D)              ; its second button casts the line
            cpl
            and 16
            add a,a
            or e
            ld e,a
            in a,($2E)              ; fire from here only: $2C has both buttons in one
            cpl
            and 16
            or e
            ld e,a
.k7:        ld a,(held)
            cpl
            and e
            ld (pressed),a
            rla
            jr nc,.k8
            ld a,(muson)
            xor 1
            ld (muson),a
.k8:        ld a,e
            ld (held),a
            and 16
            ld (trim),a
            ret
; ---------------------------------------------------------------- steering
; hd: where we head, 256 to the circle and a fraction; 0 north, 64 east.  tv: how fast it changes
steer:      ld a,(about)
            or a
            jp nz,turnabout
            ld de,0
            ld a,(jz+1)             ; not in the air
            or a
            jr nz,.set
            ld a,(trim)
            or a
            ld bc,TURNFREE
            jr z,.f
            ld bc,TURNTRIM
.f:         ld a,(held)
            bit 3,a
            jr z,.nr
            ld d,b
            ld e,c
.nr:        bit 2,a
            jr z,.set
            ld hl,0
            or a
            sbc hl,bc
            ex de,hl
.set:       ld hl,(tv)              ; a quarter of the way there
            ex de,hl
            or a
            sbc hl,de
            sra h
            rr l
            sra h
            rr l
            add hl,de
            ld a,h                  ; (a last bit that never goes)
            inc a
            jr nz,.k
            ld a,l
            cp $FC
            jr c,.k
            ld hl,0
.k:         ld (tv),hl
            ld de,(hd)
            add hl,de
            ld (hd),hl
            ret
; we are being taken round: until what (abp) points at (an angle, seen from ahead) is where it should be
turnabout:  ld hl,(hd)
            ld de,$0280
            add hl,de
            ld (hd),hl
            ld hl,$0170
            ld (tv),hl
            ld a,(about)
            dec a
            ld (about),a
            ret

; ---------------------------------------------------------------- the wind
; wd: where it blows to.  wrel: the same seen from ahead (0 from behind us, 128 right against us)
windy:      ld hl,(wtime)
            dec hl
            ld (wtime),hl
            ld a,h
            or l
            jr nz,.same
            call rnd                ; it turns every 35 to 45 seconds, by an eighth or a quarter
            and 1
            ld h,a
            ld l,120
            ld de,750
            add hl,de
            ld (wtime),hl
            call rnd
            and 3
            ld e,a
            ld d,0
            ld hl,WTURN
            add hl,de
            ld a,(wto)
            add a,(hl)
            ld (wto),a
.same:      ld a,(clock)            ; and takes its time to do it
            and 3
            jr nz,.no
            ld hl,wd
            ld a,(wto)
            sub (hl)
            jr z,.no
            jp p,.up
            dec (hl)
            jr .no
.up:        inc (hl)
.no:        ld a,(hd+1)
            ld b,a
            ld a,(wd)
            sub b
            ld (wrel),a
            ld c,a                  ; the sail goes over only when the wind is well on the other side
            add a,8
            cp 16
            ret c
            ld a,c
            add a,128+8
            cp 16
            ret c
            ld a,c
            rlca
            and 1
            ld (side),a
            ret
WTURN:      db 32,-32,64,-32

; ---------------------------------------------------------------- how fast: sp, in 64ths of a unit for each picture, and a fraction
speed:      ld a,(wrel)
            or a
            jp p,.p
            neg
.p:         rrca
            rrca
            rrca
            and 31                  ; 0 to 16
            ld e,a
            ld d,0
            ld hl,EFFREE
            ld a,(trim)
            or a
            jr z,.f
            ld hl,EFTRIM
.f:         add hl,de
            ld b,(hl)
            ld a,(chain)            ; the gusts we have caught
            rlca
            rlca
            rlca
            rlca
            add a,b
            ld h,a
            ld a,(s_more+(F_SAIL-16)/8)
            and 1<<(F_SAIL&7)       ; the sailcloth
            jr z,.nosail
            ld a,h
            add a,14
            ld h,a
.nosail:    ld a,(mood)             ; the wind has dropped
            cp 2
            jr nz,.blow
            ld h,8
.blow:      ld l,0
            ld de,(sp8)
            or a
            sbc hl,de
            ld a,(jz+1)             ; flying keeps it
            or a
            ret nz
            ld b,4                  ; a sixteenth of the way
.s:         sra h
            rr l
            djnz .s
            add hl,de
            ld (sp8),hl
            ret

move:       ld a,(sp8+1)            ; how far, in 64ths: the sea's 16 pictures are a unit apart
            ld hl,(phase)
            ld e,a
            ld d,0
            add hl,de
            ld a,h
            cp 4
            jr c,.in
            sub 4
            ld h,a
            ld a,(seaoff)           ; once round: see sea() in tools/art.py
            sub SEASTEP
            ld (seaoff),a
.in:        ld (phase),hl
            ld a,(hd+1)
            call sine
            ld hl,bx
            call .add
            ld a,(hd+1)
            add a,64
            call sine
            ld hl,by
.add:       push hl
            ld b,a
            ld a,(sp8+1)
            ld e,a
            ld a,b
            call smul               ; sine (127) x 64ths: 32 of it are a 256th
            ld b,5
.sh:        sra h
            rr l
            djnz .sh
            ex de,hl
            ld a,d                  ; the sign
            rla
            sbc a,a
            ld b,a
            pop hl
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

sine:       ld l,a
            ld h,HIGH(SINT)
            ld a,(hl)
            ret
; A signed x E -> HL
smul:       or a
            jp p,umul
            neg
            call umul
; HL = -HL
neghl:      xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
            ret
umul:       ld h,a
            ld l,0
            ld d,l
            ld b,8
.l:         add hl,hl
            jr nc,.n
            add hl,de
.n:         djnz .l
            ret
; HL = DE x A / 256
mulh:       ld hl,0
            ld b,8
.l:         rra
            jr nc,.n
            add hl,de
.n:         rr h
            rr l
            djnz .l
            ret
; the point E units (up to 255) from the boat, at angle A -> (px), (py)
ahead:      push af
            push de
            call sine
            call .part
            ld de,(bx+1)
            add hl,de
            ld (px),hl
            pop de
            pop af
            add a,64
            call sine
            call .part
            ld de,(by+1)
            add hl,de
            ld (py),hl
            ret
.part:      call smul
            add hl,hl
            ld a,h
            ld l,a
            rla
            sbc a,a
            ld h,a
            ret

; the eye is 20 units behind us
camera:     ld a,(hd+1)
            add a,128
            ld e,EYE
            call ahead
            ld hl,(px)
            ld (camx),hl
            ld hl,(py)
            ld (camy),hl
            ret

; (HL) = x, y -> (pang) = its angle, 1024 to the circle, seen from ahead (-512 to 511); (pdist) = how far from the eye
polar:      push hl                 ; (often enough to miss no sync)
            call pollkeep
            pop hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            push hl
            ld hl,(camx)
            ex de,hl
            or a
            sbc hl,de
            ex de,hl                ; DE = dx
            pop hl
            ld bc,(camy)
            or a
            sbc hl,bc               ; HL = dy
            ld c,0
            bit 7,h
            jr z,.py
            call neghl
            set 1,c
.py:        ex de,hl
            bit 7,h
            jr z,.px
            call neghl
            set 0,c
.px:        or a                    ; HL = |dx|, DE = |dy|
            sbc hl,de
            add hl,de
            jr c,.steep
            ex de,hl                ; the greater to DE
            call ratio
            push af
            call atan
            ex de,hl
            ld hl,256
            or a
            sbc hl,de
            jr .quad
.steep:     call ratio
            push af
            call atan
.quad:      bit 1,c                 ; HL = the angle in its quarter
            jr z,.q1
            ex de,hl
            ld hl,512
            or a
            sbc hl,de
.q1:        bit 0,c
            call nz,neghl
            ld a,(hd+1)
            ld e,a
            ld d,0
            ex de,hl
            add hl,hl
            add hl,hl
            ex de,hl
            or a
            sbc hl,de
            ld a,h
            and 3
            cp 2
            jr c,.s
            or $FC
.s:         ld h,a
            ld (pang),hl
            pop af
            ld l,a
            ld h,HIGH(SECT)
            ld a,(hl)
            ld de,(pmax)
            call mulh
            add hl,de
            ld (pdist),hl
            ret
; A = HL x 256 / DE (HL <= DE); keeps C
ratio:      ld (pmax),de
            ld b,8
            xor a
.l:         add hl,hl
            add a,a
            or a
            sbc hl,de
            jr nc,.one
            add hl,de
            djnz .l
            ret
.one:       inc a
            djnz .l
            ret
atan:       ld l,a
            ld h,HIGH(ATAN)
            ld l,(hl)
            ld h,0
            ret

; ---------------------------------------------------------------- swells
; swd: how far off the next one is; 0 none.  It lifts us as it goes by; let go of the sail at the top, and we fly
swell:      ld hl,wastrim           ; how long ago was the sail let go?
            ld a,(trim)
            ld b,(hl)
            ld (hl),a
            ld hl,letgo
            or a
            jr z,.out
            ld (hl),1               ; (it is in)
.out:       cp b
            jr z,.cnt
            jr nc,.cnt
            ld (hl),EARLY
.cnt:       ld a,(hl)
            or a
            jr z,.air
            dec (hl)
.air:       ld hl,(jz)
            ld a,h
            or l
            jr z,.sea
            ld de,(vz)              ; in the air
            add hl,de
            ld (jz),hl
            ex de,hl
            ld de,-GRAV
            add hl,de
            ld (vz),hl
            ld a,(jz+1)
            rla
            jr c,.down
            ld a,(jz+1)
            or a
            jr nz,.sea
            bit 7,h                 ; on the way down, and nearly there
            jr z,.sea
.down:      ld hl,0
            ld (jz),hl
            ld a,8
            ld (splasht),a
            ld a,(trim)
            or a
            ld a,FX_SPLASH
            jr z,.fx
            ld a,(sp8+1)            ; sail in, to land on: a push
            add a,26
            ld (sp8+1),a
            ld hl,m_clean
            ld bc,40
            call message
            ld a,FX_CLEAN
.fx:        call sfx
.sea:       ld a,(swd)
            or a
            jr nz,.on
            ld a,(mood)
            cp 2
            ret z
            ld hl,(swt)
            dec hl
            ld (swt),hl
            ld a,h
            or l
            ret nz
            ld a,250
            ld (swd),a
            ret
.on:        ld a,(sp8+1)            ; it comes, and so do we
            add a,56
            ld hl,swf
            add a,(hl)
            ld c,0
            jr nc,.n
            ld c,4
.n:         ld b,a
            and 63
            ld (hl),a
            ld a,b
            rlca
            rlca
            and 3
            add a,c
            ld b,a
            ld a,(swd)
            sub b
            jr z,.gone
            jr c,.gone
            ld (swd),a
            cp 64
            ret nc
            ld e,a
            ld d,0
            ld hl,LIFTAB
            add hl,de
            ld a,(hl)
            ld (lift),a
            cp 2
            ret c
            ld a,(jz+1)             ; it lifts us: has the sail just been let go, now or a moment too early?
            or a
            ret nz
            ld a,(trim)
            or a
            ret nz
            ld a,(letgo)
            or a
            ret z
            xor a
            ld (letgo),a
            ld a,(sp8+1)
            cp 40
            ret c
            ld hl,LEAP
            ld (vz),hl
            ld hl,$0120
            ld (jz),hl
            ld a,FX_LEAP
            jp sfx
.gone:      xor a
            ld (swd),a
            ld (lift),a
            call rnd
            ld l,a
            ld h,0
            ld de,130
            add hl,de
            ld (swt),hl
            ret

; ---------------------------------------------------------------- the islands.  Those out of sight are only looked for in every fourth picture
; each: 0 x, 2 y, 4 angle from ahead, 6 how far, 8 wanted picture (distance, side), 10 the one we have (255 none), 12 its buffer, 13 seen now, 14 name
isles:      ld a,(clock)            ; (one look round takes two seconds)
            rra
            push af
            call c,places
            pop af
            jr c,.nt
            call bearings
.nt:        ld ix,ISLE
            ld b,NISLES
.l:         push bc
            ld a,(ix+14)
            inc a
            jp z,.next
            ld a,(ix+13)
            or a
            jr nz,.see
            ld a,(clock)
            add a,b
            and 3
            jp nz,.next
            jr .new
.see:       ld a,(ix+7)             ; one some way off: every second picture will do, but it goes by as we turn
            or a
            jr z,.new
            ld c,1
            cp 4                    ; (a long way off: every fourth)
            jr c,.c
            ld c,3
.c:         ld a,(clock)
            add a,b
            and c
            jr z,.new
            ld a,(hd+1)
            ld e,a
            ld a,(washd)
            sub e
            ld l,a
            add a,a
            sbc a,a
            ld h,a
            add hl,hl
            add hl,hl
            ld e,(ix+4)
            ld d,(ix+5)
            add hl,de
            ld (ix+4),l
            ld (ix+5),h
            ld (ix+13),0
            jr .where
.new:       push ix
            pop hl
            call polar
            ld hl,(pang)
            ld (ix+4),l
            ld (ix+5),h
            ld (ix+13),0
            ld de,(pdist)
            ld (ix+6),e
            ld (ix+7),d
            ld a,d
            cp 7                    ; 1792 and more: under the horizon
            jr nc,.next
.where:     ld e,(ix+6)
            ld d,(ix+7)
            ld bc,126               ; in the picture?
            add hl,bc
            ld a,h
            or a
            jr nz,.next
            ld a,l
            cp 253
            jr nc,.next
            ld (ix+13),1
            ex de,hl                ; which distance: every 8 units
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld l,h
            ld h,HIGH(NEARNESS)
            ld a,(hl)
            ld (ix+8),a
            ld l,(ix+4)             ; which side: where it sees us
            ld h,(ix+5)
            ld a,(hd+1)
            ld e,a
            ld d,0
            ex de,hl
            add hl,hl
            add hl,hl
            add hl,de
            ld de,512+16
            add hl,de
            add hl,hl               ; / 32
            add hl,hl
            add hl,hl
            ld a,h
            and 31
            ld (ix+9),a
.next:      ld de,ISLEN
            add ix,de
            pop bc
            dec b
            jp nz,.l
            ld a,(hd+1)
            ld (washd),a
            ; ---- have we come to one?  And how far is the nearest ahead?
            ld hl,$FFFF
            ld (nearest),hl
            ld a,(about)
            or a
            ret nz
            ld ix,ISLE
            ld bc,NISLES*256
.a:         ld a,(ix+13)
            or a
            jr z,.far
            ld a,(ix+7)
            cp 3                    ; near enough to know: it goes on the chart
            jr nc,.nk
            push bc
            ld a,(ix+14)
            call seenbit
            or (hl)
            ld (hl),a
            pop bc
.nk:        ld l,(ix+6)
            ld h,(ix+7)
            ld de,(nearest)
            or a
            sbc hl,de
            jr nc,.nn
            add hl,de
            ld (nearest),hl
.nn:        ld a,(ix+7)
            or a
            jr nz,.far
            ld a,(ix+6)
            cp LANDFALL             ; (less than 256)
            jr nc,.far
            call heading
            jr c,.come
.far:       ld de,ISLEN
            add ix,de
            inc c
            djnz .a
            ld a,(clock)            ; too far out?
            and 7
            ret nz
            ld hl,MIDDLE
            call polar
            ld hl,(pdist)
            ld de,SEAR
            or a
            sbc hl,de
            ret c
            ld a,(pang+1)
            inc a
            cp 2
            ret c                   ; (on the way back already)
            ld a,51
            ld (about),a
            ld hl,m_edge
            ld bc,100
            jp message
.come:      ld a,(ix+14)
; we have come to where we can go ashore
landing:    ld (s_isle),a
            ld hl,s_course
            cp (hl)
            jr nz,.c
            ld (hl),255
.c:         cp 2                    ; (area 2 is the cave)
            jr c,.a
            inc a
.a:         ld (s_area),a
            ld b,a
            ld a,1
            ld (s_tide),a
            ld a,2
            ld (s_go),a
            ld a,b
            dec a
            jp arrival
nameof:     ld hl,NAMES
            ld de,NAMELEN
            or a
            ret z
.l:         add hl,de
            dec a
            jr nz,.l
            ret

; One place a picture: has it come nearer than one of those we have in mind?
places:     ld hl,plnow
            inc (hl)
            ld a,(hl)
            cp NPLACE
            jr c,.w
            xor a
            ld (hl),a
.w:         ld c,a
            ld hl,ISLE+14
            ld de,ISLEN
            ld b,NISLES
.h:         ld a,(hl)
            cp c
            ret z
            add hl,de
            djnz .h
            ld a,c                  ; (one that is only there by night)
            cp QUIET
            jr nz,.q
            ld a,(s_night)
            or a
            ret z
.q:         ld a,c
            push bc
            call placeat
            push hl
            call polar
            pop hl
            pop bc
            ld a,(pdist+1)
            cp 8
            ret nc
            push hl
            ld hl,(pdist)
            ld de,100
            add hl,de
            ex de,hl
            ld ix,ISLE
            ld iy,0
            ld b,NISLES
.l:         ld a,(ix+14)
            inc a
            jr z,.empty
            ld a,(ix+13)            ; (not one we see)
            or a
            jr nz,.n
            ld l,(ix+6)
            ld h,(ix+7)
            or a
            sbc hl,de
            jr c,.n
            add hl,de
            ex de,hl
            push ix
            pop iy
.n:         push de
            ld de,ISLEN
            add ix,de
            pop de
            djnz .l
            push iy
            pop ix
            ld a,iyh
            or a
            jr z,.none
.empty:     push ix
            ld a,(ldwho)            ; the one whose picture is on its way: another time
            call isle_ix
            push ix
            pop hl
            pop ix
            push ix
            pop de
            or a
            sbc hl,de
            jr nz,.take
            ld a,(ldleft)
            or a
            jr nz,.none
.take:      pop hl
            ldi
            ldi
            ldi
            ldi
            ld hl,(pdist)
            ld (ix+6),l
            ld (ix+7),h
            ld a,(plnow)
            ld (ix+14),a
            ld a,255
            ld (ix+10),a
            ld (ix+12),a
            ld (ix+13),0
            ret
.none:      pop hl
            ret

; One sector a picture, for an island that looks different from here than the one we have.  Asked for early, fetched when the sea is done
stream_ask: xor a
            ld (asked),a
            ld a,(blp)              ; not in a picture that has a note to play
            ld b,a
            ld a,(fxp+1)
            or b
            jr nz,.busy
.now:       ld a,(ldleft)
            or a
            call z,choose
            ld a,(ldleft)
            or a
            ret z
            ld hl,(ldsec)
            xor a
            call read_begin
            ld a,1
            ld (asked),a
            ret
.busy:      ld hl,skipped           ; (but never three in a row)
            inc (hl)
            ld a,(hl)
            cp 2
            ret c
            ld (hl),0
            jr .now
choose:     ld b,NISLES
.l:         ld a,(ldwho)            ; in turn
            inc a
            cp NISLES
            jr c,.w
            xor a
.w:         ld (ldwho),a
            push bc
            call isle_ix
            pop bc
            ld a,(ix+13)
            or a
            jr z,.no
            ld a,(ix+8)
            cp (ix+10)
            jr nz,.this
            ld a,(ix+9)
            cp (ix+11)
            jr nz,.this
.no:        djnz .l
            ret
.this:      ld h,(ix+9)
            ld l,(ix+8)
            ld (ldhas),hl
            ld a,h                  ; its sectors: island, side, distance
            ld e,VSECS
            call umul
            push hl
            ld a,(ldwho)
            push ix
            call isle_ix
            ld a,(ix+14)
            pop ix
            add a,a
            ld e,a
            ld d,0
            ld hl,ISLESEC
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            pop hl
            add hl,de
            ex de,hl
            ld a,(ldhas)
            ld c,a
            ld b,0
            ld hl,VOFF
            add hl,bc
            ld a,(hl)
            inc hl
            push hl
            add a,e
            ld e,a
            jr nc,.c
            inc d
.c:         ld (ldsec),de
            pop hl
            ld a,(hl)
            dec hl
            sub (hl)
            ld (ldleft),a
            ld c,-1                 ; a buffer nobody has
.b:         inc c
            ld a,c
            cp 4
            jr z,.take
            ld hl,ISLE+12
            ld de,ISLEN
            ld b,NISLES
.i:         ld a,(hl)
            cp c
            jr z,.b
            add hl,de
            djnz .i
            ld a,c
.got:       ld (ldbuf),a
            call bufat
            ld (lddst),hl
            ret
.take:      ld iy,ISLE              ; all taken: from one that is out of sight
            ld b,NISLES
.t:         ld a,(iy+13)
            or a
            jr nz,.tn
            ld a,(iy+12)
            cp 4
            jr c,.this2
.tn:        ld de,ISLEN
            add iy,de
            djnz .t
            xor a                   ; none is: then not now
            ld (ldleft),a
            ret
.this2:     ld (iy+12),255
            ld (iy+10),255
            jr .got
bufat:      ld h,a                  ; A -> HL = ISBUF + A x $600
            add a,a
            add a,h
            add a,a
            add a,HIGH(ISBUF)
            ld h,a
            ld l,0
            ret
isle_ix:    ld ix,ISLE
            or a
            ret z
            ld de,ISLEN
.l:         add ix,de
            dec a
            jr nz,.l
            ret
stream_get: ld a,(asked)
            or a
            ret z
            xor a
            ld (asked),a
            ld hl,(lddst)
            ld de,0
            call read_sector
            push af
            push hl
            call read_stop
            pop hl
            pop af
            jr nc,.ok
            ld hl,errors
            inc (hl)
            ret
.ok:        ld a,(s_night)
            or a
            jr z,streamed
            ld (rechl),hl           ; by night it wants other colours: with the next picture
            ld a,1
            ld (recp),a
            ret
recnow:     ld a,(recp)             ; half of it now, half with the picture after: at once it made one night picture in six late
            or a
            ret z
            dec a
            jr nz,.second
            ld a,2
            ld (recp),a
            ld hl,(rechl)
            jp recolour
.second:    xor a
            ld (recp),a
            ld hl,(recw)
            ld b,64
            call recolour.go
            ld hl,(rechl)
streamed:   ld (lddst),hl
            ld hl,(ldsec)
            inc hl
            ld (ldsec),hl
            ld hl,ldleft
            dec (hl)
            ret nz
            ld a,(ldwho)            ; it is all there
            call isle_ix
            ld hl,(ldhas)
            ld (ix+10),l
            ld (ix+11),h
            ld a,(ldbuf)
            ld (ix+12),a
            ret

; By night: the sector just read, before HL, in other colours.  Its drawing is bytes of mask and data, the data always at even places
recolour:   ld de,-512
            add hl,de
            ld a,h                  ; the first of a drawing begins with 5 bytes of something else
            sub HIGH(ISBUF)
.m:         sub 6
            jr nc,.m
            add a,6
            dec hl
            ld b,64
            jr nz,.go
            ld de,6
            add hl,de
            ld b,61                 ; (three pairs fewer in the first part)
.go:        ld d,HIGH(ISMAP)
            ld a,2
.part:      push af
.l:         ld a,(hl)
            cpl
            ld c,a
            inc hl
            ld e,(hl)
            ld a,(de)
            and c
            ld (hl),a
            inc hl
            djnz .l
            call pollkeep
            ld b,64
            pop af
            dec a
            jr nz,.part
            ld (recw),hl
            ret

; the farthest first
drawisles:  ld hl,ISLE+13          ; one in sight, or none: no need to sort
            ld de,ISLEN
            ld b,NISLES
            xor a
.sum:       add a,(hl)
            add hl,de
            djnz .sum
            or a
            ret z
            dec a
            jr nz,.sort
            ld b,NISLES
.find:      ld a,b
            push bc
            call .draw
            pop bc
            djnz .find
            ret
.sort:      inc a                   ; (only those in sight)
            ld b,a
            ld de,$FFFF
.pass:      push bc
            ld ix,ISLE
            ld bc,NISLES*256+255    ; C = which
            ld hl,0                 ; the farthest nearer than DE
.l:         ld a,(ix+13)
            or a
            jr z,.hid
            push hl
            ld l,(ix+6)
            ld h,(ix+7)
            or a
            sbc hl,de
            pop hl
            jr nc,.no
            push de
            ld e,(ix+6)
            ld d,(ix+7)
            or a
            sbc hl,de
            add hl,de
            jr nc,.k
            ex de,hl
            ld a,NISLES
            sub b
            ld c,a
.k:         pop de
.no:
.hid:       push de
            ld de,ISLEN
            add ix,de
            pop de
            djnz .l
            ex de,hl
            push de
            ld a,c
            inc a
            call nz,.draw
            pop de
            pop bc
            djnz .pass
            ret
.draw:      dec a
            call isle_ix
            ld a,(ix+13)
            or a
            ret z
            ld a,(ix+12)
            inc a
            ret z
            ld l,(ix+4)
            ld h,(ix+5)
            ld de,66
            add hl,de
            sra h
            rr l
            sra h
            rr l                    ; the cell its middle is in
            ld a,(ix+10)            ; far off it stands on the horizon, near a row lower
            cp 14
            ld c,HZ
            jr nc,.f
            inc c
.f:         ld a,(ix+12)
            ex de,hl
            call bufat
            push hl
            pop ix
            ld a,(ix+0)
            srl a
            ld b,a
            ld a,e
            sub b
            jp m,.l2
            cp 32
            ret nc
.l2:        add a,a
            add a,a
            ld e,a
            ld a,c
            sub (ix+1)
            ld b,a
            ld c,e
            jp sprite

; ---------------------------------------------------------------- things: a gust, and two barrels
; each: 0 x, 2 y, 4 angle, 6 how far, 8 there?, 9 when the next comes
where:      push ix                 ; IX = a thing: where is it?  NZ = we are on it
            pop hl
            call polar
            ld hl,(pang)
            ld (ix+4),l
            ld (ix+5),h
            ld hl,(pdist)
            ld (ix+6),l
            ld (ix+7),h
            ld a,h                  ; at the boat, 20 units on, and before our bows
            or a
            jr nz,.no
            ld a,l
            cp EYE+6
            jr nc,.no
            cp EYE-9
            jr c,.no
            ld hl,(pang)
            ld de,HITW
            add hl,de
            ld a,h
            or a
            jr nz,.no
            ld a,l
            cp HITW*2
            jr nc,.no
            or 1
            ret
.no:        xor a
            ret
; has it gone by?  NC = yes
passed:     ld a,(ix+5)
            inc a
            cp 2
            jr nc,.y
            ld a,(ix+7)
            cp 2
            ret
.y:         or a
            ret
; put it down ahead of us: E units away, A to the side
place_it:   ld b,a
            ld a,(hd+1)
            add a,b
            call ahead
            ld hl,(px)
            ld (ix+0),l
            ld (ix+1),h
            ld hl,(py)
            ld (ix+2),l
            ld (ix+3),h
            ld (ix+8),1
            ret

gust:       ld hl,(ctime)           ; what we caught wears off
            ld a,h
            or l
            jr z,.nc
            dec hl
            ld (ctime),hl
            ld a,h
            or l
            jr nz,.nc
            ld a,(chain)
            dec a
            ld (chain),a
            jr z,.nc
            ld hl,50
            ld (ctime),hl
.nc:        ld a,(mood)
            cp 2
            ret z
            ld ix,GUST
            ld a,(ix+8)
            or a
            jr nz,.there
            dec (ix+9)
            ret nz
            ld a,(wrel)             ; ---- the wind says where.  From behind: straight ahead
            ld c,a
            or a
            jp p,.p
            neg
.p:         ld b,a                  ; 0 from behind, 128 right against us
            ld hl,beat
            ld a,(hl)
            or a
            ld a,88                 ; (a beat once begun goes on until we are square to the wind)
            jr z,.e
            ld a,64
.e:         cp b
            jp c,slant
            ld (hl),0
            ld a,b
            cp 43
            ld a,0
            jr c,.put
            call rnd                ; from the side: a little to and fro
            and 15
            sub 8
            ld e,a
            ld a,(tang+1)           ; (and they lean to where the bird is)
            rla
            ld a,e
            jr c,.west
            add a,7
.west:      sub 4
.put:       ld e,GUSTD
            jp place_it
.there:     call where
            jr nz,.caught
            call passed
            ret c
            xor a                   ; missed: we have a mind of our own
            ld (beat),a
            ld (ix+8),a
            ld (ix+9),45
            ret
.caught:    ld (ix+8),0
            ld (ix+9),8
            ld a,(chain)
            cp 3
            jr nc,.full
            inc a
            ld (chain),a
.full:      ld hl,CHAINT
            ld (ctime),hl
            ld a,(sp8+1)
            add a,14
            cp 126
            jr c,.v
            ld a,126
.v:         ld (sp8+1),a
            ld a,(chain)
            add a,FX_GUST1-1
            jp sfx

barrels:    ld ix,BARREL
            call .one
            ld ix,BARREL+10
.one:       ld a,(ix+8)
            or a
            jr nz,.there
            ld a,(clock)
            and 1
            ret nz
            dec (ix+9)
            ret nz
            call rnd
            and 63
            add a,150
            ld e,a
.r:         call rnd
            and 63
            cp 45
            jr nc,.r
            sub 22
            jp place_it
.there:     call where
            jr nz,.got
            call passed
            ret c
            jr .away
.got:       call barrel
.away:      ld (ix+8),0
            call rnd
            and 127
            add a,40
            ld (ix+9),a
            ret

; A = 0: those farther away than the boat; 1: those nearer
drawthings: ld (dtwhich),a
            xor a
            ld (dtgust),a
            ld ix,BARREL
            ld de,BARRELT
            call .one
            ld ix,BARREL+10
            ld de,BARRELT
            call .one
            ld a,1
            ld (dtgust),a
            ld ix,GUST
            ld de,CURLT0
            ld a,(clock)
            and 4
            jr z,.one
            ld de,CURLT1
.one:       ld a,(ix+8)
            or a
            ret z
            ld a,(ix+7)
            or a
            ret nz
            ld a,(ix+6)
            cp 12
            ret c
            cp EYE
            sbc a,a
            and 1
            ld hl,dtwhich
            cp (hl)
            ret nz
            ld a,(ix+6)
            ld l,a
            ld h,HIGH(ROWT)
            ld b,(hl)               ; rows under the horizon
            ld h,HIGH(SIZT)
            ld l,(hl)
            ld h,0
            add hl,hl
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld e,(ix+4)
            ld d,(ix+5)
            push hl
            pop ix
            ld a,(ix+0)             ; half as wide as its cells but the spare one
            dec a
            add a,a
            ld l,a
            ld h,0
            ex de,hl
            or a
            sbc hl,de
            ld de,64
            add hl,de
            ld a,h                  ; -128 to 127
            or a
            jr z,.r
            inc a
            ret nz
            bit 7,l
            ret z
            jr .in
.r:         bit 7,l
            ret nz
.in:        ld a,l
            and $FE
            ld c,a
            ld a,HZ+1
            add a,b
            sub (ix+1)
            ld b,a
            ld a,(dtgust)           ; a gust is up in the air, where the sail does not hide it
            or a
            jr z,.low
            ld a,b
            sub (ix+1)
            add a,2
            ld b,a
.low:       jp sprite

; ---------------------------------------------------------------- the sky and the sea
; The sky: 128 cells round (half the horizon) and 32 again, 25 rows.  The sea: 32 cells round, 31 rows
seaview:    ld a,(hd+1)
            and 127
            ld l,a
            ld h,HIGH(SKY)
            ld de,BUF
            exx
            ld b,HZ
            exx
.sky:       call ldi32
            ld a,l
            add a,128
            ld l,a
            jr nc,.s1
            inc h
.s1:        exx
            ld a,b
            and 3
            exx
            call z,pollfs
            exx
            dec b
            exx
            jp nz,.sky
            ; ---- the sea
            ld hl,(phase)           ; which of the 16
            add hl,hl
            add hl,hl
            ld a,h
            and 15
            add a,a
            ld e,a
            ld d,0
            ld hl,SEATAB
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(seaoff)
            ld b,a
            ld a,(hd+1)
            add a,b
            and 31                  ; s cells go round the end: first 32 - s from there on, then s from the row's beginning
            ld c,a
            ld b,0
            ld a,7
            out ($37),a
            add hl,bc
            ex de,hl                ; into the row of LDIs: two bytes each
            ld hl,ldi32
            add hl,bc
            add hl,bc
            ld (.c1+1),hl
            ld hl,ldi32+64
            or a
            sbc hl,bc
            sbc hl,bc
            ld (.c2+1),hl
            ex de,hl
            ld de,BUF+HZ*32
            ld ixl,31
.r1:
.c1:        call ldi32
            ld a,l
            sub 32
            ld l,a
            jr nc,.c2
            dec h
.c2:        call ldi32
            ld a,l
            add a,32
            ld l,a
            jr nc,.b1
            inc h
.b1:        ld a,ixl
            and 3
            call z,pollfs
            dec ixl
            jp nz,.r1
.done:      ld a,3
            out ($37),a
            ret
; a swell: a crest right across, brighter and thicker as it comes
drawswell:  ld a,(swd)
            cp 13
            ret c
            ld l,a
            ld h,HIGH(ROWT)
            ld a,(hl)
            cp 30
            ret nc
            ld c,a                  ; rows under the horizon
            srl a
            srl a
            srl a
            inc a
            ld b,a                  ; rows of foam: 1 to 4
            ld a,c
            add a,HZ+1
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF
            add hl,de
            ex de,hl
            push bc
            ld hl,CREST
            call .rows
            pop bc
            ld a,b
            dec a
            ret z
            ld b,1
            ld hl,CREST+64
.rows:      ld a,(hd+1)
            and 31
            add a,l
            ld l,a
            jr nc,.r
            inc h
.r:         ld a,d
            cp HIGH(BUF+VROWS*32)
            ret nc
            push bc
            push hl
            call ldi32
            pop hl
            ld a,l                  ; (each row a little different)
            xor 3
            ld l,a
            pop bc
            djnz .r
            jp pollkeep

; ---------------------------------------------------------------- the boat
drawboat:   ld a,(clock)            ; it bobs
            rrca
            rrca
            and 15
            ld e,a
            ld d,0
            ld hl,BOB
            add hl,de
            ld a,(lift)
            ld b,a
            ld a,(jz+1)
            add a,b
            ld b,a
            ld a,(hl)
            sub b
            ld (boaty),a
            ld a,(jz+1)             ; the wake, if we are in the water
            or a
            jr nz,.air
            ld a,(clock)
            and 2
            ld hl,WAKET
            call .part
.air:       ld b,2                  ; how it leans: 0 to 4
            ld a,(trim)
            or a
            jr z,.nt
            ld a,(side)
            or a
            jr z,.r
            inc b
            inc b
.r:         dec b
.nt:        ld hl,(tv)
            ld a,h
            rla
            jr c,.lt
            ld de,$80
            or a
            sbc hl,de
            jr c,.up
            ld a,b
            or a
            jr z,.up
            dec b
            jr .up
.lt:        ld de,$80
            add hl,de
            jr c,.up
            ld a,b
            cp 4
            jr z,.up
            inc b
.up:        ld a,b
            ld (lean),a
            ld a,(side)             ; the sail: in or out, over to which side, and how it leans
            ld c,a
            add a,a
            add a,a
            add a,c
            add a,b
            ld b,a
            ld a,(trim)
            or a
            ld a,b
            jr z,.out
            add a,10
.out:       add a,a
            ld hl,SAILT
            call .part
            ld a,(lean)
            add a,a
            ld hl,HULLT
            call .part
            ld a,(splasht)
            or a
            ret z
            dec a
            ld (splasht),a
            xor 7
            and 6
            ld hl,SPLASHT
.part:      add a,a                 ; (HL + 2 A): dw drawing, db x, y
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld a,(boaty)
            add a,(hl)
            ld b,a
            push de
            pop ix
            jp sprite

; the compass, in the corner: we sail up, and the N goes round us
DIALX       equ 0
DIALY       equ 38
drawdial:   ld hl,DIAL              ; (7 cells by 17 rows, all of them: what a cut-out costs one sees in the swell)
            ld de,$6000+DIALY*32
            ld a,17
.r:         ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ldi
            ex de,hl
            ld bc,25
            add hl,bc
            ex de,hl
            dec a
            jr nz,.r
            ld hl,hd+1
            xor a
            sub (hl)
            add a,8
            rrca
            rrca
            rrca
            and 30
            ld e,a
            ld d,0
            ld hl,NORTHAT
            add hl,de
            ld a,(hl)
            add a,DIALX
            ld c,a
            inc hl
            ld a,(hl)
            add a,DIALY
            ld b,a
            ld ix,S_NORTH
            jp sprite

; the kingfisher flies ahead of us, on the side where the next island is
drawbird:   call pollkeep
            ld hl,(tang)
            ld a,h
            rla
            jr c,.neg
            ld de,88
            or a
            sbc hl,de
            add hl,de
            jr c,.k
            ex de,hl
            jr .k
.neg:       ld de,-88
            or a
            sbc hl,de
            add hl,de
            jr nc,.k
            ex de,hl
.k:         sra l                   ; -44 to 44
            ld a,l
            add a,60
            ld hl,birdx             ; it takes its time
            ld b,(hl)
            sub b
            jr z,.s
            jr c,.l
            inc (hl)
            cp 12
            jr c,.s
            inc (hl)
            jr .s
.l:         dec (hl)
            cp -12
            jr nc,.s
            dec (hl)
.s:         ld a,(hl)
            and $FE
            ld c,a
            ld a,(clock)
            ld b,a
            rrca
            rrca
            and 15
            ld e,a
            ld d,0
            ld hl,BOB
            add hl,de
            ld a,(hl)
            add a,a
            add a,2
            ld l,a
            ld ix,BIRD0
            bit 2,b
            jr z,.d
            ld ix,BIRD1
.d:         ld b,l
            jp sprite

; ---------------------------------------------------------------- the panel: 32 letters, one or two changed with each picture
; HL = 32 letters, BC = for how many pictures
message:    ld (msgp),hl
            ld (msgt),bc
            ret
hud:        call hudwords
            jp panfind
hudwords:   ld hl,tick25            ; the seconds of this voyage
            inc (hl)
            inc (hl)
            ld a,(hl)
            cp 25
            jr c,.ns
            sub 25
            ld (hl),a
            ld hl,(secs)
            inc hl
            ld (secs),hl
.ns:        ld hl,(msgt)
            ld a,h
            or l
            jr z,.usual
            dec hl
            ld a,h
            or l
            jr z,.last
            dec hl
.last:      ld (msgt),hl
            ld a,h
            or l
            ld hl,(msgp)
            jr nz,.same
            ld a,l                  ; the first words of all are over: now these
            cp LOW(m_start)
            jr nz,.same
            push hl
            ld hl,m_bird
            ld bc,120
            call message
            pop hl
.same:
            ld de,panwant
            ld bc,32
            ldir
            ret
.usual:     ld a,(wrel)             ; the wind, seen from the boat: up is with us
            add a,16
            rlca
            rlca
            rlca
            and 7
            add a,a
            add a,G_WIND
            push af
            ld hl,W_WIND
            ld de,panwant
            ld bc,4
            ldir
            ex de,hl
            pop af
            ld (hl),a
            inc hl
            inc a
            ld (hl),a
            inc hl
            ld (hl),G_SPACE
            inc hl
            ld a,(sp8+1)            ; how fast: 8 letters of 4 steps
            srl a
            srl a
            srl a                   ; (five letters)
            ld c,a
            srl a
            srl a
            add a,c
            ld b,5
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
            ld (hl),G_SPACE
            inc hl
            ld a,(chain)            ; gusts
            ld c,a
            ld b,3
.g:         ld a,c
            or a
            ld a,G_NOGUST
            jr z,.e
            dec c
            ld a,G_GUST
.e:         ld (hl),a
            inc hl
            djnz .g
            ld (hl),G_SPACE
            inc hl
            ld (hl),G_PEARL
            inc hl
            ld a,(pearls)
            call two
            ld (hl),c
            inc hl
            ld (hl),b
            inc hl
            ld (hl),G_SPACE
            inc hl
            ex de,hl
            ld a,(target)
            push de
            call nameof
            pop de
            ld bc,NAMELEN
            ldir
            ret
; ================================================================ sound
; When is there music at all?  hush: 0 as the gusts have it, 1 only the notes, 2 nothing but water.
; By day it begins some way out, rests after each time round, and falls silent before land.  By night (mood 1) there are a few notes; in the middle
; of the crossing the wind drops and everything with it (2), then the film; after it (3) a lullaby
director:   ld a,(nearest+1)
            ld c,a                  ; how far, in 256 units
            ld a,(mood)
            or a
            jr nz,.night
            ld a,c
            ld b,1
            cp 2                    ; 512 units, 11 seconds: only the notes.  376: nothing
            jr nc,.away
            or a
            jr z,.quiet
            ld a,(nearest)
            cp 120
            jr c,.quiet
            jr .set
.away:
            ld b,0
            ld a,(chain)
            or a
            jr nz,.set
            ld hl,(secs)
            ld a,h
            or a
            jr nz,.on
            ld a,l
            cp 3
            jr c,.quiet
.on:        ld hl,(restt)           ; its rest
            ld a,h
            or l
            jr z,.turn
            dec hl
            ld (restt),hl
            jr .quiet
.turn:      ld a,(TUNETURN)
            or a
            jr z,.set
            xor a
            ld (TUNETURN),a
            ld hl,280
            ld (restt),hl
.quiet:     ld b,2
.set:       ld a,b
            ld (hush),a
            cp 2
            ret nz
.water:     ld hl,wavet             ; a wave goes by now and then, and by day a gull
            dec (hl)
            ret nz
            call rnd
            and 63
            add a,60
            ld (hl),a
            ld a,(fxp+1)
            or a
            ret nz
            ld a,(s_night)
            or a
            ld a,FX_WAVE
            jp nz,sfx
            call rnd
            and 3
            ld a,FX_WAVE
            jp nz,sfx
            ld a,FX_CRY
            jp sfx
.night:     ld b,0
            dec a
            jr z,.n1
            dec a
            jr z,.calm
            ld a,(s_flags)          ; home; or any night with the lamp lit
            bit F_LIT,a
            ld a,c
            jr nz,.later
            cp 2
            jr c,.quiet
            jr .set
.later:     cp 2
            jr nc,.away
            jr .quiet
.n1:        ld hl,(secs)
            ld a,h
            or a
            jr nz,.far
            ld a,l
            cp 9
            jr c,.quiet
            cp 14
            jr c,.set
.far:       ld a,c
            cp 2
            jr c,.set
            ld a,2
            ld (mood),a
            ld hl,m_calm
            ld bc,150
            call message
            xor a
            ld (chain),a
            ld (GUST+8),a
            ld l,a
            ld h,a
            ld (ctime),hl
            jr .quiet
.calm:      ld a,2
            ld (hush),a
            ld hl,calmt
            dec (hl)
            ret nz
            ld a,FILM_WHALE
            jp go_film

music:      ld a,(fxp+1)            ; an effect silences the tune
            or a
            jr nz,.fx
            ld a,(muson)
            or a
            jr z,.off
            ld a,(hush)
            cp 2
            jr z,.off
            push af
            call TUNESEQ
            pop af
            ld hl,LAYERS
            or a
            jr nz,.l
            ld a,(chain)            ; the more gusts, the more of the tune: the notes, the hat, the drum
            ld e,a
            ld d,0
            add hl,de
.l:         ld a,(blp)
            and (hl)
            ld (blp),a
            ret
.fx:        ld a,(muson)
            or a
            call nz,TUNESEQ         ; (it goes on, unheard)
.off:       xor a
            ld (blp),a
            ret
LAYERS:     db $1F,$5F,$7F,$7F

; the moon hangs in one place in the sky, and lies on the water under it
drawmoon:   ld a,(s_night)
            or a
            ret z
            call pollkeep
            ld a,(hd+1)
            ld b,a
            ld a,MOONA
            sub b
            add a,18                ; within 18 of 256 of what is ahead
            cp 36
            ret nc
            add a,a
            add a,a
            sub 20
            ld c,a                  ; its left edge
            cp 128
            jr c,.r
            cp 235
            ret c
.r:         push bc
            call moonblock
            pop bc
            ld a,c
            sub 4
            sra a
            sra a
            ld c,a                  ; C = its first cell, may be left of the picture
            ld hl,GLIT0
            ld a,(clock)
            and 8
            jr z,.g
            ld hl,GLIT1
.g:         ld de,BUF+(HZ+1)*32
            ld a,c                  ; (7 cells of it: all in the picture?)
            cp 26
            jp c,glitter
.row:       ld a,(hl)
            inc hl
            or a
            jr z,.none
            inc a
            jp z,pollkeep
            dec a
            ld b,a                  ; so many cells
            push bc
            ld a,(hl)
            inc hl
            add a,c
            ld c,(hl)               ; what is left of the picture in the first of them; (HL) in the last
            inc hl
            jp p,.pos
            add a,b                 ; some are to the left of the picture
            jr z,.skip
            jp m,.skip
            ld b,a
            ld c,0
            dec a
            jr nz,.lc
            ld c,(hl)
.lc:        xor a
.pos:       cp 32
            jr nc,.skip
            push hl
            ld l,(hl)
            ld h,a
            add a,b
            cp 33
            jr c,.fit               ; and some to the right
            ld a,32
            sub h
            ld b,a
            ld l,0
.fit:       ld a,h
            add a,e
            ld e,a
            ld a,(de)
            xor $55
            and c
            xor $55
            ld (de),a
            dec b
            jr z,.full
            dec b
            jr z,.end
            ld a,$55
.run:       inc e
            ld (de),a
            djnz .run
.end:       inc e
            ld a,(de)
            xor $55
            and l
            xor $55
            ld (de),a
.full:      ld a,e
            and $E0
            ld e,a
            pop hl
.skip:      inc hl
            pop bc
            jr .nextrow
.none:      call pollkeep
.nextrow:   ld a,e
            add a,32
            ld e,a
            jr nc,.row
            inc d
            jr .row
; ---------------------------------------------------------------- what changes
asked:      db 0
recp:       db 0
rechl:      dw 0
recw:       dw 0
mood:       db 0
hush:       db 2
restt:      dw 0
wavet:      db 20
calmt:      db 130
tick25:     db 0
held:       db 0
pressed:    db 0
trim:       db 0
letgo:      db 0
wastrim:    db 0
about:      db 0
hd:         dw STARTH*256
tv:         dw 0
sp8:        dw $1000
bx:         db 0
            dw STARTX
by:         db 0
            dw STARTY
phase:      dw 0
seaoff:     db 0
wd:         db STARTH+16
wto:        db STARTH+16
wtime:      dw 500
wrel:       db 0
side:       db 0
lean:       db 2
chain:      db 0
beat:       db 0
ctime:      dw 0
swd:        db 0
swt:        dw 230
swf:        db 0
lift:       db 0
jz:         dw 0
vz:         dw 0
splasht:    db 0
boaty:      db 0
birdx:      db 60
nearest:    dw $FFFF
downt:      db 0
washd:      db 0
duskt:      db 0
target:     db 1
tang:       dw 0
TARG:       ds 4
lampang:    dw 0
lamphd:     db 0
lamprow:    db 0
momt:       db 0
plnow:      db 0
secs:       dw 0
camx:       dw 0
camy:       dw 0
px:         dw 0
py:         dw 0
pang:       dw 0
pdist:      dw 0
pmax:       dw 0
ldleft:     db 0
ldsec:      dw 0
lddst:      dw 0
ldwho:      db 0
ldbuf:      db 0
ldhas:      dw 0
skipped:    db 0
dtwhich:    db 0
dtgust:     db 0
msgp:       dw 0
msgt:       dw 0
GUST:       ds 9
            db 60
BARREL:     ds 9
            db 30
            ds 9
            db 110
MIDDLE:     dw SEAMX,SEAMY
            include "../build/words.inc"
engineend:
            assert $ <= $6000
            org $9000
            dw IDENT
            include "../build/data.inc"
; ---- a little program too, where there is room for it
; every fourth picture: where the bird leads; one time in four, at night with the lamp lit, where that is instead (the pictures between have more to do)
; are we sailing at island IX, nearer than LANDFALL?  C = yes.  One may pass it by: only when it is right ahead do we land, or when we all but touch it
heading:    ld l,(ix+4)
            ld h,(ix+5)
            ld de,LANDCONE             ; (BC counts the islands)
            cp TOUCH
            jr nc,.h
            ld de,256
.h:         add hl,de
            ld a,h
            or a
            jr z,.l
            dec a                   ; (256 to 511: only for the nearer ones)
            ret nz
            ld a,d
            or a
            ret z
            scf
            ret
.l:         ld a,d
            or a
            scf
            ret nz
            ld a,l
            cp 2*LANDCONE+1
            ret
; the film of how we come in: Z = Gull Rock, which has one of its own the first time
arrival:    ld hl,s_flags
            jr nz,.a
            bit F_GULL,(hl)
            set F_GULL,(hl)
            ld a,(s_night)
            jr nz,.a
            or a
            ld a,FILM_LANDFALL
            jr z,.f
.a:         ld a,(s_isle)
            ld c,a
            ld a,(s_night)
            or a
            ld a,c
            jr z,.d
            add a,NPLACE
            inc c
            dec c
            jr nz,.d
            bit F_LIT,(hl)          ; home, and the light is on
            jr z,.d
            ld a,2*NPLACE
.d:         add a,FILM_D_CALLOW
.f:         jp go_film
; the wind is against us: on a slant to it, now on one side of it, now on the other.  HL = beat, C = wrel
slant:      ld a,(hl)
            or a
            jr nz,.side
            ld a,SLANT              ; first on the side we are on
            bit 7,c
            jr z,.s1
            neg
.s1:        ld (hl),a
.side:      add a,c
            add a,128               ; from our bows to there
            jp m,.neg
            cp SIGHT+1              ; further round than one sees: then only so far, and the next one leads on
            jr c,.on
            ld a,SIGHT
            jr .put
.neg:       cp -SIGHT
            jr nc,.on
            ld a,-SIGHT
            jr .put
.on:        ld b,a                  ; we are on this slant: after it the other, unless this one takes us where we are going
            ld de,(tang)
            ld hl,80
            add hl,de
            ld a,h
            or a
            jr nz,.turn
            ld a,l
            cp 161
            jr c,.keep
.turn:      ld hl,beat
            xor a
            sub (hl)
            ld (hl),a
.keep:      ld a,b
.put:       jp gust.put
; we have hit a barrel: a splash, three pearls, and how many that makes
barrel:     ld a,(pearls)
            add a,3
            cp 100
            jr c,.p
            ld a,99
.p:         ld (pearls),a
            call two
            ld hl,m_pearl+PEARLAT
            ld (hl),c
            inc hl
            ld (hl),b
            ld a,8
            ld (splasht),a
            ld hl,m_pearl
            ld bc,60
            call message
            ld a,FX_PEARL
            jp sfx
bearings:   ld a,(clock)
            and 3
            ret nz
            ld a,(clock)
            and 12
            cp 12
            jr nz,.bird
            call lampseen
            jr nz,.lamp
.bird:      ld hl,TARG
            call polar
            ld hl,(pang)
            ld (tang),hl
            ret
.lamp:      ld hl,HOMELAMP
            call polar
            ld hl,(pang)
            ld (lampang),hl
            ld a,(hd+1)
            ld (lamphd),a
            ld hl,(pdist)
            ld a,h
            cp 8
            ld a,63                 ; 2048 and more: as low as it gets
            jr nc,.far
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
.far:       ld e,a
            ld d,0
            ld hl,LAMPY
            add hl,de
            ld a,(hl)
            ld (lamprow),a
            ret
; The first time we see it from out here: nothing but the water for eight seconds, and a word about it
sight:      ld a,c
            cp 104                  ; well in the picture
            ret nc
            ld a,(hush)             ; and there is music to stop
            cp 2
            ret z
            ld hl,s_more+(F_SAWLIGHT-16)/8
            ld a,(hl)
            and 1<<(F_SAWLIGHT&7)
            ret nz
            ld a,(hl)
            or 1<<(F_SAWLIGHT&7)
            ld (hl),a
            ld a,200
            ld (momt),a
            ld hl,m_light
            ld bc,180
            jp message
moment:     call director
            ld hl,momt
            ld a,(hl)
            or a
            ret z
            dec (hl)
            ld a,2
            ld (hush),a
            ret
; the moon's path where all of it is in the picture: BUF row DE, first cell C, lines HL (build.py: glints)
glitter:    ex de,hl
            ld b,0
            add hl,bc
.r:         ld a,(de)
            inc de
            or a
            jr z,.next              ; (all of it is 5000 T: once at its end is often enough to look for the sync)
            ld b,a
            inc a
            jp z,pollkeep
            push hl
            ld a,(de)
            inc de
            add a,l
            ld l,a
            ld a,(de)
            inc de
            ld c,a
            ld a,(hl)
            xor $55
            and c
            xor $55
            ld (hl),a
            dec b
            jr z,.one
            dec b
            jr z,.last
            ld a,$55
.run:       inc l
            ld (hl),a
            djnz .run
.last:      inc l
            ld a,(de)
            ld c,a
            ld a,(hl)
            xor $55
            and c
            xor $55
            ld (hl),a
.one:       inc de
            pop hl
.next:      ld bc,32
            add hl,bc
            jr .r
; the moon, a block of MOONW x MOONH cells with the night round it (that costs half of what a drawing with holes does).  C = its left edge in dots, -20 to 127
moonblock:  sra c
            sra c
            ld hl,MOON
            ld de,BUF+3*32
            ld b,MOONW
            bit 7,c
            jr z,.r
            ld a,c                  ; C = so many of its cells are off the left
            neg
            ld c,a
            add a,l
            ld l,a
            jr nc,.h
            inc h
.h:         ld a,b
            sub c
            ret z
            ret m
            ld b,a
            jr .draw
.r:         ld a,e
            add a,c
            ld e,a
            ld a,c
            add a,b
            sub 32
            ld c,0
            jr c,.draw
            ld c,a                  ; or off the right
            ld a,b
            sub c
            ld b,a
.draw:      ld a,c
            ld c,b                  ; C cells of a row to draw, A to pass over
            ld b,MOONH
.row:       push bc
            push de
            ld b,0
            ldir
            ld c,a
            add hl,bc
            pop de
            ex de,hl
            ld c,32
            add hl,bc
            ex de,hl
            pop bc
            djnz .row
            jp pollkeep
; NZ: it is night, and the lamp is lit
lampseen:   ld a,(s_night)
            or a
            ret z
            ld a,(s_flags)
            and 1<<F_LIT
            ret
; Callow's light, wherever we are: two flashes and a rest, in two and a half seconds
drawlamp:   ld a,(clock)
            and 63
            cp 24
            ret nc
            bit 3,a
            ret nz
            and 7
            ld b,a
            push bc
            call lampseen
            pop bc
            ret z
            ld a,(lamprow)
            or a
            ret z                   ; (not looked for yet)
            ld a,(hd+1)             ; we may have turned since then
            ld e,a
            ld a,(lamphd)
            sub e
            ld l,a
            add a,a
            sbc a,a
            ld h,a
            add hl,hl
            add hl,hl
            ld de,(lampang)
            add hl,de
            ld de,66-12+20             ; (an island stands in its cell a little to the right, too)
            add hl,de
            ld a,h
            or a
            ret nz
            ld a,l
            cp 148
            ret nc
            sub 20
            ld c,a                  ; its left edge
            ld a,b
            ld ix,FLASH0
            or a
            jr z,.d
            cp 7
            jr z,.d
            push bc                 ; full: on the water too
            call sight
            ld b,HZ+1
            ld ix,FLASHW
            call sprite
            pop bc
            ld ix,FLASH1
.d:         ld a,(lamprow)
            ld b,a
            call sprite
            jp pollkeep
dataend:
            assert $ <= $D000
