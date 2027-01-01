; ================================================================ what came later: the map, and the particles.  One unit, always there, after the drawings ($E800)
; build.py puts the game's addresses and the patterns (tools/fx.py) round this.  The game comes in by the five jumps
VRAM        equ $7000
BUF         equ $9800
SHBUF       equ $6700
SHOTS       equ $7A40
SHOTSZ      equ 13
NSHOTS      equ 9
ENTS        equ $7C00
ENTSZ       equ 16
NENTS       equ 48
ROWS        equ 56
ALT         equ 12
MH          equ $B000
MH_TALL     equ MH+2
MH_WORLD    equ MH+3
MH_CAMX     equ MH+4
MH_CAMY     equ MH+6
MH_HX       equ MH+12
MH_HY       equ MH+14
MH_SX       equ MH+16
MH_SY       equ MH+18
MH_NG       equ MH+23
MH_STAGE    equ MH+24
MH_ENT      equ MH+64
T_TANK      equ 1
T_TRUCK     equ 2
T_GUN       equ 3
T_RADAR     equ 5
T_DRUM      equ 6
T_WRECK     equ 8
T_MAN       equ 10
T_BOSS      equ 11
T_AMMO      equ 12
S_HIT       equ 3
S_PICK      equ 6
FXS         equ $7900               ; what flies about: picture + 1 (0: none), pattern, x, y.  The first are for explosions, the rest for small ones
FXSZ        equ 6
NBIG        equ 6
NSMALL      equ 14
            org $E800
            jp pausing
            jp onmenu
            jp particles
            jp hitspark
            jp dust
            jp bang
            jp trail
            jp wreck

; ================================================================ particles
; A new one, pattern A, at DE, HL (as WHERE takes them).  All registers kept
fxnew:      push af
            push bc
            push ix
            push de
            push hl
            ld b,a
            ld hl,fxbig
            ld c,NBIG
            ld de,FXS
            or a
            jr z,.big
            inc hl
            ld c,NSMALL
            ld de,FXS+NBIG*FXSZ
.big:       ld a,(hl)               ; the oldest gives way
            inc a
            cp c
            jr c,.n
            xor a
.n:         ld (hl),a
            add a,a
            ld l,a
            add a,a
            add a,l                 ; x 6
            ld l,a
            ld h,0
            add hl,de
            push hl
            pop ix
            pop hl
            pop de
            ld (ix+0),1
            ld (ix+1),b
            ld (ix+2),e
            ld (ix+3),d
            ld (ix+4),l
            ld (ix+5),h
            pop ix
            pop bc
            pop af
            ret
bang:       ld a,(ix+0)             ; (booms: DE, HL an explosion that may be just beginning)
            cp 17
            ret nz
            xor a
            jp fxnew
hitspark:   call shotat             ; (shots: IX has met something)
            ld a,P_SPARK
            call fxnew
            ld a,S_HIT
            jp sfx
dust:       ld a,(nfields)          ; (shots: IX is spent.)  This and the wrecks' smoke give way when the last picture came late
            cp 3
            ret nc
            call shotat
            ld a,P_DUST
            jp fxnew
shotat:     ld e,(ix+3)
            ld d,(ix+4)
            ld a,(ix+6)
            sub (ix+12)
            ld l,a
            ld h,(ix+7)
            ret nc
            dec h
            ret
; DE, HL = us in the air; on the ground
usat:       ld a,(alt)
            jr up
below:      ld a,(gh)
up:         ld de,(px)
            ld hl,(py)
            ld c,a
            ld a,l
            sub c
            ld l,a
            ret nc
            dec h
            ret

trail:      call shotat             ; (shots: IX is a rocket on its way)
            ld a,P_TRAIL
            jp fxnew
wreck:      ld a,(nfields)
            cp 3
            jr nc,.no
            ld a,(ticks)            ; (ents: IX is a wreck in the picture: now and then a wisp of smoke)  -> A its drawing
            add a,(ix+2)
            and 15
            jr nz,.no
            call entxy
            ld a,P_SMOKE
            call fxnew
