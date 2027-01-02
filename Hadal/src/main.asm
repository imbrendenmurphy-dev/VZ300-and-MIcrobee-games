; =====================================================================
;  HADAL: a side-scrolling shoot-'em-up whose scenery is a film off the SD card.   VZ300/VZ200 + BennVenn SD loader with 128K
;
;  The engine (card, speaker, showing a picture, sprites) is that of FOX FORCE FIVE and HIBERNAUT.  boot.asm loads this at $4000 (RAM bank 1).
;  $4000 engine   $6000 BUF: the picture being made, and what came with it ($6700)   $7F00 stack   $8000 GENBLIT
;  $9000 game, drawings, tunes   $E800 GENREAD   $EE00 the big enemies, unpacked   $F800 the file's pieces on the card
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
GENREAD     equ $E800               ; up to $ED20
BUF         equ $6000
BUFS        equ $D100               ; in a game two of them, 2K apart (what came with the picture stays at BUF+1792; reel.asm has this place while a film runs)
META        equ BUF+1792
DATA        equ $9000
LOWRAM      equ $7BD0               ; what changes (nought when a game starts), up to the stack's end
; $EE00, $EF00: the ray, packed, two drawings in turn
KEYMASK     equ $F300               ; 256 bytes each, made at the start
KEYDOTS     equ $F400
PAGES       equ $E300               ; five pages, and three from $F500: waves made ready.  (Loading the game goes over the first five; the last is silence then)
VROWS       equ 56
VOX         equ $F000               ; voice.asm, in a game
TALLP       equ $E100               ; tall.asm, in a game ($E000: seven rows too many of the second buffer)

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
            ld b,5                  ; (a card may need a moment after the DOS)
.first:     push bc
            call check_pattern
            pop bc
            jr z,.good
            djnz .first
            ld a,49
            jp dead
.good:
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
            ld a,50
            jp c,dead
            ld hl,(DATA)
            ld de,IDENT
            or a
            sbc hl,de
            ld a,51
            jp nz,dead
            jp game_start

; ================================================================ showing it
; 56 rows of 16 words, over in the blanking after a field sync; a tick after every 18 words (511 T)
gen_blit:   ld hl,GENBLIT
            ld de,VRAM
            ld bc,18*256            ; B words to the next tick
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
            djnz .no
            push de
            ex de,hl
            ld hl,tickcode
            ld bc,TICKLEN
            ldir
            ex de,hl
            pop de
            ld b,18
.no:        ld a,d
            cp HIGH(VRAM+VROWS*32)
            jr nz,.word
            ld (hl),$C3
            inc hl
            ld (hl),LOW(blit_ret)
            inc hl
            ld (hl),HIGH(blit_ret)
            ret
            assert (VROWS*32)&255 == 0

; Two pictures are made ahead of the screen: while one waits for its two fields to go by, the next is begun.  So a crowded picture may take longer than its
; own time, if those before it took less.  pollfs, which is called everywhere, shows the one that is ready as soon as the sync comes (flip).
; queue: the picture just made is to be shown; on with the other buffer.  present: the same, and not back before it is seen
queue:      call flush
            call prepare
            ld a,(double)
            or a
            ld a,(bufhi)
            jr z,setbuf
            xor 8
; the picture is made at page A from now on
setbuf:     ld (bufhi),a
            ld (spr_go.buf+1),a
            ld (shots_draw.buf+1),a
            ld h,a
            ld l,0
            ld (bufat),hl
            add a,7
            ld (read_sector.meta+1),a
            ret
prepare:    ld hl,css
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
            and $10
            ld (cssnow),a
            call snd
            xor a
            ld (busy),a
            call panel_find
            ld a,(pan_c)            ; where the letter is in the font: by the time it is drawn the colours may be the next picture's
            ld l,a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            ld a,(css)
            or a
            ld de,font
            jr z,.f
            ld de,font2
.f:         add hl,de
            ld (pan_g),hl
            ld hl,(bufat)
            ld (readyat),hl
            ld a,1
            ld (ready),a
            ld a,4
            jp tickpoll
; two pictures ahead (while there is a game), or one after the other in BUF (films)
twice:      ld a,1
            ld (double),a
            ld a,HIGH(BUFS)
            jr setbuf
single:     ld a,(double)
            or a
            ret z
            call flush
            xor a
            ld (double),a
            ld a,HIGH(BUF)
            jr setbuf
present:    call flush
            call prepare
flush:      ld a,(ready)
            or a
            ret z
