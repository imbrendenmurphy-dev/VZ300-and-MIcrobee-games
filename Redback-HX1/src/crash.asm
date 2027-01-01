; ================================================================ the HX-1 is shot down: hit, the tail breaks off, it spins down burning, and the impact.  One unit, always there ($F800)
; build.py puts the addresses and the patterns (tools/fx.py) round this.  (dead_t): 255 while it falls, then what is left of the wait
VRAM        equ $7000
BUF         equ $9800
ROWS        equ 56
SPRITES     equ $B800
S_BOOM      equ 7
MH_WORLD    equ $B000+3
DRONEUP     equ 8
MH_PX       equ $B000+8
MH_PY       equ $B000+10
BREAK       equ 12                  ; pictures until the tail goes
CATCH       equ 38                  ; here the blades bite once more
LIE         equ 62                  ; how long the wreck burns
            org $F800
            jp begin
            jp step
            jp pose
            jp wet
            jp drone

begin:      ld hl,c_vars
            ld b,c_end-c_vars
            xor a
.z:         ld (hl),a
            inc hl
            djnz .z
            ld (blink),a
            ld (turn),a
            dec a
            ld (dead_t),a
            ld a,3
            ld (spin),a
            call us
            call boom_xy
            ld a,S_BOOM
            call sfx
            ld a,M_MAYDAY
            jp say

; DE, HL = where we are in the air
us:         ld a,(alt)
            ld c,a
            ld de,(px)
            ld hl,(py)
            ld b,0
            or a
            sbc hl,bc
            ret
boom_xy:    ld a,18
boom_d:     ex de,hl                ; (boom_in wants x in HL, y in DE)
            call boom_in
            ex de,hl
            ret

; once a picture while (dead_t) is not 0.  -> A and Z: what is left
step:       ld a,(dead_t)
            inc a
            jp nz,down
            ld hl,t
            inc (hl)
            ld a,(hl)
            cp BREAK
            jr c,.a
            jr nz,.b
            ; ---- the tail goes
            ld hl,BROKEN            ; from here on the pictures without it
            ld (hf_base+1),hl
            ld hl,0
            ld (lastp),hl
            call tail
            ld (d1+1),de
            ld (d1+3),hl
            ld a,1
            ld (d1),a
            call boom_xy
            ld a,S_BOOM
            call sfx
            jr .a
.b:         cp BREAK+9              ; then it howls
            jr nz,.nh
            ld hl,howl
            ld (sfxp),hl
            ld a,6
            ld (sfxpri),a
            ld a,(t)
.nh:        cp CATCH
            jr nz,.nc
            xor a
            ld (vz),a
            ld a,(t)
.nc:        rra
            jr c,.a
            ld hl,spin              ; round, faster and faster
            ld a,(hl)
            cp 27
            jr nc,.a
            inc (hl)
.a:         ld a,(hd8)
            ld hl,spin
            add a,(hl)
            ld (hd8),a
            ; ---- on along its way, less and less, and round in a circle that grows tighter
            ld hl,(px)
            ld (ox),hl
            ld hl,(py)
            ld (oy),hl
            ld hl,0
            ld de,(vx)
            call ease4
            ld (vx),hl
            ld de,px_f
            call go_on
            ld hl,0
            ld de,(vy)
            call ease4
            ld (vy),hl
            ld de,py_f
            call go_on
            ld a,(t)
            cp BREAK
            jr c,.nr
            call ahead              ; (the view stays behind, so that one sees it go round)
            push bc
            ld de,ofx
            ld bc,30*256+96
            call round
            ld de,px_f
            call go_on
            pop hl
            ld de,ofy
            ld bc,23*256+45
            call round
            ld de,py_f
            call go_on
.nr:        ld hl,(px)
            ld bc,20
            ld de,(MH_PX)
            call between
            ld (px),hl
            ld hl,(py)
            ld bc,26
            ld de,(MH_PY)
            call between
            ld (py),hl
            call pollfs
            ; ---- not into a hill or a wall, and not out of the picture at the world's top edge
            ld de,-11 & $FFFF
            add hl,de
            ld a,h
            or a
            ld a,(alt)
            jr nz,.in
            cp l
            jr z,.in
            jr nc,.back
