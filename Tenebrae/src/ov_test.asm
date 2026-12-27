; =====================================================================
;  The test room, for whoever builds the castle: which wing, or which guardian?  On the title: left, right, left, right, E.  R comes back here from anywhere.
;  Loaded over the solid ground.  What is chosen stays in t_mode ... (game.asm)     -> C = back to the title
; =====================================================================
            include "../build/main.inc"
            org COLL
            call .mend              ; (another build may have had more of something)
.redraw:    ld hl,BUF
            ld de,BUF+1
            ld bc,56*32-1
            ld (hl),$AA
            ldir
            ld hl,t_head
            ld de,BUF+1*32+1
            call print
            ld a,(t_res)            ; how the last fight ended
            or a
            jr z,.nores
            dec a
            ld hl,RESULTS
            call nth
            ld de,BUF+1*32+22
            call print
.nores:     ld hl,LABELS
            ld b,TROWS
            ld c,0
.lab:       push bc
            ld a,c
            call at
            inc de
            push hl
            call print
            pop hl
            ld a,1
            call nth
            pop bc
            inc c
            djnz .lab
            ld a,(t_mode)           ; ---- what is chosen
            ld hl,MODES
            ld c,0
            call show
            ld a,(t_mode)
            or a
            jr nz,.boss
            ld a,(t_wing)
            ld hl,WINGS
            ld c,1
            call show
            ld a,(t_warm)
            ld hl,ARKS
            ld c,2
            call show
            call place              ; -> HL, A how many
            push af
            ld a,(hl)
            ld hl,PLACES
            ld c,3
            call show
            ld a,3
            call at
            ld a,e
            add a,26
            ld e,a
            jr nc,.nc
            inc d
.nc:        ld a,(t_place)
            inc a
            call figure
            ld a,G_SLASH
            call glyph
            pop af
            call figure
            jr .both
.boss:      cp 2
            ld a,(t_reel)
            ld hl,FILMS
            jr z,.bs
            ld a,(t_boss)
            ld hl,BOSSES
.bs:            ld c,1
            call show
.both:      ld a,4
            call at
            ld a,e
            add a,11
            ld e,a
            jr nc,.nd
            inc d
.nd:        ld a,(t_level)
            inc a
            call figure
            ld a,(t_arm)
            ld hl,WEAPONS
            ld c,5
            call show
            ld a,(t_pow)
            ld hl,POWERS
            ld c,6
            call show
            ld a,(t_safe)
            ld hl,BLOWS
            ld c,7
            call show
.wait:      ld hl,blink
            inc (hl)
            ld bc,TROWS*256
.mark:      push bc
            ld a,c
            call at
            ld a,(t_row)
            cp c
            ld a,G_SP
            jr nz,.pm
            ld a,(blink)
            and 8
            ld a,G_SP
            jr nz,.pm
            ld a,G_MARK
.pm:        call glyph
            pop bc
            inc c
            djnz .mark
            call controls
            call present
            ld a,(pressed)
            ld b,a
            and $A0
            jr nz,.title
            bit 4,b
            jr nz,.start
            ld a,b
            and 15
            jr z,.wait
            ld a,F_GLANCE
            call sfx
            ld a,b
            and 3
            jr z,.change
            rrca                    ; up?
            ld a,(t_row)
            jr nc,.dn
            dec a
            jp p,.setr
            ld a,TROWS-1
            jr .setr
.dn:        inc a
            cp TROWS
            jr c,.setr
            xor a
.setr:      ld (t_row),a
            jr .wait
.change:    ld a,(t_row)            ; what it is, and how many there are
            call what
            bit 3,b
            jr z,.less
            inc (hl)
            ld a,(hl)
            cp c
            jr c,.ch
            ld (hl),0
            jr .ch
.less:      ld a,(hl)
            or a
            jr nz,.l1
            ld a,c
.l1:        dec a
            ld (hl),a
.ch:        ld a,(t_row)            ; another wing: its first place
            dec a
            cp 2
            jr nc,.old
            xor a
            ld (t_place),a
.old:       xor a
            ld (t_res),a
            jp .redraw
.title:     scf
            ret