.no:        ld a,SPR_WRECK
            ret

particles:
            ; ---- we ourselves
            ld a,(dead_t)
            or a
            jr nz,.wrecks
            ld a,(blink)            ; into a wall
            cp 24
            jr nz,.nw
            call usat
            ld a,P_SPARK
            call fxnew
.nw:        ld a,(ticks)
            rra
            jr c,.wrecks
            ld a,(alt)
            or a
            jr z,.ng
            cp ALT-2
            jr nc,.ng
            call below
            ld a,P_RING
            call fxnew
.ng:        ld a,(armour)           ; the bar is red: we smoke
            cp 7
            jr nc,.wrecks
            call usat
            ld a,P_SMOKE
            call fxnew
.wrecks:    ; ---- and all there are
            ld hl,FXS
            ld b,NBIG+NSMALL
.l:         ld a,(hl)
            or a
            jr nz,.yes
.no:        ld a,l
            add a,FXSZ
            ld l,a
            djnz .l
            ret
.yes:       push bc
            push hl
            push hl
            pop ix
            call .one
            call pollfs
            pop hl
            pop bc
            jr .no
.one:       ld e,(ix+1)
            ld d,0
            ld hl,fxpat
            add hl,de
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld a,(ix+0)
            cp (hl)
            jr c,.go
            jr z,.go
            ld (ix+0),0
            ret
