; ===========================================================================
;  Club Soccer - the front end: the title and team select.
;
;  Loaded from SOCDATA.DAT into the BennVenn's second 10K bank (mapper 3,
;  $4000-$67FF) and run from there.  The picture is drawn in TB ($4000, 64
;  rows of 32 bytes) and shown by the game's blit, which always takes its
;  top 7 rows from $4000; fe_patch points the rest at TB too.  It calls the
;  game's wait_frame, blit, read_input, rand and font (main_syms.inc).
; ===========================================================================
        OUTPUT "../build/front.bin"
        include "main_syms.inc"
        ORG FE_ENTRY

TB      equ $4000
TITLE_T equ 1100                ; fields on the title before a demo match
SEL_T   equ 150                 ;  and frames on the team select in a demo
RES_T   equ 300                 ;  and on the full-time result

fe_main:
        call fe_patch
        ld a,(gameover)         ; a match played to full time: its result
        cp 2
        call z,fe_result
        xor a
        ld (gameover),a
        call fe_title           ; A = 0 FIRE, 1 a demo
        ld (demo),a
        call fe_select
        jp fe_kits

; the blit: all 64 rows from TB
fe_patch:
        ld hl,TB
        jp blit_lin

; show the picture, read the keys
fe_show:
        call wait_frame
        call blit
        call read_input
        ld hl,(fe_tick)
        inc hl
        ld (fe_tick),hl
        ret

; HL = a packed picture (front_gen.py rle): into TB
fe_bg:  ld de,TB
.op:    call sync_poll
        ld a,(hl)
        inc hl
        cp $FF
        ret z
        cp $80
        jr nc,.run
        inc a                   ; n + 1 bytes as they are
        ld c,a
        ld b,0
        ldir
        jr .op
.run:   sub $7E                 ; n - 126 of one byte
        ld b,a
        ld a,(hl)
        inc hl
.r:     ld (de),a
        inc de
        djnz .r
        jr .op

        include "title.asm"

; ---------------------------------------------------------------------------
; team select (colour set 0): O P your team, Q A the rival, FIRE to play
; ---------------------------------------------------------------------------
fe_select:
        ld a,LATCH_N
        ld (latch_v),a
        ld hl,0
        ld (fe_tick),hl
        ld a,(inp)
        ld (fe_prev),a
        ld a,(p2blk+inp-pblk)
        ld (fe_prev2),a
        ld a,(demo)
        or a
        jr z,.go
        call rand               ; a demo: two teams at random
        ld a,l
        and 7
        ld (team0),a
        ld a,h
        and 7
        ld (team1),a
.go:    call fe_clash
.full:  call fe_seldraw
.f:     call fe_show
        ld a,(fedge)
        or a
        jr z,.nf
        xor a                   ; FIRE: play (even in a demo: you take over)
        ld (demo),a
        ret
.nf:    call fe_ret             ; RETURN: the options
        jr nc,.nr
        call fe_options
        xor a
        ld (demo),a
        ld a,(inp)
        ld (fe_prev),a
        jp .full
.nr:    ld a,(p2blk+fedge-pblk) ; the second player's FIRE: in or out
        or a
        jr z,.n2
        ld a,(twoplay)
        xor 1
        ld (twoplay),a
        xor a
        ld (demo),a
        jp .full
.n2:    ld a,(demo)
        or a
        jr z,.keys
        ld hl,(fe_tick)
        ld de,SEL_T
        or a
        sbc hl,de
        ret nc
        jr .anim
