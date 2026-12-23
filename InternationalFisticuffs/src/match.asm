; ---------------------------------------------------------------------------
; A MATCH: best of three rounds.  Carry = back to the menu.
; ---------------------------------------------------------------------------
play_match:
        xor a
        ld (quit_key),a
        call stage_css
        ld ix,p1
        ld a,(sel_p1)
        ld b,0
        call setup_fighter
        ld (ix+F_CPU),0
        ld (ix+F_WINS),0
        ld ix,p2
        ld a,(sel_p2)
        ld b,1
        call setup_fighter
        ld a,(two_player)
        xor 1
        ld (ix+F_CPU),a
        ld (ix+F_WINS),0
        ld a,(demo_on)
        or a
        jr z,$+7
        ld a,1
        ld (p1+F_CPU),a
        ld a,1
        ld (round_num),a
        ld hl,0
        ld (slow_ticks),hl
        call stop_sfx
        call round_setup
        ld b,6
        call show_ticks
.round: call round_setup
        ; ---- "ROUND n", then "FIGHT!"
        ld a,(round_num)
        add a,'0'
        ld (s_roundn+6),a
        ld hl,s_roundn
        ld de,0
        ld a,18
        call show_msg
        ld b,4
        call show_ticks
        ld a,(round_num)
        dec a
        ld e,V_R1
        add a,e
        cp V_RF
        jr c,$+4
        ld a,V_RF
        call say
        ld hl,s_fight
        ld de,0
        ld a,18
        call show_msg
        ld b,2
        call show_ticks
        ld a,V_FIGHT
        call say
        ld hl,sfx_bell
        call play_sfx
        call hide_msg
        ld hl,0
        ld (slow_ticks),hl
        ; ---- go
        ld a,ST_STAND
        ld (p1+F_ST),a
        ld (p2+F_ST),a
        call clear_keys
.fight: call fight_tick
        ld a,(quit_req)
        or a
        jp nz,.quit
        ld a,(ko_flag)
        or a
        jr nz,.ko
        ; the deciding blow has landed: call for the finisher (once)
        ld a,(fin_on)
        dec a
        jr nz,.nfm
        ld a,(fin_msg)
        or a
        jr nz,.nfm
        inc a
        ld (fin_msg),a
        ld hl,s_finish
        ld de,0
        ld a,12
        call show_msg
        ld b,2
        call show_ticks
        ld a,V_FINISH
        ld c,1                  ; starting the move cuts it short
        call voice
.nfm:   ld a,(round_time)
        or a
        jr nz,.fight
        ; ---- time up
        ld a,1
        ld (inputs_off),a
        ld hl,s_time
        ld de,0
        ld a,18
        call show_msg
        ld b,2
        call show_ticks
        ld a,V_TIME
        call say
        ld b,30
        call run_ticks
        jr .judge
.ko:    ; ---- knock-out
        ld a,1
        ld (inputs_off),a
        ld a,(fin_on)
        cp 3
        jr nz,.plain
        ; a finisher: its name goes up while the loser sails away
        ld ix,(fin_who)
        ld l,(ix+F_DEFL)
        ld h,(ix+F_DEFH)
        ld de,D_FINNAME
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,0
        ld a,12
        call show_msg
        ld b,45
        call run_ticks
        jr .judge
.plain: ; slow motion while the loser falls
        ld a,4                  ; (even, or the wrong palette stays)
        ld (flash_t),a
        ld hl,s_ko
        ld de,0
        ld a,16
        call show_msg
        ld b,2
        call run_ticks
        ld a,V_KO
        call say
        ld hl,sfx_ko
        call play_sfx
        ld a,4
        ld (tick_len),a
        ld b,16
        call run_ticks
        ld a,2
        ld (tick_len),a
        ld b,24
        call run_ticks
.judge: ; ---- who won the round?
        call hide_msg
        ld a,(p1+F_HP)
        ld b,a
        ld a,(p2+F_HP)
        cp b
        jr z,.draw
        ld ix,p1
        jr c,$+6
        ld ix,p2
        inc (ix+F_WINS)
        ld (ix+F_ST),ST_WIN
        call hud_pips
        ld hl,sfx_win
        call play_sfx
        ld a,(ix+F_HP)          ; not a scratch?
        cp 96
        jr nz,.np
        push ix
        ld a,$50
        call add_points
        ld hl,s_perfect
        ld de,0
        ld a,18
        call show_msg
        ld b,2
        call run_ticks
        ld a,V_PERFECT
        call say
        pop ix
