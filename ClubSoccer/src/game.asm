; ---------------------------------------------------------------------------
; Match play: input, the controlled player, ball physics, kicks, goals.
; Positions and velocities are in 1/16 iso pixel; velocities are per field
; and applied dt times a frame. The reds (team 0) attack the top goal.
; Ported from the Microbee game: distances on the pitch scaled by 0.84 (its
; pitch is 380 x 556 pixels, ours 318 x 465 iso), speeds and heights kept.
; ---------------------------------------------------------------------------
RUN_S     equ 26                ; controlled player: 1.6 pixels a field straight
RUN_D     equ 18                ;  and diagonally
KICK_S    equ 112               ; a full kick: 7 pixels a field
KICK_D    equ 80
SHOOT_S   equ 112
DRIB_S    equ 34                ; an AI dribble: just faster than a run
TOUCH     equ 6*16              ; a player touches the ball within 7 pixels (|dx| + |dy|)
SHOOT_RANGE equ 134*16          ; shooting range from the goal line
KFREE     equ 13*16             ; a kicked ball is free of everyone but keepers this far
KSLOW     equ 24                ;  unless it is slower than 1.5 pixels a field
KEEPREACH equ 4*16              ; keepers (and a slide) reach 5 pixels further
PRESS     equ 25*16             ; the AI passes with an opponent this close
PASSMAX   equ 184               ; longest pass (score, about pixels)
SLIDE_S   equ 44                ; a slide tackle: 2.75 pixels a field
SLIDE_D   equ 31
SLIDE_T   equ 14                ;  for 14 fields
CLOSE     equ 6*16              ; a dribbling player's reach beyond TOUCH
POSS_D    equ 28*16             ; the ball is still his this near
FBUF_T    equ 24                ; fields a press waits for his next touch
FBUF_P    equ 60                ;  or for a pass to reach him
AFT_T     equ 16                ; aftertouch: fields after our kick
AFT_A     equ 2                 ;  sideways spin (1/16 px a field per field)
AFT_Z     equ 4                 ;  and lift, pulling back
POSE_SLIDE equ 1                ; poses: (ix+15), frames in FD_TAB from entry 20
POSE_KICK equ 2
POSE_CELEB equ 3
POSE_DIVER equ 4
POSE_DIVEL equ 5
HOLD_T    equ 36                ; fields a throw-in / keeper holds the ball
POSE_HOLD equ 6                 ; keeper holding the ball
POSE_THROW equ 7                ; ball over the head for a throw-in
MARKMAX   equ 59*16             ; a defender marks an attacker this near his spot
POSE_HEADER equ 8
POSE_FALL equ 9
POSE_SIT  equ 10
POSE_CEL2 equ 11
GRAV      equ 3                 ; ball height: gravity (1/16 px a field per field)
LOFT      equ 32                ;  a lofted kick (up to ~11 px, ~21 fields in the air)
BOUNCEMIN equ 10
HEAD_LO   equ 5*16              ; feet below 5 px, heads 5-14, keepers to 20
HEAD_HI   equ 14*16
KEEP_HI   equ 20*16
BAR       equ 10*16             ; the crossbar
LONGPASS  equ 59                ; passes this long (pixels) are lofted
HEADREACH equ 6*16              ; a header reaches 7 px further
HEAD_S    equ 64                ; a header: 4 pixels a field
DIVE_V    equ 24                ; a dive: 2.5 pixels a field sideways
DIVE_T    equ 18                ;  for 18 fields
RS_THROW  equ 1                 ; restarts
RS_CORNER equ 2
RS_GOALKICK equ 3
RS_KEEPER equ 4
RS_KICKOFF equ 5
RS_PAUSE  equ 15                ; frames before the taker goes to the ball
RS_WALK   equ 60                ; frames he gets to reach it
RS_KCOOL  equ 8
MSG_GOAL  equ 5
RSMSG:    db 0,2,3,4,0,1        ; message by restart type (MSGS in data.asm)

; ---------------------------------------------------------------- control
; Choose the controlled player (our player nearest the ball, unless the
; current one is on the ball); draw_objects marks him.
pick_ctrl:
        ld a,(mode)             ; only in a match
        or a
        jr z,.off
        ld a,(goalwait)         ; (and not during a celebration)
        or a
        jr nz,.off
        ld a,(rs_type)          ; restarts are taken by the AI
        or a
        jr nz,.off
        ld a,(human)
        or a
        jr nz,.h
.off:   ld a,$FF                ; nobody playing: AI everywhere
        jr .set
.h:     ld a,(slide)            ; mid-slide: he stays
        or a
        ld a,(ctrl)
        jr nz,.set
        ld a,(recv)             ; a pass to one of ours: the receiver takes over
        cp 22
        jr nc,.nr
        cp 11                   ; (carry: a Bee)
        ld a,(humteam)
        adc a,0                 ; 1: his team is ours
        cp 1
        ld a,(recv)
        jr z,.set
.nr:    ld a,(ctrl)
        cp NPEOPLE
        jr nc,.new
        call person_ix          ; keep him while he is near the ball
        call ball_dist
        ld de,3*TOUCH
        or a
        sbc hl,de
        ld a,(ctrl)
        jr c,.set
.new:   ld a,(humteam)          ; our player nearest the ball
        or a
        ld a,(chase0)
        jr z,.set
        ld a,(chase1)
.set:   ld hl,ctrl
        cp (hl)
        ret z
        ld (hl),a
        xor a
        ld (slide),a
        ret

; HL = |ball - person IX| (Manhattan, 1/16 px).
ball_dist:
        ld l,(ix+0)
        ld h,(ix+1)
        ld de,(bx_)
        or a
        sbc hl,de
        jp p,.x
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
.x:     ex de,hl
        ld l,(ix+2)
        ld h,(ix+3)
        push de
        ld de,(by_)
        or a
        sbc hl,de
        pop de
        jp p,.y
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
.y:     add hl,de
        ret

; Person IX (index B) follows the joystick: VX, VY, VSPD, direction, running.
control_player:
        ld a,(ix+15)            ; down or sitting up: still
        cp POSE_FALL
        jr z,.down
        cp POSE_SIT
        jr nz,.up
.down:  ld (ix+13),0
        ld c,0
        ld e,c
        ld d,c
        jp .store
