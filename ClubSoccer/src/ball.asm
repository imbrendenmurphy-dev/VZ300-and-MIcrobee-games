; ---------------------------------------------------------------------------
; How the ball looks (in the twin banks): its trail and its colour.  It is
; 2 x 2 because the players' heads are single yellow pixels, with a blue
; shadow that sets it off from the yellow lines.
; ---------------------------------------------------------------------------
; The ball (2 x 2 pixels, A its stamp), and after a kick a trail of dots where
; it was in the last 3 frames.  (The replay draws it here too.)
ball_at:
        push af
        push de
        ld hl,bhist
        ld a,d                  ; how far it has moved since the last frame
        sub (hl)
        jr nc,$+4
        neg
        ld b,a
        inc hl
        ld a,e
        sub (hl)
        jr nc,$+4
        neg
        add a,a
        add a,b
        cp 4
        jr c,.nt                ; (a dribble: no trail)
        cp 40
        jr nc,.new
        ld hl,bhist
        ld b,3
.t:     push bc
        ld a,(hl)
        inc hl
        ld b,(hl)
        inc b
        inc hl
        push hl
        ld c,1
        call plot_only
        pop hl
        pop bc
        djnz .t
.nt:    ld hl,bhist+3
        ld de,bhist+5
        ld bc,4
        lddr
        pop de
        ld hl,bhist
        ld (hl),d
        inc hl
        ld (hl),e
        jr .b
.new:   pop de                  ; put somewhere else: no trail from there
        ld hl,bhist
        ld b,3
.n:     ld (hl),d
        inc hl
        ld (hl),e
        inc hl
        djnz .n
.b:     pop af
        jp stamp

; A = the ball's colour: yellow, but flashing red while it lies still with
; nobody on it, or is on a line, where yellow is lost.  D = x, E = y.
ball_col:
        ld a,(dby)
        cp 20
        jr c,.fl
        cp 96
        jr nc,.fl
        ld a,d
        cp 11
        jr c,.fl
        cp 238
        jr nc,.fl
        ld a,(poss)
        ld hl,p2blk+poss-pblk
        or (hl)
        and 2
        jr nz,.y
        ld hl,bhist+4           ; where it was 3 frames ago
        ld a,d
        cp (hl)
        jr nz,.y
        inc hl
        ld a,e
        cp (hl)
        jr nz,.y
.fl:    ld a,(frame_no)
        and 8
        ld a,3
        ret nz
.y:     ld a,1
        ret

