; =====================================================================
;  card.asm - the high scores on the SD card: XIBSCORE.DAT, one sector
;  that is already there and is only ever written over in place, and only
;  if it starts with our mark.  The card's directory and FAT aren't touched.
;  Everything here must sit below $9000, which no bank switch moves.
;
;  The game's pictures cover the DOS's work area ($F000-$FFFF), so a copy
;  of that, and of the BASIC variables, is put in the other upper bank at
;  the start, and the DOS runs from there (port $37 bit 2).
; =====================================================================
DOS_KEEP    equ $E000               ; upper bank 1: the BASIC variables
GAME_KEEP   equ $E400               ; ... and the game's while the DOS runs
LOW_LEN     equ $400                ; $7800-$7BFF
UPPER1      equ 4

; dos_keep: at the start, just after loading.  Stack below $9000.
dos_keep:
            ld a,MAP_GAME|UPPER1
            out ($37),a
            ld hl,$7800
            ld de,DOS_KEEP
            ld bc,LOW_LEN
            ldir
            ld hl,$F000             ; a page at a time by way of $7C00
.p:         ld a,MAP_GAME
            out ($37),a
            push hl
            ld de,$7C00
            ld bc,256
            ldir
            ld a,MAP_GAME|UPPER1
            out ($37),a
            pop de
            ld hl,$7C00
            ld bc,256
            ldir
            ex de,hl
            ld a,h
            or a
            jr nz,.p
            ld a,MAP_GAME
            out ($37),a
            ret

; hs_save: the tables to the card.  Carry = it couldn't.
hs_save:
            di
            ld (card_sp),sp
            ld a,MAP_GAME|UPPER1
            out ($37),a
            ld hl,$7800
            ld de,GAME_KEEP
            ld bc,LOW_LEN
            ldir
            ld hl,DOS_KEEP
            ld de,$7800
            ld bc,LOW_LEN
            ldir
            ld sp,$F800
            ld a,(dos_map)
            or UPPER1
            out ($37),a
            call card_find
            jr c,.out
            ld hl,($568C)           ; the DOS's sector writer, where VZDOS 2.32
            ld de,$327D             ;  has it?  (LD A,L / LD ($FA26),A)
            or a
            sbc hl,de
            jr nz,.bad
            ld hl,($568E)
            ld de,$FA26
            or a
            sbc hl,de
            jr nz,.bad
            call hs_sum
            ld (hs_check),a
            ld hl,hs_tab
            ld de,$F808
            ld bc,HS_LEN+1
            ldir
            ld hl,($FB06)           ; the sector just read
            ld a,($FB08)
            ld e,a
            call $568C
            di
            call card_find          ; read it back
            jr c,.out
            ld hl,$F808
            ld de,hs_tab
            ld b,HS_LEN+1
.v:         ld a,(de)
            cp (hl)
            jr nz,.bad
            inc hl
            inc de
            djnz .v
            or a
            jr .out
.bad:       scf
.out:       sbc a,a
            ld (card_res),a
            ld a,MAP_GAME|UPPER1
            out ($37),a
            ld hl,$7800
            ld de,DOS_KEEP
            ld bc,LOW_LEN
            ldir
            ld hl,GAME_KEEP
            ld de,$7800
            ld bc,LOW_LEN
            ldir
            ld a,MAP_GAME
            out ($37),a
            ld sp,(card_sp)
            ld a,(latch_sh)
            ld (LATCH),a
            ld a,(card_res)
            rrca
            ret

; hs_load: at the start, with the DOS still in its own place
hs_load:
            ld a,(dos_map)
            out ($37),a
            call card_find
            jr c,.done
            ld hl,$F808
            ld b,HS_LEN
            call hs_sum.at
            cp (hl)
            jr nz,.done
            ld hl,$F808
            ld de,hs_tab
            ld bc,HS_LEN
            ldir
.done:      ld a,MAP_GAME
            out ($37),a
            ret

; card_find: XIBSCORE.DAT's sector to $F800.  Carry = not there, or not ours
card_find:
            ld hl,$FFFF             ; forget the sector the DOS has in hand
            ld ($FB06),hl
            ld ($FB07),hl
            ld hl,$F800
            ld ($FB80),hl
            ld hl,score_name
            ld a,1
            call $5F00              ; open
            di
            ld a,($FB03)
            cp 1
            jr nz,.no
            ld a,($FB05)
            cp 1
            jr z,.no
            ld hl,$F800
            ld ($FB80),hl
            ld a,1
            call $5F03              ; read
            di
            ld hl,$F800
            ld de,score_mark
            ld b,8
.c:         ld a,(de)
            cp (hl)
            jr nz,.no
            inc hl
            inc de
            djnz .c
            or a
            ret
.no:        scf
            ret

; hs_sum: A = checksum of hs_tab (.at: of B bytes at HL; leaves HL after them)
hs_sum:     ld hl,hs_tab
            ld b,HS_LEN
.at:        ld a,$5A
.l:         rlca
            xor (hl)
            inc hl
            djnz .l
            ret

score_mark: db "XIBHIGH1"
score_name: db '"XIBSCORE"',0
dos_map:    db 1
card_sp:    dw 0
card_res:   db 0
            include "../build/gen/scoredef.asm"     ; hs_tab, as it comes
hs_check:   db 0
            assert $ <= $9000
