; TORWAKE: away from ourselves.  We fall, and a small light finds the way back to where we last rested, over all the land between;
; and from a lookout's top we look about.  At $D000 meanwhile; (the dungeon's own overlay is put by at STASH, for what it knew)
            include "../build/const.inc"
            include "../build/main.equ"
            org OVL
            jp fallen
            jp tower
            jp ride
fallen:     xor a                   ; nobody else is there any more
            ld (hswing),a
            ld (hinv),a
            ld (hwalk),a
            ld (fan),a
            ld b,30
.spin:      push bc                 ; round and round, slower
            call controls
            pop bc
            push bc
            ld hl,WAYS-1
            ld c,b
            ld b,0
            add hl,bc
            ld a,(hl)
            ld (hdir),a
            call view
            call draw_hero
            call present
            pop bc
            djnz .spin
            ld a,8                  ; down
            call sfx
            ld b,14
.lie:       push bc
            call controls
            call view
            call lying
            call present
            pop bc
            djnz .lie
            ld a,(muson)
            or a
            ld hl,t_fell
            call nz,pl_go
            ld hl,m_dead
            call message
            ld a,(muson)
            or a
            ld a,TN_HOME
            call nz,tune_on
            ld hl,0                 ; it rises out of us
.rise:      push hl
            call controls
            call view
            call lying
            pop hl
            push hl
            call light
            call present
            pop hl
            dec hl
            ld a,l
            cp -12
            jr nz,.rise
            ld a,(dung)
            or a
            jr nz,.in
            ld a,(inside)
            or a
            jr z,.out
            xor a                   ; from a house or a cave: out at its door first
            ld (inside),a
            ld a,12
            call sfx
            ld a,6
            ld (flash),a
            ld hl,(outx)
            ld (hx),hl
            ld hl,(outy)
            ld (hy),hl
            call drop
            call set_sheet
            call forget_solid
            call forget
.out:       ld hl,(restx)
            ld de,(resty)
            jr .to
.in:        ld hl,(STASH+dh_x-DHEAD)
            ld a,(STASH+dh_y-DHEAD)
            ld e,a
            ld d,0
.to:        ld (tox),hl
            ld (toy),de
            ld hl,(hx)
            ld (old1+2),hl
            ld (old2+2),hl
            ld hl,(hy)
            ld (old1),hl
            ld (old2),hl
            ld hl,(hx)              ; how far is it?
            ld (frx),hl
            ex de,hl
            ld hl,(tox)
            call signed
            ld (dx),hl
            ld (dxs),a
            push hl
            ld hl,(hy)
            ld (fry),hl
            ex de,hl
            ld hl,(toy)
            call signed
            ld (dy),hl
            ld (dys),a
            add hl,hl
            pop de
            call atleast            ; HL = the longer way, a row counts for two dots
            ld de,24
            or a
            sbc hl,de
            jp c,.there
            add hl,de
            ld b,0                  ; a picture for every 12, 24 to 120 of them
            ld de,12
.n:         inc b
            or a
            sbc hl,de
            jr nc,.n
            ld a,b
            cp 24
            jr nc,.n1
            ld a,24
.n1:        cp 120
            jr c,.n2
            ld a,120
.n2:        ld e,a                  ; 65536 / that
            ld d,0
            ld hl,0
            ld bc,0
            or a
            sbc hl,de
.d:         inc bc
            or a
            sbc hl,de
            jr nc,.d
            ld (tinc),bc
            ld hl,0
.go:        ld de,(tinc)
            add hl,de
            jp c,.there
            push hl
            ld l,h                  ; slowly away, fast, slowly there
            ld h,0
            add hl,hl
            ld de,EASE
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (te),de
            ld bc,(dx)
            call part
            ld a,(dxs)
            ld de,(frx)
            call from
            res 0,l
            ld (hx),hl
            ld bc,(dy)
            ld de,(te)
            call part
            ld a,(dys)
            ld de,(fry)
            call from
            ld (hy),hl
            call controls
            call camera
            call view
            ld hl,(old2)            ; sparks where it has been
            ld bc,(old2+2)
            call spark
            ld hl,(old1)
            ld bc,(old1+2)
            ld (old2),hl
            ld (old2+2),bc
            call spark
            ld hl,(hy)
            ld (old1),hl
            ld hl,(hx)
            ld (old1+2),hl
            ld hl,-12
            call light
            call present
            pop hl
            ld a,(pressed)
            and 16
            jp z,.go
