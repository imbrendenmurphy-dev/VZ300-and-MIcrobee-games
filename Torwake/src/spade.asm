; =====================================================================
;  The spade.  (hswing) counts the pictures.  (digging) 0: a blow, seven of them: back, round, and it bites at the third; 1: a dig, eleven: up, in, the foot on it, and the earth flies at the sixth
; =====================================================================
spade:      ld hl,hswing
            ld a,(hl)
            or a
            jr nz,.on
            ld hl,again             ; (fire while the last blow was ending counts, too)
            ld a,(pressed)
            or (hl)
            ld (hl),0
            and 16
            ret z
            call OV_USE             ; a door, a chest?
            ret c
            call digs
            ld (digging),a
            ld hl,hswing
            ld (hl),1
            or a
            ret nz
            ld a,2
            jp sfx
.on:        ld b,a                  ; (as it was)
            inc (hl)
            ld a,(digging)
            or a
            ld a,b
            jr nz,.dig
            cp 4
            jr c,.nk
            ld a,(pressed)
            and 16
            ld hl,again
            or (hl)
            ld (hl),a
            ld a,b
.nk:        cp 7
            jr nc,.end
            cp 2
            ret nz
            call where
            jp OV_STRIKE
.dig:       cp 2
            jr nz,.d1
            call where
            ld a,8
            jp sfx
.d1:        cp 5
            jr nz,.d2
            ld a,11
            call sfx
            jp OV_STRIKE
.d2:        cp 11
            ret c
.end:       xor a
            ld (hswing),a
            ret
REACH:      db 0,6, 0,-12, -12,-3, 12,-3
; ---------------------------------------------------------------- drawing
; -> (px), (py) where our feet are drawn; (tk) which way the blade points, 255 none; (tx), (ty) where it is
pose:       ld bc,(hx)
            ld de,(hy)
            ld a,255
            ld (tk),a
            ld a,(hswing)
            or a
            jp z,.set
            cp 12
            jp nc,.set
            ld l,a
            ld h,0
            ld a,(digging)
            or a
            jp nz,.dig
            push hl                 ; how far we lean into it
            ld bc,LEAN-1
            add hl,bc
            ld b,(hl)
            ld a,(hdir)
            ld c,a
            rra                     ; up and left the other way
            ld a,b
            jr c,.neg1
            bit 1,c
            jr z,.k1
            neg
            jr .k1
.neg1:      bit 1,c
            jr nz,.k1
            neg
.k1:        ld hl,lean
            ld (hl),0
            inc hl
            ld (hl),0
            bit 1,c
            jr z,.vert
            dec hl
            jr .st
.vert:      sra a
.st:        ld (hl),a
            ld hl,lean
            ld bc,(hx)
            ld de,(hy)
            call off
            pop hl
            call .set
            ld a,l                  ; which way it points
            cp 7
            ret nc
            ld bc,ROUND-1
            add hl,bc
            ld b,(hl)
            ld a,(hdir)
            ld hl,FROM
            ld e,a
            ld d,0
            add hl,de
            cp 2
            ld a,b
            jr nz,.cw
            neg
.cw:        add a,(hl)
.point:     and 7
            ld (tk),a
            add a,a
            ld e,a
            ld d,0
            ld hl,HOLD
            add hl,de
            ld bc,(px)
            ld de,(py)
.there:     call off
            ld (tx),bc
            ld (ty),de
            ret
.set:       ld (px),bc
            ld (py),de
            ret
.dig:       push hl
            ld bc,SINK-1
            add hl,bc
            ld a,(hl)
            ld hl,lean
            ld (hl),0
            inc hl
            ld (hl),a
            dec hl
            ld bc,(hx)
            call off
            call .set
            pop hl
            ld a,l
            cp 6
            jr c,.in
            cp 10
            ret nc
            ld a,(hdir)             ; up with the earth
            add a,a
            ld e,a
            ld d,0
            ld h,d
            ld a,l
            ld hl,HEAVE
            add hl,de
            cp 7
            jr c,.h1
            inc hl
.h1:        ld a,(hl)
            jr .point
.in:        push hl                 ; the blade down, before us
            ld a,4
            ld (tk),a
            call hole
            call .there+3           ; (it is there already)
            pop hl
            ld bc,DEEP-1
            add hl,bc
            ld a,(hl)
            call sext
            ld hl,(ty)
            add hl,de
            ld (ty),hl
            ret
LEAN:       db -2,0,4,4,3,2,1
ROUND:      db 0,1,2,2,3,3
FROM:       db 2,6,0,0              ; D from the right, U from the left, L and R from above
SINK:       db -1,-2,0,1,1,-1,-1,0,0,0,0
DEEP:       db -3,-5,1,2,3
HEAVE:      db 3,2, 1,2, 6,7, 2,1
HOLD:       db 0,-10, 9,-7, 11,-2, 9,3, 0,8, -9,3, -11,-2, -9,-7        ; up, and round with the clock

draw_hero:  ld a,(hinv)
            and 2
            jr nz,.fx
            call pose
            call behind
            call c,tool
            ld a,(hswing)           ; the effort of it: another drawing
            sub 3
            cp 3
            ld a,(hdir)
            ld hl,A_EFFORT
            jr c,.eff
            call idler
            ld hl,A_HERO
.eff:       add a,a
            ld e,a
            ld d,0
            add hl,de
            ld bc,(px)
            ld de,(py)
            call draw
            call behind
            call nc,tool
            call pastime
