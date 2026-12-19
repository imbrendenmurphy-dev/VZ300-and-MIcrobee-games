; =====================================================================
;  Z-AXIS - defs.asm : hardware, memory map, constants, variables
;  VZ300 with the BennVenn SD loader + 128K.  Mode 1 (128x64, 4 colours).
; =====================================================================

LATCH       equ $6800          ; write: b0/b5 speaker, b3 mode, b4 CSS. read: keys, b7 = 0 in field sync
VRAM        equ $7000
L_MODE      equ $08
L_CSS       equ $10
SPK         equ $21            ; the speaker's two bits (push-pull)

; the scroll ring lives in the BennVenn's second upper bank (nothing to load:
; it is all made while the game runs).  64 rows of 128 bytes, twice: as is,
; and two pixels to the left.
RING0       equ $C000          ; row r at RING0 + r*128
RING1       equ $E000          ; the same, two pixels left
SAVEBUF     equ $B800          ; upper bank 1: what the sprites covered
SAVEEND     equ $BF00
BANK1       equ 4              ; port $37: upper bank 1
MAP_GAME    equ 3              ; port $37: DOS RAM bank 1 at $4000 (the zone), upper bank 0
ZBASE       equ $4000          ; a zone's rows (DOS RAM bank 1)
ZSPR        equ $B000          ; the zone's sprites (low RAM, to $B7FF): table, sizes, images
ZSPR_LEN    equ $B800-ZSPR
ZHDR        equ $E000          ; its header: stamp, rows, len, solid, objs, zones, decks; then its tables

TMP         equ $7C00          ; one row being decoded (page aligned)
ROWTAB      equ $7C80          ; 64 words: ring address of each screen row
IMTAB       equ $7E00          ; IM 2 table: 257 x $7D
ISRJP       equ $7D7D          ; JP isr
STACKTOP    equ $7C00          ; the stack: $7B00-$7BFF

TOPROW      equ 8              ; the playfield is rows 8-63
PFROWS      equ 56
NSTARS      equ 8
DEC_LO      equ 8              ; the bytes of a level row that can hold anything
DEC_N       equ 60
WRAP        equ $FE            ; a row stream token: go on at (ZHDR+18)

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

; the world
SHIP_AR     equ 12             ; the ship's place along, from the bottom row
TOPH        equ 26             ; the ship's ceiling (rows above the deck)
DECKW       equ 160            ; the deck is 160 pixels across; the screen pans
CAMMAX      equ 96             ; the camera's furthest pan right
CAM_L       equ 24             ; it keeps the ship between these screen x
CAM_R       equ 64
FUELMAX     equ 64

; object types (as tools/world.py)
OT_GUN      equ 1
OT_FUEL     equ 2
OT_DISH     equ 3
OT_SILO     equ 4
OT_FIGHTER  equ 5
OT_ZAP      equ 6
OT_WARDEN   equ 7
OT_MINE     equ 8
OT_SAT      equ 9
OT_BOOM     equ 10
OT_MISSILE  equ 11             ; a silo's rocket in flight
OT_SCORE    equ 12             ; points floating up
OT_TANK     equ 13             ; a crawler patrolling across the hull
OT_HUNTER   equ 14             ; a drone that comes for the ship
OT_VENT     equ 15             ; a plasma vent: a plume rises and falls
OT_ORB      equ 16             ; a sentry circling its post
OT_CANNON   equ 17             ; a twin cannon: bursts
OT_PZAP     equ 18             ; a barrier that switches on and off
OT_SWEEP    equ 19             ; a barrier that rises and falls
OT_LAYER    equ 20             ; flies ahead sowing mines
OT_BEACON   equ 21             ; a mast light (decoration, worth a shot)
OT_HEART    equ 22             ; the reactor core: Zone 5's boss
OT_SHIELD   equ 23             ; a plate of its spinning cage
OT_LAST     equ 23

MAXOBJ      equ 14
OBJSZ       equ 16
OB_TYPE     equ 0
OB_ST       equ 1
OB_A        equ 2              ; word, along
OB_LX       equ 4
OB_H        equ 5
OB_T        equ 6
OB_FR       equ 7
OB_HP       equ 8
OB_D        equ 9              ; lateral speed
OB_E        equ 10             ; extra (zap: top)
OB_F        equ 11
OB_X        equ 12             ; screen x of the last draw (+16)
OB_Y        equ 13