.there:     ld hl,(tox)
            ld (hx),hl
            ld hl,(toy)
            ld (hy),hl
            xor a
            ld (hdir),a
            ld hl,-12               ; and down, and there we are
.sink:      push hl
            call controls
            call camera
            call view
            pop hl
            push hl
            call light
            call present
            pop hl
            inc hl
            ld a,l
            cp 1
            jr nz,.sink
            ld a,8
            ld (flash),a
            ld a,(age)              ; in another age?
            ld hl,restage
            cp (hl)
            ld a,7
            jp nz,sfx
            ld a,17
            jp sfx
WAYS:       db 0,0,0,0,0,3,3,3,3,1,1,1,1,2,2,2,0,0,0,3,3,1,1,2,2,0,0,3,1,2        ; from the last to the first
spark:      ld de,-14
            add hl,de
            ex de,hl
            ld hl,A_SPARK
            jp draw
old1:       dw 0,0
old2:       dw 0,0
lying:      ld bc,(hx)
            ld de,(hy)
            ld hl,A_FALLEN
            jp draw
; The light, HL rows below our feet; it sways, and twinkles
light:      ld de,(hy)
            add hl,de
            ex de,hl
            ld hl,blink
            inc (hl)
            ld a,(hl)
            rrca
            rrca
            and 7
            ld hl,SWAY
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,(hl)
            push de
            call sext
            ld hl,(hx)
            add hl,de
            ld b,h
            ld c,l
            pop de
            ld hl,A_LIGHT
            ld a,(blink)
            and 4
            jp z,draw
            inc hl
            inc hl
            jp draw
SWAY:       db 0,2,4,2,0,-2,-4,-2
; HL - DE -> HL, always positive, and A = 1 if it was not
signed:     or a
            sbc hl,de
            ld a,0
            ret nc
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
            inc a
            ret
; HL = BC x DE / 65536
part:       ld hl,0
            ld a,16
.l:         srl d
            rr e
            jr nc,.k
            add hl,bc
.k:         rr h
            rr l
            dec a
            jr nz,.l
            ret
; DE + HL, or DE - HL if A
from:       or a
            jr nz,.m
            add hl,de
            ret
.m:         ex de,hl
            or a
            sbc hl,de
            ret
frx:        dw 0
fry:        dw 0
tox:        dw 0
toy:        dw 0
dx:         dw 0
dy:         dw 0
dxs:        db 0
dys:        db 0
tinc:       dw 0
te:         dw 0

; ---------------------------------------------------------------- up the lookout IX: the view draws back (from the last one, over all of the land, and then goes to look at something), and stops over the map
tower:      push ix
            call tune_here_up
            call towerfilm
            ld (film0),hl
            ld a,(ix+9)
            ld (farsee),a
            or a
            ld b,40                 ; so many pictures until it stands still over the map
            jr z,.f
            ld b,100
.f:         push bc
            push hl
            xor a
            call read_unit
            call controls
            call present
            pop hl
            pop bc
            inc hl
            ld a,(pressed)
            and 16
            jr nz,.there            ; (straight to it)
            djnz .f
; the map: all of the land in this age, five dots to one, a sheet like any other (the four ages side by side), laid on the canvases as we move
.there:     pop hl
            ld de,TOWERS
            or a
            sbc hl,de
            ld de,TLOOK
.w:         ld a,l
            sub 10
            jr c,.w1
            ld l,a
            ld a,e
            add a,8
            ld e,a
            jr nc,.w
            inc d
            jr .w
.w1:        ex de,hl
            ld de,homex             ; where the view stands to begin with, and we
            ld bc,8
            ldir
            ld hl,(homex)
            ld (mapx),hl
            ld hl,(homey)
            ld (mapy),hl
            ld a,99                 ; (nothing on it is ever another way)
            ld (sheet),a
            ld hl,MAPP
            ld (sh_piece),hl
            ld hl,0
            ld (sh_solid),hl
            ld hl,223
            ld (sh_last),hl
            call drop
            call forget
            call forget_solid
            ld hl,pan_look
            call panel_text
            xor a
            ld (speed),a
            ld (moved),a
