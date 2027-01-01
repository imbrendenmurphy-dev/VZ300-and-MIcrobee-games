; How it all stands, in words (for the ending, and for what we carry)
tally:      ld a,(cells)
            ld hl,t_cells
            call two
            ld a,(logs)
            ld hl,t_logs
            ld (hl),a
            ld hl,(mins)
            ld de,-60
            ld b,-1
.h:         inc b
            add hl,de
            jr c,.h
            ld a,l
            add a,60
            push bc
            ld hl,t_time+3
            call two
            pop af
            ld hl,t_time
            call two
            ld a,(spared)
            ld c,0
.sp:        srl a
            jr nc,.n
            inc c
.n:         or a
            jr nz,.sp
            ld a,c
            ld (t_spared),a
            ret
            include "../build/tally.inc"