.go:        inc (ix+0)
            add a,a                 ; (the list's address stands at 1 + 2 * picture)
            dec a
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            ld e,(ix+2)
            ld d,(ix+3)
            ld l,(ix+4)
            ld h,(ix+5)
            call where
            pop hl
            ret c
            ld a,(ix+1)             ; every other explosion is the other way round
            or a
            jr nz,dots
            bit 0,(ix+2)
            jr z,dots
            ld de,$44ED             ; NEG
            jr dots1
; The dots of list HL round C, B (signed) into the picture
dots:       ld de,0
dots1:      ld (.mir),de
            ld a,(buftop)           ; (the view begins 0 to 7 rows down in BUF)
            rlca
            rlca
            rlca
            ld (.row+1),a
            ld a,(hl)
            inc hl
            or a
            ret z
            ld e,a
.d:         ld d,(hl)               ; dx * 4 + colour
            inc hl
            push de
            ld a,d
            sra a
            sra a
.mir:       nop
            nop
            add a,c
            jp m,.out
            ld e,a
            ld a,(hl)
            add a,b
            cp ROWS
            jr nc,.out
            push hl
.row:       add a,0                 ; (the picture's first row in BUF)
            rrca                    ; x 32
            rrca
            rrca
            ld h,a
            and $E0
            ld l,a
            ld a,h
            and 31
            or HIGH(BUF)
            ld h,a
            ld a,e
            rrca
            rrca
            and 31
            or l
            ld l,a
            ld a,d
            and 3
            add a,a
            add a,a
            ld d,a
            ld a,e
            and 3
            or d
            add a,LOW(dotcol)+16
            ld e,a
            ld d,HIGH(dotcol)
            ld a,(de)
            and (hl)
            ld (hl),a
            ld a,e
            sub 16
            ld e,a
            ld a,(de)
            or (hl)
            ld (hl),a
            pop hl
.out:       inc hl
            pop de
            ld a,e
            and 3
            call z,tickcode
            dec e
            jr nz,.d
            ret
; thing A -> IX;  its place -> DE, HL
entat:      ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,ENTS
            add hl,de
            push hl
            pop ix
            ret
entxy:      ld e,(ix+2)
            ld d,(ix+3)
            ld l,(ix+4)
            ld h,(ix+5)
            ret

; ================================================================ the game stands still: A = 4 the pause, 5 the map.  -> (leave) and A: 0 go on, 2 leave
pausing:    cp 5
            jr z,.map
            ld a,3
            call ovl
            cp 5
            jr nz,.out
.map:       ld hl,(ncamx)
            push hl
            ld hl,(ncamy)
            push hl
            call map
            pop hl
            ld (ncamy),hl
            pop hl
            ld (ncamx),hl
            xor a
.out:       ld (leave),a
            or a
            ret nz
            call frame_page
            ld a,$FF                ; (what is held now was not pressed here)
            ld (raw),a
            ld (kheld),a
            ld a,24
            ld (rload2),a
            ld a,(rotoff)
            ld (quietly),a
            xor a
            ret
; The campaign's map waits: O or the second button the options, V the map of that flight.  C = put it up again
onmenu:     ld hl,m_t               ; what these keys are, in turn
            inc (hl)
            ld a,(hl)
            ld b,a
            and 63
            jr nz,.keys
            ld hl,w_setup
            bit 6,b
            jr nz,.w
            ld hl,w_map
            bit 7,b
            jr z,.w
            ld hl,w_intro
.w:         ld de,SHBUF+32+24
            call print
            xor a
            ld (f_part),a
.keys:      call vkey
            jr nz,.map
            ld a,($68BF)            ; O
            cpl
            bit 3,a                 ; I: the intro again
            jp nz,title
            and 2
            ld b,a
            ld a,(pressed)
            and 32
            or b
            ret z
            ld a,2
            call ovl
            cp 6
            jp z,title
            cp 5
            jr nz,.back
.map:       call seq
            ld a,(hl)
            call load_mission
            ld hl,MH_ENT
            ld de,ENTS
            ld bc,NENTS*ENTSZ
            ldir
            ld hl,(MH_SX)
            ld (px),hl
            ld hl,(MH_SY)
            ld (py),hl
            call map
.back:      ld a,$FF
            ld (raw),a
            scf
            ret
vkey:       ld a,($68FB)            ; NZ = V has just been pressed
            cpl
            and 32
            ld hl,vheld
            ld c,(hl)
            ld (hl),a
            ld b,a
            ld a,c
            cpl
            and b
            ret

; ================================================================ the map.  Three views: the whole, what there is to do, and a look round at full size.  Nothing moves meanwhile
map:        call quiet
            ld a,1
            ld (quietly),a
            ld a,$FF
            ld (raw),a
            ld (vheld),a
            xor a
            ld (m_view),a
            dec a
            ld (m_sel),a
            ld b,1
            call step
.view:      call line
.l:         ld hl,m_t
            inc (hl)
            ld a,(m_view)
            cp 2
            jr z,.look
            ; ---- the whole world: a picture ready on the card, read afresh each time, and the marks on it
            or a
            ld hl,MAPU
            jr z,.v0
            ld hl,MAPU+NWORLD
.v0:        ld a,(MH_WORLD)
            ld e,a
            ld d,0
            add hl,de
            xor a
            call read_unit
            jr c,.l
            ld hl,BUF
            ld (buftop),hl
            ld hl,mapxy
            ld (at_+1),hl
            ld hl,MK_BOX0
            call marks
            jr .show
.look:      call scout
.show:      call f_show
            call vkey
            jr nz,.out
            ld a,(pressed)
            ld c,a
            bit 5,c
            jr nz,.out
            bit 4,c
            jr nz,.next
            ld a,(m_view)
            dec a
            jr nz,.l
            ld b,1                  ; the next thing, or the last one
            ld a,c
            and 9
            jr nz,.st
            ld b,-1
            ld a,c
            and 6
            jr z,.l
.st:        call step
            ld a,S_PICK
            call sfx
            jp .view
.next:      ld hl,m_view
            inc (hl)
            ld a,(hl)
            cp 3
            jr c,.nx
            ld (hl),0
.nx:        ld a,(m_view)
            cp 2
            call z,sel_cam
            jp .view
.out:       ld hl,0                 ; (the helicopter's picture has to be made again)
            ld (lastp),hl
            ld a,4
            ld (f_part),a
            ret

; the words below
line:       ld hl,SHBUF
            ld b,7*32
.c:         ld (hl),$AA
            inc hl
            djnz .c
            ld de,SHBUF+32
            ld a,(m_view)
            ld hl,w_whole
            or a
            jr z,.p
            ld hl,w_look
            dec a
            jr nz,.p
            call name
            ld de,SHBUF+32
            call print
            ld de,SHBUF+32+11
            ld hl,w_list
.p:         call print
            xor a
            ld (f_part),a
            ret
; HL = what the chosen thing is called
name:       ld b,0
            ld a,(m_sel)
            cp NENTS
            jr nz,.t
            ld a,(MH_STAGE)
            ld b,a                  ; 0 the pad, 1 the way out
            jr .n
.t:         call entat
            ld a,(ix+11)
            sub SPR_RADAR           ; four drawings in a row
            add a,2
            ld b,a
            ld a,(ix+0)
            cp T_RADAR
            jr z,.n
            ld hl,w_kinds
.k:         cp (hl)
            inc hl
            ld b,(hl)
            inc hl
            jr nz,.k
.n:         ld hl,w_names
            inc b
.f:         dec b
            ret z
.e:         ld a,(hl)
            inc hl
            inc a
            jr nz,.e
            jr .f
; on by B to the next thing worth a look: what is still to be done, fuel, rockets, the pad
step:       ld a,(m_sel)
            add a,b
            jp p,.a
            ld a,NENTS
.a:         cp NENTS+1
            jr c,.b
            xor a
.b:         ld (m_sel),a
            cp NENTS
            ret z
            push bc
            call entat
            pop bc
            ld a,(ix+0)
            cp T_DRUM
            ret z
            cp T_AMMO
            ret z
            call todo_
            jr c,step
            ret
; IX: C = it is not (or no longer) something to be done
todo_:      push ix
            pop hl
            ld a,h
            sub HIGH(ENTS)
            ld h,a
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(MH_NG)
            dec a
            cp h
            ret c
            ld a,(MH_NG)
            or a
            scf
            ret z
            ld a,(ix+0)
            dec a
            cp T_WRECK-1
            scf
            ret z
            cp 127
            ccf
            ret
; DE, HL = where the chosen thing stands
selat:      ld a,(m_sel)
            cp NENTS
            jr nz,.e
            ld de,(MH_HX)
            ld hl,(MH_HY)
            ret
.e:         call entat
            jp entxy

; The marks.  HL = the corners round the chosen one, another 33 bytes on;  at_: how places become dots
marks:      push hl
            ld ix,ENTS
            ld b,NENTS
.l:         push bc
            call todo_
            jr c,.no
            call entxy
            call at_
            jr c,.no
            ld hl,MK_BIG0
            ld a,(m_view)
            cp 2
            jr z,.m
            ld hl,MK_TGT
            ld a,(ix+0)
            cp T_MAN
            jr nz,.m
            ld hl,MK_MAN
.m:         call dots
.no:        ld de,ENTSZ
            add ix,de
            pop bc
            djnz .l
            call pollfs
            ld de,(MH_HX)
            ld hl,(MH_HY)
            call at_
            ld hl,MK_PAD
            jr c,.np
            ld a,(m_view)           ; (at full size the pad is there to see)
            cp 2
            call nz,dots
.np:        ld a,(m_t)
            and 24
            jr z,.nu
            ld de,(px)
            ld hl,(py)
            call at_
            ld hl,MK_US
            call nc,dots
.nu:        pop hl
            ld a,(m_view)
            or a
            ret z
            ld a,(m_t)
            and 8
            jr z,.s
            ld de,MK_BOX1-MK_BOX0
            add hl,de
.s:         push hl
            call selat
            call at_
            pop hl
            jp nc,dots
            ret
at_:        jp mapxy
; a place DE, HL of this world -> C, B on the picture of all of it
mapxy:      ld a,(MH_TALL)
            or a
            jr nz,.tall
            ld a,(MH_WORLD)
            or a
            ld c,128                ; 2,048 dots across, or 1,408
            jr z,.w
            ld c,186
.w:         push hl
            ex de,hl
            call eighth
            call times
            pop hl
            push af
            add hl,hl               ; a quarter of 1,024 rows
            call eighth
            ld c,56
            call times
            ld b,a
            pop af
            ld c,a
            or a
            ret
.tall:      push de                 ; a flying stage lies on its side: north is on the right
            ex de,hl
            ld hl,2047
            or a
            sbc hl,de
            call eighth
            srl a
            pop hl
            push af
            ld a,l
            ld c,34
            call times
            add a,13
            ld b,a
            pop af
            ld c,a
            or a
            ret
eighth:     add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            ret
times:      ld h,a                  ; A * C / 256
            ld l,0
            ld e,c
            ld d,l
            ld b,8
.b:         add hl,hl
            jr nc,.n
            add hl,de
.n:         djnz .b
            ld a,h
            ret

; ================================================================ the look round: the world itself, wherever one wants
sel_cam:    call selat              ; begins at the chosen thing
            push hl
            ld hl,-64 & $FFFF
            add hl,de
            ld de,(MH_CAMX)
            call within
            ld (ncamx),hl
            pop hl
            ld de,-28 & $FFFF
            add hl,de
            ld de,(MH_CAMY)
            call within
            ld (ncamy),hl
            ret
within:     bit 7,h                 ; 0 to DE
            jr z,.p
            ld hl,0
.p:         or a
            sbc hl,de
            jr nc,.m
            add hl,de
            ret
.m:         ex de,hl
            ret
scout:      ld a,(held)
            ld c,a
            and 15
            ld hl,m_run             ; the longer one holds, the faster
            jr nz,.go
            ld (hl),a
.go:        ld a,(hl)
            cp 40
            jr nc,.f
            inc (hl)
.f:         srl a
            srl a
            add a,2                 ; 2 to 12 dots, half as many rows
            ld e,a
            ld d,0
            ld hl,(ncamx)
            bit 3,c
            jr z,.nr
            add hl,de
.nr:        bit 2,c
            jr z,.nl
            or a
            sbc hl,de
.nl:        push de
            ld de,(MH_CAMX)
            call within
            ld (ncamx),hl
            pop de
            srl e
            ld hl,(ncamy)
            bit 1,c
            jr z,.nd
            add hl,de
.nd:        bit 0,c
            jr z,.nu
            or a
            sbc hl,de
.nu:        ld de,(MH_CAMY)
            call within
            ld (ncamy),hl
.ask:       call ask
            call read_end
            jr c,.ask
            ld hl,(ncamx)
            ld (camx),hl
            ld hl,(ncamy)
            ld (camy),hl
            ld a,l
            and 7
            rrca
            rrca
            rrca
            ld l,a
            ld h,HIGH(BUF)
            ld (buftop),hl
            ld ix,ENTS              ; what stands there
            ld b,NENTS
.e:         push bc
            ld a,(ix+0)
            dec a
            jp m,.no                ; (nothing, or it waits to be called)
            call entxy
            call where
            jr c,.no
            push bc
            ld a,(ix+0)
            cp T_WRECK
            ld a,SPR_WRECK
            jr z,.w
            ld a,(ix+11)
.w:         call .spr
            pop bc
            ld a,(ix+0)
            cp T_TANK
            jr z,.tur
            cp T_GUN
            jr nz,.no
.tur:       ld a,(ix+12)
            inc a
            rrca
            rrca
            and 7
            add a,SPR_TURRET
            call .spr
.no:        ld de,ENTSZ
            add ix,de
            pop bc
            djnz .e
            ld hl,where
            ld (at_+1),hl
            ld hl,MK_BIG0
            jp marks
.spr:       push ix
            call spr
            pop ix
            ret

fxbig:      db 0
fxsmall:    db 0
m_t:        db 0
m_view:     db 0
m_sel:      db 0
m_run:      db 0
vheld:      db 255
