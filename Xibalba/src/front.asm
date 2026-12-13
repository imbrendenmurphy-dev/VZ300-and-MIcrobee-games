; =====================================================================
;  front.asm - title, instructions, game over, victory
; =====================================================================

title:
            call stop_tune
            xor a
            ld (demo),a
            ld (quitflag),a
            ld (game_over),a
            ld (rect_n),a
            ; the picture
            ld hl,title_img
            ld de,BG
.u:         ld a,(hl)
            or a
            jr z,.ud
            ld b,a
            inc hl
            ld a,(hl)
            inc hl
.uf:        ld (de),a
            inc de
            djnz .uf
            jr .u
.ud:        ld a,C_YELLOW
            ld (txt_fg),a
            ld a,C_GREEN
            ld (txt_bg),a
            ld hl,s_sub
            ld b,2
            ld c,17
            call draw_text_bg
            call bg_to_fb
            ; a vine and the hero on it, in the clearing (drawn once)
            ld a,64
            ld (r_vine),a
            ld a,22
            ld (v_ay),a
            ld a,100
            ld (v_ph),a
            xor a
            ld (h_inv),a
            call update_vine
            ld a,(v_ex)
            sub 3
            ld (h_x),a
            ld a,(v_ey)
            add a,HERO_H-1
            ld (h_y),a
            ld a,1
            ld (h_dir),a
            ld a,H_SWING
            ld (h_st),a
            call draw_vine
            call draw_hero
            ld hl,FB
            ld de,BG
            ld bc,2048
            ldir
            call bg_to_fb
            ld hl,mus_title
            ld a,1
            call play_tune
            ld hl,0
            ld (t_count),hl
            xor a
            ld (t_line),a
            ld a,$FE
            ld (t_shown),a
.loop:      call read_input
            ld a,(in_new)
            and IN_FIRE
            jp nz,.start
            ; S: sound on / off
            call key_s
            jr nz,.nos
            ld a,(s_held)
            or a
            jr nz,.s2
            ld a,1
            ld (s_held),a
            ld a,(sound_on)
            xor 1
            ld (sound_on),a
            ld a,3                  ; show the line that says so
            ld (t_line),a
            ld a,$FE
            ld (t_shown),a
            jr .s2
.nos:       xor a
            ld (s_held),a
.s2:        ld a,(in_new)           ; left or right: easy or hard
            and IN_LEFT|IN_RIGHT
            jr z,.nom
            ld a,(mode)
            xor 1
            ld (mode),a
            ld hl,0
            ld (t_count),hl
            xor a
            ld (t_line),a
            ld a,$FE
            ld (t_shown),a
            ld hl,sfx_menu
            ld a,1
            call play_sfx
.nom:       ; the bottom line changes every 3 seconds
            ld hl,(t_count)
            inc hl
            ld (t_count),hl
            ld a,l
            and 127
            jr nz,.nl
            ld a,(t_line)
            inc a
            ld (t_line),a
.nl:        ld a,(t_line)
            ld b,a
            ld a,(t_shown)
            cp b
            call nz,title_line
            call frame_end
            ; after a while, the instructions
            ld hl,(t_count)
            ld de,900
            or a
            sbc hl,de
            jp c,.loop
            ld a,(t_alt)            ; then the demo, instructions and scores in turn
            inc a
            cp 3
            jr c,.ta
            xor a
.ta:        ld (t_alt),a
            dec a
            jr z,.demo
            dec a
            jr z,.ins
            call score_page
            jp title
.ins:       call instructions
            jp title
.demo:      ld a,1
            jr .go
.start:     xor a
.go:        ld (demo),a
            xor a
            ld (r_vine),a
            ld a,8
            ld (v_ay),a
            call stop_tune
            jp play

t_count:    dw 0
t_alt:      db 0
t_line:     db 0
t_shown:    db 0
s_held:     db 0

; title_line: the bottom band, line t_line mod 4
title_line:
            ld a,(t_line)
            ld (t_shown),a
            and 3
.k:         push af
            ld a,C_YELLOW
            ld (txt_fg),a
            ld a,C_RED
            ld (txt_bg),a
            ld hl,s_blank
            ld b,0
            ld c,58
            call draw_text
            pop af
            ld c,a
            ld a,(mode)
            ld b,a
            ld a,c
            or a
            jr nz,.l1
            ld hl,s_press_e
            dec b
            jr nz,.d
            ld hl,s_press_h
            jr .d
.l1:        dec a
            jr nz,.l2
            ld hl,s_mode_e
            dec b
            jr nz,.d
            ld hl,s_mode_h
            jr .d
