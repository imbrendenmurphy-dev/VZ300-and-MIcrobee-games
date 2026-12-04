; Argosy for VZ300 with BennVenn 128K
        DEVICE NOSLOT64K
MENU_CELLS equ $5000
MENU_STYLES equ $5800
FRAME_A equ $4000
FRAME_B equ $4800
VARBASE equ $6000
STACKTOP equ $6800
; ---------------------------------------------------------------- screen layout
VIEW_ROW        equ 1               ; view = rows 1..18
VIEW_VRAM       equ MENU_CELLS+VIEW_ROW*40
VW              equ 80
VH              equ 36
CX              equ 40
CY              equ 18
MSG_ROW         equ 0
SEP_ROW         equ 19
HUD_ROW         equ 20
RAD_COL         equ 12
RAD_W           equ 16              ; cells
RAD_H           equ 5

NEAR            equ 24              ; near clip plane (model units)
FRAMEF          equ 3               ; fields per game frame (16.7 fps target)

; colours
BLACK           equ 0
BLUE            equ 1
RED             equ 2
MAGENTA         equ 3
GREEN           equ 4
CYAN            equ 5
YELLOW          equ 6
WHITE           equ 7

; ---------------------------------------------------------------- objects
MAXOBJ          equ 8
OBJSZ           equ 32
O_TYPE          equ 0
O_FLAG          equ 1
O_X             equ 2               ; position (view space), signed words
O_Y             equ 4
O_Z             equ 6
O_SIDE          equ 8               ; orientation: side, roof, nose vectors,
O_ROOF          equ 14              ;   3 signed words each, unit 4000h
O_NOSE          equ 20
O_SPD           equ 26
O_HP            equ 27
O_TMR           equ 28
O_CD            equ 29              ; laser cooldown
O_EV            equ 30              ; evade timer
O_AIM           equ 31

T_NONE          equ 0
T_STATION       equ 1
T_DART          equ 2
T_MANTIS        equ 3
T_RAPTOR        equ 4
T_HAULER        equ 5
T_WARDEN        equ 6
T_ROCK          equ 7
T_SEEKER        equ 8
T_CANISTER      equ 9
T_DEBRIS        equ 10

; input bits (read_flight)
K_LEFT          equ 01h
K_RIGHT         equ 02h
K_UP            equ 04h
K_DOWN          equ 08h
K_FIRE          equ 10h
K_FAST          equ 20h
K_SLOW          equ 40h
K_BREAK         equ 80h
K_DIRS          equ 0Fh
B_LEFT          equ 0
B_RIGHT         equ 1
B_UP            equ 2
B_DOWN          equ 3
B_FIRE          equ 4

        org $7d00
start:  di
        ld sp,STACKTOP
        ld hl,vars_start
        ld de,vars_start+1
        ld bc,vars_end-vars_start-1
        ld (hl),0
        ldir
        ld hl,5A3Ch
        ld (seed),hl
        ld a,1
        ld (joy_on),a
        call init_clock
        call snd_init
        ld hl,$ACE1
        ld (nz_reg),hl
.attract:                           ; the title, the ships and the handbook in
        call title_screen           ; turn while the waltz plays through once,
        jr nz,.play                 ; then a flight with its own sounds
        ld a,(tune_done)
        or a
        jr nz,.demo
        call gallery
        jr nz,.attract
        ld a,(tune_done)
        or a
        jr nz,.demo
        call handbook
        jr nz,.attract
        ld a,(tune_done)
        or a
        jr z,.attract
.demo:  call demo
        jr .attract
.play:  xor a
        ld (mus_once),a
        call wait_release
        call new_game
        ld a,(load_req)             ; L on the title: load a pilot first
        or a
        jr z,.docked                ; a new pilot starts at the home station
        xor a
        ld (load_req),a
        call menu_load
        ld a,(tape_ok)
        or a
        jr z,.attract
        jr .docked
.launch:
        call flight                 ; A: 0 destroyed, 1 docked, 2 jumped
        or a
        jr z,.dead
        cp 2
        jr z,.jump
        call dock_fx                ; in through the station's tunnel
.docked:
        call docked_screen
        xor a
        ld (arrive),a
        jr .launch
.jump:  call hyper_jump
        ld a,1
        ld (arrive),a
        jr .launch
.dead:  call gameover_screen
        jr .attract

new_game:
        ld hl,kills
        ld (hl),0
        ld hl,1000                  ; 100.0 credits
        ld (credits),hl
        xor a
        ld (credits+2),a
        ld (arrive),a
        ld hl,cargo
        ld b,NGOODS
.c:     ld (hl),a
        inc hl
        djnz .c
        ld (legal),a
        ld (has_jammer),a
        ld (has_twin),a
        ld (has_pod),a
        ld (has_booster),a
        ld (has_scoop),a
        ld (has_autodock),a
        inc a
        ld (seekers),a
        xor a                       ; the Kestrel, no fuel scoop
        ld (hull),a
        ld (has_fscoop),a
        ld (contract),a
        ld (jobs),a
        ld (fleet),a
        ld (job_lost),a
        call apply_hull
        ld a,(max_fuel)
        ld (fuel),a
        ld a,START_SYS
        ld (cur_sys),a
        ld (target_sys),a
        ret

        include "platform.asm"
        include "storage.asm"
        include "sys.asm"
        include "sound.asm"
        include "math.asm"
        include "draw.asm"
        include "line.asm"
        include "xform.asm"
        include "solid.asm"
        include "world.asm"
        include "hud.asm"
        include "screens.asm"
        include "combat.asm"
        include "attract.asm"
        include "qol.asm"
        include "fx.asm"
        include "joy.asm"
        include "hidden.asm"
        include "views.asm"
        include "ui.asm"
        include "ships.asm"
        include "trade.asm"
        include "missions.asm"
        include "../data/gen_tables.inc"
        include "../data/gen_models.inc"
        include "../data/gen_galaxy.inc"
        align 256
        include "../data/chart.inc"
        include "../data/native.inc"
game_end:
        ASSERT game_end <= $10000
        ASSERT clamp_axis <= $b800             ; hud.asm reads the bezel in bank 0
        SAVEBIN "../build/core.bin",start,game_end-start
        include "vars.asm"
        ASSERT vars_end <= STACKTOP-256
        org $b800
display_bank:
        include "display.asm"
        include "warp.asm"
        include "../data/names.inc"
        include "../data/spin.inc"
        include "../data/art.inc"
        include "../data/warp.inc"
        include "../data/help.inc"
        include "../data/lists.inc"
        include "../data/missions.inc"
        include "../data/messages.inc"
        include "../data/version.inc"
        include "../data/gallery.inc"
        include "../data/bezel.inc"
        include "../data/gen_tunes.inc"
        include "../data/gen_music.inc"     ; (the sound code is in fixed RAM)
display_end:
        ASSERT display_end <= $f000
        SAVEBIN "../build/display.bin",display_bank,display_end-display_bank
