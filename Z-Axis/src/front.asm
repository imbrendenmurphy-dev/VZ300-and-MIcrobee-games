; =====================================================================
;  front.asm - title, the aces (high scores), the demo, game over
; =====================================================================

title:
            xor a
            ld (demo),a
            ld (loop_n),a
            call set_css
            call stop_tune
            ld hl,title_pic
            call unrle_vram
            ld b,C_YELLOW
            ld c,C_BLUE
            call set_txt
            ld hl,s_hi
            ld de,VRAM+32*57+1
            call txt_vram
            ld hl,hs_tab
            ld de,txt_buf
            call bcd6
            ld hl,txt_buf
            ld de,VRAM+32*57+4
            call txt_vram
            ld hl,tune_title
            ld a,1
            call play_tune
            ld hl,0
            ld (att_t),hl
.lp:        call sound_tick
            call wait_tick
            call read_input
            ld a,(in_new)
            and IN_FIRE
            jp nz,play
            call key_i              ; I: pull back to climb, on / off
            jr nz,.ni0
            ld a,(i_held)
            or a
            jr nz,.ni
            inc a
            ld (i_held),a
            ld a,(inv_ctl)
            xor 1
            ld (inv_ctl),a
            ld hl,0
            ld (att_t),hl           ; stay on the title a while
            ld a,(frames)           ; show it now
            and $FF-31
            or 64+32
            ld (frames),a
            ld a,6
            ld hl,sfx_life
            call play_sfx
            jr .show
.ni0:       xor a
            ld (i_held),a
.ni:        ; the prompt, blinking with the credit and the stick
            ld a,(frames)
            and 31
            jr nz,.nb
.show:      ld a,(frames)
            and 96
            ld hl,s_press
            jr z,.p1
            cp 32
            ld hl,s_credit
            jr z,.p1
            cp 64
            ld hl,s_press
            jr z,.p1
            ld hl,s_up
            ld a,(inv_ctl)
            or a
            jr z,.p1
            ld hl,s_back
.p1:        ld b,C_GREEN
            ld c,C_BLUE
            push hl
            call set_txt
            pop hl
            ld de,VRAM+32*57+14
            call txt_vram
.nb:        ld hl,(att_t)
            inc hl
            ld (att_t),hl
            ld de,320
            or a
            sbc hl,de
            jp c,.lp
            call aces
            ret c                   ; fire: aces jumped into a game
            jp run_demo
att_t:      dw 0
i_held:     db 0

s_hi:       db "HI",0
s_press:    db "PRESS FIRE       ",0
s_credit:   db "BPM  2026        ",0
s_up:       db "I:PUSH UP=CLIMB  ",0
s_back:     db "I:PULL BACK=CLIMB",0

play:
            call stop_tune
            call new_game
            call game_end
            jp title

; ---------------------------------------------------------------------
; the aces: the best five.  Returns carry if fire started a game.
aces:
            ld a,C_BLUE
            call cls_vram
            ld b,C_YELLOW
            ld c,C_BLUE
            call set_txt
            ld hl,s_aces
            ld de,VRAM+32*3+8
            call txt_vram
            ; a slanted rule under it
            ld hl,VRAM+32*10+4
            ld b,24
.r:         ld (hl),C_RED
            inc hl
            djnz .r
            ld ix,hs_tab
            ld de,VRAM+32*15+6
            ld c,'1'
            ld b,5
.e:         push bc
            push de
            ; rank
            push de
            ld a,c
            ld (txt_buf),a
            xor a
            ld (txt_buf+1),a
            ld b,C_RED
            ld c,C_BLUE
            call set_txt
            ld hl,txt_buf
            pop de
            push de
            call txt_vram
            ; score
            ld b,C_YELLOW
            ld c,C_BLUE
            call set_txt
            push ix
            pop hl
            ld de,txt_buf
            call bcd6
            ld hl,txt_buf
            pop de
            push de
            inc de
            inc de
            inc de
            call txt_vram
            ; initials
            ld b,C_GREEN
            ld c,C_BLUE
            call set_txt
            ld a,(ix+3)
            ld (txt_buf),a
            ld a,(ix+4)
            ld (txt_buf+1),a
            ld a,(ix+5)
            ld (txt_buf+2),a
            xor a
            ld (txt_buf+3),a
            ld hl,txt_buf
            pop de
            ld a,e
            add a,12
            ld e,a
            call txt_vram
            pop de
            ld hl,32*8
            add hl,de
            ex de,hl
            ld bc,6
            add ix,bc
            pop bc
            inc c
            djnz .e
            ld b,C_GREEN
            ld c,C_BLUE
            call set_txt
            ld hl,s_keys
            ld de,VRAM+32*57+2
            call txt_vram
            ld b,150
.w:         push bc
            call sound_tick
            call wait_tick
            call read_input
            pop bc
            ld a,(in_new)
            and IN_FIRE
            jr nz,.go
            djnz .w
            or a
            ret
.go:        call play
            scf
            ret
s_aces:     db "Z-AXIS ACES",0
s_keys:     db "Q A O P MOVE  SPACE FIRE",0

; ---------------------------------------------------------------------
; the demo: an invulnerable autopilot
run_demo:
            call stop_tune
            ld a,1
            ld (demo),a
            ld hl,0
            ld (demo_ptr),hl
            ld hl,SCHOOL_END
            ld (start_at),hl
            call new_game
            ld hl,0
            ld (start_at),hl
            xor a
            ld (demo),a
            jp title

; demo_input: the pilot's moves into in_now.  Carry = stop the demo
demo_input:
            ld hl,(demo_ptr)
            inc hl
            ld (demo_ptr),hl
            ld de,900
            or a
            sbc hl,de
            ccf
            ret c
            ; a key or fire ends it
            ld a,(LATCH)
            and $3F
            cp $3F
            scf
            ret nz
            call joy_read
            and IN_FIRE
            scf
            ret nz
            ld c,0
            ; lateral: towards a point that moves now and then
            ld a,(demo_ptr)
            and $C0
            rrca
            rrca
            ld b,a
            ld a,(demo_ptr+1)
            add a,b
            and $1F
            add a,a
            add a,a
            add a,14
            ld b,a
            ld a,(s_lx)
            sub b
            jr z,.h
            jr nc,.l
            cp -2
            jr nc,.h
            set 3,c
            jr .h
.l:         cp 2
            jr c,.h
            set 2,c
.h:         ; height: up and down slowly
            ld a,(demo_ptr)
            rlca
            rlca
            and 3
            ld b,a
            add a,a
            add a,a
            add a,b
            add a,4                 ; 4, 9, 14, 19
            ld b,a
            ld a,(s_h)
            cp b
            jr z,.f
            jr nc,.d
            set 0,c
            jr .f
.d:         set 1,c
.f:         ld a,(frames)
            and 1
            jr z,.n
            set 4,c
.n:         ld a,c
            ld (in_now),a
            or a
            ret

; ---------------------------------------------------------------------
; game_end: GAME OVER, then a place among the aces?
game_end:
            ld a,(demo)
            or a
            ret nz
            ld b,C_YELLOW
            ld c,C_RED
            call set_txt
            ld hl,s_over
            ld de,VRAM+32*28+11
            call txt_vram
            ld hl,tune_over
            xor a
            call play_tune
            ld b,100
.w:         push bc
            call sound_tick
            call wait_tick
            pop bc
            djnz .w
            call stop_tune
            ; better than the fifth?
            ld hl,score
            ld de,hs_tab+4*6
            call cmp3
            ret c
            ret z
            ; find the place: the first entry it beats
            ld ix,hs_tab
            ld b,0
.f:         push ix
            pop de
            ld hl,score
            call cmp3
            jr z,.hit
            jr nc,.hit
            ld de,6
            add ix,de
            inc b
            jr .f
.hit:       ; move the ones below down one
            ld a,4
            sub b
            jr z,.ins
            ld c,a                  ; entries to move
            ld hl,hs_tab+4*6-1      ; last byte of entry 4 (index 3 end)
            ld de,hs_tab+5*6-1
            ld a,c
            push bc
            ld b,0
            ld c,a
            ; bytes = entries * 6
            ld a,c
            add a,a
            add a,c
            add a,a
            ld c,a
            lddr
            pop bc