.round:     ld l,3
.wait:      call pollfs
            dec l
            jr nz,.wait
            call tickcode
            ld l,3
.pad:       dec l
            jr nz,.pad
            ld a,(ready)
            or a
            jr nz,.round
            ret
; at a sync, two fields or more after the last one (from pollfs: keeps HL and DE; NZ)
flip:       push hl
            push de
            xor a
            ld (ready),a
            ld a,(fields)
            ld (nfields),a
            xor a
            ld (fields),a
            exx                     ; the new note from here on
            ld de,(step)
            ld a,d
            or e
            jr nz,.on
            ld h,a                  ; silence is a wave that stands still at its start
            ld l,a
.on:        ld a,(page)
            ld (curp),a
            ld b,a
            ld c,h
            ld a,(bc)
            ld (LATCH),a
            exx
            ld (savesp),sp
            ld sp,(readyat)
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            ld hl,(step2)           ; its second half, for the sync after this one (pollfs)
            ld (half),hl
            ld a,(page2)
            ld (halfp),a
            ld a,(pan_c)            ; one letter of the panel, while the blanking lasts
            inc a
            jr z,.none
            ld de,(pan_at)
            ld hl,(pan_g)
            call glyph.draw
.none:      pop de
            pop hl
            or 1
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
            ld a,1
            ld (pannew),a
.same:      ld a,(pannew)           ; (nothing has been written there since all of it was shown)
            or a
            jr z,.none
            call tickcode
            ld hl,panwant
            ld de,panhas
            ld b,32
.l:         ld a,(de)
            cp (hl)
            jr nz,.this
            inc hl
            inc de
            djnz .l
            xor a
            ld (pannew),a
.none:      ld a,$FF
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

dead:       push af                 ; the card has gone: says so, and where (1 the first test, 2 loading the game, 3 it is not the one this belongs to), and with which read loop
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,511
            ld (hl),$80
            ldir
            ld hl,s_dead
            ld de,VRAM+32*6
            ld bc,32
            ldir
            pop af
            ld (VRAM+32*8+14),a
            ld a,(rmode)
            add a,48
            ld (VRAM+32*8+17),a
            xor a
            ld (LATCH),a
            jr $

; ================================================================ keys and joystick 1
; held, pressed: 0 up, 1 down, 2 left, 3 right, 4 fire, 5 second button, 6 pause, 7 the tune
controls:   ld e,0
            ld a,($68EF)
            bit 5,a                 ; M
            jr nz,.k1
            set 2,e
.k1:        bit 3,a                 ; ,
            jr nz,.k2
            set 3,e
.k2:        call rt
            ld a,($68EF)
            bit 4,a                 ; SPACE
            jr nz,.k3
            set 4,e
.k3:        ld a,($68BF)
            bit 2,a                 ; RETURN
            jr nz,.r1
            set 4,e
.r1:        bit 4,a                 ; P
            jr nz,.r2
            set 6,e
.r2:        call rt
            ld a,($68FE)
            bit 4,a                 ; Q
            jr nz,.k3b
            set 0,e
.k3b:       bit 0,a                 ; T
            jr nz,.k4
            set 7,e
.k4:
            ld a,($68FD)
            bit 4,a                 ; A
            jr nz,.k5
            set 1,e
.k5:        bit 1,a                 ; S
            jr nz,.k6
            set 5,e
.k6:        call rt
            ld a,(joyok)
            or a
            jr z,.k7
            in a,($2C)              ; joystick 1 (active low)
            cpl
            ld c,a
            and 15
            or e
            ld e,a
            in a,($2E)
            cpl
            or c
            and 16
            or e
            ld e,a
            in a,($2D)              ; its second button: the sonar
            cpl
            and 16
            add a,a
            or e
            ld e,a
.k7:        call rt
            ld a,(held)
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
            ret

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

; ================================================================ sound: every picture brings its pitch and its wave (tools/score.py); the ticks in card.asm play them
snd_reset:  ld hl,$F700             ; (silence, and still the page of text: LOADING stays to be read)
            ld bc,$0800
.l:         ld (hl),c
            inc l
            djnz .l
            exx
            ld b,$F7
            ld de,0
            ld h,d
            ld l,e
            exx
            ret
sfx:        push hl
            push de
            ld e,a
            call looking
            ld a,(sfxp+1)
            or a
            jr z,.go
            ld a,(sfxpri)
            cp F_SHOT               ; the gun's crack is over after two pictures: what it hit may be heard then
            jr nz,.r
            ld a,(sfxp)
            sub LOW(fx_shot)
            and 4
            jr nz,.go
            ld a,F_SHOT
