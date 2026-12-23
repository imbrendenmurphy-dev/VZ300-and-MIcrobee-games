; =====================================================================
;  V-MAX - a hover race on pictures streamed from the SD card.
;  VZ300/VZ200 + BennVenn SD loader.  25 pictures a second.
;  core.asm (made by build.py from ../src/tilt.asm) reads the card, leans
;  the picture and copies it to the screen.  draw.asm draws the craft.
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
STACK       equ $9BF0
GENBLIT     equ $9C00
GENREAD     equ $AB40
BUF         equ $B100
SECBUF      equ $BC00
DATA        equ $C000           ; 10K of sprites and tables from the track's file
NDATA       equ 5               ; units of it
extents     equ $7800           ; the files' pieces, 6 bytes each, one list after another: 341 in all
EXTTOP      equ $8000
NTRACKS     equ 15
NFILES      equ 17              ; and the pilots' pages, and the films
NROUNDS     equ 5               ; in a championship
leantab     equ $BBF0           ; 528 bytes, over SECBUF once the files are mapped
rivals      equ SECBUF+512      ; NRIV x 16 bytes, all in one page
points      equ rivals+224     ; 6: the five rivals, then the player
gained      equ points+6        ; 6: in the last race
listed      equ gained+6        ; 6: already on the standings page
STRIP       equ 146
PAD         equ 18
TOPROW      equ 7
ROWS        equ 57
BLITLEN     equ 3+ROWS*4+11
EXT         equ $E800           ; 4K: records, the time trial, power, the championship (extra.asm)
FE          equ $C800           ; 4K of title and standings code (fe.asm), over the rivals' sprites
HDR         equ 36              ; units before the first picture
UCREW       equ 11              ; unit of crew.asm; then 4 of sprites for each of the 6 pilots
CREW        equ $4000           ; the loader's second 10K: crew.asm, and the pilot's sprites
C_PLAYER    equ CREW
C_DRIVE     equ CREW+3
C_GRID      equ CREW+6
C_OVER      equ CREW+9
C_PILOT     equ CREW+12
C_CARD      equ CREW+15
C_THINK     equ CREW+18
C_RIVAL     equ CREW+21
C_START     equ CREW+24
C_NAMES     equ CREW+27
C_ART       equ CREW+30
C_NEW       equ CREW+33
C_FILM      equ CREW+36
C_BACK      equ CREW+39
FILMORG     equ $D800           ; 2K: film.asm
LAPS        equ 3
NRIV        equ 5
VMAX        equ $300            ; pictures x 256 per step: 432 km/h
VBOOST      equ $3C0
WALL        equ 45
; rival record, 16 bytes
RF          equ 0               ; fraction, then distance (pictures)
RD          equ 1
RV          equ 3               ; speed
RL          equ 5               ; place across the track, signed
RT          equ 6               ; where it wants to be
RB          equ 7               ; its own best speed
RC          equ 9               ; colours
RG          equ 10              ; distance ahead of the player, 1/8 pictures

            org $8000
start:      di
            ld sp,STACK
            im 1
            ld a,$09
            ld (LATCH),a
            call cls
            ld hl,s_title
            ld de,VRAM+32*20+13
            call print
            ld hl,s_wait
            ld de,VRAM+32*36+9
            call print
            xor a                   ; the DOS only tells us where the files are
            ld (track),a
.open:      call name_track
            ld hl,DOSBUF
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
            call track_at
            ex de,hl
            ld hl,DOS_LBA
            ld bc,4
            ldir
            ld hl,track
            inc (hl)
            ld a,(hl)
            cp NFILES
            jr nz,.open
            ld hl,DOSBUF            ; and the one for saving in: not there, no saving
            ld (DOS_BUFPTR),hl
            ld hl,s_save
            ld a,1
            call DOS_OPEN
            di
            ld a,(DOS_STAT1)
            cp 1
            jr nz,.nosave
            ld a,(DOS_STAT2)
            cp 1
            jr z,.nosave
            ld a,1
            call DOS_FIRST
            di
            ld hl,DOS_LBA
            ld de,savelba
            ld bc,4
            ldir
.nosave:    ld sp,STACK
            ld a,3                  ; the DOS is finished with: its other 10K instead
            out ($37),a
            call card_type
            jp c,e_card
            xor a
            ld (track),a
            ld hl,extents
            ld (extbase),hl
