; The pilots: the player's craft and its frames, driving (with turbo and slipstream), pilots, rivalries.
; Lives in the loader's second 10K at $4000, switched in once the DOS has done its work.  2K of code, then
; 8K of the chosen pilot's sprites.  Main and extra.asm come in through the table (C_... in glide.asm).
            org CREW
            jp p_draw
            jp drive
            jp c_grid
            jp c_over
            jp c_pilot
            jp c_card
            jp c_think
            jp c_rival
            jp c_start
            jp c_names
            jp c_art
            jp c_new
            jp c_film
            jp c_back

FRAMES      equ CREW+$800           ; headers, 8 bytes each, as in DATA
P_FLAME     equ FRAMES+7*8          ; two for cruising, two for boost
P_ARC       equ P_FLAME+4*8
P_SPARK     equ P_ARC+2*8
P_MARK      equ P_SPARK+2*8
HANGAR      equ NTRACKS             ; the ninth file: pages of pictures
NTURN       equ 32                  ; pictures of a turning craft, for each pilot
CARDS       equ NTURN*6             ; then the rivals' pages, 3 each
RS          equ 12                  ; rival record: its slot in the championship
RBUMP       equ 13                  ; times it and the player met
RGR         equ 14                  ; 1 = the player's rival

; ================================================================ the player's craft
p_draw:     ld a,1
            ld (pdrawn),a
            ld a,(plat)
            call sext
            ex de,hl
            ld a,(meta)
            call sext
            add hl,de
            ld de,52
            add hl,de
            ld a,(meta+10)
            ld c,a
            ; ---- it is never quite still: rides up and down when slow, shakes when flat out
            ld a,(hudt)
            ld b,a
            ld a,(pspd+1)
            cp 2
            jr nc,.fast
            bit 3,b
            jr z,.pos
            dec c
            jr .pos
.fast:      ld a,(turbo)
            or a
            jr z,.pos
            bit 1,b
            jr z,.pos
            inc hl
.pos:       ld a,(jolt)
            or a
            jr z,.nj
            rra
            jr nc,.nj
            dec c
.nj:        ld (sprx),hl
            ld a,c
            ld (spry),a
            ; ---- which frame
            ld de,flat
            ld a,(jolt)
            or a
            jr z,.nohit
            dec a
            ld (jolt),a
            ld b,1                  ; hit: thrown from side to side
            and 2
            jr z,.have
            ld b,3
            jr .have
.nohit:     ld a,(held)
            bit 1,a
            jr z,.nobr
            ld a,(pspd+1)
            or a
            ld b,5                  ; flaps
            jr nz,.have
.nobr:      ld a,(steer)
            ld b,1
            ld de,rollup1
            or a
            jp m,.left
            ld b,3
            ld de,rolldn1
            jr .mag
.left:      neg
.mag:       cp 4
            jr c,.ahead
            cp 10
            jr c,.have
            inc b
            ld hl,8
            add hl,de
            ex de,hl
            jr .have
.ahead:     ld de,flat
            ld b,0
            ld a,(turbo)
            or a
            jr z,.have
            ld b,6
.have:      ld (roll),de
            ld l,b
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,FRAMES
            add hl,de
            push hl
            pop ix
            call sprite
            ; ---- its engines
            ld a,(state)
            or a
            jr z,.idle              ; on the grid: a pilot light now and then
            ld a,(power+1)
            or a
            jr z,.dead              ; stuttering on the last of it
            ld a,(state)
            cp 2
            jr z,.on                ; (after the finish it drives itself)
            ld a,(held)
            rra
            jr nc,.arcs
.on:        ld ix,P_FLAME
            ld a,(turbo)
            rrca
            jr c,.hot
            ld hl,(pspd)
            ld de,VMAX+40
            or a
            sbc hl,de
            jr c,.fl
.hot:            ld ix,P_FLAME+16
.fl:        ld a,(hudt)
            rra
            jr nc,.f1
            ld de,8
            add ix,de
.f1:        ld a,(spry)
            push af
            add a,4
            ld (spry),a
            ld hl,(roll)
            call sprite_l
            pop af
            ld (spry),a
            jr .arcs
.idle:      ld a,(hudt)
            and 4
            jr nz,.on
            jr .arcs
.dead:      ld a,(hudt)
            and 11
            jr z,.on
            ; ---- charging: arcs under it
.arcs:      ld a,(charging)
            or a
            jr z,.sparks
            ld ix,P_ARC
            ld a,(hudt)
            and 2
            jr z,.a1
            ld ix,P_ARC+8
.a1:        ld a,(spry)
            inc a
            ld (spry),a
            call sprite
            ; ---- sparks where it was hit
.sparks:    ld a,(jolt)
            or a
            ret z
            ld ix,P_SPARK
            rra
            jr c,.s1
            ld ix,P_SPARK+8
.s1:        ld de,-4
            ld a,(jside)
            or a
            jp m,.s2
            ld de,19
.s2:        ld hl,(sprx)
            add hl,de
            ld (sprx),hl
            ld a,(spry)
            sub 2
            ld (spry),a
            jp sprite

; how far down (bytes: two a row) each column of a craft goes when it rolls
; (RBIAS more, see sprite_l)
flat:       db 8,8,8,8,8,8,8,8
rollup1:    db 10,10,8,8,8,6,6,8    ; to the left: that side down
            db 12,10,10,8,6,6,4,8
rolldn1:    db 6,6,8,8,8,10,10,8
            db 4,6,6,8,10,10,12,8

; A rival, IX: rolls as it moves across, and the player's own rival carries a mark
c_rival:    push ix
            ld a,255
            ld (spry),a
            ld hl,flat
            ld a,(trial)
            or a
            jr nz,.set
            ld a,(ix+RT)
            sub (ix+RL)
            ld c,a
            add a,3
            cp 7
            jr nc,.go
            ld a,(bend)             ; steady: rolls with the road
            ld c,a
            add a,8
            cp 17
            jr c,.set
.go:        ld hl,rollup1
            bit 7,c
            jr nz,.set
            ld hl,rolldn1
