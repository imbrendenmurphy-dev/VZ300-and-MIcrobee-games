; =====================================================================
;  Another three boats; the film when the one at the end falls; what is hidden, and the whales' road
; =====================================================================
;  ================================================================ no boats left: another three?  From the mile's beginning, or from the one at its end if it was reached.  The score begins anew; the log gets the best stretch
gameover:   ld hl,pan_fight
            ld a,(boss)
            dec a
            cp 3
            jr c,.t
            ld hl,pan_cont
.t:         push af
            call panel_text
            pop af
            jr c,.f
            ld a,(mile)
            inc a
            ld (panwant+19),a
.f:         xor a
            ld (flash),a
            ld (cinef),a
            ld a,$30
            ld (okeys),a
            ld hl,C_CONT
            ld de,C_CONTN
            call cine
            jr nc,.no
            ld a,(pressed)
            bit 5,a
            jr z,.yes
.no:        ld hl,panwant
            ld b,32
.bl:        ld (hl),G_SP
            inc hl
            djnz .bl
            ld a,1
            ld (pannew),a
            ld hl,C_OVER
            ld de,C_OVERN
            call cine
flown:      call keep_best
            call log_enter
            ld hl,lnew
            ld a,(hl)
            ld (hl),0
            or a
            call nz,sv_save
            jp title
gameover.yes:
            call keep_best
            ld a,(boss)
            ld b,a
            ld a,(mile)
            ld c,a
            push bc
            ld hl,(came)            ; (and sunk)
            push hl
            call clear
            pop hl
            ld (came),hl
            pop bc
            ld a,b
            ld (boss),a
            ld a,c
            ld (mile),a
            ld a,1
            ld (again),a
            ld a,F_START
            call sfx
            jp start_on
; the higher of (score) and (best) -> both
keep_best:  ld hl,best
            ld de,score
            ld b,3
            or a
.c:         ld a,(de)
            ld c,a
            ld a,(hl)
            sbc a,c
            inc hl
            inc de
            djnz .c
            ld hl,score
            ld de,best
            jr c,.put               ; (the score is higher)
            ex de,hl
.put:       ld bc,3
            ldir
            ret
; when a flight begins: what whoever has found all six lanterns has; and the second three boats
carry:      ld a,(lights)
            cp 63
            jr nz,.no
            ld a,1
            ld (drone),a
.no:        ld hl,again
            ld a,(hl)
            or a
            ret z
            ld (hl),0
            ld a,2
            ld (wpn),a
            ld a,(boss)
            or a
            ret z
            call mile_at            ; back to the first form of the one at the end
            inc hl
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld b,(hl)
            ex de,hl
            ld de,-LOOPN
.l:         add hl,de
            djnz .l
            ld (cu),hl
            ld a,1
            ld (boss),a
            jp boss_hp
; ================================================================ the one at the end has fallen: a film with real sound, if the card can.  Then the last pictures of open water, and the count
fallen:     ld a,(rmode)
            cp 2
            ret nc
            call queue
            xor a
            ld (cinef),a
            ld (flash),a
            ld (quake),a
            ld (bhit),a
            ld a,$20                ; (whoever is still firing does not want to miss it: only the sonar key goes on)
            ld (okeys),a
            ld hl,C_GONE1
            ld de,C_GONE1N
            ld a,(mile)
            ld b,a
            or a
            jr z,.go
.l:         add hl,de
            djnz .l
.go:        call cine
            ld a,$30
            ld (okeys),a
            call gamepart
            call twice
            ld a,(mile)
            add a,a
            ld e,a
            ld d,0
            ld hl,XEND
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (cu),de
            ld a,1
            ld (dirty),a
            ret
;  ================================================================ $CC00 to $CFFF, where the films' sound was, as a game wants it
gamepart:   xor a
            ld hl,R_GAMEP
            call read_unit
            jr c,gamepart
            ld hl,BUF
            ld de,GAMEP
            ld a,16
.l:         cp 8                    ; (four of them belong to tall.asm, and the last four are the creatures' voices)
            jr nz,.l0
            ld de,TALLP
.l0:        cp 4
            jr nz,.l1
            ld de,VOX
.l1:        ld bc,128
            ldir
            push af
            call tickcode
            pop af
            dec a
            jr nz,.l
.two:       push de                 ; and the rest of voice.asm
            ld hl,R_GAMEP+1
            call read_unit
            pop de
            jr c,.two
            ld hl,BUF
            ld bc,256
            ldir
            ret
; ---------------------------------------------------------------- the deep game: quicker shots, fewer pods, the ones at the end half as tough again
; A = what the one at the end can take -> A, and (hpsh): the panel has room for 14 pips
boss_deep:  ld b,a
            ld a,(deep)
            or a
            ld a,b
            jr z,.sh
            srl a
            add a,b
.sh:        ld b,1
            cp 29
            jr c,.put
            inc b
            cp 57
            jr c,.put
            inc b
.put:       ld (bosshp),a
            ld a,b
            ld (hpsh),a
            ret
; Pod E is due.  NZ = not in this game: every other one; but one for the gun always comes
pod_deep:   ld a,e
            dec a
            ret z
            ld a,(deep)
            ld hl,podn
            xor (hl)
            ld (hl),a
            ret
