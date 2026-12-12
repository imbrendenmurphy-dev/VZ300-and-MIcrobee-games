; =====================================================================
;  screens.asm - title, story, guide, records, name entry and ending
; =====================================================================

LOGO_Y          equ 1
PARADE_Y        equ 32
START_Y         equ 40
BEST_Y          equ 47
SCROLL_Y        equ 59

; ---------------------------------------------------------------------
; page helpers
; ---------------------------------------------------------------------
; page_wait: show the page for up to A half-seconds, calling (page_fx)
; every field.  Returns Z on time-out, else NZ (SPACE / RETURN / fire).
; BREAK leaves the game for the SD card's menu.
page_wait:
        ld (page_len),a
        xor a                       ; the whole page once (a plain blit is
        ld (pblit),a                ; quicker than one through DIRTY) ...
        call wait_release
        xor a                       ; ... then only what the effects change
        ld (DIRTY),a
        ld a,1
        ld (pblit),a
        ld a,(page_len)
        ld b,a
        ld c,25
.l:     push bc
        call wait_field
        ld hl,anim_fe
        inc (hl)
        ld hl,(page_fx)
        call jp_hl
        call read_keys
        pop bc
        and K_FIRE
        jr nz,.go
        ld a,(key_extra)
        and 1+4                     ; SPACE, T
        jr nz,.go
        ld a,(key_pause)
        or a
        jr nz,.go
        ld a,(key_quit)
        or a
        jp nz,exit_to_menu
        dec c
        jr nz,.l
        ld c,25
        djnz .l
        xor a
        ret
.go:    ld a,1
        or a
        ret

jp_hl:  jp (hl)

no_fx:  ret

; draw the current look of element A at screen address DE
fe_tile:
        push de
        ld e,a
        ld d,high CUR
        ld a,(de)
        pop de
        call mark_de5
        jp draw_tile

; CUR for the front end: animation phase from anim_fe, theme 0
fe_cur:
        ld a,(anim_fe)
        rrca
        rrca
        and 7
        ld (anim),a
        jp build_cur

; a blank page with a heading: HL = heading
page_start:
        push hl
        call wait_field
        ld a,F_BLUE
        call cls
        pop hl
        jp heading

; ---------------------------------------------------------------------
; title screen
; ---------------------------------------------------------------------
title_screen:
        ld a,(mus_on)
        or a
        jr nz,.playing
        ld hl,SONG_TITLE
        call mus_play
.playing:
        call wait_field
        ld a,F_BLUE
        call cls
        xor a
        ld (theme),a
        ld (pl_dead),a
        ld (done_flag),a
        ld a,1
        ld (pl_moved),a
        ld a,2
        ld (pl_face),a
        ; logo
        ld hl,LOGO
        ld de,SCREEN+LOGO_Y*32
        ld bc,LOGO_H*32
        ldir
        xor a
        ld (logo_phase),a
        ld hl,title_lines
        call print_lines
        call best_line
        call start_line
        call fe_cur
        call parade
        call scroll_init
        ld hl,title_fx
        ld (page_fx),hl
        ld a,40                     ; 20 seconds
        jp page_wait

title_fx:
        call scroller
        ld hl,logo_phase
        inc (hl)
        call logo_shine
        call logo_tongue
        ld a,(logo_phase)
        and 3
        ret nz
        call fe_cur
        call parade
        ld a,(logo_phase)
        and 15
        ret nz
; "PRESS SPACE TO PLAY", flashing, and now and then the time trials
start_line:
        ld a,(logo_phase)
        and 16
        ld a,YELLOW
        jr z,$+4
        ld a,GREEN
        ld c,START_Y
        ld hl,txt_ttrial
        ld b,a
        ld a,(logo_phase)
        and 96
        cp 96
        ld a,b
        jp z,print_centre
        ld hl,txt_start
        jp print_centre