.ins:       ld a,(score)
            ld (ix+0),a
            ld a,(score+1)
            ld (ix+1),a
            ld a,(score+2)
            ld (ix+2),a
            ld (ix+3),'A'
            ld (ix+4),' '
            ld (ix+5),' '
            ; the initials
            ld a,C_BLUE
            call cls_vram
            ld b,C_YELLOW
            ld c,C_BLUE
            call set_txt
            ld hl,s_newace
            ld de,VRAM+32*8+9
            call txt_vram
            ld b,C_GREEN
            ld c,C_BLUE
            call set_txt
            ld hl,s_enter
            ld de,VRAM+32*20+4
            call txt_vram
            ld hl,s_enter2
            ld de,VRAM+32*50+3
            call txt_vram
            ld hl,tune_title
            ld a,1
            call play_tune
            ld c,0                  ; letter being set
.let:       ld a,c
            add a,3
            ld (ent_i),a
.lw:        push bc
            call sound_tick
            call wait_tick
            call read_input
            pop bc
            ; show
            push bc
            ld b,C_RED
            ld c,C_BLUE
            call set_txt
            ld a,(ix+3)
            ld (txt_buf),a
            ld a,' '
            ld (txt_buf+1),a
            ld a,(ix+4)
            ld (txt_buf+2),a
            ld a,' '
            ld (txt_buf+3),a
            ld a,(ix+5)
            ld (txt_buf+4),a
            xor a
            ld (txt_buf+5),a
            ld hl,txt_buf
            ld de,VRAM+32*32+13
            call txt_vram
            pop bc
            ; the one being set, under it a marker
            push bc
            ld hl,VRAM+32*38+13
            ld b,5
.cm:        ld (hl),C_BLUE
            inc hl
            djnz .cm
            pop bc
            ld a,c
            add a,a
            ld e,a
            ld d,0
            ld hl,VRAM+32*38+13
            add hl,de
            ld (hl),C_YELLOW
            ; change it
            ld a,(ent_i)
            ld e,a
            ld d,0
            push ix
            pop hl
            add hl,de
            ld a,(in_new)
            ld d,a
            ld a,(frames)
            and 3
            jr nz,.nk
            ld a,(in_now)
            and IN_UP|IN_DOWN|IN_LEFT|IN_RIGHT
            or d
            ld d,a
.nk:        ld a,d
            and IN_UP|IN_RIGHT
            jr z,.nu
            ld a,(hl)
            call next_ch
            ld (hl),a
.nu:        ld a,d
            and IN_DOWN|IN_LEFT
            jr z,.nd
            ld a,(hl)
            call prev_ch
            ld (hl),a
.nd:        ld a,d
            and IN_FIRE
            jp z,.lw
            inc c
            ld a,c
            cp 3
            jr nc,.done
            ld a,(hl)
            inc hl
            ld (hl),a
            jp .let
.done:      call stop_tune
            ret
ent_i:      db 0

next_ch:    cp ' '
            jr z,.a
            cp 'Z'
            jr z,.s
            inc a
            ret
.a:         ld a,'A'
            ret
.s:         ld a,' '
            ret
prev_ch:    cp ' '
            jr z,.z
            cp 'A'
            jr z,.s
            dec a
            ret
.z:         ld a,'Z'
            ret
.s:         ld a,' '
            ret

; cmp3: compare 3 BCD bytes at HL with DE.  C = HL < DE, Z = equal
cmp3:
            ld b,3
.l:         ld a,(de)
            ld c,a
            ld a,(hl)
            cp c
            ret nz
            inc hl
            inc de
            djnz .l
            ret

s_over:     db "GAME OVER",0
s_newace:   db "A NEW ACE!",0
s_enter:    db "PUT YOUR INITIALS ON",0
s_enter2:   db "UP DOWN TO CHANGE, FIRE",0

hs_init:
            ld hl,hs_default
            ld de,hs_tab
            ld bc,30
            ldir
            ret
hs_default: db $02,$00,$00,"BPM"
            db $01,$50,$00,"DSE"
            db $01,$00,$00,"VZ3"
            db $00,$50,$00,"ACE"
            db $00,$25,$00,"SKW"