.fx:        ld a,(digging)
            or a
            ld a,(hswing)
            jr nz,.clods
.star:      ld hl,sparkt
            ld a,(hl)               ; (bit 7: it glanced off)
            add a,a
            ret z
            dec (hl)
            ld bc,(sparkx)
            ld de,(sparky)
            dec de
            ld hl,A_STAR
            jr nc,.hard
            ld hl,A_GLINT
.hard:      jp draw
.clods:     sub 6                   ; the earth flies
            cp 5
            jr nc,.star
            ld c,a
            add a,a
            add a,c
            add a,a                 ; x 6
            ld e,a
            ld d,0
            ld hl,CLODS
            add hl,de
            ld b,3
.c:         push bc
            ld bc,(bx)
            ld de,(by)
            call off
            inc hl
            push hl
            ld hl,A_CLOD
            call draw
            pop hl
            pop bc
            djnz .c
            ret
; ---------------------------------------------------------------- left alone for two and a half seconds he looks about, blinks, taps his foot and throws the glass up (or, before he has it, some earth).  -> A = which of his drawings
idler:      ld a,(held)
            ld hl,hswing
            or (hl)
            ld hl,idle
            jr nz,.busy
            inc (hl)                ; (round again after ten seconds)
            ld a,(hl)
            sub 64
            jr c,.plain
            rrca
            rrca
            rrca
            and 15
            ld hl,POSES
            add a,l
            ld l,a
            jr nc,.h
            inc h
.h:         ld a,(hl)
            ld (pastimes),a
            ld l,a
            and 3
            add a,a
            bit 2,l
            ret z
            ld l,a
            ld a,(idle)
            jr .foot
.busy:      ld (hl),0
.plain:     xor a
            ld (pastimes),a
            ld a,(hdir)
            add a,a
            ld l,a
            ld a,(hwalk)
.foot:      rrca
            rrca
            and 1
            or l
            ret
pastime:    ld a,(pastimes)
            ld l,a
            ld a,(idle)
            ld bc,(px)
            bit 4,l
            jr nz,.toss
            bit 3,l
            ret z
            and 7
            cp 4
            ret nc
            ld a,-8
            call .up
            ld hl,A_BLINK
            jr .draw
.toss:      and 15
            cp 8
            jr c,.t
            xor 15
.t:         ld hl,TOSS
            add a,l
            ld l,a
            jr nc,.h
            inc h
.h:         ld a,(hl)
            ld hl,8
            add hl,bc
            ld b,h
            ld c,l
            call .up
            ld a,(quest)
            cp GLASS
            ld hl,A_TINY
            jr nc,.draw
            ld hl,A_CLOD
.draw:      jp draw
.up:        ld hl,(py)
            ld e,a
            ld d,-1
            add hl,de
            ex de,hl
            ret
TOSS:       db -2,-6,-9,-12,-14,-15,-16,-16
idle:       db 0
pastimes:   db 0
CLODS:      db -3,-6, 2,-8, 4,-5,  -6,-10, 3,-13, 8,-9,  -9,-11, 5,-15, 12,-10,  -12,-8, 6,-13, 15,-6,  -14,-1, 8,-5, 17,1
; C = the blade is behind us
behind:     ld a,(digging)
            or a
            jr z,.blow
            ld a,(hdir)
            dec a
            sub 1
            ret
.blow:      ld a,(tk)
            inc a
            and 7                   ; 7, 0, 1
            cp 3
            ret
tool:       ld a,(tk)
            cp 8
            jr nc,.mound
            add a,a
            ld e,a
            ld d,0
            ld hl,A_SPADE
            add hl,de
            ld bc,(tx)
            ld de,(ty)
            call draw
            ld a,(digging)
            or a
            jr nz,.mound
            ld a,(hswing)           ; what the blade leaves in the air
            ld l,a
            ld h,0
            ld de,TRAIL-1
            add hl,de
            ld a,(hl)
            ld (tn),a
            ld a,(tk)
            add a,a
            ld (ta),a
            ld hl,A_GLINT
.t:         ld a,(tn)
            or a
            ret z
            dec a
            ld (tn),a
            ld a,(hdir)
            cp 2
            ld a,(ta)
            jr z,.ccw
            dec a
            dec a
.ccw:       inc a
            and 15
            ld (ta),a
            push hl
            add a,a
            ld e,a
            ld d,0
            ld hl,ARC
            add hl,de
            ld bc,(px)
            ld de,(py)
            call off
            pop hl
            push hl
            call draw
            pop hl
            inc hl
            inc hl
            jr .t
.mound:     ld a,(digging)
            or a
            ret z
            ld a,(hswing)
            cp 3
            ret c
            call hole
            inc de
            inc de
            inc de
            ld hl,A_MOUND
            jp draw
DIGAT:      db 0,6, 0,-16, -10,-3, 10,-3
TRAIL:      db 0,2,3,2,1,0,0
ARC:        db 0,-14, 5,-13, 10,-11, 13,-8, 14,-4, 13,0, 10,3, 5,5, 0,6, -5,5, -10,3, -13,0, -14,-4, -13,-8, -10,-11, -5,-13
digging:    db 0
again:      db 0
near:       db 0
hstop:      db 0
sparkt:     db 0
sparkx:     dw 0
sparky:     dw 0
lean:       db 0,0
tk:         db 0
tn:         db 0
ta:         db 0
px:         dw 0
py:         dw 0
tx:         dw 0
ty:         dw 0
