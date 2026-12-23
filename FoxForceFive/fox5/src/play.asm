; The rules: flying, shooting, being shot at.  And the sound.

; a fresh ship: full shield, cool guns, in the middle
new_ship:   ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            ld a,64
            ld (sightx),a
            ld (lat),a
            ld a,24
            ld (sighty),a
            ld a,MAXSH
            ld (shield),a
            ld a,50                 ; two seconds to look round
            ld (invul),a
            ld a,$FF
            ld (held),a
            call bars
            jp digits
; which of the NV places the ship is in: lat x NV / 128
lane_now:   ld a,(S_NV)
            ld b,a
            ld a,(lat)
            ld e,a
            ld d,0
            ld h,d
            ld l,d
.m:         add hl,de
            djnz .m
            add hl,hl
            ld a,h
            ld (lane),a
            ret

; One picture's worth.  C = this segment is over for us: A = 0 on to (nextseg), 1 shot down, 2 the demo is over.
update:     ld hl,blink
            inc (hl)
            call controls
            ld a,(demo)
            or a
            jr z,.mine
            ld a,(pressed)
            and 16
            jr nz,.enough
            ld hl,(demot)
            dec hl
            ld (demot),hl
            ld a,h
            or l
            jr nz,.auto
.enough:    ld a,2
            scf
            ret
.auto:      call autopilot
            jr .said
.mine:      ld a,(pilot)
            or a
            call nz,autopilot
.said:      ; ---- what this picture says
            ld a,(META)
            rrca
            rrca
            rrca
            rrca
            and 3
            ld (warn),a
            jr z,.quiet
            ld a,(blink)
            and 7
            ld a,5
            call z,sfx
.quiet:     ld a,(META)
            bit 0,a
            ld b,6
            call nz,damage
            ld a,(META+1)           ; somebody says something: message A of the sheet
            or a
            jr z,.nora
            dec a
            add a,a
            ld l,a
            ld h,HIGH(S_MSG)
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call radio
.nora:      call msg_step
            ld a,(talk)
            or a
            jr z,.nt
            dec a
            ld (talk),a
            ld hl,A_PANEL
            call z,panel
.nt:        ld hl,META+3            ; who fires?
            call enemy_fire
            ld hl,META+6
            call enemy_fire
            ld a,(over)
            or a
            jp nz,.falling
            call aim
            call guns
            ld a,(pressed)
            bit 5,a
            call nz,call_wing
            ld hl,lockt
            ld a,(hl)
            or a
            jr z,.nolk
            dec (hl)
.nolk:      ld a,(blink)            ; the shield mends itself, slowly
            and 63
            jr nz,.nomend
            ld hl,shield
            ld a,(hl)
            cp MAXSH
            jr nc,.nomend
            inc (hl)
.nomend:    ld a,(shield)           ; nearly gone: it beeps and says so
            cp 8
            jr nc,.enough2
            ld a,(blink)
            and 31
            jr nz,.enough2
            ld hl,(notet)
            ld a,l
            or a
            jr nz,.beep
            ld hl,s_low
            ld a,(blink)            ; every other time: what to do about it
            and 32
            jr z,.say
            ld a,(wing)
            or a
            jr z,.say
            ld hl,s_help
.say:       ld (note),hl
            ld a,16
            ld (notet),a
.beep:      ld a,5
            call sfx
.enough2:
            ld hl,invul
            ld a,(hl)
            or a
            jr z,.forward
            dec (hl)
.forward:   ; ---- the ship follows the sight across the canyon
            ld a,(sightx)
            sub 8
            ld b,a
            rrca
            rrca
            rrca
            and 15
            add a,b
            add a,2                 ; 0-126 for 8-119
            ld hl,lat
            sub (hl)
            jr c,.lft
            cp 9
            jr c,.go
            ld a,8
            jr .go
.lft:       cp -8
            jr nc,.go
            ld a,-8
.go:        add a,(hl)
            ld (hl),a
            call lane_now
            jr .on
.falling:   inc a                   ; shot down: blasts all over us, then the end
            ld (over),a
            cp 34                   ; Vixen has seen it
            jr nz,.f0
            ld hl,(A_CALLS+8)
            ld a,(g_lives)
            dec a
            jr nz,.call
            ld hl,(A_CALLS+10)
.call:      call radio
            ld a,(over)
