; =====================================================================
;  FRONT END (game block): the title picture and its tune, the high
;  scores, the attract demos.  The title plays its tune, then a demo, the
;  high scores, the next demo, and the title again; SPACE (or fire) at the
;  title or the scores starts a game.
; =====================================================================

; ---------------------------------------------------------------- the title
; -> A = 0: a game, 1: the demo
title:  call t_draw
        call t_release
        ld hl,title_song
        call tp_play
        jr nz,.key
        ld a,1
        ret
.key:   call t_release
        xor a
        ret

; wait until SPACE and fire are let go
t_release:
.l:     call tp_key
        jr nz,.l
        ret

; the picture: glyphs to the PCG, the screen from its runs
t_draw: call display_off
        ld hl,t_glyphs
        ld a,0
        ld c,TG_N
.g:     ld b,128                ; a bank at a time
        ld a,c
        cp 128
        jr nc,.g1
        ld b,c
.g1:    push bc
        ld a,(tg_bank)
        call pcg_load10
        pop bc
        ld a,(tg_bank)
        inc a
        ld (tg_bank),a
        ld a,c
        sub b
        ld c,a
        jr nz,.g
        xor a
        ld (tg_bank),a
        ld hl,t_screen
        ld de,VIDEO
.r:     ld a,(hl)
        or a
        jr z,.rd
        ld b,a
        inc hl
.c:     push bc
        call win_screen
        ld a,(hl)
        ld (de),a
        call win_attr
        inc hl
        ld a,(hl)
        ld (de),a
        call win_col
        inc hl
        ld a,(hl)
        set 3,d
        ld (de),a
        res 3,d
        dec hl
        dec hl
        inc de
        pop bc
        djnz .c
        inc hl
        inc hl
        inc hl
        jr .r
.rd:    call win_screen
        ld hl,0
        ld (sstart),hl
        ld a,12
        out (P_CRTCA),a
        xor a
        out (P_CRTCD),a
        ld a,13
        out (P_CRTCA),a
        xor a
        out (P_CRTCD),a
        xor a
        ld (tframe),a
        ld (t_lastpose),a
        call t_monline
        call t_pressline
        jp display_on
tg_bank: db 0

; HL = text, DE = screen offset, C = colour: in the font bank (any screen)
t_print:
        ld a,(mono)
        or a
        jr z,.c
        ld c,WHITE
.c:     ld a,d
        or VIDEO >> 8
        ld d,a
.ch:    ld a,(hl)
        or a
        jr z,.e
        inc hl
        sub 32
        or $80
        ld b,a
        call win_screen
        ld a,b
        ld (de),a
        call win_attr
        ld a,BK_FONT
        ld (de),a
        call win_col
        set 3,d
        ld a,c
        ld (de),a
        res 3,d
        inc de
        jr .ch
.e:     jp win_screen

t_monline:
        ld hl,tx_monc
        ld a,(mono)
        or a
        jr z,.p
        ld hl,tx_monm
.p:     ld de,TMON_AT
        ld c,WHITE
        jp t_print
tx_monc: db "COLOUR MONITOR  (M = MONO) ",0
tx_monm: db "MONO MONITOR  (C = COLOUR) ",0

t_pressline:
        ld hl,tx_press
        ld a,(tframe)
        and 4
        jr z,.p
        ld hl,tx_blank
.p:     ld de,TPRESS_AT
        ld c,YELLOW
        jp t_print
tx_press: db "PRESS SPACE",0
tx_blank: db "           ",0

; after every note of the tune: the PRESS SPACE line, Bix's pose, a star
tframe: db 0
t_lastpose: db 0
t_anim: ld hl,tframe
        inc (hl)
        ld a,(hl)
        and 3
        call z,t_pressline
        call e_menukeys         ; M / C: the monitor
        ld a,(padnew)
        bit 6,a
        jr z,.k1
        ld a,1
        ld (mono),a
        call t_monline
        jr .k2
.k1:    bit 5,a
        jr z,.k2
        xor a
        ld (mono),a
        call t_monline
