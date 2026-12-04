; =====================================================================
;  trade.asm - credits, the galaxy, the docked menu, market, chart
; =====================================================================
NGOODS          equ 10
HOLDMAX         equ 20

; ---------------------------------------------------------------------
; credits: 24-bit, tenths of a credit
; ---------------------------------------------------------------------
; credits += DE
cr_add:
        ld hl,(credits)
        add hl,de
        ld (credits),hl
        ld a,(credits+2)
        adc a,0
        ld (credits+2),a
        ld a,1
        ld (cr_dirty),a
        ret

; credits -= DE ; C (and no change) if there is not enough
cr_sub:
        ld hl,(credits)
        or a
        sbc hl,de
        ld a,(credits+2)
        sbc a,0
        ret c
        ld (credits),hl
        ld (credits+2),a
        ld a,1
        ld (cr_dirty),a
        or a
        ret

; credits -> numbuf: 7 display-code digits
cr_digits:
        ld hl,credits
        ld de,cv
        ld bc,3
        ldir
        ld hl,POW10
        ld de,numbuf
        ld b,7
.d:     push bc
        ld c,20h
.s:     push hl
        ld a,(cv)
        sub (hl)
        ld (cvt),a
        inc hl
        ld a,(cv+1)
        sbc a,(hl)
        ld (cvt+1),a
        inc hl
        ld a,(cv+2)
        sbc a,(hl)
        pop hl
        jr c,.done
        ld (cv+2),a
        ld a,(cvt)
        ld (cv),a
        ld a,(cvt+1)
        ld (cv+1),a
        inc c
        jr .s
.done:  ld a,c
        ld (de),a
        inc de
        inc hl
        inc hl
        inc hl
        pop bc
        djnz .d
        ret

POW10:  db 40h,42h,0Fh          ; 1000000
        db 0A0h,86h,01h         ; 100000
        db 10h,27h,0            ; 10000
        db 0E8h,03h,0           ; 1000
        db 64h,0,0              ; 100
        db 0Ah,0,0              ; 10
        db 1,0,0                ; 1

; credits at DE (MENU_CELLS), attr C: "nnnnnn.n" (leading zeros blank)
print_cr:
        push bc
        push de
        call cr_digits
        pop de
        pop bc
        ld hl,numbuf
        ld b,5                          ; first five digits may be blank
.z:     ld a,(hl)
        cp 20h
        jr nz,.nz
        xor a
        call putc
        inc de
        inc hl
        djnz .z
        jr .rest
.nz:    ld a,(hl)
        call putc
        inc de
        inc hl
        djnz .nz
.rest:  ld a,(hl)
        inc hl
        call putc
        inc de
        ld a,2Eh
        call putc
        inc de
        ld a,(hl)
        call putc
        inc de
        ret

; HL = tenths (0..9999) at DE, attr C: "nnn.n" (leading zeros blank)
print_tenths:
        push bc
        push de
        ld de,numbuf
        call dec5
        pop de
        pop bc
        ld hl,numbuf+1
        ld b,2
.z:     ld a,(hl)
        cp 20h
        jr nz,.nz
        xor a
        call putc
        inc de
        inc hl
        djnz .z
        jr .rest
.nz:    ld a,(hl)
        call putc
        inc de
        inc hl
        djnz .nz
.rest:  ld a,(hl)
        inc hl
        call putc
        inc de
        ld a,2Eh
        call putc
        inc de
        ld a,(hl)
        call putc
        inc de
        ret

; ---------------------------------------------------------------------
; galaxy helpers
; ---------------------------------------------------------------------
; HL -> name of system A
sys_name:
        push de
        ld l,a
        ld h,0
        add hl,hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de                       ; x10
        ld de,SYS_NAME
        add hl,de
        call fetch_name
        pop de
        ret

