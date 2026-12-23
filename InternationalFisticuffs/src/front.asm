; ============================================================================
;  FRONT END AND MATCH FLOW
; ============================================================================

; ---------------------------------------------------------------------------
; TITLE AND MAIN MENU
; ---------------------------------------------------------------------------
front_main:
        call stop_sfx
        ld a,(att_n)            ; the film: at the start, and every other time round
        or a
        jr nz,.nofilm
        inc a
        ld (att_n),a
        call film_play
        cp 1                    ; carry: to its end
        sbc a,a
        ld (film_all),a
        call clear_keys
.nofilm:
        xor a
        ld (two_player),a
        ld (menu_pos),a
        ld (dbg_on),a
        ld (demo_on),a
        ld (want_a),a
        ld (want_stage),a
        inc a
        ld (want_b),a
        call load_match
.title: call draw_title
        ld a,(film_all)         ; after the film: "International Fisticuffs!"
        or a
        jr z,.nosay
        xor a
        ld (film_all),a
        ld a,1
        ld (copy_full),a
        call menu_frame
        ld a,V_TITLE
        ld c,$10
        call voice
.nosay:
        ld hl,tune_title
        call play_loop
        ld hl,0
        ld (idle_ticks),hl
        call clear_keys
.loop:  call menu_frame
        call menu_keys          ; A = pads, B = system keys
        ld c,a
        or b
        jr z,.idle
        ld hl,0
        ld (idle_ticks),hl
.idle:  ld hl,(idle_ticks)
        inc hl
        ld (idle_ticks),hl
        ld de,25*12             ; 12 seconds: the controls, then CPU v CPU
        or a
        sbc hl,de
        jp nc,att_keys
        ; up / down
        ld a,c
        bit 0,a
        jr z,.nu
        ld a,(menu_pos)
        or a
        jr z,.nu
        dec a
        ld (menu_pos),a
        call blip
        jr .redraw
.nu:    ld a,c
        bit 1,a
        jr z,.nd
        ld a,(menu_pos)
        cp 4
        jr z,.nd
        inc a
        ld (menu_pos),a
        call blip
        jr .redraw
.nd:    ; left / right on the level line
        ld a,(menu_pos)
        cp 2
        jr nz,.nlr
        ld a,c
        and $0C
        jr z,.nlr
        ld a,c
        bit 3,a
        ld a,(opt_diff)
        jr z,.lft
        cp 2
        jr z,.nlr
        inc a
        jr .sd
.lft:   or a
        jr z,.nlr
        dec a
.sd:    ld (opt_diff),a
        call blip
        jr .redraw
.nlr:   ; select: A, B, RETURN or SPACE
        ld a,c
        and $30
        jr nz,.sel
        ld a,b
        and 3
        jr z,.loop
.sel:   ld a,(menu_pos)
        or a
        jr z,.one
        cp 1
        jr z,.two
        cp 2
        jr z,.lvl
        cp 3
        jp z,controls
        jp quit_to_sd
.lvl:   ld a,(opt_diff)
        inc a
        cp 3
        jr c,$+3
        xor a
        ld (opt_diff),a
        call blip
.redraw:
        call draw_menu
        jp .loop
.one:   ; ---- one player: the world tour
        xor a
        ld (two_player),a
        call stop_sfx
        call sfx_select
        call select_screen
        jp c,front_main
        ld a,1
        ld (tour_on),a
        ld a,TOURSTART
        ld (tour_pos),a
        ld hl,0
        ld (score),hl
.stop:  call tour_next
        jr c,.won
.tf:    ld hl,(score)
        ld (score0),hl
        call fight_it
        jp c,front_main
        call win_screen
        jp c,front_main
        ld a,(match_res)
        or a
        jr nz,.tf               ; lost or drew: have another go
        ld hl,tour_pos
        inc (hl)
        jr .stop
.won:   call ending
        jp front_main
.two:   ; ---- two players
        ld a,1
        ld (two_player),a
        xor a
        ld (tour_on),a
        call stop_sfx
        call sfx_select
        call select_screen
        jp c,front_main
        call random             ; at one fighter's home or the other's
        rrca
        ld a,(sel_p1)
        jr c,$+5
        ld a,(sel_p2)
        ld (sel_stage),a
.again: call fight_it
        jp c,front_main
        call win_screen
        jp nc,.again            ; rematch
        jp front_main
draw_title:
        call title_base
        call draw_menu
        ret

