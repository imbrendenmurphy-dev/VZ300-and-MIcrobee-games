; ---------------------------------------------------------------------------
; Jumps and the goal celebration.
; PH / PVZ: each person's height above the ground (1/4 px) and its speed;
; drawing lifts the sprite by PH / 4. A goal sets celeb: until the kick-off
; the scorer runs to the corner flag, arms out, and knee-slides; his
; teammates run to him and jump about; the other team hang their heads, their
; keeper sits down; the referee points to the centre.
; ---------------------------------------------------------------------------
POSE_AERO  equ 12
POSE_AERO2 equ 13
POSE_KNEE  equ 14
POSE_DEJ   equ 15
POSE_REFPT equ 16
JUMPV      equ 6                ; a jump: 1.5 px a field up, about 5 px high
CELT       equ 250              ; (pose time: renewed while the celebration lasts)

; Person B (IX): his height, dt fields of it. Keeps B, IX.
jump_tick:
        ld hl,PVZ
        ld a,b
        add a,l
        ld l,a
        jr nc,.a
        inc h
.a:     ld c,(hl)               ; C = speed, and the height at PH (PVZ - NPEOPLE)
        ld de,-NPEOPLE
        push hl
        add hl,de
        ld a,(hl)
        or c
        jr nz,.go
        pop hl
        ld a,(ix+15)            ; on the ground: celebrating, he jumps again
        cp POSE_CELEB
        ret nz
        ld (hl),JUMPV
        ret
.go:    ld a,(dt)
        ld e,a
.f:     ld a,(hl)
        add a,c
        jp m,.land
        ld (hl),a
        dec c
        dec e
        jr nz,.f
        pop hl
        ld (hl),c
        ret
.land:  xor a
        ld (hl),a
        pop hl
        ld (hl),a
        ret

; Person B jumps (speed A, 1/4 px a field).
jump:
        push hl
        ld hl,jumpers
        ld (hl),40
        ld hl,PVZ
        add a,0
        push af
        ld a,b
        add a,l
        ld l,a
        jr nc,.a
        inc h
.a:     pop af
        ld (hl),a
        pop hl
        ret

; A goal by team A (kicker: the last to touch it).
celeb_start:
        ld (celteam),a
        ld a,1
        ld (celeb),a
        ld a,(kicker)           ; the scorer, if it was one of them (not an own goal)
        cp 22
        jr nc,.none
        ld c,a
        call person_ix
        ld a,(ix+10)
        or a
        jr nz,.none
        ld a,(ix+14)
        ld hl,celteam
        xor (hl)
        and 1
        ld a,c
        jr z,.set
.none:  ld a,$FF
.set:   ld (scorer),a
        ld a,(scorer)           ; his corner flag: on his side, at the end he attacks
        cp $FF
        ret z
        call person_ix
        ld hl,(PL+5)*16
        ld (cflagx),hl
        ld l,(ix+0)
        ld h,(ix+1)
        ld de,CX*16
        or a
        sbc hl,de
        jr c,.l
        ld hl,(PR-5)*16
        ld (cflagx),hl
.l:     call attack_y
        ld de,7*16
        ld a,(ix+14)
        and 1
        jr z,.t
        ld de,-7*16
.t:     add hl,de
        ld (cflagy),hl
        ret

; During the celebration: person IX (cur_i) gets a target (tx, ty) and speed A,
; and his pose.
celeb_target:
        ld a,(cur_i)
        cp 22
        jr z,.ref
        ld hl,scorer
        cp (hl)
        jr z,.scorer
        ld a,(ix+14)
        ld hl,celteam
        xor (hl)
        and 1
        jr nz,.lost
        ld a,(ix+10)            ; the scoring side's keeper: jumps where he is
        or a
        jr nz,.jump
        ld a,(scorer)           ; the others run to the scorer and jump around him
        cp $FF
        jr z,.jump
        push ix
        call person_ix
        ld l,(ix+0)
        ld h,(ix+1)
        ld (tx),hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld (ty),hl
        pop ix
        call .near
        jr c,.jump
        ld (ix+15),0            ; (running there)
        ld a,30
        ret
.jump:  ld a,POSE_CELEB
        call .pose
        jr .stand
.lost:  ld a,(ix+10)            ; beaten: the keeper sits down, the rest hang their heads
        or a
        ld a,POSE_SIT
        jr nz,.lp
        ld a,POSE_DEJ
.lp:    call .pose
        jr .stand
.ref:   ld a,POSE_REFPT
        call .pose
        jr .stand
.scorer:
        ld hl,(cflagx)
        ld (tx),hl
        ld hl,(cflagy)
        ld (ty),hl
        call .near
        jr c,.knee
        ld a,(frames)           ; arms out, legs going
        and 4
        ld a,POSE_AERO
        jr z,.ap
        ld a,POSE_AERO2
.ap:    call .pose
        ld a,34
        ret
.knee:  ld a,POSE_KNEE          ; down on his knees, sliding on to the flag
        call .pose
        ld a,24
        ret
.stand: ld l,(ix+0)             ; target: where he is
        ld h,(ix+1)
        ld (tx),hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld (ty),hl
        xor a
        ret
.pose:  ld e,CELT
        jp set_pose
.near:  ld l,(ix+0)             ; carry if within 12 px of (tx, ty)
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
        ld de,12*16
        or a
        sbc hl,de
        ret

; Over: everyone down to earth.
celeb_end:
        xor a
        ld (celeb),a
        ld (msgno),a
        ld hl,PHT
        ld b,2*NPEOPLE
.z:     ld (hl),a
        inc hl
        djnz .z
        ret

; ---------------------------------------------------------------- arithmetic
umul8:                          ; HL = A * DE (unsigned)
        ld hl,0
        ld b,8
.l:     add hl,hl
        add a,a
        jr nc,.n
        add hl,de
.n:     djnz .l
        ret
udiv16:                         ; HL = HL / DE (unsigned)
        ld a,h
        ld c,l
        ld hl,0
        ld b,16
.l:     sla c
        rla
        adc hl,hl
        sbc hl,de
        jr nc,.s
        add hl,de
        dec c
.s:     inc c
        djnz .l
        ld h,a
        ld l,c
        ret

