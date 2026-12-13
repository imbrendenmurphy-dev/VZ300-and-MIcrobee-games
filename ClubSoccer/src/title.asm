; ---------------------------------------------------------------------------
; The title: CLUB SOCCER at a night match, with a tune.  The tune never waits
; for the picture: the player makes a sample of its two voices every 180
; T-states, and where wait_frame would idle, or the blit hide the sound, its
; loop copies 2 bytes of what moves between samples (blk).  So only small
; blocks move, right after the field sync starts (no snow): a runner and his
; ball every other field, and on the beat (16 fields) the crowd hops.
; ---------------------------------------------------------------------------
SPK     equ LATCH_N+1           ; the speaker is bits 0 and 5, opposite
RUN_Y   equ 43                  ; his top row; 14 rows
TT_CRB  equ TB                  ; (TB is free once the picture is up) the crowd hopping: 6 rows
TT_RUN  equ TB+400              ;  the runner: 3 frames x 4 shifts x 14 rows x 4 bytes
TT_BALL equ TB+192              ;  and the ball: 4 shifts x 26 rows x 2 bytes, 2 rows of ball in the middle

; one sample: HL += DE, IX += DE', and each one's top bit to the speaker (leaves the
; alternate registers in)  112 T
        MACRO VOICES
        add hl,de
        ld a,h
        add a,a
        sbc a,a
        and $21
        xor SPK
        ld (LATCH),a
        exx
        add ix,de
        ld a,ixh
        add a,a
        sbc a,a
        and $21
        xor SPK
        ld (LATCH),a
        ENDM

fe_title:
        ld a,LATCH_N
        ld (latch_v),a
        ld hl,title_bg
        call fe_bg
        call fe_show
        call tt_make
        ld hl,tt_vars
        ld de,tt_vars+1
        ld bc,tt_vend-tt_vars-1
        ld (hl),0
        ldir
        ld hl,tune
        ld (m_p),hl
        ld hl,tune_ch
        ld (m_bar),hl
        ld a,(sndoff)
        xor 1
        ld (m_on),a
        ld hl,0
        ld (ph1),hl
        ld (ph2),hl
        call tt_rest            ; (to the start of a field)
.f:     call tt_music
        ld a,(tt_fld)
        rra
        jr c,.odd
        call tt_run
        jr .n
.odd:   call tt_beat
        call read_input
        ld a,(fedge)
        or a
        ld a,0
        jr nz,.x
.n:     call tt_rest
        ld hl,(tt_fld)
        inc hl
        ld (tt_fld),hl
        ld de,TITLE_T
        or a
        sbc hl,de
        jr c,.f
        ld a,1
.x:     push af
        ld a,SPK
        ld (LATCH),a
        xor a
        ld (fields),a
        pop af
        ret

; what moves, made once: the crowd hopping (every other 4 pixels up a row) and
; the ball's strips
tt_make:
        ld hl,TB+35*32
        ld de,TT_CRB
        ld b,192
.c:     bit 0,e
        ld a,(hl)
        jr z,.s
        ld a,b                  ; (not in the last row: the touchline is under it)
        cp 33
        ld a,(hl)
        jr c,.s
        push hl
        ld a,l
        add a,32
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        pop hl
.s:     ld (de),a
        inc hl
        inc de
        djnz .c
        ld hl,TT_BALL
        ld b,208
.z:     ld (hl),0
        inc hl
        djnz .z
        ld hl,$1500             ; the ball, 3 pixels from the second
        ld ix,TT_BALL+12*2
        ld de,52
        ld b,4
.b:     ld (ix+0),h
        ld (ix+1),l
        ld (ix+2),h
        ld (ix+3),l
        srl h
        rr l
        srl h
        rr l
        add ix,de
        djnz .b
        ld hl,run_spr           ; the runner's shifts, each from the one before
        ld ix,TT_RUN
        ld c,3
.f:     push bc
        push ix
        pop de
        ld bc,56
        ldir
        ld b,3*14
.r:
        ld a,(ix+0)
        ld (ix+56),a
        ld a,(ix+1)
        ld (ix+57),a
        ld a,(ix+2)
        ld (ix+58),a
        ld a,(ix+3)
        ld (ix+59),a
        dup 2
        srl (ix+56)
        rr (ix+57)
        rr (ix+58)
        rr (ix+59)
        edup
        ld de,4
        add ix,de
        djnz .r
        ld e,56
        add ix,de
        pop bc
        dec c
        jr nz,.f
        ret

