; Small SD launcher at the standard machine-code load address. Each game
; sector has 496 payload bytes, destination address and mapper selection.
        device noslot64k
        org $7b00
boot:
        di
        im 1
        ld sp,$f800
        ld hl,$5fff
        ld b,(hl)
        ld a,b
        cpl
        ld (hl),a
        ld a,(hl)
        xor b
        ld (hl),b
        and 1
        ld ($7cff),a
        ld hl,$f800
        ld ($fb80),hl
        ld hl,filename
        ld a,1
        call $5f00
        di
        ld a,($fb03)
        cp 1
        jp nz,failed
        ld a,($fb05)
        cp 1
        jp z,failed
        ld hl,segments
        ld (cursor),hl
        ld hl,$5f03
        ld (.readop+1),hl
        xor a
        ld (sector_no),a
.segment:
        ld hl,(cursor)
        ld a,(hl)
        or a
        jp z,.launch
        ld (mapper),a
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (destination),de
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (remaining),de
        inc hl
        ld (cursor),hl
.sector:
        ld hl,$f800
        ld ($fb80),hl
        ld a,1
.readop: call $5f03
        di
        ld hl,$5f09
        ld (.readop+1),hl
        ld hl,$f800
        ld de,$7200
        ld bc,512
        ldir
        ld hl,($7200)
        ld de,$4741
        or a
        sbc hl,de
        jp nz,failed
        ld a,(sector_no)
        ld hl,$7202
        cp (hl)
        jp nz,failed
        inc a
        ld (sector_no),a
        ld hl,(remaining)
        ld bc,496
        or a
        sbc hl,bc
        jr nc,.length
        add hl,bc
        ld b,h
        ld c,l
        ld hl,0
.length:ld (remaining),hl
        push bc
        ld hl,$7204
        ld d,0
.sum:   ld a,(hl)
        add a,d
        ld d,a
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,.sum
        ld a,($7203)
        cp d
        pop bc
        jp nz,failed
        ld hl,$7204
        ld de,(destination)
        ld a,(mapper)
        out ($37),a
        ldir
        ld (destination),de
        ld a,($7cff)
        out ($37),a
        ld hl,(remaining)
        ld a,h
        or l
        jp nz,.sector
        jp .segment
.launch:ld a,7
        out ($37),a
        jp $7d00
failed: xor a
        ld ($6800),a
        ld de,$7000
        ld hl,errmsg
.msg:   ld a,(hl)
        or a
        jr z,.stop
        and 63
        ld (de),a
        inc de
        inc hl
        jr .msg
.stop:  jr .stop
cursor: dw 0
destination: dw 0
remaining: dw 0
mapper: db 0
sector_no: db 0
segments: include "../build/segments.inc"
filename: db '"ARGDATA"',0
errmsg: db "CHECK ARGDATA.DAT ON SD",0
        assert $ < $7cff
        savebin "../build/boot.bin",boot,$-boot