; title_base: arena, logo, the two fighters
title_base:
        call stage_css
        call hide_msg
        call clean_floor
        call bg_to_sb
        ld hl,S_SCREENS+20      ; the logo: 27 rows
        ld de,TXTBUF
        ld b,2
        ld a,MAP_H0
        call load_must
        ld hl,TXTBUF
        ld de,SB
        ld bc,27*32
        call h_ldir
        ; the two fighters, posing
        ld ix,p1
        ld a,(slot_a)
        ld b,0
        call setup_fighter
        ld hl,18*4
        ld (p1+F_XL),hl
        xor a
        ld (p1+F_FACE),a
        ld (p1+F_Y),a
        ld a,FR_IDLE
        ld (p1+F_FRM),a
        ld ix,p2
        ld a,(slot_b)
        ld b,1
        call setup_fighter
        ld hl,110*4
        ld (p2+F_XL),hl
        ld a,1
        ld (p2+F_FACE),a
        xor a
        ld (p2+F_Y),a
        ld a,FR_IDLE
        ld (p2+F_FRM),a
        xor a
        ld (p1+F_HIDE),a
        ld (p2+F_HIDE),a
        ld (clip_top),a
        ld ix,p1
        call draw_fighter
        ld ix,p2
        call draw_fighter
        ld b,0                  ; the credit and the best score
        ld c,57
        ld d,32
        ld e,7
        ld a,$AA
        call fill_rect
        ld hl,s_vibed
        ld b,1
        ld c,58
        ld a,1
        call text
        ld hl,s_hi
        ld b,22
        ld c,58
        xor a
        call text
        ld hl,(hiscore)
        ld b,25
        ld c,58
        xor a
        jp put_score
s_hi:   db "HI",0

; put_score: HL = a score as kept (hundreds, BCD, high byte first), B, C, A
; as for text
put_score:
        push af
        push bc
        ld a,l
        call hex2
        ld a,h
        ld hl,(num_buf)
        ld (scbuf),hl
        call hex2
        ld hl,(num_buf)
        ld (scbuf+2),hl
        pop bc
        pop af
        ld hl,scbuf
        jp text
scbuf:  db "000000",0

draw_menu:
        ; clear the menu panel and print the five lines
        ld b,8
        ld c,27
        ld d,16
        ld e,30
        ld a,$AA                ; dark panel behind the menu
        call fill_rect
        ld hl,menu_lines
        ld c,28
        ld b,0
.l:     push bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        ld a,b
        cp 2
        jr nz,.nl
        ; level line: "LEVEL " + name
        ld a,(opt_diff)
        add a,a
        ld e,a
        ld d,0
        ld hl,lvl_names
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
.nl:    ld a,(menu_pos)
        cp b
        ld a,1
        jr z,$+3
        xor a
        push af
        push bc
        call text_c
        pop bc
        pop af
        ; cursor arrow at column 9
        cp 1
        jr nz,.nc
        ld hl,s_arrow
        ld b,8
        ld a,3
        call text
.nc:    pop hl
        pop bc
        ld a,c
        add a,6
        ld c,a
        inc b
        ld a,b
        cp 5
        jr nz,.l
        ld a,1
        ld (copy_full),a
        ret

menu_lines:
        dw s_1p, s_2p, 0, s_ctest, s_quit
lvl_names:
        dw s_easy, s_normal, s_hard

; ---------------------------------------------------------------------------
; portraits and words off the card
; ---------------------------------------------------------------------------
; load_port: A = fighter, C = 1 battered + 2 facing left, DE = PORT1 or PORT2
load_port:
        add a,a
        add a,a
        or c
        add a,a
        ld l,a
        ld h,0
        ld bc,S_PORT
        add hl,bc
        ld b,2
        ld a,MAP_H0
        jp load_must
; load_words: A = fighter
load_words:
        ld l,a
        ld h,0
        ld de,S_TEXT
        add hl,de
        ld de,TXTBUF
        ld b,1
        ld a,MAP_H0
        jp load_must
; text_r: like text, but it ends at the right-hand edge (one column in)
text_r: push af
        push hl
        call strlen
        ld b,a
        ld a,31
        sub b
        ld b,a
        pop hl
        pop af
        jp text
; big_l / big_r: HL = a name in big letters with a red shadow, at the left or
; the right, row C
big_r:  push hl
        call strlen
        add a,a
        ld b,a
        ld a,31
        sub b
        ld b,a
        pop hl
        jr big_at
big_l:  ld b,1
big_at: push hl
        push bc
        inc c
        ld a,3
        call big_line
        pop bc
        pop hl
        ld a,1
        jp big_line

; ---------------------------------------------------------------------------
; FIGHTER SELECT: a big portrait, what they can do, and eight heads along the
; bottom.  Carry set if backed out.
; ---------------------------------------------------------------------------
CELLTOP equ 50
select_screen:
        call css0
        xor a
        call load_screen
        xor a
        ld (sel_cur),a
        ld a,$FF
        ld (sel_p1),a
        ld (sel_said),a
        call .pick
        ret c
        ld (sel_p1),a
        ld a,(two_player)
        or a
        ret z
        ld a,(sel_p1)           ; player 2 starts on the next one along
        inc a
        and 7
        ld (sel_cur),a
        call .pick
        ret c
        ld (sel_p2),a
        or a
        ret
