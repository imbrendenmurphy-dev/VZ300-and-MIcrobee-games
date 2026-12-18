; =====================================================================
;  Z-AXIS
;  An original slanted-deck dreadnought shooter for the Dick Smith VZ300
;  with the BennVenn SD loader + 128K.  Mode 1, 128x64, 25 frames a second.
;  ViBED by BPM 2026.   Assemble: py tools/build.py
; =====================================================================
            include "defs.asm"

            org $8000
start:
            di
            ld sp,STACKTOP
            ; the DOS RAM as the loader left it (bit 0 of port $37)
            ld hl,$5FFF
            ld b,(hl)
            ld a,b
            cpl
            ld (hl),a
            ld a,(hl)
            xor b
            ld (hl),b
            and 1
            ld c,a
            ; the 128K?  The same address must hold two things in the two upper banks
            ld a,c
            out ($37),a
            ld hl,$E000
            ld (hl),$5A
            ld a,c
            or BANK1
            out ($37),a
            ld (hl),$A5
            ld a,c
            out ($37),a
            ld a,(hl)
            cp $5A
            jp nz,no_ram
            ld a,c
            or BANK1
            out ($37),a
            ld a,(hl)
            cp $A5
            jp nz,no_ram
            ld a,c
            out ($37),a
            ; clear the variables (keeping C: the ldir uses BC)
            push bc
            ld hl,vars_start
            ld de,vars_start+1
            ld bc,vars_end-vars_start-1
            ld (hl),0
            ldir
            pop bc
            ld a,c
            ld (dos_map),a
            ld a,MAP_GAME           ; DOS RAM bank 1 (the zone) at $4000
            ld (map0),a
            or BANK1
            ld (map1),a
            ld a,$FF
            ld (zone_in),a
            ld hl,SAVEBUF
            ld (save_ptr),hl
            ; IM 2: every vector to $7D7D
            ld hl,IMTAB
            ld b,0
.im:        ld (hl),ISRJP & 255
            inc hl
            djnz .im
            ld (hl),ISRJP & 255
            ld a,$C3
            ld (ISRJP),a
            ld hl,isr
            ld (ISRJP+1),hl
            ld a,IMTAB>>8
            ld i,a
            im 2
            ld a,L_MODE|1           ; speaker bits opposite (push-pull)
            ld (latch_sh),a
            ld (LATCH),a
            ld a,1
            ld (sound_on),a
            ld a,r
            ld l,a
            ld h,$5A
            ld (rng),hl
            call joy_detect
            call hs_init
            ld hl,HUDBUF
            ld de,HUDBUF+1
            ld bc,255
            ld (hl),C_BLUE
            ldir
            xor a
            call load_zone          ; zone 1 now: no card file, no game
            jp title

no_ram:     ; text mode message
            xor a
            ld (LATCH),a
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,511
            ld (hl),$20
            ldir
            ld hl,.msg
            ld de,VRAM+32*7+1
.m:         ld a,(hl)
            or a
            jr z,.h
            and $3F
            ld (de),a
            inc hl
            inc de
            jr .m
.h:         jr .h
.msg:       db "Z-AXIS NEEDS BENNVENN 128K",0

; the field sync interrupt: count it.  Interrupts stay off until the sync
; is over (the line is held for 56 lines): wait_tick turns them back on.
isr:        push af
            ld a,(fields)
            inc a
            ld (fields),a
            ld a,(hud_ready)
            or a
            jr z,.x
            ; the HUD goes up in the sync of the middle field, when the
            ; game isn't copying the playfield
            push hl
            ld a,(fields)
            ld hl,last_f
            sub (hl)
            dec a
            jr nz,.x2
            push bc
            push de
            ld hl,HUDBUF
            ld de,VRAM
            ld bc,256
            ldir
            xor a
            ld (hud_ready),a
            pop de
            pop bc
.x2:        pop hl
.x:         pop af
            reti

