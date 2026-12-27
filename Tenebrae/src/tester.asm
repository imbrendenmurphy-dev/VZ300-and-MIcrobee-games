; ================================================================ the test room (ov_test.asm): any wing, any guardian.  On the title: left, right, left, right, E
CODE:       db 4,8,4,8,128,0
codeat:     dw CODE
; Does (pressed) go on with it?  Z = that was the last of it
secret:     ld a,(pressed)
            or a
            jr z,.no
            ld hl,(codeat)
            cp (hl)
            jr z,.good
            ld hl,CODE              ; from the beginning; this may be the beginning
            cp (hl)
            jr nz,.keep
.good:      inc hl
.keep:      ld (codeat),hl
            ld a,(hl)
            or a
            ret nz
            ld hl,CODE
            ld (codeat),hl
            ret
.no:        inc a
            ret
; The fight is over: C = lost
tested:     ld a,1
            adc a,0
            ld (t_res),a
            jr tester
; R, wherever we are
back_there: xor a
            ld (t_res),a
tester:     ld sp,STACK
            xor a
            ld (testing),a
            ld (muson),a
            ld (css),a
            ld (goto),a
            ld (hurtn),a
            ld (hush),a
            inc a
            ld (hurtn),a
            ld hl,BUF               ; (a fight that shook)
            ld (bufat),hl
            call drop
            call set_song0
            call wipe
            ld hl,pan_test
            call panel_text
.load:      ld hl,TESTU
            xor a
            ld de,COLL
            ld b,2
            call r_load
            jr c,.load
            call COLL
            jp c,title
            ld a,(t_mode)           ; a film: only looked at
            cp 2
            jr nz,.nofilm
            ld a,(t_reel)
            add a,2
            call film
            jp back_there
.nofilm:    ld a,(t_mode)
            add a,a
            inc a
            ld (testing),a          ; bit 0: she is only trying; bit 1: a fight, and nothing after it
            call drop
            call set_ark
            call wake
            ld a,$FF                ; (what chose is still held down)
            ld (held),a
            xor a
            ld (pressed),a
            ld (jbuf),a
            ld a,8
            ld (hcool),a
            ld (flash),a
            ld a,75                 ; (whoever lives there gives her three seconds)
            ld (hinv),a
            call redraw
            ld a,(testing)
            and 2
            jp z,play
            ld a,(tuneoff)
            xor 1
            ld (muson),a
            ld a,(t_boss)
            ld (gnum),a
            call drop
            jp loft
set_song0:  xor a
            jp set_song
testing:    db 0
t_mode:     db 0                    ; 0 a wing, 1 a guardian.  (These in this order: HOWMANY in build.py)
t_wing:     db 0
t_warm:     db 0
t_place:    db 0
t_level:    db 0
t_arm:      db 0
t_pow:      db 1
t_safe:     db 0                    ; 1: blows do nothing
t_boss:     db 0
t_row:      db 0
t_res:      db 0
t_reel:     db 0
            assert HIGH(t_mode) == HIGH(t_reel)
