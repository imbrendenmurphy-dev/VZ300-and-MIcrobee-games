; =====================================================================
;  In the drowned places (tools/dungeon.py).   KIND 1 the conch turns the tide   2 vanes turn the wind   3 levers let the light in   4 she rolls by herself   5 bells cool the lava, for a while   6 the conch again
;  GUARD: here is the guardian.  WANT: the state that dazes it, 2 any.  GFLAG: up when it is beaten
; =====================================================================
k_tick:
            IF KIND==4
            ld hl,rollt             ; the ship rolls, every six seconds
            dec (hl)
            jr nz,.nr
            ld (hl),150
            ld a,FX_WAVE
            call sfx
            call turnit
.nr:        ld a,(rollt)
            cp 25
            ld a,FX_DRIP
            call z,sfx              ; (one hears it coming)
            ENDIF
            IF KIND==5
            ld a,(s_tide)           ; the lava is only cool for eight seconds
            or a
            jr z,.nc
            ld a,(still)            ; (and it holds its breath, too)
            or a
            jr nz,.nc
            ld hl,rollt
            dec (hl)
            ld a,(hl)
            jr nz,.tk
            call turnit
            jr .nc
.tk:        cp 50
            jr nc,.nc
            and 15
            ld a,FX_TICK
            call z,sfx
.nc:
            ENDIF
            IF GUARD==1
            ld ix,ent
            ld b,ENTS
.g:         ld a,(ix+0)
            cp T_OWN
            jp z,guard
            ld de,ENTN
            add ix,de
            djnz .g
            ENDIF
            ret
; what a vane, a lever, a bell does
turn:       ld a,FX_CLANK
            call sfx
            IF KIND==5
            ld a,250
            ld (rollt),a
            ld a,1                  ; (cool already: a little longer, and the Keeper sets again)
            ld (turned),a
            ld a,(s_tide)
            or a
            ret nz
            ENDIF
turnit:     call flip
            ld a,1
            ld (turned),a
            IF KIND==4
            ld a,(heavy)            ; and we slide to the other side
            or a
            jr nz,.w
            ld b,9
.sl:        push bc
            ld a,(s_tide)
            add a,a
            add a,a
            sub 2
            ld hl,hx+0
            add a,(hl)
            ld c,a
            ld a,(hy)
            ld b,a
            call standable
            jr nz,.st
            ld a,c
            ld (hx),a
            call camera
            call compose
            call present
            ld hl,clock
            inc (hl)
.st:        pop bc
            djnz .sl
.w:
            ENDIF
            ld a,(washed)           ; nothing under our feet any more: that hurts a little
            or a
            ret z
            ld hl,s_hearts
            dec (hl)
            ld a,30
            ld (hurt),a
            ld a,FX_HURT
            jp sfx
; the conch: only where there is a tide
            IF (KIND==1)+(KIND==6)
k_flip:     ld a,1
            ld (turned),a
            jp tideturn
            ENDIF
weigh:      ld a,1
            ld (heavy),a
            ret
rollt:      db 150
turned:     db 0
            IF KIND==3
            include "dark.asm"
            ENDIF
            IF GUARD==1
; ---------------------------------------------------------------- the guardian (IX): 4 time, 5 dazed.  It has to be dazed before a blow counts; three of them
DAZE        equ 125                 ; how long it lies, in pictures; and longer (30, four times at most) for every time it has beaten us
guard:      ld a,(shown)
            inc a
            jr nz,.old
            ld a,(s_wound)          ; it has beaten us, and is still sore
            ld b,a
            srl a
            srl a
            cp KIND
            ld a,b
            jr z,.sore
            xor a                   ; (another one: all begins anew)
            ld (s_tries),a
            ld a,KIND*4+3
            ld (s_wound),a
.sore:      ld hl,s_tries
            inc (hl)
            dec (hl)
            jr nz,.keep
            ld a,KIND*4+3           ; (we only went out, and in again)
            ld (s_wound),a
.keep:      and 3
            ld (ghp),a
.old:       ld a,(ghp)              ; its name and what is left of it stand on the panel
            ld hl,shown
            cp (hl)
            jr z,.told
            ld b,(hl)
            call tell
            inc b
            jr nz,.told
            ld hl,t_gsee            ; we have just come in: what we see; and what to do, if it has beaten us before
            ld a,(s_tries)
            or a
            jp z,talk
            ld hl,t_gdo
            jp talk
.told:
            ld hl,turned
            ld a,(hl)
            ld (hl),0
            or a
            jr z,.same
            IF WANT<2
            ld a,(s_tide)
            cp WANT
            jr nz,.same
            ENDIF
            ld (ix+5),1             ; (down already?  Then for a while longer)
            ld a,(s_tries)
            cp 4
            jr c,.t4
            ld a,4