.set:       ld (roll2),hl
            call rival
            ld b,(ix+6)             ; (the sprite's header) half its width
            ld c,(ix+3)
            pop ix
            ld a,(ix+RGR)
            or a
            ret z
            ld a,(spry)
            cp 72
            ret nc
            sub c
            sub 1
            cp 12
            ret c
            ld (spry),a
            ld a,(hudt)
            and 4
            ret z
            ld a,b
            sub 2
            ld e,a
            ld d,0
            ld hl,(sprx)
            add hl,de
            ld (sprx),hl
            push ix
            ld ix,P_MARK
            call sprite
            pop ix
            ret

; ================================================================ driving
drive:      call tow
            ; ---- as fast as it goes: the pilot's best, turbo, slipstream
            ld hl,0
            ld (xdrain),hl
            xor a
            ld (turbo),a
            ld hl,(ptop)
            ld a,(towed)
            cp 10
            jr c,.notow
            ld a,(ptow)
            ld e,a
            ld d,0
            add hl,de
.notow:     ld a,(held)
            and $81
            cp $81
            jr nz,.noturbo
            ld a,(power+1)
            or a
            jr z,.noturbo
            ld a,1
            ld (turbo),a
            ld a,(pturbo+1)
            ld e,a
            ld d,0
            add hl,de
            ld a,(pturbo)
            ld e,a
            ld (xdrain),de
            ld a,(turbon)           ; its sound as it lights
            or a
            ld a,4
            call z,sfx
.noturbo:   ld a,(turbo)
            ld (turbon),a
            ex de,hl                ; DE = top speed now
            ld hl,(pspd)
            ld a,(held)
            bit 1,a
            jr nz,.brake
            bit 0,a
            jr z,.coast
            ; ---- power: strong at first, fading towards the top speed
            ex de,hl
            or a
            sbc hl,de
            jr c,.over              ; boosted: bleed off slowly
            jr z,.same
            add hl,hl
            add hl,hl
            ld a,(turbo)
            add a,a
            add a,a
            add a,h                 ; (top - v) / 64
            add a,2
            ld l,a
            ld h,0
            add hl,de
            jr .vset
.same:      ex de,hl
            jr .vset
.over:      ex de,hl
            ld de,-6
            jr .less
.brake:     ld de,-26
            jr .less
.coast:     ld de,-6
.less:      add hl,de
            jr c,.vset
            ld hl,0
.vset:      ld (pspd),hl
            ; ---- boost pad?
            ld a,(meta+23)
            or a
            jr z,.nopad
            ld b,-23                ; its middle
            dec a
            jr z,.pad
            ld b,0
            dec a
            jr z,.pad
            ld b,23
.pad:       ld a,(plat)
            sub b
            jp p,.pp
            neg
.pp:        cp 17
            jr nc,.nopad
            ld hl,VBOOST
            ld (pspd),hl
            ld a,4
            call sfx
.nopad:     ; ---- steering, 2 a picture towards +-12, 2 back to the middle
            ld a,(held)
            ld e,a
            ld a,(steer)
            bit 2,e
            jr nz,.left
            bit 3,e
            jr nz,.right
            or a
            jr z,.st
            jp m,.up
            sub 2
            jr nc,.st
            xor a
            jr .st
.up:        add a,2
            jr nc,.st
            xor a
            jr .st
.left:      sub 2
            cp -12
            jp p,.st
            ld a,-12
            jr .st
.right:     add a,2
            cp 13
            jp m,.st
            ld a,12
.st:        ld (steer),a
            ; ---- across the track: steering x 72 - bend x speed
            ld l,a
            rlca
            sbc a,a
            ld h,a
            add hl,hl
            add hl,hl
            add hl,hl
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,de
            ld a,(pspd+1)           ; barely moving: barely turning
            or a
            jr nz,.turn
            sra h
            rr l
            sra h
            rr l
            ld a,(pspd)
            cp 48
            jr nc,.turn
            ld hl,0
.turn:      push hl
            ld hl,(pspd)
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h                  ; speed / 16
            ld hl,bend
            ld l,(hl)
            call smul               ; HL = A x signed L
            ld d,h
            ld e,l
            ld a,(pgrip)
            ld b,a
.gr:        sra d
            rr e
            djnz .gr
            add hl,de               ; x 1.5: the tightest bends beat full steering (x 1.25: a craft that grips)
            ex de,hl
            pop hl
            or a
            sbc hl,de
            ld de,(platf)
            add hl,de
            ld (platf),hl
            ld a,h
            cp WALL+1
            jp p,.wallr
            cp -WALL
            jp p,.nowall
            ld a,-1
            ld (jside),a
            ld a,-WALL+1
            jr .wall
.wallr:     ld a,1
            ld (jside),a
            ld a,WALL-1
.wall:      ld (plat),a
            ld a,3
            ld (jolt),a
            ld a,2
            call sfx
            ld hl,(pspd)            ; scraping: lose 1/32
            ld a,h
            or a
            jr z,.nowall            ; (never to a standstill)
            add hl,hl
            add hl,hl
            add hl,hl
            ld e,h
            ld d,0
            ld hl,(pspd)
            or a
            sbc hl,de
            ld (pspd),hl
.nowall:    ld a,(bumped)           ; ran into somebody last time: which side
            or a
            jr z,.nob
            ld (jside),a
            ld a,6
            ld (jolt),a
.nob:       ld a,(steer)
            ld c,a
            ld a,(bend)
            add a,c
            call lean_to
            jp go_on

; Right behind somebody, 1 to 14 pictures: after ten of those the air pulls it along
tow:        ld a,(hudt)             ; every other picture
            rra
            ret c
            ld ix,rivals
            ld de,16
            ld b,NRIV
            ld a,(trial)
            or a
            jr nz,.none
.l:         ld a,(ix+RG+1)
            or a
            jr nz,.no
            ld a,(ix+RG)
            sub 10
            cp 100
            jr nc,.no
            ld a,(plat)
            sub (ix+RL)
            add a,11
            cp 23
            jr nc,.no
            ld hl,towed
            ld a,(hl)
            cp 20
            ret nc
            inc (hl)
            inc (hl)
            cp 8
            ret nz
            ld hl,towsaid           ; say what it is the first two times
            ld a,(hl)
            cp 2
            jr nc,.quiet
            ld a,(saytime)
            or a
            jr nz,.quiet
            inc (hl)
            ld hl,s_slip
            call say
.quiet:     ld a,13
            jp sfx
.no:        add ix,de
            djnz .l
.none:      ld hl,towed
            ld a,(hl)
            sub 4
            jr nc,.set
            xor a
.set:       ld (hl),a
            ret

; ================================================================ a race begins
; the pilot's sprites and figures.  (drate) has been set.
c_start:    ld a,(pilot)
            add a,a
            add a,a                 ; 4 units each
            ld l,a
            ld h,0
            ld de,UCREW+1
            add hl,de
            ld de,FRAMES
            ld b,4
            call load_units
            ld hl,jolt
            ld b,crewz-jolt
.z:         ld (hl),0
            inc hl
            djnz .z
            ld a,(demo)
            or a
            ld a,0
            jr nz,.p
            ld a,(pilot)
.p:         add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,figures
            add hl,de
            ld de,ptop
            ld bc,8
            ldir
            ld a,(ptough1)
            ld (ptough),a
            ld a,(pilot)
            ld e,a
            ld d,0
            ld hl,team
            add hl,de
            ld a,(hl)
            ld (pteam),a
            ld a,(puse)             ; how thirsty: x / 64
            ld l,a
            ld a,(drate)
            ld h,a
            call umul
            add hl,hl
            add hl,hl
            ld a,h
            ld (drate),a
            ret
; top speed ; power used, 64 = as usual ; hold in bends, 2 = better ; turbo: power, extra speed ;
; extra speed in a slipstream ; 1 = knocks take half
figures:    dw VMAX                 ; JINX
            db 64,1,TURBOP,TURBOV,32,0
            dw VMAX+8               ; VEGA
            db 74,1,TURBOP,TURBOV,32,0
            dw VMAX-5               ; ROOK
            db 50,1,TURBOP,TURBOV,32,1
            dw VMAX-3               ; KITE
            db 64,2,TURBOP,TURBOV,32,0
            dw VMAX-2               ; JUNO
            db 66,1,TURBOP*3/4,TURBOV+12,32,0
            dw VMAX                 ; MOSS
            db 68,1,TURBOP,TURBOV,52,0
TURBOP      equ 240                 ; a picture
TURBOV      equ $58

; who is who on the grid: slots, hulls, and the player's rival a little quicker
c_grid:     ld hl,slots0
            ld a,(mode)
            or a
            call nz,lineup_at
            ld ix,rivals
            ld b,NRIV
.l:         ld c,(hl)
            inc hl
            push hl
            ld (ix+RS),c
            ld a,c
            call who
            ld e,a
            ld d,0
            ld hl,team
            add hl,de
            ld a,(hl)
            ld (ix+RC),a
            xor a
            ld (ix+RBUMP),a
            ld (ix+RGR),a
            ld a,(mode)
            or a
            jr z,.no
            ld a,(grudge)
            dec a
            cp c
            jr nz,.no
            ld (ix+RGR),1
            ld l,(ix+RB)
            ld h,(ix+RB+1)
            ld de,6
            add hl,de
            ld (ix+RB),l
            ld (ix+RB+1),h
.no:        ld de,16
            add ix,de
            pop hl
            djnz .l
            ret
slots0:     db 0,1,2,3,4
team:       db 2,0,1,2,1,0          ; by pilot: JINX VEGA ROOK KITE JUNO MOSS
; A = slot -> A = the pilot in it: 1-5, but JINX (0) sits in for the one the player took
who:        push hl
            inc a
            ld hl,pilot
            cp (hl)
            pop hl
            ret nz
            xor a
            ret

; A rival thinks again.  The player's own one gets in the way.  C = done.
c_think:    ld a,(ix+RGR)
            or a
            ret z
            ld a,(ix+RG+1)
            or a
            ret nz
            ld a,(ix+RG)
            cp 110
            ret nc
            ld a,(plat)
            cp 33
            jp m,.a
            ld a,32
.a:         cp -32
            jp p,.b
            ld a,-32
.b:         ld (ix+RT),a
            scf
            ret

; ================================================================ rivalries
; A championship begins
c_new:      ld hl,heat
            ld b,8
.z:         ld (hl),0
            inc hl
            djnz .z
            ret
; After a round, the points shared out: beaten the rival?  And who is it next time?
c_over:     xor a
            ld (bonus),a
            ld ix,rivals
            ld c,NRIV
.l:         ld e,(ix+RS)
            ld d,0
            ld hl,heat
            add hl,de
            ld a,(ix+RBUMP)         ; every meeting counts, up to 12
            cp 13
            jr c,.few
            ld a,12
.few:       ld b,a
            ld a,(hl)
            srl a
            add a,b
            ld (hl),a
            ld a,(ix+RGR)
            or a
            jr z,.next
            ld a,(mood)             ; a new rival: hot for a second round
            or a
            jr nz,.old
            ld a,8
            add a,(hl)
            ld (hl),a
.old:       ld a,(ix+RG+1)          ; behind at the finish?
            rlca
            ld a,2                  ; mood: 1 beaten, 2 beat us
            jr nc,.m
            ld a,2
            ld (bonus),a
            ld hl,gained+5
            add a,(hl)
            ld (hl),a
            ld hl,points+5
            inc (hl)
            inc (hl)
            ld a,1
.m:         ld (mood),a
.next:      ld de,16
            add ix,de
            dec c
            jr nz,.l
            ; ---- the one in front of us, and the one behind
            ld a,(rank)
            ld c,a
            sub 2
            ld b,9
            call nc,.warm
            ld a,c
            cp 6
            jr nc,.last
            dec a
            ld b,6
            call .warm
.last:      ld hl,heat              ; the hottest
            ld bc,NRIV*256
            ld e,0
.h:         ld a,(hl)
            cp e
            jr c,.h1
            jr z,.h1
            ld e,a
            ld a,NRIV+1
            sub b
            ld c,a
.h1:        inc hl
            djnz .h
            ld hl,grudge
            ld a,c
            cp (hl)
            ret z
            ld (hl),a               ; somebody new
            xor a
            ld (mood),a
            ret
; the A-th in (order): B more heat
.warm:      ld e,a
            ld d,0
            ld hl,order
            add hl,de
            ld a,(hl)
            add a,RS
            ld l,a
            ld h,HIGH(rivals)
            ld e,(hl)
            ld hl,heat
            add hl,de
            ld a,(hl)
            add a,b
            ld (hl),a
            ret

; the names on the standings: JINX for the one the player is.  (fe.asm has just been loaded.)
c_names:    ld a,(pilot)
            or a
            jr z,.no
            dec a
            ld c,a
            add a,a
            add a,a
            add a,a
            sub c
            ld e,a
            ld d,0
            ld hl,teams
            add hl,de
            ex de,hl
            ld hl,s_jinx
            ld bc,7
            ldir
.no:        ld a,(grudge)           ; ! by the rival's
            or a
            ret z
            dec a
            ld c,a
            add a,a
            add a,a
            add a,a
            sub c
            add a,4
            ld e,a
            ld d,0
            ld hl,teams
            add hl,de
            ld (hl),44
            ret
; A = slot, 5 the player -> HL its craft for the podium, 72 bytes
c_art:      cp 5
            jr nz,.r
            ld a,(pilot)
            jr .p
.r:         call who
.p:         ld l,a
            ld h,72
            call umul
            ld de,craft
            add hl,de
            ret

; ================================================================ pages of pictures, in the ninth file
; HL = the picture.  Shows it and reads the keys.  A = pressed.
page:       ld (film),hl
.again:     call picture
            jr c,.again
            xor a
            ld (lean),a
            call aim_lean
            call present
            call controls
            ld a,(pressed)
            ret
; A film between the title pages.  A = which
c_film:     push af
            ld a,HANGAR+1
            call file_on
            ld (demo),a             ; 0
            ld hl,1
            ld de,FILMORG
            ld b,1
            call load_units
            pop bc
            ld hl,(FILMORG+2046)    ; of this build?
            ld de,BUILD_ID
            or a
            sbc hl,de
            jr nz,hangar_off
            ld a,b
            call FILMORG
            call gen_blit           ; it took their place
            call gen_read
            ld a,$7F
            ld (leanold),a
hangar_off: ld a,(oldspk)
            ld (spk),a
            ld a,(oldtrk)
            ld (track),a
            jp use_film

; The page behind a page of text: A = which, in the track's own colours
c_back:     push af
            call hangar_on
            pop af
            add a,CARDS+18
            ld l,a
            ld h,0
            ld (film),hl
.again:     call picture
            jr c,.again
            ld a,(oldspk)
            ld (spk),a
            ld hl,BUF+PAD
            ld de,VRAM
            ld a,16
.strip:     push de
            ld b,63
.row:       push bc
            ldi
            ldi
            ex de,hl
            ld bc,30
            add hl,bc
            ex de,hl
            pop bc
            djnz .row
            inc hl
            inc hl
            ld bc,PAD
            add hl,bc
            pop de
            inc de
            inc de
            dec a
            jr nz,.strip
            jr hangar_off
hangar_on:  ld a,HANGAR
file_on:    ld hl,track
            ld c,(hl)
            ld (hl),a
            ld a,c
            ld (oldtrk),a
            ld a,(spk)
            ld (oldspk),a
            call use_film
            ld a,9                  ; green, yellow, blue, red
            ld (spk),a
            xor a
            ld (engon),a
            cpl
            ld (held),a
            call cls
            xor a
            ret

; Choose a pilot.  C = back.
c_pilot:    call hangar_on
            xor a
            ld (turn1),a
            ld hl,s_pilot
            ld de,VRAM+32+1
            call print
.l:         ld a,(turn1)
            inc a
            ld (turn1),a
            rra                     ; each one twice
            and NTURN-1
            ld c,a
            ld a,(pilot)
            add a,a
            add a,a
            add a,a
            add a,a
            add a,a                 ; x NTURN
            add a,c
            ld l,a
            ld h,0
            call page
            bit 6,a
            jr nz,.back
            bit 4,a
            jr nz,.ok
            ld hl,pilot
            bit 2,a
            jr nz,.less
            bit 3,a
            jr z,.l
            inc (hl)
            ld a,(hl)
            cp 6
            jr c,.moved
            ld (hl),0
            jr .moved
.less:      dec (hl)
            jp p,.moved
            ld (hl),5
.moved:     ld a,5
            call sfx
            jr .l
.back:      call hangar_off
            scf
            ret
.ok:        call hangar_off
            or a
            ret

; Between rounds: the rival has something to say
c_card:     ld a,(grudge)
            or a
            ret z
            dec a
            call who
            ld c,a
            add a,a
            add a,c
            ld hl,mood
            add a,(hl)
            add a,CARDS
            ld l,a
            ld h,0
            push hl
            call hangar_on
            pop hl
.l:         push hl
            call page
            pop hl
            and $50
            jr z,.l
            jp hangar_off

            include "../build/crew.inc"

roll:       dw flat
turbon:     db 0
turn1:      db 0
oldtrk:     db 0
oldspk:     db 9
heat:       ds NRIV                 ; ---- keep these 8 together
grudge:     db 0                    ; the rival's slot + 1
mood:       db 0
bonus:      db 0
            ; ---- cleared as a race begins
jolt:       db 0                    ; pictures of being thrown about left
jside:      db 0
turbo:      db 0
towed:      db 0
towsaid:    db 0
crewz:
ptop:       dw VMAX                 ; ---- the pilot's figures: keep in order
puse:       db 64
pgrip:      db 1
pturbo:     db 0,0
ptow:       db 0
ptough1:    db 0
crewend:
            assert crewend <= CREW+$800
            ds CREW+$800-crewend
