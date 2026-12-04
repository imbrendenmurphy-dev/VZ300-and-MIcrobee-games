; =====================================================================
;  front.asm - the title, the menu, the attract sequence, new and saved games
; =====================================================================
MENU_ROW    equ 17                  ; the menu box: rows 16-26, columns 8-31
IDLE        equ 1100                ; fields before the attract sequence moves on

; title_up: HL = the packed title picture, in this block: show it, with the credit
title_up:   ld a,HOME
            ld de,ROOMBITS
            call unlz
            ld a,HOME
            ld de,RCODE
            call unlz
            ld a,HOME
            ld de,META
            call unlz
title_show: call display_off
            call show_room
            ld a,1
            ld (rm_anim),a
            call anim_all
            ld de,$F000+28*40
            ld bc,80
            call blank_cells
            ld a,SALMON_INK
            ld (pen),a
            ld de,$F000+29*40+11
            ld hl,s_credit
            call str
            jp display_on

; front_first: after loading: the settings from the disk, then the title
front_first:
            call load_save
            ld a,(sv_ok)
            or a
            jr z,front_main
            ld a,(svbuf+13)
            and 3
            cp 3
            jr nz,.ok
            xor a
.ok:        ld (aud_mode),a
; front_main: the title.  Never returns.
front_main: ld sp,STACKTOP
            xor a
            ld (demo_mode),a
            ld (demo_quit),a
            ld (ending),a
            ld (auto_walk),a
            ld (hud_timer),a
            ld (hud_dirty),a
            ld (menu_sel),a
            ld (nu),a
            ld (nc4),a
            call set_sound
            call load_save
            ld a,(sv_game)          ; with a camp to go back to, start on CONTINUE
            or a
            jr z,.new
            ld a,1
            ld (menu_sel),a
.new:       call display_off
            ld a,TITLE_ID
            call load_room
            call title_show
            call display_off
            ld de,$F000+16*40+8
            ld bc,11*256+24
            ld a,LIME_INK
            ld (pen),a
            call box
            call menu_draw
            call display_on
            ld a,MUS_TITLE
            call play_song
            ld hl,0
            ld (idle_ct),hl
            call wait_up
.loop:      call flush              ; the falls run on, the march plays
            xor a
            ld (fields),a
            call aud_tick
            call read_real
            ld a,(in_new)
            or a
            jr nz,.key
            ld a,K_ESC
            call key
            jp nz,quit_dos
            ld hl,(idle_ct)
            inc hl
            ld (idle_ct),hl
            ld de,IDLE
            or a
            sbc hl,de
            jr c,.loop
            jp attract
.key:       ld hl,0
            ld (idle_ct),hl
            ld b,a
            and IN_UP
            jr nz,.up
            ld a,b
            and IN_DOWN
            jr nz,.down
            ld a,b
            and IN_FIRE|IN_PAUSE
            jr nz,.fire
            jr .loop
.up:        ld a,(menu_sel)
            or a
            jr z,.loop
            dec a
            jr .skip
.down:      ld a,(menu_sel)
            cp 4
            jr z,.loop
            inc a
.skip:      cp 1                    ; no camp, no CONTINUE
            jr nz,.set
            ld b,a
            ld a,(sv_game)
            or a
            ld a,b
            jr nz,.set
            ld a,(menu_sel)
            or a
            ld a,2
            jr z,.set
            xor a
.set:       ld (menu_sel),a
            ld hl,sfx_step
            xor a
            call sfx
.redraw:    call wait_vb
            call menu_marks
            jr .loop
.fire:      ld a,(menu_sel)
            or a
            jp z,new_game
            dec a
            jp z,continue_game
            dec a
            jr z,.sound
            dec a
            jr z,.how
            jp quit_dos
.sound:     ld a,(aud_mode)         ; everything, effects only, off
            inc a
            cp 3
            jr c,.s1
            xor a
.s1:        ld (aud_mode),a
            call set_sound
            call wait_vb
            call menu_sound
            ld hl,sfx_pickup
            ld a,3
            call sfx
            call save_settings
            jp .loop
.how:       ld hl,page_how
            call text_page
            jp front_main

; set_sound: the volumes for (aud_mode)
set_sound:  ld a,(aud_mode)
            or a
            ld b,1
            jr z,.m
            ld b,0
.m:         cp 2
            ld a,1
            jr nz,.s
            xor a
.s:         ld (sfx_vol),a
            ld a,b
            ld (music_vol),a
            ret

