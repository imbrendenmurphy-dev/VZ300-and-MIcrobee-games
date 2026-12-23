; =====================================================================
;  FOX FORCE FIVE - the flying engine, and its first minute: THE SPILLWAY.
;  VZ300/VZ200 + BennVenn SD loader.  25 pictures a second from the card.
;
;  Every moment of the flight was filmed from NV places side by side; the ship slides from one to the next by reading
;  another place's picture.  A picture brings the enemies along as ready-made sprites: the ones shot down are not drawn.
;  card.asm: the card.  draw.asm: sprites, shots, lettering.  play.asm: the rules.  tools/canyon.py: the pictures.
; =====================================================================
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
DOS_OPEN    equ $5F00
DOS_FIRST   equ $5F03
DOS_BUFPTR  equ $FB80
DOS_STAT1   equ $FB03
DOS_STAT2   equ $FB05
DOS_LBA     equ $FB06
DOSBUF      equ $F800
objst       equ $7800           ; a byte for each enemy: 0 flying, 1-15 blowing up, 16 gone
objhp       equ $7900           ; how much more it takes
keytab      equ $7A00           ; 256: 11 for each dot that is not red
STACK       equ $9BF0
GENBLIT     equ $9C00
GENREAD     equ $AA00
BUF         equ $B000           ; one picture, 2K
META        equ BUF+1664
OBJS        equ META+9
SECBUF      equ $B800
extents     equ $E800           ; the film's pieces on the card, 6 bytes each: 682
EXTTOP      equ $F7F8
DATA        equ $C000           ; 10K of drawings and tables from the film's file
NDATA       equ 5
HDR         equ 6               ; units before the first picture
ROWS        equ 52
BOTTOM      equ VRAM+ROWS*32    ; the panel
MAXSH       equ 28

            org $8000
start:      di
            ld sp,STACK
            im 1
            ld a,$09
            ld (LATCH),a
            call cls
            ld hl,s_title
            ld de,VRAM+32*24+9
            call print
            ld hl,s_wait
            ld de,VRAM+32*34+9
            call print
            ld hl,DOSBUF            ; the DOS only tells us where the film is
            ld (DOS_BUFPTR),hl
            ld hl,s_file
            ld a,1
            call DOS_OPEN
            di
            ld a,(DOS_STAT1)
            cp 1
            jp nz,e_file
            ld a,(DOS_STAT2)
            cp 1
            jp z,e_file
            ld a,1
            call DOS_FIRST
            di
            ld sp,STACK
            ld hl,DOS_LBA
            ld de,filelba
            ld bc,4
            ldir
            ld a,3                  ; the DOS is finished with
            out ($37),a
            call card_type
            jp c,e_card
            ld hl,extents
            ld (extbase),hl
            call find_extents
            jp c,e_frag
            ld hl,(extend)          ; the list's end
            ld (hl),$FF
            inc hl
            ld (hl),$FF
            call snd_reset
            call gen_blit
            call gen_key
            ld a,2                  ; fastest read loop that works
            ld (rmode),a
            call gen_read
            call check_pattern
            jp nz,e_card
            xor a
.try:       ld (rmode),a
            call gen_read
            ld b,12
.again:     push bc
            call check_pattern
            pop bc
            jr nz,.bad
            djnz .again
            jr .found
.bad:       ld a,(rmode)
            inc a
            cp 2
            jr c,.try
            ld (rmode),a
            call gen_read
.found:     ld hl,1
            ld de,DATA
            ld b,NDATA
.data:      push bc
            push hl
            push de
            ld b,4
.t:         push bc
            call read_unit
            pop bc
            jr nc,.good
            pop de
            pop hl
            push hl
            push de
            djnz .t
            jp e_card
.good:      pop de
            call buf_to
            pop hl
            inc hl
            pop bc
            djnz .data
            ld hl,(DATA)
            ld de,BUILD_ID
            or a
            sbc hl,de
            jp nz,e_old

; ================================================================ left alone it flies itself; fire starts a game
attract:    ld a,1
            ld (demo),a
            call fly
            jr nc,attract
game:       xor a
            ld (demo),a
            call fly
            call results            ; C: left alone
            jr c,attract
            jr game

; One flight.  In the demo, C = somebody pressed fire.
fly:        call reset
            call cls
            ld hl,A_PANEL
            call panel
            call ask
.frame:     call read_end
            jr nc,.good
            ld hl,errors
            inc (hl)
            call ask                ; a bad read: ask again
            jr .frame
.good:      call draw_objs
            call draw_shots
            call overlay
            call update
            jr c,.over
            call ask
            call present
            call hud_show
            jr .frame
.over:      call present
            ld a,(demo)
            or a
            ret z                   ; (carry is clear)
            ld a,(pressed)
            and 16
            ret z
            scf
            ret

; Ask the card for picture (pic) as seen from (lane).
ask:        ld hl,(pic)
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de               ; x 9
            assert NV == 9
            ld a,(lane)
            add a,HDR
            ld e,a
            ld d,0
            add hl,de
            jp read_begin

; ================================================================ showing it
; 52 rows with POP HL / LD (nn),HL: over in the blanking after a field sync
gen_blit:   ld hl,GENBLIT
            ld de,VRAM
            ld b,ROWS
