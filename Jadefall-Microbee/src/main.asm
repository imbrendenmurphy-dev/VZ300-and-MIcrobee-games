; =====================================================================
;  JADEFALL - The Expedition of Kit
;  Microbee Premium Plus (1 MB, 32K PCG), a CP/M program.  VIBED BY BPM 2026
;
;  0100-7FFF  block 2: the game (this file)        8000-CDFF  block 0: engine.asm and tables
;  Blocks 8-11 the packed rooms, 12 the packed sprites, 13 on the shifted sprites.
; =====================================================================
            org $100
            jp start
            include "defs.asm"
; ---- low RAM, page aligned
COLL        equ $7C00               ; collision cells, 32 x 14
ROBJ        equ $7DC0               ; the room's objects as they come
OBJS        equ $7E00               ; and alive
LOWTOP      equ $7C00
SV_LEN      equ 84
TITLE_ID    equ 63

start:      di
            ld sp,STACKTOP
            ld a,HOME
            out (P_MEM),a
            ld hl,himg              ; the engine to the upper 32K
            ld de,HORG
            ld bc,hcode_end-HORG
            ldir
            ld hl,hvars
            ld de,hvars+1
            ld bc,hvars_end-hvars-1
            ld (hl),0
            ldir
            ld hl,vars_start        ; (which frees that place for the variables)
            ld de,vars_start+1
            ld bc,vars_end-vars_start-1
            ld (hl),0
            ldir
            ld hl,$1234
            ld (rng),hl
            ld hl,dl_a
            ld (dl_new),hl
            ld hl,dl_b
            ld (dl_prev),hl
            ld a,$80
            ld (tile_bk),a
            ld a,1
            ld (dispoff),a
            ld (music_vol),a
            ld (sfx_vol),a
            call video_init
            call engine_init
            call load_all
            call front_first

; ---------------------------------------------------------------------
game_loop:  ld a,(fields)           ; the fields since the last frame, one tick each
            ld b,a
            xor a
            ld (fields),a
            ld a,b
            or a
            jr nz,.f1
            inc a
.f1:        cp 5
            jr c,.f2
            ld a,4
.f2:        ld (ticks),a
            call read_input
.t:         call game_tick
            call aud_tick
            call poll_snd
            ld a,(respawn)
            or a
            jr nz,.resp
            ld a,(exit_dir)
            or a
            jr nz,.exit
            ld a,(ending)
            or a
            jp nz,game_ending
            ld a,(demo_quit)
            or a
            jp nz,front_main
            ld a,(pause_req)
            or a
            jr nz,.pause
            ld a,(journal_req)
            or a
            jr nz,.journal
            ld hl,ticks
            dec (hl)
            jr z,.draw
            call next_input
            jr .t
.draw:      call render
            call flush
            jr game_loop
.resp:      call respawn_now
            jr game_loop
.exit:      call do_exit
            jr game_loop
.pause:     xor a
            ld (pause_req),a
            call pause_menu
            jr game_loop
.journal:   push af
            xor a
            ld (journal_req),a
            pop af
            call show_journal
            jr game_loop

; ---------------------------------------------------------------------
; enter_room: A = room.  Unpacks it, draws it, brings its objects to life.
enter_room: ld (cur_room),a
            ld l,a
            ld h,0
            ld de,room_region
            add hl,de
            ld a,(cur_region)
            cp (hl)
            ld a,(hl)
            call nz,region_card
            call display_off
            ld a,(cur_room)
            call load_room
            ld hl,META+2
            ld a,(hl)
            ld (rm_anim),a
            inc hl
            ld de,rm_exit
            ld bc,4
            ldir
            ld a,(hl)
            ld (cur_region),a
            inc hl
            ld a,(hl)
            ld (rm_music),a
            inc hl
            ld a,(hl)
            ld (rm_flags),a
            inc hl
            ld de,rm_name
            ld bc,32
            ldir
            ld de,COLL
            ld bc,448
            ldir
            ld de,ROBJ
            ld bc,64
            ldir
            ld a,(cur_room)
            call visit_set
            call put_room
            call objs_spawn
            xor a
            ld (exit_dir),a
            ld (cr_t),a
            ld a,(rm_music)         ; the region's tune, if it isn't playing
            ld hl,cur_song
            cp (hl)
            call nz,play_song
            call anim_player
            call render             ; the first frame, then the picture on
            call flush
            call display_on
            xor a
            ld (fields),a
            ret

; put_room: the room in the tables onto the screen, with the status rows
put_room:   ld a,(rm_flags)
            and 1
            jr z,.lit
            ld a,(have_lantern)
            or a
            call z,darken
.lit:       call show_room
            call slots_clear
            ld hl,scene_game
            ld (scene),hl
            call anim_all
            call hud_draw
            jp hud_show

; anim_all: all the animated characters (the picture is off)
anim_all:   ld b,4
.l:         push bc
            call anim_up
            pop bc
            djnz .l
            ret

