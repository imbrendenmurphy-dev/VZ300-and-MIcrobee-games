; ---------------------------------------------------------------------------
; Wing play (in the twin area).  The wide men (homes near the touchlines)
; hold the width and push on ahead of the ball; a team-mate in the middle
; looks for them; with the ball they run down the line, then cut inside or
; cross for the forwards and the far winger arriving in the box.
; ---------------------------------------------------------------------------
WIDE    equ 75*16               ; the ball this far from the middle is out wide
WLANE   equ 120                 ; their lane, iso px from the middle
WCROSS  equ 72*16               ; this near the goal line, cross
WBOX    equ 160*16              ; this near, the others get into the box

; wg_d = how far the ball is from the goal line IX's team attacks, HL = how
; far from the middle, wg_s = 1 if that is to the left (low x)
wing_pos:
        call attack_y
        ld de,(by_)
        or a
        sbc hl,de
        call abs_hl
        ld (wg_d),hl
        ld hl,(bx_)
        ld de,CX*16
        or a
        sbc hl,de
        call abs_hl
        ld (wg_s),a
        ret

; The AI player IX on the ball: carry if this played it, else as usual.
wing_ball:
        call sync_poll
        call wing_pos
        ld de,WIDE
        or a
        sbc hl,de
        jr nc,.wide
        ld hl,(wg_d)            ; in the middle: in range he shoots, else one
        ld de,SHOOT_RANGE       ;  touch in four he looks for a winger
        or a
        sbc hl,de
        jr c,.no
        call rand
        and 3
        jr nz,.no
        call rand               ; either one first
        and 1
        ld b,a
        call .find
        ret c
        ld a,b
        xor 1
        ld b,a
        jp .find
.no:    or a
        ret
.wide:  ld hl,(wg_d)
        ld de,SHOOT_RANGE
        or a
        sbc hl,de
        jr nc,.no               ; far out: run on down the line, or pass
        add hl,de
        ld de,WCROSS
        or a
        sbc hl,de
        jr c,.cross
        ld a,(gmin)             ; level with the box: some of the time he cuts
        and 1                   ;  inside (and shoots when he gets there)
        jr z,.cut
        call opp_near           ; else on to the corner, unless he is closed
        ld de,PRESS             ;  down
        or a
        sbc hl,de
        jr c,.cross
        call attack_y
        ld (ty),hl
        call wing_lane
        jr .run
.cut:   call attack_y
        ld (ty),hl
        ld hl,CX*16
.run:   ld (tx),hl
        ld a,DRIB_S
        call kick_to
        scf
        ret
.cross: call rand               ; into the box, 24-39 iso px out, round the middle
        and 15
        add a,24
        ld l,a
        ld h,0
        call shl4
        call ahead
        ex de,hl
        call attack_y
        or a
        sbc hl,de
        ld (ty),hl
        call rand
        and 63
        ld l,a
        ld h,0
        call shl4
        ld de,(CX-32)*16
        add hl,de
        ld (tx),hl
        call rand               ; one of the forwards goes to meet it
        and 1
        add a,9
        ld c,a
        ld a,(ix+14)
        and 1
        jr z,.c0
        ld a,c
        add a,11
        ld c,a
.c0:    ld hl,(tx)
        ld de,(ty)
        call ball_px
        call pass_go
        scf
        ret
; the winger B (0, 1) of IX's team: pass to him if he is in reach and not
; far behind the ball.  Carry if passed.  Keeps B.
.find:  ld a,(ix+14)
        and 1
        add a,a
        add a,b
        ld hl,wing_men
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld c,(hl)
        ld a,(kicker)           ; (himself)
        cp c
        ret z
        push ix
        ld a,c
        call person_ix
        ld l,(ix+0)
        ld h,(ix+1)
        ld (tx),hl
        ld hl,16*16             ; a little ahead of him
        call ahead
        ld e,(ix+2)
        ld d,(ix+3)
        add hl,de
        ld (ty),hl
        pop ix
        ld de,(by_)
        or a
        sbc hl,de               ; upfield of the ball, or not 16 px behind
        call ahead
        bit 7,h
        jp nz,.no
        ld hl,(tx)
        ld de,(ty)
        call ball_px
        ld de,PASSMAX
        or a
        sbc hl,de
        jp nc,.no
        add hl,de
        push bc
        call pass_go
        pop bc
        scf
        ret