.row:       ld c,16
.word:      ld (hl),$E1
            inc hl
            ld (hl),$22
            inc hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            inc de
            inc de
            dec c
            jr nz,.word
            ld a,b
            and 3
            jr nz,.no
            push bc                 ; a speaker tick after every fourth row
            push de
            ex de,hl
            ld hl,tickcode
            ld bc,TICKLEN
            ldir
            ex de,hl
            pop de
            pop bc
.no:        djnz .row
            ld (hl),$C3
            inc hl
            ld (hl),LOW(blit_ret)
            inc hl
            ld (hl),HIGH(blit_ret)
            ret

present:    call snd
            call pollfs             ; a sync that began a while ago is no good: the copy needs the whole blanking
            ld hl,0
.wait:      call pollfs
            jr nz,.edge
            inc hl
            ld a,l
            and 15
            jr nz,.wait
            call tickcode
            jr .wait
.edge:      ld a,(fields)
            cp 2
            jr c,.wait
            ld (nfields),a
            ld (idle),hl
            xor a
            ld (fields),a
            ld a,(flash)            ; hit: the other four colours for a moment
            or a
            jr z,.calm
            dec a
            ld (flash),a
            and 2
            jr z,.calm
            ld a,$10
.calm:      or $09
            ld (LATCH),a
            exx
            ld b,a
            ld de,(stepb)
            exx
            ld (savesp),sp
            ld sp,BUF
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            exx
            ld de,(step)
            exx
            ret

; The panel, a little at a time: what has changed was prepared in the staging rows.
hud_show:   ld a,(pjob)
            or a
            jr z,.dyn
            dec a
            ld (pjob),a
            ld hl,(psrc)            ; 3 rows of a whole new panel
            ld de,(pdst)
            ld bc,96
            ldir
            ld (psrc),hl
            ld (pdst),de
            ret
.dyn:       ld a,(talk)
            or a
            ret nz
            ld hl,hudt
            inc (hl)
            ld a,(hl)
            and 3
            jr z,.score
            dec a
            jr z,.shield
            ld hl,hheat
            ld de,BOTTOM+8*32+20
            call .h12
            ld hl,hheat
            ld de,BOTTOM+9*32+20
            call .h12
            ld hl,hheat
            ld de,BOTTOM+10*32+20
.h12:       ld bc,12
            ldir
            ret
.shield:    ld hl,hshield
            ld de,BOTTOM+8*32
            ld c,7
            call .s
            ld hl,hshield
            ld de,BOTTOM+9*32
            ld c,7
            call .s
            ld hl,hshield
            ld de,BOTTOM+10*32
            ld c,7
.s:         ld b,0
            ldir
            ret
.score:     ld hl,hscore
            ld de,BOTTOM+2*32+26
            ld a,5
.r:         ld bc,6
            ldir
            ex de,hl
            ld c,26
            add hl,bc
            ex de,hl
            dec a
            jr nz,.r
            ret

; Put panel HL up over the next four pictures.
panel:      ld (psrc),hl
            ld hl,BOTTOM
            ld (pdst),hl
            ld a,4
            ld (pjob),a
            ret

            include "card.asm"
            include "draw.asm"
            include "play.asm"
            include "../build/data.inc"

; ---------------------------------------------------------------- data
s_file:     db 34,"SPILLWAY",34,0
npics:      dw NUNITS-HDR           ; (find_extents: how much of the file must be found)
extbase:    dw 0
fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
sdhc:       db 0
step:       dw 0
stepb:      dw 0
sfxp:       dw 0
sfxpri:     db 0
held:       db 0
pressed:    db 0
pend:       db 0
idle:       dw 0
savesp:     dw 0
demo:       db 1
pilot:      db 0                    ; 1: the demo pilot flies a real game (for tests and films)
psrc:       dw 0
pdst:       dw 0
hheat:      ds 12
hshield:    ds 7
hscore:     ds 30
            ; ---- cleared for each flight
vars:
pic:        dw 0
lane:       db 0
lat:        db 0                    ; across the canyon, 1/16 places
sightx:     db 0
sighty:     db 0
velx:       db 0
vely:       db 0
shot:       db 0                    ; 1, 2 bolts on their way, then a pause
hitnow:     db 0
fired:      db 0
heat:       db 0
hot:        db 0
shield:     db 0
invul:      db 0
flash:      db 0
over:       db 0                    ; 1 shot down (counts up), 128 through
kills:      db 0
score:      ds 6
pjob:       db 0
talk:       db 0
hudt:       db 0
warn:       db 0
blink:      db 0
tgx:        db 0
tgy:        db 0
balls:      ds 4*6                  ; time (0 none), from x, y, where the ship was, now x, y
varsend:
ohdr:       ds 6
ofx:        db 0
bx:         db 0
by:         db 0
lba:        ds 4
filelba:    ds 4
part:       ds 4
fat0:       ds 4
data0:      ds 4
clus:       ds 4
nclus:      ds 4
fatsec:     ds 4
exlba:      ds 4
unit:       dw 0
upc:        db 0
spclog:     db 0
extend:     dw 0
lastrun:    dw extents
blasts:     db 0
codeend:
            assert codeend < STACK-128
