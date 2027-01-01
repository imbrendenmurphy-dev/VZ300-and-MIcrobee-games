; =====================================================================
;  Where the sound goes, (outp): 0 the speaker, 1 the cassette socket, 2 both.
;  The speaker lies between latch bits 0 and 5.  The socket of a VZ300 is bit 2 alone (bit 1 leads nowhere), that of a VZ200 bits 1 and 2, and there bit 1 alone does nothing:
;  so both are always moved together, as VZ-DECK does it.  Two levels, then, where the speaker has three: two voices are laid one over the other there (OR in the players).
; =====================================================================
; the masks: everything; the players' first voice; their second
OUTTAB:     db $21,$20,$01
            db $06,$06,$06
            db $27,$26,$07
; into every player.  Keeps BC
remask:     push bc
            ld a,(outp)
            ld c,a
            add a,a
            add a,c
            ld e,a
            ld d,0
            ld hl,OUTTAB
            add hl,de
            ld a,(hl)
            ld (snd+1),a
            ld (BL_HAT),a
            inc hl
            ld a,(hl)
            ld (BL_NOTE),a
            ld (pl_nm+1),a
            inc hl
            ld a,(hl)
            ld (BL_DRUM),a
            ld (pl_dm+1),a
            pop bc
            ret
; T at the old title
out_next:   push de
            ld a,(outp)
            inc a
            cp 3
            jr c,.k
            xor a
.k:         ld (outp),a
            call out_name
            call out_save
            ld a,F_FOUND
            call sfx
            pop de
            jp controls.k8
out_name:   ld a,(outp)             ; its name on the panel
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,t_outs
            add hl,de
            ld de,panwant+24
            ld bc,8
            ldir
            ret
; what was chosen last time.  Once, at the start
out_load:   ld a,(outkn)
            or a
            ret nz
            inc a
            ld (outkn),a
            call drop
            ld a,2
            ld hl,SVA
            call sv_read
            ret c
            ret nz
            ld a,(SVA+10)
            cp 3
            ret nc
            ld (outp),a
            jr remask
; write it down, behind the two books: a book of one byte
out_save:   call remask
            call drop
            call sv_blank
            xor a
            ld (de),a
            inc de
            ld a,SAVEV
            ld (de),a
            inc de
            ld a,(outp)
            ld (de),a
            ld hl,SVN
            call sv_sum
            ld (hl),e
            inc hl
            ld (hl),d
            ld a,2                  ; (only where the card has a book already)
            ld hl,SVA
            call sv_read
            ret c
            ld a,2
            jp sv_write
; SVN: nothing but the mark; DE behind it
sv_blank:   ld hl,SVN
            ld de,SVN+1
            ld bc,511
            ld (hl),0
            ldir
            ld hl,sv_mark
            ld de,SVN
            ld bc,8
            ldir
            ret
outp:       db 0
outkn:      db 0