.k2:    ld a,(tframe)           ; Bix: a blink every 16 notes, his ear
        and 15                  ; every 32, a little dance at the end
        ld b,1
        cp 15
        jr z,.pose
        ld a,(tframe)
        and 31
        ld b,2
        cp 22
        jr z,.pose
        cp 23
        jr z,.pose
        ld b,0
        ld a,(tframe)
        cp 120
        jr c,.pose
        and 2
        jr z,.pose
        ld b,3
.pose:  ld a,b
        call t_pose
        ; a star twinkles
        call rnd8
        and 31
        cp TS_N
        ret nc
        add a,a
        ld l,a
        ld h,0
        ld de,tt_stars
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,d
        or $F8                  ; (the colour RAM)
        ld d,a
        call rnd8
        and 3
        ld hl,t_twc
        add a,l
        ld l,a
        jr nc,.tw
        inc h
.tw:    call win_col
        ld a,(mono)
        or a
        ld a,(hl)
        jr z,.tc
        and $0F
        cp GREY
        ld a,DGREY
        jr c,.tc
        ld a,WHITE
.tc:    ld (de),a
        jp win_screen
t_twc:  db DGREY,GREY,WHITE,GREY

; A = pose (0 idle, 1 blink, 2 twitch, 3 cheer): its cells, if it changed
t_pose: ld hl,t_lastpose
        cp (hl)
        ret z
        ld (hl),a
        ld hl,t_poses
        or a
        jr z,.p
        ld de,TP_N*3
.m:     add hl,de
        dec a
        jr nz,.m
.p:     ld ix,t_pcells
        ld b,TP_N
.c:     ld e,(ix+0)
        ld a,(ix+1)
        or VIDEO >> 8
        ld d,a
        inc ix
        inc ix
        call win_screen
        ld a,(hl)
        ld (de),a
        inc hl
        call win_attr
        ld a,(hl)
        ld (de),a
        inc hl
        call win_col
        set 3,d
        ld a,(hl)
        ld (de),a
        inc hl
        djnz .c
        jp win_screen

; NZ if SPACE or a joystick's fire is held
tp_key: ld a,1
        out (P_ROMLAT),a
        ld a,K_SPACE
        call keytest
        push af
        xor a
        out (P_ROMLAT),a
        pop af
        ret nz
        in a,(P_PIOA)
        cpl
        cp $FF
        jr z,.n
        and $80
        ret
.n:     xor a
        ret

; ---------------------------------------------------------------- 3-voice player
; As the VZ title's: three square-wave voices written to the speaker in
; turn (172 T a loop, 19.6 kHz), drums of noise and a falling kick, and a
; pulse width that starts wide on each note and narrows (notes swell and
; fade).  Event: dw inc1 (lead), inc2, inc3 (bass), loops : db flags
; (bits 0-1 drum: 1 kick, 2 snare, 3 hat; bit 2 retrigger the lead, 3 voice
; 2, 4 the bass).  loops = 0 ends.  -> NZ if SPACE / fire ended it.
DUTY1   equ $80
DUTY2   equ $80
DUTY3   equ $80
DMIN    equ $34
t_ph1   dw 0
t_ph2   dw 0
t_ph3   dw 0
tp_np   dw $0100
tp_i1   dw 0
tp_i2   dw 0
tp_i3   dw 0
tp_len  dw 0

tp_play:
        push iy
        call pt_main
        pop iy
        ret
pt_main:
.ev:    ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (tp_i1),de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (tp_i2),de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (tp_i3),de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or e
        ret z                   ; the end (Z: no key)
        ld (tp_len),de
        ld a,(hl)
        inc hl
        push hl
        bit 2,a
        jr z,.nr1
        ld c,a
        ld a,DUTY1
        ld (.d1+1),a
        ld a,c
.nr1:   bit 3,a
        jr z,.nr2
        ld c,a
        ld a,DUTY2
        ld (.d2+1),a
        ld a,c
