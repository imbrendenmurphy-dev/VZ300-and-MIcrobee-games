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
extents     equ $E800           ; 306 bytes a track
NTRACKS     equ 5
leantab     equ $BBF0           ; 528 bytes, over SECBUF once the files are mapped
rivals      equ SECBUF+512      ; NRIV x 16 bytes, all in one page
bigname     equ rivals+96       ; 121 bytes
points      equ bigname+128     ; 6: the five rivals, then the player
gained      equ points+6        ; 6: in the last race
listed      equ gained+6        ; 6: already on the standings page
STRIP       equ 146
PAD         equ 18
TOPROW      equ 7
ROWS        equ 57
BLITLEN     equ 3+ROWS*4+11
UNITS       equ 2050
EXT         equ $EE00           ; 2K: records and the time trial (extra.asm), then two 512-byte buffers
FE          equ $C800           ; 4K of title and standings code (fe.asm), over the rivals' sprites
HDR         equ 10              ; units before the first picture
NPICS       equ 2040
MAXEXT      equ 51              ; all the lists must end before EXT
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
            cp NTRACKS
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
            call card_type
            jp c,e_card
            xor a
            ld (track),a
.map:       call name_track
            ld a,(track)            ; its list of pieces: extents + 306 x track
            ld hl,extents
            ld de,MAXEXT*6
            or a
            jr z,.m1
.m0:        add hl,de
            dec a
            jr nz,.m0
.m1:        ld (extbase),hl
            call track_at
            ld de,filelba
            ld bc,4
            ldir
            push hl
            call find_extents
            pop hl
            jp c,e_frag
            ld de,(extend)
            ld (hl),e
            inc hl
            ld (hl),d
            ld hl,track
            inc (hl)
            ld a,(hl)
            cp NTRACKS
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
.found:     ld hl,6                 ; the lean table
            ld de,DATA
            ld b,1
            call load_units
            ld hl,DATA
            ld de,leantab
            ld bc,33*16
            ldir
            call load_track
            ld hl,9
            ld de,EXT
            ld b,1
            call load_units

; ================================================================ title: in fe.asm
title:      ld a,(track)
            ld (usertrk),a
title2:     call load_fe
            call FE
            call snd_reset
            ld a,(demo)             ; left alone: the demo
            or a
            jp nz,demo_race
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

load_fe:    xor a
            ld (engon),a
            ld (sfxp+1),a
            call snd_reset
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
            ld a,(mode)             ; a championship: no choice
            or a
            jr nz,.same
            ld a,c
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
            ld a,5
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
            ld hl,bigname
            ld a,(bigcol)
            ld c,a
            ld b,11
            call bufbig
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
            jr z,.top
            ld hl,s_round
            ld a,(round)
            inc a
            ld (s_round+6),a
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
            inc a
            ld (s_efile+14),a
            ld (s_efrag+13),a
            ld (s_eold+4),a
            add a,'0'
            ld (s_file+5),a
            ret

; read from this track's file from now on
use_film:   ld a,(pend)             ; not in the middle of a read
            or a
            call nz,stop
            xor a
            ld (pend),a
            call name_track
            call track_at
            ld de,4
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (extend),de
            ld hl,scenes            ; and a good place to start
            ld a,(track)
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (film),de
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

; the large name: every letter becomes two columns of 5 bytes
show_track: ld a,(trial)
            or a
            call nz,EXT+6           ; the ghost for this track
            ld a,(track)
            inc a
            ld (s_pick+6),a
            dec a
            add a,a
            ld l,a
            ld h,0
            ld de,names
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld a,(hl)
            ld (bigcol),a
            inc hl
            ld de,bigname
.ch:        ld a,(hl)
            inc hl
            cp $FF
            jr z,.end
            push hl
            ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            ld b,5
.row:       ld a,(hl)
            push bc
            call .wide              ; pixels 1 and 2
            ld (de),a
            ld a,(hl)
            add a,a
            add a,a
            add a,a
            add a,a
            call .wide              ; 3 and 4
            push hl
            ld hl,5
            add hl,de
            ld (hl),a
            pop hl
            pop bc
            inc hl
            inc de
            djnz .row
            ld hl,5
            add hl,de
            ex de,hl
            pop hl
            jr .ch
.end:       ld (de),a
            ret
; aabb.... -> aaaabbbb
.wide:      and $F0
            ld b,a
            and $C0
            ld c,a
            rrca
            rrca
            or c
            ld c,a
            ld a,b
            and $30
            rrca
            rrca
            ld b,a
            rrca
            rrca
            or b
            or c
            ret

