; =====================================================================
;  VZANITY - a demo played straight off the SD card.
;  VZ300 / VZ200 + BennVenn 128K SD loader.             VIBED BY BPM 2026
;
;  This is only the part that finds the file, loads the kernels and deals
;  with a late card.  The kernels (made by tools/kernel.py) do the show:
;  every byte of the stream is clocked in at a fixed T-state, and two a
;  line go straight to the latch at $6800: colours, mode and sound.
; =====================================================================
VRAM        equ $7000
LATCH       equ $6800
LATCHFF     equ $68FF           ; the same latch, and E = $FF clocks the card
SPI         equ $39
SPICS       equ $38
DOS_OPEN    equ $5F00
DOS_FIRST   equ $5F03
DOS_BUFPTR  equ $FB80
DOS_STAT1   equ $FB03
DOS_STAT2   equ $FB05
DOS_LBA     equ $FB06
DOSBUF      equ $F800

EXT         equ $7800           ; the file's pieces on the card: dw unit, dd sector
MAXEXT      equ 149
IM2TAB      equ $7C00           ; 257 x $7D
IM2VEC      equ $7D7D
VARS        equ $7B88
STACK       equ $7FF0
SECBUF      equ $F000           ; before the kernels are loaded
UNITS       equ NUNITS

            org $8000
            jp start
            jp finish               ; $8003: the stream's last packet comes here

start:      di
            ld sp,STACK
            xor a
            ld (LATCH),a
            ld hl,VARS
            ld de,VARS+1
            ld bc,63
            ld (hl),a
            ldir
            ld hl,EXT
            ld (extbase),hl
            call menu_page
            ld hl,s_load
            call say
            ; ---- the DOS only tells us where the file is
            ld hl,DOSBUF
            ld (DOS_BUFPTR),hl
            ld hl,s_file
            ld a,1
            call DOS_OPEN
            di
            ld a,(DOS_STAT1)
            cp 1
            jp nz,e_file
            ld a,(DOS_STAT2)
            cp 1
            jp z,e_file
            ld a,1
            call DOS_FIRST
            di
            ld sp,STACK
            ld hl,(DOS_LBA)
            ld (filelba),hl
            ld hl,(DOS_LBA+2)
            ld (filelba+2),hl
            call card_type
            jp c,e_card
            call find_extents
            jp c,e_frag
            ; ---- the DOS has done its work: its bank is ours now
            ld a,3
            out ($37),a
            ld hl,0
            xor a
            call seek
            jp c,e_card
            ld hl,SECBUF            ; the header: is this the right file?
            call load_sec
            ld hl,SECBUF
            ld de,s_magic
            ld b,8
.mag:       ld a,(de)
            cp (hl)
            jp nz,e_old
            inc hl
            inc de
            djnz .mag
            ld hl,SECBUF+16
            ld de,chapters
            ld bc,NCHAP*5
            ldir
            ld hl,KERN_ORG
            ld b,KERN_SECS
            call load_run
            ld hl,LOW_ORG
            ld b,LOW_SECS
            call load_run
            call stop
            ld hl,KERN_ORG          ; loaded right?
            ld bc,KERN_SECS*512
            call sum
            ld hl,KERN_SUM
            or a
            sbc hl,de
            jp nz,e_card
            ld hl,LOW_ORG
            ld bc,LOW_SECS*512
            call sum
            ld hl,LOW_SUM
            or a
            sbc hl,de
            jp nz,e_card
            ; ---- interrupts: only ever used to wake the HALT at field sync
            ld hl,IM2TAB
            ld de,IM2TAB+1
            ld bc,256
            ld (hl),HIGH(IM2VEC)
            ldir
            ld a,HIGH(IM2TAB)
            ld i,a
            im 2
            ld a,$C3
            ld (IM2VEC),a
            ld hl,irq
            ld (IM2VEC+1),hl

menu:       ld sp,STACK
            call menu_page
            ld hl,(stalls)
            ld a,h
            or l
            jr z,.ready
            ld hl,s_late
            call say
            ld hl,(stalls)
            ld de,VRAM+32*13+26
            call hex4
            jr .keys
.ready:     ld hl,s_ready
            call say
.keys:      ld a,(LATCH)            ; let go of everything first
            or $C0
            inc a
            jr nz,.keys
            call beat
            ld bc,1500              ; and play by itself after a while
.k:         call keynum
            cp $FF
            jr nz,.go
            call flash
            dec bc
            ld a,b
            or c
            jr nz,.k
            xor a
.go:        ld e,a                  ; chapter A
            add a,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,chapters
            add hl,de
            push hl
.rel:       ld a,(LATCH)
            or $C0
            inc a
            jr nz,.rel
            pop hl

