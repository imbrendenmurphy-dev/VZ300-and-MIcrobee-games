; ---------------------------------------------------------------------------
; People: every frame each one moves by their velocity; the AI thinks every
; 4th frame (staggered), keepers every frame.  From the Microbee game's
; main.asm, with distances scaled to our pitch.
; ---------------------------------------------------------------------------
; Every frame each person moves by their velocity; every 4th frame (staggered
; by person) they pick a target and work out a new velocity. The chasers (the
; player of each team nearest the ball) are found every 4th frame, one team
; two frames after the other (so no frame does both).
FAR_HI  equ 6                   ; (high bytes of 1/16 px: 96 px)
people_update:
        ld a,(frames)
        and 1
        jp nz,.move
        ld a,(frames)
        and 2
        jr nz,.ch1
        ld a,$FF
        ld (chase0),a
        ld hl,$7FFF
        ld (best0),hl
        ld ix,PEOPLE
        ld bc,0*256+11          ; B = person, C = where the team ends
        jr .n
.ch1:   ld a,$FF
        ld (chase1),a
        ld hl,$7FFF
        ld (best1),hl
        ld ix,PEOPLE+11*16
        ld bc,11*256+22
.n:     ld a,(ix+10)
        or a
        jr nz,.nn
        ld l,(ix+0)
        ld h,(ix+1)
        ld de,(bx_)
        or a
        sbc hl,de
        call abs_hl
        push hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(by_)
        or a
        sbc hl,de
        call abs_hl
        pop de
        add hl,de
        ex de,hl                ; de = distance
        ld a,(ix+14)
        or a
        jr nz,.t1
        ld hl,(best0)
        or a
        sbc hl,de
        jr c,.nn
        jr z,.nn
        ld (best0),de
        ld a,b
        ld (chase0),a
        jr .nn
.t1:    ld hl,(best1)
        or a
        sbc hl,de
        jr c,.nn
        jr z,.nn
        ld (best1),de
        ld a,b
        ld (chase1),a
.nn:    ld de,16
        add ix,de
        inc b
        ld a,b
        cp c
        jr nz,.n
.move:  ld ix,PEOPLE
        ld b,0
.m:     ld a,b
        and 3
        call z,sync_poll
        push bc
        ld a,(ix+15)            ; a pose runs out
        or a
        call nz,pose_tick
        ld a,(ctrl)             ; the controlled players follow the stick every frame
        cp b
        jr nz,.cp2
        call control_player
        jp .coast
.cp2:   ld a,(p2blk+ctrl-pblk)
        cp b
        jr nz,.ai
        call pswap
        call control_player
        call pswap
        jp .coast
.ai:    ld a,(celeb)            ; a goal: everyone to his part in the celebration
        or a
        jr z,.ai0
        ld a,(frames)
        add a,b
        and 3
        jp nz,.coast
        jr .think
.ai0:   ld a,(ix+15)            ; posing (kick, slide, dive, celebration): no new
        or a                    ; decisions, he carries on as he was
        jp nz,.coast
        ld a,(ix+10)            ; keepers think every frame
        or a
        jr nz,.think
        ld a,(frames)
        add a,b
        and 3
        jp nz,.coast
        ld a,(frames)           ; far from the ball (96 pixels or more either
        add a,b                 ;  way) he is only keeping his place: every
        and 4                   ;  8th frame is enough
        jr z,.think
        ld a,(by_+1)
        sub (ix+3)
        jp p,$+5
        neg
        cp FAR_HI
        jp nc,.coast
        ld a,(bx_+1)
        sub (ix+1)
        jp p,$+5
        neg
        cp FAR_HI
        jp nc,.coast
.think:
        ld a,b                  ; think: target, then the velocity of one step
        ld (cur_i),a
        ld a,(celeb)
        or a
        jr z,.pt
        call celeb_target
        jr .tg
.pt:    call person_target
        call skill_spd