.np:    ld b,40
        call run_ticks
        push ix
        call hide_msg
        pop ix
        ld a,(ix+F_WINS)
        cp 2
        jr z,.match
        jr .next
.draw:  ld hl,s_draw
        ld de,0
        ld a,18
        call show_msg
        ld b,40
        call run_ticks
        call hide_msg
.next:  ld hl,round_num
        inc (hl)
        ld a,(hl)
        cp 10
        jp c,.round
        ; nine rounds without a winner: a drawn match
        ld ix,0
.match: ; ---- result: 0 player 1 won, 1 player 2 won, 2 a draw
        push ix
        pop hl
        ld de,p1
        or a
        sbc hl,de
        ld a,0
        jr z,.mr
        inc a
        ld de,p2-p1
        or a
        sbc hl,de
        jr z,.mr
        inc a
.mr:    ld (match_res),a
        xor a
        ld (inputs_off),a
        ld (dbg_on),a
        ld a,(demo_on)
        or a
        ret z                   ; (the front end shows who won)
        scf
        ret

.quit:  xor a
        ld (quit_req),a
        ld (inputs_off),a
        ld (dbg_on),a
        call stop_sfx
        scf
        ret

; say: the announcer, clip A (not to be hurried)
say:    ld c,0
        jp voice

; show_ticks: B ticks of the arena with the fighters frozen, no logic
show_ticks:
        push bc
        call render_fight
        call frame_end
        pop bc
        djnz show_ticks
        ret

; run_ticks: B ticks with logic but no new input
run_ticks:
        push bc
        push ix
        call game_logic
        call do_flash
        call render_fight
        call frame_end
        pop ix
        pop bc
        djnz run_ticks
        ret

; fight_tick: one tick of the round
fight_tick:
        call menu_keys          ; system keys (B)
        ld c,a
        ld a,(demo_on)
        or a
        jr z,.nd
        ld a,c
        or b
        jr z,.nd
        ld a,1                  ; any key ends the demo
        ld (quit_req),a
        ld (quit_key),a
        ret
.nd:    push bc
        call co_tick
        pop bc
        ld a,b
        bit 0,a
        jp nz,pause
        bit 3,a
        call nz,dbg_toggle
        call game_logic
        call do_flash
        ; round timer (stopped while a finisher is on)
        ld a,(fin_on)
        or a
        jr nz,.r
        ld hl,tcount
        inc (hl)
        ld a,(hl)
        cp 25
        jr c,.r
        ld (hl),0
        ld a,(round_time)
        or a
        jr z,.r
        dec a
        ld (round_time),a
        cp 10                   ; the last ten seconds tick
        jr nc,.nt
        ld a,(sfx_mode)
        or a
        ld hl,sfx_blip
        call z,play_sfx
.nt:    call hud_timer
.r:     call render_fight
        jp frame_end

dbg_toggle:
        ld a,(dbg_on)
        xor 1
        ld (dbg_on),a
        ld hl,$FFFF
        ld (spare_min),hl
        ld hl,0
        ld (slow_ticks),hl
        ld (spare_show),hl
        xor a
        ld (dbg_cnt),a
        ld a,1
        ld (dbg_dirty),a
        ld a,(dbg_on)
        or a
        ret nz
        jp hud_names

pause:
        call stop_sfx
        ld hl,s_paused
        ld de,s_pausehelp
        ld a,18
        call show_msg
.p:     call render_fight
        ld a,16                 ; the banner again, in front of the fighters
        ld (rc_top),a
        ld a,37
        ld (rc_bot),a
        xor a
        ld (rc_l),a
        ld a,32
        ld (rc_r),a
        call rect_restore       ; (from the clean view, which holds the words)
        call frame_end
        call menu_keys
        ld a,b
        bit 2,a
        jr nz,.q
        bit 0,a
        jr z,.p
        jr .out