.keys:  ld a,(fe_prev2)         ; the second player's left / right: his team
        cpl
        ld b,a
        ld a,(p2blk+inp-pblk)
        ld (fe_prev2),a
        and b
        ld c,a
        ld a,(twoplay)
        or a
        jr nz,$+3
        ld c,a
        ld a,(fe_prev)          ; directions just pressed
        cpl
        ld b,a
        ld a,(inp)
        ld (fe_prev),a
        and b
        ld b,a
        ld a,c                  ; (his left and right as the rival's Q and A)
        rrca
        rrca
        and 3
        or b
        jr z,.anim
        ld b,a
        ld hl,team0
        bit 3,b
        jr z,$+3
        inc (hl)
        bit 2,b
        jr z,$+3
        dec (hl)
        ld hl,team1
        bit 1,b
        jr z,$+3
        inc (hl)
        bit 0,b
        jr z,$+3
        dec (hl)
        ld a,(team0)
        and 7
        ld (team0),a
        ld a,(team1)
        and 7
        ld (team1),a
        call fe_clash
        jp .full
.anim:  ld a,(fe_tick)          ; only what moves
        and 31
        call z,fe_head
        ld a,(fe_tick)
        and 63
        call z,fe_hint
        ld a,(fe_tick)
        and 7
        call z,fe_vs
        jp .f

; the whole screen
fe_seldraw:
        ld hl,select_bg
        call fe_bg
        call fe_head
        ld a,(team0)
        ld e,8
        call fe_side
        ld a,(team1)
        ld e,80
        call fe_side
        call fe_hint
        ld a,(twoplay)          ; who plays whom
        or a
        jr z,.one
        ld hl,s_p1
        ld de,51*256+25
        ld bc,1*256+1
        call fe_text
        ld hl,s_p2
        ld de,51*256+97
        ld bc,1*256+1
        call fe_text
        jr fe_vs
.one:   ld hl,s_you
        ld a,(demo)
        or a
        jr z,$+5
        ld hl,s_cpu
        ld de,51*256+23
        ld bc,1*256+1
        call fe_text
        ld hl,s_cpu
        ld de,51*256+95
        ld bc,1*256+1
        call fe_text
; VS, flashing
fe_vs:  ld hl,TB+22*32+14
        ld de,32-3
        ld b,10
.c:     xor a
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        add hl,de
        djnz .c
        ld c,1
        ld a,(fe_tick)
        and 8
        jr z,$+4
        ld c,3
        ld hl,s_vs
        ld de,22*256+57
        ld b,2
        jp fe_text

; Carry: RETURN just pressed
fe_ret: ld a,($68BF)
        cpl
        and 4
        ld hl,fe_retp
        ld b,(hl)
        ld (hl),a
        ret z
        ld a,b
        or a
        ret nz
        scf
        ret

; ---------------------------------------------------------------------------
; options: Q A pick a line, O P change it, FIRE (or RETURN) back
; ---------------------------------------------------------------------------
fe_options:
        xor a
        ld (fe_orow),a
.full:  call fe_odraw
.f:     call fe_show
        ld a,(fedge)
        or a
        jr nz,.done
        call fe_ret
        jr c,.done
        ld a,(fe_prev)          ; directions just pressed
        cpl
        ld b,a
        ld a,(inp)
        ld (fe_prev),a
        and b
        jr z,.f
        ld b,a
        ld hl,fe_orow
        bit 0,b                 ; up, down: the line
        jr z,.d
        ld a,(hl)
        dec a
        jp p,$+5
        ld a,2
        ld (hl),a
.d:     bit 1,b
        jr z,.lr
        ld a,(hl)
        inc a
        cp 3
        jr c,$+3
        xor a
        ld (hl),a
.lr:    ld a,(hl)               ; left, right: its setting
        ld e,a
        ld d,0
        ld hl,.max
        add hl,de
        ld c,(hl)               ; (how many settings)
        ld hl,mlen
        dec e
        jp m,.ch
        ld hl,skill
        dec e
        jp m,.ch
        ld hl,sndoff
.ch:    bit 2,b
        jr z,.r
        ld a,(hl)
        or a
        jr nz,$+3
        ld a,c
        dec a
        ld (hl),a
.r:     bit 3,b
        jr z,.full
        ld a,(hl)
        inc a
        cp c
        jr c,$+3
        xor a
        ld (hl),a
        jr .full
.done:  ld a,(mlen)             ; the clock for the length
        add a,a
        ld e,a
        ld d,0
        ld hl,.fpm
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld (fpm),hl
        ret
.max:   db 3,3,2
.fpm:   dw 133,200,333          ; 90 game minutes in 4, 6 and 10

; the options screen
fe_odraw:
        ld hl,select_bg
        call fe_bg
        ld hl,s_opt
        ld de,1*256+50
        ld bc,1*256+1
        call fe_text
        ld hl,s_oh
        ld de,58*256+3
        ld bc,1*256+1
        call fe_text
        ld b,0                  ; the three lines
.l:     push bc
        ld a,(fe_orow)          ; the chosen one in red
        cp b
        ld c,1
        jr nz,$+4
        ld c,3
        ld a,b                  ; D = 18 + 12 * line
        add a,a
        add a,b
        add a,a
        add a,a
        add a,18
        ld d,a
        push de
        push bc
        ld a,b
        add a,a
        ld e,a
        ld d,0
        ld hl,.lab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        pop bc
        pop de
        push de
        push bc
        ld e,14
        ld b,1
        call fe_text
        pop bc
        pop de
        ld a,b                  ; its setting's words
        ld hl,mlen
        or a
        jr z,.v
        ld hl,skill
        dec a
        jr z,.v
        ld hl,sndoff
.v:     ld a,b
        add a,a
        add a,a
        add a,a                 ; (line * 8: 4 words a line)
        add a,(hl)
        add a,(hl)
        push de
        ld e,a
        ld d,0
        ld hl,.val
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        pop de
        ld e,58
        ld b,1
        call fe_text
        pop bc
        inc b
        ld a,b
        cp 3
        jr nz,.l
        ret
.lab:   dw s_match,s_skill,s_sound
.val:   dw s_m0,s_m1,s_m2,0
        dw s_k0,s_k1,s_k2,0
        dw s_s0,s_s1,0,0

; the keys along the foot, alternating
fe_hint:
        ld hl,TB+56*32
        ld de,TB+56*32+1
        ld bc,8*32-1
        ld (hl),0
        ldir
        ld a,(twoplay)
        add a,a
        add a,a
        ld c,a
        ld a,(fe_tick)
        rlca
        rlca
        and 3
        add a,c
        ld c,a
        ld b,0
        ld hl,.tab
        add hl,bc
        add hl,bc
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld e,(hl)               ; (its x first)
        inc hl
        ld d,58
        ld bc,1*256+1
        jp fe_text
.tab:   dw s_h1,s_h2,s_h1,s_h5,s_h3,s_h4,s_h3,s_h5

; the heading, alternating
fe_head:
        ld hl,TB
        ld de,TB+1
        ld bc,7*32-1
        ld (hl),0
        ldir
        ld hl,s_choose
        ld a,(fe_tick)
        and 32
        jr z,$+5
        ld hl,s_fire
        ld de,1*256+33
        ld bc,1*256+1
        jp fe_text

; fe_kit: team A's colours
fe_setkit:
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,team_kits
        add hl,de
        ld de,fe_kit+1
        ld bc,3
        ldir
        ld a,1
        ld (de),a               ; (the ball, yellow)
        inc de
        ld a,(fe_kit+1)         ; the outline, hair and boots: neither the skin
        ld c,a                  ;  nor the shirt (1 + 2 + 3 = 6)
        ld a,(fe_kit+2)
        cp c
        jr z,.same
        add a,c
        neg
        add a,6
        jr .d
.same:  cp 1
        ld a,1
        jr nz,.d
        inc a
.d:     ld (de),a
        xor a
        ld (fe_kit),a
        ret

; team A's crest in the box at x E: 8 bytes x 28 rows at x + 4, row 12
fe_crest:
        ld c,e
        ld h,a                  ; HL = crests + team * 224
        ld l,0
        ld e,l
        srl h
        rr e
        srl h
        rr e
        srl h
        rr e
        ld d,h
        ld h,a
        or a
        sbc hl,de
        ld de,crests
        add hl,de
        ld a,c
        add a,4
        rrca
        rrca
        and $3F
        ld e,a
        ld d,0
        push hl
        ld hl,TB+12*32
        add hl,de
        ex de,hl
        pop hl
        ld b,28
.r:    push bc
        ld bc,8
        ldir
        ex de,hl
        ld bc,24
        add hl,bc
        ex de,hl
        pop bc
        djnz .r
        ret

; the two sides need different shirts: move the rival on until they do
fe_clash:
        ld a,(team0)
        call fe_shirt
        ld c,a
        ld a,(team1)
        call fe_shirt
        cp c
        ret nz
        ld a,(team1)
        inc a
        and 7
        ld (team1),a
        jr fe_clash
fe_shirt:                       ; A = team: A = its shirt colour
        ld e,a
        add a,a
        add a,e
        inc a
        ld e,a
        ld d,0
        ld hl,team_kits
        add hl,de
        ld a,(hl)
        ret

; team A's box at x E: a frame in the shirt colour, and the name
fe_side:
        ld (fe_team),a
        ld a,e
        ld (fe_sx),a
        ld a,(fe_team)
        call fe_setkit
        ld a,(fe_kit+2)         ; the frame
        ld c,a
        ld a,(fe_sx)
        ld e,a
        ld d,11
        ld b,40
        call fe_hline
        ld a,(fe_sx)
        ld e,a
        ld d,42
        ld b,40
        call fe_hline
        ld a,(fe_sx)
        ld e,a
        ld d,11
        ld b,32
        call fe_vline
        ld a,(fe_sx)
        add a,39
        ld e,a
        ld d,11
        ld b,32
        call fe_vline
        ld a,(fe_nocr)          ; (the result has its players there instead)
        or a
        jr nz,.nocr
        ld a,(fe_sx)
        ld e,a
        ld a,(fe_team)
        call fe_crest
.nocr:  ld a,(fe_team)          ; the name
        ld l,a
        ld h,0
        add hl,hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ld de,team_names
        add hl,de
        ld de,fe_name
        ld bc,10
        ldir
        ld a,$FF
        ld (de),a
        ld hl,fe_name
        ld a,(fe_sx)
        inc a
        ld e,a
        ld d,45
        ld bc,1*256+1
        jp fe_text


; ---------------------------------------------------------------------------
; full time: the score, the shots, the winners jumping about and the losers
; sitting on the grass
; ---------------------------------------------------------------------------
fe_result:
        ld a,1
        ld (fe_nocr),a
        call .r
        xor a
        ld (fe_nocr),a
        ret
.r:     ld a,LATCH_N
        ld (latch_v),a
        ld hl,0
        ld (fe_tick),hl
        ld hl,select_bg
        call fe_bg
        ld hl,TB+56*32          ; (not the team-select hint)
        ld de,TB+56*32+1
        ld bc,8*32-1
        ld (hl),0
        ldir
        ld hl,s_full
        ld de,1*256+46
        ld bc,1*256+1
        call fe_text
        ld a,(team0)
        ld e,8
        call fe_side
        ld a,(team1)
        ld e,80
        call fe_side
        ld hl,fe_name           ; the score, big
        ld a,(score)
        inc a
        ld (hl),a
        inc hl
        ld (hl),11
        inc hl
        ld a,(score+1)
        inc a
        ld (hl),a
        inc hl
        ld (hl),$FF
        ld hl,fe_name
        ld de,22*256+52
        ld bc,2*256+3
        call fe_text
        ld a,(st_shots)
        ld e,12
        call fe_shots
        ld a,(st_shots+1)
        ld e,84
        call fe_shots
        ld a,(score+1)          ; who won: 1 won, 2 lost, 0 a draw
        ld b,a
        ld a,(score)
        ld hl,0
        cp b
        jr z,.st
        ld hl,2*256+1
        jr nc,.st
        ld hl,1*256+2
.st:    ld (fe_st),hl
        call fe_rdraw
.f:     call fe_show
        ld a,(fedge)
        or a
        ret nz
        ld hl,(fe_tick)
        ld de,RES_T
        or a
        sbc hl,de
        ret nc
        ld a,(fe_tick)
        and 3
        call z,fe_rdraw
        jr .f

; "SHOTS nn" at x E, y 51
fe_shots:
        push de
        ld hl,fe_name+6
        ld b,0
.t:     cp 10
        jr c,.u
        sub 10
        inc b
        jr .t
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
        ld (hl),$FF
        ld hl,s_shots
        ld de,fe_name
        ld bc,6
        ldir
        pop de
        ld d,51
        ld hl,fe_name
        ld bc,1*256+1
        jp fe_text

; both players, by result
fe_rdraw:
        ld a,(fe_tick)          ; the winner bounces
        and 31
        ld e,a
        ld d,0
        ld hl,bounce
        add hl,de
        ld a,(hl)
        srl a
        neg
        add a,16
        ld (fe_wrow),a
        ld a,(fe_tick)          ;  arms up, then a star jump
        and 8
        ld a,0
        jr z,$+3
        inc a
        ld (fe_wfr),a
        ld a,(fe_st)
        ld b,a
        ld a,(team0)
        ld e,8
        call .one
        ld a,(fe_st+1)
        ld b,a
        ld a,(team1)
        ld e,80
.one:   push af
        ld c,4                  ; a draw: hands on hips
        ld d,16
        ld a,b
        dec a
        jr nz,.n1
        ld a,(fe_wfr)
        ld c,a
        ld a,(fe_wrow)
        ld d,a
        jr .go
.n1:    dec a
        jr nz,.go
        ld a,(fe_tick)          ; lost: sitting, shaking his head
        and 16
        ld c,2
        jr z,.go
        inc c
.go:    pop af
; team A's player in the box at x E: pose C, top row D (rows 12-41 cleared)
fe_rplay:
        push bc
        push de
        call fe_setkit
        pop de
        ld a,e
        add a,10
        rrca
        rrca
        and $3F
        ld e,a                  ; (a byte column)
        push de
        ld hl,TB+12*32
        ld d,0
        add hl,de
        ld de,32-4
        ld b,30
.cl:    xor a
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        add hl,de
        djnz .cl
        pop de
        pop bc
        ld l,d                  ; DE = TB + D * 32 + E
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld d,0
        add hl,de
        ld de,TB
        add hl,de
        ex de,hl
        ld l,c                  ; HL = poses + C * 240
        ld h,0
        push de
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; x 16
        or a
        sbc hl,de               ; x 15
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; x 240
        ld de,poses
        add hl,de
        pop de
; HL = a pose (a role a nibble, 10 bytes a row), DE = where in TB
fe_pose:
        ld b,24
.r:     push bc
        push de
        ld b,5
.by:    push bc
        ld c,0
        ld b,2
.nb:    ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        call .pix
        ld a,(hl)
        call .pix
        inc hl
        djnz .nb
        ld a,c
        ld (de),a
        inc de
        pop bc
        djnz .by
        pop de
        ex de,hl
        ld bc,32
        add hl,bc
        ex de,hl
        pop bc
        djnz .r
        ret
.pix:   and 15                  ; C = C * 4 + the role's colour
        push hl
        ld hl,fe_kit
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,c
        add a,a
        add a,a
        or (hl)
        ld c,a
        pop hl
        ret

; ---------------------------------------------------------------------------
; the kits for the match: ours and theirs, keepers in the third colour, the
; referee too (yellow legs); and the teams' codes for the HUD
; ---------------------------------------------------------------------------
fe_kits:
        ld a,(team0)
        ld de,kit_cols
        call .team
        ld a,(team1)
        ld de,kit_cols+5
        call .team
        ld a,(team0)
        call fe_shirt
        ld c,a
        ld a,(team1)
        call fe_shirt
        add a,c
        ld c,a
        ld a,6                  ; the colour neither wears (1 + 2 + 3 = 6)
        sub c
        ld c,a                  ; C = the third colour
        ld b,1                  ; heads: yellow, or red on a yellow shirt
        cp 1
        jr nz,$+4
        ld b,3
        ld hl,kit_cols+10       ; keeper 0
        ld a,(team0)
        call .keeper
        ld hl,kit_cols+15       ; keeper 1
        ld a,(team1)
        call .keeper
        ld hl,kit_cols+20       ; the referee
        ld (hl),0
        inc hl
        ld (hl),b
        inc hl
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ld (hl),1
        ld a,(team0)            ; the codes
        ld de,tcodes
        call .code
        ld a,(team1)
        ld de,tcodes+3
.code:  ld l,a
        add a,a
        add a,l
        ld l,a
        ld h,0
        ld bc,team_codes
        add hl,bc
        ld bc,3
        ldir
        ret
.team:  push de                 ; A = team, DE = its kit_cols entry
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,team_kits
        add hl,de
        pop de
        xor a
        ld (de),a
        inc de
        ld bc,3
        ldir
        ld a,1
        ld (de),a
        ret
.keeper:                        ; HL = entry, A = team: B head, C shirt, own shorts
        push hl
        ld e,a
        add a,a
        add a,e
        add a,2
        ld e,a
        ld d,0
        ld hl,team_kits
        add hl,de
        ld a,(hl)               ; shorts
        pop hl
        ld (hl),0
        inc hl
        ld (hl),b
        inc hl
        ld (hl),c
        inc hl
        ld (hl),a
        inc hl
        ld (hl),1
        ret

; ---------------------------------------------------------------------------
; drawing in TB
; ---------------------------------------------------------------------------
; E = x, D = y, C = colour (0-3).  Off the picture: nothing.
fe_pset:
        ld a,e
        cp 128
        ret nc
        ld a,d
        cp 64
        ret nc
        ld l,d
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,e
        rrca
        rrca
        and $1F
        or l
        ld l,a
        ld a,h
        add a,TB>>8
        ld h,a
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

; E = x, D = y: a tx_s square of tx_c
fe_block:
        ld a,(tx_s)
        ld b,a
.y:     push bc
        push de
        ld a,(tx_s)
        ld b,a
.x:     push bc
        push de
        ld a,(tx_c)
        ld c,a
        call fe_pset
        pop de
        pop bc
        inc e
        djnz .x
        pop de
        pop bc
        inc d
        djnz .y
        ret

; E = x, D = y, B = length, C = colour
fe_hline:
.l:     push bc
        push de
        call fe_pset
        pop de
        pop bc
        inc e
        djnz .l
        ret
fe_vline:
.l:     push bc
        push de
        call fe_pset
        pop de
        pop bc
        inc d
        djnz .l
        ret

; HL = glyph codes ending $FF, E = x, D = y, C = colour, B = scale
fe_text:
        ld a,e
        ld (tx_x),a
        ld a,d
        ld (tx_y),a
        ld a,c
        ld (tx_c),a
        ld a,b
        ld (tx_s),a
.ch:    ld a,(hl)
        cp $FF
        ret z
        inc hl
        push hl
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ld de,font
        add hl,de
        ld a,(tx_y)
        ld (gy),a
        ld b,5
.row:   push bc
        ld a,(hl)
        inc hl
        push hl
        ld (gbits),a
        ld a,(tx_x)
        ld (gx),a
        ld b,3
.col:   push bc
        ld a,(gbits)
        bit 2,a
        jr z,.sk
        ld a,(gx)
        ld e,a
        ld a,(gy)
        ld d,a
        call fe_block
.sk:    ld a,(gbits)
        add a,a
        ld (gbits),a
        ld a,(tx_s)
        ld b,a
        ld a,(gx)
        add a,b
        ld (gx),a
        pop bc
        djnz .col
        ld a,(tx_s)
        ld b,a
        ld a,(gy)
        add a,b
        ld (gy),a
        pop hl
        pop bc
        djnz .row
        ld a,(tx_s)
        add a,a
        add a,a
        ld b,a
        ld a,(tx_x)
        add a,b
        ld (tx_x),a
        pop hl
        jr .ch

        include "front_data.inc"

; variables
fe_tick:  dw 0
fe_st:    dw 0                  ; the result, each side
fe_wrow:  db 0
fe_wfr:   db 0
fe_prev:  db 0
fe_nocr:  db 0
fe_retp:  db 0
fe_orow:  db 0
fe_prev2: db 0
fe_team:  db 0
fe_sx:    db 0
fe_rows:  db 0
fe_kit:   ds 6
fe_name:  ds 11
tx_x:     db 0
tx_y:     db 0
tx_c:     db 0
tx_s:     db 0
gx:       db 0
gy:       db 0
gbits:    db 0
fe_end:
        DISPLAY "fe_end ",/H,fe_end
        ASSERT fe_end <= $6800
