; =====================================================================
;  rope.asm - swinging ropes, vines and grapnel lines
;
;  A rope is a pendulum: angle OB_W1 (65536 = a full turn, 0 = straight
;  down, + = swung right), angular speed OB_W2, length OB_L pixels, anchored
;  at OB_X, OB_Y.  Each tick: omega -= sin(angle) * k(L) / 256, then
;  angle += omega (symplectic Euler: energy holds steady).  Ropes with B > 0
;  start swinging by themselves (Pitfall style); vines hang still until
;  grabbed.  Points are plotted every pixel of length, with the 2:3 pixel
;  aspect allowed for (x steps are 1.5 times y steps).
; =====================================================================

i_rope:     ld a,(ix+OB_A)
            ld (ix+OB_L),a
            ld a,(ix+OB_B)            ; initial swing: omega = B * 8
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ld (ix+OB_W2),l
            ld (ix+OB_W2+1),h
            ret
i_vine:     ld a,(ix+OB_A)
            ld (ix+OB_L),a
            ret
i_hook:     ld a,(ix+OB_X)
            sub 2
            ld (ix+OB_X),a
            ld a,(ix+OB_Y)
            sub 1
            ld (ix+OB_Y),a
            ret

; rope_slot: IX -> A = this rope's number (0-2)
rope_slot:  push ix
            pop hl
            ld a,l
            sub LOW(OBJS)
            ret z
            cp OB_SIZE
            ld a,1
            ret z
            inc a
            ret

; ---------------------------------------------------------------------
t_rope:
            ; angular acceleration
            ld a,(ix+OB_W1+1)
            call sin127               ; A = sin, signed
            ld e,a
            ld a,(ix+OB_L)
            call rope_k               ; A = k(L)
            call muls8u8              ; HL = sin * k (signed)
            ; omega -= HL >> 8 (with rounding of the fraction kept simple)
            ld a,h
            ld e,a
            rla
            sbc a,a
            ld d,a                    ; DE = HL >> 8 (signed)
            ld l,(ix+OB_W2)
            ld h,(ix+OB_W2+1)
            or a
            sbc hl,de
            ; Kit on this rope?  pump, climb, let go
            ld a,(p_rope)
            or a
            jr z,.free
            push hl
            call rope_slot
            inc a
            ld b,a
            ld a,(p_rope)
            cp b
            pop hl
            jr nz,.free
            call rope_kit             ; may change HL (omega)
            jr .st
.free:      ld a,(ix+OB_B)            ; driven ropes keep going; others settle
            or a
            jr nz,.st
            ld a,(frame_ct)
            and 3
            jr nz,.st
            ld d,h                    ; omega -= omega / 64
            ld e,l
            sra d
            rr e
            sra d
            rr e
            sra d
            rr e
            sra d
            rr e
            sra d
            rr e
            sra d
            rr e
            or a
            sbc hl,de
.st:        ld (ix+OB_W2),l
            ld (ix+OB_W2+1),h
            ld e,(ix+OB_W1)
            ld d,(ix+OB_W1+1)
            add hl,de
            ld (ix+OB_W1),l
            ld (ix+OB_W1+1),h
            ; Kit free in the air?  try to catch this rope
            ld a,(p_state)
            cp ST_AIR
            ret nz
            ld a,(p_regrab)
            or a
            ret nz
            ld a,(ix+OB_TYPE)
            cp O_HOOK
            ret z
            jp rope_catch

; rope_steps: DE = dx per pixel of length (8.8, x1.5), BC = dy (8.8) for IX's angle
rope_steps:
            ld a,(ix+OB_W1+1)
            call sin127
            ld l,a                    ; dx = sin * 3
            rla
            sbc a,a
            ld h,a
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ex de,hl
            ld a,(ix+OB_W1+1)
            add a,64
            call sin127               ; cos
            ld l,a                    ; dy = cos * 2
            rla
            sbc a,a
            ld h,a
            add hl,hl
            ld b,h
            ld c,l
            ret

; rope_at: A = length along the rope -> HL = x (8.8), DE = y (8.8)
rope_at:
            push af
            call rope_steps
            pop af
            push af
            push bc
            call mulu8s16             ; HL = A * DE
            ld a,(ix+OB_X)
            add a,h
            ld h,a
            pop de
            pop af
            push hl
            call mulu8s16             ; HL = A * DE (dy)
            ld a,(ix+OB_Y)
            add a,h
            ld d,a
            ld e,l
            pop hl
            ret