; the creatures of the deep, marching on the spot
parade:
        ld hl,parade_tab
        ld de,SCREEN+PARADE_Y*32+1
.l:     ld a,(hl)
        cp 0FFh
        ret z
        inc hl
        push hl
        push de
        call fe_tile
        pop de
        pop hl
        inc de
        inc de
        inc de
        jr .l

parade_tab:
        db E_PLAYER, E_GEM, E_ROCK, E_EGG, E_MONSTER, E_SPIRIT0, E_PIECE
        db E_CROWN, E_KEY, E_TRANS, 0FFh

; the logo's shine: every 5 seconds a band leaning like the letters
; sweeps across, turning green to yellow.  Each step puts back the column
; it leaves and lights the two it covers.
logo_shine:
        ld a,(logo_phase)
        sub 128
        ret c
        cp 37
        ret nc
        ld b,LOGO_Y
        ld c,LOGO_H
        call mark_rows
        ld a,(logo_phase)
        sub 128+4
        ld c,a                      ; the column to put back (bottom rows)
        ld hl,LOGO
        ld de,SCREEN+LOGO_Y*32
        ld b,LOGO_H-1               ; rows from the bottom: the lean
.r:     ld a,b
        rrca
        rrca
        rrca
        and 1Fh
        add a,c
        push bc
        ld c,a
        ld b,3                      ; put back, light, light
.c:     ld a,c
        cp 32                       ; off the screen (negative too)
        jr nc,.nx
        push hl
        push de
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,c
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld a,(hl)
        push af
        ld a,b
        cp 3
        jr z,.st
        pop af                      ; green (00) pixels -> yellow (01)
        ld l,a
        srl a
        or l
        cpl
        and 55h
        or l
        push af
.st:    pop af
        ld (de),a
        pop de
        pop hl
.nx:    inc c
        djnz .c
        ld bc,32
        add hl,bc
        ex de,hl
        add hl,bc
        ex de,hl
        pop bc
        dec b
        jp p,.r
        ret

; Skink flicks his tongue: out, in, out, every 2.5 seconds
logo_tongue:
        ld bc,(LOGO_Y+TONGUE_ROW)*256+3
        call mark_rows              ; (changes HL)
        ld a,(logo_phase)
        add a,64
        and 127
        ld hl,TONGUE_TAB
        cp 12
        jr nc,.w
        and 4
        jr nz,.w
        ld hl,TONGUE_TAB+3
.w:     ld de,SCREEN+(LOGO_Y+TONGUE_ROW)*32+TONGUE_COL
        ld b,3
.l:     ld a,(hl)
        ld (de),a
        inc hl
        ld a,e
        add a,32
        ld e,a
        jr nc,$+3
        inc d
        djnz .l
        ret

; The text scroller on the bottom rows: one pixel a field, and no pixels
; are moved.  Each of its 5 rows has a page of strips holding the text
; as bytes cut at each of the 4 pixels within a byte (64 bytes a cut: a
; ring of 32, twice over, so any 32 bytes of it are in one piece).  A
; field adds one byte to one cut, then points the blit at that cut.
; scroll_bits: per row, the pixels to come (low) and the last 4 (high).
        MACRO STRIP_ROW r, page
        ld e,(hl)                   ; the next pixel into the last four
        inc hl
        ld d,(hl)
        ex de,hl
        add hl,hl
        add hl,hl
        ex de,hl
        ld (hl),d
        dec hl
        ld (hl),e
        inc hl
        inc hl
        ld b,page
        ld a,d
        ld (bc),a
        set 5,c                     ; ... and in the ring's second copy
        ld (bc),a
        res 5,c
        ENDM
        MACRO STRIP_SRC r, page
        ld h,page
        ld (BLITCODE+26*2*(SCROLL_Y+r)+1),hl
        ld d,page
        ld (BLITCODE+26*(2*(SCROLL_Y+r)+1)+1),de
        ENDM
