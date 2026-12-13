; =====================================================================
;  XIBALBA - defs.asm : hardware, memory map, constants, variables
;  VZ200 / VZ300 with the BennVenn SD loader + 128K.  Mode 1 (128x64).
; =====================================================================

LATCH       equ $6800          ; write: b0/b5 speaker, b3 mode, b4 CSS. read: keys, b7 = 0 in field sync
VRAM        equ $7000
L_MODE      equ $08
L_CSS       equ $10
SPK         equ $21            ; the speaker's two bits (push-pull)

BG          equ $F000          ; the clean room picture, 64 rows x 32
XMASK       equ $EE00          ; 2 pages: 8 pixels -> colour masks (scenes.asm)
FB          equ $F800          ; the frame being built
STACKTOP    equ $8000
BANK        equ $4000          ; XIBDATA.DAT, in DOS RAM bank 1
MAP_GAME    equ 3              ; port $37: DOS RAM, bank 1 at $4000
TOPCLIP     equ 6              ; sprites never draw over the status rows 0-5

; colour fills (4 pixels of one colour)
C_GREEN     equ $00
C_YELLOW    equ $55
C_BLUE      equ $AA
C_RED       equ $FF

; input bits
IN_UP       equ 1
IN_DOWN     equ 2
IN_LEFT     equ 4
IN_RIGHT    equ 8
IN_FIRE     equ 16
IN_PAUSE    equ 32

; floor cell types (same numbers as tools/world.py)
F_AIR       equ 0
F_SOLID     equ 1
F_WATER     equ 2
F_TAR       equ 3
F_SWAMP     equ 4
F_LADTOP    equ 5
F_BRIDGE    equ 6               ; rope bridge (walkable)
F_CRUMB     equ 7               ; cracked ledge (walkable until it crumbles)

; object types
O_LOG       equ 1
O_FIRE      equ 2
O_COBRA     equ 3
O_CROC      equ 4
O_SHIFT     equ 5
O_SCORP     equ 6
O_BAT       equ 7
O_SPIDER    equ 8
O_EEL       equ 9
O_TREAS     equ 10
O_BOULDER   equ 11
O_FROG      equ 12
O_DROP      equ 13
O_DART      equ 14
O_CRUMB     equ 15
O_FRUIT     equ 16

; hero states
H_STAND     equ 0
H_JUMP      equ 1
H_FALL      equ 2
H_CLIMB     equ 3
H_SWING     equ 4
H_HURT      equ 5
H_DEAD      equ 6
H_DUNK      equ 7               ; in a pit, then thrown back to firm ground

JUNGLE_FEET equ 37
TUNNEL_FEET equ 60
EXIT_UP     equ 9              ; feet at or above: into the room above
EXIT_DOWN   equ 66             ; feet at or below: into the room below
ROOM_DY     equ 56
SAFE_FALL   equ 26             ; longest fall you walk away from (rows)
HERO_H      equ 10
HERO_W      equ 7

MAXOBJ      equ 6
OBJSZ       equ 16
; object fields (IX)
OB_TYPE     equ 0
OB_LEV      equ 1
OB_X        equ 2
OB_Y        equ 3
OB_PAR      equ 4
OB_ST       equ 5
OB_T        equ 6
OB_DIR      equ 7
OB_FR       equ 8              ; frame pointer (word)
OB_W        equ 10             ; hit box width (pixels)
OB_H        equ 11             ; hit box height (rows)
OB_A        equ 12
OB_B        equ 13
OB_C        equ 14
OB_D        equ 15

MAXRECT     equ 48

; ---------------------------------------------------------------------
;  variables: $7800-$7DFF (zeroed at start).  Stack $7E00-$7FFF.
; ---------------------------------------------------------------------
            org $7800
            noemit
DLO:        ds 64              ; dirty spans per row: lowest byte column ($FF = clean)
DHI:        ds 64              ; ... highest
rect_list:  ds MAXRECT*4       ; what was drawn last frame: FB address, columns, rows
            org $7A00
