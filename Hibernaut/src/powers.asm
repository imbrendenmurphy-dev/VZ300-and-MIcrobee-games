; =====================================================================
;  What the hibernaut finds: the arc, the lamp, the picks, the fins, the line, the coat, second wind, the breaker, the damper.  And what spits.
; =====================================================================
ARCT        equ 16                  ; pictures of holding fire before the arc comes
RUNT        equ 12                  ; pictures of running before the dash

; ---------------------------------------------------------------- time: 25 pictures a second; and the race at the end
clock:      ld hl,ticks
            inc (hl)
            ld a,(hl)
            cp 25
            ret c
            ld (hl),0
            inc hl
            inc (hl)                ; secs
            ld a,(hl)
            cp 60
            jr c,.race
            ld (hl),0
            ld hl,(mins)
            inc hl
            ld (mins),hl
.race:      call racing
            ret nz
            ld hl,raceleft
            ld a,(hl)
            or a
            ret z
            dec (hl)
            jr nz,.show
            ld a,2
            ld (goto),a
.show:      ld a,(raceleft)
            cp 11
            ld a,F_TICK
            call c,sfx
            ld a,(raceleft)
            and 7
            jr nz,.noshake
            ld a,6                  ; the ark shakes itself awake
            ld (shake),a
            ld a,F_BOOM
            call sfx
.noshake:   ld hl,panwant+18
            ld b,14
.sp:        ld (hl),G_SP
            inc hl
            djnz .sp
            ld a,(raceleft)
            ld hl,panwant+28
            ld (hl),0
            cp 100
            jr c,.two
            inc (hl)
            sub 100
.two:       inc hl
            jp two

; ---------------------------------------------------------------- where it is dark, or too cold, or too hot
zones:      ld a,(blink)
            and 3
            jr nz,.same
            ld ix,(rg_zones)
.l:         ld a,(ix+0)
            or a
            jr z,.set
            inc ix
            call inbox
            jr c,.in
            ld de,8
            add ix,de
            jr .l
.in:        ld a,(ix-1)
.set:       ld (zone),a
            ld a,(blink)            ; and which corner of the map this is
            and 12
            call z,see
.same:      ld a,(zone)
            or a
            ret z
            ld hl,got+P_LAMP
            dec a
            jr z,.k
            ld hl,got+P_COAT
.k:         ld a,(hl)
            or a
            ret nz
            ld hl,drain             ; without what it needs, our heat goes
            inc (hl)
            ld a,(hl)
            cp 24
            ret c
            ld (hl),0
            ld a,F_HURT
            call sfx
            ld hl,hlife
            ld a,(hl)
            or a
            ret z
            dec (hl)
            jp nz,panel_make
            ld a,2
            ld (goto),a
            jp panel_make
see:        ld hl,(hy)
            dec hl
            ld a,l
            add a,a
            rl h
            add a,a
            rl h                    ; H = row / 64
            ld c,h
            ld a,(region)
            ld e,a
            add a,a
            add a,e
            add a,a                 ; x 6
            add a,c
            ld e,a
            ld d,0
            ld hl,(hx)
            add hl,hl
            ld a,h
            and 7
            call bitof
            ld hl,visited
            add hl,de
            or (hl)
            ld (hl),a
            ret

; ---------------------------------------------------------------- the picks.  Is there ice where we press?  C = yes, and we hang on it
icegrab:    ld a,(got+P_PICKS)
            or a
            ret z
            ld a,(hwet)
            or a
            ret nz
            ld a,(hmant)
            or a
            ret nz
            ld a,(hmode)            ; from a jump; or from the floor, looking up
            dec a
            jr z,.air
            ld a,(held)
            rrca
            ret nc
.air:       ld a,(held)
            and 12
            ret z
            cp 12
            jr z,.no
            ld c,0
            bit 3,a
            jr nz,.r
            inc c
.r:         ld a,c
            ld (hside),a
            ld de,-6
            call beside
            cp 6
            jr nz,.no
            ld a,(hcurl)
            or a
            jr nz,.no
            ld a,3
            ld (hmode),a
            xor a
            ld (hvx),a
            ld (hyf),a
            ld (hwind),a
            ld (hdash),a
            ld (hrun),a
            ld (hknock),a
            ld (jbuf),a
            ld h,a
            ld l,a
            ld (hvy),hl
            ld a,(hside)            ; we look away from it: that is where we can shoot
            xor 1
            ld (hface),a
            ld a,F_GLANCE
            call sfx
            scf
            ret
.no:        or a
            ret
