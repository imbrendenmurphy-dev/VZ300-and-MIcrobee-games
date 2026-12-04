; =====================================================================
;  objects.asm - everything in a room that moves or can be touched
;
;  Slots of OB_SIZE bytes at OBJS (low bank).  Ropes, vines and hooks are
;  spawned first so they get slots 0-2 and the point buffers that go with
;  them.  Coordinates: OB_X/OB_Y = sprite top-left (pixels); ropes use
;  them as the anchor.
; =====================================================================
NOBJ        equ 10
OB_SIZE     equ 28
OB_TYPE     equ 0
OB_X        equ 1
OB_XF       equ 2
OB_Y        equ 3
OB_YF       equ 4
OB_ST       equ 5
OB_T        equ 6
OB_A        equ 7
OB_B        equ 8
OB_FLAG     equ 9
OB_FR       equ 10
OB_DIR      equ 11
OB_RECT     equ 12
OB_W1       equ 16                  ; rope: angle      creatures: vx
OB_W2       equ 18                  ; rope: omega      creatures: vy
OB_L        equ 20                  ; rope length
OB_PN       equ 21                  ; rope: points plotted last frame
OB_X0       equ 22
OB_Y0       equ 23
OB_PF       equ 24                  ; planned frame | facing << 7  ($FF: draws itself)
OB_LF       equ 25                  ; frame | facing << 7 last drawn ($FF: nothing yet)
OB_LX       equ 26                  ; where it was last drawn
OB_LY       equ 27

; ---------------------------------------------------------------------
; objs_clear: empty every slot
objs_clear:
            ld hl,OBJS
            ld de,OBJS+1
            ld bc,NOBJ*OB_SIZE-1
            ld (hl),0
            ldir
            xor a
            ld (p_rope),a
            ld (p_on),a
            ret

; objs_spawn: create the room's objects from ROBJ (ropes first)
objs_spawn:
            call objs_clear
            ld c,1                  ; pass 1: ropes, vines, hooks
            call .pass
            ld c,0
.pass:      ld a,(ROBJ)
            or a
            ret z
            ld b,a
            ld hl,ROBJ+1
.l:         push bc
            push hl
            ld a,(hl)
            call is_ropey
            xor c                   ; matches this pass?
            jr nz,.skip
            call spawn_one
.skip:      pop hl
            ld de,6
            add hl,de
            pop bc
            djnz .l
            ret

; is_ropey: A = type -> A = 1 if rope/vine/hook else 0 (keeps HL)
is_ropey:
            cp O_ROPE
            jr z,.y
            cp O_VINE
            jr z,.y
            cp O_HOOK
            jr z,.y
            xor a
            ret
.y:         ld a,1
            ret

; spawn_one: HL -> (type, x, y, a, b, flag)
spawn_one:
            ; collected items and finished things stay gone
            ld a,(hl)
            cp O_ITEM
            jr nz,.free
            push hl
            ld de,5
            add hl,de
            ld a,(hl)
            call flag_test
            pop hl
            ret nz
.free:      ld ix,OBJS
            ld b,NOBJ
.f:         ld a,(ix+OB_TYPE)
            or a
            jr z,.got
            ld de,OB_SIZE
            add ix,de
            djnz .f
            ret                     ; no room
.got:       push ix
            pop de
            ; clear the slot
            push hl
            ld h,d
            ld l,e
            ld b,OB_SIZE
.c:         ld (hl),0
            inc hl
            djnz .c
            pop hl
            ld (ix+OB_LF),$FF
            ld a,(hl)
            ld (ix+OB_TYPE),a
            inc hl
            ld a,(hl)
            ld (ix+OB_X),a
            ld (ix+OB_X0),a
            inc hl
            ld a,(hl)
            ld (ix+OB_Y),a
            ld (ix+OB_Y0),a
            inc hl
            ld a,(hl)
            ld (ix+OB_A),a
            inc hl
            ld a,(hl)
            ld (ix+OB_B),a
            inc hl
            ld a,(hl)
            ld (ix+OB_FLAG),a
            ; per-type set-up
            ld a,(ix+OB_TYPE)
            ld hl,init_tab
            jp ob_dispatch

; ob_dispatch: A = type, HL = table of handlers (index 0 unused) -> jump
ob_dispatch:
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            jp (hl)

; ---------------------------------------------------------------------
; objs_tick: update every object (50 Hz)
objs_tick:
            ld ix,OBJS
            ld b,NOBJ
.l:         push bc
            ld a,(ix+OB_TYPE)
            or a
            jr z,.n
            ld hl,tick_tab
            call ob_dispatch
.n:         ld de,OB_SIZE
            add ix,de
            pop bc
            djnz .l
            ret

; ob_touch: box B (left) C (top) D (right) E (bottom) -> C set if it touches Kit
ob_touch:
            ld a,(p_state)
            cp ST_DEAD
            jr z,.no
            ld a,(p_x+1)
            inc a
            cp b
            jr c,.no
            ld a,(p_x+1)
            sub 2
            ld h,a
            ld a,d
            cp h
            jr c,.no
            ld a,(p_y+1)
            dec a
            cp c
            jr c,.no
            ld a,(p_y+1)
            sub HBOX_H
            ld h,a
            ld a,e
            cp h
            jr c,.no
            scf
            ret
