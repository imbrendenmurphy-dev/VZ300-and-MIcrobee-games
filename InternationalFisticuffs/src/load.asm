; ============================================================================
;  LOADING and the banked memory
; ============================================================================
B_NFR    equ 6              ; fighter block header (see tools/fighters.py)
B_PTRS   equ 20
NPTRS    equ 8

h0_on:  push af                 ; stage bank in (normal high memory)
        ld a,MAP_H0
        out ($37),a
        pop af
        ret
h0_off: push af                 ; back to the game's high bank
        ld a,MAP_H1
        out ($37),a
        pop af
        ret

; init2: the rest of start-up, from always-visible memory
init2:
        ld a,MAP_H1
        out ($37),a
        call build_tables
        ld a,$FF
        ld (ov_cur),a
        ld a,$02                ; the score to beat: 20,000
        ld (hiscore),a
        ei
        jp to_front

; to_front: the menus (from the start)
to_front:
        ld sp,STACKTOP
        xor a
        call need_ov
        jp front_main

; run_match: called by the front end once the fighters and the stage are
; chosen and loaded.  Fights, then brings the front end back.  Carry = quit.
run_match:
        ld a,OV_FIGHT
        call need_ov
        call play_match
        push af
        xor a
        call need_ov
        pop af
        ret

; need_ov: make sure code overlay A is in
need_ov:
        ld hl,ov_cur
        cp (hl)
        ret z
        ld (hl),a
        or a
        ld hl,S_FRONT
        jr z,$+5
        ld hl,S_FIGHT
        ld de,H1CODE
        ld bc,H1LEN/2           ; B = sectors
        ld a,MAP_H1
; load_must: load_secs, with an error screen and another go if it fails
load_must:
        push af
        push bc
        push de
        push hl
        call load_secs
        pop hl
        pop de
        pop bc
        jr c,.err
        pop af
        ret
.err:   push hl
        push de
        push bc
        ld a,1
        ld (err_code),a
        call sd_error
        pop bc
        pop de
        pop hl
        pop af
        jr load_must

; load_match: bring in want_stage, want_a and want_b if they are not already
; loaded.  The screen (and any tune) carries on while the card is read.
load_match:
        ld a,(want_stage)
        ld hl,stage_cur
        cp (hl)
        jr z,.fa
        ld (hl),$FF
        ld hl,stage_dir
        call .dir
        ld de,STAGE0
        ld a,MAP_H0
        call load_must
        call h0_on
        ld hl,STAGE0+STAGEROWS*STAGEW
        ld de,PATCH
        ld bc,PATCHLEN
        ldir
        call build_stage2_i
        call h0_off
        ld a,(want_stage)
        ld (stage_cur),a
        xor a
        ld (anim_ph),a
        ld (anim_t),a
.fa:    ld a,(want_a)
        ld hl,slot_a
        cp (hl)
        jr z,.fb
        ld (hl),$FF
.a2:    ld a,(want_a)
        ld hl,fight_dir
        call .dir
        ld de,SLOT_A
        ld a,MAP_H0
        call load_must
        ld hl,SLOT_A
        call fix_block
        jr c,.bada
        ld a,(want_a)
        ld (slot_a),a
.fb:    ld a,(want_b)
        ld hl,slot_b
        cp (hl)
        ret z
        ld (hl),$FF
.b2:    ld a,(want_b)
        ld hl,fight_dir
        call .dir
        ld de,SLOT_B
        ld a,MAP_H1
        call load_must
        ld hl,SLOT_B
        call fix_block
        jr c,.badb
        ld a,(want_b)
        ld (slot_b),a
        ret
.bada:  call .bad
        jr .a2
.badb:  call .bad
        jr .b2
.bad:   ld a,2
        ld (err_code),a
        jp sd_error
.dir:   ; HL = table (dw sector, db sectors), A = entry -> HL sector, B sectors
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld b,(hl)
        ex de,hl
        ret

; load_screen: A = picture number -> the clean view (2K)
load_screen:
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,S_SCREENS
        add hl,de
        ld b,4
        ld de,BG
        ld a,MAP_H0
        jp load_must

; film_play: the title film (made by tools/film.py): its player into normal
; high memory at $C800, over the arena, then one long read.  A: 0 seen to the
; end, 1 a key, 2 no film (in pieces on the card, or a card too slow for it)
FILMCODE equ $C800
film_play:
        ld a,(pieces)
        or a
        ld a,2
        ret nz
        call stop_sfx
        ld b,JOYREST+4          ; is there a joystick to skip it with?
