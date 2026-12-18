; =====================================================================
;  sound.asm - effects and tunes.  The tone itself is made in wait_fs
;  (video.asm) while the frame waits; this just says which tone.
;  effect steps: period, delta per frame, frames (+$80 = noise); 0,0,0 ends
;  tunes: period (0 = rest), frames; frames 0 = end
; =====================================================================

; play_sfx: HL = effect, A = priority (higher wins)
play_sfx:
            ld b,a
            ld a,(sfx_ptr+1)
            or a
            jr z,.go
            ld a,(sfx_prio)
            cp b
            jr z,.go
            ret nc
.go:        ld a,b
            ld (sfx_prio),a
            ld (sfx_ptr),hl
            xor a
            ld (sfx_left),a
            ret

; play_tune: HL = tune, A = 1 loop / 0 once
play_tune:
            ld (mus_loop),a
            ld (mus_ptr),hl
            ld (mus_start),hl
            xor a
            ld (mus_left),a
            inc a
            ld (mus_on),a
            ret
stop_tune:
            xor a
            ld (mus_on),a
            ld (snd_per),a
            ret
mus_loop:   db 0
mus_start:  dw 0

sound_tick:
            ld a,(sound_on)
            or a
            jr nz,.on
            xor a
            ld (snd_per),a
            ld h,a
            ld l,a
            ld (sfx_ptr),hl
            ret
.on:        ld a,(sfx_left)
            or a
            jr z,.next
            dec a
            ld (sfx_left),a
            ld a,(sfx_delta)
            ld b,a
            ld a,(snd_per)
            add a,b
            jr nz,.p
            inc a
.p:         ld (snd_per),a
            ret
.next:      ld hl,(sfx_ptr)
            ld a,h
            or a
            jr z,.music
            ld a,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld (sfx_ptr),hl
            ld e,a
            ld a,b
            or a
            jr z,.end
            and $7F
            dec a
            ld (sfx_left),a
            ld a,b
            and $80
            ld (snd_noise),a
            ld a,c
            ld (sfx_delta),a
            ld a,e
            ld (snd_per),a
            ret
.end:       ld hl,0
            ld (sfx_ptr),hl
            xor a
            ld (sfx_prio),a
            ld (snd_noise),a
            ld (snd_per),a
.music:     xor a
            ld (snd_noise),a
            ld a,(mus_on)
            or a
            jr z,.quiet
            ld a,(mus_left)
            or a
            jr z,.note
            dec a
            ld (mus_left),a
            ret
.note:      ld hl,(mus_ptr)
            ld a,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld (mus_ptr),hl
            ld c,a
            ld a,b
            or a
            jr nz,.play
            ; the end: again, or stop
            ld a,(mus_loop)
            or a
            jr z,.stop
            ld hl,(mus_start)
            ld (mus_ptr),hl
            jr .note
.stop:      xor a
            ld (mus_on),a
            jr .quiet
.play:      dec a
            ld (mus_left),a
            ld a,c
            ld (snd_per),a
            ret
.quiet:     xor a
            ld (snd_per),a
            ret
