; defs.asm - hardware, memory, the game's constants
P_JOY       equ $00
P_SPK       equ $02                 ; bit 6: the speaker
P_COL       equ $08                 ; bit 6: F800 = colour RAM
P_ROM       equ $0B
P_CA        equ $0C                 ; 6545 register / status (bit 5: vertical blanking)
P_CD        equ $0D
P_VID       equ $1C                 ; bit 7 extended graphics, bit 4 attributes, bits 0-3 PCG bank
P_MEM       equ $50
HOME        equ $04                 ; the program's own block at 0000, video at F000
CPM         equ $0C                 ; the same without the video: for CP/M calls
ROWS        equ 27

; ---- block W: the stage (see packs.py), then the engine's straight code
MIDC        equ $0000
MIDK        equ $0700
MIDL        equ $0E00
FARC        equ $1500
FARK        equ $17C0
FARL        equ $1A80
FARP        equ $1D80               ; what a cell of the far layer mostly is: the paper of what stands before it
FLOORM      equ $2040
MOVING      equ $2F40
G_CMID      equ $4000               ; characters of rows 5-18
G_AOV       equ G_CMID+280*4+2      ; attributes of rows 5-10
G_CFAR      equ G_AOV+120*4+2       ; characters or attributes of rows 0-4
G_LMID      equ G_CFAR+100*4+2      ; colours of rows 5-18
G_LFAR      equ G_LMID+280*4+2      ; of rows 0-4
G_CFLR      equ G_LFAR+100*4+2      ; characters of the floor
G_FILL      equ G_CFLR+120*4+2      ; attributes of rows 11-18
G_PC        equ G_FILL+160+2        ; the fighters' cells: characters, attributes, colours
G_PCE       equ G_PC+126*3
G_PA        equ G_PCE+2
G_PAE       equ G_PA+126*2
G_PL        equ G_PAE+2
G_PLE       equ G_PL+126*3
G_UP        equ G_PLE+2             ; their shapes

; ---- upper RAM
SCRATCH     equ $8000               ; 8K, while loading; afterwards:
BGC         equ $8000               ; the scenery: characters, kinds, colours (40 x 25)
BGK         equ $8438
BGL         equ $8820
CMAP        equ $9000               ; which sprite cell is here
SBUF        equ $9400               ; their shapes
SA          equ $9800               ; attributes of rows 5-10, 0-4
SAF         equ $9900
PHT         equ $9A00               ; kind -> attribute now
ADDRL0      equ $9B00               ; the sprite cells' addresses, by pool
ADDRL1      equ $9C00
COLL0       equ $9D00               ; address, colour
COLL1       equ $9F00
RLIST       equ $A100               ; cells to put back: address, character, attribute, colour, 0
INK0        equ $A500
INK1        equ $A600
HUDC        equ $A700
HUDL        equ $A750
HORG        equ $A7A0

; ---- fighters
FX equ 0
FST equ 1
FTM equ 2
FFR equ 3
FHP equ 4
FHG equ 5
FDIR equ 6
FMAX equ 7
FREG equ 8
FCOOL equ 9
FBLIM equ 10
FRRATE equ 11
FWC equ 12
FFEINT equ 13
FDMG equ 14
FGFX equ 15

ST_UP equ 0
ST_RUN equ 1
ST_STANCE equ 2
ST_STEP equ 3
ST_PUNCH equ 4
ST_KICK equ 5
ST_HIT equ 6
ST_FALL equ 7
ST_DEAD equ 8
ST_BOW equ 9
ST_GUARD equ 10
ST_WAIT equ 11
ST_LEAP equ 12

FL_COUNTER equ 1
FL_RETREAT equ 2
FL_FEINT equ 4
FL_RHYTHM equ 8
FL_HEAVY equ 16
FL_BOSS equ 32

SFX_STEP equ 1
SFX_BOW equ 2
SFX_SWISH equ 3
SFX_RUMBLE equ 4
SFX_BLOCK equ 5
SFX_THUD equ 6
SFX_HIT equ 7
SFX_CTR equ 8
SFX_GONG equ 9
SFX_KO equ 10
SFX_WIN equ 11

; Columns: a fighter's FX is the VZ300 game's column + 8; the screen here is 8 columns wider, so the right-hand limits are too.
HXMIN equ 8
EXMAX equ 38
HRUNX equ 18
MINSEP equ 1
PREACH equ 2
KREACH equ 3
SCROLLMAX equ 80
