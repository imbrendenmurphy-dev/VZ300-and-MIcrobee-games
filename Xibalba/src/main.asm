; =====================================================================
;  XIBALBA - Lost Gold of the Underworld
;  An original jungle and cavern treasure hunt for the Dick Smith
;  VZ200 / VZ300 with the BennVenn SD loader + 128K.  Mode 1, 128x64.
;  ViBED by BPM 2026.   Assemble: py tools/build.py
; =====================================================================
            include "defs.asm"

            org $8000
start:
            di
            ld sp,STACKTOP
            ; RAM at $F000-$FFFF?  (the picture buffers live there)
            ld hl,$FF00             ; (put back: the DOS works up here)
            ld b,(hl)
            ld (hl),$A5
            ld a,(hl)
            cp $A5
            jp nz,no_ram
            ld (hl),$5A
            ld a,(hl)
            cp $5A
            jp nz,no_ram
            ld (hl),b
            ld sp,$F800             ; the DOS may scribble below its stack
            call load_bank
            call hs_load
            ld sp,STACKTOP
            call dos_keep
            ld hl,vars_start
            ld de,vars_start+1
            ld bc,vars_end-vars_start-1
            ld (hl),0
            ldir
            ld a,L_MODE|1           ; speaker bits opposite (push-pull)
            ld (latch_sh),a
            ld (LATCH),a
            ld a,1
            ld (snd_cnt),a
            ld (sound_on),a
            ld a,r
            ld l,a
            ld h,$5A
            ld (rng),hl
            call clear_dirty
            call joy_detect
            call make_xmask
            ; blank the screen
            ld hl,BG
            ld de,BG+1
            ld bc,2047
            ld (hl),C_BLUE
            ldir
            call bg_to_fb
            call frame_end
            call frame_end
            jp title

no_ram:     ; text mode message
            xor a
            ld ($6800),a
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,511
            ld (hl),$20
            ldir
            ld hl,.msg
            ld de,VRAM+32*7+5
.m:         ld a,(hl)
            or a
            jr z,.h
            and $3F
            ld (de),a
            inc hl
            inc de
            jr .m
.h:         jr .h
.msg:       db "XIBALBA NEEDS 128K RAM",0

; load_bank: XIBDATA.DAT from the SD card into DOS RAM bank 1, one sector
; at a time through $F800, then leave that bank mapped in for good.
load_bank:
            ld hl,$5FFF             ; DOS RAM or ROM mapped in now? (the DOS
            ld b,(hl)               ;  calls need it as the loader left it)
            ld a,b
            cpl
            ld (hl),a
            ld a,(hl)
            xor b
            ld (hl),b
            and 1
            ld (.map+1),a
            ld (dos_map),a
            ld hl,$F800
            ld ($FB80),hl
            ld hl,bank_name
            ld a,1
            call $5F00              ; open
            di
            ld a,($FB03)
            cp 1
            jp nz,no_data
            ld a,($FB05)
            cp 1
            jp z,no_data
            ld de,BANK
            ld b,BANK_SECT
.sec:       push bc
            push de
            ld hl,$F800
            ld ($FB80),hl
            ld a,1
.rd:        call $5F03              ; the first sector, then $5F09 for the next
            di
            ld hl,$5F09
            ld (.rd+1),hl
            pop de
            ld a,MAP_GAME
            out ($37),a
            ld hl,$F800
            ld bc,512
            ldir
.map:       ld a,1
            out ($37),a
            pop bc
            djnz .sec
            ld a,MAP_GAME
            out ($37),a
            ld hl,(BANK)
            ld de,BUILD_STAMP
            or a
            sbc hl,de
            ret z
            ; fall through: the wrong version
no_data:    xor a
            ld ($6800),a
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,511
            ld (hl),$20
            ldir
            ld hl,.msg
            ld de,VRAM+32*6+2
            call .p
            ld hl,.msg2
            ld de,VRAM+32*8+3
            call .p
.h:         jr .h
.p:         ld a,(hl)
            or a
            ret z
            and $3F
            ld (de),a
            inc hl
            inc de
            jr .p
.msg:       db "XIBALBA NEEDS XIBDATA.DAT FROM",0
.msg2:      db "THIS RELEASE ON THE SD CARD",0
bank_name:  db '"XIBDATA"',0

            include "card.asm"

; ---------------------------------------------------------------------
new_game:
            xor a
            ld (score),a
            ld (score+1),a
            ld (score+2),a
            ld (treas_n),a
            ld (game_over),a
            ld (won),a
            ld (paused),a
            ld (quitflag),a
            ld (time_up),a
            ld (time_f),a
            ld (time_s),a
            ld (h_inv),a
            ld (v_cool),a
            ld h,a                  ; the creatures keep time by this: a demo
            ld l,a                  ;  plays the same every time
            ld (frames),hl
            ld hl,treas_got
            ld b,32
.t:         ld (hl),0
            inc hl
            djnz .t
            ld (cave_seen),a
            ld hl,fruit_got
            ld b,64
.fg:        ld (hl),a
            inc hl
            djnz .fg
            ; easy or hard?  (the demo is always easy)
            ld a,(demo)
            or a
            jr nz,.ez
            ld a,(mode)
.ezq:       ld (hard),a
            or a
            ld a,3
            ld b,25
            jr z,.md
            ld a,1
            ld b,20
            jr .md
.ez:        xor a
            jr .ezq
.md:        ld (hearts_max),a
            ld (hearts),a
            ld a,b
            ld (time_m),a
            xor a
            ld hl,visited
            ld b,0                  ; 256
.v:         ld (hl),0
            inc hl
            djnz .v
            ld a,1
            ld (visited),a
            ld a,3
            ld (lives),a
            ld a,$02
            ld (next_life),a
            call stop_tune
            ; the start: the first jungle clearing
            xor a
            ld (room_no),a
            call load_room
            call draw_hud
            call bg_to_fb
            ld a,8
            ld (h_x),a
            ld a,JUNGLE_FEET
            ld (h_y),a
            xor a
            ld (h_st),a
            ld (h_dir),a
            ld (h_anim),a
            ld (h_moved),a
            ld a,50
            ld (h_inv),a
            ret

; go_room: A = room number.  Loads it (the hero keeps his place).
go_room:
            ld (room_no),a
            push hl
            ld hl,visited
            add a,l
            ld l,a
            jr nc,.v
            inc h
.v:         ld (hl),1
            pop hl
            push bc
            push de
            push hl
            call load_room
            pop hl
            pop de
            pop bc
            ret

; tunnel_cue: a jingle the first time Rio stands in the tunnel
tunnel_cue:
            ld a,(cave_seen)
            or a
            ret nz
            ld a,(h_st)
            cp H_STAND
            ret nz
            ld a,(h_y)
            cp TUNNEL_FEET
            ret nz
            ld a,1
            ld (cave_seen),a
            ld hl,mus_cave
            xor a
            jp play_tune

; ---------------------------------------------------------------------
play:
            call new_game
            ld a,(demo)
            or a
            jr z,.loop
            ld hl,dm_no             ; a different one each time
            ld a,(hl)
            inc (hl)
            cp N_DEMOS-1
            jr c,.dn
            ld (hl),0
.dn:        add a,a
            ld e,a
            ld d,0
            ld hl,demo_tabs
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (dm_ptr),hl
            xor a
            ld (dm_cnt),a
            ld (dm_prev),a
            ld hl,s_demo
            call hud_message
.loop:      call restore_all
            call read_input
            ld a,(demo)
            or a
            call nz,demo_input
            ; pause
            ld a,(in_new)
            and IN_PAUSE
            call nz,do_pause
            ld a,(quitflag)
            or a
            jp nz,title
            ; debug warp (set by the test scripts)
            ld a,(warp)
            or a
            jr z,.nw
            xor a
            ld (warp),a
            ld a,(warp_to)
            call go_room
.nw:        call update_vine
            call update_hero
            call tunnel_cue
            call update_objects
            ld a,(demo)             ; the demo's clock doesn't run
            or a
            call z,tick_time
            ld a,(hud_dirty)
            or a
            jr z,.nh
            xor a
            ld (hud_dirty),a
            call hud_score
            call hud_lives
            call hud_treas
