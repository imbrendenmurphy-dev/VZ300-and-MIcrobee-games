; it is dark: only what is near us is to be seen
k_over:     ld a,(s_tide)
            or a
            ret nz
            ld a,F_LANTERN
            call flagat
            and (hl)
            ld hl,DARK0
            jr z,.t
            ld hl,DARK1
.t:         ld (.tab+1),hl
            ld a,(camy)
            ld c,a
            ld a,(hy)
            sub 6
            sub c
            ld (.mid+1),a
            ld a,(camx)
            ld c,a
            ld a,(hx)
            sub c
            rrca
            rrca
            and 31
            ld c,a                  ; C = our cell
            ld hl,BUF
            ld b,0                  ; B = row
.row:       ld a,b
.mid:       sub 0
            jr nc,.a
            neg
.a:         cp 28
            jr nc,.black
            push hl
            ld e,a
            ld d,0
.tab:       ld hl,0
            add hl,de
            ld a,(hl)
            pop hl
            or a
            jr z,.black
            ld d,a
            ld a,c                  ; left of it
            sub d
            jr c,.r
            jr z,.r
            ld e,a
            push hl
.l1:        ld (hl),$AA
            inc hl
            dec e
            jr nz,.l1
            pop hl
.r:         ld a,c
            add a,d
            cp 31
            jr nc,.next
            inc a
            push hl
            ld e,a
            add a,l
            ld l,a
            ld a,32
            sub e
.r1:        ld (hl),$AA
            inc l
            dec a
            jr nz,.r1
            pop hl
            jr .next
.black:     ld de,32
            add hl,de
            ld (savesp),sp
            ld sp,hl
            ld de,$AAAA
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            push de
            ld sp,(savesp)
            jr .n2
.next:      ld de,32
            add hl,de
.n2:        ld a,b
            and 7
            call z,pollkeep
            inc b
            ld a,b
            cp VROWS
            jr c,.row
            ret