scroller:
        ld a,(scroll_col)
        or a
        jr nz,.have
        ld hl,(scroll_ptr)          ; the next character
        call packed_byte            ; (HL on)
        or a
        jr nz,.ok
        ld hl,scroll_text
        call packed_byte
.ok:    ld (scroll_ptr),hl
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ld de,FONT
        add hl,de
        ld de,scroll_bits
        ld b,5
.ch:    ld a,(hl)                   ; ink (11) to green (00), paper to blue (10)
        cpl
        and 0AAh
        ld (de),a
        inc hl
        inc de
        inc de
        djnz .ch
        ld a,4
.have:  dec a
        ld (scroll_col),a
        ld a,(scroll_pos)
        inc a
        and 127
        ld (scroll_pos),a
        rrca
        rrca                        ; cut * 64 + place in the ring
        and 0DFh
        ld c,a
        ld hl,scroll_bits
        STRIP_ROW 0, high STRIP_A
        STRIP_ROW 1, high STRIP_A+1
        STRIP_ROW 2, high STRIP_A+2
        STRIP_ROW 3, high STRIP_B
        STRIP_ROW 4, high STRIP_B+1
        ld a,c                      ; the 32 bytes that end with it
        inc a
        ld l,a
        add a,16
        ld e,a
        STRIP_SRC 0, high STRIP_A
        STRIP_SRC 1, high STRIP_A+1
        STRIP_SRC 2, high STRIP_A+2
        STRIP_SRC 3, high STRIP_B
        STRIP_SRC 4, high STRIP_B+1
        ld a,0FEh                   ; (so the next cls puts the blit back)
        ld (lay_ox),a
        ld b,SCROLL_Y
        ld c,5
        jp mark_rows

; the scroller empty, from the start of its text
scroll_init:
        ld hl,scroll_text
        ld (scroll_ptr),hl
        xor a
        ld (scroll_col),a
        ld (scroll_pos),a
        ld hl,scroll_bits
        ld b,10
        call .fill
        ld h,high STRIP_A
        call .page
        call .page
        call .page
        ld h,high STRIP_B
        call .page
.page:  ld l,0
        ld b,l
        call .fill
        jp poll
.fill:  ld (hl),F_BLUE
        inc hl
        djnz .fill
        ret

; "BEST  BPM  60%  1:30:00"
best_line:
        ld hl,txt_best
        ld b,4
        ld c,BEST_Y
        ld a,GREEN
        call print_at
        ld hl,RECORDS
        jp record_print

; ---------------------------------------------------------------------
; story page
; ---------------------------------------------------------------------
story_page:
        ld hl,txt_story_h
        call page_start
        ld hl,story_lines
        call print_lines
        ld hl,story_fx
        ld (page_fx),hl
        ld a,24
        jp page_wait

story_fx:
        ld a,(anim_fe)
        and 3
        ret nz
        call fe_cur
        ld a,E_PIECE
        ld de,SCREEN+52*32+11
        call fe_tile
        ld a,E_PLAYER
        ld de,SCREEN+52*32+15
        call fe_tile
        ld a,E_GATE
        ld de,SCREEN+52*32+19
        jp fe_tile

; ---------------------------------------------------------------------
; guide: two pages of what lives in the caverns, then the controls
; ---------------------------------------------------------------------
guide_page:
        xor a
        call guide_half
        ret nz
        ld a,8
        call guide_half
        ret nz
        ld hl,txt_keys_h
        call page_start
        ld hl,keys_lines
        call print_lines
        ld hl,no_fx
        ld (page_fx),hl
        ld a,20
        jp page_wait

; entries A..A+7: two columns of four
guide_half:
        ld (guide_pg),a
        ld hl,txt_guide_h
        call page_start
        ld hl,guide_fx
        ld (page_fx),hl
        call guide_names
        ld a,24
        jp page_wait

guide_names:
        ld hl,guide_text
        ld (gd_job+1),hl
        jr guide_each