.no:        or a
            ret

; ob_box: box from IX's position: B=x+D0, C=y+E0, D=x+D1, E=y+E1
;  (call with D = left inset, E = top inset, H = width, L = height)
ob_box:
            ld a,(ix+OB_X)
            add a,d
            ld b,a
            add a,h
            dec a
            ld d,a
            ld a,(ix+OB_Y)
            add a,e
            ld c,a
            add a,l
            dec a
            ld e,a
            ret

; deadly: if box (as ob_box: D E H L) touches Kit, kill him
deadly:
            call ob_box
            call ob_touch
            ret nc
            jp player_die

; dist_x: |Kit x - (IX x + A)| -> A, and C set if Kit is to the left
dist_x:
            add a,(ix+OB_X)
            ld b,a
            ld a,(p_x+1)
            sub b
            ret nc
            neg
            scf
            ret

; dist_y: |Kit feet - (IX y + A)| -> A
dist_y:
            add a,(ix+OB_Y)
            ld b,a
            ld a,(p_y+1)
            sub b
            ret nc
            neg
            ret

; ---------------------------------------------------------------------
init_tab:   dw 0, i_rope, i_vine, i_snake, i_croc, i_bat, i_spider, i_scorp
            dw i_monkey, i_fish, i_plat, i_item, i_camp, i_lever, i_gate, i_camp
            dw i_stal, i_boulder, i_dart, i_bird, i_fly, i_drip, i_plate, i_none
            dw i_none, i_none, i_engine, i_hook, i_none, i_none, i_none
tick_tab:   dw 0, t_rope, t_rope, t_snake, t_croc, t_bat, t_spider, t_scorp
            dw t_monkey, t_fish, t_plat, t_item, t_camp, t_lever, t_gate, t_sign
            dw t_stal, t_boulder, t_dart, t_bird, t_fly, t_drip, t_plate, t_none
            dw t_none, t_none, t_engine, t_hook, t_none, t_trigger, t_nut
draw_tab:   dw 0, d_rope, d_rope, d_snake, d_croc, d_bat, d_spider, d_scorp
            dw d_monkey, d_fish, d_plat, d_item, d_camp, d_lever, d_gate, d_sign
            dw d_stal, d_boulder, d_dart, d_bird, d_fly, d_drip, d_plate, d_none
            dw d_none, d_none, d_engine, d_hook, d_none, d_none, d_nut
i_none:
t_none:
d_none:     ret

; ---------------------------------------------------------------------
; feet-and-centre placement: world files give x = centre, y = feet
place_wh:   ; H = width, L = height
            ld a,(ix+OB_X)
            srl h
            sub h
            ld (ix+OB_X),a
            ld a,(ix+OB_Y)
            sub l
            ld (ix+OB_Y),a
            ret

; ================================================================ SNAKE
i_snake:    ld hl,$0C06
            call place_wh
            ld a,(ix+OB_A)
            ld (ix+OB_DIR),a
            ret
t_snake:    ld a,(ix+OB_T)
            or a
            jr z,.idle
            dec (ix+OB_T)
            ld a,(ix+OB_ST)
            cp 1
            jr nz,.hit                ; cooling down
            ld a,(ix+OB_T)
            cp 1
            jr nz,.hit
            ld (ix+OB_ST),2           ; strike over: cool down
            ld (ix+OB_T),50
            jr .hit
.idle:      ld (ix+OB_ST),0
            ld a,6
            call dist_x
            cp 20
            jr nc,.hit
            push af
            ld a,6
            call dist_y
            cp 10
            pop bc
            jr nc,.hit
            ; face Kit and strike
            ld a,0
            jr nc,.fr
            inc a
.fr:        ld a,(p_x+1)
            sub (ix+OB_X)
            ld a,0
            jr nc,.f2
            inc a
.f2:        ld (ix+OB_DIR),a
            ld (ix+OB_ST),1
            ld (ix+OB_T),18
            ld hl,sfx_hiss
            ld a,1
            call sfx
.hit:       ld a,(ix+OB_ST)
            cp 1
            ld de,$0201
            ld hl,$0805
            jr nz,.dd
            ld de,$0000
            ld hl,$0C06
.dd:        jp deadly
d_snake:
            ld a,(ix+OB_ST)
            cp 1
            ld a,CRF_SNAKE2
            jr z,.d
            ld a,(frame_ct)
            and 32
            ld a,CRF_SNAKE0
            jr z,.d
            ld a,CRF_SNAKE1
.d:         jp ob_spr

; ================================================================ CROCODILE
; jaws: ST 0 closed (a platform), 1 opening, 2 open (deadly), 3 closing
i_croc:     ld hl,$1006
            call place_wh
            ld a,(ix+OB_A)
            ld (ix+OB_DIR),a
            ld (ix+OB_T),60
            ld a,(ix+OB_A)
            or a
            ret z
            ld (ix+OB_T),130          ; the second croc runs out of step
            ret