.pick:  call clear_keys
.draw:  ld a,(sel_p1)
        inc a
        jr z,.one
        ; ---- player 2 picks: face to face
        ld a,(sel_cur)
        ld c,2
        ld de,PORT2
        call load_port
        call bg_to_sb
        ld hl,PORT1
        ld bc,0
        call port_draw
        ld hl,PORT2
        ld b,18
        ld c,0
        call port_draw
        ld hl,s_vs
        ld b,15
        ld c,20
        ld a,1
        call text
        ld a,(sel_p1)
        call name_of
        ld b,1
        ld c,45
        ld a,1
        call text
        ld a,(sel_cur)
        call name_of
        ld c,45
        ld a,1
        call text_r
        ld hl,s_player2
        ld c,45
        xor a
        call text_c
        ld a,(sel_p1)
        ld e,0
        call cell_frame
        jr .blink
.one:   ; ---- player 1 picks: the portrait and the moves
        ld a,(sel_cur)
        ld c,0
        ld de,PORT1
        call load_port
        ld a,(sel_cur)
        call load_words
        call bg_to_sb
        ld hl,PORT1
        ld bc,0
        call port_draw
        ld a,(sel_cur)
        call name_of
        ld b,15
        ld c,1
        call big_at
        ld hl,TXTBUF
        ld b,15
        ld c,14
        ld a,1
        call h_text
        ld a,(sel_cur)
        ld e,2
        call stage_text
        ld b,15
        ld c,20
        xor a
        call text
        ld hl,s_ab
        ld b,15
        ld c,27
        ld a,1
        call text
        ld hl,TXTBUF+32
        ld b,16
        ld c,33
        xor a
        call h_text
        ld hl,s_dab
        ld b,15
        ld c,39
        ld a,1
        call text
        ld hl,TXTBUF+64
        ld b,16
        ld c,45
        xor a
        call h_text
        ld hl,s_player1
        ld b,3
        ld c,45
        ld a,1
        call text
.blink: ld a,1
        ld (copy_full),a
        ld hl,sel_said          ; once: "choose your fighter"
        inc (hl)
        jr nz,.w
        call menu_frame
        ld a,V_CHOOSE
        ld c,$10
        call voice
.w:     ld hl,gtick
        inc (hl)
        ld a,(hl)
        and 7
        jr nz,.nb
        bit 3,(hl)
        ld e,$55
        jr z,$+4
        ld e,$FF
        ld a,(sel_cur)
        call cell_frame
        ld a,1
        ld (copy_full),a
.nb:    call menu_frame
        call menu_keys
        ld c,a
        ld a,b
        bit 2,a                 ; Q: back
        jr nz,.back
        ld a,c
        bit 5,a                 ; B: back
        jr nz,.back
        bit 4,a
        jr nz,.take
        ld a,b
        and 3
        jr nz,.take
        ld a,(sel_cur)
        ld e,a
        bit 2,c
        jr z,$+3
        dec a
        bit 3,c
        jr z,$+3
        inc a
        bit 0,c
        jr z,$+4
        sub 4
        bit 1,c
        jr z,$+4
        add a,4
        and 7
        cp e
        jr z,.w
        ld (sel_cur),a
        ld a,7
        ld (gtick),a
        call blip
        jp .draw
.take:  ld a,(sel_cur)
        add a,V_N0
        call say
        ld a,(sel_cur)
        or a
        ret
.back:  scf
        ret
; cell_frame: A = cell, E = colour byte: a frame round that head
cell_frame:
        add a,a
        add a,a
        ld b,a
        ld c,CELLTOP
        ld a,e
        push bc
        ld d,4
        ld e,1
        push af
        call fill_rect
        pop af
        pop bc
        push bc
        ld c,63
        ld d,4
        ld e,1
        push af
        call fill_rect
        pop af
        pop bc
        ld e,a
        call sb_addr            ; HL = top-left byte
        ld b,14
.l:     push bc
        ld a,e
        and $C0
        ld c,a
        ld a,(hl)
        and $3F
        or c
        ld (hl),a
        inc hl
        inc hl
        inc hl
        ld a,e
        and 3
        ld c,a
        ld a,(hl)
        and $FC
        or c
        ld (hl),a
        ld bc,29
        add hl,bc
        pop bc
        djnz .l
        ret
sel_said: db 0
s_player1: db "PLAYER 1",0
s_player2: db "PLAYER 2",0
s_ab:   db "PUNCH+KICK",0
s_dab:  db "DOWN+PUNCH+KICK",0

; ---------------------------------------------------------------------------
; WORLD TOUR
; tour_next: set up fight number (tour_pos): the seven other fighters in
; order, each at home, then Sable.  Shows the map.  Carry = tour complete.
; ---------------------------------------------------------------------------
tour_next:
        ld a,(tour_pos)
        cp 8
        ccf
        ret c
        call tour_stop
        ld (sel_p2),a
        ld (sel_stage),a
        call map_screen
        or a
        ret
; tour_stop: A = fight number -> A = whose home it is at
tour_stop:
        cp 7
        jr z,.boss
        ld hl,sel_p1
        cp (hl)
        ret c
        inc a
        ret
.boss:  ld a,8
        ret
; map_at: A = stage -> D = x, E = y on the map
map_at: add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,stage_info+2
        add hl,de
        ld d,(hl)
        inc hl
        ld e,(hl)
        ret