guide_fx:
        ld a,(anim_fe)
        and 3
        ret nz
        call fe_cur
        ld hl,guide_icon
        ld (gd_job+1),hl
; for each entry of this page: (gd_job) with HL = entry, B = column,
; C = row
guide_each:
        ld a,(guide_pg)
        ld l,a
        add a,a
        add a,a
        add a,l                     ; *5
        ld l,a
        ld h,0
        ld de,guide_tab
        add hl,de
        ld bc,0*256+9
guide_e:
        push bc
        push hl
gd_job: call no_fx
        pop hl
        ld de,5
        add hl,de
        pop bc
        ld a,c
        add a,13
        ld c,a
        cp 9+4*13
        jr c,guide_e
        ld c,9
        ld a,b
        add a,16
        ld b,a
        cp 32
        jr c,guide_e
        ret

; the icons are drawn a pixel in from their byte, clear of the border
guide_icon:
        ld a,(hl)
        push af
        call vaddr
        pop af
        ld l,a
        ld h,high CUR
        ld a,(hl)
        call mark_de5
        push af
        xor a                       ; canvas 0's setup, then the screen's
        call cv_setup
        ld a,1
        ld (cv_k),a
        ld hl,32-1
        ld (cv_s1),hl
        dec hl
        ld (cv_s2),hl
        pop af
        ld bc,TILEH*256+0
        jp cv_draw

guide_text:
        push bc
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        ld a,b
        add a,3
        ld b,a
        ld a,YELLOW
        call print_at
        pop hl
        pop bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        ld a,c
        add a,6
        ld c,a
        ld a,GREEN
        jp print_at

; ---------------------------------------------------------------------
; records page
; ---------------------------------------------------------------------
records_page:
        ld hl,txt_rec_h
        call page_start
        ld hl,txt_rec_cols
        ld b,1
        ld c,10
        ld a,GREEN
        call print_at
        ld hl,RECORDS
        ld c,17
        ld b,8
.r:     push bc
        push hl
        ld a,9
        sub b
        add a,'0'
        push af
        ld b,2
        call vaddr
        ld a,GREEN
        call ink
        pop af
        call putc
        inc de
        inc de
        pop hl
        push hl
        call record_print
        pop hl
        ld bc,8
        add hl,bc
        pop bc
        ld a,c
        add a,6
        ld c,a
        djnz .r
        ld hl,no_fx
        ld (page_fx),hl
        ld a,16
        jp page_wait

; print record HL at DE: name, percent, time, deaths
record_print:
        ld a,YELLOW
        call ink
        ld b,3
.n:     ld a,(hl)
        call putc
        inc hl
        inc de
        djnz .n
        inc de
        ld a,(hl)                   ; percent
        inc hl
        push hl
        call print_dec3
        ld a,'%'
        call putc
        inc de
        inc de
        pop hl
        ld a,(hl)                   ; hours
        inc hl
        push hl
        add a,'0'
        call putc
        inc de
        ld a,':'
        call putc
        inc de
        pop hl
        ld a,(hl)
        inc hl
        push hl
        call print_dec2
        ld a,':'
        call putc
        inc de
        pop hl
        ld a,(hl)
        inc hl
        push hl
        call print_dec2
        pop hl
        inc de
        inc de
        ld a,RED
        call ink
        ld a,(hl)                   ; deaths
        jp print_dec3

records_init:
        ld hl,records_default
        ld de,RECORDS
        ld bc,8*8
        ldir
        ret

records_default:
        db "BPM",60,1,30,0,9
        db "SKN",50,1,20,0,12
        db "VIB",40,1,0,0,7
        db "VZ3",30,0,50,0,5
        db "ROC",25,0,40,0,4
        db "GEM",20,0,30,0,3
        db "EGG",15,0,20,0,2
        db "SUN",10,0,10,0,1

