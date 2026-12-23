; =====================================================================
;  FOX FORCE FIVE teaser player: WYRMHOLD's player, unchanged but for its names.
;  VZ300 / VZ200 + BennVenn 128K SD loader.
;
;  The film is a set of clips.  Each clip streams through VZANITY's
;  cycle-exact hires kernel (picture 25 a second, sound 31,000 samples a
;  second).  Between packets the player looks at the controls: a move
;  made while the clip's window is open cuts at once to the next clip,
;  the right one or a death.  A clip that ends with its window unused
;  goes to its "missed" clip.  Deaths cost a life and replay the scene.
;
;  The streaming, the card and the file code are VZANITY's.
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
FILE0       equ $7F00           ; the DAT's first sector (4 bytes), from FOX5.VZ

EXT         equ $D000           ; the file's pieces on the card: dw unit, dd sector (after the kernel, before the buffers)
MAXEXT      equ 600             ; 3600 bytes: $D000-$DE10
IM2TAB      equ $7C00           ; 257 x $7D
IM2VEC      equ $7D7D
VARS        equ $7B88
STACK       equ $7FF0
SECBUF      equ $F000           ; before the kernels are loaded
UNITS       equ NUNITS
CLIPS       equ $4000           ; the clip table (in the DOS's bank, ours once it has done its work)
PRE         equ $4800           ; a clip's first picture's top rows, on their way to ABASE
LIVES       equ 3

;  a clip record, 16 bytes (128 of them, in the file's sectors 1 to 4)
C_SEC       equ 0               ; 3 bytes: its first sector in the file
C_WIN       equ 3               ; the window opens after this many packets (255: no window)
C_WEND      equ 4               ; and closes after this many (255: at the clip's end)
C_FLAGS     equ 5               ; 4: the scene restarts here after a death   8: lives back to full
C_GIVE      equ 6               ; items the hero gains when it starts
C_TEST      equ 7               ; holding any of these items ...
C_ALT       equ 8               ; ... plays this clip instead
C_MOVE      equ 9               ; 5 bytes: the clip after up, down, left, right, fire (254: the move is ignored)
C_MISS      equ 14              ; the clip after the end (255: a death is over)
IGN         equ 254

            org $8000
            jp start
            jp cend                 ; $8003: a clip's last packet comes here

start:      di
            ld sp,STACK
            ld a,$08
            ld (LATCH),a
            ld hl,VARS
            ld de,VARS+1
            ld bc,63
            xor a
            ld (hl),a
            ldir
            ld hl,EXT
            ld (extbase),hl
            call text_page
            ; ---- no joystick interface?  Its ports then read as every direction held at once
            ; (as Argosy finds): stop reading them, or the hero would make every move by himself.
            in a,($2C)
            ld b,a
            in a,($29)
            and b
            ld b,a
            in a,($23)
            and b
            and 15
            jr nz,.joy
            ld a,$C9                ; RET
            ld (controls.k6),a
.joy:       ld hl,s_load
            call say
            ; ---- FOX5.VZ (src/stub.asm) opened the file through the DOS, found its whole sector number
            ; (VZDOS keeps only 24 bits: wrong for a file more than 8 GB into a big card) and loaded this player
            ; out of its sectors 1 to PSECS.  It left the file's first sector at FILE0.
            ld hl,(FILE0)
            ld (filelba),hl
            ld hl,(FILE0+2)
            ld (filelba+2),hl
            ; ---- the DOS has done its work: its bank is ours now.  Switch before the file's pieces
            ; are listed: the list (EXT, above $B800) must be in the same upper bank as when it is used,
            ; whatever bank the loader (VZ-DECK, the BIOS menu) left selected.
dosdone:    ld a,3
            out ($37),a
            call card_type
            jp c,e_card
            call find_extents
            jp c,e_frag
            call diag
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
            ld b,PSECS              ; past the player's own sectors
.skp:       push bc
            ld hl,SECBUF
            call load_sec
            pop bc
            djnz .skp
            ld hl,CLIPS             ; the clip table
            ld b,4
            call load_run
            ld hl,KERN_ORG
            ld b,KERN_SECS
            call load_run
            call stop
            ld hl,KERN_ORG          ; loaded right?
            ld bc,KERN_SECS*512
            call sum
            ld hl,KERN_SUM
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
            ld hl,0
            ld (stalls),hl
            ld a,LIVES
            ld (lives),a
            xor a                   ; the title
            ld (restart),a

; ---------------------------------------------------------------- start clip A
goclip:     ld sp,STACK
.again:     ld (clip),a
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,CLIPS
            add hl,de
            ld (crec),hl
            push hl
            pop ix
            ld a,(items)            ; holding an item this clip cares about: its other version
            and (ix+C_TEST)
            ld a,(ix+C_ALT)
            jr nz,.again
            ld a,(items)
            or (ix+C_GIVE)
            ld (items),a
            bit 3,(ix+C_FLAGS)
            jr z,.norf
            ld a,LIVES
            ld (lives),a
.norf:      ld a,(ix+C_WIN)
            ld (winpkt),a
            ld a,(ix+C_WEND)
            ld (wend),a
            xor a
            ld (pkt),a
            ld b,5                  ; which moves count
            ld c,0
            push ix
            pop hl
            ld de,C_MOVE+4
            add hl,de
.mk:        ld a,(hl)
            dec hl
            cp IGN                  ; carry: it counts (any clip number below 254)
            nop                     ; (keeps every later address where the kernel in the file expects it)
            rl c
            djnz .mk
            ld a,c
            ld (kmask),a
            bit 2,(ix+C_FLAGS)
            jr z,.nocp
            ld a,(clip)
            ld (restart),a
.nocp:      ld l,(ix+C_SEC)
            ld h,(ix+C_SEC+1)
            ld a,(ix+C_SEC+2)
            call seek
            jp c,e_card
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
.in:        call token
            jp c,e_card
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
ktail:      ld a,(hl)               ; 7
            ld (nextk),a            ; 13
            inc hl                  ; 6
            ld a,(hl)               ; 7
            ld (nextk+1),a          ; 13
            ld hl,(left)            ; 16
            or a                    ; 4
            sbc hl,bc               ; 15
            ld (left),hl            ; 16
            call controls           ; 17 + at most 222: E = moves held
            ld hl,pkt               ; 10
            inc (hl)                ; 11
            ld a,(winpkt)           ; 13
            cp (hl)                 ; 7
            jr nc,arm               ; 7   the window isn't open yet
            ld a,(wend)             ; 13
            cp (hl)                 ; 7
            jr c,arm                ; 7   it has closed
            ld a,(kmask)            ; 13
            and e                   ; 4
            jr z,arm                ; 7
            ld (action),a
            jp moved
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
KTAIL_T     equ 600                 ; the longest way through, to the HALT (counted: 595)
            jr $

irq:        ld hl,(nextk)
            jp (hl)

; E = the moves held: 1 up (Q or .), 2 down (A), 4 left (M), 8 right (,), 16 fire (SPACE, RETURN), or joystick 1
controls:   ld e,0                  ; 7
            ld a,($68EF)            ; 13
            bit 5,a                 ; 8   M
            jr nz,.k1               ; 12 / 7
            set 2,e                 ; 8
.k1:        bit 1,a                 ;     . (the VZ's cursor-up key): up too
            jr nz,.k1b
            set 0,e
.k1b:       bit 3,a                 ;     ,
            jr nz,.k2
            set 3,e
.k2:        bit 4,a                 ;     SPACE
            jr nz,.k3
            set 4,e
.k3:        ld a,($68FE)
            bit 4,a                 ;     Q
            jr nz,.k4
            set 0,e
.k4:        ld a,($68FD)
            bit 4,a                 ;     A
            jr nz,.k5
            set 1,e
.k5:        ld a,($68BF)
            bit 2,a                 ;     RETURN
            jr nz,.k6
            set 4,e
.k6:        in a,($2C)              ; joystick 1 (active low; becomes RET when there is no interface)
            cpl
            ld c,a
            and 15
            or e
            ld e,a
            in a,($2E)
            cpl
            or c
            and 16
            or e
            ld e,a
            ret

; ---------------------------------------------------------------- the moves
; A move in the window: cut at once.
moved:      ld sp,STACK
            call stop
            ld ix,(crec)
            ld a,(action)
            ld b,C_MOVE
.f:         rra                     ; the first move held that counts
            jr c,.got
            inc b
            jr .f
.got:       ld a,b
            ld (.rd+2),a
.rd:        ld a,(ix+0)
            jr next
; The clip's last packet is over.
cend:       ld sp,STACK
            call stop
            ld ix,(crec)
            ld a,(ix+C_MISS)
; A = the next clip, 255 = a death is over: try again, or the title
next:       cp 255
            jr nz,.go
            ld hl,lives
            dec (hl)
            ld a,(restart)
            jr nz,.go
            xor a                   ; no lives left
.go:        ld b,a
            ld a,(clip)             ; leaving the title: a new game
            or a
            jr nz,.g
            ld a,LIVES
            ld (lives),a
            xor a
            ld (items),a
.g:         ld a,b
            or a
            jr nz,.t
            ld (restart),a
.t:         jp goclip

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

; ---------------------------------------------------------------- the text page (loading and trouble)
text_page:  ld hl,VRAM
            ld de,VRAM+1
            ld bc,511
            ld (hl),$80             ; black blocks
            ldir
            ld hl,s_title
            ld de,VRAM+32*5
            ld bc,32
            ldir
            xor a
            ld (LATCH),a
            ret
say:        ld de,VRAM+32*9         ; HL = 32 screen codes
            ld bc,32
            ldir
            ret

; ---- what the card is like, on the loading page for 1.5 s: a photo of it says why a card misbehaves
DIAG        equ VRAM+32*12
diag:       ld hl,s_diag
            ld de,DIAG
            ld bc,32
            ldir
            ld a,(fat16)
            or a
            jr z,.f32
            ld a,'1'
            ld (DIAG+5),a
            ld a,'6'
            ld (DIAG+6),a
.f32:       ld a,(upc)              ; sectors a cluster
            add a,a
            add a,a
            ld l,a
            ld h,0
            ld de,DIAG+13
            call hex4
            ld hl,(extend)          ; pieces = (end - start) / 6
            ld de,(extbase)
            or a
            sbc hl,de
            ld de,6
            ld bc,0
.dv:        or a
            sbc hl,de
            jr c,.dd
            inc bc
            jr .dv
.dd:        ld h,b
            ld l,c
            ld de,DIAG+26
            call hex4
            ld e,3
.w:         ld bc,0
.v:         dec bc
            ld a,b
            or c
            jr nz,.v
            dec e
            jr nz,.w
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
            call text_page
            pop hl
            call say
            jr $
e_lost:     ld sp,STACK             ; the card stopped answering in the middle
            call stop
            call text_page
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
            xor a
            jp goclip

s_file:     db 34,"FOX5FILM",34,0
s_magic:    db "FOXFIVE",VERSION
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
clip        equ $7D90
crec        equ $7D91
winpkt      equ $7D93
pkt         equ $7D94
kmask       equ $7D95
action      equ $7D96
lives       equ $7D97
restart     equ $7D98
items       equ $7D99
wend        equ $7D9A
fat16       equ $7D9B             ; not 0: the card is FAT16
fatsz       equ $7D9C             ; 4 bytes: sectors in one FAT