; map_screen: fly from the last stop to the next, then ring it
map_screen:
        call css0
        ld a,1
        call load_screen
        ld a,(tour_pos)
        or a
        ld a,(sel_p1)
        jr z,.from
        ld a,(tour_pos)
        dec a
        call tour_stop
.from:  call map_at
        push de
        ld a,(sel_stage)
        call map_at
        ld a,d
        ld (map_px),a
        xor a
        ld (map_px+1),a
        ld a,e
        ld (map_py),a
        pop bc                  ; from B,C to D,E in 32 steps
        xor a
        ld l,a
        ld h,b
        ld (fl_x),hl
        ld h,c
        ld (fl_y),hl
        ld a,d
        sub b
        call .x8
        ld (fl_dx),hl
        ld a,h
        rlca
        and 1
        ld (fl_flip),a
        ld a,e
        sub c
        call .x8
        ld (fl_dy),hl
        xor a
        ld (fl_t),a
        ld (fl_n),a
        ld hl,sfx_plane
        call play_sfx
        call clear_keys
.fly:   call map_base
        call fly_step
        ld a,1
        ld (copy_full),a
        call menu_frame
        call menu_keys
        and $30
        jr nz,.there
        ld hl,fl_t
        inc (hl)
        ld a,(hl)
        cp 33
        jr c,.fly
.there: call stop_sfx
        call map_base
        call .ring
        ld a,(sel_stage)
        add a,V_T0
        ld c,$10
        call voice
        call clear_keys
        ld b,20
.l:     push bc
        call .ring
        call menu_keys
        pop bc
        and $30
        ret nz
        djnz .l
        or a
        ret
.ring:  ld a,b
        and 4
        ld a,1
        jr z,$+4
        ld a,3
        call set_colour
        ld hl,(map_px)
        ld (pt_x),hl
        ld a,(map_py)
        ld (pt_row),a
        xor a
        ld (pt_flip),a
        ld (clip_top),a
        ld hl,fx_mark
        call draw_points
        ld a,1
        ld (copy_full),a
        jp menu_frame
.x8:    ; A = a distance (signed, carry from the subtraction) -> HL = A * 8
        ld l,a
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        add hl,hl
        ret
; map_base: the map, and what is next
map_base:
        call bg_to_sb
        ld hl,s_tour
        ld b,1
        ld c,2
        ld a,1
        call text
        ld hl,s_score
        ld b,19
        ld c,2
        xor a
        call text
        ld hl,(score)
        ld b,25
        ld c,2
        xor a
        call put_score
        ld a,(tour_pos)
        add a,'1'
        ld (s_fightn+6),a
        ld hl,s_fightn
        ld b,1
        ld c,58
        ld a,1
        call text
        ld a,(sel_stage)
        ld e,0
        call stage_text
        ld b,10
        ld c,58
        xor a
        jp text
; fly_step: the dotted line so far, and the plane
fly_step:
        ld a,1
        call set_colour
        ld a,(fl_n)
        or a
        jr z,.nt
        ld b,a
        ld hl,fl_trail
.d:     push bc
        ld e,(hl)
        inc hl
        ld a,(hl)
        inc hl
        push hl
        ld l,e
        ld h,0
        call plot
        pop hl
        pop bc
        djnz .d
.nt:    ; the arc: t * (32 - t) / 32 rows up
        ld a,(fl_t)
        ld b,a
        ld a,32
        sub b
        ld e,a
        ld d,0
        ld hl,0
        inc b
        jr .m1
.m:     add hl,de
.m1:    djnz .m
        add hl,hl
        add hl,hl
        add hl,hl               ; H = that / 32
        ld a,(fl_y+1)
        sub h
        ld (pt_row),a
        ld c,a
        ld a,(fl_x+1)
        ld (pt_x),a
        ld b,a
        xor a
        ld (pt_x+1),a
        ld a,(fl_t)             ; every third step leaves a dot
        and 1
        jr nz,.nd
        ld hl,fl_n
        ld a,(hl)
        inc (hl)
        add a,a
        ld e,a
        ld d,0
        ld hl,fl_trail
        add hl,de
        ld (hl),b
        inc hl
        ld (hl),c
.nd:    ld a,(fl_flip)
        ld (pt_flip),a
        ld a,3
        call set_colour
        ld hl,pl_body
        call draw_points
        ld a,1
        call set_colour
        ld hl,pl_wing
        call draw_points
        ld hl,(fl_x)
        ld de,(fl_dx)
        add hl,de
        ld (fl_x),hl
        ld hl,(fl_y)
        ld de,(fl_dy)
        add hl,de
        ld (fl_y),hl
        ret
pl_body: db 19                  ; dx, dy up
        db -5,1,-5,2,-6,3,-4,1,-3,1,-2,1,-1,1,0,1,1,1,2,1,3,1,4,1,5,1,6,0
        db -5,0,-3,0,4,0,5,0,-6,2
pl_wing: db 14
        db -4,0,-2,0,-1,0,0,0,1,0,2,0,3,0,-1,-1,0,-1,-2,-2,-1,-2,-3,-3,-2,-3,0,2