; ---------------------------------------------------------------------
; record_entry: after a game, if the result belongs in the table, ask
; for a name and insert it
; ---------------------------------------------------------------------
record_entry:
        call percent_done
        ld (rec_pct),a
        ; find the slot: higher percent first, then the faster time
        ld hl,RECORDS
        ld b,0
.f:     push hl
        call rec_better
        pop hl
        jr c,.found
        ld de,8
        add hl,de
        inc b
        ld a,b
        cp 8
        jr c,.f
        ret                         ; not good enough
.found: ld (rec_ptr),hl
        ; move the rest down
        ld a,7
        sub b
        jr z,.nomove
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        ld hl,RECORDS+7*8-1
        ld de,RECORDS+8*8-1
        lddr
.nomove:
        call name_entry
        ld hl,(rec_ptr)
        ld de,PBUF
        ex de,hl
        ld bc,3
        ldir
        ld a,(rec_pct)
        ld (de),a
        inc de
        ld hl,ptime
        ld bc,3
        ldir
        ld hl,(deaths)
        ld a,h
        or a
        ld a,l
        jr z,$+4
        ld a,255
        ld (de),a
        ret

; carry if the new result (rec_pct, ptime) beats record HL
rec_better:
        inc hl
        inc hl
        inc hl
        ld a,(rec_pct)
        cp (hl)
        jr z,.t
        ccf                         ; higher percent: carry
        ret
.t:     inc hl
        ld de,ptime
        ld c,3
.c:     ld a,(de)
        cp (hl)
        ret nz                      ; carry if faster
        inc hl
        inc de
        dec c
        jr nz,.c
        or a
        ret

; A = percent of the world done (gems, pieces, monsters)
percent_done:
        ld a,(won)
        or a
        ld a,100
        ret nz
        ld hl,(gems_left)
        ld a,(pieces_left)
        ld e,a
        ld d,0
        add hl,de
        ld a,(mons_left)
        ld e,a
        add hl,de                   ; left
        ex de,hl
        ld hl,TOTAL_GEMS+TOTAL_PIECES+TOTAL_MONS
        or a
        sbc hl,de                   ; done
        ld b,h
        ld c,l
        ld hl,0
        ld a,100
.m:     add hl,bc
        dec a
        jr nz,.m                    ; done * 100
        ld de,TOTAL_GEMS+TOTAL_PIECES+TOTAL_MONS
        ld a,0FFh
.d:     inc a
        or a
        sbc hl,de
        jr nc,.d
        cp 100
        ret c
        ld a,99                     ; 100 only for a finished game
        ret

; name_entry: three letters into PBUF
name_entry:
        ld hl,txt_name_h
        call page_start
        ld hl,txt_name_q
        ld c,14
        ld a,YELLOW
        call print_centre
        ld hl,txt_name_help
        ld c,50
        ld a,GREEN
        call print_centre
        ld hl,PBUF
        ld (hl),'A'
        inc hl
        ld (hl),'A'
        inc hl
        ld (hl),'A'
        xor a
        ld (rec_i),a
        call wait_release           ; the key that ended the last page
        call fe_reset
.l:     call wait_field
        ; draw the letters, the one being chosen in red on yellow
        ld hl,PBUF
        ld de,SCREEN+28*32+13
        ld b,0
.d:     push bc
        ld a,(rec_i)
        cp b
        ld a,YELLOW
        ld b,BLUE
        jr nz,.nc
        ld a,RED
        ld b,YELLOW
.nc:    call set_ink
        ld a,(hl)
        call putc
        inc de
        ld a,' '
        push bc
        ld a,YELLOW
        ld b,BLUE
        call set_ink
        pop bc
        ld a,' '
        call putc
        inc de
        inc hl
        pop bc
        inc b
        ld a,b
        cp 3
        jr c,.d
        call fe_keys
        ld b,a
        bit B_FIRE,b
        jr nz,.done
        ld a,(key_extra)
        and 1
        jr nz,.done
        ld a,(key_pause)
        or a
        jr nz,.done
        ld hl,PBUF
        ld a,(rec_i)
        ld e,a
        ld d,0
        add hl,de
        bit B_UP,b
        jr z,.nu
        ld a,(hl)
        inc a
        cp 'Z'+1
        jr c,$+4
        ld a,'A'
        ld (hl),a
