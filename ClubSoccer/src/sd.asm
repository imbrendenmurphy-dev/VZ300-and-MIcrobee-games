; ---------------------------------------------------------------------------
; Loading SOCDATA.DAT from the SD card at start-up, through the BennVenn DOS
; ($5F00 open, $5F03 the first sector, $5F09 the next; Argosy's pattern).
; Each 512-byte sector: "SB", its number, a checksum, then 496 bytes for the
; segments listed in segs.inc (mapper value, where, how long).  A sector
; lands in $F800, goes through $7200 (video RAM, off the text screen), and
; is copied home with the segment's bank mapped.
; ---------------------------------------------------------------------------
SD_BUF  equ $F800
BOUNCE  equ $7200

sd_load:
        im 1
        ld hl,$5FFF             ; DOS RAM at $4000, or the ROM? (to go back to)
        ld b,(hl)
        ld a,b
        cpl
        ld (hl),a
        ld a,(hl)
        xor b
        ld (hl),b
        and 1
        ld (sd_map),a
        ld hl,sd_loading
        call sd_say
        ld hl,SD_BUF
        ld ($FB80),hl
        ld hl,sd_name
        ld a,1
        call $5F00
        di
        ld a,($FB03)
        cp 1
        jp nz,sd_fail
        ld a,($FB05)
        cp 1
        jp z,sd_fail
        ld hl,segs
        ld (sd_cur),hl
        ld hl,$5F03
        ld (.rd+1),hl
        xor a
        ld (sd_sec),a
.seg:   ld hl,(sd_cur)
        ld a,(hl)
        or a
        ret z
        ld (sd_mapw),a
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (sd_dst),de
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (sd_left),de
        inc hl
        ld (sd_cur),hl
.sec:   ld hl,SD_BUF
        ld ($FB80),hl
        ld a,1
.rd:    call $5F03
        di
        ld hl,$5F09
        ld (.rd+1),hl
        ld hl,SD_BUF
        ld de,BOUNCE
        ld bc,512
        ldir
        ld hl,(BOUNCE)
        ld de,$4253             ; "SB"
        or a
        sbc hl,de
        jp nz,sd_fail
        ld a,(sd_sec)
        ld hl,BOUNCE+2
        cp (hl)
        jp nz,sd_fail
        inc a
        ld (sd_sec),a
        ld hl,(sd_left)
        ld bc,496
        or a
        sbc hl,bc
        jr nc,.len
        add hl,bc
        ld b,h
        ld c,l
        ld hl,0
.len:   ld (sd_left),hl
        push bc
        ld hl,BOUNCE+4
        ld d,0
.sum:   ld a,(hl)
        add a,d
        ld d,a
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,.sum
        ld a,(BOUNCE+3)
        cp d
        pop bc
        jp nz,sd_fail
        ld hl,BOUNCE+4
        ld de,(sd_dst)
        ld a,(sd_mapw)
        out (MAPPER),a
        ldir
        ld (sd_dst),de
        ld a,(sd_map)
        out (MAPPER),a
        ld hl,(sd_left)
        ld a,h
        or l
        jp nz,.sec
        jp .seg

sd_fail:
        ld hl,sd_check
        call sd_say
.stop:  jr .stop

; a line in the middle of the text screen
sd_say: xor a
        ld (LATCH),a
        push hl
        ld hl,$7000
        ld de,$7001
        ld bc,511
        ld (hl),32
        ldir
        pop hl
        ld de,$7000+7*32+4
.c:     ld a,(hl)
        or a
        ret z
        and 63
        ld (de),a
        inc hl
        inc de
        jr .c

sd_name:    db '"SOCDATA"',0
sd_loading: db "LOADING SOCDATA.DAT",0
sd_check:   db "CHECK SOCDATA.DAT ON SD",0
segs:       include "../build/segs.inc"
sd_cur:     dw 0
sd_dst:     dw 0
sd_left:    dw 0
sd_map:     db 0
sd_mapw:    db 0
sd_sec:     db 0