; ================================================================ race
race:       call cls
            call EXT+24             ; a new level is saved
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
            ld hl,NPICS-29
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
            ld a,(track)            ; their pace on this track
            add a,a
            ld l,a
            ld h,0
            ld de,pace
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            call level_at           ; and at this level
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            push hl
            ex de,hl
            add hl,bc
            ex de,hl
            pop hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld (ease),bc
            ld a,(mode)             ; a championship: faster every round
            or a
            jr z,.p0
            ld hl,rpace
            ld a,(round)
            ld c,a
            ld b,0
            add hl,bc
            ld l,(hl)
            ld a,(racelev)          ; (half as much at pro, a quarter at elite)
            or a
            jr z,.full
.half:      srl l
            dec a
            jr nz,.half
.full:      ld h,b
            add hl,de
            ex de,hl
            push de
            call lineup_at          ; and each rival in its own colours
            ld ix,rivals
            ld b,NRIV
            ld de,16
.team:      ld a,(hl)
            and 1
            ld (ix+RC),a
            inc hl
            add ix,de
            djnz .team
            pop de
.p0:        ld ix,rivals
            ld b,NRIV
.pace:      ld l,(ix+RB)
            ld h,(ix+RB+1)
            add hl,de
            ld (ix+RB),l
            ld (ix+RB+1),h
            push de
            ld de,16
            add ix,de
            pop de
            djnz .pace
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
champ_next: ld a,(round)
            ld (track),a
            call use_film
            call load_track
            jp select

; HL -> this level's figures
level_at:   ld a,(demo)
            or a
            ld a,0
            jr nz,.l
            ld a,(racelev)
.l:         add a,a
            add a,a
            ld c,a
            ld b,0
            ld hl,levels
            add hl,bc
            ret

; HL -> who is in each place on the grid this round
lineup_at:  ld a,(round)
            ld l,a
            add a,a
            add a,a
            add a,l
            ld l,a
            ld h,0
            ld de,lineup
            add hl,de
            ret

; Share out the points: (order) and (rank) say who came where.
award:      ld iy,order
            ld ix,prizes
            ld b,1                  ; place
.l:         ld a,(rank)
            cp b
            ld e,5
            jr z,.who               ; the player
            ld a,(iy+0)
            inc iy
            sub LOW(rivals)
            rrca
            rrca
            rrca
            rrca
            push af
            call lineup_at
            pop af
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
.who:       ld d,0
            ld hl,gained
            add hl,de
            ld a,(ix+0)
            inc ix
            ld (hl),a
            ld hl,points
            add hl,de
            add a,(hl)
            ld (hl),a
            inc b
            ld a,b
            cp 7
            jr nz,.l
            ret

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
            call FE+3
            call snd_reset
            ld a,(round)
            cp NTRACKS
            jp z,title
            jp champ_next

; One picture's worth of everything.  C = back to the title.
update:     call controls
            ld a,(demo)
            or a
            call nz,demo_drive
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
.run:       call drive
.move:      ld a,(trial)
            or a
            jp nz,EXT+12
            call rivals_move
            call tick2
            call gaps
            call collide
            call ranking
            call lapcheck
            or a
            ret

; The demo's driver: C = somebody pressed something, or it has been on long enough.
demo_drive: ld a,(held)
            or a
            scf
            ret nz
            ld hl,(demot)
            inc hl
            ld (demot),hl
            ld de,700
            or a
            sbc hl,de
            ccf
            ret c
            ld a,(state)
            dec a
            ret nz
            ; ---- make for the middle, or past whoever is in front
            ld c,0
            ld ix,rivals
            ld de,16
            ld b,NRIV
.r:         ld a,(ix+RG+1)
            or a
            jr nz,.no
            ld a,(ix+RG)
            cp 110
            jr nc,.no
            ld a,(plat)
            sub (ix+RL)
            add a,21
            cp 43
            jr nc,.no
            ld a,(ix+RL)
            sub 26
            bit 7,(ix+RL)
            jr z,.set
            add a,52
.set:       ld c,a
.no:        add ix,de
            djnz .r
            ; ---- steering it wants: the bend, and half of what is left to go
            ld hl,steer
            ld a,(plat)
            ld b,a
            ld a,c
            sub b
            sub (hl)
            sra a
            ld b,a
            ld a,(bend)
            add a,b
            sub (hl)
            ld c,1                  ; always on the power
            cp 3
            jp m,.notr
            set 3,c
