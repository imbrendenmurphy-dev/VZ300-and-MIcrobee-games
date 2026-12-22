; ---------------------------------------------------------------------------
; The overlay: information screens, loaded at DATA_WIN only while they run.
; ---------------------------------------------------------------------------
        jp title_page_open
        jp deck_page_open
        jp title_page_open      ; (the splice terminal moved to overlay 3)
        jp won_open
        jp over_open
; The wrist-deck: the station in cutaway.  The picture (tools/station_art.py) shows every
; room as an unexplored box; rooms you've been in get a miniature of their real layout on
; their wing's colour, a gem while a known shard waits there, a tick when all is searched.
M_SHARD equ NROOMS*4            ; cells after the miniatures
M_TICK  equ M_SHARD+1
M_SLOT  equ M_SHARD+2
deck_page_open:
        call page_begin
        ld b,ROWS
        call station_art
        ld hl,minis_far         ; the miniatures, over the picture's copy
        ld de,NATIVE
        call far_load
        ld b,0                  ; rooms
.rm:    push bc
        ld a,b
        ld (tmp_k),a
        call visited_bit
        jr z,.nr
        call room_ink
        push af                 ; its four cells
        call room_cell
        ld a,(tmp_k)
        add a,a
        add a,a
        call map_cell
        inc c
        inc a
        call map_cell
        inc b
        dec c
        inc a
        call map_cell
        inc c
        inc a
        call map_cell
        pop af
        jr nc,.nr
        inc b                   ; all searched
        ld a,M_TICK
        ld e,$0A
        call map_cell
.nr:    pop bc
        inc b
        ld a,b
        cp NROOMS
        jr nz,.rm
        ld a,(gmode)            ; in a lift shaft: light the shaft at this floor
        or a
        jr z,.sh
        ld a,(cur_shaft)
        ld c,a
        add a,a
        add a,c
        add a,4
        ld c,a
        ld a,(cur_level)
        ld b,a
        add a,a
        add a,b
        add a,5
        ld b,a
        ld a,M_SLOT
        ld e,$B0
        call map_cell
        inc b
        call map_cell
.sh:    ld b,0                  ; shards: the slots under each wing, gems on the map
.s:     push bc
        ld a,b
        ld c,-1
.w:     inc c
        sub 3
        jr nc,.w
        add a,3                 ; C = wing, A = 0..2: column 4 + 6w + 2k (centred)
        ld e,a
        ld a,c
        add a,a
        add a,c
        add a,e
        add a,a
        add a,4
        ld c,a
        ld a,b
        call shard_have
        push bc
        ld b,19
        ld a,M_SLOT
        ld e,$08
        jr z,$+6
        ld a,M_SHARD
        ld e,$0A
        call map_cell
        pop bc
        jr nz,.sn               ; held: nothing left to mark
        ld a,b                  ; marked by intel?
        push bc
        ld hl,located
        call flag_bit
        and (hl)
        pop bc
        ld hl,shard_room
        ld d,0
        ld e,b
        add hl,de
        ld b,(hl)
        jr nz,.mk
        ld a,(skill)            ; or (Story, Agent) its signal heard in a room visited
        cp 2
        jr nc,.sn
        call visited_bit
        jr z,.sn
.mk:    call room_cell
        inc b
        inc b
        ld a,M_SHARD
        ld e,$0D
        call map_cell
.sn:    pop bc
        inc b
        ld a,b
        cp 18
        jr nz,.s
        call full_redraw        ; (NATIVE is the picture from here on)
        ld b,0                  ; each wing's key
.k:     push bc
        ld a,b
        add a,a
        add a,b
        ld (tmp_k),a            ; its first shard
        add a,a
        add a,4
        ld (tmp_x),a
        ld a,(keys_done)
        inc b
.kb:    rrca
        djnz .kb
        ld hl,str_online
        ld e,$A0
        jr c,.kp
        ld a,(tmp_k)            ; all three shards: time to splice
        ld b,3
.k3:    push af
        call shard_have
        jr z,.kn
        pop af
        inc a
        djnz .k3
        ld hl,str_splice
        ld e,$0B
        jr .kp
.kn:    pop af
        ld hl,str_offline
        ld e,$08
