; =====================================================================
;  Her third shape: the hound.  (hound) = 1, hcurl 2: as low as the moth, twice as fast as she is.  Down and jump on solid ground: a hound, or herself again; up as well, water as well.
;  Only the hound slips under thorns (gate+4).  Not before a guardian: he sees who she is.
;  The pictures lie in the upper bank ($37 = 7) at $B800, below the canvases: 7 of them, right and left, 6 cells x 11 rows.  h_keep and h_fetch (arms.asm) run in the engine, which stays where it is.
; =====================================================================
HRUN        equ 8                   ; dots a picture
HJUMP       equ $FB40               ; lower than hers, but twice as long
; Herself, whatever she was, without a sound.  Keeps nothing
herself:    xor a
; The shape: A = 1 the hound, 0 herself.  Jaws are a weapon like the others: they change places with the one in her hand
shape:      ld bc,$1106             ; rows, cells
            or a
            jr z,.her
            ld bc,$0B07
.her:       ld (POSE),bc
            ld hl,hound
            cp (hl)
            ld (hl),a
            push af
            xor 1
            ld (gate+4),a
            ld a,$FF
            ld (posewas),a
            pop af
            ret z                   ; (she was that already)
            ld hl,AR_T
            ld de,JAWS
            ld b,11
.x:         ld c,(hl)
            ld a,(de)
            ld (hl),a
            ld a,c
            ld (de),a
            inc hl
            inc de
            djnz .x
            ret
;           how long a stroke takes; (drawn back, out); it cuts while (7 to 2); dots ahead, rows from the feet (blade adds 8); so near: rows, dots; how hard; its sound
JAWS:       db 7,0,0,7,2,14,-13,9,13,5,2
; Down and jump, on solid ground
change:     ld a,(hound)
            or a
            jr nz,rise
            ld a,(got)
            and 8
            ret z
            ld a,(guarded)
            or a
            ret nz
            ld (atkt),a
            ld a,2
            ld (hcurl),a
            ld a,1
            call shape
.snd:       ld a,F_MOTH
            jp sfx
; Herself again, if there is room.  C = no
rise:       ld a,1                  ; (thorns are thorns to her)
            ld (gate+4),a
            ld hl,(hx)
            ld de,(hy)
            ld b,TALL
            call fits
            jr nc,.room
            xor a
            ld (gate+4),a
            scf
            ret
.room:      xor a
            ld (hcurl),a
            ld (atkt),a
            call shape
            call change.snd
            or a
            ret
; Each picture as a hound: up, or water, and she is herself
hounding:   ld a,(hwet)
            or a
            jr nz,rise
            ld a,(pressed)
            rrca
            ret nc
            jr rise
; In mid-air: may the hound take wing just here?  C = no
to_wing:    ld a,(hound)
            or a
            ret z
            ld a,1
            ld (gate+4),a
            ld hl,(hx)
            ld de,(hy)
            ld b,MOTHH
            call fits
            jr c,.no
            call herself
            or a
            ret
.no:        ld a,0
            ld (gate+4),a
            ret
hound_draw: ld a,(hmode)
            or a
            jr nz,.air
            ld a,(atkt)
            or a
            ld a,5                  ; a bite is a leap without leaving the ground
            jr nz,.f
            ld a,(hvx)
            or a
            jr z,.f
            ld a,(hwalk)
            and 3
            inc a
            jr .f
.air:       ld a,(hvy+1)
            rla
            ld a,5
            jr c,.f
            inc a
.f:         add a,a
            ld hl,hface
            or (hl)
            call h_fetch
            ld bc,(hx)
            ld de,(hy)
            dec de
            ld ix,POSE
            jp draw_ix
