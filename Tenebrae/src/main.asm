; =====================================================================
;  HIBERNAUT: a frozen ark, streamed off the SD card as you run, jump and fall through it.   VZ300/VZ200 + BennVenn SD loader with 128K
;
;  The engine is TORWAKE's.  boot.asm loads this at $4000 (RAM bank 1).  What must run while the canvases are switched in is here; the game
;  (game.asm) is at $9000, in the first upper bank.  view.asm: the land.  card.asm, load.asm: the card.  draw.asm: sprites.
;
;  $4000 engine   $6000 BUF, the picture being made   $7BD0 GENREAD   $7F00 stack   $8000 GENBLIT   $9000 game   $B800 drawings, cold or warm   $E000 what is solid
;  $F000 everybody   $F800 the file's pieces on the card      second upper bank (port $37 = 7): $C000, $E000 the canvases
; =====================================================================
            include "../build/const.inc"
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
VARS        equ $7B88
r_lba       equ VARS+52             ; (as in boot.asm, which has just used them)
r_sub       equ VARS+57
r_last      equ VARS+58
r_n         equ VARS+60
r_sect      equ VARS+61
STACK       equ $7FF0
GENBLIT     equ $8000
GENREAD     equ $7BD0               ; up to $7EE1
BUF         equ $6000
DATA        equ $9000
COLL        equ $E000               ; 4K
ents        equ $F000
BLADES      equ $F100               ; what she fights with, 1.75K (the list of the file's pieces begins at $F800)

            org $4000
            dw IDENT
r_sdhc:     db 0
joyok:      db 0
            di
            im 1
            ld sp,STACK
            call snd_reset
            call gen_blit
            ld a,2                  ; the fastest read loop that works
            ld (rmode),a
            call gen_read
            call check_pattern
            jp nz,dead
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
.found:     xor a
            ld hl,DATAU
            ld de,DATA
            ld b,NDATA
            call r_load
            jp c,dead
            ld hl,(DATA)
            ld de,IDENT
            or a
            sbc hl,de
            jp nz,dead
            jp game_start

; ================================================================ showing it
; 56 rows of 16 words, over in the blanking after a field sync
gen_blit:   ld hl,GENBLIT
            ld de,VRAM
            ld b,VROWS
.row:       ld c,16
.word:      ld (hl),$E1             ; POP HL
            inc hl
            ld (hl),$22             ; LD (nn),HL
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

; Show BUF in the colours of (css), two fields or more after the last one
present:    call pres
            ld a,(musong)           ; does the next picture have a blip?  It is known this early so that prefetch can leave it time
            or a
            ret z
            ld a,(muson)
            or a
            ret z
            jp TUNESEQ
pres:       call snd
            ld a,24
            call tickpoll
            call panel_find
            ld a,15
            call tickpoll
            xor a
            ld (slack),a
            call pollfs             ; a sync that began a while ago is no good: the copy needs the whole blanking
            ld l,16
.wait:      call pollfs
            jr nz,.edge
            ld a,(blp)              ; is there a blip, and has the last field begun, and its sync gone by?
            or a
            jr z,.idle
            ld a,(fields)
            or a
            jr z,.idle
            ld a,(fslast)
            or a
            jr z,.idle
            push hl
            ld a,(snd_m)            ; (into the player, which came off the card with the tune)
            ld (BP_M),a
            ld a,(snd_a)
            ld (BP_A),a
            ld a,(snd_b)
            ld (BP_B),a
            call TUNEPLAY
            pop hl
            call pollfs
            jr nz,.edge
            ld a,(slack)            ; (that time was to spare as well)
            add a,18
            ld (slack),a
            jr .wait
.idle:      dec l
            jr nz,.wait
            call tickcode
            ld hl,slack             ; how much time was left over, about 2,000 T each
            inc (hl)
            ld l,16
            jr .wait
.edge:      ld a,(fields)
            cp 2
            jr c,.wait
            ld (nfields),a
            xor a
            ld (fields),a
            ld hl,css
            ld a,(flash)            ; hurt, or between two ages: the other four colours for a moment
            or a
            jr z,.calm
            dec a
            ld (flash),a
            and 2
            rlca
            rlca
            rlca
.calm:      xor (hl)
            or $09
            exx                     ; (with the speaker as it stands)
            ld b,a
            ld a,h
            add a,a
            sbc a,a
            and c
            xor b
            ld (LATCH),a
            ld de,(stepb)
            exx
            ld (savesp),sp
            ld sp,(bufat)
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            exx
            ld de,(step)
            exx
            ld a,(pan_c)            ; one letter of the panel, while the blanking lasts
            inc a
            ret z
            dec a
            ld de,(pan_at)
            jp glyph

; What has changed on the panel?  -> (pan_c), (pan_at)
panel_find: ld a,(css)              ; other colours: all of it anew, letter by letter
            ld hl,pancss
            cp (hl)
            jr z,.may
            ld (hl),a
            ld hl,panhas
            ld b,32
.z:         ld (hl),$FF
            inc hl
            djnz .z
            jr .same
.may:       ld a,(pandirt)
            or a
            ret z
.same:      ld hl,panwant
            ld de,panhas
            ld b,32
.l:         ld a,(de)
            cp (hl)
            jr nz,.this
            inc hl
            inc de
            djnz .l
            ld a,$FF
            ld (pan_c),a
            xor a
            ld (pandirt),a
            ret
.this:      ld a,(hl)
            ld (de),a
            ld (pan_c),a
            ld a,32
            sub b
            ld l,a
            ld h,0
            ld de,VRAM+58*32
            add hl,de
            ld (pan_at),hl
            ret

waitfs:     call pollfs
            jr z,waitfs
            ret

dead:       ld hl,VRAM              ; the card has gone, or the file is not the one this belongs to: stripes
            ld bc,2048
.l:         ld (hl),$0F
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            jr $

; ================================================================ keys and joystick 1
; held, pressed: 0 up, 1 down, 2 left, 3 right, 4 fire, 5 jump, 6 the next weapon, 7 the map
controls:   ld e,0
            ld a,($68EF)
            bit 5,a                 ; M
            jr nz,.k1
            set 2,e
.k1:        bit 3,a                 ; ,
            jr nz,.k2
            set 3,e
.k2:        bit 4,a                 ; SPACE
            jr nz,.k3
            set 5,e
.k3:        ld a,($68FE)
            bit 4,a                 ; Q
            jr nz,.k3b
            set 0,e
.k3b:       bit 1,a                 ; W: her other weapon
            jr nz,.kw
            set 6,e
.kw:        bit 3,a                 ; E
            jr nz,.k4
            set 7,e
.k4:        ld a,($68FD)
            bit 4,a                 ; A
            jr nz,.k5
            set 1,e
.k5:        bit 1,a                 ; S
            jr nz,.k6
            set 4,e
.k6:        ld a,(joyok)
            or a
            jr z,.k7
            in a,($2C)              ; joystick 1 (active low)
            cpl
            and 15
            or e
            ld e,a
            in a,($2E)
            cpl
            and 16                  ; (not $2C's as well: there both buttons are the same bit, and a jump would strike)
            or e
            ld e,a
            in a,($2D)              ; its second button: jump
            cpl
            and 16
            add a,a
            or e
            ld e,a
.k7:        ld a,($68FE)            ; T: the tune, on or off
            cpl
            and 1
            ld hl,keyt
            cp (hl)
            ld (hl),a
            jr z,.k8
            jr c,.k8
            ld hl,tuneoff
            xor (hl)
            ld (hl),a
            xor 1
            ld (muson),a
.k8:        ld a,(held)
            cpl
            and e
            ld (pressed),a
            ld a,e
            ld (held),a
            ld a,(testing)          ; R: back to the test room
            or a
            ret z
            ld a,($68FE)
            and 32
            ret nz
            jp back_there

; Is there a joystick interface?  (FOX FORCE FIVE's test: without one its ports may read as anything.)
joytest:    ld a,(joyok)
            or a
            ret nz
            ld bc,$001F
.l:         in a,($2C)
            and c
            ld c,a
            in a,($2E)
            or 15
            and c
            ld c,a
            djnz .l
            cp $1F
            ret nz
            ld (joyok),a
            ret

; ================================================================ sound: one note a picture; the ticks in card.asm play it
snd_reset:  exx
            ld b,$09
            ld c,0
            ld de,0
            ld h,d
            ld l,e
            exx
            ret
sfx:        push hl
            push de
            ld e,a
            dec a                   ; a step is a blip, too
            jr nz,.ns
            ld a,(musong)
            or a
            jr z,.ns
            ld a,(muson)
            or a
            jr z,.ns
            ld hl,blp
            set 7,(hl)
            jr .no
.ns:            ld a,(sfxp+1)
            or a
            jr z,.go
            ld a,(sfxpri)
            cp e
            jr z,.go
            jr nc,.no
.go:        ld a,e
            ld (sfxpri),a
            add a,a
            ld e,a
            ld d,0
            ld hl,sfxtab-2
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (sfxp),de
.no:        pop de
            pop hl
            ret
snd:        ld a,(snd_m)
            ld c,a
            ld hl,(sfxp)
            ld a,h
            or a
            jr z,.quiet
            ld a,(hl)
            inc hl
            ld (sfxp),hl
            or a
            jr z,.end
            cp 3
            jr nc,.tone
            dec a                   ; 1 a random low note, 2 a lower one
            jr nz,.low
            ld a,r
            and 63
            add a,60
            jr .tone
.low:       ld a,r
            and 31
            add a,18
.tone:      ld h,a
            ld l,0
            srl h
            rr l
            srl h
            rr l
            jr .set
.end:       ld (sfxp+1),a
.quiet:     ld de,tickeven.quiet
            ld (tickeven+1),de
            ld hl,0
            ld c,0
            ld a,$C9                ; nothing sounds: no time for ticks, then
            jr .gate
.set:       xor a                   ; an effect: the tune is quiet meanwhile
            ld (blp),a
            ld de,tickeven.loud
            ld (tickeven+1),de
            ld a,$E5
.gate:      ld (tickv),a
            ld (step),hl
            ex de,hl
            ld h,d
            ld l,e
            srl h
            rr l
            srl h
            rr l
            srl h
            rr l
            push bc
            push hl                 ; the view's copy: 11 eighths, its ticks are further apart
            push hl
            add hl,hl
            pop bc
            add hl,bc
            add hl,de
            ld (stepc),hl
            pop hl
            pop bc
            ld a,e                  ; seven eighths of it, for the copy's quicker ticks
            sub l
            ld l,a
            ld a,d
            sbc a,h
            ld h,a
            ld (stepb),hl
            ld a,c
            push de
            exx
            pop de
            ld c,a
            exx
            ret
; ---------------------------------------------------------------- the music while we play (blip.asm, tools/tunes.py).  HIBERNAUT 1.1's
; Tune A from now on (0 none), unless it is playing already: a sector, its player and all.  Keeps BC, DE, HL
set_song:   push hl
            ld hl,musong
            cp (hl)
            jr z,.out
            ld (hl),a
            ld l,a
            xor a
            ld (blp),a
            ld a,l
            or a
            jr z,.out
            push de
            push bc
            push af
            call drop
.again:     pop af
            push af
            ld l,a
            ld h,0
            ld de,TUNES-1
            add hl,de
            xor a
            call read_begin
            ld hl,TUNESEQ
            ld de,0
            call read_sector
            push af
            call read_stop
            pop af
            jr c,.again
            pop af
            pop bc
            pop de
.out:       pop hl
            ret
sndout:     db 0                    ; where the sound goes: 0 the speaker, 1 the tape socket, 2 both
snd_m:      db $21                  ; the bits of the latch that means (set_out)
snd_a:      db $20                  ; one voice's, when the tune plays two
snd_b:      db $01
muson:      db 0                    ; (no tune in the look test, or the title)
musong:     db 0
blp:        db 0                    ; what sounds in this picture: see blip.asm
keyt:       db 0

F_STEP      equ 1
F_SHOT      equ 2
F_HIT       equ 3
F_GONE      equ 4
F_FOUND     equ 5
F_HURT      equ 6
F_JUMP      equ 7
F_CURL      equ 8
F_BOOM      equ 9
F_LAND      equ 10
F_SPLASH    equ 11
F_CRACKLE   equ 12
F_THAW      equ 13
F_CRADLE    equ 14
F_GLANCE    equ 15
F_PIKE      equ 16
F_CHAIN     equ 17
F_WAX       equ 18
F_LEVEL     equ 19
F_SING      equ 20
F_ORGAN     equ 21
F_FLAME     equ 22
F_WING      equ 1                   ; (as faint as a step)
F_MOTH      equ 23
F_OWL       equ 24
F_CUCKOO    equ 25
F_WIND      equ 26
sfxtab:     dw fx_step,fx_shot,fx_hit,fx_gone,fx_found,fx_hurt,fx_jump,fx_curl,fx_boom,fx_land,fx_splash,fx_crackle,fx_thaw,fx_cradle,fx_glance,fx_pike,fx_chain,fx_wax,fx_level,fx_sing,fx_organ,fx_flame,fx_moth,fx_owl,fx_cuckoo,fx_wind
fx_step:    db 14,0
fx_shot:    db 1,130,1,170,1,0
fx_hit:     db 1,90,60,0
fx_gone:    db 1,150,1,110,70,40,0
fx_found:   db 98,98,124,124,147,147,196,196,147,196,196,248,248,248,0
fx_hurt:    db 1,60,1,44,1,30,20,0
fx_jump:    db 62,78,98,0
fx_curl:    db 120,90,0
fx_boom:    db 1,1,2,1,2,2,2,2,2,0
fx_land:    db 24,0
fx_splash:  db 1,1,60,40,0
fx_crackle: db 98,49,98,49,98,49,97,48,97,48,96,48,0
fx_thaw:    db 30,34,38,43,48,54,60,68,76,86,96,108,120,136,152,172,192,216,240,248,0
fx_cradle:  db 98,147,196,147,196,0
fx_glance:  db 250,200,0
fx_pike:    db 200,1,230,250,0
fx_chain:   db 40,48,1,56,1,80,60,1,0
fx_wax:     db 196,248,0
fx_level:   db 98,124,147,196,124,147,196,248,147,196,248,248,248,0
fx_sing:    db 147,147,139,139,131,131,0
fx_organ:   db 49,49,58,58,41,41,37,37,37,0
fx_moth:    db 150,180,150,200,230,250,0
fx_owl:     db 74,74,70,0
fx_cuckoo:  db 186,186,186,186,148,148,148,148,148,0
fx_wind:    db 200,1,170,1,200,1,170,1,200,1,170,1,0
fx_flame:   db 1,2,1,1,2,1,2,1,2,2,0

            include "card.asm"
            include "load.asm"
            include "view.asm"
            include "draw.asm"
            include "arms.asm"
            include "moth.asm"
            include "../build/font.inc"

fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
pend:       db 0
step:       dw 0
stepb:      dw 0
stepc:      dw 0
sfxp:       dw 0
sfxpri:     db 0
savesp:     dw 0
css:        db 0                    ; $10: the colours of the cold
flash:      db 0
held:       db 0
pressed:    db 0
pan_c:      db $FF
pan_at:     dw 0
pancss:     db 0
slack:      db 0
bufat:      dw BUF                  ; what present shows
pandirt:    db 1                    ; the panel may have changed
panwant:    ds 32
panhas:     ds 32,$FF
warm:       db 0                    ; which ark this is: 0 cold, 1 warm
camx:       dw 0                    ; the view's top left corner in the land; x is always even
camy:       dw 0
camdx:      db 0                    ; how the view moved last: what comes next lies that way
camdy:      db 0
            include "../build/engine.inc"
engineend:
            assert engineend <= CASTCODE   ; from there to BUF: how those think who live in this wing

            org DATA
            dw IDENT
            include "game.asm"
            include "hound.asm"

            include "../build/data.inc"
phase:      dw phase
dataend:
hintbuf     equ dataend             ; 224 bytes: a hint's band, drawn
nearl       equ hintbuf+224         ; everybody near the view
POSE        equ nearl+2*ENTS        ; the pose she is in
HSLEEP      equ POSE+5+POSEN        ; the hound asleep
            assert HSLEEP+HSLEEPN <= ART