.in:        call getgh
            ld hl,alt
            cp (hl)
            jr c,.fall
.back:      ld hl,(ox)
            ld (px),hl
            ld hl,(oy)
            ld (py),hl
            call getgh
.fall:      ; ---- down
            ld a,(t)
            cp BREAK
            jr c,.fire
            ld hl,vz
            ld a,(hl)
            cp 220
            jr nc,.v
            add a,4
            ld (hl),a
.v:         ld c,a
            ld a,(altf)
            sub c
            ld (altf),a
            jr nc,.fire
            ld hl,alt
            ld a,(hl)
            or a
            jp z,impact
            dec (hl)
            ld a,(gh)
            cp (hl)
            jp nc,impact
.fire:      ; ---- fire out of the broken end, smoke behind it
            ld a,(t)
            and 3
            push af
            call tail
            pop af
            ld a,P_SMOKE
            call z,fxnew
            ld a,(t)
            cp BREAK
            ld a,P_TRAIL
            call nc,fxnew
            ld a,(t)
            and 7
            ld a,P_SPARK
            call z,fxnew
            ld a,255
            or a
            ret

; HL half as much again; and that on to the view's distance at DE, if it stays between B and C.  Keeps HL
round:      push bc
            ld b,h
            ld c,l
            sra b
            rr c
            add hl,bc
            pop bc
            push hl
            ld a,(de)
            add a,l
            ld l,a
            inc de
            ld a,(de)
            adc a,h
            cp b
            jr c,.no
            cp c
            jr nc,.no
            ld (de),a
            dec de
            ld a,l
            ld (de),a
.no:        pop hl
            ret
; the way it points, one picture's worth: HL across, BC down
ahead:      call heading
            add a,a
            ld e,a
            ld d,0
            ld hl,FWDT
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            ld de,63
            add hl,de
            ld c,(hl)
            inc hl
            ld b,(hl)
            pop hl
            ret
; DE, HL = where its tail is, or was
tail:       call ahead
            push bc
            call .far
            push hl
            call us
            ex (sp),hl
            add hl,de
            ex de,hl
            pop hl
            ex (sp),hl              ; HL = down, the place's row under it
            push de
            call .far
            pop de
            pop bc
            add hl,bc
            ret
.far:       add hl,hl               ; HL = -4 * HL / 256
            add hl,hl
            ld a,h
            neg
            ld l,a
            rla
            sbc a,a
            ld h,a
            ret

impact:     ld a,(gh)
            ld (alt),a
            ld a,LIE
            ld (dead_t),a
            ld hl,0
            ld (vx),hl
            ld (vy),hl
            ld (lastp),hl
            ld hl,SPRITES
            ld (hf_base+1),hl
            ld a,M_LOST
            call say
            ld hl,crunch
            ld (sfxp),hl
            ld a,8
            ld (sfxpri),a
            call us
            ld (d2+1),de
            ld (d2+3),hl
            ld a,1
            ld (d2),a
            call boom_xy
            ld a,(water)
            or a
            jr nz,.w
            push hl                 ; on land one blast after another
            push de
            ld bc,-9 & $FFFF
            call .by
            ld a,18+6
            call boom_d
            pop de
            pop hl
            ld bc,8
            call .by
            ld a,18+13
            call boom_d
.w:         ld a,LIE
            or a
            ret
.by:        ex de,hl                ; BC across
            add hl,bc
            ex de,hl
            inc hl
            inc hl
            ret

; ---- it lies there and burns
down:       dec a
            ld b,a
            cp LIE-14
            jr c,.still             ; the ground shakes
            ld c,2
            rra
            jr c,.up
            ld c,-2 & 255
.up:        ld a,(ofy+1)
            add a,c
            ld (ofy+1),a
            jr .on
.still:     cp LIE-22               ; who has seen enough presses fire
            jr nc,.on
            ld a,(pressed)
            and 16
            jr z,.on
            ld b,1
.on:        ld a,b
            and 3
            jr nz,.ns
            push bc
            call us
            ld a,(water)
            or a
            ld a,P_SMOKE
            jr z,.p
            ld a,P_SPRAY