.up:    ld a,(slide)            ; sliding: straight on, fast, until it ends
        or a
        jr z,.ns
        ld c,a
        ld a,(dt)
        ld d,a
        ld a,c
        sub d
        jr nc,.sl1
        xor a
.sl1:   ld (slide),a
        ld a,(svx)
        ld c,a
        ld a,(svy)
        ld e,a
        ld d,SLIDE_S
        ld (ix+13),1
        jp .store
.ns:    ld a,(fedge)            ; fire away from the ball: a slide tackle
        or a
        jr z,.nf
        ld a,(poss)             ; (the ball is his: FIRE plays it)
        or a
        jr nz,.nf
        call ball_dist
        ld de,2*TOUCH
        or a
        sbc hl,de
        jr c,.nf
        ld a,SLIDE_T
        ld (slide),a
        ld a,POSE_SLIDE
        ld e,SLIDE_T
        call set_pose
        ld d,SLIDE_S
        ld a,(fdx)
        or a
        jr z,.sd
        ld a,(fdy)
        or a
        jr z,.sd
        ld d,SLIDE_D
.sd:    ld a,(fdx)
        call .mul
        ld (svx),a
        ld a,(fdy)
        call .mul
        ld (svy),a
        jp control_player
.nf:    ld a,(inp)
        ld c,0                  ; dx
        ld e,0                  ; dy
        bit 2,a
        jr z,.r
        dec c
.r:     bit 3,a
        jr z,.u
        inc c
.u:     bit 0,a
        jr z,.d
        dec e
.d:     bit 1,a
        jr z,.s
        inc e
.s:     ld a,c
        or e
        jr nz,.run
        ld (ix+13),0            ; standing
        ld c,0
        ld e,0
        ld d,0
        jr .store
.run:   ld a,c                  ; facing, for kicks
        ld (fdx),a
        ld a,e
        ld (fdy),a
        ld (ix+13),1
        ld a,c                  ; direction: sideways if dx, else up / down,
        or a                    ; or a diagonal if both
        jr z,.ud
        ld a,e
        or a
        jr z,.sw
        ld a,4                  ; 4 + 2 * up + left
        bit 7,e
        jr z,.dg
        add a,2
.dg:    bit 7,c
        jr z,.dir
        inc a
        jr .dir
.sw:    ld a,2
        bit 7,c
        jr z,.dir
        inc a
        jr .dir
.ud:    xor a
        bit 7,e
        jr z,.dir
        inc a
.dir:   ld (ix+11),a
        ld d,RUN_S
        ld a,c                  ; diagonal: slower on each axis
        or a
        jr z,.str
        ld a,e
        or a
        jr z,.str
        ld d,RUN_D
.str:   ld a,c
        call .mul
        ld c,a
        ld a,e
        call .mul
        ld e,a
.store: ld hl,VX                ; VX = c, VY = e, VSPD = d
        ld a,b
        add a,l
        ld l,a
        jr nc,.v1
        inc h
.v1:    ld (hl),c
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.v2
        inc h
.v2:    ld (hl),e
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.v3
        inc h
.v3:    ld (hl),d
        ret
.mul:   or a                    ; A = sign(A) * D
        ret z
        ld a,d
        ret p
        neg
        ret

; ---------------------------------------------------------------- ball
; Move the ball dt fields (friction 1/32 a field), keep it on the pitch, score
; goals, and let whoever touches it play it. While a restart (throw-in,
; corner, goal kick, keeper's ball, kick-off) is set the ball waits for its
; taker.
ball_update:
        ld a,(goalwait)         ; after a goal: a pause, then kick-off
        or a
        jr z,.nogoal
        dec a
        ld (goalwait),a
        ret nz
        jp wait_over
.nogoal:
        ld a,(rs_type)
        or a
        jp nz,restart_tick
        ld a,(dt)
        ld b,a
.f:     push bc
        ld hl,(bx_)
        ld de,(bvx)
        add hl,de
        ld (bx_),hl
        ld hl,(by_)
        ld de,(bvy)
        add hl,de
        ld (by_),hl
        ld hl,(bz)              ; height: up and down under gravity, bouncing
        ld de,(bvz)
        ld a,h
        or l
        or d
        or e
        jr z,.grd               ; on the ground
        add hl,de
        bit 7,h
        jr z,.air
        ld hl,(bvz)             ; landed: back up at half speed (or settles)
        call abs_hl
        srl h
        rr l
        ld a,h
        or a
        jr nz,.b1
        ld a,l
        cp BOUNCEMIN
        jr nc,.b1
        ld hl,0
.b1:    ld (bvz),hl
        ld hl,0
        ld (bz),hl
        jr .grd
.air:   ld (bz),hl
        ld hl,(bvz)
        ld de,-GRAV
        add hl,de
        ld (bvz),hl
        jr .fr                  ; (no friction in the air)
.grd:   ld hl,bvx
        call friction
        ld hl,bvy
        call friction
.fr:    ld hl,(bz)              ; keepers only reach so high
        ld de,KEEP_HI
        or a
        sbc hl,de
        jr nc,.kf
        ld a,(by_+1)            ; (and not in the middle third)
        cp (PT+150)*16/256
        jr c,.k0
        cp (PB-150)*16/256
        jr c,.kf
.k0:
        ld a,0                  ; keepers are checked every field, so a hard
                                ; shot can't pass through them between frames
        call keeper_reach
        jp c,.kt
        ld a,11
        call keeper_reach
        jp c,.kt
.kf:    pop bc
        dec b
        jp nz,.f
        call ball_bounds
        ld a,(goalwait)
        or a
        ret nz
        ld a,(rs_type)
        or a
        ret nz
        ld a,(kcool)            ; a kick just happened: the kicker lets it get away
        or a
        jr z,.t
        dec a
        ld (kcool),a
.t:     ld hl,(bz)              ; zband: 0 at the feet, 1 head height, 2 keepers only, 3 nobody
        call shr4
        ld a,h
        ld b,3
        or a
        jr nz,.zb
        ld a,l
        ld b,0
        cp HEAD_LO/16
        jr c,.zb
        inc b
        cp HEAD_HI/16
        jr c,.zb
        inc b
        cp KEEP_HI/16
        jr c,.zb
        inc b
.zb:    ld a,b
        ld (zband),a
        cp 3
        ret z
        ld hl,(bvx)             ; a slow ball is anyone's (a nudge that stops
        call abs_hl             ;  short of KFREE was left alone for good)
        push hl
        ld hl,(bvy)
        call abs_hl
        pop de
        add hl,de
        ld de,KSLOW
        or a
        sbc hl,de
        ld a,1
        jr c,.kfs
        ld hl,(bx_)             ; kfree: the ball is KFREE from where it was kicked
        ld de,(kox)
        or a
        sbc hl,de
        call abs_hl
        push hl
        ld hl,(by_)
        ld de,(koy)
        or a
        sbc hl,de
        call abs_hl
        pop de
        add hl,de
        ld de,KFREE
        or a
        sbc hl,de
        sbc a,a
        inc a
