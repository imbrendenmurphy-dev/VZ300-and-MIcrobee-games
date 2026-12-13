; ---------------------------------------------------------------------------
; Action replay.  Each frame, what draw_objects draws is recorded: the
; camera, then up to RECMAX entries of (sprite or dot, x, y), into a 64-byte
; slot.  The 100 slots fill the memory nothing else uses during a match:
; the front end's picture buffer (DOS RAM bank 1, $4000-$47FF) and the tails
; of the two upper banks past the pitch copies ($F780-$FFFF).  That is the
; last 4 seconds.  A goal lets it run RP_TAIL frames more, then stops it,
; and before the kick-off the recording is played back.
; ---------------------------------------------------------------------------
RSLOTS  equ 100
RECMAX  equ 20                  ; entries a frame: 3 + 20 * 3 bytes
RP_TAIL equ 25                  ; frames recorded after a goal
MSG_REPLAY equ 8
REC_BUF equ $7B80              ; this frame's slot as it is built (the ROM's
                                ;  system area, unused while the game runs)
SP_DOT  equ $F0                 ; an entry's first byte: kit * 32 + frame, or $F0 + a stamp

; Only while the ball is in a final third (goals come from there, and it
; halves the cost); entering the middle third starts the recording afresh.
rec_begin:
        ld hl,REC_BUF+63        ; (nothing kept)
        ld a,(by_+1)
        cp (PT+150)*16/256
        jr c,.on
        cp (PB-150)*16/256
        jr nc,.on
        ld a,(rec_off)          ; (after a goal, whatever it does)
        or a
        jr nz,.on
        ld a,(rec_tail)
        or a
        jr nz,.on
        ld (rec_cnt),a
        ld (rec_ptr),hl
        ret
.on:    ld hl,REC_BUF+3
        ld (rec_ptr),hl
        ret

; A = what, D = x, E = y: one entry (changes A, F and HL).  The frame's
; buffer is one page, so its end is a low byte; while the recording is off
; or a replay draws, the pointer sits at the end and nothing is kept.
rec_add:
        ld hl,(rec_ptr)
        ld (hl),a
        ld a,l
        cp (REC_BUF&255)+3+RECMAX*3
        ret nc
        inc l
        ld (hl),d
        inc l
        ld (hl),e
        inc l
        ld (rec_ptr),hl
        ret

; the frame into its slot: the camera, the bytes used, the entries
rec_commit:
        ld a,(rec_off)
        or a
        ret nz
        ld a,(rec_ptr)
        cp (REC_BUF+63)&255     ; (midfield: nothing to keep)
        ret z
        sub REC_BUF&255
        ld (REC_BUF+2),a
        ld c,a
        ld b,0
        push bc
        ld a,(camx)
        ld (REC_BUF),a
        ld a,(camy)
        ld (REC_BUF+1),a
        ld a,(rec_slot)
        call slot_addr
        out (MAPPER),a
        ex de,hl
        ld hl,REC_BUF
        pop bc
        ldir
        ld a,(cur_map)
        out (MAPPER),a
        ld a,(rec_slot)
        inc a
        cp RSLOTS
        jr c,$+3
        xor a
        ld (rec_slot),a
        ld a,(rec_cnt)
        cp RSLOTS
        jr nc,$+6
        inc a
        ld (rec_cnt),a
        ld a,(rec_tail)         ; after a goal: a moment more, then stop
        or a
        ret z
        dec a
        ld (rec_tail),a
        ret nz
        inc a
        ld (rec_off),a
        ret

; slot A: HL = where, A = the mapping that shows it
slot_addr:
        cp 32
        jr nc,.up
        call .x64
        ld de,$4000             ; DOS RAM bank 1
        add hl,de
        ld a,(cur_map)
        or 2
        ret
.up:    sub 32
        ld b,MAP0
        cp 34
        jr c,.u
        sub 34
        ld b,MAP1
.u:     call .x64
        ld de,$F780             ; past the pitch copies (and the packed pitch)
        add hl,de
        ld a,b
        ret
.x64:   ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret

; the goal: a moment more
rec_goal:
        ld a,RP_TAIL
        ld (rec_tail),a
        ret

; Before the kick-off after a goal: the recording, oldest first.  FIRE ends
; it.  It runs its own frames; everything it draws is put back at the end.
replay:
        ld a,(rec_off)
        or a
        ret z
        xor a
        ld (snd_base),a         ; (quiet)
        ld (snd_t),a
        ld a,(rec_cnt)
        or a
        jr z,.done
        ld (rp_left),a
        ld b,a
        ld a,(rec_slot)
        sub b
        jr nc,$+4
        add a,RSLOTS
        ld (rp_slot),a
        ld a,MSG_REPLAY
        call show_msg
.f:     ld a,(rp_slot)          ; the frame: its camera, then what it showed
        call slot_addr
        out (MAPPER),a
        ld de,REC_BUF
        ld bc,64
        ldir
        ld a,(cur_map)
        out (MAPPER),a
        ld a,(REC_BUF)
        ld (camx),a
        ld a,(REC_BUF+1)
        ld (camy),a
        call set_view
        call rp_draw
        call draw_hud
        call wait_frame
        call blit
        call restore
        call read_input
        ld hl,frames
        inc (hl)
        ld a,(p2blk+fedge-pblk)
        ld hl,fedge
        or (hl)
        or a
        jr nz,.done
        ld a,(rp_slot)
        inc a
        cp RSLOTS
        jr c,$+3
        xor a
        ld (rp_slot),a
        ld hl,rp_left
        dec (hl)
        jr nz,.f
.done:  xor a                   ; recording again from the kick-off
        ld (rec_off),a
        ld (rec_cnt),a
        ld (rec_tail),a
        jp show_msg

rp_draw:
        ld hl,REC_BUF+63        ; (draw_spr and stamp keep nothing)
        ld (rec_ptr),hl
        ld a,(REC_BUF+2)
        add a,REC_BUF&255
        ld (rec_n),a            ; the end
        ld hl,REC_BUF+3
.l:     ld a,(rec_n)
        cp l
        ret z
        ret c
        ld a,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld e,(hl)
        inc hl
        push hl
        cp SP_DOT
        jr nc,.dot
        ld c,a                  ; kit * 32 + frame
        rlca
        rlca
        rlca
        and 7
        ld b,a
        ld a,c
        and 31
        ld c,a
        call draw_spr
        jr .n
.dot:   and 15                  ; (the ball with its trail)
        cp 2*4
        jr nc,.st
        cp 1*4
        jr c,.st
        call ball_at
        jr .n
.st:    call stamp
.n:     pop hl
        jr .l