; HL = distance in tenths of a light year between systems A and B
sys_dist:
        ld c,a
        ld h,high SYS_GX
        ld l,c
        ld a,(hl)
        ld l,b
        sub (hl)
        jr nc,$+4
        neg
        ld d,a                          ; dx
        ld h,high SYS_GY
        ld l,c
        ld a,(hl)
        ld l,b
        sub (hl)
        jr nc,$+4
        neg                             ; A = dy
        cp d
        jr nc,.m
        ld e,a
        ld a,d
        ld d,e                          ; A = max, D = min
.m:     srl d
        ld l,a
        ld h,0
        ld e,d
        ld d,0
        add hl,de
        add hl,hl
        add hl,hl                       ; 1 unit = 0.4 ly
        ret

; distance from the current system to the target (HL, tenths)
target_dist:
        ld a,(target_sys)
        ld b,a
        ld a,(cur_sys)
        jp sys_dist

; ---------------------------------------------------------------------
; gen_market: prices and stock for the current system
; ---------------------------------------------------------------------
gen_market:
        ld a,(cur_sys)
        ld l,a
        ld h,high SYS_ECON
        ld a,(hl)
        sub 3
        ld (mk_e3),a                    ; -3..4
        xor a
        ld (mk_i),a
.g:     ld a,(mk_i)                     ; price = base + slope*e3 + noise
        add a,a
        ld l,a
        ld h,0
        ld de,GOOD_BASE
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (mk_base),de
        ld hl,GOOD_SLOPE
        call mk_get
        ld b,a
        ld a,(mk_e3)
        ld c,a
        call mul8s
        ld de,(mk_base)
        add hl,de
        ld (mk_p),hl
        ld hl,(mk_base)                 ; noise: (0..15 - 8) * base/64
        add hl,hl
        add hl,hl
        ld c,h
        call rand
        and 15
        sub 8
        ld b,a
        call mul8s
        ld de,(mk_p)
        add hl,de
        bit 7,h
        jr nz,.lo
        ld a,h
        or a
        jr nz,.okp
        ld a,l
        cp 10
        jr nc,.okp
.lo:    ld hl,10
.okp:   ex de,hl
        ld a,(mk_i)
        add a,a
        ld l,a
        ld h,0
        ld bc,price
        add hl,bc
        ld (hl),e
        inc hl
        ld (hl),d
        ld hl,GOOD_QS                   ; stock = qbase + qslope*e3 + 0..7
        call mk_get
        ld b,a
        ld a,(mk_e3)
        ld c,a
        call mul8s
        ld a,l
        ld (mk_q),a
        ld hl,GOOD_QB
        call mk_get
        ld hl,mk_q
        add a,(hl)
        ld (hl),a
        call rand
        and 7
        ld hl,mk_q
        add a,(hl)
        bit 7,a
        jr z,$+3
        xor a
        cp 61
        jr c,$+4
        ld a,60
        ld hl,stock
        push af
        call mk_ptr
        pop af
        ld (hl),a
        ld hl,mk_i
        inc (hl)
        ld a,(hl)
        cp NGOODS
        jp c,.g
        jp gen_fuel

; HL = HL + mk_i ; mk_get: A = (HL + mk_i)
mk_ptr:
        ld a,(mk_i)
        add a,l
        ld l,a
        ret nc
        inc h
        ret
mk_get:
        call mk_ptr
        ld a,(hl)
        ret