; rope_catch: Kit's hands near a point of the rope?
rope_catch:
            ; hands: x = p_x, y = p_y - 11
            call rope_steps
            ld (rc_dx),de
            ld (rc_dy),bc
            ld hl,0
            ld a,(ix+OB_X)
            ld h,a
            ld l,$80
            ld (rc_x),hl
            ld a,(ix+OB_Y)
            ld h,a
            ld l,0
            ld (rc_y),hl
            ld b,(ix+OB_L)
            ld c,0                    ; length along the rope
.l:         ld hl,(rc_x)
            ld de,(rc_dx)
            add hl,de
            ld (rc_x),hl
            ld hl,(rc_y)
            ld de,(rc_dy)
            add hl,de
            ld (rc_y),hl
            inc c
            ld a,c
            cp 8
            jr c,.n                   ; not right at the top
            ld a,(rc_x+1)
            ld e,a
            ld a,(p_x+1)
            sub e
            add a,2
            cp 5
            jr nc,.n
            ld a,(rc_y+1)
            ld e,a
            ld a,(p_y+1)
            sub 11
            sub e
            add a,3
            cp 7
            jr nc,.n
            ; caught at length C
            call rope_slot
            inc a
            ld (p_rope),a
            ld a,c
            ld (p_rr+1),a
            xor a
            ld (p_rr),a
            ld a,ST_ROPE
            ld (p_state),a
            ; give the rope Kit's momentum: omega += vx * 24 / L (roughly)
            ld hl,(p_vx)
            ld a,(ix+OB_L)
            call rope_q
            ld e,(ix+OB_W2)
            ld d,(ix+OB_W2+1)
            add hl,de
            ld (ix+OB_W2),l
            ld (ix+OB_W2+1),h
            ld hl,sfx_grab
            ld a,1
            jp sfx
.n:         djnz .l
            ret

; rope_kit: Kit is on this rope.  HL = omega in/out
rope_kit:
            ld a,(in_now)
            bit IN_B_RIGHT,a
            jr z,.nr
            bit 7,h
            jr nz,.nr
            ld de,7
            add hl,de
.nr:        bit IN_B_LEFT,a
            jr z,.nl
            bit 7,h
            jr z,.nl
            ld de,-7
            add hl,de
.nl:        ; keep it sane: |omega| < 1100
            ld de,1100
            bit 7,h
            jr z,.p
            ld de,-1100
            push hl
            or a
            sbc hl,de
            pop hl
            jp p,.ok
            ex de,hl
            jr .ok
.p:         push hl
            or a
            sbc hl,de
            pop hl
            jr c,.ok
            ex de,hl
.ok:        push hl
            ; climb
            ld a,(in_now)
            ld hl,(p_rr)
            bit IN_B_UP,a
            jr z,.nu
            ld de,-$0060
            add hl,de
            ld a,h
            cp 6
            jr nc,.nu
            ld h,6
.nu:        ld a,(in_now)
            bit IN_B_DOWN,a
            jr z,.nd
            ld de,$0060
            add hl,de
            ld a,(ix+OB_L)
            dec a
            cp h
            jr nc,.nd
            ld h,a
.nd:        ld (p_rr),hl
            pop hl
            ret

; rope_place: put Kit where his hands are on his rope (called after the tick)
rope_place:
            ld a,(frame_ct)         ; the rope creaks as it swings
            and 31
            jr nz,.nc
            ld hl,sfx_creak
            xor a
            call sfx
.nc:
            ld a,(p_rope)
            dec a
            ld b,a
            ld ix,OBJS
            or a
            jr z,.g
            ld de,OB_SIZE
.s:         add ix,de
            djnz .s
.g:         ld hl,(p_x)
            ld (p_ox),hl
            ld hl,(p_y)
            ld (p_oy),hl
            ld a,(p_rr+1)
            call rope_at
            ld (p_x),hl
            ex de,hl
            ld de,12*256
            add hl,de
            ld (p_y),hl
            ; face the way the rope swings
            ld a,(ix+OB_W2+1)
            rla
            ld a,0
            rla
            ld (p_face),a
            ret