t_croc:     dec (ix+OB_T)
            jr nz,.chk
            ld a,(ix+OB_ST)
            inc a
            and 3
            ld (ix+OB_ST),a
            ld hl,croc_times
            add a,l
            ld l,a
            jr nc,.c1
            inc h
.c1:        ld a,(hl)
            ld (ix+OB_T),a
            ld a,(ix+OB_ST)
            cp 2
            jr nz,.chk
            ld hl,sfx_snap
            xor a
            call sfx
.chk:       ld a,(ix+OB_ST)
            cp 2
            ret nz
            ; open jaws bite anything on the croc
            ld de,$0000
            ld hl,$1004
            jp deadly
croc_times: db 120,8,45,8
d_croc:     ld a,(ix+OB_ST)
            ld b,CRF_CROC0
            or a
            jr z,.d
            ld b,CRF_CROC2
            cp 2
            jr z,.d
            ld b,CRF_CROC1
.d:         ld a,b
            jp ob_spr

; ================================================================ BAT
; ST 0 roosting, 1 swooping, 2 going home
i_bat:      ld hl,$0805
            call place_wh
            ret
t_bat:      ld a,(ix+OB_ST)
            or a
            jr nz,.fly
            ld a,(p_invuln)         ; no swoop at a Kit still blinking from a respawn
            or a
            ret nz
            ld a,4
            call dist_x
            cp 30
            ret nc
            ld a,(p_y+1)
            cp (ix+OB_Y)
            ret c
            ld (ix+OB_ST),1
            ld (ix+OB_T),110
            ld hl,sfx_bat
            xor a
            call sfx
            ret
.fly:       ld hl,frame_ct
            ld a,(ix+OB_ST)
            cp 2
            jr z,.home
            dec (ix+OB_T)
            jr nz,.chase
            ld (ix+OB_ST),2
.chase:     ; towards Kit's head, wobbling: across 3 ticks in 4 (a running Kit,
            ; 0.84 px a tick, gets away; one standing still doesn't)
            ld a,(frame_ct)
            and 3
            jr z,.cy
            ld a,(p_x+1)
            sub 4
            call .stepx
.cy:
            ld a,(p_y+1)            ; just over his head: jump (or climb) into it and it bites
            sub 15
            ld c,a
            ld a,(frame_ct)
            and 16
            jr z,.w
            ld a,c
            sub 4
            ld c,a
.w:         ld a,(frame_ct)
            and 1
            ld a,c
            call z,.stepy
            jr .hit
.home:      ld a,(ix+OB_X0)
            sub 4
            call .stepx
            ld a,(ix+OB_Y0)
            sub 5
            call .stepy
            ld a,(ix+OB_X0)
            sub 4
            cp (ix+OB_X)
            jr nz,.hit
            ld a,(ix+OB_Y0)
            sub 5
            cp (ix+OB_Y)
            jr nz,.hit
            ld (ix+OB_ST),0
            ret
.hit:       ld de,$0101
            ld hl,$0604
            jp deadly
.stepx:     cp (ix+OB_X)
            ret z
            jr c,.lx
            inc (ix+OB_X)
            ret
.lx:        dec (ix+OB_X)
            ret
.stepy:     cp (ix+OB_Y)
            ret z
            jr c,.ly
            inc (ix+OB_Y)
            ret
.ly:        dec (ix+OB_Y)
            ret
d_bat:      ld a,(ix+OB_ST)
            or a
            ld a,CRF_BAT0
            jr z,.d
            ld a,(frame_ct)
            and 4
            ld a,CRF_BAT1
            jr z,.d
            ld a,CRF_BAT2
.d:         jp ob_spr

; ================================================================ SPIDER
; A = thread length.  ST 0 up, 1 down, 2 waiting, 3 climbing back
i_spider:   ld hl,$0800
            call place_wh
            ld (ix+OB_L),0
            ret
t_spider:   ld a,(ix+OB_ST)
            or a
            jr nz,.mv
            ld a,3
            call dist_x
            cp 14
            jr nc,.hit
            ld (ix+OB_ST),1
            jr .hit
.mv:        cp 1
            jr nz,.w
            ld a,(ix+OB_L)
            inc a
            ld (ix+OB_L),a
            cp (ix+OB_A)
            jr c,.hit
            ld (ix+OB_ST),2
            ld (ix+OB_T),40
            jr .hit
.w:         cp 2
            jr nz,.up
            dec (ix+OB_T)
            jr nz,.hit
            ld (ix+OB_ST),3
            jr .hit
.up:        ld a,(frame_ct)
            and 1
            jr z,.hit
            dec (ix+OB_L)
            jr nz,.hit
            ld (ix+OB_ST),0
.hit:       ld a,(ix+OB_Y0)
            add a,(ix+OB_L)
            ld (ix+OB_Y),a
            ld de,$0101
            ld hl,$0604
            jp deadly
d_spider:   call d_thread
            ld a,(frame_ct)
            and 8
            ld a,CRF_SPIDER0
            jr z,.d
            ld a,CRF_SPIDER1
.d:         jp ob_spr

; ================================================================ SCORPION
; patrols A pixels either side of where it starts
i_scorp:    ld hl,$0805
            call place_wh
            ret
