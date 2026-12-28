; =====================================================================
;  What only one place wants: 4K at PACK (land.asm: loadpack).  Built once for every place, out of tools/areas.py (build/pack.inc)
; =====================================================================
            include "../build/land.equ"
            org PACK
            include "../build/pack.inc"
; what a chest or somebody may want done that no rule can do
makenight:  ld hl,1
            ld a,l
            ld (s_night),a
            ld a,h
            ld (s_time),a
none:       ret
; the hook: a post about in line with us, in reach, and with ground before it?  Z = yes: L, H = the post (first asked for the panel, then by SPACE)
posted:     ld a,F_HOOK
            call flagat
            and (hl)
            jp z,.none
            ld hl,ent               ; a crab or a gull within reach of the blade?  Then SPACE is for that
            ld b,ENTS
.f:         ld a,(hl)
            sub T_CRAB
            cp 2
            jr nc,.nf
            push hl
            inc hl
            ld a,(hx)
            sub (hl)
            call abs
            cp 26
            jr nc,.far
            inc hl
            ld a,(hy)
            sub (hl)
            call abs
            cp 18
.far:       pop hl
            jp c,.none
.nf:        ld de,ENTN
            add hl,de
            djnz .f
            ld ix,ent
            ld b,ENTS
.l:         push bc
            ld a,(ix+0)
            cp T_POST
            jr nz,.no
            ld a,(ix+1)
            ld hl,hx+0
            sub (hl)
            ld c,a                  ; C, D = to the right, below
            ld a,(ix+2)
            ld hl,hy+0
            sub (hl)
            ld d,a
            ld a,(way)
            cp 2
            jr nc,.side
            or a
            ld a,d
            jr z,.dn
            neg
.dn:        cp 12
            jr c,.no
            cp 70
            jr nc,.no
            ld a,c
            add a,14                ; (one need not stand quite in line)
            cp 29
            jr nc,.no
            jr .go
.side:      ld a,c
            jr nz,.rt
            neg
.rt:        cp 16
            jr c,.no
            cp 96
            jr nc,.no
            ld a,d
            add a,14
            cp 29
            jr nc,.no
.go:        ld c,(ix+1)             ; and is there ground where it would put us?  (land.asm: pulled)
            ld b,(ix+2)
            ld a,(way)
            cp 2
            jr nc,.lr
            or a
            ld a,-7
            jr z,.ud
            ld a,7
.ud:        add a,b
            ld b,a
            jr .st
.lr:        ld a,12
            jr z,.l12
            ld a,-12
.l12:       add a,c
            ld c,a
.st:        call standable
            jr nz,.no
            pop bc
            ld l,(ix+1)
            ld h,(ix+2)
            xor a
            ret
.no:        ld de,ENTN
            add ix,de
            pop bc
            dec b
            jp nz,.l
.none:      or 1
            ret
            include "../../src/waves.asm"
ECHO:       include "../build/echo.inc"
packend:
            assert $ <= PACK+PACKN*512