; units of cargo carried -> A (with a contract's freight)
hold_used:
        ld hl,contract
        ld a,(hl)
        cp 2
        ld a,0
        jr nz,.own
        inc hl
        inc hl
        ld a,(hl)
.own:   ld hl,cargo
        ld b,NGOODS
.l:     add a,(hl)
        inc hl
        djnz .l
        ret

; ---------------------------------------------------------------------
; goods (original list): name, base price (tenths), price change per
; economy step (farm 0 .. heavy industry 7), stock base and change,
; contraband flag
; ---------------------------------------------------------------------
GOOD_NAMES:
        db "GRAIN      ",0
        db "ORE        ",0
        db "TEXTILES   ",0
        db "SPIRITS    ",0
        db "MEDICINE   ",0
        db "MACHINERY  ",0
        db "ELECTRONICS",0
        db "ARTWORK    ",0
        db "STIMS      ",0
        db "ARMS       ",0
        db "FUEL LY    ",0
GOOD_BASE:
        dw 60,90,110,200,320,450,700,900,280,600
GOOD_SLOPE:
        db 7,6,5,9,-11,-17,-26,12,10,-13
GOOD_QB:
        db 24,20,18,12,8,8,6,3,4,4
GOOD_QS:
        db -4,-3,-3,-2,2,2,2,0,0,1
GOOD_ILL:
        db 0,0,0,0,0,0,0,0,1,1,0

; ---------------------------------------------------------------------
; docked: the station menu
; ---------------------------------------------------------------------
docked_screen:
        call gen_market
        ld hl,SFX_DOCK
        ld a,9
        call sfx
        call job_dock
        call gen_offers
.menu:  call waltz_on                    ; the waltz (on, if it plays already)
        call wait_release
        ld hl,txt_dockedat
        ld a,(cur_sys)
        call ui_title2
        ld de,0
        ld a,SG_CYAN
        call ui_frame
        ld a,(cur_sys)                  ; the world below, from orbit
        ld l,a
        ld h,high SYS_LOOK
        ld a,(hl)
        and 7
        sub 2
        ld hl,WORLD_ART
        ld de,WORLD_W*WORLD_H
        jr z,.art
        ld b,a
.w:     add hl,de
        djnz .w
.art:   ld de,MENU_CELLS+1*40+20
        ld bc,WORLD_H*256+WORLD_W
        call raw_block
        ld c,6
        call ui_stripe
        ld de,MENU_CELLS+1*40
        ld a,(cur_sys)
        call print_econ
        ld de,MENU_CELLS+2*40
        ld a,(cur_sys)
        call print_gov
        ld bc,0*256+3
        ld hl,txt_tech
        call ui_label
        ld a,(cur_sys)
        ld l,a
        ld h,high SYS_TECH
        ld a,(hl)
        call print_dec3
        ld a,(hull)                     ; the ship and its pilot
        ld hl,HULL_NAMES
        call nth_str
        ld bc,0*256+4
        call ui_label
        inc de
        call rank_of
        ld hl,RANK_NAMES
        call nth_str
        ld c,WHITE<<4
        call print
        ld hl,txt_kills2
        ld bc,0*256+5
        call ui_label
        ld a,(kills)
        call print_dec3
        inc de
        inc de
        call legal_level                ; (anything but CLEAN stands out)
        ld c,a
        add a,a
        add a,a
        add a,a
        ld hl,LEGAL_NAMES
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,c
        ld c,GREEN<<4
        or a
        jr z,$+4
        ld c,UI_INV
        call print
        ld hl,txt_credits2
        ld bc,0*256+7
        call ui_label
        call print_cr
        ld hl,txt_seekers
        ld bc,19*256+7
        call ui_label
        ld a,(seekers)
        call print_dec3
        ld c,8
        call fuel_line
        ld hl,txt_hold
        ld bc,0*256+9
        call ui_label
        call hold_used
        ld b,a
        ld a,(holdmax)
        ld c,a
        ld a,SG_CYAN
        call ui_bar
        ld c,WHITE<<4
        call hold_nums
        ld hl,txt_jump
        ld bc,0*256+10
        call ui_label
        ld a,(target_sys)
        call sys_name
        ld c,WHITE<<4
        call print
        inc de
        push de
        call target_dist
        pop de
        ld c,WHITE<<4
        call print_tenths
        ld hl,txt_ly
        call print
        ld hl,menu_text                 ; the services
        call ui_items
.keys:  call wait_field                 ; the mixer plays while we wait
        call fkeys_new                  ; F1 help, F2 chart, F3 nearby, F4 data
        or a
        jr z,.nofk
        call fk_screen
        jp .menu
.nofk:  call digit_key                   ; Spectrum Elite: 1 launch, 2 buy,
        cp 1                            ; 3 sell, 4 equip
        jr z,.launch
        cp 4
        jr z,.equip
        cp 5
        jr z,.yard
        or a
        jr nz,.market
        call getkey
        cp 'M'
        jr z,.market
        cp 'K'                          ; K: market prices
        jr z,.market
        cp 'C'
        jr z,.jobs
        cp 'F'
        jr z,.refuel
        cp 'E'
        jr z,.equip
        cp 'S'
        jr z,.save
        cp 'L'
        jr z,.load
        call read_flight
        and K_FIRE+K_FAST               ; SPACE launches too
        jr z,.keys
.launch:
        call mus_stop
        jp wait_release
.market:
        call market_screen
        jp .menu
.jobs:  call jobs_screen
        jp .menu
.equip: call equip_screen
        jp .menu
.yard:  call shipyard_screen
        jp .menu
.save:  call menu_save
        jp .menu
.load:  call menu_load
        call gen_market
        call gen_offers
        jp .menu
.refuel:
        ld a,(fuel)                     ; fill up at the local price
        push af
        call fuel_fill
        pop bc
        ld a,(fuel)
        cp b
        jr z,.poor                      ; none bought
        ld hl,SFX_BUY
        ld a,3
        call sfx
        jp .menu
.poor:  ld hl,SFX_OUCH
        ld a,3
        call sfx
        jp .menu

menu_text:
        db 0,11,"1",0,"LAUNCH",0
        db 0,12,"2",0,"BUY",0
        db 0,13,"3",0,"SELL",0
        db 0,14,"4",0,"EQUIP",0
        db 0,15,"V",0,"HELP",0
        db 10,11,"C",0,"CONTRACTS",0
        db 10,12,"5",0,"SHIPYARD",0
        db 10,13,"F",0,"REFUEL",0
        db 10,14,"S",0,"SAVE PILOT",0
        db 10,15,"L",0,"LOAD PILOT",0
        db 23,11,"I",0,"GALAXY",0
        db 23,12,"O",0,"NEARBY",0
        db 23,13,"P",0,"SYSTEM",0
        db 0FFh

; row C: the tank, red when it would not take us far
fuel_line:
        ld b,0
        ld hl,txt_fuel
        call ui_label
        ld a,(max_fuel)
        ld c,a
        ld a,(fuel)
        ld b,a
        cp 20
        ld a,SG_RED
        jr c,$+4
        ld a,SG_YELLOW
        call ui_bar
        ld a,(fuel)
        ld l,a
        ld h,0
        ld c,WHITE<<4
        call print_tenths
        ld hl,txt_ly
        jp print

; at DE: " used / capacity" of the hold, attr C
hold_nums:
        call hold_used
        call print_dec3
        ld hl,txt_of20
        call print
        ld a,(holdmax)
        jp print_dec3

; at DE, in white: system A's economy, government
print_econ:
        ld l,a
        ld h,high SYS_ECON
        ld a,(hl)
        ld hl,ECON_NAMES
        jr print_nth
print_gov:
        ld l,a
        ld h,high SYS_GOV
        ld a,(hl)
        ld hl,GOV_NAMES
print_nth:
        call nth_str
        ld c,WHITE<<4
        jp print

; A = 1..4 for the number key held (0: none)
digit_key:
        ld a,5
        call key_row
        cpl
        and 0F8h                        ; 1..5
        ret z
        ld b,0
.l:     inc b
        rla
        jr nc,.l
        ld a,b
        ret

txt_dockedat:   db "DOCKED AT ",0
txt_tech:       db "TECH LEVEL",0
txt_credits2:   db "CREDITS",0
txt_fuel:       db "FUEL  ",0
txt_ly:         db " LY",0
txt_hold:       db "HOLD  ",0
txt_of20:       db " /",0
txt_kills2:     db "KILLS",0
txt_jump:       db "JUMP  ",0
txt_seekers:    db "SEEKERS",0

; ---------------------------------------------------------------------
; market
; ---------------------------------------------------------------------
market_screen:
        ld hl,txt_market
        ld a,(cur_sys)
        call ui_title2
        ld de,txt_mhelp
        ld a,SG_YELLOW
        call ui_frame
        ld hl,txt_mhead
        ld bc,0*256+1
        call ui_label
        ld c,13
        call ui_stripe
        ld de,MENU_CELLS+15*40+24       ; what the red mark means
        ld a,$8f+SG_RED
        ld c,RAW
        call putc
        xor a
        ld (mkt_sel),a
        call fuel_sync
        ld b,0
.all:   push bc
        call mkt_row
        pop bc
        inc b
        ld a,b
        cp NGOODS+1                     ; the goods and fuel
        jr c,.all
        call mkt_footer
        call wait_release
        call fe_reset
.loop:  call wait_field
        call fe_keys
        ld c,a
        bit 4,c
        jp nz,wait_release
        ld a,(mkt_sel)
        ld b,a
        bit 2,c                         ; up
        jr z,.nu
        or a
        jr z,.nu
        dec a
        jr .mv
.nu:    bit 3,c
        jr z,.nd
        cp NGOODS
        jr nc,.nd
        inc a
.mv:    ld (mkt_sel),a
        push af
        call mkt_row                    ; old row (B)
        pop af
        ld b,a
        call mkt_row
        jr .loop
.nd:    bit 1,c
        jr nz,.buy
        bit 0,c
        jr nz,.sell
        jr .loop
.buy:   ld a,(mkt_sel)
        cp NGOODS
        jr nz,.good
        call fuel_buy1                  ; fuel: a light year
        jr c,.no
        call fuel_sync
        jr .done
.good:  call stock_ptr
        ld a,(hl)
        or a
        jr z,.no
        call hold_used
        ld hl,holdmax
        cp (hl)
        jr nc,.no
        call price_de
        call cr_sub
        jr c,.no
        call stock_ptr
        dec (hl)
        call cargo_ptr
        inc (hl)
        jr .done
.sell:  ld a,(mkt_sel)
        cp NGOODS
        jr z,.no                        ; no selling fuel
        call cargo_ptr
        ld a,(hl)
        or a
        jr z,.no
        dec (hl)
        call stock_ptr
        inc (hl)
        call price_de
        call cr_add
.done:  ld hl,SFX_BUY
        ld a,3
        call sfx
        ld a,(mkt_sel)
        ld b,a
        call mkt_row
        call mkt_footer
        jp .loop
.no:    ld hl,SFX_OUCH
        ld a,3
        call sfx
        jp .loop

stock_ptr:
        ld hl,stock
        jr sel_ptr
cargo_ptr:
        ld hl,cargo
sel_ptr:
        ld a,(mkt_sel)
        add a,l
        ld l,a
        ret nc
        inc h
        ret

; DE = price of the selected good
price_de:
        ld a,(mkt_sel)
        add a,a
        ld l,a
        ld h,0
        ld de,price
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ret

; draw market row B
mkt_row:
        ld a,b
        add a,2
        ld (mk_row),a
        ld a,(mkt_sel)
        cp b
        ld a,WHITE<<4
        jr nz,$+4
        ld a,(WHITE<<4)+BLUE
        ld (mk_attr),a
        push bc
        ld a,(mk_row)
        ld b,a
        ld c,1
        ld a,(mk_attr)
        call clear_rows
        pop bc
        push bc
        ld a,b                          ; name
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,de                       ; x12
        ld de,GOOD_NAMES
        add hl,de
        push hl
        ld a,(mk_row)
        ld c,a
        ld b,0
        call vaddr
        pop hl
        ld a,(mk_attr)
        ld c,a
        call print
        pop bc
        push bc
        ld hl,GOOD_ILL
        ld e,b
        ld d,0
        add hl,de
        ld a,(hl)
        or a
        jr z,.leg
        ld a,(mk_row)
        ld c,a
        ld b,12
        call vaddr
        ld c,RAW
        ld a,$8f+SG_RED
        call putc
.leg:   pop bc
        push bc
        ld a,b                          ; price
        add a,a
        ld l,a
        ld h,0
        ld de,price
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl
        ld a,(mk_row)
        ld c,a
        ld b,14
        call vaddr
        pop hl
        ld a,(mk_attr)
        ld c,a
        call print_tenths
        pop bc
        push bc
        ld hl,stock                     ; stock
        ld e,b
        ld d,0
        add hl,de
        ld a,(hl)
        push af
        ld a,(mk_row)
        ld c,a
        ld b,22
        call vaddr
        pop af
        ld hl,mk_attr
        ld c,(hl)
        call print_dec3
        pop bc
        push bc
        ld hl,cargo                     ; held
        ld e,b
        ld d,0
        add hl,de
        ld a,(hl)
        push af
        ld a,(mk_row)
        ld c,a
        ld b,28
        call vaddr
        pop af
        ld hl,mk_attr
        ld c,(hl)
        call print_dec3
        pop bc
        ret

mkt_footer:
        ld b,14
        ld c,1
        ld a,WHITE<<4
        call clear_rows
        ld hl,txt_credits2
        ld bc,0*256+14
        call ui_label
        call print_cr
        ld hl,txt_hold
        ld bc,18*256+14
        call ui_label
        jp hold_nums

txt_market:     db "MARKET - ",0
txt_mhead:      db "GOODS         PRICE  STOCK  HOLD",0
txt_mhelp:      db "M BUY N SELL SPACE DONE   BANNED",0

; ---------------------------------------------------------------------
; galaxy chart: pick a jump target
; ---------------------------------------------------------------------
chart_screen:
        ld hl,txt_chart
        ld de,txt_chelp
        ld a,SG_CYAN
        call ui_mapframe
        ld a,(target_sys)
        ld l,a
        ld h,high SYS_CX
        ld a,(hl)
        ld (ch_x),a
        ld h,high SYS_CY
        ld a,(hl)
        ld (ch_y),a
        call chart_info
        call wait_release
        call fe_reset
.draw:
        ld hl,SYS_CX                    ; every star, in its own colour
.st:    ld b,(hl)
        inc h
        ld c,(hl)
        dec h
        push hl
        ld h,high SYS_LOOK
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 7
        call set_col
        pop hl
        push hl
        call plot
        pop hl
        inc l
        jr nz,.st
        ld a,(cur_sys)                  ; fuel range around us
        ld l,a
        ld h,high SYS_CX
        ld e,(hl)
        ld d,0
        ld (ccx),de
        ld h,high SYS_CY
        ld e,(hl)
        ld (ccy),de
        ld a,(fuel)                     ; r = fuel * 5 / 64
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ld b,6
.r6:    srl h
        rr l
        djnz .r6
        ld a,l
        cp 2
        jr nc,$+4
        ld a,2
        push af
        ld a,GREEN
        call set_col
        pop af
        call circle
        ld a,YELLOW
        call set_col
        ld a,(ch_x)                     ; cursor
        ld b,a
        ld a,(ch_y)
        ld c,a
        call .cross
        call present
        ld a,6
        ld (display_kind),a
        ld a,1
        ld (split_dirty),a
.loop:  call wait_field
        call fk_switch                  ; O / P / F1: another screen
        jp c,wait_release
        call fe_keys
        ld c,a
        bit 4,c
        jp nz,wait_release
        ld a,c
        and K_DIRS
        jr z,.loop
        ld hl,ch_x
        bit 0,c
        jr z,$+7
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        bit 1,c
        jr z,$+8
        ld a,(hl)
        cp VW-1
        jr nc,$+3
        inc (hl)
        ld hl,ch_y
        bit 2,c
        jr z,$+7
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        bit 3,c
        jr z,$+8
        ld a,(hl)
        cp VH-1
        jr nc,$+3
        inc (hl)
        call nearest
        ld hl,target_sys
        cp (hl)
        jp z,.draw
        ld (hl),a
        call chart_info
        jp .draw
; cursor cross at B, C (clipped)
.cross: ld l,b
        ld h,0
        ld e,c
        ld d,0
        push hl
        push de
        dec hl
        dec hl
        call plot_clip
        pop de
        pop hl
        push hl
        push de
        inc hl
        inc hl
        call plot_clip
        pop de
        pop hl
        push hl
        push de
        dec de
        dec de
        call plot_clip
        pop de
        pop hl
        inc de
        inc de
        jp plot_clip

; A = the system nearest the chart cursor
nearest:
        ld a,0FFh
        ld (nr_best),a
        ld b,0
.l:     ld h,high SYS_CX
        ld l,b
        ld a,(ch_x)
        sub (hl)
        jr nc,$+4
        neg
        ld d,a
        ld h,high SYS_CY
        ld a,(ch_y)
        sub (hl)
        jr nc,$+4
        neg
        cp d                            ; A = max + min/2
        jr nc,.m
        ld e,a
        ld a,d
        ld d,e
.m:     srl d
        add a,d
        jr c,.n
        ld hl,nr_best
        cp (hl)
        jr nc,.n
        ld (hl),a
        ld a,b
        ld (nr_sys),a
.n:     inc b
        jr nz,.l
        ld a,(nr_sys)
        ret

; the system picked on a chart: five rows under it
chart_info:
        ld b,MAP_ROW+1
        ld c,5
        ld a,WHITE<<4
        call clear_rows
        ld a,(target_sys)
        call sys_name
        ld bc,0*256+MAP_ROW+1
        ld a,WHITE<<4
        call print_at
        ld bc,10*256+MAP_ROW+1
        call vaddr
        push de
        call target_dist
        pop de
        ld c,WHITE<<4
        call print_tenths
        ld hl,txt_ly
        call print
        ld a,(target_sys)
        ld b,a
        ld a,(cur_sys)
        cp b
        ld hl,txt_here
        ld c,WHITE<<4
        jr z,.p
        call target_dist
        ld a,(fuel)
        ld c,a
        ld b,0
        or a
        sbc hl,bc
        ld hl,txt_inrange
        ld c,UI_INV
        jr c,.p
        jr z,.p
        ld hl,txt_outrange
        ld c,WHITE<<4
.p:     push bc
        ld bc,20*256+MAP_ROW+1
        call vaddr
        pop bc
        call print
        ld a,(target_sys)
        call sys_lines
        ld c,MAP_ROW+5
        jp fuel_line

; rows MAP_ROW+2, +3: system A's economy and tech, government and world
sys_lines:
        ld (nr_sys),a
        ld de,MENU_CELLS+(MAP_ROW+2)*40
        call print_econ
        ld hl,txt_tech
        ld bc,18*256+MAP_ROW+2
        call ui_label
        ld a,(nr_sys)
        ld l,a
        ld h,high SYS_TECH
        ld a,(hl)
        call print_dec3
        ld de,MENU_CELLS+(MAP_ROW+3)*40
        ld a,(nr_sys)
        call print_gov
        ld a,(nr_sys)
        ld l,a
        ld h,high SYS_LOOK
        ld a,(hl)
        and 7
        ld de,MENU_CELLS+(MAP_ROW+3)*40+18
        ld hl,WORLD_NAMES
        jp print_nth

txt_chart:      db "GALAXY CHART",0
txt_here:       db "YOU ARE HERE",0
txt_inrange:    db "IN RANGE",0
txt_outrange:   db "OUT OF RANGE",0
txt_chelp:      db "S/X N/M MOVE   SPACE DONE",0

; ---------------------------------------------------------------------
; hyperspace jump effect
; ---------------------------------------------------------------------
hyper_jump:
        call target_dist
        ld a,(fuel)
        sub l
        jr nc,$+3
        xor a
        ld (fuel),a
        ld a,(target_sys)
        ld (cur_sys),a
        call job_jump
        ld hl,legal                     ; the law forgets, slowly
        srl (hl)
        call rand                       ; one jump in six: an ambush
        cp 43
        ld a,0
        adc a,a
        ld (ambush),a
        call snd_fl
        xor a
        jp hyper_fx