.nh:        call draw_vine
            call draw_objects
            call draw_hero
            call frame_end
            ; all of it found?
            ld a,(treas_n)
            cp N_TREASURE
            jp nc,victory
            ld a,(game_over)
            or a
            jr z,.loop
            jp game_over_screen

; demo_input: the attract mode plays back demo_tab (input bits, frames).
; Anything pressed, the end of the table or a lost life ends it.
demo_input:
            ld a,(in_now)
            or a
            jr nz,.quit
            call any_key
            jr nz,.quit
            ld a,(lives)
            cp 3
            jr c,.quit
            ld a,(frames)           ; keep DEMO in the clock's place
            and 31
            jr nz,.nd
            ld hl,s_demo
            call hud_message
.nd:        ld a,(dm_cnt)
            or a
            jr nz,.same
            ld hl,(dm_ptr)
            ld a,(hl)
            cp $FF
            jr z,.quit
            cp $FE
            jr nz,.step
            inc hl                  ; cut to another screen, from its left side
            ld a,(hl)
            inc hl
            ld (dm_ptr),hl
            call go_room
            ld a,8
            ld (h_x),a
            xor a
            ld (h_st),a
            ld (h_dir),a
            ld (h_anim),a
            ld (h_inv),a
            ld h,a                  ; (each part plays the same on its own)
            ld l,a
            ld (frames),hl
            jr .nd
.step:      ld (dm_bits),a
            inc hl
            ld a,(hl)
            inc hl
            ld (dm_ptr),hl
.same:      dec a
            ld (dm_cnt),a
            ld a,(dm_bits)
            ld e,a
            ld a,(dm_prev)
            cpl
            and e
            ld (in_new),a
            ld a,e
            ld (in_now),a
            ld (dm_prev),a
            ret
.quit:      ld a,1
            ld (quitflag),a
            xor a
            ld (in_new),a
            ld (in_now),a
            ret
s_demo:     db "DEMO ",0
dm_ptr:     dw 0
dm_no:      db 0
dm_cnt:     db 0
dm_bits:    db 0
dm_prev:    db 0

; do_pause: RETURN again (or fire) carries on, CTRL quits to the title
do_pause:
            ld hl,s_paused
            call hud_message
            call draw_map
.w:         call frame_end
            call read_input
            ld a,($68FD)            ; CTRL quits (X is a direction key)
            bit 2,a
            jr nz,.nx
            ld a,1
            ld (quitflag),a
            ret
.nx:        call map_blink
            ld a,(in_new)
            and IN_PAUSE|IN_FIRE
            jr z,.w
            xor a
            ld (in_new),a
            ; take the map away
            call draw_room
            call draw_hud
            call bg_to_fb
            jp hud_time
s_paused:   db "PAUSE",0
s_mapkeys:  db "RETURN PLAYS ON  CTRL QUITS",0

; ---------------------------------------------------------------------
; the expedition map (while paused): the trail as 8 strips of 32 screens,
; one byte (4 pixels) x 4 rows each, 5 rows apart.  Screens you've been to
; are green, with treasure still lying there in red; the yellow line is the
; path; under it are the ladders (yellow) and brick walls (red) you've seen.
MAP_Y       equ 7
MAP_H       equ 54
MAP_TOP     equ 10
draw_map:
            ld a,C_RED
            ld c,MAP_Y
            ld b,MAP_H
            call fill_rows
            ld a,C_BLUE
            ld c,MAP_Y+1
            ld b,MAP_H-2
            call fill_rows
            ld c,0
.r:         push bc
            ld hl,visited
            ld b,0
            add hl,bc
            ld a,(hl)
            or a
            ld de,$AAAA             ; not been there: just the path
            jr z,.v
            call tunnel_mark
            ld e,a
            ld d,$02                ; green, a blue gap on the right
            push de
            call room_has_treasure
            pop de
            jr nc,.v
            ld d,$3E                ; a red mark in the middle