.q:     ld a,1
        ld (quit_req),a
.out:   call hide_msg
        call clear_keys
        ret

; round_setup: fighters to their marks, fresh health, arena redrawn
round_setup:
        ld a,32
        ld (cam),a
        ld (src_cam),a
        xor a
        ld (scrolled),a
        ld (bg_stale),a
        ld (cam_lock),a
        call bg_build
        ld ix,p1
        ld hl,(32+36)*4
        xor a
        call .one
        ld ix,p2
        ld hl,(32+92)*4
        ld a,1
        call .one
        ld a,60
        ld (round_time),a
        xor a
        ld (tcount),a
        ld (ko_flag),a
        ld (hitstop),a
        ld (spark_t),a
        ld (inputs_off),a
        ld (quit_req),a
        ld (fin_on),a
        ld (fin_msg),a
        ld (flash_t),a
        ld (pr1),a
        ld (pr2),a
        ld (first_hit),a
        ld (co_t1),a
        ld (co_t2),a
        call stage_css
        call hide_msg
        ld a,2
        ld (tick_len),a
        call bg_to_sb
        call hud_all
        call band_full
        ld a,ARENATOP
        ld (clip_top),a
        ld a,1
        ld (copy_full),a
        ret
.one:   ld (ix+F_XL),l
        ld (ix+F_XH),h
        ld (ix+F_FACE),a
        xor a
        ld (ix+F_Y),a
        ld (ix+F_T),a
        ld (ix+F_PUSH),a
        ld (ix+F_INV),a
        ld (ix+F_AIR),a
        ld (ix+F_AICNT),a
        ld (ix+F_AIACT),a
        ld (ix+F_HPOS),a
        ld (ix+F_PRS),a
        ld (ix+F_PAD),a
        ld (ix+F_VX),a
        ld (ix+F_HITF),a
        ld (ix+F_HIDE),a
        ld (ix+F_COMBO),a
        ld (ix+F_SEQ),a
        ld (ix+F_SEQT),a
        ld (ix+F_ST),ST_FROZEN
        ld (ix+F_FRM),FR_IDLE
        ld (ix+F_HP),96
        ld (ix+F_TA),$7F
        ld (ix+F_TB),$7F
        push ix
        pop hl
        ld de,F_HIST
        add hl,de
        ld b,16
.h:     ld (hl),a
        inc hl
        djnz .h
        ret

; ct_field: in the interrupt while the control test is open
;  drop-outs: a direction held, released for one field, then held again
ct_field:
        ld a,(pad_j1)
        ld hl,ct_j1h
        ld de,ct_drop
        call .drops
        ld a,(pad_j2)
        ld hl,ct_j2h
        ld de,ct_drop+6
        call .drops
        ; A+B gap on any controller
        ld a,(m_prev)
        ld c,a
        ld a,(ct_mprev)
        cpl
        and c
        ld b,a                  ; new presses this field
        ld a,c
        ld (ct_mprev),a
        ld hl,ct_fa
        inc (hl)
        jr nz,$+3
        dec (hl)
        ld hl,ct_fb
        inc (hl)
        jr nz,$+3
        dec (hl)
        bit 4,b
        jr z,.nb
        ld a,(ct_fb)
        cp 25
        jr nc,$+5
        ld (ct_gap),a
        xor a
        ld (ct_fa),a
.nb:    bit 5,b
        ret z
        ld a,(ct_fa)
        cp 25
        jr nc,$+5
        ld (ct_gap),a
        xor a
        ld (ct_fb),a
        ret
.drops: ; A = pad now, HL = history (last field, the one before), DE = 4 counters
        ld c,a
        ld a,(hl)
        cpl
        inc hl
        and (hl)
        and c                   ; held two fields ago, gone, held again
        ld b,a
        dec hl
        ld a,(hl)
        inc hl
        ld (hl),a
        dec hl
        ld (hl),c
        ex de,hl
        ld c,4
.bit:   rr b
        jr nc,.n
        inc (hl)
        jr nz,.n
        dec (hl)
.n:     inc hl
        dec c
        jr nz,.bit
        ret