.notr:      cp -2
            jp p,.notl
            set 2,c
.notl:      ld a,c
            ld (held),a
            xor a
            ld (pressed),a
            ret

; set_lean, but only when the lean has changed
aim_lean:   ld a,(lean)
            ld hl,leanold
            cp (hl)
            ret z
            ld (hl),a
            jp set_lean

; HL -> HL mod one lap
wrap:       ld de,NPICS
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
.ok:        ld hl,BUF+PAD+124
            ld de,meta
            ld a,16
.l:         ld c,(hl)               ; row 70 ...
            inc hl
            ld b,(hl)
            inc hl
            push bc
            ldi                     ; the data out of row 71
            ldi
            pop bc
            dec hl
            ld (hl),b               ; ... and 70 again in its place
            dec hl
            ld (hl),c
            ld bc,STRIP-2
            add hl,bc
            dec a
            jr nz,.l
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
drive:      ld hl,(pspd)
            ld a,(held)
            bit 1,a
            jr nz,.brake
            bit 0,a
            jr z,.coast
            ; ---- power: strong at first, fading towards the top speed
            ld de,VMAX
            ex de,hl
            or a
            sbc hl,de
            jr c,.over              ; boosted: bleed off slowly
            jr z,.same
            add hl,hl
            add hl,hl
            ld a,h                  ; (VMAX - v) / 64
            add a,2
            ld l,a
            ld h,0
            add hl,de
            jr .vset
.same:      ex de,hl
            jr .vset
.over:      ex de,hl
            ld de,-6
            jr .less
.brake:     ld de,-26
            jr .less
.coast:     ld de,-6
.less:      add hl,de
            jr c,.vset
            ld hl,0
.vset:      ld (pspd),hl
            ; ---- boost pad?
            ld a,(meta+23)
            or a
            jr z,.nopad
            ld b,-23                ; its middle
            dec a
            jr z,.pad
            ld b,0
            dec a
            jr z,.pad
            ld b,23
.pad:       ld a,(plat)
            sub b
            jp p,.pp
            neg
.pp:        cp 17
            jr nc,.nopad
            ld hl,VBOOST
            ld (pspd),hl
            ld a,4
            call sfx
.nopad:     ; ---- steering, 2 a picture towards +-12, 2 back to the middle
            ld a,(held)
            ld e,a
            ld a,(steer)
            bit 2,e
            jr nz,.left
            bit 3,e
            jr nz,.right
            or a
            jr z,.st
            jp m,.up
            sub 2
            jr nc,.st
            xor a
            jr .st
.up:        add a,2
            jr nc,.st
            xor a
            jr .st
.left:      sub 2
            cp -12
            jp p,.st
            ld a,-12
            jr .st
.right:     add a,2
            cp 13
            jp m,.st
            ld a,12
.st:        ld (steer),a
            ; ---- across the track: steering x 72 - bend x speed
            ld l,a
            rlca
            sbc a,a
            ld h,a
            add hl,hl
            add hl,hl
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            ld a,(pspd+1)           ; barely moving: barely turning
            or a
            jr nz,.turn
            sra h
            rr l
            sra h
            rr l
            ld a,(pspd)
            cp 48
            jr nc,.turn
            ld hl,0
.turn:      push hl
            ld hl,(pspd)
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h                  ; speed / 16
            ld hl,bend
            ld l,(hl)
            call smul               ; HL = A x signed L
            ld d,h
            ld e,l
            sra d
            rr e
            add hl,de               ; x 1.5: the tightest bends beat full steering
            ex de,hl
            pop hl
            or a
            sbc hl,de
            ld de,(platf)
            add hl,de
            ld (platf),hl
            ld a,h
            cp WALL+1
            jp p,.wallr
            cp -WALL
            jp p,.nowall
            ld a,-WALL+1
            jr .wall
.wallr:     ld a,WALL-1
.wall:      ld (plat),a
            ld a,2
            call sfx
            ld hl,(pspd)            ; scraping: lose 1/32
            ld a,h
            or a
            jr z,.nowall            ; (never to a standstill)
            add hl,hl
            add hl,hl
            add hl,hl
            ld e,h
            ld d,0
            ld hl,(pspd)
            or a
            sbc hl,de
            ld (pspd),hl
.nowall:    ld a,(steer)
            ld c,a
            ld a,(bend)
            add a,c
            call lean_to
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
            ld b,8
.l:         add hl,hl
            jr nc,.n
            add hl,de