.l2:        ld hl,s_credit
            dec a
            jr z,.d
            ; the high score
            call hi_addr
            ld de,s_hi+11
            ld b,3
            call bcd_str
            ld hl,s_sound_on
            ld a,(sound_on)
            or a
            jr nz,.so
            ld hl,s_sound_off
.so:        ld de,s_hi+18
            ld bc,4
            ldir
            ld hl,s_hi
.d:         ld b,0
            ld c,58
            jp draw_text

; draw_text_bg: draw_text, then copy it to FB happens later (bg_to_fb)
draw_text_bg:
            jp draw_text

s_sub:      db "LOST GOLD OF THE UNDERWORLD",0
s_blank:    db "                                ",0
s_press_e:  db "  FIRE TO PLAY    O P: < EASY >",0
s_press_h:  db "  FIRE TO PLAY    O P: < HARD >",0
s_mode_e:   db "  EASY: 3 HEARTS,  25 MINUTES",0
s_mode_h:   db "  HARD: 1 HEART,  20 MINUTES",0
s_credit:   db "   VIBED BY BPM 2026  -  VZ300",0
s_hi:       db " HIGH SCORE 000000  SOUND ON ",0
s_sound_on: db " ON "
s_sound_off: db " OFF"

; ---------------------------------------------------------------------
instructions:
            ld a,C_BLUE
            ld c,0
            ld b,64
            call fill_rows
            ld a,C_GREEN
            ld c,0
            ld b,7
            call fill_rows
            ld a,C_YELLOW
            ld (txt_fg),a
            ld a,C_GREEN
            ld (txt_bg),a
            ld hl,i_head
            ld b,0
            ld c,1
            call draw_text
            ld a,C_BLUE
            ld (txt_bg),a
            ld hl,i_text
            ld c,9
.l:         ld a,(hl)
            cp $FF
            jr z,.d
            ld b,(hl)
            inc hl
            push bc
            push hl
            call draw_text
            pop hl
.z:         ld a,(hl)
            inc hl
            or a
            jr nz,.z
            pop bc
            ld a,c
            add a,6
            ld c,a
            jr .l
.d:         call bg_to_fb
            ld b,0
.w:         push bc
            call read_input
            call frame_end
            pop bc
            ld a,(in_new)
            and IN_FIRE
            ret nz
            dec b
            jr nz,.w
            ld b,0
.w2:        push bc
            call read_input
            call frame_end
            pop bc
            ld a,(in_new)
            and IN_FIRE
            ret nz
            dec b
            jr nz,.w2
            ret

i_head:     db "     RIO KANE IN XIBALBA",0
i_text:     db 0,"FIND 32 TREASURES ON A JUNGLE",0
            db 0,"TRAIL THAT LOOPS BACK ROUND.",0
            db 0,"ONE TUNNEL SCREEN = 3 UP TOP.",0
            db 0,"SIGNS POINT TO THE WAY THROUGH.",0
            db 0,"PITS AND BEASTS COST A HEART.",0
            db 0,"FRUIT GIVES YOU ONE BACK.",0
            db 0,"O P RUN      Q A CLIMB LADDERS",0
            db 0,"SPACE JUMP, GRAB A VINE, LET GO",0
            db 0,"RETURN MAP, PAUSE  OR JOYSTICK",0
            db $FF

; ---------------------------------------------------------------------
; a box in the middle of the screen: HL = line 1, DE = line 2
message_box:
            push de
            push hl
            ld a,C_RED
            ld c,24
            ld b,15
            call fill_rows
            ld a,C_BLUE
            ld c,25
            ld b,13
            call fill_rows
            ld a,C_YELLOW
            ld (txt_fg),a
            ld a,C_BLUE
            ld (txt_bg),a
            pop hl
            call centre_text
            ld c,26
            call draw_text
            pop hl
            call centre_text
            ld c,32
            call draw_text
            ld b,0
            ld c,24
            ld d,32
            ld e,15
            jp refresh

; centre_text: HL = string -> B = column to start
centre_text:
            push hl
            ld b,0
.l:         ld a,(hl)
            or a
            jr z,.e
            inc hl
            inc b
            jr .l
.e:         ld a,32
            sub b
            srl a
            ld b,a
            pop hl
            ret

; the score as text in s_score
score_text:
            ld hl,score
            ld de,s_score+6
            ld b,3
            jp bcd_str

game_over_screen:
            call frame_end
            call score_text
            ld hl,s_over
            ld a,(time_up)
            or a
            jr z,.n
            ld hl,s_timeup
.n:         ld de,s_score
            call message_box
            ld hl,mus_over
            xor a
            call play_tune
            call wait_secs4
            call new_high
            jp title