; What is beside us, at the side (hside), DE rows from our feet?  -> A
beside:     ld hl,(hy)
            add hl,de
            ex de,hl
            ld hl,(hx)
            ld a,(hside)
            or a
            ld bc,4
            jr z,.r
            ld bc,-5
.r:         add hl,bc
            jp cellat
icing:      ld a,(hside)
            xor 1
            ld (hface),a
            ld a,(jbuf)
            or a
            jr z,.no
            xor a                   ; off it, and away
            ld (jbuf),a
            inc a
            ld (hmode),a
            ld hl,$FAC0
            ld (hvy),hl
            ld a,(hside)
            or a
            ld a,-4
            jr z,.w
            ld a,4
.w:         ld (hvx),a
            ld a,5
            ld (hknock),a
            ld a,F_JUMP
            jp sfx
.no:        ld a,(held)
            ld c,a
            rrca
            jr nc,.nup
            ld b,3
.u:         push bc
            ld de,-7
            call beside
            cp 6
            jr nz,.over
            ld de,(hy)
            dec de
            ld hl,(hx)
            ld b,TALL
            call fits
            jr c,.stopu
            ld (hy),de
            pop bc
            djnz .u
            ld a,(hy)
            and 7
            ld a,F_STEP
            call z,sfx
            ret
.stopu:     pop bc
            ret
.over:      pop bc                  ; the top: a hop, and on
            cp 1
            ret z
            ld hl,$FC00
            ld (hvy),hl
            ld a,1
            ld (hmode),a
            ld a,9
            ld (hmant),a
            ld a,F_JUMP
            jp sfx
.nup:       bit 1,c
            jr z,.hang
            ld b,3
.d:         push bc
            ld hl,(hx)
            ld de,(hy)
            call floorat
            pop bc
            jr c,.floor
            inc de
            ld (hy),de
            djnz .d
.hang:      ld de,-6                ; still ice?
            call beside
            cp 6
            ret z
.fall:      ld a,1
            ld (hmode),a
            ld hl,0
            ld (hvy),hl
            ret
.floor:     xor a
            ld (hmode),a
            ret

; ---------------------------------------------------------------- second thoughts about running: B = where we want to go.  Keeps BC
dashing:    ld a,(got+P_BREAKER)
            or a
            ret z
            ld a,b
            or a
            jr z,.off
            ld a,(hcurl)
            ld hl,hwet
            or (hl)
            jr nz,.off
            ld a,(hvx)
            or a
            jr z,.off
            xor b
            jp m,.off
            ld a,(hmode)
            or a
            ret nz                  ; (in the air it goes on as it was)
            ld hl,hrun
            ld a,(hl)
            cp RUNT
            jr nc,.on
            inc (hl)
            ret
.on:        ld a,(hdash)
            or a
            ret nz
            inc a
            ld (hdash),a
            ld a,F_DASH
            jp sfx
.off:       xor a
            ld (hrun),a
            ld (hdash),a
            ret

; ---------------------------------------------------------------- the arc: stand still and hold fire.  C = it is at work, no shots now
arc:        ld a,(got+P_ARC)
            or a
            ret z
            ld a,(held)
            and $1D                 ; fire, and neither up nor to a side
            cp 16
            jp nz,.off
            ld a,(hmode)
            ld hl,hvx
            or (hl)
            jp nz,.off
            ld hl,arct
            ld a,(hl)
            cp ARCT
            jr nc,.on
            inc (hl)
            or a
            ret                     ; (until then shots, as ever)
.on:        ld hl,arca
            inc (hl)
            ld a,(hl)
            and 3
            ld a,F_ARC
            call z,sfx
            ld a,(blink)
            and 1
            add a,a
            add a,2                 ; the second, or the fourth knot
            call knot
            ld (bx),bc
            ld (by),de
            ld ix,nearl             ; whoever is near
.e:         push ix
            pop hl
            ld de,(nearp)
            or a
            sbc hl,de
            jr nc,.ed
            push ix
            ld e,(ix+0)
            ld d,(ix+1)
            push de
            pop ix
            ld a,(ix+0)
            or a
            jr z,.en
            cp 4
            jr z,.en
            cp 5
            jr z,.en
            ld a,(ix+8)             ; (still smarting)
            or a
            jr nz,.en
            ld l,(ix+1)
            ld h,(ix+2)
            ld e,(ix+3)
            ld d,(ix+4)
            dec de
            dec de
            dec de
            dec de
            ld bc,13*256+11
            call bnear
            jr nc,.en
            ld (ix+8),5
            ld a,F_HIT
            call sfx
            dec (ix+6)
            call z,ent_dies