.p:         call fxnew
            pop bc
.ns:        ld a,b
            dec a
            ld (dead_t),a
            ret

; ================================================================ the picture.  C = there is no helicopter to draw, else A = which (pose x 32 + heading, or of the broken ones heading / 2)
pose:       ld hl,d1
            ld de,p_tail
            call bits
            ld a,(water)
            or a
            ld de,p_blade
            jr z,.b
            ld de,p_splash
.b:         ld hl,d2
            call bits
            ld a,(dead_t)
            inc a
            jr z,.falls
            cp LIE-7
            jr nc,.no
            ld a,(water)
            or a
            jr nz,.no
            ld a,-5 & 255           ; fire on either side of it
            call flame
            ld a,SPR_WRECK
            ld d,0
            call put
            ld a,6
            call flame
.no:        scf
            ret
.falls:     call iswet
            call heading
            ld e,a
            ld a,(t)
            cp BREAK
            jr nc,.brk
            and 4                   ; thrown to one side and the other
            ld a,64
            jr z,.l
            ld a,128
.l:         or e
            ret
.brk:       ld a,e                  ; (each way it points has its own tilt)
            srl a
            or a
            ret
; is that water under us?  -> (water), NZ.  Low ground, and much of it all dark (rings of spray may cover some); not the runway in the desert, not the trench
iswet:      xor a
            ld (water),a
            ld a,(gh)
            cp 2
            ld a,0
            ret nc
            ld a,(MH_WORLD)
            cp W_TRENCH
            ret z
            or a
            jr nz,.sea
            ld a,(px+1)
            and $FE
            cp 2
            ret z
.sea:       ld d,0
            call foot
            call heli.spot
            ld bc,16*256
            ld de,29
.w:         ld a,(hl)
            cp $AA
            jr nz,.w1
            inc c
.w1:        inc hl
            ld a,b
            dec a
            and 3
            jr nz,.w2
            add hl,de
            dec hl
.w2:        djnz .w
            ld a,c
            cp 7
            ccf
            sbc a,a
            ld (water),a
            ret
; (every picture, before our shadow is drawn) the rotor beats up the water
wet:        ld a,(ticks)
            rra
            jr c,.no
            ld a,(nfields)          ; (it gives way when the last picture came late)
            cp 3
            jr nc,.no
            ld a,(alt)
            dec a
            cp 16                   ; (not on the ground, not high up)
            jr nc,.no
            call iswet
            ld a,(water)
            or a
            jr z,.no
            call below
            ld a,P_SPRAY
            call fxnew
.no:        jp pollfs
; a drone, drawing A, at C, B: its shadow first.  -> where it flies itself
drone:      push af
            push bc
            inc c
            inc c
            inc c
            ld hl,s_drone
            call dots
            pop bc
            ld a,(ticks)            ; (it bobs a little)
            rrca
            rrca
            rrca
            rrca
            and 1
            add a,b
            sub DRONEUP
            ld b,a
            pop af
            ret
flame:      ld d,a                  ; A to the right
            ld a,(ticks)
            add a,d
            rrca
            rrca
            rrca
            and 3
            add a,SPR_FIRE
; drawing A, D to the right of there
put:        push af
            call foot
            pop af
            jp spr
; C, B = the ground under us on the screen, and D to the right
foot:       ld a,(hsx)
            add a,d
            ld c,a
            ld a,(gh)
            ld b,a
            ld a,(hsy)
            sub b
            ld b,a
            ret
; something that flew off.  HL: picture (0 none), x, y;  DE its pattern.  It lies where it fell
bits:       ld a,(hl)
            or a
            ret z
            ld c,a
            ld a,(de)
            cp c
            jr c,.last
            inc (hl)
            ld a,c
.last:      push hl
            add a,a
            dec a
            ld l,a
            ld h,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            pop hl
            push de
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call where
            pop hl
            ret c
            jp dots

c_vars:
t:          db 0                    ; pictures since the hit
spin:       db 0
vz:         db 0                    ; 256ths of a row
altf:       db 0
water:      db 0
ox:         dw 0
oy:         dw 0
d1:         db 0,0,0,0,0
d2:         db 0,0,0,0,0
c_end:
