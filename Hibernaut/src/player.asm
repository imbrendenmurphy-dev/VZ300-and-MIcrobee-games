; =====================================================================
;  The films: intro, title, story, how to play, menu, waking.  Picture 128 x 64, 25 a second, and with it real sound off the card, 31,000
;  speaker levels a second, and a colour set for every row.
;  FOX FORCE FIVE's cycle-exact kernel (tools/kernel.py: proven on a real VZ300) and the player of WAR IS ARRIVE.
;  Runs at BUF.  The kernel takes $8000-$BFFF and its buffer lies over the overlay: films.asm in the engine loads the game again afterwards.
; =====================================================================
            include "../build/film.inc"
BUF         equ $6000
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
KERN        equ $8000
KERNN       equ 8                   ; 2K units; the last two bytes are its sum
ABASE       equ $F070               ; its buffer: $EDA8-$F5EF
IM2TAB      equ $F600
IM2VEC      equ $F5F5
FSTACK      equ $67F0
LATCHFF     equ $68FF               ; the latch again; E = $FF clocks the card.  For the cassette socket alone D is $69: see kload
            org BUF
; from clip A on: title and opening go round until somebody presses fire
film_start: ld (clip),a
            ld sp,FSTACK
            call kload
            ld a,(clip)
; ---------------------------------------------------------------- start clip A
goclip:     di
            ld sp,FSTACK
            ld (clip),a
            ld hl,dlast
            ld (hl),$FF
            ld l,a                  ; its first picture's top rows
            ld h,0
            ld de,LEADU             ; (a unit each)
            add hl,de
            xor a
            ld (rel),a
            ld (stalls),a
            call r_unit
            ld a,$52                ; CMD18
            call r_command
            ld de,ABASE
            ld b,3
.s:         push bc
            call r_sector
            pop bc
            call c,dead
            djnz .s
            call r_stop
            ld hl,IM2TAB            ; interrupts only ever wake the HALT at field sync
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
            ld a,(clip)
            ld e,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,CLIPS
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld a,(hl)
            ex de,hl
            call run_at
            call r_token
            call c,dead
            ld hl,KERN
            ld (nextk),hl
            call notfs
            jp arm
; The kernel for (outp).  There are three on the card, alike but for the one instruction before every latch write: AND C (C = $39) lets the speaker's bits through,
; OR D (D = $69) keeps the speaker's still and lets the cassette socket's through, NOP both
kload:      ld a,(outp)
            dec a
            ld a,$68
            jr nz,.d
            inc a
.d:         ld (armd+2),a
            ld (slowd+2),a
            ld b,5
.k:         push bc
            ld a,(outp)
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,KERNU
            add hl,de
            xor a
            ld de,KERN
            ld b,KERNN
            call r_load
            call nc,ksum
            pop bc
            ret z
            djnz .k
            jp dead
notfs:      ld a,(LATCH)            ; the interrupt line stays low for all of field sync
            rlca
            jr nc,notfs
            ret

