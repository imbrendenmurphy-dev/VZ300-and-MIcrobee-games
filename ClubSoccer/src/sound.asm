; ---------------------------------------------------------------------------
; Sound.  The speaker (latch bits 0 and 5) is toggled by wait_frame in the
; time it spends waiting for field sync anyway, so a sound costs no game
; time: snd_tick sets once a frame the period wait_frame uses (snd_base, 0
; for silence) and a random spread (snd_mask, from R) that turns a tone into
; noise.  Each wait-loop pass is about 90 T-states.
; ---------------------------------------------------------------------------
SND_KICK    equ 0               ; (in order of strength: a weaker sound
SND_GOT     equ 1               ;  never cuts off a stronger one)
SND_WHISTLE equ 2
SND_LONG    equ 3
SND_ROAR    equ 4

snd_tab:                        ; frames, gate, spread, period, fade shift
        db 2,0,3,9,0            ; a kick: a short knock
        db 4,0,0,14,0           ; your man has the ball: a short blip
        db 9,0,0,6,0            ; the whistle (about 3 kHz)
        db 44,8,0,6,0           ; half time / full time: three blasts
        db 80,0,15,1,4          ; a goal: the crowd roars, then dies away

snd_kick:                       ; (keeps every register)
        push af
        ld a,SND_KICK
        call snd_play
        pop af
        ret

snd_play:                       ; start sound A (keeps BC, DE, HL)
        push hl
        push de
        ld e,a
        ld a,(snd_t)
        or a
        jr z,.go
        ld a,(snd_id)
        cp e
        jr z,.go
        jr nc,.x                ; a stronger one is playing
.go:    ld a,e
        ld (snd_id),a
        ld d,0
        ld l,a
        ld h,d
        add hl,hl
        add hl,hl
        add hl,de               ; x 5
        ld de,snd_tab
        add hl,de
        ld (snd_p),hl
        ld a,(hl)
        ld (snd_t),a
.x:     pop de
        pop hl
        ret

snd_tick:                       ; once a frame: what wait_frame plays
        ld a,(sndoff)
        or a
        jr nz,.off
        ld a,(snd_t)
        or a
        jr z,.off
        dec a
        ld (snd_t),a
        ld c,a                  ; frames left
        ld hl,(snd_p)
        ld b,(hl)               ; the length
        inc hl
        and (hl)                ; the gate: silent while (left & gate)
        jr nz,.off
        inc hl
        ld a,(hl)
        ld (snd_mask),a
        inc hl
        ld d,(hl)               ; the period
        inc hl
        ld a,(hl)               ; fading: the period + (elapsed >> shift)
        or a
        jr z,.set
        ld e,a
        ld a,b
        sub c
.sh:    srl a
        dec e
        jr nz,.sh
        add a,d
        ld d,a
.set:   ld a,d
        ld (snd_base),a
        ret
.off:   xor a
        ld (snd_base),a
        ret
