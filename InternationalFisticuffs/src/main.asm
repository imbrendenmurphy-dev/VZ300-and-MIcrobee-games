; ============================================================================
;  INTERNATIONAL FISTICUFFS!  v1.1
;  A one-on-one fighting game for the Dick Smith VZ300
;  with the BennVenn SD loader and 128K SRAM.
;  VIBED BY BPM 2026
; ============================================================================
;
;  MEMORY (see DESIGN.md section 16)
;  Port $37: bit 0 = SRAM at $4000-$67FF, bit 1 = which 10K bank is there,
;            bit 2 = swaps the 18K at $B800-$FFFF for a second bank.
;    3  fighter A + normal high memory    (the stage and its clean copies)
;    7  fighter A + second high bank      (fighter B, tables, overlay code)
;  VZDOS is only used by the one-sector starter FISTICUF.VZ.  Everything else
;  is in FISTDATA.DAT and is read straight off the card (card.asm).
;
;  $4000-$67FF  bank 0: VZDOS (left alone)        bank 1: fighter A
;  $7800-$7ACF  where FISTDATA.DAT lies on the card
;  $7B00-$7D7C  stack          $7D7D interrupt jump     $7F00 interrupt table
;  $8000-$AFFF  always visible: card reading (first 3K), interrupt, input,
;               sound, drawing, match flow, variables
;  $B000-$B7FF  the shadow screen (start-up code sits here at first)
;  normal high memory (port $37 = 3):
;    $B800  PORT1/PORT2: two portraits        $C000 free (the film player uses it)
;    $D000  stage, 192 pixels wide      $DA20  the same shifted 2 pixels
;    $E440  background animation list   $E600  clean copy of the view
;    $F800  sector buffer (start-up only)
;  second high bank (port $37 = 7):
;    $B800  fighter B      $E000  draw tables
;    $E800-$FFFF  one of two code overlays: FRONT (menus, screens) or FIGHT
; ============================================================================

LATCH    equ $6800
VRAM     equ $7000
STACKTOP equ $7D7D
ISRJP    equ $7D7D
IM2TAB   equ $7F00

SB       equ $B000          ; shadow screen
VARS     equ $AE00

SLOT_A   equ $4000          ; fighter A (SRAM bank 1)
SLOT_B   equ $B800          ; fighter B (second high bank)
SLOTLEN  equ $2800

H1CODE   equ $E800          ; the code overlay, in the second high bank
H1LEN    equ $1800
OV_FRONT equ 0
OV_FIGHT equ 1
PORT1    equ $B800          ; portraits, in normal high memory
PORT2    equ $BC00

STAGE0   equ $D000
STAGEW   equ 48
STAGEROWS equ 54
SKYROWS  equ 17
STAGE2   equ STAGE0+STAGEROWS*STAGEW
PATCH    equ $E440
BG       equ $E600
SECBUF   equ $F800

XF_ID    equ $E0            ; draw tables (mask page = +1)
XF_FLIP  equ $E2
XF_RED   equ $E4
XF_FRED  equ $E6

MAP_H0   equ 3
MAP_H1   equ 7

GROUND   equ 58
BANDBOT  equ 62
ARENATOP equ 10
HUDROWS  equ 10
TOURSTART equ 0             ; (7 or 8 to test the last fight or the ending)
ANIMRATE equ 11             ; ticks between background animation steps

        org $8000
        db ISRJP>>8             ; last byte of the interrupt table (runs as LD A,L)
        jp boot1

        include "gen/dir.asm"
        include "card.asm"
        assert $ <= $8C00       ; the part FISTICUF.VZ loads
        include "sys.asm"
        include "voice.asm"
        include "load.asm"
        include "shared.asm"
        include "gfx.asm"
        include "render.asm"
        include "snd.asm"
        include "match.asm"
        include "data.asm"
        include "gen/roster.asm"
        include "gen/dirtab.asm"
        include "gen/tables.asm"
        include "gen/font.asm"
L_END:
        assert L_END <= VARS
        include "vars.asm"
        assert VARSEND <= SB

; ---- start-up code: runs once from where the shadow screen will be
        org SB
        include "boot.asm"
        assert $ <= SB+$800

; ---- the overlays: read off the card into H1CODE when wanted
        org $C000
        phase H1CODE
        include "fight.asm"
        include "cpu.asm"
OV1_END:
        dephase
        assert OV1_END <= H1CODE+H1LEN
        org $D800
        phase H1CODE
        include "front.asm"
OV0_END:
        dephase
        assert OV0_END <= H1CODE+H1LEN
        org $EFFF
        db 0