; wait_tick: until two fields have passed since the last tick, making the
; current tone on the speaker meanwhile
wait_tick:
            ld a,(snd_per)
            ld d,a
            ld a,(latch_sh)
            ld e,a
            ld a,(last_f)
            add a,2
            ld c,a
            ld hl,fields
            ld a,(hl)
            sub c
            jp m,.ok
            ; already late: start on the next field sync, not in the picture
            ld a,(hl)
            inc a
            ld c,a
.ok:        ld b,1
.lp:        ld a,(LATCH)
            rla
            jr nc,.nf
            ei
.nf:        ld a,(hl)
            sub c
            jp p,.go
            djnz .lp
            ld a,d
            or a
            jr z,.lp
            ld a,e
            xor SPK
            ld e,a
            ld (LATCH),a
            ld b,d
            ld a,(snd_noise)
            or a
            jr z,.lp
            ld a,r
            and d
            or 3
            ld b,a
            jr .lp
.go:        ld a,(hl)
            ld (last_f),a
            ld a,e
            ld (latch_sh),a
            ld hl,(frames)
            inc hl
            ld (frames),hl
            ret

; set_css: the colour set for this time round
set_css:
            ld a,(latch_sh)
            and $FF-L_CSS
            ld b,a
            ld a,(loop_n)
            and 1
            jr z,.s
            ld a,L_CSS
.s:         or b
            ld (latch_sh),a
            ld (LATCH),a
            ret

; ---------------------------------------------------------------------
;  a game
; ---------------------------------------------------------------------
new_game:
            xor a
            ld (score),a
            ld (score+1),a
            ld (score+2),a
            ld (level),a
            ld (loop_n),a
            ld (game_over),a
            ld a,1
            ld (next_life),a
            ld a,5                  ; five ships: a gentle start
            ld (lives),a
            ld hl,(start_at)
            ld (checkpoint),hl
            call start_level.cp
            ; fall into the game loop

game_loop:
            call sound_tick
            call wait_tick
            call render
            call hud_draw
            call restore
            ld a,(demo)
            or a
            jr nz,.dm
            call read_input
            call key_s
            jr nz,.ks
            ld a,(s_held)
            or a
            jr nz,.ks2
            ld a,1
            ld (s_held),a
            ld a,(sound_on)
            xor 1
            ld (sound_on),a
            jr .ks2
.ks:        xor a
            ld (s_held),a
.ks2:       ld a,(in_new)
            and IN_PAUSE
            call nz,pause
            jr .go
.dm:        call demo_input
            ret c                   ; the demo is over
.go:        call game_step
            call build_rowtab
            call draw_all
            ; the ship's death, the end of a level
            ld a,(s_dead)
            or a
            jr z,.alive
            dec a
            ld (s_dead),a
            jr nz,game_loop
            call lose_life
            ld a,(game_over)
            or a
            jr z,game_loop
            ret
.alive:     ld a,(lv_done)
            or a
            jr z,game_loop
            xor a
            ld (lv_done),a
            call next_level
            jr game_loop
s_held:     db 0
lv_done:    db 0
checkpoint: dw 0

pause:
            ld hl,msg_pause
            call show_msg
            ld b,C_YELLOW
            ld c,C_RED
            call set_txt
            ld hl,msg_pause
            ld de,VRAM+32*28+13
            call txt_vram
.w:         call wait_tick
            call read_input
            ld a,(in_new)
            and IN_PAUSE|IN_FIRE
            jr z,.w
            xor a
            ld (msg_t),a
            ret

; game_step: one frame of the game
game_step:
            ld a,(scroll_on)
            or a
            jr z,.ns
            ld hl,(scroll)
            inc hl
            ld (scroll),hl
            call decode_row
.ns:        call zones
            call spawn
            call solid_advance
            call on_deck
            call ship_update
            call cam_update
            call shots_update
            call objs_update
            call shells_update
            call stars_move
            call near_find
            ret

