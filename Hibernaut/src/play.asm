; =====================================================================
;  The jingles: two voices, one on each of the speaker's lines, and the whole machine does nothing else while they sound: a sample every 127 T,
;  28,000 a second.  So the picture stands still.  From TORWAKE 1.5, where the user approved it by ear.  tools/music.py has them.
;  A tune: how many times 256 samples to a step, where the bass begins, the melody, 0, the bass, 0.
;  A note is plucked: its pulse begins half a wave wide and thins out; a rest lets it ring.
; =====================================================================
; Short one A.  (present calls this when the picture that goes with it is there)
fanfare:    ld l,a
            ld h,0
            add hl,hl
            ld de,FANS-2
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call pl_go
            xor a
            ld (fan),a
            ret
pl_go:      push ix
            push iy
            ld a,(hl)
            ld (pl_n+1),a
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            push hl
            pop ix
            add hl,bc
            push hl
            pop iy
            ld hl,$0101
            ld (pl_a),hl
            ld a,(css)
            or $09
            ld (pl_rest+1),a
            xor a
            ld (pl_wa+1),a
            ld (pl_wb+1),a
            ld hl,0
            ld d,h
            ld e,l
            exx
            ld hl,0
            ld d,h
            ld e,l
            exx
pl_step:    ld a,(pl_a)
            dec a
            jr nz,.a
            ld a,(ix+0)
            inc ix
            or a
            jp z,pl_end
            ld b,LOWA-LOWB
            call pl_note
            jr z,.a                 ; a rest
            ld d,b
            ld e,c
            push af
            ld a,128
            ld (pl_wa+1),a
            pop af
.a:         ld (pl_a),a
            ld a,(pl_b)
            dec a
            jr nz,.b
            ld a,(iy+0)
            or a
            jr z,.b0                ; no more
            inc iy
            ld b,0
            call pl_note
            jr z,.b
            push bc
            exx
            pop de
            exx
            push af
            ld a,112
            ld (pl_wb+1),a
            pop af
            jr .b
.b0:        dec a
.b:         ld (pl_b),a
pl_n:       ld c,0
pl_unit:    ld b,0
pl_s:       add hl,de
            ld a,h
pl_wa:      add a,0
            sbc a,a
pl_nm:      and $20
            ld (pl_mix+1),a
            exx
            add hl,de
            ld a,h
pl_wb:      add a,0
            sbc a,a
pl_dm:      and 1
pl_mix:     or 0
pl_rest:    xor 9
            ld (LATCH),a
            exx
            djnz pl_s
            ld a,(pl_wa+1)          ; both thin out
            call pl_thin
            ld (pl_wa+1),a
            ld a,(pl_wb+1)
            call pl_thin
            ld (pl_wb+1),a
            dec c
            jr nz,pl_unit
            jp pl_step
pl_end:     ld a,(pl_rest+1)
            ld (LATCH),a
            call snd_reset
            pop iy
            pop ix
            ret
pl_thin:    ld b,a
            rrca
            rrca
            rrca
            rrca
            rrca
            and 7
            neg
            add a,b
            ret
; Note A, B further up the table -> A = how long, BC = what to add for each sample; Z = a rest
pl_note:    push hl
            cp 255
            jr nz,.len
            xor a
.len:       ld c,a
            rlca
            rlca
            rlca
            and 7
            push de
            ld e,a
            ld d,0
            ld hl,MUSLEN
            add hl,de
            ld a,(hl)
            ld (.l+1),a
            ld a,c
            and 31
            jr z,.rest
            dec a
            add a,b
            add a,a
            ld e,a
            ld hl,MUSTEP
            add hl,de
            ld c,(hl)
            inc hl
            ld b,(hl)
            or 1
.rest:      pop de
            pop hl
.l:         ld a,0
            ret
pl_a:       db 1
pl_b:       db 1
; Jingle A when the next picture is there; with the tune off, sound C instead.  Keeps BC, DE, HL
jingle:     push hl
            ld hl,muson
            bit 0,(hl)
            pop hl
            jr z,.fx
            ld (fan),a
            ret
.fx:        ld a,c
            or a
            jp nz,sfx
            ret
