; ===========================================================================
;  Club Soccer - VZ300 + BennVenn 128K
;
;  The pitch on its side, 248 x 105 VZ pixels with its crowd, round a 128 x 64
;  screen, scrolling both ways a pixel at a time: 22 players, a referee and
;  a ball at 25 frames a second.  The match logic is the Microbee game's
;  (game.asm, team.asm, people.asm, celeb.asm), run in square "iso" units:
;  a VZ pixel is 2 iso pixels wide and 3 tall.  Positions and velocities are
;  in 1/16 iso pixel, velocities per field, applied dt fields a frame.
;
;  Memory
;    $4000-$40DF   (10K bank, DOS RAM 0) the HUD bar, 7 rows of 32 bytes
;    $4100-$42FF   what the people and the ball covered, to put back
;    $4300-$4500   PATCH: points the blit at the pitch window
;    $4600-$4677   the radar: 8 bytes x 15 rows, read by the blit
;    $4700-$4777   the empty radar
;    $4800-$48AF   the radar's tables (see radar_init)
;    $4900-$49FF   DIVT: i * 2 / 3, for heights in VZ rows from iso px / 2
;                  (at start-up the pitch is unpacked at $4000 first, to
;                  make the shifted copies)
;    $4A00-$67AF   sprites: 4 shifts x 20 bytes of each frame each kit is
;                  drawn in (92 of them, listed in the twin area), built
;                  from 5 x 5 templates, some mirrored to face left
;    $7C00-        code and data (loaded from the .VZ)
;    $B780-$B7FF   stack (it needs under 40 bytes)
;    $B800-$F74F   upper bank 0: the pitch shifted 0 and 1 pixels left
;                  upper bank 1: the pitch shifted 2 and 3 pixels left
;
;  A frame is two fields.  At the start of the first, the picture goes to
;  video RAM with POP/PUSH, finished before the picture starts (no snow):
;  the HUD bar, then the window of the pitch copy shifted by camx & 3, with
;  the people and ball drawn on it.  Then what they covered is put back,
;  the game moves, and they are drawn again in their new places.  Field sync ($6800 bit 7 low for
;  56 lines) is polled, not interrupted, between pieces of work no longer
;  than its 12,700 T-states.
; ===========================================================================
        OUTPUT "../build/soccer.bin"
        ORG $7C00

VRAM    equ $7000
LATCH   equ $6800
MAPPER  equ $37
MAP0    equ 1                   ; DOS RAM low, upper bank 0
MAP1    equ 5                   ; upper bank 1
BB      equ $4000           ; (the pitch is unpacked here at start-up)
HUDS    equ $4000           ; the HUD bar, 7 rows of 32 bytes
HUDW    equ 32
HUDROWS equ 7
PITCHW  equ 248             ; the pitch picture, VZ pixels across
VIEWH   equ 64              ; rows of pitch on screen (the bezels drop over it)
SAVE    equ $4100           ; what the sprites covered: 12 bytes each
PATCH   equ $4300           ; code that points the blit at the window
PW      equ 62
PITCHH  equ 105
GTOP    equ 14              ; the pitch row of world x = 0 (4 iso px a row)
FARC    equ 10              ; rows of crowd along the far side (then 7 of signs)
NEARC   equ 6               ; and along the near side
PSZ     equ PW*PITCHH
PBASE   equ $B800
SPR     equ $4A00
RB      equ $4600           ; the radar's 15 half rows (page aligned)
RT      equ $4700           ; the empty radar
RTAB    equ $4800           ; the radar's tables
DIVT    equ $4900           ; i -> i * 2 / 3 (iso px / 2 -> VZ rows)
RAD_Y   equ VIEWH-15        ; the radar's top row on screen
RAD_H   equ 15
; (the blit's rows are 52 bytes, the radar's 58: each half of those has a
;  second address, 7 bytes after its first, for its last 8 bytes)
RADOP   equ blit+5+52*RAD_Y     ; the first radar row's left address
CAMXMAX equ PW*4-128
CAMYMAX equ PITCHH-VIEWH
LATCH_N equ $08                 ; MODE(1), colour set 0
LATCH_F equ $18                 ; colour set 1 (goal flash)
NPEOPLE equ 23                  ; 22 players and the referee

; the pitch, in iso pixels
PL      equ 16
PR      equ 334
PT      equ 36
PB      equ 501
CX      equ 175
MIDY    equ 269
GOALW   equ 21
DEMO_MINS equ 10
BZ_HOLD equ 40                  ; frames the score stays after play restarts
FE_ENTRY equ $4800              ; the front end (front.asm), loaded from SD
FE_MAP  equ 3                   ;  into the second 10K bank
PAK     equ $B800               ; the packed pitch, loaded into upper bank 1
                                ;  (unpacked before the copies overwrite it)
; working variables nobody needs cleared, in the ROM's system area below
; the game (unused while it runs; REC_BUF is at $7B80)
SYSV    equ $7B00
dbx     equ SYSV+0
dby     equ SYSV+1
dp_x    equ SYSV+2
cull_x  equ SYSV+3
cull_y  equ SYSV+5
dp_y    equ SYSV+7
dp_idX  equ SYSV+8
dp_cx   equ SYSV+9
cur_map equ SYSV+10
gt_ptr  equ SYSV+11
hud_buf equ SYSV+13
hud_key equ SYSV+21
ms_dst  equ SYSV+25
ms_tpl  equ SYSV+27
ms_kit  equ SYSV+29
ms_nf   equ SYSV+30
ms_shift equ SYSV+31
ms_buf  equ SYSV+32
tmpx    equ SYSV+36
tmpy    equ SYSV+38
        ASSERT SYSV+40 <= $7B80

start:  di
        ld sp,$B800             ; stack $B780-$B7FF
        call sd_load            ; SOCDATA.DAT: the packed pitch, the front end
        di
        ld hl,VRAM              ; a clear screen while the pitch copies are made
        ld de,VRAM+1
        ld bc,2047
        ld (hl),0
        ldir
        ld a,LATCH_N
        ld (LATCH),a
        ld hl,vars_start        ; clear the variables (not mvars yet: they
        ld de,vars_start+1      ;  overlay the start-up code)
        ld bc,pvars_end-vars_start-1
        ld (hl),0
        ldir
        ld a,LATCH_N
        ld (latch_v),a
        ld a,1                  ; the options: a 6-minute match, normal skill
        ld (mlen),a
        ld (skill),a
        ld hl,200
        ld (fpm),hl
        ld hl,$ACE1
        ld (rng),hl
        ld a,MAP1               ; the packed pitch is in upper bank 1
        out (MAPPER),a
        ld hl,PAK
        ld de,BB
        call unpack
        call make_pitches
        call make_patcher
        call hud_init
        call radar_init         ; (in the twin banks)
        ld hl,mvars             ; the start-up code is done with: clear what
        ld de,mvars+1           ;  overlays it
        ld bc,vars_end-mvars-1
        ld (hl),0
        ldir
front_loop:
        xor a                   ; (silence in the front end)
        ld (snd_base),a
        ld a,FE_MAP             ; the title and team select, in the second 10K bank
        out (MAPPER),a
        call FE_ENTRY
        ld a,MAP0
        out (MAPPER),a
        call make_sprites       ; in the teams' kits
        call game_init
main:   call wait_frame
        call blit
        call restore
        call logic
        call camera
        call rad_tick           ; (in the twin banks)
        call set_view
        call crowd
        call draw_objects
        call draw_hud
        call radar              ; (in the twin banks)
        ld hl,frame_no          ; vzemu: tmark frame_no
        inc (hl)
        ld a,(gameover)
        or a
        jr z,main
        call restore            ; (or the last frame's people stay on the
        jp front_loop           ;  pitch for the next match)

logic:  call read_input
        ld hl,inp               ; the stick turned to the pitch on its side
        call turn
        ld hl,p2blk+inp-pblk
        call turn
        ld a,(demo)             ; a demo: nobody plays, and FIRE (or 10
        or a                    ; minutes) ends it
        jr z,.nd
        xor a
        ld (inp),a
        ld (human),a
        ld (p2blk+human-pblk),a
        ld a,(fedge)
        or a
        jr nz,.end
        ld a,(gmin)
        cp DEMO_MINS
        jr c,.nd
.end:   ld a,1
        ld (gameover),a
