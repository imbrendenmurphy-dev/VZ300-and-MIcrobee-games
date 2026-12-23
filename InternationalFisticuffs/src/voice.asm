; ============================================================================
;  VOICES AND THEMES, streamed off the card (made by tools/voice.py)
;  One byte a sample, 22.2 kHz, 27 levels.  The player itself is made by
;  tools/voiceplay.py and lives in normal high memory at $C800; the film goes
;  over it, so it is looked for first.  Everything else stops while a clip
;  plays; the picture stays.  Always visible.
; ============================================================================
VBUF1   equ $C400           ; two 512-byte buffers in normal high memory:
VBUF2   equ $C600           ; one plays while the other is read
VPLAY   equ $C800

; voice: A = clip (V_...), C = $10 if a fire button may cut it short, $01 if moving
; either stick (or a key) may, else 0.
; Says nothing if the file is in pieces on the card.
voice:  ld l,a
        ld a,(pieces)
        or a
        ret nz
        ld a,l
        push ix
        push iy
        ld ixh,c
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,voice_dir
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(hl)
        or a
        jr z,.out
        ld iyl,a
        push de
        call stop_sfx
        pop hl
        ld e,iyl
        ld d,0
        dec de
        push hl
        add hl,de
        ex de,hl
        pop hl
        call one_run
        jr nz,.out
        call player_in
        jr c,.out
.ns:    ld bc,(joy_c1)          ; which joysticks are really there: bits 0 and 1
        ld a,b
        cp JOYREST
        ccf
        sbc a,a
        and 2
        ld b,a
        ld a,c
        cp JOYREST
        ccf
        ld a,b
        adc a,0
        ld ixl,a
        di
        ld a,MAP_H0
        out ($37),a
        ld hl,VBUF2
        ld de,VBUF2+1
        ld bc,511
        ld (hl),13              ; silence
        ldir
        ld a,$52                ; one read, to the end
        call command
        call token
        ld a,(latch)
        call nc,VPLAY
        call stop
        ld a,1
        out (SPICS),a
        ld a,(latch)
        ld (LATCH),a
        ld a,MAP_H1
        out ($37),a
        xor a
        ld (fieldcnt),a
        ei
.out:   pop iy
        pop ix
        ret

; player_in: is the player still there?  If not, load it (keeps IX, IY and lba).  C = failed
player_in:
        di
        ld a,MAP_H0
        out ($37),a
        ld hl,(VPLAY+3)
        ld de,(VPLAY+5)
        ld a,MAP_H1
        out ($37),a
        ei
        ld bc,$5056             ; "VP"
        or a
        sbc hl,bc
        jr nz,.no
        ex de,hl
        ld bc,$3732             ; "27"
        sbc hl,bc
        ret z
.no:    ld hl,(lba)
        push hl
        ld hl,(lba+2)
        push hl
        push ix
        push iy
        ld hl,S_VPLAY
        ld de,VPLAY
        ld b,4
        ld a,MAP_H0
        call load_secs
        pop iy
        pop ix
        pop hl
        ld (lba+2),hl
        pop hl
        ld (lba),hl
        ret