.map:       call name_track
            call set_len
            call track_at
            ld de,filelba
            ld bc,4
            ldir
            push hl
            call find_extents
            pop hl
            jp c,e_frag
            ld de,(extend)
            ld (extbase),de         ; the next file's list goes after it
            ld (hl),e
            inc hl
            ld (hl),d
            ld hl,track
            inc (hl)
            ld a,(hl)
            cp NFILES
            jr nz,.map
            xor a
            ld (track),a
            call use_film
            call snd_reset          ; (the DOS may use the other registers)
            call gen_blit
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
.found:     call load_track
            ld hl,9
            ld de,EXT
            ld b,2
            call load_units
            ld hl,UCREW
            ld de,CREW
            ld b,1
            call load_units
bootfilm:   call joytest
            ld a,(rmode)            ; the attract film first (0)
            or a
            call z,C_FILM

; ================================================================ title: in fe.asm
title:      ld a,(track)
            ld (usertrk),a
title2:     ld a,(spk)              ; these pages are always green, yellow, blue and red: after a track in
            and $10                 ; the other colours the first track stands behind them
            jr z,.home
            call quiet
            ld (track),a
            call use_film
            call load_track
.home:      call load_fe
            call FE
            call snd_reset
            ld a,(demo)             ; left alone: 1 the demo, 2 and on a film
            or a
            jr z,.play
            dec a
            jp z,demo_race
            dec a
            call C_FILM
            jr title2
.play:      call C_PILOT
            jr c,title2
            ld a,(usertrk)
            ld hl,track
            cp (hl)
            ld (hl),a
            call nz,use_film
            ld a,(menu)             ; 0 a race, 1 a championship, 2 the time trial
            ld b,a
            and 2
            ld (trial),a
            ld a,b
            and 1
            ld (mode),a
            jp nz,champ
            call load_track         ; its sprites again
            jp select

; A race that drives itself, on each track in turn.
demo_race:  ld a,(demotrk)
            inc a
            call wrap_track
            ld (demotrk),a
            ld (track),a
            xor a
            ld (mode),a
            ld (trial),a
            call use_film
            call load_track
            jp race

; No sound.  A = 0
quiet:      xor a
            ld (engon),a
            ld (sfxp+1),a
            call snd_reset
            xor a
            ret

load_fe:    call joytest
            call quiet
            ld hl,7
            ld de,FE
            ld b,2
; B units from HL to DE
load_units: push bc
            ld b,4                  ; tries
.try:       push bc
            push hl
            push de
            call read_unit
            pop de
            pop hl
            pop bc
            jr nc,.good
            djnz .try
            jp e_card
.good:      push hl
            call buf_to
            pop hl
            inc hl
            pop bc
            djnz load_units
            ret

; The film, two pictures on.  C = bad read.
film_step:  ld hl,(film)
            inc hl
            inc hl
            call wrap
            ld (film),hl
            call picture
            ret c
            ld a,(bend)
            sra a
            call lean_to
            or a
            ret

; ================================================================ choose a track: its film, name and best lap
select:     xor a
            ld (engon),a
            ld a,$FF
            ld (held),a
            ld a,1                  ; write the top line after the next picture
            ld (relabel),a
            call show_track
.loop:      call controls
            ld a,(pressed)
            bit 6,a
            jp nz,title
            bit 4,a
            jp nz,race
            ld c,a
            and 3
            call nz,EXT+27          ; up, down: the level
            ld a,(mode)
            or a
            jr z,.trk
            ld a,c                  ; a championship: only which one, before it starts
            and 12
            jr z,.same
            call EXT+45
            jr z,.same
            jr .reload
.trk:       ld a,c
            ld c,-1
            bit 2,a
            jr nz,.change
            ld c,1
            bit 3,a
            jr z,.same
.change:    ld a,(track)
            add a,c
            call wrap_track
            ld (track),a
.reload:    ld a,5
            call sfx
            call use_film
            call load_track
            call show_track
            ld a,1
            ld (relabel),a
.same:      call film_step
            jr c,.loop
            xor a                   ; no lean: keeps the lettering level
            ld (lean),a
            ; ---- the name, large
            ld ix,NAMEART
            ld hl,(NAMEART+6)       ; where it starts
            ld h,0
            ld (sprx),hl
            ld a,25
            ld (spry),a
            call sprite
            call EXT+3              ; the records, or the ghost
            ld hl,blink
            inc (hl)
            ld a,(hl)
            and 16
            jr nz,.off
            ld hl,s_start
            ld bc,51*256+10
            call bufprint
.off:       call aim_lean
            call present
            ld hl,relabel
            ld a,(hl)
            or a
            jp z,.loop
            ld (hl),0
            ld hl,s_pick
            ld a,(mode)
            or a
            call nz,EXT+54
.top:       ld de,VRAM+32
            call print
            jp .loop