.nr2:   bit 4,a
        jr z,.nr3
        ld c,a
        ld a,DUTY3
        ld (.d3+1),a
        ld a,c
.nr3:   and 3
        call nz,pt_drum
        exx
        ld bc,(tp_i2)
        ld hl,(t_ph2)
        ld de,(tp_i3)
        exx
        ld bc,(tp_i1)
        ld hl,(t_ph1)
        ld iy,(t_ph3)
        ld de,(tp_len)
.lp:    add hl,bc               ; voice 1: the lead
        ld a,h
.d1:    cp DUTY1
        sbc a,a
        and $40
        out (P_PIOB),a
        exx
        add hl,bc               ; voice 2
        ld a,h
.d2:    cp DUTY2
        sbc a,a
        and $40
        out (P_PIOB),a
        add iy,de               ; voice 3: the bass
        ld a,iyh
.d3:    cp DUTY3
        sbc a,a
        and $40
        out (P_PIOB),a
        exx
        dec de
        ld a,e
        or a
        jp nz,.lp
        ld a,d                  ; every 256 loops: narrow the pulses,
        or a                    ; and answer SPACE straight away
        jr z,.done
        push hl
        push de
        push bc
        call tp_key
        pop bc
        pop de
        pop hl
        jr nz,.brk
        ld a,(.d1+1)
        cp DMIN
        jr c,.e1
        sub 8
        ld (.d1+1),a
.e1:    ld a,(.d2+1)
        cp $58
        jr c,.e2
        sub 3
        ld (.d2+1),a
.e2:    ld a,(.d3+1)
        cp $58
        jp c,.lp
        sub 3
        ld (.d3+1),a
        jp .lp
.done:  ld (t_ph1),hl
        ld (t_ph3),iy
        exx
        ld (t_ph2),hl
        exx
        call t_anim
        pop hl
        call tp_key
        jp z,.ev
        ret                     ; NZ: a key
.brk:   ld (t_ph1),hl
        pop hl
        ld a,1
        or a
        ret

; A = 1 kick, 2 snare, 3 hat; the note is shortened by the drum's time
pt_drum:
        cp 1
        jr nz,.noise
        ld b,0                  ; the kick: a square wave falling
        ld hl,0
        ld de,$0300
.k:     add hl,de
        ld a,h
        cp $80
        sbc a,a
        and $40
        out (P_PIOB),a
        ld a,e
        sub 2
        ld e,a
        jr nc,.k1
        dec d
.k1:    djnz .k
        ld de,128
        jr .sub
.noise: ld b,160                ; the snare: noise, fading
        ld c,$90
        cp 2
        jr z,.n0
        ld b,40                 ; the hat: a tick of it
        ld c,$50
.n0:    ld hl,(tp_np)
        push bc