.tg:
        ld l,(ix+0)
        ld h,(ix+1)
        ld (tmpx),hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld (tmpy),hl
        ld hl,tmpx
        call step_toward
        pop bc
        push bc
        ld de,24
        or a
        sbc hl,de
        jr nc,.go
        xor a                   ; there: stand still
        ld (ix+13),a
        ld e,a
        ld d,a
        ld c,a
        jr .setv
.go:    ld (ix+13),1
        ld hl,(s_mx)            ; direction from the step: both ways = a diagonal
        ld a,h
        or l
        jr z,.vert
        ld hl,(s_my)
        ld a,h
        or l
        jr z,.side
        ld a,(s_sy)             ; 4 + 2 * up + left
        add a,a
        ld hl,s_sx
        add a,(hl)
        add a,4
        jr .sd
.side:  ld a,(s_sx)
        add a,2
        jr .sd
.vert:  ld a,(s_sy)
.sd:    ld (ix+11),a
        ld a,(tmpx)             ; velocity = the step just taken (small, signed)
        sub (ix+0)
        ld e,a
        ld a,(tmpy)
        sub (ix+2)
        ld d,a
        ld a,(s_spd)
        ld c,a
.setv:  ld hl,VX
        ld a,b
        add a,l
        ld l,a
        jr nc,.v1
        inc h
.v1:    ld (hl),e
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.v2
        inc h
.v2:    ld (hl),d               ; VY = VX + NPEOPLE
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.v3
        inc h
.v3:    ld (hl),c               ; VSPD = VY + NPEOPLE
.coast: pop bc
        push bc
        ld a,(celeb)            ; (in the air?)
        ld hl,jumpers
        or (hl)
        call nz,jump_tick
        ld hl,VX                ; x += VX, y += VY, phase += VSPD
        ld a,b
        add a,l
        ld l,a
        jr nc,.c1
        inc h
.c1:    ld a,(dt)
        cp 2
        jr nz,.slow
        ld a,(hl)               ; dt 2: twice each
        ld e,a
        add a,a
        sbc a,a
        ld d,a
        sla e
        rl d
        ld a,(ix+0)
        add a,e
        ld (ix+0),a
        ld a,(ix+1)
        adc a,d
        ld (ix+1),a
        ld de,NPEOPLE
        add hl,de
        ld a,(hl)
        ld e,a
        add a,a
        sbc a,a
        ld d,a
        sla e
        rl d
        ld a,(ix+2)
        add a,e
        ld (ix+2),a
        ld a,(ix+3)
        adc a,d
        ld (ix+3),a
        ld de,NPEOPLE
        add hl,de
        ld a,(hl)
        add a,a
        jr .ph
.slow:  ld a,(hl)
        call mul_dt16
.c2:    push hl
        ld l,(ix+0)
        ld h,(ix+1)
        add hl,de
        ld (ix+0),l
        ld (ix+1),h
        pop hl
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.c3
        inc h
.c3:    ld a,(hl)
        call mul_dt16
.c4:    push hl
        ld l,(ix+2)
        ld h,(ix+3)
        add hl,de
        ld (ix+2),l
        ld (ix+3),h
        pop hl
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.c5
        inc h
.c5:    ld a,(hl)
        call mul_dt
.ph:    add a,(ix+12)
        ld (ix+12),a
        ld de,16
        add ix,de
        pop bc
        inc b
        ld a,b
        cp NPEOPLE
        jp nz,.m
        ret

; Target (tx, ty) and speed (A) for person IX, index cur_i.
person_target:
        ld a,(ix+14)
        cp 4
        jp z,.ref
        ld a,(rs_type)          ; a restart: the taker goes to the ball, the
        or a                    ; rest keep their shape
        jr z,.play
        ld a,(cur_i)
        ld hl,rs_taker
        cp (hl)
        jr z,.take
        ld a,(ix+10)
        or a
        jp nz,.keeper
        jr .shape
