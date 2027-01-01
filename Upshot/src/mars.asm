; RED PLANET: hit the saucer three times and the launch pad opens; there the table takes off.  Wells pull, craters join, and beyond them nothing falls
newt:       ld a,1
            ld (ONOFF+ID_DOOR),a
            ld (ONOFF+ID_U1),a
            ld (dir),a
            xor a
            ld (pos),a
            ld (hits),a
            ld (wells),a
            ld (shot),a
            ld (trips),a
            ld a,WAIT
            ld (wait),a
            jr heavy
heavy:      ld hl,-GRAVP
            ld (T_GRAV),hl
            ret
tick:       ld a,(frz)              ; nothing weighs much while this lasts
            cp 1
            sbc a,a
            inc a
            ld c,a
            add a,a
            add a,c
            ld (fxwind),a           ; (3: specks go up)
            or a
            jr z,.down
            ld hl,-GRAV0
            ld (T_GRAV),hl
            jr .wells
.down:      call heavy
.wells:     call struck
            ld hl,wells             ; they pull for 6 seconds and rest for 3, or a ball might never get away
            inc (hl)
            ld a,(hl)
            cp 225
            jr c,.w
            ld (hl),0
.w:         cp 150
            sbc a,a
            and 1
            ld b,a
            ld a,(shot)             ; a ball fresh from a flipper flies true: a second and a half
            cp 125-37
            ld a,b
            jr c,.pull
            xor a
.pull:
            ld (ONOFF+ID_WELL1),a
            ld (ONOFF+ID_WELL2),a
            ld a,(hits)             ; the saucer
            cp HITS
            ret nc
            ld hl,wait
            dec (hl)
            ret nz
            ld (hl),WAIT
            ld a,(pos)
            ld l,a
            ld h,HIGH(ONOFF)
            ld bc,ID_U1
            add hl,bc
            ld (hl),0
            ld hl,dir
            add a,(hl)
            cp 3
            jr c,.in
            ld a,(hl)               ; at the end: back again
            neg
            ld (hl),a
            ld a,(pos)
            add a,(hl)
.in:        ld (pos),a
            ld l,a
            ld h,HIGH(ONOFF)
            add hl,bc
            ld (hl),1
            ret
struck:     ld hl,shot              ; five seconds from a flipper: near one that is up
            ld a,(hl)
            or a
            jr z,.s
            dec (hl)
.s:         ld a,(flipl)            ; (not the buttons: after a quick tap they are up again already)
            ld b,a
            ld a,(flipr)
            or b
            ret z
            ld a,(vy+1)
            rla
            ret c
            ld a,(py+1)
            cp 12                   ; the lower two
            jr c,.yes
            sub 17                  ; the one on the left
            cp 6
            ret nc
            ld a,(px+1)
            cp 6
            ret nc
            ld a,b
            or a
            ret z
.yes:       ld (hl),125
            ret
bar:        ld b,a                  ; the saucer only minds a ball that comes from a flipper
            ld a,(shot)
            or a
            jr nz,.hit
            ld l,b
            ld h,HIGH(ONOFF)
            ld (hl),1
            ld a,5
            call sfx
            ld bc,$0305
            call score
            ld hl,s_self
            ld a,40
            jp say
.hit:       ld a,12
            call sfx
            ld bc,$0204
            call score
            ld a,3
            ld (flash),a
            ld a,WAIT               ; three seconds and there is another
            ld (wait),a
            ld hl,hits
            inc (hl)
            ld a,(hl)
            cp HITS
            jr z,.open
            ld hl,s_hit
            ld a,40
            jp say
.open:      ld bc,$0101
            call score
            xor a
            ld (ONOFF+ID_DOOR),a
            ld a,2
            ld (ONOFF+ID_PAD),a
            ld hl,s_open
            jp opendoor
cup:        cp 2
            jp z,jackpot
            or a                    ; in at one crater and out at the other
            jr nz,.right
            ld hl,XB
            ld de,YB
            ld bc,U_BX
            ld (vx),bc
            ld bc,-U_BX
            jr .out
.right:     ld hl,XA
            ld de,YA
            ld bc,-U_AX
            ld (vx),bc
            ld bc,U_AY
.out:       ld (px),hl
            ld (py),de
            ld (vy),bc
            ld bc,$0201
            call score
            ld a,250                ; the craters rest for ten seconds
            ld (nocatch),a
            ld hl,trips             ; nothing weighs much the third time
            inc (hl)
            ld a,(hl)
            sub 3
            jr z,.zero
            inc a
            push af
            ld hl,CRATERU
            ld b,NCRATERU
            ld d,0
            ld a,SND_RIDE
            call moment
            pop af
            ld hl,s_two
            jr nz,.say
            ld hl,s_one
.say:       ld a,40
            jp say
.zero:      ld (hl),a
            ld a,125
            ld (frz),a
            ld a,3
            ld (flash),a
            ld hl,NOGRAVU
            ld b,NNOGRAVU
            ld d,0
            ld a,13
            call moment
            ld hl,s_zero
            ld a,60
            jp say
ramp:
obj:
mag:        ret
goal:       ld a,(hits)
            cp HITS
            ld hl,s_goal
            ret c
            ld hl,s_pad
            ret
pos:        db 0
dir:        db 1
hits:       db 0
wait:       db 0
wells:      db 0
shot:       db 0                    ; the ball comes from a flipper
trips:      db 0
s_goal:     txt "HIT THE SAUCER X 3"
s_hit:      txt "SAUCER HIT: 4,000"
s_self:     txt "USE A FLIPPER!"
s_two:      txt "CRATER 1 OF 3"
s_one:      txt "CRATER 2 OF 3"
s_open:     txt "LAUNCH PAD OPEN"
s_pad:      txt "TO THE LAUNCH PAD!"
s_zero:     txt "ZERO GRAVITY: X 3"