; A = a track, perhaps one too far either way
wrap_track: cp NTRACKS
            ret c
            rla
            ld a,0
            ret nc
            ld a,NTRACKS-1
            ret

; HL -> this track's place on the card: dd first sector, dw end of its list of pieces
track_at:   ld a,(track)
            ld l,a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            add hl,hl
            ld de,places_on
            add hl,de
            ret
; its number into the file name and the messages
name_track: ld a,(track)
            ld l,a
            ld h,0
            ld de,letters           ; 1-9, A-F, then P the pilots' pages and 0 the films
            add hl,de
            ld a,(hl)
            ld (s_file+5),a
            sub '0'                 ; (right for letters too)
            ld (s_efile+14),a
            ld (s_efrag+13),a
            ld (s_eold+4),a
            ret
letters:    db "123456789ABCDEFP0"


; read from this track's file from now on
; how long its lap is
set_len:    ld a,(track)
            add a,a
            ld e,a
            ld d,0
            ld hl,laps_tab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (npics),de
            ret
use_film:   ld a,(pend)             ; not in the middle of a read
            or a
            call nz,stop
            xor a
            ld (pend),a
            call name_track
            call set_len
            call track_at
            ld de,4
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (extend),de
            ld hl,0                 ; from the line
            ld (film),hl
            ret

; its sprites, tables, lettering and colour set
load_track: ld hl,1
            ld de,DATA
            ld b,NDATA
            call load_units
            ld hl,(DATA)            ; the program and its files must be one build
            ld de,BUILD_ID
            or a
            sbc hl,de
            jp nz,e_old
            ld hl,FONTD
            ld de,font
            ld bc,FONTLEN
            ldir
            ld a,(COLOURS)          ; $08 or $18, and one speaker bit
            or 1
            ld (spk),a
            ret

show_track: ld a,(trial)
            or a
            call nz,EXT+6           ; the ghost for this track
            ld a,(track)
            inc a
            ld c,10                 ; ' '
            cp c
            jr c,.one
            sub c
            ld c,1
.one:       ld (s_pick+7),a
            ld a,c
            ld (s_pick+6),a
            ret

; ================================================================ race
race:       call cls
            call EXT+24             ; a new level is saved
            call C_START
            ld hl,s_hud
            ld de,VRAM+32
            call print
            ld hl,hudold
            ld de,hudold+1
            ld bc,NHUD-1
            ld (hl),255
            ldir
            ld hl,racevars
            ld de,racevars+1
            ld bc,racevarsend-racevars-1
            ld (hl),0
            ldir
            ld hl,(npics)
            ld de,-29
            add hl,de
            ld (pdist),hl
            ld hl,$FFFF
            ld (best),hl
            ld a,6
            ld (rank),a
            ld a,1
            ld (engon),a
            ld hl,grid
            ld de,rivals
            ld bc,NRIV*16
            ldir
            call EXT+36             ; how fast the rivals are here, and whose colours
            ld hl,order
            ld b,NRIV
            ld a,LOW(rivals)
.o:         ld (hl),a
            inc hl
            add a,16
            djnz .o
            ld a,LAPS
            ld (lapmax),a
            ld a,(trial)
            or a
            call nz,EXT+9
            ld a,(demo)
            or a
            ld hl,s_demo
            ld de,VRAM+32+26
            call nz,print

            call hud_make
            call hud_make
            call update
            call ask
; Each turn draws the picture asked for last time, works out the next
; moves, and asks the card for the next picture before showing this one:
; the card looks for it while the CPU copies.
frame:      call picture_in
            jr nc,.good
            call ask                ; a bad read: ask again
            jr frame
.good:      call cars
            call messages
            call pollfs
            call aim_lean
            call hud_make
            call update
            jp c,race_over
            call ask
            call present
            call hud_show
            call tick2
            ld a,(state)            ; the clock
            dec a
            jr nz,frame
            ld a,(nfields)
            ld e,a
            ld d,0
            ld hl,(clock)
            add hl,de
            ld (clock),hl
            jr frame

ask:        ld hl,(pdist)
            call wrap
            ld de,HDR
            add hl,de
            jp read_begin

; ================================================================ the championship
champ:      ld hl,points
            ld b,18
.z:         ld (hl),0
            inc hl
            djnz .z
            xor a
            ld (round),a
            call C_NEW
champ_next: call C_CARD             ; what the rival says
            call EXT+51             ; this round's track
            call use_film
            call load_track
            jp select

race_over:  ld hl,demo
            ld a,(hl)
            ld (hl),0
            or a
            jp nz,title2
            call EXT+21             ; save a new ghost
            ld a,(newrec)
            or a
            jr z,.norec
            call load_fe            ; ---- a record: initials, and save it
            call FE+6
            call snd_reset
            call load_track
