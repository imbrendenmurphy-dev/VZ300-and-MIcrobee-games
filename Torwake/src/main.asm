; =====================================================================
;  TORWAKE: one painted land in two ages, streamed off the SD card as you walk.   VZ300/VZ200 + BennVenn SD loader with 128K
;
;  boot.asm loads this at $4000 (RAM bank 1).  What must run while the canvases are switched in is here; the game itself (game.asm)
;  and its drawings are at $9000, in the first upper bank.  view.asm: the land.  card.asm, load.asm: the card.  draw.asm: sprites.
;
;  $4000 engine   $6000 BUF, the picture being made   $7BD0 GENREAD   $7F00 stack   $8000 GENBLIT   $9000 game, drawings   $E800 what is solid   $F000 everybody
;  $F800 the file's pieces on the card      second upper bank (port $37 = 7): $C000, $E000 the canvases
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
COLL        equ $E800               ; 2K
ents        equ $F000               ; 2K

            org $4000
            dw IDENT
r_sdhc:     db 0
joyok:      db 0
            di
            im 1
            ld sp,STACK
            call snd_reset
            exx
            ld b,$19                ; the loading picture is still there, in the other colours: until the first film
            exx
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
            jr loadgame
.bad:       ld a,(rmode)
            inc a
            cp 2
            jr c,.try
            ld (rmode),a
            call gen_read
            jr loadgame
; a film is over (film.asm): everything above $6000 is to be made or fetched again
resume:     ld sp,STACK
            call snd_reset
            call gen_blit
            call gen_read
            ld a,255
            ld (ovcur),a
loadgame:   xor a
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
            rra
            jr nc,.no
            push bc                 ; a speaker tick after every second row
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
            ld a,(fan)
            or a
            ret z
            jp fanfare
pres:       ld a,(tunecur)
            or a
            call nz,TUNESEQ
            call snd
            ld a,12
            call tickpoll
            call panel_find
            ld a,15
            call tickpoll
            call pollfs             ; a sync that began a while ago is no good: the copy needs the whole blanking
            exx                     ; nothing else to do: four ticks in the time of one, and the notes come clean
            ld de,(stepf)
            exx
            ld l,0                  ; how many rounds
.wait:      call tickcode
            ld a,(fslast)           ; (a round is 250 T)
            ld a,(fslast)
            inc hl
            inc hl
.poll:      call pollfs
            jr nz,.edge
            ld a,(blp)              ; is there a blip, and has the last field begun, and its sync gone by?
            or a
            jr z,.wait
            ld a,(fields)
            or a
            jr z,.wait
            ld a,(fslast)
            or a
            jr z,.wait
            push hl
            call TUNEPLAY
            pop hl
            jr .poll
.edge:
            ld a,(fields)
            cp 2
            jr c,.wait
            ld (nfields),a
            ld a,l
            ld (rounds),a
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
            exx
            ld b,a
            add hl,de               ; (two units)
            ld a,h
            add a,a
            sbc a,a
            and c
            xor b
            ld (LATCH),a
            ld de,(stepb)
            exx
            ld (savesp),sp
            ld sp,BUF
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            exx
            ld de,(step)
            exx
            ld a,(pan_c)            ; one letter of the panel, while the blanking lasts
            inc a
            jr z,.nolet
            dec a
            ld de,(pan_at)
            call glyph
; What the tone was told of, against the time that really went by from sync to sync: the rest is put right in the next tick, or every
; note would skip in its wave at every picture, 25 times a second (it did, up to 1.2)
.nolet:     ld a,(nfields)
            ld b,a
            ld a,254-28*7              ; the ticks of GENBLIT
.f:         add a,53                ; a field: 565 units
            djnz .f
            ld hl,rounds
            sub (hl)                ; (a round counts two)
            ld hl,tktold
            sub (hl)
            ld (hl),0
            dec hl                  ; (tickn)
            ld b,(hl)
            sla b
            sla b
            sla b
            sla b
            sub b
            dec hl                  ; (tickac)
            sub (hl)
            call tickv
            xor a
            ld (tickn),a
            ret
; B units more were told
tell:       ld a,(tktold)
            add a,b
            ld (tktold),a
            ret

; What has changed on the panel?  -> (pan_c), (pan_at)
panel_find: ld a,(css)              ; other colours: all of it anew, letter by letter
            ld hl,pancss
            cp (hl)
            jr z,.same
            ld (hl),a
            ld hl,panhas
            ld b,32
.z:         ld (hl),$FF
            inc hl
            djnz .z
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
; held, pressed: 0 up, 1 down, 2 left, 3 right, 4 the spade, 5 the hourglass, 6 the scrap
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
            set 4,e
.k3:        ld a,($68FE)
            bit 4,a                 ; Q
            jr nz,.k3b
            set 0,e
.k3b:       bit 1,a                 ; W
            jr nz,.k3c
            set 6,e
.k3c:       bit 0,a                 ; T
            jr nz,.k4
            set 7,e
