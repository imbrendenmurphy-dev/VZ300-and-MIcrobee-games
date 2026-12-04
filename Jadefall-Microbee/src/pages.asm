; =====================================================================
;  pages.asm - the pages of text, the cast, the map, the journal, pause, the ending
; =====================================================================
; text_page: HL = a page (see lines): shown until fire, or for about 12 seconds
text_page:  push hl
            call page_begin
            pop hl
            ld de,$F000+5*40
            call lines
            call display_on
            call wait_up
            ld bc,700
            jp pause_fields

page_story: db YELLOW_INK,12,"THE JADE SUN",0
            db WHITE_INK,3,"1931. Professor Halloran walked",0
            db WHITE_INK,3,"into the Green Gate jungle, looking",0
            db WHITE_INK,3,"for the Jade Sun of the Quen.",0
            db WHITE_INK,3,"He never walked out.",0
            db CYAN_INK,3,"Kit Calloway has his old map, a",0
            db CYAN_INK,3,"good hat, and no sense of danger.",0
            db LIME_INK,3,"Find the three Sun Stones.",0
            db LIME_INK,3,"Wake the Sun Dial in the temple.",0
            db LIME_INK,3,"See what the professor saw.",0
            db 0
page_how:   db YELLOW_INK,13,"HOW TO PLAY",0
            db WHITE_INK,3,"O P or ",25,26,"   Run",0
            db WHITE_INK,3,"SPACE       Jump (hold: higher)",0
            db WHITE_INK,3,"Q A or ",27,28,"   Climb, read, work levers",0
            db WHITE_INK,3,"RETURN      Pause, the map",0
            db CYAN_INK,3,"Jump at a rope to catch hold of it.",0
            db CYAN_INK,3,"Pump left and right, then let go",0
            db CYAN_INK,3,"with a jump: you keep your speed.",0
            db LIME_INK,3,"Camp fires save your expedition.",0
            db LIME_INK,3,"A joystick works too.",0
            db 0

; ---------------------------------------------------------------------
; region_card: A = a region: its name, for a moment
region_card:
            ld (card_n),a
            call page_begin
            ld a,(card_n)
            add a,a
            ld e,a
            ld d,0
            ld hl,region_names
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld b,0                  ; centre it
            push hl
.n:         ld a,(hl)
            inc hl
            or a
            jr z,.c
            inc b
            jr .n
.c:         pop hl
            ld a,40
            sub b
            srl a
            ld e,a
            ld d,0
            push hl
            ld hl,$F000+14*40
            add hl,de
            ex de,hl
            pop hl
            ld a,YELLOW_INK
            ld (pen),a
            call str
            ld a,LIME_INK
            ld (pen),a
            ld hl,s_orn
            ld de,$F000+12*40+13
            call str
            ld hl,s_orn
            ld de,$F000+16*40+13
            call str
            call display_on
            ld b,70
.w:         push bc
            call idle_field
            pop bc
            djnz .w
            ret
s_orn:      db 13,2,2,2,2,2,7,2,2,2,2,2,13,0

; ---------------------------------------------------------------------
; a page the sprites can stand on: plain cells everywhere
stage:      ld hl,RCODE
            ld de,RCODE+1
            ld bc,1119
            ld (hl),$A0
            ldir
            ld hl,RATTR
            ld de,RATTR+1
            ld bc,1119
            ld (hl),BK_FONT
            ldir
            ld hl,RCOL
            ld de,RCOL+1
            ld bc,1119
            ld (hl),WHITE_INK
            ldir
            ld hl,RMODE
            ld de,RMODE+1
            ld bc,1119
            ld (hl),0
            ldir
            call slots_clear
            xor a
            ld (rm_anim),a
            ld (hud_dirty),a
            ret

; show_cast: who's who, alive
show_cast:  call page_begin
            call stage
            ld hl,cast_txt
.t:         ld a,(hl)
            or a
            jr z,.shown
            ld (pen),a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            call str
            jr .t
.shown:     ld hl,scene_cast
            ld (scene),hl
            call render
            call flush
            call display_on
            call wait_up
            ld hl,600
            ld (idle_ct),hl
.l:         call aud_tick
            ld hl,frame_ct
            inc (hl)
            call render
            call flush
            xor a
            ld (fields),a
            call read_real
            ld a,(in_new)
            and IN_FIRE|IN_PAUSE
            jr nz,.x
            ld hl,(idle_ct)
            dec hl
            ld (idle_ct),hl
            ld a,h
            or l
            jr nz,.l
.x:         ret
scene_cast: ld hl,cast_tab
            ld b,CASTN
.l:         push bc
            ld a,(frame_ct)
            and (hl)                ; which of its two pictures
            inc hl
            ld a,(hl)
            jr z,.a
            inc hl
            ld a,(hl)
            dec hl
.a:         inc hl
            inc hl
            ld e,(hl)
            inc hl
            ld c,(hl)
            inc hl
            push hl
            ld l,e
            ld h,0
            ld e,c
            ld d,h
            call add_img
            pop hl
            pop bc
            djnz .l
            ret

; ---------------------------------------------------------------------
; pause_menu: the game stops under a line of choices
pause_menu: ld hl,s_pause
            call hud_msg
            call flush
            call wait_up
.l:         call flush
            xor a
            ld (fields),a
            ld a,K_W
            call key
            jr nz,.map
            ld a,K_X
            call key
            jp nz,front_main
            ld a,K_M
            call key
            jr nz,.snd
            call read_real
            ld a,(in_new)
            and IN_FIRE|IN_PAUSE
            jr z,.l
.back:      xor a
            ld (hud_timer),a
            ld (fields),a
            ld (in_new),a
            jp hud_draw
.map:       call show_map
            jr .back
.snd:       ld a,(aud_mode)
            inc a
            cp 3
            jr c,.s1
            xor a
.s1:        ld (aud_mode),a
            call set_sound
            add a,a
            ld a,(aud_mode)
            add a,a
            ld e,a
            ld d,0
            ld hl,snd_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call hud_msg
            call save_settings
.up:        call flush
            ld a,K_M
            call key
            jr nz,.up
            jr .l
s_pause:    db "PAUSED   W MAP   M SOUND   X QUIT",0

; ---------------------------------------------------------------------
; show_journal: A = a page of the professor's journal
show_journal:
            push af
            call page_begin
            ld a,YELLOW_INK
            ld (pen),a
            ld hl,s_journal
            ld de,$F000+3*40+9
            call str
            ld de,$F000+6*40+5      ; the page
            ld bc,18*256+30
            ld a,SALMON_INK
            ld (pen),a
            call box
            pop af
            dec a
            add a,a
            ld e,a
            ld d,0
            ld hl,journal_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,WHITE_INK
            ld (pen),a
            ld de,$F000+9*40+8
.l:         ld a,(hl)
            or a
            jr z,.e
            push de
            call str
            pop de
            push hl
            ld hl,80
            add hl,de
            ex de,hl
            pop hl
            jr .l
.e:         ld a,LIME_INK
            ld (pen),a
            ld hl,s_go
            ld de,$F000+26*40+12
            call str
            call display_on
            call wait_fire
            ld a,60                 ; a second of grace: the spider has had time to come down
            ld (p_invuln),a
            jp redraw_room
s_journal:  db "HALLORAN'S JOURNAL    ",0
s_go:       db "SPACE TO CARRY ON",0

; ---------------------------------------------------------------------
; show_map: every room seen so far, by region; Kit's flashes
show_map:   call display_off
            ld de,$F000
            ld bc,ROWS*40
            call blank_cells
            ld a,YELLOW_INK
            ld (pen),a
            ld hl,s_map
            ld de,$F000+2*40+11
            call str
            ld c,1
.r:         push bc
            ld a,c
            call visit_test
            jr z,.n
            pop bc
            push bc
            ld a,c
            call map_room
.n:         pop bc
            inc c
            ld a,c
            cp 64
            jr nz,.r
            ld a,LIME_INK
            ld (pen),a
            ld hl,s_mkey
            ld de,$F000+25*40+3
            call str
            ld a,(stones)
            add a,'0'
            ld de,$F000+25*40+15
            call putc
            ld a,(treasures)
            call two_dig
            ld a,l
            push hl
            ld de,$F000+25*40+32
            call putc
            pop hl
            ld a,h
            inc de
            call putc
            ld hl,s_go
            ld de,$F000+27*40+12
            call str
            call display_on
            call wait_up
            xor a
            ld (map_fl),a
.w:         call idle_field
            ld hl,map_fl            ; Kit's room flashes
            inc (hl)
            ld a,(hl)
            and 15
            jr nz,.nf
            call wait_vb
            ld a,(map_fl)
            and 16
            ld a,WHITE_INK
            jr nz,.c
            ld a,(cur_room)
            call map_ink
.c:         ld (pen),a
            ld a,(cur_room)
            call map_at
            jr c,.nf
            call map_face
.nf:        call read_real
            ld a,(in_new)
            and IN_FIRE|IN_PAUSE
            jr z,.w
            jp redraw_room
s_map:      db "THE EXPEDITION MAP",0
s_mkey:     db "SUN STONES:       TREASURES:",0

; map_at: A = room -> DE = the screen address of its 3 x 5 box (C set: not on the map)
map_at:     ld l,a
            ld h,0
            add hl,hl
            ld de,room_mappos
            add hl,de
            ld a,(hl)
            cp 13
            ccf
            ret c
            ld c,a
            inc hl
            ld a,(hl)
            cp 4
            ccf
            ret c
            add a,a                 ; row * 200
            add a,a
            add a,(hl)
            add a,a
            add a,a
            add a,a
            ld l,a
            ld h,0
            jr nc,.k
            inc h
.k:         ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            ld a,c
            add a,a
            add a,c
            ld e,a
            ld d,0
            add hl,de
            ld de,$F000+4*40
            add hl,de
            ex de,hl
            or a
            ret
map_ink:    ld l,a
            ld h,0
            ld de,room_region
            add hl,de
            ld a,(hl)
            and 3
            ld e,a
            ld d,0
            ld hl,region_ink
            add hl,de
            ld a,(hl)
            ret
region_ink: db LIME_INK,CYAN_INK,YELLOW_INK,SALMON_INK
map_room:   push af
            call map_ink
            ld (pen),a
            pop af
            ld (map_r),a
            call map_at
            ret c
            ld hl,map_gl
            ld b,5
.r:         push bc
            push de
            ld b,3
.c:         ld a,(hl)
            inc hl
            push bc
            push hl
            call putc
            pop hl
            pop bc
            inc de
            djnz .c
            pop de
            ex de,hl
            ld bc,40
            add hl,bc
            ex de,hl
            pop bc
            djnz .r
            ret
map_gl:     db 16,17,18, 19,32,20, 19,32,20, 19,32,20, 21,22,23
map_face:   ld hl,81                ; Kit in the middle
            add hl,de
            ex de,hl
            ld a,13
            jp putc

; ---------------------------------------------------------------------
; game_ending: the valley at sunrise, the tally, the credits
game_ending:
            xor a
            ld (ending),a
            ld hl,s_null
            call hud_msg
            call render
            call flush
            ld hl,sfx_pickup
            ld a,3
            call sfx
            call display_off
            ld a,YELLOW_INK
            ld (pen),a
            ld de,$F000+5*40+5
            ld bc,13*256+30
            call box
            ld hl,page_end
            ld de,$F000+7*40
            call lines
            ld a,WHITE_INK
            ld (pen),a
            ld a,(treasures)
            ld de,$F000+11*40+24
            call put2
            ld a,(deaths)
            ld de,$F000+13*40+24
            call put2
            call display_on
            ld b,100
.w:         push bc
            call idle_field
            pop bc
            djnz .w
            call wait_fire
            ld hl,page_made
            call text_page
            call show_cast
            call clear_game
            xor a
            call save_game          ; the save no longer holds a game
            jp front_main
put2:       push de
            call two_dig
            pop de
            push hl
            ld a,l
            call putc
            pop hl
            inc de
            ld a,h
            jp putc
s_null:     db " ",0
page_end:   db LIME_INK,8,"THE JADE SUN RISES AGAIN",0
            db LIME_INK,9,"OVER THE HIDDEN VALLEY",0
            db CYAN_INK,11,"TREASURES:",0
            db CYAN_INK,11,"FALLS:",0
            db YELLOW_INK,16,"THE END",0
            db 0
page_made:  db YELLOW_INK,16,"JADEFALL",0
            db WHITE_INK,9,"The Expedition of Kit",0
            db CYAN_INK,4,"Design, code, art and music:",0
            db LIME_INK,4,"VIBED BY BPM  2026",0
            db CYAN_INK,4,"First made for the VZ300.",0
            db CYAN_INK,4,"Made again for the Microbee",0
            db CYAN_INK,4,"Premium Plus: 1 MB, 32K of PCG,",0
            db CYAN_INK,4,"and every colour it has.",0
            db WHITE_INK,4,"Thank you for playing.",0
            db 0
