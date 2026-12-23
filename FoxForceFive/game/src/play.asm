; The rules: flying, shooting, being shot at.  And the sound.

reset:      ld hl,vars
            ld de,vars+1
            ld bc,varsend-vars-1
            ld (hl),0
            ldir
            ld hl,objst
            ld de,objst+1
            ld bc,255
            ld (hl),0
            ldir
            ld hl,ENEMIES           ; how much each takes
            ld de,objhp+1
            ld b,NENEMY
.hp:        ld a,(hl)
            ld (de),a
            inc hl
            inc hl
            inc de
            djnz .hp
            ld a,64
            ld (sightx),a
            ld (lat),a
            ld a,24
            ld (sighty),a
            ld a,NV/2
            ld (lane),a
            ld a,MAXSH
            ld (shield),a
            ld a,$FF
            ld (held),a
            call bars
            jp digits

; One picture's worth.  C = the flight is over.
update:     ld hl,blink
            inc (hl)
            call controls
            ld a,(demo)
            or a
            jr z,.mine
            ld a,(pressed)
            and 16
            scf
            ret nz
            call autopilot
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
            ld a,(META+1)
            or a
            call nz,radio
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
            jr nz,.falling
            call aim
            call guns
            ld a,(blink)            ; the shield mends itself, slowly
            and 63
            jr nz,.nomend
            ld hl,shield
            ld a,(hl)
            cp MAXSH
            jr nc,.nomend
            inc (hl)
.nomend:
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
            add a,8
            rrca
            rrca
            rrca
            rrca
            and 15
            cp NV
            jr c,.lane
            ld a,NV-1
.lane:      ld (lane),a
            jr .on
.falling:   inc a                   ; shot down: blasts all over us, then the end
            ld (over),a
            cp 70
            jr c,.f1
            scf
            ret
.f1:        ld b,a
            and 3
            jr nz,.on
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
.on:        ld hl,(pic)
            inc hl
            ld (pic),hl
            ld a,(META)
            and 4
            jr z,.more
            ld a,128
            ld (over),a
            scf
            ret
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
.k6:        in a,($2C)              ; joystick 1 (active low)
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
            ld a,(held)
            cpl
            and e
            ld (pressed),a
            ld a,e
            ld (held),a
            ret

; The sight: quick to start, quicker if held, stops at once
aim:        ld a,(held)
            rrca
            rrca
            ld c,a                  ; bits 0, 1: left, right
            ld hl,velx
            ld de,sightx
            call .axis
            ld a,(de)
            cp 8
            jr nc,.x1
            ld a,8
.x1:        cp 120
            jr c,.x2
            ld a,119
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
            ret nz
            ld a,25
            ld (invul),a
            ld a,8
            ld (flash),a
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
            ret

; Enemy (ohdr) is ours: points
scored:     ld a,(kills)
            inc a
            ld (kills),a
            ld a,3
            call sfx
            ld a,(ohdr)
            add a,a
            ld e,a
            ld d,0
            ld hl,ENEMIES-1
            add hl,de
            ld b,(hl)               ; hundreds
.h:         ld hl,score+3
.c:         inc (hl)
            ld a,(hl)
            cp 10
            jr c,.n
            ld (hl),0
            dec hl
            jr .c
.n:         djnz .h
; the digits into the staging rows
digits:     ld de,hscore
            ld b,0                  ; row
.row:       ld hl,score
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
            ld hl,font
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
            ld de,barg
            ld b,7
            call .bar
            ld a,(heat)
            srl a
            ld hl,hheat
            ld de,bary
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
barg:       db $FF,$3F,$0F,$03,$00
bary:       db $FF,$7F,$5F,$57,$55

; message A: a pilot's face and words over the panel
radio:      dec a
            add a,a
            ld e,a
            ld d,0
            ld hl,A_RADIO
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call panel
            ld a,75
            ld (talk),a
            ld a,9
            jp sfx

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

; ================================================================ how it went.  C = left alone for a while
results:    call snd_reset
            call waitfs
            call cls
            call waitfs
            ld hl,s_name
            ld de,VRAM+6*32+10
            call print
            call waitfs
            ld hl,s_lost
            ld a,(over)
            rla
            jr nc,.l
            ld hl,s_done
.l:         ld de,VRAM+14*32+9
            call print
            call waitfs
            ld hl,s_score
            ld de,VRAM+25*32+9
            call print
            ld hl,score
            ld b,6
.sc:        push bc
            push hl
            ld a,(hl)
            call glyph
            pop hl
            inc hl
            pop bc
            djnz .sc
            call waitfs
            ld hl,s_hits
            ld de,VRAM+33*32+9
            call print
            ld a,(kills)
            call number
            ld hl,s_of
            call print
            ld a,NENEMY
            call number
            call waitfs
            ld hl,s_rank
            ld de,VRAM+41*32+9
            call print
            ld hl,s_cub             ; Cub, Fox (half of them), Ace (four in five, and through)
            ld a,(kills)
            cp NENEMY/2
            jr c,.rk
            ld hl,s_fox
            cp NENEMY*4/5
            jr c,.rk
            ld a,(over)
            rla
            jr nc,.rk
            ld hl,s_ace
.rk:        call print
            call waitfs
            ld hl,s_again
            ld de,VRAM+54*32+8
            call print
            ld a,$FF
            ld (held),a
            ld de,750               ; 15 seconds
.w:         push de
            call waitfs
            call controls
            pop de
            ld a,(pressed)
            and 16
            ret nz                  ; (carry is clear)
            dec de
            ld a,d
            or e
            jr nz,.w
            scf
            ret
waitfs:     call pollfs
            jr z,waitfs
            ret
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

; ================================================================ sound: one note a picture; the ticks in card.asm play it
snd_reset:  exx
            ld b,$09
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

; 1 guns, 2 a hit, 3 a kill, 4 a big blast, 5 warning, 6 too hot, 7 they fire, 8 we are hit, 9 radio
sfxtab:     dw fx_gun,fx_zap,fx_kill,fx_big,fx_warn,fx_hot,fx_fire,fx_hurt,fx_radio
fx_gun:     db 235,150,85,0
fx_zap:     db 60,1,0
fx_kill:    db 1,48,1,36,2,28,2,20,0
fx_big:     db 1,40,2,30,2,24,2,20,2,18,0
fx_warn:    db 125,125,125,0
fx_hot:     db 60,50,60,50,60,50,0
fx_fire:    db 90,130,190,0
fx_hurt:    db 1,30,1,24,1,20,2,18,2,16,0
fx_radio:   db 140,140,186,186,0