.look:      call controls
            ld a,(held)
            and 15
            ld hl,speed
            jr nz,.move
            ld (hl),a
            jr .see
.move:      ld (moved),a
            ld b,a
            ld a,(hl)
            cp 6
            jr nc,.top
            inc (hl)
.top:       ld a,(hl)
            srl a
            inc a
            ld e,a                  ; so many rows, and twice as many dots
            ld d,0
            ld hl,(mapy)
            bit 0,b
            jr z,.nu
            or a
            sbc hl,de
            jr nc,.nu
            ld hl,0
.nu:        bit 1,b
            jr z,.nd
            add hl,de
            push de
            ld de,MAPDOWN
            call atmost
            pop de
.nd:        ld (mapy),hl
            sla e
            ld hl,(mapx)
            bit 2,b
            jr z,.nl
            or a
            sbc hl,de
            jr nc,.nl
            ld hl,0
.nl:        bit 3,b
            jr z,.nr
            add hl,de
            ld de,MAPRIGHT
            call atmost
.nr:        ld (mapx),hl
.see:       call mapview
            ld a,(moved)            ; from the coast, the first time we look: it has a face
            or a
            jr nz,.nosay
            ld a,(farsee)
            or a
            jr z,.nosay
            ld a,(age)
            cp 3
            jr z,.nosay             ; (there is no hill to see)
            ld hl,t_nohill
            ld de,BUF+49*32+5
            call print
.nosay:     call present
            ld a,(pressed)
            and 16
            jp z,.look
.home:      ld hl,(mapx)            ; back to where it stood
            ld de,(homex)
            ld c,8
            call nearer
            ld (mapx),hl
            push af
            ld hl,(mapy)
            ld de,(homey)
            ld c,4
            call nearer
            ld (mapy),hl
            pop bc
            or b
            jr z,.down
            call controls
            call mapview
            call present
            jr .home
.down:      ld a,(farsee)           ; and it closes in on the lookout again: the same pictures the other way round, every other one
            or a
            ld b,39
            jr z,.back
            ld b,99
.back:      push bc
            ld l,b
            ld h,0
            ld de,(film0)
            add hl,de
            xor a
            call read_unit
            call controls
            call present
            pop bc
            ld a,(pressed)
            and 16
            jr nz,.near
            dec b
            jr z,.near
            djnz .back
.near:      call drop
            call set_sheet
            call forget
            jp forget_solid
; HL goes up to C nearer to DE.  A = 0: it is there already
nearer:     or a
            sbc hl,de
            ld a,h
            or l
            jr nz,.go
            ex de,hl
            ret
.go:        ld b,0
            bit 7,h
            jr nz,.up
            sbc hl,bc               ; (no carry here)
            jr nc,.k
            ld hl,0
            jr .k
.up:        add hl,bc
            jr nc,.k
            ld hl,0
.k:         add hl,de
            or 1
            ret
; The map as we have moved it, and a light where we stand
mapview:    ld a,(age)              ; (512 dots for each age)
            add a,a
            ld hl,(mapx)
            add a,h
            ld h,a
            ld (camx),hl
            ld hl,(mapy)
            ld (camy),hl
            call prefetch
            call fetch
            call complete
            call copyview
            ld hl,blink
            inc (hl)
            ld a,(age)
            add a,a
            ld bc,(lightx)
            add a,b
            ld b,a
            ld de,(lighty)
            ld hl,A_LIGHT
            ld a,(blink)
            and 8
            jp z,draw
            inc hl
            inc hl
            jp draw
; Up, out of the picture; then the lookout's own film the other way round, down to its door
ride:       ld a,7
            call sfx
            xor a
            ld (hswing),a
            ld (hdir),a
            ld a,(muson)            ; with music it is a film, and we go up faster
            or a
            ld b,32
            jr z,.up
            ld b,13
.up:        push bc
            call controls
            ld hl,blink
            inc (hl)
            call view
            pop bc
            push bc
            ld a,(muson)
            or a
            ld a,13
            ld c,4
            jr nz,.f
            ld a,32
            ld c,2