.norec:     ld a,(mode)
            or a
            jp z,select
            ld a,(state)            ; gave up: back to the round's first page
            cp 2
            jp nz,select
            call load_fe            ; ---- the standings: in fe.asm
            call C_NAMES
            call FE+3
            call snd_reset
            ld a,(round)
            cp NROUNDS
            jp z,title
            jp champ_next

; One picture's worth of everything.  C = back to the title.
update:     call controls
            ld a,(demo)
            or a
            call nz,EXT+48
            ret c
            ld a,(pressed)
            bit 6,a                 ; R gives up
            scf
            ret nz
            ld a,(state)
            or a
            jr z,.grid
            dec a
            jr z,.run
            ; ---- after the finish: a computer drives, results are up
            call autopilot
            ld hl,endtime
            ld a,(hl)
            cp 75
            jr nc,.canquit
            inc (hl)
            jr .move
.canquit:   ld a,(pressed)
            bit 4,a
            scf
            ret nz
            jr .move
            ; ---- 3, 2, 1
.grid:      ld a,(count)
            ld c,a
            ld a,(nfields)
            add a,c
            ld (count),a
            ld b,0
.sec:       sub 50
            jr c,.sec1
            inc b
            jr .sec
.sec1:      ld a,(light)
            cp b
            jr z,.still
            ld a,b
            ld (light),a
            ld a,6                  ; a beep for each number
            call sfx
            ld a,b
            cp 4
            jr c,.still
            ld a,1
            ld (state),a
            ld a,7
            call sfx
            ld hl,s_go
            call say
.still:     call gaps
            or a
            ret
.run:       call EXT+30             ; drive, and the power it takes
.move:      ld a,(trial)
            or a
            jp nz,EXT+12
            call rivals_move
            call tick2
            call gaps
            call collide
            ld a,(hudt)             ; (tow, in crew.asm, has the other pictures)
            rra
            call c,ranking
            call lapcheck
            or a
            ret

; set_lean, but only when the lean has changed
aim_lean:   ld a,(lean)
            ld hl,leanold
            cp (hl)
            ret z
            ld (hl),a
            jp set_lean

; HL -> HL mod one lap
wrap:       ld de,(npics)
.l:         or a
            sbc hl,de
            jr nc,.l
            add hl,de
            ret

; Read picture (film) into BUF, take its race data out.  C = failed.
picture:    ld hl,(film)
            ld de,HDR
            add hl,de
            call read_begin
picture_in: call read_end
            jr nc,.ok
            ld hl,errors
            inc (hl)
            scf
            ret
.ok:
            ld hl,(BUF+PAD+124+0*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+0*STRIP)     ; the data out of row 71
            ld (meta+0),de
            ld (BUF+PAD+126+0*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+1*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+1*STRIP)     ; the data out of row 71
            ld (meta+2),de
            ld (BUF+PAD+126+1*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+2*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+2*STRIP)     ; the data out of row 71
            ld (meta+4),de
            ld (BUF+PAD+126+2*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+3*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+3*STRIP)     ; the data out of row 71
            ld (meta+6),de
            ld (BUF+PAD+126+3*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+4*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+4*STRIP)     ; the data out of row 71
            ld (meta+8),de
            ld (BUF+PAD+126+4*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+5*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+5*STRIP)     ; the data out of row 71
            ld (meta+10),de
            ld (BUF+PAD+126+5*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+6*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+6*STRIP)     ; the data out of row 71
            ld (meta+12),de
            ld (BUF+PAD+126+6*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+7*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+7*STRIP)     ; the data out of row 71
            ld (meta+14),de
            ld (BUF+PAD+126+7*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+8*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+8*STRIP)     ; the data out of row 71
            ld (meta+16),de
            ld (BUF+PAD+126+8*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+9*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+9*STRIP)     ; the data out of row 71
            ld (meta+18),de
            ld (BUF+PAD+126+9*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+10*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+10*STRIP)     ; the data out of row 71
            ld (meta+20),de
            ld (BUF+PAD+126+10*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+11*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+11*STRIP)     ; the data out of row 71
            ld (meta+22),de
            ld (BUF+PAD+126+11*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+12*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+12*STRIP)     ; the data out of row 71
            ld (meta+24),de
            ld (BUF+PAD+126+12*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+13*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+13*STRIP)     ; the data out of row 71
            ld (meta+26),de
            ld (BUF+PAD+126+13*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+14*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+14*STRIP)     ; the data out of row 71
            ld (meta+28),de
            ld (BUF+PAD+126+14*STRIP),hl     ; ... and 70 again in its place
            ld hl,(BUF+PAD+124+15*STRIP)     ; row 70 ...
            ld de,(BUF+PAD+126+15*STRIP)     ; the data out of row 71
            ld (meta+30),de
            ld (BUF+PAD+126+15*STRIP),hl     ; ... and 70 again in its place
            ld a,(meta+22)
            ld (bend),a
            call fill_top
            or a
            ret