.k4:        ld a,($68FD)
            bit 4,a                 ; A
            jr nz,.k5
            set 1,e
.k5:        ld a,($68BF)
            bit 2,a                 ; RETURN
            jr nz,.k6
            set 5,e
.k6:        ld a,(joyok)
            or a
            jr z,.k7
            in a,($2C)              ; joystick 1 (active low)
            cpl
            and 15
            or e
            ld e,a
            in a,($2E)              ; fire from here only: $2C has both buttons in one
            cpl
            and 16
            or e
            ld e,a
            in a,($2D)              ; its second button: a tap is the hourglass, holding it the scrap
            cpl
            and 16
            ld hl,armtime
            jr z,.up
            ld a,(hl)
            cp 12
            jr nc,.k7
            inc (hl)
            cp 11
            jr nz,.k7
            set 6,e
            jr .k7
.up:        ld a,(hl)
            ld (hl),0
            or a
            jr z,.k7
            cp 12
            jr nc,.k7
            set 5,e
.k7:        ld a,(held)
            cpl
            and e
            ld (pressed),a
            rla                     ; T: the tune on or off
            jr nc,.k8
            ld a,(muson)
            xor 1
            ld (muson),a
.k8:        ld a,e
            ld (held),a
            ld a,(slot)             ; a test out of the hidden menu (ov_title: dev)?
            cp 3
            ret c
            jr z,.real
            ld a,(lifemax)          ; 4: its hearts never end
            ld (hlife),a
.real:      ld a,($68FB)            ; X: back to the menu
            and 2
            ret nz
            jp attract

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
            ld a,(tunecur)
            or a
            jr z,.ns
            ld hl,blp
            set 7,(hl)
            jr .no
.ns:        ld a,(muson)            ; with music: something found, and the chimes, are played
            or a
            jr z,.fx
            ld a,e
            cp 5
            ld a,F_FOUND
            jr z,.fan
            ld a,e
            sub 13
            cp 4
            jr nc,.fx
            add a,F_CHIMES
.fan:       ld (fan),a
            jr .no
.fx:
            ld a,(sfxp+1)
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
snd:        ld c,$21                ; the bits that may sound: the setting (ov_sound.asm), kept right here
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
            srl h
            rr l
            jr .set
.end:       ld (sfxp+1),a
.quiet:     ld hl,0
            ld c,0