.t4:        ld b,a
            ld a,DAZE
.t1:        inc b
            dec b
            jr z,.t0
            add a,30
            dec b
            jr .t1
.t0:        ld (ix+4),a
            sub 4
            ld (soon),a
            xor a
            ld (dull),a
            ld a,FX_LOST
            call sfx
            ld hl,m_daze
            ld bc,250
            call message
.same:      ld a,(ix+5)
            or a
            jp z,.up
            dec (ix+4)              ; ---- dazed
            jr nz,.on
            ld (ix+5),0
            ld (ix+4),20
            ld hl,0
            ld (msgt),hl
            IF KIND==3
            ld a,(s_tide)           ; it puts the light out
            or a
            ret z
            call flip
            ENDIF
            ret
.on:        ld c,(ix+1)             ; over a wall or a hole?  It comes down where one can get at it
            ld b,(ix+2)
            call standable
            jr z,.lies
            ld a,(hx)
            call .tox
            ld (ix+1),a
            ld a,(hy)
            call .toy
            ld (ix+2),a
.lies:      ld a,(ix+4)             ; a tick, and faster when it is about to get up
            cp 40
            ld b,15
            jr nc,.tk
            ld b,7
.tk:        and b
            ld a,FX_TICK
            call z,sfx
            ld a,(ix+4)
            ld hl,soon              ; (the blow that did it is over)
            cp (hl)
            ret nc
            call .hit
            ret nz
            call hitting
            ld a,FX_OUCH
            call sfx
            ld (ix+5),0
            ld (ix+4),20
            ld a,24
            ld (reel),a
            ld hl,ghp
            dec (hl)
            ld hl,s_wound
            dec (hl)
            ld a,(ghp)
            ld hl,m_two
            cp 2
            jr z,.say
            ld hl,m_one
            or a
            jr nz,.say
            ld hl,shown
            call tell
            xor a
            ld (s_tries),a
            ld (s_wound),a
            ld hl,m_beat
            ld bc,110
            call message
            ld (ix+0),T_PUFF        ; ---- and that was that
            ld (ix+4),20
            ld a,GFLAG
            call flagat
            or (hl)
            ld (hl),a
            ld a,FX_GONE
            call sfx
            ld a,SONG_FOUND
            ld hl,muson
            bit 0,(hl)
            call nz,fanfare
            jp keep
.say:       ld bc,75
            jp message
.up:        ld hl,reel              ; the blow has told: it is thrown back, and blinks
            ld a,(hl)
            or a
            jr z,.st
            dec (hl)
            cp 17
            ret c
            ld a,(hx)
            cp (ix+1)
            ld a,2
            jr c,.aw
            ld a,-2
.aw:        add a,(ix+1)
            ld c,a
            ld b,(ix+2)
            call standable
            ret nz
            ld (ix+1),c
            ret
.st:        ld a,(still)
            or a
            ret nz
            ld a,(hurt)             ; it does not feel a thing
            or a
            jr nz,.nk
            call .hit
            jr nz,.nk
            ld a,FX_CLANK
            call sfx
            call hint
.nk:        ld a,(ix+4)             ; (our blow has just landed: it reels, and does not hurt us in the same moment)
            cp 31
            jr nc,.go1
            call near
            call z,bite
            ld hl,dull              ; a good while, and it has not been down: we say how, unasked
            inc (hl)
            ld a,(hl)
            cp 200
            call z,hint
.go1:       ld a,(ix+4)
            or a
            jr z,.go
            dec (ix+4)
            ret
.go:        ld a,(s_tries)          ; the less is left of it, the slower it comes; and after two defeats, and after four, it is in less of a hurry
            srl a
            cp 3
            jr c,.g1
            ld a,2
.g1:        ld b,a
            ld a,(ghp)
            sub b
            jr z,.g2
            jr nc,.g3
.g2:        ld a,1
.g3:        ld b,a
            ld a,(clock)
            and 3
            cp b
            jr z,.slow
            jr nc,.slow
            IF (KIND==1)+(KIND==4)+(KIND==5)
            jr .walk
            ELSE
            jr .fly
            ENDIF
.slow:      ld a,(clock)
            and 63
            ret nz
            ld (ix+4),16            ; (it stops to think)
            ret
