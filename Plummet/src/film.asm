; =====================================================================
;  PLUMMET's title: a film with real sound (picture 25 a second, sound 31,000 steps a second), played by FOX FORCE FIVE's player
;  (WYRMHOLD's, VZANITY's), cut down to one clip.  front.asm (film) loads this and its kernel, and gets A back at film_done:
;  0 it ran to its end, 1 fire, 2 the S key.  The streaming, the card and the file code are unchanged.
;  The kernel's times are exact: see tools/kernel.py before touching ktail, irq or slow.
; =====================================================================
LATCH       equ $6800
LATCHFF     equ $68FF           ; the same latch, and E = $FF clocks the card
SPI         equ $39
SPICS       equ $38
EXT         equ $D000           ; the file's pieces on the card: dw unit, dd sector (after the kernel, before the buffers)
MAXEXT      equ 600             ; 3600 bytes: $D000-$DE10
PRE         equ $DE80           ; the first picture's top rows, on their way to ABASE (3 sectors)
IM2TAB      equ $7C00           ; 257 x $7D
IM2VEC      equ $7D7D
VARS        equ $7B88
STACK       equ $7F80           ; below the game's own, which is still in use
EXTS        equ $E800

            org $8000
            jp start
            jp cend                 ; $8003: the film's last packet comes here

start:      di
            ld sp,STACK
            ld hl,VARS
            ld de,VARS+1
            ld bc,63
            xor a
            ld (hl),a
            ldir
            ld a,(joyok)
            or a
            jr nz,.joy
            ld a,$C9                ; RET
            ld (controls.k6),a
.joy:       ld a,(r_sdhc)
            ld (sdhc),a
            ; ---- the pieces of the file that hold film: its first 32 MB, in 2K units
            ld hl,EXTS
            ld de,EXT
.ext:       ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld a,b
            cp $20                  ; 8192 blocks
            jr nc,.exd
            ex de,hl
            sla c
            rl b
            ld (hl),c
            inc hl
            ld (hl),b
            inc hl
            ex de,hl
            ld bc,4
            ldir
            jr .ext
.exd:       ld (extend),de
            ld hl,KERN_ORG          ; loaded right?
            ld bc,KERN_SECS*512
            call sum
            ld hl,KERN_SUM
            or a
            sbc hl,de
            jp nz,dead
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
            ld hl,0
            ld (stalls),hl
            ld a,(clip)
            or a
            call z,windows          ; the best times' cells: the title film leaves them alone
            xor a
            ld (rel),a
            ld a,(clip)             ; its first sector in the file
            or a
            ld hl,FILMSEC
            jr z,.sec
            dec a
            ld hl,GUIDESEC
            jr z,.sec
            ld hl,QUIETSEC
.sec:       xor a
            call seek
            jp c,dead
            ld hl,PRE               ; the first picture's top rows
            ld b,3
            call load_run
            ld hl,PRE
            ld de,ABASE
            ld bc,1408
            ldir
            ld hl,(left)            ; the film goes on in the file's next piece?
            ld a,h
            or l
            jr nz,.in
            call stop
            ld hl,(curext)
            ld de,6
            add hl,de
            call run_start
.in:        ld a,(clip)
            or a
            call z,film_table       ; front.asm writes the best times
            call token
            jp c,dead
            ld hl,KERN_ORG
            ld (nextk),hl
            call notfs
            jp arm

notfs:      ld a,(LATCH)            ; the interrupt line stays low for all of field sync
            rlca
            jr nc,notfs
            ret

; ---------------------------------------------------------------- what every kernel jumps to at its end
; HL = the start of its buffer (the next kernel's address), BC = its sectors, SP = STACK
ktail:      ld a,(hl)
            ld (nextk),a
            inc hl
            ld a,(hl)
            ld (nextk+1),a
            ld hl,(left)
            or a
            sbc hl,bc
            ld (left),hl
            call controls           ; E = held
            ld hl,rel               ; it counts once it has been let go: nobody skips the title by still firing
            ld a,e
            cpl
            or (hl)
            ld (hl),a
            and e
            jr z,arm
            ld (action),a
            jp moved
arm:        ld hl,(left)            ; how many sector ends until this piece of the file ends
            ld a,h
            or a
            ld a,l
            jr z,.s
            ld a,128
.s:         ld ixl,a
            ld de,LATCHFF
            ld c,SPI
            ei
            halt
KTAIL_T     equ 640                 ; more than the longest way through, to the HALT
            jr $
irq:        ld hl,(nextk)           ; 16
            jp (hl)                 ; 4

; the windows at TABR (build.py): for every word of them, where the kernel says where to copy it to.  Now it copies elsewhere
windows:    ld ix,(TABR)
            ld hl,TABR+2
.r:         inc hl
            ld a,(hl)
            inc hl
            or a
            ret z
            ld b,(hl)               ; words x rows
            inc hl
            ld c,(hl)
            inc hl
            push hl
.row:       push bc
.w:         ld l,(ix+0)
            ld h,(ix+1)
            inc ix
            inc ix
            ld (hl),LOW(DUMMY)
            inc hl
            ld (hl),HIGH(DUMMY)
            djnz .w
            pop bc
            dec c
            jr nz,.row
            pop hl
            jr .r

controls:   ld e,0                  ; 1 fire, 2 the S key
            ld a,($68EF)
            bit 4,a                 ;     SPACE
            jr nz,.k3
            set 0,e
.k3:        ld a,($68FD)
            bit 1,a                 ;     S
            jr nz,.k5
            set 1,e
.k5:        ld a,($68BF)
            bit 2,a                 ;     RETURN
            jr nz,.k6
            set 0,e
.k6:        in a,($2E)              ; joystick 1's button (active low; becomes RET when there is no interface)
            bit 4,a
            ret nz
            set 0,e
            ret

moved:      ld sp,STACK             ; at once
            call stop
            ld a,(action)
            rra
            ld a,1
            jr c,done
            inc a
done:       di
            im 1
            jp film_done
cend:       ld sp,STACK
            call stop
            xor a
            jr done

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
            jp c,dead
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
            jp c,dead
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

            include "pprim.asm"

            include "../build/windows.inc"
            assert $ <= KERN_ORG

; ---------------------------------------------------------------- variables
lba         equ VARS+4
sdhc        equ VARS+8
extend      equ VARS+12
left        equ VARS+46
curext      equ VARS+48
into        equ VARS+50
nextk       equ VARS+52
savek       equ VARS+54
retadr      equ VARS+56
stalls      equ VARS+58
jsec        equ VARS+60
subsec      equ VARS+61
rel         equ $7DA0
action      equ $7DA1
DUMMY       equ $7FFC
