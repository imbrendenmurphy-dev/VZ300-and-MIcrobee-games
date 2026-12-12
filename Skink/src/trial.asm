; =====================================================================
;  trial.asm - the time trials (T on the title pages)
;
;  One cavern on its own: as at the start of the game, from its entrance,
;  with the gates that other caverns' switches work already open.  The
;  clock is the game's tick count, so a time is exact to 0.12 s.  Dying or
;  restarting starts the cavern and the clock again.  recount makes the
;  totals the cavern's own, so done_flag means it is clear.
; =====================================================================

TRIAL_MAX       equ 4999                ; ticks: 9:59.9

trial_screen:
        call mus_stop
        call sfx_stop
        ld a,1
        ld (trial),a
        call wait_release
.draw:  call trial_table
        call fe_reset
.w:     call wait_field
        call fe_keys
        ld b,a
        ld a,(key_quit)
        or a
        jr nz,.out
        ld a,(key_extra)
        and 1
        bit B_FIRE,b
        jr nz,.go
        or a
        jr nz,.go
        ld hl,tr_sel
        ld a,(hl)
        bit B_UP,b
        jr z,.nu
        dec a
        jp p,.mv
.nu:    bit B_DOWN,b
        jr z,.w
        inc a
        cp NREG
        jr nc,.w
.mv:    ld c,(hl)                   ; the line it leaves, the line it is on
        ld (hl),a
        ld (region),a
        push af
        ld a,c
        call trial_line
        pop af
        call trial_line
        jr .w
.go:    call wait_release
        call trial_setup
        xor a
        ld (won),a
        ld h,a
        ld l,a
        ld (replay_ptr),hl
        call play
        ld a,(won)
        or a
        call nz,trial_won
        call sfx_stop
        call mus_stop
        call wait_release
        jr .draw
.out:   xor a
        ld (trial),a
        jp wait_release

; the cavern chosen, ready to start
trial_setup:
        ld ix,SWTAB                 ; every switch that is not in it is thrown
        ld b,NSWITCH
        ld de,1
        ld hl,0
.s:     ld a,(tr_sel)
        cp (ix+0)
        jr z,.n
        add hl,de
.n:     sla e
        rl d
        push de
        ld de,8
        add ix,de
        pop de
        djnz .s
        ld (sw_flags),hl
        call unpack_region          ; (A = tr_sel still)
        ld a,(tr_sel)
        call fixup
        ld hl,TRSTART
        call trial_word
        ld a,(tr_sel)
        call enter_region
        ld hl,0
        ld (tick),hl
        ret

; DE = word tr_sel of table HL, HL on to its high byte
trial_word:
        ld a,(tr_sel)
trial_word_a:
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ret

; cleared: say so for a moment, and keep the time if it is the best
trial_won:
        ld hl,TRBEST
        call trial_word
        push hl
        ld hl,(tick)
        call tick_cap
        ex de,hl                    ; DE = this time, HL = the best (0 none)
        ld a,h
        or l
        jr z,.best
        or a
        sbc hl,de
        ld hl,txt_cleared
        jr c,.no                    ; slower ...
        jr z,.no                    ; ... or the same
.best:  pop hl
        push hl
        ld (hl),d
        dec hl
        ld (hl),e
        push de
        ld hl,TRPAR
        call trial_word
        ex de,hl
        pop de
        or a
        sbc hl,de
        ld hl,txt_newbest
        jr c,.no
        jr z,.no
        ld hl,txt_beatpar
.no:    pop af
        push de
        ex de,hl
        ld hl,PBUF+8
        call strcpy
        pop de
        push hl
        ex de,hl
        call time_str               ; (in the first 8 bytes of PBUF)
        ex de,hl
        pop hl
        call strcpy
        ld (hl),0
        ld hl,PBUF+8
        call msg_set
        ld hl,SONG_ENTER
        call mus_play
        ld b,60
.l:     push bc
        call wait_frame
        call draw_frame
        ld hl,anim
        inc (hl)
        pop bc
        djnz .l
        ret

; HL = ticks, no more than TRIAL_MAX.  Keeps DE.
tick_cap:
        push de
        ld de,TRIAL_MAX
        or a
        sbc hl,de
        jr nc,.x
        add hl,de
        ex de,hl
.x:     ex de,hl
        pop de
        ret

; HL = ticks (0.12 s each) -> HL = PBUF = "m:ss.t",0.  Keeps BC, DE.
time_str:
        call tick_cap
        push bc
        push de
        ld de,500                   ; a minute
        ld a,'0'-1
.m:     inc a
        or a
        sbc hl,de
        jr nc,.m
        add hl,de
        ld (PBUF),a
        ld a,':'
        ld (PBUF+1),a
        ld de,25                    ; three seconds
        ld c,-3
.s:     inc c
        inc c
        inc c
        or a
        sbc hl,de
        jr nc,.s
        add hl,de
        ld a,l                      ; 0-24 ticks: 6/5 tenths each
        call div5
        add a,l
.t:     cp 10
        jr c,.u
        sub 10
        inc c
        jr .t
.u:     add a,'0'
        ld (PBUF+5),a
        ld a,'.'
        ld (PBUF+4),a
        ld a,c
        ld b,'0'-1
.d:     inc b
        sub 10
        jr nc,.d
        add a,'0'+10
        ld h,a
        ld l,b
        ld (PBUF+2),hl
        xor a
        ld (PBUF+6),a
        ld hl,PBUF
        pop de
        pop bc
        ret

; the clock on the status line
trial_clock:
        ld a,YELLOW
        call ink
        ld hl,(tick)
        call time_str
        ld de,SCREEN+HUD_Y*32+23
        ld b,6
.l:     ld a,(hl)
        call putc
        inc hl
        inc de
        djnz .l
        ret

; every cavern with its par and best time, on the text screen
trial_table:
        call text_cls
        ld hl,visited               ; (so table_name names them all)
        ld (hl),0FFh
        inc hl
        ld (hl),0FFh
        ld a,(tr_sel)
        ld (region),a
        ld hl,txt_trial_h
        ld de,SCREEN
        ld c,40h
        call tprint
        xor a
.r:     push af
        call trial_line
        call poll
        pop af
        inc a
        cp NREG
        jr c,.r
        ld hl,txt_trial_k
        ld de,SCREEN+15*32
        ld c,40h
        jp tprint

; the line for cavern A
trial_line:
        call table_name
        dec de
        dec de
        dec de
        ld hl,TRPAR
        call .time
        inc de
        inc de
        ld hl,TRBEST
.time:  push de
        ld a,(st_sel)
        call trial_word_a
        ex de,hl
        pop de
        ld a,h
        or l
        ld a,l
        push af
        call time_str
        pop af
        jp nz,tprint
        ld hl,txt_notime
        jp tprint