t_scorp:    ld a,(frame_ct)
            and 3
            jr nz,.hit
            ld a,(ix+OB_X)
            bit 0,(ix+OB_DIR)
            jr nz,.l
            inc a
            ld (ix+OB_X),a
            sub (ix+OB_X0)
            cp (ix+OB_A)
            jr c,.hit
            ld (ix+OB_DIR),1
            jr .hit
.l:         dec a
            ld (ix+OB_X),a
            ld b,a
            ld a,(ix+OB_X0)
            sub b
            cp (ix+OB_A)
            jr c,.hit
            ld (ix+OB_DIR),0
.hit:       ld de,$0001
            ld hl,$0804
            jp deadly
d_scorp:    ld a,(ix+OB_X)
            and 2
            ld a,CRF_SCORP0
            jr z,.d
            ld a,CRF_SCORP1
.d:         jp ob_spr

; ================================================================ MONKEY
; throws a coconut (a second object) at Kit now and then
i_monkey:   ld hl,$0809
            call place_wh
            ld (ix+OB_T),80
            ret
t_monkey:   ld a,(ix+OB_ST)
            or a
            jr z,.sit
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),0
            ld (ix+OB_T),140
            ret
.sit:       ; face Kit
            ld a,(p_x+1)
            sub 4
            sub (ix+OB_X)
            ld a,0
            jr nc,.f
            inc a
.f:         ld (ix+OB_DIR),a
            dec (ix+OB_T)
            ret nz
            ld a,4
            call dist_x
            cp 80
            jr nc,.again
            ; throw
            ld (ix+OB_ST),1
            ld (ix+OB_T),20
            call spawn_nut
            ld hl,sfx_throw
            xor a
            jp sfx
.again:     ld (ix+OB_T),60
            ret
d_monkey:   ld a,(ix+OB_ST)
            or a
            ld a,CRF_MONKEY0
            jr z,.d
            ld a,CRF_MONKEY1
.d:         jp ob_spr

; spawn_nut: a coconut from the monkey at IX, lobbed toward Kit
spawn_nut:
            push ix
            pop hl
            ld iy,OBJS
            ld b,NOBJ
.f:         ld a,(iy+OB_TYPE)
            or a
            jr z,.got
            ld de,OB_SIZE
            add iy,de
            djnz .f
            ret
.got:       push iy
            pop de
            ld h,d
            ld l,e
            ld b,OB_SIZE
.c:         ld (hl),0
            inc hl
            djnz .c
            ld (iy+OB_TYPE),O_NUT
            ld (iy+OB_LF),$FF
            ld a,(ix+OB_X)
            add a,3
            ld (iy+OB_X),a
            ld a,(ix+OB_Y)
            ld (iy+OB_Y),a
            ; vx: +-$C0 toward Kit, vy: -$140
            ld hl,$00C0
            ld a,(ix+OB_DIR)
            or a
            jr z,.r
            ld hl,-$00C0
.r:         ld (iy+OB_W1),l
            ld (iy+OB_W1+1),h
            ld (iy+OB_W2),LOW(-$0140)
            ld (iy+OB_W2+1),HIGH(-$0140)
            ret

; ================================================================ COCONUT
t_nut:      ; x += vx, y += vy, vy += gravity; gone below the room
            ld l,(ix+OB_XF)
            ld h,(ix+OB_X)
            ld e,(ix+OB_W1)
            ld d,(ix+OB_W1+1)
            add hl,de
            ld (ix+OB_XF),l
            ld (ix+OB_X),h
            ld l,(ix+OB_YF)
            ld h,(ix+OB_Y)
            ld e,(ix+OB_W2)
            ld d,(ix+OB_W2+1)
            add hl,de
            ld (ix+OB_YF),l
            ld (ix+OB_Y),h
            ld hl,GRAV
            add hl,de
            ld (ix+OB_W2),l
            ld (ix+OB_W2+1),h
            ld a,(ix+OB_Y)
            cp PF_ROWS
            jr c,.in
            cp 200
            jr nc,.in
.gone:      ld (ix+OB_TYPE),0
            ret
.in:        ld a,(ix+OB_X)
            cp 128
            jr nc,.gone
            ld de,$0000
            ld hl,$0403
            jp deadly
d_nut:      ld a,CRF_NUT
            jp ob_spr

; ================================================================ FISH
; leaps out of the water now and then
i_fish:     ld hl,$0805
            call place_wh
            ld (ix+OB_T),70
            ld (ix+OB_ST),0
            ret
t_fish:     ld a,(ix+OB_ST)
            or a
            jr nz,.jump
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),1
            ld (ix+OB_W2),LOW(-$01A0)
            ld (ix+OB_W2+1),HIGH(-$01A0)
            ld a,(ix+OB_Y0)
            ld (ix+OB_Y),a
            ld (ix+OB_YF),0
            ld hl,sfx_splash
            xor a
            jp sfx
.jump:      ld l,(ix+OB_YF)
            ld h,(ix+OB_Y)
            ld e,(ix+OB_W2)
            ld d,(ix+OB_W2+1)
            add hl,de
            ld (ix+OB_YF),l
            ld (ix+OB_Y),h
            ld hl,GRAV
            add hl,de
            ld (ix+OB_W2),l
            ld (ix+OB_W2+1),h
            ld a,(ix+OB_Y)
            cp (ix+OB_Y0)
            jr c,.hit
            bit 7,h
            jr nz,.hit
            ld (ix+OB_ST),0           ; back under
            call random
            and 63
            add a,60
            ld (ix+OB_T),a
            ret