; zones: what happens as the ship gets to places
zones:
            ld hl,(lv_zones)
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,d
            and e
            inc a
            ret z
            push hl
            ld hl,(scroll)
            ld bc,SHIP_AR
            add hl,bc
            or a
            sbc hl,de
            pop hl
            ret c
            inc hl
            ld a,(hl)
            inc hl
            ld (lv_zones),hl
            cp 1
            jr z,.space
            cp 2
            jr z,.warden
            cp 4
            jr z,.heart
            cp 3
            jr z,.cp
            cp 10
            jr nc,.tip
            cp 99
            ret nz
            ld a,1
            ld (lv_done),a
            ret
.tip:       cp 99
            jr nz,.tp
            ld a,1
            ld (lv_done),a
            ret
.tp:        sub 10
            ld b,a
            ld a,(loop_n)
            ld hl,demo
            or (hl)
            ret nz
            ld a,b
            add a,a
            ld e,a
            ld d,0
            ld hl,tips
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call show_msg
            ld a,75
            ld (msg_t),a
            ld hl,sfx_life
            ld a,2
            jp play_sfx
.space:     ld hl,msg_space
            call show_msg
            ld hl,sfx_alarm
            ld a,6
            jp play_sfx
.heart:     ld hl,msg_hboss
            jr .bs
.warden:    ld hl,msg_boss
.bs:        xor a
            ld (scroll_on),a
            inc a
            ld (boss),a
            call show_msg
            ld hl,sfx_alarm
            ld a,6
            jp play_sfx
.cp:        ld (checkpoint),de
            ret

; start_level: everything for level (level) from its start
start_level:
            ld hl,0
.cp:        ld (checkpoint),hl
restart_level:
            call set_css
            call set_ease
            ; blank the screen while the level is laid in
            ld a,C_BLUE
            call cls_vram
            ld a,(level)
            call load_zone
            ld a,(level)
            add a,a
            ld l,a
            ld h,0
            ld de,lv_names
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld (lv_name),hl
            ld hl,ZHDR+2
            ld de,lv_ptr
            ld bc,2
            ldir                    ; rows
            ld de,0
            ld (lv_row),de
            xor a
            ld (dec_rep),a
            ld de,lv_len
            ld bc,2
            ldir
            ld de,lv_solid
            ld bc,2
            ldir
            ld de,lv_objs
            ld bc,2
            ldir
            ld de,lv_zones
            ld bc,2
            ldir
            ld de,lv_decks
            ld bc,2
            ldir
            ; the ring starts as space, as tools/world.py has it
            ld a,(map1)
            out ($37),a
            ld hl,RING0
            ld de,RING0+1
            ld bc,$3FFF
            ld (hl),C_BLUE
            ldir
            ld hl,SAVEBUF
            ld (save_ptr),hl
            ld a,(map0)
            out ($37),a
            ; the rows up to the restart point
            ld hl,(checkpoint)
            ld (scroll),hl
            ld de,64
            add hl,de
            ld (.end+1),hl
.dec:       call decode_row
            ld hl,(lv_row)
.end:       ld de,0
            or a
            sbc hl,de
            jr c,.dec
            ; objects and zones before the restart point are passed
            ld de,(checkpoint)
            ld hl,(lv_objs)
.ob:        ld c,(hl)
            inc hl
            ld b,(hl)
            dec hl
            ld a,b
            and c
            inc a
            jr z,.obd
            push hl
            ld h,b
            ld l,c
            or a
            sbc hl,de
            pop hl
            jr nc,.obd
            ld bc,6
            add hl,bc
            jr .ob
.obd:       ld (lv_objs),hl
            ld hl,(lv_zones)
.zn:        ld c,(hl)
            inc hl
            ld b,(hl)
            dec hl
            ld a,b
            and c
            inc a
            jr z,.znd
            push hl
            ld h,b
            ld l,c
            or a
            sbc hl,de
            pop hl
            jr nc,.znd
            inc hl
            inc hl
            inc hl
            jr .zn