fl_x:   ds 2
fl_y:   ds 2
fl_dx:  ds 2
fl_dy:  ds 2
fl_flip: ds 1
fl_t:   ds 1
fl_n:   ds 1
fl_trail: ds 40
s_tour: db "WORLD TOUR",0
s_score: db "SCORE",0

; fight_it: the versus card, load, fight.  Carry = back to the menu
fight_it:
        call stop_sfx
        call vs_card
        ld a,(sel_p1)
        ld (want_a),a
        ld a,(sel_p2)
        ld (want_b),a
        ld a,(sel_stage)
        ld (want_stage),a
        call load_match
        jp run_match

; ---------------------------------------------------------------------------
; vs_card: the two of them slide in, nose to nose.  It stays up while the
; fighters and the arena come off the card.
; ---------------------------------------------------------------------------
vs_card:
        call css0
        ld a,2
        call load_screen
        ld a,(sel_p1)
        ld c,0
        ld de,PORT1
        call load_port
        ld a,(sel_p2)
        ld c,2
        ld de,PORT2
        call load_port
        ld a,-14
.sl:    ld (sl_x),a
        call faces
        call .top
        ld a,1
        ld (copy_full),a
        call menu_frame
        ld a,(sl_x)
        add a,2
        cp 2
        jr nz,.sl
        ld hl,sfx_hit_hvy
        call play_sfx
        ld a,(latch)
        xor $10
        call css_set
        call menu_frame
        call css0
        ld a,(sel_p1)
        call name_of
        ld c,52
        call big_l
        ld a,(sel_p2)
        call name_of
        ld c,52
        call big_r
        ld a,1
        ld (copy_full),a
        call menu_frame
        ld a,(demo_on)
        or a
        ret nz
        ld a,(sel_p1)
        add a,V_N0
        call say
        ld a,V_VS
        call say
        ld a,(sel_p2)
        add a,V_N0
        jp say
.top:   ld a,(tour_on)
        or a
        jr z,.nt
        ld a,(sel_stage)
        ld e,0
        call stage_text
        call .r
        ld a,(tour_pos)
        cp 7
        ld hl,s_final
        jr z,.l
        add a,'1'
        ld (s_fightn+6),a
        ld hl,s_fightn
        jr .l
.nt:    ld a,(sel_stage)
        ld e,2
        call stage_text
        call .r
        ld a,(sel_stage)
        ld e,0
        call stage_text
.l:     ld b,1
        ld c,1
        ld a,1
        jp text
.r:     ld c,1
        xor a
        jp text_r

; faces: the picture in the clean view with both portraits, (sl_x) columns
; from where they belong
faces:  call bg_to_sb
        ld a,(sl_x)
        ld b,a
        ld c,7
        ld hl,PORT1
        call port_draw
        ld a,(sl_x)
        neg
        add a,18
        ld b,a
        ld c,7
        ld hl,PORT2
        jp port_draw
sl_x:   ds 1

; ---------------------------------------------------------------------------
; win_screen: the winner has a word; the loser has two black eyes.  Then the
; points.  Carry = back to the menu.
; ---------------------------------------------------------------------------
win_screen:
        call stop_sfx
        call css0
        ld a,3
        call load_screen
        ld a,(match_res)
        or a
        ld c,0
        jr z,$+3
        inc c
        ld a,(sel_p1)
        ld de,PORT1
        call load_port
        ld a,(match_res)
        cp 1
        ld c,2
        jr z,$+3
        inc c
        ld a,(sel_p2)
        ld de,PORT2
        call load_port
        xor a
        ld (sl_x),a
        call faces
        ld a,(match_res)
        cp 2
        jr z,.draw
        or a
        ld a,(sel_p1)
        jr z,$+5
        ld a,(sel_p2)
        push af
        call load_words
        ld hl,(tour_on)         ; "you win", "you lose", or whoever it was
        dec l
        jr nz,.who
        ld a,(match_res)
        or a
        ld a,V_WIN
        jr z,$+4
        ld a,V_LOSE
        ld (wn_say),a
        jr .nm
.who:   ld a,V_WINS
        ld (wn_say),a
        pop af
        push af
        add a,V_N0
        push af
        ld a,1
        ld (copy_full),a
        call menu_frame
        pop af
        call say
.nm:    pop af
        call name_of
        push hl
        call strlen
        pop hl
        push af
        ld b,1
        ld c,1
        ld a,1
        call text
        pop af
        add a,2
        ld b,a
        ld c,1
        ld a,1
        ld hl,s_wins
        call text
        ld a,1
        ld (copy_full),a
        call menu_frame
        ld a,(wn_say)
        call say
        call random
        and 64
        ld l,a
        ld h,0
        ld de,TXTBUF+3*32
        add hl,de
        ld de,msgbuf1
        ld bc,32
        push hl
        call h_ldir
        pop hl
        ld bc,32
        add hl,bc
        ld de,msgbuf2
        call h_ldir
        call clear_keys
        ld hl,msgbuf1
        ld c,52
        call type_line
        ld hl,msgbuf2
        ld c,58
        call type_line
        ld b,100
        call wait_key
        jr .pts