.hit:       ld de,$0101
            ld hl,$0603
            jp deadly
d_fish:     ld a,(ix+OB_ST)
            or a
            ret z
            ld a,(ix+OB_W2+1)
            bit 7,a
            ld a,CRF_FISH0
            jr nz,.d
            ld a,CRF_FISH1
.d:         jp ob_spr

; ================================================================ BIRD (harmless)
i_bird:     ld hl,$0804
            jp place_wh
t_bird:     ld a,(ix+OB_ST)
            or a
            jr nz,.fly
            ld a,4
            call dist_x
            cp 24
            ret nc
            ld (ix+OB_ST),1
            ld (ix+OB_DIR),1
            jr nc,.chirp
            ld (ix+OB_DIR),0
.chirp:     ld hl,sfx_chirp
            xor a
            jp sfx
.fly:       ld a,(ix+OB_Y)
            dec a
            ld (ix+OB_Y),a
            cp 240
            jr nc,.gone
            ld a,(ix+OB_X)
            bit 0,(ix+OB_DIR)
            jr nz,.l
            add a,2
            jr .x
.l:         sub 2
.x:         ld (ix+OB_X),a
            cp 128
            ret c
.gone:      ld (ix+OB_TYPE),0
            ret
d_bird:     ld a,(ix+OB_ST)
            or a
            ld a,CRF_BIRD0
            jr z,.d
            ld a,(frame_ct)
            and 4
            ld a,CRF_BIRD0
            jr z,.d
            ld a,CRF_BIRD1
.d:         jp ob_spr

; ================================================================ FIREFLY (harmless)
i_fly:      ret
t_fly:      ld a,(frame_ct)
            and 7
            ret nz
            call random
            and 3
            dec a
            dec a
            add a,(ix+OB_X)
            ld (ix+OB_X),a
            sub (ix+OB_X0)
            add a,8
            cp 16
            jr c,.y
            ld a,(ix+OB_X0)
            ld (ix+OB_X),a
.y:         call random
            and 3
            dec a
            dec a
            add a,(ix+OB_Y)
            ld (ix+OB_Y),a
            sub (ix+OB_Y0)
            add a,6
            cp 12
            ret c
            ld a,(ix+OB_Y0)
            ld (ix+OB_Y),a
            ret
d_fly:      ld a,(frame_ct)
            and 16
            ld a,CRF_FLY0
            jr z,.d
            ld a,CRF_FLY1
.d:         jp ob_spr

; ================================================================ MOVING PLATFORM
; A = range (pixels), B = speed (ticks a step) | $80 vertical
i_plat:     ret
t_plat:     ld a,(ix+OB_B)
            and $3F
            ld b,a
            ld a,(ix+OB_T)
            inc a
            cp b
            jr c,.w
            xor a
.w:         ld (ix+OB_T),a
            ret nz
            ; step one pixel, turn at the ends
            ld c,1
            bit 0,(ix+OB_DIR)
            jr z,.p
            ld c,-1
.p:         bit 7,(ix+OB_B)
            jr nz,.v
            ld a,(ix+OB_X)
            add a,c
            ld (ix+OB_X),a
            sub (ix+OB_X0)
            jr .e
.v:         ld a,(ix+OB_Y)
            add a,c
            ld (ix+OB_Y),a
            sub (ix+OB_Y0)
.e:         ld (ix+OB_W1),c         ; the last step, for carrying Kit
            ld (ix+OB_W1+1),0
            jr z,.turn
            cp (ix+OB_A)
            ret nz
.turn:      ld a,(ix+OB_DIR)
            xor 1
            ld (ix+OB_DIR),a
            ret
d_plat:     ld a,CRF_PLAT
            bit 6,(ix+OB_B)          ; a mine cart?
            jr z,.d
            ld a,CRF_CART
.d:         jp ob_spr

; ================================================================ ITEMS
i_item:     ld hl,$0806
            call place_wh
            ret
t_item:     ; bob gently
            ld a,(frame_ct)
            and 15
            jr nz,.t
            ld a,(frame_ct)
            and 16
            ld a,(ix+OB_Y0)
            jr z,.b
            dec a