victory:
            ld hl,mus_win
            xor a
            call play_tune
            call ending_scene
            ld hl,s_win1
            ld de,s_win2
            call message_box
            ld b,150
.w:         push bc
            call end_dance
            call frame_end
            pop bc
            djnz .w
            ; time bonus: 100 points a second left, counted up
.bonus:     ld a,(time_m)
            ld b,a
            ld a,(time_s)
            or b
            jr z,.bd
            ld b,6
.b5:        push bc
            ld a,(time_s)
            or a
            jr nz,.s
            ld a,(time_m)
            or a
            jr z,.s0
            dec a
            ld (time_m),a
            ld a,60
.s:         dec a
            ld (time_s),a
            ld a,$01
            call add_score
.s0:        pop bc
            djnz .b5
            call hud_score
            call hud_time
            ld hl,sfx_tick
            ld a,1
            call play_sfx
            call end_dance
            call frame_end
            jr .bonus
.bd:        call score_text
            ld hl,s_bonus
            ld de,s_score
            call message_box
            call wait_secs4
            call new_high
            jp title

; ---------------------------------------------------------------------
; ending_scene: the temple and its gold; Rio runs in from the left
END_FEET    equ 51
END_X       equ 58                  ; dancing on the foot of the stair
ending_scene:
            ld hl,end_img
            ld de,BG+TOPCLIP*32
.u:         ld a,(hl)
            or a
            jr z,.ud
            ld b,a
            inc hl
            ld a,(hl)
            inc hl
.uf:        ld (de),a
            inc de
            djnz .uf
            jr .u
.ud:        call draw_hud
            call bg_to_fb
            xor a
            ld (h_x),a
            ld (h_dir),a
            ld (h_anim),a
            ld (h_inv),a
            ld (h_cheer),a
            ld (h_land),a
            ld (h_teet),a
            ld (h_idle),a
            ld (end_d),a
            ld a,H_STAND
            ld (h_st),a
            ld a,END_FEET
            ld (h_y),a
            ld a,1
            ld (h_moved),a
.walk:      call restore_all
            ld hl,h_anim
            inc (hl)
            call draw_hero
            call end_sparkle
            call frame_end
            ld hl,h_x
            inc (hl)
            ld a,(hl)
            cp END_X
            jr c,.walk
            xor a
            ld (h_moved),a
            ld b,100
.d:         push bc
            call end_dance
            call frame_end
            pop bc
            djnz .d
            ret

; end_dance: one frame of the victory dance (and the gold twinkling)
end_dance:
            call restore_all
            ld hl,end_d
            inc (hl)
            ld a,(hl)
            rrca
            rrca
            rrca
            rrca
            and 3
            ld c,a
            ld b,0
            ld hl,.dirs
            add hl,bc
            ld a,(hl)
            ld (h_dir),a
            ld hl,.frs
            add hl,bc
            ld a,(hl)
            ld b,a
            ld a,c
            cp 2                    ; (the jump frame hops)
            ld a,END_FEET
            jr nz,.y
            sub 3
.y:         ld (h_y),a
            ld a,b
            call draw_hero.fr
            jp end_sparkle
.dirs:      db 0,1,0,0
.frs:       db HF_CHEER,HF_STAND,HF_JUMP,HF_STAND

; end_sparkle: two glints on the heaps of gold
end_sparkle:
            ld a,(end_d)
            rrca
            rrca
            rrca
            and 7
            call .one
            ld a,(end_d)
            rrca
            rrca
            rrca
            add a,3
            and 7
.one:       add a,a
            ld e,a
            ld d,0
            ld hl,.at
            add hl,de
            ld d,(hl)
            inc hl
            ld e,(hl)
            ld a,(end_d)
            and 4
            ld hl,spr_stars0
            jr z,.f
            ld hl,spr_stars1
.f:         jp draw_spr
.at:        db 16+93,41, 16+84,46, 16+102,45, 16+78,49, 16+109,48, 16+90,48, 16+98,49, 16+61,7

wait_secs4:
            ld b,200
.w:         push bc
            call read_input
            call frame_end
            pop bc
            ld a,b
            cp 150
            jr nc,.n
            ld a,(in_new)
            and IN_FIRE
            ret nz
.n:         djnz .w
            ret

s_over:     db "GAME OVER",0
s_timeup:   db "TIME IS UP",0
s_score:    db "SCORE 000000",0
s_win1:     db "ALL 32 TREASURES FOUND!",0
s_win2:     db "TIME BONUS: 100 EVERY 2 SECS",0
s_bonus:    db "WELL DONE, EXPLORER!",0