.draw:  ld hl,s_drawgame
        ld c,1
        ld a,1
        call text_c
        ld a,1
        ld (copy_full),a
        call menu_frame
        ld a,V_DRAW
        call say
.pts:   call box_clear
        ld a,(tour_on)
        or a
        ld hl,s_again
        jr z,.ask
        ld a,(match_res)
        or a
        jr z,.tally
        ld hl,(score0)          ; the points from a lost fight go back
        ld (score),hl
        ld hl,s_tryagain
        ld c,52
        ld a,1
        call text_c
        ld hl,s_yesno
.ask:   ld c,58
        xor a
        call text_c
        ld a,1
        ld (copy_full),a
        call clear_keys
.w:     call menu_frame
        call menu_keys
        bit 5,a
        jr nz,.menu
        bit 4,a
        jr nz,.go
        bit 2,b
        jr nz,.menu
        ld a,b
        and 3
        jr z,.w
.go:    call sfx_select
        or a
        ret
.menu:  scf
        ret
.tally: ; ---- strength and seconds left turn into points
        ld hl,s_vital
        ld b,1
        ld c,52
        ld a,1
        call text
        ld hl,s_secs
        ld b,18
        ld c,52
        ld a,1
        call text
        ld hl,s_score
        ld b,1
        ld c,58
        ld a,1
        call text
        ld hl,0
        ld (tl_a),hl
        ld (tl_b),hl
        xor a
        ld (tl_fast),a
        call clear_keys
        ld hl,p1+F_HP
        ld (tl_p),hl
        ld hl,tl_a
        ld c,4
        call .count
        ld hl,round_time
        ld (tl_p),hl
        ld hl,tl_b
        ld c,1
        call .count
        call new_best
        jr c,.nb
        ld hl,s_best
        ld b,18
        ld c,58
        xor a
        call text
        ld a,1
        ld (copy_full),a
.nb:    ld hl,sfx_sel
        call play_sfx
        call clear_keys
        ld b,150
        call wait_key
        or a
        ret
.count: ; HL = the running total, (tl_p) = what is left, C = how much is 100
        ld (tl_t),hl
        ld a,c
        ld (tl_c),a
.c:     ld hl,(tl_p)
        ld a,(tl_c)
        ld c,a
        ld a,(hl)
        or a
        jr z,.show
        sub c
        jr nc,$+3
        xor a
        ld (hl),a
        ld a,1
        call add_score
        ld hl,(tl_t)
        inc hl
        ld a,(hl)
        add a,1
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        ld hl,(tl_p)
        ld a,(hl)
        and 3                   ; (four at a time if fire is pressed)
        jr z,$+8
        ld a,(tl_fast)
        or a
        jr nz,.c
        ld hl,sfx_blip
        call play_sfx
        call .show
        call menu_frame
        call menu_keys
        and $30
        jr z,.c
        ld a,1
        ld (tl_fast),a
        jr .c
.show:  call tl_boxes
        ld a,1
        ld (copy_full),a
        ret
; tl_boxes: the three numbers
tl_boxes:
        ld b,9
        ld c,52
        ld d,7
        call .clr
        ld b,24
        ld c,52
        ld d,7
        call .clr
        ld b,9
        ld c,58
        ld d,7
        call .clr
        ld hl,(tl_a)
        ld b,10
        ld c,52
        xor a
        call put_score
        ld hl,(tl_b)
        ld b,24
        ld c,52
        xor a
        call put_score
        ld hl,(score)
        ld b,10
        ld c,58
        xor a
        jp put_score
.clr:   ld a,$AA
        ld e,6
        jp fill_rect
tl_a:   ds 2
tl_b:   ds 2
tl_p:   ds 2
tl_t:   ds 2
tl_c:   ds 1
tl_fast: ds 1
; new_best: keep the best score.  NC = this is one.
new_best:
        ld a,(hiscore)
        ld h,a
        ld a,(hiscore+1)
        ld l,a
        ld a,(score)
        ld d,a
        ld a,(score+1)
        ld e,a
        or a
        sbc hl,de
        ccf
        ret c
        ld hl,(score)
        ld (hiscore),hl
        ret
; box_clear: the bottom two lines
box_clear:
        ld b,0
        ld c,51
        ld d,32
        ld e,13
        ld a,$AA
        jp fill_rect
; type_line: HL = a line, C = row: letter by letter (at once if fire is held)
type_line:
        ld a,1
        ld (txt_col),a
        ld b,1
.l:     ld a,(hl)
        or a
        ret z
        push hl
        push bc
        call glyph
        pop bc
        pop hl
        inc hl
        inc b
        ld a,(p1_cur)
        and $30
        jr nz,.l
        bit 0,b
        jr nz,.l
        push hl
        push bc
        ld hl,sfx_type
        call play_sfx
        ld a,1
        ld (copy_full),a
        call menu_frame
        pop bc
        pop hl
        jr .l
; wait_key: show the screen, then up to B ticks, or a button
wait_key:
        ld a,1
        ld (copy_full),a
