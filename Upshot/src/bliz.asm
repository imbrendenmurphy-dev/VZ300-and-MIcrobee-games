; BLIZZARD: break the ice, then hit the tower three times and everything freezes.  Wind, a whirlwind that throws the ball up, a loop for x 3
newt:       ld hl,ONOFF+ID_B1
            ld b,4
.b:         ld (hl),1
            inc hl
            djnz .b
            xor a
            ld (hits),a
            ld (gust),a
            ld (again),a
            ld a,2
            ld (ONOFF+ID_LOOP),a
            ret
tick:       xor a
            ld (fxwind),a
            ld hl,again
            call down1
            ld a,(magt)             ; the whirlwind is ready again
            cp 1
            sbc a,a
            and 1
            ld (ONOFF+ID_WHIRL),a
            ld a,(frz)
            cp 1
            sbc a,a
            and 2
            ld (ONOFF+ID_LOOP),a
            ld a,(state)            ; the wind: two and a half seconds in ten
            dec a
            ret nz
            ld hl,gust
            inc (hl)
            ld a,(hl)
            cp 250
            jr c,.g
            ld (hl),0
            xor a
            ld (ONOFF+ID_GUSTL),a
            ld (ONOFF+ID_GUSTR),a
            ret
.g:         cp 188
            ret c
            jr nz,.blow
            ld hl,ONOFF+ID_GUSTL
            ld a,r
            and 2
            jr z,.l
            inc hl
.l:         ld (hl),2
            ld a,16
            call sfx
            ld hl,s_gust
            ld a,40
            jp say
.blow:      ld a,(ONOFF+ID_GUSTL)   ; seen all over
            or a
            ld a,1
            jr z,.way
            inc a
.way:       ld (fxwind),a
            ld a,(py+1)             ; not down at the flippers, where the ball may be held
            cp 11
            ret c
            ld de,-WIND
            ld a,(ONOFF+ID_GUSTL)
            or a
            jr nz,.push
            ld de,WIND
.push:      ld hl,(vx)
            call satadd
            ld (vx),hl
            ret
broken:     ld hl,ONOFF+ID_B1       ; Z = all the ice is gone
            ld b,4
            xor a
.l:         or (hl)
            inc hl
            djnz .l
            or a
            ret
bar:        ld a,5
            call sfx
            ld bc,$0201
            call score
            call broken
            ret nz
            ld a,2
            ld (ONOFF+ID_TOWER),a
            ld a,4
            ld (flash),a
            ld bc,$0101
            call score
            ld hl,SHATTERU          ; cracks, and then it flies apart
            ld b,NSHATTERU
            ld de,32*256+11
            ld a,5
            call moment
            ld hl,s_open
            ld a,60
            jp say
obj:        ld a,(again)
            or a
            ret nz
            ld a,10
            ld (again),a
            ld a,5
            call sfx
            ld bc,$0305
            call score
            call broken
            ret nz
            ld a,3
            ld (flash),a
            ld bc,$0205
            call score
            ld hl,hits
            inc (hl)
            ld a,(hl)
            cp 3
            jp nc,jackpot
            ld a,13
            jp sfx
ramp:       ld a,250
            ld (frz),a
            ld a,3
            ld (flash),a
            ld a,13
            call sfx
            ld bc,$0202
            call score
            ld hl,s_loop
            ld a,60
            jp say
mag:        ld hl,WHIRLU
            ld b,NWHIRLU
            ld de,1*256+1
            ld a,SND_RIDE
            call moment
            ld a,r
            and 31
            sub 16
            ld h,a
            ld l,0
            ld (vx),hl
            ld hl,U_THROW
            ld (vy),hl
cup:        ret
goal:       call broken
            ld hl,s_goal
            ret nz
            ld hl,s_tower
            ret
hits:       db 0
gust:       db 0
again:      db 0
s_goal:     txt "BREAK THE ICE"
s_open:     txt "THE ICE IS BROKEN"
s_tower:    txt "HIT THE TOWER X 3"
s_gust:     txt "HOLD ON: WIND!"
s_loop:     txt "WARM: ALL X 3"
