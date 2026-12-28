; =====================================================================
;  The film player: one clip with sound, straight off the card.  FOX FORCE FIVE's (VZANITY's kernel), stripped to what we need.
;  The title's overlay loads this at $8000 and the kernel (tools/kernel.py: 25 pictures a second, two bytes for the speaker in every
;  TV line, 31,000 a second) at KERN_ORG, over the game; the engine at $4000 stays.  At the end, or when fire is pressed, it goes to
;  the engine's (resume), which fetches the game again.  (fclip) = which clip; (fret) = 1 it has ended, 2 fire.
;  $D000 the file's pieces, as the player wants them   $E000 a clip's first picture's top   buffers up to $FFFB; so the engine's own
;  list of the pieces ($F800) waits in BUF meanwhile
; =====================================================================
LATCH       equ $6800
LATCHFF     equ $68FF           ; the same latch, and E = $FF clocks the card
SPI         equ $39
SPICS       equ $38
EXT         equ $D000           ; the file's pieces: dw unit, dd sector
IM2TAB      equ $7C00           ; 257 x $7D
IM2VEC      equ $7D7D
VARS        equ $7B88
STACK       equ $7FF0
SAVED       equ $6000           ; (BUF)
EXTS        equ $F800
PRE         equ $E000
            org $8000
            jp start
            jp cend                 ; $8003: a clip's last packet comes here
start:      di
            ld sp,STACK
            xor a                   ; the speaker at rest
            ld (rel),a
            ld (fire),a
            ld hl,EXTS
            ld de,SAVED
            ld bc,2048
            ldir
            ld a,(joyok)
            or a
            jr nz,.joy
            ld a,$C9                ; RET
            ld (cjoy),a
            ld (cjoy2),a
.joy:       ld a,(r_sdhc)
            ld (sdhc),a
            ; ---- the pieces of the file, in 4K units as the engine has them (2K ones would end at 128 MB)
            ld hl,SAVED
            ld de,EXT
.ext:       ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld a,b
            cp $FF                  ; (the end mark, $FFFF)
            jr nc,.exd
            ex de,hl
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
            jp nz,finish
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
            ; ---- the clip
            ld a,(fclip)
            cp NTITLE               ; one of the title's?
            ld hl,skips
            ld (kcall+1),hl
            jr nc,.key
            ld hl,controls
            ld (kcall+1),hl
            ld hl,krow+1
            ld (hl),$E5
            ld hl,kmask+1
            ld (hl),$1B
.key:       ld l,a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld de,CLIPS             ; the same films three times over: for the speaker, for the cassette socket, for both
            add hl,de
            ld de,NCLIPS*3
            ld a,(s_out)
            cp $21
            jr z,.way
            add hl,de
            cp $06
            jr z,.way
            add hl,de
.way:
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            ex de,hl
            call seek
            ld hl,PRE               ; its first picture's top rows
            ld b,3
            call load_run
            ld hl,PRE
            ld de,ABASE
            ld bc,1408
            ldir
            ld hl,(left)            ; it goes on in the file's next piece?
            ld a,h
            or l
            jr nz,.in
            call stop
            ld hl,(curext)
            ld de,6
            add hl,de
            call run_start
.in:        call token
            jp c,cend
            ld hl,KERN_ORG
            ld (nextk),hl
            call notfs
            jp arm

notfs:      ld a,(LATCH)            ; the interrupt line stays low for all of field sync
            rlca
            jr nc,notfs
            ret

; ---------------------------------------------------------------- what the kernel jumps to at its end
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
kcall:      call controls           ; 17 + at most 123: E = fire held
            ld hl,rel               ; 10  it counts once it has been let go
            ld a,e                  ; 4
            cpl                     ; 4
            or (hl)                 ; 7
            ld (hl),a               ; 7
            and e                   ; 4
            and 16                  ; 7
            jr z,arm                ; 12
            ld (fire),a
            jr cend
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
KTAIL_T     equ 420                 ; the longest way through, to the HALT (counted: 385)
            jr $
; every field begins here
irq:        ld hl,(nextk)
            jp (hl)

; E = 16: fire (SPACE, RETURN, or joystick 1: port $2E only, for $2C shows both buttons as one).  While the title's films run also N, S, 1, 2, 3: three rows of
; keys are looked at in one go, and (ktitle) has put $E5 and $1B here (which take the full stop, the comma and a few others too: no matter)
controls:   ld e,0                  ; 7
krow:       ld a,($68EF)            ; 13
            cpl                     ; 4
kmask:      and 16                  ; 7
            jr z,cret               ; 12
            ld e,16
cret:       ld a,($68BF)            ; 13
            bit 2,a                 ; 8
            jr nz,cjoy              ; 12
            ld e,16
cjoy:       in a,($2E)              ; 11  (becomes RET when there is no interface)
            cpl                     ; 4
            and 16                  ; 7
            or e                    ; 4
            ld e,a                  ; 4
            ret                     ; 10
; The same for the films in the game itself: RETURN, or joystick 1's second button (port $2D).  Not fire: who sails has it held down, and lets go of it
; and presses it again without a thought, and so would never see the island come nearer
skips:      ld e,0                  ; 7     (all of it 92 at most: less than (controls))
            ld a,($68BF)            ; 13
            bit 2,a                 ; 8
            jr nz,cjoy2             ; 12
            ld e,16