.kp:    ld a,(tmp_x)
        ld c,20
        call print_at
        pop bc
        inc b
        ld a,b
        cp NKEYS
        jr nz,.k
        ld a,33                 ; the clock
        ld c,0
        call print_clock
        ld c,21                 ; what she carries
        ld a,(n_sleep)
        ld d,7
        call .num
        ld a,(n_reset)
        ld d,15
        call .num
        ld a,(n_pulse)
        ld d,23
        call .num
        ld a,(intel)
        ld d,31
        call .num
        ld a,39
        ld (pr_col),a
        call logs_count
        ld c,21
        call put2
        call show_all
        ld hl,NATIVE+5*COLS*16+12 ; the other page's half of the blink: the room she's in,
        ld bc,13*COLS           ; and the shards
.b:     ld a,(hl)
        cp $B0
        ld d,$0B
        jr z,.bs
        cp $0D
        ld d,$05
        jr nz,.bn
.bs:    ld (hl),d
        ld a,l
        and $F0
        ld l,a
        call dirty_cell
        or 12
        ld l,a
.bn:    ld de,16
        add hl,de
        dec bc
        ld a,b
        or c
        jr nz,.b
        call present
        call wait_up
        ld a,1
        ld (mus_blink),a
        ld hl,mus_deck
        ld a,KEY_W
        ld b,KEY_S
        call mus_loop
        xor a
        ld (mus_blink),a
        ld a,KEY_S
        call scan_key
        push af
        call wait_up
        pop af
        ld a,OVL_SAVE
        jp nz,ovl_call
        jp resume_room
.num:   ld e,a
        ld a,d
        ld (pr_col),a
        ld a,$0B
        ld (pr_ink),a
        ld a,e
        cp 10
        jr c,$+4
        ld a,9
        jp put_digit

; The top B rows of the station picture into BACK (the rest of the page keeps its own).
station_art:
        push bc
        ld hl,map_far
        ld de,NATIVE
        call far_load
        pop bc
        ld hl,NATIVE
        ld de,BACK
.r:     push bc
        ld b,COLS
.c:     push bc
        ld a,(hl)               ; colour, then 12 bytes
        inc hl
        ld bc,12
        ldir
        ld (de),a
        ld a,e
        and $F0
        add a,16
        ld e,a
        jr nc,$+3
        inc d
        pop bc
        djnz .c
        pop bc
        djnz .r
        ret

; Cell A of the miniatures at (row B, col C) in colour E, into BACK.  Preserves all.
map_cell:
        push af
        push bc
        push de
        push hl
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,de
        add hl,hl
        add hl,hl
        ld de,NATIVE
        add hl,de
        push hl
        ld a,c
        ld c,b
        call cell_addr
        ld a,h
        sub $40
        ld d,a
        ld e,l
        pop hl
        ld bc,12
        ldir
        pop hl
        pop bc                  ; (= DE: C = colour)
        push bc
        ld a,c
        ld (de),a
        pop de
        pop bc
        pop af
        ret

; Room B -> its cell: row B, column C.  Uses A, HL.
room_cell:
        push de
        ld a,b
        add a,a
        ld l,a
        ld h,0
        ld de,room_mapinfo
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        pop de
        ret

; A = data logs read.
logs_count:
        ld hl,logs_got
        ld bc,$0300
.y:     ld a,(hl)
.i:     or a
        jr z,.n
        add a,a
        jr nc,.i
        inc c
        jr .i
.n:     inc hl
        djnz .y
        ld a,c
        ret

; HH:MM:SS at (row C, column A).
print_clock:
        ld (pr_col),a
        ld a,$0B
        ld (pr_ink),a
        ld a,(clk_h)
        call put2
        ld a,':'
        call put_c1
        ld a,(clk_m)
        call put2
        ld a,':'
        call put_c1
        ld a,(clk_s)
        jp put2

; Room B (visited): E = its colour, carry if every fitting in it has been searched.
; Here = black on yellow.  Preserves B.
room_ink:
        push bc
        ld a,b
        ld hl,room_wing
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld e,(hl)
        ld d,0
        ld hl,wing_lit
        add hl,de
        ld e,(hl)
        ld a,(gmode)
        or a
        jr nz,.nh
        ld a,(cur_room)
        cp b
        jr nz,.nh
        ld e,$B0
.nh:    push de
        ld a,b                  ; count its searched fittings
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,srch_bits
        add hl,de
        ld c,0
        ld d,4
.by:    ld a,(hl)
        ld e,8