.start:     ld a,F_FOUND
            call sfx
            ld a,(t_mode)
            or a
            jr nz,.fight
            call place
            inc hl
            ld a,(t_warm)
            jr .go
.fight:     ld a,(t_boss)
            ld l,a
            add a,a
            add a,a
            add a,l
            ld l,a
            ld h,0
            ld de,ARENAS
            add hl,de
            ld a,(hl)
            inc hl
.go:        ld (warm),a
            ld de,restx
            ld bc,4
            ldir
            ld a,(t_level)
            ld (level),a
            ld b,a                  ; (as learn does it: 10, 30, 60, 100 ...)
            ld hl,10
            ld de,10
            ld c,0
            inc b
            jr .nx
.need:      inc c
            ld a,c
.m:         add hl,de
            dec a
            jr nz,.m
            add hl,de
.nx:        djnz .need
            ld (need),hl
            ld a,(t_arm)
            ld (arm),a
            ld b,a
            ld a,1                  ; that weapon and the sabre
            ld c,a
            inc b
            jr .w1
.w:         add a,a
.w1:        djnz .w
            or c
            ld (arms),a
            ld a,LIFE
            ld (lifemax),a
            ld a,(t_pow)
            or a
            jr z,.none
            ld a,7                  ; everything there is, and the whole map
            ld (arms),a
            ld a,15
            ld (got),a
            ld (have),a
            ld a,10
            ld (lifemax),a
            ld hl,seen
            ld de,seen+1
            ld bc,287
            ld (hl),$FF
            ldir
.none:      or a
            ret
; Nothing chosen may be beyond what there is
.mend:      ld b,TROWS
.me:        push bc
            ld a,b
            dec a
            call what
            ld a,(hl)
            cp c
            jr c,.fine
            ld (hl),0
.fine:      pop bc
            djnz .me
            ret
; Row A -> HL = where it is kept, C = how many there are.  Keeps B
what:       push bc
            add a,a
            ld e,a
            ld d,0
            ld hl,KEPT
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld a,l
            pop bc
            push hl
            push bc
            ld hl,t_place           ; (that depends on the wing)
            cp l
            jr nz,.t
            call place
            pop bc
            ld c,a
            pop hl
            ret
.t:         ld hl,HOWMANY
            sub LOW(t_mode)
            ld e,a
            ld d,0
            add hl,de
            ld a,(t_mode)           ; the row of the wings is that of the guardians, too
            pop bc
            ld c,(hl)
            pop hl
            or a
            ret z
            ld a,l
            cp LOW(t_wing)
            ret nz
            ld a,(t_mode)
            cp 2
            ld hl,t_reel
            ld c,NFILMS
            ret z
            ld hl,t_boss
            ld c,NBOSS
            ret
; -> HL = the place chosen: db its name  dw x, y.  A = how many this wing has
place:      ld a,(t_wing)
            add a,a
            ld hl,t_warm
            add a,(hl)
            add a,a
            ld e,a
            ld d,0
            ld hl,WHERE
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            ld b,(hl)
            inc hl
            ld a,(t_place)
            ld e,a
            add a,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            add hl,de
            ld a,b
            ret
; Text A of those at HL, in row C
show:       call nth
            push hl
            ld a,c
            call at
            ld hl,11
            add hl,de
            ex de,hl
            pop hl
            jp print
; Row A -> DE.  Keeps BC, HL
at:         push hl
            ld l,a                  ; six rows each: x 192
            ld h,0
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,BUF+7*32+1
            add hl,de
            ex de,hl
            pop hl
            ret
; The Ath of the texts at HL -> HL.  Keeps BC
nth:        or a
            ret z
            push bc
            ld b,a
.l:         ld a,(hl)
            inc hl
            inc a
            jr nz,.l
            djnz .l
            pop bc
            ret
; The number A at DE, one figure or two
figure:     ld c,-1
.t:         inc c
            sub 10
            jr nc,.t
            add a,10
            push af
            ld a,c
            or a
            call nz,glyph
            pop af
            jp glyph
TROWS        equ 8
KEPT:       dw t_mode,t_wing,t_warm,t_place,t_level,t_arm,t_pow,t_safe
            include "../build/test.inc"
testend:
