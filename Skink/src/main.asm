; =====================================================================
;  SKINK and the Sun Mosaic - an underground exploration and puzzle
;  adventure for the Dick Smith VZ300 / VZ200 with the BennVenn 128K SD
;  expansion.  Converted from the Sharp MZ-700 original.  ViBED by BPM
;
;  One .VZ file, loaded at 7B00h.  It runs with interrupts off, and uses
;  RAM from 7800h to FFFFh as it is mapped when the game is loaded (the
;  BennVenn's banks are never switched), and the BennVenn's DOS RAM at
;  4000h-67FFh: DOS calls run from there, so it is mapped when the DOS
;  starts a program.  The game never calls the DOS, and leaving it
;  reboots the BennVenn, which loads VZDOS again.
; =====================================================================
        DEVICE NOSLOT64K

; ---------------------------------------------------------------- hardware
VRAM            equ 7000h           ; 128 x 64, 4 pixels a byte, 32 bytes a row
LATCH           equ 6800h           ; write: mode latch / speaker; read: keys, bit 7 = /FS
; the joysticks (active low: 1 up 2 down 4 left 8 right, 16 a button)
JOY1DIR         equ 2Ch
JOY2DIR         equ 29h
JOY2DIRB        equ 23h
JOYALL          equ 20h             ; ... every line of both at once
JOY1FIRE        equ 2Eh
JOY1ARM         equ 2Dh
JOY2FIRE        equ 2Bh
JOY2ARM         equ 27h
MODE_GFX        equ 09h             ; AG (128 x 64 colour), colour set 0, speaker at rest
MODE_TEXT       equ 01h             ; 32 x 16 text, speaker at rest
SPK             equ 21h             ; the two speaker lines (driven in opposition)

; ---------------------------------------------------------------- world geometry
RW              equ 32              ; region width (cells / tiles)
RH              equ 24              ; region height
RSZ             equ RW*RH           ; 768 bytes per region
VIEWW           equ 16              ; tiles on screen
VIEWH           equ 11
TILEH           equ 5               ; pixel rows per tile (tiles are 8 pixels wide)
VIEWTOP         equ 9               ; first pixel row of the view
HUD_Y           equ 2               ; the status line's text row

; ---------------------------------------------------------------- memory
SCREEN          equ 4000h           ; everything is drawn here; blit copies it to VRAM
SHADOWS         equ 4200h           ; in play: the look drawn in each tile of each canvas
BLITCODE        equ 4A00h           ; the blit, unrolled (generated at start-up)
SNAP            equ 5C00h           ; the current region as it was on entry
STRIP_A         equ SNAP            ; on the title page: the scroller's rows 0-2, a page each
STRIP_B         equ 4800h           ; ... and rows 3-4
XBUF            equ 5F00h           ; 256 bytes for copying between banks (start-up)
MOVES           equ 5F00h           ; then: this tick's moves: cell (2), way, element
MOVES_END       equ MOVES+NMOV*4
CUR             equ 6100h           ; this frame's look index per element (64)
RCOUNT          equ 6140h           ; per region: gems, pieces, crowns, monsters
DIRTY           equ 6180h           ; pixel rows to copy to VRAM (front end)
SAVEVARS        equ 6080h           ; game state
STACKTOP        equ 6800h           ; the stack grows down from 67FFh
VARBASE         equ 7800h           ; variables (the BASIC area: free with interrupts off)
WORLD           equ 10000h-NREG*RSZ ; every region, unpacked (14 x 768)

; the BennVenn mapper (port 37h): bit 0 DOS RAM at 4000h, bit 1 its 10K
; bank, bit 2 the upper bank (B800h-FFFFh; 9000h-FFFFh on a VZ200)
MAP0            equ 01h             ; as the game is loaded
MAP1            equ 05h             ; the second upper bank: the canvases
MAPD1           equ 03h             ; the second DOS RAM bank: the packed maps
PACKED          equ 4000h           ; (in that bank)
PSH             equ 5000h           ; ... and every look shifted 1-3 pixels: 15 bytes each
MAPPS           equ 07h             ; the canvases and the shifted looks
; the play view is drawn into four canvases in the second upper bank, the
; whole region wide and 12 tiles tall (a ring), each a pixel further
; left in its bytes than the last, so the view can scroll a pixel at a time
CANVW           equ 65              ; bytes a row (32 tiles and a spare byte)
CANVH           equ 60              ; rows (12 tiles)
CSIZE           equ CANVW*CANVH
CANV            equ 0B800h          ; canvas s (shift s) at CANV + s * CSIZE
STAB            equ 0F500h          ; shift tables, pages: b >> 2k, b << 8-2k (k 1-3)
NMOV            equ 48              ; moves a tick that glide
NDIG            equ 4               ; tiles crumbling at once

FRAMEF          equ 2               ; fields per display frame (25 fps)
TICKF           equ 3               ; frames per game tick (8.3 ticks per second)

; input bits
K_UP            equ 01h
K_DOWN          equ 02h
K_LEFT          equ 04h
K_RIGHT         equ 08h
K_FIRE          equ 10h
K_DIRS          equ 0Fh
B_UP            equ 0
B_DOWN          equ 1
B_LEFT          equ 2
B_RIGHT         equ 3
B_FIRE          equ 4

; colours (colour set 0)
GREEN           equ 0
YELLOW          equ 1
BLUE            equ 2
RED             equ 3
; colour fill bytes
F_GREEN         equ 00h
F_YELLOW        equ 55h
F_BLUE          equ 0AAh
F_RED           equ 0FFh

        org 7B00h
start:
        di
        ld a,MAP0
        out (37h),a
        ld hl,SCREEN                ; is there RAM at 4000h?
        ld (hl),5Ah
        ld a,(hl)
        cp 5Ah
        jp nz,no_ram
        ld (hl),0A5h
        ld a,(hl)
        cp 0A5h
        jp nz,no_ram
        ld sp,STACKTOP
        im 1
        ld a,MAPD1                  ; the packed maps to the second DOS bank
        out (37h),a                 ; (no stack while it is mapped)
        ld hl,packed_src
        ld de,PACKED
        ld bc,packed_src_end-packed_src
        ldir
        ld a,MAP0
        out (37h),a
        call gen_blit
        call bank_init
        call init_once
        IFDEF FULLTEST
        ld hl,demo_src              ; (before the world is unpacked over it)
        ld de,DEMO_RAM
        ld bc,demo_src_end-demo_src
        ldir
        ld a,1                      ; the whole solution, no waits
        ld (turbo),a
        call demo_game
        xor a                       ; then the ending and the records,
        ld (turbo),a                ; as after a real game
        call ending
        jr $
        ENDIF
attract:
        call title_screen           ; NZ = start a game
        jr nz,.play
        call story_page
        jr nz,.play
        call guide_page
        jr nz,.play
        call records_page
        jr nz,.play
        call demo_game
        ld a,(demo_abort)           ; a key pressed during the demo:
        or a                        ; back to the title
        call nz,wait_release
        jr attract
.play:  ld a,(key_extra)
        and 4                       ; T
        jr nz,.trial
        call game
        jr attract
.trial: call trial_screen
        jr attract

; no BennVenn RAM: say so on the text screen and stop
no_ram:
        xor a
        ld (LATCH),a
        ld hl,VRAM
        ld de,VRAM+1
        ld bc,511
        ld (hl),20h
        ldir
        ld hl,txt_noram
        ld de,VRAM+6*32+2
.c:     ld a,(hl)
        or a
        jr z,$
        and 3Fh
        ld (de),a
        inc hl
        inc de
        jr .c
txt_noram:
        db "SKINK NEEDS THE BENNVENN 128K",0

init_once:
        ld hl,vars_start            ; clear the variables
        ld de,vars_start+1
        ld bc,vars_end-vars_start-1
        ld (hl),0
        ldir
        ld hl,1234h
        ld (seed),hl
        ld hl,start
        ld (nz_ptr),hl
        ld a,MODE_GFX
        ld (mode),a
        ld a,0FFh                   ; the blit starts out flat
        ld (lay_ox),a
        xor a
        ld (DIRTY),a
        call records_init
        ret

        include "sys.asm"
        include "canvas.asm"
canvas_end:
        ; the tile looks: read with the canvas bank mapped, so all of
        ; them must sit below $B800 (copied into that bank on a VZ200)
        include "../build/gen_looks.inc"
        include "text.asm"
        include "sound.asm"
        include "world.asm"
        include "physics.asm"
        include "player.asm"
        include "render.asm"
        include "game.asm"
        include "status.asm"
        include "trial.asm"
        include "screens.asm"
        include "strings.asm"

; ---------------------------------------------------------------- data
        include "../build/gen_tables.inc"
        include "../build/gen_art.inc"
        include "../build/gen_world.inc"
        include "../build/gen_music.inc"
        IFNDEF FULLTEST
        include "../build/gen_demo.inc"
        ENDIF

end_of_program:
; the packed maps: loaded after the program (over the world, which is
; unpacked later) and moved to the second DOS RAM bank at start-up
packed_src:
        DISP PACKED
        include "../build/gen_packed.inc"
        include "scroll.asm"
packed_ram_end:
        ENT
packed_src_end:
        ASSERT packed_ram_end <= PSH
        ASSERT PSH+3*15*NLOOKS <= 6800h
        IFDEF FULLTEST
; the test build's whole solution does not fit below the world: it is
; loaded after the program and moved to spare BennVenn RAM at start-up
DEMO_RAM        equ 5720h
demo_src:
        DISP DEMO_RAM
        include "../build/gen_demo.inc"
demo_ram_end:
        ENT
demo_src_end:
        ASSERT blit_end <= DEMO_RAM
        ASSERT demo_ram_end <= SNAP
        ENDIF
        ASSERT end_of_program <= WORLD
        ASSERT blit_end <= SNAP
        ASSERT SHADOWS+4*12*32 <= STRIP_B
        ASSERT STRIP_B+200h <= BLITCODE
        ASSERT CANV+4*CSIZE <= STAB
        ASSERT LKTAB+10*256 <= 0B800h
        ASSERT canvas_end <= 9000h  ; runs with the second upper bank mapped
        ASSERT high MOVES == high (MOVES_END-1)
        ASSERT vars_end <= 7B00h
        ASSERT high DIGS == high (digs_end-1)
        ASSERT save_end <= 6100h

        IFDEF FULLTEST
        SAVEBIN "../build/skink.bin", start, demo_src_end-start
        ELSE
        SAVEBIN "../build/skink.bin", start, packed_src_end-start
        ENDIF

        include "vars.asm"