; Wait for field sync (2 or more since the last picture) and show BUF.
present:    call snd                ; this picture's sound
present_raw: call pollfs            ; a sync that began a while ago is no good: some of it
                                    ; is gone, and the copy needs it all
            ld hl,0
.wait:      call pollfs
            jr nz,.edge
            inc hl
            ld a,l
            and 15
            jr nz,.wait
            call tickcode           ; as often as while reading
            jr .wait
.edge:      ld a,(fields)
            cp 2
            jr c,.wait
            ld (nfields),a
            ld (idle),hl
            xor a
            ld (fields),a
            ld a,(spk)              ; the colour set goes out with the first tick
            ld (LATCH),a
            exx
            ld b,a
            ld de,(stepb)           ; ticks come quicker while copying
            exx
            ld (savesp),sp
            jp GENBLIT
blit_ret:   ld sp,(savesp)
            exx
            ld de,(step)
            exx
            ret

; ---------------------------------------------------------------- driving
go_on:      ; ---- along it
            ld hl,(pfrac)           ; fraction and the distance's low byte
            ld de,(pspd)
            add hl,de
            ld (pfrac),hl
            jr nc,.nc
            ld hl,pdist+1
            inc (hl)
.nc:
            ret

autopilot:  ld hl,(pspd)
            ld de,$1C0
            or a
            sbc hl,de
            add hl,de
            ld de,-5
            jr nc,.v
            ld de,5
.v:         add hl,de
            ld (pspd),hl
            xor a
            ld (steer),a
            ld hl,plat
            ld a,(hl)
            or a
            jr z,.mid
            jp m,.in
            dec (hl)
            jr .mid
.in:        inc (hl)
; results up: keep the text level
.mid:       xor a
            call lean_to
            jp go_on

; lean goes towards A (kept to +-16), 2 a picture
lean_to:    cp 17
            jp m,.lo
            ld a,16
.lo:        cp -16
            jp p,.hi
            ld a,-16
.hi:        ld hl,lean
            sub (hl)
            ret z
            jp m,.down
            cp 2
            jr c,.add
            ld a,2
            jr .add
.down:      cp -2
            jp p,.add
            ld a,-2
.add:       add a,(hl)
            ld (hl),a
            ret

; HL = A (0-255) x L (signed)
smul:       ld h,a
            ld a,l
            or a
            jp p,umul
            neg
            ld l,a
            call umul
            xor a
            sub l
            ld l,a
            sbc a,a
            sub h
            ld h,a
            ret
; HL = H x L
umul:       ld e,l
            ld l,0
            ld d,l
            add hl,hl
            jr nc,.n0
            add hl,de
.n0:
            add hl,hl
            jr nc,.n1
            add hl,de
.n1:
            add hl,hl
            jr nc,.n2
            add hl,de
.n2:
            add hl,hl
            jr nc,.n3
            add hl,de
.n3:
            add hl,hl
            jr nc,.n4
            add hl,de
.n4:
            add hl,hl
            jr nc,.n5
            add hl,de
.n5:
            add hl,hl
            jr nc,.n6
            add hl,de
.n6:
            add hl,hl
            jr nc,.n7
            add hl,de
.n7:
            ret

; ---------------------------------------------------------------- rivals
rivals_move:
            ld hl,tick
            inc (hl)
            ld ix,rivals
            ld b,NRIV
.each:      push bc
            ; ---- every other picture: the speed it wants, its best, less in bends, and a little elastic
            ld a,(tick)
            xor b
            rrca
            ld l,(ix+RV)
            ld h,(ix+RV+1)
            jr c,.go
            ld l,(ix+RB)
            ld h,(ix+RB+1)
            ld a,(bend)
            or a
            jp p,.b1
            neg
.b1:        add a,a
            ld e,a
            ld d,0
            or a
            sbc hl,de
            ex de,hl
            ld a,(ix+RG+1)          ; 1 here = 32 pictures
            or a
            jp m,.behind
            cp 2
            jr c,.even
            ld hl,(ease)            ; over 64 pictures ahead: ease off
            jr .el
.behind:    cp -2
            jr nc,.even
            ld hl,40                ; far behind: hurry
.el:        add hl,de
            ex de,hl
