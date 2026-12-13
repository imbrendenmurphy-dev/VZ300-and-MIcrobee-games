; =====================================================================
;  scores.asm - the high-score tables: five each for easy and hard, with
;  initials.  (Reading and writing the card is in card.asm.)
;  An entry: score (3 BCD bytes), treasures (BCD), three letters.
; =====================================================================
HS_N        equ 5
HS_SZ       equ 7
HS_LEN      equ 2*HS_N*HS_SZ
HS_ROW      equ 19                  ; first entry's row on the screen
HS_DY       equ 7

; hi_addr: HL = this mode's table (so, its best score)
hi_addr:    ld hl,hs_tab
            ld a,(mode)
            or a
            ret z
            ld hl,hs_tab+HS_N*HS_SZ
            ret

; new_high: after a game.  Good enough for the table?  Take the initials
; and save it.
new_high:
            call hi_addr
            ld c,0
.f:         push hl                 ; the first entry that's lower
            ld de,score
            ld b,3
.c:         ld a,(de)
            cp (hl)
            jr c,.no
            jr nz,.in
            inc de
            inc hl
            djnz .c
.no:        pop hl
            ld de,HS_SZ
            add hl,de
            inc c
            ld a,c
            cp HS_N
            jr c,.f
            ret
.in:        pop hl
            ld (hs_at),hl
            ld a,c
            ld (hs_rank),a
            ; the rest move down one
            ld a,HS_N-1
            sub c
            jr z,.put
            ld b,a
            xor a
.m:         add a,HS_SZ
            djnz .m
            ld c,a                  ; BC = bytes to move
            push bc
            call hi_addr
            ld de,(HS_N-1)*HS_SZ-1
            add hl,de
            ld d,h
            ld e,l
            ld bc,HS_SZ
            ex de,hl
            add hl,bc
            ex de,hl
            pop bc
            lddr
.put:       ld de,(hs_at)
            ld hl,score
            ld bc,3
            ldir
            push de
            ld a,(treas_n)
            call bin_bcd
            pop de
            ld (de),a
            inc de
            ld hl,hs_name           ; the last initials used
            ld bc,3
            ldir
            ld hl,sfx_life
            ld a,10
            call play_sfx
            ld hl,s_hs_made
            call hs_screen
            ; the letters, one at a time
            xor a
            ld (hs_i),a
.let:       ld hl,600               ; nobody there?  carry on after 12 s
            ld (hs_idle),hl
.l:         call read_input
            call hs_draw_new
            call frame_end
            ld hl,(hs_idle)
            dec hl
            ld (hs_idle),hl
            ld a,h
            or l
            jr z,.next
            ld a,(in_new)
            and IN_FIRE
            jr nz,.next
            ld a,(in_now)           ; left / right: held down, it repeats
            and IN_LEFT|IN_RIGHT
            ld b,a
            jr z,.rel
            ld a,(in_new)
            and IN_LEFT|IN_RIGHT
            ld a,15
            jr nz,.step
            ld hl,hs_rep
            dec (hl)
            jr nz,.l
            ld a,5
.step:      ld (hs_rep),a
            ld hl,600
            ld (hs_idle),hl
            call hs_letter
            ld a,(hl)
            bit 3,b                 ; (IN_RIGHT)
            jr z,.dn
            inc a
            cp 'Z'+1
            jr c,.st
            ld a,'A'
            jr .st
.dn:        dec a
            cp 'A'
            jr nc,.st
            ld a,'Z'
.st:        ld (hl),a
            jr .l
.rel:       jr .l
.next:      ld hl,sfx_menu
            ld a,1
            call play_sfx
            ld hl,hs_i
            inc (hl)
            ld a,(hl)
            cp 3
            jr c,.let
            ld hl,(hs_at)           ; remember them for next time
            ld de,4
            add hl,de
            ld de,hs_name
            ld bc,3
            ldir
            ld a,(hs_rank)          ; say so while the card is busy
            ld hl,s_saving
            call hs_foot
            call hs_draw_new
            call frame_end
            call frame_end
            call hs_save
            ld a,1                  ; (the DOS may have written on the screen:
            ld (full_copy),a        ;  this leaves the carry alone)
            ld hl,s_saved
            jr nc,.say
            ld hl,s_nosave
.say:       call hs_foot
            jp wait_secs4

; hs_letter: HL = the letter being changed
hs_letter:  ld hl,(hs_at)
            ld a,(hs_i)
            add a,4
            ld e,a
            ld d,0
            add hl,de
            ret