; rope_letgo: jump off with the swing's momentum
rope_letgo:
            ld hl,(p_x)
            ld de,(p_ox)
            or a
            sbc hl,de
            ; a little extra so the leap carries
            ld d,h
            ld e,l
            sra d
            rr e
            add hl,de
            ld (p_vx),hl
            ld hl,(p_y)
            ld de,(p_oy)
            or a
            sbc hl,de
            ld de,-$00E0
            add hl,de
            ld (p_vy),hl
            xor a
            ld (p_rope),a
            ld a,ST_AIR
            ld (p_state),a
            ld a,1
            ld (p_jcut),a
            ld a,16
            ld (p_regrab),a
            ld hl,sfx_jump
            ld a,1
            jp sfx

; ---------------------------------------------------------------------
; drawing.
d_hook:     ld a,(ix+OB_L)
            or a
            jp nz,d_rope
            ld a,CRF_HOOK
            jp ob_spr
; t_hook: with the grapnel, a jump near the ring throws a line to it
t_hook:
            ld a,(ix+OB_L)
            or a
            jp nz,t_rope              ; a line is out: swing like a rope
            ld a,(have_grapnel)
            or a
            ret z
            ld a,(p_state)
            cp ST_AIR
            ret nz
            ld a,(p_regrab)
            or a
            ret nz
            ld a,2
            call dist_x
            cp 14
            ret nc
            ; hands 10..40 pixels below the ring
            ld a,(p_y+1)
            sub 11
            sub (ix+OB_Y)
            ret c
            cp 10
            ret c
            cp 40
            ret nc
            ld (ix+OB_L),a
            ; the line hangs from the ring's middle
            ld a,(ix+OB_X)
            add a,2
            ld (ix+OB_X),a
            inc (ix+OB_Y)
            ld (ix+OB_W1),0
            ld (ix+OB_W1+1),0
            ld hl,(p_vx)
            ld a,(ix+OB_L)
            call rope_q
            ld (ix+OB_W2),l
            ld (ix+OB_W2+1),h
            call rope_slot
            inc a
            ld (p_rope),a
            ld a,(ix+OB_L)
            ld (p_rr+1),a
            xor a
            ld (p_rr),a
            ld a,ST_ROPE
            ld (p_state),a
            ld hl,sfx_grab
            ld a,1
            jp sfx

; hook_release: the line goes back on the ring when Kit lets go
hook_release:
            ld a,(ix+OB_TYPE)
            cp O_HOOK
            ret nz
            ld (ix+OB_L),0
            ld a,(ix+OB_X0)
            sub 2
            ld (ix+OB_X),a
            ld a,(ix+OB_Y0)
            sub 1
            ld (ix+OB_Y),a
            ret

; ---------------------------------------------------------------------
; maths
; sin127: A = angle (256 = turn) -> A = 127 sin, signed
sin127:
            ld l,a
            ld h,HIGH(sintab)
            ld a,(hl)
            ret

; rope_k: A = length -> A = 1472 / length (pendulum stiffness)
rope_k:
            ld l,a
            ld h,HIGH(ktab)
            ld a,(hl)
            ret

; rope_q: HL = vx (8.8), A = length -> HL = omega for that speed
rope_q:
            push hl
            ld l,a
            ld h,HIGH(qtab)
            ld a,(hl)
            pop hl
            ; HL = (HL * A) >> 8, signed HL
            ex de,hl
            ld b,a
            bit 7,d
            jr z,.p
            xor a
            sub e
            ld e,a
            sbc a,a
            sub d
            ld d,a
            call .mul
            xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
            ret
.p:         call .mul
            ret
.mul:       ; HL = DE * B >> 8
            ld hl,0
            ld c,0
            ld a,b
.l:         or a
            jr z,.d
            srl a
            jr nc,.s
            push af
            ld a,c
            add a,e
            ld c,a
            ld a,l
            adc a,d
            ld l,a
            ld a,h
            adc a,0
            ld h,a
            pop af
.s:         sla e
            rl d
            jr .l
.d:         ; result (H:L:C) >> 8 = H:L
            ret

; muls8u8: E = signed, A = unsigned -> HL = E * A (signed 16)
muls8u8:
            ld h,0
            ld l,a
            ld d,0
            bit 7,e
            jr z,.m
            ld a,e
            neg
            ld e,a
            call .m
            xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
            ret
.m:         ; HL = L * E (unsigned)
            ld a,l
            ld hl,0
.l:         or a
            ret z
            srl a
            jr nc,.s
            add hl,de
.s:         sla e
            rl d
            jr .l

; mulu8s16: A (0-255) * DE (signed) -> HL (signed, low 16 bits)
mulu8s16:
            ld hl,0
.l:         or a
            ret z
            srl a
            jr nc,.s
            add hl,de
.s:         sla e
            rl d
            jr .l