.fly:       ld a,(clock)            ; round and round us, and nearer
            add a,a
            add a,a
            ld l,a
            ld h,HIGH(COST)
            ld a,(hl)
            sra a
            sra a
            ld hl,hx+0
            add a,(hl)
            call .tox
            ld (ix+1),a
            ld a,(clock)
            and 1
            ret z
            ld a,(clock)
            add a,a
            ld l,a
            ld h,HIGH(COST)
            ld a,(hl)
            sra a
            sra a
            ld hl,hy+0
            add a,(hl)
            call .toy
            ld (ix+2),a
            ret
.walk:      ld a,(hx)
            call .tox
            ld c,a
            ld b,(ix+2)
            call standable
            jr nz,.nx
            ld (ix+1),c
.nx:        ld a,(clock)
            and 1
            ret z
            ld a,(hy)
            call .toy
            ld b,a
            ld c,(ix+1)
            call standable
            ret nz
            ld (ix+2),b
            ret
; from where it is one step (two dots) towards A
.tox:       and $FE
            ld b,a
            ld a,(ix+1)
            cp b
            ret z
            jr c,.r
            sub 2
            ld (ix+3),1
            ret
.r:         add a,2
            ld (ix+3),0
            ret
.toy:       ld b,a
            ld a,(ix+2)
            cp b
            ret z
            jr c,.d
            dec a
            ret
.d:         inc a
            ret
; does a blow land on it?  It is wider than a crab
.hit:       call struck
            ret z
            ld a,(ix+1)
            push af
            sub 8
            ld (ix+1),a
            call struck
            jr z,.h
            ld a,(ix+1)
            add a,16
            ld (ix+1),a
            call struck
.h:         pop bc
            ld (ix+1),b
            ret
near:       ld a,(hx)
            sub (ix+1)
            call abs
            cp 13
            jr nc,.no
            ld a,(hy)
            sub (ix+2)
            call abs
            cp 9
            jr nc,.no
            xor a
            ret
.no:        or 1
            ret
; it hurts us; and then it stands back a moment, and so may we
bite:       ld a,(hurt)
            or a
            ret nz
            call touched
            ld a,(hurt)
            cp 30
            ret nz
            ld (ix+4),50            ; (up to 31 it cannot hurt us at all)
            ld a,(s_hearts)
            or a
            ret nz
            ld hl,s_tries
            inc (hl)
            ret nz
            dec (hl)
            ret
; what might help
hint:       ld hl,m_no
            ld a,(s_tide)
            cp WANT
            jr nz,.no1
            ld hl,m_no2
.no1:       xor a
            ld (dull),a
            ld bc,120
            jp message
dull:       db 100
soon:       db 0
ghp:        db 3
shown:      db 255
reel:       db 0
; the panel: the name, and a heart for every blow it can still take; once there are none the place has its own name again
tell:       push bc
            call .tell
            pop bc
            ret
.tell:      ld (hl),a
            ld c,a
            ld de,P_NAMES
            call .one
            ld de,P_NAMES+PLACEN
.one:       ld hl,bname
            ld a,c
            or a
            jr nz,.n
            ld hl,bhome
.n:         push bc
            ld bc,13
            ldir
            pop bc
            ld a,c
            or a
            ret z
            ld hl,-4
            add hl,de
            ld b,3
.h:         ld a,c
            or a
            ld (hl),G_NOHEART
            jr z,.e
            dec c
            ld (hl),G_HEART
.e:         inc hl
            djnz .h
            ld a,(ghp)
            ld c,a
            ret
k_draw:     ld a,(reel)             ; it blinks when it has been hurt, as we do
            and 2
            ret nz
            ld c,(ix+1)
            ld b,(ix+2)
            ld a,(ix+5)
            and 127                 ; (bit 7: drawn already)
            jr nz,.dz
            ld a,(clock)
            rrca
            rrca
            rrca
            and 1
.p:         ld hl,gfigs
            push bc
            call pick
            pop bc
            jp put
.dz:        ld a,(ix+4)             ; dazed: down, and stars go round its head; it shakes before it gets up
            cp 30
            jr nc,.f
            and 2
            add a,c
            ld c,a
.f:         ld a,2
            call .p
            ld a,(clock)
            add a,a
            add a,a
            add a,a
            call .star
            add a,85
            call .star
            add a,86
.star:      push af
            ld l,a
            ld h,HIGH(COST)
            ld a,(hl)
            sra a
            sra a
            sra a
            and $FE
            add a,(ix+1)
            ld c,a
            ld a,l
            sub 64
            ld l,a
            ld a,(hl)
            sra a
            sra a
            sra a
            sra a
            sra a
            add a,(ix+2)
            sub 13
            ld b,a
            ld iy,S_STAR
            call put
            pop af
            ret
            ENDIF
