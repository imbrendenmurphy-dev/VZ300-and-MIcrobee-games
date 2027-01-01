; ================================================================ the pages: options, pause, how to play; and what is saved on the card
; One unit, read over the picture copier when it is wanted (flow.asm, ovl).  A = 0 load what is saved, 1 save it, 2 the options, 3 pause, 4 how to play
; -> A: 0 go on, 2 leave the flight, 5 the map, 6 the intro.   build.py puts the addresses in the game before this, the words after it
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
BUF         equ $9800
K_LEVEL     equ 1
K_STEER     equ 2
K_SOUND     equ 3
K_ROTOR     equ 4
K_HELP      equ 5
K_GO        equ 6
K_LEAVE     equ 7
K_MAP       equ 8
K_INTRO     equ 9
ROW0        equ 4                   ; the first line one can choose, and how far apart they are
PITCH       equ 7                   ; (place knows it too)
            org $8000
            or a
            jp z,sc_load
            dec a
            jp z,sc_save
            dec a
            jr z,options
            dec a
            jr z,pause
help:       ld hl,h_one
            call hpage
            ld hl,h_two
hpage:      push hl
            call blank
            ld a,$FF
            ld (raw),a
            pop hl
            ld de,VRAM+32+1
            ld b,9
.l:         push bc
            push de
            push hl
            call waitfs
            pop hl
            call print
            pop de
            push hl
            ld hl,7*32
            add hl,de
            ex de,hl
            pop hl
            pop bc
            djnz .l
.w:         call waitfs
            call controls
            ld a,(pressed)
            and 48
            jr z,.w
            jp beep

options:    ld hl,m_opt
            call menu
            push af
            call sc_save
            pop af
            ret
pause:      ld hl,m_pause
            call menu
            push af
            ld a,(dirty)
            or a
            call nz,sc_save
            pop af
            ret

; HL = a page: how many lines, then for each: what it is, its words
menu:       ld a,(hl)
            ld (m_n),a
            inc hl
            ld (m_items),hl
            xor a
            ld (cur),a
            ld (dirty),a
.all:       call blank
            ld a,$FF
            ld (raw),a
            ld (pold),a
            ld b,0
.it:        push bc
            call waitfs
            pop bc
            push bc
            ld a,b
            call item
            pop bc
            inc b
            ld a,(m_n)
            cp b
            jr nz,.it
.sel:       call flip
            call hint
.loop:      call waitfs
            call controls
.k:         ld a,($68BF)            ; P again: go on
            cpl
            and 16
            ld hl,pold
            ld c,(hl)
            ld (hl),a
            ld b,a
            ld a,c
            cpl
            and b
            jr z,.nop
            xor a
            jp beep
.nop:       ld a,(pressed)
            ld c,a
            ld a,(cur)
            ld b,a
            bit 0,c
            jr nz,.up
            bit 1,c
            jr nz,.down
            ld a,c
            and 4+8+16+32
            jr z,.loop
            call kind
            cp K_HELP
            jr c,.change
            ld b,a
            ld a,c                  ; (those want the button)
            and 48
            jr z,.loop
            call beep
            ld a,b
            cp K_HELP
            jr z,.help
            sub K_GO
            ret z
            dec a
            jr nz,.q
            ld a,2
            ret
.q:         add a,4
            ret
.help:      call help
            jp .all
.up:        ld a,b
            or a
            jr nz,.u
            ld a,(m_n)
.u:         dec a
            jr .moved
.down:      inc a
            ld hl,m_n
            cp (hl)
            jr nz,.moved
            xor a
.moved:     push af
            call flip
            pop af
            ld (cur),a
            call beep
            jr .sel
.change:    ld hl,level
            ld b,3
            dec a
            jr z,.c
            ld hl,smode
            ld b,2
            dec a
            jr z,.c
            ld hl,outp
            ld b,3
            dec a
            jr z,.c
            ld hl,rotoff
            ld b,2
.c:         ld a,c                  ; left: back
            and 4
            ld a,(hl)
            jr nz,.back
            inc a
            cp b
            jr c,.set
            xor a
            jr .set
.back:      or a
            jr nz,.b
            ld a,b
.b:         dec a
.set:       ld (hl),a
            ld a,(outp)
            call outset
            ld a,1
            ld (dirty),a
            call beep
            call waitfs
            call flip
            ld a,(cur)
            call item
            call flip
            call hint
            call kind
            cp K_SOUND
            jp nz,.loop
            call tune               ; so that one hears where it comes from
            jp .k

; line A -> HL = what stands there in the page; its kind in A.  kind: for the line we are on
find:       ld b,a
            inc b
            ld hl,(m_items)
.n:         ld a,(hl)
            inc hl
            dec b
            ret z
.w:         bit 7,(hl)
            inc hl
            jr z,.w
            jr .n
kind:       push bc
            ld a,(cur)
            call find
            pop bc
            ret
; where line A is on the screen -> DE, its left edge
place:      ld h,a                  ; x 224
            add a,a
            add a,a
            add a,a
            add a,a
            add a,a
            neg
            ld l,a
            jr z,.z
            dec h
.z:
            ld de,VRAM+ROW0*32
            add hl,de
            ex de,hl
            ret
item:       push af
            call place
            pop af
            push de
            call find
            ld c,a
            inc de
            inc de
            inc de
            inc de
            inc de
            push bc
            call print
            pop bc
            pop de
            ld a,c
            cp K_HELP
            ret nc
            ld hl,17
            add hl,de
            ex de,hl
            dec a
            ld hl,v_level
            ld bc,(level)
            jr z,.v
            dec a
            ld hl,v_steer
            ld bc,(smode)
            jr z,.v
            dec a
            ld hl,v_sound
            ld bc,(outp)
            jr z,.v
            ld hl,v_rotor
            ld bc,(rotoff)
.v:         call nth
            jp print
; the C-th string from HL on
nth:        inc c
.n:         dec c
            ret z
.w:         bit 7,(hl)
            inc hl
            jr z,.w
            jr .n
; the line we are on: light and dark change places
flip:       call waitfs
            ld a,(cur)
            call place
            ld hl,-32+3
            add hl,de
            ld c,7
.r:         ld b,26
.c:         ld a,(hl)
            cpl
            ld (hl),a
            inc hl
            djnz .c
            ld de,6
            add hl,de
            dec c
            jr nz,.r
            ret
; a word about the line we are on, at the foot
hint:       call kind
            dec a
            ld hl,w_level
            ld bc,(level)
            jr z,.v
            dec a
            ld hl,w_steer
            ld bc,(smode)
            jr z,.v
            ld hl,w_none
            ld c,0
            dec a
            jr nz,.v
            ld a,(outp)             ; BOTH: a word about the films (w_both comes after w_none)
            srl a
            ld c,a
.v:         call nth
            push hl
            call waitfs
            pop hl
            ld de,VRAM+59*32
            jp print
; The theme, until a key is pressed or it is over: two pulse voices, as in the films, 120 T a step.  -> (pressed)
tune:       ld hl,t_song
            ld (.at+1),hl
            ld a,(outp)
            ld e,a
            add a,a
            add a,e
            add a,LOW(t_lev)+2
            ld (.lv+1),a
            exx
            ld b,HIGH(t_lev)
            exx
.step:      push hl
.at:        ld hl,0
            ld a,(hl)               ; 16 x the bass + the lead; 0 goes on
            inc hl
            ld (.at+1),hl
            ld c,a
            inc a
            jr z,.end
            ld a,c
            and 15
            jr z,.hold
            call .inc
            ld a,88
            ld (.wa+1),a
.hold:      pop hl
            ld a,c
            rrca
            rrca
            rrca
            and 30
            jr z,.nb
            exx
            call .inc2
            exx
            ld a,96
            ld (.wb+1),a
.nb:        ld a,18                 ; x 256 steps: 0.16 s
            ld (.n+1),a
            ld b,0
.s:         add hl,de
            ld a,h
.wa:        cp 0
            sbc a,a
            ld c,a
            exx
            add hl,de
            ld a,h
.wb:        cp 0
            sbc a,a
            exx
            add a,c
.lv:        add a,0
            exx
            ld c,a
            ld a,(bc)
            exx
            ld (LATCH),a
            djnz .s
            ld a,(.wa+1)            ; softer: narrower
            sub 3
            cp 24
            jr c,.w2
            ld (.wa+1),a
.w2:        ld a,(.wb+1)
            sub 4
            cp 20
            jr c,.n
            ld (.wb+1),a
.n:         ld a,0
            dec a
            ld (.n+1),a
            jr z,.step
            and 3                   ; keys: 30 times a second
            jr nz,.s
            call .poll
            jr z,.s
            push hl
.end:       pop hl
            ld a,$09
            ld (LATCH),a
            jp snd_reset            ; (its registers)
.poll:      push de
            call controls
            pop de
            ld a,($68BF)            ; P
            cpl
            and 16
            ld c,a
            ld a,(pressed)
            or c
            ret
.inc:       add a,a
.inc2:      ld hl,t_inc-2
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ret
beep:       push af                 ; a short one
            push bc
            push hl
            ld a,(outmask)
            ld h,a
            ld c,24
.l:         ld a,$09
            xor h
            call .half
            ld a,$09
            call .half
            dec c
            jr nz,.l
            pop hl
            pop bc
            pop af
            ret
.half:      ld (LATCH),a
            ld b,60
.d:         djnz .d
            ret

; ================================================================ what is reached, and the options: one sector of our own file, as in PLUMMET and FOX FORCE FIVE (both proven on a real VZ300)
sc_lba:     xor a
            ld hl,SAVEU
            jp r_unit
sc_load:    call sc_read
            ret c
            ld hl,(BUF+8)           ; the number, and the same turned over
            ld a,l
            cpl
            cp h
            ret nz
            ld a,l
            cp NSTEP
            ret nc
            ld (reached),a
            ld a,(BUF+11)
            cp 3
            jr nc,.l
            ld (level),a
.l:         ld a,(BUF+12)
            cp 2
            jr nc,.s
            ld (smode),a
.s:         ld a,(BUF+13)
            cp 2
            jr nc,.o
            ld (rotoff),a
.o:         ld a,(BUF+10)
            cp 3
            ret nc
            jp outset
sc_read:    call sc_lba             ; C = it cannot be read, or it is not ours
            ld a,$51                ; CMD17
            call r_command
            ld de,BUF
            call r_sector
            ret c
            ld hl,BUF
            ld de,s_save
            ld b,8
.m:         ld a,(de)
            cp (hl)
            scf
            ret nz
            inc hl
            inc de
            djnz .m
            or a
            ret
sc_save:    call sc_read            ; only if what is there now is ours
            ret c
            ld a,(reached)
            ld l,a
            cpl
            ld h,a
            ld (BUF+8),hl
            ld a,(outp)
            ld (BUF+10),a
            ld a,(level)
            ld (BUF+11),a
            ld a,(smode)
            ld (BUF+12),a
            ld a,(rotoff)
            ld (BUF+13),a
            call sc_lba
            ld a,$58                ; CMD24
            call r_command
            ld b,20
.r1:        call r_in
            cp $FF
            jr nz,.got
            djnz .r1
            ret
.got:       or a
            ret nz
            ld a,$FF
            out (SPI),a
            nop
            nop
            ld a,$FE
            out (SPI),a
            ld hl,BUF
            ld bc,512
.d:         ld a,(hl)
            out (SPI),a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.d
            ld a,$FF
            out (SPI),a
            nop
            nop
            out (SPI),a
            nop
            ld b,20
.resp:      call r_in
            cp $FF
            jr nz,.rgot
            djnz .resp
            ret
.rgot:      call r_in               ; (some take a byte or two before they say they are busy)
            call r_in
            ld hl,0
.busy:      call r_in
            inc a
            ret z
            dec hl
            ld a,h
            or l
            jr nz,.busy
            ret
s_save:     db "REDBACK1"
m_n:        db 0
m_items:    dw 0
cur:        db 0
dirty:      db 0
pold:       db 0
