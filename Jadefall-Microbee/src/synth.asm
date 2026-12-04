; synth.asm - aud_tick: one field of music and effects; sets the engine's synth up
aud_tick:
            ld ix,m_chan1
            call m_ch
            ld ix,m_chan2
            call m_ch
            ld ix,m_chan3
            call m_ch
            ld ix,m_chsfx
            call m_ch
            ld a,(music_vol)        ; 0 = music off
            ld c,a
            ld hl,(m_chan1+CH_STEP)
            ld (syn_s1+1),hl
            ld a,(m_chan1+CH_DUTY)
            call .vol
            ld (syn_d1+1),a
            ld hl,(m_chan2+CH_STEP)
            ld (syn_s2+1),hl
            ld a,(m_chan2+CH_DUTY)
            call .vol
            ld (syn_d2+1),a
            ; voice 3: the effect if one is sounding, else music
            ld ix,m_chsfx
            ld a,(m_chsfx+CH_PTR+1)
            or a
            jr nz,.fx
            ld a,(ix+CH_DUTY)
            or a
            jr nz,.fx
            ld ix,m_chan3
            ld a,(ix+CH_DUTY)
            call .vol
            jr .v3
.fx:        ld a,(sfx_vol)
            or a
            ld a,(ix+CH_DUTY)
            jr nz,.v3
            xor a
.v3:        ld (syn_d3+1),a
            ld l,(ix+CH_STEP)
            ld h,(ix+CH_STEP+1)
            ld (syn_s3+1),hl
            ; noise on voice 3: switch the synth's voice-3 path
            ld de,syn_tone
            bit 0,(ix+CH_FLAGS)
            jr z,.tone
            ld de,syn_noise
            ld a,(syn_d3+1)
            ld (syn_d3n+1),a
            ld a,(syn_ph3+1)        ; the shift register must not be 0
            or a
            jr nz,.tone
            ld a,$A5
            ld (syn_ph3+1),a
.tone:      ld (syn_j3+1),de
            ; the music's own 50 Hz is the busy flag for the ISR synth
            ld a,(syn_d1+1)
            ld hl,syn_d2+1
            or (hl)
            ld hl,syn_d3+1
            or (hl)
            ld (snd_on),a
            ret
.vol:       inc c
            dec c
            ret nz
            xor a
            ret