; redraw_room: back from a page: the room as Kit left it
redraw_room:
            call display_off
            ld a,(cur_room)
            call load_room
            ld hl,META+2+1+4+3+32   ; boards that have gone stay gone
            ld de,COLL
            ld bc,448
.b:         ld a,(hl)
            cp C_CRUMBLE
            jr nz,.n
            ld a,(de)
            cp C_CRUMBLE
            jr z,.n
            push hl
            push de
            push bc
            ex de,hl
            ld de,COLL
            or a
            sbc hl,de
            call bd_cell
            pop bc
            pop de
            pop hl
.n:         inc hl
            inc de
            dec bc
            ld a,b
            or c
            jr nz,.b
            call put_room
            call render
            call flush
            call display_on
            xor a
            ld (fields),a
            ret

; ---------------------------------------------------------------------
; CP/M
bdos:       ld a,$0C
            out (P_MEM),a
            ei
            call 5
            di
            push af
            ld a,HOME
            out (P_MEM),a
            pop af
            ret
; open_file: HL -> name (11 characters).  Z if it isn't there.
open_file:  push hl
            ld hl,fcb
            ld de,fcb+1
            ld bc,35
            ld (hl),0
            ldir
            pop hl
            ld de,fcb+1
            ld bc,11
            ldir
            ld de,fcb
            ld c,15
            call bdos
            inc a
            ret
; read_recs: B records to HL -> Z if all were read; C = records read
read_recs:  ld c,0
.l:         push bc
            push hl
            ex de,hl
            ld c,26
            call bdos
            ld de,fcb
            ld c,20
            call bdos
            pop hl
            pop bc
            or a
            ret nz
            ld de,128
            add hl,de
            inc c
            djnz .l
            xor a
            ret

; load_all: everything from the disk: the title first, so there is something to
; look at, then the rooms and the sprites
load_all:   ld hl,f_font            ; font (4K: 128 + 128 characters) and animated tiles
            call open_file
            jp z,io_error
            ld hl,ROOMBITS
            ld b,LOW(BOOTRECS)
            call read_recs
            jp nz,io_error
            ld a,$80+BK_FONT
            out (P_VID),a
            ld hl,ROOMBITS
            ld b,128
            call put_chars
            ld hl,ROOMBITS+1024
            ld de,ANIMDATA
            ld bc,NANIM*64
            ldir
            ld hl,ROOMBITS+1024+NANIM*64   ; the title picture, packed
            ld de,LOWTOP-TITLE_LEN
            ld bc,TITLE_LEN
            push de
            ldir
            pop hl
            push hl
            call title_up
            pop hl
            ld a,ROOMBANK0
            ld (ld_bank),a
            ld hl,f_rooms
            ld c,ROOMRECS/64
            call load_file
            ld a,SPRBANK
            ld (ld_bank),a
            ld hl,f_spr
            ld c,SPRRECS/64
            call load_file
            jp make_sprites
; put_chars: B characters of 8 bytes from HL to the PCG bank selected
put_chars:  ld de,$F800
.l:         push bc
            ld bc,8
            ldir
            ex de,hl
            ld bc,8
            add hl,bc
            ex de,hl
            pop bc
            djnz .l
            ret

; load_file: HL = name, C x 8K into blocks from port value (ld_bank) on
load_file:  push bc
            call open_file
            pop bc
            jp z,io_error
            ld hl,0
            ld (ld_addr),hl
.l:         push bc
            ld hl,ROOMBITS
            ld b,64
            call read_recs
            ld hl,ROOMBITS
            ld de,(ld_addr)
            ld bc,$2000
            ld a,(ld_bank)
            call to_bank
            ld a,d
            cp $80
            jr c,.same
            ld a,(ld_bank)          ; the next block
            call next_port
            ld (ld_bank),a
            ld de,0
.same:      ld (ld_addr),de
            call bar_step
            pop bc
            dec c
            jr nz,.l
            ret
; next_port: A = a block's port value -> the next block's
next_port:  ld b,a
            and $E0
            rrca
            rrca
            rrca
            ld c,a
            ld a,b
            xor 2
            and 3
            or c
            inc a
; port_of: A = block -> port 50h value (ROMs off, video at F000)
port_of:    ld b,a
            and 3
            xor 2
            ld c,a
            ld a,b
            and $1C
            rlca
            rlca
            rlca
            or c
            or 4
            ret

; make_sprites: every image's eight shifted pictures, into blocks from GENBLK on
make_sprites:
            ld hl,0
            ld (mk_src),hl
            ld a,SPRBANK
            ld (mk_sport),a
            ld a,GENBLK
            call port_of
            ld (mk_port),a
            ld de,0
            ld (mk_dst),de
            ld hl,IMG
            ld b,NIMG