; save_settings: the settings to the disk; the camp in the save stays as it is
save_settings:
            call load_save
            ld a,(sv_ok)
            or a
            jr nz,.have
            ld hl,svbuf             ; a fresh record
            ld de,svbuf+1
            ld bc,SV_LEN-1
            ld (hl),0
            ldir
.have:      ld hl,s_magic
            ld de,svbuf
            ld bc,6
            ldir
            ld a,1
            ld (svbuf+6),a
            ld a,(aud_mode)
            ld (svbuf+13),a
            call sv_sum
            ld (svbuf+83),a
            ld a,1
            jp save_io

menu_draw:  ld a,WHITE_INK
            ld (pen),a
            ld de,$F000+MENU_ROW*40+12
            ld hl,s_new
            call str
            ld a,(sv_game)
            or a
            ld a,WHITE_INK
            jr nz,.c
            ld a,BLUE_INK
.c:         ld (pen),a
            ld de,$F000+MENU_ROW*40+80+12
            ld hl,s_cont
            call str
            call menu_sound
            ld a,WHITE_INK
            ld (pen),a
            ld de,$F000+MENU_ROW*40+240+12
            ld hl,s_how
            call str
            ld de,$F000+MENU_ROW*40+320+12
            ld hl,s_exit
            call str
menu_marks: ld b,0                  ; the arrow
            ld de,$F000+MENU_ROW*40+10
            ld a,YELLOW_INK
            ld (pen),a
.l:         push bc
            push de
            ld a,(menu_sel)
            cp b
            ld a,12
            jr z,.p
            ld a,32
.p:         call putc
            pop de
            ld hl,menu_gap
            pop bc
            push bc
            ld c,b
            ld b,0
            add hl,bc
            ld l,(hl)
            ld h,0
            add hl,de
            ex de,hl
            pop bc
            inc b
            ld a,b
            cp 5
            jr nz,.l
            ret
menu_gap:   db 80,80,80,80,0
menu_sound: ld a,WHITE_INK
            ld (pen),a
            ld de,$F000+MENU_ROW*40+160+12
            ld hl,s_snd
            call str
            ld a,(aud_mode)
            add a,a
            ld e,a
            ld d,0
            ld hl,snd_tab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld a,LIME_INK
            ld (pen),a
            ld de,$F000+MENU_ROW*40+160+19
            jp str
snd_tab:    dw s_s0,s_s1,s_s2
s_new:      db "NEW EXPEDITION",0
s_cont:     db "CONTINUE FROM CAMP",0
s_snd:      db "SOUND: ",0
s_s0:       db "EVERYTHING",0
s_s1:       db "EFFECTS   ",0
s_s2:       db "OFF       ",0
s_how:      db "HOW TO PLAY",0
s_exit:     db "BACK TO CP/M",0
s_credit:   db "VIBED BY BPM  2026",0

; ---------------------------------------------------------------------
; attract: the story, the demo, the cast, the demo, ...
attract:    ld a,(attract_n)
            inc a
            and 3
            ld (attract_n),a
            jr z,.cast
            cp 2
            jp nz,start_demo
            ld hl,page_story
            call text_page
            jp front_main
.cast:      call show_cast
            jp front_main

clear_game: ld hl,flags
            ld de,flags+1
            ld bc,67
            ld (hl),0
            ldir
            xor a
            ld (deaths),a
            ld (walk_started),a
            ld (auto_walk),a
            ld (ending),a
            ld (hud_timer),a
            ld (rs_state),a
            ld (respawn),a
            ld (pause_req),a
            ld (journal_req),a
            ld (in_new),a
            dec a
            ld (cur_region),a
            ld (cur_song),a
            ld a,1
            ld (rs_room),a
            ld hl,30*256
            ld (rs_x),hl
            ld hl,48*256
            ld (rs_y),hl
            ret

new_game:   ld hl,page_story
            call text_page
            ld hl,page_how
            call text_page
            call clear_game
go_play:    call respawn_now
            jp game_loop

continue_game:
            call clear_game
            call restore_game
            jr go_play

; start_demo: Kit plays from a recording (any key ends it)
start_demo: call clear_game
            ld hl,demo_rec
            ld (demo_ptr),hl
            xor a
            ld (demo_cnt),a
            ld (demo_quit),a
            ld (demo_last),a
            inc a
            ld (demo_mode),a
            ld (demo_held),a
            ld hl,$7A3B             ; the same dice every time
            ld (rng),hl
            jr go_play
demo_rec:   include "demo.inc"
            db 0,0
