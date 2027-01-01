; THE MINE: three targets open the shaft; in the shaft there is dynamite: 20 seconds of blasting, everything x 3, and the cart is worth the jackpot
newt:       ld hl,$0101
            ld (ONOFF+ID_DOOR),hl
            ld (ONOFF+ID_D2),hl
            xor a
            ld (bank),a
            ld (more),a
            ret
tick:       ld a,(frz)              ; while there is blasting, dust comes down
            cp 1
            sbc a,a
            inc a
            add a,a
            add a,a
            ld (fxwind),a
            ld a,(px+1)             ; the post between the flippers: once a ball, from the plunger's lane on
            cp 18
            jr c,.more
            ld a,1
            ld (ONOFF+ID_POST),a
.more:      ld hl,more              ; the blasting lasts 30 seconds: 20 is all that fits in (frz), so at first it does not go down
            ld a,(hl)
            or a
            jr z,.bank
            ld a,(frz)
            cp 250
            jr nc,.bank
            inc a
            ld (frz),a
            dec (hl)
.bank:      ld hl,bank              ; the targets stand up again after a while, but not under the ball
            ld a,(hl)
            or a
            jr z,.shaft
            dec (hl)
            jr nz,.shaft
            inc (hl)
            ld a,(px+1)
            cp 11
            jr c,.stand
            ld a,(py+1)
            sub 16
            cp 4
            jr c,.shaft
.stand:     ld (hl),0
            ld hl,$0101
            ld (ONOFF+ID_D1),hl
            ld a,l
            ld (ONOFF+ID_D3),a
.shaft:     ld a,(ONOFF+ID_CART)    ; the blasting is over: no cart, but the shaft is still open
            or a
            ret z
            ld a,(frz)
            or a
            ret nz
            xor a
            ld (ONOFF+ID_CART),a
            ld a,2
            ld (ONOFF+ID_SHAFT),a
            ret
post:       ld hl,U_POST            ; up again, and a little to one side, for a flipper to take
            ld (vy),hl
            ld a,r
            ld c,a
            and 3
            add a,3
            bit 2,c
            jr z,.p
            neg
.p:         ld h,a
            ld l,0
            ld (vx),hl
            ld a,1
            call sfx
            ld hl,s_post
            ld a,25
            jp say
bar:        cp ID_POST
            jr z,post
            ld a,5
            call sfx
            ld bc,$0201
            call score
            ld hl,ONOFF+ID_D1
            ld a,(hl)
            inc hl
            or (hl)
            inc hl
            or (hl)
            ret nz
            ld a,60
            ld (bank),a
            ld bc,$0205
            call score
            ld a,(ONOFF+ID_DOOR)
            or a
            ld hl,s_bank
            ld a,40
            jp z,say
            xor a
            ld (ONOFF+ID_DOOR),a
            ld a,2
            ld (ONOFF+ID_SHAFT),a
            ld hl,s_open
            jp opendoor
cup:        ld hl,-U_CUP            ; out of the shaft again, down the table
            ld (vy),hl
            ld bc,$0101
            call score
            ld a,250
            ld (frz),a
            ld a,125
            ld (more),a
            xor a
            ld (ONOFF+ID_SHAFT),a
            ld a,2
            ld (ONOFF+ID_CART),a
            ld hl,SHAFTU            ; down the shaft, bang, and up again
            ld b,NSHAFTU
            ld de,26*256+16
            ld a,SND_RIDE
            call moment
            ld hl,s_blast
            ld a,60
            jp say
ramp:       ld a,(ONOFF+ID_CART)
            or a
            jp nz,jackpot
            ld bc,$0202
            jp score
obj:
mag:        ret
goal:       ld a,(ONOFF+ID_CART)
            or a
            ld hl,s_cart
            ret nz
            ld a,(ONOFF+ID_DOOR)
            or a
            ld hl,s_shaft
            ret z
            ld hl,s_goal
            ret
bank:       db 0
more:       db 0
s_goal:     txt "HIT 3 TARGETS"
s_shaft:    txt "INTO THE SHAFT!"
s_cart:     txt "RIDE THE CART!"
s_open:     txt "THE SHAFT IS OPEN"
s_blast:    txt "BLASTING: ALL X 3"
s_bank:     txt "TARGETS: 5,000"
s_post:     txt "SAVED BY THE POST"