.l:         push bc
            push hl
            ld hl,(mk_src)
            ld a,(mk_sport)
            ld de,WORK
            call unlz
            ld (mk_src),hl
            ; the size of what it makes: 16 + h + 7 + 8 n (2 + 2 (h + 16))
            ld a,(WORK+1)
            add a,17
            add a,a
            ld e,a
            ld d,0
            ld a,(WORK)
            ld b,a
            ld hl,0
.m:         add hl,de
            djnz .m
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,80
            add hl,de
            ld de,(mk_dst)
            add hl,de
            bit 7,h
            jr z,.fits
            ld a,(mk_port)          ; into the next block
            call next_port
            ld (mk_port),a
            ld de,0
            ld (mk_dst),de
.fits:      pop hl
            ld a,(mk_port)
            ld (hl),a
            inc hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld a,(WORK)
            ld (hl),a
            inc hl
            ld a,(WORK+1)
            ld c,a
            add a,16
            add a,a
            ld (hl),a
            inc hl
            push hl
            ld hl,(mk_img)          ; x offset
            ld de,img_ox
            add hl,de
            ld a,(hl)
            pop hl
            ld (hl),a
            inc hl
            ld (hl),c
            inc hl
            push hl
            ld hl,(mk_img)
            ld de,img_keep
            add hl,de
            ld a,(hl)
            pop hl
            ld (hl),a
            inc hl
            push hl
            ld hl,(mk_img)
            inc hl
            ld (mk_img),hl
            ld a,(mk_port)
            ld de,(mk_dst)
            call gen_image
            ld (mk_dst),de
            call bar_img
            pop hl
            pop bc
            dec b
            jp nz,.l
            ret

save_io:    ; A = 1 write, 0 read svbuf.  NC = done
            ld (sv_op),a
            ld hl,f_save
            call open_file
            jr z,.fail
            ld de,save_dma
            ld c,26
            call bdos
            ld a,(sv_op)
            or a
            jr z,.read
            ld hl,svbuf
            ld de,save_dma
            ld bc,SV_LEN
            ldir
            ld c,21
            jr .do
.read:      ld c,20
.do:        ld de,fcb
            call bdos
            or a
            jr nz,.fail
            ld a,(sv_op)
            or a
            jr z,.got
            ld de,fcb
            ld c,16
            call bdos
            inc a
            jr z,.fail
            or a
            ret
.got:       ld hl,save_dma
            ld de,svbuf
            ld bc,SV_LEN
            ldir
            ld hl,svbuf
            ld de,s_magic
            ld b,6
.chk:       ld a,(de)
            cp (hl)
            jr nz,.fail
            inc hl
            inc de
            djnz .chk
            or a
            ret
.fail:      scf
            ret

io_error:   ld hl,s_ioerr
            ld de,$F000+14*40+6
            call str
            call display_on
.w:         call read_input
            ld a,(in_new)
            and IN_FIRE|IN_PAUSE
            jr z,.w
; quit_dos: the 80-column screen and CP/M back
quit_dos:   di
            ld sp,STACKTOP
            call display_off
            xor a
            out (P_SPK),a
            in a,($09)              ; the 80-column dot clock (A8 low)
            ld a,$20                ; a clean screen, in CP/M's green
            ld c,$80
            call .fill
            xor a
            ld c,$90
            call .fill
            ld a,$40
            out (P_COL),a
            ld a,2
            ld c,$80
            ld hl,$F800
            call .fill2
            ld hl,crtc_80
            call set_crtc
            xor a
            out (P_ROM),a
            out (P_COL),a
            out (P_VID),a
            ld a,$0C
            out (P_MEM),a
            ei
            jp 0
.fill:      ld hl,$F000
.fill2:     ld b,a
            ld a,c
            out (P_VID),a
            ld (hl),b
            ld d,h
            ld e,l
            inc de
            ld bc,2047
            ldir
            ret

f_font:     db "JADEFALLBIN"
f_rooms:    db "ROOMS   DAT"
f_spr:      db "SPRITES DAT"
f_save:     db "JFSAVE  DAT"
s_magic:    db "JFSAVE"
s_ioerr:    db "A GAME FILE IS MISSING",0

two_dig:    ; A = 0-99 -> L, H = its digits
            ld l,'0'
.t:         cp 10
            jr c,.u
            sub 10
            inc l
            jr .t
.u:         add a,'0'
            ld h,a
            ret

            include "gfx.asm"
            include "input.asm"
            include "text.asm"
            include "front.asm"
            include "pages.asm"
            include "tick.asm"
            include "travel.asm"
            include "progress.asm"
            include "save.asm"
            include "world.asm"
            include "music.asm"
            include "sfxdata.asm"
            include "audio.asm"
            include "synth.asm"
            include "random.asm"
            include "player.asm"
            include "rope.asm"
            include "objects.asm"
            include "../build/tables.inc"
            include "tables.asm"
himg:       ; build.py puts the engine's bytes here
            include "engine.asm"
            org himg
            include "vars.asm"
            assert vars_end < LOWTOP-TITLE_LEN
            assert himg+hcode_end-HORG < $7FFF