.f0:        cp 100
            jr c,.f1
            ld a,1
            scf
            ret
.f1:        ld b,a
            and 3
            jr nz,.on
            ld a,b
            cp 60
            jr nc,.on
            ld a,r
            and 127
            ld (bx),a
            ld a,b
            and 31
            add a,10
            ld (by),a
            ld a,7
            call burst
            ld a,4
            call sfx
.on:        ld hl,notet
            ld a,(hl)
            or a
            jr z,.nn
            dec (hl)
.nn:        ld hl,(pic)
            inc hl
            ld (pic),hl
            ex de,hl
            ld hl,endt              ; the job is done: a moment to enjoy it
            ld a,(hl)
            or a
            jr z,.film
            dec (hl)
            jr nz,.film
            ld a,(S_NEXT)           ; the end of the stage: at once
            inc a
            jr z,.won
            inc (hl)                ; else when the flight is where the next segment's begins (stagelib.py: calm)
            ld a,e
            and 63
            jr z,.won
.film:      ld hl,(S_N)
            or a
            sbc hl,de
            jr nz,.more
            ld a,(over)             ; (falling: round again until it is over)
            or a
            jr nz,.around
            ld a,(S_FLAGS)
            bit 1,a
            jr z,.nofork
            ld a,(lat)              ; a fork: which side are we on?
            cp 64
            jr nc,.won
            jr .alt
.nofork:    and 5
            jr z,.won
            ld a,(need)
            or a
            jr z,.won
.alt:       ld a,(S_ALT)
            jr .to
.won:       ld a,(over)
            or a
            jr nz,.more
            ld a,(S_NEXT)
.to:        ld (nextseg),a
            xor a
            scf
            ret
.around:    ld hl,(S_N)
            dec hl
            ld (pic),hl
.more:      call tick2
            ld a,(blink)            ; (each bar is shown every fourth picture)
            and 3
            call z,bars
            or a
            ret

; ---------------------------------------------------------------- the stick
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
            bit 1,a                 ; W: call a friend
            jr nz,.k3b
            set 5,e
.k3b:       bit 4,a                 ; Q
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
.k6:        ld d,0
            bit 4,a                 ; P: wait
            jr nz,.k7
            inc d
.k7:        ld a,(joyok)
            or a
            jr z,.nojoy
            in a,($2C)              ; joystick 1 (active low)
            cpl
            ld c,a
            rrca                    ; up and down at once, or left and right: that is no joystick
            and c
            and 5
            jr nz,.nojoy
            ld a,c
            and 15
            or e
            ld e,a
            in a,($2E)
            cpl
            or c
            and 16
            or e
            ld e,a
            in a,($2D)              ; its other button
            bit 4,a
            jr nz,.nojoy
            set 5,e
.nojoy:     ld a,d                  ; P: on and off
            ld hl,pheld
            cp (hl)
            ld (hl),a
            jr z,.nop
            or a
            jr z,.nop
            ld a,(pausing)
            xor 1
            ld (pausing),a
.nop:       ld a,(held)
            cpl
            and e
            ld (pressed),a
            and 16                  ; fire goes on, too
            jr z,.nf
            xor a
            ld (pausing),a
.nf:        ld a,e
            ld (held),a
            ret
pheld:      db 0