cjoy2:      in a,($2D)              ; 11  (becomes RET when there is no interface)
            cpl                     ; 4
            and 16                  ; 7
            or e                    ; 4
            ld e,a                  ; 4
            ret                     ; 10
; Which of them was it?  -> C = 2 fire, 3 N, 4 S, 5 1, 6 2, 7 3, 8 D with CTRL held down
which:      ld c,2
            ld a,($68EF)
            rra
            jr c,.s
            ld c,3
.s:         ld a,($68FD)
            and 2
            jr nz,.d
            ld c,4
.d:         ld a,($68FD)
            and 8+4                 ; (D alone is a key like any other)
            jr nz,.n
            ld c,8
.n:         ld a,($68F7)
            bit 4,a
            jr nz,.n2
            ld c,5
.n2:        bit 1,a
            jr nz,.n3
            ld c,6
.n3:        bit 3,a
            ret nz
            ld c,7
            ret
byn         db 2

; ---------------------------------------------------------------- it is over, or fire, or the card has gone
cend:       ld sp,STACK
            call which
            ld a,c
            ld (byn),a
            call stop
finish:     di
            im 1
            ld a,(LATCH)
            ld hl,SAVED             ; the engine's list of the pieces
            ld de,EXTS
            ld bc,2048
            ldir
            ld hl,EXTS
            ld (r_last),hl
            ld a,(fire)
            or a
            ld a,1
            jr z,.e
            ld a,(byn)
.e:         ld (fret),a
            jp resume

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
            jp c,cend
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
seek:       ld b,a                  ; unit = sector / 8
            ld a,l
            and 7
            ld (subsec),a
            srl b
            rr h
            rr l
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
.found:     ld (into),hl            ; HL = units into the piece
            pop hl
            jr run_at
; HL = extent: read on from its first sector
run_start:  ld de,0
            ld (into),de
            xor a
            ld (subsec),a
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
            ld de,(into)            ; and from here on
            or a
            sbc hl,de
            ld a,h
            cp $1E
            jr nc,.last
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(subsec)
            ld e,a
            ld d,0
            or a
            sbc hl,de
            jr .len
.last:      ld hl,$F000             ; (more than 8,000,000 bytes or the last piece: no need to count)
.len:       ld (left),hl
            ld hl,(into)            ; times eight, 24 bits: the file is longer than 32 MB
            xor a
            add hl,hl
            rla
            add hl,hl
            rla
            add hl,hl
            rla
            ld d,a
            ld a,(subsec)
            or l
            ld l,a
            ld bc,(lba)
            add hl,bc
            ld (lba),hl
            ld hl,(lba+2)
            ld e,d
            ld d,0
            adc hl,de
            ld (lba+2),hl
            call fix_lba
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
            jp c,cend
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

; Reading the SD card and following a file through the FAT: from V-Max (stream.asm).
; one byte from the card -> A
spi_in:     ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            in a,(SPI)
            ret

; Wait for the start-of-data mark.  C = timed out (about 1 s).
token:      ld hl,0
.l:         call spi_in
            cp $FE
            ret z
            dec hl
            ld a,h
            or l
            jr nz,.l
            scf
            ret

; End a multi-block read and wait until the card is ready.
stop:       ld hl,0
            ld (lba),hl
            ld (lba+2),hl
            ld a,$4C                ; CMD12
            call send
            ld b,10                 ; a stray byte, then the reply
.r:         call spi_in
            djnz .r
            ld hl,$C000
.busy:      call spi_in
            inc a
            ret z
            inc hl
            ld a,h
            or l
            jr nz,.busy
            ret

; Command A with (lba): deselect, clock, select as the DOS does, then send.
command:    push af
            ld a,1
            out (SPICS),a
            ld a,$FF
            out (SPI),a
            nop
            ld a,3
            out (SPICS),a
            pop af
send:       out (SPI),a
            nop
            ld a,(lba+3)
            out (SPI),a
            nop
            ld a,(lba+2)
            out (SPI),a
            nop
            ld a,(lba+1)
            out (SPI),a
            nop
            ld a,(lba)
            out (SPI),a
            nop
            ld a,1
            out (SPI),a
            nop
            ret

; byte-addressed cards want the sector number times 512
fix_lba:    ld a,(sdhc)
            or a
            ret nz
            ld hl,(lba)
            ld a,(lba+2)
            ld d,a
            ld a,h                  ; lba << 8
            ld e,a
            ld a,l
            add a,a
            ld h,a                  ; then << 1
            ld l,0
            rl e
            rl d
            ld (lba),hl
            ld (lba+2),de
            ret

crc:        ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            out (SPI),a
            nop
            nop
            nop
            ret
            include "../build/clips.inc"
            assert $ <= KERN_ORG
; ---------------------------------------------------------------- variables (where the engine's loader has its own: all but r_last can go)
lba         equ VARS
sdhc        equ VARS+4
extend      equ VARS+6
left        equ VARS+8              ; sectors left in this piece of the file, from the packet's start
curext      equ VARS+10
into        equ VARS+12
nextk       equ VARS+14
savek       equ VARS+16
retadr      equ VARS+18
stalls      equ VARS+20
jsec        equ VARS+22
subsec      equ VARS+23
rel         equ VARS+24
fire        equ VARS+25