; ---------------------------------------------------------------- what the kernel jumps to at its end
; HL = the start of its buffer (the next kernel's address), BC = its sectors, SP = FSTACK
ktail:      ld a,(hl)               ; 7
            ld (nextk),a            ; 13
            inc hl                  ; 6
            ld a,(hl)               ; 7
            ld (nextk+1),a          ; 13
            ld hl,(left)            ; 16
            or a                    ; 4
            sbc hl,bc               ; 15
            ld (left),hl            ; 16
            ld a,(clip)             ; 13
            cp C_MENU               ; 7
            jr z,.menu              ; 12
            cp C_OUT0               ; 7
            jr nc,.outs             ; 12
            cp C_TITLE              ; 7
            jr z,.title             ; 12
            call fire               ; 17
            jp nz,fired             ; 10
.on:        ld hl,(pkt)             ; 16
            inc hl                  ; 6
            ld (pkt),hl             ; 16
            jp arm                  ; 10
; the title: T or down leads to the sound screens
.title:     call fire               ; 17
            jp nz,fired             ; 10
            ld e,0                  ; 7
            ld a,($68FE)            ; 13    T
            bit 0,a                 ; 8
            jr z,.t1                ; 12
            ld a,($68FD)            ; 13    A
            bit 4,a                 ; 8
            jr z,.t1                ; 12
            ld a,(joyok)            ; 13
            or a                    ; 4
            jr z,.t2                ; 12
            in a,($2C)              ; 11
            bit 1,a                 ; 8
            jr nz,.t2               ; 12
.t1:        inc e                   ; 4
.t2:        call newly              ; 17
            jr z,.on                ; 12
            jp sound
; a sound screen: fire in one picture, left and right in the next
.outs:      ld hl,turn              ; 10
            inc (hl)                ; 11
            bit 0,(hl)              ; 12
            jr z,.lr                ; 12
            call fire               ; 17
            jp nz,fired             ; 10
            jr .on                  ; 12
.lr:        ld e,0                  ; 7
            ld a,($68EF)            ; 13
            bit 5,a                 ; 8     M
            jr nz,.l1               ; 7
            set 0,e                 ; 8
.l1:        bit 3,a                 ; 8     ,
            jr nz,.l2               ; 7
            set 1,e                 ; 8
.l2:        ld a,(joyok)            ; 13
            or a                    ; 4
            jr z,.l3                ; 7
            in a,($2C)              ; 11
            cpl                     ; 4
            rrca                    ; 4
            rrca                    ; 4
            and 3                   ; 7
            or e                    ; 4
            ld e,a                  ; 4
.l3:        call newly              ; 17
            jr z,.on                ; 12
            jp other
; the menu: fire in one picture, up and down in the next, and the mark in the top rows of the picture to come, which lie ready at ABASE
.menu:      ld hl,turn              ; 10
            inc (hl)                ; 11
            bit 0,(hl)              ; 12
            jr z,.dir               ; 12
            call fire               ; 17
            jp nz,fired             ; 10
            jr .mark                ; 12
.dir:       ld e,0                  ; 7
            ld a,($68FE)            ; 13    Q
            bit 4,a                 ; 8
            jr nz,.d1               ; 7
            set 0,e                 ; 8
.d1:        ld a,($68FD)            ; 13    A
            bit 4,a                 ; 8
            jr nz,.d2               ; 7
            set 1,e                 ; 8
.d2:        ld a,(joyok)            ; 13
            or a                    ; 4
            jr z,.d3                ; 7
            in a,($2C)              ; 11
            cpl                     ; 4
            and 3                   ; 7
            or e                    ; 4
            ld e,a                  ; 4
.d3:        call newly              ; 17
            jr z,.mark              ; 7
            ld a,(choice)           ; 13
            xor 1                   ; 7
            ld (choice),a           ; 13
.mark:      ld a,(choice)           ; 13
            or a                    ; 4
            ld hl,ABASE+MARK0       ; 10
            jr z,.m                 ; 7
            ld hl,ABASE+MARK1       ; 10
.m:         ld de,32                ; 10
            ld (hl),$EA             ; 10
            add hl,de               ; 11
            ld (hl),$FA             ; 10
            add hl,de               ; 11
            ld (hl),$FE             ; 10
            add hl,de               ; 11
            ld (hl),$FF             ; 10
            add hl,de               ; 11
            ld (hl),$FE             ; 10
            add hl,de               ; 11
            ld (hl),$FA             ; 10
            add hl,de               ; 11
            ld (hl),$EA             ; 10
            jp .on                  ; 12
arm:        ld hl,(left)            ; 16    how many sector ends until this piece of the file ends
            ld a,h                  ; 4
            or a                    ; 4
            ld a,l                  ; 4
            jr z,.s                 ; 7
            ld a,128                ; 7
.s:         ld ixl,a                ; 8
armd:       ld de,LATCHFF           ; 10
            ld c,SPI                ; 7
            ei                      ; 4
            halt                    ; 4
KTAIL_T     equ 800                 ; (counted: 790 at the longest, in the menu)
            jr $
; Which of the bits E are new?  -> A, NZ
newly:      ld hl,dlast             ; 10
            ld a,(hl)               ; 7
            ld (hl),e               ; 7
            cpl                     ; 4
            and e                   ; 4
            ret                     ; 10
; NZ = fire (SPACE, RETURN, S, either button) has been pressed, after it had been let go.  Uses A, E, HL
fire:
            ld e,0                  ; 7     fire?  SPACE, RETURN or joystick 1
            ld a,($68EF)            ; 13
            bit 4,a                 ; 8
            jr nz,.k1               ; 7
            set 4,e                 ; 8
.k1:        ld a,($68BF)            ; 13
            bit 2,a                 ; 8
            jr nz,.k2               ; 7
            set 4,e                 ; 8
.k2:        ld a,($68FD)            ; 13
            bit 1,a                 ; 8
            jr nz,.k4               ; 7
            set 4,e                 ; 8
.k4:        ld a,(joyok)            ; 13
            or a                    ; 4
            jr z,.k3                ; 7
            in a,($2C)              ; 11
            cpl                     ; 4
            or e                    ; 4
            ld e,a                  ; 4
            in a,($2E)              ; 11
            cpl                     ; 4
            or e                    ; 4
            ld e,a                  ; 4
.k3:        ld hl,rel               ; 10    it counts once it has been let go
            ld a,e                  ; 4
            cpl                     ; 4
            or (hl)                 ; 7
            ld (hl),a               ; 7
            and e                   ; 4
            and 16                  ; 7
            ret                     ; 10
irq:        ld hl,(nextk)           ; 16
            jp (hl)                 ; 4

; ---------------------------------------------------------------- where to go from here
; the sound screens: one film for each output, and it is heard there
sound:      ld sp,FSTACK
            call r_stop
            xor a
            ld (loops),a
            ld a,(outp)
            add a,C_OUT0
            jp goclip
; bit 0 of A: the one before, else the next
other:      ld sp,FSTACK
            push af
            call r_stop
            pop af
            rra
            ld a,(outp)
            jr nc,.r
            inc a
.r:         inc a
            cp 3
            jr c,.ok
            sub 3
.ok:        ld (outp),a
            call kload
            jr sound
fired:      ld sp,FSTACK
            call r_stop
            ld a,(clip)
            cp C_OUT0
            jr nc,.kept
            cp C_WAKE
            jr z,.new
            cp C_MENU
            jr z,.menu
            cp C_TITLE
            ld a,C_TITLE
            jp nz,goclip            ; from everything else to the title
            xor a
            ld (choice),a
            ld (loops),a
            dec a
            ld (dlast),a
            ld a,(filmsv)           ; is there a game to go on with?
            or a
            ld a,C_MENU
            jp nz,goclip
.wake:      ld a,C_WAKE
            jp goclip
.menu:      ld a,(choice)
            or a
            jr nz,.wake
            ld a,1                  ; go on
            jr leave
.kept:      ld a,3                  ; that output it is: the engine writes it down, and comes back to the title
            jr leave
.new:       ld a,2                  ; a new game
; back to the game: A = what for
leave:      di
            im 1
            ld sp,FSTACK
            ld (filmres),a
            ld a,C_TITLE            ; next time the title comes first
            ld (filmat),a
            jp films_back
; a clip's last picture leads here
cend:       ld sp,FSTACK
            call r_stop
            ld a,(clip)
            cp C_OUT0
            jr nc,.outs
            cp C_WAKE
            jp z,fired.new
            cp C_MENU
            jr z,.menu
            cp C_TITLE
            ld a,C_TITLE
            jp nz,goclip
            ld hl,round             ; after the title: the story, how it is played, the intro
            inc (hl)
            ld a,(hl)
            ld e,C_STORY
            dec a
            jr z,.e
            ld e,C_HOW
            dec a
            jr z,.e
            ld (hl),a
            ld (hl),0
            ld e,C_INTRO
.e:         ld a,e
            jp goclip
.outs:      ld hl,loops             ; over and over, but not for ever
            inc (hl)
            ld a,(hl)
            cp 6
            jr nc,fired.kept
            ld a,(clip)
            jp goclip
.menu:      ld hl,loops             ; a minute, and nobody has chosen
            inc (hl)
            ld a,(hl)
            cp 4
            ld a,C_MENU
            jp c,goclip
            ld a,C_TITLE
            jp goclip

; ---------------------------------------------------------------- the card was late, or the file goes on elsewhere
; Called with B = sectors done in this packet.  Comes back at a fixed time after a field sync, so that the kernel goes on exactly in step:
; the picture and the sound stand still for a field or two.
slow:       pop hl
            ld (retadr),hl
            ld a,b
            ld (jsec),a
            ld a,ixl
            or a
            jr nz,.late
            call r_stop
            ld hl,(nextblk)         ; the next piece
            xor a
            add hl,hl
            rla
            add hl,hl
            rla
            add hl,hl
            rla
            call run_at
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
            ld a,l
            cp 100
            jr z,giveup             ; a card that is late all the time
.wait:      call r_token
            call c,dead
            ld hl,(nextk)
            ld (savek),hl
            ld hl,.sync
            ld (nextk),hl
            call notfs
            ei
            halt
.sync:      ld hl,(savek)           ; 16
            ld (nextk),hl           ; 16
slowd:      ld de,LATCHFF           ; 10
            ld c,SPI                ; 7
            ld hl,(retadr)          ; 16
            jp (hl)                 ; 4
SLOW_X      equ 69

; the title is then the old one, drawn by the engine
giveup:     ld sp,FSTACK
            call r_stop
            ld a,1
            ld (nofilm),a
            ld a,(clip)
            cp C_WAKE
            jp z,fired.new
            xor a
            jp leave

; Start reading at sector A:HL of the file; (left) = sectors in this piece from there, (nextblk) = where the next one begins
run_at:     call r_sec
            ld hl,(r_last)
            ld bc,6
            add hl,bc
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (nextblk),de
            ld hl,(r_sect)
            ld a,(r_sect+2)
            ld b,3
.sh:        srl a
            rr h
            rr l
            djnz .sh
            ex de,hl
            or a
            sbc hl,de               ; 4K blocks from here on
            ld a,h
            cp $1E
            jr c,.few
            ld hl,$F000             ; more than any film is long
            jr .len
.few:       add hl,hl
            add hl,hl
            add hl,hl
            ld a,(r_sub)
            ld e,a
            ld d,0
            or a
            sbc hl,de
.len:       ld (left),hl
            ld a,$52
            jp r_command
; Z = the kernel came well: every 16th byte
ksum:       ld hl,KERN
            ld de,0
.l:         ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            ld a,l
            add a,16
            ld l,a
            jr nc,.l
            inc h
            ld a,h
            cp HIGH(KERN)+KERNN*8
            jr nz,.l
            ld hl,(KERN+KERNN*2048-2)
            or a
            sbc hl,de
            ret
CLIPS:
            include "../build/clips.inc"
clip:       db 0
choice:     db 0                    ; the menu: 0 go on, 1 a new game
dlast:      db 0
turn:       db 0
loops:      db 0
round:      db 0
rel:        db 0
jsec:       db 0
pkt:        dw 0                    ; pictures shown
stalls:     dw 0
left:       dw 0                    ; sectors left in this piece of the file, from the packet's start
nextblk:    dw 0
nextk:      dw 0
savek:      dw 0
retadr:     dw 0
playerend:
            assert playerend <= FSTACK-32
phase:      dw phase