FLOOR:      ds 96              ; 3 levels x 32 cells
            org $7A60
vars_start:
rect_n:     ds 1
full_copy:  ds 1
latch_sh:   ds 1
snd_per:    ds 1
snd_cnt:    ds 1
snd_noise:  ds 1
sfx_ptr:    ds 2
sfx_left:   ds 1
sfx_delta:  ds 1
sfx_prio:   ds 1
mus_ptr:    ds 2
mus_left:   ds 1
mus_on:     ds 1
sound_on:   ds 1
frames:     ds 2
rng:        ds 2
joyok:      ds 1
in_now:     ds 1
in_new:     ds 1
sp_x:       ds 1
sp_y:       ds 1
sp_w:       ds 1
sp_stride:  ds 1
sp_src:     ds 2
sp_row0:    ds 1
sp_rows:    ds 1
txt_fg:     ds 1
txt_bg:     ds 1
; room
room_no:    ds 1               ; row*16 + col
r_kind:     ds 1
r_nlev:     ds 1
r_feet:     ds 3
r_ceil:     ds 3
r_trees:    ds 1
r_dseed:    ds 1
r_nlad:     ds 1
r_lad:      ds 8*3
r_nwall:    ds 1
r_wall:     ds 6*2
r_vine:     ds 1
r_ndec:     ds 1
r_dec:      ds 8*3
r_nmur:     ds 1
r_mur:      ds 3               ; mural: id | colour<<4, x pixel, top row
r_ptr:      ds 2
objs:       ds MAXOBJ*OBJSZ
; vine
v_ph:       ds 1
v_ex:       ds 1               ; the vine's end, pixel x
v_ey:       ds 1               ; ... row
; hero
h_x:        ds 1
h_y:        ds 1               ; feet row
h_st:       ds 1
h_dir:      ds 1               ; 0 right, 1 left
h_anim:     ds 1
h_jt:       ds 1               ; jump table index
h_jdx:      ds 1               ; horizontal speed in the air (-1, 0, 1)
h_vy:       ds 1
h_fall0:    ds 1               ; row the fall started from (signed, may go negative)
h_lad:      ds 1               ; ladder index while climbing
h_t:        ds 1               ; timer (hurt, dying)
h_inv:      ds 1               ; invulnerable frames (after a log)
h_spx:      ds 1               ; where you come back after a death
h_spy:      ds 1
h_spset:    ds 1
h_sfx:      ds 1               ; the last firm ground, well clear of any pit
h_lock:     ds 1               ; a held direction doesn't count until it's let go
h_frame:    ds 2
h_moved:    ds 1
h_dcause:   ds 1
h_idle:     ds 1               ; how long he's been kept waiting (half frames)
h_teet:     ds 1               ; teetering on an edge
h_land:     ds 1               ; frames of the bump after a big drop
h_kdx:      ds 1               ; which way a hit knocks him (-1, 0, 1)
h_cheer:    ds 1               ; frames of the hop for a treasure
h_dwet:     ds 1               ; what he sank into (F_WATER, F_TAR, F_SWAMP)
end_d:      ds 1               ; the ending's dance counter
cave_seen:  ds 1               ; the jingles for the first time underground
; game
score:      ds 3               ; BCD, high byte first
lives:      ds 1
hearts:     ds 1
hearts_max: ds 1               ; 3, or 1 in a hard game
hard:       ds 1               ; this game is a hard one
mode:       ds 1               ; picked on the title screen: 0 easy, 1 hard
fruit_got:  ds 64
treas_n:    ds 1
treas_got:  ds 32
visited:    ds 256
time_m:     ds 1
time_s:     ds 1
time_f:     ds 1
next_life:  ds 1               ; BCD ten-thousands for the next extra life
game_over:  ds 1
won:        ds 1
paused:     ds 1
hud_dirty:  ds 1
quitflag:   ds 1
demo:       ds 1
warp:       ds 1               ; debug: set to 1 to jump to
warp_to:    ds 1               ;  this screen
vars_end:
            emit