.t:     push bc
        call menu_frame
        call menu_keys
        and $30
        ld c,a
        ld a,b
        and 3
        or c
        pop bc
        ret nz
        djnz .t
        ret
wn_say: db 0
s_wins: db "WINS!",0
s_tryagain: db "GET UP AND TRY AGAIN?",0
s_yesno: db "PUNCH: YES   KICK: MENU",0
s_vital: db "STRENGTH",0
s_secs: db "TIME",0
s_best: db "BEST SCORE!",0

; ---------------------------------------------------------------------------
; ending: the tour is won.  The cup, what became of the champion, and then
; everybody takes a bow.
; ---------------------------------------------------------------------------
ending:
        call stop_sfx
        call css0
        ld a,4
        call load_screen
        ld a,(sel_p1)
        ld c,0
        ld de,PORT1
        call load_port
        ld a,(sel_p1)
        call load_words
        call .pic
        ld a,(sel_p1)
        call name_of
        ld c,46
        call big_text
        ld hl,s_champ
        ld c,58
        xor a
        call text_c
        ld a,1
        ld (copy_full),a
        call menu_frame
        ld a,V_CHAMP
        call say
        ld a,(sel_p1)
        add a,V_T0
        ld c,$10
        call voice
        ld b,25
        call wait_key
        ld hl,TXTBUF+8*32
        call .page
        ld hl,TXTBUF+11*32
        call .page
        ; ---- the cast
        ld hl,tune_title
        call play_loop
        xor a
.cast:  ld (cs_n),a
        ld c,0
        ld de,PORT1
        call load_port
        ld a,(cs_n)
        call load_words
        ld a,32
.in:    ld (sl_x),a
        call blue_screen
        ld hl,s_star
        ld c,1
        xor a
        call text_c
        ld a,(sl_x)
        ld b,a
        ld c,7
        ld hl,PORT1
        call port_draw
        ld a,1
        ld (copy_full),a
        call menu_frame
        ld a,(sl_x)
        sub 4
        jr nc,.in
        ld a,(cs_n)             ; name and nickname
        call name_of
        ld b,15
        ld c,14
        call big_at
        ld hl,TXTBUF
        ld b,15
        ld c,28
        ld a,1
        call h_text
        ld a,(cs_n)
        ld e,2
        call stage_text
        ld b,15
        ld c,36
        xor a
        call text
        ld b,45
        call wait_key
        ld a,(cs_n)
        inc a
        cp 9
        jr nz,.cast
        ; ---- the end
        ld a,4
        call load_screen
        ld a,(sel_p1)
        ld c,0
        ld de,PORT1
        call load_port
        call .pic
        ld hl,s_theend
        ld b,1
        ld c,46
        ld a,1
        call text
        ld hl,s_score
        ld b,19
        ld c,46
        ld a,1
        call text
        ld hl,(score)
        ld b,25
        ld c,46
        xor a
        call put_score
        ld hl,s_thanks
        ld c,52
        xor a
        call text_c
        ld hl,s_vibed
        ld c,58
        ld a,1
        call text_c
        call clear_keys
.w:     ld b,200
        call wait_key
        jr z,.w
        jp stop_sfx
.pic:   call bg_to_sb
        ld hl,PORT1
        ld bc,0
        jp port_draw
.page:  ; HL = three lines, typed
        push hl
        call .pic
        call clear_keys
        pop hl
        ld c,46
.pl:    push hl
        push bc
        ld de,msgbuf1
        ld bc,32
        call h_ldir
        pop bc
        push bc
        ld hl,msgbuf1
        call type_line
        pop bc
        pop hl
        ld de,32
        add hl,de
        ld a,c
        add a,6
        ld c,a
        cp 64
        jr nz,.pl
        ld b,150
        jp wait_key
cs_n:   ds 1
s_champ: db "CHAMPION OF THE WORLD!",0
s_star: db "INTERNATIONAL FISTICUFFS!",0
s_theend: db "THE END",0
s_thanks: db "THANK YOU FOR PLAYING",0

; demo: two CPU fighters, chosen at random, at the second one's home
demo:
        call stop_sfx
        ld a,1
        ld (demo_on),a
        xor a
        ld (two_player),a
        ld (tour_on),a
.pick:  call random
        and 7
        ld (sel_p1),a
        call random
        and 7
        ld (sel_p2),a
        ld (sel_stage),a
        ld hl,demo_n            ; the first one since power-on: two different fighters,
        ld b,(hl)               ; in a green, yellow, blue and red arena
        inc b
        dec b
        jr nz,.any
        ld hl,sel_p1
        cp (hl)
        jr z,.pick
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,stage_info
        add hl,de
        bit 4,(hl)
        jr nz,.pick
        ld a,1
        ld (demo_n),a
.any:   ld a,(opt_diff)
        push af
        ld a,2
        ld (opt_diff),a
        call fight_it
        pop af
        ld (opt_diff),a
        xor a
        ld (demo_on),a
        ld a,(quit_key)
        ld (att_n),a
        jp front_main


; the controls: a picture (tools/screens.py).  In the attract loop for ten
; seconds (a key goes back to the title), or from the menu, where it leads on
; to the control test
att_keys:
        call keys_pic
        ld b,250
        call wait_key
        jp z,demo
        jp front_main
