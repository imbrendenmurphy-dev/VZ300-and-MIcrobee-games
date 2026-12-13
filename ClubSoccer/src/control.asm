; ---------------------------------------------------------------------------
; A player's man on the ball (in the twin banks): who has it, presses of FIRE
; kept for his next touch, and the ball at his feet.
; ---------------------------------------------------------------------------
; Does this player's man have the ball?  poss = 2: he touched it last, has not
; kicked it and is near it; 1: a pass is on its way to him; 0: no.  With
; either, FIRE plays the ball, never a slide: a press is kept in fbuf until
; his next touch (the ball runs a little ahead of his feet, so a tap nearly
; always falls between two touches).
has_ball:
        ld a,(ctrl)
        ld c,0
        cp 22
        jr nc,.set
        ld hl,recv
        cp (hl)
        jr nz,.nr
        inc c                   ; coming to him
        jr .set
.nr:    ld hl,kicker
        cp (hl)
        jr nz,.set
        ld a,(aft_t)            ; (just kicked, or in the air after his header:
        ld b,a                  ;  on its way)
        ld a,(zband)
        or b
        jr nz,.set
        ld a,(hl)
        call person_ix
        push bc
        call ball_dist
        pop bc
        ld de,POSS_D
        or a
        sbc hl,de
        jr nc,.set
        ld c,2
.set:   ld hl,poss
        ld a,(hl)
        ld (hl),c
        ld b,a
        ld a,c
        cp 2                    ; his now: a blip
        jr nz,.ns
        cp b
        ld a,SND_GOT
        call nz,snd_play
.ns:    ld a,c
        or a
        jr z,.clr               ; (not his: nothing waits)
        ld a,(inp)
        and $40
        ld hl,fedge
        or (hl)
        jr z,.old
        ld (fkey),a
        ld a,FBUF_T
        dec c                   ; (a pass may take longer to arrive)
        jr nz,.keep
        ld a,FBUF_P
        jr .keep
.old:   ld a,(fbuf)             ; a press already waiting runs out
        ld hl,dt
        sub (hl)
        jr nc,.keep
.clr:   xor a
.keep:  ld (fbuf),a
        ret

; Z if person B is a player's man with the ball (changes A and HL).
owner:  ld hl,(ctrl)            ; L = ctrl
        ld a,(poss)
        call .t
        ret z
        ld hl,(p2blk+ctrl-pblk)
        ld a,(p2blk+poss-pblk)
.t:     cp 2
        ret nz
        ld a,l
        cp b
        ret

; Nobody touched it: a player's man with the ball keeps it a little further
; from his feet than that, so it turns and stops with him.  C = him, or $FF.
own_reach:
        ld a,(zband)
        ld hl,kcool
        or (hl)
        ret nz
        ld a,(poss)
        ld hl,(ctrl)
        call .t
        ret c
        ld a,(p2blk+poss-pblk)
        ld hl,(p2blk+ctrl-pblk)
        call .t
        ret c
        ld c,$FF
        ret
.t:     cp 2
        scf
        ccf
        ret nz
        ld a,l
        ld c,a
        call person_ix
        push bc
        call ball_dist
        pop bc
        ld de,TOUCH+CLOSE
        or a
        sbc hl,de
        ret

; Person C (IX), a player's man, has it at his feet: it runs at 1.25 x his
; velocity (and stops when he does), drawn in to his feet by 1/16 of its
; distance a field, so it settles about 6 px ahead of him.
dribble_close:
        ld hl,VX
        ld b,0
        add hl,bc
        ld a,(hl)
        ld de,NPEOPLE
        add hl,de
        ld b,(hl)
        call .x
        ld e,(ix+0)
        ld d,(ix+1)
        ld hl,(bx_)
        call .in
        ld (bvx),hl
        ld a,b
        call .x
        ld e,(ix+2)
        ld d,(ix+3)
        ld hl,(by_)
        call .in
        ld (bvy),hl
        ret
.x:     ld c,a                  ; A = A (signed) * 1.25
        sra c
        sra c
        add a,c
        ret
.in:    ex de,hl                ; HL = A + (his place DE - the ball HL) / 16
        or a
        sbc hl,de
        ld e,a
        rla
        sbc a,a
        ld d,a
        call sra4
        add hl,de
        ret

