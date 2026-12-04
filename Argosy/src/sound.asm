; VZ speaker driver. The 50 Hz tracker selects a 16-bit source period.
; Field-timed software synthesis plays music and two prioritised effects.
; effect slot (segments of 7 bytes, see music.py)
HS_PTR          equ 0
HS_CNT          equ 2
HS_DIV          equ 3
HS_DD           equ 5
HS_MODE         equ 7
HS_ARG          equ 8
HS_PRIO         equ 9
HS_START        equ 10
HS_SIZE         equ 12

snd_init:
        ld hl,snd_vars
        ld de,snd_vars+1
        ld bc,snd_vars_end-snd_vars-1
        ld (hl),0
        ldir
        ld a,5Bh
        ld (nz_seed),a
        ; fall through

; (re)start the tone generator: counter 0 as a square wave, effects off
snd_fe:
snd_fl:
        push hl
        ld hl,hslot0
        call clr_hslots
        ld hl,0
        ld (cur_div),hl
        ld (audio_step),hl
        ld (audio_step32),hl
        ld (audio_adv),hl
        pop hl
        ret

clr_hslots:
        ld b,2*HS_SIZE
.c:     ld (hl),0
        inc hl
        djnz .c
        ret

; ---------------------------------------------------------------------
; the tune: one voice, patterns of notes (tools/waltz.py).
;   a note byte: bits 5-0 pitch (0 rest, 63 the pattern's end), bits 7-6
;   its length in eighths, 2, 1 or 4, or 3: in the next byte
;   an order list: pattern numbers; 255 from the top, 254 the end
; ---------------------------------------------------------------------
EIGHTH          equ 7                   ; fields

; the waltz: on, if it is not playing already
waltz_on:
        ld a,(trk_on)
        or a
        ret nz
        ld hl,TRK_WALTZ
trk_play:                               ; HL = order list
        ld (trk_ord),hl
        ld (trk_start),hl
        ld hl,TP_END                    ; (an empty pattern: on to the first)
        ld (trk_ptr),hl
        xor a
        ld (trk_cur),a
        inc a
        ld (trk_rep),a
        ld (trk_on),a
        ret
TP_END: db 63

trk_tick:
        ld a,(trk_on)
        or a
        ret z
        ld hl,trk_age
        inc (hl)
        ld hl,trk_rep
        dec (hl)
        jr z,.next
        ld a,(hl)                       ; its last field: a breath, if the
        dec a                           ; same note follows
        ret nz
        ld hl,(trk_ptr)
        ld a,(hl)
        and 63
        ld hl,trk_cur
        cp (hl)
        ret nz
        ld (hl),0
        ret
.next:  ld hl,(trk_ptr)
.note:  ld a,(hl)
        inc hl
        cp 63
        jr z,.order
        ld c,a
        and 63
        ld (trk_cur),a
        ld a,c
        rlca
        rlca
        and 3
        ld b,2
        jr z,.len
        dec b
        dec a
        jr z,.len
        ld b,4
        dec a
        jr z,.len
        ld b,(hl)
        inc hl
.len:   ld (trk_ptr),hl
        xor a
        ld (trk_age),a
.mul:   add a,EIGHTH
        djnz .mul
        ld (trk_rep),a
        ret
.order: ld hl,(trk_ord)
.o2:    ld a,(hl)
        inc hl
        cp 254
        jr z,mus_stop
        jr c,.pat
        ld a,(mus_once)                 ; the top again, or (in the attract
        or a                            ; sequence) that was it
        jr nz,.over
        ld hl,(trk_start)
        jr .o2
.over:  ld (tune_done),a
        jr mus_stop
.pat:   ld (trk_ord),hl
        add a,a
        ld e,a
        ld d,0
        ld hl,TRK_PAT
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jr .note

mus_stop:

        xor a
        ld (trk_on),a
        ld (trk_cur),a
        ret

; ---------------------------------------------------------------------
; effects.  HL = effect program, A = priority: a slot playing something
; of higher priority is left alone.  Keeps every register except AF.
; ---------------------------------------------------------------------
sfx:
        push bc
        push de
        push hl
        push ix
        ld b,a
        ex de,hl
        ld ix,hslot0                    ; the same effect again: restart it
        call .same
        jr z,.take
        ld ix,hslot1
        call .same
        jr z,.take
        ld ix,hslot0                    ; a free slot
        ld a,(ix+HS_PTR+1)
        or a
        jr z,.take
        ld ix,hslot1
        ld a,(ix+HS_PTR+1)
        or a
        jr z,.take
        ld a,(hslot0+HS_PRIO)           ; else the less important one
        ld c,a
        ld a,(hslot1+HS_PRIO)
        cp c
        ld ix,hslot1
        jr c,.low
        ld ix,hslot0
        ld a,c
.low:   cp b
        jr z,.take
        jr nc,.x
.take:  ld (ix+HS_PTR),e
        ld (ix+HS_PTR+1),d
        ld (ix+HS_START),e
        ld (ix+HS_START+1),d
        ld (ix+HS_CNT),1
        ld (ix+HS_PRIO),b
.x:     pop ix
        pop hl
        pop de
        pop bc
        ret
.same:  ld a,(ix+HS_PTR+1)
        or a
        jr z,.ns
        ld a,(ix+HS_START)
        cp e
        ret nz
        ld a,(ix+HS_START+1)
        cp d
        ret
.ns:    or 1
        ret
; silence every effect (keeps HL and BC)
sfx_stop:
        push hl
        push bc
        ld hl,hslot0
        call clr_hslots
        pop bc
        pop hl
        jp out_off

; ---------------------------------------------------------------------
; ticks (from the scan-line clock): snd_tick 50 times a second, snd_half
; between.  Keep every register except AF.
; ---------------------------------------------------------------------
snd_tick:
        push hl
        call trk_tick
        pop hl
snd_half:
        push ix
        push iy
        call hw_sub
        pop iy
        pop ix
        ret

; one ~100 Hz step: the effect slots, then what counter 0 should play
hw_sub:
        ld ix,hslot0
        call hs_tick
        ld ix,hslot1
        call hs_tick
        ld hl,hw_par
        inc (hl)
        ld a,(snd_mute)
        or a
        jp nz,out_off
        ld a,(hslot0+HS_PTR+1)
        or a
        ld a,(hslot1+HS_PTR+1)
        jr z,.s1
        ld ix,hslot0
        or a
        jp z,hs_out
        ld a,(hw_par)                   ; both busy: take turns
        rra
        jp nc,hs_out
        ld ix,hslot1
        jp hs_out
.s1:    ld ix,hslot1
        or a
        jp nz,hs_out
        ; no effect: the tracker
        ld a,(trk_on)
        or a
        jr z,.nt
        ld a,(mix_on)                   ; the menus' mixer plays the music
        or a
        jp nz,out_off
        ld a,(mus_off)                  ; F5: the music muted (it runs on,
        or a                            ; silent, to come back in time)
        jp nz,out_off
        ld a,(trk_cur)
        or a
        jp z,out_off
        add a,a
        ld e,a
        ld d,0
        ld hl,TRK_TAB-2
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(trk_age)                  ; a held note: a slow, shallow vibrato
        cp 18
        jp c,out_div
        ld e,h
        ld d,0
        and 8
        jr z,.v
        add hl,de
        jp out_div
.v:     or a
        sbc hl,de
        jp out_div
.nt:    jp out_off

; counter 0 plays effect slot IX
hs_out: ld a,(ix+HS_MODE)
        cp 2
        jp z,out_off
        cp 1
        jr z,.noise
        ld l,(ix+HS_DIV)
        ld h,(ix+HS_DIV+1)
        cp 3
        jp nz,out_div
        ld b,(ix+HS_ARG)                ; vibrato: +- divisor >> arg
        ld e,l
        ld d,h
.sh:    srl d
        rr e
        djnz .sh
        ld a,(hw_par)
        and 2
        jr z,.p
        or a
        sbc hl,de
        jp out_div
.p:     add hl,de
        jp out_div
.noise: ld a,(ix+HS_ARG)
        ld (nzs_mask+1),a
        ld a,(ix+HS_DIV+1)
        ld (nzs_band+1),a
        jp out_noise

; flight effect slot tick (IX = slot)
; segment: frames, divisor(2), divisor change(2), mode, arg
hs_tick:
        ld l,(ix+HS_PTR)
        ld h,(ix+HS_PTR+1)
        ld a,h
        or a
        ret z
        dec (ix+HS_CNT)
        jr z,.load
        ld l,(ix+HS_DIV)
        ld h,(ix+HS_DIV+1)
        ld e,(ix+HS_DD)
        ld d,(ix+HS_DD+1)
        add hl,de
        ld (ix+HS_DIV),l
        ld (ix+HS_DIV+1),h
        ret
.load:  ld a,(hl)
        or a
        jr nz,.seg
        ld (ix+HS_PTR+1),a              ; finished
        ld (ix+HS_PRIO),a
        ret
.seg:   ld (ix+HS_CNT),a
        push ix
        pop de
        inc de
        inc de
        inc de                          ; DE = slot + HS_DIV
        inc hl
        ld bc,6
        ldir
        ld (ix+HS_PTR),l
        ld (ix+HS_PTR+1),h
        ret

 ; Convert the original 1,108,800 Hz counter divisor to a phase step
; for the VZ DAC at CPU/228 samples per second. Keep all 16 input bits.
DDS_NUMERATOR equ 4671107
out_div:
        xor a
        ld (nz_on),a
.step:  ld de,(cur_div)
        ld a,h
        cp d
        jr nz,.changed
        ld a,l
        cp e
        ret z
.changed:
        ld (cur_div),hl
        ld a,h
        or a
        jr nz,.divide
        ld a,l
        cp 142
        jr nc,.divide
        ld de,$7fff
        jr .store
.divide:ld b,h
        ld c,l
        ld hl,DDS_NUMERATOR >> 16
        ld de,DDS_NUMERATOR & $ffff
        ld a,16
.bit:   sla e
        rl d
        adc hl,hl
        jr c,.overflow
        or a
        sbc hl,bc
        jr nc,.one
        add hl,bc
        jr .next
.overflow:
        or a
        sbc hl,bc
.one:   inc e
.next:  dec a
        jr nz,.bit
.store: ld h,d
        ld l,e
        add hl,hl
        ld b,h                          ; BC = 2 steps
        ld c,l
        add hl,hl
        add hl,hl                       ; 8
        add hl,de                       ; 9
        add hl,hl
        add hl,de                       ; 19
        add hl,hl
        add hl,de                       ; 39
        add hl,hl
        add hl,hl
        add hl,hl                       ; 312: a field of scan lines
        ld (audio_adv),hl
        ld h,d
        ld l,e
        srl h
        rr l
        add hl,bc                       ; 2.5
        ld b,d
        ld c,e
        rept 5
        srl b
        rr c
        endr
        add hl,bc                       ; 2.53: a row copied, 580 T
        ld (audio_step32),hl
        ld (audio_step),de
        ret
out_off:
        ld hl,0
        ld (field_phase),hl
        ld a,l
        ld (nz_on),a
        ld (cur_div),hl
        ld (audio_step),hl
        ld (audio_step32),hl
        ld (audio_adv),hl
        ld (audio_phase),hl
        ret
out_noise:
        ld a,r
nzs_mask: and 0
nzs_band: add a,0
        srl a                           ; the register's pace: 1 hisses, 16
        inc a                           ; rumbles
        ld (nz_on),a
        ld a,r                          ; (while a page is copied: any pitch)
        ld l,a
        ld a,(nz_reg)
        and 7
        or 1
        ld h,a
        jp out_div.step