.even:      ; ---- move its speed towards that, 16 each time
            ld l,(ix+RV)
            ld h,(ix+RV+1)
            or a
            sbc hl,de
            add hl,de
            ld bc,-16
            jr nc,.v
            ld bc,16
.v:         add hl,bc
            ld (ix+RV),l
            ld (ix+RV+1),h
.go:        ; ---- along
            ld e,(ix+RF)
            ld d,(ix+RD)
            add hl,de
            ld (ix+RF),l
            ld (ix+RD),h
            jr nc,.nc
            inc (ix+RD+1)
.nc:        ; ---- across, 1 a picture
            ld a,(ix+RL)
            sub (ix+RT)
            jr z,.there
            jp m,.r
            dec (ix+RL)
            jr .there
.r:         inc (ix+RL)
.there:     ; ---- think again every 32 pictures, each at its own time
            pop bc
            push bc
            ld a,b
            add a,a
            add a,b
            add a,a
            ld hl,tick
            add a,(hl)
            and 31
            call z,think
            pop bc
            ld de,16
            add ix,de
            dec b
            jp nz,.each
            ret

; a new line: round whoever is close in front, else a random one
think:      call random
            and 63
            sub 32
            ld (ix+RT),a
            call C_THINK
            ret c
            ld a,(ix+RG+1)          ; the player 0-12 pictures in front of it?
            inc a
            jr nz,.others
            ld a,(ix+RG)
            cp 256-96
            jr c,.others
            ld a,(plat)
            jr .round
.others:    ld iy,rivals
            ld c,NRIV
.o:         ld l,(iy+RG)
            ld h,(iy+RG+1)
            ld e,(ix+RG)
            ld d,(ix+RG+1)
            or a
            sbc hl,de
            ld a,h
            or a
            jr nz,.no
            ld a,l
            or a
            jr z,.no                ; itself
            cp 80
            jr nc,.no
            ld a,(iy+RL)
.round:     or a                    ; pass on the side with more room
            ld a,28
            jp m,.set
            neg
.set:       ld (ix+RT),a
            ret
.no:        ld de,16
            add iy,de
            dec c
            jr nz,.o
            ret

random:     ld hl,(seed)
            ld a,h
            rra
            ld a,l
            rra
            xor h
            ld h,a
            ld a,l
            rra
            ld a,h
            rra
            xor l
            ld l,a
            xor h
            ld h,a
            ld (seed),hl
            ret

; how far each rival is ahead of the player, then put them in order, farthest first
gaps:       ld ix,rivals
            ld a,(pfrac)
            ld (.f+1),a
            ld de,(pdist)
            ld b,NRIV
.l:         ld a,(ix+RF)
.f:         sub 0                   ; (pfrac)
            ld l,(ix+RD)
            ld h,(ix+RD+1)
            sbc hl,de
            ld c,a
            ld a,h                  ; +-4095 pictures at most: x 8 must fit
            add a,16
            cp 32
            jr nc,.much
.fits:      ld a,c
            rla
            adc hl,hl
            rla
            adc hl,hl
            rla
            adc hl,hl
            ld (ix+RG),l
            ld (ix+RG+1),h
            ld a,ixl                ; all in one page
            add a,16
            ld ixl,a
            djnz .l
            ; ---- the order hardly changes: half of the neighbours each time, by turns
            ld hl,order
            ld a,(hudt)
            rra
            jr nc,.z
            inc hl
.z:         call .cmp
            inc hl
.cmp:       ld c,(hl)
            inc hl
            ld b,(hl)
            push hl
            ld h,HIGH(rivals)
            ld a,c
            add a,RG
            ld l,a
            ld e,(hl)
            inc hl
            ld d,(hl)               ; DE = the first one's gap
            ld a,b
            add a,RG
            ld l,a
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ex de,hl                ; HL = first, DE = second
            or a
            sbc hl,de
            ld a,h
            jp po,.sgn
            xor $80
.sgn:       rlca                    ; C = first is nearer: swap
            pop hl
            ret nc
            ld (hl),c
            dec hl
            ld (hl),b
            inc hl
            ret
.much:      bit 7,h
            ld hl,$0FFF
            jr z,.fits
            ld hl,$F000
            jr .fits

; bumps between the player and the rivals
collide:    ld ix,rivals
            ld b,NRIV
.l:         push bc
            ld a,(ix+RG+1)
            ld c,(ix+RG)
            or a
            jr z,.ahead
            inc a
            jp nz,.next
            ld a,c                  ; just behind: -12..-1
            cp 256-12
            jp c,.next
            jr .near
.ahead:     ld a,c
            cp 12
            jp nc,.next