.f:         sub b
            dec c
            dec c
            jr z,.x2
            add a,a
.x2:        add a,a
            ld e,a
            ld d,0
            ld hl,(hy)
            or a
            sbc hl,de
            ex de,hl
            push de
            ld bc,(hx)
            ld hl,A_HERO
            call draw
            pop de
            ld hl,-9
            add hl,de
            ex de,hl
            ld bc,(hx)
            call flap
            call draw
            call present
            pop bc
            djnz .up
            call drop
            ld a,(muson)
            or a
            call nz,nearest         ; (from where we are now)
            ld a,(bto)
            add a,a                 ; x 10
            ld l,a
            add a,a
            add a,a
            add a,l
            ld e,a
            ld d,0
            ld ix,TOWERS
            add ix,de
            call ixplace
            ld (hx),hl
            ex de,hl
            ld de,6
            add hl,de
            ld (hy),hl
            ld a,(muson)
            or a
            jp nz,soar
            call towerfilm
            ld de,40
            add hl,de
            ld b,41
.down:      push bc
            push hl
            xor a
            call read_unit
            ld hl,blink
            inc (hl)
            call flap
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            push hl
            pop ix
            ld bc,18*256+56
            call sprite
            call present
            pop hl
            dec hl
            pop bc
            djnz .down
            call forget
            call forget_solid
            call lie_down
            xor a
            ld (scan),a
            ld (rockt),a
            ld (hearttab),a
            ld (shott),a
            ld (hknock),a
            ld a,40
            ld (hinv),a
            ld a,5
            call sfx
            ret
; ---- the same as a film: one for each way there is, from each lookout's part of the land to each of the four, in each age (tools/scenes8.py)
; Which lookout is nearest?  -> (bfrom)
nearest:    ld ix,TOWERS
            ld bc,NTOWERS*256
            ld hl,$FFFF
            ld (best),hl
.l:         push bc
            call ixplace            ; HL, DE
            push de
            ld de,(hx)
            call signed
            ex (sp),hl
            ld de,(hy)
            call signed
            pop de
            push hl                 ; a row counts for three halves of a dot
            srl h
            rr l
            add hl,de
            pop de
            add hl,de
            ld de,(best)
            or a
            push hl
            sbc hl,de
            pop hl
            pop bc
            jr nc,.no
            ld (best),hl
            ld a,c
            ld (bfrom),a
.no:        inc c
            ld de,10
            add ix,de
            djnz .l
            ret
best:       dw 0
bfrom:      db 0
; The game waits in the tunes' page (see cutscene and back_in in ov_title.asm), with us at the other end already
soar:       xor a
            ld (scan),a
            ld (rockt),a
            ld (hearttab),a
            ld (shott),a
            ld (hknock),a
            ld a,40
            ld (hinv),a
            ld a,(age)              ; 16 to an age, 4 to a lookout
            add a,a
            add a,a
            ld hl,bfrom
            add a,(hl)
            add a,a
            add a,a
            ld hl,bto
            add a,(hl)
            add a,FILM_RIDE
            ld (fclip),a
            ld a,(slot)
            ld (fslot),a
            call tune_off
            ld hl,sv0
            ld de,songbuf
            ld bc,varsend-sv0
            ldir
.again:     xor a
            ld hl,PLAYU
            ld de,$8000
            ld b,2
            call r_load
            jr c,.again
            xor a
            ld hl,KERNU
            ld de,KERN_ORG
            ld b,8
            call r_load
            jr c,.again
            jp $8000
flap:       ld hl,A_WINGS           ; its wings, up or down
            ld a,(blink)
            and 4
            ret z
            inc hl
            inc hl
            ret
homex:      dw 0
homey:      dw 0
lightx:     dw 0
lighty:     dw 0
mapx:       dw 0
mapy:       dw 0
moved:      db 0
; (the land's own overlay, which knows the tunes, is not here: the coast's, that sees far)
tune_here_up:
            ld a,(muson)
            or a
            ret z
            ld a,TN_COAST
            jp tune_on
film0:      dw 0
speed:      db 0
            include "../build/away.inc"