; The sight: quick to start, quicker if held, stops at once
aim:        ld a,(held)
            rrca
            rrca
            ld c,a                  ; bits 0, 1: left, right
            ld hl,velx
            ld de,sightx
            call .axis
            ld a,(de)
            cp 10                   ; (never over an edge: gen_sight's drawings are not clipped)
            jr nc,.x1
            ld a,10
.x1:        cp 118
            jr c,.x2
            ld a,117
.x2:        ld (de),a
            ld a,(held)
            ld c,a
            ld hl,vely
            ld de,sighty
            call .axis
            ld a,(de)
            cp 5
            jr nc,.y1
            ld a,5
.y1:        cp 47
            jr c,.y2
            ld a,46
.y2:        ld (de),a
            ret
.axis:      ld a,c
            and 3
            jr z,.stop
            cp 3
            jr z,.stop
            dec a
            jr z,.neg
            ld a,(hl)               ; right, down
            or a
            jp p,.p
            xor a
.p:         inc a
            cp 6
            jr c,.set
            ld a,5
            jr .set
.neg:       ld a,(hl)
            or a
            jp m,.n
            xor a
.n:         dec a
            cp -5
            jr nc,.set
            ld a,-5
.set:       ld (hl),a
            ld b,a
            ld a,(de)
            add a,b
            ld (de),a
            ret
.stop:      ld (hl),0
            ret

guns:       xor a
            ld (hitnow),a
            ld hl,heat
            ld a,(hl)
            sub 2
            jr nc,.cool
            xor a
.cool:      ld (hl),a
            ld b,a
            ld a,(hot)
            or a
            jr z,.ok
            ld a,b
            cp 40
            jr nc,.ok
            xor a
            ld (hot),a
.ok:        ld a,(shot)
            or a
            jr z,.ready
            inc a
            cp 5
            jr c,.s
            xor a
.s:         ld (shot),a
            cp 2
            jr nz,.nohit
            ld a,1
            ld (hitnow),a
.nohit:     ld a,(shot)
            or a
            ret nz
.ready:     ld a,(held)
            and 16
            ret z
            ld a,(hot)
            or a
            ret nz
            ld a,1
            ld (shot),a
            ld a,(fired)
            inc a
            jr z,.many
            ld (fired),a
.many:      ld a,b
            add a,12
            ld (heat),a
            cp 96
            jr c,.go
            ld a,1
            ld (hot),a
            ld a,6
            jp sfx
.go:        ld a,1
            jp sfx

; HL -> who fires, x, y
enemy_fire: ld a,(hl)
            or a
            ret z
            ld e,a
            ld d,HIGH(objst)
            ld a,(de)
            or a
            ret nz                  ; not any more
            push hl
            ld iy,balls
            ld de,6
            ld b,4
.f:         ld a,(iy+0)
            or a
            jr z,.free
            add iy,de
            djnz .f
            pop hl
            ret
.free:      pop hl
            ld (iy+0),1
            inc hl
            ld a,(hl)
            ld (iy+1),a
            inc hl
            ld a,(hl)
            ld (iy+2),a
            ld a,(lat)
            ld (iy+3),a
            ld a,7
            jp sfx

; B off the shield
damage:     ld a,(invul)
            ld c,a
            ld a,(over)
            or c
            ld c,a
            ld a,(godmode)
            or c
            ret nz
            ld a,25
            ld (invul),a
            ld a,8
            ld (flash),a
            ld (shake),a
            ld a,8
            call sfx
            ld a,(shield)
            sub b
            jr z,.dead
            jr c,.dead
            ld (shield),a
            ret
.dead:      xor a
            ld (shield),a
            inc a
            ld (over),a
            ld a,45                 ; it shakes, it howls
            ld (shake),a
            ld a,14
            ld (flash),a
            xor a
            ld (notet),a
            ld a,10
            jp sfx

; Enemy (ohdr) is ours: points, its group, the job
scored:     ld hl,(g_kills)
            inc hl
            ld (g_kills),hl
            ld a,3
            call sfx
            ld a,(ohdr)
            ld l,a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld de,S_ENE-3+1
            add hl,de
            ld b,(hl)               ; hundreds
            inc hl
            ld a,(hl)
            push af
            call add_points
            pop af
            ld c,a
            bit 6,a                 ; a big ship: it leaves a shield cell
            call nz,cell_new
            and 31
            jr z,.job
            ld e,a
            ld d,0
            ld hl,grpdown
            add hl,de
            dec (hl)
            jr nz,.job
            ld hl,s_group           ; the whole flock: a bonus
            ld (note),hl
            ld a,25
            ld (notet),a
            push bc
            ld b,10
            call add_points
            pop bc
.job:       bit 7,c
            jr z,digits
            ld hl,need
            ld a,(hl)
            or a
            jr z,digits
            dec (hl)
            jr nz,digits
            ld a,(S_FLAGS)
            rrca
            jr nc,digits
            ld a,30                 ; that was it: on in a second
            ld (endt),a
            ld a,4
            call sfx
            ld a,10
            ld (flash),a
            jr digits
; B hundred points (used by the pages too)
add_score:  call add_points
            jr digits
add_points: ld hl,g_score+3
.c:         inc (hl)
            ld a,(hl)
            cp 10
            jr c,.n
            ld (hl),0
            dec hl
            jr .c
.n:         djnz add_points
            ret
; the digits into the staging rows
digits:     ld de,hscore
            ld b,0                  ; row
.row:       ld hl,g_score
            ld c,6
.dig:       push hl
            push bc
            ld a,(hl)               ; font + 5 x digit + row
            ld l,a
            add a,a
            add a,a
            add a,l
            add a,b
            ld c,a
            ld b,0
            ld hl,FONT
            add hl,bc
            ld a,(hl)
            ld (de),a
            inc de
            pop bc
            pop hl
            inc hl
            dec c
            jr nz,.dig
            inc b
            ld a,b
            cp 5
            jr nz,.row
            ret

; the bars into theirs
bars:       ld a,(shield)
            ld hl,hshield
            ld de,BARG
            ld b,7
            call .bar
            ld a,(heat)
            srl a
            ld hl,hheat
            ld de,BARY
            ld b,12
.bar:       ld c,a
.c:         ld a,c
            cp 4
            jr c,.part
            ld a,4
.part:      push de
            add a,e
            ld e,a
            jr nc,.e
            inc d
.e:         ld a,(de)
            ld (hl),a
            inc hl
            pop de
            ld a,c
            sub 4
            jr nc,.m
            xor a
.m:         ld c,a
            djnz .c
            ret

; HL -> face, line, $FF, line, $FF: the panel is set in MSGBUF a few letters a picture, then shown
radio:      ld (mfrom),hl
            ld a,1
            ld (mstep),a
            ld a,100
            ld (talk),a
            ld a,9
            jp sfx
msg_step:   ld a,(mstep)
            or a
            ret z
            dec a
            jr nz,.words
            ld hl,MSGBUF            ; 1: a clean strip and the face
            ld de,MSGBUF+1
            ld bc,383
            ld (hl),$AA
            ldir
            ld hl,(mfrom)
            ld a,(hl)
            inc hl
            ld (mfrom),hl
            ld hl,FACES
            ld de,36
            or a
            jr z,.f
            ld b,a
.fl:        add hl,de
            djnz .fl
.f:         ld de,MSGBUF
            ld b,12
.fr:        push bc
            ld bc,3
            ldir
            ex de,hl
            ld c,29
            add hl,bc
            ex de,hl
            pop bc
            djnz .fr
            ld hl,MSGBUF+4
            ld (mto),hl
            ld a,2
            ld (mstep),a
            ret
.words:     ld b,5
.l:         push bc
            ld hl,(mfrom)
            ld a,(hl)
            inc hl
            ld (mfrom),hl
            cp $FF
            jr z,.eol
            ld de,(mto)
            call glyph
            ld (mto),de
            pop bc
            djnz .l
            ret
.eol:       pop bc
            ld a,(mstep)
            inc a
            ld (mstep),a
            ld hl,MSGBUF+6*32+4
            ld (mto),hl
            cp 4
            ret c
            xor a
            ld (mstep),a
            ld hl,MSGBUF
            jp panel

; ---------------------------------------------------------------- the wing: each friend comes once a stage, in this order
call_wing:  ld a,(wing)
            or a
            ret z
            ld c,a
            dec a
            and c
            ld (wing),a             ; the lowest bit goes
            ld b,0
.f:         srl c
            jr c,.who
            inc b
            jr .f
.who:       push bc
            ld a,b
            add a,a
            ld e,a
            ld d,0
            ld hl,A_CALLS
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call radio
            pop af
            or a
            jr z,.vixen
            dec a
            jr z,.fennec
            dec a
            jr z,.corsac
            ; ---- Silver: the toughest thing in sight
            ld hl,OBJS
            ld bc,0                 ; B the most so far, C who
.o:         ld a,(hl)
            or a
            jr z,.od
            ld e,a
            ld d,HIGH(objst)
            ld a,(de)
            or a
            jr nz,.on
            inc d
            ld a,(de)
            cp b
            jr c,.on
            ld b,a
            ld c,e
.on:        ld de,5
            add hl,de
            ld e,(hl)
            inc hl
            add hl,de
            add hl,de
            jr .o
.od:        ld a,c
            ld (silv),a
            ret
.vixen:     inc a
            ld (smart),a
            ld a,14
            ld (flash),a
            ld a,4
            jp sfx
.fennec:    ld a,250
            ld (lockt),a
            ret
.corsac:    ld a,225
            ld (invul),a
            ld a,MAXSH
            ld (shield),a
            ret

; ---------------------------------------------------------------- the demo pilot: a fair shot, and it reads the arrows
autopilot:  ld hl,held
            ld (hl),0
            ld a,(warn)
            or a
            jr z,.hunt
            ld (hl),8
            dec a
            jr z,.shoot
            ld (hl),4
            jr .shoot
.hunt:      ld a,(tgx)
            or a
            jr z,.home
            ld c,a
            ld a,(sightx)
            sub c
            jr c,.r
            cp 4
            jr c,.v
            set 2,(hl)
            jr .v
.r:         cp -3
            jr nc,.v
            set 3,(hl)
.v:         ld a,(tgy)
            ld c,a
            ld a,(sighty)
            sub c
            jr c,.d
            cp 3
            jr c,.shoot
            set 0,(hl)
            jr .shoot
.d:         cp -2
            jr nc,.shoot
            set 1,(hl)
.shoot:     ld a,(tgx)
            or a
            ret z
            ld c,a
            ld a,(sightx)
            sub c
            add a,12
            cp 25
            ret nc
            set 4,(hl)
            ret
.home:      ld a,(sightx)
            cp 60
            jr nc,.h1
            set 3,(hl)
            ret
.h1:        cp 69
            ret c
            set 2,(hl)
            ret

waitfs:     call pollfs
            jr z,waitfs
            ret
; ================================================================ sound: one note a picture; the ticks in card.asm play it
snd_reset:  exx
            ld a,(rest)
            ld b,a
            ld c,0
            ld de,0
            ld h,d
            ld l,e
            exx
            ret

; Start effect A, unless a more important one is playing.  Keeps BC, DE, HL.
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
            jr z,.eng
            ld a,(hl)
            inc hl
            ld (sfxp),hl
            or a
            jr z,.end
            cp 3
            jr nc,.tone
            dec a                   ; 1 a random low note, 2 a lower one: rough, but never a hiss
            jr nz,.low
            ld a,r
            and 63
            add a,60
            jr .tone
.low:       ld a,r
            and 31
            add a,18
.tone:      ld h,a
            ld l,0
            srl h
            rr l
            srl h
            rr l
            jr .set
.end:       ld (sfxp+1),a
.eng:       ld c,$20                ; the engine: one speaker bit, half as loud
            ld a,(demo)
            or a
            jr z,.on
            ld c,0                  ; (the demo keeps quiet)
.on:        ld a,(META+2)
            ld hl,velx
            add a,(hl)              ; it works harder in a turn
            jr .tone
.set:       ld a,(demo)
            or a
            jr z,.loud
            ld c,0
.loud:      ld (step),hl
            ex de,hl
            ld h,d
            ld l,e
            srl h
            rr l
            srl h
            rr l
            ld a,e                  ; three quarters of it, for the copy's quicker ticks
            sub l
            ld l,a
            ld a,d
            sbc a,h
            ld h,a
            ld (stepb),hl
            ld a,c
            push de
            exx
            pop de
            ld c,a
            exx
            ret

; 1 guns, 2 a hit, 3 a kill, 4 a big blast, 5 warning, 6 too hot, 7 they fire, 8 we are hit, 9 radio, 10 a ship is lost
sfxtab:     dw fx_gun,fx_zap,fx_kill,fx_big,fx_warn,fx_hot,fx_fire,fx_hurt,fx_radio,fx_die,fx_cell
fx_cell:    db 70,70,88,88,105,105,140,140,140,0
fx_gun:     db 235,150,85,0
fx_zap:     db 60,1,0
fx_kill:    db 1,48,1,36,2,28,2,20,0
fx_big:     db 1,40,2,30,2,24,2,20,2,18,0
fx_warn:    db 125,125,125,0
fx_hot:     db 60,50,60,50,60,50,0
fx_fire:    db 90,130,190,0
fx_hurt:    db 1,30,1,24,1,20,2,18,2,16,0
fx_radio:   db 140,140,186,186,0
fx_die:     db 2,1,2,1,2,2,1,2,220,160,212,154,204,148,196,142,188,136,180,130,172,124,164,118,156,112,148,106,140,100,132,94,124,88,116,82,108,76,100,70
            db 92,64,84,58,76,52,68,46,60,40,52,34,44,28,36,22,1,30,2,24,1,20,2,18,2,16,2,14,0