; on the beat the crowd hops, and comes down half way; PRESS FIRE blinks
tt_beat:
        ld a,(tt_fld)
        ld c,a
        ld hl,TT_CRB
        and 15
        dec a
        jr z,.cr
        ld hl,TB+35*32
        cp 8
        jr z,.cr
        ld a,c
        and 63
        ld hl,TB+RUN_Y*32       ; (plain grass)
        cp 51
        jr z,.tx
        cp 3
        ret nz
        ld hl,TB+58*32
.tx:    ld de,$7000+58*32
        ld a,5*16/2
        jr .go
.cr:    ld de,$7000+35*32
        ld a,6*16/2
.go:    ld bc,1
        ld (blk.sa+1),bc
        ld (blk.sb+1),bc
        jp blk

; the runner and his ball, a pixel on
tt_run:
        ld hl,tt_x
        ld a,(hl)
        inc a
        cp 148
        jr c,$+3
        xor a
        ld (hl),a
        ld c,a
        rrca                    ; which frame: 0 1 2 1
        rrca
        and 3
        cp 3
        jr nz,$+4
        ld a,1
        add a,a
        add a,a
        ld b,a
        ld a,c
        and 3
        add a,b
        ld hl,TT_RUN            ; + 56 x (frame x 4 + shift)
        ld de,56
        jr z,.s1
        ld b,a
.s:     add hl,de
        djnz .s
.s1:    ld a,c                  ; the column: -4 to 32
        rrca
        rrca
        and 63
        sub 4
        push af
        push bc
        ld de,4*256+14          ; 4 bytes wide
        call .put
        pop bc
        ld a,(tt_fld)           ; the ball: a bounce a beat
        rra
        and 7
        ld e,a
        ld d,0
        ld hl,bounce8
        add hl,de
        ld e,(hl)
        sla e
        ld hl,TT_BALL
        add hl,de
        ld a,c
        and 3
        jr z,.b1
        ld b,a
        ld e,52
.b:     add hl,de
        djnz .b
.b1:    pop af
        add a,4
        cp 33
        jp p,.off
        ld de,2*256+14
; HL = a strip of E rows of D bytes: at column A, RUN_Y
.put:   ld c,a
        cp 33                   ; (-4 to -1, or against the right edge: clipped)
        jr nc,.clip
        add a,d
        cp 33
        jr c,.in
.clip:  push de
        ld iy,clipb
.cy:    ld b,d
        ld a,c
.cx:    cp 32
        push af
        ld a,(hl)
        jr c,$+3
        xor a
        ld (iy+0),a
        inc iy
        inc hl
        pop af
        inc a
        djnz .cx
        dec e
        jr nz,.cy
        pop de
        ld hl,clipb
.in:    push hl
        ld a,d
        cp 4
        ld hl,1                 ; steps between words: 1, 29, or 31 and 31
        ld de,29
        ld a,14
        jr z,.w
        ld hl,31
        ld e,l
        ld a,7
.w:     ld (blk.sa+1),hl
        ld (blk.sb+1),de
        ld b,a
        ld a,c                  ; the address: the column may be negative
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,$7000+RUN_Y*32
        add hl,de
        ex de,hl
        pop hl
        ld a,b
        jr blk
.off:   ret

; Copy 2 x A words from HL to DE, playing meanwhile: after a word HL moves on by
; 1 + the step at .sa, after the next 1 + .sb.  180 T a word.
blk:    ld (.sp+1),sp
        ld b,a
        ld (.de+1),de           ; (nothing is pushed: SP is in the data)
        ld sp,hl
        exx
.de:    ld hl,0
        ld de,(inc2)
        exx
        ld hl,(ph1)
        ld de,(inc1)
        ld ix,(ph2)
.l:     VOICES
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
.sa:    ld bc,0
        add hl,bc
        exx
        ld a,(LATCH)            ; (13 T, as the djnz)
        VOICES
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
.sb:    ld bc,0
        add hl,bc
        exx
        djnz .l
        ld (ph1),hl
        ld (ph2),ix
.sp:    ld sp,0
        ret

; play until the next field starts
tt_rest:
        ld a,(m_noise)
        or a
        jr nz,.noise
        ld hl,(ph1)
        ld de,(inc1)
        ld ix,(ph2)
        exx
        ld de,(inc2)
        exx
.lo:    VOICES
        exx
        ld bc,0                 ; (37 T, so a sample is 180 here too)
        ld bc,0
        ld bc,0
        ld a,0
        ld a,(LATCH)
        add a,a
        jp nc,.lo