.nu:    bit B_DOWN,b
        jr z,.nd
        ld a,(hl)
        dec a
        cp 'A'
        jr nc,$+4
        ld a,'Z'
        ld (hl),a
.nd:    bit B_RIGHT,b
        jr z,.nr
        ld a,(rec_i)
        cp 2
        jr nc,.nr
        inc a
        ld (rec_i),a
.nr:    bit B_LEFT,b
        jp z,.l
        ld a,(rec_i)
        or a
        jp z,.l
        dec a
        ld (rec_i),a
        jp .l
.done:  ld hl,SFX_GEM
        ld a,2
        call sfx
        jp wait_release

; ---------------------------------------------------------------------
; ending: the mosaic whole again
; ---------------------------------------------------------------------
ending:
        ld hl,SONG_WIN
        call mus_play
        ld hl,txt_end_h
        call page_start
        ld a,TOTAL_PIECES
        ld de,SCREEN+9*32+10
        call mosaic_draw
        ld hl,end_lines
        call print_lines
        ; stats: time, deaths, crowns
        ld hl,txt_time
        ld b,4
        ld c,52
        ld a,GREEN
        call print_at
        ld a,YELLOW
        call ink
        call print_time
        inc de
        inc de
        ld a,GREEN
        call ink
        ld hl,txt_deaths
        call print
        ld a,YELLOW
        call ink
        ld hl,(deaths)
        call print_dec3w
        ld hl,txt_crowns
        ld b,10
        ld c,58
        ld a,GREEN
        call print_at
        ld a,YELLOW
        call ink
        ld a,(crowns_left)
        ld b,a
        ld a,TOTAL_CROWNS
        sub b
        add a,'0'
        call putc
        inc de
        ld a,'/'
        call putc
        inc de
        ld a,TOTAL_CROWNS+'0'
        call putc
        ld hl,ending_fx
        ld (page_fx),hl
        ld a,120
        call page_wait
        call record_entry
        ld hl,SONG_TITLE
        jp mus_play

; Skink dances beside the mosaic
ending_fx:
        ld a,(anim_fe)
        and 3
        ret nz
        call fe_cur
        ld a,E_PLAYER
        ld de,SCREEN+18*32+5
        call fe_tile
        ld a,E_PLAYER
        ld de,SCREEN+18*32+25
        jp fe_tile

; draw the first A pieces of the mosaic (in the order they are found)
; with its top-left at DE; the rest as dim placeholders
mosaic_draw:
        ld (mos_n),a
        ld (mos_base),de
        ld ix,MOS_POS
        ld hl,MOS_PIX
        ld b,0
.p:     push bc
        ld e,(ix+0)
        ld d,(ix+1)
        inc ix
        inc ix
        push hl
        ld hl,(mos_base)
        add hl,de
        ex de,hl                    ; DE = screen
        pop hl
        ld a,(mos_n)
        cp b
        jr z,.dim
        jr c,.dim
        ld b,6
.row:   ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        inc hl
        ld a,e
        add a,31
        ld e,a
        jr nc,$+3
        inc d
        djnz .row
        jr .nx
.dim:   ld bc,12
        add hl,bc
        ld b,3
.drow:  ld a,0BBh
        ld (de),a
        inc de
        ld (de),a
        ld a,e
        add a,31
        ld e,a
        jr nc,$+3
        inc d
        ld a,0AEh
        ld (de),a
        inc de
        ld (de),a
        ld a,e
        add a,31
        ld e,a
        jr nc,$+3
        inc d
        djnz .drow
.nx:    pop bc
        inc b
        ld a,b
        cp 24
        jr c,.p
        ret