; ---------------------------------------------------------------- start the show at chapter record HL
; a record: dw sector, db sector's top byte, dw the first kernel
play:       ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld (nextk),bc
            ex de,hl
            call seek
            jp c,e_card
            ld hl,0
            ld (stalls),hl
            ld hl,ABASE             ; nothing read ahead yet: black blocks
            ld de,ABASE+1
            ld bc,1407
            ld (hl),$80
            ldir
            ld hl,VRAM
            ld de,VRAM+1
            ld bc,2047
            ld (hl),$80
            ldir
            call token
            jp c,e_card
            xor a
            ld (LATCH),a
            call notfs
            jp arm

notfs:      ld a,(LATCH)            ; the interrupt line stays low for all of field sync
            rlca
            jr nc,notfs
            ret

; ---------------------------------------------------------------- what every kernel jumps to at its end
; HL = the start of its buffer (the next kernel's address), BC = its sectors, SP = STACK
ktail:      ld a,(hl)               ; 7
            ld (nextk),a            ; 13
            inc hl                  ; 6
            ld a,(hl)               ; 7
            ld (nextk+1),a          ; 13
            ld hl,(left)            ; 16
            or a                    ; 4
            sbc hl,bc               ; 15
            ld (left),hl            ; 16
            ld a,($6800)            ; 13  any key?
            or $C0                  ; 7
            inc a                   ; 4
            jp nz,keyhit            ; 10
arm:        ld hl,(left)            ; 16  how many sector ends until this piece of the file ends
            ld a,h                  ; 4
            or a                    ; 4
            ld a,l                  ; 4
            jr z,.s                 ; 12
            ld a,128                ;
.s:         ld ixl,a                ; 8
            ld de,LATCHFF           ; 10
            ld c,SPI                ; 7
            ei                      ; 4
            halt                    ; 4
KTAIL_T     equ 208
            jr $

irq:        ld hl,(nextk)
            jp (hl)

; ---------------------------------------------------------------- the card was late, or the file goes on elsewhere
; Called with B = sectors done in this packet.  Comes back at a fixed time after a field sync,
; so the kernel goes on exactly in step: the picture and the sound stand still for a field or two.
slow:       pop hl
            ld (retadr),hl
            ld a,b
            ld (jsec),a
            ld a,ixl
            or a
            jr nz,.late
            call stop
            ld hl,(curext)          ; the next piece
            ld de,6
            add hl,de
            call run_start
            ld a,(jsec)             ; "left" counts from the packet's start
            ld e,a
            ld d,0
            ld hl,(left)
            ld b,128
            ld a,h
            or a
            jr nz,.big
            ld a,l
            cp b
            jr nc,.big
            ld b,a
.big:       ld a,b
            ld ixl,a
            add hl,de
            ld (left),hl
            jr .wait
.late:      ld hl,(stalls)
            inc hl
            ld (stalls),hl
.wait:      call token
            jp c,e_lost
            ld hl,(nextk)
            ld (savek),hl
            ld hl,.sync
            ld (nextk),hl
            call notfs
            ei
            halt
.sync:      ld hl,(savek)           ; 16
            ld (nextk),hl           ; 16
            ld de,LATCHFF           ; 10
            ld c,SPI                ; 7
            ld hl,(retadr)          ; 16
            jp (hl)                 ; 4
SLOW_X      equ 69

keyhit:     call stop
            jp menu
finish:     ld sp,STACK
            call stop
            jp menu

; ---------------------------------------------------------------- reading
; Start reading at sector A:HL of the file.  C = it isn't there.
seek:       ld b,a                  ; unit = sector / 4
            ld a,l
            and 3
            ld (subsec),a
            srl b
            rr h
            rr l
            srl b
            rr h
            rr l
            ex de,hl                ; DE = unit
            ld hl,(extend)
.l:         ld bc,-6
            add hl,bc
            ld c,(hl)
            inc hl
            ld b,(hl)
            dec hl
            push hl
            ld h,d
            ld l,e
            or a
            sbc hl,bc
            jr nc,.found
            pop hl
            jr .l
.found:     add hl,hl
            add hl,hl
            ld a,(subsec)
            or l
            ld l,a                  ; HL = sectors into the piece
            ld (into),hl
            pop hl
            jr run_at
; HL = extent: read on from its first sector
run_start:  ld de,0
            ld (into),de
run_at:     ld (curext),hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld de,lba
            push bc
            ld bc,4
            ldir
            pop bc                  ; BC = its first unit, HL = the next one's record
            push hl
            ld de,(extend)
            or a
            sbc hl,de
            pop hl
            jr nc,.last
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            or a
            sbc hl,bc               ; units in it
            ld a,h
            cp $3F
            jr nc,.last
            add hl,hl
            add hl,hl
            ld de,(into)
            or a
            sbc hl,de
            jr .len
.last:      ld hl,$F000             ; (more than 8,000,000 bytes or the last piece: no need to count)
.len:       ld (left),hl
            ld hl,(lba)
            ld de,(into)
            add hl,de
            ld (lba),hl
            jr nc,.nc
            ld hl,(lba+2)
            inc hl
            ld (lba+2),hl
.nc:        call fix_lba
            ld a,$52                ; CMD18: read until told to stop
            call command
            or a
            ret

load_run:   push bc
            call load_sec
            pop bc
            djnz load_run
            ret
load_sec:   push hl
            ld hl,(left)            ; this piece of the file used up?
            ld a,h
            or l
            jr nz,.in
            call stop
            ld hl,(curext)
            ld de,6
            add hl,de
            call run_start
            ld hl,(left)
.in:        dec hl
            ld (left),hl
            call token
            jp c,e_card
            pop hl
            ld bc,512
.b:         call spi_in
            ld (hl),a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.b
            jp crc

sum:        ld de,0                 ; E = sum, D = sum of sums
.l:         ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            ret

            include "card.asm"

; ---------------------------------------------------------------- the menu
menu_page:  ld hl,page
            ld de,VRAM
            ld bc,512
            ldir
            xor a
            ld (LATCH),a
            ret
say:        ld de,VRAM+32*13        ; HL = 32 screen codes
            ld bc,32
            ldir
            ret
; the keys: SPACE = 0, 1-9 = chapters, $FF = nothing
keynum:     push bc
            ld hl,keytab
            ld b,10
            ld c,0
.l:         ld d,$68
            ld e,(hl)
            inc hl
            ld a,(de)
            and (hl)
            inc hl
            jr z,.hit
            inc c
            djnz .l
            ld c,$FF
.hit:       ld a,c
            pop bc
            cp NCHAP
            ret c
            ld a,$FF
            ret
; once a field, in the blanking: recolour some of the logo's blocks
flash:      push bc
            call notfs
.f:         ld a,(LATCH)
            rlca
            jr c,.f
            ld b,12
.n:         ld hl,(seed)
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,de
            ld de,$3619
            add hl,de
            ld (seed),hl
            ld a,h
            ld l,a
            rrca
            rrca
            and $70
            ld e,a
            ld h,HIGH(VRAM)
            ld a,(hl)
            or a
            jp p,.x
            and $0F
            jr z,.x
            or e
            or $80
            ld (hl),a
.x:         djnz .n
            pop bc
            ret
beat:       ld hl,300
.b:         ld a,$01
            ld (LATCH),a
            ld b,l
            djnz $
            ld a,$20
            ld (LATCH),a
            ld b,l
            djnz $
            dec l
            jr nz,.b
            xor a
            ld (LATCH),a
            ret

hex4:       ld a,h
            call .b
            ld a,l
.b:         push af
            rrca
            rrca
            rrca
            rrca
            call .n
            pop af
.n:         and 15
            add a,'0'
            cp '9'+1
            jr c,.d
            sub '9'                 ; A-F are screen codes 1-6
.d:         ld (de),a
            inc de
            ret

e_file:     ld hl,s_efile
            jr fatal
e_card:     ld hl,s_ecard
            jr fatal
e_frag:     ld hl,s_efrag
            jr fatal
e_old:      ld hl,s_eold
fatal:      ld sp,STACK
            push hl
            call menu_page
            pop hl
            call say
            jr $
e_lost:     ld sp,STACK             ; the card stopped answering in the middle
            call stop
            call menu_page
            ld hl,s_elost
            call say
            ld b,0
.w:         push bc
            ld bc,2000
.v:         dec bc
            ld a,b
            or c
            jr nz,.v
            pop bc
            djnz .w
            jp menu

s_file:     db 34,"VZANITY1",34,0
s_magic:    db "VZANITY",VERSION
keytab:     db $EF,$10, $F7,$10, $F7,$02, $F7,$08, $F7,$20, $F7,$01, $DF,$01, $DF,$20, $DF,$08, $DF,$02
            include "../build/text.inc"
pend_:
            assert $ <= KERN_ORG

; ---------------------------------------------------------------- variables
filelba     equ VARS
filelba2    equ VARS+2
lba         equ VARS+4
sdhc        equ VARS+8
extbase     equ VARS+10
extend      equ VARS+12
exlba       equ VARS+14
part        equ VARS+18
fat0        equ VARS+22
data0       equ VARS+26
upc         equ VARS+30
spclog      equ VARS+31
clus        equ VARS+32
nclus       equ VARS+36
fatsec      equ VARS+40
unit        equ VARS+44
left        equ VARS+46             ; sectors left in this piece of the file, from the packet's start
curext      equ VARS+48
into        equ VARS+50
nextk       equ VARS+52
savek       equ VARS+54
retadr      equ VARS+56
stalls      equ VARS+58
jsec        equ VARS+60
subsec      equ VARS+61
seed        equ VARS+62
chapters    equ $7D90               ; 10 x 5