.znd:       ld (lv_zones),hl
            ; clear the things in flight
            ld hl,objs
            ld de,objs+1
            ld bc,MAXOBJ*OBJSZ+MAXSHOT*SHOTSZ+MAXSHELL*SHELLSZ-1
            ld (hl),0
            ldir
            xor a
            ld (boss),a
            ld (s_dead),a
            ld (s_cool),a
            ld (msg_t),a
            ld a,1
            ld (scroll_on),a
            ld (hud_dirty),a
            ld a,DECKW/2
            ld (s_lx),a
            ld a,DECKW/2-44
            ld (cam_x),a
            ld a,8
            ld (s_h),a
            ld a,(ease)             ; longer safe time after a restart while it's gentle
            add a,a
            add a,a
            ld b,a
            add a,a
            add a,a
            add a,b                 ; ease * 20
            add a,50
            ld (s_inv),a
            ld a,FUELMAX
            ld (fuel),a
            ld a,(fuel_rl)
            ld (fuel_t),a
            call stars_init
            call build_rowtab
            ld hl,(lv_name)
            call show_msg
            ld a,90
            ld (msg_t),a
            ret

; set_ease: how gentle this zone is.  The heat is the zone (0-4) plus 5 for
; each time round: heat 0 (Zone 1) is ease 3, Zone 2 ease 2, Zone 3 ease 1,
; and from Zone 4 on the game is at full strength (ease 0), as it was.
set_ease:
            ld a,(loop_n)
            or a
            ld a,0
            jr nz,.e
            ld a,(level)
            cp 3
            ld a,0
            jr nc,.e
            ld a,(level)
            neg
            add a,3
.e:         ld (ease),a
            ld e,a
            ld d,0
            ld hl,.st
            add hl,de
            ld a,(hl)
            ld (steer_m),a
            ld a,e                  ; fuel: 14 frames a unit, 6 more for each step of ease
            add a,a
            add a,e
            add a,a
            add a,14
            ld (fuel_rl),a
            xor a
            ld (fire_gap),a
            ret
.st:        db 1,3,3,7              ; shells home every 2 frames at full strength, every 4 or 8 when gentle

next_level:
            ld de,$1000             ; 1000 for the zone
            call add_score
            ld a,(level)
            inc a
            cp NLEVELS
            jr c,.n
            ld a,(loop_n)
            inc a
            ld (loop_n),a
            ld de,$5000             ; round the dreadnought: 5000 more
            call add_score
            xor a
            ld (level),a
            call start_level
            ld hl,msg_won
            call show_msg
            ld a,120
            ld (msg_t),a
            ret
.n:         ld (level),a
            jp start_level

lose_life:
            ld a,(demo)
            or a
            jr nz,.over
            ld a,(lives)
            dec a
            ld (lives),a
            jr z,.over
            jp restart_level
.over:      ld a,1
            ld (game_over),a
            ret

lv_names:   dw msg_zone1, msg_zone2, msg_zone3, msg_zone4, msg_zone5
lv_name:    dw 0

; ---------------------------------------------------------------------
; load_zone: A = level.  Its file (ZAXISZ1.DAT ...) from the SD card,
; through the DOS, unless it is in already: the header and tables to ZHDR
; (main RAM), the rows to DOS RAM bank 1 at $4000.  The DOS works at
; $F000-$FFFF of upper bank 0, which the game leaves it.
load_zone:
            ld hl,zone_in
            cp (hl)
            ret z
            ld (lz_n),a
            di
            ld (lz_sp+1),sp
            ld sp,$F7F0
            add a,'1'
            ld (zone_name+7),a
            ld a,(dos_map)
            out ($37),a
            ld hl,$F800
            ld ($FB80),hl
            ld hl,zone_name
            ld a,1
            call $5F00              ; open
            di
            im 2
            ld a,($FB03)
            cp 1
            jp nz,no_data
            ld a,($FB05)
            cp 1
            jp z,no_data
            ld hl,$5F03             ; the first sector, then $5F09 for the next
            ld (lz_rd+1),hl
            ld de,ZHDR
            ld a,1                  ; (the header says how many)
            ld (lz_left),a
            xor a
            ld (lz_part),a
lz_sec:     push de
            ld hl,$F800
            ld ($FB80),hl
            ld a,1
