; ============================================================================
;  SHARED: small things both overlays use (always-visible memory)
; ============================================================================
menu_frame:
        ld a,2
        ld (tick_len),a
        jp frame_end

blip:   push bc
        ld hl,sfx_blip
        call play_sfx_keep
        pop bc
        ret
sfx_select:
        ld hl,sfx_sel
        jp play_sfx

; play_sfx_keep: a short sound over the title tune, which then restarts
play_sfx_keep:
        jp play_sfx

; play_loop: HL = tune to repeat
play_loop:
        di
        ld (sfx_loopp),hl
        ld a,1
        ld (sfx_loop),a
        ei
        jp play_sfx

; ---------------------------------------------------------------------------
; setup_fighter: IX = record, A = fighter number, B = side (0 = player 1,
; blue, in SRAM bank 1; 1 = player 2, red, in the second high bank)
; ---------------------------------------------------------------------------
setup_fighter:
        ld (ix+F_CHAR),a
        ld hl,SLOT_A
        ld c,XF_ID
        dec b
        jr nz,.a
        ld hl,SLOT_B
        ld c,XF_RED
.a:     ld (ix+F_DEFL),l
        ld (ix+F_DEFH),h
        ld (ix+F_XF),c
        ld de,D_DIR
        add hl,de
        ld a,(hl)
        ld (ix+F_DIRL),a
        inc hl
        ld a,(hl)
        ld (ix+F_DIRH),a
        ret

; palettes
css0:   ld a,$28
        jr css_set
stage_css:
        ld a,(stage_cur)
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,stage_info
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        or $28
        ld hl,sh_pat
        ld (hl),e
css_set:
        di
        ld (latch),a
        ld (LATCH),a
        ei
        ret

; blue_screen: a plain dark screen in the shadow screen
blue_screen:
        ld a,$AA
        jp cls_sb

; name_of: A = fighter number -> HL = name
name_of:
        add a,a
        ld e,a
        ld d,0
        ld hl,fighter_names
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
; stage_text: A = stage, E = 0 name / 2 country -> HL
stage_text:
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,stage_names
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret

; do_flash: the finisher's flash (the palette flips for a few ticks)
do_flash:
        ld a,(flash_t)
        or a
        ret z
        dec a
        ld (flash_t),a
        ld a,(latch)
        xor $10
        jp css_set

; clean_floor: menus show the middle of the stage; fighters drawn at
; screen positions (camera 0)
clean_floor:
        ld a,32
        ld (src_cam),a
        call bg_build
        xor a
        ld (cam),a
        ld (scrolled),a
        ld (bg_stale),a
        ret
; scr_x: IX = fighter -> HL = its x on the screen in pixels (signed)
scr_x:
        ld l,(ix+F_XL)
        ld h,(ix+F_XH)
        srl h
        rr l
        srl h
        rr l
        ld a,(cam)
        ld e,a
        ld d,0
        or a
        sbc hl,de
        ret


; add_score: A = hundreds (BCD) onto player 1's score (not in the demo or
; against a friend).  Keeps DE.
add_score:
        ld b,a
        ld a,(tour_on)
        or a
        ret z
        ld hl,score+1
        ld a,(hl)
        add a,b
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        ret

; ---------------------------------------------------------------------------
; pictures and words that sit in normal high memory
; ---------------------------------------------------------------------------
TXTBUF  equ $C000           ; one fighter's words: 16 lines of 32 bytes
; h_text: text, with the string in normal high memory
h_text: call h0_on
        call text
        jp h0_off
; h_ldir: LDIR with normal high memory in
h_ldir: call h0_on
        ldir
        jp h0_off
; port_draw: HL = portrait (56 x 44), B = byte column (signed: it may hang
; off either side), C = row
port_draw:
        ld e,14
        ld a,b
        or a
        jp p,.rt
        neg
        cp 14
        ret nc
        ld e,a
        ld d,0
        add hl,de
        ld a,14
        sub e
        ld e,a
        ld b,0
        jr .go
.rt:    ld a,32
        sub b
        ret c
        ret z
        cp 14
        jr nc,.go
        ld e,a
.go:    push hl
        call sb_addr
        ex (sp),hl
        ld b,0
        ld c,e
        pop de
        ld a,44
        call h0_on
.r:     push af
        push hl
        push de
        push bc
        ldir
        pop bc
        pop hl
        ld de,32
        add hl,de
        ex de,hl
        pop hl
        push bc
        ld bc,14
        add hl,bc
        pop bc
        pop af
        dec a
        jr nz,.r
        jp h0_off