.b:         ld (ix+OB_Y),a
.t:         ld de,$00FC              ; from 4 px above: one on the floor is touched
            ld hl,$060A              ; (whichever way it bobs)
            call ob_box
            call ob_touch
            ret nc
            ; collected
            ld a,(ix+OB_FLAG)
            call flag_set
            ld a,(ix+OB_B)          ; (a journal page's number)
            ld (item_b),a
            ld a,(ix+OB_A)
            call item_get
            ld (ix+OB_TYPE),0
            ret
d_item:     ld a,(ix+OB_A)
            ld hl,item_fr-1
            add a,l
            ld l,a
            jr nc,.n
            inc h
.n:         ld a,(hl)
            ld e,a
            ld d,0
            ld hl,cr_r
            add hl,de
            ld a,(hl)
            push af
            ld a,(frame_ct)
            rrca
            rrca
            rrca
            and 7
            ld e,a
            ld hl,bob_tab
            add hl,de
            ld c,(hl)
            ld b,0
            ld a,(ix+OB_Y0)         ; (they stand on OB_Y0)
            sub 6
            ld h,a
            ld l,b
            push bc
            call ypx
            pop bc
            or a
            sbc hl,bc
            push hl
            ld h,(ix+OB_X)
            ld l,0
            call xpx
            pop de
            pop af
            jp add_img
bob_tab:    db 0,1,2,3,4,3,2,1

; ================================================================ CAMP (checkpoint)
i_camp:     ld hl,$0806
            jp place_wh
t_camp:     ld de,$0000
            ld hl,$0806
            call ob_box
            call ob_touch
            jr nc,.off
            ld a,(ix+OB_ST)
            or a
            ret nz
            ld (ix+OB_ST),1
            jp camp_reached
.off:       ld (ix+OB_ST),0
            ret
d_camp:     ld a,(frame_ct)
            and 8
            ld a,CRF_CAMP0
            jr z,.d
            ld a,CRF_CAMP1
.d:         jp ob_spr

; ================================================================ SIGN
t_sign:     ld de,$0000
            ld hl,$0806
            call ob_box
            call ob_touch
            ret nc
            ld a,(in_new)
            and IN_UP
            ret z
            ld a,(ix+OB_A)
            jp show_sign
d_sign:     ld a,CRF_SIGN
            jp ob_spr

; ================================================================ LEVER
i_lever:    ld hl,$0406
            call place_wh
            ld a,(ix+OB_FLAG)
            call flag_test
            ret z
            ld (ix+OB_ST),1
            ret
t_lever:    ld de,$0000
            ld hl,$0406
            call ob_box
            call ob_touch
            ret nc
            ld a,(in_new)
            and IN_UP|IN_FIRE
            ret z
            ld a,(ix+OB_ST)
            xor 1
            ld (ix+OB_ST),a
            ld a,(ix+OB_FLAG)
            call flag_flip
            ld hl,sfx_clunk
            ld a,2
            jp sfx
d_lever:    ld a,(ix+OB_ST)
            add a,CRF_LEVER0
            jp ob_spr

; ================================================================ GATE
; cells (x/4, y/4) and A cells down are solid until the flag is set
i_gate:     ld a,(ix+OB_FLAG)
            call flag_test
            ld (ix+OB_ST),a           ; 0 shut, else open
            jp gate_cells
t_gate:     ld a,(ix+OB_FLAG)
            call flag_test
            cp (ix+OB_ST)
            ret z
            ld (ix+OB_ST),a
            ld hl,sfx_rumble
            ld a,2
            call sfx
            jp gate_cells
gate_cells: ; write SOLID or EMPTY into the gate's column of cells
            ld a,(ix+OB_Y)
            and $FC
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(ix+OB_X)
            srl a
            srl a
            or l
            ld l,a
            ld a,h
            add a,HIGH(COLL)
            ld h,a
            ld b,(ix+OB_A)
            ld c,C_SOLID
            ld a,(ix+OB_ST)
            or a
            jr z,.l
            ld c,C_EMPTY
.l:         ld (hl),c
            ld de,32
            add hl,de
            djnz .l
            ret
d_gate:     ld a,(ix+OB_ST)
            or a
            ret nz
            ld a,CRF_BARS           ; (one picture, five cells tall, as both gates are)
            jp ob_spr

; ================================================================ STALACTITE
; ST 0 hanging, 1 shaking, 2 falling
i_stal:     ld hl,$0404
            jp place_wh
t_stal:     ld a,(ix+OB_ST)
            or a
            jr nz,.s1
            ld a,2
            call dist_x
            cp 7
            ret nc
            ld a,(p_y+1)
            cp (ix+OB_Y)
            ret c
            ld (ix+OB_ST),1
            ld (ix+OB_T),16
            ld hl,sfx_crack
            xor a
            jp sfx
.s1:        cp 1
            jr nz,.fall
            dec (ix+OB_T)
            ld a,(ix+OB_T)
            and 2
            ld a,(ix+OB_X0)
            jr z,.sh
            inc a
.sh:        ld (ix+OB_X),a
            ld a,(ix+OB_T)
            or a
            ret nz
            ld (ix+OB_ST),2
            ret
.fall:      ld l,(ix+OB_YF)
            ld h,(ix+OB_Y)
            ld e,(ix+OB_W2)
            ld d,(ix+OB_W2+1)
            add hl,de
            ld (ix+OB_YF),l
            ld (ix+OB_Y),h
            ld hl,GRAV
            add hl,de
            ld (ix+OB_W2),l
            ld (ix+OB_W2+1),h
            ; hit the floor?
            ld a,(ix+OB_X)
            add a,2
            ld d,a
            ld a,(ix+OB_Y)
            add a,4
            ld e,a
            call is_solid
            jr z,.hurt
            ld (ix+OB_TYPE),0
            ld hl,sfx_land
            xor a
            jp sfx
.hurt:      ld de,$0000
            ld hl,$0404
            jp deadly
d_stal:     ld a,CRF_STAL
            jp ob_spr

; ================================================================ OBJECTS KIT CAN STAND ON
; obj_top: IX = object -> NZ if it can be stood on now, B = left, C = top, D = width
obj_top:
            ld a,(ix+OB_TYPE)
            cp O_CROC
            jr nz,.p
            ld a,(ix+OB_ST)
            cp 2
            jr z,.no
            ld a,(ix+OB_X)
            inc a
            ld b,a
            ld a,(ix+OB_Y)
            add a,2
            ld c,a
            ld d,14
            or 1
            ret
.p:         cp O_PLATFORM
            jr nz,.no
            ld b,(ix+OB_X)
            ld c,(ix+OB_Y)
            ld d,12
            or 1
            ret
.no:        xor a
            ret

; obj_land: Kit falling from p_y to p_ny.  Lands on a croc's back or a
; platform he crosses.  -> NZ if he landed (p_y, state, p_on set)
obj_land:
            push ix
            ld ix,OBJS
            ld b,NOBJ
.l:         push bc
            call obj_top
            jr z,.n
            ld a,(p_x+1)
            sub b
            cp d
            jr nc,.n
            ld a,(p_y+1)            ; was above the top ...
            cp c
            jr z,.c1
            jr nc,.n
.c1:        ld a,(p_ny+1)           ; ... and is now below it
            cp c
            jr z,.n
            jr c,.n
            ld a,c
            ld (p_y+1),a
            xor a
            ld (p_y),a
            ld (p_state),a
            ld (p_coyote),a
            ld hl,0
            ld (p_vy),hl
            ld (p_onptr),ix
            ld a,1
            ld (p_on),a
            pop bc
            pop ix
            or a
            ret
.n:         ld de,OB_SIZE
            add ix,de
            pop bc
            djnz .l
            pop ix
            xor a
            ret

; obj_support: Kit stands on p_onptr: still there?  carries him on platforms.
; -> NZ if supported
obj_support:
            push ix
            ld ix,(p_onptr)
            call obj_top
            jr z,.off
            ld a,(p_x+1)
            sub b
            cp d
            jr nc,.off
            ld a,c
            ld (p_y+1),a
            ld a,(ix+OB_TYPE)
            cp O_PLATFORM
            jr nz,.ok
            ld a,(ix+OB_T)          ; moved this tick?
            or a
            jr nz,.ok
            ld a,(ix+OB_W1)
            bit 7,(ix+OB_B)
            jr nz,.ok               ; vertical: the y above does it
            ld b,a
            ld a,(p_x+1)
            add a,b
            ld (p_x+1),a
.ok:        pop ix
            or 1
            ret
.off:       xor a
            ld (p_on),a
            pop ix
            ret
; ================================================================ THE SUN DIAL
; up at the dial with three Sun Stones sets its flag (opens the way on)
i_engine:   ld hl,$0C08
            call place_wh
            ld a,(ix+OB_FLAG)
            call flag_test
            ld (ix+OB_ST),a
            ret
t_engine:   ld de,$0000
            ld hl,$0C08
            call ob_box
            call ob_touch
            ret nc
            ld a,(in_new)
            and IN_UP
            ret z
            ld a,(ix+OB_ST)
            or a
            ret nz
            ld a,(stones)
            cp 3
            jr nc,.wake
            ld hl,m_dial
            jp hud_msg
.wake:      ld (ix+OB_ST),1
            ld a,MUS_FANFARE
            call play_song
            ld a,(ix+OB_FLAG)
            call flag_set
            ld hl,sfx_rumble
            ld a,3
            call sfx
            ld hl,m_wake
            jp hud_msg
d_engine:   ld a,(ix+OB_ST)
            or a
            ret z
            ld a,(frame_ct)
            and 8
            ret z
            ld a,CRF_STONE
            jp ob_spr
m_dial:     db "THE DIAL WANTS 3 STONES",0
m_wake:     db "THE JADE SUN AWAKES!",0

; ================================================================ TRIGGER
; an invisible 8 x 12 box: A = what happens (1 = the ending)
t_trigger:  ld de,$0000
            ld hl,$080C
            call ob_box
            call ob_touch
            ret nc
            ld a,(walk_started)     ; the ending: Kit walks out into the valley
            or a
            ret nz
            inc a
            ld (walk_started),a
            ld a,110
            ld (auto_walk),a
            ld a,MUS_ENDING
            jp play_song
; ================================================================ DART TRAP
; a hole in the wall at X,Y: every B ticks (default 90) a dart flies out,
; A = 0 to the right, 1 to the left.  ST 0 waiting, 1 flying.
i_dart:     ld a,(ix+OB_A)
            ld (ix+OB_DIR),a
            ld a,(ix+OB_B)
            or a
            jr nz,.b
            ld a,90
            ld (ix+OB_B),a
.b:         ld (ix+OB_T),a
            ret
t_dart:     ld a,(ix+OB_ST)
            or a
            jr nz,.fly
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),1
            ld a,(ix+OB_X0)
            ld (ix+OB_X),a
            ld hl,sfx_throw
            xor a
            jp sfx