.en:        pop ix
            inc ix
            inc ix
            jr .e
.ed:        ld a,(blink)            ; dead machines nearby?
            and 7
            jr nz,.yes
            ld hl,(rg_walls)
.w:         ld a,(hl)
            or a
            jr z,.yes
            ld (wbit),a
            inc hl
            push hl
            ld a,(broken)
            ld e,a
            ld a,(wbit)
            and e
            jr nz,.wn
            ld a,(hl)
            cp 9
            jr nz,.wn
            ld de,5
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (bx),de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld hl,-7
            add hl,de
            ld (by),hl
            ld bc,34*256+28
            call hnear
            jr nc,.wn
            pop hl
            ld a,F_FOUND
            call sfx
            call openwall
            jr .yes
.wn:        pop hl
            ld de,9
            add hl,de
            jr .w
.off:       xor a
            ld (arct),a
            ret
.yes:       scf
            ret
; Knot A (1 to 5) of the arc -> BC, DE, where it is
knot:       ld b,a
            ld a,(arca)
            and 15
            add a,a
            ld e,a
            ld d,0
            ld hl,ARCV
            add hl,de
            ld c,(hl)
            inc hl
            ld e,(hl)               ; so many dots, so many rows for each knot
            ld a,(hface)
            or a
            jr z,.r
            ld a,c
            neg
            ld c,a
.r:         xor a
            ld d,a
.m:         add a,c
            ld h,a
            ld a,d
            add a,e
            ld d,a
            ld a,h
            djnz .m
            ld h,d
            call sext               ; A = dots
            push hl
            ld hl,(hx)
            add hl,de
            ld b,h
            ld c,l
            pop hl
            ld a,h
            call sext
            ld hl,(hy)
            add hl,de
            ld de,-7
            add hl,de
            ex de,hl
            ret
ARCV:       db 7,1, 7,0, 7,-1, 7,-2, 6,-3, 5,-4, 3,-5, 1,-5, -1,-5, -3,-5, -5,-4, -6,-3, -7,-2, -7,-1, -7,0, 0,-5
arcdraw:    ld a,5
.l:         push af
            call knot
            ld a,(blink)            ; it is never quite still
            ld l,a
            pop af
            push af
            add a,l
            and 1
            jr z,.k
            inc de
            inc de
.k:         call lines_of.dot
            pop af
            dec a
            jr nz,.l
            ret

; ---------------------------------------------------------------- what stands there and spits; and what it spat
spitter:    ld a,(ix+9)             ; it swells first
            or a
            jr z,.wait
            dec (ix+9)
            jp nz,thing.touch
            ld b,ENTS               ; room for one more?
            ld hl,ents
            ld de,ESIZE
.f:         ld a,(hl)
            or a
            jr z,.free
            add hl,de
            djnz .f
            jp thing.touch
.free:      ld a,F_SHOT
            call sfx
            push hl
            ld (hl),7
            inc hl
            ld a,(ix+1)
            ld (hl),a
            inc hl
            ld a,(ix+2)
            ld (hl),a
            inc hl
            ex de,hl
            ld l,(ix+3)
            ld h,(ix+4)
            ld bc,-7
            add hl,bc
            ex de,hl
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (hl),0               ; time
            inc hl
            ld (hl),1
            inc hl
            push hl
            ld hl,(hx)
            ld de,(bx)
            call apart
            pop hl
            ld a,(sidebit)
            ld (hl),a
            inc hl
            ld (hl),0
            inc hl
            ld (hl),-4
            pop hl
            jp thing.touch
.wait:      ld a,(ix+5)
            and 31
            jp nz,thing.touch
            ld bc,90*256+50
            call hnear
            jp nc,thing.touch
            ld (ix+9),12
            jp thing.touch
spat:       ld a,(ix+5)
            cp 90
            jr nc,.gone
            and 1
            jr nz,.nog
            ld a,(ix+9)
            cp 5
            jr z,.nog
            inc (ix+9)
.nog:       ld de,2
            ld a,(ix+7)
            or a
            jr z,.r
            ld de,-2
.r:         call thing.shift
            ld a,(ix+9)
            call sext
            ld l,(ix+3)
            ld h,(ix+4)
            add hl,de
            ld (ix+3),l
            ld (ix+4),h
            dec hl
            dec hl
            ex de,hl
            ld l,(ix+1)
            ld h,(ix+2)
            call cellat
            call stops
            jr c,.gone
            ld bc,8*256+9
            call hnear
            ret nc
            call hurt
.gone:      ld (ix+0),4
            ld (ix+5),0
            ld (ix+9),0
            ret
