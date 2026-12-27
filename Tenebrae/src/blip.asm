; =====================================================================
;  Music while we play: blips, no longer than 11 ms each, in the time that is left over at the end of a picture (12 to 18 ms as a rule).  Nothing else is
;  done meanwhile, so they are clean, and a picture that is late only makes one shorter.  This lies in front of every tune on the card: the two
;  together are one sector, read to $7800 when we come to another place (set_song).  The time is counted in fields.
; =====================================================================
            include "../build/const.inc"
            include "../build/blip.inc"
            org $7800
            jp blseq
            jp blplay
time:       db 1
pos:        dw T_STEPS
; every picture: is there a step?  (blp): bits 0 to 4 which note, 5 the drum, 6 the hat, 7 our own footstep
blseq:      ld hl,nfields
            ld a,(time)
            sub (hl)
            ld (time),a
            dec a
            ret p
            ld hl,T_SPEED
            inc a
            add a,(hl)
            dec a
            jp p,.beat
            xor a                   ; (after a door, or words: no rush to catch up)
.beat:      inc a
            ld (time),a
            ld hl,(pos)
            ld a,(hl)
            inc hl
            rla
            jr nc,.k
            ld hl,T_STEPS
            ld a,(hl)
            inc hl
            rla
.k:         rra
            ld (pos),hl
            or a
            ret z
            ld hl,blp               ; (one that found no time gives way: two in one would be a wrong note; our footstep may stay)
            bit 7,(hl)
            jr z,.new
            or $80
.new:       ld (hl),a
            ret
; and play it, until the next sync at the latest
blplay:     ld hl,blp
            ld c,(hl)
            ld (hl),0
            exx
            ld a,b
            push hl
            push de
            push bc
            exx
            ld (rest+1),a
            ld (hrest+1),a
            ld (out+1),a
            bit 6,c
            jr z,bpnohat
            ld hl,$4100             ; (the engine itself makes a good hiss)
            ld b,60
bphat:       ld a,(hl)
            inc hl
            and $21
hrest:      xor 0
            ld (LATCH),a
            ld a,(LATCH)
            rla
            jp nc,out
            djnz bphat
bpnohat:    ld a,c
            and 31
            ld b,a
            jr z,bpw                 ; (no width: not heard)
            add a,a
            ld hl,T_NOTES-2
            add a,l
            ld l,a
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,(T_WIDTH)
bpw:         ld (wa+1),a
            ld hl,0
            exx
            ld hl,0
            exx
            xor a
            bit 5,c
            jr z,bpnodrum
            exx
            ld de,KICK
            exx
            ld a,128
            jr bpd
bpnodrum:    bit 7,c
            jr z,bpd
            exx
            ld de,STEP
            exx
            ld a,40
bpd:         ld (wb+1),a
            or b
            jp z,out
            ld c,9
env:        ld b,32
smp:        add hl,de
            ld a,h
wa:         cp 0
            sbc a,a
bpa:        and $20
            ld (mix+1),a
            exx
            add hl,de
            ld a,h
wb:         cp 0
            sbc a,a
bpb:        and 1
            exx
mix:        xor 0
rest:       xor 0
            ld (LATCH),a
            ld a,(LATCH)            ; the sync?
            rla
            jp nc,out
            djnz smp
            ld a,(wa+1)             ; thinner
            ld b,a
            srl b
            srl b
            srl b
            sub b
            ld (wa+1),a
            ld a,(wb+1)
            ld b,a
            srl b
            srl b
            sub b
            ld (wb+1),a
            push hl                 ; the note bends, as the tune says
            ld hl,(T_BEND)
            add hl,de
            ex de,hl
            pop hl
            exx                     ; the drum always does
            push hl
            ld h,d
            ld l,e
            srl d
            rr e
            srl d
            rr e
            srl d
            rr e
            or a
            sbc hl,de
            ex de,hl
            pop hl
            exx
            dec c
            jr nz,env
out:        ld a,0
            ld (LATCH),a
            exx
            pop bc
            pop de
            pop hl
            exx
            ret
KICK        equ 1100
STEP        equ 1500
            assert $ <= $7800 + TUNEAT
            assert bphat+3 == BP_M      ; (main.asm writes there where the sound goes: BP_ in tools/tunes.py)
            assert bpa+1 == BP_A
            assert bpb+1 == BP_B
