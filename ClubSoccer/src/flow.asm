; ---------------------------------------------------------------------------
; Match flow: the clock, half time and full time (then back to the title).
; ---------------------------------------------------------------------------
FPM      equ 200                ; fields per game minute: a 45-minute half takes 3 minutes
GW_KICKOFF equ 0                ; what follows a pause (goalwait)
GW_SECOND equ 1
GW_END   equ 2
MSG_HALF equ 6
MSG_FULL equ 7

flow_tick:
        ld a,(goalwait)         ; the clock stops in pauses
        or a
        ret nz
        ld a,(dt)
        ld e,a
        ld d,0
        ld hl,(gfld)
        add hl,de
        ld de,(fpm)
        or a
        sbc hl,de
        jr nc,.min
        add hl,de
        ld (gfld),hl
        ret
.min:   ld (gfld),hl
        ld hl,gmin
        inc (hl)
        ld a,(gmin)
        cp 45
        jr z,.ht
        cp 90
        ret nz
        ld a,GW_END             ; full time
        ld b,MSG_FULL
        ld c,250
        jr .stop
.ht:    ld a,GW_SECOND
        ld b,MSG_HALF
        ld c,120
.stop:  ld (gw_next),a
        ld a,c
        ld (goalwait),a
        xor a
        ld (rs_type),a
        ld hl,0
        ld (bvx),hl
        ld (bvy),hl
        ld a,SND_LONG
        call snd_play
        ld a,b
        jp show_msg

; A pause has ended: kick-off, the second half, or back to the title.
wait_over:
        ld a,(gw_next)
        or a
        jr nz,.nk
        call replay             ; after a goal: its replay, then the kick-off
        jp kickoff
.nk:
        dec a
        jr nz,.end
        xor a
        ld (gw_next),a
        ld a,2
        ld (half),a
        call swap_ends
        ld a,(humteam)          ; the other team starts the second half
        xor 1
        ld (kteam),a
        jp kickoff
.end:   ld a,2                  ; full time: the result, then the title
        ld (gameover),a
        ret

; Half time: the teams change ends.  The sides of the pitch stay as they are
; (side 0 attacks the top goal) but swap kits, keepers' kits and the player
; you control; swapd puts goals and stats to the right team.
swap_ends:
        ld a,(swapd)
        xor 1
        ld (swapd),a
        ld hl,humteam           ; both players change sides
        ld a,(hl)
        xor 1
        ld (hl),a
        ld hl,p2blk+humteam-pblk
        ld a,(hl)
        xor 1
        ld (hl),a
        ld a,$FF                ; and pick their men afresh
        ld (ctrl),a
        ld (p2blk+ctrl-pblk),a
        ld hl,kit_cols          ; the two teams' kits (5 bytes each)
        ld de,kit_cols+5
        call .sw5
        ld hl,kit_cols+10       ;  and the keepers'
        ld de,kit_cols+15
        call .sw5
        ld a,MAP0
        out (MAPPER),a
        jp make_sprites
.sw5:   ld b,5
.l:     ld a,(de)
        ld c,(hl)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz .l
        ret