.n:         djnz .l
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
            ld b,NRIV
.l:         ld a,(pfrac)
            ld c,a
            ld a,(ix+RF)
            sub c
            ld c,a
            ld l,(ix+RD)
            ld h,(ix+RD+1)
            ld de,(pdist)
            sbc hl,de
            ld a,h                  ; +-4095 pictures at most: x 8 must fit
            add a,16
            cp 32
            jr c,.fits
            bit 7,h
            ld hl,$0FFF
            jr z,.fits
            ld hl,$F000
.fits:      sla c
            adc hl,hl
            sla c
            adc hl,hl
            sla c
            adc hl,hl
            ld (ix+RG),l
            ld (ix+RG+1),h
            ld de,16
            add ix,de
            djnz .l
            ld c,1                  ; one pass: the order hardly changes
.pass:      ld hl,order
            ld b,NRIV-1
.cmp:       push bc
            ld c,(hl)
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
            jr nc,.ok
            ld (hl),c
            dec hl
            ld (hl),b
            inc hl
.ok:        pop bc
            djnz .cmp
            dec c
            jr nz,.pass
            ret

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
.p3:        ld a,3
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
            ld de,NPICS
            ld c,-1
.l:         inc c
            or a
            sbc hl,de
            jr nc,.l
            ld a,(lap)
            cp c
            ret z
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
            jr z,finish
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
            ld a,38
            ld (saytime),a
            ret
finish:     ld a,2
            ld (state),a
            ld a,10
            call sfx
            call EXT+18             ; the race record?
            ld a,(mode)
            or a
            call nz,award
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
            ld c,a
            ld a,4
            sub c
            ld (s_num+1),a
            ld hl,s_num
            jr .one
.m1:        dec a
            jr nz,.results
            ld hl,saytime
            ld a,(hl)
            or a
            ret z
            dec (hl)
            ld hl,(saying)
.one:       ld c,(hl)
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
s_save:     db 34,"VMAXSAVE",34,0
savelba:    dw 0,0                  ; where that is, 0 = nowhere
NHUD        equ 9
hudpos:     db 34,39,43,44,45,50,52,53,55
striptab:   dw BUF,BUF+146,BUF+292,BUF+438,BUF+584,BUF+730,BUF+876,BUF+1022
            dw BUF+1168,BUF+1314,BUF+1460,BUF+1606,BUF+1752,BUF+1898,BUF+2044,BUF+2190
; the grid: fraction, distance, speed, across, target, best speed, colours, gap, spare
grid:       db 0
            dw NPICS-1,0
            db -20,-20
            dw $314
            db 0,0,0,0,0,0,0
            db 0
            dw NPICS-5,0
            db 20,20
            dw $304
            db 1,0,0,0,0,0,0
            db 0
            dw NPICS-10,0
            db -20,-20
            dw $2F4
            db 1,0,0,0,0,0,0
            db 0
            dw NPICS-15,0
            db 20,20
            dw $2E4
            db 0,0,0,0,0,0,0
            db 0
            dw NPICS-21,0
            db -20,-20
            dw $2D0
            db 1,0,0,0,0,0,0
; added to every rival's best speed, per track
pace:       dw 0,18,0,14,14
; by level: added too, and how much a rival far in front eases off
levels:     dw -20,-40
            dw 20,-20
            dw 27,0
; a championship: added again each round, points by place, and who is in each place on the
; grid (the fastest craft is at the front)
rpace:      db 0,5,10,16,16
prizes:     db 10,6,4,3,2,1
lineup:     db 0,1,2,3,4
            db 1,0,2,4,3
            db 2,0,1,3,4
            db 0,2,1,4,3
            db 1,2,0,3,4
mode:       db 0                    ; 1 = championship
round:      db 0
; where each track's film starts on the select screen
scenes:     dw 0,170,620,260,290
menu:       db 0
trial:      db 0
demo:       db 0                    ; 1 = the game plays itself
racelev:    db 0
idles:      db 0                    ; times the title has been left alone
inited:     db 0
demotrk:    db 0
usertrk:    db 0
ease:       dw 0
lapmax:     db LAPS
newrec:     db 0                    ; 1 a lap, 2 a race
places_on:  ds NTRACKS*6
extbase:    dw 0
track:      db 0
relabel:    db 0
bigcol:     db 0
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
sprx:       dw 0
spry:       db 0
sprp:       dw 0
srows:      db 0
sskip:      db 0
sclip:      db 0
sofs:       db 0
scol:       db 0
pdrawn:     db 0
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
