; =====================================================================
;  FOX FORCE FIVE - the flying engine.  Loaded at $8000 whenever there is something to fly or a page to show.
;  VZ300/VZ200 + BennVenn SD loader.  25 pictures a second from the card.
;
;  A stage is a row of segments.  Every moment of a segment was filmed from NV places side by side; the ship slides from
;  one to the next by reading another place's picture.  A picture brings the enemies along as ready-made sprites: the ones
;  shot down are not drawn.  A segment's sheet (SEG: tools/stagelib.py) says where its pictures are, what its enemies
;  take, what comes next, and what is said.
;  res.asm: what stays in memory.  front.asm: pages.  card.asm: the card.  draw.asm: sprites, shots, lettering.  play.asm: the rules.
; =====================================================================
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
objst       equ $7800           ; a byte for each enemy: 0 flying, 1-15 blowing up, 16 gone
objhp       equ $7900           ; how much more it takes
keytab      equ $7A00           ; 256: 11 for each dot that is not 11 (draw.asm: run, set_key)
STACK       equ $7FF0
SIGNS       equ $7B00           ; 24 rows of 22: SHIP LOST and so on, ready to be copied
GENBLIT     equ $9C00
GENREAD     equ $AA00
BUF         equ $B000           ; one picture, 2K
META        equ BUF+1664
OBJS        equ META+9
EXTS        equ $E800           ; the file's pieces on the card (boot.asm)
DATA        equ $C000           ; 10K of drawings and tables, one set for each colour set
NDATA       equ 5
MSGBUF      equ DATA+10240-384  ; a panel being made
ROWS        equ 52
BOTTOM      equ VRAM+ROWS*32    ; the panel
MAXSH       equ 28
RES         equ $4800
; ---- the segment's sheet
SEG         equ $4000
S_BASE      equ SEG+0           ; 3: its first picture's unit
S_N         equ SEG+3           ; 2: pictures
S_NV        equ SEG+5
S_NEXT      equ SEG+6           ; 255: the stage is over
S_ALT       equ SEG+7           ; next if the job was not done, or the left way at a fork
S_FLAGS     equ SEG+8           ; 16 its enemies' clear dots are green, not red   1 on as soon as the job is done   2 a fork   4 a job: S_ALT if it is not done   8 the segment before goes on
S_NEED      equ SEG+9           ; targets that must go
S_NEN       equ SEG+10
S_BOSS      equ SEG+11          ; whose strength is shown (0 nobody's)
S_BSH       equ SEG+12          ; >> this = 0-20 cells
S_CHK       equ SEG+13          ; where the next ship starts
S_GRP       equ SEG+16          ; 32: how many fly in each group
S_ENE       equ SEG+48          ; 3 each: takes, points (hundreds), group + 128 if it is the job
S_MSG       equ SEG+1024        ; 16 addresses, then db face, line, $FF, line, $FF

            include "../build/equ.inc"
            include "res.asm"

            org $8000
start:      di
            ld sp,STACK
            im 1
            ld a,$09
            ld (rest),a
            call snd_reset
            call gen_blit
            ld a,(r_rmode)
            cp $FF
            jr nz,.known
            ld a,2                  ; the fastest read loop that works
            ld (rmode),a
            call gen_read
            call check_pattern
            jp nz,r_dead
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
.found:     ld a,(rmode)
            ld (r_rmode),a
.known:     ld (rmode),a
            call gen_read
            jp engine_on
dots:       db $F0,$3C,$0F,$03, $FF,$3F,$0F,$03, $00,$C0,$F0,$FC
            assert HIGH(dots) == HIGH(dots+11)

; Colour set A (0 green yellow blue red, 1 buff cyan magenta orange): its drawings and letters
use_set:    ld b,a
            ld a,(curset)
            cp b
            ret z
            ld a,b
            ld (curset),a
            add a,a
            add a,a
            add a,a
            add a,a
            or $09
            ld (rest),a
            ld a,b
            ld hl,DATAU
            or a
            jr z,.z
            ld de,NDATA
            add hl,de
.z:         xor a
            ld de,DATA
            ld b,NDATA
            call r_load
            jp c,r_dead
            ld hl,(DATA)
            ld de,DATAID
            or a
            sbc hl,de
            jp nz,r_dead
            jp gen_sight

; ================================================================ a stage.  C = no ships left (or the demo has ended)
fly_stage:  ld hl,0
            ld (g_kills),hl
            ld (g_total),hl
            xor a
            ld (g_lost),a
            dec a
            ld (curseg),a
            ld a,(g_stage)
            ld e,a
            ld d,0
            ld hl,STAGES-1
            add hl,de
            ld a,(hl)
            push af
            ld hl,WINGS-1           ; who flies with us
            add hl,de
            ld a,(hl)
            ld (wing),a
            ld hl,SETS-1
            add hl,de
            ld a,(hl)
            call use_set
            call new_ship
            call waitfs
            ld a,(rest)
            ld (LATCH),a
            call cls
            ld hl,A_PANEL
            call panel
            ld hl,DEMOLEN
            ld (demot),hl
            pop af
            ld hl,demo              ; the demo starts further on
            bit 0,(hl)
            jr z,.seg
            ld a,(g_stage)
            ld e,a
            ld d,0
            ld hl,DEMOS-1
            add hl,de
            ld a,(hl)
.seg:       call seg_load
            call fly
            or a
            jr z,.next
            dec a
            jr z,.dead
            scf                     ; the demo is over
            ret
.next:      ld a,(nextseg)
            cp 255
            jr nz,.seg
            or a
            ret
.dead:      ld hl,g_lives
            dec (hl)
            scf
            ret z
            ld hl,g_lost
            inc (hl)
            ld hl,(kills0)
            ld (g_kills),hl
            ld hl,(total0)
            ld (g_total),hl
            ld a,255
            ld (curseg),a
            call new_ship
            ld hl,A_PANEL
            call panel
            ld hl,(A_CALLS+12)
            call radio
            ld a,45
            ld (newt),a
            ld a,75                 ; nothing hurts while the sign is up
            ld (invul),a
            ld a,(S_CHK)
            jp .seg

; Segment A: its sheet, and everybody in it alive again
seg_load:   ld hl,curseg
            cp (hl)
            jp z,.again
            ld c,(hl)
            ld (hl),a
            sub c                   ; 1: on from the one before
            ld (follow),a
            ld a,(hl)
            ld l,a
            ld h,0
            ld de,SEGU
            add hl,de
            xor a
.rd:        push af
            push hl
            call read_unit
            pop hl
            jr nc,.ok
            pop af
            jr .rd
.ok:        pop af
            ld de,SEG
            call buf_to
            ld a,(S_FLAGS)
            and 16
            call set_key
            ld a,(S_CHK)            ; a place to start again from?
            ld hl,curseg
            cp (hl)
            jr nz,.nc
            ld hl,(g_kills)
            ld (kills0),hl
            ld hl,(g_total)
            ld (total0),hl
.nc:        ld a,(S_FLAGS)          ; the same enemies as in the one before: they are counted, and if we came that way
            bit 3,a                 ;   they are as we left them
            jr z,.new
            ld a,(follow)
            dec a
            jr nz,.fresh
            ld h,a
            ld l,a
            jr .on
.new:       ld a,(S_NEN)
            ld e,a
            ld d,0
            ld hl,(g_total)
            add hl,de
            ld (g_total),hl
.fresh:     ld hl,objst
            ld de,objst+1
            ld bc,255
            ld (hl),0
            ldir
            ld a,(S_NEED)
            ld (need),a
            ld a,(S_NEN)
            or a
            jr z,.go
            ld b,a
            ld hl,S_ENE
            ld de,objhp+1
.hp:        ld a,(hl)
            ld (de),a
            inc hl
            inc hl
            inc hl
            inc de
            djnz .hp
            jr .go
.again:     ld a,(S_NEN)            ; round again: whoever is not the job comes back, the job keeps its wounds
            or a
            jr z,.go
            ld b,a
            ld ix,S_ENE
            ld hl,objst+1
.a:         bit 7,(ix+2)
            jr nz,.keep
            ld a,(hl)               ; (one more to hit)
            or a
            jr z,.al
            ld de,(g_total)
            inc de
            ld (g_total),de
.al:        ld (hl),0
            inc h
            ld a,(ix+0)
            ld (hl),a
            dec h
.keep:      ld de,3
            add ix,de
            inc hl
            djnz .a
.go:        ld hl,S_GRP
            ld de,grpdown
            ld bc,32
            ldir
            ld hl,0
.on:        ld (pic),hl
            xor a
            ld (endt),a
            ld (silv),a
            ld hl,balls
            ld de,balls+1
            ld bc,4*6-1
            ld (hl),a
            ldir
            ld a,(S_NEXT)
            ld (nextseg),a
            jp lane_now

; One segment.  A = 0 it is over: (nextseg)   1 shot down   2 the demo has ended, or somebody pressed fire
fly:        call ask
.frame:     call read_end
            jr nc,.good
            ld hl,errors
            inc (hl)
            call ask                ; a bad read: ask again
            jr .frame
.good:      call draw_objs
            call draw_shots
            call overlay
            call update             ; C = over, and A says how
            jr c,.over
            call ask
            call present
            call hud_show
            ld a,(pausing)
            or a
            call nz,pause
            jr .frame
.over:      push af
            call present
            pop af
            ret

; P: the picture waits; P or fire goes on
pause:      call snd_reset
            ld a,(rest)
            ld (LATCH),a
.w:         call waitfs
            call controls
            ld a,(pausing)
            or a
            jr nz,.w
            xor a
            ld (fields),a
            ret

; Ask the card for picture (pic) as seen from (lane).
ask:        ld de,(pic)
            ld a,(S_NV)
            ld b,a
            ld a,(lane)
            ld l,a
            ld h,0
.m:         add hl,de
            djnz .m
            ld de,(S_BASE)
            add hl,de
            ld a,(S_BASE+2)
            adc a,0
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
            ld hl,BUF               ; a hit shakes the picture: every other one goes up two rows
            ld a,(shake)
            or a
            jr z,.still
            dec a
            ld (shake),a
            and 1
            jr z,.still
            ld hl,BUF+(ROWS-1)*32   ; (the last row three times)
            ld de,BUF+ROWS*32
            ld bc,64
            ldir
            ld hl,BUF+64
.still:     ld (.from+1),hl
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
.calm:      ld hl,rest
            xor (hl)
            ld (LATCH),a
            exx
            ld b,a
            ld de,(stepb)
            exx
            ld (savesp),sp
.from:      ld sp,BUF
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
            jp z,.score
            dec a
            jr z,.shield
            dec a
            jr z,.wing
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
.wing:      ld a,(hudt)            ; every other time: ships left, or the wing
            and 4
            jr z,.ships
            ld a,(shield)           ; 15 bytes for each set of friends still to call
            cp 8
            ld a,(hudt)
            ld b,a
            ld a,(wing)
            jr nc,.wst
            bit 3,b                 ; (in trouble: they flash)
            jr z,.wst
            xor a
.wst:
            ld c,a
            add a,a
            add a,a
            add a,a
            add a,a
            sub c
            ld c,a
            ld b,0
            ld hl,WINGART
            add hl,bc
            ld de,BOTTOM+8*32+8
            ld a,3
.wr:        ld bc,5
            ldir
            ex de,hl
            ld c,27
            add hl,bc
            ex de,hl
            dec a
            jr nz,.wr
            ret
.ships:     ld a,(g_lives)          ; 8 rows of 2 bytes each
            add a,a
            add a,a
            add a,a
            add a,a
            ld c,a
            ld b,0
            ld hl,NUMART
            add hl,bc
            ld de,BOTTOM+2*32+15
            ld a,8
.sr:        ldi
            ldi
            ld c,30
            ex de,hl
            add hl,bc
            ex de,hl
            dec a
            jr nz,.sr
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
            include "front.asm"

; ---------------------------------------------------------------- data
rest:       db $09                  ; the latch at rest: graphics, the speaker's middle, the colour set
curset:     db 255
keymode:    db 255
fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
rdto:       dw 0
step:       dw 0
stepb:      dw 0
sfxp:       dw 0
sfxpri:     db 0
held:       db 0
pressed:    db 0
pausing:    db 0
pend:       db 0
idle:       dw 0
savesp:     dw 0
demo:       db 1
demot:      dw 0                    ; pictures the demo still has
pilot:      db 0                    ; 1: the demo pilot flies a real game (for tests and films)
godmode:    db 0                    ; 1: nothing hurts (for tests)
psrc:       dw 0
pdst:       dw 0
hheat:      ds 12
hshield:    ds 7
hscore:     ds 30
curseg:     db 255
follow:     db 0
nextseg:    db 0
need:       db 0                    ; targets that still must go
endt:       db 0                    ; the job is done: pictures until the next segment
kills0:     dw 0
total0:     dw 0
grpdown:    ds 32
            ; ---- cleared for each ship
vars:
pic:        dw 0
lane:       db 0
lat:        db 0                    ; across, 0-127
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
shake:      db 0
newt:       db 0                    ; pictures the new ship's sign stays
over:       db 0                    ; shot down (counts up)
pjob:       db 0
talk:       db 0
mstep:      db 0                    ; a message being set
mfrom:      dw 0
mto:        dw 0
hudt:       db 0
warn:       db 0
blink:      db 0
tgx:        db 0
tgy:        db 0
smart:      db 0                    ; Vixen: everything in sight is hit now
lockt:      db 0                    ; Fennec: pictures of easy aiming left
silv:       db 0                    ; Silver: who is hit hard
note:       dw 0                    ; words over the picture, and how much longer
notet:      db 0
cell:       db 0                    ; a shield cell: how long it has been there, where
cellx:      db 0
celly:      db 0
celld:      db 0                    ; which way it is thrown
balls:      ds 4*6                  ; time (0 none), from x, y, where the ship was, now x, y
varsend:
wing:       db 0                    ; bits 0-3: Vixen, Fennec, Corsac, Silver can still be called
ohdr:       ds 6
ofx:        db 0
bx:         db 0
by:         db 0
blasts:     db 0
sout:       dw 0                    ; making the player's list (front.asm)
chdr:       dw 0
ops:        db 0
scol:       db $FF                  ; $FF yellow, $AA green
scr:        dw 0
myline:     db 0
num:        dw 0
acc:        db 0
pct:        db 0
inhl:       dw 0
inat:       db 0
cellbuf:    ds 16
sights:     ds 16                   ; the 8 routines that draw the sight
signs:      db 0                    ; the sign that is ready at SIGNS
codeend:
            assert codeend <= GENBLIT