.joy:   ld a,(joy_c1)
        cp JOYREST
        jr nc,.joyd
        halt
        djnz .joy
.joyd:  ld hl,S_FILM
        ld de,S_FILM+N_FILM-1
        call one_run
        ld a,2
        ret nz
        ld a,$FF
        ld (stage_cur),a        ; the arena is about to go
        ld hl,S_FILM
        ld de,FILMCODE
        ld b,16
        ld a,MAP_H0
        call load_must
        ld hl,S_FILM+16
        call sec_lba
        di
        ld a,$28
        ld (latch),a
        ld a,MAP_H0
        out ($37),a
        ld a,$52
        call command
        ld bc,$FFFF             ; the joystick bits the film must ignore
        ld a,(joy_c1)
        cp JOYREST
        jr c,$+5
        ld bc,$F0EF
        call FILMCODE
        push af
        call stop
        ld a,1
        out (SPICS),a
        ld a,(latch)
        ld (LATCH),a
        ld a,MAP_H1
        out ($37),a
        xor a
        ld (fieldcnt),a
        call blue_screen        ; (what the interrupt copies next)
        ld a,1
        ld (copy_full),a
        ei
        pop af
        ret

; fix_block: HL = a fighter block just loaded.  Checks it, then turns its
; offsets into addresses.  Carry = damaged.
fix_block:
        ld a,(hl)
        cp $52
        scf
        ret nz
        inc hl
        ld a,(hl)
        cp $44
        scf
        ret nz
        dec hl
        push hl
        pop ix                  ; IX = block
        ; checksum of bytes 6..length-1
        ld c,(ix+2)
        ld b,(ix+3)
        ld a,b
        cp SLOTLEN/256+1
        ccf
        ret c
        push hl
        ld de,6
        add hl,de
        ex de,hl                ; DE = pointer
        ld h,b
        ld l,c
        ld bc,-6
        add hl,bc
        ld b,h
        ld c,l                  ; BC = count
        ld hl,0
.sum:   ld a,(de)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        inc de
        dec bc
        ld a,b
        or c
        jr nz,.sum
        ld a,l
        cp (ix+4)
        jr nz,.badp
        ld a,h
        cp (ix+5)
        jr nz,.badp
        pop de                  ; DE = block base
        ; the header pointers
        push ix
        pop hl
        ld bc,B_PTRS
        add hl,bc
        ld b,NPTRS
        call .rel
        ; the frame directory: two pointers and six bytes per frame
        ld l,(ix+B_PTRS+4)
        ld h,(ix+B_PTRS+5)
        ld c,(ix+B_NFR)
.fr:    ld b,2
        call .rel
        push de
        ld de,6
        add hl,de
        pop de
        dec c
        jr nz,.fr
        or a
        ret
.badp:  pop hl
        scf
        ret
.rel:   ; B words at HL: add DE to each that is not zero
        push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld a,b
        or c
        jr z,.z
        ex de,hl
        push hl
        add hl,bc
        ld b,h
        ld c,l
        pop hl
        ex de,hl
        ld (hl),b
        dec hl
        ld (hl),c
        inc hl
.z:     inc hl
        pop bc
        djnz .rel
        ret

; sd_error: say what went wrong, wait for a button, and let the caller retry
sd_error:
        call stop_sfx
        ld a,$28
        call css_set
        ld hl,VRAM
        ld de,VRAM+1
        ld bc,$7FF
        ld (hl),$AA
        ldir
        ld a,VRAM>>8
        ld (txt_page),a
        ld a,(err_code)
        dec a
        ld hl,se_read
        jr z,.t
        ld hl,se_bad
.t:     ld bc,$0212
        ld a,1
        call text
        ld hl,se_retry
        ld bc,$042A
        ld a,1
        call text
        ld a,SB>>8
        ld (txt_page),a
        call clear_keys
.w:     halt
        call menu_keys
        and $30
        ld c,a
        ld a,b
        and 3                   ; (or RETURN or SPACE)
        or c
        jr z,.w
        jp clear_keys
se_read:  db "CANNOT READ THE SD CARD",0
se_bad:   db "FISTDATA.DAT IS DAMAGED",0
se_retry: db "PRESS FIRE TO TRY AGAIN",0