.fly:       ld a,(ix+OB_X)
            bit 0,(ix+OB_DIR)
            jr nz,.l
            add a,3
            jr .x
.l:         sub 3
.x:         ld (ix+OB_X),a
            cp 124
            jr nc,.done
            ; into a wall?
            add a,2
            ld d,a
            ld e,(ix+OB_Y)
            call is_solid
            jr nz,.done
            ld de,$0000
            ld hl,$0401
            jp deadly
.done:      ld (ix+OB_ST),0
            ld a,(ix+OB_B)
            ld (ix+OB_T),a
            ret
d_dart:     ld a,(ix+OB_ST)
            or a
            ret z
            ld a,CRF_DART
            jp ob_spr

; ================================================================ BOULDER
; waits at X,Y (centre, feet) until its flag is set (or, with flag 0, until
; Kit passes below it), then rolls toward A (0 right, 1 left), crushing.
i_boulder:  ld a,(ix+OB_FLAG)        ; it has already rolled: gone for good
            or a
            jr z,.new
            call flag_test
            jr z,.new
            ld (ix+OB_TYPE),0
            ret
.new:       ld hl,$0808
            call place_wh
            ld a,(ix+OB_A)
            ld (ix+OB_DIR),a
            ret
t_boulder:  ld a,(ix+OB_ST)
            cp 2
            jr z,.shake
            or a
            jr nz,.roll
            ld a,(ix+OB_FLAG)
            or a
            jr z,.near
            call flag_test
            ret z
            jr .go