.kfs:   ld (kfree),a
        ld a,0                  ; keepers dive at shots
        call keeper_dive
        ld a,11
        call keeper_dive
        ld ix,PEOPLE            ; nearest player touching the ball
        ld b,0
        ld c,$FF
        ld hl,TOUCH
        ld (bestd),hl
.n:     ld a,b
        and 3
        call z,sync_poll
        push bc
        ld a,(bx_+1)            ; (quick: more than 16-32 px away)
        sub (ix+1)
        inc a
        cp 3
        jr nc,.nn
        ld a,(by_+1)
        sub (ix+3)
        inc a
        cp 3
        jr nc,.nn
        call kicker_wait        ; (NC: the kicker, still waiting)
        jr nc,.nn
        ld a,(zband)            ; too high for anyone but keepers
        cp 2
        jr c,.zok
        ld a,(ix+10)
        or a
        jr z,.nn
.zok:
        call owner              ; (a player dribbling it, any time)
        jr z,.own
        ld a,(kfree)            ; near where it was kicked only keepers may touch it
        or (ix+10)
        jr z,.nn
.own:   call ball_dist
        ld a,(ix+10)            ; keepers reach further
        or a
        jr z,.r1
        ld de,KEEPREACH
        ld a,(ix+15)            ; (twice as far in a dive)
        cp POSE_DIVER
        jr c,.r0
        ld de,KEEPREACH+2*16
.r0:    or a
        sbc hl,de
        jr nc,.r1
        ld hl,0
.r1:    ld a,(zband)            ; at head height: a leap for it
        dec a
        jr nz,.r1b
        ld de,HEADREACH
        or a
        sbc hl,de
        jr nc,.r1b
        ld hl,0
.r1b:   ld a,(ix+15)            ; and so does a slide
        cp POSE_SLIDE
        jr nz,.r2
        ld de,KEEPREACH
        or a
        sbc hl,de
        jr nc,.r2
        ld hl,0
.r2:    ld de,(bestd)
        or a
        sbc hl,de
        jr nc,.nn
        add hl,de
        ld (bestd),hl
        pop bc
        ld c,b
        push bc
.nn:    ld de,16
        add ix,de
        pop bc
        inc b
        ld a,b
        cp 22                   ; (not the referee)
        jp nz,.n
        ld a,c
        cp $FF
        call z,own_reach
        ld a,c
        cp $FF
        ret z
        jp touch_ball
.kt:    pop af                  ; (the field loop's counter)
        push bc
        call ball_bounds        ; (a goal first if it is already over the line)
        pop bc
        ld a,(goalwait)
        or a
        ret nz
        ld a,(rs_type)
        or a
        ret nz
        jp touch_ball

; HL = a velocity word: v -= v / 32 (at least 1), and stop when tiny.
friction:                       ; (on |v|, so both directions slow alike)
        ld e,(hl)
        inc hl
        ld d,(hl)
        push hl
        ex de,hl
        call abs_hl             ; A = 1 if it was negative
        push af
        ld d,h
        ld e,l
        srl d
        rr e
        srl d
        rr e
        srl d
        rr e
        srl d
        rr e
        srl d
        rr e
        ld a,d
        or e
        jr nz,.f1
        inc e
.f1:    or a
        sbc hl,de
        jr c,.z
        ld a,h                  ; |v| < 4: stop
        or a
        jr nz,.s
        ld a,l
        cp 4
        jr nc,.s
.z:     ld hl,0
.s:     pop af
        or a
        jr z,.k
        ex de,hl
        ld hl,0
        sbc hl,de
.k:     ex de,hl
        pop hl
        ld (hl),d
        dec hl
        ld (hl),e
        ret

; Over a touchline: a throw-in. Over a goal line: a goal between the posts,
; else a corner or a goal kick. (The Bees attack the top goal.)
ball_bounds:
        ld hl,(bx_)
        ld de,PL*16
        or a
        sbc hl,de
        jr nc,.x1
        ld hl,(PL+1)*16
        jr .side
.x1:    ld hl,(bx_)
        ld de,PR*16
        or a
        sbc hl,de
        jr c,.y0
        ld hl,(PR-1)*16
.side:  ld (bx_),hl
        ld hl,(by_)             ; (keep the throw off the corners)
        ld de,(PT+5)*16
        or a
        sbc hl,de
        jr nc,.s1
        ld hl,(PT+5)*16
        ld (by_),hl
.s1:    ld hl,(by_)
        ld de,(PB-5)*16
        or a
        sbc hl,de
        jr c,.s2
        ld hl,(PB-5)*16
        ld (by_),hl
.s2:    ld a,(lastteam)         ; the other team throws
        xor 1
        call nearest_of
        ld a,RS_THROW
        jp restart
.y0:    ld hl,(by_)
        ld de,PT*16
        or a
        sbc hl,de
        jr nc,.y1
        call in_goal
        ld a,0                  ; top goal: the Bees score
        jp c,goal
        ld a,(lastteam)         ; the Rovers defend the top
        or a
        jr z,.gk1
        ld hl,(PT+2)*16         ; they put it out: a Bees corner
        ld (by_),hl
        call corner_x
        xor a
        call nearest_of
        ld a,RS_CORNER
        jp restart
.gk1:   ld hl,(PT+15)*16        ; a Rovers goal kick
        ld (by_),hl
        call gkick_x
        ld c,11
        ld a,RS_GOALKICK
        jp restart
.y1:    ld hl,(by_)
        ld de,PB*16
        or a
        sbc hl,de
        ret c
        call in_goal
        ld a,1                  ; bottom goal: the Rovers score
        jp c,goal
        ld a,(lastteam)
        or a
        jr nz,.gk0
        ld hl,(PB-2)*16         ; the Bees put it out: a Rovers corner
        ld (by_),hl
        call corner_x
        ld a,1
        call nearest_of
        ld a,RS_CORNER
        jp restart
.gk0:   ld hl,(PB-15)*16        ; a Bees goal kick
        ld (by_),hl
        call gkick_x
        ld c,0
        ld a,RS_GOALKICK
        jp restart

corner_x:                       ; the corner on the ball's side
        ld hl,(bx_)
        ld de,CX*16
        or a
        sbc hl,de
        ld hl,(PL+2)*16
        jr c,.l
        ld hl,(PR-2)*16
.l:     ld (bx_),hl
        ret
gkick_x:                        ; the goal kick on the ball's side of the goal
        ld hl,(bx_)
        ld de,CX*16
        or a
        sbc hl,de
        ld hl,(CX-17)*16
        jr c,.l
        ld hl,(CX+17)*16
.l:     ld (bx_),hl
        ret

in_goal:                        ; carry if |ball x - CX| < GOALW, under the bar
        ld hl,(bx_)
        ld de,CX*16
        or a
        sbc hl,de
        call abs_hl
        ld de,(GOALW-1)*16
        or a
        sbc hl,de
        ret nc
        ld hl,(bz)
        ld de,BAR
        or a
        sbc hl,de
        ret

; C = the outfield player of team A nearest the ball.
nearest_of:
        ld (pt_team),a
        ld hl,$7FFF
        ld (bestd),hl
        ld c,0
        ld ix,PEOPLE
        ld b,0
.l:     push bc
        ld a,(ix+10)
        or a
        jr nz,.nx
        ld a,(ix+14)
        ld hl,pt_team
        cp (hl)
        jr nz,.nx
        call ball_dist
        ld de,(bestd)
        or a
        sbc hl,de
        jr nc,.nx
        add hl,de
        ld (bestd),hl
        pop bc
        ld c,b
        push bc
.nx:    ld de,16
        add ix,de
        pop bc
        inc b
        ld a,b
        cp 22
        jr nz,.l
        ret

; ---------------------------------------------------------------- restarts
; Restart A with taker C: the ball stops where it is; after a pause the
; taker walks to it (see person_target) and plays it.
restart:
        ld (rs_type),a
        cp RS_KEEPER            ; the referee whistles (not for the keeper)
        ld a,SND_WHISTLE
        call nz,snd_play
        xor a
        ld (aft_t),a
        xor a
        ld (rs_held),a
        ld a,(rs_type)
        ld a,c
        ld (rs_taker),a
        ld a,RS_PAUSE
        ld (rs_timer),a
        ld a,RS_WALK
        ld (rs_walk),a
        ld a,$FF
        ld (recv),a
        ld hl,0
        ld (bvx),hl
        ld (bvy),hl
        ld (bz),hl
        ld (bvz),hl
        ld a,(rs_type)
        ld e,a
        ld d,0
        ld hl,RSMSG
        add hl,de
        ld a,(hl)
        jp show_msg

restart_tick:
        ld a,(rs_timer)
        or a
        jr z,.ready
        dec a
        ld (rs_timer),a
        ret
.ready: ld a,(rs_taker)
        call person_ix
        call ball_dist
        ld de,6*16              ; at the ball?
        or a
        sbc hl,de
        jr c,.take
        ld a,(rs_walk)          ; taking too long: he is there
        dec a
        ld (rs_walk),a
        ret nz
        ld hl,(bx_)
        ld (ix+0),l
        ld (ix+1),h
        ld hl,(by_)
        ld (ix+2),l
        ld (ix+3),h
.take:  ld a,(rs_type)          ; a throw-in or the keeper's ball: held a moment first
        cp RS_THROW
        jr z,.hold
        cp RS_KEEPER
        jr nz,.play
.hold:  ld a,(rs_held)
        or a
        jr nz,.held
        inc a
        ld (rs_held),a
        ld a,(rs_type)
        cp RS_THROW
        ld a,POSE_THROW
        jr z,.hp
        ld a,POSE_HOLD
.hp:    ld e,HOLD_T
        call set_pose
        ld a,(rs_taker)         ; standing still
        ld b,a
        ld c,0
        ld d,c
        ld e,c
        jp store_vel
.held:  ld a,(ix+15)
        or a
        ret nz
.play:  xor a
        ld (rs_held),a
        ld a,(ix+14)
        and 1
        ld (lastteam),a
        ld a,(rs_type)
        ld b,a
        xor a
        ld (rs_type),a
        ld a,RS_KCOOL
        ld (kcool),a
        ld a,(rs_taker)
        ld (kicker),a
        call kick_origin
        push bc
        xor a
        call show_msg
        pop bc
        ld a,b
        cp RS_CORNER
        jr z,.corner
        cp RS_GOALKICK
        jr z,.long
        cp RS_KEEPER
        jr z,.long
        xor a                   ; throw-in, kick-off: to the nearest teammate
        call pass_target
        ld a,c
        cp $FF
        jp nz,pass_go
        ld hl,CX*16
        ld (tx),hl
        ld a,40
        jp kick_to
.corner:
        call attack_y           ; across the box
        ld de,30*16
        ld a,(ix+14)
        or a
        jr z,.c1
        ld de,-30*16
.c1:    add hl,de
        ld (ty),hl
        call rand
        and 63
        ld l,a
        ld h,0
        call shl4
        ld de,(CX-32)*16
        add hl,de
        ld (tx),hl
        ld a,100
        call kick_to
        jp loft
.long:  ld hl,MIDY*16           ; upfield to the halfway line
        ld (ty),hl
        call rand
        and 127
        ld l,a
        ld h,0
        call shl4
        ld de,(CX-64)*16
        add hl,de
        ld (tx),hl
        ld a,100
        call kick_to
        jp loft

; HL = the goal line person IX's team attacks.
attack_y:
        ld a,(ix+14)
        and 1
        ld hl,PT*16
        ret z
        ld hl,PB*16
        ret

; ---------------------------------------------------------------- playing it
; Person C touched the ball.
touch_ball:
        xor a                   ; any touch ends the aftertouch
        ld (aft_t),a
        ld a,(kicker)           ; (who had it, for a tackle)
        ld (prevk),a
        ld a,c
        call person_ix
        ld a,$FF
        ld (recv),a
        ld a,(ix+14)
        and 1
        ld (lastteam),a
        ld a,6
        ld (kcool),a
        ld a,c
        ld (kicker),a
        ld a,(prevk)            ; (a player's dribble is free to tackle once he
        cp c                    ;  has run KFREE with it, however often he
        jr nz,.org              ;  touches it)
        ld b,c
        call owner
.org:   call nz,kick_origin
        ld a,(ix+10)            ; a keeper gathers it
        or a
        jr z,.out
        ld l,(ix+0)
        ld h,(ix+1)
        ld (bx_),hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld (by_),hl
        ld a,(ix+14)            ; (stats, by team: after half time the
        and 1                   ;  sides have changed ends)
        ld hl,swapd
        xor (hl)
        ld hl,st_saves
        add a,l
        ld l,a
        jr nc,.sv
        inc h
.sv:    inc (hl)
        ld a,RS_KEEPER
        jp restart
.out:   ld a,(ix+15)            ; a slide that wins it: he goes down
        cp POSE_SLIDE
        call z,tackle_fall
        ld a,(zband)            ; at head height: a header
        dec a
        jp z,header
        ld a,(ctrl)
        cp c
        jr z,.hum
        ld a,(p2blk+ctrl-pblk)  ; the second player's man
        cp c
        jp nz,ai_ball
        call pswap
        call .hum
        jp pswap
.hum:   ld a,(slide)            ; a slide pokes it on
        or a
        jr nz,.drib
        ld a,(inp)              ; the controlled player: fire or chip, now
        and $C0                 ;  or pressed since his last touch
        jr nz,.fire
        ld a,(fbuf)
        or a
        ld a,(fkey)
        jp nz,.fire
        xor a                   ; no fire: it stays at his feet
        ld (kcool),a
        jp dribble_close
.drib:  ld a,1                  ; it runs on ahead of him
        ld (kcool),a
        ld a,c
        jp dribble_on
.fire:  ld (fkey),a
        xor a
        ld (fbuf),a
        call kick_origin
        ld a,AFT_T              ; our kick: aftertouch for a moment
        ld (aft_t),a
        ld a,(pcur)
        ld (aft_p),a
        ld a,(fkey)             ; the arm button (without fire): a chip, up
        rla                     ;  and long the way he faces
        jr nc,.long
        ld a,(ix+14)            ; facing the goal he attacks (the Bees: up)
        or a
        ld a,(fdy)
        jr z,.f0
        neg
.f0:    cp $FF
        jr nz,.pass
        call attack_y           ; and in range: shoot
        push hl
        ld de,(by_)
        or a
        sbc hl,de
        call abs_hl
        ld de,SHOOT_RANGE
        or a
        sbc hl,de
        pop hl
        jr nc,.pass
        ld de,-8*16
        ld a,(ix+14)
        or a
        jr z,.g0
        ld de,8*16
.g0:    add hl,de
        ld (ty),hl
        ld a,(fdx)              ; aim for the post on the side he leans to
        ld hl,CX*16
        ld de,12*16
        or a
        jr z,.s0
        jp p,.s1
        or a
        sbc hl,de
        jr .s0
.s1:    add hl,de
.s0:    ld (tx),hl
        ld a,SHOOT_S
        jp kick_to
.pass:  ld a,2                  ; a teammate in front of him: pass
        call pass_target
        ld a,c
        cp $FF
        jp nz,pass_go
.long:  ld a,(fdx)              ; nobody: a long kick the way he faces
        ld e,a
        ld a,(fdy)
        ld d,a
        ld b,KICK_S
        or e
        jr z,.k0
        ld a,e
        or a
        jr z,.k0
        ld a,d
        or a
        jr z,.k0
        ld b,KICK_D
.k0:    call snd_kick
        push de
        ld a,POSE_KICK
        ld e,8
        call set_pose
        pop de
        ld a,e
        call .sm
        ld (bvx),hl
        ld a,d
        call .sm
        ld (bvy),hl
        jp loft
.sm:    or a                    ; HL = sign(A) * B (keeps DE)
        ld hl,0
        ret z
        ld l,b
        ret p
        ld a,l
        neg
        ld l,a
        dec h
        ret

; The AI on the ball (IX): shoot in range; pass when pressed or now and then;
; else run it on towards goal.  The wings are in wing.asm.
ai_ball:
        call wing_ball          ; (wing.asm)
        ret c
        call attack_y
        ld (ty),hl
        ld de,(by_)
        or a
        sbc hl,de
        call abs_hl
        ld de,SHOOT_RANGE
        or a
        sbc hl,de
        jr nc,.noshot
        push ix                 ; aimed inside the post the keeper isn't covering,
        ld a,(ix+14)            ; give or take 16 pixels (some go wide)
        and 1
        ld a,11                 ; (their keeper)
        jr z,.kp
        xor a
.kp:    call person_ix
        ld l,(ix+0)
        ld h,(ix+1)
        pop ix
        ld de,CX*16
        or a
        sbc hl,de               ; keeper left of the middle: the right post
        ld de,(CX+12)*16
        jr c,.fp
        ld de,(CX-12)*16
.fp:    push de
        call rand
        and 31
        ld l,a
        ld h,0
        call shl4
        ld de,-16*16
        add hl,de
        pop de
        add hl,de
        ld (tx),hl
        ld a,(ix+14)            ; (stats, by team: after half time the
        and 1                   ;  sides have changed ends)
        ld hl,swapd
        xor (hl)
        ld hl,st_shots
        add a,l
        ld l,a
        jr nc,.st
        inc h
.st:    inc (hl)
        ld a,SHOOT_S
        jp kick_to
.noshot:
        call sync_poll
        call opp_near           ; an opponent close: pass if he can
        ld de,PRESS
        or a
        sbc hl,de
        jr c,.pass
        call rand
        and 15
        jr nz,.drib
.pass:  ld a,1                  ; someone ahead
        call pass_target
        ld a,c
        cp $FF
        jp nz,pass_go
        call opp_near           ; nobody, and pressed in our own half: hoof it
        ld de,PRESS
        or a
        sbc hl,de
        jr nc,.drib
        call attack_y           ; (own half: further from the goal we attack than MIDY)
        ld de,(by_)
        or a
        sbc hl,de
        call abs_hl
        ld de,MIDY*16
        or a
        sbc hl,de
        jr c,.drib
        call rand               ; upfield 125 px, a little either side
        and 63
        ld l,a
        ld h,0
        call shl4
        ld de,(CX-32)*16
        add hl,de
        ld (tx),hl
        ld hl,(by_)
        ld de,-125*16
        ld a,(ix+14)
        and 1
        jr z,.h0
        ld de,125*16
.h0:    add hl,de
        ld (ty),hl
        ld a,96
        call kick_to
        jp loft
.drib:  call attack_y
        ld (ty),hl
        call wing_lane          ; down the wing, or in towards the middle
        ld (tx),hl
        ld a,DRIB_S
        jp kick_to

; HL = the distance from the ball to the nearest player of the other team.
opp_near:
        ld a,(ix+14)
        and 1
        xor 1
        ld (pt_team),a
        push ix
        ld hl,$7FFF
        ld (pt_best),hl
        ld ix,PEOPLE
        ld b,22
.l:     push bc
        ld a,(ix+14)
        and 1
        ld hl,pt_team
        cp (hl)
        jr nz,.nx
        call ball_dist
        ld de,(pt_best)
        or a
        sbc hl,de
        jr nc,.nx
        add hl,de
        ld (pt_best),hl
.nx:    ld de,16
        add ix,de
        pop bc
        djnz .l
        pop ix
        ld hl,(pt_best)
        ret

; Find a receiver for passer IX: A = 0 the nearest teammate, 1 the nearest
; one further upfield, 2 the nearest in front of the way the controlled player
; faces. Returns C = him or FF, (tx, ty) = where he is, HL = the score
; (about the distance in pixels).
pass_target:
        ld (pt_mode),a
        ld a,(ix+14)
        and 1
        ld (pt_team),a
        ld hl,PASSMAX
        ld (pt_best),hl
        ld a,$FF
        ld (pt_who),a
        ld iy,PEOPLE
        ld b,0
.l:     call sync_poll
        push bc
        ld a,(iy+10)            ; keepers aren't passed to
        or a
        jp nz,.nx
        ld a,(iy+14)
        ld hl,pt_team
        cp (hl)
        jp nz,.nx
        push iy                 ; nor is the passer himself
        pop hl
        push ix
        pop de
        or a
        sbc hl,de
        jp z,.nx
        ld l,(iy+0)             ; dx, dy in pixels
        ld h,(iy+1)
        ld de,(bx_)
        or a
        sbc hl,de
        call sra4
        ld (pt_dx),hl
        ld l,(iy+2)
        ld h,(iy+3)
        ld de,(by_)
        or a
        sbc hl,de
        call sra4
        ld (pt_dy),hl
        ld a,(pt_mode)
        or a
        jr z,.near
        dec a
        jr z,.ahead
        ld de,(pt_dx)           ; in front: along = dx fdx + dy fdy > 16
        ld a,(fdx)
        call smul1
        push hl
        ld de,(pt_dy)
        ld a,(fdy)
        call smul1
        pop de
        add hl,de
        bit 7,h
        jp nz,.nx
        ld de,13
        or a
        sbc hl,de
        jp c,.nx
        add hl,de
        ld (pt_al),hl
        ld de,(pt_dx)           ; and across = |dx fdy - dy fdx| < along
        ld a,(fdy)
        call smul1
        push hl
        ld de,(pt_dy)
        ld a,(fdx)
        call smul1
        pop de
        ex de,hl
        or a
        sbc hl,de
        call abs_hl
        ld de,(pt_al)
        push hl
        or a
        sbc hl,de
        pop hl
        jr nc,.nx
        add hl,hl               ; score: along + twice across
        add hl,de
        jr .cand
.ahead: ld hl,(pt_dy)           ; upfield by 24 pixels or more
        ld a,(pt_team)
        or a
        jr nz,.a1
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
.a1:    bit 7,h
        jr nz,.nx
        ld de,20
        or a
        sbc hl,de
        jr c,.nx
.near:  ld hl,(pt_dx)           ; |dx| + |dy|, not right beside him
        call abs_hl
        push hl
        ld hl,(pt_dy)
        call abs_hl
        pop de
        add hl,de
        ld de,17
        or a
        sbc hl,de
        jr c,.nx
        add hl,de
.cand:  ld de,(pt_best)
        or a
        sbc hl,de
        jr nc,.nx
        add hl,de
        ld (pt_best),hl
        pop bc
        ld a,b
        ld (pt_who),a
        push bc
        ld l,(iy+0)
        ld h,(iy+1)
        ld (tx),hl
        ld l,(iy+2)
        ld h,(iy+3)
        ld (ty),hl
.nx:    ld de,16
        add iy,de
        pop bc
        inc b
        ld a,b
        cp 22
        jp nz,.l
        ld a,(pt_who)
        ld c,a
        ld hl,(pt_best)
        ret

; Pass to C at (tx, ty), HL pixels away: fast enough to just reach him.
pass_go:
        ld a,c
        ld (recv),a
        ld de,LONGPASS          ; a long one goes in the air
        push hl
        or a
        sbc hl,de
        pop hl
        jr c,.gnd
        ld a,l                  ; lofted: no friction in the air, so about
        srl h                   ; 3/4 of the distance in pixels lands it on him
        rr l
        srl h
        rr l
        sub l
        cp KICK_S
        jr c,.lv
        ld a,KICK_S
.lv:    call kick_to
        jp loft
.gnd:
        srl h                   ; the ball rolls about 2v pixels
        rr l
        ld de,14
        add hl,de
        ld a,h
        or a
        jr nz,.max
        ld a,l
        cp KICK_S
        jr nc,.max
        cp 30
        jr nc,.k
        ld a,30
        jr .k
.max:   ld a,KICK_S
.k:     jp kick_to

smul1:  or a                    ; HL = DE * A, A = -1, 0 or 1
        ld hl,0
        ret z
        ex de,hl
        ret p
        ex de,hl
        or a
        sbc hl,de
        ret
sra4:   sra h
        rr l
        sra h
        rr l
        sra h
        rr l
        sra h
        rr l
        ret

; Kick the ball towards (tx, ty) at speed A (1/16 px a field).
kick_to:
        call snd_kick
        cp 40                   ; a real kick (not a dribble touch): the kick pose
        jr c,.nk
        push af
        ld a,POSE_KICK
        ld e,8
        call set_pose
        pop af
.nk:    ld (kv_s),a             ; any direction (not the 8 a player runs in):
        ld hl,0                 ; v = speed * (dx, dy) / distance
        ld (bvz),hl             ; (along the ground unless lofted after)
        ld hl,(tx)
        ld de,(bx_)
        or a
        sbc hl,de
        call sra4               ; pixels
        ld (kv_dx),hl
        call abs_hl
        ld (kv_ax),hl
        ld hl,(ty)
        ld de,(by_)
        or a
        sbc hl,de
        call sra4
        ld (kv_dy),hl
        call abs_hl
        ld (kv_ay),hl
        ld de,(kv_ax)           ; distance ~ max + min / 2
        or a
        sbc hl,de
        add hl,de
        jr nc,.m                ; HL = |dy| >= |dx|
        ex de,hl
.m:     srl d                   ; HL = max, DE = min
        rr e
        add hl,de
        ld a,h
        or l
        jr nz,.d
        ld (bvx),hl             ; (on the spot)
        ld (bvy),hl
        ret
.d:     ld (kv_d),hl
        ld de,(kv_ax)
        call .c
        ld hl,(kv_dx)
        call .sg
        ld (bvx),hl
        ld de,(kv_ay)
        call .c
        ld hl,(kv_dy)
        call .sg
        ld (bvy),hl
        ret
.c:     ld a,(kv_s)             ; DE = speed * DE / distance
        call umul8
        ld de,(kv_d)
        call udiv16
        ex de,hl
        ret
.sg:    bit 7,h                 ; HL = DE with HL's sign
        ex de,hl
        ret z
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
        ret

; Person A (IX) ran into the ball: it rolls ahead at 1.75 x his velocity, or
; a nudge his way if he is standing.
dribble_on:
        ld hl,VX
        add a,l
        ld l,a
        jr nc,.d1
        inc h
.d1:    ld a,(hl)
        ld c,a
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.d2
        inc h
.d2:    ld b,(hl)
        ld a,c
        or b
        jr nz,.go
        ld a,(fdx)              ; standing: a small nudge the way he faces
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,(fdy)
        add a,a
        add a,a
        add a,a
        ld b,a
.go:    ld a,c
        call .x
        ld (bvx),hl
        ld a,b
        call .x
        ld (bvy),hl
        ret
.x:     ld l,a                  ; HL = A (signed) * 1.75
        ld h,0
        bit 7,a
        jr z,.p
        dec h
.p:     ld d,h
        ld e,l
        sra d
        rr e
        add hl,de
        sra d
        rr e
        add hl,de
        ret

; ---------------------------------------------------------------- goals
goal:
        ld hl,st_goals          ; (stats)
        inc (hl)
        ld hl,gw_next           ; after this pause: the kick-off
        ld (hl),GW_KICKOFF
        push af
        xor 1
        ld (kteam),a            ; the other team kicks off
        pop af
        ld hl,swapd             ; (the score, by team)
        xor (hl)
        ld hl,score
        add a,l
        ld l,a
        jr nc,.s
        inc h
.s:     inc (hl)
        ld a,(hl)
        cp 10
        jr c,.d
        ld (hl),0               ; (one digit each for now)
.d:     call show_score
        ld hl,0
        ld (bvx),hl
        ld (bvy),hl
        ld a,$FF
        ld (recv),a
        ld a,MSG_GOAL
        call show_msg
        ld a,SND_ROAR
        call snd_play
        ld a,CROWD_T            ; the crowd goes up
        ld (crowd_t),a
        call rec_goal
        xor a
        ld (aft_t),a
        ld a,(kteam)            ; the celebration
        xor 1
        call celeb_start
        ld a,90                 ; a pause before the kick-off (the celebration)
        ld (goalwait),a
        ret

show_score:                     ; (the HUD draws the score)
        ret

show_msg:                       ; message A: the HUD shows it
        ld (msgno),a
        ret

; Everyone back to their home positions, the ball on the centre spot, and
; kteam kicks off.
kickoff:
        call celeb_end
        ld ix,PEOPLE
        ld b,NPEOPLE
.p:     ld (ix+15),0
        ld l,(ix+4)
        ld h,(ix+5)
        call shl4
        ld (ix+0),l
        ld (ix+1),h
        ld l,(ix+6)
        ld h,(ix+7)
        call shl4
        ld (ix+2),l
        ld (ix+3),h
        ld de,16
        add ix,de
        djnz .p
        ld hl,CX*16
        ld (bx_),hl
        ld hl,MIDY*16
        ld (by_),hl
        ld a,(kteam)            ; his centre forward takes it
        ld c,9
        or a
        jr z,.k
        ld c,20
.k:     ld a,RS_KICKOFF
        jp restart

; ---------------------------------------------------------------- poses
; Person IX takes pose A for E fields.
set_pose:
        ld (ix+15),a
        push hl
        push de
        call ix_index
        ld de,POSET
        add hl,de
        pop de
        ld (hl),e
        pop hl
        ret
ix_index:                       ; HL = person IX's index
        push ix
        pop hl
        ld de,PEOPLE
        or a
        sbc hl,de
        jp shr4

; Person B (IX) is posing: count down dt fields; at the end he is himself again.
pose_tick:
        ld hl,POSET
        ld a,b
        add a,l
        ld l,a
        jr nc,.a
        inc h
.a:     ld a,(dt)
        ld c,a
        ld a,(hl)
        sub c
        jr nc,.b
        xor a
.b:     ld (hl),a
        ret nz
        ld a,(ix+15)            ; down: sit up a moment
        ld (ix+15),0
        cp POSE_FALL
        ret nz
        ld a,POSE_SIT
        ld e,20
        jp set_pose

; Velocity of person B: VX = C, VY = E, VSPD = D.
store_vel:
        ld hl,VX
        ld a,b
        add a,l
        ld l,a
        jr nc,.v1
        inc h
.v1:    ld (hl),c
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.v2
        inc h
.v2:    ld (hl),e
        ld a,l
        add a,NPEOPLE
        ld l,a
        jr nc,.v3
        inc h
.v3:    ld (hl),d
        ret

; Team A's outfield players stop and throw their arms up.
celebrate:
        ld (pt_team),a
        ld ix,PEOPLE
        ld b,0
.l:     ld a,(ix+10)
        or a
        jr nz,.n
        ld a,(ix+14)
        ld hl,pt_team
        cp (hl)
        jr nz,.n
        push bc
        ld a,POSE_CELEB
        ld e,250
        call set_pose
        pop bc
        push bc
        ld c,0
        ld d,c
        ld e,c
        call store_vel
        pop bc
.n:     ld de,16
        add ix,de
        inc b
        ld a,b
        cp 22
        jr nz,.l
        ret

; Keeper A: a shot coming at his goal, near him but not straight at him: dive.
keeper_dive:
        ld b,a
        call person_ix
        ld a,(ix+15)            ; already down
        or a
        ret nz
        ld hl,(bvy)             ; coming his way, quickly
        ld a,b
        or a
        jr z,.d0                ; (the Bees keeper is at the bottom)
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
.d0:    bit 7,h
        ret nz
        ld de,24
        or a
        sbc hl,de
        ret c
        ld l,(ix+2)             ; within 60 pixels of him
        ld h,(ix+3)
        ld de,(by_)
        or a
        sbc hl,de
        call abs_hl
        ld de,27*16
        or a
        sbc hl,de
        ret nc
        ld hl,(bx_)             ; and 5-40 pixels to one side
        ld e,(ix+0)
        ld d,(ix+1)
        or a
        sbc hl,de
        push hl
        call abs_hl
        ld de,4*16
        or a
        sbc hl,de
        jr c,.no
        ld de,29*16
        or a
        sbc hl,de
        jr nc,.no
        pop hl
        ld c,DIVE_V
        ld a,POSE_DIVER
        bit 7,h
        jr z,.r
        ld c,-DIVE_V
        ld a,POSE_DIVEL
.r:     push bc
        ld e,DIVE_T
        call set_pose
        pop bc
        push bc
        ld a,5                  ; (a leap)
        call jump
        pop bc
        ld e,0
        ld d,e
        jp store_vel
.no:    pop hl
        ret


kick_origin:                    ; the ball is played from here
        ld hl,(bx_)
        ld (kox),hl
        ld hl,(by_)
        ld (koy),hl
        ret

; ---------------------------------------------------------------- in the air
loft:                           ; the kick just made goes up
        ld hl,LOFT
        ld (bvz),hl
        ret

; Person IX (index C) heads the ball: at goal if close, else on upfield
; (the controlled player: the way he faces).
header:
        ld a,(ctrl)
        cp c
        jr z,.hum
        ld a,(p2blk+ctrl-pblk)
        cp c
        jr nz,.ai
        call pswap
        call .hum
        jp pswap
.hum:   ld a,(fdx)              ; his way: a step of 4 px a field
        ld e,a
        ld a,(fdy)
        ld d,a
        ld hl,(bx_)
        ld a,e
        call .st
        ld (tx),hl
        ld hl,(by_)
        ld a,d
        call .st
        ld (ty),hl
        jr .go
.st:    or a                    ; HL += sign(A) * 100 px
        ret z
        ld bc,84*16
        jp p,.p
        ld bc,-84*16
.p:     add hl,bc
        ret
.ai:    call attack_y           ; near goal: at it
        ld (ty),hl
        ld de,(by_)
        or a
        sbc hl,de
        call abs_hl
        ld de,75*16
        or a
        sbc hl,de
        jr nc,.up
        call rand               ; (a third of them wide)
        and 63
        ld l,a
        ld h,0
        call shl4
        ld de,(CX-32)*16
        add hl,de
        ld (tx),hl
        jr .go
.up:    ld hl,(bx_)             ; else 120 px on towards their goal
        ld (tx),hl
        ld hl,(by_)
        ld de,-100*16
        ld a,(ix+14)
        and 1
        jr z,.u0
        ld de,100*16
.u0:    add hl,de
        ld (ty),hl
.go:    ld a,HEAD_S
        call kick_to
        ld hl,12                ; a little lift off the head
        ld (bvz),hl
        ld a,POSE_HEADER        ; (after kick_to's kick pose)
        ld e,12
        call set_pose
        call ix_index           ; and a jump for it
        ld b,l
        ld a,JUMPV
        jp jump

; Slider IX won the ball: if the player he took it from (prevk) is an
; opponent within 14 pixels, he falls (then sits up: see pose_tick).
tackle_fall:
        ld a,(prevk)
        cp 22
        ret nc
        push ix
        push bc
        ld c,a
        ld b,(ix+14)            ; our team
        call person_ix          ; IX = him
        ld a,(ix+10)            ; (not keepers)
        or a
        jr nz,.no
        ld a,(ix+14)
        xor b
        and 1
        jr z,.no                ; a teammate
        ld a,(ix+15)
        cp POSE_FALL
        jr z,.no
        call ball_dist          ; near the ball (so near the tackle)
        ld de,12*16
        or a
        sbc hl,de
        jr nc,.no
        ld a,POSE_FALL
        ld e,40
        call set_pose
        ld b,c
        ld c,0
        ld d,c
        ld e,c
        call store_vel
.no:    pop bc
        pop ix
        ret

; Aftertouch, as in Kick Off: for AFT_T fields after our kick, left or right
; spins the ball that way and pulling back lifts it.
aftertouch:
        ld a,(aft_t)
        or a
        ret z
        ld a,(aft_p)            ; the second player's kick: his stick
        or a
        jr z,.go
        call pswap
        call .go
        jp pswap
.go:    ld a,(aft_t)
        ld hl,dt
        sub (hl)
        jr nc,$+3
        xor a
        ld (aft_t),a
        ld a,(inp)
        ld c,a
        ld a,(dt)
        ld b,a
        add a,a                 ; AFT_A * dt
        ld e,a
        ld d,0
        ld hl,(bvx)
        bit 2,c
        jr z,.r
        or a
        sbc hl,de
.r:     bit 3,c
        jr z,.s
        add hl,de
.s:     ld (bvx),hl
        ld a,(humteam)          ; back: down for the Bees, up for the others
        or a
        ld a,c
        jr z,$+3
        rlca                    ; (up is bit 0, down bit 1)
        bit 1,a
        ret z
        ld a,b                  ; AFT_Z * dt
        add a,a
        add a,a
        ld e,a
        ld hl,(bvz)
        add hl,de
        ld (bvz),hl
        ret
