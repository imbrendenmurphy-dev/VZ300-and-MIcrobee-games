; item_get: A = item kind
item_get:
            push af
            ld hl,sfx_pickup
            ld a,3
            call sfx
            pop af
            ld c,a
            cp IT_STONE
            jr nz,.n1
            ld hl,stones
            inc (hl)
            ld a,MUS_FANFARE
            call play_song
            ld hl,m_stone
            jr .msg
.n1:        cp IT_LANTERN
            jr nz,.n2
            ld a,1
            ld (have_lantern),a
            ld hl,m_lantern
            jr .msg
.n2:        cp IT_GRAPNEL
            jr nz,.n3
            ld a,1
            ld (have_grapnel),a
            ld hl,m_grapnel
            jr .msg
.n3:        cp IT_PAGE
            jr nz,.tr
            ld a,(demo_mode)        ; (the demo doesn't stop to read)
            or a
            jr nz,.nj
            ld a,(item_b)           ; read it after this tick
            ld (journal_req),a
.nj:
            ld hl,m_page
            jr .msg
.tr:        ld hl,treasures
            inc (hl)
            ld a,c
            dec a
            add a,a
            ld e,a
            ld d,0
            ld hl,m_treas
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
.msg:       jp hud_msg
m_treas:    dw m_idol,m_gem,m_mask,m_coin,m_coin,m_coin,m_coin,m_coin,m_coin,m_coin
m_idol:     db "A GOLDEN IDOL!",0
m_gem:      db "A JADE GEM!",0
m_mask:     db "A RED MASK!",0
m_coin:     db "AN OLD COIN",0
m_stone:    db "A SUN STONE!",0
m_lantern:  db "A LANTERN!",0
m_grapnel:  db "GRAPNEL! JUMP AT RINGS",0
m_page:     db "A JOURNAL PAGE",0

; camp_reached: IX = camp.  A new respawn point.
camp_reached:
            ld a,(cur_room)
            ld (rs_room),a
            ld a,(ix+OB_X)
            add a,4
            ld (rs_x+1),a
            ld a,(ix+OB_Y)
            add a,6
            ld (rs_y+1),a
            xor a
            ld (rs_x),a
            ld (rs_y),a
            ld hl,sfx_pickup
            ld a,2
            call sfx
            ld a,(demo_mode)        ; (not while the demo plays)
            or a
            scf
            jr nz,.nosave
            ld a,1
            call save_game
.nosave:    ld hl,m_camp
            jr nc,.s
            ld hl,m_camp2
.s:         jp hud_msg
m_camp:     db "CAMP MADE. SAVED",0
m_camp2:    db "CAMP MADE",0

; show_sign: A = sign number (1..)
show_sign:
            dec a
            add a,a
            ld e,a
            ld d,0
            ld hl,sign_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            jp hud_msg
sign_tab:   dw sg_1,sg_2,sg_3,sg_4
sg_1:       db "HALLORAN'S OLD CAMP",0
sg_2:       db "THE FALLS HIDE A DOOR",0
sg_3:       db "THE SUN SLEEPS BELOW",0
sg_4:       db "3 STONES WAKE THE SUN",0

; ---------------------------------------------------------------------
; flags: 256 bits.  Flag 0 means "none".
flag_addr:
            ld c,a
            srl a
            srl a
            srl a
            ld l,a
            ld h,0
            ld de,flags
            add hl,de
            ld a,c
            and 7
            ld b,a
            ld c,1
            inc b
.s:         dec b
            ret z
            sla c
            jr .s
flag_test:  or a
            ret z
            call flag_addr
            ld a,(hl)
            and c
            ret z
            ld a,1
            ret
flag_set:   or a
            ret z
            call flag_addr
            ld a,(hl)
            or c
            ld (hl),a
            ret
flag_flip:  or a
            ret z
            call flag_addr
            ld a,(hl)
            xor c
            ld (hl),a
            ret
; visit_set: A = room -> its bit in visited
visit_set:
            ld c,a
            srl a
            srl a
            srl a
            ld l,a
            ld h,0
            ld de,visited
            add hl,de
            ld a,c
            and 7
            ld b,a
            ld a,1
            inc b
.s:         dec b
            jr z,.d
            add a,a
            jr .s
.d:         or (hl)
            ld (hl),a
            ret

; visit_test: A = room -> NZ if visited
visit_test:
            ld c,a
            srl a
            srl a
            srl a
            ld l,a
            ld h,0
            ld de,visited
            add hl,de
            ld a,c
            and 7
            ld b,a
            ld a,(hl)
            inc b
.s:         dec b
            jr z,.d
            rrca
            jr .s
.d:         and 1
            ret

journal_tab: dw jp1,jp2,jp3,jp4,jp5
jp1:        db "MARCH 1929. THE RIVER",0,"TAKES US TO THE GREEN",0,"GATE. THE GUIDES WILL",0,"GO NO FURTHER.",0,0
jp2:        db "BEHIND THE FALLS, A",0,"DOOR OF CUT STONE AND",0,"STEPS GOING DOWN INTO",0,"THE DARK. A LAMP!",0,0
jp3:        db "THE QUEN DUG DEEP.",0,"THE RIVER RUNS UNDER",0,"THEIR TEMPLE AND THEIR",0,"SUN STILL SLEEPS.",0,0
jp4:        db "THREE STONES OF JADE.",0,"SET THEM IN THE DIAL",0,"AND THE SUN WILL RISE.",0,"I CANNOT CLIMB ON. KIT",0,"WILL FIND THE WAY.",0,0

jp5:        db "THE QUEN MINED JADE",0,"HERE FOR THEIR SUN. I",0,"LEFT MY LAST LAMP OIL",0,"BY THE CARTS. THE AIR",0,"IS BAD. TURN BACK.",0,0