.take:  ld hl,(bx_)
        ld (tx),hl
        ld hl,(by_)
        ld (ty),hl
        ld a,30
        ret
.play:  ld a,(ix+10)
        or a
        jp nz,.keeper
        ld a,(cur_i)
        ld hl,recv              ; a pass is coming to him: go and meet it
        cp (hl)
        jr z,.chase
        ld hl,chase0
        cp (hl)
        jr z,.chase
        ld hl,chase1
        cp (hl)
        jr z,.chase
.shape: ld hl,(bx_)             ; shape: home + ball offset
        ld de,CX*16
        or a
        sbc hl,de
        call sra_hl
        call sra_hl
        ex de,hl
        ld l,(ix+4)
        ld h,(ix+5)
        call shl4
        add hl,de
        ld (tx),hl
        ld hl,(by_)
        ld de,MIDY*16
        or a
        sbc hl,de
        call sra_hl
        ex de,hl
        ld l,(ix+6)
        ld h,(ix+7)
        call shl4
        add hl,de
        push hl                 ; with the ball the team pushes up 40 pixels;
        ld a,(ix+14)            ; without it, drops back 13
        ld hl,lastteam
        cp (hl)
        ld de,-40*16
        jr z,.sh1
        ld de,13*16
.sh1:   or a                    ; (the Rovers attack downwards)
        jr z,.sh2
        ld hl,0
        or a
        sbc hl,de
        ex de,hl
.sh2:   pop hl
        add hl,de
        ld (ty),hl
        jp role_adjust          ; marking / support runs (game.asm)
.chase: ld hl,(bx_)
        ld (tx),hl
        ld hl,(by_)
        ld (ty),hl
        jp chase_tackle         ; speed 29, or a slide tackle (game.asm)
.keeper:
        ld hl,(bvy)             ; a shot coming at his goal: he has set himself
        ld a,(ix+14)            ; (only a dive will reach it now)
        and 1
        jr z,.kb                ; (the Bees keeper is at the bottom)
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
.kb:    bit 7,h
        jr nz,.kt
        ld de,48
        or a
        sbc hl,de
        jr c,.kt
        ld l,(ix+0)
        ld h,(ix+1)
        ld (tx),hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld (ty),hl
        xor a
        ret
.kt:    ld hl,(bx_)
        ld de,(CX-17)*16
        or a
        sbc hl,de
        jr nc,.k1
        ld hl,(CX-17)*16
        jr .k3
.k1:    ld hl,(bx_)
        ld de,(CX+17)*16+1
        or a
        sbc hl,de
        jr c,.k2
        ld hl,(CX+17)*16
        jr .k3
.k2:    ld hl,(bx_)
.k3:    ld (tx),hl
        ld l,(ix+6)
        ld h,(ix+7)
        call shl4
        ld (ty),hl
        ld de,(by_)             ; quick when the ball is near his goal
        or a
        sbc hl,de
        call abs_hl
        ld de,100*16
        or a
        sbc hl,de
        ld a,32
        ret c
        ld a,22
        ret
.ref:   ld hl,(bx_)
        ld de,33*16
        or a
        sbc hl,de
        ld (tx),hl
        ld hl,(by_)
        ld de,33*16
        add hl,de
        ld (ty),hl
        ld a,20
        ret

; Move the point at HL (x, y in 1/16 px) toward (tx, ty) by A.
; Returns HL = |dx| + |dy| before the move; s_adx, s_ady, s_sx, s_sy set.
step_toward:
        ld (s_pos),hl
        ld (s_spd),a
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld hl,(tx)
        or a
        sbc hl,de
        call abs_hl
        ld (s_adx),hl
        ld (s_sx),a
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(ty)
        or a
        sbc hl,de
        call abs_hl
        ld (s_ady),hl
        ld (s_sy),a
        ld a,(s_spd)
        ld e,a
        ld d,0
        ld hl,(s_ady)           ; |dx| > 2|dy|: straight across
        add hl,hl
        ld bc,(s_adx)
        or a
        sbc hl,bc
        jr nc,.noth
        ld (s_mx),de
        ld hl,0
        ld (s_my),hl
        jr .clamp
