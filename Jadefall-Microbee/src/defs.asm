; ---- screen layout
PF_ROWS     equ 56             ; playfield rows 0-55
HUD_ROW     equ 57             ; HUD rows 57-63 (row 56 separator)
CROWS       equ 14             ; collision rows (4 px cells)
CCOLS       equ 32

; ---- frame timing
LINET       equ 228
FIELDT      equ 312*228

; ---- input bits
IN_UP       equ 1
IN_DOWN     equ 2
IN_LEFT     equ 4
IN_RIGHT    equ 8
IN_FIRE     equ 16
IN_PAUSE    equ 32
IN_B_UP     equ 0
IN_B_DOWN   equ 1
IN_B_LEFT   equ 2
IN_B_RIGHT  equ 3
IN_B_FIRE   equ 4
IN_B_PAUSE  equ 5

; ---- collision cell types (low nibble), flags (high bits)
C_EMPTY     equ 0
C_SOLID     equ 1
C_PLAT      equ 2              ; one-way platform (stand on top)
C_LADDER    equ 3              ; climbable (ladder, vine wall, rope ladder)
C_LADTOP    equ 4              ; climbable + stand on top
C_WATER     equ 5
C_SPIKE     equ 6              ; kills on touch (thorns, spikes)
C_SAND      equ 7              ; quicksand / mud: sink slowly
C_LAVA      equ 8
C_CRUMBLE   equ 9              ; solid, gives way when stood on
C_FRONT     equ $80            ; flag: drawn in front of sprites
C_TYPE      equ $0F
