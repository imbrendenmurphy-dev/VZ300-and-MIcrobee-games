; Miss Tansy's three lessons
wave1:      ld hl,W1
            jr wave
wave2:      ld hl,W2
            jr wave
wave3:      ld hl,W3
wave:       ld ix,ent
            ld b,(hl)               ; so many: into places that are free
            inc hl
.l:         push bc
.f:         ld a,(ix+0)
            or a
            jr z,.here
            ld bc,ENTN
            add ix,bc
            jr .f
.here:      ld a,(hl)
            ld (ix+0),a
            inc hl
            ld a,(hl)
            ld (ix+1),a
            ld (ix+6),a
            inc hl
            ld a,(hl)
            ld (ix+2),a
            ld (ix+7),a
            inc hl
            ld (ix+4),40
            ld (ix+5),0
            ld (ix+8),1
            pop bc
            djnz .l
            jp keep
W1:         db 3,T_CRAB,118,128,T_CRAB,164,128,T_CRAB,140,142
W2:         db 4,T_GULL,112,120,T_GULL,170,120,T_GULL,124,142,T_GULL,158,142
W3:         db 7,T_CRAB,112,124,T_CRAB,170,124,T_GULL,140,146,T_CRAB,126,142,T_CRAB,156,142,T_GULL,110,110,T_GULL,172,110
