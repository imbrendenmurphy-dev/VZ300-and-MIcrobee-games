; ---------------------------------------------------------------- team play
; Person IX's shape position is in (tx, ty). Defending, a defender marks the
; opponent nearest that spot, goal-side of him; attacking, a forward runs on
; ahead of the ball. Returns A = speed.
role_adjust:
        ld l,(ix+6)             ; HL = how deep his home is in his own half (pixels)
        ld h,(ix+7)
        ld de,MIDY
        or a
        sbc hl,de
        ld a,(ix+14)
        or a
        jr z,.t0
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
.t0:    ld (ra_depth),hl
        ld a,(ix+14)
        ld hl,lastteam
        cp (hl)
        jp z,.attack
        ld hl,(ra_depth)        ; defending: defenders only
        bit 7,h
        jp nz,.shape
        ld de,50
        or a
        sbc hl,de
        jp c,.shape
        ld hl,(by_)             ; and only with the ball in our half
        ld de,MIDY*16
        or a
        sbc hl,de               ; NC: the bottom half (the Bees')
        ld a,(ix+14)
        rla                     ; bit 0 = carry, bit 1 = team
        and 3
        cp 1
        jp z,.shape             ; Bees, ball in the top half
        cp 2
        jp z,.shape             ; Rovers, ball in the bottom half
        ld a,(ix+14)            ; opponents: 11-21 or 0-10
        ld c,11
        or a
        jr z,.o
        ld c,0
.o:     push ix
        ld a,c
        call person_ix
        pop iy                  ; IY = him, IX = the opponents
        ld hl,MARKMAX
        ld (pt_best),hl
        ld a,$FF
        ld (pt_who),a
        ld b,11
.l:     push bc
        ld a,(ix+10)
        or a
        jr nz,.nx
        ld l,(ix+0)
        ld h,(ix+1)
        ld de,(tx)
        or a
        sbc hl,de
        call abs_hl
        push hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(ty)
        or a
        sbc hl,de
        call abs_hl
        pop de
        add hl,de
        ld de,(pt_best)
        or a
        sbc hl,de
        jr nc,.nx
        add hl,de
        ld (pt_best),hl
        ld l,(ix+0)
        ld h,(ix+1)
        ld (pt_dx),hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld (pt_dy),hl
        ld a,1
        ld (pt_who),a
.nx:    ld de,16
        add ix,de
        pop bc
        djnz .l
        push iy
        pop ix
        ld a,(pt_who)
        cp $FF
        jr z,.shape
        ld hl,(pt_dx)           ; on him, 12 pixels nearer our goal
        ld (tx),hl
        ld hl,(pt_dy)
        ld de,12*16
        ld a,(ix+14)
        or a
        jr z,.g0
        ld de,-12*16
.g0:    add hl,de
        ld (ty),hl
        ld a,24
        ret
.shape: ld a,18
        ret
.attack:
        call wing_shape
        ret c
        ld hl,(ra_depth)        ; forwards: home near the halfway line
        call abs_hl
        ld de,25
        or a
        sbc hl,de
        jr nc,.shape
        ld l,(ix+4)             ; x: halfway between his home and the ball
        ld h,(ix+5)
        call shl4
        ld de,(bx_)
        add hl,de
        srl h
        rr l
        ld (tx),hl
        ld hl,(by_)             ; y: 47 pixels ahead of the ball
        ld de,-47*16
        ld a,(ix+14)
        or a
        jr z,.a0
        ld de,47*16
.a0:    add hl,de
        ld a,h                  ; (kept on the pitch)
        bit 7,a
        jr z,.a1
        ld hl,0
.a1:    ld (ty),hl
        ld a,26
        ret

; Chaser IX (AI) heads for the ball; close to an opponent's ball he may slide in.
chase_tackle:
        ld a,(ix+14)
        ld hl,lastteam
        cp (hl)
        jr z,.run
        call ball_dist
        ld de,8*16
        or a
        sbc hl,de
        jr c,.run
        ld de,(24-8)*16
        or a
        sbc hl,de
        jr nc,.run
        call rand
        and 3
        jr nz,.run
        ld a,POSE_SLIDE
        ld e,SLIDE_T
        call set_pose
        ld a,SLIDE_S
        ret
.run:   ld a,(poss)             ; a little slower than a player's man with the
        ld hl,p2blk+poss-pblk   ;  ball, so he can run clear (they still slide
        or (hl)                 ;  in); else a little faster
        and 2
        ld a,29
        ret z
        ld a,24
        ret

; Keeper A: carry (and C = A) if the ball is in his reach now.
keeper_reach:
        ld c,a
        ld b,a
        push bc
        call person_ix
        call kicker_wait
        jr c,.go
        pop bc
        or a                    ; (no carry: not him)
        ret
.go:
        call ball_dist
        ld de,TOUCH+KEEPREACH
        ld a,(ix+15)
        cp POSE_DIVER
        jr c,.n
        ld de,TOUCH+KEEPREACH+2*16
.n:     or a
        sbc hl,de
        pop bc
        ret

; Person B: no carry if he kicked the ball and the cooldown still runs.
kicker_wait:
        ld a,(kcool)
        or a
        scf
        ret z
        ld a,(kicker)
        cp b
        scf
        ret nz
        or a
        ret