.r:         call .rank              ; which of the two matters more?
            ld d,a
            ld a,e
            call .rank
            cp d
            jr c,.no
.go:        ld a,e
            ld (sfxpri),a
            ld hl,sfxtab-2
            cp F_GONE
            jr nz,.one
            ld a,(fxn)              ; no two wrecks alike
            inc a
            ld (fxn),a
            and 3
            ld hl,fx_gones
.one:       add a,a
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (sfxp),de
            ld a,r                  ; and a little higher or lower each time
            and 1
            ld (fxoff),a
.no:        pop de
            pop hl
            ret
.rank:      ld hl,fxrank
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            ret
; What is to be heard: from the next sync on (step), (page); from the one after it (step2), (page2); after that nothing, until there is a new picture (pollfs)
snd:        ld hl,(sfxp)
            ld a,h
            or a
            jp z,.music
            ld a,(hl)
            inc hl
            ld (sfxp),hl
            or a
            jp z,.end
            ld c,a
            ld a,(sfxpri)
            cp F_SHOT
            ld a,c
            jr z,.gun
            push hl                 ; two bytes a picture, one for each half: the wave in the top three bits, the pitch in the others
            call .fx
            ld (step),de
            ld (page),a
            pop hl
            ld c,(hl)
            inc hl
            ld (sfxp),hl
            call .fx
            ld (step2),de
            ld (page2),a
            ret
.fx:        ld a,c
            and 31
            jr z,.p
            ld hl,fxoff
            add a,(hl)
.p:         ld hl,FXP
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,c
            rlca
            rlca
            rlca
            and 7
            jr z,.w                 ; square
            cp 3
            jr c,.n
            cp 7
            jr c,.w                 ; round
.n:         ld b,5                  ; noise goes 32 times slower
.s:         srl d
            rr e
            djnz .s
.w:         push de
            call wave
            pop de
            ret
; The gun, at full loudness and over the sea: a crack of noise, then a square note that dives to a thump.  Two bytes a picture, one for each half: 1 the crack, else a pitch, 27 Hz each
.gun:       ld c,(hl)
            inc hl
            ld (sfxp),hl
            push bc
            ld h,a
            ld l,0
            ld (step),hl
            call .gunw
            ld (page),a
            pop bc
            ld h,c
            ld l,0
            ld (step2),hl
            call .gunw
            ld (page2),a
            ret
.gunw:      dec h
            ld a,WV_NOISE
            jp z,wave
            ld a,WV_SQ
            jp wave
.end:       ld (sfxp+1),a
.music:     ld a,(M_PITCH)
            call .pitch
            ld (step),de
            ld a,(M_PITCH2)
            call .pitch
            ld (step2),de
            ld a,(M_WAVE)
            call wave
            ld (page),a
            ld a,(M_WAVE)
            rrca
            rrca
            rrca
            rrca
            call wave
            ld (page2),a
            ret
.pitch:     ld e,a
            ld a,(paused)
            xor 1
            ld hl,muson
            and (hl)
            jr z,.none
            ld a,e
.none:      ld l,a
            ld h,0
            add hl,hl
            ld de,PITCH
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ret
; Wave A (its low three bits) in the colours of (cssnow), as latch bytes: A = the page.  There are eight; made at their first use, 16 times 512 T, and kept
wave:       and 7
            ld c,a
            call tickcode
            ld a,(cssnow)
            or c
            ld c,a                  ; its tag: which, and the colours
            ld hl,tags
            ld de,pages-tags
            ld b,8
.l:         ld a,(hl)
            cp c
            jr z,.have
            inc hl
            djnz .l
.next:      ld hl,pagen             ; the oldest page, but none that is heard now or about to be
            ld a,(hl)
            inc a
            and 7
            ld (hl),a
            ld e,a
            ld d,0
            ld hl,pages
            add hl,de
            ld a,(hl)
            ld hl,page
            cp (hl)
            jr z,.next
            ld hl,halfp
            cp (hl)
            jr z,.next
            ld hl,curp
            cp (hl)
            jr z,.next
            ld hl,tags
            add hl,de
            ld (hl),c
            ld d,a
            push de
            ld a,c
            and 7
            call wave_make
            pop de
            ld a,d
            ret
.have:      add hl,de
            ld a,(hl)
            ret