.set:       ld (step),hl
            ex de,hl
            ld a,c                  ; nothing sounds: then nobody needs to keep time either (it is 1/12 of a picture's work)
            or a
            ld a,$C9                ; RET
            ld hl,$0918             ; JR over the tick
            jr z,.idle
            ld a,$E5                ; PUSH HL, and EXX / ADD HL,DE, as they were
            ld hl,$19D9
.idle:      ld (tickv),a
            ld (copyview.t1),hl
            ld (copyview.t2),hl
            push bc
            ld h,d
            ld l,e
            srl h
            rr l
            srl h
            rr l
            ld (stepf),hl           ; a quarter: where we only wait
            push hl
            srl h
            rr l
            ld b,h
            ld c,l
            ld h,d
            ld l,e
            or a
            sbc hl,bc
            ld (stepb),hl           ; seven eighths: two rows on to the screen
            srl b
            rr c
            pop de
            or a
            sbc hl,de
            ld (stepc),hl           ; five eighths: a row of the view
            add hl,bc
            ld (stepd),hl           ; a little more: one that goes round its own end
            ld de,(step)
            pop bc
            ld a,c
            push de
            exx
            pop de
            ld c,a
            exx
            ret
; ---------------------------------------------------------------- the music while we play (blip.asm, tools/tunes.py).  Which tune belongs here?  Between two areas of the land it waits until the one before has come to its end
tune_here:  ld a,(muson)
            or a
            jp z,tune_off
            ld a,(bon)
            or a
            ld a,TN_BOSS
            jr nz,tune_on
            ld a,(dung)
            or a
            jr z,.land
            add a,TN_EAR-1
            jr tune_on
.land:      ld a,(inside)
            or a
            jr z,.out
            ld a,(roomn)            ; a house or a cave, now or in the later ages
            sub NHOUSES+1
            cp 4
            ld a,(age)
            rra
            rra
            ld a,TN_HOUSE
            jr nc,.old
            inc a
.old:       ld b,a
            ld a,(roomn)
            sub NHOUSES+1
            cp 4
            ld a,b
            jr nc,tune_on
            add a,TN_CAVE-TN_HOUSE
            jr tune_on
.out:       ld a,(hx+1)             ; the river, and the giant beyond
            srl a
            cp 2
            jr c,.x
            ld a,2
.x:         ld e,a
            ld a,(hy+1)
            and 2
            jr z,.y
            ld a,3
.y:         add a,e
            ld e,a
            ld a,(age)
            add a,a
            add a,e
            ld e,a
            ld a,(age)
            add a,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,OVL+27
            add hl,de
            ld a,(hl)
; Tune A, unless it is on
tune_on:    ld hl,tunecur
            cp (hl)
            ret z
            ld b,a
            ld a,(hl)
            dec a
            cp TN_LAND
            jr nc,.go
            ld a,b
            dec a
            cp TN_LAND
            jr nc,.go
            ld a,(TUNETURN)
            or a
            ret z
.go:        ld a,b
            push af
            add a,NSONGS
            call songin
            ld a,(snd+1)            ; which outputs: the speaker's two lines, one for the note, one for the drum; the cassette output's one for both
            ld (TUNEHM),a
            ld b,a
            and $26
            ld (TUNETM),a
            ld a,b
            and 7
            ld (TUNEDM),a
            pop af
            ld (tunecur),a
            ret
tune_off:   xor a
            ld (tunecur),a
            ld (blp),a
            ret
tunecur:    db 0
blp:        db 0
muson:      db 1
fan:        db 0                    ; the short tune to play when the next picture is there
tuneno:     db 0                    ; (the tests ask the title for a tune here)
fclip:      db 0                    ; the film that runs or ran
fret:       db 0                    ; 1 it has ended   2 fire ended it
fslot:      db 0                    ; the book, while the opening runs
devpage:    db 0                    ; where the hidden test menu stood
devline:    db 0
devlife:    db 0

; 1 a step   2 the spade swings   3 it hits   4 something is beaten   5 found!   6 we are hurt   7 the age turns   8 a stone lands   9 the bell
sfxtab:     dw fx_step,fx_swing,fx_hit,fx_gone,fx_found,fx_hurt,fx_age,fx_stone,fx_bell,fx_spit,fx_break,fx_door,fx_c0,fx_c1,fx_c2,fx_c3,fx_found,fx_clank
fx_clank:   db 254,40,250,36,32,0      ; (the last in the table)
fx_c0:      db 151,151,150,151,151,150,151,151,150,151,0      ; the chimes: C, E, G, A, as in the lullaby
fx_c1:      db 191,191,190,191,191,190,191,191,190,191,0
fx_c2:      db 227,227,226,227,227,226,227,227,226,227,0
fx_c3:      db 254,254,253,254,254,253,254,254,253,254,0
fx_door:    db 30,24,40,0
fx_spit:    db 90,140,200,0
fx_break:   db 1,2,1,2,1,2,2,2,0
fx_step:    db 12,0
fx_swing:   db 150,190,0
fx_hit:     db 1,70,50,0
fx_gone:    db 90,120,70,150,60,0
fx_found:   db 100,100,126,126,150,150,200,200,200,200,0
fx_hurt:    db 1,40,1,30,1,22,0
fx_age:     db 40,60,50,75,62,94,78,117,97,146,121,182,151,227,0
fx_stone:   db 2,2,2,2,0
fx_bell:    db 220,221,220,176,177,176,147,148,147,148,0

            include "card.asm"
            include "load.asm"
            include "view.asm"
            include "draw.asm"
; Overlay A (0 the title, 1 the land, 2 to 6 the dungeons) to OVL, unless it is there.  Keeps BC, DE, HL
ov_load:    push hl
            push de
            push bc
            ld hl,ovcur
            cp (hl)
            jr z,.out
            ld (hl),a
            call tune_off
            call drop
.again:     ld a,(ovcur)
            ld l,a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,de               ; three units each
            ld de,OVERU
            add hl,de
            xor a
            ld de,OVL
            ld b,3
            call r_load
            jr c,.again
.out:       pop bc
            pop de
            pop hl
            ret
ovcur:      db 255
            include "../build/font.inc"
            include "../build/text.inc"
            include "tools.asm"

fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
pend:       db 0
rounds:     db 0
step:       dw 0
stepb:      dw 0
stepc:      dw 0
stepd:      dw 0
stepf:      dw 0
sfxp:       dw 0
sfxpri:     db 0
savesp:     dw 0
css:        db $10                  ; $10: the Grey Age's colours (and the loading picture's: src/boot.asm)
flash:      db 0
held:       db 0
pressed:    db 0
armtime:    db 0
pan_c:      db $FF
pan_at:     dw 0
pancss:     db 0
panwant:    ds 32
panhas:     ds 32,$FF
age:        db 0
camx:       dw 0                    ; the view's top left corner in the land; x is always even
camy:       dw 0
; left alone (spade.asm): each for eight pictures: bits 0 and 1 which way he looks, 2 his foot, 3 his eyes, 4 the throw
POSES:      db 8,0,2,2,3,3,8,4,4,4,4,0,16,16,16,16
engineend:
            assert engineend <= BUF

            org DATA
            dw IDENT
            include "game.asm"
            include "spade.asm"
            include "play.asm"
            include "dung.asm"
            include "save.asm"
            include "../build/music.inc"
            include "../build/art.inc"
phase:      dw phase
dataend:
            assert dataend <= COLL
