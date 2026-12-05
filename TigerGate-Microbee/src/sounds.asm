; sounds.asm - which tune and which effect; instruments and effects for audio.asm
dosound:    ld a,(demo) : or a : ret nz
            ld a,(sfxreq) : or a : jr z,.mus
            ld e,a : xor a : ld (sfxreq),a
            ld a,e : cp SFX_WIN : jr z,.win
            dec a : add a,a : ld l,a : ld h,0 : ld bc,sfxtab : add hl,bc : ld a,(hl) : inc hl : ld h,(hl) : ld l,a
            ld a,e : jp snd_fx
.win:       ld hl,mus_win : jp m_play
.mus:       call m_busy : ret nz
stage_tune: ld a,(demo) : or a : ret nz
            ld hl,(stmus) : jp m_play
sfx:        ld hl,sfxreq : cp (hl) : ret c                  ; ask for an effect: the higher number wins
            ld (hl),a : ret
; jingle: HL = a tune: plays it to its end, the picture still alive
jingle:     call m_play
.l:         call field : call m_busy : jr nz,.l
            ret

; instrument: start duty, decay a field, least duty, flags (bit 0 noise)
instruments:
            db 44,1,14,0        ; 0 lead
            db 64,2,20,0        ; 1 bass
            db 30,1,10,0        ; 2 soft
            db 96,18,0,1        ; 3 snare
            db 56,7,0,0         ; 4 short
            db 60,1,34,0        ; 5 organ
            db 72,5,4,0         ; 6 bell
            db 110,14,0,0       ; 7 thump
            db 70,14,0,1        ; 8 hat
            db 40,0,40,0        ; 9 beep
            db 80,3,22,0        ; 10 brass
            db 110,2,0,0        ; 11 gong
            db 90,6,0,1         ; 12 burst
            db 120,2,30,1       ; 13 rumble
            db 44,3,0,0         ; 14 pluck
            db 20,1,6,0         ; 15 whisper
; effects: $80 + instrument, $90 slide, $5F + length, note ... $FF
sfxtab:     dw x_step,x_bow,x_swish,x_rumble,x_block,x_thud,x_hit,x_ctr,x_gong,x_ko
x_step:     db $88,$60,40,$FF
x_bow:      db $8E,$90,$40,0,$65,44,$FF
x_swish:    db $88,$90,0,0,$62,70,$FF
x_rumble:   db $8D,$74,10,$FF
x_block:    db $84,$61,58,$8C,$62,60,$FF
x_thud:     db $8C,$62,20,$87,$90,$E0,$FF,$66,18,$FF
x_hit:      db $83,$61,40,$87,$90,$C0,$FF,$65,30,$FF
x_ctr:      db $86,$60,68,64,$83,$61,40,$87,$90,$C0,$FF,$67,32,$FF
x_gong:     db $8B,$90,$FE,$FF,$7F,20,$FF
x_ko:       db $8C,$63,30,$87,$90,$B0,$FF,$64,44,38,32,$8D,$68,14,$FF