.hi:    VOICES
        exx
        ld bc,0
        ld bc,0
        ld bc,0
        ld a,0
        ld a,(LATCH)
        add a,a
        jp c,.hi
        ld (ph1),hl
        ld (ph2),ix
        ret
.noise: ld hl,(tt_seed)         ; a clap: a field of noise
        ld a,h
        or l
        jr nz,$+3
        inc l
        ld d,0                  ; (D = 1 once the sync has gone)
.n:     add hl,hl
        jr nc,.n1
        ld a,l
        xor $2D
        ld l,a
.n1:    ld a,h
        add a,a
        sbc a,a
        and $21
        xor SPK
        ld (LATCH),a
        ld b,8
        djnz $
        ld a,(LATCH)
        add a,a
        jr nc,.n2
        ld d,1
        jr .n
.n2:    dec d
        jr z,.n3
        inc d
        jr .n
.n3:    ld (tt_seed),hl
        ret

; a field of the tune: what the voices play
tt_music:
        xor a
        ld (m_noise),a
        ld a,(m_on)
        or a
        ret z
        ld a,(m_f)
        or a
        jr nz,.mid
        ld hl,(m_p)             ; a step: 8 fields
        ld a,(hl)
        inc hl
        ld (m_p),hl
        cp $FF
        jr nz,.st
        xor a                   ; the end
        ld (m_on),a
        ld h,a
        ld l,a
        ld (inc1),hl
        jp .i2
.st:    or a                    ; 0: the last one goes on
        jr z,.acc
        ld hl,0
        ld b,h
        sub 2
        jr c,.set               ; a rest
        jr nz,.nk
        inc a                   ; a clap
        ld (m_noise),a
        jr .set
.nk:    dec a
        jr nz,.nw
        inc b                   ; the whistle
        jr .set
.nw:    dec a
        ld hl,tune_n
        call .word
.set:   ld (inc1),hl
        ld a,b
        ld (m_wh),a
        jr .acc
.mid:   cp 7                    ; a gap before the next
        jr nz,.acc
        ld hl,(m_p)
        ld a,(hl)
        or a
        jr z,.acc
        ld hl,0
        ld (inc1),hl
        xor a
        ld (m_wh),a
.acc:   ld hl,m_f
        ld c,(hl)               ; C = the field of the step, B = the step of the bar
        ld a,c
        inc a
        and 7
        ld (hl),a
        inc hl                  ; (m_s)
        ld b,(hl)
        ld de,(m_bar)
        jr nz,.ns
        ld a,b
        inc a
        and 7
        ld (hl),a
        jr nz,.ns
        ld h,d
        ld l,e
        inc hl
        ld (m_bar),hl
.ns:    ld a,(m_wh)
        or a
        jr z,.ch
        ld hl,WH1               ; the pea rattling: two pitches in turn
        bit 0,c
        jr z,$+5
        ld hl,WH2
        ld (inc1),hl
        ld hl,WH3
        jr .i2
.ch:    ld hl,0                 ; oom (the bass), pah (the chord, a note a field)
        ld a,(de)
        or a
        jr z,.i2
        bit 0,b
        jr nz,.i2
        dec a
        add a,a
        add a,a
        ld e,a
        ld a,c
        cp 6
        jr nc,.i2
        bit 1,b
        ld a,0
        jr z,.bas
        ld a,c
        cp 3
        jr c,$+4
        sub 3
        inc a
.bas:   add a,e
        ld hl,chords
        call .word
.i2:    ld (inc2),hl
        ld a,h                  ; both voices quiet: the same phase, or the
        or l                    ;  speaker buzzes between the two
        ld hl,(inc1)
        or h
        or l
        ret nz
        ld h,a
        ld l,a
        ld (ph1),hl
        ld (ph2),hl
        ret
.word:  add a,a                 ; HL = word A of the table at HL
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret

tt_vars:
tt_fld:  dw 0                   ; fields
tt_x:    db 0                   ; the runner, 0-147
tt_seed: dw 0
ph1:     dw 0                   ; the voices: phase
ph2:     dw 0
inc1:    dw 0                   ;  and step a sample
inc2:    dw 0
m_on:    db 0
m_noise: db 0                   ; 1: a clap this field
m_wh:    db 0                   ; 1: the whistle
m_f:     db 0                   ; the field of the step
m_s:     db 0                   ; the step of the bar (after m_f)
m_p:     dw 0                   ; the next step
m_bar:   dw 0                   ; this bar's chord
tt_vend:
clipb:   ds 56