.near:      ld a,(plat)
            ld b,a
            ld a,(ix+RL)
            sub b
            ld b,a
            jp p,.d
            neg
.d:         cp 19
            jr nc,.next
            ; ---- push apart
            ld hl,plat
            bit 7,b
            jr nz,.rleft
            ld a,(hl)
            cp -WALL+4
            jp m,.p1
            sub 3
            ld (hl),a
.p1:        ld a,(ix+RL)
            cp 36
            jp p,.p3
            add a,3
            jr .p2
.rleft:     ld a,(hl)
            cp WALL-4
            jp p,.p4
            add a,3
            ld (hl),a
.p4:        ld a,(ix+RL)
            cp -36
            jp m,.p3
            sub 3
.p2:        ld (ix+RL),a
            ld (ix+RT),a
.p3:        ld a,b                  ; which side
            or 1
            ld (bumped),a
            inc (ix+13)
            ld a,3
            call sfx
            ; ---- whoever ran into the other slows to less than its speed
            bit 7,c
            jr nz,.hitme
            ld a,c
            cp 4
            jr c,.next              ; side by side
            ld l,(ix+RV)
            ld h,(ix+RV+1)
            ld de,-64
            add hl,de
            jr nc,.next
            ex de,hl
            ld hl,(pspd)
            or a
            sbc hl,de
            jr c,.next
            ld (pspd),de
            jr .next
.hitme:     ld a,c
            cp 256-4
            jr nc,.next
            ld hl,(pspd)
            ld de,-64
            add hl,de
            jr nc,.next
            ld (ix+RV),l
            ld (ix+RV+1),h
.next:      pop bc
            ld de,16
            add ix,de
            dec b
            jp nz,.l
            ret

ranking:    ld a,(state)
            cp 2
            ret z                   ; frozen at the finish
            ld ix,rivals
            ld de,16
            ld bc,NRIV*256+1
.l:         bit 7,(ix+RG+1)
            jr nz,.b
            inc c
.b:         add ix,de
            djnz .l
            ld a,c
            ld (rank),a
            ret

; crossing the line
lapcheck:   ld a,(state)
            dec a
            ret nz
            ld hl,(pdist)
            ld de,(npics)
            ld c,-1
.l:         inc c
            or a
            sbc hl,de
            jr nc,.l
            ld a,(lap)
            cp c
            ret z
            push bc
            call ranking
            pop bc
            ld a,c
            ld (lap),a
            cp 1
            ret z                   ; off the grid and over the line: still lap 1
            ld hl,(clock)
            push hl
            ld de,(lapstart)
            or a
            sbc hl,de
            ex de,hl                ; DE = this lap
            pop hl
            ld (lapstart),hl
            ld hl,(best)
            or a
            sbc hl,de
            jr c,.notbest
            ld (best),de
            push bc
            push de
            call EXT+15             ; a record?
            pop de
            pop bc
.notbest:   ld a,c
            cp LAPS+1
            jr nc,finish
            ld a,8
            call sfx
            ld hl,s_lap2
            ld a,c
            cp LAPS
            jr nz,say
            ld a,9
            call sfx
            ld hl,s_final
say:        ld (saying),hl          ; HL = message: db column, text
            ld a,15
            ld (saytime),a
            ret
finish:     ld a,2
            ld (state),a
            ld a,10
            call sfx
            call EXT+18             ; the race record?
            ld a,(mode)
            or a
            call nz,EXT+42
            ; ---- the results
            ld a,(rank)
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld de,places-4
            add hl,de
            ld de,s_res1+9
            ld bc,3
            ldir
            ld hl,(clock)
            ld ix,s_res2+5
            call timetext
            ld hl,(best)
            ld ix,s_res3+5
            ; falls into timetext

; HL = fields -> IX: digits m _ s s _ t
timetext:   ld de,3000
            call digits
            ld (ix+0),a
            ld de,500
            call digits
            ld (ix+2),a
            ld de,50
            call digits
            ld (ix+3),a
            ld de,5
            call digits
            ld (ix+5),a
            ret
digits:     ld a,-1
.l:         inc a
            or a
            sbc hl,de
            jr nc,.l
            add hl,de
            ret

; text over the picture
messages:   ld a,(state)
            or a
            jr nz,.m1
            ld a,(light)            ; 3 2 1
            or a
            ld hl,s_ready
            jr z,.one
            ld hl,s_num3            ; light 1, 2, 3
            dec a
            jr z,.one
            ld hl,s_num2
            dec a
            jr z,.one
            ld hl,s_num1
            jr .one
.m1:        dec a
            jr nz,.results
            ld hl,saytime
            ld a,(hl)
            or a
            ret z
            dec (hl)
            ld hl,(saying)
