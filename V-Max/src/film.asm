; The films between the title pages: streamed pictures with sound, 25 a second, 31,000 samples a second.
; One unit of VMAX0.DAT, loaded to $D800 over the sprites.  The kernel (tools/kernel.py, made for VZANITY and
; Wyrmhold) goes from $9C00 to here, over the game's own copying code: crew.asm puts all that back afterwards.
; A film: 3 sectors with its first picture's top 44 rows, then 7 sectors a picture.  Every key ends it.
LATCHFF     equ $68FF               ; the same latch, and E = $FF clocks the card
IM2TAB      equ $DE00               ; 257 x $DD
IM2VEC      equ $DDDD
FSTACK      equ IM2VEC
            org FILMORG
            jp film_start           ; A = which
            jp film_end             ; a film's last picture goes here
films:      include "../build/films.inc"

film_start: ld l,a
            ld h,0
            add hl,hl
            ld de,films
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de                 ; its first unit
            ld de,2                 ; ---- the kernel
            call seek
            ld hl,KERN_ORG
            ld b,KERN_SECS
            call load_run
            call stop
            ld hl,KERN_ORG          ; loaded right?
            ld bc,KERN_SECS*512
            ld de,0
.sum:       ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.sum
            ld hl,KERN_SUM
            or a
            sbc hl,de
            pop de
            ret nz                  ; no film, then
            ld (savedsp),sp
            push de
            ; ---- interrupts: only used to wake the HALT at field sync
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
            pop de
            call seek
            ld hl,FILM_ABASE-128    ; the first picture's top rows, after 128 spare bytes
            ld b,3
            call load_run
            ld hl,(left)            ; the film goes on in the file's next piece?
            ld a,h
            or l
            jr nz,.in
            call stop
            call run_next
.in:        call token
            jr c,film_end
            ld hl,KERN_ORG
            ld (nextk),hl
            call notfs
            jp arm

notfs:      ld a,(LATCH)            ; the interrupt line stays low for all of field sync
            rlca
            jr nc,notfs
            ret

; What the kernel jumps to at a picture's end.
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
            ld a,($6800)            ; any key at all
            or $C0
            inc a
            jr nz,film_end
            in a,($2E)              ; or joystick 1's fire
            cpl
            ld hl,joyok             ; 16, or 0 with no joystick interface
            and (hl)
            jr nz,film_end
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
KTAIL_T     equ 330                 ; the longest way through, to the HALT (counted: 301)
            jr $
irq:        ld hl,(nextk)
            jp (hl)

film_end:   di
            ld sp,(savedsp)
            im 1
            call stop
            ld a,(spk)
            ld (LATCH),a
            ret

; ---------------------------------------------------------------- the card was late, or the file goes on elsewhere
; Called with B = sectors done in this picture.  Comes back at a fixed time after a field sync,
; so the kernel goes on exactly in step: the picture and the sound stand still for a field or two.
slow:       pop hl
            ld (retadr),hl
            ld a,b
            ld (jsec),a
            ld a,ixl
            or a
            jr nz,.wait
            call stop
            call run_next
            ld a,(jsec)             ; "left" counts from the picture's start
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
.wait:      call token
            jr c,film_end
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
; Start reading at unit DE of the file.
seek:       ld hl,(extend)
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
            add hl,hl               ; sectors into the piece
            ld (into),hl
            pop hl
            jr run_at
; on from the first sector of the next piece
run_next:   ld hl,(curext)
            ld de,6
            add hl,de
            ld de,0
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
.last:      ld hl,$F000             ; (more than 8,000,000 bytes, or the last piece: no need to count)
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
            jp command

; B sectors to HL
load_run:   push bc
            push hl
            ld hl,(left)            ; this piece of the file used up?
            ld a,h
            or l
            jr nz,.in
            call stop
            call run_next
            ld hl,(left)
.in:        dec hl
            ld (left),hl
            call token              ; (a failure shows in the sum)
            pop hl
            ld bc,512
.b:         ld a,$FF
            out (SPI),a
            nop
            nop
            nop
            nop
            in a,(SPI)
            ld (hl),a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.b
            call crc
            pop bc
            djnz load_run
            ret

left:       dw 0                    ; sectors left in this piece of the file, from the picture's start
curext:     dw 0
into:       dw 0
nextk:      dw 0
savek:      dw 0
retadr:     dw 0
savedsp:    dw 0
jsec:       db 0
filmend:
            assert filmend <= FSTACK-40