MAXSHOT     equ 3
SHOTSZ      equ 6              ; a(w), lx, h, life, -
MAXSHELL    equ 5
SHELLSZ     equ 8              ; a(w), lx, h, life, dl, dh, kind

; ---------------------------------------------------------------------
;  variables: $7800-$7BFF (zeroed at start)
; ---------------------------------------------------------------------
            org $7800
            noemit
vars_start:
DLO:        ds 64              ; ring rows written by sprites: lowest column ($FF = clean)
DHI:        ds 64              ; ... highest
fields:     ds 1               ; counted by the interrupt
last_f:     ds 1
dos_map:    ds 1               ; port $37 as the loader left it (bit 0)
map0:       ds 1               ; port $37: upper bank 0
map1:       ds 1               ; ... upper bank 1
latch_sh:   ds 1
snd_per:    ds 1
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
; the scroll
scroll:     ds 2               ; P row shown on the bottom screen row
lv_ptr:     ds 2               ; next encoded row
lv_row:     ds 2               ; its number
dec_rep:    ds 1               ; rows left in a run
dec_pred:   ds 1
lv_len:     ds 2
lv_solid:   ds 2               ; first solid that may still matter
lv_objs:    ds 2               ; next object to come on
lv_zones:   ds 2
lv_decks:   ds 2
save_ptr:   ds 2
zone_in:    ds 1               ; the zone in DOS RAM bank 1 ($FF none)
level:      ds 1               ; 0, 1
loop_n:     ds 1               ; times round (harder, other colours)
ease:       ds 1               ; 3 (Zone 1, first time round) .. 0 (Zone 4 on): how gentle the game is
fire_gap:   ds 1               ; frames until the enemy may fire again (while ease > 0)
steer_m:    ds 1               ; shells steer on frames where (frames & steer_m) = 0
fuel_rl:    ds 1               ; frames a unit of fuel lasts over the deck
s_clip:     ds 1               ; the ship's rows above this screen row are hidden (under a beam or lintel)
s_clipb:    ds 1               ; and its rows from this one down (behind one it has just flown under)
inv_ctl:    ds 1               ; 1: pull back (down) to climb, as in a plane
start_at:   ds 2               ; where a new game starts (the demo skips the flight school)
scroll_on:  ds 1
cam_x:      ds 1               ; the camera's pan, pixels (even), 0..CAMMAX
cam_dx:     ds 1               ; how far it moved this frame (for the stars)
; sprites
sp_x:       ds 1               ; screen x + 16
sp_y:       ds 1               ; screen y + 32
sp_wb:      ds 1
sp_h:       ds 1
sp_col:     ds 1
; the ship
s_lx:       ds 1
s_h:        ds 1
s_dead:     ds 1               ; >0: exploding, counts down
s_inv:      ds 1               ; invulnerable frames
s_cool:     ds 1
s_anim:     ds 1
s_deck:     ds 1               ; deck under the ship
fuel:       ds 1
fuel_t:     ds 1
low_fuel:   ds 1
; game
score:      ds 3               ; BCD, high byte first
hiscore:    ds 3
lives:      ds 1
next_life:  ds 1
game_over:  ds 1
paused:     ds 1
hud_dirty:  ds 1
demo:       ds 1
demo_ptr:   ds 2
demo_t:     ds 1
boss:       ds 1               ; the Warden fight is on
boss_hp:    ds 1
boss_slot:  ds 2
cage:       ds 8               ; the Heart's plates: their slots (read while drawing, so not above $B800)
msg_ptr:    ds 2               ; a message in the middle of the playfield
msg_t:      ds 1
msg_y:      ds 1
alarm:      ds 1
near_h:     ds 1               ; the nearest fighter's height (for the altimeter), $FF none
stars:      ds 16*2            ; x, y
objs:       ds MAXOBJ*OBJSZ
shots:      ds MAXSHOT*SHOTSZ
shells:     ds MAXSHELL*SHELLSZ
draw_list:  ds MAXOBJ+2
txt_fg:     ds 1
txt_bg:     ds 1
txt_exp:    ds 16
hs_tab:     ds 5*6             ; 5 x (score 3, initials 3)
hs_new:     ds 1
initials:   ds 3
vars_end:
            assert vars_end <= $7B00
            emit