.noth:  ld hl,(s_adx)           ; |dy| > 2|dx|: straight up or down
        add hl,hl
        ld bc,(s_ady)
        or a
        sbc hl,bc
        jr nc,.diag
        ld hl,0
        ld (s_mx),hl
        ld (s_my),de
        jr .clamp
.diag:  ld a,e                  ; diagonal: 11/16 of the speed on each axis
        srl a
        ld b,a
        srl a
        srl a
        add a,b
        ld b,a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and $0F
        add a,b
        ld l,a
        ld h,0
        ld (s_mx),hl
        ld (s_my),hl
.clamp: ld hl,(s_adx)
        ld de,(s_mx)
        or a
        sbc hl,de
        jr nc,.c1
        ld hl,(s_adx)
        ld (s_mx),hl
.c1:    ld hl,(s_ady)
        ld de,(s_my)
        or a
        sbc hl,de
        jr nc,.c2
        ld hl,(s_ady)
        ld (s_my),hl
.c2:    ld hl,(s_pos)
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        ld bc,(s_mx)
        ld a,(s_sx)
        or a
        jr nz,.xn
        add hl,bc
        jr .xs
.xn:    or a
        sbc hl,bc
.xs:    ex de,hl
        ld (hl),d
        dec hl
        ld (hl),e
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        ld bc,(s_my)
        ld a,(s_sy)
        or a
        jr nz,.yn
        add hl,bc
        jr .ys
.yn:    or a
        sbc hl,bc
.ys:    ex de,hl
        ld (hl),d
        dec hl
        ld (hl),e
        ld hl,(s_adx)
        ld de,(s_ady)
        add hl,de
        ret
mul_dt16:                       ; DE = A (signed) * dt (1-5), 16-bit. Keeps BC, HL.
        ld e,a
        add a,a
        sbc a,a
        ld d,a
        ld a,(dt)
        dec a
        ret z
        push hl
        ld h,d
        ld l,e
        dec a
        jr z,.x2
        dec a
        jr z,.x3
        add hl,hl
        add hl,hl
        dec a
        jr z,.x4
        add hl,de               ; x5
.x4:    ex de,hl
        pop hl
        ret
.x3:    add hl,hl
.x2:    add hl,de
        ex de,hl
        pop hl
        ret

mul_dt:                         ; A = A * dt (8-bit; small values only)
        push bc
        ld c,a
        ld a,(dt)
        cp 3
        ld a,c
        jr nz,.n3
        add a,a
        add a,c
        pop bc
        ret
.n3:    jr c,.n2
        ld a,(dt)               ; 4 or more: add it up
        ld b,a
        xor a
.g:     add a,c
        djnz .g
        pop bc
        ret
.n2:    ld b,a
        ld a,(dt)
        dec a
        ld a,b
        jr z,.d
        add a,a
.d:     pop bc
        ret


; A = a speed from person_target for person IX: the computer's side runs an
; eighth slower when easy, an eighth faster when hard (one player only).
skill_spd:
        ld e,a
        ld a,(skill)
        cp 1
        ld a,e
        ret z
        ld a,(twoplay)
        ld hl,demo
        or (hl)
        ld a,e
        ret nz
        ld a,(ix+14)            ; the computer's side (not ours, not the referee)
        cp 4
        ld a,e
        ret z
        ld a,(humteam)
        cp (ix+14)
        ld a,e
        ret z
        srl a
        srl a
        srl a
        ld d,a
        ld a,(skill)
        or a
        ld a,e
        jr z,.easy
        add a,d
        ret
.easy:  sub d
        ret