.one:       ld a,(hl)
            bit 7,a
            jp nz,banner
            ld c,a
            inc hl
            ld b,15
            jp bufprint
.results:   ld hl,s_res1
            ld bc,14*256+9
            call bufprint
            ld hl,s_res2
            ld bc,26*256+9
            call bufprint
            ld hl,s_res3
            ld bc,38*256+9
            call bufprint
            ld a,(endtime)
            cp 75
            ret c
            ld hl,s_start
            ld bc,51*256+10
            jp bufprint

            include "draw.asm"
            include "stream.asm"
            include "sound.asm"
            include "../build/data.inc"

; ---------------------------------------------------------------- data
s_file:     db 34,"VMAX1",34,0
s_save:     db 34,"VMAXREC",34,0
savelba:    dw 0,0                  ; where that is, 0 = nowhere
NHUD        equ 9
hudpos:     db 34,39,43,44,45,50,52,53,55
striptab:   dw BUF,BUF+146,BUF+292,BUF+438,BUF+584,BUF+730,BUF+876,BUF+1022
            dw BUF+1168,BUF+1314,BUF+1460,BUF+1606,BUF+1752,BUF+1898,BUF+2044,BUF+2190
; the grid: fraction, distance (from the line), speed, across, target, best speed, colours, gap, spare
grid:       db 0
            dw -1,0
            db -20,-20
            dw $314
            db 0,0,0,0,0,0,0
            db 0
            dw -5,0
            db 20,20
            dw $304
            db 1,0,0,0,0,0,0
            db 0
            dw -10,0
            db -20,-20
            dw $2F4
            db 1,0,0,0,0,0,0
            db 0
            dw -15,0
            db 20,20
            dw $2E4
            db 0,0,0,0,0,0,0
            db 0
            dw -21,0
            db -20,-20
            dw $2D0
            db 1,0,0,0,0,0,0
mode:       db 0                    ; 1 = championship
round:      db 0
cup:        db 0                    ; which championship
npics:      dw 0                    ; pictures in this track's lap
menu:       db 0
trial:      db 0
demo:       db 0                    ; 1 = the game plays itself
racelev:    db 0
idles:      db 1                    ; times the title has been left alone
inited:     db 0
demotrk:    db NTRACKS-1            ; the last demo's track: the first one is on NEON CITY
usertrk:    db 0
ease:       dw 0
lapmax:     db LAPS
newrec:     db 0                    ; 1 a lap, 2 a race
places_on:  ds NFILES*6
extbase:    dw 0
track:      db 0
relabel:    db 0
sound:      db 1
seed:       dw $A5C3
fslast:     db 0
fields:     db 0
nfields:    db 2
errors:     db 0
rmode:      db 2
sdhc:       db 0
spk:        db $09
step:       dw 0
engon:      db 0                    ; 1 in a race: the engine runs
stepb:      dw 0
sfxp:       dw 0                    ; the effect playing, 0 none
sfxpri:     db 0
sndt:       db 0
held:       db 0
joyok:      db 0                    ; 16: there is a joystick interface (joytest)
pressed:    db 0
blink:      db 0
film:       dw 0
pend:       db 0                    ; a picture has been asked for
idle:       dw 0
hudt:       db 0
savesp:     dw 0
leanrow:    dw 0
lean:       db 0
leanold:    db $7F
bend:       db 0
meta:       ds 32
lf:         db 0
scale:      db 0
tilted:     db 0
sprx:       dw 0
spry:       db 0
scut:       dw 0
srows:      db 0
sskip:      db 0
sofs:       db 0
pdrawn:     db 0
roll2:      dw 0                    ; how a craft rolls, column by column
rollp:      dw 0
pteam:      db 0
xdrain:     dw 0                    ; power the turbo takes this picture
ptough:     db 0                    ; knocks take half
hudnew:     ds NHUD
hudold:     ds NHUD
htime:      ds 6
            ; ---- cleared at the start of a race
racevars:
state:      db 0                    ; 0 grid, 1 racing, 2 finished
count:      db 0
light:      db 0
pfrac:      db 0                    ; fraction, then distance: keep together
pdist:      dw 0
pspd:       dw 0
platf:      db 0                    ; fraction, then place across
plat:       db 0
steer:      db 0
rank:       db 0
lap:        db 0
tick:       db 0
endtime:    db 0
demot:      dw 0
clock:      dw 0
lapstart:   dw 0
best:       dw 0
saytime:    db 0
bumped:     db 0                    ; ran into somebody
saying:     dw 0
racevarsend:
order:      ds NRIV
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
codeend:
            assert codeend < STACK-128
