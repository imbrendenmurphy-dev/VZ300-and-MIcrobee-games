; =====================================================================
;  status.asm - the world status (SPACE during play)
;
;  Page 1, on the bitmap: the Sun Mosaic so far, the totals, the time and
;  a hint for this cavern.  SPACE turns to page 2, the cavern table on
;  the 32 x 16 text screen: every cavern visited and what is left in it.
;  Any other key goes back to the game.
; =====================================================================

status_screen:
        call sfx_stop
        call wait_release
        ld a,F_BLUE
        call cls
        ld hl,txt_status_h
        call heading
        ; the mosaic, top left
        ld a,(pieces_left)
        ld b,a
        ld a,TOTAL_PIECES
        sub b
        ld de,SCREEN+10*32+1
        call mosaic_draw
        ; totals, on the right
        ld hl,txt_gems
        ld b,15
        ld c,10
        ld a,GREEN
        call print_at
        ld a,YELLOW
        call ink
        push de
        ld hl,TOTAL_GEMS
        ld de,(gems_left)
        or a
        sbc hl,de                   ; gems found
        pop de
        call print_dec3w
        ld a,'/'
        call putc
        inc de
        ld hl,TOTAL_GEMS
        call print_dec3w
        ld hl,txt_pieces
        ld b,15
        ld c,16
        ld a,GREEN
        call print_at
        ld a,YELLOW
        call ink
        ld a,(pieces_left)
        ld b,a
        ld a,TOTAL_PIECES
        sub b
        call print_dec2
        ld a,'/'
        call putc
        inc de
        ld a,TOTAL_PIECES
        call print_dec2
        ld hl,txt_mons
        ld b,15
        ld c,22
        ld a,GREEN
        call print_at
        ld a,YELLOW
        call ink
        ld a,(mons_left)
        call print_dec2
        ld hl,txt_crowns
        ld b,15
        ld c,28
        ld a,GREEN
        call print_at
        ld a,YELLOW
        call ink
        ld a,(crowns_left)
        ld b,a
        ld a,TOTAL_CROWNS
        sub b
        call print_dec2
        ; time and deaths under the mosaic
        ld hl,txt_time
        ld b,1
        ld c,36
        ld a,GREEN
        call print_at
        ld a,YELLOW
        call ink
        call print_time
        ld hl,txt_deaths
        ld b,17
        ld c,36
        ld a,GREEN
        call print_at
        ld a,YELLOW
        call ink
        ld hl,(deaths)
        call print_dec3w
        ; the hint for this region (or the news that all is done)
        ld a,(done_flag)
        or a
        jr z,.hint
        ld hl,txt_alldone
        ld c,44
        ld a,YELLOW
        call print_centre
        jr .keys
.hint:  ld a,(region)
        call region_hdr
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld c,44
        ld a,YELLOW
        call print_wrapped
.keys:  ld hl,txt_status_keys
        ld c,58
        ld a,RED
        call print_centre
        ; SPACE: the cavern table, anything else: play on
.w:     call wait_field
        call anykey
        jr nz,.k
        call joy_read
        and K_FIRE
        jr z,.w
.k:     call read_keys
        ld a,(key_extra)
        and 1
        jp z,wait_release
        call wait_release
        call cavern_table
.w2:    call wait_field
        call anykey
        jr nz,.k2
        call joy_read
        and K_FIRE
        jr z,.w2
.k2:    jp wait_release

; print_wrapped: HL = text on two centred lines from pixel row C (split
; at the last space that leaves the first line 32 characters or less)
print_wrapped:
        call ink
        push hl
        ld b,0                      ; length
        ld d,0                      ; the last space within 32
.n:     ld a,(hl)
        or a
        jr z,.e
        cp ' '
        jr nz,.ns
        ld a,b
        cp 33
        jr nc,.ns
        ld d,b
.ns:    inc hl
        inc b
        jr .n
.e:     pop hl
        ld a,b
        cp 33
        jp c,print_centre_keep      ; fits on one line
        ; first line: D characters, copied to PBUF
        push bc
        ld c,d
        ld b,0
        ld de,PBUF
        ldir
        xor a
        ld (de),a
        inc hl                      ; skip the space
        pop bc
        push hl
        push bc
        ld hl,PBUF
        call print_centre_keep
        pop bc
        pop hl
        ld a,c
        add a,6
        ld c,a
        jp print_centre_keep

; the cavern table on the text screen
cavern_table:
        call text_cls
        ld hl,txt_table_h
        ld de,SCREEN
        ld c,40h
        call tprint
        xor a
.r:     push af
        call table_line
        pop af
        inc a
        cp NREG
        jr c,.r
        ld hl,txt_table_k
        ld de,SCREEN+15*32
        ld c,40h
        jp tprint

; the line for region A on text row A + 1: its letter and name, inverse
; if it is the current region.  DE = column 21, C = 40h if inverse.
table_name:
        ld (st_sel),a
        inc a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,SCREEN
        add hl,de
        ex de,hl                    ; DE = the row
        ld c,0
        ld a,(region)
        ld hl,st_sel
        cp (hl)
        jr nz,$+4
        ld c,40h                    ; the current region stands out
        ld b,32                     ; (a whole inverse bar)
        push de
.inv:   ld a,' '
        call tputc
        djnz .inv
        pop de
        ld a,' '
        call tputc
        ld a,(st_sel)
        add a,'A'
        cp 'N'                      ; (the last cavern is P)
        jr c,$+4
        ld a,'P'
        call tputc
        ld a,' '
        call tputc
        ; visited?
        push bc
        push de
        ld a,(st_sel)
        call visited_bit
        pop de
        pop bc
        ld hl,txt_unknown
        jr z,.nm
        ld a,(st_sel)
        call region_hdr
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
.nm:    push de
        call tprint
        pop de
        ld hl,18
        add hl,de
        ex de,hl
        ret
table_line:
        call table_name
        ; gems, pieces, monsters left (RCOUNT)
        ld a,(st_sel)
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld a,c
        ld bc,RCOUNT
        add hl,bc
        ld c,a
        ld a,(hl)                   ; gems: three digits
        push hl
        ld b,'0'
.h:     cp 100
        jr c,.h1
        sub 100
        inc b
        jr .h
.h1:    push af
        ld a,b
        call tputc
        pop af
        call tdec2
        pop hl
        inc de
        inc de
        inc hl
        ld a,(hl)
        push hl
        call tdec2
        pop hl
        inc de
        inc de
        inc hl
        inc hl
        ld a,(hl)
        jp tdec2

; Z if region A has not been visited
visited_bit:
        ld c,a
        srl a
        srl a
        srl a
        ld e,a
        ld d,0
        ld hl,visited
        add hl,de
        ld a,c
        and 7
        ld b,a
        inc b
        ld a,80h
.b:     rlca
        djnz .b
        and (hl)
        ret
