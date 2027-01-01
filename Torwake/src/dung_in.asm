; =====================================================================
;  Inside the giant, 2: what each of the five overlays has a copy of at its end (they have the room; the game itself has not)
; =====================================================================
; ---------------------------------------------------------------- each picture: which things are about?
d_sight:    ld hl,(dh_things)
            ld a,(dh_n)
            ld b,a
            ld de,vis
            xor a
            ld (nvis),a
.l:         push bc
            push hl
            push de
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld a,(hl)
            ld hl,camy
            sub (hl)
            add a,30
            cp 56+64
            jr nc,.no
            ld hl,(camx)
            ld a,c
            sub l
            ld l,a
            ld a,b
            sbc a,h
            ld h,a
            ld de,24
            add hl,de
            ld a,h
            or a
            jr nz,.no
            ld a,l
            cp 128+48
            jr nc,.no
            pop de
            pop hl
            ld a,(nvis)
            cp SEEN
            jr z,.n
            inc a
            ld (nvis),a
            ld a,l
            ld (de),a
            inc de
            ld a,h
            ld (de),a
            inc de
            jr .n
.no:        pop de
            pop hl
.n:         ld bc,8
            add hl,bc
            pop bc
            djnz .l
            ld a,20
            jp tickpoll
; call (HL) for each thing in sight, IX = it.  One that says C ends it
d_each:     ld (.go+1),hl
            ld a,(nvis)
            or a
            ret z
            ld b,a
            ld hl,vis
.l:         push bc
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            push de
            pop ix
.go:        call 0
            pop hl
            pop bc
            ret c
            djnz .l
            or a
            ret
; HL, DE = where IX's thing is
thingat:    ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,0
            ret
; NZ = this gate, lock or valve is shut
d_shut:     ld a,(ix+0)
            cp 2
            jr z,.valve
            ld a,(ix+4)
            call f_test
            jr z,.yes
            xor a
            ret
.yes:       inc a
            ret
.valve:     ld a,(dphase)
            xor (ix+5)
            xor 1
            ret

d_first:    call d_sight
            ld hl,dtimer            ; a plate that does not stay down for ever
            ld a,(hl)
            or a
            jr z,.nt
            dec (hl)
            ld a,(hl)
            and 15
            ld a,1
            call z,sfx
            ld a,(dtimer)
            or a
            jr nz,.nt
            ld a,(dtflag)
            call f_clr
            ld a,12
            call sfx
.nt:        ld hl,.one
            jp d_each
.one:       ld a,(ix+0)
            cp 10
            jr z,.exit
            cp 7
            jr z,.plate
            cp 6
            jr z,.clear
            or a
            ret
.exit:      ld a,(held)
            and 2
            ret z
            call thingat
            ld bc,20*256+9
            call hnear
            ret nc
            ld a,255
            ld (goto),a
            ret
.plate:     call thingat
            ld bc,12*256+7
            call hnear
            ret nc
            ld a,(ix+4)
            call f_test
            jr nz,.down
            ld a,(ix+4)
            call f_set
            ld a,5
            call sfx
.down:      ld a,(ix+5)
            or a
            ret z
            add a,a
            ld (dtimer),a
            ld a,(ix+4)
            ld (dtflag),a
            or a
            ret
.clear:     ld a,(blink)
            and 3
            ret nz
            ld a,(ix+4)
            call f_test
            jr nz,.nc
            call thingat
            ld b,(ix+6)
            ld c,(ix+7)
            call hnear
            jr nc,.nc
            ld iy,DENTS
            ld b,INENTS
.who:       ld a,(iy+0)
            and 127
            jr z,.next
            push bc
            ld c,(iy+1)
            ld b,(iy+2)
            call thingat
            push de
            ld d,b
            ld e,c
            call apart
            pop de
            cp (ix+6)
            jr nc,.far
            ex de,hl
            ld e,(iy+3)
            ld d,0
            call apart
            cp (ix+7)
.far:       pop bc
            jr c,.nc                ; somebody is left
.next:      ld de,ESIZE
            add iy,de
            djnz .who
            ld a,(ix+4)
            call f_set
            ld a,5
            call sfx
.nc:        or a
            ret

; ---------------------------------------------------------------- gates are solid.  BC, DE = the dot; C = yes; keeps both
d_solid:    ld (tbx),bc
            ld (tby),de
            push ix                 ; (it may be somebody else who asks)
            push bc
            push de
            ld hl,.one
            call d_each
            pop de
            pop bc
            pop ix
            ret
.one:       ld a,(ix+0)
            cp 3
            jr c,.g
            or a
            ret
.g:         call d_shut
            ret z
            ld hl,(tbx)
            ld de,(tby)
            call .box
            ret nc
            ld hl,(hx)              ; (not if we stand in it already)
            ld de,(hy)
            call .box
            ccf
            ret
.box:       push de
            ld e,(ix+1)
            ld d,(ix+2)
            call apart
            pop de
            ld b,20
            bit 0,(ix+6)
            jr z,.w
            ld b,8
.w:         cp b
            ret nc
            ld a,(ix+3)
            ld bc,5*256+7
            bit 0,(ix+6)
            jr z,.h
            ld bc,8*256+13
.h:         sub b
            ld l,a
            ld h,0
            push bc
            call apart
            pop bc
            cp c
            ret

; ---------------------------------------------------------------- the action button: chests, locks, signs.  C = that was it
d_use:      ld hl,.one
            jp d_each
.one:       ld a,(ix+0)
            dec a
            jr z,.lock
            cp 2
            jr z,.chest
            cp 8
            jr z,.sign
            or a
            ret
.sign:      call thingat
            ld bc,14*256+12
            call hnear
            ret nc
            ld hl,(dh_signs)
            ld e,(ix+5)
            ld d,0
            add hl,de
            add hl,de
            call found_say
            scf
            ret
.lock:      call d_shut
            ret z
            call thingat
            ld bc,26*256+20
            call hnear
            ret nc
            call mykeys
            ld a,(hl)
            or a
            jr z,.nokey
            dec (hl)
            ld a,(ix+4)
            call f_set
            call panel_make
            ld a,12
            call sfx
            scf
            ret
.nokey:     ld hl,P_LOCKED
            call found_say
            scf
            ret
.chest:     call chestthere
            ret z
            ld a,(ix+4)
            call f_test
            jr nz,.not
            call thingat
            ld bc,14*256+11
            call hnear
            ret nc
            ld a,(ix+4)
            call f_set
            ld a,(ix+5)
            or a
            jr z,.key
            dec a
            jr z,.honey
            dec a
            jr z,.edge
            ld a,(dung)             ; a piece of the lullaby
            ld b,a
            xor a
            scf
.b:         rla
            djnz .b
            ld hl,notes
            or (hl)
            ld (hl),a
            ld a,(dung)
            ld (newpart),a
            ld hl,ages
            dec a                   ; the Ear's lets the glass turn to the Crown Age, the Heart's to the Gone
            jr nz,.a3
            set 0,(hl)
.a3:        cp 2
            jr nz,.a0
            set 1,(hl)
.a0:        ld hl,P_NOTE
            call found
            ld a,255
            ld (goto),a
            scf
            ret
.key:       call mykeys
            inc (hl)
            ld hl,P_KEY
            jr .say
.honey:     ld a,(honey)
            or a
            jr nz,.jar
            inc a
            ld (honey),a
.jar:            ld a,(lifemax)
            ld (hlife),a
            ld hl,P_HONEY3
            jr .say
.edge:      ld a,1
            ld (edge),a
            ld hl,P_EDGE
.say:       push hl
            call sv_save
            pop hl
            call found
            scf
            ret
.not:       or a
            ret
; NZ = this chest is there.  The one with the lullaby is not, until the fight is over
chestthere: ld a,(ix+5)
            cp 3
            jr z,.n
            or 1
            ret
.n:         ld a,BOSSF
            jp f_test

; ---------------------------------------------------------------- drawing
; A blow that does no harm: it glances off, and throws us back
b_no:       ld hl,(bx)
            ld de,(by)
            call struck
            ld a,$84
            ld (sparkt),a
            ld a,(hdir)
            xor 1
            ld (hkdir),a
            ld a,4
            ld (hknock),a
            ld a,18
            jp sfx
d_draw:     call b_life
            ld hl,.one
            jp d_each
.one:       ld a,(ix+0)
            cp 3
            jr c,.gate
            jr z,.chest
            cp 6
            jr c,.chime
            sub 7
            cp 2                    ; a plate, once it is down
            ret nc
            ld a,(ix+4)
            call f_test
            ret z
            call thingat
            ld b,h
            ld c,l
            dec de
            ld hl,A_DOWN
            jr .dr
.gate:      call d_shut
            ret z
            call thingat
            ld b,h
            ld c,l
            ld hl,A_BARS
            bit 0,(ix+6)
            jr z,.wide
            inc hl
            inc hl
.wide:      push ix
            call draw
            pop ix
            ld a,(ix+0)
            dec a
            jr nz,.ok
            call thingat
            ld b,h
            ld c,l
            dec de
            dec de
            dec de
            ld hl,A_LOCK
.dr:        call draw
.ok:        or a
            ret
.chest:     call chestthere
            ret z
            ld a,(ix+4)
            call f_test
            ld hl,A_CHEST
            jr z,.dt
            inc hl
            inc hl
.dt:        push hl
            call thingat
            ld b,h
            ld c,l
            pop hl
            jr .dr
.chime:     ld c,a                  ; 4 a chime, 5 the drum: struck, they shine
            ld a,(ringing)
            or a
            jr z,.dark
            ld a,(ringwhat)
            sub (ix+5)
            jr nz,.dark
            ld hl,(dh_chime)
            inc hl
            inc hl
            ld a,c
            cp 4
            jr z,.dt
.dark:      ld hl,(dh_chime)
            ld a,c
            cp 4
            jr z,.dt
            ld hl,(dh_drum)
            jr .dt

; what a place says when the glass, or the scrap, is of no use in it
d_glass:    ld hl,P_NOGLASS
            jp found_say
d_look:     jp pause
            include "../build/art_dung.inc"
