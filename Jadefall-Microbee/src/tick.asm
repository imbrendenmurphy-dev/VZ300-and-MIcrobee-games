game_tick:
            ld a,(in_new)
            and IN_PAUSE
            jr z,.np
            ld (pause_req),a
.np:        call player_tick
            ld a,(rs_pend)
            or a
            call nz,rs_check
            call objs_tick
            ld a,(p_state)
            cp ST_ROPE
            call z,rope_place
            call crumble_tick
            call hud_tick
            ld hl,frame_ct
            inc (hl)
            ld a,(hl)               ; now and then, the region's ambience
            and 127
            cp 64
            jr nz,.na
            call random
            rlca
            jr nc,.na
            ld a,(cur_region)
            add a,a
            ld l,a
            ld h,0
            ld de,amb_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            xor a
            call sfx
.na:        ld a,(frame_ct)         ; the room's tune again after a fanfare
            and 63
            ret nz
            ld a,(music_vol)
            or a
            ret z
            call m_busy
            ret nz
            ld a,(rm_music)
            jp play_song