; Wave A into page D
wave_make:  ld b,a
            ld a,(cssnow)
            ld c,a
            ld h,b
            ld l,0
            srl h
            rr l
            srl h
            rr l
            push de
            ld de,WAVES0
            add hl,de               ; its 64 bytes
            pop de
            ld a,c
            or a
            ld a,HIGH(WTAB)
            jr z,.c
            add a,4
.c:         ld (.t1+1),a
            ld (.t2+1),a
            ld (.t3+1),a
            ld (.t4+1),a
            ld (.sp+1),sp
            ld sp,hl
            ld h,d
            ld d,a
            ld l,0
.l:         pop bc
            ld e,c
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
.t1:        ld d,0
            ld e,b
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
.t2:        ld d,0
            pop bc
            ld e,c
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
.t3:        ld d,0
            ld e,b
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
            inc d
            ld a,(de)
            ld (hl),a
            inc l
.t4:        ld d,0
            exx
            add hl,de
            ld c,h
            ld a,(bc)
            ld (LATCH),a
            exx
            ld a,(LATCH)
            rlca
            jr nc,.sync
            ds 6
.goon:
            ld a,l
            or a
            jp nz,.l
.sp:        ld sp,0
            ret
.sync:      ld (sprat),sp
            ld sp,(.sp+1)
            call pollfs
            ld sp,(sprat)
            jr .goon
rt:         ret                     ; (while a film with its own sound runs: a jump to its look at the speaker, reel.asm)
            ds 2
muson:      db 1
paused:     db 0
page:       db $F7                  ; the new note's two halves
page2:      db $F7
step2:      dw 0
half:       dw 0                    ; the second half of what is being heard
halfp:      db $F7
curp:       db $F7                  ; the page that is being heard
s_dead:     include "../build/dead.inc"
pages:      db HIGH(PAGES),HIGH(PAGES)+1,HIGH(PAGES)+2,HIGH(PAGES)+3,HIGH(PAGES)+4,$F5,$F6,$F7
pagen:      db 0
busy:       db 0                    ; how many things were drawn on this picture
tags:       db 255,255,255,255,255,255,255,255
cssnow:     db 0

F_SHOT      equ 1
F_HIT       equ 2
F_GONE      equ 3
F_HURT      equ 4
F_BOOM      equ 5
F_SPIT      equ 6
F_SNAP      equ 7
F_WARN      equ 8
F_START     equ 9
F_GLANCE    equ 10
F_BEAT      equ 11
F_POD       equ 12
F_PING      equ 13
F_BHIT      equ 14
F_FOE       equ 15
F_TICK      equ 16
F_FOUND     equ 17
F_SONG      equ 18
F_CHIME     equ 19
F_VOICE     equ 21                  ; (voice.asm)
fx_shot:    db 1,26,16,9,0,0,0,0     ; the gun, by how good it is: deeper and longer
            db 1,24,15,9,6,4,0,0
            db 1,1,21,12,7,3,0,0
            include "../build/fx.inc"     ; (tools/score.py)
fxn:        db 0
fxoff:      db 0

            include "card.asm"
            include "load.asm"
            include "draw.asm"
tickpoll:   push bc                 ; (A = the time, as for tickv)
            push af
            call pollfs
            pop af
            pop bc
            jp tickv
            include "../build/font.inc"

fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
pend:       db 0
step:       dw 0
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
pannew:     db 1
panwant:    ds 32
panhas:     ds 32,$FF
bufat:      dw BUF                  ; the picture being made (a row further down if it shakes)
bufhi:      db HIGH(BUF)
ready:      db 0                    ; one is waiting to be shown,
readyat:    dw BUF                  ; this one
double:     db 0
pan_g:      dw 0
            include "../build/pitch.inc"
WAVES0:     include "../build/waves0.inc"
            ds (256-($&255))&255
WTAB:       include "../build/wtab.inc"
            include "more.asm"
engineend:
            assert engineend <= BUF

            org LOWRAM
            include "vars.asm"
            assert $ <= $7EE0
            org DATA
            dw IDENT
            include "game.asm"
            include "reel.asm"
            include "../build/data.inc"
phase:      dw phase
dataend:
            assert dataend <= SRING
GAMEP       equ SRING
            org GAMEP
            include "hidden.asm"
gamepend:   assert gamepend <= BUFS-256          ; ($D000: what is read and not wanted)
            org TALLP
            include "tall.asm"
tallend:    assert tallend <= PAGES
            org VOX
            include "voice.asm"
voxend:     assert voxend <= VOX+768