controls:
        call sfx_select
        call keys_pic
        ld b,0                  ; its own prompt
        ld c,58
        ld d,32
        ld e,6
        ld a,$AA
        call fill_rect
        ld hl,s_ckeys
        ld c,58
        ld a,1
        call text_c
        ld a,1
        ld (copy_full),a
.w:     call menu_frame
        call menu_keys
        bit 5,a                 ; kick or Q: back
        jp nz,front_main
        bit 2,b
        jp nz,front_main
        and $10
        jr nz,control_test
        ld a,b
        and 3
        jr z,.w
        jr control_test
keys_pic:
        call css0
        ld a,6
        call load_screen
        call bg_to_sb
        jp clear_keys
s_ckeys: db "PUNCH: TEST THEM   KICK: BACK",0

control_test:
        call stop_sfx
        ld hl,ct_drop
        ld b,16
.z:     ld (hl),0
        inc hl
        djnz .z
        xor a
        ld (ct_gap),a
        ld a,$FF
        ld (ct_fa),a
        ld (ct_fb),a
        ld a,1
        ld (ct_on),a
        ld a,4
        ld (tick_len),a
        call clear_keys
.loop:  call ct_draw
        call frame_end
        call menu_keys
        ld a,b
        and 5                   ; RETURN or Q
        jr z,.loop
        xor a
        ld (ct_on),a
        ld a,2
        ld (tick_len),a
        jp front_main

ct_draw:
        xor a
        call cls_sb
        ld hl,s_ct_title
        ld c,0
        ld a,1
        call text_c
        ; live pads
        ld hl,s_ct_j1
        ld a,(pad_j1)
        ld c,7
        call ct_pad
        ld hl,s_ct_j2
        ld a,(pad_j2)
        ld c,13
        call ct_pad
        ld hl,s_ct_k1
        ld a,(pad_k1)
        ld c,19
        call ct_pad
        ld hl,s_ct_k2
        ld a,(pad_k2)
        ld c,25
        call ct_pad
        ; raw ports
        ld hl,s_ct_ports
        ld b,0
        ld c,32
        ld a,2
        call text
        ld hl,raw_2c
        ld b,0
        ld c,38
        ld d,7
.rp:    push bc
        push de
        push hl
        ld a,(hl)
        call hex2
        pop hl
        pop de
        pop bc
        push bc
        push de
        push hl
        ld hl,num_buf
        ld a,1
        call text
        pop hl
        pop de
        pop bc
        inc hl
        ld a,b
        add a,3
        ld b,a
        dec d
        jr nz,.rp
        ; drop-outs: joystick 1 and 2, U D L R
        ld hl,s_ct_drop
        ld b,0
        ld c,45
        ld a,2
        call text
        ld hl,ct_drop
        ld c,45
        call ct_counts
        ld c,51
        ld hl,s_ct_drop2
        ld b,0
        ld a,2
        push bc
        call text
        pop bc
        ld hl,ct_drop+6
        call ct_counts
        ; A+B gap
        ld hl,s_ct_gap
        ld b,0
        ld c,58
        ld a,2
        call text
        ld a,(ct_gap)
        call num2
        xor a
        ld (num_buf+2),a
        ld hl,num_buf
        ld b,9
        ld c,58
        ld a,1
        call text
        ld hl,s_ct_exit
        ld b,14
        ld c,58
        ld a,3
        call text
        ld a,1
        ld (copy_full),a
        ret

; ct_pad: HL = label, A = pad bits, C = row
ct_pad:
        ld (ct_bits),a
        push bc
        ld b,0
        ld a,2
        call text
        pop bc
        ld hl,s_ct_syms
        ld b,7
        ld d,1
.s:     push bc
        push de
        push hl
        ld a,(hl)
        ld (num_buf),a
        xor a
        ld (num_buf+1),a
        ld a,(ct_bits)
        and d
        ld a,2
        jr z,$+4
        ld a,1
        ld hl,num_buf
        call text
        pop hl
        pop de
        pop bc
        inc hl
        inc b
        inc b
        sla d
        bit 6,d
        jr z,.s
        ret

; ct_counts: HL = 4 counters, C = row -> printed at columns 14..
ct_counts:
        ld b,10
        ld d,4
.c:     push bc
        push de
        push hl
        ld a,(hl)
        push bc
        call num2
        pop bc
        xor a
        ld (num_buf+2),a
        ld hl,num_buf
        ld a,1
        call text
        pop hl
        pop de
        pop bc
        inc hl
        ld a,b
        add a,4
        ld b,a
        dec d
        jr nz,.c
        ret

; hex2: A -> two hex digits in num_buf
hex2:
        push af
        rrca
        rrca
        rrca
        rrca
        call .d
        ld (num_buf),a
        pop af
        call .d
        ld (num_buf+1),a
        xor a
        ld (num_buf+2),a
        ret
.d:     and 15
        add a,'0'
        cp '9'+1
        ret c
        add a,7
        ret

