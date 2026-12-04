; sv_sum: A = checksum of svbuf 7..82
sv_sum:
            ld hl,svbuf+7
            ld b,SV_LEN-8
            xor a
.l:         add a,(hl)
            inc hl
            djnz .l
            ret

; save_game: A = 1 with a game in progress, 0 settings only.  NC = saved.
save_game:
            ld (svbuf+7),a
            ld hl,s_magic
            ld de,svbuf
            ld bc,6
            ldir
            ld a,1
            ld (svbuf+6),a
            ld a,(rs_room)
            ld (svbuf+8),a
            ld hl,(rs_x)
            ld (svbuf+9),hl
            ld hl,(rs_y)
            ld (svbuf+11),hl
            ld a,(aud_mode)
            ld (svbuf+13),a
            ld a,(music_vol)
            ld (svbuf+14),a
            ld hl,flags
            ld de,svbuf+15
            ld bc,68
            ldir
            call sv_sum
            ld (svbuf+83),a
            ld a,1
            call save_io
            di
            ret

; load_save: reads the file.  -> sv_ok (marker + checksum), sv_game (a game to continue)
load_save:
            xor a
            ld (sv_ok),a
            ld (sv_game),a
            call save_io
            di
            ret c
            ld a,(svbuf+6)
            cp 1
            ret nz
            call sv_sum
            ld hl,svbuf+83
            cp (hl)
            ret nz
            ld a,1
            ld (sv_ok),a
            ld a,(svbuf+7)
            ld (sv_game),a
            ret

; restore_game: progress from svbuf into the game
restore_game:
            ld a,(svbuf+8)
            ld (rs_room),a
            ld hl,(svbuf+9)
            ld (rs_x),hl
            ld hl,(svbuf+11)
            ld (rs_y),hl
            xor a
            ld (rs_state),a
            ld hl,svbuf+15
            ld de,flags
            ld bc,68
            ldir
            ret