lz_rd:      call $5F03
            di
            im 2
            ld hl,$5F09
            ld (lz_rd+1),hl
            pop de
            ld a,(lz_part)
            or a
            jr nz,.cp
            ld a,d
            cp ZHDR>>8
            jr nz,.cp
            ld a,e
            or a
            jr nz,.cp
            ld a,($F800+14)         ; the first sector: the counts
            ld (lz_left),a
            ld a,($F800+16)
            ld (lz_rows),a
            ld a,($F800+20)
            ld (lz_sprs),a
.cp:        ld a,(lz_part)
            cp 2
            jr nz,.cp2
            ld a,MAP_GAME           ; the rows: DOS RAM bank 1
            out ($37),a
.cp2:       ld hl,$F800
            ld bc,512
            ldir
            ld a,(dos_map)
            out ($37),a
            ld hl,lz_left
            dec (hl)
            jr nz,lz_sec
            ; the next part: the sprites to ZSPR, then the rows to ZBASE
.next:      ld hl,lz_part
            inc (hl)
            ld a,(hl)
            cp 3
            jr z,lz_done
            cp 1
            ld a,(lz_sprs)
            ld de,ZSPR
            jr z,.n1
            ld a,(lz_rows)
            ld de,ZBASE
.n1:        or a
            jr z,.next
            ld (lz_left),a
            jr lz_sec
lz_done:
            ld a,(map0)
            out ($37),a
            ld hl,(ZHDR)
            ld de,ZONE_STAMP
            or a
            sbc hl,de
            jp nz,no_data
            ld a,(lz_n)
            ld (zone_in),a
lz_sp:      ld sp,0
            ei
            ret
lz_n:       db 0
lz_left:    db 0
lz_rows:    db 0
lz_sprs:    db 0
lz_part:    db 0
zone_name:  db '"ZAXISZ1"',0

no_data:    xor a
            ld (LATCH),a
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,511
            ld (hl),$20
            ldir
            ld hl,.msg
            ld de,VRAM+32*6+1
            call .p
            ld hl,.msg2
            ld de,VRAM+32*8+1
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
.msg:       db "Z-AXIS NEEDS ZAXISZ1.DAT TO",0
.msg2:      db "ZAXISZ5.DAT ON THE SD CARD",0

msg_zone1:  db "ZONE 1  THE RAMPART",0
msg_zone2:  db "ZONE 2  THE CITADEL",0
msg_zone3:  db "ZONE 3  THE DRIVE",0
msg_zone4:  db "ZONE 4  THE GANTRY",0
msg_zone5:  db "ZONE 5  THE REACTOR",0
msg_hboss:  db "THE HEART!",0
msg_heart:  db "THE HEART IS OUT",0
msg_won:    db "DREADNOUGHT DOWN!",0
msg_space:  db "OPEN SPACE - FIGHTERS",0
msg_boss:   db "THE WARDEN!",0
msg_warden: db "WARDEN DOWN",0
msg_pause:  db "PAUSED",0
; the flight school at the start of Zone 1 (zone events 10 on)
tips:       dw tip0, tip1, tip2, tip3, tip4
tip0:       db "DIVE AND SHOOT FUEL CELLS",0
tip1:       db "WALL AHEAD: CLIMB OVER IT",0
tip2:       db "USE SHADOW AND ALTIMETER",0
tip3:       db "DIVE THROUGH THE GAP",0
tip4:       db "GUN AHEAD: SHOOT AND DODGE",0

            include "draw.asm"
            include "video.asm"
            include "../build/gen/gfx.asm"
            include "../build/gen/render.asm"
code_end:
            assert code_end <= ZSPR

            org $B800
            ; from here up only with upper bank 0 in: never while drawing
            include "game.asm"
            include "front.asm"
            include "input.asm"
            include "sound.asm"
            include "sfx.asm"
            include "../build/gen/title.asm"
            include "../build/gen/gfxhi.asm"
            include "../build/gen/world.asm"
data_end:
            assert data_end <= ZHDR