.bi:    rrca
        jr nc,$+3
        inc c
        dec e
        jr nz,.bi
        inc hl
        dec d
        jr nz,.by
        ld hl,room_nfits
        ld a,b
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)               ; (a room with nothing to search gets no tick)
        or a
        jr z,.no
        ld a,c
        cp (hl)
        ccf                     ; carry = searched >= fittings
.no:    pop de
        pop bc
        ret
wing_lit: db $4F,$2B,$6F,$3B,$5F,$1F

title_page_open:
        ld sp,STACKTOP
        call page_begin
        ld hl,title_page
        call page_run
.shown: call page_show
        ld a,3                  ; MERIDIAN's voice lives on disk D
        call pack_try
        ld a,0
        jr c,.nov
        inc a
.nov:   ld (speech_ok),a
        ld hl,str_blank14       ; tidy away the disk message
        ld a,MSG_COL
        ld c,23
        ld e,0
        call print_at
        ld a,(speech_ok)        ; say so if MERIDIAN's voice couldn't be read
        or a
        jr nz,.voice
        ld hl,str_novoice
        ld a,7
        ld c,23
        ld e,$0B
        call print_at
.voice:
        call present
        ld a,(title_n)          ; MERIDIAN welcomes you the first time round
        or a
        ld a,SPK_WELCOME
        call z,say
        ld hl,title_n
        inc (hl)
        ld hl,title_far         ; the tune into the scratch buffer (the last-frame
        ld de,DIRTY_PREV        ; dirty list, empty and unused while the title is up)
        call far_load
        ld hl,DIRTY_PREV
        ld (prev_end),hl
        ld a,KEY_L
        ld (mus_key2),a
        ld hl,DIRTY_PREV
        ld a,KEY_SPACE
        call mus_play           ; once through (~90 s); NZ if a key stopped it
        push af
        xor a
        ld (mus_key2),a
        out (SPK),a
        pop af
        jp z,demo_start         ; nobody pressed anything: the attract demo
        ld a,KEY_L
        call scan_key
        push af
        call wait_up
        pop af
        ld a,OVL_LOAD
        jp nz,ovl_call
        ld a,OVL_LEVEL          ; then choose a level
        jp ovl_call

title_page:
        db PG_LOGO
        db PG_TEXT,6,3,$0D,"AGENT WREN  -  HALCYON ARRAY  -  2091",0
        db PG_PANEL,8,2,14,39,$0E
        db PG_HEAD,8,4,$0E,"MISSION",0
        db PG_TEXT,9,4,$0F,"MERIDIAN, THE STATION AI, WILL CUT",0
        db PG_TEXT,10,4,$0F,"THE PLANET'S POWER IN EIGHT HOURS.",0
        db PG_TEXT,11,4,$0F,"SIX WINGS. EACH HIDES THREE CIPHER",0
        db PG_TEXT,12,4,$0F,"SHARDS: SPLICE THEM INTO ITS KEY,",0
        db PG_TEXT,13,4,$0F,"THEN USE ALL SIX ON THE CORE.",0
        db PG_PANEL,15,2,20,39,$0E
        db PG_HEAD,15,4,$0B,"CONTROLS",0
        db PG_KEY,16,4," O ",0
        db PG_KEY,16,8," P ",0
        db PG_TEXT,16,12,$0F,"RUN",0
        db PG_KEY,16,21," SPACE ",0
        db PG_TEXT,16,29,$0F,"VAULT",0
        db PG_KEY,17,4," Q ",0
        db PG_KEY,17,8," A ",0
        db PG_TEXT,17,12,$0F,"LIFTS",0
        db PG_KEY,17,21," Q ",0
        db PG_TEXT,17,25,$0F,"SEARCH, USE",0
        db PG_KEY,18,4," W ",0
        db PG_TEXT,18,8,$0F,"WRIST-DECK",0
        db PG_KEY,18,21," S ",0
        db PG_KEY,18,24," R ",0
        db PG_TEXT,18,28,$0F,"SLEEP/RESET",0
        db PG_KEY,19,4," E ",0
        db PG_TEXT,19,8,$0F,"STUN PULSE",0
        db PG_KEY,19,21," ESC ",0
        db PG_TEXT,19,27,$0F,"PAUSE",0
        db PG_KEY,22,3," L ",0
        db PG_TEXT,22,7,$08,"LOAD A SAVED GAME",0
        db PG_BUL,21,10
        db PG_TEXT,21,12,$0A,"PRESS SPACE TO BEGIN",0
        db PG_TEXT,22,27,$0D,"VIBED BY BPM",0
        db PG_END