; HL = HL the way IX's team attacks (up is negative: team 0)
ahead:  ld a,(ix+14)
        and 1
        ret nz
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
        ret

; HL = how far (HL, DE) is from the ball, in iso px: |dx| + |dy|
ball_px:
        push de
        ld de,(bx_)
        or a
        sbc hl,de
        call abs_hl
        ex (sp),hl
        ld de,(by_)
        or a
        sbc hl,de
        call abs_hl
        pop de
        add hl,de
        jp shr4

; HL = the x IX dribbles towards (for ai_ball): a wide man to his lane,
; anyone else out wide straight on, in the middle a quarter of the way in
wing_lane:
        call wide_man
        ret c
        call wing_pos
        ld de,WIDE
        or a
        sbc hl,de
        ld hl,(bx_)
        ret nc
        ex de,hl
        ld hl,CX*16
        or a
        sbc hl,de
        call sra_hl
        call sra_hl
        add hl,de
        ret

; carry if IX's home is near a touchline; HL = his lane
wide_man:
        ld l,(ix+4)
        ld h,(ix+5)
        ld de,CX
        or a
        sbc hl,de
        call abs_hl
        ld de,100
        or a
        sbc hl,de
        ccf
        ret nc
        or a
        ld hl,(CX+WLANE)*16
        jr z,.r
        ld hl,(CX-WLANE)*16
.r:     scf
        ret

; His team has the ball, IX without it: carry if he has a wing play job,
; (tx, ty) and A = his speed.  (ra_depth: see role_adjust.)
wing_shape:
        ld hl,(ra_depth)        ; (most have none: the quick tests first)
        call abs_hl
        ld a,h
        or a
        jp nz,.no
        ld a,l
        cp 25
        jp c,.fwd
        cp 110                  ; the wide midfielders
        jp nc,.no
        call wide_man
        jp nc,.no
        push hl
        call .wide
        pop hl
        ld (tx),hl
        ld a,c
        or a
        jr nz,.on
        ld a,(ix+5)             ; a cross coming from the other side: to the
        or a                    ;  far post
        ld a,0
        jr nz,$+3               ; (home x over 255: the right)
        inc a
        ld hl,wg_s
        cp (hl)
        jr z,.on
        or a
        ld hl,(CX+40)*16
        jr z,.far
        ld hl,(CX-40)*16
.far:   ld (tx),hl
        ld hl,30*16
        jr .box
.on:    ld hl,(wg_d)            ; on ahead of the ball, short of the goal line
        ld de,80*16
        or a
        sbc hl,de
        jr c,.lim
        ld hl,30*16
        call ahead
        ld de,(by_)
        add hl,de
        jr .ty
.lim:   ld hl,50*16
.box:   call ahead              ; HL out from the goal line
        ex de,hl
        call attack_y
        or a
        sbc hl,de
.ty:    ld (ty),hl
        ld a,26
        scf
        ret
.fwd:   call .wide              ; the forwards: into the box for a cross
        jr nz,.no
        ld l,(ix+4)
        ld h,(ix+5)
        call shl4
        ld (tx),hl
        ld hl,34*16
        jr .box
.no:    or a
        ret
.wide:  call wing_pos           ; A, C = 0: the ball is out wide, and near
        ld de,WIDE              ;  enough for a cross
        or a
        sbc hl,de
        sbc a,a
        ld c,a
        ld hl,(wg_d)
        ld de,WBOX
        or a
        sbc hl,de
        ccf
        sbc a,a
        or c
        ld c,a
        ret

wing_men:                       ; the wide midfielders, by team
        db 5,8, 16,19