; score_page: the table on its own, between the demo and the instructions
score_page:
            xor a
            ld (hs_at+1),a          ; nobody's row stands out
            ld hl,s_hs_head
            call hs_screen
            ld hl,s_hs_foot
            call hs_foot
            ld b,0
.w:         push bc
            call read_input
            call frame_end
            pop bc
            ld a,(in_new)
            and IN_FIRE
            ret nz
            djnz .w
            jp wait_secs4

; hs_screen: HL = the heading.  Draws the whole page.
hs_screen:
            push hl
            ld a,C_BLUE
            ld c,0
            ld b,64
            call fill_rows
            ld a,C_GREEN
            ld c,0
            ld b,7
            call fill_rows
            ld a,C_RED
            ld c,7
            ld b,1
            call fill_rows
            ld a,C_RED
            ld c,HS_ROW-3
            ld b,1
            call fill_rows
            ld a,C_YELLOW
            ld (txt_fg),a
            ld a,C_GREEN
            ld (txt_bg),a
            pop hl
            call centre_text
            ld c,1
            call draw_text
            ld a,C_BLUE
            ld (txt_bg),a
            ld hl,s_hs_cols
            ld b,0
            ld c,10
            call draw_text
            ld hl,s_hs_keys
            call hs_foot
            ld a,C_BLUE
            ld (txt_bg),a
            ; ten entries
            ld hl,hs_tab
            ld b,0
            call .col
            ld b,17
            call .col
            jp bg_to_fb
.col:       ld c,HS_ROW
            ld a,'1'
.r:         push af
            push bc
            push hl
            call hs_line
            pop hl
            pop bc
            ld de,HS_SZ
            add hl,de
            ld a,c
            add a,HS_DY
            ld c,a
            pop af
            inc a
            cp '1'+HS_N
            jr c,.r
            ret

; hs_line: A = rank digit, HL = entry, B C = column and row
hs_line:
            push bc
            ld de,hs_buf
            ld (de),a
            inc de
            inc de                  ; (hs_buf keeps its spaces)
            push hl
            inc hl
            inc hl
            inc hl
            inc hl
            ld bc,3
            ldir
            pop hl
            inc de
            ld b,3
            call bcd_str            ; (its end mark becomes the space)
            ex de,hl
            ld (hl),' '
            inc hl
            ld a,(de)
            call bcd2
            ld (hl),0
            pop bc
            ld hl,hs_buf
            jp draw_text

; hs_draw_new: the new entry stands out, and the letter being changed blinks
hs_draw_new:
            ld a,C_YELLOW
            ld (txt_fg),a
            ld a,C_RED
            ld (txt_bg),a
            call .pos
            push bc
            ld a,(hs_rank)
            add a,'1'
            ld hl,(hs_at)
            call hs_line
            pop bc
            ld a,(hs_i)
            cp 3
            ret nc
            ld a,(frames)
            and 8
            ret z
            ld a,(hs_i)
            add a,2
            add a,b
            ld b,a
            push bc
            call hs_letter
            ld a,(hl)
            ld hl,hs_one
            ld (hl),a
            ld a,C_RED
            ld (txt_fg),a
            ld a,C_YELLOW
            ld (txt_bg),a
            pop bc
            jp draw_text
.pos:       ld a,(hs_rank)
            ld c,a
            add a,a
            add a,a
            add a,a
            sub c                   ; *7 = HS_DY
            add a,HS_ROW
            ld c,a
            ld a,(mode)
            or a
            ld b,0
            ret z
            ld b,17
            ret

; hs_foot: HL = the bottom line (32 characters or fewer)
hs_foot:
            push hl
            ld a,C_YELLOW
            ld (txt_fg),a
            ld a,C_RED
            ld (txt_bg),a
            ld hl,s_blank
            ld b,0
            ld c,57
            call draw_text
            pop hl
            call centre_text
            ld c,57
            jp draw_text

s_hs_made:  db "YOU JOIN THE GREAT EXPLORERS",0
s_hs_head:  db "THE GREAT EXPLORERS",0
s_hs_cols:  db "EASY  SCORE  %   HARD  SCORE  %",0
s_hs_keys:  db "O P CHANGE LETTER   SPACE NEXT",0
s_hs_foot:  db "FIRE FOR THE TITLE PAGE",0
s_saving:   db "SAVING...",0
s_saved:    db "SAVED ON THE SD CARD",0
s_nosave:   db "KEPT UNTIL YOU SWITCH OFF",0
hs_buf:     ds 18,32
hs_one:     db 0,0
hs_at:      dw 0
hs_rank:    db 0
hs_i:       db 3
hs_rep:     db 0
hs_idle:    dw 0
hs_name:    db "RIO"