.near:      ld a,4
            call dist_x
            cp 24
            ret nc
.go:        ld (ix+OB_ST),2           ; a warning first: it shakes and rumbles
            ld (ix+OB_T),25
            ld hl,sfx_rumble
            ld a,3
            jp sfx
.shake:     ld a,(ix+OB_T)
            and 2
            ld a,(ix+OB_X0)
            jr z,.sx
            dec a
.sx:        sub 4
            ld (ix+OB_X),a
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),1
            ld a,MUS_CHASE          ; run!
            jp play_song
.roll:      ; fall if there's nothing under it
            ld a,(ix+OB_X)
            add a,4
            ld d,a
            ld a,(ix+OB_Y)
            add a,8
            ld e,a
            call is_stand
            jr nz,.side
            ld a,(ix+OB_Y)
            add a,2
            ld (ix+OB_Y),a
.side:      ld a,(ix+OB_X)
            bit 0,(ix+OB_DIR)
            jr nz,.l
            add a,2
            jr .x
.l:         sub 2
.x:         ld (ix+OB_X),a
            cp 122
            jr nc,.gone
            ld a,(ix+OB_Y)
            cp PF_ROWS
            jr nc,.gone
            ld de,$0101
            ld hl,$0607
            jp deadly
.gone:      ld (ix+OB_TYPE),0
            ld a,(rm_music)         ; the chase is over
            call play_song
            ld hl,sfx_land
            ld a,2
            jp sfx
d_boulder:  ld a,(ix+OB_X)
            and 4
            ld a,CRF_BOULDER0
            jr z,.d
            ld a,CRF_BOULDER1
.d:         jp ob_spr

; ================================================================ PRESSURE PLATE
; stood on: sets its flag (gates, boulders listen)
i_plate:    ld hl,$0402
            call place_wh
            ld a,(ix+OB_FLAG)
            call flag_test
            ld (ix+OB_ST),a
            ret
t_plate:    ld a,(ix+OB_ST)
            or a
            ret nz
            ld a,(p_state)
            or a                    ; standing
            ret nz
            ld de,$0000
            ld hl,$0403
            call ob_box
            call ob_touch
            ret nc
            ld (ix+OB_ST),1
            ld a,(ix+OB_FLAG)
            call flag_set
            ld hl,sfx_clunk
            ld a,2
            jp sfx
d_plate:    ld a,(ix+OB_ST)
            add a,CRF_PLATE0
            jp ob_spr

; ================================================================ DRIP (harmless)
i_drip:     ld (ix+OB_T),40
            ret
t_drip:     ld a,(ix+OB_ST)
            or a
            jr nz,.fall
            dec (ix+OB_T)
            ret nz
            ld (ix+OB_ST),1
            ld a,(ix+OB_Y0)
            ld (ix+OB_Y),a
            ret
.fall:      ld a,(ix+OB_Y)
            add a,2
            ld (ix+OB_Y),a
            ld e,a
            ld d,(ix+OB_X)
            call is_stand
            jr nz,.splash
            ld a,(ix+OB_Y)
            cp PF_ROWS-2
            ret c
.splash:    ld (ix+OB_ST),0
            call random
            and 63
            add a,50
            ld (ix+OB_T),a
            ld hl,sfx_drip
            xor a
            jp sfx
d_drip:     ld a,(ix+OB_ST)
            or a
            ret z
            ld a,CRF_DROP
            jp ob_spr
item_fr:    db CRF_IDOL,CRF_GEM,CRF_MASK,CRF_STONE,CRF_PAGE,CRF_LANTERN,CRF_GRAPNEL,CRF_COIN,CRF_COIN,CRF_COIN