.nd:
        call flow_tick
        call snd_tick
        call aftertouch
        call goal_flash
        call pick_ctrl
        call has_ball
        ld a,(twoplay)
        or a
        jr z,.one
        call pswap              ; (the second player's)
        call pick_ctrl
        call has_ball
        call pswap
.one:   call ball_update
        call people_update
        ld hl,frames
        inc (hl)
        ld hl,jumpers
        ld a,(hl)
        or a
        ret z
        dec (hl)
        ret

; ---------------------------------------------------------------------------
; frame timing
; ---------------------------------------------------------------------------
wait_frame:                     ; wait until we see a field sync start, at
        ld b,0                  ; least 2 fields after the last frame began,
        ld a,(snd_base)         ; so the blit always starts at the top of
        ld e,a                  ; sync (one already under way when we got
        ld a,(snd_mask)         ; here may have started too long ago).
        ld d,a                  ; Meanwhile it plays the sound (sound.asm).
        ld a,(latch_v)
        or 1
        ld h,a                  ; (the speaker: bits 0 and 5 opposite)
        ld c,1
.w:     ld a,(LATCH)
        rla
        jr nc,.lo
        ld b,1
        xor a
        ld (insync),a
        jr .snd
.lo:    ld a,(insync)
        or a
        jr nz,.snd
        inc a
        ld (insync),a
        ld a,(fields)
        inc a
        ld (fields),a
        dec b
        inc b
        jr z,.w
        cp 2
        jr c,.w
        cp 5                    ; dt = the fields this frame took (2, or more
        jr c,$+4                ; if it ran late), so the game keeps its speed
        ld a,4
        ld (dt),a
        xor a
        ld (fields),a
        ld a,(latch_v)
        ld (LATCH),a
        ret
.snd:   inc e                   ; a sound: toggle every C passes
        dec e
        jr z,.w
        dec c
        jr nz,.w
        ld a,r                  ; the next period: base + (R & spread)
        and d
        add a,e
        ld c,a
        ld a,h
        xor $21
        ld h,a
        ld (LATCH),a
        jr .w

; Count the start of each field sync.  Changes only A and F.
sync_poll:
        ld a,(LATCH)
        rla
        jr c,.hi
        ld a,(insync)
        or a
        ret nz
        inc a
        ld (insync),a
        ld a,(fields)
        inc a
        ld (fields),a
        ret
.hi:    xor a
        ld (insync),a
        ret

; Back buffer to video RAM, 64 rows of 32 bytes, 16 at a time through the
; registers: 204 T-states each, 26,112 in all, inside the 26,904 between
; the start of field sync and the first picture line.
blit:   ld (sp_save),sp
BROW = 0
        dup 64
BHALF = 0
        dup 2
        ld sp,0                 ; (set by PATCH, then bezel)
        pop af
        pop bc
        pop de
        pop hl
        IF BROW >= RAD_Y
        ld sp,0                 ; (the pitch's next 8 bytes, or the radar's)
        ENDIF
        exx
        pop bc
        pop de
        pop hl
        pop ix
        ld sp,VRAM+BROW*32+BHALF+16
        push ix
        push hl
        push de
        push bc
        exx
        push hl
        push de
        push bc
        push af
BHALF = BHALF+16
        edup
BROW = BROW+1
        edup
        ld sp,(sp_save)
        ret
blit_end:

; Sprites from the templates: for each kit, the frames it is drawn in
; (spr_klist, in the twin area), each at 4 shifts, 5 rows of mask, data,
; mask, data (two bytes cover 5 pixels at any shift).  A template +$80 is
; mirrored (the ones facing left).  spr_addr says where each went.
make_sprites:
        ld hl,SPR
        ld (ms_dst),hl
        xor a
        ld (ms_kit),a
.kit:   add a,a                 ; this kit's list
        ld l,a
        ld h,0
        ld de,spr_klist
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
.frm:   ld a,(hl)
        cp $FF
        jp z,.nk
        inc hl
        push hl
        ld (ms_nf),a            ; (bit 7: mirrored)
        and $7F
        ld l,a                  ; the template: frame_tpl + 25 * it
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        add hl,hl
        add hl,bc
        add hl,de
        ld de,frame_tpl
        add hl,de
        ld (ms_tpl),hl
        ld a,(ms_nf)            ; right to left, mirrored
        rla
        ld a,$23                ; (inc hl)
        jr nc,$+4
        ld a,$2B                ; (dec hl)
        ld (.step),a
        xor a
        ld (ms_shift),a
.shf:   ld hl,(ms_tpl)
        ld b,5
.row:   push bc
        push hl
        ld a,(ms_nf)
        rla
        jr nc,$+6
        ld de,4
        add hl,de
        ld a,$FF
        ld (ms_buf),a
        ld (ms_buf+2),a
        xor a
        ld (ms_buf+1),a
        ld (ms_buf+3),a
        ld a,(ms_shift)
        ld c,a                  ; C = x
        ld b,5
.pix:   ld a,(hl)
.step:  inc hl
        or a
        jr z,.next
        push hl
        push bc
        ld e,a                  ; colour: kit_cols[kit * 5 + role]
        ld a,(ms_kit)
        ld d,a
        add a,a
        add a,a
        add a,d
        add a,e
        ld e,a
        ld d,0
        ld hl,kit_cols
        add hl,de
        ld d,(hl)
        ld a,c                  ; 3 - (x & 3) pairs of bits left
        and 3
        ld b,a
        ld a,3
        sub b
        ld b,a
        ld e,$FC
        ld a,d
        inc b
.sh:    dec b
        jr z,.shd
        add a,a
        add a,a
        rlc e
        rlc e
        jr .sh
.shd:   ld d,a
        ld hl,ms_buf
        bit 2,c
        jr z,$+4
        inc hl
        inc hl
        ld a,(hl)
        and e
        ld (hl),a
        inc hl
        ld a,(hl)
        or d
        ld (hl),a
        pop bc
        pop hl
.next:  inc c
        djnz .pix
        ld hl,ms_buf
        ld de,(ms_dst)
        ld bc,4
        ldir
        ld (ms_dst),de
        pop hl                  ; the next row
        ld de,5
        add hl,de
        pop bc
        djnz .row
        ld a,(ms_shift)
        inc a
        ld (ms_shift),a
        cp 4
        jp nz,.shf
        pop hl
        jp .frm
.nk:    ld a,(ms_kit)
        inc a
        ld (ms_kit),a
        cp NKIT
        jp nz,.kit
        ret

; ---------------------------------------------------------------------------
; The crowd jumps for a goal: the screen rows showing the crowd (pitch rows
; 0-9 and 99-104) read the row below, the two halves of the screen in turn,
; every 4 frames (after set_view, so it overrides PATCH; the bezels' rows
; are left, and the radar is away: rad_tick).
; ---------------------------------------------------------------------------
CROWD_T equ 80
crowd:  ld a,(crowd_t)
        or a
        jr nz,.on
        ld a,(crowd_on)         ; just over: the rows back as they were
        or a
        ret z
        xor a
        ld (crowd_on),a
        ld bc,16
        jr .go
.on:    dec a
        ld (crowd_t),a
        ld a,1
        ld (crowd_on),a
        ld bc,16+PW             ; B, C: what each half adds to its source
        ld a,(frames)
        and 4
        jr z,.go
        ld bc,PW*256+16
.go:    ld ix,blit+5            ; the far side: the top rows
        ld hl,(pv_win)
        ld d,0                  ; D = the screen row
.t:     ld a,(camy)
        add a,d
        cp FARC-1
        jr nc,.near
        ld a,(sc_rows)
        dec a
        cp d
        jr c,.t1                ; (below the score's bezel)
        inc a
        jr nz,.t2
.t1:    ld a,b
        call .at
        ld (ix+0),e
        ld (ix+1),a
.t2:    ld a,(ms_rows)
        dec a
        cp d
        jr c,.t3
        inc a
        jr nz,.t4
.t3:    ld a,c
        call .at
        ld (ix+26),e
        ld (ix+27),a
.t4:    push de
        ld de,PW
        add hl,de
        ld e,52
        add ix,de
        pop de
        inc d
        jr .t
.near:  ld hl,(pv_win)          ; the near side: the bottom rows
        ld de,PW*(VIEWH-NEARC-1)
        add hl,de
        ld ix,RADOP+58*(VIEWH-NEARC-1-RAD_Y)
        ld d,VIEWH-NEARC-1
.b:     ld a,(camy)
        add a,d
        cp PITCHH-NEARC-1
        jr c,.b1
        cp PITCHH-1
        ret nc
        ld a,b
        call .at
        ld (ix+0),e
        ld (ix+1),a
        ld a,b
        add a,8
        call .at
        ld (ix+7),e
        ld (ix+8),a
        ld a,c
        call .at
        ld (ix+29),e
        ld (ix+30),a
        ld a,c
        add a,8
        call .at
        ld (ix+36),e
        ld (ix+37),a
.b1:    push de
        ld de,PW
        add hl,de
        ld e,58
        add ix,de
        pop de
        inc d
        ld a,d
        cp VIEWH
        jr nz,.b
        ret
.at:    add a,l                 ; A, E = HL + A
        ld e,a
        ld a,h
        adc a,0
        ret

; ---------------------------------------------------------------------------
; input: Q A O P and SPACE (B to chip), or joystick 1.  inp: bit 0 up, 1 down,
; 2 left, 3 right, 6 chip (the arm button), 7 fire.
; ---------------------------------------------------------------------------
read_input:
        ld c,0
        ld a,($68FE)
        bit 4,a
        jr nz,$+4
        set 0,c
        ld a,($68FD)
        bit 4,a
        jr nz,$+4
        set 1,c
        ld a,($68BF)
        bit 1,a
        jr nz,$+4
        set 2,c
        bit 4,a
        jr nz,$+4
        set 3,c
        ld a,($68EF)
        bit 4,a
        jr nz,$+4
        set 7,c
        ld a,($68FB)            ; B, or the stick's arm button: bit 6, a chip
        bit 0,a
        jr nz,$+4
        set 6,c
        in a,($2D)
        bit 4,a
        jr nz,$+4
        set 6,c
        in a,($2E)              ; ... its fire button
        bit 4,a
        jr nz,$+4
        set 7,c
        in a,($2C)              ; the stick: 1 up 2 down 4 left 8 right (see joydirs)
        call joydirs
        ld a,c
        ld (inp),a
        and $80                 ; fire just pressed
        ld b,a
        ld a,(prevfire)
        cpl
        and b
        ld (fedge),a
        ld a,b
        ld (prevfire),a
        ld a,1                  ; a person plays (from the first frame, and
        ld (human),a            ;  his man stands still when he does nothing)
; the second player: I K J L and M, or joystick 2
read_p2:
        ld c,0
        ld a,($68BF)
        bit 3,a                 ; I
        jr nz,$+4
        set 0,c
        ld a,($687F)
        bit 3,a                 ; K
        jr nz,$+4
        set 1,c
        bit 5,a                 ; J
        jr nz,$+4
        set 2,c
        bit 1,a                 ; L
        jr nz,$+4
        set 3,c
        ld a,($68EF)
        bit 5,a                 ; M
        jr nz,$+4
        set 7,c
        bit 0,a                 ; N, or joystick 2's arm button: a chip
        jr nz,$+4
        set 6,c
        in a,($27)
        bit 4,a
        jr nz,$+4
        set 6,c
        in a,($2B)              ; joystick 2's fire button
        bit 4,a
        jr nz,$+4
        set 7,c
        in a,($2C)              ; its stick: $23 and $29, but $29 may show joystick 1's
        cpl                     ; up and down too, so not what that is doing
        and 15
        ld b,a
        in a,($29)
        or b
        ld b,a
        in a,($23)
        and b
        call joydirs
        ld a,c
        ld (p2blk+inp-pblk),a
        and $80
        ld b,a
        ld a,(prevfire2)
        cpl
        and b
        ld (p2blk+fedge-pblk),a
        ld a,b
        ld (prevfire2),a
        ld a,1
        ld (p2blk+human-pblk),a
        ret

; A = a stick's port (active low): its directions into C.  On a real VZ $2E and $2B miss a
; plain up or down (they see it only along with left or right), so directions are read on
; $2C, and $23 and $29 for joystick 2.  All four at once: no interface.
joydirs:
        cpl
        and 15
        cp 15
        ret z
        or c
        ld c,a
        ret

; (HL): screen directions to the world's (screen up = world left, down =
; right, left = up, right = down)
turn:   ld a,(hl)
        and 15
        ld de,.t
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld a,(hl)
        and $F0
        ex de,hl
        or (hl)
        ld (de),a
        ret
.t:     db 0,4,8,12,1,5,9,13,2,6,10,14,3,7,11,15

; Swap the second player's control in or out (all registers kept).
pswap:  push af
        push bc
        push de
        push hl
        ld hl,pblk
        ld de,p2blk
        ld b,PBLK
.l:     ld a,(de)
        ld c,(hl)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz .l
        pop hl
        pop de
        pop bc
        pop af
        ret

; ---------------------------------------------------------------------------
; camera, in VZ pixels: a dead zone across, a soft follow up and down.  It
; follows the ball, or the scorer while he celebrates.
; ---------------------------------------------------------------------------
camera: ld hl,(bx_)
        ld de,(by_)
        ld a,(celeb)
        or a
        jr z,.t
        ld a,(scorer)
        cp $FF
        jr z,.t
        call person_ix
        ld l,(ix+0)
        ld h,(ix+1)
        ld e,(ix+2)
        ld d,(ix+3)
.t:     push hl                 ; (on its side: world y across, x down)
        ex de,hl
        call vzx
        jr nc,$+4
        ld a,PITCHW/2
        ld (camtx),a
        pop hl
        call vzy
        jr nc,$+4
        ld a,PITCHH/2
        ld (camty),a
        ld a,(celeb)            ; in play: look ahead of the ball, a
        or a                    ;  quarter of its speed (up to 24 pixels)
        jr nz,.nl
        ld hl,(bvy)
        sra h
        rr l
        sra h
        rr l
        bit 7,h
        jr nz,.ng
        ld a,h
        or a
        jr nz,.p24
        ld a,l
        cp 25
        jr c,.ok
.p24:   ld a,24
        jr .ok
.ng:    ld a,h
        inc a
        jr nz,.n24
        ld a,l
        cp -24
        jr nc,.ok
.n24:   ld a,-24
.ok:    ld b,a
        ld a,(camtx)
        bit 7,b
        jr nz,.sub
        add a,b
        jr c,.mx
        cp PITCHW
        jr c,.st
.mx:    ld a,PITCHW-1
        jr .st
.sub:   add a,b
        jr c,.st
        xor a
.st:    ld (camtx),a
.nl:    ld a,(camx)
        ld c,a
        ld a,(camtx)
        sub c                   ; target's screen x
        jr c,.left
        cp 48
        jr c,.left
        cp 81
        jr c,.vert
        sub 80                  ; too far right: move up to 3
        cp 4
        jr c,$+4
        ld a,3
        add a,c
        cp CAMXMAX+1
        jr c,$+4
        ld a,CAMXMAX
        jr .setx
.left:  ld a,(camtx)            ; too far left
        sub 48
        jr nc,$+3
        xor a
        ld b,a
        ld a,c
        sub b
        jr z,.vert
        jr c,.vert
        cp 4
        jr c,$+4
        ld a,3
        ld b,a
        ld a,c
        sub b
.setx:  ld (camx),a
.vert:  ld a,(camty)            ; the ball low in the view, so that the signs
        cp 59                   ;  along the far side show from the middle of
        jr c,.up                ;  the pitch: row 11 of it at the top, half
        sub 47                  ;  a row less for each above that, and
        jr .vt                  ;  from there down row for row
.up:    sub 36
        jr nc,$+3
        xor a
        srl a
.vt:    cp CAMYMAX+1
        jr c,$+4
        ld a,CAMYMAX
        ld b,a                  ; target
        ld a,(camy)
        cp b
        ret z
        jr c,.down
        sub b                   ; a quarter of the way, at least 1
        srl a
        srl a
        jr nz,$+3
        inc a
        ld c,a
        ld a,(camy)
        sub c
        ld (camy),a
        ret
.down:  ld c,a
        ld a,b
        sub c
        srl a
        srl a
        jr nz,$+3
        inc a
        add a,c
        ld (camy),a
        ret

; The pitch lies on its side: VZ x = (iso y - 20) / 2, VZ y = iso x / 4 + 14.
; HL = world y (1/16 iso px): A = VZ x, carry if off the pitch picture
vzx:    bit 7,h
        scf
        ret nz
        ld a,h
        cp (PITCHW+10)*32/256
        ccf
        ret c
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        sub 10
        ret
; HL = world x (1/16 iso px): A = VZ y, carry if off the pitch picture
vzy:    ld a,h
        cp 32
        ccf
        ret c
        add hl,hl
        add hl,hl
        ld a,h
        add a,GTOP
        cp PITCHH
        ccf
        ret
; HL = 1/16 iso px (under 512 iso px): HL = DIVT + iso px / 2
half_iso:
        ld a,l
        rlca
        rlca
        rlca
        and 7
        ld l,a
        ld a,h
        add a,a
        add a,a
        add a,a
        or l
        ld l,a
        ld h,DIVT/256
        ret

; ---------------------------------------------------------------------------
; drawing.  There is no back buffer: the people and the ball are drawn
; straight onto the pitch copy the blit will show (copy camx & 3, in its
; upper bank), each saving the 2 x 5 bytes it covers; after the blit they
; are put back, last first.  The HUD is a bar across the top 7 rows, which
; the blit takes from HUDS.
; ---------------------------------------------------------------------------
; Map the copy for camx & 3 and point the blit at the window.
set_view:
        ld a,(camx)
        ld c,a
        and 3
        ld (view_k),a
        ld b,a
        cp 2
        ld a,MAP0
        jr c,$+4
        ld a,MAP1
        out (MAPPER),a
        ld (cur_map),a
        ld hl,PBASE
        bit 0,b
        jr z,$+5
        ld hl,PBASE+PSZ
        ld (view_base),hl
        ld a,c
        rrca
        rrca
        and $3F
        ld e,a
        ld d,0
        add hl,de
        ex de,hl
        ld a,(camy)
        ld l,a
        ld h,0
        add hl,hl
        ld bc,pitch_rows
        add hl,bc
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        add hl,de               ; the window's top left
        push hl
        call bezel              ; (the bezels slide)
        pop hl
        ld a,(ms_rows)          ; neither the window nor the bezels moved:
        rlca                    ;  the blit is set already
        rlca
        rlca
        ld b,a
        ld a,(sc_rows)
        or b
        ld b,a
        ld a,(pv_rows)
        cp b
        jr nz,.do
        ld a,(rad_k)            ; (nor the radar)
        ld c,a
        ld a,(pv_rad)
        cp c
        jr nz,.do
        ld de,(pv_win)
        or a
        sbc hl,de
        ret z
        add hl,de
.do:    ld a,b
        ld (pv_rows),a
        ld (pv_win),hl
        ld de,16
        ld bc,PW-16
        call PATCH              ; (made by make_patcher: down to the radar's rows)
        call rad_rows           ; (those, in the twin banks)
        jp bezel_over
; the blit from a picture of 32-byte rows at HL (the front end)
blit_lin:
        ld ix,blit+5
        ld de,16
        ld b,128
.l:     ld (ix+0),l
        ld (ix+1),h
        push de
        ld de,26
        ld a,b                  ; (the radar's rows: two addresses a half)
        cp 128-2*RAD_Y+1
        jr nc,.n
        ld a,l
        add a,8
        ld (ix+7),a
        ld a,h
        adc a,0
        ld (ix+8),a
        ld e,29
.n:     add ix,de
        pop de
        add hl,de
        djnz .l
        ret
; The bezels: the score (left half of the HUD) drops while play is stopped
; or quiet in midfield, the message (right half) while there is one.  They
; slide a row a frame: the top rows of the blit read the HUD's last rows.
bezel:  ld a,(msgno)
        ld c,a                  ; (the message wanted)
        ld hl,celeb             ; only when play stops: a message (kick-off,
        or (hl)                 ;  throw-in, corner, goal kick, goal, half
        jr z,.quiet             ;  time) or a celebration
        ld a,BZ_HOLD
        ld (sc_hold),a
.quiet: ld hl,sc_hold           ; (it stays a moment after)
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        ld b,a                  ; (not while the crowd jumps: it would hide it)
        ld a,(crowd_t)
        or a
        ld a,b
        jr z,$+3
        xor a
        ld hl,sc_rows
        call bz_slide
        ld a,c
        ld hl,ms_rows
        jp bz_slide
bezel_over:
        ld a,(sc_rows)
        ld hl,HUDS
        ld de,blit+5
        call .over
        ld a,(ms_rows)
        ld hl,HUDS+16
        ld de,blit+5+26
; the top A rows of one half read the HUD's last A rows
.over:  or a
        ret z
        ld b,a
        ld a,HUDROWS
        sub b
        rrca                    ; *32
        rrca
        rrca
        add a,l
        ld l,a
.o:     ex de,hl
        ld (hl),e
        inc hl
        ld (hl),d
        push bc
        ld bc,52-1
        add hl,bc
        ex de,hl
        ld bc,HUDW
        add hl,bc
        pop bc
        djnz .o
        ret
; (HL) a row nearer HUDROWS if A <> 0, else nearer 0
bz_slide:
        or a
        ld a,(hl)
        jr z,.up
        cp HUDROWS
        ret nc
        inc (hl)
        ret
.up:    or a
        ret z
        dec (hl)
        ret

; Put back what the people and the ball covered, last first.
restore:                        ; (each: the address, then its 5 rows of 2)
        ld (sp_save),sp
        ld hl,(sv_ptr)
        ld de,PW-1
.l:     ld bc,-12               ; the one before
        add hl,bc
        ld a,h
        cp SAVE/256
        jr c,.done
        ld sp,hl
        ld (.n+1),hl
        pop hl
        dup 4
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
        add hl,de
        edup
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
.n:     ld hl,0
        jp .l
.done:  ld sp,(sp_save)
        ld hl,SAVE
        ld (sv_ptr),hl
        ret
        ASSERT (SAVE & 255) == 0

; HL = an address in the copy: save the 2 x 5 bytes there.
save_block:
        ex de,hl
        ld hl,(sv_ptr)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ex de,hl
        dup 5
        ldi
        ldi
        ld bc,PW-2
        add hl,bc
        edup
        ld (sv_ptr),de
        ret

draw_objects:                   ; (each frame recorded for the replay)
        call rec_begin
        call cull_set
        call .all
        jp rec_commit
.all:   ld ix,PEOPLE
        ld b,0
.l:     push bc
        ld a,b
        and 3
        call z,sync_poll
        call draw_person
        ld de,16
        add ix,de
        pop bc
        inc b
        ld a,b
        cp NPEOPLE
        jr nz,.l
        ld a,(p2blk+poss-pblk)  ; the controlled players' arrows
        ld e,a
        ld a,(p2blk+ctrl-pblk)
        ld c,3                  ; (the second player's red, flashing blue)
        ld d,2
        call .mark
        ld a,(twoplay)          ; (the first's yellow, flashing red, or blue
        or a                    ;  with two players)
        ld d,3
        jr z,$+3
        dec d
        ld a,(poss)
        ld e,a
        ld a,(ctrl)
        ld c,1
        call .mark
        jp .ball
.mark:  cp NPEOPLE
        ret nc
        ld b,a
        ld a,e                  ; he has the ball: a big arrow, steady
        and 2
        ld (bigarrow),a
        jr nz,.ms
        ld a,(frame_no)         ; else a small one that flashes (a change
        and 8                   ;  every 8 frames)
        jr z,.ms
        ld c,d
.ms:    ld a,b
        push bc
        call person_ix
        ld l,(ix+2)
        ld h,(ix+3)
        call vzx
        jr nc,.m1
        pop bc
        ret
.m1:    push af
        ld l,(ix+0)
        ld h,(ix+1)
        call vzy
        pop de
        pop bc
        ret c
        sub 7                   ; an arrow a row clear of his head
        ret c
        ld e,a
        dec d                   ; (D = his x)
        ld a,(bigarrow)
        or a
        ld a,c
        jr z,.sm
        dec d
        dec e
        or 3*4
        jp stamp
.sm:    or 2*4
        jr stamp
.ball:  ld hl,(by_)
        call vzx
        ret c
        ld (dbx),a
        ld hl,(bx_)
        call vzy
        ret c
        ld (dby),a
        ld hl,(bz)              ; raised by its height
        call half_iso
        ld c,(hl)
        ld a,(dby)
        ld e,a
        ld a,c                  ; a blue shadow: under it on the ground, or
        or a                    ;  where it will come down
        jr nz,$+3
        inc e
        ld a,(dbx)
        ld d,a
        ld a,e
        cp PITCHH
        push bc
        ld a,2
        call c,stamp
        pop bc
        ld a,(dby)
        sub c
        ret c
        dec a
        ld e,a
        ld a,(dbx)
        ld d,a
        call ball_col
        or 1*4
        jp ball_at

; Stamp a small shape: A = shape * 4 + colour, D = x, E = y (VZ pixels in the
; world) of its top left.  One save block, however many pixels.
stamp:  push af
        or SP_DOT
        call rec_add            ; (recorded for the replay)
        pop af
        ld c,a
        ld a,d
        ld hl,camx
        sub (hl)
        add a,4
        cp 128+4
        ret nc
        ld a,e
        ld hl,camy
        sub (hl)
        add a,2
        cp VIEWH+2
        ret nc
        ld a,d
        ld hl,view_k
        sub (hl)
        ret c
        ld d,a                  ; the pixel in the copy
        push bc
        ld l,e
        ld h,0
        add hl,hl
        ld bc,pitch_rows
        add hl,bc
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld bc,(view_base)
        add hl,bc
        ld a,d
        rrca
        rrca
        and $3F
        ld c,a
        ld b,0
        add hl,bc
        push hl
        push de
        call save_block
        pop de
        pop hl
        pop bc
        ld a,c                  ; B = 4 pixels of the colour
        and 3
        ld b,a
        add a,a
        add a,a
        or b
        ld b,a
        rlca
        rlca
        rlca
        rlca
        or b
        ld b,a
        ld a,c
        and 12
        add a,a
        ld e,a
        ld a,d
        and 3
        ld d,0
        ld ix,SHAPES
        add ix,de
        ld e,a                  ; pixels to shift it by
.r:     ld d,(ix+0)
        ld c,(ix+1)
        ld a,d
        or a
        ret z
        ld a,e
        or a
        jr z,.d
.s:     srl d
        rr c
        srl d
        rr c
        dec a
        jr nz,.s
.d:     ld a,b
        xor (hl)
        and d
        xor (hl)
        ld (hl),a
        inc hl
        ld a,b
        xor (hl)
        and c
        xor (hl)
        ld (hl),a
        ld a,PW-1
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        inc ix
        inc ix
        jr .r
SHAPES: db $F0,0, 0,0, 0,0, 0,0                 ; 0 the ball's shadow
        db $F0,0, $F0,0, 0,0, 0,0               ; 1 the ball
        db $FC,0, $30,0, 0,0, 0,0               ; 2 an arrow
        db $FF,$C0, $3F,0, $0C,0, 0,0           ; 3 a big one: he has the ball

; One pixel: A = VZ x, B = VZ y (world), C = colour, if in the view.
plot_only:
        ld e,a
        ld hl,camx
        sub (hl)
        ret c
        cp 128
        ret nc
        ld a,b
        ld hl,camy
        sub (hl)
        ret c
        cp VIEWH
        ret nc
        ld a,e
        ld hl,view_k
        sub (hl)
        ret c
        ld e,a                  ; the pixel in the copy
        ld l,b
        ld h,0
        add hl,hl
        push de
        ld de,pitch_rows
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,(view_base)
        add hl,de
        pop de
        ld a,e
        rrca
        rrca
        and $3F
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        push hl
        push bc
        push de
        call save_block
        pop de
        pop bc
        pop hl
        ld a,e
        and 3
        ld b,a
        ld a,c
        rrca
        rrca
        ld d,$3F
        inc b
.s:     dec b
        jr z,.d
        rrca
        rrca
        rrc d
        rrc d
        jr .s
.d:     ld e,a
        ld a,(hl)
        and d
        or e
        ld (hl),a
        ret

; The view in the high bytes of positions (1/16 iso px), with a margin, so
; draw_person can pass over most of those off the screen at once: y high =
; (VZ x + 10) / 8 (cull_x), x high = (VZ y - 14) / 4 (cull_y).  Each
; pair is [lo, hi + 1).
cull_set:
        ld a,(camx)
        rrca
        rrca
        rrca
        and $1F
        ld (cull_x),a
        add a,19
        ld (cull_x+1),a
        ld a,(camy)             ; rows camy - 7 to camy + VIEWH + 20 (jumpers)
        sub GTOP+7
        jr nc,$+3
        xor a
        srl a
        srl a
        ld (cull_y),a
        ld a,(camy)
        add a,VIEWH+20-GTOP
        srl a
        srl a
        inc a
        ld (cull_y+1),a
        ret

; Person IX, index B.
draw_person:
        ld a,(ix+3)             ; far off the screen: nothing to do
        ld hl,cull_x
        cp (hl)
        ret c
        inc hl
        cp (hl)
        ret nc
        ld a,(ix+1)
        inc hl
        cp (hl)
        ret c
        inc hl
        cp (hl)
        ret nc
        ld l,(ix+2)
        ld h,(ix+3)
        call vzx
        ret c
        ld c,a
        ld hl,camx
        sub (hl)                ; screen x of the feet
        jr nc,.xr
        cp 254
        ret c
        jr .xok
.xr:    cp 130
        ret nc
.xok:   ld a,c                  ; the world pixel of the left column
        sub 2
        ret c
        ld (dp_x),a
        ld l,(ix+0)
        ld h,(ix+1)
        call vzy
        ret c
        cp GTOP+3               ; (off the far side: not up on the signs)
        jr nc,$+4
        ld a,GTOP+3
        ld c,a
        ld a,(celeb)            ; anyone in the air?
        ld hl,jumpers
        or (hl)
        ld a,c
        jr z,.nolift
        ld hl,PHT               ; lifted by a jump
        ld a,b
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        rrca
        rrca
        rrca
        and $1F
        ld l,a
        ld h,DIVT/256
        ld a,c
        sub (hl)
        ret c
.nolift:
        ld c,a
        ld hl,camy
        sub (hl)                ; the view's row of the feet
        ret c
        cp VIEWH+4
        ret nc
        ld a,c
        sub 4                   ; the top row
        ret c
        ld (dp_y),a
        ; frame: a pose, else running or standing
        ld a,(ix+15)
        or a
        jr z,.np
        add a,2
        jr .fr
.np:    ld a,(ix+13)
        or a
        jr z,.fr
        ld a,(ix+12)
        rlca
        and 1
        inc a
.fr:    ld c,a                  ; facing: along the pitch, or to the screen
        ld a,(ix+11)
        rrca
        rrca
        rrca
        or c
        ld l,a
        ld h,FACET/256
        ld c,(hl)
                                ; C = frame, B = kit, D = x, E = top row
        ld b,(ix+8)
        ld a,(dp_x)
        ld d,a
        ld a,(dp_y)
        ld e,a
; Sprite: kit B, frame C, its left column at world x D and its top at row E.
; Recorded for the replay (kit * 32 + frame, x, y), then drawn.
draw_spr:
        ld hl,(rec_ptr)
        ld a,b
        rrca
        rrca
        rrca
        or c
        ld c,a                  ; C = kit * 32 + frame
        ld (hl),a
        ld a,l
        cp (REC_BUF&255)+3+RECMAX*3
        jr nc,.nr
        inc l
        ld (hl),d
        inc l
        ld (hl),e
        inc l
        ld (rec_ptr),hl
.nr:    ld a,d                  ; the copy's pixel of the left column
        ld hl,view_k
        sub (hl)
        ret c
        ld (dp_cx),a
        ld l,e
        ld h,0
        add hl,hl
        ld de,pitch_rows
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,(view_base)
        add hl,de
        ld a,(dp_cx)
        rrca
        rrca
        and $3F
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        push hl                 ; destination
        ld l,c                  ; HL = spr_addr[kit * 32 + frame] + shift * 20
        ld h,0
        add hl,hl
        ld de,spr_addr
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(dp_cx)
        and 3
        ld e,a
        add a,a
        add a,a
        add a,e
        add a,a
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld (sp_save),sp         ; (the destination is on the stack)
        ex de,hl
        pop bc
        ld hl,(sv_ptr)          ; save what it covers as it draws: the
        ld (hl),c               ;  address, then the bytes
        inc hl
        ld (hl),b
        inc hl
        ex de,hl
        ld sp,hl                ; SP = the sprite: mask, data
        ld h,b
        ld l,c
R = 0
        dup 5
        pop bc
        ld a,(hl)
        ld (de),a
        inc de
        and c
        or b
        ld (hl),a
        inc hl
        pop bc
        ld a,(hl)
        ld (de),a
        inc de
        and c
        or b
        ld (hl),a
        IF R < 4
        ld bc,PW-1
        add hl,bc
        ENDIF
R = R+1
        edup
        ld (sv_ptr),de
        ld sp,(sp_save)
        pop bc
        ret

; The HUD bar: the teams and score on the left, a message in the middle,
; the clock on the right.  Drawn into HUDS only when something in it changes.
draw_hud:
        ld a,(msgno)
        cp MSG_GOAL
        jr nz,.k
        ld a,(frames)           ; (GOAL! flashes)
        and 4
        add a,MSG_GOAL
.k:     ld hl,hud_key
        ld c,0
        cp (hl)
        jr z,$+3
        inc c
        ld (hl),a
        inc hl
        ld a,(score)
        cp (hl)
        jr z,$+3
        inc c
        ld (hl),a
        inc hl
        ld a,(score+1)
        cp (hl)
        jr z,$+3
        inc c
        ld (hl),a
        inc hl
        ld a,(gmin)
        cp (hl)
        jr z,$+3
        inc c
        ld (hl),a
        ld a,c
        or a
        ret z
        ld hl,hud_buf
        ld a,(score)
        inc a
        ld (hl),a
        inc hl
        ld (hl),11              ; -
        inc hl
        ld a,(score+1)
        inc a
        ld (hl),a
        inc hl
        ld a,(gmin)
        ld b,0
.ten:   cp 10
        jr c,.u
        sub 10
        inc b
        jr .ten
.u:     inc a
        ld c,a
        ld a,b
        or a
        jr z,$+3
        inc a
        ld (hl),a
        inc hl
        ld (hl),c
        inc hl
        ld (hl),12              ; '
        ld hl,gtab
        ld (gt_ptr),hl
        ld hl,tcodes
        ld de,HUDS
        ld b,3
        call draw_text
        ld hl,hud_buf
        ld de,HUDS+4
        ld b,3
        call draw_text
        ld hl,tcodes+3
        ld de,HUDS+8
        ld b,3
        call draw_text
        ld hl,hud_buf+3
        ld de,HUDS+12
        ld b,3
        call draw_text
        ld a,(msgno)            ; MSGS + msgno * 10 (0: keep the last, sliding away)
        or a
        ret z
        ld l,a
        ld h,0
        add hl,hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ld de,MSGS
        add hl,de
        ld de,gtab
        ld a,(msgno)
        cp MSG_GOAL
        jr nz,.c
        ld a,(frames)
        and 4
        jr z,.c
        ld de,gtab2
.c:     ld (gt_ptr),de
        ld de,HUDS+19
        ld b,10
; HL = glyph codes, B = how many, DE = top left in the HUD: a box 6 rows
; high, a byte (4 pixels) a glyph.
draw_text:
.c:     call sync_poll          ; (it is slow: don't miss the sync's start)
        push bc
        push hl
        ld a,(hl)
        ld l,a
        ld h,0
        ld b,h
        ld c,l
        add hl,hl
        add hl,hl
        add hl,bc
        ld bc,font
        add hl,bc
        push de
        ld bc,(gt_ptr)
        ld a,(bc)               ; (entry 0: the background)
        ld (de),a
        ld b,5
.r:     ld a,e
        add a,HUDW
        ld e,a
        jr nc,$+3
        inc d
        push hl
        ld a,(hl)
        ld hl,(gt_ptr)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ld (de),a
        pop hl
        inc hl
        djnz .r
        pop de
        inc de
        pop hl
        inc hl
        pop bc
        djnz .c
        ret

; 3 font bits to a byte: yellow on blue (gtab), blue on yellow (gtab2)
gtab:
G = 0
        dup 8
        db ((2-((G>>2)&1))<<6)|((2-((G>>1)&1))<<4)|((2-(G&1))<<2)|2
G = G+1
        edup
gtab2:
G = 0
        dup 8
        db ((1+((G>>2)&1))<<6)|((1+((G>>1)&1))<<4)|((1+(G&1))<<2)|1
G = G+1
        edup

; the goal flash: colour set 1 every other few frames early in the pause
goal_flash:
        ld b,LATCH_N
        ld a,(celeb)
        or a
        jr z,.s
        ld a,(goalwait)
        cp 66
        jr c,.s
        ld a,(frames)
        and 4
        jr z,.s
        ld b,LATCH_F
.s:     ld a,b
        ld (latch_v),a
        ret

game_init:
        ld hl,mvars             ; a fresh match
        ld de,mvars+1
        ld bc,vars_end-mvars-1
        ld (hl),0
        ldir
        ld a,$FF                ; (draw the HUD the first time)
        ld (hud_key),a
        ld ix,PEOPLE
        ld iy,HOMES
        ld b,NPEOPLE
.p:     ld l,(iy+0)
        ld h,(iy+1)
        ld (ix+4),l
        ld (ix+5),h
        ld l,(iy+2)
        ld h,(iy+3)
        ld (ix+6),l
        ld (ix+7),h
        ld a,(iy+5)
        ld (ix+10),a            ; keeper
        ld a,(iy+4)
        ld (ix+14),a            ; team (4: the referee)
        ld c,4                  ; kit: team + 2 for a keeper, 4 the referee
        cp 4
        jr z,.k
        ld c,a
        ld a,(ix+10)
        add a,a
        add a,c
        ld c,a
.k:     ld (ix+8),c
        ld de,16
        add ix,de
        ld de,6
        add iy,de
        djnz .p
        ld a,$FF                ; nobody controlled until a key or the stick is used
        ld (recv),a
        ld (ctrl),a
        ld (chase0),a
        ld (chase1),a
        ld (fdy),a              ; facing upfield
        ld (p2blk+ctrl-pblk),a  ; (the second player: the other side, facing
        ld a,1                  ;  his way upfield)
        ld (p2blk+humteam-pblk),a
        ld (p2blk+pcur-pblk),a
        ld (p2blk+fdy-pblk),a
        ld a,2
        ld (kcool),a
        ld (dt),a
        ld a,1
        ld (mode),a
        ld (half),a
        call kickoff
        ld a,(PITCHW-128)/2
        ld (camx),a
        ld a,11
        ld (camy),a
        ld hl,SAVE
        ld (sv_ptr),hl
        jp set_view

; IX = PEOPLE + A * 16
person_ix:
        push hl
        push de
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,PEOPLE
        add hl,de
        push hl
        pop ix
        pop de
        pop hl
        ret

abs_hl: bit 7,h                 ; HL = |HL|, A = 1 if it was negative
        ld a,0
        ret z
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
        ld a,1
        ret
sra_hl: sra h
        rr l
        ret
shl4:   add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret
shr4:   ld a,l                  ; HL >>= 4 (unsigned)
        and $F0
        ld l,a
        ld a,h
        and $0F
        or l
        rrca
        rrca
        rrca
        rrca
        ld l,a
        ld a,h
        rrca
        rrca
        rrca
        rrca
        and $0F
        ld h,a
        ret
rand:   ld hl,(rng)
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
        ld (rng),hl
        ret

        include "game.asm"
        include "team.asm"
        include "people.asm"
        include "celeb.asm"
        include "flow.asm"
        include "sound.asm"
        include "replay.asm"
        include "gen_data.inc"

; ---------------------------------------------------------------------------
; Start-up code, run once: the per-match variables (mvars, cleared by
; game_init) are laid over it afterwards.
; ---------------------------------------------------------------------------
init_code:
; HL = packed pitch, DE = where it goes (see tools/gen.py)
unpack:
.l:     ld a,(hl)
        inc hl
        cp $80
        jr c,.lit
        ld bc,-PW
        cp $C0
        jr c,.cp
        ld bc,-PW*8
.cp:    and $3F
        push hl
        ld h,d
        ld l,e
        add hl,bc
        inc a
        ld c,a
        ld b,0
        ldir
        pop hl
        jr .chk
.lit:   inc a
        ld c,a
        ld b,0
        ldir
.chk:   push hl
        ld hl,BB+PSZ
        or a
        sbc hl,de
        pop hl
        jr nz,.l
        ret

; the four shifted pitches in the upper banks
make_pitches:
        xor a
.s:     ld (tmp),a
        ld c,MAP0
        cp 2
        jr c,.b0
        ld c,MAP1
.b0:    ld a,c
        out (MAPPER),a
        ld de,PBASE
        ld a,(tmp)
        rra
        jr nc,.c0
        ld de,PBASE+PSZ
.c0:    ld hl,BB
        ld bc,PSZ
        ldir
        ld hl,BB+PSZ-1          ; shift the source a pixel (2 bits) left
        ld c,PITCHH
.row:   ld e,2
.bit:   push hl
        or a
        ld b,PW
.byte:  rl (hl)
        dec hl
        djnz .byte
        pop hl
        dec e
        jr nz,.bit
        ld de,-PW
        add hl,de
        dec c
        jr nz,.row
        ld a,(tmp)
        inc a
        cp 4
        jr nz,.s
        ret

; PATCH: for each half row of the view, ld (operand),hl then add hl,de or
; add hl,bc, to set the blit's source addresses.
make_patcher:
        ld hl,PATCH
        ld de,blit+5
        ld b,2*RAD_Y            ; (the radar's rows: rad_rows)
        ld c,0
.l:     ld (hl),$22             ; ld (nn),hl
        inc hl
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld a,c
        xor 1
        ld c,a
        ld (hl),$19             ; add hl,de (to the second half)
        jr nz,$+4
        ld (hl),$09             ; add hl,bc (to the next row)
        inc hl
        push hl
        ld hl,26
        add hl,de
        ex de,hl
        pop hl
        djnz .l
        ld (hl),$C9
        ret

; the bezels: blue, red along the foot and the inner edges
hud_init:
        ld hl,HUDS
        ld de,HUDS+1
        ld bc,HUDW*(HUDROWS-1)-1
        ld (hl),$AA
        ldir
        inc hl
        inc de
        ld (hl),$FF
        ld bc,HUDW-1
        ldir
        ld hl,HUDS+15           ; the bezels' inner edges, red
        ld de,HUDW
        ld b,HUDROWS-1
.e:     ld (hl),$AB
        inc hl
        ld (hl),$EA
        dec hl
        add hl,de
        djnz .e
        ld a,$FF
        ld (hud_key),a
        ret

        include "sd.asm"
init_end:
code_end:
        OUTEND

; ---------------------------------------------------------------------------
; variables (cleared at start-up; from mvars, at each kick-off)
; ---------------------------------------------------------------------------
        ORG init_code           ; (over the start-up code)
mvars:
; One player's control (both players have one: the second player's is kept
; in p2blk and swapped in by pswap while his man moves or plays the ball).
pblk:
inp:       db 0                 ; this frame's input
fedge:     db 0                 ;  FIRE just pressed
human:     db 0                 ;  fields until he counts as gone
humteam:   db 0                 ; the side he plays for
ctrl:      db 0                 ; the man he controls ($FF: nobody)
slide:     db 0
svx:       db 0
svy:       db 0
fdx:       db 0                 ; the way he faces
fdy:       db 0
pcur:      db 0                 ; 0 the first player, 1 the second
poss:      db 0                 ; 2 his man has the ball, 1 a pass is on its way to him
fbuf:      db 0                 ; fields a press of FIRE (or chip) still waits for a touch
fkey:      db 0                 ;  and which it was (bits 6 and 7, as inp)
PBLK    equ $-pblk
p2blk:     ds PBLK
prevfire2: db 0
bigarrow:  db 0
bhist:     ds 6                 ; where the ball was drawn in the last 3 frames (x, y)
aft_p:     db 0                 ; whose kick the aftertouch is for
crowd_t:   db 0                 ; frames the crowd jumps for (a goal)
crowd_on:  db 0
rad_mode:  db 0                 ; R: the radar 0 near goal, 1 always, 2 never
rad_prev:  db 0
rad_w:     db 0                 ; where it is wanted: 0 nowhere, 1 right, 2 left
rad_k:     db 0                 ; rows of it showing (0-15), + 16 on the left
pv_rad:    db 0                 ;  (as the blit is set)
pv_win:    dw 0                 ; the window and bezel rows the blit is set for
pv_rows:   db 0
rec_off:   db 0                 ; replay.asm: 1 = stopped (a goal)
rec_tail:  db 0
rec_slot:  db 0
rec_cnt:   db 0
rec_n:     db 0
rec_ptr:   dw 0
rp_slot:   db 0
rp_left:   db 0
swapd:     db 0                 ; 1: the second half, ends changed
snd_t:     db 0                 ; sound.asm
snd_id:    db 0
snd_p:     dw 0
snd_base:  db 0
snd_mask:  db 0
aft_t:     db 0                 ; aftertouch fields left
sc_rows:   db 0                 ; the bezels' rows showing
ms_rows:   db 0
sc_hold:   db 0
camx:      db 0
camy:      db 0
camtx:     db 0
camty:     db 0
view_k:    db 0
view_base: dw 0
sv_ptr:    dw 0
msgno:     db 0
frames:    db 0
prevfire:  db 0
lastteam:  db 0
kicker:    db 0
st_shots:  db 0,0
st_saves:  db 0,0
st_goals:  db 0
celeb:     db 0
scorer:    db 0
celteam:   db 0
cflagx:    dw 0
cflagy:    dw 0
jumpers:   db 0
PHT:       ds NPEOPLE           ; height (1/4 iso px), then
PVZ:       ds NPEOPLE           ;  its speed
bz:        dw 0
bvz:       dw 0
zband:     db 0
prevk:     db 0
rs_held:   db 0
mode:      db 0
half:      db 0
gmin:      db 0
gfld:      dw 0
gw_next:   db 0
kfree:     db 0
kox:       dw 0
koy:       dw 0
ra_depth:  dw 0
POSET:     ds NPEOPLE           ; fields left of each person's pose
recv:      db 0
kteam:     db 0
rs_type:   db 0
rs_taker:  db 0
rs_timer:  db 0
rs_walk:   db 0
pt_mode:   db 0
pt_team:   db 0
pt_who:    db 0
kcool:     db 0
goalwait:  db 0
score:     db 0,0
bestd:     dw 0
best0:     dw 0
best1:     dw 0
bvx:       dw 0
bvy:       dw 0
bx_:       dw 0
by_:       dw 0
tx:        dw 0
ty:        dw 0
s_pos:     dw 0
s_spd:     db 0
s_adx:     dw 0
s_ady:     dw 0
s_sx:      db 0
s_sy:      db 0
s_mx:      dw 0
s_my:      dw 0
chase0:    db 0
chase1:    db 0
cur_i:     db 0
dt:        db 0
VX:        ds NPEOPLE*3         ; then VY, VSPD
PEOPLE:    ds NPEOPLE*16
vars_end:
        ORG SYSV+40             ; (the variables kept between matches, in the
vars_start:                     ;  scratch area by SYSV)
frame_no:  db 0
fields:    db 0
insync:    db 0
latch_v:   db 0
tmp:       db 0
tmpw:      dw 0
sp_save:   dw 0
rng:       dw 0
team0:     db 0                 ; (set by the front end) our team
team1:     db 0                 ;  and the computer's
demo:      db 0                 ; 1: the computer plays both sides
twoplay:   db 0                 ; 1: two players
mlen:      db 0                 ; options: match length 0-2 (4, 6, 10 minutes)
skill:     db 0                 ;  the computer: 0 easy, 1 normal, 2 hard
sndoff:    db 0                 ;  1: no sound
fpm:       dw 0                 ;  fields a game minute, by mlen
gameover:  db 0                 ; 1: back to the title
tcodes:    ds 6                 ; the teams' three-letter codes, as glyphs
; (scratch for kicks and passes: always set before use)
kv_s:      db 0
kv_dx:     dw 0
kv_dy:     dw 0
kv_ax:     dw 0
kv_ay:     dw 0
kv_d:      dw 0
pt_best:   dw 0
pt_dx:     dw 0
pt_dy:     dw 0
pt_al:     dw 0
wg_d:      dw 0                 ; wing.asm
wg_s:      db 0

pvars_end:
        ASSERT vars_end <= $B780
        ASSERT pvars_end <= REC_BUF

; ---------------------------------------------------------------------------
; Code at the top of both upper banks, past the pitch copies, so it is there
; whichever is mapped.  SOCDATA.DAT loads it into each.
; ---------------------------------------------------------------------------
TWIN    equ PBASE+2*PSZ
        OUTPUT "../build/twin.bin"
        ORG TWIN
; The radar, in the bottom corner away from the ball, 32 x 15 pixels.
; The blit takes the first or the last 8 bytes of the bottom rows from RB.
; The dots are moved a few a frame: a player in his shirt colour (1 dot = 16 x 24 iso px)
; and the ball, blinking.
RT_ROW  equ RTAB                ; x high -> the dot's row in RB (+ 8)
RT_COLB equ RTAB+$20            ; y high -> its byte
RT_COLM equ RTAB+$48            ; y high -> its pixel's mask
RT_PAT  equ RTAB+$70            ; per kit: its shirt colour in 4 pixels
RT_PAT4 equ RTAB+$78            ; colour -> 4 pixels
RT_DOTS equ RTAB+$80            ; each dot's place in RB (low byte), mask
radar:  ld a,(rad_k)            ; (none of it showing, nor about to)
        and 15
        ld hl,rad_w
        or (hl)
        ret z
rad_sp:
        ld a,(frame_no)         ; (each frame 3 of the players: 0, 8, 16,
        and 7                   ;  then 1, 9, 17 ...)
        ld b,a
        call z,.pats
        ld a,b
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld ix,PEOPLE
        add ix,de
.g:     ld a,b
        cp NPEOPLE-1            ; (not the referee)
        jr nc,.ball
        push bc
        ld a,(ix+8)             ; his shirt
        add a,RT_PAT&255
        ld l,a
        ld h,RTAB/256
        ld c,(hl)
        ld d,(ix+1)
        ld e,(ix+3)
        call .mv
        ld de,128
        add ix,de
        pop bc
        ld a,b
        add a,8
        ld b,a
        jr .g
.ball:  ld b,NPEOPLE-1          ; the ball, blinking
        ld a,(bx_+1)
        ld d,a
        ld a,(by_+1)
        ld e,a
        ld a,(frame_no)
        and 8
        ld c,a
        jr z,.mv
        ld c,$55
; dot B: off its old place, and onto D = x high, E = y high (1/16 iso px)
; in colour C (4 pixels), unless C = 0
.mv:    ld a,b
        add a,a
        add a,RT_DOTS&255
        ld l,a
        ld h,RTAB/256
        push hl
        ld a,(hl)               ; the old pixel back as the empty radar has it
        inc hl
        ld b,(hl)
        ld l,a
        ld h,RT/256
        ld a,(hl)
        dec h
        xor (hl)
        and b
        xor (hl)
        ld (hl),a
        pop hl
        ld a,c
        or a
        ret z
        push hl
        ld h,RTAB/256
        ld a,d
        cp 32
        jr c,$+4
        ld a,31
        ld l,a
        ld d,(hl)               ; the row
        ld a,e
        cp 40
        jr c,$+4
        ld a,39
        add a,RT_COLB&255
        ld l,a
        ld a,(hl)
        add a,d
        ld e,a                  ; RB's low byte
        ld a,l
        add a,RT_COLM-RT_COLB
        ld l,a
        ld b,(hl)               ; the mask
        pop hl
        ld (hl),e
        inc hl
        ld (hl),b
        ld l,e
        ld h,RB/256
        ld a,c
        xor (hl)
        and b
        xor (hl)
        ld (hl),a
        ret
; the kits' shirts in 4 pixels
.pats:  ld hl,kit_cols+2
        ld de,RT_PAT
        ld c,NKIT
.k:     push hl
        ld a,(hl)
        add a,RT_PAT4&255
        ld l,a
        ld h,RTAB/256
        ld a,(hl)
        ld (de),a
        inc de
        pop hl
        ld a,l
        add a,5
        ld l,a
        jr nc,$+3
        inc h
        dec c
        jr nz,.k
        ret

; at start-up: the empty radar, a yellow edge, and the tables
radar_init:
        ld hl,RT
        ld de,RT+1
        ld bc,RAD_H*8-1
        ld (hl),0
        ldir
        ld hl,RT
        call .row
        ld hl,RT+(RAD_H-1)*8
        call .row
        ld hl,RT+8
        ld b,RAD_H-2
        ld de,7
.ed:    ld (hl),$40
        add hl,de
        ld (hl),$01
        inc hl
        djnz .ed
        ld hl,RT
        ld de,RB
        ld bc,RAD_H*8
        ldir
        ld hl,RT_ROW            ; rows: x high * 5 / 8, 0-12
        ld c,0
.rw:    ld a,c
        add a,a
        add a,a
        add a,c
        rrca
        rrca
        rrca
        and $1F
        cp 13
        jr c,$+4
        ld a,12
        inc a
        rlca
        rlca
        rlca
        ld (hl),a
        inc hl
        inc c
        ld a,c
        cp 32
        jr nz,.rw
        ld c,0                  ; columns: y high - 2, 0-29, past the edge
.cl:    ld a,c
        sub 2
        jr nc,$+3
        xor a
        cp 30
        jr c,$+4
        ld a,29
        inc a
        ld b,a
        ld a,c
        add a,RT_COLB&255
        ld l,a
        ld h,RTAB/256
        ld a,b
        rrca
        rrca
        and 7
        ld (hl),a
        ld a,l
        add a,RT_COLM-RT_COLB
        ld l,a
        ld a,b
        and 3
        ld b,a
        inc b
        ld a,$C0
.m:     dec b
        jr z,.m1
        rrca
        rrca
        jr .m
.m1:    ld (hl),a
        inc c
        ld a,c
        cp 40
        jr nz,.cl
        ld hl,RT_PAT4
        ld (hl),$00
        inc hl
        ld (hl),$55
        inc hl
        ld (hl),$AA
        inc hl
        ld (hl),$FF
        ld hl,RT_DOTS           ; (no dots yet)
        ld b,2*NPEOPLE
        ld (hl),0
        inc hl
        djnz $-3
        ld hl,DIVT              ; i * 2 / 3
        ld c,0
        ld d,0
.dv:    ld (hl),c
        ld a,l
        or a
        jr z,.d0                ; (steps of 0, 1, 1)
        inc d
        ld a,d
        cp 3
        jr nz,.d1
        ld d,0
.d0:    jr .d2
.d1:    inc c
.d2:    inc l
        jr nz,.dv
        ret
.row:   ld b,8
        ld (hl),$55
        inc hl
        djnz $-3
        ret
;
; Each frame, before set_view: the R key, where the radar should be, and
; its slide, two rows a frame.  Near a goal it comes up in the far corner.
rad_tick:
        ld a,($68FE)            ; R: near goal, always, never
        cpl
        and $20
        ld hl,rad_prev
        ld b,(hl)
        ld (hl),a
        cp b
        jr z,.nk
        or a
        jr z,.nk
        ld hl,rad_mode
        inc (hl)
        ld a,(hl)
        cp 3
        jr c,.nk
        ld (hl),0
.nk:    ld a,(rec_off)          ; the crowd cheering, the replay: gone at once
        ld hl,crowd_t
        or (hl)
        ld hl,crowd_on
        or (hl)
        jr z,.go
        xor a
        ld (rad_w),a
        ld (rad_k),a
        ret
.go:    ld hl,rad_w             ; (kept, between the two lines of each test)
        ld a,(by_+1)            ; 16 iso px
        bit 7,a
        jr z,$+3
        xor a
        ld c,a
        ld a,(rad_mode)
        dec a
        jr z,.all
        dec a
        jr z,.no
        ld a,c
        cp RAD_IN               ; within 70 iso px of a goal line: up
        jr c,.r
        cp 34-RAD_IN
        jr nc,.l
        cp RAD_IN+2             ; 32 further out: away
        jr c,.mv
        cp 34-RAD_IN-2
        jr nc,.mv
.no:    ld (hl),0
        jr .mv
.all:   ld a,c
        cp 16
        jr c,.r
        cp 18
        jr nc,.l
        ld a,(hl)
        or a
        jr nz,.mv
.r:     ld (hl),1
        jr .mv
.l:     ld (hl),2
.mv:    ld a,(rad_k)
        ld b,a
        and 15
        jr nz,.sh
        ld a,(hl)               ; none showing: start on the side wanted
        or a
        ret z
        dec a
        rrca
        rrca
        rrca
        rrca
        inc a
        jr .set
.sh:    ld c,a
        ld a,b                  ; showing on the side wanted?
        rlca
        rlca
        rlca
        rlca
        and 1
        inc a
        cp (hl)
        ld a,b
        jr z,.up
        sub 2                   ; no: down
        dec c
        jr nz,.set
        xor a
        jr .set
.up:    bit 3,c
        jr z,.u2
        ld a,c
        cp 15
        ret z
        ld a,b
.u2:    add a,2
.set:   ld (rad_k),a
        ret
RAD_IN  equ 7

; The blit's addresses for the radar's rows (HL = the first one's left
; half), two each half: the pitch's, then the radar's over its rows.
rad_rows:
        ld de,8
        ld a,(rad_k)
        ld c,a
        ld a,(pv_rad)
        cp c
        ld a,c
        ld (pv_rad),a
        jp nz,rad_all           ; (it moved: set all)
        and 15
        cp 15
        jp nz,rad_all
        ld a,c
        ld bc,PW-16
        bit 4,a
        jp nz,rad_left
RROW = RAD_Y                    ; up on the right: leave the addresses it has
        dup RAD_H
        ld (RADOP+58*(RROW-RAD_Y)),hl
        add hl,de
        ld (RADOP+58*(RROW-RAD_Y)+7),hl
        add hl,de
        ld (RADOP+58*(RROW-RAD_Y)+29),hl
        add hl,bc
RROW = RROW+1
        edup
        ret
rad_left:
        add hl,de
RROW = RAD_Y
        dup RAD_H
        ld (RADOP+58*(RROW-RAD_Y)+7),hl
        add hl,de
        ld (RADOP+58*(RROW-RAD_Y)+29),hl
        add hl,de
        ld (RADOP+58*(RROW-RAD_Y)+36),hl
        add hl,bc
RROW = RROW+1
        edup
        ret
rad_all:
        push bc
        ld bc,PW-24
RROW = RAD_Y
        dup RAD_H
        ld (RADOP+58*(RROW-RAD_Y)),hl
        add hl,de
        ld (RADOP+58*(RROW-RAD_Y)+7),hl
        add hl,de
        ld (RADOP+58*(RROW-RAD_Y)+29),hl
        add hl,de
        ld (RADOP+58*(RROW-RAD_Y)+36),hl
        add hl,bc
RROW = RROW+1
        edup
        pop bc
        ld a,c                  ; then its rows, from the bottom of the screen
        and 15
        ret z
        ld b,a
        ld ix,RADOP+58*RAD_H+36
        bit 4,c
        jr z,$+6
        ld ix,RADOP+58*RAD_H
        ld de,-58
        ld c,b
rad_o1: add ix,de
        djnz rad_o1
        ld b,c
        ld hl,RB
        ld de,58
rad_o2: ld (ix+0),l
        ld (ix+1),h
        ld a,l
        add a,8
        ld l,a
        add ix,de
        djnz rad_o2
        ret
        include "gen_twin.inc"
        include "wing.asm"
        include "control.asm"
        include "ball.asm"
        ALIGN 256
FACET:                          ; (ix+11) * 32 + frame -> the frame facing that way
        include "gen_face.inc"
        ASSERT $ <= $F780       ; (the replay's slots)