.v:         call map_cell
            pop bc
            inc c
            jr nz,.r
            ld a,C_YELLOW           ; the keys, under the map
            ld (txt_fg),a
            ld a,C_BLUE
            ld (txt_bg),a
            ld hl,s_mapkeys
            call centre_text
            ld c,MAP_Y+46
            call draw_text
            ld b,0
            ld c,MAP_Y
            ld d,32
            ld e,MAP_H
            jp refresh

; tunnel_mark: C = room -> A = the map byte for its tunnel (keeps C)
tunnel_mark:
            ld b,0
            ld hl,room_tab
            add hl,bc
            add hl,bc
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            inc hl
            inc hl
            ld a,(hl)
            ld d,a
            and 31
            ld e,a                  ; ladder column
            inc hl
            ld a,d
            and $60
            jr z,.nw
            ld a,e
            or a
            ld a,$BE                ; a wall and no ladder
            ret z
            ld a,(hl)
            cp e
            ld a,$B6                ; wall, ladder
            ret c
            ld a,$9E                ; ladder, wall
            ret
.nw:        ld a,e
            or a
            ld a,$AA
            ret z
            ld a,$96                ; just a ladder
            ret

; map_cell: C = room, D = the top 2 rows, E = the bottom one
map_cell:
            push de
            call map_cell_addr
            pop de
            ld a,d
            ld bc,32
            ld (hl),a
            add hl,bc
            ld (hl),a
            add hl,bc
            ld (hl),$55
            add hl,bc
            ld (hl),e
            ret

; map_cell_addr: C = room -> HL = BG address of its top byte, B C = column row
map_cell_addr:
            ld a,c
            and 31
            ld b,a                  ; column
            ld a,c
            rlca
            rlca
            rlca
            and 7                   ; strip
            ld c,a
            add a,a
            add a,a
            add a,c                 ; *5
            add a,MAP_TOP
            ld c,a
            jp bg_addr

; room_has_treasure: C = room -> carry if an uncollected treasure is there
room_has_treasure:
            ld hl,treas_room
            ld de,treas_got
            ld b,N_TREASURE
.l:         ld a,(hl)
            cp c
            jr nz,.n
            ld a,(de)
            or a
            jr nz,.n
            scf
            ret
.n:         inc hl
            inc de
            djnz .l
            or a
            ret

; the screen you're in blinks
map_blink:
            ld a,(frames)
            and 15
            ret nz
            ld a,(room_no)
            ld c,a
            call tunnel_mark
            ld e,a
            ld d,$02
            ld a,(frames)
            and 16
            jr nz,.c
            ld d,$FE
.c:         call map_cell
            ld a,(room_no)
            ld c,a
            call map_cell_addr
            ld d,1
            ld e,4
            jp refresh

; hud_message: HL = text, in the time's place
hud_message:
            ld a,C_RED
            ld (txt_fg),a
            xor a
            ld (txt_bg),a
            ld b,HUD_TIME
            ld c,0
            jp draw_text

; ---------------------------------------------------------------------
            include "video.asm"
            include "sound.asm"
            include "input.asm"
            include "hud.asm"
            include "room.asm"
            include "scenes.asm"
            include "hero.asm"
            include "objects.asm"
            include "front.asm"
            include "scores.asm"
            include "../build/gen/sprites.asm"
            include "../build/gen/tables.asm"
            include "../build/gen/scenes.asm"
code_end:
            assert code_end <= XMASK

; ---------------------------------------------------------------------
; XIBDATA.DAT: the read-only data, loaded into DOS RAM bank 1 at start-up
; and left mapped in at $4000-$67FF for the whole game.
            include "../build/gen/stamp.asm"
            org BANK
bank_start: dw BUILD_STAMP
            include "../build/gen/bgart.asm"
            include "../build/gen/world.asm"
            include "../build/gen/shapes.asm"
            include "../build/gen/title.asm"
            include "../build/gen/ending.asm"
            include "../build/gen/demo.asm"
bank_end:
            assert bank_end <= $6800
BANK_SECT   equ (bank_end-BANK+511)/512