.n:     ld a,(hl)               ; (the game's own code is the noise)
        inc hl
        cp c
        sbc a,a
        and $40
        out (P_PIOB),a
        ld a,b
        and 15
        jr nz,.n1
        ld a,c
        sub 8
        ld c,a
.n1:    djnz .n
        ld a,h
        and $1F
        ld h,a
        ld (tp_np),hl
        pop bc
        ld e,b
        srl e
        ld d,0
.sub:   ld hl,(tp_len)
        or a
        sbc hl,de
        jr nc,.s1
        ld hl,1
.s1:    ld (tp_len),hl
        ret

; ---------------------------------------------------------------- high scores
; five: initials (3), score (3 bytes BCD, as `score`)
HS_N    equ 5
hs_tab: db "BIX",$00,$05,$00
        db "BPM",$00,$04,$00
        db "BEE",$00,$03,$00
        db "DSE",$00,$02,$00
        db "JOY",$00,$01,$00

; the table for a while -> NZ if SPACE / fire
hs_show:
        call hs_page
        ld b,150                ; six seconds
.w:     push bc
        ld a,1
        call e_wait
        call tp_key
        pop bc
        ret nz
        djnz .w
        xor a
        ret

hs_page:
        xor a
        call e_text
        ld hl,tx_best
        ld de,$040B
        ld c,YELLOW
        call e_print
        ld hl,hs_tab
        ld b,HS_N
        ld d,8
        ld c,'1'
.l:     push bc
        push de
        push hl
        ld a,c                  ; "1   BIX   0005000"
        ld (hs_line),a
        ld de,hs_line+4
        ld bc,3
        ldir
        ld de,hs_line+10
        call hs_digits
        pop hl
        ld de,6
        add hl,de
        pop de
        push de
        push hl
        ld e,11
        ld hl,hs_line
        ld a,d
        sub 8                   ; rows 8, 10, ...: colours down the table
        rrca
        and 7
        push de
        ld e,a
        ld d,0
        ld hl,hs_cols
        add hl,de
        ld c,(hl)
        pop de
        ld hl,hs_line
        call e_print
        pop hl
        pop de
        inc d
        inc d
        pop bc
        inc c
        djnz .l
        ld hl,t_7
        ld de,$170B
        ld c,BRED
        jp e_print
hs_cols: db WHITE,BCYAN,BGREEN,YELLOW,GREY
tx_best: db "BEST STAR DIGGERS",0
hs_line: db "1   BIX   0000000",0

; HL = a score's 3 BCD bytes -> 7 digits at DE (the last always 0)
hs_digits:
        ld b,3
.d:     ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 15
        add a,'0'
        ld (de),a
        inc de
        ld a,(hl)
        and 15
        add a,'0'
        ld (de),a
        inc de
        inc hl
        djnz .d
        ld a,'0'
        ld (de),a
        ret

; after a game: a place in the table? then the initials
hs_check:
        ld ix,hs_tab
        ld b,HS_N
.f:     ld a,(score)            ; score > this entry's?
        cp (ix+3)
        jr c,.nx
        jr nz,.in
        ld a,(score+1)
        cp (ix+4)
        jr c,.nx
        jr nz,.in
        ld a,(score+2)
        cp (ix+5)
        jr c,.nx
        jr z,.nx
        jr .in
.nx:    ld de,6
        add ix,de
        djnz .f
        ret                     ; not good enough
.in:    push ix                 ; make room: the entries below move down
        ld a,b
        dec a
        jr z,.last
        ld hl,hs_tab+HS_N*6-7   ; from the end
        ld de,hs_tab+HS_N*6-1
        ld c,a                  ; entries to move x 6
        add a,a
        add a,c
        add a,a
        ld c,a
        ld b,0
        lddr
.last:  pop ix
        ld a,(score)
        ld (ix+3),a
        ld a,(score+1)
        ld (ix+4),a
        ld a,(score+2)
        ld (ix+5),a
        ld (ix+0),'.'
        ld (ix+1),'.'
        ld (ix+2),'.'
        ld (hs_at),ix
        ; the initials
        xor a
        call e_text
        ld hl,tx_well
        ld de,$040F
        ld c,YELLOW
        call e_print
        ld hl,tx_one
        ld de,$0707
        ld c,BGREEN
        call e_print
        ld hl,tx_type
        ld de,$0A09
        ld c,BCYAN
        call e_print
        ld hl,tx_done
        ld de,$1406
        ld c,GREY
        call e_print
        xor a
        ld (hs_n),a
        ld (hs_last),a
        ld hl,750               ; thirty seconds and it gives up
        ld (hs_time),hl
.show:  ld hl,(hs_at)
        ld de,hs_name
        ld bc,3
        ldir
        ld hl,hs_name
        ld de,$0E12
        ld c,WHITE
        call e_print
.k:     ld a,1
        call e_wait
        ld hl,(hs_time)
        dec hl
        ld (hs_time),hl
        ld a,h
        or l
        jr z,.end
        call hs_letter          ; A = the key now (0 none)
        ld hl,hs_last
        cp (hl)
        ld (hl),a
        jr z,.k                 ; held: once only
        or a
        jr z,.k
        cp K_RET
        jr z,.end
        cp K_SPACE
        jr z,.end
        cp $31                  ; BS, DEL or LEFT: back one
        jr z,.del
        cp $1F
        jr z,.del
        cp K_LEFT
        jr z,.del
        cp 27
        jr nc,.k                ; A..Z are 1..26
        ld c,a
        ld a,(hs_n)
        cp 3
        jr nc,.k
        ld e,a
        inc a
        ld (hs_n),a
        ld d,0
        ld hl,(hs_at)
        add hl,de
        ld a,c
        add a,'A'-1
        ld (hl),a
        ld a,SFX_STAR
        call e_sfx
        jr .show
.del:   ld a,(hs_n)
        or a
        jr z,.k
        dec a
        ld (hs_n),a
        ld e,a
        ld d,0
        ld hl,(hs_at)
        add hl,de
        ld (hl),'.'
        jr .show
.end:   ld hl,(hs_at)           ; nothing typed: BIX it is
        ld a,(hl)
        cp '.'
        jr nz,.dots
        ld (hl),'B'
        inc hl
        ld (hl),'I'
        inc hl
        ld (hl),'X'
        jr .shown
.dots:  ld b,3                  ; dots left over: spaces
.dl:    ld a,(hl)
        cp '.'
        jr nz,.dn
        ld (hl),' '
.dn:    inc hl
        djnz .dl
.shown: call hs_page
        ld a,100
        jp e_wait
hs_at:  dw 0
hs_n:   db 0
hs_last: db 0
hs_time: dw 0
hs_name: db "...",0
tx_well: db "WELL DUG!",0
tx_one:  db "YOU ARE ONE OF THE BEST",0
tx_type: db "TYPE YOUR INITIALS",0
tx_done: db "RETURN WHEN YOU ARE DONE",0

; -> A = the first key down of A..Z, BS, DEL, LEFT, RETURN, SPACE (0 none)
hs_letter:
        ld a,1
        out (P_ROMLAT),a
        ld c,1
.l:     ld a,c
        call keytest
        jr nz,.got
        inc c
        ld a,c
        cp 27
        jr c,.l
        ld hl,hs_more
.m:     ld a,(hl)
        or a
        jr z,.none
        inc hl
        ld c,a
        call keytest
        jr z,.m
.got:   xor a
        out (P_ROMLAT),a
        ld a,c
        ret
.none:  xor a
        out (P_ROMLAT),a
        ret
hs_more: db $31,$1F,K_LEFT,K_RET,K_SPACE,0

; ---------------------------------------------------------------- the demo
; read_input's keys while the demo plays: the recording; a key ends it
demo_keys:
        ld a,c
        or a
        jr z,.k
        ld a,1                  ; a key: back to the title
        ld (demokey),a
        ld (gameover),a
        ld c,0
        ret
.k:     ld a,(demot)
        or a
        jr nz,.h
        ld hl,(demoptr)
        ld a,(hl)
        cp $FF
        jr nz,.n
        ld a,1                  ; the end of the recording
        ld (gameover),a
        ld c,0
        ret
.n:     ld (demokeys),a
        inc hl
        ld a,(hl)
        inc hl
        ld (demoptr),hl
        ld (demot),a
.h:     ld hl,demot
        dec (hl)
        ld a,(demokeys)
        ld c,a
        ret
; the next demo: its stage, its recording
demo_start:
        ld a,(demo_i)
        ld c,a
        inc a
        cp NDEMO
        jr c,.n
        xor a
.n:     ld (demo_i),a
        ld a,c
        add a,a
        add a,c
        ld l,a
        ld h,0
        ld de,demo_tab
        add hl,de
        ld a,(hl)
        ld (stage),a
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (demoptr),de
        xor a
        ld (demot),a
        ld (demokey),a
        ret
demoptr: dw 0
demot:   db 0
demokeys: db 0
demokey: db 0
demo_i:  db 0
demotog: db 0

        INCLUDE "../build/demo.inc"
        INCLUDE "../build/tmusic.inc"
        INCLUDE "../build/title.inc"
