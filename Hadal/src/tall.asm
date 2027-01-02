; =====================================================================
;  Places two screens high (0.14).  At $E100, fetched with hidden.asm whenever a game goes on; a film with sound has its tables there.
;  Such a picture is two units: rows 0 to 55, what belongs to it, rows 56 to 111, the same once more.  The camera (cam) is the row at the top of the screen.
;  From a multiple of 16 rows (or 56) the screen and what belongs to it are four sectors one after the other, as for any other picture; in between it is five,
;  so the camera comes to rest there.  Everything that moves is kept in rows of the place; only drawing takes the camera off.
; =====================================================================
; The camera's step for the coming picture, from where we are in this one; then that picture is asked for
ask_t:      ld a,(talln)
            or a
            ld hl,cnext
            jr nz,.cam
            ld (hl),a
            ld (ctgt),a
            jr ask_2
.cam:       ld c,(hl)
            ld a,(ctgt)
            ld e,a
            ld a,(py)
            sub c
            cp 15                   ; near the top: on to the next place of rest above
            jr nc,.nu
            ld a,c
            or a
            jr z,.t
            dec a
            and $F0
            jr .t
.nu:        cp 32                   ; near the bottom: below
            jr c,.lim
            ld a,c
            and $F0
            add a,16
            cp 56
            jr c,.t
            ld a,56
.t:         ld e,a
.lim:       ld a,(M_WEAK+1)         ; how high and how low it may be here comes with the picture
            cp e
            jr c,.l1
            ld e,a
.l1:        ld a,(M_WEAK+2)
            cp e
            jr nc,.l2
            ld e,a
.l2:        ld a,e
            ld (ctgt),a
            cp c
            jr z,.same
            dec c
            dec c
            jr c,.same
            ld a,c
            add a,4
            ld c,a
.same:      ld (hl),c
            ld hl,py                ; we stay in the picture
            ld a,(hl)
            cp c
            jr nc,.c1
            ld (hl),c
.c1:        ld a,c
            add a,46
            cp (hl)
            jr nc,ask_2
            ld (hl),a
ask_2:      ld hl,(cu)
            ld de,0-T0
            add hl,de
            ld de,TN
            or a
            sbc hl,de
            jr nc,.flat
            ld de,TALLU/2+TN
            add hl,de
            xor a
            add hl,hl               ; eight sectors a picture
            rla
            add hl,hl
            rla
            add hl,hl
            rla
            ld b,a
            ld a,(cnext)
            cp 56                   ; (the lowest begins with the lower half)
            jr nz,.k
            ld a,64
.k:         rrca
            rrca
            rrca
            rrca
            and 15
            ld e,a
            ld d,0
            add hl,de
            ld a,1
            ld (tallq),a
            ld a,b
            adc a,d
            jp read_begin
.flat:      xor a
            ld (cnext),a
            ld (tallq),a
            jp ask
; The picture itself
get_t:      ld a,(tallq)
            ld (talln),a
            or a
            jr nz,.tall
            call get
            ld a,(cam)
            or a
            jr z,.set
            call nobody             ; the tall place is behind us: its last screen is now all there is
            xor a
            ld (pod),a
            ld (hid),a
            ld a,(cam)
            ld c,a
            ld hl,py
            ld a,(hl)
            sub c
            ld (hl),a
            ld hl,trail+1
            ld b,16
.tr:        ld a,(hl)
            sub c
            jr nc,.t1
            xor a
.t1:        ld (hl),a
            inc hl
            inc hl
            djnz .tr
            xor a
            ld (cam),a
.set:       ld a,(cam)              ; for those who cannot look it up
            ld (sprite.cam+1),a
            ld a,(talln)
            or a
            ld hl,$87FE             ; AND $FE / ADD A,A: two rows a line of what is solid
            ld a,48
            jr z,.s1
            ld hl,$00FC             ; AND $FC / NOP: four
            ld a,104
.s1:        ld (solidat.m+1),hl
            ld (move.ym+1),a
            ret
.bad:       pop bc
            ld hl,errors
            inc (hl)
            call read_stop
            call ask_2
.tall:      ld a,(cnext)
            ld (cam),a
            ld c,a
            rrca
            rrca
            rrca
            and $1E
            ld (tpage),a
            ld b,4
            ld a,c
            cp 56                   ; at rest: the screen as it comes, with one page of the other kind
            ld a,8
            jr z,.r
            ld a,c
            and 15
            jr nz,.five
            ld a,(tpage)
            cpl
            add a,9                 ; (that is 8 less the first page)
.r:         ld (tleft),a
            ld a,(bufhi)
            ld (tdest),a
.q:         push bc
            call token
            jr c,.bad
            call tickcode
            call .rest
            call .rest
            call crc
            pop bc
            djnz .q
            jr .set
.five:      inc b
.s:         push bc
            call token
            jr c,.bad
            call tickcode
            call .page
            call .page
            call crc
            pop bc
            djnz .s
            jp .set
.rest:      ld hl,tleft
            dec (hl)
            ld h,HIGH(META)
            jr z,.rl
            ld a,(tdest)
            ld h,a
            inc a
            ld (tdest),a
.rl:        ld l,0
            jr .go
; Eight rows, or what belongs to the picture (pages 7 and 15)
.page:      ld hl,tpage
            ld a,(hl)
            inc (hl)
            ld hl,META
            cp 7
            jr z,.go
            jr c,.low
            cp 15
            jr z,.go
            dec a
.low:       add a,a
            add a,a
            add a,a
            ld hl,cam
            sub (hl)
            add a,7                 ; (rows -7 to 55 are at least partly in the picture)
            cp 63
            jr nc,.waste
            sub 7
            ld l,0
            sra a
            rr l
            sra a
            rr l
            sra a
            rr l
            ld h,a
            ld a,(bufhi)
            add a,h
            ld h,a
            jr .go
.waste:     ld hl,BUFS-256
.go:        ld a,(rparts)
            srl a
            ld b,a
.part:      push bc
            ld bc,SPI
            ld a,$FF
            call GENREAD
            call pollfs
            pop bc
            djnz .part
            ret
; for voice.asm and hidden.asm: where the sub is as it is shot out, and left of which cell it is still inside
            include "../build/out.inc"