won_open:
        ld sp,STACKTOP
        ld a,SPK_CANCEL
        ld (end_say),a
        ld hl,mus_win
        ld (end_tune),hl
        call page_begin
        ld hl,won_page
        jr end_common
over_open:
        ld sp,STACKTOP
        ld a,SPK_DARK
        ld (end_say),a
        ld hl,mus_lose
        ld (end_tune),hl
        call page_begin
        ld hl,lost_page
end_common:
        call page_run
        ld hl,report_page
        call page_run
        ld a,27                 ; time left
        ld c,11
        call print_clock
        ld a,33                 ; keys online
        ld (pr_col),a
        ld c,13
        ld a,(keys_done)
        ld b,0
.kc:    srl a
        jr nc,$+3
        inc b
        or a
        jr nz,.kc
        ld a,b
        call put_digit
        ld a,30
        ld (pr_col),a
        ld c,15
        call logs_count
        ld c,15
        call put2
        ld a,33
        ld (pr_col),a
        ld c,17
        ld a,(deaths)
        call put2
        ld hl,(end_tune)        ; won: her rank
        ld de,mus_win
        or a
        sbc hl,de
        call z,rank_show
        call page_show
        ld a,(end_say)
        call say
        ld hl,(end_tune)
        xor a
        call mus_play
        ld a,KEY_SPACE
        call wait_key
        jp title

won_page:
        db PG_PANEL,3,5,21,36,$0A
        db PG_HEAD,3,7,$0A,"MISSION REPORT",0
        db PG_TEXT,6,12,$A0," MERIDIAN  OFFLINE ",0
        db PG_TEXT,8,9,$0F,"THE GRID IS SAFE, AGENT.",0
        db PG_END
lost_page:
        db PG_PANEL,3,5,21,36,$09
        db PG_HEAD,3,7,$09,"MISSION REPORT",0
        db PG_TEXT,6,11,$90," THE GRID WENT DARK ",0
        db PG_TEXT,8,8,$0F,"THE BLACKOUT PROTOCOL RAN.",0
        db PG_END
report_page:
        db PG_SEP,9,7,34
        db PG_BUL,11,8
        db PG_TEXT,11,10,$0F,"TIME LEFT",0
        db PG_BUL,13,8
        db PG_TEXT,13,10,$0F,"KEYS ONLINE",0
        db PG_TEXT,13,34,$0F,"/6",0
        db PG_BUL,15,8
        db PG_TEXT,15,10,$0F,"DATA LOGS",0
        db PG_TEXT,15,32,$0F,"/18",0
        db PG_BUL,17,8
        db PG_TEXT,17,10,$0F,"DEATHS",0
        db PG_KEY,22,13," SPACE ",0
        db PG_TEXT,22,21,$0F,"TO GO AGAIN",0
        db PG_END

; Rank: 3 points an hour left, a point a log, 5 a level, less one a death.
rank_show:
        call logs_count
        ld b,a
        ld a,(clk_h)
        ld c,a
        add a,a
        add a,c
        add a,b
        ld b,a
        ld a,(skill)
        ld c,a
        add a,a
        add a,a
        add a,c
        add a,b
        ld hl,deaths
        sub (hl)
        jr nc,$+3
        xor a
        ld hl,rank0
        cp 12
        jr c,.r
        ld hl,rank1
        cp 22
        jr c,.r
        ld hl,rank2
        cp 34
        jr c,.r
        ld hl,rank3
.r:     push hl
        ld hl,str_rank
        ld a,10
        ld c,19
        ld e,$0F
        call print_at
        pop hl
        ld a,19
        ld c,19
        ld e,$0B
        jp print_at
str_rank:    db "RANK",0
rank0:       db "FIELD AGENT",0
rank1:       db "SENIOR AGENT",0
rank2:       db "MASTER AGENT",0
rank3:       db "GHOST OF HALCYON",0
str_online:  db "ONLINE",0
str_splice:  db "SPLICE",0
str_offline: db "------",0
str_blank14: db "              ",0
str_novoice: db "NO VOICE: DISK UNREADABLE",0
        include "music_ov1.inc"
        include "mapinfo.inc"
